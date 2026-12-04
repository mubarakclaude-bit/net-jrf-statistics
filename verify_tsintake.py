"""Verification for the time-series intake additions (lessons 8.2, 8.5, 8.7, 8.8).

Every number in the new scenes is computed here and asserted. Standard library only.
"""
import cmath
import itertools
import math
import random
from fractions import Fraction as F


def close(a, b, tol=5e-4):
    assert abs(a - b) <= tol, (a, b)


def det(m):
    m = [row[:] for row in m]
    n, d = len(m), F(1)
    for i in range(n):
        p = next((r for r in range(i, n) if m[r][i] != 0), None)
        if p is None:
            return F(0)
        if p != i:
            m[i], m[p] = m[p], m[i]
            d = -d
        d *= m[i][i]
        for r in range(i + 1, n):
            f = m[r][i] / m[i][i]
            m[r] = [a - f * b for a, b in zip(m[r], m[i])]
    return d


def solve(a, b):
    n = len(a)
    m = [[F(v) for v in row] + [F(b[i])] for i, row in enumerate(a)]
    for i in range(n):
        p = next(r for r in range(i, n) if m[r][i] != 0)
        m[i], m[p] = m[p], m[i]
        m[i] = [v / m[i][i] for v in m[i]]
        for r in range(n):
            if r != i:
                m[r] = [x - m[r][i] * y for x, y in zip(m[r], m[i])]
    return [row[n] for row in m]


# ---------- 8.2: divisor T against T - k ----------
x = [1, 1, 1, -1, -1, -1]
T = len(x)
assert sum(x) == 0
cross = [sum(x[t] * x[t - k] for t in range(k, T)) for k in range(T)]
assert cross == [6, 3, 0, -3, -2, -1]
by_t = [F(c, T) for c in cross]
by_tk = [F(c, T - k) for k, c in enumerate(cross)]
assert by_t[:4] == [1, F(1, 2), 0, F(-1, 2)]
assert by_tk[:4] == [1, F(3, 5), 0, -1]


def toeplitz(g, n):
    return [[g[abs(i - j)] for j in range(n)] for i in range(n)]


assert all(det(toeplitz(by_t, n)) > 0 for n in range(1, 7))
dets = [det(toeplitz(by_tk, n)) for n in range(1, 5)]
assert dets[3] < 0
a = [1, -1, 0, 1]
quad = sum(a[i] * a[j] * by_tk[abs(i - j)] for i in range(4) for j in range(4))
assert quad == F(-1, 5), quad
quad_t = sum(a[i] * a[j] * by_t[abs(i - j)] for i in range(4) for j in range(4))
assert quad_t == 1, quad_t

# the sequence (1, rho, 0, 0, ...) is valid exactly when |rho| <= 1/2
for rho in (-0.6, -0.5, -0.3, 0.3, 0.5, 0.6):
    lowest = min(1 + 2 * rho * math.cos(math.pi * i / 1000) for i in range(1001))
    assert (lowest >= -1e-12) == (abs(rho) <= 0.5)
close(1 - 2 * 0.6, -0.2)

# ---------- 8.2: Box-Pierce and Ljung-Box ----------
r = [0.05, -0.18, 0.12, 0.20, -0.10, 0.08]
n = 100
bp = n * sum(v * v for v in r)
lb = n * (n + 2) * sum(v * v / (n - k) for k, v in enumerate(r, 1))
close(bp, 10.57)
close(lb, 11.162, 1e-3)


def chi2_cdf(q, k):
    s, h = k / 2, q / 2
    term = total = 1 / s
    for i in range(1, 500):
        term *= h / (s + i)
        total += term
    return total * math.exp(-h + s * math.log(h) - math.lgamma(s))


close(chi2_cdf(11.070, 5), 0.95, 1e-4)
close(chi2_cdf(12.592, 6), 0.95, 1e-4)
assert bp < 11.070 < lb < 12.592
print("portmanteau", round(bp, 3), round(lb, 3))

# ---------- 8.5: AIC and the prediction error decomposition ----------
s2 = {1: 1.50, 2: 1.20, 3: 1.19}
aic = {p: 100 * math.log(v) + 2 * p for p, v in s2.items()}
for p, v in ((1, 42.55), (2, 22.23), (3, 23.40)):
    close(aic[p], v, 5e-3)
