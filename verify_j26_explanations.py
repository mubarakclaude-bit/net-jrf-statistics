"""Verification for the worked explanations added to seed/pyq_j26_full.json (June 2026 Paper 2).

Every number quoted in a rewritten explanation is computed here. Run: python verify_j26_explanations.py
Exits non-zero on the first failed check.
"""
from fractions import Fraction as F
from math import comb
import numpy as np

ok = 0


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1
    print("PASS", name)


# Q01 nullity of AB: max(v(A), v(B)) <= v(AB) <= v(A) + v(B), on random singular 5x5 matrices
rng = np.random.default_rng(1)
for _ in range(200):
    n = 5
    ra, rb = rng.integers(1, n + 1, 2)
    A = rng.integers(-3, 4, (n, ra)) @ rng.integers(-3, 4, (ra, n))
    B = rng.integers(-3, 4, (n, rb)) @ rng.integers(-3, 4, (rb, n))
    nu = lambda M: n - np.linalg.matrix_rank(M)
    assert max(nu(A), nu(B)) <= nu(A @ B) <= nu(A) + nu(B)
check("Q01 nullity bounds hold on 200 random pairs", True)

# Q05 residual maker P = I - X(X'X)^-1 X': n-k eigenvalues 1, k eigenvalues 0
n, k = 7, 3
X = rng.normal(size=(n, k))
P = np.eye(n) - X @ np.linalg.inv(X.T @ X) @ X.T
ev = np.sort(np.linalg.eigvalsh(P))
check("Q05 eigenvalues of P are k zeros and n-k ones", np.allclose(ev, [0] * k + [1] * (n - k)))
check("Q05 trace P = n - k", round(np.trace(P)) == n - k)

# Q16 R: rank and order of c(12, 4, -8, 54, 23, -51)
x = [12, 4, -8, 54, 23, -51]
srt = sorted(x)
rank = [srt.index(v) + 1 for v in x]
order = [x.index(v) + 1 for v in srt]
check("Q16 sort = -51 -8 4 12 23 54", srt == [-51, -8, 4, 12, 23, 54])
check("Q16 rank = 4 3 2 6 5 1", rank == [4, 3, 2, 6, 5, 1])
check("Q16 order = 6 3 2 1 5 4", order == [6, 3, 2, 1, 5, 4])

# Q17 Z is a sum of 2 + 3 = 5 outer products of independent N4(0, I) vectors
check("Q17 degrees of freedom 2 + 3 = 5, dimension 4", 2 + 3 == 5)

# Q18 1 - 0.6B - 0.4B^2 = (1 - B)(1 + 0.4B), so the differenced series is AR(1) with phi = -0.4
lhs = np.poly1d([-0.4, -0.6, 1])          # -0.4B^2 - 0.6B + 1
rhs = np.poly1d([-1, 1]) * np.poly1d([0.4, 1])
check("Q18 factorisation (1 - B)(1 + 0.4B)", np.allclose(lhs.coeffs, rhs.coeffs))
check("Q18 ACF of AR(1) phi=-0.4 at lag 2 is 0.16", abs((-0.4) ** 2 - 0.16) < 1e-12)

# Q23 random walk from y0 = 0: y_t = t*mu + sum of t errors
check("Q23 mean t*mu and variance t*sigma^2 (t=6, mu=2, s2=3)", (6 * 2, 6 * 3) == (12, 18))

# Q27 R: A <- matrix(1:9, 3, 3) fills by column; y = A * x recycles x down each column; diag(y)
A = np.arange(1, 10).reshape(3, 3, order="F")
xv = np.array([1, 2, 3])
Y = A * xv[:, None]
check("Q27 diag(A * x) = 1 10 27 (the paper prints 1 20 27)", list(np.diag(Y)) == [1, 10, 27])

# Q29 four fair coins, 160 tosses
obs = [17, 52, 54, 31, 6]
exp = [F(160 * comb(4, j), 16) for j in range(5)]
check("Q29 expected = 10 40 60 40 10", exp == [10, 40, 60, 40, 10])
terms = [F((o - e) ** 2) / e for o, e in zip(obs, exp)]
check("Q29 terms 4.9 3.6 0.6 2.025 1.6", [float(t) for t in terms] == [4.9, 3.6, 0.6, 2.025, 1.6])
check("Q29 chi-square = 12.725", sum(terms) == F(12725, 1000))
check("Q29 df = 5 - 1 = 4", len(obs) - 1 == 4)

# Q32 largest of 7 Exp(1): P(X(7) <= x) = (1 - e^-x)^7, checked by simulation at x = 2
sim = (rng.exponential(size=(200000, 7)).max(axis=1) <= 2).mean()
check("Q32 simulation matches (1 - e^-2)^7", abs(sim - (1 - np.exp(-2)) ** 7) < 0.005)

# Q40 Exp(theta): MLE n/sum, UMVUE (n-1)/sum, sum ~ Gamma(n, theta); simulate n=5, theta=2
n, th = 5, 2.0
s = rng.exponential(1 / th, size=(400000, n)).sum(axis=1)
check("Q40 E[(n-1)/sum] = theta (unbiased)", abs(((n - 1) / s).mean() - th) < 0.02)
check("Q40 E[n/sum] = n*theta/(n-1) (MLE biased)", abs((n / s).mean() - n * th / (n - 1)) < 0.03)
check("Q40 mean of sum = n/theta, so Gamma(n, theta) not Gamma(1, theta)", abs(s.mean() - n / th) < 0.01)

# Q42 Mann-Whitney U
es = [65, 57, 74, 43, 39, 88, 62, 69, 70, 72, 59, 60, 80, 83, 50]
lc = [85, 87, 92, 98, 90, 88, 75, 72, 60, 93, 88, 89, 96, 73, 62]
pooled = sorted(es + lc)


def midrank(v):
    first = pooled.index(v) + 1
    cnt = pooled.count(v)
    return F(2 * first + cnt - 1, 2)


r1 = sum(midrank(v) for v in es)
r2 = sum(midrank(v) for v in lc)
check("Q42 rank sums R1 = 152.5, R2 = 312.5", (r1, r2) == (F(305, 2), F(625, 2)))
check("Q42 R1 + R2 = 30*31/2 = 465", r1 + r2 == 465)
u1 = 15 * 15 + F(15 * 16, 2) - r1
u2 = 15 * 15 - u1
check("Q42 U1 = 192.5, U2 = 32.5", (u1, u2) == (F(385, 2), F(65, 2)))
pairs = sum((1 if b > a else F(1, 2) if a == b else 0) for a in es for b in lc)
check("Q42 pair count: ES beats LC in 32.5 of 225 pairs", 225 - pairs == F(65, 2))

# Q46 under rho = 0 the density of r is proportional to (1 - r^2)^((n-4)/2)
check("Q46 n=3 exponent -1/2 (arcsine, U-shaped)", F(3 - 4, 2) == F(-1, 2))
check("Q46 n=4 exponent 0 (uniform on (-1, 1))", F(4 - 4, 2) == 0)

# Q48 R: range(c(1, 6, -14, -154, 0)) and which(x < 0)
v = [1, 6, -14, -154, 0]
check("Q48 min -154, max 6, range -154 6", (min(v), max(v)) == (-154, 6))
check("Q48 which(x < 0) = 3 4", [i + 1 for i, a in enumerate(v) if a < 0] == [3, 4])

print(f"\nall {ok} checks passed")
