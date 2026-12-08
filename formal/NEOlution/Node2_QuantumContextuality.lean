/-
  NEOlution Mathematical Appendix — Node 2 (§2.1): Quantum Contextuality,
  Bell–CHSH Non-Locality, and Entanglement Non-Separability
  -----------------------------------------------------------------------
  Corresponds strictly to the quantum no-go theorems cited in `README.md` §2.1:
    1. Peres–Mermin Magic Square (Kochen–Specker contextuality):
       - Quantum realization: explicit 9 two-qubit Pauli tensor-product operators
         (4×4 matrices over Gaussian integers ℤ[i]), proving Hermiticity (M† = M),
         involutivity (M² = I₄, eigenvalues ±1), row/column pairwise commutativity,
         and the exact six row/column products (+I₄, +I₄, +I₄, +I₄, +I₄, -I₄).
       - Classical impossibility: no non-contextual assignment in ℤ can satisfy
         those six product constraints simultaneously.
    2. Bell–CHSH Inequality & Exact Quantum Violation:
       - Classical bound: |⟨S⟩| ≤ 2 for arbitrary finite weighted ensembles of
         deterministic local hidden-variable configurations.
       - Quantum violation: exact arithmetic over ℚ(√2) (zero floating point,
         zero division/gcd tricks) verifying Hermiticity and involutivity of the
         four CHSH observables, unit normalization of the Bell state |Φ⁺⟩, exact
         expectation value ⟨Φ⁺|B_CHSH|Φ⁺⟩ = 2√2, and strict violation of the
         classical ensemble bound for every non-empty LHV ensemble.
    3. Quantum Non-Separability (Entanglement):
       - General proof over any commutative ring/semiring (including ℂ) that the
         Bell state |Φ⁺⟩ cannot factorize as a product state |a⟩ ⊗ |b⟩, plus
         specialization to the normalized |Φ⁺⟩ over ℚ(√2).

  Zero external dependencies; zero `sorry`; zero custom axioms.
-/

namespace NEOlution.Node2

/-! ============================================================================
    Part A: Peres–Mermin Magic Square (Complete Quantum + Classical Theorem)
    ============================================================================ -/

/-- Exact Gaussian integers `re + im·i ∈ ℤ[i]`. -/
structure GInt where
  re : Int
  im : Int
  deriving DecidableEq, Repr

namespace GInt

def zero : GInt := ⟨0, 0⟩
def one : GInt := ⟨1, 0⟩
def negOne : GInt := ⟨-1, 0⟩
def i : GInt := ⟨0, 1⟩
def negI : GInt := ⟨0, -1⟩

def add (x y : GInt) : GInt := ⟨x.re + y.re, x.im + y.im⟩
def neg (x : GInt) : GInt := ⟨-x.re, -x.im⟩
def mul (x y : GInt) : GInt := ⟨x.re * y.re - x.im * y.im, x.re * y.im + x.im * y.re⟩
def conj (x : GInt) : GInt := ⟨x.re, -x.im⟩

end GInt

/-- Explicit 2×2 matrix over `ℤ[i]`. -/
structure Mat2G where
  a00 : GInt
  a01 : GInt
  a10 : GInt
  a11 : GInt
  deriving DecidableEq, Repr

namespace Mat2G

def add (A B : Mat2G) : Mat2G :=
  ⟨GInt.add A.a00 B.a00, GInt.add A.a01 B.a01,
   GInt.add A.a10 B.a10, GInt.add A.a11 B.a11⟩

def scale (c : GInt) (A : Mat2G) : Mat2G :=
  ⟨GInt.mul c A.a00, GInt.mul c A.a01,
   GInt.mul c A.a10, GInt.mul c A.a11⟩

def mul (A B : Mat2G) : Mat2G :=
  ⟨GInt.add (GInt.mul A.a00 B.a00) (GInt.mul A.a01 B.a10),
   GInt.add (GInt.mul A.a00 B.a01) (GInt.mul A.a01 B.a11),
   GInt.add (GInt.mul A.a10 B.a00) (GInt.mul A.a11 B.a10),
   GInt.add (GInt.mul A.a10 B.a01) (GInt.mul A.a11 B.a11)⟩

/-- Conjugate transpose (Hermitian adjoint) `A†`. -/
def dagger (A : Mat2G) : Mat2G :=
  ⟨GInt.conj A.a00, GInt.conj A.a10,
   GInt.conj A.a01, GInt.conj A.a11⟩

/-- Single-qubit identity and Pauli matrices `I, X, Y, Z`. -/
def I2 : Mat2G := ⟨GInt.one, GInt.zero, GInt.zero, GInt.one⟩
def X2 : Mat2G := ⟨GInt.zero, GInt.one, GInt.one, GInt.zero⟩
def Y2 : Mat2G := ⟨GInt.zero, GInt.negI, GInt.i, GInt.zero⟩
def Z2 : Mat2G := ⟨GInt.one, GInt.zero, GInt.zero, GInt.negOne⟩

end Mat2G

/-- Explicit 4×4 matrix over `ℤ[i]`, represented as a 2×2 block matrix of 2×2 blocks. -/
structure Mat4G where
  b00 : Mat2G
  b01 : Mat2G
  b10 : Mat2G
  b11 : Mat2G
  deriving DecidableEq, Repr

namespace Mat4G

