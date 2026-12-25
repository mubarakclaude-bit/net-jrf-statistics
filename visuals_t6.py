#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t6 (Cramer-Rao bound, Fisher information), seed/lesson_t6.json."""
import sys, math
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
from scipy import integrate, stats

VIS = {}

# s1 body[1]: sharp versus flat log-likelihood, exponential sample with mean 4 (lambda-hat = 1/4)
xbar = 4.0; lhat = 1 / xbar
def ll(lam, n): return n * math.log(lam) - lam * n * xbar
lams = grid(0.1, 0.5, 40)
curves = {}
for n in (3, 12):
    top = ll(lhat, n)
    curves[n] = [ll(l, n) - top for l in lams]
    assert max(curves[n]) <= 1e-9
    # curvature at the top: observed information n / lambda-hat^2
    h = 1e-4
    c = -(ll(lhat + h, n) - 2 * ll(lhat, n) + ll(lhat - h, n)) / h ** 2
    assert abs(c - n / lhat ** 2) < 1e-3 * n / lhat ** 2
assert abs(12 / lhat ** 2) == 4 * abs(3 / lhat ** 2) and 3 / lhat ** 2 == 48 and 12 / lhat ** 2 == 192
lo = min(min(v) for v in curves.values())
VIS["s1"] = [chart("sharp-vs-flat", "line", "The same estimate, more or less certain: log-likelihood relative to its peak",
    "Line chart of the exponential log-likelihood minus its maximum, against the rate lambda, for a sample mean of 4. The solid curve for n equal to 12 is a narrow steep peak at 0.25. The dashed curve for n equal to 3 is a wide shallow one.",
    lams, [series("n = 12", curves[12]), series("n = 3", curves[3], "alt")], at=1, xlab="λ", ylab="log-likelihood minus its maximum",
    ymin=math.floor(lo), ymax=0, marks=[{"x": lhat, "label": "λ̂ = 0.25"}],
    caption="Both samples have mean 4, so both peak at 0.25. The curvature there is n/λ̂² = 192 for n = 12 and 48 for n = 3: four times the information, and a peak that falls away four times as fast.")]

# s3 blocks[1]: both forms of Fisher information, one exponential observation, lambda = 2
lam = 2.0
f = lambda x: lam * math.exp(-lam * x)
U = lambda x: 1 / lam - x
EU = integrate.quad(lambda x: U(x) * f(x), 0, math.inf)[0]
EU2 = integrate.quad(lambda x: U(x) ** 2 * f(x), 0, math.inf)[0]
assert abs(EU) < 1e-9 and abs(EU2 - 1 / lam ** 2) < 1e-9          # Var(U) = 1/lam^2, mean zero
assert abs(-integrate.quad(lambda x: (-1 / lam ** 2) * f(x), 0, math.inf)[0] - 1 / lam ** 2) < 1e-9
VIS["s3"] = [steps("fisher-two-forms", "Two routes to the same I(λ): one exponential observation",
    "Four steps for an exponential observation with density lambda e to the minus lambda x: write the log-likelihood, differentiate once to get the score, show the score averages zero and has variance 1 over lambda squared, then differentiate again and get the same number.",
    [("Log-likelihood", "One observation.", "ℓ(λ) = ln λ − λx"),
     ("Score", "The first derivative. Its average is zero, since E[X] = 1/λ.", "U = 1/λ − x,  E[U] = 0"),
     ("Route 1: its variance", "Var(U) = Var(X).", "I(λ) = Var(U) = 1/λ²"),
     ("Route 2: curvature", "Differentiate again. It does not even involve x.", "ℓ″ = −1/λ²,  I(λ) = −E[ℓ″] = 1/λ²")],
    at=1, caption="Both routes give 1/λ². Route 2 took one line, which is why it is the one to use.")]

