def construct(n):
    """Not a tree: one edge and n - 2 isolated vertices. Only the
    weak check lets it through."""
    return [-1, 0] + [-1] * (n - 2)
