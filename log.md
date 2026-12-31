# Experiment Log — Erdős Problem #160 / OEIS A402186

All solver invocations (including screening benchmarks, reproductions, failures/UNKNOWNs, and dual-solver cross-checks) are recorded chronologically below.

## 1. Candidate Problem Screening Benchmarks (2026-12-01)

| Problem | Parameters | Solver | Status | Time (s) | Notes |
|---|---|---|---|---:|---|
| OEIS A003004 ($r_5(n)$) | $n=50, \ge 33$ | OR-Tools CP-SAT (16w) | SAT | 0.032 | Known $r_5(50)=33$ |
| OEIS A003004 ($r_5(n)$) | $n=50, \ge 34$ | OR-Tools CP-SAT (16w) | UNKNOWN | 5.051 | Timed out at 5s |
| OEIS A003004 ($r_5(n)$) | $n=70, \ge 48$ | OR-Tools CP-SAT (16w) | SAT | 0.036 | Known $r_5(70)=48$ |
| OEIS A003004 ($r_5(n)$) | $n=70, \ge 49$ | OR-Tools CP-SAT (16w) | UNKNOWN | 5.045 | Timed out at 5s |
| OEIS A003004 ($r_5(n)$) | $n=115, \ge 67$ | OR-Tools CP-SAT (16w) | SAT | 0.126 | Known $r_5(115)=67$ |
| OEIS A003004 ($r_5(n)$) | $n=115, \ge 68$ | OR-Tools CP-SAT (16w) | UNKNOWN | 15.058 | Timed out at 15s -> A003004 rejected |
| OEIS A217008 ($w(j+3; 2..2,3,3,3)$) | $j=0, N=26 / 27$ | OR-Tools CP-SAT (16w) | SAT / UNSAT | 0.028 / 0.065 | Matches $a(0)=27$ |
| OEIS A217008 | $j=1, N=39 / 40$ | OR-Tools CP-SAT (16w) | SAT / UNSAT | 0.062 / 0.160 | Matches $a(1)=40$ |
| OEIS A217008 | $j=2, N=40 / 41$ | OR-Tools CP-SAT (16w) | SAT / UNSAT | 0.394 / 2.949 | Matches $a(2)=41$ |
| OEIS A217008 | $j=3, N=41 / 42$ | OR-Tools CP-SAT (16w) | SAT / UNSAT | 0.051 / 20.040 | Matches $a(3)=42$ |
| OEIS A217008 | $j=4, N=44 / 45$ | OR-Tools CP-SAT (16w) | SAT / UNKNOWN | 1.215 / 20.102 | Timed out at $j=4$ -> A217008 rejected |
| OEIS A217060 ($w(j+2; 2..2,3,6)$) | $j=5, N=64 / 65$ | OR-Tools CP-SAT (16w) | UNKNOWN / UNKNOWN | 15.210 / 15.126 | Timed out at $j=5$ -> A217060 rejected |
| **OEIS A402186 (Erdős #160)** | $n=35, k=5$ | PySAT CaDiCaL195 (`full_sym=True`) | SAT | 0.054 | Selected |
| **OEIS A402186 (Erdős #160)** | $n=36, k=5$ | PySAT CaDiCaL195 (`full_sym=True`) | UNSAT | 11.059 | Selected |
| **OEIS A402186 (Erdős #160)** | $n=36, k=5$ | OR-Tools CP-SAT (16w, `full_sym=True`) | UNSAT | 23.559 | Selected |
| OEIS A402186 (exploratory) | $n=53, k=6$ | OR-Tools CP-SAT (16w, `full_sym=True`) | UNKNOWN | 60.225 | Timed out at 60s |
| OEIS A402186 (exploratory) | $n=48, k=6$ | PySAT CaDiCaL195 (`full_sym=False`) | SAT | 0.504 | Exploratory |
| OEIS A402186 (exploratory) | $n=50, k=6$ | PySAT CaDiCaL195 (`full_sym=False`) | SAT | 16.517 | Exploratory |
| OEIS A402186 (exploratory palindromic) | $n=53..60, k=6$ | PySAT CaDiCaL195 (palindromic) | UNSAT | ~0.15 each | Expected: palindrome forces ABBA 4-AP |
| OEIS A402186 (exploratory involution) | $n=50, 52, k=6$ | PySAT CaDiCaL195 ($c(n+1-i)=c(i)\oplus 1$) | UNSAT | 5.233 / 2.356 | Restricted subspace UNSAT only (not general) |
| OEIS A402186 (exploratory twisted-periodic) | $n=54, k=6, P=18..26$ | PySAT CaDiCaL195 ($c(i+P)=c(i)+1 \bmod 6$) | UNSAT | 0.151..7.788 | Restricted subspace UNSAT only (not general); $P=27$ cancelled at 66s |

## 2. Official Reproduction Runs (OEIS A402186)

| $n$ | $k$ | Solver | Symmetry Breaking | Status | Time (s) | Witness / Verification |
|---:|---:|---|---|---|---:|---|
| 12 | 3 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.003 | `results/witness_n12_k3.json` -> `PASS: n=12, k=3 (used_colors=3, checked_4APs=18)` |
| 13 | 3 | `pysat:cadical195` | `full_sym=True` | **UNSAT** | 0.002 | Proves $h(13) \ge 4$ |
| 13 | 3 | `ortools:cp-sat` (16w) | `full_sym=True` | **UNSAT** | 0.024 | Independent dual-solver confirmation of $h(13) \ge 4$ |
| 22 | 4 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.018 | `results/witness_n22_k4.json` -> `PASS: n=22, k=4 (used_colors=4, checked_4APs=70)` |
| 23 | 4 | `pysat:cadical195` | `full_sym=True` | **UNSAT** | 0.027 | Proves $h(23) \ge 5$ |
| 23 | 4 | `ortools:cp-sat` (16w) | `full_sym=True` | **UNSAT** | 0.182 | Independent dual-solver confirmation of $h(23) \ge 5$ |
| 35 | 5 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.062 | `results/witness_n35_k5.json` -> `PASS: n=35, k=5 (used_colors=5, checked_4APs=187)` |
| 36 | 5 | `pysat:cadical195` | `full_sym=True` | **UNSAT** | 14.875 | Proves $h(36) \ge 6$ (and $h(n) \ge 6$ for all $n \ge 36$) |
| 36 | 5 | `ortools:cp-sat` (16w) | `full_sym=True` | **UNSAT** | 28.636 | Independent dual-solver confirmation of $h(36) \ge 6$ |

## 3. Frontier Push Runs — OEIS A402186 ($n \ge 54$)

| $n$ | $k$ | Solver | Symmetry Breaking | Status | Time (s) | Notes / Verification |
|---:|---:|---|---|---|---:|---|
| 54 | 6 | 12-worker PySAT portfolio (`cadical195`, `glucose42`, `maplechrono`, `mergesat3`, `lingeling`, `minisat22`) | both | **UNKNOWN** | >180.0 | Timed out across all 12 workers; cancelled at 190s (not a result) |
| 54 | 6 | `ortools:cp-sat-linear` (16w) | `full_sym=False` | **UNKNOWN** | 180.543 | Timed out at 180s (not a result) |
| 54 | 7 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.089 | `results/witness_n54_k7.json` -> `PASS: n=54, k=7 (used_colors=7, checked_4APs=459)` |
| 60 | 7 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.153 | `results/witness_n60_k7.json` -> `PASS: n=60, k=7 (used_colors=7, checked_4APs=570)` |
| 65 | 7 | `pysat:cadical195` | `full_sym=True` | **SAT** | 1.617 | `results/witness_n65_k7.json` -> `PASS: n=65, k=7 (used_colors=7, checked_4APs=672)` |
| 65 | 7 | `ortools:cp-sat-linear` (16w) | `full_sym=False` | **SAT** | 7.304 | Independent dual-solver confirmation of $h(65) \le 7$ |
| 70 | 7 | `pysat:cadical195` | `full_sym=True` | **UNKNOWN** | >15.0 | Exceeded 15s cap (lazy interrupt); cancelled |
| 34 | 5 | `cnc_pysat.py` (`cadical195`, 16w, pos `15..20`, 48 cubes) | $S_5 \times \mathbb{Z}_2$ | **SAT** | 0.377 | CnC sanity check (hit cube 0) |
| 36 | 5 | `cnc_pysat.py` (`cadical195`, 16w, pos `16..21`, 48 cubes) | $S_5 \times \mathbb{Z}_2$ | **UNSAT** | 0.641 | CnC sanity check (48/48 cubes UNSAT; 23x faster than 1-core) |
| 54 | 6 | `cnc_pysat.py` (`cadical195`, 16w, pos `24..31`, 580 cubes) | $S_6 \times \mathbb{Z}_2$ | **UNSAT** | 2201.830 | **580/580 cubes UNSAT** (`results/cnc_n54_k6_result.json`); partition exhaustively audited (665,400/665,400 valid 8-tuples) |
| 53 | 6 | `cnc_pysat.py` (`cadical195`, 16w, pos `24..30`, 146 cubes) | $S_6 \times \mathbb{Z}_2$ | **UNKNOWN** | >190.0 | Only 2/146 cubes done at 190s (coarse split); cancelled to prioritize (54,6) cross-check |
| 54 | 6 | `cnc_pysat.py` (`glucose42`, 16w, pos `24..31`, 580 cubes) | $S_6 \times \mathbb{Z}_2$ | **UNKNOWN** | ~3600.0 | Reached 202/580 UNSAT at 1898s then stalled ~29m due to incremental clause bloat; cancelled |
| 54 | 6 | `crosscheck_cnc_n54_k6.py` (`cadical153`, 16w, pos `[23,25..30,32]`, 618 cubes) | $S_6 \times \mathbb{Z}_2$ | **UNSAT** | 2003.718 | **Independent adversarial cross-check: 618/618 cubes UNSAT** (`results/cnc_n54_k6_crosscheck_cadical153.json`); partition exhaustively audited (713,640/713,640 valid 8-tuples) |

## 4. Frontier Push Runs — Uncomputed 5-AP / 4-Color Variant $h_{5,4}(n)$

| $n$ | $k$ | Solver | Symmetry Breaking | Status | Time (s) | Witness / Verification |
|---:|---:|---|---|---|---:|---|
| 5..21 | 4 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.000..0.020 | Sweep up to $n=21$ |
| 21 | 4 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.016 | `results/witness_5ap4_n21_k4.json` -> `PASS: L=5 r=4 n=21, k=4 (used_colors=4, checked_5APs=45)` |
| 21 | 4 | `ortools:cp-sat` (16w) | `full_sym=True` | **SAT** | 0.021 | Independent dual-solver confirmation |
| 22 | 4 | `pysat:cadical195` | `full_sym=True` | **UNSAT** | 0.017 | Proves $M_{5,4}(4) = 21$ |
| 22 | 4 | `ortools:cp-sat` (16w) | `full_sym=True` | **UNSAT** | 0.031 | Independent dual-solver confirmation |
| 10..24 | 5 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.000..0.026 | Sweep up to $n=24$ |
| 24 | 5 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.032 | `results/witness_5ap4_n24_k5.json` -> `PASS: L=5 r=4 n=24, k=5 (used_colors=5, checked_5APs=60)` |
| 24 | 5 | `ortools:cp-sat` (16w) | `full_sym=True` | **SAT** | 0.061 | Independent dual-solver confirmation |
| 25 | 5 | `pysat:cadical195` | `full_sym=True` | **UNSAT** | 0.091 | Proves $M_{5,4}(5) = 24$ |
| 25 | 5 | `ortools:cp-sat` (16w) | `full_sym=True` | **UNSAT** | 0.328 | Independent dual-solver confirmation |
| 15..44 | 6 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.012..1.296 | Sweep up to $n=44$ |
| 44 | 6 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.756 | `results/witness_5ap4_n44_k6.json` -> `PASS: L=5 r=4 n=44, k=6 (used_colors=6, checked_5APs=220)` |
| 44 | 6 | `ortools:cp-sat` (16w) | `full_sym=True` | **SAT** | 1.948 | Independent dual-solver confirmation |
| 45 | 6 | `pysat:cadical195` | `full_sym=True` | **UNSAT** | 7.960 | Proves $M_{5,4}(6) = 44$ |
| 45 | 6 | `ortools:cp-sat` (16w) | `full_sym=True` | **UNSAT** | 19.347 | Independent dual-solver confirmation |
| 45 | 7 | `pysat:cadical195` | `full_sym=True` | **SAT** | 0.447 | `results/witness_5ap4_n45_k7.json` -> `PASS: L=5 r=4 n=45, k=7 (used_colors=7, checked_5APs=231)` |
| 45 | 7 | `ortools:cp-sat` (16w) | `full_sym=True` | **SAT** | 3.918 | Independent dual-solver confirmation of $h_{5,4}(45) = 7$ |

## 5. Runs of 31 December 2026 (4 cores)

| Run | Program | Result | Time |
|---|---|---|---:|
| 5-AP/4 colours, $n=53$, $k=7$, exhaustive | `src/dfs.c` | no colouring, 64,709,484 nodes | 126 s, 1 core |
| same, 1,098 cases, block 23..31, equal-pairs encoding | `src/cnc.py` A (CryptoMiniSat 5.11) | 1,098/1,098 **UNSAT** | 129 s, 4 cores |
| same, 19,837 cases, block 22..32, direct encoding | `src/cnc.py` B (CryptoMiniSat 5.11) | 19,837/19,837 **UNSAT** | 1,544 s, 4 cores |
| 4-AP/3 colours, $n=54$, $k=6$, exhaustive | `src/dfs.c` | no colouring, 359,102,755 nodes | 622 s, 1 core |
| circle colourings and extensions, $k=8..16$ | `src/cyc2.c`, `src/symcyc.py`, `src/ext.c` | see `README.md`, part A | seconds to minutes each |
| $k=7$, $n\ge78$ | `src/ext.c` and earlier searches | **not found** (best here 75; Canli has 77) | - |
| circles $m=37,39$ with $k=8$; $m=49,51$ with $k=9$ | `src/cyc2.c` | **not found** (no proof that none exists) | up to 110 s each |
