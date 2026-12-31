#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every number in the Kerala SET sections (teach_kerala_topics.py) and practice questions, computed and asserted."""
import itertools, math, random
from fractions import Fraction as Fr
import numpy as np
from scipy import integrate, special, stats
def near(a, b, t=5e-4): assert abs(a - b) <= t, (a, b)
rng = np.random.default_rng(31)

# metric spaces, norms
def norms(v): return sum(map(abs, v)), math.sqrt(sum(x * x for x in v)), max(map(abs, v))
assert norms((3, -4)) == (7, 5, 4) and norms((1, -2, 2)) == (5, 3, 2)
assert norms((1, 1))[0] ** 2 + norms((1, -1))[0] ** 2 == 8 and 2 * norms((1, 0))[0] ** 2 + 2 * norms((0, 1))[0] ** 2 == 4   # parallelogram law fails
A = np.array([[2, 1], [1, 2]]); near(np.linalg.norm(A, 2), 3); near(max(abs(np.linalg.eigvalsh(A))), 3)
for _ in range(500):
    v = rng.normal(size=4); s, e, m = norms(v); assert m <= e + 1e-12 <= s + 2e-12 <= 4 * m + 1e-9
near(np.linalg.norm(np.array([[1, 3], [3, 1]]), 2), 4)

# linear maps
R = np.linalg.matrix_rank
T = np.array([[1, 1, 0], [0, 1, 1]]); assert R(T) == 2 and not (T @ [1, -1, 1]).any()
D = np.array([[0, 1, 0], [0, 0, 2], [0, 0, 0]]); assert R(D) == 2 and not (D @ [1, 0, 0]).any()
assert round(np.linalg.det([[2, 1], [0, 1]])) == 2
M = np.array([[1, 2, 3], [2, 4, 6]]); assert R(M) == 1            # practice: kernel of dimension 2

# limits of sets
A1, A2 = {1, 2, 3}, {2, 4, 6}; assert A1 | A2 == {1, 2, 3, 4, 6} and A1 & A2 == {2}

# Lebesgue: simple functions floor(2^n f)/2^n below f(x) = x^2 on [0, 1]
def simple(n): k = 2 ** n; return sum((1 - math.sqrt(j / k)) / k for j in range(1, k + 1))
S = [simple(n) for n in (1, 2, 3, 5)]; assert S == sorted(S) and S[-1] < 1 / 3; near(S[0], .1464); near(S[1], .2317); near(S[2], .2794); near(S[3], .3188)
assert 2 * 3 + 5 * 1 == 11
near(integrate.quad(lambda x: 10 * x / (1 + 100 * x * x), 0, 1)[0], math.log(101) / 20); near(math.log(101) / 20, 0.2308); near(math.log(1 + 100 ** 2) / 200, 0.0461)
assert Fr(1, 4) * 0 + Fr(3, 4) * Fr(1, 2) == Fr(3, 8) and Fr(3, 4) * Fr(1, 3) == Fr(1, 4)
Q = {k: Fr(1, 2) if k == 6 else Fr(1, 10) for k in range(1, 7)}; W = {k: Q[k] / Fr(1, 6) for k in Q}
assert W[6] == 3 and W[1] == Fr(3, 5) and sum(k * Q[k] for k in Q) == Fr(9, 2) == sum(k * W[k] * Fr(1, 6) for k in Q)

# distribution function with jumps: F = 0.2 + 0.5x on [0, 1), 1 from 1 on
Fx = lambda x: Fr(0) if x < 0 else Fr(1, 5) + Fr(1, 2) * x if x < 1 else Fr(1)
Fm = lambda x: Fr(0) if x <= 0 else Fr(1, 5) + Fr(1, 2) * x if x <= 1 else Fr(1)
assert Fx(0) - Fm(0) == Fr(1, 5) and Fx(1) - Fm(1) == Fr(3, 10) and Fx(1) - Fx(0) == Fr(4, 5) and Fm(1) - Fm(0) == Fr(7, 10) and Fm(1) - Fx(0) == Fr(1, 2)
assert Fr(1, 2) * Fr(1, 2) + Fr(3, 10) == Fr(11, 20) and 1 - Fm(Fr(1, 2)) == Fr(11, 20)

