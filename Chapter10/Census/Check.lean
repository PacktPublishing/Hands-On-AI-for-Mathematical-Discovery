import Discovery.Eigenvalue
import Discovery.Matching
import Discovery.Tree

/-! The check of one tree, and the proof that it can be trusted. -/

/-- Compute `x`, then continue with the result. -/
def force {α : Type} (x : ℕ) (k : ℕ → α) : α :=
  match x with
  | 0 => k 0
  | m + 1 => k (m + 1)

@[simp] theorem force_eq {α : Type} (x : ℕ) (k : ℕ → α) :
    force x k = k x := by
  cases x <;> rfl

/-- The parent of `v`: digit `v` of the number `P` in base 32. -/
def par (P v : ℕ) : ℕ := (P >>> (5 * v)) &&& 31

/-- Go from vertex `i` down to 1 and match every vertex with its
parent if both are free. `used` has one bit for each vertex. -/
def matched (P : ℕ) : ℕ → ℕ → ℕ
  | 0, _ => 0
  | i + 1, used =>
    force (par P (i + 1)) fun p =>
    force (1 <<< (i + 1) ||| 1 <<< p) fun edge =>
    bif Nat.ble p i && Nat.beq (used &&& edge) 0
      then matched P i (used ||| edge) + 1
      else matched P i used

/-- The number of children of `c` among the next `j` vertices. -/
def children (P c : ℕ) : ℕ → ℕ
  | 0 => 0
  | j + 1 => bif Nat.beq (par P (c + 1 + j)) c
      then children P c j + 1 else children P c j

/-- In whole numbers: `√N ≤ √D + k`. -/
def good (N D k : ℕ) : Bool :=
  Nat.ble N (D + k * k) ||
    Nat.ble ((N - D - k * k) * (N - D - k * k)) (4 * (k * k) * D)

/-- Is there a vertex of large degree among the first `j`? -/
def hub (n P k : ℕ) : ℕ → Bool
  | 0 => false
  | j + 1 => hub n P k j ||
      good (n - 1) (children P j (n - 1 - j) +
        bif Nat.blt (par P j) j then 1 else 0) k

/-- Does the degree bound prove the conjecture for this tree? -/
def check (n P : ℕ) : Bool :=
  match matched P (n - 1) 0 with
  | 0 => false
  | k + 1 => good (n - 1) 0 k || hub n P k n

theorem good_sound {N D k : ℕ} (h : good N D k) :
    √(N : ℝ) ≤ √(D : ℝ) + k := by
  have hD : √(D : ℝ) ^ 2 = D := Real.sq_sqrt (Nat.cast_nonneg _)
  have h0 := Real.sqrt_nonneg (D : ℝ)
  have k0 : (0 : ℝ) ≤ k := Nat.cast_nonneg _
  rw [Real.sqrt_le_left (by positivity)]
  simp only [good, Bool.or_eq_true, Nat.ble_eq] at h
  rcases le_total N (D + k * k) with h1 | h1
  · have h1 : (N : ℝ) ≤ D + k * k := by exact_mod_cast h1
    nlinarith [mul_nonneg h0 k0]
  · have h2 : (N - D - k * k) * (N - D - k * k) ≤
        4 * (k * k) * D := by
      rcases h with h | h
      · simp [Nat.sub_sub, Nat.sub_eq_zero_of_le h]
      · exact h
    obtain ⟨e, rfl⟩ := Nat.exists_eq_add_of_le h1
    have h2 : (e : ℝ) * e ≤ 4 * (k * k) * D := by
      rw [Nat.sub_sub, Nat.add_sub_cancel_left] at h2
      exact_mod_cast h2
    have : (e : ℝ) ≤ 2 * k * √(D : ℝ) :=
      abs_le_of_sq_le_sq' (by nlinarith) (by positivity) |>.2
    push_cast
    nlinarith

