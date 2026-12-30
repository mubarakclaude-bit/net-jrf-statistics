#!/usr/bin/env python3
"""Every number in the sections that teach_syllabus_gaps2.py adds: the ten subtopics of the official syllabus that
tools/coverage.js listed as not fully taught. Results are reached by another road than the one the lesson teaches where
possible: numerical integration, enumeration of samples, or simulation. The R output has its own script,
verify_syllabus_gaps2.R. Run from the repository root:  python verify_syllabus_gaps2.py"""
import itertools, math
import numpy as np
from scipy import stats, integrate, optimize
near = lambda a, b, t=5e-4: abs(a - b) <= t
rng = np.random.default_rng(20261229)

# 1. Cauchy
fc = lambda x: 1 / (math.pi * (1 + x * x))
assert near(integrate.quad(fc, -np.inf, np.inf)[0], 1, 1e-8) and near(integrate.quad(fc, -1, 1)[0], .5, 1e-9)
assert near(2 * integrate.quad(fc, 10, np.inf)[0], .0635, 5e-5) and near(2 * stats.t.sf(10, 1), .0635, 5e-5) and near(.5 + math.atan(1) / math.pi, .75, 1e-12)
for A, want in ((10, .73), (1000, 2.20)): assert near(integrate.quad(lambda x: x * fc(x), 0, A, limit=500)[0], want, 5e-3) and near(math.log(1 + A * A) / (2 * math.pi), want, 5e-3)
z = rng.standard_normal((200000, 2)); assert stats.kstest(z[:, 0] / z[:, 1], "cauchy").pvalue > .001
u = rng.uniform(-math.pi / 2, math.pi / 2, 200000); assert stats.kstest(np.tan(u), "cauchy").pvalue > .001
m = np.tan(rng.uniform(-math.pi / 2, math.pi / 2, (40000, 25))); assert stats.kstest(m.mean(1), "cauchy").pvalue > .001 and near(np.mean(abs(m.mean(1)) > 1), .5, .02)
assert near(math.pi ** 2 / (4 * 100), .0247, 5e-5)
big = np.median(np.tan(rng.uniform(-math.pi / 2, math.pi / 2, (20000, 101))), axis=1); assert near(big.var(), math.pi ** 2 / 404, .002)
CX = [round(-6 + .25 * i, 2) for i in range(49)]; CY = [round(fc(x), 4) for x in CX]; NY = [round(float(stats.norm.pdf(x)), 4) for x in CX]
assert near(fc(0), .318) and near(stats.norm.pdf(0), .399) and near(fc(4) / stats.norm.pdf(4), 140, 1)

# 2. convergence in mean
U = rng.uniform(size=2_000_000)
for n in (10, 100): x = n * (U < 1 / n); assert near(x.mean(), 1, .03) and near((x ** 2).mean(), n, .03 * n)
for a, N in ((5, 100), (5, 1000)): assert near(np.prod([1 - 1 / k for k in range(a, N + 1)]), (a - 1) / N, 1e-12)
assert near(sum(1 / k ** 2 for k in range(1, 200000)), math.pi ** 2 / 6, 1e-4)
assert near(np.mean((3 + 1 / 50 + math.sqrt(2 / 50) * rng.standard_normal(2_000_000) - 3) ** 2), 2 / 50 + 1 / 50 ** 2, 3e-4)

# 3. intermediate value theorem
f = lambda x: x ** 3 + x - 1
assert f(0) == -1 and f(1) == 1 and f(.5) == -.375 and f(.75) == .171875 and near(optimize.brentq(f, 0, 1), .682, 5e-4)
c = optimize.brentq(lambda x: math.cos(x) - x, 0, 1); assert near(c, .739) and 0 <= math.cos(1) and math.cos(0) == 1

# 4. inclusion probabilities
x = np.array([10, 20, 30, 40]); pi = 2 * x / x.sum(); assert np.allclose(pi, [.2, .4, .6, .8]) and near(pi.sum(), 2, 1e-12)
y = 3 * x; assert all(near(y[i] / pi[i] + y[j] / pi[j], 300, 1e-9) for i, j in itertools.combinations(range(4), 2)) and y.sum() == 300
w = np.array([10, 10, 20, 60]); assert near(2 * 60 / w.sum(), 1.2, 1e-12) and np.allclose(w[:3] / w[:3].sum(), [.25, .25, .5])
S4 = list(itertools.combinations(range(4), 2)); p = rng.dirichlet(np.ones(6))                           # any design of fixed size 2
P1 = [sum(q for s, q in zip(S4, p) if i in s) for i in range(4)]; assert near(sum(P1), 2, 1e-12)
for i in range(4): assert near(sum(q for s, q in zip(S4, p) if i in s), P1[i]) and near(sum(sum(q for s, q in zip(S4, p) if i in s and j in s) for j in range(4) if j != i), (2 - 1) * P1[i], 1e-12)

# 5. stratified mean: every possible sample from two small strata, then the example
A, B = [1, 4, 7], [10, 12, 20, 30]; N = 7; est = [3 / N * np.mean(a) + 4 / N * np.mean(b) for a in itertools.combinations(A, 2) for b in itertools.combinations(B, 2)]
assert near(np.mean(est), np.mean(A + B), 1e-12) and near(np.var(est), (3 / N) ** 2 * (1 - 2 / 3) * np.var(A, ddof=1) / 2 + (4 / N) ** 2 * (1 - 2 / 4) * np.var(B, ddof=1) / 2, 1e-12)
assert near(.6 * 10 + .4 * 20, 14, 1e-12) and near((10 * 10 + 10 * 20) / 20, 15, 1e-12)
v = .36 * (1 - 10 / 60) * 4 / 10 + .16 * (1 - 10 / 40) * 9 / 10; assert near(v, .228, 1e-12) and near(math.sqrt(v), .477, 5e-4 + 1e-9)

