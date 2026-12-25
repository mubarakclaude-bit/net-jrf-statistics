#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t7 (Bayesian estimation, conjugate priors), seed/lesson_t7.json."""
import sys
from math import sqrt, pi, exp
from fractions import Fraction as F
from scipy.stats import beta as B, norm
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[3]: weight on the prior = (a + b)/(a + b + n)
ns = list(range(0, 101, 5))
strengths = [(4, "Beta(2, 2): prior worth 4"), (10, "Beta(3, 7): prior worth 10"), (40, "Beta(20, 20): prior worth 40")]
w = lambda s, n: F(s, s + n)
assert w(4, 10) == F(2, 7) and round(float(w(4, 10)), 3) == 0.286           # the explore scene's readout
assert all(w(s, ns[i]) > w(s, ns[i + 1]) for s, _ in strengths for i in range(len(ns) - 1))
VIS["s1"] = [chart("prior-weight", "line", "The prior's share of the pooled sample, (α + β)/(α + β + n)",
    "Line chart of the prior weight against n from 0 to 100 for three priors worth 4, 10 and 40 pretend observations. Each starts at 1 and falls. At n = 10 the weight is 0.286, 0.5 and 0.8.",
    ns, [series(lab, [w(s, n) for n in ns], st) for (s, lab), st in zip(strengths, ("main", "alt", "aux"))], at=3, xlab="n, the real trials", ylab="weight on the prior",
    ymin=0, ymax=1,
    caption="No derivation: it is a count of pretend against real observations. At n = 10 the weak prior holds 4/14 = 0.286 of the evidence. The strong one still holds 0.8. All three fade, none vanish.")]
assert [float(w(s, 10)) for s, _ in strengths] == [2 / 7, 0.5, 0.8]

# s3 blocks[3]: Poisson versus exponential slots
VIS["s3"] = [compare("gamma-slots", "Same Gamma(α, β) prior, two likelihoods, opposite slots",
    "Two columns. Gamma with Poisson data: shape becomes alpha plus the sum of x, rate becomes beta plus n. Gamma with exponential data: shape becomes alpha plus n, rate becomes beta plus the sum of x.",
    [("Gamma–Poisson", "ac", ["Data: x₁…xₙ iid Poisson(λ)", "Shape: α + Σxᵢ (events)", "Rate: β + n (exposure)", "Mean: (α + Σxᵢ)/(β + n)"]),
     ("Gamma–Exponential", "och", ["Data: x₁…xₙ iid Exponential, rate λ", "Shape: α + n (the count)", "Rate: β + Σxᵢ (the total time)", "Mean: (α + n)/(β + Σxᵢ)"])],
    at=3, caption="Ask what the data count and what they measure. Counted events go to the shape; time observed goes to the rate. The two cases swap.")]

# s3 blocks[4]: normal-normal, prior N(0, 4), sigma^2 = 4, xbar = 2, played over n
tau2, sig2, xbar = 4.0, 4.0, 2.0
grid_x = grid(-3, 5, 64)
npdf = lambda x, m, v: exp(-(x - m) ** 2 / (2 * v)) / sqrt(2 * pi * v)
prior_y = [npdf(x, 0, tau2) for x in grid_x]
frs = []
for n in (1, 4, 16, 64):
    prec = 1 / tau2 + n / sig2
    mn = (0 / tau2 + n * xbar / sig2) / prec
    assert abs(mn - 2 * n / (1 + n)) < 1e-12 and abs(1 / prec - 1 / (1 / tau2 + n / sig2)) < 1e-15
    frs.append(frame("n = %d" % n, [prior_y, [npdf(x, xbar, sig2 / n) for x in grid_x], [npdf(x, mn, 1 / prec) for x in grid_x]],
                     "n = %d: posterior mean %s, posterior variance %s. Precision %s = %s + %s." % (n, r(mn, 3), r(1 / prec, 3), r(prec, 2), r(1 / tau2, 2), r(n / sig2, 2))))
VIS["s3"].append(chart("precision-weighted", "line", "Normal–Normal: prior N(0, 4), data mean x̄ = 2 with σ² = 4, played over n",
    "Three bell curves against mu: the fixed prior centred at 0, the likelihood centred at 2, and the posterior between them. As n goes from 1 to 64 the likelihood and posterior narrow and the posterior moves from 1 to almost 2.",
    grid_x, [series("prior", frs[0]["series"][0]["y"]), series("likelihood of x̄", frs[0]["series"][1]["y"], "alt"), series("posterior", frs[0]["series"][2]["y"], "aux")],
    at=4, xlab="μ", ylab="density", ymin=0, ymax=1.7, frames=frs, ms=1500,
    caption="Press play. At n = 1 prior and data weigh equally and the posterior mean is 1, halfway. By n = 64 it is 1.97, nearly at x̄ = 2: precision (1/τ² + n/σ²) is growing, and the data's share of it with it."))
assert abs(2 * 64 / 65 - 1.969) < 1e-3

