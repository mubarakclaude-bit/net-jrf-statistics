# -*- coding: utf-8 -*-
"""Verification for the score/Wald scenes of inferencet10 and the Bayesian testing scene of inferencet7."""
from fractions import Fraction as F
from math import comb, log, sqrt, erfc, exp

def close(a, b, tol=5e-4):
    assert abs(a - b) < tol, (a, b)

def chi1_tail(x):
    return erfc(sqrt(x / 2.0))

# --- Score, Wald and likelihood ratio: Bernoulli, n = 100, 60 successes, H0: p = 1/2 ---
n, x = 100, 60
p0, ph = F(1, 2), F(x, n)
score = x / p0 - (n - x) / (1 - p0)
info = 1 / (p0 * (1 - p0))                      # per observation
assert score == 40 and info == 4
R = score ** 2 / (n * info)
assert R == 4
W = n * (ph - p0) ** 2 / (ph * (1 - ph))
assert W == F(25, 6)
LR = 2 * (x * log(ph / p0) + (n - x) * log((1 - ph) / (1 - p0)))
close(float(W), 4.1667)
close(LR, 4.0271)
assert R < LR < W and R > 3.841
close(chi1_tail(float(R)), 0.0455)

# The same three on a smaller sample where they disagree: n = 20, x = 14
m, y = 20, 14
q = F(y, m)
R2 = m * (q - p0) ** 2 / (p0 * (1 - p0))
W2 = m * (q - p0) ** 2 / (q * (1 - q))
LR2 = 2 * (y * log(q / p0) + (m - y) * log((1 - q) / (1 - p0)))
assert R2 == F(16, 5) and W2 == F(80, 21)
close(float(W2), 3.8095)
close(LR2, 3.2913)
assert float(W2) < 3.841 and float(R2) < 3.841

# Normal mean, sigma known: all three equal n (xbar - mu0)^2 / sigma^2
for (k, xb, mu0, s2) in [(9, 5.5, 5.0, 4.0), (25, 1.2, 2.0, 9.0)]:
    sc = k * (xb - mu0) / s2
    i1 = 1 / s2
    a = sc ** 2 / (k * i1)
    b = k * (xb - mu0) ** 2 * i1
    c = k * (xb - mu0) ** 2 / s2
    close(a, c, 1e-12); close(b, c, 1e-12)

# Normal mean, sigma^2 a nuisance parameter: score uses restricted variance, Wald the unrestricted one
data = [3.1, 4.7, 5.9, 6.4, 5.2, 4.0, 7.1, 5.6]
mu0 = 4.5
k = len(data)
xb = sum(data) / k
v1 = sum((d - xb) ** 2 for d in data) / k
v0 = sum((d - mu0) ** 2 for d in data) / k
Rn = (k * (xb - mu0) / v0) ** 2 / (k / v0)
Wn = k * (xb - mu0) ** 2 / v1
Ln = k * log(v0 / v1)
close(Rn, k * (xb - mu0) ** 2 / v0, 1e-12)
assert v0 > v1 and Rn < Ln < Wn

# Information partition: the top-left block of the inverse is 1 / (I11 - I12 I22^-1 I21)
I11, I12, I22 = F(5), F(2), F(4)
det = I11 * I22 - I12 ** 2
assert I22 / det == 1 / (I11 - I12 ** 2 / I22)

# --- Bayesian testing: simple v simple, N(theta, 1), n = 4, H0: theta = 0, H1: theta = 1, xbar = 0.8 ---
nn, xbar = 4, 0.8
logB10 = -nn / 2.0 * ((xbar - 1) ** 2 - (xbar - 0) ** 2)
B10 = exp(logB10)
close(logB10, 1.2, 1e-9)
close(B10, 3.3201)
for prior1, want_odds, want_p1 in [(0.5, 3.3201, 0.7685), (0.2, 0.8300, 0.4536)]:
    odds = B10 * prior1 / (1 - prior1)
    close(odds, want_odds)
    close(odds / (1 + odds), want_p1)
    # direct Bayes theorem from the two densities of xbar ~ N(theta, 1/n)
    f = lambda t: exp(-nn * (xbar - t) ** 2 / 2)
    direct = f(1) * prior1 / (f(0) * (1 - prior1) + f(1) * prior1)
    close(direct, odds / (1 + odds), 1e-12)

# Composite: H0: p = 1/2 against H1: p ~ Uniform(0,1), 7 successes in 10 trials
N, s = 10, 7
m0 = F(comb(N, s), 2 ** N)
m1 = F(1, N + 1)                                 # C(N,s) B(s+1, N-s+1)
fact = lambda a: 1 if a < 2 else a * fact(a - 1)
assert m1 == comb(N, s) * F(fact(s) * fact(N - s), fact(N + 1))
assert m0 == F(15, 128) and m1 == F(1, 11)
BF = m1 / m0
assert BF == F(128, 165)
close(float(BF), 0.7758)
post0 = 1 / (1 + BF)
assert post0 == F(165, 293)
close(float(post0), 0.5631)
# the maximised likelihood ratio favours H1, unlike the averaged one
mx = 0.7 ** 7 * 0.3 ** 3 / 0.5 ** 10
close(mx, 2.2770)
assert mx > 1 > BF

print("all score, Wald and Bayes factor checks passed")

# --- Wald is not invariant: the Bernoulli sample again, on the log-odds scale ---
phi = log(0.6 / 0.4)
W_logit = 100 * phi ** 2 * (0.6 * 0.4)           # information per observation for the log-odds is p(1-p)
close(W_logit, 3.9457)
assert W_logit < float(W) and W_logit > 3.841
print("log-odds Wald check passed")
