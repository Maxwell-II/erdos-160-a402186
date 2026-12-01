#!/usr/bin/env python3
"""
Completely independent adversarial cross-check solver for (n=54, k=6) UNSAT.
Zero code shared with src/cnc_pysat.py:
  - Different cube positions: [23, 25, 26, 27, 28, 29, 30, 32] (reversal-symmetric around 27.5).
  - Independent CNF builder (explicitly forbids all 2-colorings of each 4-AP).
  - Independent solver engine (default: cadical153, fresh instance per worker).
"""
import argparse
import itertools
import json
import time
from multiprocessing import Pool
from pysat.solvers import Solver

POSITIONS = [23, 25, 26, 27, 28, 29, 30, 32]


def canonicalize(tup):
    seen = {}
    res = []
    for x in tup:
        if x not in seen:
            seen[x] = len(seen)
        res.append(seen[x])
    return tuple(res)


def make_cubes(k=6):
    # Inner 4-APs among POSITIONS (indices 0..7)
    idx_of = {p: i for i, p in enumerate(POSITIONS)}
    inner_aps = []
    for d in range(1, 10):
        for a in POSITIONS:
            if (a + d) in idx_of and (a + 2 * d) in idx_of and (a + 3 * d) in idx_of:
                inner_aps.append((idx_of[a], idx_of[a + d], idx_of[a + 2 * d], idx_of[a + 3 * d]))

    by_end = [[] for _ in range(8)]
    for ap in inner_aps:
        by_end[max(ap)].append(ap)

    cubes = []
    cur = [0] * 8

    def rec(i, mx):
        if i == 8:
            t = tuple(cur)
            if t <= canonicalize(t[::-1]):
                cubes.append(t)
            return
        for c in range(min(k, mx + 2)):
            cur[i] = c
            ok = True
            for a, b, c_, d_ in by_end[i]:
                if len({cur[a], cur[b], cur[c_], cur[d_]}) < 3:
                    ok = False
                    break
            if ok:
                rec(i + 1, max(mx, c))

    rec(0, -1)
    return cubes


def make_cnf(n=54, k=6):
    def var(pos, col):
        return (pos - 1) * k + col + 1

    cnf = []
    for pos in range(1, n + 1):
        cnf.append([var(pos, c) for c in range(k)])
        for c1, c2 in itertools.combinations(range(k), 2):
            cnf.append([-var(pos, c1), -var(pos, c2)])

    # For each 4-AP, forbid any coloring using <= 2 colors:
    # Enumerate all 3-subsets with same color, and all 2+2 partitions into 2 distinct colors.
    triples = list(itertools.combinations(range(4), 3))
    splits = [((0, 1), (2, 3)), ((0, 2), (1, 3)), ((0, 3), (1, 2))]

    for d in range(1, (n - 1) // 3 + 1):
        for a in range(1, n - 3 * d + 1):
            ap = (a, a + d, a + 2 * d, a + 3 * d)
            for c in range(k):
                for u, v, w in triples:
                    cnf.append([-var(ap[u], c), -var(ap[v], c), -var(ap[w], c)])
            for c1, c2 in itertools.combinations(range(k), 2):
                for (u1, u2), (v1, v2) in splits:
                    cnf.append([-var(ap[u1], c1), -var(ap[u2], c1), -var(ap[v1], c2), -var(ap[v2], c2)])
                    cnf.append([-var(ap[u1], c2), -var(ap[u2], c2), -var(ap[v1], c1), -var(ap[v2], c1)])
    return cnf


_SOLVER = None
_K = 6


def _init(solver_name, n, k):
    global _SOLVER, _K
    _K = k
    _SOLVER = Solver(name=solver_name, bootstrap_with=make_cnf(n, k))


def _run_cube(item):
    idx, cube = item
    t0 = time.time()
    assump = [(POSITIONS[j] - 1) * _K + cube[j] + 1 for j in range(len(POSITIONS))]
    res = _SOLVER.solve(assumptions=assump)
    return idx, ("SAT" if res else "UNSAT"), time.time() - t0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--solver", default="cadical153")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--limit-cubes", type=int, default=0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    cubes = make_cubes(6)
    if args.limit_cubes > 0:
        cubes = cubes[: args.limit_cubes]
    total = len(cubes)
    t0 = time.time()
    print(f"CROSSCHECK_START solver={args.solver} positions={POSITIONS} cubes={total} workers={args.workers}", flush=True)

    unsat = 0
    sat_idx = None
    max_dt = 0.0
    last = t0
    with Pool(args.workers, initializer=_init, initargs=(args.solver, 54, 6)) as pool:
        for idx, st, dt in pool.imap_unordered(_run_cube, enumerate(cubes), chunksize=1):
            if dt > max_dt:
                max_dt = dt
            if st == "SAT":
                sat_idx = idx
                pool.terminate()
                break
            unsat += 1
            now = time.time()
            if unsat % 25 == 0 or (now - last) >= 30.0 or unsat == total:
                el = now - t0
                rate = unsat / el if el > 0 else 0.0
                eta = (total - unsat) / rate if rate > 0 else 0.0
                print(f"XCHECK unsat={unsat}/{total} elapsed={el:.1f}s max_cube={max_dt:.2f}s rate={rate:.2f}/s eta={eta:.0f}s", flush=True)
                last = now

    total_time = time.time() - t0
    status = "SAT" if sat_idx is not None else "UNSAT"
    print(f"CROSSCHECK_RESULT solver={args.solver} STATUS={status} TIME={total_time:.3f}s unsat={unsat}/{total}", flush=True)
    if args.out and status == "UNSAT" and args.limit_cubes == 0:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "problem": "Erdos #160 / OEIS A402186",
                    "n": 54,
                    "k": 6,
                    "status": "UNSAT",
                    "solver": f"crosscheck:{args.solver}",
                    "cube_positions": POSITIONS,
                    "total_cubes": total,
                    "unsat_cubes": unsat,
                    "time_seconds": round(total_time, 3),
                },
                f,
                indent=2,
            )
        print(f"SAVED={args.out}", flush=True)


if __name__ == "__main__":
    main()
