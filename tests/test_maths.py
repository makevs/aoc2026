from fractions import Fraction

import pytest

from aoc.maths import (
    crt, divisors, extended_gcd, is_prime, lcm, mod_inverse, picks_interior,
    primes_upto, prod, shoelace_area, shoelace_area2, solve_linear_2x2,
)


def test_lcm():
    assert lcm(4, 6) == 12
    assert lcm(2, 3, 4) == 12
    assert lcm(5, 0) == 0


def test_extended_gcd_identity():
    g, x, y = extended_gcd(240, 46)
    assert g == 2
    assert 240 * x + 46 * y == g


def test_extended_gcd_large_no_recursion_error():
    a, b = 2**4000 + 1, 3**2500
    g, x, y = extended_gcd(a, b)
    assert a * x + b * y == g


def test_mod_inverse():
    assert mod_inverse(3, 11) == 4
    with pytest.raises(ValueError):
        mod_inverse(2, 4)


def test_crt_coprime():
    assert crt([2, 3, 2], [3, 5, 7]) == (23, 105)


def test_crt_non_coprime():
    assert crt([0, 2], [2, 4]) == (2, 4)


def test_crt_inconsistent():
    with pytest.raises(ValueError):
        crt([0, 1], [2, 4])


def test_shoelace_and_picks():
    square = [(0, 0), (0, 4), (4, 4), (4, 0)]
    assert shoelace_area(square) == 16
    assert shoelace_area2(square) == 32
    # 4x4 square: 16 boundary points, 3x3 = 9 interior
    assert picks_interior(shoelace_area2(square), 16) == 9


def test_solve_linear_2x2():
    assert solve_linear_2x2(1, 0, 0, 1, 2, 3) == (Fraction(2), Fraction(3))
    assert solve_linear_2x2(2, 1, 1, 3, 5, 10) == (Fraction(1), Fraction(3))
    with pytest.raises(ValueError):
        solve_linear_2x2(1, 2, 2, 4, 1, 1)


def test_number_theory():
    assert divisors(12) == [1, 2, 3, 4, 6, 12]
    assert divisors(0) == []
    assert is_prime(13)
    assert not is_prime(1)
    assert primes_upto(20) == [2, 3, 5, 7, 11, 13, 17, 19]
    assert primes_upto(1) == []
    assert prod([2, 3, 4]) == 24
    assert prod([]) == 1
