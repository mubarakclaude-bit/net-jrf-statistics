#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t3 (Rao-Blackwell, Lehmann-Scheffe), seed/lesson_t3.json."""
import sys
from math import exp, factorial
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1/s3: Rao-Blackwellise 1{X1 = 0} on the Poisson total.  eta(t) = P(X1 = 0 | T = t) = ((n-1)/n)^t
n = 5
pois = lambda lam, k: exp(-lam) * lam ** k / factorial(k)
ts = list(range(0, 13))
eta = [F(n - 1, n) ** t for t in ts]
for lam in (0.8, 2.0):                                  # lambda cancels
    for t in ts:
        cond = pois(lam, 0) * pois((n - 1) * lam, t) / pois(n * lam, t)
        assert abs(cond - float(eta[t])) < 1e-12
assert eta[7] == F(4, 5) ** 7 and abs(float(eta[7]) - 0.2097) < 5e-5
VIS["s1"] = [chart("rb-poisson", "bar", "Conditioning 1{X₁ = 0} on the total, n = 5 Poisson observations",
    "Bar chart of the improved estimator, four fifths to the power t, for totals t from 0 to 12. It falls smoothly from 1 at t = 0, to about 0.21 at t = 7, to about 0.07 at t = 12. The original estimator could only return 0 or 1.",
    ts, [series("E[δ | ΣXᵢ = t] = (4/5)ᵗ", eta)], at=3, xlab="observed total t = ΣXᵢ", ylab="estimate of exp(−λ)", ymin=0, ymax=1,
    caption="The all-or-nothing 0 or 1 becomes a smooth guess that uses all five observations. Total 7 gives (4/5)⁷ ≈ 0.21, and the λ drops out of the answer, as sufficiency promised.")]

# s3 blocks[3]: the decomposition
VIS["s3"] = [anatomy("rb-variance", "The variance split that proves Rao–Blackwell",
    "Var of delta equals E of Var of delta given T plus Var of E of delta given T. The first term is an expectation of a variance, so it is at least zero, and the second term is the variance of the improved estimator.",
    [("Var(δ)", "the original estimator", "dim"), ("=", None, None), ("E[Var(δ | T)]", "the part T does not explain: ≥ 0", "bad"), ("+", None, None),
     ("Var(η(T))", "the improved estimator: what is left", "ok")], at=3,
    caption="Throwing away the red term can only lower the variance. It is zero only when δ was already a function of T.")]

# s3 blocks[6]: variance of aX1 + (1-a)X2
a_s = grid(-1, 2, 30)
v = [a * a + (1 - a) ** 2 for a in a_s]
assert 1 ** 2 + 0 == 1 and 3 ** 2 + (1 - 3) ** 2 == 13 and min(v) == 0.5 and a_s[v.index(0.5)] == 0.5
VIS["s3"].append(chart("blend-variance", "line", "Every blend aX₁ + (1 − a)X₂ is unbiased; the variance picks one",
    "Parabola of variance over sigma squared against a. Minimum 1/2 at a = 1/2. Equals 1 at a = 1, which is X₁ alone, and 13 at a = 3.",
    a_s, [series("Var(aX₁ + (1−a)X₂)/σ² = a² + (1−a)²", v)], at=6, xlab="weight a", ylab="variance / σ²", ymin=0, ymax=6,
    marks=[{"x": 0.5, "label": "average: ½"}, {"x": 1, "label": "X₁ alone: 1", "style": "alt"}],
    caption="All points on this curve are unbiased. The bottom of the bowl, at a = ½, is the one with smallest variance."))

# s7 blocks[3]: h(x) = (-1)^x for e^(-2 lambda)
lam = 0.5
assert abs(sum((-1) ** x * pois(lam, x) for x in range(60)) - exp(-2 * lam)) < 1e-12
xs = list(range(0, 9))
VIS["s7"] = [chart("absurd-umvue", "bar", "The UMVUE of e^(−2λ) from one Poisson observation",
    "Bar chart of h of x equals minus one to the power x, for x from 0 to 8. The bars alternate between plus 1 and minus 1. A dashed line shows the target e to the minus 2 lambda, about 0.37 at lambda 0.5.",
    xs, [series("h(x) = (−1)ˣ", [(-1) ** x for x in xs])], at=3, xlab="the one observation x", ylab="estimate", ymin=-1.2, ymax=1.2,
    hline=[{"y": r(exp(-2 * lam), 3), "label": "target exp(−2λ), λ = 0.5"}],
    caption="Its average over x is exactly the target, so it is unbiased. But every single value it returns is +1 or −1, and the target is between 0 and 1.")]

# s7 blocks[6]: MSE / sigma^4 of S/c, S ~ sigma^2 chi2_{n-1}
ns = list(range(3, 21))
mse = lambda n, c: (F(n - 1, c) - 1) ** 2 + F(2 * (n - 1), c * c)
assert all(mse(m, m + 1) < mse(m, m) < mse(m, m - 1) for m in ns)
assert mse(10, 9) == F(2, 9) and mse(10, 11) == F(2, 11)
VIS["s7"].append(chart("mse-divisors", "line", "Mean squared error of S/c for σ²: unbiased is not the most accurate",
    "Line chart of mean squared error over sigma to the fourth against n for three divisors: n minus 1, n and n plus 1. The divisor n plus 1 is lowest at every n, the divisor n minus 1 is highest.",
    ns, [series("divisor n − 1 (UMVUE) : 2/(n−1)", [mse(m, m - 1) for m in ns]), series("divisor n (MLE)", [mse(m, m) for m in ns], "alt"),
         series("divisor n + 1", [mse(m, m + 1) for m in ns], "aux")], at=6, xlab="n", ylab="MSE / σ⁴",
    caption="The UMVUE is the top line. Letting the estimator be a little biased lowers the MSE at every n. The gap fades as n grows."))

VIS["s7"].append(compare("not-invariant", "The MLE is invariant under g; the UMVUE is not",
    "Two columns for the uniform on 0 to theta. The MLE of theta squared is the square of the maximum. The UMVUE of theta squared, n plus 2 over n times the squared maximum, is not the square of the UMVUE of theta.",
    [("MLE, U(0, θ)", "ac", ["MLE of θ: X₍ₙ₎", "MLE of θ²: X₍ₙ₎², the square of the first", "Holds for any g"]),
     ("UMVUE, U(0, θ)", "och", ["UMVUE of θ: (n+1)/n · X₍ₙ₎", "UMVUE of θ²: (n+2)/n · X₍ₙ₎²", "Square of the first: ((n+1)/n)² X₍ₙ₎², a different number"])],
    at=4, caption="Unbiasedness is not preserved by squaring, so the UMVUE of a function is not that function of the UMVUE."))
assert F(6, 5) ** 2 != F(7, 5)                          # n = 5: ((n+1)/n)^2 = 1.44, (n+2)/n = 1.4

write("seed/lesson_t3.json", VIS, "1.11",
      "visuals added (visuals_t3.py) — the Rao–Blackwellised Poisson estimator, the variance-split anatomy, the blend variance curve, the alternating UMVUE of e^(−2λ), the MSE of three divisors and the MLE-versus-UMVUE invariance comparison. Asserts that the conditional (4/5)^t does not depend on λ, that Σ(−1)^x P(x) = e^(−2λ), the minimum ½ at a = ½, and the MSE ordering for n = 3 to 20.")
