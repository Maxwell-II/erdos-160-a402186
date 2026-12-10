# Exact SAT/CP-SAT Computation for Erdős Problem #160 (OEIS A402186)

This repository contains independently verifiable SAT and CP-SAT computations for **Erdős Problem #160** ([erdosproblems.com/160](https://www.erdosproblems.com/160)) / **OEIS A402186** ([oeis.org/A402186](https://oeis.org/A402186)), establishing 12 new exact terms **$h(54) = h(55) = \dots = h(65) = 7$** (and the exact 6-color threshold **$M(6) = 53$** together with OEIS's published $h(53)=6$), plus exact values for the previously uncomputed 5-AP/4-color variant $h_{5,4}(n)$ for $n = 1 \dots 45$.

---

## 1. Problem Definition

**Original Sources:**
- Paul Erdős, documented in Thomas F. Bloom, [Erdős Problem #160](https://www.erdosproblems.com/160).
- Seiichi Manyama (Nov 14, 2026), [OEIS A402186](https://oeis.org/A402186):
  > *"Least number of colors in a coloring of $\{1, \dots, n\}$ such that every 4-term arithmetic progression contains at least three distinct colors."*

**Formal Finite Specification ($h(n) = h_{4,3}(n)$):**
- **Object:** A coloring $c: \{1, 2, \dots, n\} \to \{0, 1, \dots, k-1\}$.
- **Constraint:** Every 4-term arithmetic progression $(a, a+d, a+2d, a+3d)$ with integers $a \ge 1, d \ge 1, a + 3d \le n$ must satisfy:
  $$|\{c(a),\, c(a+d),\, c(a+2d),\, c(a+3d)\}| \ge 3.$$
- **Decision predicate $P(n, k)$:** `SAT` iff such a valid $k$-coloring of $\{1, \dots, n\}$ exists; `UNSAT` otherwise.
- **Target quantity:** $h(n) = \min\{k \ge 1 : P(n, k) \text{ is SAT}\}$, with transition thresholds $M(k) = \max\{n : h(n) \le k\}$.
- **Monotonicity:** Any valid $k$-coloring of $\{1, \dots, n\}$ restricts to a valid $k$-coloring of $\{1, \dots, m\}$ for all $m \le n$, so $h(n)$ is non-decreasing.

**Natural Uncomputed Variant ($h_{5,4}(n)$):**
- Least number of colors $k$ in a coloring of $\{1, \dots, n\}$ such that every **5-term** arithmetic progression $(a, a+d, a+2d, a+3d, a+4d)$ ($a \ge 1, d \ge 1, a + 4d \le n$) contains at least **4** distinct colors (not in OEIS as of 2026-12-01).

---

## 2. Claims & Two-Halves Verification Status

Every equality claim requires **both halves** (an independently verified `SAT` witness for the upper bound AND a dual-method `UNSAT` proof for the lower bound).

### A. Reproduced Baseline (OEIS A402186, $n = 1 \dots 36$)

| Claim | Lower Bound (`UNSAT`) | Upper Bound (`SAT` Witness) | Both Halves? | Dual-Method Check |
|---|---|---|---|---|
| $M(3) = 12$ ($h(12)=3, h(13)=4$) | $(13,3)$ UNSAT: CaDiCaL195 0.002s, CP-SAT 0.024s | `results/witness_n12_k3.json` (0.003s) | **Yes** | PySAT + OR-Tools CP-SAT + `src/verify.py` |
| $M(4) = 22$ ($h(22)=4, h(23)=5$) | $(23,4)$ UNSAT: CaDiCaL195 0.027s, CP-SAT 0.182s | `results/witness_n22_k4.json` (0.018s) | **Yes** | PySAT + OR-Tools CP-SAT + `src/verify.py` |
| $M(5) = 35$ ($h(35)=5, h(36)=6$) | $(36,5)$ UNSAT: CaDiCaL195 14.875s (CnC 0.641s; DRAT exported), CP-SAT 28.636s | `results/witness_n35_k5.json` (0.062s) | **Yes** | PySAT + OR-Tools CP-SAT + DRAT + `src/verify.py` |

### B. New Exact Terms for Erdős Problem #160 / OEIS A402186 ($n = 54 \dots 65$)

| Claim | Lower Bound (`UNSAT`) | Upper Bound (`SAT` Witness) | Both Halves? | Dual-Method Check |
|---|---|---|---|---|
| **$h(54) = h(55) = \dots = h(65) = 7$** (and $M(6) \le 53$, hence **$M(6) = 53$** with OEIS's $h(53)=6$) | **$(54,6)$ UNSAT** via two zero-shared-code 16-core Cube-and-Conquer runs:<br>1. `src/cnc_pysat.py` (`cadical195`, pos `24..31`, 580/580 cubes, 2201.830s)<br>2. `src/crosscheck_cnc_n54_k6.py` (`cadical153`, pos `[23,25..30,32]`, 618/618 cubes, 2003.718s) | **$(65,7)$ SAT** (`results/witness_n65_k7.json`, CaDiCaL195 1.617s, CP-SAT-linear 7.304s; also `n=54`, `n=60` saved) | **Yes** | Two independent CnC codebases + two solvers (`cadical195` & `cadical153`) + exhaustive cube audit (`src/audit_cubes.py`) + `src/verify.py` |

See [`SYMMETRY.md`](SYMMETRY.md) for the complete mathematical proof of cube-partition soundness ($S_6 \times \mathbb{Z}_2$) and [`proofs/README.md`](proofs/README.md) for the exported DIMACS CNFs, iCNF cube files, DRAT proofs, and verbatim solver logs.

### C. New Exact Values for Uncomputed Variant $h_{5,4}(n)$ ($n = 1 \dots 45$)

Exact sequence: $h_{5,4}(1..4)=1$, $h_{5,4}(5..21)=4$, $h_{5,4}(22..24)=5$, $h_{5,4}(25..44)=6$, $h_{5,4}(45)=7$.

| Claim | Lower Bound (`UNSAT`) | Upper Bound (`SAT` Witness) | Both Halves? | Dual-Method Check |
|---|---|---|---|---|
| **$M_{5,4}(4) = 21$** | $(22,4)$ UNSAT: CaDiCaL195 0.017s, CP-SAT 0.031s | `results/witness_5ap4_n21_k4.json` (0.016s / 0.021s) | **Yes** | PySAT + OR-Tools CP-SAT + `src/verify_5ap4.py` |
| **$M_{5,4}(5) = 24$** | $(25,5)$ UNSAT: CaDiCaL195 0.091s, CP-SAT 0.328s | `results/witness_5ap4_n24_k5.json` (0.032s / 0.061s) | **Yes** | PySAT + OR-Tools CP-SAT + `src/verify_5ap4.py` |
| **$M_{5,4}(6) = 44$** | $(45,6)$ UNSAT: CaDiCaL195 7.960s, CP-SAT 19.347s | `results/witness_5ap4_n44_k6.json` (0.756s / 1.948s) | **Yes** | PySAT + OR-Tools CP-SAT + `src/verify_5ap4.py` |
| **$h_{5,4}(45) = 7$** | $(45,6)$ UNSAT: CaDiCaL195 7.960s, CP-SAT 19.347s | `results/witness_5ap4_n45_k7.json` (0.447s / 3.918s) | **Yes** | PySAT + OR-Tools CP-SAT + `src/verify_5ap4.py` |

---

## 3. Third-Party Reproduction Guide

### Step 1: Clone and verify all witnesses (Python 3.10+ stdlib only, < 1 second)

```bash
git clone https://github.com/Maxwell-II/erdos-160-a402186.git
cd erdos-160-a402186

# Verify all Erdős #160 / OEIS A402186 witnesses (no dependencies required)
python src/verify.py results/witness_n12_k3.json
python src/verify.py results/witness_n22_k4.json
python src/verify.py results/witness_n35_k5.json
python src/verify.py results/witness_n54_k7.json
python src/verify.py results/witness_n60_k7.json
python src/verify.py results/witness_n65_k7.json

# Verify all h_{5,4}(n) witnesses (no dependencies required)
python src/verify_5ap4.py results/witness_5ap4_n21_k4.json
python src/verify_5ap4.py results/witness_5ap4_n24_k5.json
python src/verify_5ap4.py results/witness_5ap4_n44_k6.json
python src/verify_5ap4.py results/witness_5ap4_n45_k7.json
```

### Step 2: Exhaustively audit both $(54, 6)$ Cube-and-Conquer partitions (~5 seconds, stdlib only)

```bash
python src/audit_cubes.py
```

### Step 3: Re-run SAT/CP-SAT solvers and DRAT proof export (requires `python-sat` and `ortools`)

```bash
pip install python-sat ortools

# Reproduce M(5)=35 (both solvers, ~45 seconds total)
python src/solver_pysat.py --n 35 --k 5 --out results/witness_n35_k5.json
python src/solver_pysat.py --n 36 --k 5
python src/solver_cpsat.py --n 36 --k 5

# Reproduce (54, 6) = UNSAT via both independent Cube-and-Conquer runs (~35 min each on 16 cores)
python src/cnc_pysat.py --n 54 --k 6 --half-width 4 --workers 16 --solver cadical195 --timeout 7000 --out results/cnc_n54_k6_result.json
python src/crosscheck_cnc_n54_k6.py --solver cadical153 --workers 16 --out results/cnc_n54_k6_crosscheck_cadical153.json

# Reproduce (65, 7) = SAT via both solvers (< 10 seconds)
python src/solver_pysat.py --n 65 --k 7 --out results/witness_n65_k7.json
python src/solver_cpsat_linear.py --n 65 --k 7

# Optional: verify exported DRAT proofs with drat-trim
gzip -dk proofs/n36_k5_fullsym.drat.gz
drat-trim proofs/n36_k5_fullsym.cnf proofs/n36_k5_fullsym.drat
```

---

## 4. Repository Structure

- `README.md` — Problem definition, claims, two-halves evidence table, and reproduction guide.
- `SYMMETRY.md` — Human-readable mathematical proof of $S_6 \times \mathbb{Z}_2$ cube-partition soundness.
- `TEACH.md` — Plain-language Chinese walkthrough and FAQ.
- `log.md` — Complete chronological log of all solver runs (`SAT`, `UNSAT`, and `UNKNOWN`).
- `LICENSE` — MIT License.
- `src/` — Strictly separated verifiers (`verify.py`, `verify_5ap4.py`), cube audit (`audit_cubes.py`), proof exporter (`export_proofs.py`), and independent SAT/CP-SAT solvers.
- `proofs/` — Standard DIMACS CNFs, iCNF cube files, DRAT proofs, verbatim CnC run logs, and `SHA256SUMS.txt`.
- `results/` — Verified coloring witnesses and UNSAT summaries (documented in `results/README.md`).
- `drafts/` — Draft submission materials (OEIS A402186 b-file + submission notes, and Erdős Problems #160 comment draft).

## 5. Disclosure

The computational pipeline, solver scripts, and verification tooling were developed and executed with assistance from an AI coding agent; all mathematical claims are backed exclusively by exact SAT/CP-SAT decisions and standalone standard-library verifiers.
