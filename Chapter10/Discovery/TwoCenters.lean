import Discovery.Eigenvalue
import Discovery.Matching

variable {V : Type*} [Fintype V] [DecidableEq V]
  (G : SimpleGraph V) [DecidableRel G.Adj]

omit [Fintype V] in
/-- Bound a sum by its terms on `T` and by `s` elsewhere. -/
theorem sum_ge (S T : Finset V) (f : V → ℝ) (s : ℝ) (hT : T ⊆ S)
    (h : ∀ v ∈ S, v ∉ T → s ≤ f v) :
    s * (S.card - T.card) + ∑ v ∈ T, f v ≤ ∑ v ∈ S, f v := by
  rw [← Finset.sum_sdiff hT,
    ← Nat.cast_sub (Finset.card_le_card hT),
    ← Finset.card_sdiff_of_subset hT, mul_comm, ← nsmul_eq_mul]
  gcongr
  exact Finset.card_nsmul_le_sum _ _ _ fun v hv =>
    h v (Finset.mem_sdiff.mp hv).1 (Finset.mem_sdiff.mp hv).2

/-- A tree of parents in `G` with root `r`, whose edges all touch
one of the two vertices `a` and `b`. -/
structure TwoCenters (r a b : V) (p : V → V) (d : V → ℕ) :
    Prop where
  up : ∀ v, v ≠ r → G.Adj v (p v) ∧ d (p v) < d v
  root : ∀ v, d v = 0 ↔ v = r
  ne : a ≠ b
  cover : ∀ v, v ≠ r → (v = a ∨ v = b) ∨ (p v = a ∨ p v = b)
  many : 4 ≤ Fintype.card V

variable {G} {r a b : V} {p : V → V} {d : V → ℕ}

theorem card_erase (r : V) :
    ((Finset.univ.erase r).card : ℝ) = Fintype.card V - 1 := by
  have : 1 ≤ Fintype.card V := Fintype.card_pos_iff.mpr ⟨r⟩
  rw [Finset.card_erase_of_mem (Finset.mem_univ r),
    Finset.card_univ, Nat.cast_sub this, Nat.cast_one]

/-- First case: an edge `{e, p e}` joins the two centers. -/
theorem TwoCenters.adjacent (h : TwoCenters G r a b p d) (e : V)
    (he : e ≠ r) (h1 : e = a ∨ e = b) (h2 : p e = a ∨ p e = b) :
    1 / 2 + √((Fintype.card V - 2) / 2 : ℝ) ≤ lambdaOne G := by
  have many : (4 : ℝ) ≤ Fintype.card V := by exact_mod_cast h.many
  set s := √((Fintype.card V - 2) / 2 : ℝ)
  have hs : s ^ 2 = (Fintype.card V - 2) / 2 :=
    Real.sq_sqrt (by linarith)
  have hs1 : 1 ≤ s := Real.one_le_sqrt.mpr (by linarith)
  let x : V → ℝ := fun v => if v = a ∨ v = b then s else 1
  have pos : ∀ v, 0 ≤ x v := fun v => by
    simp only [x]; split_ifs <;> linarith
  have key := edges_le G x pos (Finset.univ.erase r) p d
    fun v hv => h.up v (Finset.ne_of_mem_erase hv)
  have left := sum_ge (Finset.univ.erase r) {e}
    (fun v => x v * x (p v)) s (by simpa using he) fun v hv _ => by
      by_cases h1 : v = a ∨ v = b
      · by_cases h2 : p v = a ∨ p v = b <;>
          simp only [x, h1, h2, ite_true, ite_false] <;> nlinarith
      · have hv := Finset.ne_of_mem_erase hv
        have h2 := (h.cover v hv).resolve_left h1
        simp only [x, h1, h2, ite_true, ite_false]
        linarith
  have top : x e * x (p e) = s * s := by simp [x, h1, h2]
  have right : ∑ v, x v ^ 2 = 4 * s ^ 2 := by
    have : ∀ v, x v ^ 2 = 1 + (if v = a then s ^ 2 - 1 else 0)
        + (if v = b then s ^ 2 - 1 else 0) := fun v => by
      have := h.ne
      simp only [x]
      split_ifs <;> first | ring1 | (exfalso; grind)
    simp only [this, Finset.sum_add_distrib, Finset.sum_ite_eq',
      Finset.mem_univ, ite_true, Finset.sum_const, nsmul_eq_mul,
      Finset.card_univ]
    linarith
  rw [Finset.sum_singleton, top, card_erase, Finset.card_singleton,
    Nat.cast_one] at left
  rw [right] at key
  nlinarith