assert min(aic, key=aic.get) == 2
fit = {p: 100 * math.log(v) for p, v in s2.items()}
close(fit[1] - fit[2], 22.31, 5e-3)
close(fit[2] - fit[3], 0.84, 5e-3)
assert fit[2] - fit[3] < 2 < fit[1] - fit[2]
assert fit[2] - fit[3] < 3.841
print("aic", {p: round(v, 2) for p, v in aic.items()})

# prediction error decomposition equals the joint Gaussian density for an AR(1)
phi, sig2, y = 0.6, 1.3, [0.4, -0.7, 1.1]
g0 = sig2 / (1 - phi ** 2)
cov = [[g0 * phi ** abs(i - j) for j in range(3)] for i in range(3)]
exact = [[F(v) for v in row] for row in cov]
z = solve(exact, [F(v) for v in y])
joint = 3 * math.log(2 * math.pi) + math.log(float(det(exact))) + sum(v * float(w) for v, w in zip(y, z))
pred = [(0.0, g0)] + [(phi * y[t - 1], sig2) for t in (1, 2)]
dec = sum(math.log(2 * math.pi) + math.log(P) + (y[t] - m) ** 2 / P for t, (m, P) in enumerate(pred))
close(joint, dec, 1e-9)

# ---------- 8.7: spectral distribution of a random-phase cosine ----------
w0, N = 1.0, 2000
for t in (0, 3):
    for k in range(5):
        us = [-math.pi + 2 * math.pi * i / N for i in range(N)]
        mean = sum(math.cos(w0 * t + u) for u in us) / N
        gk = sum(math.cos(w0 * t + u) * math.cos(w0 * (t + k) + u) for u in us) / N
        close(mean, 0, 1e-9)
        close(gk, 0.5 * math.cos(w0 * k), 1e-9)
        # two jumps of 1/4 at +w0 and -w0 reproduce gamma_k
        close((0.25 * cmath.exp(1j * w0 * k) + 0.25 * cmath.exp(-1j * w0 * k)).real, gk, 1e-9)


# ---------- 8.7: filter theorem ----------
def f_ar(w, ph, s=1.0):
    return s / (2 * math.pi * abs(1 - ph * cmath.exp(-1j * w)) ** 2)


def gain(w):
    return abs((cmath.exp(-1j * w) + 1 + cmath.exp(1j * w)) / 3) ** 2


def integral(f, m=4000):
    h = 2 * math.pi / m
    return sum(f(-math.pi + h * i) for i in range(m)) * h


vx = integral(lambda w: f_ar(w, -0.5))
vy = integral(lambda w: gain(w) * f_ar(w, -0.5))
close(vx, 4 / 3, 1e-9)
close(vy, 2 / 9, 1e-9)
close(vy / vx, 1 / 6, 1e-9)
close(gain(2 * math.pi / 3), 0, 1e-12)
close(gain(0), 1, 1e-12)
close(gain(math.pi), 1 / 9, 1e-12)
for w in (0.3, 1.2, 2.9):
    close(gain(w), (1 + 2 * math.cos(w)) ** 2 / 9, 1e-12)
# direct time-domain check of Var(Y)
direct = sum(vx * (-0.5) ** abs(i - j) for i in range(3) for j in range(3)) / 9
close(direct, 2 / 9, 1e-9)

# ARMA(1,1), minus convention: y = ph*y(-1) + e - th*e(-1)
ph, th = 0.5, -0.4


def f_arma(w):
    z_ = cmath.exp(-1j * w)
    return abs(1 - th * z_) ** 2 / abs(1 - ph * z_) ** 2 / (2 * math.pi)


psi = [1.0] + [ph ** (j - 1) * (ph - th) for j in range(1, 200)]
for k in range(4):
    from_series = sum(psi[j] * psi[j + k] for j in range(150))
    from_spec = integral(lambda w: f_arma(w) * math.cos(w * k))
    close(from_series, from_spec, 1e-9)
g_0 = integral(f_arma)
g_1 = integral(lambda w: f_arma(w) * math.cos(w))
close(g_0, 2.08, 1e-9)
close(g_1, 1.44, 1e-9)
close(f_arma(0) * 2 * math.pi, 7.84, 1e-9)
close(f_arma(math.pi) * 2 * math.pi, 0.16, 1e-9)

