#!/usr/bin/env python3
"""The σ-field scene that teach_gaps3.py adds to the Bayes lesson: every set and probability, by enumeration.

Run from the repository root:  python verify_lesson_gaps3.py"""
from fractions import Fraction as F
from itertools import chain, combinations, product
W = frozenset({1, 2, 3, 4})
def field(parts): return {frozenset(chain(*c)) for r in range(len(parts) + 1) for c in combinations(parts, r)}
def rv(X, G): return all(frozenset(w for w in W if X[w] <= x) in G for x in X.values())
S = lambda *a: frozenset(a)
G = field([S(1), S(2, 3), S(4)])
assert len(G) == 8 and W in G and all(W - A in G for A in G) and all(A | B in G for A in G for B in G) and S(2) not in G and S(1, 2) not in G
p = {S(1): F(2, 10)}; p[S(4)] = 1 - F(7, 10); p[S(2, 3)] = F(7, 10) - p[S(1)]
assert p[S(4)] == F(3, 10) and p[S(2, 3)] == F(1, 2) and p[S(1)] + p[S(4)] == F(1, 2) and sum(p.values()) == 1
X, Y = dict(zip((1, 2, 3, 4), (5, 6, 6, 8))), dict(zip((1, 2, 3, 4), (5, 6, 7, 8)))
assert rv(X, G) and not rv(Y, G) and {frozenset(w for w in W if X[w] <= x) for x in (0, 5, 6, 8)} == {S(), S(1), S(1, 2, 3), W} and S(*[w for w in W if Y[w] <= 6]) == S(1, 2)
for v in product(range(3), repeat=4):          # the short test agrees with the definition for every function
    Z = dict(zip((1, 2, 3, 4), v)); assert rv(Z, G) == (Z[2] == Z[3]) and rv(Z, field([S(i) for i in W])) and rv(Z, {S(), W}) == (len(set(v)) == 1)
assert not rv({1: 1, 2: 0, 3: 1, 4: 0}, field([S(1, 2), S(3, 4)]))
print("lesson gaps 3: every set and probability holds")
