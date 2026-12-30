#!/usr/bin/env python3
"""Every number in the sections that teach_needed_subtopics.py adds: nine subtopics that bank questions or neighbouring
topics need and no lesson taught. Where possible a result is reached by another road than the lesson's: numerical
integration, listing every sample, least squares, or simulation. Run from the repository root."""
import itertools, math
import numpy as np
from scipy import stats, integrate, special
near = lambda a, b, t=5e-4: abs(a - b) <= t
rng = np.random.default_rng(29122026)
quad = lambda f, a, b: integrate.quad(f, a, b)[0]

# 1. Slutsky, continuous mapping, delta method
x = rng.exponential(1, (40000, 200)); t = math.sqrt(200) * (x.mean(1) - 1) / x.std(1, ddof=1); assert near(np.mean(t < 0), .5, .05) and near(t.std(), 1, .04)
z = rng.standard_normal(400000); assert near((z + z[::-1]).var(), 2, .02) and np.all(z + -z == 0) and near(np.mean(z ** 2 > 3.841), .05, .002)
g = 1 / rng.gamma(100, 1 / (2 * 100), 400000); assert near(g.mean(), 2, .03) and near(g.std(), .2, .01)                  # 1/mean of 100 exponentials, rate 2
for th in (.5, 5): assert near(np.log(rng.gamma(100, th / 100, 400000)).std(), .1, .002)
for lam in (2, 9): assert near(np.sqrt(rng.poisson(lam * 100, 400000) / 100).std(), 1 / 20, .001)
for p in (.3, .6): assert near(np.arcsin(np.sqrt(rng.binomial(400, p, 400000) / 400)).std(), 1 / 40, .001)
lo = math.log(.2 / .8); se = 1 / math.sqrt(100 * .2 * .8); L, U = lo - 1.96 * se, lo + 1.96 * se; back = lambda v: math.exp(v) / (1 + math.exp(v))
assert near(lo, -1.386) and se == .25 and near(L, -1.876) and near(U, -.896) and near(back(L), .133) and near(back(U), .290) and near(math.exp(-1.386), .25)
assert near(np.std([math.log(k / (100 - k)) for k in rng.binomial(100, .2, 100000)]), .25, .01)

# 2. gamma and beta integrals
G = special.gamma
assert near(quad(lambda v: v ** 3 * math.exp(-2 * v), 0, np.inf), .375, 1e-9) and near(G(4) / 2 ** 4, .375, 1e-12) and near(G(.5), math.sqrt(math.pi), 1e-12) and near(G(2.5), .75 * math.sqrt(math.pi), 1e-12) and near(G(2.5), 1.329)
assert near(quad(lambda v: v ** 2 * math.exp(-v * v / 2), 0, np.inf), math.sqrt(math.pi / 2), 1e-8) and near(math.sqrt(math.pi / 2), 1.253) and near(math.sqrt(2) * G(1.5), math.sqrt(math.pi / 2), 1e-12)
assert near(quad(lambda v: v ** 2 * (1 - v) ** 3, 0, 1), 1 / 60, 1e-10) and math.factorial(2) * math.factorial(3) / math.factorial(6) == 1 / 60 and near(quad(lambda v: v / (1 + v) ** 4, 0, np.inf), 1 / 6, 1e-9)
GX = [round(.3 + .1 * i, 1) for i in range(38)]; GY = [round(float(G(v)), 3) for v in GX]; assert GX[-1] == 4 and G(4) == 6 and near(min(GY), .886, 1e-3) and 1.4 <= GX[GY.index(min(GY))] <= 1.5

