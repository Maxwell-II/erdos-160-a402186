# Symmetry Breaking & Cube Partition Soundness Proof (`SYMMETRY.md`)

This document provides a self-contained mathematical proof that the Cube-and-Conquer (CnC) partitions used to prove $(n=54, k=6) = \text{UNSAT}$ for **Erdős Problem #160 / OEIS A402186** are **100% sound** (i.e., they cannot miss any valid $6$-coloring of $\{1, \dots, 54\}$), and explains what the standalone exhaustive audit (`src/audit_cubes.py`) verifies.

---

## 1. Problem Setup and Symmetry Group

Let $\mathcal{V}(n, k)$ denote the set of all valid $k$-colorings $c: \{1, 2, \dots, n\} \to \{0, 1, \dots, k-1\}$ such that every $4$-term arithmetic progression $(a, a+d, a+2d, a+3d)$ ($a \ge 1, d \ge 1, a + 3d \le n$) satisfies:
$$|\{c(a),\, c(a+d),\, c(a+2d),\, c(a+3d)\}| \ge 3.$$

Two natural symmetry operations act on $\{0, \dots, k-1\}^{\{1, \dots, n\}}$ and preserve $\mathcal{V}(n, k)$:

1. **Color permutation ($\pi \in S_k$):**
   $$(\pi \cdot c)(i) = \pi(c(i)).$$
   Because $\pi$ is a bijection on $\{0, \dots, k-1\}$, for every $4$-AP $(a, a+d, a+2d, a+3d)$,
   $$|\{\pi(c(a)), \pi(c(a+d)), \pi(c(a+2d)), \pi(c(a+3d))\}| = |\{c(a), c(a+d), c(a+2d), c(a+3d)\}|.$$
   Thus $c \in \mathcal{V}(n, k) \iff \pi \cdot c \in \mathcal{V}(n, k)$.

2. **Domain reversal ($\rho \in \mathbb{Z}_2$):**
   $$(\rho \cdot c)(i) = c(n + 1 - i).$$
   The involution $i \mapsto n + 1 - i$ maps $\{1, \dots, n\}$ bijectively onto itself and maps any $4$-AP $(a, a+d, a+2d, a+3d)$ bijectively to the $4$-AP $(n+1-a-3d,\, n+1-a-2d,\, n+1-a-d,\, n+1-a)$ with the exact same set of colors.
   Thus $c \in \mathcal{V}(n, k) \iff \rho \cdot c \in \mathcal{V}(n, k)$.

Moreover, $\pi$ and $\rho$ commute: $(\pi \cdot (\rho \cdot c))(i) = \pi(c(n+1-i)) = (\rho \cdot (\pi \cdot c))(i)$. Hence the direct product $G = S_k \times \mathbb{Z}_2$ (of order $2 \cdot k! = 1440$ for $k = 6$) acts on $\mathcal{V}(n, k)$.

---

## 2. Reversal-Symmetric Split Positions

We choose an ordered tuple of $m = 8$ positions $S = (p_1, p_2, \dots, p_8) \subseteq \{1, \dots, 54\}$ that is **reversal-symmetric** around the midpoint $27.5$, meaning:
$$p_j + p_{9-j} = 55 \qquad \text{for all } j \in \{1, \dots, 8\}.$$

We used two distinct reversal-symmetric splits in our two independent runs:
- **Primary split (`proofs/n54_k6_cubes_pos24_31.icnf`, 580 cubes):**
  $$S_1 = (24, 25, 26, 27, 28, 29, 30, 31).$$
- **Cross-check split (`proofs/n54_k6_cubes_crosscheck_pos23_32.icnf`, 618 cubes):**
  $$S_2 = (23, 25, 26, 27, 28, 29, 30, 32).$$

For any coloring $c$ and any reversal-symmetric $S$, restricting the reversed coloring $\rho \cdot c$ to $S$ simply reverses the $m$-tuple $u = c|_S = (c(p_1), \dots, c(p_m))$:
$$(\rho \cdot c)|_S = \big(c(55 - p_1), \dots, c(55 - p_m)\big) = \big(c(p_m), \dots, c(p_1)\big) = u^{\mathrm{rev}}.$$

