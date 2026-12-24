def construct(n):
    """The star: every vertex hangs from vertex 0."""
    return [-1] + [0] * (n - 1)
