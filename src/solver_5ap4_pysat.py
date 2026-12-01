#!/usr/bin/env python3
"""Primary SAT solver (PySAT / CaDiCaL195) for 5-AP / 4-color variant h_{5,4}(n) of Erdos #160."""
import argparse
import itertools
import json
import threading
import time
from pysat.solvers import Solver


def build_cnf(n: int, k: int, full_sym: bool = True) -> list[list[int]]:
    def v(i: int, c: int) -> int:
        return (i - 1) * k + c + 1

    clauses: list[list[int]] = []
    for i in range(1, n + 1):
        clauses.append([v(i, c) for c in range(k)])
        for c1 in range(k):
            for c2 in range(c1 + 1, k):
                clauses.append([-v(i, c1), -v(i, c2)])

    if full_sym:
        for i in range(1, n + 1):
            for c in range(i, k):
                clauses.append([-v(i, c)])
        next_var = n * k + 1
        seen: dict[tuple[int, int], int] = {}
        for c in range(k - 1):
            for i in range(1, n):
                seen[(i, c)] = next_var
                next_var += 1
                if i == 1:
                    clauses.append([-seen[(1, c)], v(1, c)])
                    clauses.append([-v(1, c), seen[(1, c)]])
                else:
                    clauses.append([-seen[(i, c)], seen[(i - 1, c)], v(i, c)])
                    clauses.append([-seen[(i - 1, c)], seen[(i, c)]])
                    clauses.append([-v(i, c), seen[(i, c)]])
        for i in range(2, n + 1):
            for c in range(1, min(i, k)):
                clauses.append([-v(i, c), seen[(i - 1, c - 1)]])
    else:
        clauses.append([v(1, 0)])

    # Precompute all 10 triples and all 30 ordered disjoint pairs of indices in {0,1,2,3,4}
    triples = list(itertools.combinations(range(5), 3))
    disjoint_pairs = []
    for i1, i2 in itertools.combinations(range(5), 2):
        rem = [x for x in range(5) if x not in (i1, i2)]
        for j1, j2 in itertools.combinations(rem, 2):
            disjoint_pairs.append(((i1, i2), (j1, j2)))

    # A 5-tuple has >= 4 distinct colors iff:
    # (1) no 3 elements share the same color, AND
    # (2) no two disjoint pairs have (pair1=c1, pair2=c2) for distinct c1 < c2.
    for d in range(1, (n - 1) // 4 + 1):
        for a in range(1, n - 4 * d + 1):
            p = (a, a + d, a + 2 * d, a + 3 * d, a + 4 * d)
            for c in range(k):
                for t0, t1, t2 in triples:
                    clauses.append([-v(p[t0], c), -v(p[t1], c), -v(p[t2], c)])
            for c1 in range(k):
                for c2 in range(c1 + 1, k):
                    for (i1, i2), (j1, j2) in disjoint_pairs:
                        clauses.append([-v(p[i1], c1), -v(p[i2], c1), -v(p[j1], c2), -v(p[j2], c2)])
    return clauses


def solve(n: int, k: int, solver_name: str = "cadical195", full_sym: bool = True, timeout: float = 7200.0):
    t0 = time.time()
    clauses = build_cnf(n, k, full_sym=full_sym)
    with Solver(name=solver_name, bootstrap_with=clauses) as s:
        timer = None
        if timeout and timeout > 0:
            timer = threading.Timer(timeout, s.interrupt)
            timer.start()
        try:
            res = s.solve_limited(expect_interrupt=True)
        finally:
            if timer is not None:
                timer.cancel()
        dt = time.time() - t0
        if res is None:
            return "UNKNOWN", None, dt
        if not res:
            return "UNSAT", None, dt
        model = set(s.get_model())
        coloring = []
        for i in range(1, n + 1):
            for c in range(k):
                if ((i - 1) * k + c + 1) in model:
                    coloring.append(c)
                    break
        return "SAT", coloring, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--solver", default="cadical195")
    ap.add_argument("--no-full-sym", action="store_true")
    ap.add_argument("--timeout", type=float, default=7200.0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    status, coloring, dt = solve(
        args.n, args.k, solver_name=args.solver, full_sym=not args.no_full_sym, timeout=args.timeout
    )
    print(f"SOLVER=pysat:{args.solver} L=5 r=4 n={args.n} k={args.k} full_sym={not args.no_full_sym} STATUS={status} TIME={dt:.3f}s")
    if status == "SAT" and args.out:
        payload = {
            "problem": "Erdos #160 5-AP/4-color variant h_{5,4}(n)",
            "L": 5,
            "r": 4,
            "n": args.n,
            "k": args.k,
            "solver": f"pysat:{args.solver}",
            "time_seconds": round(dt, 3),
            "coloring": coloring,
        }
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"SAVED={args.out}")


if __name__ == "__main__":
    main()
