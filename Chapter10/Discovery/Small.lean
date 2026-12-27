import Discovery.Refutation
import Discovery.TwoCenters

/-- Two centers: `√(n - 1) - 1` stays below both square roots of
the lemma as long as `n ≤ 17`. -/
theorem pair {V : Type*} [Fintype V] [DecidableEq V]
    (G : SimpleGraph V) [DecidableRel G.Adj] (hG : G.Connected)
    (r : V) (p : V → V) (C : Finset V) (hC : C.card = 2)
    (hp : ∀ v, v ≠ r → G.Adj v (p v) ∧ G.dist (p v) r < G.dist v r)
    (cover : ∀ v, v ≠ r → v ∈ C ∨ p v ∈ C)
    (h4 : 4 ≤ Fintype.card V) (h17 : Fintype.card V ≤ 17) :
    √(Fintype.card V - 1 : ℝ) + 1 ≤ lambdaOne G + 2 := by
  -- name the centers so that `a` is not farther from the root
  obtain ⟨a, b, ne, rfl, hle⟩ : ∃ a b, a ≠ b ∧ C = {a, b} ∧
      G.dist a r ≤ G.dist b r := by
    obtain ⟨a, b, ne, rfl⟩ := Finset.card_eq_two.mp hC
    rcases le_total (G.dist a r) (G.dist b r) with h | h
    · exact ⟨a, b, ne, rfl, h⟩
    · exact ⟨b, a, ne.symm, Finset.pair_comm a b, h⟩
  have h : TwoCenters G r a b p (G.dist · r) :=
    { up := hp
      root := fun v => hG.dist_eq_zero_iff
      ne := ne
      cover := by simpa using cover
      many := h4 }
  have h17' : (Fintype.card V : ℝ) ≤ 17 := by exact_mod_cast h17
  have h4' : (4 : ℝ) ≤ Fintype.card V := by exact_mod_cast h4
  set n := (Fintype.card V : ℝ)
  have hq : √(n - 1) ^ 2 = n - 1 := Real.sq_sqrt (by linarith)
  have q4 : √(n - 1) ≤ 4 := by
    rw [Real.sqrt_le_left (by norm_num)]; linarith
  have q0 := Real.sqrt_nonneg (n - 1)
  by_cases two : ∃ e, e ≠ r ∧ (e = a ∨ e = b) ∧ (p e = a ∨ p e = b)
  · obtain ⟨e, he, h1, h2⟩ := two
    have := h.adjacent e he h1 h2
    have hs : √((n - 2) / 2) ^ 2 = (n - 2) / 2 :=
      Real.sq_sqrt (by linarith)
    have := Real.sqrt_nonneg ((n - 2) / 2)
    nlinarith
  · have := h.apart hle fun v hv hh => two ⟨v, hv, hh⟩
    have hs : √((n + 1) / 2) ^ 2 = (n + 1) / 2 :=
      Real.sq_sqrt (by linarith)
    have := Real.sqrt_nonneg ((n + 1) / 2)
    nlinarith

/-- No graph with at most 17 vertices refutes the conjecture. -/
theorem holds_small {V : Type*} [Fintype V] [DecidableEq V]
    (G : SimpleGraph V) [DecidableRel G.Adj] (hG : G.Connected)
    (h2 : 2 ≤ Fintype.card V) (h17 : Fintype.card V ≤ 17) :
    Holds G := by
  have := hG.nonempty
  obtain ⟨c, hc⟩ := G.exists_maximal_degree_vertex
  obtain ⟨p, C, hp, cover, small⟩ := skeleton hG c
  have edges := card_le_cover c p (G.dist · c) C hp cover
  have degree := sqrt_degree_le G c
  rw [← hc] at degree
  have h2' : (2 : ℝ) ≤ Fintype.card V := by exact_mod_cast h2
  have h17' : (Fintype.card V : ℝ) ≤ 17 := by exact_mod_cast h17
  have edges : (Fintype.card V : ℝ) ≤ C.card * G.maxDegree + 1 := by
    exact_mod_cast edges
  have small : (C.card : ℝ) ≤ matchingNumber G := by
    exact_mod_cast small
  unfold Holds
  -- `q` and `s` are the two square roots that decide everything
  set n := (Fintype.card V : ℝ)
  set q := √(n - 1)
  set s := √(G.maxDegree : ℝ)
  have hq : q ^ 2 = n - 1 := Real.sq_sqrt (by linarith)
  have hs : s ^ 2 = G.maxDegree := Real.sq_sqrt (Nat.cast_nonneg _)
  have q0 : 0 ≤ q := Real.sqrt_nonneg _
  have s0 : 0 ≤ s := Real.sqrt_nonneg _
  have q4 : q ≤ 4 := by nlinarith
  rw [← hs] at edges
  suffices h : q + 1 ≤ lambdaOne G + C.card by linarith
  rcases Nat.lt_or_ge C.card 5 with h5 | h5
  · interval_cases k : C.card <;> push_cast at edges ⊢
    · linarith
    · nlinarith
    · rcases Nat.lt_or_ge (Fintype.card V) 4 with h3 | h4
      · have : n ≤ 3 := Nat.cast_le_ofNat.mpr (Nat.le_of_lt_succ h3)
        nlinarith
      · exact pair G hG c p C k hp cover h4 h17
    · nlinarith
    · nlinarith
  · have : (5 : ℝ) ≤ C.card := by exact_mod_cast h5
    linarith

/-- The smallest counterexample has 18 vertices. -/
theorem smallest_counterexample :
    (∀ (n : ℕ) (G : SimpleGraph (Fin n)) [DecidableRel G.Adj],
      3 ≤ n → n ≤ 17 → G.Connected → Holds G) ∧
    ∃ p, (treeOn 18 p).Connected ∧ ¬ Holds (treeOn 18 p) :=
  ⟨fun n G _ h3 h17 hG =>
      holds_small G hG (by simp; omega) (by simpa),
    broom, broom_connected, broom_fails⟩
