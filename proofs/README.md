# Independent Proof Artifacts (`proofs/`)

This directory contains self-contained DIMACS CNF formulas, iCNF cube files, DRAT proofs, and complete solver logs so any third party can audit our claims without trusting our solver code.

## Files

| File | Description |
|---|---|
| `n36_k5.cnf` | Pure base DIMACS CNF for $(n=36, k=5)$ (180 vars, 16,236 clauses, no symmetry breaking). |
| `n36_k5_fullsym.cnf` | Symmetry-broken DIMACS CNF for $(n=36, k=5)$ (first-occurrence $S_5$). |
| `n36_k5_fullsym.drat.gz` | Complete DRAT UNSAT proof for `n36_k5_fullsym.cnf` (1,090,813 DRAT steps, CaDiCaL 1.9.5). |
| `n54_k6.cnf` | Pure base DIMACS CNF for $(n=54, k=6)$ (324 vars, 53,190 clauses, no symmetry breaking). |
| `n54_k6_cubes_pos24_31.icnf` | Primary Cube-and-Conquer split: 580 cubes on central positions `24..31` ($S_6 \times \mathbb{Z}_2$ broken). |
| `n54_k6_cubes_crosscheck_pos23_32.icnf` | Independent cross-check split: 618 cubes on positions `[23, 25..30, 32]` ($S_6 \times \mathbb{Z}_2$ broken). |
| `n54_k6_cube579.cnf` | Self-contained CNF for cube #579 of the primary split (`n54_k6.cnf` + 8 unit assumptions). |
| `n54_k6_cube579.drat.gz` | Complete DRAT UNSAT proof for cube #579 (196,601 DRAT steps, CaDiCaL 1.9.5). |
| `n54_k6_cadical195_run.log` | Verbatim solver log of the primary 16-core `cadical195` run (580/580 cubes UNSAT, 2201.830s). |
| `n54_k6_cadical153_crosscheck.log` | Verbatim solver log of the independent 16-core `cadical153` run (618/618 cubes UNSAT, 2003.718s). |
| `n65_k7.cnf` | Pure base DIMACS CNF for $(n=65, k=7)$ (455 vars, 104,918 clauses, no symmetry breaking). |
| `SHA256SUMS.txt` | SHA-256 checksums for all artifacts in this directory. |

## Note on Full Per-Cube DRAT Proofs for $(54, 6)$

Because individual DRAT proofs for harder $(54, 6)$ cubes can reach tens of megabytes (several gigabytes across all 580 cubes), only the full DRAT proof for $(36, 5)$ and a sample cube DRAT proof (`cube579`) are checked into Git. Any third party can emit a DRAT proof for any cube index `i` (`0..579`) directly from `n54_k6.cnf` + `n54_k6_cubes_pos24_31.icnf` using:

```bash
python src/export_proofs.py --skip-default-drat --emit-drat-cube 0
```

and verify any `.drat` file with `drat-trim` (or `cake_lpr`):

```bash
gzip -dk proofs/n36_k5_fullsym.drat.gz
drat-trim proofs/n36_k5_fullsym.cnf proofs/n36_k5_fullsym.drat
```