omit [DecidableRel G.Adj] in
/-- If no edge joins the centers, they share a neighbor `m`: the
walk from `b` toward the root passes `m` and then `a`, unless `m`
is the root. -/
theorem TwoCenters.shared (h : TwoCenters G r a b p d)
    (hle : d a ≤ d b)
    (two : ∀ v, v ≠ r → ¬((v = a ∨ v = b) ∧ (p v = a ∨ p v = b))) :
    b ≠ r ∧ ∃ m e, m ≠ a ∧ m ≠ b ∧ p b = m ∧ e ≠ r ∧ e ≠ b ∧
      ((e = m ∧ p e = a) ∨ (e = a ∧ p e = m)) := by
  have hb : b ≠ r := fun hb => by
    have := (h.root b).mpr hb
    exact h.ne (((h.root a).mp (by omega)).trans hb.symm)
  obtain ⟨m, hm⟩ : ∃ m, p b = m := ⟨_, rfl⟩
  have up := (h.up b hb).2
  have mab : m ≠ a ∧ m ≠ b := by have := two b hb; grind
  refine ⟨hb, m, ?_⟩
  by_cases hmr : m = r
  · have har : a ≠ r := fun h => mab.1 (hmr.trans h.symm)
    refine ⟨a, mab.1, mab.2, hm, har, h.ne, .inr ⟨rfl, ?_⟩⟩
    by_contra hpa
    have hpr : p a ≠ r := fun h => hpa (h.trans hmr.symm)
    have := (h.up a har).2
    have := (h.up _ hpr).2
    have := two a har
    have := h.cover _ hpr
    grind
  · have := (h.up m hmr).2
    have := h.cover m hmr
    exact ⟨m, mab.1, mab.2, hm, hmr, mab.2, .inl ⟨rfl, by grind⟩⟩

theorem sum_sq {m : V} (s : ℝ) (hab : a ≠ b) (ma : m ≠ a)
    (mb : m ≠ b) :
    ∑ v, (if v = a ∨ v = b then s else if v = m then 2 else 1) ^ 2 =
      2 * s ^ 2 + (Fintype.card V + 1) := by
  have : ∀ v, (if v = a ∨ v = b then s else
      if v = m then 2 else 1) ^ 2 =
      1 + (if v = a then s ^ 2 - 1 else 0)
        + (if v = b then s ^ 2 - 1 else 0)
        + (if v = m then 3 else 0) := fun v => by
    split_ifs <;> first | ring1 | (exfalso; grind)
  simp only [this, Finset.sum_add_distrib, Finset.sum_ite_eq',
    Finset.mem_univ, ite_true, Finset.sum_const, nsmul_eq_mul,
    Finset.card_univ]
  ring

/-- Second case: the centers share a neighbor. -/
theorem TwoCenters.apart (h : TwoCenters G r a b p d)
    (hle : d a ≤ d b)
    (two : ∀ v, v ≠ r → ¬((v = a ∨ v = b) ∧ (p v = a ∨ p v = b))) :
    √((Fintype.card V + 1) / 2 : ℝ) ≤ lambdaOne G := by
  obtain ⟨hb, m, e, ma, mb, hm, her, heb, mid⟩ := h.shared hle two
  have many : (4 : ℝ) ≤ Fintype.card V := by exact_mod_cast h.many
  set s := √((Fintype.card V + 1) / 2 : ℝ)
  have hs : s ^ 2 = (Fintype.card V + 1) / 2 :=
    Real.sq_sqrt (by linarith)
  have hs1 : 1 ≤ s := Real.one_le_sqrt.mpr (by linarith)
  let x : V → ℝ := fun v =>
    if v = a ∨ v = b then s else if v = m then 2 else 1
  have pos : ∀ v, 0 ≤ x v := fun v => by
    simp only [x]; split_ifs <;> linarith
  have key := edges_le G x pos (Finset.univ.erase r) p d
    fun v hv => h.up v (Finset.ne_of_mem_erase hv)
  have left := sum_ge (Finset.univ.erase r) {b, e}
    (fun v => x v * x (p v)) s (by grind) fun v hv _ => by
      have hv := Finset.ne_of_mem_erase hv
      by_cases h1 : v = a ∨ v = b
      · have h2 : ¬(p v = a ∨ p v = b) :=
          fun h2 => two v hv ⟨h1, h2⟩
        simp only [x, h1, h2, ite_true, ite_false]
        split_ifs <;> linarith
      · have h2 := (h.cover v hv).resolve_left h1
        simp only [x, h1, h2, ite_true, ite_false]
        split_ifs <;> linarith
  have xa : x a = s := by simp [x]
  have xb : x b = s := by simp [x]
  have xm : x m = 2 := by simp [x, ma, mb]
  have top : x b * x (p b) + x e * x (p e) = 4 * s := by
    rcases mid with ⟨h1, h2⟩ | ⟨h1, h2⟩ <;>
      rw [h2, h1, hm, xa, xb, xm] <;> ring
  have right : ∑ v, x v ^ 2 = 4 * s ^ 2 := by
    rw [sum_sq s h.ne ma mb]
    linarith
  rw [Finset.sum_pair heb.symm, top, card_erase,
    Finset.card_pair heb.symm, Nat.cast_ofNat] at left
  rw [right] at key
  nlinarith
