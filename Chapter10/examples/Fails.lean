import Discovery.Mean

/-! Two goals that are true and that the tactic does not prove.
`lake env lean examples/Fails.lean` -/

example (n : ℕ) (h : 2 ≤ n) : n - 1 + 1 = n := by linarith

example (s m : ℝ) (hs : 0 ≤ s) (hm : 0 ≤ m) :
    27 / 4 * (m * s ^ 2) ≤ (s + m) ^ 3 := by nlinarith
