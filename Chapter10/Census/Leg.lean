import Census.Walk

open Lean Elab Command

namespace Walk

/-- The graph behind the level code `H`. -/
abbrev tree (n H : ℕ) : SimpleGraph (Fin n) :=
  treeOn n (par (parents n H (n - 1) 0 0))

/-- The trees on `n ≤ 18` vertices that fail the check. -/
def openTrees : ℕ → List ℕ
  | 13 => [0x122222122222]
  | 15 => [0x12222221222222]
  | 16 => [0x122222221222222, 0x122222221111111]
  | 17 => [0x1222222212222222]
  | 18 => [0x12222222212222222, 0x12222222211111111]
  | _ => []

/-- The codes of `f` trees, from `H` on, and the code after them. -/
def visits (n : ℕ) : ℕ → ℕ → List ℕ
  | 0, _ => []
  | f + 1, H => H :: visits n f (next n H)

def after (n : ℕ) : ℕ → ℕ → ℕ
  | 0, H => H
  | f + 1, H => after n f (next n H)

/-- Check `f` trees. The result is the code after them, or 2, which
is no level code, if a tree fails. -/
def scan (n : ℕ) : ℕ → ℕ → ℕ
  | 0, H => H
  | f + 1, H =>
    bif force (parents n H (n - 1) 0 0) (check n) ||
        (openTrees n).contains H
      then force (next n H) (scan n f) else 2

/-- From `H`, a walk of `f` steps ends at `E`, and every tree on
the way, apart from the open ones, satisfies the conjecture. -/
def Leg (n f H E : ℕ) : Prop :=
  (∀ G ∈ visits n f H, G ∉ openTrees n → Holds (tree n G)) ∧
    after n f H = E

theorem leg_of_scan {n f H E : ℕ} (hn : 0 < n)
    (h : scan n f H = E) (hE : E ≠ 2) : Leg n f H E := by
  induction f generalizing H with
  | zero => exact ⟨by simp [visits], h⟩
  | succ f ih =>
    rw [scan, force_eq, force_eq] at h
    cases ok : check n (parents n H (n - 1) 0 0) ||
        (openTrees n).contains H
    · rw [ok, Bool.cond_false] at h
      exact absurd h.symm hE
    · rw [ok, Bool.cond_true] at h
      obtain ⟨good, last⟩ := ih h
      refine ⟨fun G hG hopen => ?_, last⟩
      rcases List.mem_cons.mp hG with rfl | hG
      · refine check_sound n _ hn ?_
        simpa [hopen] using ok
      · exact good G hG hopen

theorem Leg.trans {n f g H E F : ℕ} (h : Leg n f H E)
    (h' : Leg n g E F) : Leg n (f + g) H F := by
  obtain ⟨h1, rfl⟩ := h
  obtain ⟨h2, rfl⟩ := h'
  induction f generalizing H with
  | zero => simpa [Leg, after] using h2
  | succ f ih =>
    have := ih (fun G hG => h1 G (List.mem_cons_of_mem _ hG)) h2
    rw [Nat.add_right_comm]
    refine ⟨fun G hG => ?_, this.2⟩
    rcases List.mem_cons.mp hG with rfl | hG
    · exact h1 G (List.mem_cons_self ..)
    · exact this.1 G hG

theorem Leg.all {n f H E : ℕ} (h : Leg n f H E)
    (hopen : ∀ G ∈ openTrees n, Holds (tree n G)) :
    ∀ G ∈ visits n f H, Holds (tree n G) := fun G hG =>
  (Classical.em (G ∈ openTrees n)).elim (hopen G) (h.1 G hG)

/-- `census n by s` walks through all trees on `n` vertices, proves
one theorem for every `s` of them, and joins the theorems. -/
elab "census " n:num " by " s:num : command => do
  let size := s.getNat
  let order := n.getNat
  let mut H := first order
  let mut total := 0
  let mut legs : Array (Ident × ℕ) := #[]
  repeat
    let mut E := H
    let mut f := 0
    while f < size && E != 0 do
      E := next order E
      f := f + 1
    let name := mkIdent (.mkSimple s!"leg{order}_{legs.size}")
    elabCommand (← `(theorem $name : Leg $n $(quote f) $(quote H)
      $(quote E) := leg_of_scan (by decide) (by decide +kernel)
        (by decide)))
    legs := legs.push (name, f)
    total := total + f
    H := E
    if E == 0 then break
  let join ← legs.pop.foldrM (init := ← `($(legs.back!.1)))
    fun (name, _) acc => `(Leg.trans $name $acc)
  let start := quote (first order)
  let name := mkIdent (.mkSimple s!"census{order}")
  elabCommand (← `(theorem $name :
      Leg $n $(quote total) (first $n) 0 := by
    have : first $n = $start := by decide +kernel
    rw [this]
    exact $join))

end Walk
