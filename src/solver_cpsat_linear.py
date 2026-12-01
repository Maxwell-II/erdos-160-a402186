#!/usr/bin/env python3
"""Direct-clause OR-Tools CP-SAT solver for Erdos Problem #160 / OEIS A402186 (16-worker portfolio)."""
import argparse
import json
import time
from ortools.sat.python import cp_model


def solve_direct(n: int, k: int, workers: int = 16, timeout: float = 180.0, full_sym: bool = False):
    t0 = time.time()
    m = cp_model.CpModel()
    x = [[m.NewBoolVar(f"x_{i}_{c}") for c in range(k)] for i in range(n)]
    for i in range(n):
        m.AddExactlyOne(x[i])

    if full_sym:
        for i in range(n):
            for c in range(i + 1, k):
                m.Add(x[i][c] == 0)
        seen = {}
        for c in range(k - 1):
            for i in range(n - 1):
                s = m.NewBoolVar(f"s_{i}_{c}")
                seen[(i, c)] = s
                if i == 0:
                    m.Add(s == x[0][c])
                else:
                    m.AddBoolOr([seen[(i - 1, c)], x[i][c]]).OnlyEnforceIf(s)
                    m.AddImplication(seen[(i - 1, c)], s)
                    m.AddImplication(x[i][c], s)
        for i in range(1, n):
            for c in range(1, min(i + 1, k)):
                m.AddImplication(x[i][c], seen[(i - 1, c - 1)])
    else:
        m.Add(x[0][0] == 1)

    for d in range(1, (n - 1) // 3 + 1):
        for a in range(0, n - 3 * d):
            p0, p1, p2, p3 = a, a + d, a + 2 * d, a + 3 * d
            for c in range(k):
                m.Add(x[p0][c] + x[p1][c] + x[p2][c] + x[p3][c] <= 2)
            for c1 in range(k):
                for c2 in range(c1 + 1, k):
                    # No 2+2 split: sum over both colors across the 4 positions <= 3
                    m.Add(
                        x[p0][c1] + x[p0][c2]
                        + x[p1][c1] + x[p1][c2]
                        + x[p2][c1] + x[p2][c2]
                        + x[p3][c1] + x[p3][c2]
                        <= 3
                    )

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = timeout
    solver.parameters.num_search_workers = workers
    status = solver.Solve(m)
    dt = time.time() - t0
    sname = solver.StatusName(status)
    if sname in ("OPTIMAL", "FEASIBLE"):
        coloring = [next(c for c in range(k) if solver.Value(x[i][c]) == 1) for i in range(n)]
        return "SAT", coloring, dt
    if sname == "INFEASIBLE":
        return "UNSAT", None, dt
    return "UNKNOWN", None, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--full-sym", action="store_true")
    ap.add_argument("--timeout", type=float, default=180.0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    status, coloring, dt = solve_direct(
        args.n, args.k, workers=args.workers, timeout=args.timeout, full_sym=args.full_sym
    )
    print(f"SOLVER=ortools:cp-sat-linear n={args.n} k={args.k} full_sym={args.full_sym} STATUS={status} TIME={dt:.3f}s", flush=True)
    if status == "SAT" and args.out:
        payload = {
            "problem": "Erdos #160 / OEIS A402186",
            "n": args.n,
            "k": args.k,
            "solver": "ortools:cp-sat-linear",
            "time_seconds": round(dt, 3),
            "coloring": coloring,
        }
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"SAVED={args.out}", flush=True)


if __name__ == "__main__":
    main()
