import Census.Leg

/-! The trees that the degree bound leaves open need a better vector
than the star. -/

/-- A vector `x` of natural numbers and `k + 1` matching edges prove
the conjecture for a tree if they pass this test. -/
theorem vector_sound (n k : ℕ) (p x : ℕ → ℕ) (h0 : 0 < n)
    (hp : ∀ v < n, 0 < v → p v < v)
    (hk : k + 1 ≤ matchingNumber (treeOn n p))
    (pos : 0 < ∑ v : Fin n, x v ^ 2)
    (test : (n - 1) * (∑ v : Fin n, x v ^ 2) ^ 2 ≤
      (2 * ∑ v : Fin n with 0 < v.val, x v * x (p v) +
        k * ∑ v : Fin n, x v ^ 2) ^ 2) :
    Holds (treeOn n p) := by
  let up : Fin n → Fin n := fun v => ⟨p v % n, Nat.mod_lt _ h0⟩
  have up_eq : ∀ v : Fin n, 0 < v.val → (up v : ℕ) = p v :=
    fun v hv => Nat.mod_eq_of_lt ((hp v v.2 hv).trans v.2)
  have key := edges_le (treeOn n p) (fun v => x v) (by simp)
    (Finset.univ.filter fun v => 0 < v.val) up Fin.val
    fun v hv => by
      have hv := (Finset.mem_filter.mp hv).2
      have lt := hp v v.2 hv
      have eq := up_eq v hv
      exact ⟨⟨fun h => by rw [← h] at eq; omega, .inl eq.symm⟩,
        by omega⟩
  have sum : ∑ v : Fin n with 0 < v.val, (x v * x (up v) : ℝ) =
      ((∑ v : Fin n with 0 < v.val, x v * x (p v) : ℕ) : ℝ) := by
    push_cast
    exact Finset.sum_congr rfl fun v hv => by
      rw [up_eq v (Finset.mem_filter.mp hv).2]
  have sq : ∑ v : Fin n, (x v : ℝ) ^ 2 =
      ((∑ v : Fin n, x v ^ 2 : ℕ) : ℝ) := by push_cast; rfl
  rw [sum, sq] at key
  set S := ∑ v : Fin n, x v ^ 2
  set R := ∑ v : Fin n with 0 < v.val, x v * x (p v)
  have pos : (0 : ℝ) < S := by exact_mod_cast pos
  have test : ((n - 1 : ℕ) : ℝ) * S ^ 2 ≤ (2 * R + k * S) ^ 2 := by
    exact_mod_cast test
  have card : (Fintype.card (Fin n) : ℝ) - 1 = (n - 1 : ℕ) := by
    rw [Fintype.card_fin, Nat.cast_sub h0, Nat.cast_one]
  have hk : (k : ℝ) + 1 ≤ matchingNumber (treeOn n p) := by
    exact_mod_cast hk
  have root : √((n - 1 : ℕ) : ℝ) * S ≤ 2 * R + k * S := by
    rw [← Real.sqrt_sq pos.le, ← Real.sqrt_mul (Nat.cast_nonneg _),
      Real.sqrt_sq pos.le]
    exact Real.sqrt_le_iff.mpr ⟨by positivity, test⟩
  rw [Holds, card]
  nlinarith

namespace Walk

/-- The test for a tree with matching number at least 2. -/
abbrev VectorTest (n H : ℕ) (x : ℕ → ℕ) : Prop :=
  let P := parents n H (n - 1) 0 0
  0 < n ∧ (∀ v < n, 0 < v → par P v < v) ∧
  matched P (n - 1) 0 = 2 ∧ 0 < ∑ v : Fin n, x v ^ 2 ∧
  (n - 1) * (∑ v : Fin n, x v ^ 2) ^ 2 ≤
    (2 * ∑ v : Fin n with 0 < v.val, x v * x (par P v) +
      1 * ∑ v : Fin n, x v ^ 2) ^ 2

theorem holds_of_vector {n H : ℕ} (x : ℕ → ℕ)
    (h : VectorTest n H x) : Holds (tree n H) :=
  vector_sound n 1 _ x h.1 h.2.1
    (h.2.2.1.ge.trans (matched_le n _ h.1)) h.2.2.2.1 h.2.2.2.2

/-- For a double broom: 3 on the centers, 2 between them. The second
center is the vertex `c`. -/
def broomVector (c v : ℕ) : ℕ :=
  if v = 0 then 2 else if v = 1 ∨ v = c then 3 else 1

/-- For a double star: 3 on the centers 0 and 1. -/
def starVector (v : ℕ) : ℕ := if v ≤ 1 then 3 else 1

/-- With a better vector, all open trees but the double broom
D(8, 7) satisfy the conjecture. The one on 17 vertices meets the
bound with equality. -/
theorem open_hold : ∀ n ≤ 18, ∀ G ∈ openTrees n,
    G ≠ 0x12222222212222222 → Holds (tree n G) := by
  intro n hn G hG hne
  interval_cases n <;> simp only [openTrees, List.mem_cons,
    List.not_mem_nil, or_false] at hG
  · exact hG ▸ holds_of_vector (broomVector 7) (by decide +kernel)
  · exact hG ▸ holds_of_vector (broomVector 8) (by decide +kernel)
  · rcases hG with rfl | rfl
    · exact holds_of_vector (broomVector 9) (by decide +kernel)
    · exact holds_of_vector starVector (by decide +kernel)
  · exact hG ▸ holds_of_vector (broomVector 9) (by decide +kernel)
  · rcases hG with rfl | rfl
    · exact absurd rfl hne
    · exact holds_of_vector starVector (by decide +kernel)

end Walk