---

## 3. Canonical Cube Set and Soundness Proof

### Definition (First-Occurrence Canonicalization)
For any tuple $u = (u_1, \dots, u_m) \in \{0, \dots, k-1\}^m$, define $\mathrm{canon}(u)$ as the unique tuple obtained by relabeling the distinct colors appearing in $u$ to $0, 1, 2, \dots$ in order of their first appearance from left to right.

Two immediate properties hold for all $u \in \{0, \dots, k-1\}^m$:
1. There exists a permutation $\pi \in S_k$ such that $\mathrm{canon}(u) = \pi \cdot u$ (extend the bijection on the colors occurring in $u$ arbitrarily to all of $\{0, \dots, k-1\}$).
2. **Invariance under $S_k$:** For every $\sigma \in S_k$, $\mathrm{canon}(\sigma \cdot u) = \mathrm{canon}(u)$.

### Definition (Cube Set $\mathcal{C}(S, k)$)
Let $\mathcal{A}(S)$ be the set of all $4$-term arithmetic progressions whose four elements all lie inside $S$. Define $\mathcal{C}(S, k)$ as the set of all tuples $t \in \{0, \dots, k-1\}^m$ satisfying all three conditions:
1. $t = \mathrm{canon}(t)$ (first-occurrence canonical);
2. $t \le_{\mathrm{lex}} \mathrm{canon}(t^{\mathrm{rev}})$ (lexicographically no larger than its canonical reversal);
3. For every $4$-AP $(p_{i_1}, p_{i_2}, p_{i_3}, p_{i_4}) \in \mathcal{A}(S)$, $|\{t_{i_1}, t_{i_2}, t_{i_3}, t_{i_4}\}| \ge 3$.

Each $t \in \mathcal{C}(S, k)$ defines a SAT subproblem ("cube") obtained by conjoining the base CNF (`proofs/n54_k6.cnf`) with the $m$ unit assumptions $c(p_j) = t_j$ for $j = 1, \dots, m$.

### Theorem (Soundness for UNSAT)
*If every cube $t \in \mathcal{C}(S, k)$ is unsatisfiable, then $\mathcal{V}(n, k) = \emptyset$.*

### Proof
Suppose for contradiction that there exists a valid coloring $c \in \mathcal{V}(n, k)$. Let $u = c|_S \in \{0, \dots, k-1\}^m$.

1. Since $c \in \mathcal{V}(n, k)$ and every progression in $\mathcal{A}(S)$ is a $4$-AP in $\{1, \dots, n\}$, $u$ satisfies condition (3) on $\mathcal{A}(S)$, and hence so do $\pi \cdot u$ and $\pi \cdot u^{\mathrm{rev}}$ for every $\pi \in S_k$.
2. Let $t_1 = \mathrm{canon}(u)$ and $t_2 = \mathrm{canon}(u^{\mathrm{rev}})$. By property (1), choose $\pi_1, \pi_2 \in S_k$ such that $t_1 = \pi_1 \cdot u$ and $t_2 = \pi_2 \cdot u^{\mathrm{rev}}$.
3. Compute the canonical reversal of $t_1$:
   $$\mathrm{canon}(t_1^{\mathrm{rev}}) = \mathrm{canon}\big((\pi_1 \cdot u)^{\mathrm{rev}}\big) = \mathrm{canon}(\pi_1 \cdot u^{\mathrm{rev}}) = \mathrm{canon}(u^{\mathrm{rev}}) = t_2,$$
   using commutativity of $\pi_1$ with tuple reversal and property (2). Symmetrically, $\mathrm{canon}(t_2^{\mathrm{rev}}) = t_1$.