# ---------- 8.8: turning points, exact by enumeration ----------
for m in range(4, 10):
    counts = []
    for p in itertools.permutations(range(m)):
        counts.append(sum((p[i] - p[i - 1]) * (p[i + 1] - p[i]) < 0 for i in range(1, m - 1)))
    mean = F(sum(counts), len(counts))
    var = F(sum(c * c for c in counts), len(counts)) - mean ** 2
    assert mean == F(2 * (m - 2), 3), (m, mean)
    assert var == F(16 * m - 29, 90), (m, var)
mu, v = 2 * (102 - 2) / 3, (16 * 102 - 29) / 90
close(mu, 66.667, 1e-3)
close(v, 17.811, 1e-3)
close(math.sqrt(v), 4.220, 1e-3)
lo, hi = mu - 1.96 * math.sqrt(v), mu + 1.96 * math.sqrt(v)
close(lo, 58.39, 5e-3)
close(hi, 74.94, 5e-3)
close((52 - mu) / math.sqrt(v), -3.48, 5e-3)
print("turning points", round(mu, 3), round(v, 3), round(lo, 2), round(hi, 2))


# ---------- 8.8: local polynomial weights ----------
def local_weights(half, degree):
    ts = range(-half, half + 1)
    xtx = [[sum(t ** (i + j) for t in ts) for j in range(degree + 1)] for i in range(degree + 1)]
    first = solve(xtx, [1] + [0] * degree)
    return [sum(c * t ** i for i, c in enumerate(first)) for t in ts]


w7 = local_weights(3, 3)
assert w7 == [F(v_, 21) for v_ in (-2, 3, 6, 7, 6, 3, -2)]
assert local_weights(3, 2) == w7
w5 = local_weights(2, 2)
assert w5 == [F(v_, 35) for v_ in (-3, 12, 17, 12, -3)]
assert sum(w5) == 1 and sum(w7) == 1
for c in (F(1), F(7, 3)):
    trend = lambda t: 2 + 3 * t + c * t * t
    assert sum(trend(t) for t in (-1, 0, 1)) / 3 - trend(0) == 2 * c / 3
    assert sum(wt * trend(t) for wt, t in zip(w5, range(-2, 3))) == trend(0)
cubic = lambda t: 1 - t + 2 * t * t + 5 * t ** 3
assert sum(wt * cubic(t) for wt, t in zip(w7, range(-3, 4))) == cubic(0)
assert sum(wt ** 2 for wt in w5) == F(17, 35)

# variate difference: variance factor of the q-th difference of white noise
for q in range(1, 8):
    assert sum(((-1) ** j * math.comb(q, j)) ** 2 for j in range(q + 1)) == math.comb(2 * q, q)
assert [math.comb(2 * q, q) for q in (1, 2, 3, 4)] == [2, 6, 20, 70]
random.seed(1)
series = [3 + 0.5 * t + 0.02 * t * t + random.gauss(0, 2) for t in range(400)]
V, d = [], series
for q in range(1, 6):
    d = [d[i] - d[i - 1] for i in range(1, len(d))]
    m_ = sum(d) / len(d)
    V.append(sum((u - m_) ** 2 for u in d) / len(d) / math.comb(2 * q, q))
assert V[0] > 2 * V[1] and all(3 < u < 5 for u in V[1:]), V
print("variate difference", [round(u, 2) for u in V])

# ---------- 8.8: double exponential smoothing on an exact line ----------
al, b0, b1, t0 = 0.2, 10.0, 3.0, 500
X = [b0 + b1 * t for t in range(t0 + 1)]
S1 = X[0] - (1 - al) / al * b1
S2 = X[0] - 2 * (1 - al) / al * b1
close(S1, b0 - 12, 1e-9)
for t in range(1, t0 + 1):
    S1 = al * X[t] + (1 - al) * S1
    S2 = al * S1 + (1 - al) * S2
close(S1, X[-1] - b1 * (1 - al) / al, 1e-8)
close(X[-1] + b1 - S1, b1 / al, 1e-8)
close(2 * S1 - S2, X[-1], 1e-8)
close(al * (S1 - S2) / (1 - al), b1, 1e-8)
level, slope = 2 * 50 - 46, 0.2 * (50 - 46) / 0.8
close(level, 54)
close(slope, 1)
close(level + 3 * slope, 57)

print("ALL TIME-SERIES INTAKE CHECKS PASSED")
