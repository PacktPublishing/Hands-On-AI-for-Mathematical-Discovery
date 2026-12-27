import Discovery.Eigenvalue
import Discovery.Matching
import Discovery.Mean

/-- The lower bound of Chapter 7, for every connected graph. -/
theorem lower_bound {V : Type*} [Fintype V] [DecidableEq V]
    (G : SimpleGraph V) [DecidableRel G.Adj] (hG : G.Connected) :
    3 * ((Fintype.card V - 1 : ℝ) / 4) ^ (1 / 3 : ℝ) ≤
      lambdaOne G + matchingNumber G := by
  have := hG.nonempty
  obtain ⟨c, hc⟩ := G.exists_maximal_degree_vertex
  have many : (1 : ℝ) ≤ Fintype.card V := by
    exact_mod_cast Fintype.card_pos
  have edges : (Fintype.card V : ℝ) ≤
      matchingNumber G * G.maxDegree + 1 := by
    exact_mod_cast card_le hG
  calc 3 * ((Fintype.card V - 1 : ℝ) / 4) ^ (1 / 3 : ℝ)
      ≤ √(G.degree c) + matchingNumber G := by
        apply mean_bound _ _ _ (Real.sqrt_nonneg _)
          (Nat.cast_nonneg _) (by linarith)
        rw [Real.sq_sqrt (Nat.cast_nonneg _), ← hc]
        linarith
    _ ≤ lambdaOne G + matchingNumber G := by
        gcongr
        exact sqrt_degree_le G c
