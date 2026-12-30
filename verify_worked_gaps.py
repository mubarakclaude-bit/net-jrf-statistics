#!/usr/bin/env python3
"""Every number in the worked problems that teach_worked_gaps.py adds. The R answers are run in R by verify_worked_gaps.R.
Run from the repository root."""
import math, itertools
from fractions import Fraction as Fr
import numpy as np
from scipy import stats, integrate, special
near = lambda a, b, t=5e-4: abs(a - b) <= t
quad = lambda f, a, b: integrate.quad(f, a, b)[0]
rng = np.random.default_rng(30122026)

# events and random variables: a die seen only in pairs
parts = [{1, 2}, {3, 4}, {5, 6}]; G = [set().union(*c) for r in range(4) for c in itertools.combinations(parts, r)]; assert len(G) == 8
assert all({w for w in range(1, 7) if (w + 1) // 2 <= y} in G for y in (0, 1, 2, 3)) and {1, 3, 5} not in G and Fr(1, 3) / Fr(2, 3) == Fr(1, 2)
# max(Cauchy, 0)
F = lambda y: 0 if y < 0 else .5 + math.atan(y) / math.pi
assert F(0) == .5 and near(F(1), .75, 1e-12) and near(F(1) - F(0), .25, 1e-12) and near(quad(lambda x: x / (math.pi * (1 + x * x)), 0, 1000), math.log(1 + 1e6) / (2 * math.pi), 1e-6) and near(math.log(1 + 1e6) / (2 * math.pi), 2.2, .002)
# multinomial
assert near(stats.multinomial.pmf([3, 2, 1], 6, [.5, .3, .2]), .135, 1e-12) and near(6 * .8 * .2, .96, 1e-12) and near(1.5 + 1.26 - 1.8, .96, 1e-12) and near(stats.multinomial.pmf([2, 2, 2], 6, [1 / 3] * 3), .123)
# the sequence a1 = 1, a(n+1) = (a + 4)/3
a = [1.0]
for _ in range(40): a.append((a[-1] + 4) / 3)
assert near(a[1], 1.667) and near(a[2], 1.889) and all(p <= q <= 2 for p, q in zip(a, a[1:])) and near(a[-1], 2, 1e-9) and near(a[2] - a[1], (a[1] - a[0]) / 3, 1e-12)
# monotone: x^3 - 3x, and x + [x]
g = lambda x: x + math.floor(x); assert g(3) - g(0) == 6 and near(g(1) - g(1 - 1e-9), 1, 1e-6) and (-1) ** 3 + 3 == 2 and 1 - 3 == -2 and 3 * 0 - 3 < 0
# gamma and beta integrals
assert near(quad(lambda x: math.sqrt(x) * math.exp(-4 * x), 0, np.inf), math.sqrt(math.pi) / 16, 1e-8) and near(math.sqrt(math.pi) / 16, .1108, 5e-5) and near(quad(lambda x: x ** .5 * (1 - x) ** 1.5, 0, 1), math.pi / 16, 1e-8) and near(math.pi / 16, .196)
# Midzuno
X, Y = [1, 2, 3, 4], [3, 5, 10, 12]; P = {s: sum(X[i] for i in s) / 10 / 3 for s in itertools.combinations(range(4), 2)}; est = {s: 10 * sum(Y[i] for i in s) / sum(X[i] for i in s) for s in P}
pi = [sum(p for s, p in P.items() if i in s) for i in range(4)]; assert near(P[1, 3], .2, 1e-12) and near(est[1, 3], 28.33, 5e-3) and near(pi[1], .467) and near(pi[3], .6, 1e-12) and near(sum(pi), 2, 1e-12) and near(sum(P[s] * est[s] for s in P), 30, 1e-9) and sum(Y) == 30 and near(sum(P.values()), 1, 1e-12)
# drawing with probability proportional to size
own = [1] * 2 + [2] * 3 + [3] * 5; assert own[7 - 1] == 3 and own[5 - 1] == 2
ok = [i for i in range(3) for r in range(1, 6) if r <= (2, 3, 5)[i]]; assert Fr(len(ok), 15) == Fr(2, 3) and [Fr(ok.count(i), len(ok)) for i in range(3)] == [Fr(1, 5), Fr(3, 10), Fr(1, 2)]  # Lahiri
# four means of a Latin square
t6 = stats.t.ppf(.975, 6); tb = stats.t.ppf(1 - .05 / 12, 6); assert near(t6, 2.447) and near(tb, 3.863) and math.sqrt(2 * 2 / 4) == 1 and math.comb(4, 2) == 6 and near(stats.studentized_range.ppf(.95, 4, 6) * math.sqrt(2 / 4), 3.46, 5e-3)
# invariance of the MLE
th, n = 5, 100; se = th / math.sqrt(n); assert se == .5 and near(math.exp(-2), .135) and near(10 / 25 * math.exp(-2) * se, .027) and near(math.exp(-10 / (5 - .98)), .083) and near(math.exp(-10 / (5 + .98)), .188)
assert near(np.exp(-10 / rng.gamma(100, 5 / 100, 400000)).std(), .027, .001)
# one data set, three intervals
x, y = np.array([12, 15, 11, 18, 14.]), np.array([10, 14, 10, 15, 12.]); d = x - y; assert list(d) == [2, 1, 1, 3, 2] and near(d.mean(), 1.8, 1e-12) and near(d.var(ddof=1), .7, 1e-12)
h = stats.t.ppf(.975, 4) * math.sqrt(.7 / 5); assert near(stats.t.ppf(.975, 4), 2.776) and near(math.sqrt(.7 / 5), .374) and near(1.8 - h, .76, 5e-3) and near(1.8 + h, 2.84, 5e-3)
assert near(x.var(ddof=1), 7.5, 1e-9) and near(y.var(ddof=1), 5.2, 1e-9); sp = math.sqrt(6.35 * 2 / 5); h2 = stats.t.ppf(.975, 8) * sp; assert near(sp, 1.594) and near(stats.t.ppf(.975, 8), 2.306) and near(1.8 - h2, -1.88, 6e-3) and near(1.8 + h2, 5.48, 6e-3)
df = (1.5 + 1.04) ** 2 / (1.5 ** 2 / 4 + 1.04 ** 2 / 4); assert near(df, 7.7, .05) and near(stats.t.ppf(.975, df) * sp, 3.70, 5e-3)
# OC function of the SPRT, p0 = .3, p1 = .6
A, B = 18, 2 / 19; r1, r2 = 2, 4 / 7
def oc(h): return (1 - r2 ** h) / (r1 ** h - r2 ** h), (A ** h - 1) / (A ** h - B ** h)
assert near(.9 / .05, 18, 1e-9) and near(.1 / .95, B, 1e-12) and np.allclose(oc(1), (.3, .95)) and np.allclose(oc(-1), (.6, .1)) and near(oc(.5)[0], .371) and near(oc(.5)[1], .828)
assert near(-math.log(r2) / (math.log(2) - math.log(r2)), .447) and near(math.log(18) / (math.log(18) - math.log(B)), .562) and np.allclose(oc(1e-6), (.4467, .5621), atol=1e-3)
# McNemar
assert (15 - 5) ** 2 / 20 == 5 and near(2 * stats.binom.cdf(5, 20, .5), .041) and near(81 / 20, 4.05) and 30 + 15 + 5 + 30 == 80 and near(45 / 80, .5625) and near(35 / 80, .4375)
# the linear model by hand
Xm = np.array([[1, 1], [1, 2], [1, 3.]]); yv = np.array([2, 3, 5.]); bh = np.linalg.solve(Xm.T @ Xm, Xm.T @ yv); assert np.allclose(Xm.T @ Xm, [[3, 6], [6, 14]]) and np.allclose(Xm.T @ yv, [10, 23]) and np.allclose(bh, [1 / 3, 1.5]) and np.allclose(yv - Xm @ bh, [1 / 6, -1 / 3, 1 / 6]) and near(np.linalg.det(Xm.T @ Xm), 6, 1e-9)
# t test for one coefficient
c = stats.t.ppf(.975, 21); assert near(c, 2.080) and near(2.4 / .8, 3, 1e-12) and near(2.4 - c * .8, .74, 5e-3) and near(2.4 + c * .8, 4.06, 5e-3) and near(1.4 / .8, 1.75, 1e-12) and near(-1.1 / .7, -1.57, 5e-3) and near(-1.1 - c * .7, -2.56, 5e-3) and near(-1.1 + c * .7, .36, 5e-3)
# Mallows
cp = lambda r, p: r / 20 - 40 + 2 * p; assert 680 / 34 == 20 and np.allclose([cp(1240, 2), cp(760, 3), cp(700, 4), cp(744, 4), cp(680, 6)], [26, 4, 3, 5.2, 6]) and (760 - 700) / 20 == 3
# mixed estimation, also as weighted least squares with the prior as one more observation
w1, w2 = 1 / .16, 1 / .09; m = (2 * w1 + 1.4 * w2) / (w1 + w2); assert w1 == 6.25 and near(w2, 11.11, 5e-3) and near(m, 1.616) and near(1 / (w1 + w2), .0576, 1e-9) and near(math.sqrt(.0576), .24, 1e-12) and near(np.linalg.lstsq(np.array([[1 / .4], [1 / .3]]), np.array([2 / .4, 1.4 / .3]), rcond=None)[0][0], m, 1e-9)
# random regressors
def lag(n, R=60000):
    e = rng.standard_normal((R, n + 1)); y = np.empty_like(e); y[:, 0] = e[:, 0] / math.sqrt(.75)
    for t in range(1, n + 1): y[:, t] = .5 * y[:, t - 1] + e[:, t]
    return ((y[:, 1:] * y[:, :-1]).sum(1) / (y[:, :-1] ** 2).sum(1)).mean()
assert near(lag(25), .46, .01) and near(lag(400, 4000), .4975, .003) and near(.5 + .6 / 2, .8, 1e-12)
u = rng.standard_normal(1000000); xx = math.sqrt(2) * u; e = .6 / math.sqrt(2) * u + rng.standard_normal(1000000); assert near((xx * (.5 * xx + e)).sum() / (xx ** 2).sum(), .8, .005)
# sample ACF
r = [.28, .10, -.08, .05]; assert near(1.96 / 10, .196, 1e-12) and near(math.sqrt((1 + 2 * .28 ** 2) / 100), .108) and near(1.96 * math.sqrt((1 + 2 * .28 ** 2) / 100), .211) and near(100 * sum(v * v for v in r), 9.73, 5e-3) and near(stats.chi2.ppf(.95, 4), 9.488) and near(.28 ** 2, .078)
# ARIMA by likelihood and AIC
assert near(26.5 / 106, .25, 1e-12) and near(290 + 100 * math.log(1 - .0625), 283.5, .06) and [290 + 2, 283.5 + 4, 281.4 + 4] == [292, 287.5, 285.4] and near(281.1 + 6, 287.1, 1e-9) and near(290 - 281.4, 8.6, 1e-9) and near(stats.chi2.ppf(.95, 1), 3.841) and near(stats.chi2.ppf(.95, 9), 16.92, 5e-3)
# spectrum with jumps
gam = lambda k: 3 * math.cos(math.pi * k / 2) + 2 * (k == 0); assert gam(0) == 5 and near(gam(1), 0, 1e-12) and near(gam(2), -3, 1e-12) and near(gam(4), 3, 1e-12) and all(near(2 * 1.5 * math.cos(math.pi * k / 2) + (2 if k == 0 else 0), gam(k), 1e-12) for k in range(9)) and near(2 / (2 * math.pi), .318)
Ab, t = np.array([2.0, 1.0]), np.arange(400000); s = Ab[0] * np.cos(np.pi * t / 2) + Ab[1] * np.sin(np.pi * t / 2) + math.sqrt(2) * rng.standard_normal(t.size); assert near(s.var(), 4.5, .03) and near(s.mean(), 0, .01)
# marginals; the mean vector
Sg = np.array([[4, 0, 1], [0, 9, 2], [1, 2, 5]]); assert np.linalg.eigvalsh(Sg).min() > 0 and np.array([1, 1, 0]) @ Sg @ [1, 1, 0] == 13 and np.array([1, 0, -1]) @ Sg @ [1, 0, -1] == 7
S2 = np.array([[4, 2], [2, 9.]]) / 25; assert np.allclose(S2, [[.16, .08], [.08, .36]]) and near(S2[0, 1] / math.sqrt(S2[0, 0] * S2[1, 1]), 1 / 3, 1e-12) and near(stats.norm.sf(1.25), .106) and near(np.array([1, -1]) @ S2 @ [1, -1], .36, 1e-12) and near(1.96 * .6, 1.18, 5e-3)
# covariance tests
S = np.array([[2, .8], [.8, 1]]); D = np.linalg.det(S); assert near(D, 1.36, 1e-12) and near(30 * (3 - math.log(D) - 2), 20.78, 5e-3) and near(D / 1.5 ** 2, .604) and near(-30 * math.log(D / 2.25), 15.10, 6e-3) and near(.64 / 2, .32, 1e-12) and near(-30 * math.log(.68), 11.57, 5e-3) and [round(stats.chi2.ppf(.95, k), 3) for k in (3, 2, 1)] == [7.815, 5.991, 3.841]
# Poisson streams
assert near(math.exp(-3), .050) and 6 * .25 == 1.5 and near(stats.binom.pmf(2, 8, .25), .311, 6e-4) and .5 ** 4 == .0625
# partial confounding: three replicates
use = {"ABC": 1, "AB": 2, "AC": 3}; assert 3 - 2 == use["ABC"] and 3 - 1 == use["AB"]
if __name__ == "__main__": print("worked gaps: every number holds")
