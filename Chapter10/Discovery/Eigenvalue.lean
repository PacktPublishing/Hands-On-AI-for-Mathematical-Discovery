import Mathlib.Analysis.Matrix.PosDef
import Discovery.Defs

open Matrix
open scoped Pointwise

variable {V : Type*} [Fintype V] [DecidableEq V]
  (G : SimpleGraph V) [DecidableRel G.Adj]

omit [Fintype V] [DecidableEq V] in
theorem symmetric : (G.adjMatrix ℝ).IsHermitian := by
  simp [IsHermitian, conjTranspose_eq_transpose_of_trivial]

/-- Any vector bounds the largest eigenvalue from below. -/
theorem rayleigh (x : V → ℝ) :
    x ⬝ᵥ G.adjMatrix ℝ *ᵥ x ≤ lambdaOne G * (x ⬝ᵥ x) := by
  have h : (lambdaOne G • 1 - G.adjMatrix ℝ).IsHermitian :=
    (isHermitian_one.smul (by simp [IsSelfAdjoint])).sub
      (symmetric G)
  have shift : spectrum ℝ (lambdaOne G • 1 - G.adjMatrix ℝ) =
      ({lambdaOne G} : Set ℝ) - spectrum ℝ (G.adjMatrix ℝ) := by
    rw [← Algebra.algebraMap_eq_smul_one,
      ← spectrum.singleton_sub_eq]
  have pos : (lambdaOne G • 1 - G.adjMatrix ℝ).PosSemidef := by
    rw [h.posSemidef_iff_eigenvalues_nonneg]
    intro i
    have hi := h.eigenvalues_mem_spectrum_real i
    rw [shift] at hi
    obtain ⟨_, rfl, c, hc, hi⟩ := Set.mem_sub.mp hi
    have : c ≤ lambdaOne G :=
      le_csSup (Matrix.finite_real_spectrum).bddAbove hc
    simp only [Pi.zero_apply]
    linarith
  have := pos.dotProduct_mulVec_nonneg x
  simp only [star_trivial, sub_mulVec, smul_mulVec, one_mulVec,
    dotProduct_sub, dotProduct_smul, smul_eq_mul] at this
  linarith

