/-!
# Binary cross entropy

The statements of the mathematics of the page
`part-i/binary-classification/binary-cross-entropy`. Each doc comment names the
equation or the property of the page that it formalises.
-/

import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Deriv
import Mathlib.Tactic

/-- The loss of one example, equation `binary-cross-entropy-definition`:
`p` is the probability of the label `1`, `y` is the label, `0` or `1`. -/
def binaryCrossEntropy (p y : ℝ) : ℝ := -(y * Real.log p + (1 - y) * Real.log (1 - p))

/-- The loss of a batch of `n` examples, equation `binary-cross-entropy-batch`. -/
def binaryCrossEntropyMean {n : ℕ} (p y : Fin n → ℝ) : ℝ :=
  ((n : ℝ))⁻¹ * ∑ i, binaryCrossEntropy (p i) (y i)

/-- The sigmoid, `σ(z) = 1 / (1 + e^{-z})`. -/
def sigmoid (z : ℝ) : ℝ := 1 / (1 + Real.exp (-z))

/-- For the label `1` only the first term is active: `BCE(p, 1) = -log p`. -/
theorem binaryCrossEntropy_one (p : ℝ) : binaryCrossEntropy p 1 = -Real.log p := by
  simp [binaryCrossEntropy]

/-- For the label `0` only the second term is active: `BCE(p, 0) = -log (1 - p)`. -/
theorem binaryCrossEntropy_zero (p : ℝ) : binaryCrossEntropy p 0 = -Real.log (1 - p) := by
  simp [binaryCrossEntropy]

/-- Exchanging the labels exchanges `p` and `1 - p`: `BCE(p, 0) = BCE(1 - p, 1)`. -/
theorem binaryCrossEntropy_zero_eq_one_sub (p : ℝ) :
    binaryCrossEntropy p 0 = binaryCrossEntropy (1 - p) 1 := by
  rw [binaryCrossEntropy_zero, binaryCrossEntropy_one]

/-- Range: the loss of one example is never negative for `0 < p ≤ 1`. -/
theorem binaryCrossEntropy_nonneg {p y : ℝ} (hp0 : 0 < p) (hp1 : p ≤ 1) (hy : y = 0 ∨ y = 1) :
    0 ≤ binaryCrossEntropy p y := by
  rcases hy with rfl | rfl
  · rw [binaryCrossEntropy_zero]
    have h1p : 0 < 1 - p := by linarith
    have h := Real.log_le_sub_one_of_pos h1p
    linarith
  · rw [binaryCrossEntropy_one]
    have h := Real.log_le_sub_one_of_pos hp0
    linarith

/-- Range: the loss of a batch is never negative. -/
theorem binaryCrossEntropyMean_nonneg {n : ℕ} {p y : Fin n → ℝ} (hp : ∀ i, 0 < p i)
    (hp1 : ∀ i, p i ≤ 1) (hy : ∀ i, y i = 0 ∨ y i = 1) :
    0 ≤ binaryCrossEntropyMean p y := by
  unfold binaryCrossEntropyMean
  exact mul_nonneg (by positivity)
    (sum_nonneg fun i _ => binaryCrossEntropy_nonneg (hp i) (hp1 i) (hy i))

/-- Minimum: for the label `1` the loss is `0` exactly at `p = 1`. -/
theorem binaryCrossEntropy_one_eq_zero_iff {p : ℝ} (hp : 0 < p) :
    binaryCrossEntropy p 1 = 0 ↔ p = 1 := by
  rw [binaryCrossEntropy_one]
  constructor
  · intro h
    have hl : Real.log p = 0 := by linarith
    calc
      p = Real.exp (Real.log p) := (Real.exp_log hp).symm
      _ = Real.exp 0 := by rw [hl]
      _ = 1 := Real.exp_zero
  · rintro rfl
    simp

