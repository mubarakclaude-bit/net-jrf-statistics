#!/usr/bin/env python3
"""Every number in the sections that teach_syllabus_gaps.py adds (topics the official syllabus names and no lesson taught).

Results are reached by another road than the one the lesson teaches: brute-force least squares, enumeration, or a direct sum.
The R output has its own script, verify_syllabus_gaps.R. Run from the repository root:  python verify_syllabus_gaps.py"""
import math
import numpy as np
from scipy import stats, integrate
near = lambda a, b, t=5e-4: abs(a - b) <= t
SHOW = __name__ == "__main__"
def say(*a):
    if SHOW: print(*a)

# 1. inter-block analysis: v = 4, k = 2, all six pairs, so r = 3, b = 6, lambda = 1
BLK = [((0, 1), (10, 14)), ((0, 2), (9, 15)), ((0, 3), (12, 13)), ((1, 2), (17, 16)), ((1, 3), (15, 12)), ((2, 3), (20, 15))]
v, b, r, k, lam = 4, 6, 3, 2, 1
y = np.array([q for _, ys in BLK for q in ys], float); X = np.zeros((12, 4)); Z = np.zeros((12, 6)); i = 0
for j, (ts, ys) in enumerate(BLK):
    for t in ts: X[i, t] = 1; Z[i, j] = 1; i += 1
T, B = X.T @ y, Z.T @ y; N = X.T @ Z; G = y.sum()
assert r * (k - 1) == lam * (v - 1) and (N.sum(1) == r).all()
Q = T - N @ B / k; intra = k * Q / (lam * v)
full = np.linalg.lstsq(np.hstack([X, Z]), y, rcond=None)[0][:4]; assert np.allclose(full - full.mean(), intra)
P = N @ B; inter = (P - r * G / b) / (r - lam)
tot = np.linalg.lstsq(np.hstack([np.full((6, 1), k), N.T]), B, rcond=None)[0][1:]; assert np.allclose(tot - tot.mean(), inter)
s2, sb2 = 4, 6
V = s2 * np.eye(12) + sb2 * Z @ Z.T; Vi = np.linalg.inv(V)
gls = np.linalg.solve(X.T @ Vi @ X, X.T @ Vi @ y); gls -= gls.mean()
w1, w2 = lam * v / (k * s2), (r - lam) / (k * (s2 + k * sb2)); comb = (w1 * intra + w2 * inter) / (w1 + w2)
assert np.allclose(gls, comb) and (w1, w2) == (.5, .0625)
c = np.array([1, -1, 0, 0]); cov = np.linalg.inv(X.T @ Vi @ X)
assert near(c @ cov @ c, 2 / (w1 + w2), 1e-9) and 2 / w1 == 4 and 2 / w2 == 32
A = N.T; vb = k * k * sb2 + k * s2; M = np.linalg.pinv(np.hstack([np.full((6, 1), k), A])); assert vb == 32 and near(c @ (M @ M.T * vb)[1:, 1:] @ c, 32, 1e-9)
say("interblock T", T, "B", B, "G", G, "Q", Q, "intra", intra, "P", P, "inter", inter, "comb", comb, "var", 2 / (w1 + w2))
# expected mean square of blocks adjusted for treatments: sigma^2 + sb^2 (bk - v)/(b - 1)
H = lambda D: D @ np.linalg.pinv(D); Adj = H(np.hstack([X, Z])) - H(X)
assert near(np.trace(Adj), b - 1, 1e-9) and near(np.trace(Adj @ Z @ Z.T), b * k - v, 1e-9)

# 2. two variables: limits and continuity
f = lambda a, b_: a * b_ / (a * a + b_ * b_); g = lambda a, b_: a * a * b_ / (a ** 4 + b_ * b_); h = lambda a, b_: a * a * b_ / (a * a + b_ * b_)
for e in (1e-2, 1e-5):
    assert f(e, 0) == 0 and near(f(e, e), .5) and near(f(e, 2 * e), .4) and near(f(e, -e), -.5)
    assert abs(g(e, 3 * e)) < e and near(g(e, e * e), .5)
    assert all(abs(h(e * math.cos(t), e * math.sin(t))) <= e for t in np.linspace(0, 6.28, 50))
FT = [round(.5 * math.sin(2 * math.radians(d)), 4) for d in range(0, 181, 10)]
lim = lambda x_, y_: (x_ ** 3 + y_ ** 3) / (x_ ** 2 + y_ ** 2)              # the question under the section: limit 0
assert all(abs(lim(1e-6 * math.cos(t), 1e-6 * math.sin(t))) < 3e-6 for t in np.linspace(0, 6.28, 50))

# 3. monotone functions
assert -1 / 1 < 1 / 1 and 1 + 1 == 2 and near(1 / (3 + 1), .25)
u = lambda n: sum(((i + 1) / n) ** 2 - (i / n) ** 2 for i in range(n)) / n
assert near(u(100), .01, 1e-12) and near(u(10), .1, 1e-12)