# 6. ratio of variances
Fq = stats.f.ppf; a1, a2 = Fq(.975, 9, 15), Fq(.975, 15, 9); assert near(a1, 3.123, 6e-4) and near(a2, 3.769, 6e-4) and near(Fq(.025, 9, 15), 1 / a2, 1e-9)
r = 12 / 5; assert near(r / a1, .768, 6e-4) and near(r * a2, 9.05, 5e-3) and near(math.sqrt(r / a1), .88, 5e-3) and near(math.sqrt(r * a2), 3.01, 5e-3)
s1, s2 = 4 * rng.chisquare(9, 200000) / 9, 1 * rng.chisquare(15, 200000) / 15; assert near(np.mean((s1 / s2 / a1 < 4) & (4 < s1 / s2 * a2)), .95, .003)

# 7. confidence region for a mean vector
S = np.array([[4, 2], [2, 4.]]); n, k = 20, 2; Si = np.linalg.inv(S); fq = Fq(.95, 2, 18); c2 = k * (n - 1) / (n - k) * fq; cc = math.sqrt(c2)
assert near(fq, 3.555) and near(c2, 7.504, 1e-3) and near(cc, 2.739) and np.allclose(np.linalg.eigvalsh(S), [2, 6])
assert near(cc * math.sqrt(6 / 20), 1.50, 5e-3) and near(cc * math.sqrt(2 / 20), .87, 5e-3)
T2 = lambda mu: n * (np.array([10, 12]) - mu) @ Si @ (np.array([10, 12]) - mu)
assert near(T2([10.8, 11.2]), 12.8, 1e-9) and near(T2([10.8, 12.8]), 4.27, 5e-3)
half = stats.t.ppf(.975, 19) * math.sqrt(.2); assert near(stats.t.ppf(.975, 19), 2.093) and near(half, .94, 5e-3) and near(cc * math.sqrt(.2), 1.22, 6e-3) and near(stats.t.ppf(1 - .05 / 4, 19) * math.sqrt(.2), 1.09, 5e-3)
assert near(stats.chi2.ppf(.95, 2), 5.991)
X = rng.multivariate_normal([0, 0], S, (20000, n)); xb = X.mean(1); D = X - xb[:, None]; SS = np.einsum("aij,aik->ajk", D, D) / (n - 1)
t2 = n * np.einsum("ai,aij,aj->a", xb, np.linalg.inv(SS), xb); assert near(np.mean(t2 <= c2), .95, .006)
both = np.mean((abs(xb[:, 0]) < 2.093 * np.sqrt(SS[:, 0, 0] / n)) & (abs(xb[:, 1]) < 2.093 * np.sqrt(SS[:, 1, 1] / n))); assert .90 < both < .93; BOTH = both

# 8. covariance tests: the example, and the size of each test by simulation
def tests(S, nu, p):
    d, tr = np.linalg.det(S), np.trace(S, axis1=-2, axis2=-1); dg = np.prod(np.diagonal(S, axis1=-2, axis2=-1), axis=-1)
    return nu * (tr - np.log(d) - p), -nu * np.log(d / (tr / p) ** p), -nu * np.log(d / dg)
g = tests(np.array([[1.5, .3], [.3, 1]]), 40, 2); assert near(1.5 * 1 - .09, 1.41, 1e-12) and near(g[0], 6.26, 5e-3) and near(1.41 / 1.25 ** 2, .902) and near(g[1], 4.11, 5e-3) and near(.09 / 1.5, .06, 1e-12) and near(g[2], 2.48, 6e-3)
assert near(math.log(1.41), .344) and [round(stats.chi2.ppf(.95, d), 3) for d in (3, 2, 1)] == [7.815, 5.991, 3.841]
for p_ in (2, 3):
    X = rng.standard_normal((20000, 200, p_)); W = np.einsum("aij,aik->ajk", X, X) / 200                    # 200 degrees of freedom
    for val, d in zip(tests(W, 200, p_), (p_ * (p_ + 1) / 2, p_ * (p_ + 1) / 2 - 1, p_ * (p_ - 1) / 2)): assert near(np.mean(val > stats.chi2.ppf(.95, d)), .05, .008), (p_, d)
    W2 = np.einsum("aij,aik->ajk", X[:10000], X[:10000]) / 200; W3 = np.einsum("aij,aik->ajk", X[10000:], X[10000:]) / 200; ld = lambda M: np.log(np.linalg.det(M))
    M = 400 * ld((W2 + W3) / 2) - 200 * ld(W2) - 200 * ld(W3); assert near(np.mean(M > stats.chi2.ppf(.95, p_ * (p_ + 1) / 2)), .05, .012)
DF = [[p_ * (p_ + 1) // 2 for p_ in (2, 3, 4)], [p_ * (p_ + 1) // 2 - 1 for p_ in (2, 3, 4)], [p_ * (p_ - 1) // 2 for p_ in (2, 3, 4)], [p_ * (p_ + 1) // 2 for p_ in (2, 3, 4)]]
assert DF == [[3, 6, 10], [2, 5, 9], [1, 3, 6], [3, 6, 10]]

# 9. memoryless waiting: 3 buses an hour, 10 minutes gone, 20 more
t = rng.exponential(20, 2_000_000); late = t[t > 10]; assert near(np.mean(late > 30), math.exp(-1), .002) and near(math.exp(-1), .368) and near(late.mean() - 10, 20, .1)
if __name__ == "__main__": print("syllabus gaps 2: every number holds; both separate intervals hold with probability", round(float(BOTH), 3))
