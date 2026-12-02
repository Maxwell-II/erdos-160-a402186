#!/usr/bin/env python3
"""
Export standard DIMACS CNF files, iCNF cube files, DRAT proofs, and SHA-256 checksums into proofs/.
Third parties can independently verify every CNF + cube file using any SAT solver (CaDiCaL, Kissat, etc.)
and DRAT proof checker (e.g., drat-trim, cake_lpr) without trusting our solver code.
"""
import argparse
import gzip
import hashlib
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cnc_pysat import build_base_cnf, generate_central_cubes
from crosscheck_cnc_n54_k6 import POSITIONS as XCHECK_POS, make_cubes as make_xcheck_cubes
from solver_pysat import build_cnf as build_sym_cnf
from pysat.solvers import Solver


def write_dimacs(path: Path, num_vars: int, clauses: list[list[int]], header_comments: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for line in header_comments:
            f.write(f"c {line}\n")
        f.write(f"p cnf {num_vars} {len(clauses)}\n")
        for cl in clauses:
            f.write(" ".join(str(lit) for lit in cl) + " 0\n")


def write_icnf_cubes(path: Path, positions: list[int], k: int, cubes: list[tuple[int, ...]], header_comments: list[str]) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for line in header_comments:
            f.write(f"c {line}\n")
        f.write("p inccnf\n")
        for cube in cubes:
            lits = [(positions[j] - 1) * k + cube[j] + 1 for j in range(len(positions))]
            f.write("a " + " ".join(str(x) for x in lits) + " 0\n")


def emit_drat(cnf_clauses: list[list[int]], out_gz: Path, solver_name: str = "cadical195") -> tuple[bool, int, float]:
    t0 = time.time()
    with Solver(name=solver_name, bootstrap_with=cnf_clauses, with_proof=True) as s:
        res = s.solve()
        if res:
            return True, 0, time.time() - t0
        proof = s.get_proof()
    dt = time.time() - t0
    with gzip.open(out_gz, "wt", encoding="utf-8", newline="\n") as f:
        for step in proof:
            f.write(step + "\n")
    return False, len(proof), dt


def write_sha256(proofs_dir: Path) -> None:
    lines = []
    for p in sorted(proofs_dir.iterdir()):
        if p.is_file() and p.name != "SHA256SUMS.txt":
            h = hashlib.sha256(p.read_bytes()).hexdigest()
            lines.append(f"{h}  {p.name}")
    (proofs_dir / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="proofs")
    ap.add_argument("--emit-drat-cube", type=int, default=None, help="Optionally emit DRAT proof for a specific (54,6) cube index (0..579)")
    ap.add_argument("--skip-default-drat", action="store_true")
    args = ap.parse_args()

    out = Path(args.out_dir)
    out.mkdir(parents=True, exist_ok=True)

    # 1. Pure base CNFs (no symmetry breaking) for (36,5), (54,6), (65,7)
    for n, k in [(36, 5), (54, 6), (65, 7)]:
        clauses = build_base_cnf(n, k)
        p = out / f"n{n}_k{k}.cnf"
        write_dimacs(
            p,
            n * k,
            clauses,
            [
                f"Erdos Problem #160 / OEIS A402186 base CNF (no symmetry breaking): n={n}, k={k}",
                f"Variable v(i, c) = (i-1)*{k} + c + 1 for i in 1..{n}, c in 0..{k-1}",
            ],
        )
        print(f"Wrote {p} (vars={n*k}, clauses={len(clauses)})", flush=True)

    # 2. Cube files in standard iCNF format for (54,6) primary split (580 cubes) and cross-check split (618 cubes)
    pos_primary, cubes_primary = generate_central_cubes(54, 6, 4)
    p_icnf1 = out / "n54_k6_cubes_pos24_31.icnf"
    write_icnf_cubes(
        p_icnf1,
        pos_primary,
        6,
        cubes_primary,
        [
            "Erdos #160 / OEIS A402186 (n=54, k=6) primary Cube-and-Conquer split",
            f"Symmetric central positions: {pos_primary} ({len(cubes_primary)} cubes, S_6 x Z_2 broken)",
            "Exhaustive audit: 665,400 / 665,400 valid 8-tuples covered (see SYMMETRY.md & src/audit_cubes.py)",
        ],
    )
    print(f"Wrote {p_icnf1} ({len(cubes_primary)} cubes)", flush=True)

    cubes_xcheck = make_xcheck_cubes(6)
    p_icnf2 = out / "n54_k6_cubes_crosscheck_pos23_32.icnf"
    write_icnf_cubes(
        p_icnf2,
        XCHECK_POS,
        6,
        cubes_xcheck,
        [
            "Erdos #160 / OEIS A402186 (n=54, k=6) independent cross-check Cube-and-Conquer split",
            f"Symmetric positions: {XCHECK_POS} ({len(cubes_xcheck)} cubes, S_6 x Z_2 broken)",
            "Exhaustive audit: 713,640 / 713,640 valid 8-tuples covered (see SYMMETRY.md & src/audit_cubes.py)",
        ],
    )
    print(f"Wrote {p_icnf2} ({len(cubes_xcheck)} cubes)", flush=True)

    # 3. Optional DRAT proofs: (36,5) full symmetry-broken UNSAT + one fast (54,6) sample cube
    if not args.skip_default_drat:
        clauses_36_sym = build_sym_cnf(36, 5, full_sym=True)
        max_v36 = max(abs(l) for cl in clauses_36_sym for l in cl)
        write_dimacs(
            out / "n36_k5_fullsym.cnf",
            max_v36,
            clauses_36_sym,
            ["Erdos #160 / OEIS A402186 (n=36, k=5) with first-occurrence S_5 symmetry breaking"],
        )
        sat, nlines, dt = emit_drat(clauses_36_sym, out / "n36_k5_fullsym.drat.gz", "cadical195")
        assert not sat, "(36,5) must be UNSAT"
        print(f"Wrote proofs/n36_k5_fullsym.drat.gz (UNSAT, {nlines} DRAT steps, {dt:.2f}s)", flush=True)

        # Pick the last cube (index 579, fewest central colors -> fastest UNSAT) as a self-contained DRAT sample
        sample_idx = 579
        base54 = build_base_cnf(54, 6)
        cube_units = [[(pos_primary[j] - 1) * 6 + cubes_primary[sample_idx][j] + 1] for j in range(len(pos_primary))]
        sample_clauses = base54 + cube_units
        write_dimacs(
            out / f"n54_k6_cube{sample_idx}.cnf",
            54 * 6,
            sample_clauses,
            [
                f"Erdos #160 (n=54, k=6) sample cube #{sample_idx} of 580 (positions {pos_primary}, colors {cubes_primary[sample_idx]})",
                "Self-contained CNF = n54_k6.cnf + 8 unit assumptions for independent DRAT checking",
            ],
        )
        sat, nlines, dt = emit_drat(sample_clauses, out / f"n54_k6_cube{sample_idx}.drat.gz", "cadical195")
        assert not sat, f"cube {sample_idx} must be UNSAT"
        print(f"Wrote proofs/n54_k6_cube{sample_idx}.drat.gz (UNSAT, {nlines} DRAT steps, {dt:.2f}s)", flush=True)

    if args.emit_drat_cube is not None:
        idx = args.emit_drat_cube
        base54 = build_base_cnf(54, 6)
        cube_units = [[(pos_primary[j] - 1) * 6 + cubes_primary[idx][j] + 1] for j in range(len(pos_primary))]
        cl = base54 + cube_units
        write_dimacs(out / f"n54_k6_cube{idx}.cnf", 54 * 6, cl, [f"n=54, k=6 cube #{idx}"])
        sat, nlines, dt = emit_drat(cl, out / f"n54_k6_cube{idx}.drat.gz", "cadical195")
        print(f"Cube #{idx}: sat={sat}, drat_steps={nlines}, time={dt:.2f}s", flush=True)

    write_sha256(out)
    print("Updated proofs/SHA256SUMS.txt", flush=True)


if __name__ == "__main__":
    main()
