<sub>🌐 **English** | [Русский](./README.ru.md)</sub>

[Ontology](../README.md) · [Invisible College 2.0: Manifesto & Architecture](../GENESIS.md) · **Mathematical Appendix (Lean 4)** · [Support & Live Interaction](../SUPPORT.md)

# NEOlution — Mathematical Appendix: Machine-Checked Proofs of Cited No-Go Theorems (Lean 4)

This directory contains a zero-dependency **Lean 4** (`v4.36.0`) formalization of the **deductive mathematical and logical no-go premises** cited in [`../README.md`](../README.md) (§§1.1, 2.1, and 4.1): **3 modules, 20 theorems, zero `sorry`, zero custom axioms, zero external packages (no Mathlib)**.

## Epistemic Boundary (What Lean Does — and Intentionally Does Not — Prove)

Formal verification is a precision instrument with strict limits. To avoid *semantic drift* and the common trap of wrapping empirical or philosophical claims inside tautological toy structures, this appendix enforces **two explicit boundaries**:

1. **Verifies Cited Mathematical Premises — Not Interpretive Bridges:**  
   Lean's kernel checks that the cited no-go results in order theory, quantum foundations, and metamathematics hold unconditionally within Lean's core logic. It does **not** prove the philosophical bridge from quantum contextuality or Lawvere–Tarski diagonalization to non-dual ontology.
2. **Intentionally Stops at the Boundary of Formal Syntax (No `Node3` or `Node5`):**  
   Empirical neurobiology, dopamine dynamics, psychology (§1.2, §3), and contemplative practice (§5) are **deliberately omitted** from this Lean package. Encoding empirical hypotheses or first-person experience as synthetic structs would risk circularity (*petitio principii*)—and directly contradict the syntactic limit argued in §4. Lean verifies the exact walls of local-realist and self-closed formal models, and stops where empirical testing and direct first-person inquiry begin.

## Modules & Verified Theorems

| Module | Preprint Section | What Is Machine-Checked |
| :--- | :--- | :--- |
| [`NEOlution/Node1_VolitionalRegress.lean`](./NEOlution/Node1_VolitionalRegress.lean) | §1.1 Volitional Regress | **Explicit deductive premise check (Schopenhauer / Strawson regress):** `schopenhauer_regress_well_founded` (general well-founded causal order) and `schopenhauer_regress_finite_history` (`Nat` corollary). Intentionally minimal: exposes the exact deductive assumptions (`WellFounded lt` and recursive self-authorship) without encoding psychology or neuroscience. |
| [`NEOlution/Node2_QuantumContextuality.lean`](./NEOlution/Node2_QuantumContextuality.lean) | §2.1 Quantum Contextuality & Bell Non-Locality | **1. Complete 3×3 Peres–Mermin Magic Square (4×4 matrices over $\mathbb{Z}[i]$):** constructs the 9 two-qubit Pauli tensor-product operators via explicit Kronecker products and verifies Hermiticity (`peres_mermin_quantum_hermitian`), involutivity $M^2 = I_4$ (`peres_mermin_quantum_involutive`), row/column commutativity (`peres_mermin_quantum_commuting`), all 6 operator products (`peres_mermin_quantum_products`), and classical non-contextual impossibility (`peres_mermin_no_noncontextual_assignment`).<br>**2. Complete Bell–CHSH Inequality & Exact Quantum Violation (over $\mathbb{Q}(\sqrt{2})$):** proves the classical bound $\lvert S \rvert \le 2$ for arbitrary finite weighted ensembles of deterministic local hidden-variable strategies (`chsh_deterministic_bound`, `chsh_ensemble_bound`, `chsh_ensemble_sq_bound`), verifies Hermiticity/involutivity of the 4 optimal CHSH observables and unit normalization of $\lvert \Phi^+ \rangle$ (`chsh_quantum_setup_valid`), computes the exact quantum expectation $\langle \Phi^+ \mid \hat{B}_{\text{CHSH}} \mid \Phi^+ \rangle = 2\sqrt{2}$ (`chsh_quantum_expectation`, `chsh_quantum_expectation_sq`), and proves strict violation of every non-empty LHV ensemble (`chsh_quantum_violates_local_realism`).<br>**3. Quantum Non-Separability (Entanglement):** proves over *any* commutative ring with $c^2 \neq 0$ (in particular any field such as $\mathbb{C}$) that $\lvert \Phi^+ \rangle$ cannot factorize as $\lvert a \rangle \otimes \lvert b \rangle$ (`bell_state_non_separable_general`), plus specialization to the normalized $\lvert \Phi^+ \rangle$ over $\mathbb{Q}(\sqrt{2})$ (`bell_phiPlus_non_separable`). |
| [`NEOlution/Node4_MetaLogicalLimits.lean`](./NEOlution/Node4_MetaLogicalLimits.lean) | §4.1 Self-Referential Limits | **Definable-Class Lawvere Fixed-Point Theorem & Tarski-Style Undefinability (zero axioms):** proves `lawvere_fixed_point_definable` for any restricted predicate class `Definable : (A → B) → Prop` closed under diagonalization (holding even on countable syntax `A`, closing the Cantor cardinality gap), derives classic unrestricted `lawvere_fixed_point`, and proves both Boolean (`no_definable_self_truth_bool`) and constructive propositional (`no_definable_self_truth_prop`) self-truth impossibility. |

## Local Verification (Zero Dependencies)

Requires [Lean 4 / `elan`](https://lean-lang.org/lean4/doc/setup.html) (toolchain pinned in [`lean-toolchain`](./lean-toolchain)):

```bash
cd formal
lake build
```

Trust in the author or AI tooling is not required: every proof compiles directly against Lean 4's kernel with zero `sorry` and zero custom axioms (inspectable via `#print axioms`).
