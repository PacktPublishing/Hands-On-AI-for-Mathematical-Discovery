import Discovery.Mean
import Mathlib.Combinatorics.SimpleGraph.Finite

/-! One statement for each tactic, and two questions to the library.
`lake env lean examples/Tactics.lean` -/

-- whole numbers, including subtraction that stops at zero
example (n : ℕ) (h : 2 ≤ n) : n - 1 + 1 = n := by omega

-- linear inequalities in an ordered field
example (x y : ℝ) (h : x ≤ 2 * y) (h' : y < 3) : x < 6 := by
  linarith

-- products of hypotheses, if it is told which ones matter
example (s m : ℝ) (hs : 0 ≤ s) (hm : 0 ≤ m) :
    27 / 4 * (m * s ^ 2) ≤ (s + m) ^ 3 := by
  nlinarith [mul_nonneg (sq_nonneg (s - 2 * m)) hs,
    mul_nonneg (sq_nonneg (s - 2 * m)) hm]

-- rewriting with the library's simplification rules
example (S : Finset ℕ) (a : ℕ) (h : a ∈ S) : a ∈ insert 3 S := by
  simp [h]

-- cases, equalities, and set membership together
example (S T : Finset ℕ) (a : ℕ) (h : S ⊆ T) (h' : a ∈ S ∨ a = 3) :
    a ∈ insert 3 T := by grind

-- a statement that a computation settles
example : ∀ a b : Fin 12, a * b = b * a := by decide

-- search the library for a theorem that closes the goal
example (s t : Finset ℕ) (h : s ⊆ t) : s.card ≤ t.card := by
  exact?

example (a b c : ℝ) (h : 0 < c) : a / c ≤ b ↔ a ≤ b * c := by
  exact?