# 3. Midzuno sampling: list every sample
X, Y = [2, 3, 5], [5, 6, 12]; P = {}
for i, j in itertools.permutations(range(3), 2): s = tuple(sorted((i, j))); P[s] = P.get(s, 0) + X[i] / 10 * (1 / 2)
R = {s: 10 * sum(Y[i] for i in s) / sum(X[i] for i in s) for s in P}; assert near(P[0, 1], .25, 1e-12) and near(P[0, 2], .35, 1e-12) and near(P[1, 2], .4, 1e-12)
assert R[0, 1] == 22 and near(R[0, 2], 24.29, 5e-3) and R[1, 2] == 22.5 and near(sum(P[s] * R[s] for s in P), 23, 1e-12) and sum(Y) == 23
assert np.allclose([sum(P[s] for s in P if i in s) for i in range(3)], [.6, .65, .75]) and near(sum(R.values()) / 3, 22.93, 5e-3)
for _ in range(60):
    N, n = 6, int(rng.integers(2, 5)); p = rng.dirichlet(np.ones(N) * .5); pr = {s: sum(p[i] for i in s) / math.comb(N - 1, n - 1) for s in itertools.combinations(range(N), n)}; assert near(sum(pr.values()), 1, 1e-9)
    pi = [sum(q for s, q in pr.items() if i in s) for i in range(N)]; assert np.allclose(pi, [((N - n) * q + n - 1) / (N - 1) for q in p]) and min(pi) >= (n - 1) / (N - 1) - 1e-12
    for i, j in itertools.combinations(range(N), 2): assert sum(q for s, q in pr.items() if i in s and j in s) <= pi[i] * pi[j] + 1e-12

# 4. analysis of covariance: the data of the worked example, by least squares
tt = np.array([3, 5, 4, 6, 4, 6, 7, 5, 6, 8, 7, 9.]); yy = np.array([10, 13, 12, 15, 12, 14, 17, 14, 17, 20, 18, 22.]); D = np.kron(np.eye(3), np.ones((4, 1)))
M = np.column_stack([D, tt]); beta, rss = np.linalg.lstsq(M, yy, rcond=None)[:2]; s2 = rss[0] / 8; assert near(beta[3], 1.6, 1e-9) and near(rss[0], 2.1, 1e-9) and near(s2, .2625, 1e-9)
tb, yb = D.T @ tt / 4, D.T @ yy / 4; adj = beta[:3] + 1.6 * tt.mean(); assert np.allclose(tb, [4.5, 5.5, 7.5]) and np.allclose(yb, [12.5, 14.25, 19.25]) and near(tt.mean(), 5.833) and np.allclose(adj, [14.63, 14.78, 16.58], atol=5e-3) and np.allclose(adj, yb - 1.6 * (tb - tt.mean()))
c = np.array([1, 0, -1, 0]); v13 = s2 * c @ np.linalg.inv(M.T @ M) @ c; assert near(v13, .2625 * (1 / 4 + 1 / 4 + 9 / 15), 1e-9) and near(math.sqrt(v13), .537) and near((adj[2] - adj[0]) / math.sqrt(v13), 3.63, 6e-3)
assert near(38.4 / .2625, 146.3, .05) and near(19.25 - 12.5, 6.75) and near(adj[2] - adj[0], 1.95, 1e-9) and near(stats.t.ppf(.975, 8), 2.306)
rss3 = sum(np.polyfit(tt[4 * i:4 * i + 4], yy[4 * i:4 * i + 4], 1, full=True)[1][0] for i in range(3)); assert rss3 <= rss[0]

# 5. McNemar
b, c_ = 8, 22; assert 40 + 8 + 22 + 30 == 100 and near((b - c_) ** 2 / (b + c_), 6.53, 5e-3) and near(stats.chi2.ppf(.95, 1), 3.841) and near(2 * stats.binom.cdf(8, 30, .5), .016) and near((14 - 1) ** 2 / 30, 5.63, 5e-3)
assert near(stats.binomtest(8, 30).pvalue, 2 * stats.binom.cdf(8, 30, .5), 1e-9) and near(stats.chi2_contingency([[40, 8], [22, 30]], correction=False)[0], 17.83, 5e-3)
Y2 = np.array([[1, 1]] * 40 + [[1, 0]] * 8 + [[0, 1]] * 22 + [[0, 0]] * 30); cj, ri = Y2.sum(0), Y2.sum(1); assert near(2 * ((cj - cj.mean()) ** 2).sum() / (2 * ri.sum() - (ri ** 2).sum()), 6.5333)   # Cochran's Q with k = 2

