import Mathlib.Combinatorics.SimpleGraph.AdjMatrix
import Mathlib.Combinatorics.SimpleGraph.Matching
import Mathlib.Analysis.Matrix.Spectrum

/-- The largest number of edges in a matching of `G`. -/
noncomputable def matchingNumber {V : Type*}
    (G : SimpleGraph V) : ℕ :=
  sSup {k | ∃ M : G.Subgraph, M.IsMatching ∧ M.edgeSet.ncard = k}

/-- The largest eigenvalue of the adjacency matrix of `G`. -/
noncomputable def lambdaOne {V : Type*} [Fintype V] [DecidableEq V]
    (G : SimpleGraph V) [DecidableRel G.Adj] : ℝ :=
  sSup (spectrum ℝ (G.adjMatrix ℝ))

/-- The conjecture of Aouchiche and Hansen for the graph `G`. -/
def Holds {V : Type*} [Fintype V] [DecidableEq V]
    (G : SimpleGraph V) [DecidableRel G.Adj] : Prop :=
  √(Fintype.card V - 1 : ℝ) + 1 ≤ lambdaOne G + matchingNumber G
