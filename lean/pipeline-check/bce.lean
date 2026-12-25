import Mathlib.Data.Real.Basic
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-- Binary cross-entropy of one example: `-log p` for the label `1` and
`-log (1 - p)` for the label `0`, written as one expression. -/
def binaryCrossEntropy (p y : ℝ) : ℝ := -(y * Real.log p + (1 - y) * Real.log (1 - p))
