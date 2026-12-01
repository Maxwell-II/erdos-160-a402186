#!/usr/bin/env python3
"""Independent second solver (OR-Tools CP-SAT) for 5-AP / 4-color variant h_{5,4}(n) of Erdos #160."""
import argparse
import json
import time
from ortools.sat.python import cp_model


def solve(n: int, k: int, workers: int = 16, timeout: float = 7200.0, full_sym: bool = True):
    t0 = time.time()
    m = cp_model.CpModel()
    c = [m.NewIntVar(0, min(i, k - 1) if full_sym else k - 1, f"c_{i}") for i in range(n)]

    if full_sym:
        pref_max = [c[0]]
        for i in range(1, n - 1):
            pm = m.NewIntVar(0, min(i, k - 1), f"pm_{i}")
            m.AddMaxEquality(pm, [pref_max[-1], c[i]])
            pref_max.append(pm)
        for i in range(1, n):
            m.Add(c[i] <= pref_max[i - 1] + 1)
    else:
        m.Add(c[0] == 0)

    x = [[m.NewBoolVar(f"x_{i}_{col}") for col in range(k)] for i in range(n)]
    for i in range(n):
        m.AddExactlyOne(x[i])
        for col in range(k):
            m.Add(c[i] == col).OnlyEnforceIf(x[i][col])
            m.Add(c[i] != col).OnlyEnforceIf(x[i][col].Not())

    # Independent formulation: every 5-AP has >= 4 distinct colors present
    for d in range(1, (n - 1) // 4 + 1):
        for a in range(0, n - 4 * d):
            p = (a, a + d, a + 2 * d, a + 3 * d, a + 4 * d)
            present = []
            for col in range(k):
                b = m.NewBoolVar("")
                m.AddBoolOr([x[p[j]][col] for j in range(5)]).OnlyEnforceIf(b)
                present.append(b)
            m.Add(sum(present) >= 4)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = timeout
    solver.parameters.num_search_workers = workers
    status = solver.Solve(m)
    dt = time.time() - t0
    sname = solver.StatusName(status)
    if sname in ("OPTIMAL", "FEASIBLE"):
        coloring = [int(solver.Value(c[i])) for i in range(n)]
        return "SAT", coloring, dt
    if sname == "INFEASIBLE":
        return "UNSAT", None, dt
    return "UNKNOWN", None, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--no-full-sym", action="store_true")
    ap.add_argument("--timeout", type=float, default=7200.0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    status, coloring, dt = solve(
        args.n, args.k, workers=args.workers, timeout=args.timeout, full_sym=not args.no_full_sym
    )
    print(f"SOLVER=ortools:cp-sat L=5 r=4 n={args.n} k={args.k} full_sym={not args.no_full_sym} STATUS={status} TIME={dt:.3f}s")
    if status == "SAT" and args.out:
        payload = {
            "problem": "Erdos #160 5-AP/4-color variant h_{5,4}(n)",
            "L": 5,
            "r": 4,
            "n": args.n,
            "k": args.k,
            "solver": "ortools:cp-sat",
            "time_seconds": round(dt, 3),
            "coloring": coloring,
        }
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
        print(f"SAVED={args.out}")


if __name__ == "__main__":
    main()
