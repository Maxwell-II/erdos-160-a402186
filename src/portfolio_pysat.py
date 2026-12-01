#!/usr/bin/env python3
"""Parallel portfolio runner using src/solver_pysat.py for pushing n >= 54, k = 6."""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from solver_pysat import solve


def worker(args):
    n, k, sname, full_sym, timeout = args
    status, coloring, dt = solve(n, k, solver_name=sname, full_sym=full_sym, timeout=timeout)
    return n, k, sname, full_sym, status, coloring, dt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--k", type=int, required=True)
    ap.add_argument("--timeout", type=float, default=180.0)
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    solvers = ["cadical195", "glucose42", "maplechrono", "mergesat3", "lingeling", "minisat22"]
    jobs = []
    for s in solvers:
        jobs.append((args.n, args.k, s, False, args.timeout))
        jobs.append((args.n, args.k, s, True, args.timeout))

    print(f"Launching {len(jobs)} workers for n={args.n}, k={args.k} (timeout={args.timeout}s)...", flush=True)
    found = False
    with ProcessPoolExecutor(max_workers=len(jobs)) as ex:
        futs = [ex.submit(worker, j) for j in jobs]
        for fut in as_completed(futs):
            n, k, sname, full_sym, status, coloring, dt = fut.result()
            print(f"WORKER solver=pysat:{sname} full_sym={full_sym} n={n} k={k} STATUS={status} TIME={dt:.3f}s", flush=True)
            if status in ("SAT", "UNSAT") and not found:
                found = True
                if status == "SAT" and args.out and coloring is not None:
                    payload = {
                        "problem": "Erdos #160 / OEIS A402186",
                        "n": n,
                        "k": k,
                        "solver": f"pysat:{sname}",
                        "full_sym": full_sym,
                        "time_seconds": round(dt, 3),
                        "coloring": coloring,
                    }
                    with open(args.out, "w", encoding="utf-8") as f:
                        json.dump(payload, f, indent=2)
                    print(f"SAVED={args.out}", flush=True)
                # Terminate remaining workers once we have a decisive result
                ex.shutdown(wait=False, cancel_futures=True)
                os._exit(0)


if __name__ == "__main__":
    main()
