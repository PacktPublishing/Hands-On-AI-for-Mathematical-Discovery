"""The maps T(x) = (q*x + c)/2 for odd x and x/2 for even x."""


def step(q, c, x):
    """One step of T, exact for every Python integer."""
    return (q * x + c) // 2 if x & 1 else x // 2


def cycle_through(q, c, m, max_steps=10**6):
    """The members of the cycle through m, starting with m."""
    members, x = [m], step(q, c, m)
    while x != m:
        if len(members) >= max_steps:
            raise ValueError(f"{m} is not on a short cycle")
        members.append(x)
        x = step(q, c, x)
    return members


def jump_table(q, c, k):
    """Tables for k steps at once: for 0 <= b < 2**k and any a,
    T^k(2**k * a + b) = mult[b] * a + add[b]."""
    mult, add = [], []
    for b in range(2**k):
        x, odd = b, 0
        for _ in range(k):
            odd += x & 1
            x = step(q, c, x)
        mult.append(q**odd)
        add.append(x)
    return mult, add


def jump(mult, add, k, x):
    """k steps of T in one: modular arithmetic on the low bits."""
    b = x & ((1 << k) - 1)
    return mult[b] * (x >> k) + add[b]
