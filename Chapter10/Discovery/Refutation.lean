import Discovery.Eigenvalue
import Discovery.Matching
import Discovery.Tree

/-- The double broom D(8, 7): two centers, 1 and 10, with 8 and 7
leaves, and the vertex 0 between them. -/
def broom (v : ℕ) : ℕ :=
  if v ≤ 1 then 0 else if v ≤ 9 then 1
  else if v = 10 then 0 else 10

/-- A positive vector that the adjacency matrix stretches by at
most 28/9. -/
def stretch (v : ℕ) : ℕ :=
  if v = 0 then 45 else if v = 1 then 84 else if v = 10 then 56
  else if v ≤ 9 then 27 else 18

theorem stretch_row : ∀ v : Fin 18,
    9 * ∑ w ∈ (treeOn 18 broom).neighborFinset v, stretch w
      ≤ 28 * stretch v := by decide +kernel

theorem broom_eigenvalue :
    lambdaOne (treeOn 18 broom) ≤ 28 / 9 := by
  refine lambdaOne_le _ (fun v : Fin 18 => stretch v) _ ?_ ?_
  · have pos : ∀ v : Fin 18, 0 < stretch v := by decide
    exact fun v => by exact_mod_cast pos v
  · intro v
    have : (9 : ℝ) * ∑ w ∈ (treeOn 18 broom).neighborFinset v,
        (stretch w : ℝ) ≤ 28 * stretch v := by
      exact_mod_cast stretch_row v
    linarith

theorem broom_matching : matchingNumber (treeOn 18 broom) ≤ 2 :=
  matchingNumber_le {1, 10} (by decide +kernel)

/-- The double broom on 18 vertices violates the conjecture. -/
theorem broom_fails : ¬ Holds (treeOn 18 broom) := by
  have h1 := broom_eigenvalue
  have h2 : (matchingNumber (treeOn 18 broom) : ℝ) ≤ 2 := by
    exact_mod_cast broom_matching
  have h3 : (37 / 9 : ℝ) < √17 := by
    rw [Real.lt_sqrt (by norm_num)]
    norm_num
  have h4 : (Fintype.card (Fin 18) - 1 : ℝ) = 17 := by norm_num
  simp only [Holds, h4]
  linarith

theorem broom_connected : (treeOn 18 broom).Connected :=
  treeOn_connected 18 broom (by decide) (by decide)

/-- The conjecture of Aouchiche and Hansen, as stated in 2010. -/
def Conjecture : Prop :=
  ∀ (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj],
    3 ≤ n → G.Connected → Holds G

theorem not_conjecture : ¬ Conjecture := fun h =>
  broom_fails (h 18 (treeOn 18 broom) (by decide) broom_connected)
