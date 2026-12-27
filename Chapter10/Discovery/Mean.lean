import Mathlib.Analysis.SpecialFunctions.Pow.Real

/-- The minimum of `√x + t / x`, without a derivative. -/
theorem mean_bound (s m t : ℝ) (hs : 0 ≤ s) (hm : 0 ≤ m)
    (ht : 0 ≤ t) (h : t ≤ m * s ^ 2) :
    3 * (t / 4) ^ (1 / 3 : ℝ) ≤ s + m := by
  set c := (t / 4) ^ (1 / 3 : ℝ)
  have hc : c ^ 3 = t / 4 := by
    rw [← Real.rpow_natCast, ← Real.rpow_mul (by positivity)]
    norm_num
  have amgm : 27 / 4 * (m * s ^ 2) ≤ (s + m) ^ 3 := by
    have : 0 ≤ (s - 2 * m) ^ 2 * (s + m / 4) := by positivity
    nlinarith
  by_contra! hlt
  have : (s + m) ^ 3 < (3 * c) ^ 3 := by gcongr
  nlinarith
