#!/usr/bin/env python3
"""Standalone verifier for 5-AP / 4-color variant h_{5,4}(n) of Erdos #160 (stdlib only, <50 lines)."""
import json
import sys


def verify(path: str) -> None:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    n = data["n"]
    k = data["k"]
    c = data["coloring"]
    if not isinstance(n, int) or not isinstance(k, int) or n < 1 or k < 1:
        raise SystemExit("FAIL: invalid n or k")
    if not isinstance(c, list) or len(c) != n:
        raise SystemExit(f"FAIL: expected coloring length {n}, got {len(c) if isinstance(c, list) else type(c)}")
    for idx, col in enumerate(c, start=1):
        if not isinstance(col, int) or isinstance(col, bool) or not (0 <= col < k):
            raise SystemExit(f"FAIL: invalid color {col!r} at position {idx}")
    checked = 0
    for d in range(1, (n - 1) // 4 + 1):
        for a in range(0, n - 4 * d):
            cols = {c[a], c[a + d], c[a + 2 * d], c[a + 3 * d], c[a + 4 * d]}
            checked += 1
            if len(cols) < 4:
                ap = (a + 1, a + d + 1, a + 2 * d + 1, a + 3 * d + 1, a + 4 * d + 1)
                raise SystemExit(f"FAIL: 5-AP {ap} has only {len(cols)} colors: {sorted(cols)}")
    used = len(set(c))
    print(f"PASS: L=5 r=4 n={n}, k={k} (used_colors={used}, checked_5APs={checked})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: python src/verify_5ap4.py <witness.json>")
    verify(sys.argv[1])
