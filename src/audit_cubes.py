#!/usr/bin/env python3
"""
Standalone exhaustive audit of both (n=54, k=6) Cube-and-Conquer partitions.
Checks all 6^8 = 1,679,616 colorings of the 8 chosen positions to prove zero valid
colorings are missed under S_6 (color permutation) x Z_2 (reversal) symmetry.
"""
import itertools
import time
from pathlib import Path


def canon(tup):
    mp = {}
    out = []
    for x in tup:
        if x not in mp:
            mp[x] = len(mp)
        out.append(mp[x])
    return tuple(out)


def load_cubes_from_icnf(path: Path, positions: list[int], k: int) -> list[tuple[int, ...]]:
    cubes = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("a "):
            lits = [int(x) for x in line.split()[1:-1]]
            assert len(lits) == len(positions)
            cols = []
            for pos, lit in zip(positions, lits):
                expected_base = (pos - 1) * k
                col = lit - expected_base - 1
                assert 0 <= col < k, f"Invalid lit {lit} for pos {pos}"
                cols.append(col)
            cubes.append(tuple(cols))
    return cubes


def audit_partition(name: str, icnf_path: Path, positions: list[int], k: int = 6) -> None:
    t0 = time.time()
    # Verify reversal symmetry of positions around 27.5 (for n=54)
    assert all(positions[i] + positions[-1 - i] == 55 for i in range(len(positions))), "Positions not reversal-symmetric"

    cubes = load_cubes_from_icnf(icnf_path, positions, k)
    cube_set = set(cubes)
    assert len(cubes) == len(cube_set), "Duplicate cubes found"

    idx_of = {p: i for i, p in enumerate(positions)}
    inner_aps = [
        (idx_of[a], idx_of[a + d], idx_of[a + 2 * d], idx_of[a + 3 * d])
        for d in range(1, max(positions) - min(positions))
        for a in positions
        if (a + d) in idx_of and (a + 2 * d) in idx_of and (a + 3 * d) in idx_of
    ]

    valid_total = 0
    covered = 0
    for tup in itertools.product(range(k), repeat=len(positions)):
        if all(len({tup[a], tup[b], tup[c], tup[d]}) >= 3 for a, b, c, d in inner_aps):
            valid_total += 1
            if canon(tup) in cube_set or canon(tup[::-1]) in cube_set:
                covered += 1
            else:
                raise SystemExit(f"FAIL [{name}]: uncovered valid tuple {tup}")

    dt = time.time() - t0
    print(
        f"PASS [{name}]: file={icnf_path.name} cubes={len(cubes)} inner_4APs={len(inner_aps)} "
        f"covered={covered}/{valid_total} (of {k}^{len(positions)}={k**len(positions)}) in {dt:.2f}s"
    )


if __name__ == "__main__":
    audit_partition("primary_pos24_31", Path("proofs/n54_k6_cubes_pos24_31.icnf"), [24, 25, 26, 27, 28, 29, 30, 31], 6)
    audit_partition("crosscheck_pos23_32", Path("proofs/n54_k6_cubes_crosscheck_pos23_32.icnf"), [23, 25, 26, 27, 28, 29, 30, 32], 6)