theorem free_of_and_eq_zero {used a b : ℕ}
    (h : used &&& (1 <<< a ||| 1 <<< b) = 0) :
    used.testBit a = false ∧ used.testBit b = false := by
  have ha := congrArg (Nat.testBit · a) h
  have hb := congrArg (Nat.testBit · b) h
  simp [Nat.testBit_shiftLeft] at ha hb
  exact ⟨ha, hb⟩

/-- What `matched` counts is a matching. -/
theorem matched_sound (P i used : ℕ) :
    ∃ M : Finset ℕ, M.card = matched P i used ∧
      (∀ v ∈ M, v ≤ i ∧ par P v < v ∧
        used.testBit v = false ∧ used.testBit (par P v) = false) ∧
      ∀ v ∈ M, ∀ w ∈ M, v ≠ w →
        v ≠ par P w ∧ par P v ≠ par P w := by
  induction i generalizing used with
  | zero => exact ⟨∅, by simp [matched]⟩
  | succ i ih =>
    simp only [matched, force_eq]
    set p := par P (i + 1) with hp
    cases h : Nat.ble p i &&
      Nat.beq (used &&& (1 <<< (i + 1) ||| 1 <<< p)) 0
    · obtain ⟨M, card, free, disjoint⟩ := ih used
      exact ⟨M, card, fun v hv => by grind, disjoint⟩
    · obtain ⟨M, card, free, disjoint⟩ :=
        ih (used ||| (1 <<< (i + 1) ||| 1 <<< p))
      simp only [Bool.and_eq_true, Nat.ble_eq, Nat.beq_eq] at h
      have bits := free_of_and_eq_zero h.2
      have other : ∀ v ∈ M,
          v ≠ p ∧ par P v ≠ i + 1 ∧ par P v ≠ p ∧
          used.testBit v = false ∧
          used.testBit (par P v) = false := by
        intro v hv
        have := free v hv
        simp [Nat.testBit_shiftLeft] at this
        grind
      refine ⟨insert (i + 1) M, ?_, ?_, ?_⟩
      · rw [Finset.card_insert_of_notMem, card, Bool.cond_true]
        exact fun hv => by have := free _ hv; omega
      · grind
      · intro a ha b hb hab
        rcases Finset.mem_insert.mp ha with rfl | haM <;>
          rcases Finset.mem_insert.mp hb with rfl | hbM
        · exact absurd rfl hab
        · have := other b hbM
          exact ⟨this.2.1.symm, this.2.2.1.symm⟩
        · have := other a haM
          exact ⟨this.1, this.2.2.1⟩
        · exact disjoint a haM b hbM hab

/-- What `children` counts are children: vertices after `c`. -/
theorem children_sound (P c j : ℕ) :
    ∃ S : Finset ℕ, S.card = children P c j ∧
      ∀ v ∈ S, c < v ∧ v ≤ c + j ∧ par P v = c := by
  induction j with
  | zero => exact ⟨∅, by simp [children]⟩
  | succ j ih =>
    obtain ⟨S, card, hS⟩ := ih
    rw [children]
    cases h : Nat.beq (par P (c + 1 + j)) c
    · exact ⟨S, card, fun v hv => by grind⟩
    · refine ⟨insert (c + 1 + j) S, ?_, ?_⟩
      · rw [Finset.card_insert_of_notMem, card, Bool.cond_true]
        exact fun hv => by have := hS _ hv; omega
      · have := Nat.eq_of_beq_eq_true h
        grind

theorem matched_le (n P : ℕ) (hn : 0 < n) :
    matched P (n - 1) 0 ≤ matchingNumber (treeOn n (par P)) := by
  obtain ⟨M, card, free, disjoint⟩ := matched_sound P (n - 1) 0
  have lt : ∀ v ∈ M, v < n := fun v hv => by
    have := free v hv
    omega
  let up : Fin n → Fin n := fun v => ⟨par P v % n, Nat.mod_lt _ hn⟩
  have up_eq : ∀ v ∈ M.attachFin lt, (up v : ℕ) = par P v := by
    intro v hv
    have := free v ((Finset.mem_attachFin lt).mp hv)
    exact Nat.mod_eq_of_lt (by omega)
  rw [← card, ← Finset.card_attachFin M lt]
  refine card_le_matchingNumber up _ (fun v hv => ⟨?_, ?_⟩) ?_
  · have := free v ((Finset.mem_attachFin lt).mp hv)
    have := up_eq v hv
    exact fun h => by rw [← h] at this; omega
  · exact .inl (up_eq v hv).symm
  · intro v hv w hw hvw
    have := disjoint v ((Finset.mem_attachFin lt).mp hv) w
      ((Finset.mem_attachFin lt).mp hw) (Fin.val_ne_of_ne hvw)
    rwa [← Fin.val_ne_iff, ← Fin.val_ne_iff, up_eq v hv, up_eq w hw]