/-- Block matrix multiplication (identical to standard 4×4 matrix multiplication). -/
def mul (M N : Mat4G) : Mat4G :=
  ⟨Mat2G.add (Mat2G.mul M.b00 N.b00) (Mat2G.mul M.b01 N.b10),
   Mat2G.add (Mat2G.mul M.b00 N.b01) (Mat2G.mul M.b01 N.b11),
   Mat2G.add (Mat2G.mul M.b10 N.b00) (Mat2G.mul M.b11 N.b10),
   Mat2G.add (Mat2G.mul M.b10 N.b01) (Mat2G.mul M.b11 N.b11)⟩

/-- Conjugate transpose (Hermitian adjoint) `M†`. -/
def dagger (M : Mat4G) : Mat4G :=
  ⟨Mat2G.dagger M.b00, Mat2G.dagger M.b10,
   Mat2G.dagger M.b01, Mat2G.dagger M.b11⟩

/-- Kronecker (tensor) product `A ⊗ B` of two single-qubit operators. -/
def kron (A B : Mat2G) : Mat4G :=
  ⟨Mat2G.scale A.a00 B, Mat2G.scale A.a01 B,
   Mat2G.scale A.a10 B, Mat2G.scale A.a11 B⟩

def I4 : Mat4G := kron Mat2G.I2 Mat2G.I2
def negI4 : Mat4G := kron (Mat2G.scale GInt.negOne Mat2G.I2) Mat2G.I2

abbrev Commutes (M N : Mat4G) : Prop := mul M N = mul N M

end Mat4G

/-- The 9 two-qubit observables of the Peres–Mermin Magic Square (1990). -/
def pm11 : Mat4G := Mat4G.kron Mat2G.X2 Mat2G.I2
def pm12 : Mat4G := Mat4G.kron Mat2G.I2 Mat2G.X2
def pm13 : Mat4G := Mat4G.kron Mat2G.X2 Mat2G.X2

def pm21 : Mat4G := Mat4G.kron Mat2G.I2 Mat2G.Z2
def pm22 : Mat4G := Mat4G.kron Mat2G.Z2 Mat2G.I2
def pm23 : Mat4G := Mat4G.kron Mat2G.Z2 Mat2G.Z2

def pm31 : Mat4G := Mat4G.kron Mat2G.X2 Mat2G.Z2
def pm32 : Mat4G := Mat4G.kron Mat2G.Z2 Mat2G.X2
def pm33 : Mat4G := Mat4G.kron Mat2G.Y2 Mat2G.Y2

/--
**Peres–Mermin Quantum Observables Are Hermitian (`M† = M`):**
Every entry in the 3×3 magic square is a genuine Hermitian two-qubit observable.
-/
theorem peres_mermin_quantum_hermitian :
    Mat4G.dagger pm11 = pm11 ∧ Mat4G.dagger pm12 = pm12 ∧ Mat4G.dagger pm13 = pm13 ∧
    Mat4G.dagger pm21 = pm21 ∧ Mat4G.dagger pm22 = pm22 ∧ Mat4G.dagger pm23 = pm23 ∧
    Mat4G.dagger pm31 = pm31 ∧ Mat4G.dagger pm32 = pm32 ∧ Mat4G.dagger pm33 = pm33 :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/--
**Peres–Mermin Quantum Observables Are Involutive (`M² = I₄`):**
Every entry squares to `I₄`, so every measurement outcome lies in `{-1, +1}`.
-/
theorem peres_mermin_quantum_involutive :
    Mat4G.mul pm11 pm11 = Mat4G.I4 ∧ Mat4G.mul pm12 pm12 = Mat4G.I4 ∧ Mat4G.mul pm13 pm13 = Mat4G.I4 ∧
    Mat4G.mul pm21 pm21 = Mat4G.I4 ∧ Mat4G.mul pm22 pm22 = Mat4G.I4 ∧ Mat4G.mul pm23 pm23 = Mat4G.I4 ∧
    Mat4G.mul pm31 pm31 = Mat4G.I4 ∧ Mat4G.mul pm32 pm32 = Mat4G.I4 ∧ Mat4G.mul pm33 pm33 = Mat4G.I4 :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/--
**Peres–Mermin Row & Column Commutativity:**
Every row and every column forms a mutually commuting (co-measurable) quantum context.
-/
theorem peres_mermin_quantum_commuting :
    -- Row 1
    Mat4G.Commutes pm11 pm12 ∧ Mat4G.Commutes pm11 pm13 ∧ Mat4G.Commutes pm12 pm13 ∧
    -- Row 2
    Mat4G.Commutes pm21 pm22 ∧ Mat4G.Commutes pm21 pm23 ∧ Mat4G.Commutes pm22 pm23 ∧
    -- Row 3
    Mat4G.Commutes pm31 pm32 ∧ Mat4G.Commutes pm31 pm33 ∧ Mat4G.Commutes pm32 pm33 ∧
    -- Column 1
    Mat4G.Commutes pm11 pm21 ∧ Mat4G.Commutes pm11 pm31 ∧ Mat4G.Commutes pm21 pm31 ∧
    -- Column 2
    Mat4G.Commutes pm12 pm22 ∧ Mat4G.Commutes pm12 pm32 ∧ Mat4G.Commutes pm22 pm32 ∧
    -- Column 3
    Mat4G.Commutes pm13 pm23 ∧ Mat4G.Commutes pm13 pm33 ∧ Mat4G.Commutes pm23 pm33 :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl, rfl⟩