/-- Minimum: for the label `0` the loss is `0` exactly at `p = 0`. -/
theorem binaryCrossEntropy_zero_eq_zero_iff {p : ℝ} (hp : p < 1) :
    binaryCrossEntropy p 0 = 0 ↔ p = 0 := by
  have h1p : 0 < 1 - p := by linarith
  rw [binaryCrossEntropy_zero_eq_one_sub, binaryCrossEntropy_one_eq_zero_iff h1p]
  constructor <;> intro h <;> linarith

/-- Minimum: the loss of one example is `0` exactly when the model gives
probability `1` to the true label, `p = y`. -/
theorem binaryCrossEntropy_eq_zero_iff {p y : ℝ} (hp0 : 0 < p) (hp1 : p < 1)
    (hy : y = 0 ∨ y = 1) : binaryCrossEntropy p y = 0 ↔ p = y := by
  rcases hy with rfl | rfl
  · exact binaryCrossEntropy_zero_eq_zero_iff hp1
  · exact binaryCrossEntropy_one_eq_zero_iff hp0

/-- Behaviour at the ends: for the label `1` the loss strictly decreases as `p` grows. -/
theorem binaryCrossEntropy_one_strictAnti {p q : ℝ} (hp : 0 < p) (hpq : p < q) :
    binaryCrossEntropy q 1 < binaryCrossEntropy p 1 := by
  rw [binaryCrossEntropy_one, binaryCrossEntropy_one]
  have h := Real.log_lt_log hp hpq
  linarith

/-- Behaviour at the ends: for the label `0` the loss strictly increases as `p` grows. -/
theorem binaryCrossEntropy_zero_strictMono {p q : ℝ} (hpq : p < q) (hq : q < 1) :
    binaryCrossEntropy p 0 < binaryCrossEntropy q 0 := by
  rw [binaryCrossEntropy_zero_eq_one_sub, binaryCrossEntropy_zero_eq_one_sub]
  exact binaryCrossEntropy_one_strictAnti (by linarith) (by linarith)

/-- Behaviour at the ends: the loss of `p = e^{-B}` for the label `1` is exactly `B`,
so the loss grows without bound as `p` goes to `0`. -/
theorem binaryCrossEntropy_one_exp_neg (B : ℝ) : binaryCrossEntropy (Real.exp (-B)) 1 = B := by
  rw [binaryCrossEntropy_one, Real.log_exp, neg_neg]

/-- Behaviour at the ends: the loss of `p = 1 - e^{-B}` for the label `0` is exactly `B`,
so the loss grows without bound as `p` goes to `1`. -/
theorem binaryCrossEntropy_zero_one_sub_exp_neg (B : ℝ) :
    binaryCrossEntropy (1 - Real.exp (-B)) 0 = B := by
  rw [binaryCrossEntropy_zero_eq_one_sub, sub_sub_cancel]
  exact binaryCrossEntropy_one_exp_neg B

/-- Behaviour at the ends: an uninformative prediction costs `log 2` for either label. -/
theorem binaryCrossEntropy_half {y : ℝ} (hy : y = 0 ∨ y = 1) :
    binaryCrossEntropy (1 / 2) y = Real.log 2 := by
  have h : Real.log (1 / 2) = -Real.log 2 := by
    rw [Real.log_div (by norm_num) (by norm_num), Real.log_one, zero_sub]
  rcases hy with rfl | rfl
  · rw [binaryCrossEntropy_zero, show (1 : ℝ) - 1 / 2 = 1 / 2 by norm_num, h, neg_neg]
  · rw [binaryCrossEntropy_one, h, neg_neg]

/-- Gradient with respect to `p`, equation `binary-cross-entropy-gradient`:
for the label `1` the derivative is `-1 / p`. -/
theorem binaryCrossEntropy_one_hasDerivAt {p : ℝ} (hp : 0 < p) :
    HasDerivAt (fun x => binaryCrossEntropy x 1) (-(1 / p)) p := by
  have hfun : (fun x => binaryCrossEntropy x 1) = fun x => -Real.log x := by
    simp only [binaryCrossEntropy_one]
  rw [hfun]
  exact (Real.hasDerivAt_log (ne_of_gt hp)).neg