# 6. Mallows' Cp
cp = lambda r, p: r / 20 - 30 + 2 * p; assert [cp(900, 2), cp(540, 3), cp(520, 4), cp(500, 5)] == [19, 3, 4, 5] and 500 / 25 == 20
for r, p in ((900, 2), (540, 3), (520, 4)): q = 5 - p; F = (r - 500) / q / 20; assert near(cp(r, p), p + q * (F - 1), 1e-12)
n = 30; Z = np.column_stack([np.ones(n), rng.standard_normal((n, 4))]); mu = Z[:, :3] @ np.array([1, 1, 1]); C = []; J = []
Hs = Z[:, :3] @ np.linalg.pinv(Z[:, :3]); Hf = Z @ np.linalg.pinv(Z)
for _ in range(20000): y = mu + rng.standard_normal(n); C.append(y @ y - y @ Hs @ y - n + 6); J.append(((Hs @ y - mu) ** 2).sum())
assert near(np.mean(C), 3, .2) and near(np.mean(J), 3, .1)

# 7. MANOVA
E = np.array([[10, 2], [2, 8.]]); H = np.array([[12, 6], [6, 5.]]); lam = np.sort(np.linalg.eigvals(np.linalg.solve(E, H)).real)[::-1]; W = np.linalg.det(E) / np.linalg.det(H + E)
assert near(np.linalg.det(E), 76, 1e-9) and near(np.linalg.det(H + E), 222, 1e-9) and near(W, .342) and near(lam[0], 1.376) and near(lam[1], .230) and near(np.prod(1 / (1 + lam)), W, 1e-12)
assert near((lam / (1 + lam)).sum(), .766) and near(np.trace(H @ np.linalg.inv(H + E)), .766) and near(lam.sum(), 1.605) and near(np.trace(H @ np.linalg.inv(E)), 1.605)
F = (1 - math.sqrt(W)) / math.sqrt(W) * 11 / 2; assert near(math.sqrt(W), .585) and near(F, 3.90, 5e-3) and near(stats.f.ppf(.95, 4, 22), 2.817) and stats.f.sf(F, 4, 22) < .05
chi = -(15 - 1 - (2 + 3) / 2) * math.log(W); assert near(chi, 12.33, 5e-3) and near(stats.chi2.ppf(.95, 4), 9.488)
S = rng.standard_normal((40000, 15, 2)); gm = S.reshape(40000, 3, 5, 2).mean(2); gd = S.mean(1); e = S - np.repeat(gm, 5, axis=1); Es = np.einsum("aij,aik->ajk", e, e); h = gm - gd[:, None]; Hs_ = 5 * np.einsum("aij,aik->ajk", h, h)
w = np.sqrt(np.linalg.det(Es) / np.linalg.det(Es + Hs_)); assert near(np.mean((1 - w) / w * 5.5 > 2.817), .05, .005)
A, B = rng.standard_normal((6, 2)), rng.standard_normal((8, 2)); d = A.mean(0) - B.mean(0); E2 = (A - A.mean(0)).T @ (A - A.mean(0)) + (B - B.mean(0)).T @ (B - B.mean(0)); T2 = 48 / 14 * d @ np.linalg.solve(E2 / 12, d); H2 = 48 / 14 * np.outer(d, d)
assert near(np.linalg.det(E2) / np.linalg.det(E2 + H2), 1 / (1 + T2 / 12), 1e-9)

# 8. superposition, thinning, arrival times given the count
assert near(math.exp(-1), .368) and 60 / 10 == 6 and near(.4 ** 3, .064, 1e-12) and near(stats.binom.pmf(2, 5, 1 / 3), .329)
k = rng.poisson(10, 400000); a = rng.binomial(k, .3); r_ = k - a; assert near(a.mean(), 3, .02) and near(a.var(), 3, .04) and near(np.corrcoef(a, r_)[0, 1], 0, .006) and near(np.mean((a == 0) & (r_ == 5)), np.mean(a == 0) * np.mean(r_ == 5), .001)
red, blue = rng.exponential(15, 400000), rng.exponential(10, 400000); assert near(np.minimum(red, blue).mean(), 6, .05) and near(np.mean(red < blue), .4, .004)
ga = rng.exponential(1, (400000, 2)).sum(1); assert near(ga.var() / ga.mean() ** 2, .5, .01)
if __name__ == "__main__": print("needed subtopics: every number holds")