/--
**Peres–Mermin Quantum Operator Products:**
In two-qubit quantum mechanics, the three row products and first two column
products all equal `+I₄`, whereas the third column product equals `-I₄`.
-/
theorem peres_mermin_quantum_products :
    Mat4G.mul (Mat4G.mul pm11 pm12) pm13 = Mat4G.I4 ∧
    Mat4G.mul (Mat4G.mul pm21 pm22) pm23 = Mat4G.I4 ∧
    Mat4G.mul (Mat4G.mul pm31 pm32) pm33 = Mat4G.I4 ∧
    Mat4G.mul (Mat4G.mul pm11 pm21) pm31 = Mat4G.I4 ∧
    Mat4G.mul (Mat4G.mul pm12 pm22) pm32 = Mat4G.I4 ∧
    Mat4G.mul (Mat4G.mul pm13 pm23) pm33 = Mat4G.negI4 :=
  ⟨rfl, rfl, rfl, rfl, rfl, rfl⟩

/--
**Peres–Mermin Classical Impossibility (Kochen–Specker Contextuality):**
No pre-existing, context-independent value assignment `v_ij : Int` can satisfy
the six row/column product constraints realized by quantum mechanics in
`peres_mermin_quantum_products`.
-/
theorem peres_mermin_no_noncontextual_assignment
    (v11 v12 v13 v21 v22 v23 v31 v32 v33 : Int)
    (hRow1 : v11 * v12 * v13 = 1)
    (hRow2 : v21 * v22 * v23 = 1)
    (hRow3 : v31 * v32 * v33 = 1)
    (hCol1 : v11 * v21 * v31 = 1)
    (hCol2 : v12 * v22 * v32 = 1)
    (hCol3 : v13 * v23 * v33 = -1) :
    False := by
  have hRows : (v11 * v12 * v13) * (v21 * v22 * v23) * (v31 * v32 * v33) = 1 := by
    rw [hRow1, hRow2, hRow3]
    decide
  have hCols : (v11 * v21 * v31) * (v12 * v22 * v32) * (v13 * v23 * v33) = -1 := by
    rw [hCol1, hCol2, hCol3]
    decide
  have hPerm :
      (v11 * v12 * v13) * (v21 * v22 * v23) * (v31 * v32 * v33) =
      (v11 * v21 * v31) * (v12 * v22 * v32) * (v13 * v23 * v33) := by
    ac_rfl
  rw [hPerm, hCols] at hRows
  exact absurd hRows (by decide)


/-! ============================================================================
    Part B: Bell–CHSH Inequality & Exact Quantum Violation (2√2 > 2)
    ============================================================================ -/

/-- Predicate asserting a binary measurement outcome in `{-1, +1}`. -/
def IsPM (x : Int) : Prop := x = 1 ∨ x = -1

/-- The CHSH correlation polynomial for a local hidden-variable assignment. -/
def chsh (a0 a1 b0 b1 : Int) : Int :=
  a0 * b0 + a0 * b1 + a1 * b0 - a1 * b1

/--
**Bell–CHSH Deterministic Bound:**
For any local deterministic assignment `a0, a1, b0, b1 ∈ {-1, +1}`,
`-2 ≤ S ≤ 2`.
-/
theorem chsh_deterministic_bound (a0 a1 b0 b1 : Int)
    (ha0 : IsPM a0) (ha1 : IsPM a1) (hb0 : IsPM b0) (hb1 : IsPM b1) :
    -2 ≤ chsh a0 a1 b0 b1 ∧ chsh a0 a1 b0 b1 ≤ 2 := by
  rcases ha0 with rfl | rfl <;>
  rcases ha1 with rfl | rfl <;>
  rcases hb0 with rfl | rfl <;>
  rcases hb1 with rfl | rfl <;>
  decide

