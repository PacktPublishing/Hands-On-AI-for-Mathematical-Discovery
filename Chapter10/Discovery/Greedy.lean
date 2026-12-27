import Mathlib.Data.Finset.Max

/-- Every vertex `v` of `S` hangs below its parent `p v`: the
parent is closer to the root, as the depth `d` says. Then some of
the edges `{v, p v}` are pairwise disjoint, and their upper ends
touch every edge. -/
theorem greedy {V : Type*} [DecidableEq V] (p : V → V) (d : V → ℕ)
    (S : Finset V) (hd : ∀ v ∈ S, d (p v) < d v) :
    ∃ M ⊆ S,
      (∀ v ∈ M, ∀ w ∈ M, v ≠ w → v ≠ p w ∧ p v ≠ p w) ∧
      ∀ v ∈ S, v ∈ M.image p ∨ p v ∈ M.image p := by
  induction S using Finset.strongInduction with
  | H S ih =>
    rcases S.eq_empty_or_nonempty with rfl | hS
    · exact ⟨∅, by simp⟩
    -- a deepest vertex `v`; its edge joins the matching
    obtain ⟨v, hv, deepest⟩ := S.exists_max_image d hS
    -- drop every edge that touches the parent of `v`
    let R := S.filter fun w => w ≠ p v ∧ p w ≠ p v
    have hR : R ⊂ S := by
      refine Finset.filter_ssubset.mpr ⟨v, hv, by simp⟩
    obtain ⟨M, hMR, disjoint, cover⟩ :=
      ih R hR fun w hw => hd w (Finset.mem_filter.mp hw).1
    have inR : ∀ w ∈ M, w ∈ S ∧ w ≠ p v ∧ p w ≠ p v :=
      fun w hw => Finset.mem_filter.mp (hMR hw)
    have notParent : ∀ w ∈ M, v ≠ p w := by
      rintro w hw rfl
      have := hd w (inR w hw).1
      have := deepest w (inR w hw).1
      omega
    refine ⟨insert v M, ?_, ?_, ?_⟩
    · grind
    · intro a ha b hb hab
      rcases Finset.mem_insert.mp ha with rfl | haM <;>
        rcases Finset.mem_insert.mp hb with rfl | hbM
      · exact absurd rfl hab
      · exact ⟨notParent b hbM, (inR b hbM).2.2.symm⟩
      · exact (inR a haM).2
      · exact disjoint a haM b hbM hab
    · intro w hw
      by_cases h : w ≠ p v ∧ p w ≠ p v
      · have := cover w (Finset.mem_filter.mpr ⟨hw, h⟩)
        grind
      · grind
