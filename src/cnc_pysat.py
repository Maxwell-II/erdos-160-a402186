#!/usr/bin/env python3
"""
16-core Incremental Cube-and-Conquer SAT solver for Erdos Problem #160 / OEIS A402186.

Soundness guarantee (for both SAT and UNSAT):
  - Splits on the central 2*half_width positions S = [n/2 - hw + 1 .. n/2 + hw] (for even n).
  - Breaks S_k color-permutation symmetry via first-occurrence canonicalization on S.
  - Breaks reversal symmetry (i <-> n+1-i) by keeping only canonical tuples t <= canon(reversed(t)).
  - Prunes tuples violating a 4-AP strictly contained inside S.
  - Every valid k-coloring of {1..n} is isomorphic (under S_k x Z_2) to a solution in >= 1 cube.
  - Therefore:
      * ANY cube SAT  => exact valid k-coloring of {1..n} (verified by src/verify.py).
      * ALL cubes UNSAT => exact proof that no valid k-coloring of {1..n} exists.
"""
import argparse
import json
import os
import sys
import threading
import time
from multiprocessing import Pool, Value
from pysat.solvers import Solver


def canon(seq):
    mp = {}
    out = []
    nxt = 0
    for x in seq:
        if x not in mp:
            mp[x] = nxt
            nxt += 1
        out.append(mp[x])
    return tuple(out)


