import Discovery.Refutation

/-! Statements that are true or provable, and not what was meant. -/

/-- Without `3 ≤ n`, one vertex refutes the conjecture. -/
theorem trap_one_vertex :
    ¬ ∀ (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj],
      G.Connected → Holds G := by
  intro h
  have := h 1 (treeOn 1 fun _ => 0)
    (treeOn_connected 1 _ (by decide) (by decide))
  have h1 : lambdaOne (treeOn 1 fun _ => 0) ≤ 0 :=
    lambdaOne_le _ (fun _ => 1) 0 (by simp) (by simp)
  have h2 : matchingNumber (treeOn 1 fun _ => 0) ≤ 0 :=
    matchingNumber_le ∅ (by decide)
  have h2 : (matchingNumber (treeOn 1 fun _ => 0) : ℝ) ≤ 0 := by
    exact_mod_cast h2
  norm_num [Holds] at this
  linarith

/-- `1 / 3` in the exponent is a division of natural numbers. -/
example (x : ℝ) : 3 * x ^ (1 / 3) = 3 := by norm_num

/-- Subtraction of natural numbers stops at zero. -/
example : (0 : ℕ) - 1 = 0 := rfl

/-- A set without a largest element still has a `sSup`: zero. -/
example : sSup (Set.univ : Set ℕ) = 0 := by
  exact Nat.sSup_of_not_bddAbove (by simp)

/-! Tests of the definitions on a graph where we know the answer:
the star with four leaves. -/

theorem star_eigenvalue : lambdaOne (treeOn 5 fun _ => 0) = 2 := by
  apply le_antisymm
  · let x : Fin 5 → ℕ := fun v => if v = 0 then 2 else 1
    have pos : ∀ v, 0 < x v := by decide
    have row : ∀ v,
        ∑ w ∈ (treeOn 5 fun _ => 0).neighborFinset v, x w
          ≤ 2 * x v := by decide
    exact lambdaOne_le _ (fun v => x v) 2
      (fun v => by exact_mod_cast pos v)
      (fun v => by exact_mod_cast row v)
  · have h := sqrt_degree_le (treeOn 5 fun _ => 0) 0
    have four : (treeOn 5 fun _ => 0).degree 0 = 4 := by decide
    rwa [four, show ((4 : ℕ) : ℝ) = 2 ^ 2 by norm_num,
      Real.sqrt_sq (by norm_num)] at h

theorem star_matching :
    matchingNumber (treeOn 5 fun _ => 0) = 1 := by
  apply le_antisymm
  · exact matchingNumber_le {0} (by decide)
  · exact card_le_matchingNumber (fun _ => 0) {1} (by decide)
      (by decide)

/-- Without `0 ≤ m`, the lemma `mean_bound` is false: the statement
of `prover/Control.lean` has no proof. -/
theorem control_is_false : ¬ ∀ s m t : ℝ, 0 ≤ s → 0 ≤ t →
    t ≤ m * s ^ 2 → 3 * (t / 4) ^ (1 / 3 : ℝ) ≤ s + m := by
  intro h
  have := h 0 (-1) 0 le_rfl le_rfl (by norm_num)
  norm_num at this
