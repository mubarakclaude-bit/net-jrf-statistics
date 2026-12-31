#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recalculates every number in the refreshers of teach_prereq_refresh.py. Exit 1 on a difference."""
from fractions import Fraction as F
from math import comb, exp, log
def ok(name, got, want):
    assert got == want, (name, got, want); print("ok  ", name)
v, p = [0, 1, 2], [F(2, 10), F(5, 10), F(3, 10)]
m = sum(a * b for a, b in zip(v, p)); m2 = sum(a * a * b for a, b in zip(v, p))
ok("E(X), E(X^2), Var(X)", (m, m2, m2 - m * m, sum((a - m) ** 2 * b for a, b in zip(v, p))), (F(11, 10), F(17, 10), F(49, 100), F(49, 100)))
def mul(P, Q): return [[sum(a * b for a, b in zip(r, c)) for c in zip(*Q)] for r in P]
def tr(P): return [list(c) for c in zip(*P)]
A, B = [[1, 2], [3, 4]], [[5, 6], [7, 8]]
ok("AB, BA, transpose", (mul(A, B), mul(B, A), tr(A), tr(mul(A, B))), ([[19, 22], [43, 50]], [[23, 34], [31, 46]], [[1, 3], [2, 4]], mul(tr(B), tr(A))))
for name, f, d in (("x^3", lambda x: x**3, lambda x: 3*x*x), ("x^2 e^x", lambda x: x*x*exp(x), lambda x: (2*x + x*x)*exp(x)), ("log(1 + x^2)", lambda x: log(1 + x*x), lambda x: 2*x/(1 + x*x))):
    ok("derivative of " + name, max(abs((f(x + 1e-5) - f(x - 1e-5))/2e-5 - d(x)) for x in (-1.3, -.4, .2, .9, 1.7)) < 1e-7, True)
ok("partial fractions", all(F(1, n*(n + 1)) == F(1, n) - F(1, n + 1) for n in range(1, 200)), True)
ok("sum of three terms and of N", (sum(F(1, k*(k + 1)) for k in (1, 2, 3)), sum(F(1, k*(k + 1)) for k in range(1, 51))), (F(3, 4), 1 - F(1, 51)))
ok("binomial theorem", ([comb(4, k) for k in range(5)], all((a + b)**4 == a**4 + 4*a**3*b + 6*a*a*b*b + 4*a*b**3 + b**4 for a in range(-3, 4) for b in range(-3, 4))), ([1, 4, 6, 4, 1], True))
ok("percentage changes", (round(exp(.2), 4), round(100*(exp(.2) - 1), 1), round(100*(exp(.03) - 1), 2), round(100*(exp(-.2) - 1), 1)), (1.2214, 22.1, 3.05, -18.1))
