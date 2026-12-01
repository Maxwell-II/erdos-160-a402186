# Erdős Problem #160 / OEIS A402186 — Exact SAT/CP-SAT Exploration

## 1. Problem Definition (Frozen from Original Source)

**Original Sources:**
- **Erdős Problem #160:** Thomas F. Bloom, [erdosproblems.com/160](https://www.erdosproblems.com/160) (posed by Paul Erdős).
- **OEIS A402186:** Seiichi Manyama (Nov 14, 2026), [oeis.org/A402186](https://oeis.org/A402186):
  > *"Least number of colors in a coloring of $\{1, \dots, n\}$ such that every 4-term arithmetic progression contains at least three distinct colors."*

**Formal Finite Specification (Primary Problem $h(n) = h_{4,3}(n)$):**
- **Object:** A coloring $c: \{1, 2, \dots, n\} \to \{0, 1, \dots, k-1\}$ represented as a length-$n$ integer array $[c(1), c(2), \dots, c(n)]$.
- **Constraint:** For every 4-term arithmetic progression $(a, a+d, a+2d, a+3d)$ with integers $a \ge 1$, $d \ge 1$, and $a + 3d \le n$:
  $$|\{c(a), c(a+d), c(a+2d), c(a+3d)\}| \ge 3.$$
- **Decision predicate $P(n, k)$:** `SAT` iff such a valid $k$-coloring of $\{1, \dots, n\}$ exists; `UNSAT` otherwise.
- **Target quantity:** $h(n) = \min \{k \ge 1 : P(n, k) \text{ is SAT}\}$, with transition thresholds $M(k) = \max\{n : h(n) \le k\}$.
- **Two-halves rule:**
  - **Upper bound $h(n) \le k$:** Concrete coloring witnessing $P(n, k) = \text{SAT}$, verified by standalone verifier `src/verify.py`.
  - **Lower bound $h(n) \ge k$:** Exact `UNSAT` proof for $P(n, k-1)$ (or for $P(m, k-1)$ with $m \le n$, by monotonicity of $h$).
  - **Exact equality $h(n) = k$:** Reported ONLY when both $h(n) \le k$ (`SAT`) and $h(n) \ge k$ (`UNSAT`) are proven and cross-checked by two independent solvers.

**Natural Uncomputed Variant ($h_{5,4}(n)$):**
- **Definition:** Least number of colors $k$ in a coloring of $\{1, \dots, n\}$ such that every **5-term** arithmetic progression $(a, a+d, a+2d, a+3d, a+4d)$ ($a \ge 1, d \ge 1, a + 4d \le n$) contains at least **4** distinct colors (i.e., the next member of the Erdős #160 family $h_{L, L-1}(n)$, not in OEIS as of 2026-12-01).
- **Standalone verifier:** `src/verify_5ap4.py` (34 lines, Python standard library only).

## 2. Candidate Screening (Why This Problem Was Selected)

| Candidate | Finite? | <=50-line stdlib verifier? | Pushable from known frontier? | Decision |
|---|---|---|---|---|
| Diagonal Ramsey $R(5,5)$ (OEIS A120414, $43 \le R(5,5) \le 46$) | Yes | Yes | No — improving 43 or 46 is far beyond a 2h single-machine budget | Rejected |
| 5-AP-free max subset $r_5(n)$ (OEIS A003004, known to $n=115$) | Yes | Yes | No — raw CP-SAT UNSAT already times out at $n=50$ (>5s) and $n=115$ (>15s) | Rejected |
| Mixed van der Waerden A217008 ($w(j+3; 2,\dots,2,3,3,3)$, known to $j=6$) | Yes | Yes | No — raw UNSAT takes 20s at $j=3$ and times out at $j=4$, too far from $j=7$ | Rejected |
| **Erdős #160 / OEIS A402186 ($h(n)$, known to $n=53$)** | **Yes** | **Yes (34 lines, <0.01s)** | **Yes — $M(3), M(4), M(5)$ reproduce in seconds; $n \ge 54$ and $h_{5,4}(n)$ are open** | **Selected** |

## 3. Published Baseline (OEIS A402186, checked 2026-12-01)

Known exact values for $n = 1 \dots 53$:
- $h(1..3) = 1$
- $h(4..12) = 3 \implies M(3) = 12$
- $h(13..22) = 4 \implies M(4) = 22$
- $h(23..35) = 5 \implies M(5) = 35$
- $h(36..53) = 6 \implies M(6) \ge 53$ ($n \ge 54$ uncomputed on OEIS)

## 4. Claims & Verification Status

### A. Reproduced Exact Results (OEIS A402186) — Both Halves Complete & Dual-Verified

| Claim | Lower Bound (UNSAT) | Upper Bound (SAT Witness) | Both Halves? | Dual-Solver Check |
|---|---|---|---|---|
| $M(3) = 12$ ($h(12)=3, h(13)=4$) | $(13,3)$ UNSAT: PySAT 0.002s, CP-SAT 0.024s | `results/witness_n12_k3.json` (PySAT 0.003s) | **Yes** | PySAT CaDiCaL195 + OR-Tools CP-SAT |
| $M(4) = 22$ ($h(22)=4, h(23)=5$) | $(23,4)$ UNSAT: PySAT 0.027s, CP-SAT 0.182s | `results/witness_n22_k4.json` (PySAT 0.018s) | **Yes** | PySAT CaDiCaL195 + OR-Tools CP-SAT |
| $M(5) = 35$ ($h(35)=5, h(36)=6$) | $(36,5)$ UNSAT: PySAT 14.875s, CP-SAT 28.636s | `results/witness_n35_k5.json` (PySAT 0.062s) | **Yes** | PySAT CaDiCaL195 + OR-Tools CP-SAT |

### B. Frontier Push on OEIS A402186 ($n = 54 \dots 65$) — **NEW EXACT VALUES (Both Halves Complete & Dual-Method Verified)**

| Claim | Lower Bound (UNSAT) | Upper Bound (SAT Witness) | Both Halves? | Dual-Method Adversarial Check |
|---|---|---|---|---|
| **$h(54) = h(55) = \dots = h(65) = 7$** (12 new exact terms of OEIS A402186; establishes **$M(6) \le 53$**, hence $M(6) = 53$ with OEIS's $h(53)=6$) | **$(54,6)$ UNSAT** via 16-core Cube-and-Conquer:<br>1) `src/cnc_pysat.py` (`cadical195`, pos `24..31`, 580/580 cubes, 2201.830s; partition audited 665,400/665,400)<br>2) `src/crosscheck_cnc_n54_k6.py` (`cadical153`, pos `[23,25..30,32]`, 618/618 cubes, 2003.718s; partition audited 713,640/713,640) | **$(65,7)$ SAT** (`results/witness_n65_k7.json`, PySAT 1.617s, CP-SAT-linear 7.304s; also `results/witness_n54_k7.json` and `results/witness_n60_k7.json` saved & verified) | **Yes (both halves complete!)** | Two zero-shared-code CnC implementations (`cadical195` + `cadical153` on distinct 8-position splits) for UNSAT; PySAT + OR-Tools CP-SAT + standalone `src/verify.py` for SAT |

### C. New Exact Values for Uncomputed Variant $h_{5,4}(n)$ ($n = 1 \dots 45$) — Both Halves Complete & Dual-Verified

Exact sequence $h_{5,4}(1..45)$:
- $h_{5,4}(1..4) = 1$ (trivial: no 5-AP in $\{1,\dots,4\}$)
- $h_{5,4}(5..21) = 4 \implies M_{5,4}(4) = 21$
- $h_{5,4}(22..24) = 5 \implies M_{5,4}(5) = 24$
- $h_{5,4}(25..44) = 6 \implies M_{5,4}(6) = 44$
- $h_{5,4}(45) = 7$

| Claim | Lower Bound (UNSAT) | Upper Bound (SAT Witness) | Both Halves? | Dual-Solver Check |
|---|---|---|---|---|
| $M_{5,4}(4) = 21$ | $(22,4)$ UNSAT: PySAT 0.017s, CP-SAT 0.031s | `results/witness_5ap4_n21_k4.json` (PySAT 0.016s, CP-SAT 0.021s) | **Yes** | PySAT CaDiCaL195 + OR-Tools CP-SAT |
| $M_{5,4}(5) = 24$ | $(25,5)$ UNSAT: PySAT 0.091s, CP-SAT 0.328s | `results/witness_5ap4_n24_k5.json` (PySAT 0.032s, CP-SAT 0.061s) | **Yes** | PySAT CaDiCaL195 + OR-Tools CP-SAT |
| $M_{5,4}(6) = 44$ | $(45,6)$ UNSAT: PySAT 7.960s, CP-SAT 19.347s | `results/witness_5ap4_n44_k6.json` (PySAT 0.756s, CP-SAT 1.948s) | **Yes** | PySAT CaDiCaL195 + OR-Tools CP-SAT |
| $h_{5,4}(45) = 7$ | $(45,6)$ UNSAT: PySAT 7.960s, CP-SAT 19.347s | `results/witness_5ap4_n45_k7.json` (PySAT 0.447s, CP-SAT 3.918s) | **Yes** | PySAT CaDiCaL195 + OR-Tools CP-SAT |

## 5. Repository Structure

- `README.md`: Frozen problem definition, screening notes, claims, and reproduction commands.
- `src/verify.py`: Standalone verifier for Erdős #160 / OEIS A402186 (34 lines, Python stdlib only, zero solver imports).
- `src/verify_5ap4.py`: Standalone verifier for $h_{5,4}(n)$ variant (34 lines, Python stdlib only, zero solver imports).
- `src/solver_pysat.py` / `src/solver_cpsat.py` / `src/solver_cpsat_linear.py` / `src/portfolio_pysat.py`: Independent SAT & CP-SAT solvers for Erdős #160 / A402186.
- `src/cnc_pysat.py` / `src/crosscheck_cnc_n54_k6.py`: Two zero-shared-code 16-core Cube-and-Conquer SAT solvers (distinct symmetric 8-position splits + distinct solver engines) used to prove and adversarially cross-check $(54, 6) = \text{UNSAT}$.
- `src/solver_5ap4_pysat.py` / `src/solver_5ap4_cpsat.py`: Independent SAT & CP-SAT solvers for $h_{5,4}(n)$.
- `results/`: Independently verified coloring witness JSON files.
- `log.md`: Complete chronological log of all runs (SAT / UNSAT / UNKNOWN), parameters, and timings.

## 6. Reproduction Commands

```bash
# Verify all saved witnesses independently (stdlib only)
python src/verify.py results/witness_n12_k3.json
python src/verify.py results/witness_n22_k4.json
python src/verify.py results/witness_n35_k5.json
python src/verify.py results/witness_n54_k7.json
python src/verify.py results/witness_n60_k7.json
python src/verify.py results/witness_n65_k7.json
python src/verify_5ap4.py results/witness_5ap4_n21_k4.json
python src/verify_5ap4.py results/witness_5ap4_n24_k5.json
python src/verify_5ap4.py results/witness_5ap4_n44_k6.json
python src/verify_5ap4.py results/witness_5ap4_n45_k7.json

# Reproduce Erdős #160 / A402186 M(5)=35 with dual solvers
python src/solver_pysat.py --n 35 --k 5 --out results/witness_n35_k5.json
python src/solver_pysat.py --n 36 --k 5
python src/solver_cpsat.py --n 36 --k 5

# Reproduce A402186 exact UNSAT for (54, 6) via two independent Cube-and-Conquer runs
python src/cnc_pysat.py --n 54 --k 6 --half-width 4 --workers 16 --solver cadical195 --timeout 7000 --out results/cnc_n54_k6_result.json
python src/crosscheck_cnc_n54_k6.py --solver cadical153 --workers 16 --out results/cnc_n54_k6_crosscheck_cadical153.json

# Reproduce A402186 upper bound h(65) <= 7 with dual solvers
python src/solver_pysat.py --n 65 --k 7 --out results/witness_n65_k7.json
python src/solver_cpsat_linear.py --n 65 --k 7

# Reproduce uncomputed variant h_{5,4}(n) exact thresholds with dual solvers
python src/solver_5ap4_pysat.py --n 44 --k 6 --out results/witness_5ap4_n44_k6.json
python src/solver_5ap4_cpsat.py --n 44 --k 6
python src/solver_5ap4_pysat.py --n 45 --k 6
python src/solver_5ap4_cpsat.py --n 45 --k 6
python src/solver_5ap4_pysat.py --n 45 --k 7 --out results/witness_5ap4_n45_k7.json
python src/solver_5ap4_cpsat.py --n 45 --k 7
```
