#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t10 (likelihood ratio test, Wilks), seed/lesson_t10.json."""
import sys
from math import exp, log
from scipy.stats import chi2
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[2]: what a restriction costs. N(mu, 1), n = 9, xbar = 0.9, H0: mu = 0
n, xb, mu0 = 9, 0.9, 0.0
mus = grid(-0.4, 2, 24)                                     # the part of the parabola above the axis floor of -8
ll = [-n * (m - xb) ** 2 / 2 for m in mus]                 # log-likelihood relative to its peak
gap = ll[mus.index(xb)] - ll[mus.index(mu0)]
assert abs(gap - 3.645) < 1e-9 and abs(-2 * log(exp(-gap)) - n * (xb - mu0) ** 2) < 1e-9 and 2 * gap > chi2.ppf(0.95, 1)
VIS["s1"] = [chart("restriction-cost", "line", "Fit with and without the restriction: N(μ, 1), n = 9, x̄ = 0.9, H₀: μ = 0",
    "Downward parabola of log-likelihood against mu, peaking at 0 at mu equal to 0.9. At mu equal to 0, H₀, it stands 3.645 below the peak.",
    mus, [series("ℓ(μ) − ℓ(x̄)", ll)], at=2, xlab="μ", ylab="log-likelihood below the peak", ymin=-8, ymax=0.5,
    marks=[{"x": 0.9, "label": "unrestricted fit, μ = x̄"}, {"x": 0, "label": "H₀: μ = 0", "style": "alt"}],
    caption="The distance from the peak down to H₀ is what the restriction costs: 3.645 here. Twice that, 7.29, is −2 log λ, which is more than 3.841, so H₀ is rejected at 5%.")]

# s3 blocks[1]: anatomy of lambda
VIS["s3"] = [anatomy("lambda-anatomy", "The likelihood ratio, numerator and denominator",
    "The ratio lambda of x equals the supremum of L over theta in Theta zero divided by the supremum of L over theta in Theta. The top is maximised with H₀ imposed, the bottom with no restriction.",
    [("λ(x)", "ratio of two best fits", "dim"), ("=", None, None), ("sup L(θ | x), θ ∈ Θ₀", "best fit with H₀ imposed", "ac"), ("/", None, None),
     ("sup L(θ | x), θ ∈ Θ", "best fit with no restriction: the whole space", "ok")], at=1,
    caption="Θ₀ lies inside Θ, so the bottom is at least the top: 0 < λ ≤ 1. The bottom is never over Θ₁ alone."),
  compare("q30-statements", "June 2026 Q30: what is true of λ and −2 log λ",
    "Two columns. True: the denominator is over the whole space, the range is 0 below lambda and at most 1, lambda is a function of a sufficient statistic, reject for small lambda, and minus 2 log lambda is asymptotically chi-square. False: denominator over Theta one, range up to infinity, standard normal limit.",
    [("True", "ok", ["Denominator: sup over all of Θ", "0 < λ ≤ 1", "λ depends on the data only via a sufficient statistic", "Reject for small λ", "−2 log λ → chi-square"]),
     ("False", "bad", ["Denominator: sup over Θ₁ alone", "0 < λ < ∞", "−2 log λ → N(0, 1), which can be negative; it cannot", "Reject for large λ"])],
    at=6, caption="Each false item fails for a reason you can state in one line. Practise saying it.")]

# s7 blocks[2]: -2 log lambda against lambda
lams = [r(0.02 * k, 2) for k in range(1, 51)]
y = [-2 * log(l) for l in lams]
c = chi2.ppf(0.95, 1)
l_c = exp(-c / 2)
assert all(a > b for a, b in zip(y, y[1:])) and y[-1] == 0 and abs(l_c - 0.1465) < 1e-3
VIS["s7"] = [chart("log-transform", "line", "−2 log λ against λ: small λ becomes large",
    "Decreasing curve of minus 2 log lambda against lambda on 0 to 1. It is 0 at lambda 1 and rises steeply towards 0. A horizontal line at 3.841 meets the curve at lambda about 0.147.",
    lams, [series("−2 log λ", y)], at=2, xlab="λ", ylab="−2 log λ", ymin=0, ymax=8,
    hline=[{"y": r(c, 3), "label": "χ²₁ 5% point, 3.841"}], marks=[{"x": r(l_c, 3), "label": "λ ≈ %s" % r(l_c, 3)}],
    caption="The map is monotone decreasing, so 'reject for small λ' and 'reject for large −2 log λ' are the same test. At 1 degree of freedom the cut-off λ is 0.147.")]

# s11 blocks[0]
VIS["s11"] = [compare("np-vs-lr", "Neyman–Pearson and the LR test",
    "Two columns comparing the Neyman Pearson lemma, which gives a most powerful test for simple against simple, with the likelihood ratio test, which handles composite hypotheses without a power guarantee.",
    [("Neyman–Pearson", "ac", ["One simple H₀ against one simple H₁", "Most powerful, guaranteed", "Needs both hypotheses fully specified"]),
     ("Likelihood ratio", "ok", ["Composite hypotheses on either side", "No guarantee of most powerful", "Distribution usually only approximate (Wilks)", "Equals Neyman–Pearson in the simple case"])],
    at=0, caption="The LR test trades the guarantee for reach.")]

# s14 blocks[3]: true size of the 'chi-square 1' cut when the truth is chi-square 2
cs = grid(0, 10, 50)
s1 = [chi2.sf(x, 1) for x in cs]
s2 = [exp(-x / 2) for x in cs]
assert all(abs(chi2.sf(x, 2) - exp(-x / 2)) < 1e-12 for x in cs)
assert abs(exp(-3.841 / 2) - 0.147) < 5e-4 and abs(chi2.sf(3.841, 1) - 0.05) < 1e-4
VIS["s14"] = [chart("true-size", "line", "The cut-off for 1 degree of freedom, used when the truth is 2 degrees",
    "Two upper-tail curves of the statistic against its value. At 3.841 the 1-degree-of-freedom curve gives 0.05 and the 2-degree-of-freedom curve, the true distribution for the uniform, gives 0.147.",
    cs, [series("P(χ²₂ > x): the truth", s2), series("P(χ²₁ > x): the naive claim", s1, "alt")], at=3, xlab="cut-off x", ylab="P(statistic > x)", ymin=0, ymax=1,
    marks=[{"x": 3.841, "label": "x = 3.841"}], hline=[{"y": 0.05, "label": "α = 0.05"}],
    caption="At the naive 5% cut-off the true curve is at 0.147, about three times the size you thought you had.")]

write("seed/lesson_t10.json", VIS, "1.10",
      "visuals added (visuals_t10.py) — the cost of a restriction on a log-likelihood, the λ anatomy, the Q30 true-and-false list, the −2 log λ map, Neyman–Pearson against LR and the true size of a wrong chi-square cut-off. Asserts a gap of 3.645 (−2 log λ = 7.29 > 3.841), λ = 0.1465 at the 5% point, χ²₂ tail e^(−x/2), and sizes 0.05 and 0.147.")
