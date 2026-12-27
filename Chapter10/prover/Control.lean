import Mathlib.Analysis.SpecialFunctions.Pow.Real

/-- The minimum of `√x + t / x`, without a derivative. -/
theorem mean_bound_control (s m t : ℝ) (hs : 0 ≤ s) (ht : 0 ≤ t)
    (h : t ≤ m * s ^ 2) :
    3 * (t / 4) ^ (1 / 3 : ℝ) ≤ s + m := by
  sorry
