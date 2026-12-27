import Discovery.Defs

/-- The graph on `0, 1, ..., n - 1` that a function of parents
describes: every vertex `i > 0` is joined to `p i`. -/
def treeOn (n : ℕ) (p : ℕ → ℕ) : SimpleGraph (Fin n) where
  Adj i j := i ≠ j ∧ (p i = j ∨ p j = i)
  symm := ⟨fun _ _ h => ⟨h.1.symm, h.2.symm⟩⟩
  loopless := ⟨fun _ h => h.1 rfl⟩

instance (n : ℕ) (p : ℕ → ℕ) : DecidableRel (treeOn n p).Adj :=
  fun i j =>
    inferInstanceAs (Decidable (i ≠ j ∧ (p i = j ∨ p j = i)))

/-- If parents come before children, the graph is connected. -/
theorem treeOn_connected (n : ℕ) (p : ℕ → ℕ) (h0 : 0 < n)
    (h : ∀ i < n, 0 < i → p i < i) : (treeOn n p).Connected := by
  have root : ∀ k (hk : k < n),
      (treeOn n p).Reachable ⟨k, hk⟩ ⟨0, h0⟩ := by
    intro k
    induction k using Nat.strong_induction_on with
    | _ k ih =>
      intro hk
      rcases Nat.eq_zero_or_pos k with rfl | pos
      · exact .refl _
      · have lt := h k hk pos
        have up : (treeOn n p).Adj ⟨k, hk⟩ ⟨p k, lt.trans hk⟩ :=
          ⟨Fin.ne_of_gt lt, .inl rfl⟩
        exact up.reachable.trans (ih _ lt _)
  have : Nonempty (Fin n) := ⟨⟨0, h0⟩⟩
  exact ⟨fun v w => (root v v.2).trans (root w w.2).symm⟩