# s7 blocks[6]: U(0, theta): variance of the UMVUE against the formal bound
theta = 1
ns = list(range(1, 21))
def var_umvue(n, th=1): return F(th * th, n * (n + 2))
# Var of (n+1)/n X(n) by direct integration, n = 5
n5 = 5
dens = lambda x: n5 * x ** (n5 - 1)
m1 = integrate.quad(lambda x: x * dens(x), 0, 1)[0]; m2 = integrate.quad(lambda x: x * x * dens(x), 0, 1)[0]
assert abs(((n5 + 1) / n5) ** 2 * (m2 - m1 ** 2) - float(var_umvue(5))) < 1e-12
assert all(var_umvue(n) / F(1, n) == F(1, n + 2) for n in ns)      # formal floor 1/(n I), I = 1/theta^2
VIS["s7"] = [chart("support-depends", "line", "U(0, θ): the variance of the best unbiased estimator against the formula 1/(nI)",
    "Line chart for theta equal to 1 and n from 1 to 20. The dashed curve is the formal Cramér–Rao value theta squared over n. The solid curve, the variance of the unbiased estimator (n+1)/n times the sample maximum, equals theta squared over n times n plus 2 and lies below the dashed curve at every n, falling much faster.",
    ns, [series("variance of (n+1)/n · X₍ₙ₎", [var_umvue(n) for n in ns]), series("formal floor θ²/n", [F(1, n) for n in ns], "alt")],
    at=6, xlab="n", ylab="variance (θ = 1)", ymin=0, ymax=1,
    caption="An estimator sitting under a 'lower bound' means the bound was never a bound. The ratio of the two is 1/(n + 2). The support depends on θ, so the inequality does not apply.")]

# s8 body[1]: exponential rate, lambda = 0.5
lam = 0.5
nl = list(range(3, 31))
floor = [lam ** 2 / n for n in nl]
var_rate = [lam ** 2 / (n - 2) for n in nl]
assert lam ** 2 / 10 == 0.025 and lam ** 2 / 8 == 0.03125
# check Var((n-1)/T), T ~ Gamma(n, rate lam), by integration at n = 10
n = 10; g = stats.gamma(a=n, scale=1 / lam)
e1 = integrate.quad(lambda t: (n - 1) / t * g.pdf(t), 0, math.inf)[0]
e2 = integrate.quad(lambda t: ((n - 1) / t) ** 2 * g.pdf(t), 0, math.inf)[0]
assert abs(e1 - lam) < 1e-7 and abs(e2 - e1 ** 2 - 0.03125) < 1e-7
assert all(v > b for v, b in zip(var_rate, floor))
VIS["s8"] = [chart("rate-gap", "line", "The rate λ = 0.5: the best unbiased estimator never reaches the bound",
    "Line chart of variance against n from 3 to 30 for lambda equal to 0.5. The dashed curve is the Cramér–Rao floor lambda squared over n. The solid curve, the variance of the unbiased estimator (n−1) over the sum, is lambda squared over n minus 2 and sits above the floor at every n. At n equal to 10 they are 0.03125 and 0.025.",
    nl, [series("UMVUE (n−1)/ΣX: λ²/(n − 2)", var_rate), series("floor λ²/n", floor, "alt")], at=1, xlab="n", ylab="variance",
    marks=[{"x": 10, "label": "n = 10"}],
    caption="The gap closes as n grows but never to zero. At n = 10 the estimator's variance is 0.03125 against a floor of 0.025.")]

eff_rate = [F(n - 2, n) for n in nl]
assert eff_rate[nl.index(10)] == F(4, 5)
VIS["s8"].append(chart("efficiency-two-targets", "line", "Efficiency CRLB/Var for the same data, aimed at two different targets",
    "Line chart of efficiency against n from 3 to 30. The solid line at 1 is the sample mean estimating the mean, which attains the bound. The dashed curve, n minus 2 over n, is the best unbiased estimator of the rate, which stays below 1 and rises towards it.",
    nl, [series("X̄ estimating the mean 1/λ", [1] * len(nl)), series("UMVUE of the rate λ: (n − 2)/n", eff_rate, "alt")], at=3,
    xlab="n", ylab="efficiency", ymin=0, ymax=1.05,
    caption="Same family, same information. The mean's estimator has efficiency 1 at every n. The rate's has 0.8 at n = 10, because the score is linear in X̄, the target 1/λ, and not in anything that estimates λ."))

write("seed/lesson_t6.json", VIS, "1.10",
      "visuals added (visuals_t6.py) — sharp versus flat log-likelihood for n = 3 and 12, the two forms of Fisher information for one exponential observation, the U(0, θ) variance falling under the formal bound, the exponential-rate gap above the floor, and efficiency for the mean against the rate. Asserts observed curvature n/λ̂² = 48 and 192, E[U] = 0 and Var(U) = −E[ℓ″] = 1/λ² by integration, Var((n+1)/n X(n)) = θ²/(n(n+2)), Var((n−1)/ΣX) = λ²/(n−2) = 0.03125 against 0.025 at n = 10, and efficiency (n−2)/n.")