# inversion
fT = lambda x, T: integrate.quad(lambda t: math.cos(t * x) * math.exp(-t), 0, T)[0] / math.pi
fTc = lambda x, T: (1 + math.exp(-T) * (x * math.sin(T * x) - math.cos(T * x))) / (math.pi * (1 + x * x))
for x in (0, .7, 2): near(fT(x, 2), fTc(x, 2), 1e-9); near(fTc(x, 60), 1 / (math.pi * (1 + x * x)), 1e-9)
near(1 / math.pi, 0.3183)
pk = lambda k: integrate.quad(lambda t: math.cos(t * k) * math.cos(t) ** 2, -math.pi, math.pi)[0] / (2 * math.pi)
near(pk(0), .5, 1e-9); near(pk(2), .25, 1e-9); near(pk(1), 0, 1e-9)
near(integrate.quad(lambda t: math.exp(-t * t / 2), -40, 40)[0] / (2 * math.pi), 1 / math.sqrt(2 * math.pi), 1e-9)
near(integrate.quad(lambda t: 1 - t, 0, 1)[0] * 2 / (2 * math.pi), 1 / (2 * math.pi), 1e-9); near(1 / (2 * math.pi), 0.1592)
near(integrate.quad(lambda t: math.cos(t) ** 3 * math.cos(t), -math.pi, math.pi)[0] / (2 * math.pi), 3 / 8, 1e-9)

# Liapunov, X = 1 or 3
lr = lambda r: ((1 + 3 ** r) / 2) ** (1 / r)
near(lr(1), 2); near(lr(2), 2.236); near(lr(3), 2.410); assert 5 ** 2 <= 2 * 14 and all(lr(r) < lr(r + .1) < 3 for r in np.arange(.2, 12, .1))
assert 16 ** (1 / 4) == 2 and 8 ** (2 / 3) - 4 < 1e-9

# zero-one law
near(math.prod(1 - 1 / k for k in range(2, 51)), 1 / 50, 1e-9); near(math.prod(1 - 1 / k ** 2 for k in range(2, 51)), 51 / 100, 1e-9)

# power series family
th = .5; f = -math.log(1 - th); lp = [th ** x / x / f for x in range(1, 400)]
near(sum(lp), 1, 1e-9); near(lp[0], .7213); near(lp[1], .1803); near(lp[2], .0601); mu = sum((i + 1) * p for i, p in enumerate(lp)); near(mu, 1.4427); near(mu, th / ((1 - th) * f), 1e-9)
n, t = 10, Fr(1, 3); assert t / (1 + t) == Fr(1, 4) and n * t / (1 + t) == Fr(5, 2)
m2 = sum((i + 1) ** 2 * p for i, p in enumerate(lp)) - mu ** 2; dm = lambda q: q / ((1 - q) * -math.log(1 - q)); near(th * (dm(.5001) - dm(.4999)) / .0002, m2, 1e-5); near(m2, .8041)

# logistic, Laplace, Weibull
near(stats.logistic.var(), math.pi ** 2 / 3, 1e-6); near(math.pi ** 2 / 3, 3.29, 1e-3); near(stats.logistic.sf(2), .1192); near(2 * stats.laplace.sf(2), .1353); near(stats.laplace.var(), 2, 1e-9)
near(stats.laplace.stats(moments="k") + 3, 6, 1e-9); near(stats.logistic.stats(moments="k") + 3, 4.2, 1e-9)
We = stats.weibull_min(2, scale=10); near(We.sf(5), .7788); near(We.mean(), 8.862); near(We.median(), 8.326); near(math.gamma(1.5), .8862)
x, s = 1.3, .8; near(stats.logistic.pdf(x, scale=s), stats.logistic.cdf(x, scale=s) * stats.logistic.sf(x, scale=s) / s, 1e-9)
near(stats.weibull_min(2, scale=10 / math.sqrt(4)).sf(3), We.sf(3) ** 4, 1e-9); near(math.log(3), 1.0986)
u, v = rng.exponential(size=(2, 400000)); near(np.mean(abs(u - v) > 2), math.exp(-2), .003)