/-- A positive vector that the matrix stretches by at most `c`
bounds the largest eigenvalue from above (Collatz, Wielandt). -/
theorem lambdaOne_le [Nonempty V] (x : V → ℝ) (c : ℝ)
    (hx : ∀ v, 0 < x v)
    (h : ∀ v, ∑ w ∈ G.neighborFinset v, x w ≤ c * x v) :
    lambdaOne G ≤ c := by
  have hs := (symmetric G).spectrum_real_eq_range_eigenvalues
  refine csSup_le (hs ▸ Set.range_nonempty _) fun e he => ?_
  obtain ⟨i, rfl⟩ := hs ▸ he
  set e := (symmetric G).eigenvalues i
  let y : V → ℝ := (symmetric G).eigenvectorBasis i
  have hy : G.adjMatrix ℝ *ᵥ y = e • y :=
    (symmetric G).mulVec_eigenvectorBasis i
  -- the vertex where `y` is largest compared with `x`
  obtain ⟨v, -, top⟩ := Finset.univ.exists_max_image
    (fun v => |y v| / x v) Finset.univ_nonempty
  have top : ∀ w, |y w| ≤ |y v| / x v * x w := fun w =>
    (div_le_iff₀ (hx w)).mp (top w (Finset.mem_univ w))
  have pos : 0 < |y v| := by
    by_contra! h0
    have h0 : |y v| = 0 := le_antisymm h0 (abs_nonneg _)
    have : y = 0 := by
      ext w
      simpa [h0] using top w
    exact (symmetric G).eigenvectorBasis.toBasis.ne_zero i
      (by ext w; simpa [y] using congrFun this w)
  have eq : ∑ w ∈ G.neighborFinset v, y w = e * y v := by
    simpa [SimpleGraph.adjMatrix_mulVec_apply] using congrFun hy v
  have : e * |y v| ≤ c * |y v| := calc
    e * |y v| ≤ |e * y v| := by
      rw [abs_mul]; gcongr; exact le_abs_self e
    _ = |∑ w ∈ G.neighborFinset v, y w| := by rw [eq]
    _ ≤ ∑ w ∈ G.neighborFinset v, |y w| :=
      Finset.abs_sum_le_sum_abs _ _
    _ ≤ ∑ w ∈ G.neighborFinset v, |y v| / x v * x w :=
      Finset.sum_le_sum fun w _ => top w
    _ = |y v| / x v * ∑ w ∈ G.neighborFinset v, x w := by
      rw [Finset.mul_sum]
    _ ≤ |y v| / x v * (c * x v) := by
      gcongr
      · exact div_nonneg (abs_nonneg _) (hx v).le
      · exact h v
    _ = c * |y v| := by field_simp [(hx v).ne']
  exact le_of_mul_le_mul_right this pos

/-- A nonnegative vector `x` and any set of edges `{v, p v}` bound
the largest eigenvalue from below. -/
theorem edges_le (x : V → ℝ) (hx : ∀ v, 0 ≤ x v) (S : Finset V)
    (p : V → V) (d : V → ℕ)
    (h : ∀ v ∈ S, G.Adj v (p v) ∧ d (p v) < d v) :
    2 * ∑ v ∈ S, x v * x (p v) ≤ lambdaOne G * ∑ v, x v ^ 2 := by
  let F : V × V → ℝ := fun q =>
    if G.Adj q.1 q.2 then x q.1 * x q.2 else 0
  have total : x ⬝ᵥ G.adjMatrix ℝ *ᵥ x = ∑ q, F q := by
    simp [F, dotProduct, mulVec, Fintype.sum_prod_type,
      Finset.mul_sum, SimpleGraph.adjMatrix_apply]
  -- every edge appears twice in the sum, once in each direction
  let up := S.image fun v => (v, p v)
  let down := S.image fun v => (p v, v)
  have apart : Disjoint up down := by
    simp only [Finset.disjoint_left, up, down, Finset.mem_image]
    rintro _ ⟨v, hv, rfl⟩ ⟨w, hw, h'⟩
    have := (h v hv).2
    have := (h w hw).2
    grind
  have sumUp : ∑ q ∈ up, F q = ∑ v ∈ S, x v * x (p v) := by
    rw [Finset.sum_image (by grind [Set.InjOn])]
    exact Finset.sum_congr rfl fun v hv => by simp [F, (h v hv).1]
  have sumDown : ∑ q ∈ down, F q = ∑ v ∈ S, x v * x (p v) := by
    rw [Finset.sum_image (by grind [Set.InjOn])]
    exact Finset.sum_congr rfl fun v hv => by
      simp [F, (h v hv).1.symm, mul_comm]
  calc 2 * ∑ v ∈ S, x v * x (p v) = ∑ q ∈ up ∪ down, F q := by
        rw [Finset.sum_union apart, sumUp, sumDown, two_mul]
    _ ≤ ∑ q, F q := Finset.sum_le_univ_sum_of_nonneg fun q => by
        simp only [F]
        split
        · exact mul_nonneg (hx _) (hx _)
        · rfl
    _ ≤ lambdaOne G * ∑ v, x v ^ 2 := by
        rw [← total]
        simpa [dotProduct, sq] using rayleigh G x

theorem lambdaOne_nonneg [Nonempty V] : 0 ≤ lambdaOne G := by
  have := edges_le G (fun _ => 1) (by simp) ∅ id (fun _ => 0)
    (by simp)
  have card : (0 : ℝ) < Fintype.card V := by
    exact_mod_cast Fintype.card_pos
  simp at this
  exact nonneg_of_mul_nonneg_left this card

/-- The star around a vertex of degree `d` forces `√d`. -/
theorem sqrt_degree_le (c : V) : √(G.degree c) ≤ lambdaOne G := by
  have : Nonempty V := ⟨c⟩
  set s := √(G.degree c : ℝ)
  have hs : s ^ 2 = G.degree c := Real.sq_sqrt (Nat.cast_nonneg _)
  rcases (show 0 ≤ s from Real.sqrt_nonneg _).eq_or_lt with h | h
  · rw [← h]
    exact lambdaOne_nonneg G
  let x : V → ℝ := fun v =>
    if v = c then s else if G.Adj c v then 1 else 0
  have pos : ∀ v, 0 ≤ x v := fun v => by
    simp only [x]; split_ifs <;> positivity
  have key := edges_le G x pos (G.neighborFinset c) (fun _ => c)
    (fun v => if v = c then 0 else 1)
    (by intro v hv; simp at hv; simp [hv.symm, hv.ne'])
  have left : ∑ v ∈ G.neighborFinset c, x v * x c = s ^ 2 * s := by
    rw [hs, ← G.card_neighborFinset_eq_degree c, ← nsmul_eq_mul]
    refine Finset.sum_eq_card_nsmul fun v hv => ?_
    simp at hv
    simp [x, hv, hv.ne']
  have right : ∑ v, x v ^ 2 = 2 * s ^ 2 := by
    rw [← Finset.add_sum_erase _ _ (Finset.mem_univ c)]
    have : ∑ v ∈ Finset.univ.erase c, x v ^ 2 = s ^ 2 := by
      rw [hs, ← G.card_neighborFinset_eq_degree c,
        Finset.card_eq_sum_ones, Nat.cast_sum]
      symm
      refine Finset.sum_subset_zero_on_sdiff ?_ ?_ ?_
      · intro v; simp; exact fun h => h.ne'
      · intro v; simp +contextual [x]
      · intro v hv
        simp at hv
        simp [x, hv, hv.ne']
    simp only [this, x, ite_true]
    ring
  rw [left, right] at key
  nlinarith [pow_pos h 2]
