/-
  NEOlution Mathematical Appendix — Node 1 (§1.1): Well-Founded Volitional Regress
  --------------------------------------------------------------------------------
  Corresponds strictly to the deductive regress premise cited in `README.md` §1.1
  (Schopenhauer, 1839; Galen Strawson's Basic Argument).

  Scope:
  - Proves only the pure order-theoretic implication: if autonomous self-authorship
    requires an antecedent self-authored willing act along a well-founded causal
    order, no act can be self-authored.
  - Empirical neuroscience (Libet, Haynes, Schurger, Sapolsky) and psychological
    hypotheses (Seligman / §1.2) are intentionally NOT encoded here.

  Zero external dependencies; zero `sorry`; zero custom axioms.
-/

namespace NEOlution.Node1

/--
**Schopenhauer's Volitional Regress (General Well-Founded Form).**

"A person can do what they will, but they cannot will what they will."

If a willing act `x` counts as autonomously self-authored (`SelfAuthored x`)
only if it was itself chosen by a strictly antecedent self-authored willing act
`y` (`lt y x`), and the causal relation `lt` is well-founded (admits no infinite
descending chains into the past), then no willing act can be self-authored.

Note: This theorem makes the exact deductive premise explicit—anyone asserting
libertarian self-authorship must reject either `hRegress` (the requirement that
willing one's own will presupposes a prior self-authored will) or `hwf` (causal
well-foundedness).
-/
theorem schopenhauer_regress_well_founded
    {α : Type} {lt : α → α → Prop}
    (hwf : WellFounded lt)
    (SelfAuthored : α → Prop)
    (hRegress : ∀ x, SelfAuthored x → ∃ y, lt y x ∧ SelfAuthored y) :
    ∀ x, ¬ SelfAuthored x := by
  intro x
  induction x using hwf.induction with
  | h a ih =>
    intro hAuth
    obtain ⟨b, hlt, hAuthB⟩ := hRegress a hAuth
    exact ih b hlt hAuthB

/--
**Corollary (Finite Discrete Past History):**
Specialization of `schopenhauer_regress_well_founded` to any finite past history
indexed by `Nat` (e.g., from birth or cosmic origin `t = 0`).
-/
theorem schopenhauer_regress_finite_history
    (SelfAuthored : Nat → Prop)
    (hRegress : ∀ t, SelfAuthored t → ∃ t', t' < t ∧ SelfAuthored t') :
    ∀ t, ¬ SelfAuthored t :=
  schopenhauer_regress_well_founded Nat.lt_wfRel.wf SelfAuthored hRegress

end NEOlution.Node1