theorem children_le (n P : ℕ) (c : Fin n) :
    children P c (n - 1 - c) +
        (bif Nat.blt (par P c) c then 1 else 0)
      ≤ (treeOn n (par P)).degree c := by
  obtain ⟨S, card, hS⟩ := children_sound P c (n - 1 - c)
  have lt : ∀ v ∈ S, v < n := fun v hv => by
    have := hS v hv
    omega
  have sub : S.attachFin lt ⊆
      (treeOn n (par P)).neighborFinset c := by
    intro v hv
    have := hS v ((Finset.mem_attachFin lt).mp hv)
    rw [SimpleGraph.mem_neighborFinset]
    exact ⟨Fin.ne_of_lt this.1, .inr this.2.2⟩
  rw [← SimpleGraph.card_neighborFinset_eq_degree, ← card,
    ← Finset.card_attachFin S lt]
  cases h : Nat.blt (par P c) c
  · exact Finset.card_le_card sub
  · have h : par P c < c := by simpa [Nat.blt_eq] using h
    let u : Fin n := ⟨par P c, h.trans c.2⟩
    have new : u ∉ S.attachFin lt := fun hu => by
      have := hS _ ((Finset.mem_attachFin lt).mp hu)
      simp only [u] at this
      omega
    rw [Bool.cond_true, ← Finset.card_insert_of_notMem new]
    refine Finset.card_le_card (Finset.insert_subset ?_ sub)
    rw [SimpleGraph.mem_neighborFinset]
    exact ⟨Fin.ne_of_gt h, .inl rfl⟩

theorem hub_sound (n P k j : ℕ) (hj : j ≤ n) (h : hub n P k j) :
    ∃ (c : Fin n) (D : ℕ), D ≤ (treeOn n (par P)).degree c ∧
      good (n - 1) D k := by
  induction j with
  | zero => simp [hub] at h
  | succ j ih =>
    rw [hub, Bool.or_eq_true] at h
    rcases h with h | h
    · exact ih (by omega) h
    · exact ⟨⟨j, hj⟩, _, children_le n P ⟨j, hj⟩, h⟩

/-- A tree that passes the check satisfies the conjecture. -/
theorem check_sound (n P : ℕ) (hn : 0 < n) (h : check n P) :
    Holds (treeOn n (par P)) := by
  have : Nonempty (Fin n) := ⟨⟨0, hn⟩⟩
  have hM := matched_le n P hn
  unfold check at h
  split at h
  · simp at h
  next k hk =>
  have hM : (k : ℝ) + 1 ≤ matchingNumber (treeOn n (par P)) := by
    exact_mod_cast hk ▸ hM
  have card : (Fintype.card (Fin n) : ℝ) - 1 = (n - 1 : ℕ) := by
    rw [Fintype.card_fin, Nat.cast_sub hn, Nat.cast_one]
  rw [Holds, card]
  rcases Bool.or_eq_true _ _ ▸ h with h | h
  · have := good_sound h
    have := lambdaOne_nonneg (treeOn n (par P))
    simp at *
    linarith
  · obtain ⟨c, D, hD, h⟩ := hub_sound n P k n le_rfl h
    have := good_sound h
    have := sqrt_degree_le (treeOn n (par P)) c
    have : √(D : ℝ) ≤ √((treeOn n (par P)).degree c : ℝ) := by
      gcongr
    linarith