# s3 blocks[7]: three summaries of a skewed posterior, Beta(2, 8)
a_, b_ = 2, 8
xs = grid(0, 0.8, 80)
dens = [B.pdf(x, a_, b_) for x in xs]
mean = F(a_, a_ + b_); mode = F(a_ - 1, a_ + b_ - 2); med = B.ppf(0.5, a_, b_)
assert mean == F(1, 5) and mode == F(1, 8) and mode < med < mean
VIS["s3"].append(chart("three-summaries", "line", "A skewed posterior, Beta(2, 8): mode, median and mean are three numbers",
    "Right-skewed density on 0 to 0.8, peaking at 0.125. Three marks: the mode at 0.125, the median at about 0.18, and the mean at 0.2.",
    xs, [series("Beta(2, 8) posterior", dens)], at=7, xlab="θ", ylab="density",
    marks=[{"x": float(mode), "label": "mode 0.125 (0–1 loss)"}, {"x": r(med, 3), "label": "median %s (absolute)" % r(med, 3), "style": "alt"}, {"x": float(mean), "label": "mean 0.2 (squared)"}],
    caption="The longer right tail pulls the mean up and past the median. Which of the three you report depends on the loss. For a symmetric posterior they would coincide."))

# s7 blocks[0]: equal-tail against HPD for Beta(2, 8)
lo_e, hi_e = B.ppf(0.025, a_, b_), B.ppf(0.975, a_, b_)
best = None
for i in range(0, 5000):
    p1 = 0.0001 * i                         # lower-tail mass 0 .. 0.05
    l, h = B.ppf(p1, a_, b_), B.ppf(p1 + 0.95, a_, b_)
    if best is None or h - l < best[1] - best[0]:
        best = (l, h)
assert best[1] - best[0] < hi_e - lo_e - 0.01 and abs(B.cdf(best[1], a_, b_) - B.cdf(best[0], a_, b_) - 0.95) < 1e-9
assert abs(B.pdf(best[0], a_, b_) - B.pdf(best[1], a_, b_)) < 5e-2        # equal density at the ends: the HPD signature
VIS["s7"] = [chart("hpd-vs-equal", "line", "A 95% credible interval for a skewed posterior, Beta(2, 8): HPD against equal tails",
    "Right-skewed density with the HPD interval shaded, from about %s to %s, and the equal-tailed interval marked from about %s to %s. The HPD is shorter: %s against %s." % (r(best[0], 3), r(best[1], 3), r(lo_e, 3), r(hi_e, 3), r(best[1] - best[0], 3), r(hi_e - lo_e, 3)),
    xs, [series("Beta(2, 8) posterior", dens)], at=0, xlab="θ", ylab="density",
    shade={"from": r(best[0], 4), "to": r(best[1], 4), "series": 0, "label": "95% HPD"},
    marks=[{"x": r(lo_e, 3), "label": "equal-tail low", "style": "alt"}, {"x": r(hi_e, 3), "label": "equal-tail high", "style": "alt"}],
    caption="Both hold 95%% of the posterior. The HPD interval is shorter, %s against %s, because it keeps the highest ground and gives up the long thin tail." % (r(best[1] - best[0], 3), r(hi_e - lo_e, 3)))]

# s7 blocks[2]: Jeffreys against uniform
xj = grid(0.02, 0.98, 48)
jef = [B.pdf(x, 0.5, 0.5) for x in xj]
assert jef[0] > 1 and jef[-1] > 1 and min(jef) < 1 and jef.index(min(jef)) == 24
VIS["s7"].append(chart("jeffreys", "line", "Jeffreys' prior for a probability, Beta(½, ½), against the uniform",
    "Line chart of two prior densities on 0 to 1. The uniform prior is flat at 1. Jeffreys' prior is U-shaped: above 1 near both ends, rising steeply at 0 and at 1, and about 0.64 at the middle.",
    xj, [series("Jeffreys: Beta(½, ½)", jef), series("uniform: Beta(1, 1)", [1] * len(xj), "alt")], at=2, xlab="θ", ylab="prior density", ymin=0, ymax=4,
    caption="Jeffreys' prior puts more mass near 0 and 1 than the uniform does, and less in the middle. 'Non-informative' does not mean 'pulls towards ½'."))
assert abs(min(jef) - 2 / pi) < 1e-9 and round(2 / pi, 2) == 0.64

write("seed/lesson_t7.json", VIS, "1.12",
      "visuals added (visuals_t7.py) — the prior's share against n, the Gamma slots for Poisson and exponential data, a normal–normal update played over n, the mode, median and mean of a skewed posterior, HPD against equal tails and Jeffreys' prior against the uniform. Asserts prior weight 4/14 = 0.286 at n = 10, μₙ = 2n/(n + 1), mode < median < mean for Beta(2, 8), an HPD shorter than the equal-tail interval with coverage 0.95, and the Jeffreys minimum 2/π.")