/--
A single weighted configuration in a finite mixture of deterministic local
hidden-variable strategies (equivalent to factorizable stochastic LHV models
by Fine's theorem).
-/
structure LocalHiddenConfig where
  weight : Nat
  a0 : Int
  a1 : Int
  b0 : Int
  b1 : Int
  ha0 : IsPM a0
  ha1 : IsPM a1
  hb0 : IsPM b0
  hb1 : IsPM b1

/-- Total non-negative weight `W = ∑ w_i` of a finite LHV ensemble. -/
def totalWeight : List LocalHiddenConfig → Int
  | [] => 0
  | c :: cs => (c.weight : Int) + totalWeight cs

/-- Weighted CHSH numerator `∑ w_i · S_i` across a finite LHV ensemble. -/
def weightedCHSH : List LocalHiddenConfig → Int
  | [] => 0
  | c :: cs => (c.weight : Int) * chsh c.a0 c.a1 c.b0 c.b1 + weightedCHSH cs

/--
**Bell–CHSH Ensemble Bound (Finite Probabilistic Local Realism):**
For any finite probability distribution (non-negative weights `w_i`) over
deterministic local hidden-variable states, `-2W ≤ ∑ w_i·S_i ≤ 2W`.
-/
theorem chsh_ensemble_bound (ens : List LocalHiddenConfig) :
    -2 * totalWeight ens ≤ weightedCHSH ens ∧
    weightedCHSH ens ≤ 2 * totalWeight ens := by
  induction ens with
  | nil =>
    simp [totalWeight, weightedCHSH]
  | cons c cs ih =>
    have hBound := chsh_deterministic_bound c.a0 c.a1 c.b0 c.b1 c.ha0 c.ha1 c.hb0 c.hb1
    have hLow : -2 * (c.weight : Int) ≤ (c.weight : Int) * chsh c.a0 c.a1 c.b0 c.b1 := by
      have h1 : (0 : Int) ≤ (c.weight : Int) := Int.natCast_nonneg c.weight
      have h2 : (0 : Int) ≤ chsh c.a0 c.a1 c.b0 c.b1 - (-2) := by omega
      have hMul := Int.mul_nonneg h1 h2
      have hExpand : (c.weight : Int) * (chsh c.a0 c.a1 c.b0 c.b1 - (-2)) =
          (c.weight : Int) * chsh c.a0 c.a1 c.b0 c.b1 - (-2 * (c.weight : Int)) := by
        rw [Int.mul_sub]
        have hComm : (c.weight : Int) * (-2) = -2 * (c.weight : Int) := Int.mul_comm _ _
        rw [hComm]
      omega
    have hHigh : (c.weight : Int) * chsh c.a0 c.a1 c.b0 c.b1 ≤ 2 * (c.weight : Int) := by
      have h1 : (0 : Int) ≤ (c.weight : Int) := Int.natCast_nonneg c.weight
      have h2 : (0 : Int) ≤ 2 - chsh c.a0 c.a1 c.b0 c.b1 := by omega
      have hMul := Int.mul_nonneg h1 h2
      have hExpand : (c.weight : Int) * (2 - chsh c.a0 c.a1 c.b0 c.b1) =
          2 * (c.weight : Int) - (c.weight : Int) * chsh c.a0 c.a1 c.b0 c.b1 := by
        rw [Int.mul_sub]
        have hComm : (c.weight : Int) * 2 = 2 * (c.weight : Int) := Int.mul_comm _ _
        rw [hComm]
      omega
    simp only [totalWeight, weightedCHSH]
    omega

/--
**Squared Classical CHSH Bound:**
From `-2W ≤ S ≤ 2W` it follows algebraically that `S² ≤ 4W²`.
-/
theorem chsh_ensemble_sq_bound (ens : List LocalHiddenConfig) :
    weightedCHSH ens * weightedCHSH ens ≤ 4 * (totalWeight ens * totalWeight ens) := by
  have ⟨hLow, hHigh⟩ := chsh_ensemble_bound ens
  let S := weightedCHSH ens
  let W := totalWeight ens
  have h1 : 0 ≤ 2 * W - S := by omega
  have h2 : 0 ≤ 2 * W + S := by omega
  have hProd : 0 ≤ (2 * W - S) * (2 * W + S) := Int.mul_nonneg h1 h2
  have hId : (2 * W - S) * (2 * W + S) = 4 * (W * W) - S * S := by
    rw [Int.sub_mul, Int.mul_add, Int.mul_add]
    have hCross : (2 * W) * S = S * (2 * W) := Int.mul_comm _ _
    have hLead : (2 * W) * (2 * W) = 4 * (W * W) := by
      rw [Int.mul_assoc, Int.mul_left_comm W 2 W, ← Int.mul_assoc]
      rfl
    omega
  dsimp only [S, W] at hProd hId
  omega


/-! ### Exact Rational Arithmetic over `ℚ(√2)` (Zero Division, Zero Floats) -/

/--
Exact element `(a + b√2) / den ∈ ℚ(√2)` with positive denominator `den > 0`.
Uses pure cross-multiplication for equality (`equiv`)—zero division or `gcd`.
-/
structure QSqrt2 where
  a : Int
  b : Int
  den : Nat
  denPos : 0 < den := by decide
  deriving DecidableEq, Repr

namespace QSqrt2

def zero : QSqrt2 := ⟨0, 0, 1, by decide⟩
def one : QSqrt2 := ⟨1, 0, 1, by decide⟩
def negOne : QSqrt2 := ⟨-1, 0, 1, by decide⟩
/-- `1/√2 = √2/2 = (0 + 1·√2) / 2`. -/
def invSqrt2 : QSqrt2 := ⟨0, 1, 2, by decide⟩
def negInvSqrt2 : QSqrt2 := ⟨0, -1, 2, by decide⟩
/-- `2√2 = (0 + 2·√2) / 1`. -/
def twoSqrt2 : QSqrt2 := ⟨0, 2, 1, by decide⟩
def eight : QSqrt2 := ⟨8, 0, 1, by decide⟩

/-- Exact fraction equivalence in `ℚ(√2)` via cross-multiplication. -/
def Equiv (x y : QSqrt2) : Prop :=
  x.a * (y.den : Int) = y.a * (x.den : Int) ∧
  x.b * (y.den : Int) = y.b * (x.den : Int)

instance (x y : QSqrt2) : Decidable (Equiv x y) :=
  inferInstanceAs (Decidable (_ ∧ _))

def neg (x : QSqrt2) : QSqrt2 := ⟨-x.a, -x.b, x.den, x.denPos⟩

def add (x y : QSqrt2) : QSqrt2 :=
  if x.den = y.den then
    ⟨x.a + y.a, x.b + y.b, x.den, x.denPos⟩
  else
    ⟨x.a * (y.den : Int) + y.a * (x.den : Int),
     x.b * (y.den : Int) + y.b * (x.den : Int),
     x.den * y.den,
     Nat.mul_pos x.denPos y.denPos⟩

def sub (x y : QSqrt2) : QSqrt2 := add x (neg y)

def mul (x y : QSqrt2) : QSqrt2 :=
  ⟨x.a * y.a + 2 * x.b * y.b,
   x.a * y.b + x.b * y.a,
   x.den * y.den,
   Nat.mul_pos x.denPos y.denPos⟩

end QSqrt2

/-- Explicit 2×2 real matrix over `ℚ(√2)`. -/
structure Mat2Q where
  a00 : QSqrt2
  a01 : QSqrt2
  a10 : QSqrt2
  a11 : QSqrt2
  deriving DecidableEq, Repr

namespace Mat2Q

def Equiv (A B : Mat2Q) : Prop :=
  QSqrt2.Equiv A.a00 B.a00 ∧ QSqrt2.Equiv A.a01 B.a01 ∧
  QSqrt2.Equiv A.a10 B.a10 ∧ QSqrt2.Equiv A.a11 B.a11

instance (A B : Mat2Q) : Decidable (Equiv A B) :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _))