4. Since lexicographic order $\le_{\mathrm{lex}}$ is total on $\{0, \dots, k-1\}^m$, at least one of the following two cases holds:
   - **Case 1 ($t_1 \le_{\mathrm{lex}} t_2$):** Then $t_1 \le_{\mathrm{lex}} \mathrm{canon}(t_1^{\mathrm{rev}})$, so $t_1 \in \mathcal{C}(S, k)$. Moreover, $c' = \pi_1 \cdot c \in \mathcal{V}(n, k)$ satisfies $c'|_S = \pi_1 \cdot u = t_1$, so cube $t_1$ is **SAT**.
   - **Case 2 ($t_2 <_{\mathrm{lex}} t_1$):** Then $t_2 \le_{\mathrm{lex}} t_1 = \mathrm{canon}(t_2^{\mathrm{rev}})$, so $t_2 \in \mathcal{C}(S, k)$. Moreover, $c'' = \pi_2 \cdot (\rho \cdot c) \in \mathcal{V}(n, k)$ satisfies $c''|_S = \pi_2 \cdot u^{\mathrm{rev}} = t_2$, so cube $t_2$ is **SAT**.

In both cases, some cube in $\mathcal{C}(S, k)$ is satisfiable, contradicting the assumption that all cubes in $\mathcal{C}(S, k)$ are UNSAT. Therefore $\mathcal{V}(n, k) = \emptyset$. $\blacksquare$

*(Note: The base CNF `proofs/n54_k6.cnf` contains **no** additional symmetry-breaking clauses, so there is zero risk of conflicting symmetry-breaking predicates between the cubes and the base formula.)*

---

## 4. What the Exhaustive Coverage Audit (`src/audit_cubes.py`) Checks

Even when the theorem above is valid, a bug in the cube-generation DFS could accidentally omit a valid cube. To eliminate that risk completely, **`src/audit_cubes.py`** does **not** call our cube generators at all. Instead, it:

1. Reads the exported `.icnf` cube files directly (`proofs/n54_k6_cubes_pos24_31.icnf` and `proofs/n54_k6_cubes_crosscheck_pos23_32.icnf`) and decodes the 8 assumption literals back into color tuples.
2. Checks that the split positions satisfy $p_j + p_{9-j} = 55$ and that there are no duplicate cubes.
3. **Exhaustively enumerates all $6^8 = 1,679,616$ tuples** $u \in \{0, 1, 2, 3, 4, 5\}^8$:
   - Filters those $u$ that satisfy all $4$-APs contained in $S$ (`inner_4APs`).
   - Asserts that for **every single valid tuple $u$**, either $\mathrm{canon}(u)$ or $\mathrm{canon}(u^{\mathrm{rev}})$ is present in the loaded `.icnf` cube set.

**Audit results (reproducible in ~5 seconds via `python src/audit_cubes.py`):**
- **Primary split ($S_1 = [24..31]$, 7 inner 4-APs, 580 cubes):** `665,400 / 665,400` valid 8-tuples covered (100%).
- **Cross-check split ($S_2 = [23, 25..30, 32]$, 6 inner 4-APs, 618 cubes):** `713,640 / 713,640` valid 8-tuples covered (100%).

---

## 5. Summary of Verification Boundaries

| Component | How it is checked |
|---|---|
| Base CNF encoding (`proofs/n54_k6.cnf`) | Independently built in two zero-shared-code scripts (`src/cnc_pysat.py` and `src/crosscheck_cnc_n54_k6.py`); pure DIMACS CNF exported for direct inspection. |
| Symmetry breaking & cube completeness | Proved analytically above AND exhaustively verified over all $6^8 = 1,679,616$ tuples directly on the `.icnf` files (`src/audit_cubes.py`). |
| Cube unsatisfiability | All 580 cubes of $S_1$ solved UNSAT by `cadical195` (2201.83s); all 618 cubes of $S_2$ solved UNSAT by `cadical153` (2003.72s). Third parties can also emit and `drat-trim`-verify DRAT proofs per cube from `proofs/n54_k6.cnf` + the `.icnf` files (`src/export_proofs.py --emit-drat-cube <idx>`). |
| Upper-bound colorings (`k=7`, `n=54..65`) | Verified directly from scratch by the 35-line stdlib-only verifier `src/verify.py` (zero solver imports, zero symmetry assumptions). |