# non-central
nc = stats.ncx2(5, 4); near(nc.mean(), 9, 1e-6); near(nc.var(), 26, 1e-6); near(stats.ncx2(4, 4).mean(), 8, 1e-6); near(stats.ncx2(4, 4).var(), 24, 1e-6)
near(sum(stats.poisson.pmf(k, 2) * stats.chi2.pdf(7, 5 + 2 * k) for k in range(80)), nc.pdf(7), 1e-9)
NC_CRIT = stats.chi2.ppf(.95, 5); near(NC_CRIT, 11.07, 5e-3); NC_POWER = nc.sf(NC_CRIT); print("power chi2 5 df, lambda 4:", round(NC_POWER, 4))
TC = stats.t.ppf(.95, 15); near(TC, 1.753); TP = stats.nct.sf(TC, 15, 2); print("power t 15 df, delta 2:", round(TP, 4)); assert math.sqrt(16) * 1 / 2 == 2
near(stats.nct.sf(1.2, 15, 2) + stats.nct.cdf(-1.2, 15, 2), stats.ncf.sf(1.44, 1, 15, 4), 1e-6); near(stats.ncf.mean(3, 10, 6), 10 * (3 + 6) / (3 * 8), 1e-6)

# median test
a, b = [12, 15, 17, 18, 21, 24, 25, 28], [9, 10, 11, 13, 14, 16, 19, 20]; md = np.median(a + b); assert md == 16.5
assert [sum(x > md for x in a), sum(x > md for x in b)] == [6, 2]; C = [[6, 2], [2, 6]]
near(stats.chi2_contingency(C, correction=False)[0], 4, 1e-9); near(stats.chi2_contingency(C)[0], 2.25, 1e-9); near(stats.fisher_exact(C, "greater")[1], 849 / 12870, 1e-9); near(stats.fisher_exact(C)[1], .132)
near(stats.mannwhitneyu(a, b).statistic, 52); print("MW exact p:", round(stats.mannwhitneyu(a, b, method="exact").pvalue, 4))
near(stats.chi2_contingency([[8, 5, 2], [2, 5, 8]], correction=False)[0], 7.2, 1e-9); near(stats.chi2.ppf(.95, 2), 5.991); near(2 / math.pi, .637); near(3 / math.pi, .955)

# Graeco-Latin squares: 4 x 4 from the field with 4 elements, 5 x 5 by i + j, i + 2j
mul4 = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
def latin(L): return all(len(set(r)) == len(L) for r in L) and all(len(set(c)) == len(L) for c in zip(*L))
L4 = [[i ^ j for j in range(4)] for i in range(4)]; G4 = [[mul4[2][i] ^ j for j in range(4)] for i in range(4)]
L5 = [[(i + j) % 5 for j in range(5)] for i in range(5)]; G5 = [[(i + 2 * j) % 5 for j in range(5)] for i in range(5)]
for P, G in ((L4, G4), (L5, G5)): assert latin(P) and latin(G) and len({(x, y) for r, s in zip(P, G) for x, y in zip(r, s)}) == len(P) ** 2
GREEK = [["ABCD"[L4[i][j]] + "αβγδ"[G4[i][j]] for j in range(4)] for i in range(4)]
assert 288 - 40 - 60 - 120 - 28 == 40 and 24 - 16 == 8 and (120 / 4) / (40 / 8) == 6; near(stats.f.ppf(.95, 4, 8), 3.838); assert (7 - 1) * (7 - 3) == 24 and (4 - 1) * (4 - 3) == 3

# 3^n
t = [30, 42, 48]; lin, quad = t[2] - t[0], t[0] - 2 * t[1] + t[2]; assert Fr(lin ** 2, 12) == 27 and Fr(quad ** 2, 36) == 1 and Fr(sum(x * x for x in t), 6) - Fr(120 ** 2, 18) == 28
BLK = [[(a, b) for a in range(3) for b in range(3) if (a + 2 * b) % 3 == k] for k in range(3)]; assert BLK[0] == [(0, 0), (1, 1), (2, 2)] and BLK[1] == [(0, 2), (1, 0), (2, 1)] and BLK[2] == [(0, 1), (1, 2), (2, 0)]
assert 3 * 2 + 3 * 4 + 8 == 26 == 3 ** 3 - 1 and (3 ** 3 - 1) // 2 == 13

# pure birth
e = math.exp(-1); near(e, .3679); near(e * (1 - e) ** 2, .1470); near((1 + 1 / 2 + 1 / 3) / .5, 3.6667)
yule = []; rnd = random.Random(5)
for _ in range(60000):
    s, k = 0, 1
    while True:
        s += rnd.expovariate(k * .5)
        if s > 2: break
        k += 1
    yule.append(k)