def add (A B : Mat2Q) : Mat2Q :=
  ⟨QSqrt2.add A.a00 B.a00, QSqrt2.add A.a01 B.a01,
   QSqrt2.add A.a10 B.a10, QSqrt2.add A.a11 B.a11⟩

def sub (A B : Mat2Q) : Mat2Q :=
  ⟨QSqrt2.sub A.a00 B.a00, QSqrt2.sub A.a01 B.a01,
   QSqrt2.sub A.a10 B.a10, QSqrt2.sub A.a11 B.a11⟩

def scale (c : QSqrt2) (A : Mat2Q) : Mat2Q :=
  ⟨QSqrt2.mul c A.a00, QSqrt2.mul c A.a01,
   QSqrt2.mul c A.a10, QSqrt2.mul c A.a11⟩

def mul (A B : Mat2Q) : Mat2Q :=
  ⟨QSqrt2.add (QSqrt2.mul A.a00 B.a00) (QSqrt2.mul A.a01 B.a10),
   QSqrt2.add (QSqrt2.mul A.a00 B.a01) (QSqrt2.mul A.a01 B.a11),
   QSqrt2.add (QSqrt2.mul A.a10 B.a00) (QSqrt2.mul A.a11 B.a10),
   QSqrt2.add (QSqrt2.mul A.a10 B.a01) (QSqrt2.mul A.a11 B.a11)⟩

def transpose (A : Mat2Q) : Mat2Q :=
  ⟨A.a00, A.a10, A.a01, A.a11⟩

def I2 : Mat2Q := ⟨QSqrt2.one, QSqrt2.zero, QSqrt2.zero, QSqrt2.one⟩

end Mat2Q

/-- Explicit 4×4 real matrix over `ℚ(√2)` in 2×2 block form. -/
structure Mat4Q where
  b00 : Mat2Q
  b01 : Mat2Q
  b10 : Mat2Q
  b11 : Mat2Q
  deriving DecidableEq, Repr

namespace Mat4Q

def add (M N : Mat4Q) : Mat4Q :=
  ⟨Mat2Q.add M.b00 N.b00, Mat2Q.add M.b01 N.b01,
   Mat2Q.add M.b10 N.b10, Mat2Q.add M.b11 N.b11⟩

def sub (M N : Mat4Q) : Mat4Q :=
  ⟨Mat2Q.sub M.b00 N.b00, Mat2Q.sub M.b01 N.b01,
   Mat2Q.sub M.b10 N.b10, Mat2Q.sub M.b11 N.b11⟩

def kron (A B : Mat2Q) : Mat4Q :=
  ⟨Mat2Q.scale A.a00 B, Mat2Q.scale A.a01 B,
   Mat2Q.scale A.a10 B, Mat2Q.scale A.a11 B⟩

end Mat4Q

/-- Two-qubit real state vector in `ℚ(√2)⁴`. -/
structure Vec4Q where
  v0 : QSqrt2
  v1 : QSqrt2
  v2 : QSqrt2
  v3 : QSqrt2
  deriving DecidableEq, Repr

/-- Action of a 4×4 block matrix `M` on a 4-component state vector `v`. -/
def mat4QMulVec (M : Mat4Q) (v : Vec4Q) : Vec4Q :=
  let sum4 (x0 x1 x2 x3 : QSqrt2) : QSqrt2 :=
    QSqrt2.add (QSqrt2.add x0 x1) (QSqrt2.add x2 x3)
  ⟨sum4 (QSqrt2.mul M.b00.a00 v.v0) (QSqrt2.mul M.b00.a01 v.v1)
        (QSqrt2.mul M.b01.a00 v.v2) (QSqrt2.mul M.b01.a01 v.v3),
   sum4 (QSqrt2.mul M.b00.a10 v.v0) (QSqrt2.mul M.b00.a11 v.v1)
        (QSqrt2.mul M.b01.a10 v.v2) (QSqrt2.mul M.b01.a11 v.v3),
   sum4 (QSqrt2.mul M.b10.a00 v.v0) (QSqrt2.mul M.b10.a01 v.v1)
        (QSqrt2.mul M.b11.a00 v.v2) (QSqrt2.mul M.b11.a01 v.v3),
   sum4 (QSqrt2.mul M.b10.a10 v.v0) (QSqrt2.mul M.b10.a11 v.v1)
        (QSqrt2.mul M.b11.a10 v.v2) (QSqrt2.mul M.b11.a11 v.v3)⟩

