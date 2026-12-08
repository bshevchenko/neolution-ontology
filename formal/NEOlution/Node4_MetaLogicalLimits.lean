/-
  NEOlution Mathematical Appendix — Node 4 (§4.1): Self-Referential Limits
  ------------------------------------------------------------------------
  Corresponds strictly to the abstract metamathematical diagonalization limit
  cited in `README.md` §4.1 (Lawvere, 1969; Tarski, 1933; Gödel, 1931).

  Scope:
  - Proves the restricted **definable-class Lawvere Fixed-Point Theorem**
    (`lawvere_fixed_point_definable`): works even when the syntax `A` is
    countable (e.g., `Nat` or first-order formulas) and `Definable` is a
    restricted subclass of syntactically definable predicates closed under
    diagonalization—closing the cardinality gap between Cantor's theorem and
    Tarski/Gödel-style undefinability.
  - Derives the classical unrestricted Lawvere Fixed-Point Theorem in `Type`
    (`lawvere_fixed_point`) as a 1-line special case.
  - Derives both Boolean (`no_definable_self_truth_bool`) and constructive
    propositional (`no_definable_self_truth_prop`) undefinability corollaries
    with zero axioms.
  - Philosophical arguments about qualia (Chalmers §4.2), TRIZ (§4.3), and
    contemplative practice (§5) are intentionally NOT encoded here.

  Zero external dependencies; zero `sorry`; zero custom axioms.
-/

namespace NEOlution.Node4

/--
A coding map `code : A → (A → B)` **represents** a predicate/function class
`Definable : (A → B) → Prop` if every definable function `g` is named by some
internal code `a : A`.
-/
def Represents {A : Type} {B : Sort u}
    (code : A → (A → B)) (Definable : (A → B) → Prop) : Prop :=
  ∀ g : A → B, Definable g → ∃ a : A, ∀ x : A, code a x = g x

/--
A coding map `code : A → (A → B)` is **point-surjective** if it represents
*every* function `g : A → B` (the unrestricted Lawvere–Cantor case).
-/
def PointSurjective {A : Type} {B : Sort u} (code : A → (A → B)) : Prop :=
  ∀ g : A → B, ∃ a : A, ∀ x : A, code a x = g x

/--
**Definable-Class Lawvere Fixed-Point Theorem (Tarski / Gödel Diagonal Schema):**
Let `Definable : (A → B) → Prop` be any restricted class of definable maps
(e.g., first-order definable or computable predicates over a countable syntax `A`).
If `code` represents every map in `Definable` and `Definable` is closed under
diagonal composition with `f` (`Definable (fun x => f (code x x))`), then `f`
must possess a fixed point `b : B`.

Unlike naive cardinality arguments (Cantor), this theorem applies directly to
countable formal languages where only syntactically definable predicates are
considered.
-/
theorem lawvere_fixed_point_definable {A : Type} {B : Sort u}
    (code : A → (A → B))
    (Definable : (A → B) → Prop)
    (hRepr : Represents code Definable)
    (f : B → B)
    (hDiag : Definable (fun x => f (code x x))) :
    ∃ b : B, f b = b := by
  obtain ⟨a, ha⟩ := hRepr (fun x => f (code x x)) hDiag
  exact ⟨code a a, (ha a).symm⟩

/--
**Lawvere's Fixed-Point Theorem (1969) — Unrestricted Form in `Type`:**
Specialization of `lawvere_fixed_point_definable` to `Definable := fun _ => True`.
-/
theorem lawvere_fixed_point {A : Type} {B : Sort u} (code : A → (A → B))
    (hSurj : PointSurjective code) (f : B → B) :
    ∃ b : B, f b = b :=
  lawvere_fixed_point_definable code (fun _ => True) (fun g _ => hSurj g) f trivial

/--
**Tarski-Style Undefinability (Boolean Definable-Class Form):**
Even on a countable syntax `A`, no coding map `code : A → (A → Bool)` can
represent a class `Definable` of predicates that is closed under diagonal
Boolean negation `fun x => !(code x x)`.
-/
theorem no_definable_self_truth_bool {A : Type}
    (code : A → (A → Bool))
    (Definable : (A → Bool) → Prop)
    (hRepr : Represents code Definable)
    (hDiagNeg : Definable (fun x => !(code x x))) :
    False := by
  obtain ⟨b, hb⟩ :=
    lawvere_fixed_point_definable code Definable hRepr Bool.not hDiagNeg
  cases b <;> cases hb

/--
**Tarski-Style Undefinability (Constructive Propositional Definable-Class Form):**
Even on a countable syntax `A`, no coding map `code : A → (A → Prop)` can
represent a class `Definable` of propositional predicates that is closed under
diagonal logical negation `fun x => ¬ code x x` (zero classical axioms required).
-/
theorem no_definable_self_truth_prop {A : Type}
    (code : A → (A → Prop))
    (Definable : (A → Prop) → Prop)
    (hRepr : Represents code Definable)
    (hDiagNeg : Definable (fun x => ¬ code x x)) :
    False := by
  obtain ⟨p, hp⟩ :=
    lawvere_fixed_point_definable code Definable hRepr Not hDiagNeg
  have hIff : (¬ p) ↔ p := by rw [hp]
  have hNotP : ¬ p := fun h => (hIff.mpr h) h
  exact hNotP (hIff.mp hNotP)

end NEOlution.Node4