# 4. characteristic roots of orthogonal and skew-symmetric matrices
rot = lambda d: np.array([[math.cos(math.radians(d)), -math.sin(math.radians(d))], [math.sin(math.radians(d)), math.cos(math.radians(d))]])
assert np.allclose(sorted(np.linalg.eigvals(rot(90)), key=lambda z: z.imag), [-1j, 1j]); e60 = np.linalg.eigvals(rot(60))
assert np.allclose(e60.real, .5) and np.allclose(sorted(e60.imag), [-.8660, .8660], atol=1e-4) and np.allclose(abs(e60), 1)
assert np.allclose(sorted(np.linalg.eigvals([[0, 1], [1, 0]]).real), [-1, 1])
P3 = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]); ev = np.linalg.eigvals(P3)
assert np.allclose(P3 @ P3.T, np.eye(3)) and near(np.linalg.det(P3), 1) and np.allclose(abs(ev), 1) and min(abs(ev - 1)) < 1e-9 and near(np.trace(P3), 0) and near(1 + 2 * math.cos(2 * math.pi / 3), 0)
K = np.array([[0, 2], [-2, 0]]); assert np.allclose(sorted(np.linalg.eigvals(K).imag), [-2, 2])
C = (np.eye(2) - K) @ np.linalg.inv(np.eye(2) + K); assert np.allclose(C @ C.T, np.eye(2)) and np.allclose(C, [[-.6, -.8], [.8, -.6]])

# 5. tests for partial and multiple correlation
t = .5 * math.sqrt(25) / math.sqrt(1 - .25); assert near(t, 2.887) and near(stats.t.ppf(.975, 25), 2.060)
F = (.36 / 2) / (.64 / 25); assert near(25 * .36 / (2 * .64), F, 1e-9) and near(F, 7.031) and near(stats.f.ppf(.95, 2, 25), 3.385)
rng = np.random.default_rng(1); hits = []
for _ in range(4000):
    D = rng.standard_normal((12, 3)); D -= D.mean(0); q = H(D[:, 1:]); R2 = D[:, 0] @ q @ D[:, 0] / (D[:, 0] @ D[:, 0]); hits.append(R2)
assert near(np.mean(hits), 2 / 11, .01)                                    # E(R^2) = p/(n - 1) when rho = 0
z = .5 * math.log(1.5 / .5); assert near(z, .549) and near(1 / math.sqrt(28 - 1 - 3), .204) and near(z / (1 / math.sqrt(24)), 2.691)

# 6. the sample mean vector
S = np.array([[2, 1], [1, 2]]); d = np.array([1, 0]); assert near(12 * d @ np.linalg.inv(S) @ d, 8, 1e-9) and near(stats.chi2.ppf(.95, 2), 5.991)
a = np.array([1, 1]); assert near(a @ (S / 12) @ a, .5, 1e-12)

# 7. one regression coefficient: x = 1..5, y = 2, 3, 5, 4, 6
x_, y_ = np.arange(1, 6), np.array([2, 3, 5, 4, 6]); L = stats.linregress(x_, y_); rss = ((y_ - L.intercept - L.slope * x_) ** 2).sum(); s = rss / 3
assert near(L.slope, .9, 1e-9) and near(L.intercept, 1.3, 1e-9) and near(rss, 1.9, 1e-9) and near(s, .6333) and near(L.stderr, .2517) and near(L.slope / L.stderr, 3.576)
tc = stats.t.ppf(.975, 3); assert near(tc, 3.182) and near(L.slope - tc * L.stderr, .099) and near(L.slope + tc * L.stderr, 1.701)
assert near(8.1 / s, 12.79, 5e-3) and near((L.slope / L.stderr) ** 2, 8.1 / s, 1e-6) and near(rss / 5, .38, 1e-9)
ll = lambda s2_: -2.5 * math.log(2 * math.pi * s2_) - rss / (2 * s2_); assert ll(.38) > max(ll(.37), ll(.39), ll(s))
FIT = [round(1.3 + .9 * q, 2) for q in x_]

# 8. stochastic regressors
assert near(.5 * 4 / 10 + .5 * 4 / 40, .25, 1e-12) and near(4 / 25, .16, 1e-12)
ar = np.zeros((20000, 26)); E = rng.standard_normal((20000, 26))
for j in range(1, 26): ar[:, j] = .5 * ar[:, j - 1] + E[:, j]
est = (ar[:, 1:] * ar[:, :-1]).sum(1) / (ar[:, :-1] ** 2).sum(1); BIAS = est.mean(); assert .44 < BIAS < .48; say("lagged-y mean estimate", BIAS)
long = np.zeros(200001); E = rng.standard_normal(200001)
for j in range(1, 200001): long[j] = .5 * long[j - 1] + E[j]
assert near((long[1:] * long[:-1]).sum() / (long[:-1] ** 2).sum(), .5, .01)

# 9. spectral representation: two frequencies
gam = [3 * math.cos(math.pi * q / 2) + math.cos(math.pi * q) for q in range(5)]; assert np.allclose(gam, [4, -1, -2, -1, 4])
assert np.allclose([integrate.quad(lambda w: 2 / (2 * math.pi) * math.cos(w * q), -math.pi, math.pi)[0] for q in (0, 1, 2)], [2, 0, 0])

# 10. two-way layout with replication
a_, b_, r_ = 3, 4, 2; assert (a_ - 1, b_ - 1, (a_ - 1) * (b_ - 1), a_ * b_ * (r_ - 1), a_ * b_ * r_ - 1) == (2, 3, 6, 12, 23) and 2 + 3 + 6 + 12 == 23
if SHOW: print("syllabus gaps: every number holds")