/-- Real inner product `⟨u|v⟩` on `ℚ(√2)⁴`. -/
def innerQ (u v : Vec4Q) : QSqrt2 :=
  QSqrt2.add
    (QSqrt2.add (QSqrt2.mul u.v0 v.v0) (QSqrt2.mul u.v1 v.v1))
    (QSqrt2.add (QSqrt2.mul u.v2 v.v2) (QSqrt2.mul u.v3 v.v3))

/-- Quantum expectation value `⟨ψ|M|ψ⟩`. -/
def expectationQ (ψ : Vec4Q) (M : Mat4Q) : QSqrt2 :=
  innerQ ψ (mat4QMulVec M ψ)

/-- Optimal CHSH measurement observables: `A₀ = Z`, `A₁ = X`,
    `B₀ = (Z + X)/√2`, `B₁ = (Z - X)/√2`. -/
def chshA0 : Mat2Q := ⟨QSqrt2.one, QSqrt2.zero, QSqrt2.zero, QSqrt2.negOne⟩
def chshA1 : Mat2Q := ⟨QSqrt2.zero, QSqrt2.one, QSqrt2.one, QSqrt2.zero⟩
def chshB0 : Mat2Q := ⟨QSqrt2.invSqrt2, QSqrt2.invSqrt2, QSqrt2.invSqrt2, QSqrt2.negInvSqrt2⟩
def chshB1 : Mat2Q := ⟨QSqrt2.invSqrt2, QSqrt2.negInvSqrt2, QSqrt2.negInvSqrt2, QSqrt2.negInvSqrt2⟩

/-- Maximally entangled Bell state `|Φ⁺⟩ = (|00⟩ + |11⟩) / √2`. -/
def bellPhiPlus : Vec4Q :=
  ⟨QSqrt2.invSqrt2, QSqrt2.zero, QSqrt2.zero, QSqrt2.invSqrt2⟩

/-- The 4×4 Bell–CHSH operator `B_CHSH = A₀⊗B₀ + A₀⊗B₁ + A₁⊗B₀ - A₁⊗B₁`. -/
def chshBellOp : Mat4Q :=
  Mat4Q.sub
    (Mat4Q.add
      (Mat4Q.add (Mat4Q.kron chshA0 chshB0) (Mat4Q.kron chshA0 chshB1))
      (Mat4Q.kron chshA1 chshB0))
    (Mat4Q.kron chshA1 chshB1)

/--
**Validity of the Quantum CHSH Setup:**
All four single-qubit observables are real Hermitian (`Mᵀ = M`) and involutive
(`M² = I₂`, eigenvalues `±1`), and the Bell state `|Φ⁺⟩` is unit-normalized
(`⟨Φ⁺|Φ⁺⟩ = 1`).
-/
theorem chsh_quantum_setup_valid :
    Mat2Q.Equiv (Mat2Q.transpose chshA0) chshA0 ∧
    Mat2Q.Equiv (Mat2Q.transpose chshA1) chshA1 ∧
    Mat2Q.Equiv (Mat2Q.transpose chshB0) chshB0 ∧
    Mat2Q.Equiv (Mat2Q.transpose chshB1) chshB1 ∧
    Mat2Q.Equiv (Mat2Q.mul chshA0 chshA0) Mat2Q.I2 ∧
    Mat2Q.Equiv (Mat2Q.mul chshA1 chshA1) Mat2Q.I2 ∧
    Mat2Q.Equiv (Mat2Q.mul chshB0 chshB0) Mat2Q.I2 ∧
    Mat2Q.Equiv (Mat2Q.mul chshB1 chshB1) Mat2Q.I2 ∧
    QSqrt2.Equiv (innerQ bellPhiPlus bellPhiPlus) QSqrt2.one := by
  decide

/--
**Exact Quantum CHSH Expectation Value (Tsirelson Value `2√2`):**
Directly computing `⟨Φ⁺ | A₀⊗B₀ + A₀⊗B₁ + A₁⊗B₀ - A₁⊗B₁ | Φ⁺⟩` in exact `ℚ(√2)`
arithmetic yields `2√2`.
-/
theorem chsh_quantum_expectation :
    QSqrt2.Equiv (expectationQ bellPhiPlus chshBellOp) QSqrt2.twoSqrt2 := by
  decide

/--
**Exact Squared Quantum Expectation Value:**
`(⟨Φ⁺ | B_CHSH | Φ⁺⟩)² = (2√2)² = 8`.
-/
theorem chsh_quantum_expectation_sq :
    let sQM := expectationQ bellPhiPlus chshBellOp
    QSqrt2.Equiv (QSqrt2.mul sQM sQM) QSqrt2.eight := by
  decide

