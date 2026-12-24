def construct(n):
    """The path 0 - 1 - 2 - ... - (n - 1)."""
    return [-1] + list(range(n - 1))
