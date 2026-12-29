"""Genus theory: what the ramified primes alone say about the class
number of a real quadratic field."""

from math import prod


def prime_discriminants(D, primes):
    """Write D as a product of prime discriminants: p for p = 1
    mod 4, -p for p = 3 mod 4, and -4, 8 or -8 for the prime 2."""
    odd = [p if p % 4 == 1 else -p for p in primes if p > 2]
    two = D // prod(odd)
    return ([two] if two != 1 else []) + odd


def odd_class_number(D, primes):
    """Gauss: h is odd if and only if D is a prime discriminant or
    the product of two negative ones (D > 0)."""
    parts = prime_discriminants(D, primes)
    return len(parts) == 1 or (
        len(parts) == 2 and all(d < 0 for d in parts))


def forbidden(pattern, primes, D=None):
    """Whether genus theory forces an even class number on a field
    with these a_p for p in primes: a prime p = 1 mod 4 ramifies and
    D != p, or more than two primes ramify, or two primes p < q do
    and D > 8pq, so that a third one must ramify, too."""
    ones = [p for p, a in zip(primes, pattern) if a == 1]
    if len(ones) > 2 or any(p % 4 == 1 and D != p for p in ones):
        return True
    return (D is not None and len(ones) == 2
            and D > 8 * ones[0] * ones[1])


def odd_by_genus(n, p1, p2):
    """The same as odd_class_number, for arrays of fields given by
    the number n of ramified primes and the smallest, p1 < p2."""
    two = (p1 == 2) & (p2 % 4 == 3)
    both = (p1 % 4 == 3) & (p2 % 4 == 3)
    return (n == 1) | ((n == 2) & (two | both))
