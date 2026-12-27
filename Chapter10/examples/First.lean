import Mathlib.Tactic.Linarith

/-! `lake env lean examples/First.lean` -/

-- a proof is a term whose type is the statement
theorem square_le (a b : ℕ) (h : a ≤ b) : a * a ≤ b * b :=
  Nat.mul_le_mul h h

-- the same proof in tactics, with a look at the open goal
theorem square_le' (a b : ℕ) (h : a ≤ b) : a * a ≤ b * b := by
  have step : a * b ≤ b * b := Nat.mul_le_mul_right b h
  trace_state
  calc a * a ≤ a * b := Nat.mul_le_mul_left a h
    _ ≤ b * b := step

#print axioms square_le'
