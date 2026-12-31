# Exact SAT/CP-SAT Computation for Erdős Problem #160 (OEIS A402186)

Verifiable computations for **Erdős Problem #160** ([erdosproblems.com/160](https://www.erdosproblems.com/160)) / **OEIS A402186** ([oeis.org/A402186](https://oeis.org/A402186)). Let $h(n)$ be the least number of colours for $\{1,\dots,n\}$ such that every 4-term arithmetic progression gets at least three colours, and $M(k)=\max\{n : h(n)\le k\}$.

**None of this solves Problem #160.** The problem asks how fast $h(n)$ grows, which no finite computation can settle.

| Part | What it is | Status |
|---|---|---|
| A | Longer explicit colourings: $M(8)\ge106$, $M(9)\ge141$, $M(10)\ge174$, $M(12)\ge247$, $M(13)\ge297$, $M(14)\ge345$, $M(15)\ge399$, $M(16)\ge453$ | longer than any we found published, as of 31 Dec 2026 |
| B | $M_{5,4}(7)=52$ for the 5-term, 4-colour variant, after $21, 24, 44$ for 4, 5, 6 colours | no earlier computation found |
| C | $M(6)=53$, so $h(54)=\dots=h(65)=7$ | **not new.** Independent confirmation of Schluer's October 2026 result |

> **Correction (31 December 2026).** An earlier version of this README called $h(54..65)=7$ and $M(6)=53$ "12 new exact terms". That was wrong. [Scott Schluer](https://github.com/scottschluer/erdos160) had proved $M(6)=53$ with checked certificates on 18 October 2026, and his 76-cell colouring already gave $h(n)=7$ for $54\le n\le76$. Our proof was made separately in December and agrees with his.

## Prior work

- **Scott Schluer**, [scottschluer/erdos160](https://github.com/scottschluer/erdos160) (Oct 2026, Zenodo 10.5281/zenodo.23473523): $M(3..6)=12,22,35,53$ with certificates; $M(7)\ge76$, $M(8)\ge97$.
- **Arhan Canli**, [quantavane-erdos-results](https://github.com/arhancanli/quantavane-erdos-results) (Nov 2026): $M(7)\ge77$, still the best we know.
- **rolottr**, [erdos-160-4ap-coloring-bounds](https://github.com/rolottr/erdos-160-4ap-coloring-bounds) (24 Dec 2026): $M(8)\ge98$, $M(9..12)\ge123,154,186,224$.
- **Cinna Davis**, [solved-conjectures](https://github.com/1337isnot1337/solved-conjectures) (Dec 2026): $M(8)\ge98$, and periodic colourings from power residues giving $M(11)\ge213$, $M(16)\ge339$ and more.
- **Seiichi Manyama**, OEIS A402186 (14 Nov 2026): $h(n)$ for $n\le53$.

## A. Longer colourings

**Method.** Take $m$ odd and colour the circle $\mathbb Z_m$ so that $x, x+d, x+2d, x+3d$ see at least three colours for every $d\not\equiv0$. When $3d\equiv0$ only three positions occur, and all three must differ. Repeating the circle three times then colours $\{1,\dots,3m\}$: steps not divisible by $m$ are fine on the circle, and a step divisible by $m$ needs $3m+1$ cells. Davis used this repetition with power-residue colourings. Here the colouring of the circle is free and found by tabu search (`src/cyc2.c`), or by SAT with an imposed symmetry for $m=71$ (`src/symcyc.py`). A second tabu search (`src/ext.c`) adds cells at the ends, repairing others as it goes.

| $k$ | best found earlier | here | circle $m$ | file |
|---:|---:|---:|---:|---|
| 8 | 98 | **106** | 35, plus 1 cell | `results/witness_n106_k8.json` |
| 9 | 123 | **141** | 47 | `results/witness_n141_k9.json` |
| 10 | 154 | **174** | 55, plus 9 cells | `results/witness_n174_k10.json` |
| 11 | 213 | 213 | 71 | `results/witness_n213_k11.json` (ties Davis) |
| 12 | 224 | **247** | 81, plus 4 cells | `results/witness_n247_k12.json` |
| 13 | none listed | **297** | 97, plus 6 cells | `results/witness_n297_k13.json` |
| 14 | none listed | **345** | 115 | `results/witness_n345_k14.json` |
| 15 | none listed | **399** | 133 | `results/witness_n399_k15.json` |
| 16 | 339 | **453** | 151 | `results/witness_n453_k16.json` |

These are lower bounds on $M(k)$. No upper bounds are claimed for $k\ge7$. Check any of them with `python src/verify.py results/<file>`.

## B. The 5-term variant $h_{5,4}(n)$

Every 5-term progression must get at least four colours. Exact thresholds: $M_{5,4}(4)=21$, $M_{5,4}(5)=24$, $M_{5,4}(6)=44$ (early December), and now **$M_{5,4}(7)=52$**.

- **52 is possible:** `results/witness_5ap4_n52_k7.json`, a circle of 13 repeated four times. Check with `src/verify_5ap4.py`.
- **53 is not:** `src/dfs.c` searches exhaustively without a SAT solver (64,709,484 nodes, no colouring, about two minutes on one core). Two SAT runs with CryptoMiniSat 5.11 (`src/cnc.py`) agree: 1,098/1,098 cases UNSAT with an equal-pairs encoding (block 23..31), and 19,837/19,837 UNSAT with a direct colour-set encoding (block 22..32).

## C. Confirmation of $M(6)=53$

Two cube-and-conquer runs from early December (580/580 and 618/618 cubes UNSAT, see `SYMMETRY.md`, `proofs/` and `log.md`), and one exhaustive run of `src/dfs.c` without a SAT solver (359,102,755 nodes, no colouring of $\{1,\dots,54\}$ with 6 colours, about ten minutes on one core). All three agree with Schluer's certified proof.

## Reproduce

```bash
# check every new colouring (Python standard library only)
for f in results/witness_n{106_k8,141_k9,174_k10,213_k11,247_k12,297_k13,345_k14,399_k15,453_k16}.json; do python3 src/verify.py $f; done
python3 src/verify_5ap4.py results/witness_5ap4_n52_k7.json

# exhaustive searches: about 2 and 10 minutes
gcc -O3 -march=native -o dfs src/dfs.c
./dfs 53 7 5      # 5-term rule, 7 colours: NONE
./dfs 54 6 4      # 4-term rule, 6 colours: NONE

# find a circle of 47 with 9 colours (arguments: m k seconds seed folder)
gcc -O3 -march=native -o cyc2 src/cyc2.c && mkdir -p out && ./cyc2 47 9 300 1 out
```

## Limits

- The no-solution results in B and C rest on programs agreeing with each other. No complete machine-checkable proof certificate is included for $(53,7)$ in B.
- "Best found earlier" comes from a search of the web, OEIS pages and public repositories up to 31 December 2026. Something may have been missed.
- No mathematician has reviewed this repository.

## Disclosure

The code, the searches, the literature check and this text were produced with AI coding agents. Every colouring is checked by standalone verifiers that share no code with the searches.

MIT License. See `TEACH.md` for a plain-language walkthrough in Chinese.