near(np.mean(yule), math.e, .05); near(np.mean(np.array(yule) == 3), .1470, .006); near(sum(1 / k ** 2 for k in range(1, 200000)), math.pi ** 2 / 6, 1e-4)

# M/M/s: formula against the balance equations
def mms(l, m, s, N=3000):
    p = [1.0]
    for n in range(1, N): p.append(p[-1] * l / (min(n, s) * m))
    T = sum(p); p = [x / T for x in p]; return p[0], sum(p[s:]), sum((n - s) * x for n, x in enumerate(p) if n > s), sum(n * x for n, x in enumerate(p))
p0, c, lq, L = mms(6, 4, 2); near(p0, 1 / 7, 1e-9); near(c, 4.5 / 7, 1e-9); near(lq, 27 / 14, 1e-9); near(L, 24 / 7, 1e-9); near(lq / 6 * 60, 19.29, .01)
p0, c, lq, L = mms(6, 8, 1); near(L, 3, 1e-9); near(lq, 2.25, 1e-9)
p0, c, lq, L = mms(4, 3, 2); near(p0, 1 / 5, 1e-9); near(c, 8 / 15, 1e-9); near(lq, 16 / 15, 1e-9)

# index numbers
p0_, q0_, p1_, q1_ = (2, 5), (10, 4), (3, 6), (8, 5); S_ = lambda p, q: sum(x * y for x, y in zip(p, q))
assert (S_(p0_, q0_), S_(p1_, q0_), S_(p0_, q1_), S_(p1_, q1_)) == (40, 54, 41, 54); near(54 / 41 * 100, 131.71, .005); near(math.sqrt(1.35 * 54 / 41) * 100, 133.34, .005)
IX = {"Laspeyres": lambda p, q, P, Q: S_(P, q) / S_(p, q), "Paasche": lambda p, q, P, Q: S_(P, Q) / S_(p, Q)}
IX["Marshall–Edgeworth"] = lambda p, q, P, Q: (S_(P, q) + S_(P, Q)) / (S_(p, q) + S_(p, Q)); IX["Fisher"] = lambda *a: math.sqrt(IX["Laspeyres"](*a) * IX["Paasche"](*a))
IX["Mean of relatives"] = lambda p, q, P, Q: math.prod(y / x for x, y in zip(p, P)) ** (1 / len(p))
IX["Sum of prices"] = lambda p, q, P, Q: sum(P) / sum(p)
TESTS = {}
for k, I in IX.items():
    ok = [True] * 4
    for _ in range(50):
        p, q, P, Q_, r, z = rng.uniform(1, 9, size=(6, 4)); u = rng.uniform(.1, 9, 4); eq = lambda x, y: abs(x - y) < 1e-9
        ok[0] &= eq(I(p, q, P, Q_), I(p * u, q / u, P * u, Q_ / u)); ok[1] &= eq(I(p, q, P, Q_) * I(P, Q_, p, q), 1)
        ok[2] &= eq(I(p, q, P, Q_) * I(q, p, Q_, P), S_(P, Q_) / S_(p, q)); ok[3] &= eq(I(p, q, P, Q_) * I(P, Q_, r, z) * I(r, z, p, q), 1)
    TESTS[k] = [bool(x) for x in ok]
assert TESTS == {"Laspeyres": [True, False, False, False], "Paasche": [True, False, False, False], "Marshall–Edgeworth": [True, True, False, False], "Fisher": [True, True, True, False], "Mean of relatives": [True, True, False, True], "Sum of prices": [False, True, False, True]}, TESTS
near(1.35 * 41 / 40, 1.38375, 1e-9); near(41 / 40, 1.025, 1e-9); assert IX["Fisher"]((4,), (1,), (9,), (4,)) == 2.25
near(math.sqrt(1.2 * 1.25), 1.2247)
# ker-lp-02: a variable with E|X| = 2, E X^2 = 5, E|X|^3 = 18
_a, _b = 4 - 5 ** .5, 4 + 5 ** .5
_q = (2 - _a) / (_b - _a)
assert round(_q, 3) == .053
assert all(abs((1 - _q) * _a ** k + _q * _b ** k - m) < 1e-9 for k, m in ((1, 2), (2, 5), (3, 18)))

if __name__ == "__main__": print("all Kerala figures verified")