/-- Gradient with respect to `p`, equation `binary-cross-entropy-gradient`:
for the label `0` the derivative is `1 / (1 - p)`. -/
theorem binaryCrossEntropy_zero_hasDerivAt {p : ℝ} (hp : p < 1) :
    HasDerivAt (fun x => binaryCrossEntropy x 0) (1 / (1 - p)) p := by
  have hfun : (fun x => binaryCrossEntropy x 0) = fun x => -Real.log (1 - x) := by
    simp only [binaryCrossEntropy_zero]
  have h1p : 1 - p ≠ 0 := by linarith
  have inner : HasDerivAt (fun x => 1 - x) (0 - 1) p :=
    (hasDerivAt_const p (1 : ℝ)).sub (hasDerivAt_id p)
  have outer := ((Real.hasDerivAt_log h1p).comp p inner).neg
  rw [hfun, show (1 : ℝ) / (1 - p) = -((1 / (1 - p)) * (0 - 1)) from by ring]
  exact outer

/-- Gradient with respect to `p`, equation `binary-cross-entropy-gradient`:
for either label the derivative is `(p - y) / (p (1 - p))`. -/
theorem binaryCrossEntropy_hasDerivAt {p y : ℝ} (hp0 : 0 < p) (hp1 : p < 1)
    (hy : y = 0 ∨ y = 1) :
    HasDerivAt (fun x => binaryCrossEntropy x y) ((p - y) / (p * (1 - p))) p := by
  have hp : p ≠ 0 := ne_of_gt hp0
  have h1p : 1 - p ≠ 0 := by linarith
  rcases hy with rfl | rfl
  · rw [show (p - 0) / (p * (1 - p)) = 1 / (1 - p) from by field_simp [hp, h1p] <;> ring]
    exact binaryCrossEntropy_zero_hasDerivAt hp1
  · rw [show (p - 1) / (p * (1 - p)) = -(1 / p) from by field_simp [hp, h1p] <;> ring]
    exact binaryCrossEntropy_one_hasDerivAt hp0

/-- Gradient with respect to the logit, equation `binary-cross-entropy-logit`:
the derivative of the loss in `z` is `p - y`, that is `sigmoid z - y`. -/
theorem binaryCrossEntropy_hasDerivAt_logit {z y : ℝ} (hy : y = 0 ∨ y = 1) :
    HasDerivAt (fun x => binaryCrossEntropy (sigmoid x) y) (sigmoid z - y) z := by
  -- not formalized: the chain rule through the sigmoid and the form of the loss in `z`.
  sorry

/-- The form in the logit, equation `binary-cross-entropy-logit`, for the label `1`:
`BCE(σ(z), 1) = log (1 + e^{z}) - z`. -/
theorem binaryCrossEntropy_one_sigmoid (z : ℝ) :
    binaryCrossEntropy (sigmoid z) 1 = Real.log (1 + Real.exp z) - z := by
  have he : Real.exp (-z) * Real.exp z = 1 := by
    rw [← Real.exp_add, neg_add_cancel, Real.exp_zero]
  have hprod : Real.exp (-z) * (1 + Real.exp z) = 1 + Real.exp (-z) := by
    rw [mul_add, he, mul_one]
    ring
  have hp : 0 < 1 + Real.exp (-z) := by positivity
  rw [binaryCrossEntropy_one, sigmoid, Real.log_div (by norm_num) (ne_of_gt hp), Real.log_one,
    zero_sub, neg_neg, ← hprod, Real.log_mul (Real.exp_ne_zero _) (by positivity), Real.log_exp]
  ring

/-- The form in the logit, equation `binary-cross-entropy-logit`, for the label `0`:
`BCE(σ(z), 0) = log (1 + e^{z})`. -/
theorem binaryCrossEntropy_zero_sigmoid (z : ℝ) :
    binaryCrossEntropy (sigmoid z) 0 = Real.log (1 + Real.exp z) := by
  -- not formalized: the identity `1 - sigmoid z = 1 / (1 + e^{z})`, which needs the
  -- product `e^{-z} * e^{z} = 1` under a fraction.
  sorry
