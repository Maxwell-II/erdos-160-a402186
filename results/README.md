# Verified Results & Coloring Witnesses (`results/`)

Every coloring witness below is a concrete integer array checked independently from scratch using only Python's standard library (`src/verify.py` or `src/verify_5ap4.py`, 35 lines each, zero solver imports).

## 1. Erdős Problem #160 / OEIS A402186 ($h(n)$, 4-AP $\ge 3$ colors)

| File | Description | Verifier & Output |
|---|---|---|
| `witness_n12_k3.json` | Valid 3-coloring of $\{1,\dots,12\}$ witnessing $h(12) \le 3$ (reproduces $M(3)=12$). | `src/verify.py`: `PASS: n=12, k=3 (used_colors=3, checked_4APs=18)` |
| `witness_n22_k4.json` | Valid 4-coloring of $\{1,\dots,22\}$ witnessing $h(22) \le 4$ (reproduces $M(4)=22$). | `src/verify.py`: `PASS: n=22, k=4 (used_colors=4, checked_4APs=70)` |
| `witness_n35_k5.json` | Valid 5-coloring of $\{1,\dots,35\}$ witnessing $h(35) \le 5$ (reproduces $M(5)=35$). | `src/verify.py`: `PASS: n=35, k=5 (used_colors=5, checked_4APs=187)` |
| `witness_n54_k7.json` | Valid 7-coloring of $\{1,\dots,54\}$ witnessing $h(54) \le 7$. | `src/verify.py`: `PASS: n=54, k=7 (used_colors=7, checked_4APs=459)` |
| `witness_n60_k7.json` | Valid 7-coloring of $\{1,\dots,60\}$ witnessing $h(60) \le 7$. | `src/verify.py`: `PASS: n=60, k=7 (used_colors=7, checked_4APs=570)` |
| `witness_n65_k7.json` | Valid 7-coloring of $\{1,\dots,65\}$ witnessing $h(65) \le 7$ (combined with $(54,6)$ UNSAT proves $h(54..65)=7$). | `src/verify.py`: `PASS: n=65, k=7 (used_colors=7, checked_4APs=672)` |
| `cnc_n54_k6_result.json` | Primary Cube-and-Conquer UNSAT summary for $(54,6)$: `cadical195`, positions `24..31`, 580/580 UNSAT in 2201.830s. | Cube partition audited by `src/audit_cubes.py` (`665,400/665,400` covered) |
| `cnc_n54_k6_crosscheck_cadical153.json` | Independent cross-check UNSAT summary for $(54,6)$: `cadical153`, positions `[23,25..30,32]`, 618/618 UNSAT in 2003.718s. | Cube partition audited by `src/audit_cubes.py` (`713,640/713,640` covered) |

### Longer colourings (31 December 2026)

Lower bounds on $M(k)$ only. All pass `src/verify.py`. See `README.md`, part A, for the method and the earlier records.

| File | Shows | 4-APs checked |
|---|---|---:|
| `witness_n106_k8.json` | $M(8)\ge106$ | 1,820 |
| `witness_n141_k9.json` | $M(9)\ge141$ | 3,243 |
| `witness_n174_k10.json` | $M(10)\ge174$ | 4,959 |
| `witness_n213_k11.json` | $M(11)\ge213$ (ties Davis) | 7,455 |
| `witness_n247_k12.json` | $M(12)\ge247$ | 10,045 |
| `witness_n297_k13.json` | $M(13)\ge297$ | 14,553 |
| `witness_n345_k14.json` | $M(14)\ge345$ | 19,665 |
| `witness_n399_k15.json` | $M(15)\ge399$ | 26,334 |
| `witness_n453_k16.json` | $M(16)\ge453$ | 33,975 |

## 2. 5-AP / 4-Color Variant ($h_{5,4}(n)$, 5-AP $\ge 4$ colors)

| File | Description | Verifier & Output |
|---|---|---|
| `witness_5ap4_n21_k4.json` | Valid 4-coloring of $\{1,\dots,21\}$ witnessing $h_{5,4}(21) \le 4$ (with $(22,4)$ UNSAT proves $M_{5,4}(4)=21$). | `src/verify_5ap4.py`: `PASS: L=5 r=4 n=21, k=4 (used_colors=4, checked_5APs=45)` |
| `witness_5ap4_n24_k5.json` | Valid 5-coloring of $\{1,\dots,24\}$ witnessing $h_{5,4}(24) \le 5$ (with $(25,5)$ UNSAT proves $M_{5,4}(5)=24$). | `src/verify_5ap4.py`: `PASS: L=5 r=4 n=24, k=5 (used_colors=5, checked_5APs=60)` |
| `witness_5ap4_n44_k6.json` | Valid 6-coloring of $\{1,\dots,44\}$ witnessing $h_{5,4}(44) \le 6$ (with $(45,6)$ UNSAT proves $M_{5,4}(6)=44$). | `src/verify_5ap4.py`: `PASS: L=5 r=4 n=44, k=6 (used_colors=6, checked_5APs=220)` |
| `witness_5ap4_n45_k7.json` | Valid 7-coloring of $\{1,\dots,45\}$ witnessing $h_{5,4}(45) \le 7$ (with $(45,6)$ UNSAT proves $h_{5,4}(45)=7$). | `src/verify_5ap4.py`: `PASS: L=5 r=4 n=45, k=7 (used_colors=7, checked_5APs=231)` |
| `witness_5ap4_n52_k7.json` | Valid 7-coloring of $\{1,\dots,52\}$; with $(53,7)$ UNSAT proves $M_{5,4}(7)=52$. | `src/verify_5ap4.py`: `PASS: L=5 r=4 n=52, k=7 (used_colors=7, checked_5APs=312)` |
| `cnc_5_4_53_7_A.json` | $(53,7)$: 1,098/1,098 cases UNSAT, equal-pairs encoding. | `src/cnc.py` |
| `cnc_5_4_53_7_B.json` | $(53,7)$: 19,837/19,837 cases UNSAT, direct encoding. | `src/cnc.py` |
