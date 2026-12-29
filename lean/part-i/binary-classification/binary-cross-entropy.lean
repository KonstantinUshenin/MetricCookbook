/-!
# Binary cross entropy

The definition of the mathematics of the page
`part-i/binary-classification/binary-cross-entropy`. Each doc comment names
the equation of the page that it formalises.
-/

import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-- The loss of one example, equation `binary-cross-entropy-definition`:
`p` is the probability of the label `1`, `y` is the label, `0` or `1`. -/
def binaryCrossEntropy (p y : ℝ) : ℝ := -(y * Real.log p + (1 - y) * Real.log (1 - p))

/-- The loss of a batch of `n` examples, equation `binary-cross-entropy-batch`. -/
def binaryCrossEntropyMean {n : ℕ} (p y : Fin n → ℝ) : ℝ :=
  ((n : ℝ))⁻¹ * ∑ i, binaryCrossEntropy (p i) (y i)
