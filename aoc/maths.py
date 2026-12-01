"""Exact arithmetic helpers."""

from fractions import Fraction
from functools import reduce
from math import gcd
from operator import mul


def lcm(*values: int) -> int:
    """Return the least common multiple, or zero when any value is zero."""
    return reduce(lambda a, b: abs(a * b) // gcd(a, b) if a and b else 0, values, 1)


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """Return ``(g, x, y)`` with ``a*x + b*y == g`` using iteration."""
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_x, x = x, old_x - quotient * x
        old_y, y = y, old_y - quotient * y
    if old_r < 0:
        return -old_r, -old_x, -old_y
    return old_r, old_x, old_y


def mod_inverse(a: int, modulus: int) -> int:
    """Return the modular inverse, raising ``ValueError`` when none exists."""
    g, x, _ = extended_gcd(a, modulus)
    if g != 1:
        raise ValueError("inverse does not exist")
    return x % modulus


def crt(remainders: list[int], moduli: list[int]) -> tuple[int, int]:
    """Return the least non-negative CRT solution and its combined modulus."""
    if len(remainders) != len(moduli) or not moduli:
        raise ValueError("remainders and moduli must match")
    if any(m <= 0 for m in moduli):
        raise ValueError("moduli must be positive")
    x, modulus = 0, 1
    for remainder, new_modulus in zip(remainders, moduli):
        common = gcd(modulus, new_modulus)
        if (remainder - x) % common:
            raise ValueError("inconsistent congruences")
        reduced = new_modulus // common
        factor = ((remainder - x) // common * mod_inverse(modulus // common, reduced)) % reduced
        x = (x + modulus * factor) % (modulus * reduced)
        modulus *= reduced
    return x, modulus


def shoelace_area2(points: list[tuple[int, int]]) -> int:
    """Return twice the unsigned polygon area as an exact integer."""
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])))


def shoelace_area(points: list[tuple[int, int]]) -> float:
    """Return the unsigned polygon area as a float-compatible value."""
    return shoelace_area2(points) / 2


def picks_interior(area2: int, boundary: int) -> int:
    """Return interior lattice points via Pick's theorem: A = I + B/2 - 1.

    ``area2`` is twice the polygon area (as from ``shoelace_area2``), so the
    result is exact integer arithmetic. ``boundary`` is the number of lattice
    points on the boundary (for an axis-aligned path, its total length).
    """
    return (area2 - boundary + 2) // 2


def sign(value: int) -> int:
    """Return -1, 0, or 1 according to the sign of ``value``."""
    return (value > 0) - (value < 0)


def prod(values) -> int:
    """Return the product of values, with an empty product of one."""
    return reduce(mul, values, 1)


def solve_linear_2x2(a: int, b: int, c: int, d: int, e: int, f: int) -> tuple[Fraction, Fraction]:
    """Solve a two-by-two linear system, raising ``ValueError`` if singular."""
    determinant = a * d - b * c
    if determinant == 0:
        raise ValueError("singular system")
    return Fraction(e * d - b * f, determinant), Fraction(a * f - e * c, determinant)


def divisors(value: int) -> list[int]:
    """Return sorted positive divisors, or an empty list for zero."""
    if value == 0:
        return []
    value = abs(value)
    small = [d for d in range(1, int(value**0.5) + 1) if value % d == 0]
    return sorted(set(small + [value // d for d in small]))


def is_prime(value: int) -> bool:
    """Return whether ``value`` is prime."""
    return value > 1 and all(value % d for d in range(2, int(value**0.5) + 1))


def primes_upto(limit: int) -> list[int]:
    """Return all primes less than or equal to ``limit``."""
    sieve = [True] * (limit + 1)
    sieve[: min(2, limit + 1)] = [False] * min(2, limit + 1)
    for prime in range(2, int(limit**0.5) + 1):
        if sieve[prime]:
            sieve[prime * prime : limit + 1 : prime] = [False] * (((limit - prime * prime) // prime) + 1)
    return [value for value, prime in enumerate(sieve) if prime]
