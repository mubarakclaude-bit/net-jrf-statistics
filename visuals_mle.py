#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t4 (maximum likelihood), seed/lesson_mle.json. Method: docs/VISUALS.md."""
import sys
from math import exp, pi, sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
phi = lambda x: exp(-x * x / 2) / sqrt(2 * pi)

# s1 body[4]: probability versus likelihood
VIS["s1"] = [compare("prob-vs-lik", "The same formula, read two ways",
    "Two columns comparing probability, where the parameter is fixed and the data vary, with likelihood, where the data are fixed and the parameter varies.",
    [("Probability", "ac", ["θ is fixed, known", "x varies over every outcome", "Sums or integrates to 1 over x", "Question: how likely is this x?"]),
     ("Likelihood", "ok", ["x is fixed at what you observed", "θ varies over every candidate", "Need not integrate to 1 over θ", "Question: which θ makes this x least surprising?"])],
    at=4, caption="The density is the same function in both columns. Only the symbol you let move changes.")]

# s3 blocks[7]: three-point parameter space (CSIR example), observations 0 and 2
g = lambda x: exp(-abs(x)) / 2
f = lambda th, x: th * phi(x) + (1 - th) * g(x)
L = [f(th, 0) * f(th, 2) for th in (0, 0.5, 1)]
assert abs(L[0] - 0.03383) < 5e-6 and abs(L[1] - 0.02734) < 5e-6 and abs(L[2] - 0.02154) < 5e-6
assert L[0] == max(L)
VIS["s3"] = [chart("three-point", "bar", "Three allowed values: compute each likelihood, take the largest",
    "Bar chart of the likelihood at theta equal to 0, one half and 1: about 0.0338, 0.0273 and 0.0215. The tallest bar is theta equal to 0.",
    [1, 2, 3], [series("L(θ)", L)], at=7, xlabels=["θ = 0", "θ = 1/2", "θ = 1"], ymin=0, ymax=0.04, xlab="allowed θ", ylab="L(θ)",
    caption="No curve, so no derivative. The tallest of the three bars is the MLE, θ̂ = 0.")]

# s3 blocks[10]: constrained normal mean, mu_hat = max(xbar, 0)
xs = grid(-3, 3, 24)
assert all(max(x, 0) >= 0 for x in xs)
VIS["s3"].append(chart("project-mean", "line", "The constrained MLE is the sample mean pushed back onto μ ≥ 0",
    "Line chart of mu hat against the sample mean. The dashed diagonal is the unconstrained MLE, the sample mean. The solid line follows the diagonal for sample means above zero and stays at zero below it.",
    xs, [series("μ̂ = max(x̄, 0)", [max(x, 0) for x in xs]), series("unconstrained MLE x̄", xs, "alt")], at=10,
    xlab="sample mean x̄", ylab="estimate", marks=[{"x": 0, "label": "boundary"}],
    caption="Where x̄ is allowed the two lines agree. Where x̄ is negative the MLE sits on the boundary at 0. This bend is why it is not unbiased."))

# s7 blocks[7]: mu <= 5, data 3, 6, 9
data = [3, 6, 9]
assert F(sum(data), 3) == 6
mus = grid(2, 8, 24)
ll = [-0.5 * sum((x - m) ** 2 for x in data) for m in mus]
top = max(range(len(mus)), key=lambda i: ll[i])
assert mus[top] == 6.0
c5 = ll[mus.index(5.0)]
assert all(ll[i] <= c5 for i in range(len(mus)) if mus[i] <= 5)
VIS["s7"] = [chart("clip-quadratic", "line", "Log-likelihood for the June 2023 sample 3, 6, 9, with μ ≤ 5",
    "Downward parabola in mu, peaking at mu equal to 6, the sample mean. The region mu at most 5 is shaded. Within it the curve is highest at mu equal to 5.",
    mus, [series("ℓ(μ) = −½Σ(xᵢ − μ)²", ll)], at=7, xlab="μ", ylab="log-likelihood",
    marks=[{"x": 6, "label": "x̄ = 6"}, {"x": 5, "label": "μ = 5", "style": "alt"}],
    shade={"from": 2, "to": 5, "series": 0, "label": "allowed: μ ≤ 5"},
    caption="The peak at 6 is outside the allowed region. The curve rises all the way to 5, so the constrained MLE is the boundary value 5.")]

# s7 blocks[11]: mean, median and blend, Uniform(theta-1, theta+1)
ms = [3, 5, 7, 9, 11, 15, 21]
vm = [F(1, 3 * m) for m in ms]; vmed = [F(1, m + 2) for m in ms]
vt = [F(7 * m + 5, 12 * m * (m + 2)) for m in ms]
for m, a, b, t in zip(ms, vm, vmed, vt):
    cov = F(m + 1, 2 * m * (m + 2))
    assert (a + b + 2 * cov) / 4 == t and a < t < b
VIS["s7"].append(chart("mean-median-blend", "line", "Three unbiased estimators of θ in the uniform location model: variance against m",
    "Line chart of variance against odd sample size m from 3 to 21. The sample mean has the lowest variance, the blend of mean and median sits in the middle, and the median has the highest. All three fall as m grows.",
    ms, [series("Var(X̄) = 1/(3m)", vm), series("Var(T), T = (X̄ + M)/2", vt, "alt"), series("Var(M) = 1/(m + 2)", vmed, "aux")], at=11,
    xlab="sample size m (odd)", ylab="variance",
    caption="The blend is always between its two parts, never below the better one. Averaging two unbiased estimators keeps unbiasedness; it does not buy efficiency."))

# s9 body[5]: Uniform(theta-1, theta+1) plateau
sample = [4.2, 5.1, 5.6]
lo, hi = max(sample) - 1, min(sample) + 1
assert (lo, hi) == (4.6, 5.2) and hi - lo > 0
th = grid(3.5, 6.5, 60)
Ly = [0.5 ** 3 if lo - 1e-9 <= t <= hi + 1e-9 else 0 for t in th]
assert max(Ly) == 0.125 and sum(1 for v in Ly if v) > 1
VIS["s9"] = [chart("plateau", "line", "Uniform(θ − 1, θ + 1): a whole interval of maximisers",
    "Likelihood against theta for the sample 4.2, 5.1, 5.6. It is zero, then flat at 1/8 between 4.6 and 5.2, then zero again.",
    th, [series("L(θ) = 2⁻³ on the feasible set", Ly)], at=6, xlab="θ", ylab="L(θ)", ymin=0, ymax=0.16,
    marks=[{"x": 4.6, "label": "x₍₃₎ − 1 = 4.6"}, {"x": 5.2, "label": "x₍₁₎ + 1 = 5.2", "style": "alt"}],
    caption="Every θ from 4.6 to 5.2 gives the same, highest likelihood. The MLE is not unique: it is the whole interval.")]

write("seed/lesson_mle.json", VIS, "1.10",
      "visuals added (visuals_mle.py) — a probability-versus-likelihood comparison, the three-point likelihood bars, the constrained mean, the clipped likelihood for 3, 6, 9, the variances of mean, median and blend, and the uniform plateau. Asserts L(0), L(1/2), L(1), the peak at 6, Var(T) as the average of the parts and between them, and the interval [4.6, 5.2].")
