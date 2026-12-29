#!/usr/bin/env python3
"""The Brownian motion scene that teach_gaps4.py adds to the Poisson process lesson.

Every moment comes from the increments alone, never from the rule min(s, t) that the scene teaches. Run from the repository
root:  python verify_lesson_gaps4.py"""
import math
from itertools import product
from teach_gaps4 import SCENE
M = {0: 1, 1: 0, 2: 1, 3: 0, 4: 3}                       # moments of a standard normal variable
def E(times, powers):
    """E of the product of W(t)^p, by expanding W(t) as a sum of independent increments with variances t2 − t1."""
    cuts = sorted(set(times)); var = [b - a for a, b in zip([0] + cuts, cuts)]
    factors = [cuts.index(t) + 1 for t, p in zip(times, powers) for _ in range(p)]
    total = 0
    for pick in product(*[range(k) for k in factors]):
        term = 1
        for i, v in enumerate(var):
            n = pick.count(i); term *= M[n] * (v ** (n // 2) if n % 2 == 0 else 0)
        total += term
    return total
cov = lambda s, t: E((s,), (2,)) if s == t else E((s, t), (1, 1))
assert E((2, 6), (1, 1)) == 2 and all(cov(s, t) == min(s, t) for s in range(1, 9) for t in range(1, 9))
assert cov(1, 1) + cov(4, 4) + 2 * cov(1, 4) == 7 and cov(1, 1) + cov(4, 4) - 2 * cov(1, 4) == 3
assert 8 - 3 == 5 and 5 + 2 ** 2 == 9 and round(0.5 * math.erfc(1 / math.sqrt(2)), 4) == 0.1587
assert E((1, 3), (2, 2)) == 5 and E((1, 3), (1, 1)) == 1 and E((1, 3), (2, 2)) - E((1, 3), (1, 1)) ** 2 == 4
assert cov(7, 7) + cov(5, 5) - 2 * cov(5, 7) == 2 and cov(7, 7) + cov(5, 5) + 2 * cov(5, 7) == 22
assert SCENE["visuals"][0]["rows"] == [[str(cov(s, t)) for t in range(1, 5)] for s in range(1, 5)]
print("lesson gaps 4: every moment holds")
