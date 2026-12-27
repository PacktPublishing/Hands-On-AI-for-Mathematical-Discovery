import Census.N16
import Census.N17
import Census.N18
import Discovery.Refutation

namespace Walk

/-- The number of trees on `n` vertices, sequence A000055. -/
def count : ℕ → ℕ
  | 2 => 1 | 3 => 1 | 4 => 2 | 5 => 3 | 6 => 6 | 7 => 11 | 8 => 23
  | 9 => 47 | 10 => 106 | 11 => 235 | 12 => 551 | 13 => 1301
  | 14 => 3159 | 15 => 7741 | 16 => 19320 | 17 => 48629
  | 18 => 123867 | _ => 0

/-- The walk visits as many trees as there are, and stops. -/
theorem walk_ends : ∀ n, 2 ≤ n → n ≤ 18 →
    after n (count n) (first n) = 0 := by
  intro n h2 h18
  interval_cases n
  exacts [census2.2, census3.2, census4.2, census5.2, census6.2,
    census7.2, census8.2, census9.2, census10.2, census11.2,
    census12.2, census13.2, census14.2, census15.2, census16.2,
    census17.2, census18.2]

/-- All 81,136 trees with 2 to 17 vertices that the walk visits
satisfy the conjecture. -/
theorem trees_hold : ∀ n, 2 ≤ n → n ≤ 17 →
    ∀ G ∈ visits n (count n) (first n), Holds (tree n G) := by
  intro n h2 h17
  have h : ∀ G ∈ openTrees n, Holds (tree n G) := fun G hG =>
    open_hold n (by omega) G hG (by
      rintro rfl
      interval_cases n <;> simp [openTrees] at hG)
  interval_cases n
  exacts [census2.all h, census3.all h, census4.all h,
    census5.all h, census6.all h, census7.all h, census8.all h,
    census9.all h, census10.all h, census11.all h, census12.all h,
    census13.all h, census14.all h, census15.all h, census16.all h,
    census17.all h]

theorem holds_congr {n : ℕ} {p q : ℕ → ℕ}
    (h : ∀ v : Fin n, p v = q v) :
    Holds (treeOn n p) ↔ Holds (treeOn n q) := by
  have eq : treeOn n p = treeOn n q := by
    ext v w
    simp [treeOn, h]
  have matrix : (treeOn n p).adjMatrix ℝ =
      (treeOn n q).adjMatrix ℝ := by
    ext v w
    simp only [SimpleGraph.adjMatrix_apply, eq]
  rw [Holds, Holds, lambdaOne, lambdaOne, matrix, eq]

/-- Of the 123,867 trees on 18 vertices that the walk visits,
exactly one violates the conjecture: the double broom D(8, 7). -/
theorem only_broom : ∀ G ∈ visits 18 (count 18) (first 18),
    ¬ Holds (tree 18 G) ↔ G = 0x12222222212222222 := by
  intro G hG
  constructor
  · intro fails
    by_contra hne
    refine fails ?_
    by_cases hopen : G ∈ openTrees 18
    · exact open_hold 18 le_rfl G hopen hne
    · exact census18.1 G hG hopen
  · rintro rfl
    exact (holds_congr (by decide +kernel)).not.mpr broom_fails

end Walk
