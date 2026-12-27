import Mathlib.Combinatorics.SimpleGraph.Metric
import Discovery.Defs
import Discovery.Greedy

variable {V : Type*} {G : SimpleGraph V}

/-- A matching is never larger than a set of vertices that touches
every edge. -/
theorem matching_le_cover (C : Finset V)
    (hC : ∀ v w, G.Adj v w → v ∈ C ∨ w ∈ C) (M : G.Subgraph)
    (hM : M.IsMatching) : M.edgeSet.ncard ≤ C.card := by
  rcases isEmpty_or_nonempty V with _ | _
  · simp [Set.eq_empty_of_isEmpty]
  have touch : ∀ e ∈ M.edgeSet, ∃ v ∈ C, v ∈ e := by
    intro e
    induction e with
    | mk v w =>
      intro he
      rcases hC v w (M.adj_sub he) with h | h
      · exact ⟨v, h, by simp⟩
      · exact ⟨w, h, by simp⟩
  choose! f hfC hfe using touch
  rw [← Set.ncard_coe_finset]
  refine Set.ncard_le_ncard_of_injOn f hfC ?_ C.finite_toSet
  intro e he e' he' h
  have key : ∀ e ∈ M.edgeSet, ∀ v ∈ e,
      ∃ w, e = s(v, w) ∧ M.Adj v w := by
    intro e he v hv
    obtain ⟨w, rfl⟩ := hv
    exact ⟨w, rfl, he⟩
  obtain ⟨w, hw, a⟩ := key e he _ (hfe e he)
  obtain ⟨w', hw', a'⟩ := key e' he' _ (hfe e' he')
  rw [h] at a hw
  exact hw.trans (hM.eq_of_adj_left a a' ▸ hw'.symm)

theorem matchingNumber_le (C : Finset V)
    (hC : ∀ v w, G.Adj v w → v ∈ C ∨ w ∈ C) :
    matchingNumber G ≤ C.card :=
  csSup_le' fun _ ⟨M, hM, h⟩ => h ▸ matching_le_cover C hC M hM

/-- Disjoint edges `{v, p v}`, one for each `v` in `M`, bound the
matching number from below. -/
theorem card_le_matchingNumber [Fintype V] [DecidableEq V]
    (p : V → V) (M : Finset V) (adj : ∀ v ∈ M, G.Adj v (p v))
    (disjoint : ∀ v ∈ M, ∀ w ∈ M, v ≠ w → v ≠ p w ∧ p v ≠ p w) :
    M.card ≤ matchingNumber G := by
  let N : G.Subgraph :=
    ⨆ v : M, G.subgraphOfAdj (adj v v.2)
  have hN : N.IsMatching := by
    refine .iSup (fun v => .subgraphOfAdj _) fun v w hvw => ?_
    have hvw := Subtype.coe_ne_coe.mpr hvw
    have h1 := disjoint v v.2 w w.2 hvw
    have h2 := disjoint w w.2 v v.2 hvw.symm
    simp only [SimpleGraph.support_subgraphOfAdj]
    grind
  have hcard : N.edgeSet.ncard = M.card := by
    have : N.edgeSet = (fun v => s(v, p v)) '' M := by
      ext e
      simp [N, eq_comm]
    rw [this, Set.InjOn.ncard_image, Set.ncard_coe_finset]
    intro v hv w hw h
    by_contra hvw
    have := disjoint v hv w hw hvw
    simp only [Sym2.eq_iff] at h
    grind
  refine le_csSup ⟨Fintype.card V, ?_⟩ ⟨N, hN, hcard⟩
  rintro _ ⟨M', hM', rfl⟩
  exact matching_le_cover Finset.univ (by simp) M' hM'

theorem exists_parent (hG : G.Connected) (r v : V) (h : v ≠ r) :
    ∃ w, G.Adj v w ∧ G.dist w r < G.dist v r := by
  obtain ⟨q, hq⟩ := hG.exists_walk_length_eq_dist v r
  cases q with
  | nil => exact absurd rfl h
  | cons a q =>
    refine ⟨_, a, ?_⟩
    have := SimpleGraph.dist_le q
    simp at hq
    omega
variable [Fintype V] [DecidableEq V]

/-- A connected graph has a tree of parents, and a set `C` that
touches all its edges and is no larger than the matching number. -/
theorem skeleton (hG : G.Connected) (r : V) :
    ∃ (p : V → V) (C : Finset V),
      (∀ v, v ≠ r → G.Adj v (p v) ∧ G.dist (p v) r < G.dist v r) ∧
      (∀ v, v ≠ r → v ∈ C ∨ p v ∈ C) ∧
      C.card ≤ matchingNumber G := by
  choose! p hp using exists_parent hG r
  obtain ⟨M, hM, disjoint, cover⟩ := greedy p (G.dist · r)
    (Finset.univ.erase r) (by simp; exact fun v hv => (hp v hv).2)
  refine ⟨p, M.image p, hp, by simpa using cover, ?_⟩
  calc (M.image p).card ≤ M.card := Finset.card_image_le
    _ ≤ matchingNumber G := card_le_matchingNumber p M
        (fun v hv => (hp v (Finset.ne_of_mem_erase (hM hv))).1)
        disjoint

/-- Each vertex of `C` touches at most `Δ` of the `n - 1` edges. -/
theorem card_le_cover [DecidableRel G.Adj] (r : V) (p : V → V)
    (d : V → ℕ) (C : Finset V)
    (hp : ∀ v, v ≠ r → G.Adj v (p v) ∧ d (p v) < d v)
    (cover : ∀ v, v ≠ r → v ∈ C ∨ p v ∈ C) :
    Fintype.card V ≤ C.card * G.maxDegree + 1 := by
  -- the edge of `v`, seen from its end in `C`
  let f : V → (_ : V) × V := fun v =>
    if v ∈ C then ⟨v, p v⟩ else ⟨p v, v⟩
  have count : (Finset.univ.erase r).card ≤
      (C.sigma fun c => G.neighborFinset c).card := by
    refine Finset.card_le_card_of_injOn f ?_ ?_
    · intro v hv
      have hv : v ≠ r := by simpa using hv
      have := cover v hv
      have := (hp v hv).1
      by_cases h : v ∈ C <;> simp_all [f, SimpleGraph.adj_comm]
    · intro v hv w hw h
      have hv := (hp v (by simpa using hv)).2
      have hw := (hp w (by simpa using hw)).2
      by_cases h1 : v ∈ C <;> by_cases h2 : w ∈ C <;>
        simp only [f, h1, h2, ite_true, ite_false, Sigma.mk.injEq,
          heq_eq_eq] at h <;> grind
  have : (C.sigma fun c => G.neighborFinset c).card ≤
      C.card * G.maxDegree := by
    rw [Finset.card_sigma]
    exact Finset.sum_le_card_nsmul _ _ _ fun c _ => by
      simpa using G.degree_le_maxDegree c
  simp only [Finset.card_erase_of_mem (Finset.mem_univ r),
    Finset.card_univ] at count
  omega

theorem card_le [DecidableRel G.Adj] (hG : G.Connected) :
    Fintype.card V ≤ matchingNumber G * G.maxDegree + 1 := by
  obtain ⟨r⟩ := hG.nonempty
  obtain ⟨p, C, hp, cover, small⟩ := skeleton hG r
  have := card_le_cover r p (G.dist · r) C hp cover
  have := Nat.mul_le_mul_right G.maxDegree small
  omega
