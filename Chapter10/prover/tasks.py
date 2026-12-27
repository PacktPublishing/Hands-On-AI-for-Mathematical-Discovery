"""The theorems of this chapter that the model has to prove, and one
control: a statement that is false."""

from .task import cut

THEOREMS = {
    "Discovery/Mean.lean": ["mean_bound"],
    "Discovery/Greedy.lean": ["greedy"],
    "Discovery/Matching.lean": [
        "matching_le_cover", "card_le_matchingNumber",
        "exists_parent", "card_le_cover", "skeleton", "card_le"],
    "Discovery/Tree.lean": ["treeOn_connected"],
    "Discovery/Eigenvalue.lean": [
        "symmetric", "rayleigh", "lambdaOne_le", "edges_le",
        "lambdaOne_nonneg", "sqrt_degree_le"],
    "Discovery/TwoCenters.lean": ["sum_ge", "card_erase", "sum_sq"],
    "Census/Check.lean": [
        "good_sound", "free_of_and_eq_zero", "matched_sound",
        "children_sound", "hub_sound"],
    "prover/Control.lean": ["mean_bound_control"],
}


def tasks():
    return [cut(path, name)
            for path, names in THEOREMS.items() for name in names]
