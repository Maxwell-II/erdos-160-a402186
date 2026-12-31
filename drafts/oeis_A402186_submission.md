# OEIS A402186 extension: notes (DRAFT, NOT SUBMITTED)

**Correction (31 December 2026).** An earlier version of this file offered `a(54..65) = 7` as 12 new terms of ours. They were already known:

- Scott Schluer, https://github.com/scottschluer/erdos160 (18 October 2026, Zenodo 10.5281/zenodo.23473523): `a(54) >= 7` with checked certificates, and a 7-colouring of `{1..76}`, so `a(54..76) = 7`.
- Arhan Canli, https://github.com/arhancanli/quantavane-erdos-results (November 2026): a 7-colouring of `{1..77}`, so `a(77) = 7`.

If these terms are ever submitted, the credit belongs to Schluer (54..76) and Canli (77). It would be right to let them submit, or to ask them first.

What this repository can add is an independent confirmation of `a(54) >= 7`: two cube-and-conquer SAT runs (580/580 and 618/618 cubes UNSAT) and one exhaustive search without a SAT solver (`src/dfs.c`, 359,102,755 nodes).

`oeis_A402186_bfile.txt` holds `n = 1..65`. It is correct, but its last 12 values are not new.
