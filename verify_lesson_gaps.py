#!/usr/bin/env python3
"""Every number in the passages teach_gaps.py added to eight lessons (December 2026), computed by enumeration, least squares or exact arithmetic.

Run from the repository root:  python verify_lesson_gaps.py"""
import itertools as it, math
from collections import Counter
from fractions import Fraction as F
import numpy as np
C = math.comb; f = math.factorial
Phi = lambda z: .5 * math.erfc(-z / math.sqrt(2))
def near(a, b, t=5e-5): assert abs(a - b) <= t, (a, b)

# probability-t8: counting
dice = list(it.product(range(6), repeat=2)); assert F(sum(a + b == 5 for a, b in dice), 36) == F(1, 6) and len({a + b for a, b in dice}) == 11
balls = "RRRRRBBBB"; s = [sum(balls[i] == "R" for i in c) for c in it.combinations(range(9), 3)]
assert len(s) == 84 and s.count(2) == 40 and F(40, 84) == F(10, 21)
o = [sum(balls[i] == "R" for i in c) for c in it.permutations(range(9), 3)]; assert (o.count(2), len(o)) == (240, 504) == (3 * 5 * 4 * 4, 9 * 8 * 7)
assert F(sum(abs(p.index(0) - p.index(1)) == 1 for p in it.permutations(range(5))), f(5)) == F(2, 5) == F(48, 120)
n = Counter("STATISTICS"); assert (n["S"], n["T"], n["I"], len(n)) == (3, 3, 2, 5) and f(10) // (6 * 6 * 2) == 50400 and f(10) == 3628800
assert (C(13, 3), C(52, 3)) == (286, 22100) and F(286, 22100) == F(11, 850); near(11 / 850, .0129)
assert 1 - F(5, 6) ** 4 == F(671, 1296); near(671 / 1296, .5177)
assert sum(all(p[i] != i for i in range(4)) for p in it.permutations(range(4))) == 9 and 1 - 1 + F(1, 2) - F(1, 6) + F(1, 24) == F(9, 24); near(1 / math.e, .3679)
X = [-1, 0, 1]; assert F(sum(x ** 3 for x in X), 3) - F(sum(X), 3) * F(sum(x * x for x in X), 3) == 0 and F(1, 3) != F(1, 3) * F(1, 3) == F(1, 9)
# maths-t4: sequences
a = [math.sqrt(2)]
for _ in range(60): a.append(math.sqrt(2 + a[-1]))
for x, y in zip(a, (1.4142, 1.8478, 1.9616, 1.9904)): near(x, y)
assert all(x < y < 2 for x, y in zip(a[:20], a[1:21])); near(a[-1], 2, 1e-12)
H = lambda n: sum(F(1, k) for k in range(1, n + 1)); assert all(H(2 * n) - H(n) >= F(1, 2) for n in range(1, 60))
q = [(-1) ** n * (1 + 1 / n) for n in range(1, 100001)]; near(max(q[90000:]), 1); near(min(q[90000:]), -1)
v = [math.sin(math.sqrt(n)) for n in range(1, 400000)]; assert max(abs(x - y) for x, y in zip(v[-1000:], v[-999:])) < .001 and max(v[200000:]) > .99 and min(v[200000:]) < -.99
# multivariate-t8: misclassification, also by integrating the smaller density
near(Phi(-1), .1587); near(2 + math.log(4), 3.386, 5e-4)
g = np.linspace(-20, 24, 400001); d = lambda m: np.exp(-(g - m) ** 2 / 8) / math.sqrt(8 * math.pi); h = g[1] - g[0]
near(np.minimum(d(0), d(4)).sum() * h / 2, Phi(-1), 1e-5); near(g[np.argmin(abs(.8 * d(0) - .2 * d(4)) + (g < 0) + (g > 6))], 2 + math.log(4), 2e-4)
# design-t7: the excess treatment SS, against the exact extra-sum-of-squares from least squares with the plot left out
rng = np.random.default_rng(3)
def rbd(y, t, r):
    use = [(i, j) for i in range(t) for j in range(r) if (i, j) != (0, 0)]; Y = np.array([y[i, j] for i, j in use])
    blk = np.array([[j == k for k in range(r)] for _, j in use], float); trt = np.array([[i == k for k in range(1, t)] for i, _ in use], float)
    rss = lambda M: ((Y - M @ np.linalg.lstsq(M, Y, rcond=None)[0]) ** 2).sum()
    exact = rss(blk) - rss(np.hstack([blk, trt])); Bt, Tt, G = sum(y[1:, 0]), sum(y[0, 1:]), Y.sum(); x = (r * Bt + t * Tt - G) / ((t - 1) * (r - 1))
    z = y.copy(); z[0, 0] = x; full = r * ((z.mean(1) - z.mean()) ** 2).sum(); return full - exact, (Bt - (t - 1) * x) ** 2 / (t * (t - 1))
for t, r in ((4, 3), (3, 5), (5, 4)):
    e, form = rbd(rng.normal(10, 3, (t, r)), t, r); near(e, form, 1e-8); assert form > 0
assert (3 * 33 + 4 * 18 - 111) / 6 == 10 and (33 - 3 * 10) ** 2 / 12 == .75 and (4 - 1) * (3 - 1) - 1 == 5
# regression-t5
near(1 / (1 - .96), 25, 1e-9); ev = np.linalg.eigvalsh([[1, .9], [.9, 1]]); near(ev[0], .1); near(ev[1], 1.9); near(math.sqrt(19), 4.36, 5e-3)
# stochastic-t3
P = np.array([[.7, .3], [.2, .8]]); pi = np.linalg.matrix_power(P, 200)[0]; near(pi[0], .4); near(1 / pi[0], 1 + .3 / .2, 1e-9)
# sampling-t3
cx, cy = .4, .5; ratio = lambda r: cy ** 2 + cx ** 2 - 2 * r * cx * cy; reg = lambda r: cy ** 2 * (1 - r * r)
near(ratio(cx / (2 * cy)), cy ** 2, 1e-12); near(cx / (2 * cy), .4, 1e-12); near(ratio(.8), .09, 1e-12); near(reg(.8), .09, 1e-12); assert all(ratio(r) >= reg(r) - 1e-12 for r in np.linspace(-1, 1, 201))
print("lesson gaps: every number holds")