/--
**Bell–CHSH Theorem (Quantum Mechanics Strictly Violates Every Local-Realist Ensemble):**
For *every* finite local hidden-variable ensemble `ens` with positive total weight
`W = totalWeight ens > 0`, the squared classical CHSH expectation `(S_LHV / W)²`
is strictly less than the squared quantum expectation `⟨Φ⁺ | B_CHSH | Φ⁺⟩² = 8`,
stated denominator-free directly in terms of `sQM = expectationQ bellPhiPlus chshBellOp`:
`S_LHV² · den(sQM²) < num(sQM²) · W²` (with zero irrational part `b(sQM²) = 0`).
-/
theorem chsh_quantum_violates_local_realism
    (ens : List LocalHiddenConfig)
    (hPos : 0 < totalWeight ens) :
    let sQM := expectationQ bellPhiPlus chshBellOp
    let sqQM := QSqrt2.mul sQM sQM
    sqQM.b = 0 ∧
    (weightedCHSH ens * weightedCHSH ens) * (sqQM.den : Int) <
      sqQM.a * (totalWeight ens * totalWeight ens) := by
  intro sQM sqQM
  have hClass := chsh_ensemble_sq_bound ens
  have hSqEq : QSqrt2.Equiv sqQM QSqrt2.eight := chsh_quantum_expectation_sq
  have hB : sqQM.b = 0 := by
    have hb := hSqEq.2
    simp only [QSqrt2.eight] at hb
    omega
  have hA : sqQM.a = 8 * (sqQM.den : Int) := by
    have ha := hSqEq.1
    simp only [QSqrt2.eight] at ha
    omega
  have hDenPos : (0 : Int) < (sqQM.den : Int) := Int.natCast_pos.mpr sqQM.denPos
  have hW2Pos : (0 : Int) < totalWeight ens * totalWeight ens :=
    Int.mul_pos hPos hPos
  constructor
  · exact hB
  · rw [hA]
    have hMulLe :
        (weightedCHSH ens * weightedCHSH ens) * (sqQM.den : Int) ≤
        (4 * (totalWeight ens * totalWeight ens)) * (sqQM.den : Int) :=
      Int.mul_le_mul_of_nonneg_right hClass (Int.le_of_lt hDenPos)
    have hGap :
        (4 * (totalWeight ens * totalWeight ens)) * (sqQM.den : Int) <
        (8 * (sqQM.den : Int)) * (totalWeight ens * totalWeight ens) := by
      have h1 :
          (4 * (totalWeight ens * totalWeight ens)) * (sqQM.den : Int) =
          4 * ((totalWeight ens * totalWeight ens) * (sqQM.den : Int)) := by
        rw [Int.mul_assoc]
      have h2 :
          (8 * (sqQM.den : Int)) * (totalWeight ens * totalWeight ens) =
          8 * ((totalWeight ens * totalWeight ens) * (sqQM.den : Int)) := by
        rw [Int.mul_assoc, Int.mul_comm (sqQM.den : Int) (totalWeight ens * totalWeight ens)]
      have hPosProd : (0 : Int) < (totalWeight ens * totalWeight ens) * (sqQM.den : Int) :=
        Int.mul_pos hW2Pos hDenPos
      omega
    exact Int.lt_of_le_of_lt hMulLe hGap


/-! ============================================================================
    Part C: Quantum Non-Separability (Entanglement of the Bell State |Φ⁺⟩)
    ============================================================================ -/

/--
**General Entanglement / Non-Separability Theorem (Over Any Commutative Ring, incl. `ℂ`):**
For *any* commutative associative scalar structure `R` (in particular `ℂ`, `ℝ`,
`ℚ(√2)`, `ℤ[i]`) and any amplitude `c : R` with `c · c ≠ 0` (e.g. `c = 1/√2`),
there exist **no** local single-qubit state vectors `(a₀, a₁)` and `(b₀, b₁)`
whose tensor product `(a₀b₀, a₀b₁, a₁b₀, a₁b₁)` equals the Bell state `(c, 0, 0, c)`.
-/
theorem bell_state_non_separable_general
    {R : Type} (zero : R) (mul : R → R → R)
    (mul_comm : ∀ x y, mul x y = mul y x)
    (mul_assoc : ∀ x y z, mul (mul x y) z = mul x (mul y z))
    (zero_mul : ∀ x, mul zero x = zero)
    (c : R) (hcc : mul c c ≠ zero) :
    ¬ ∃ a0 a1 b0 b1 : R,
        mul a0 b0 = c ∧ mul a0 b1 = zero ∧ mul a1 b0 = zero ∧ mul a1 b1 = c := by
  intro ⟨a0, a1, b0, b1, h00, h01, h10, h11⟩
  have hRearrange :
      mul (mul a0 b0) (mul a1 b1) = mul (mul a0 b1) (mul a1 b0) := by
    rw [mul_assoc a0 b0 (mul a1 b1)]
    rw [← mul_assoc b0 a1 b1]
    rw [mul_comm b0 a1]
    rw [mul_assoc a1 b0 b1]
    rw [mul_comm b0 b1]
    rw [← mul_assoc a1 b1 b0]
    rw [mul_comm a1 b1]
    rw [mul_assoc b1 a1 b0]
    rw [← mul_assoc a0 b1 (mul a1 b0)]
  rw [h00, h11, h01, h10, zero_mul] at hRearrange
  exact hcc hRearrange

