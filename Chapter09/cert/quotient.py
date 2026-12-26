"""The leaves of a hub are interchangeable, so they can be merged
into one cell. The partition into these cells and single vertices
is equitable, and lambda_1 of the tree is the largest eigenvalue of
the small quotient matrix (Chapter 7 used the same reduction)."""


def leaf_partition(par):
    """Cells: every vertex of degree > 1 alone, and the leaves of
    each hub together. Returns the cells and the quotient matrix:
    Q[i][j] is the number of neighbors in cell j of a vertex in
    cell i."""
    n = len(par)
    nbrs = [[] for _ in range(n)]
    for v in range(1, n):
        nbrs[v].append(par[v])
        nbrs[par[v]].append(v)
    cell, cells = {}, []
    for v in range(n):
        if len(nbrs[v]) > 1:
            cell[v] = len(cells)
            cells.append([v])
    for v in range(n):
        if len(nbrs[v]) == 1:
            hub = ("leaves of", nbrs[v][0])
            if hub not in cell:
                cell[hub] = len(cells)
                cells.append([])
            cell[v] = cell[hub]
            cells[cell[v]].append(v)
    Q = [[0] * len(cells) for _ in cells]
    for i, members in enumerate(cells):
        for w in nbrs[members[0]]:
            Q[i][cell[w]] += 1
    return cells, Q


def is_equitable(par, cells, Q):
    """Checker: every vertex of cell i has exactly Q[i][j]
    neighbors in cell j, for all i and j."""
    n = len(par)
    owner = [None] * n
    for i, members in enumerate(cells):
        for v in members:
            owner[v] = i
    if None in owner:
        return False
    counts = [[0] * len(cells) for _ in range(n)]
    for v in range(1, n):
        counts[v][owner[par[v]]] += 1
        counts[par[v]][owner[v]] += 1
    return all(counts[v] == Q[owner[v]] for v in range(n))