def generate_central_cubes(n: int, k: int, half_width: int):
    if n % 2 == 0:
        left = n // 2 - half_width + 1
        right = n // 2 + half_width
    else:
        mid = (n + 1) // 2
        left = mid - half_width
        right = mid + half_width
    positions = list(range(left, right + 1))
    m = len(positions)

    aps_by_end = [[] for _ in range(m)]
    for d in range(1, (m - 1) // 3 + 1):
        for a in range(0, m - 3 * d):
            aps_by_end[a + 3 * d].append((a, a + d, a + 2 * d, a + 3 * d))

    cubes = []
    cur = [0] * m

    def dfs(idx, max_used):
        if idx == m:
            t = tuple(cur)
            if t <= canon(t[::-1]):
                cubes.append(t)
            return
        limit = min(k - 1, max_used + 1)
        for col in range(limit + 1):
            cur[idx] = col
            ok = True
            for a, b, c_, d_ in aps_by_end[idx]:
                if len({cur[a], cur[b], cur[c_], cur[d_]}) < 3:
                    ok = False
                    break
            if ok:
                dfs(idx + 1, max(max_used, col))

    dfs(0, -1)
    # Order cubes with more distinct central colors first (often hits SAT faster)
    cubes.sort(key=lambda t: (-len(set(t)), t))
    return positions, cubes


def build_base_cnf(n: int, k: int):
    def v(i, c):
        return (i - 1) * k + c + 1

    clauses = []
    for i in range(1, n + 1):
        clauses.append([v(i, c) for c in range(k)])
        for c1 in range(k):
            for c2 in range(c1 + 1, k):
                clauses.append([-v(i, c1), -v(i, c2)])

    for d in range(1, (n - 1) // 3 + 1):
        for a in range(1, n - 3 * d + 1):
            p0, p1, p2, p3 = a, a + d, a + 2 * d, a + 3 * d
            for c in range(k):
                clauses.append([-v(p0, c), -v(p1, c), -v(p2, c)])
                clauses.append([-v(p0, c), -v(p1, c), -v(p3, c)])
                clauses.append([-v(p0, c), -v(p2, c), -v(p3, c)])
                clauses.append([-v(p1, c), -v(p2, c), -v(p3, c)])
            for c1 in range(k):
                for c2 in range(c1 + 1, k):
                    clauses.append([-v(p0, c1), -v(p1, c1), -v(p2, c2), -v(p3, c2)])
                    clauses.append([-v(p0, c2), -v(p1, c2), -v(p2, c1), -v(p3, c1)])
                    clauses.append([-v(p0, c1), -v(p2, c1), -v(p1, c2), -v(p3, c2)])
                    clauses.append([-v(p0, c2), -v(p2, c2), -v(p1, c1), -v(p3, c1)])
                    clauses.append([-v(p0, c1), -v(p3, c1), -v(p1, c2), -v(p2, c2)])
                    clauses.append([-v(p0, c2), -v(p3, c2), -v(p1, c1), -v(p2, c1)])
    return clauses


# Per-worker global state
_SOLVER = None
_N = None
_K = None
_POSITIONS = None
_DEADLINE = None
_STOP_FLAG = None


def _init_worker(n, k, positions, solver_name, deadline, stop_flag):
    global _SOLVER, _N, _K, _POSITIONS, _DEADLINE, _STOP_FLAG
    _N = n
    _K = k
    _POSITIONS = positions
    _DEADLINE = deadline
    _STOP_FLAG = stop_flag
    clauses = build_base_cnf(n, k)
    _SOLVER = Solver(name=solver_name, bootstrap_with=clauses)


def _solve_cube(item):
    cube_idx, cube = item
    if _STOP_FLAG.value:
        return cube_idx, "SKIPPED", None, 0.0
    rem = _DEADLINE - time.time()
    if rem <= 0.5:
        return cube_idx, "UNKNOWN", None, 0.0

    t0 = time.time()
    assump = [(_POSITIONS[j] - 1) * _K + cube[j] + 1 for j in range(len(_POSITIONS))]

    # Interrupt if deadline expires or another worker finds SAT
    def _watchdog():
        while not done_ev.wait(0.5):
            if _STOP_FLAG.value or time.time() >= _DEADLINE:
                _SOLVER.interrupt()
                return

    done_ev = threading.Event()
    wd = threading.Thread(target=_watchdog, daemon=True)
    wd.start()
    try:
        res = _SOLVER.solve_limited(assumptions=assump, expect_interrupt=True)
    finally:
        done_ev.set()
        wd.join(timeout=1.0)

    dt = time.time() - t0
    if res is True:
        _STOP_FLAG.value = 1
        model = set(_SOLVER.get_model())
        coloring = []
        for i in range(1, _N + 1):
            for c in range(_K):
                if ((i - 1) * _K + c + 1) in model:
                    coloring.append(c)
                    break
        return cube_idx, "SAT", coloring, dt
    elif res is False:
        return cube_idx, "UNSAT", None, dt
    else:
        return cube_idx, "UNKNOWN", None, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--half-width", type=int, default=4)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--solver", default="cadical195")
    ap.add_argument("--timeout", type=float, default=7000.0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    t_start = time.time()
    deadline = t_start + args.timeout
    positions, cubes = generate_central_cubes(args.n, args.k, args.half_width)
    total = len(cubes)
    print(
        f"CNC_START solver=pysat:{args.solver} n={args.n} k={args.k} "
        f"positions={positions[0]}..{positions[-1]} cubes={total} workers={args.workers} timeout={args.timeout:.0f}s",
        flush=True,
    )

    stop_flag = Value("i", 0)
    unsat_count = 0
    unknown_count = 0
    sat_coloring = None
    sat_cube_idx = None
    max_cube_time = 0.0
    last_report = t_start

    with Pool(
        processes=args.workers,
        initializer=_init_worker,
        initargs=(args.n, args.k, positions, args.solver, deadline, stop_flag),
    ) as pool:
        for cube_idx, status, coloring, dt in pool.imap_unordered(_solve_cube, enumerate(cubes), chunksize=1):
            if dt > max_cube_time:
                max_cube_time = dt
            if status == "SAT":
                sat_coloring = coloring
                sat_cube_idx = cube_idx
                elapsed = time.time() - t_start
                print(
                    f"CNC_HIT_SAT cube={cube_idx}/{total} cube_time={dt:.3f}s elapsed={elapsed:.3f}s",
                    flush=True,
                )
                stop_flag.value = 1
                pool.terminate()
                break
            elif status == "UNSAT":
                unsat_count += 1
            elif status == "UNKNOWN":
                unknown_count += 1

            now = time.time()
            if unsat_count % 20 == 0 or (now - last_report) >= 30.0 or (unsat_count + unknown_count) == total:
                elapsed = now - t_start
                rate = unsat_count / elapsed if elapsed > 0 else 0.0
                eta = (total - unsat_count) / rate if rate > 0 else float("inf")
                print(
                    f"PROGRESS unsat={unsat_count}/{total} unknown={unknown_count} "
                    f"elapsed={elapsed:.1f}s max_cube={max_cube_time:.2f}s rate={rate:.2f}/s eta={eta:.0f}s",
                    flush=True,
                )
                last_report = now

    total_time = time.time() - t_start
    if sat_coloring is not None:
        print(f"CNC_RESULT n={args.n} k={args.k} STATUS=SAT TIME={total_time:.3f}s cube={sat_cube_idx}", flush=True)
        if args.out:
            payload = {
                "problem": "Erdos #160 / OEIS A402186",
                "n": args.n,
                "k": args.k,
                "solver": f"cnc-pysat:{args.solver}",
                "cube_index": sat_cube_idx,
                "cube_positions": positions,
                "total_cubes": total,
                "time_seconds": round(total_time, 3),
                "coloring": sat_coloring,
            }
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            print(f"SAVED={args.out}", flush=True)
    elif unsat_count == total:
        print(f"CNC_RESULT n={args.n} k={args.k} STATUS=UNSAT TIME={total_time:.3f}s cubes={total}/{total}", flush=True)
        if args.out:
            payload = {
                "problem": "Erdos #160 / OEIS A402186",
                "n": args.n,
                "k": args.k,
                "status": "UNSAT",
                "solver": f"cnc-pysat:{args.solver}",
                "cube_positions": positions,
                "total_cubes": total,
                "unsat_cubes": unsat_count,
                "time_seconds": round(total_time, 3),
            }
            with open(args.out, "w", encoding="utf-8") as f:
                json.dump(payload, f, indent=2)
            print(f"SAVED={args.out}", flush=True)
    else:
        print(
            f"CNC_RESULT n={args.n} k={args.k} STATUS=UNKNOWN TIME={total_time:.3f}s "
            f"unsat={unsat_count}/{total} unknown={unknown_count}",
            flush=True,
        )


if __name__ == "__main__":
    main()
