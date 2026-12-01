#!/usr/bin/env python3
"""Primary SAT solver (PySAT / CaDiCaL195) for Erdos Problem #160 / OEIS A402186."""
import argparse
import json
import threading
import time
from pysat.solvers import Solver


def build_cnf(n: int, k: int, full_sym: bool = True) -> list[list[int]]:
    def v(i: int, c: int) -> int:
        return (i - 1) * k + c + 1

    clauses: list[list[int]] = []
    # Exactly one color per element i in 1..n
    for i in range(1, n + 1):
        clauses.append([v(i, c) for c in range(k)])
        for c1 in range(k):
            for c2 in range(c1 + 1, k):
                clauses.append([-v(i, c1), -v(i, c2)])

    if full_sym:
        # Exact first-occurrence color symmetry breaking (sound for both SAT and UNSAT)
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

    # For every 4-AP, forbid <= 2 distinct colors:
    # (a) no 3 of the 4 share a color; (b) no 2+2 split into 2 colors.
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
    print(f"SOLVER=pysat:{args.solver} n={args.n} k={args.k} full_sym={not args.no_full_sym} STATUS={status} TIME={dt:.3f}s")
    if status == "SAT" and args.out:
        payload = {
            "problem": "Erdos #160 / OEIS A402186",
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