/--
**Concrete Specialization to `|Φ⁺⟩` over `ℚ(√2)`:**
No pair of local qubit vectors `(a₀, a₁)` and `(b₀, b₁)` over `ℚ(√2)` can
reproduce the normalized Bell state `bellPhiPlus` used in `chsh_quantum_expectation`.
-/
theorem bell_phiPlus_non_separable :
    ¬ ∃ a0 a1 b0 b1 : QSqrt2,
        QSqrt2.Equiv (QSqrt2.mul a0 b0) bellPhiPlus.v0 ∧
        QSqrt2.Equiv (QSqrt2.mul a0 b1) bellPhiPlus.v1 ∧
        QSqrt2.Equiv (QSqrt2.mul a1 b0) bellPhiPlus.v2 ∧
        QSqrt2.Equiv (QSqrt2.mul a1 b1) bellPhiPlus.v3 := by
  intro ⟨a0, a1, b0, b1, h00, h01, h10, h11⟩
  -- For any x, QSqrt2.Equiv x zero implies x.a = 0 ∧ x.b = 0.
  have hZero : ∀ x : QSqrt2, QSqrt2.Equiv x QSqrt2.zero → x.a = 0 ∧ x.b = 0 := by
    intro x ⟨ha, hb⟩
    simp only [QSqrt2.zero] at ha hb
    omega
  have ⟨h01a, h01b⟩ := hZero _ h01
  have ⟨h10a, h10b⟩ := hZero _ h10
  -- On the other hand, Equiv (a0*b0) invSqrt2 and Equiv (a1*b1) invSqrt2 force
  -- the product (a0*b0)*(a1*b1) to have positive real part (representing 1/2).
  have hInv : ∀ x : QSqrt2, QSqrt2.Equiv x QSqrt2.invSqrt2 →
      x.a = 0 ∧ 2 * x.b = (x.den : Int) := by
    intro x ⟨ha, hb⟩
    simp only [QSqrt2.invSqrt2] at ha hb
    omega
  have ⟨h00a, h00b⟩ := hInv _ h00
  have ⟨h11a, h11b⟩ := hInv _ h11
  -- Compute the real part of (a0*b0)*(a1*b1) two ways:
  -- Way 1: via h00 and h11, 2 * (a0*b0).b * (a1*b1).b > 0.
  -- Way 2: identically equals the real part of (a0*b1)*(a1*b0), which is 0!
  have hProdZero :
      (a0.a * b0.a + 2 * a0.b * b0.b) * (a1.a * b1.a + 2 * a1.b * b1.b) +
      2 * (a0.a * b0.b + a0.b * b0.a) * (a1.a * b1.b + a1.b * b1.a) =
      (a0.a * b1.a + 2 * a0.b * b1.b) * (a1.a * b0.a + 2 * a1.b * b0.b) +
      2 * (a0.a * b1.b + a0.b * b1.a) * (a1.a * b0.b + a1.b * b0.a) := by
    simp only [Int.mul_add, Int.add_mul]
    have m1 : a0.a * b0.a * (a1.a * b1.a) = a0.a * b1.a * (a1.a * b0.a) := by ac_rfl
    have m2 : a0.a * b0.a * (2 * a1.b * b1.b) = 2 * (a0.a * b1.b) * (a1.b * b0.a) := by ac_rfl
    have m3 : 2 * a0.b * b0.b * (a1.a * b1.a) = 2 * (a0.b * b1.a) * (a1.a * b0.b) := by ac_rfl
    have m4 : 2 * a0.b * b0.b * (2 * a1.b * b1.b) = 2 * a0.b * b1.b * (2 * a1.b * b0.b) := by ac_rfl
    have m5 : 2 * (a0.a * b0.b) * (a1.a * b1.b) = 2 * (a0.a * b1.b) * (a1.a * b0.b) := by ac_rfl
    have m6 : 2 * (a0.a * b0.b) * (a1.b * b1.a) = a0.a * b1.a * (2 * a1.b * b0.b) := by ac_rfl
    have m7 : 2 * (a0.b * b0.a) * (a1.a * b1.b) = 2 * a0.b * b1.b * (a1.a * b0.a) := by ac_rfl
    have m8 : 2 * (a0.b * b0.a) * (a1.b * b1.a) = 2 * (a0.b * b1.a) * (a1.b * b0.a) := by ac_rfl
    rw [m1, m2, m3, m4, m5, m6, m7, m8]
    omega
  simp only [QSqrt2.mul] at h00a h00b h11a h11b h01a h01b h10a h10b
  rw [h00a, h11a, h01a, h01b, h10a, h10b] at hProdZero
  -- Now hProdZero says: 0 * 0 + 2 * (a0*b0).b * (a1*b1).b = 0
  have hBProdZero : (a0.a * b0.b + a0.b * b0.a) * (a1.a * b1.b + a1.b * b1.a) = 0 := by
    rw [Int.mul_assoc] at hProdZero
    omega
  have hDenPos1 : (0 : Int) < ((a0.den * b0.den : Nat) : Int) :=
    Int.natCast_pos.mpr (Nat.mul_pos a0.denPos b0.denPos)
  have hDenPos2 : (0 : Int) < ((a1.den * b1.den : Nat) : Int) :=
    Int.natCast_pos.mpr (Nat.mul_pos a1.denPos b1.denPos)
  have hB1Pos : 0 < a0.a * b0.b + a0.b * b0.a := by omega
  have hB2Pos : 0 < a1.a * b1.b + a1.b * b1.a := by omega
  have hPosProd : 0 < (a0.a * b0.b + a0.b * b0.a) * (a1.a * b1.b + a1.b * b1.a) :=
    Int.mul_pos hB1Pos hB2Pos
  omega

end NEOlution.Node2
