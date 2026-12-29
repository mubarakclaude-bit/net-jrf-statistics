#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t6 (standard continuous distributions), seed/lesson_pr6.json. Method: docs/VISUALS.md."""
import sys
from math import sqrt
from fractions import Fraction as F
from scipy import stats, integrate
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[1]: rate versus scale
VIS["s1"] = [compare("rate-scale", "Rate and scale describe the same exponential",
    "Two columns comparing the rate form and the scale form of the exponential density: the density, the mean, and what the parameter 0.5 means in each.",
    [("Rate λ", "ac", ["f(x) = λ e^(−λx)", "mean = 1/λ", "λ = 0.5: mean 2, so one event every 2 time units"]),
     ("Scale θ", "och", ["f(x) = (1/θ) e^(−x/θ)", "mean = θ", "θ = 2 is the same law as λ = 0.5"])],
    at=1, caption="Write the density first. Then λ is the multiplier in the exponent and θ is the divisor, and they cannot be swapped by accident.")]
assert abs(integrate.quad(lambda x: 0.5 * __import__("math").exp(-0.5 * x), 0, 200)[0] - 1) < 1e-9
assert stats.expon(scale=2).mean() == 2 and stats.expon(scale=2).pdf(1) == stats.expon(scale=1 / 0.5).pdf(1)

# s2 blocks[2]: Gamma(alpha, rate 1) over alpha
xg = grid(0, 12, 120)
fr = []
for a in (1, 2, 3, 5, 8):
    g = stats.gamma(a=a)
    assert g.mean() == a and g.var() == a
    fr.append(frame("α = %d" % a, [g.pdf(xg)], "α = %d: mean α/λ = %d, variance α/λ² = %d; %s" % (a, a, a, "the density is highest at 0." if a == 1 else "a peak at α − 1 = %d, with a long right tail." % (a - 1)),
                    marks=[{"x": a, "label": "mean %d" % a}]))
VIS["s2"] = [chart("gamma-shapes", "line", "The Gamma shape α: from an exponential decay to a rounder hump",
    "Line chart of the Gamma density with rate 1 for x from 0 to 12, animated over shape 1, 2, 3, 5 and 8. Shape 1 is the exponential, highest at 0. As the shape grows the peak moves right and flattens, with mean α and variance α.",
    xg, [series("Gamma(α, rate 1)", fr[0]["series"][0]["y"])], at=2, xlab="x", ylab="density", ymin=0, ymax=1.05, frames=fr, ms=1400,
    caption="Press play. α = 1 is the exponential. A larger α pushes the peak to α − 1 and the mean to α, and the right tail stays longer than the left.")]
xb = grid(0.005, 0.995, 99)
fb = []
for a, b in ((1, 1), (2, 2), (5, 2), (2, 5), (10, 10)):
    d = stats.beta(a, b)
    assert abs(d.mean() - a / (a + b)) < 1e-12 and abs(d.var() - a * b / ((a + b)**2 * (a + b + 1))) < 1e-12
    fb.append(frame("Beta(%d, %d)" % (a, b), [d.pdf(xb)], "Beta(%d, %d): mean %s, variance %s." % (a, b, r(a / (a + b), 3), r(a * b / ((a + b)**2 * (a + b + 1)), 4)),
                    marks=[{"x": r(a / (a + b), 3), "label": "mean %s" % r(a / (a + b), 3)}]))
assert max(stats.beta(10, 10).pdf(xb)) < 3.6
VIS["s2"].append(chart("beta-shapes", "line", "Beta shapes: a, b move the mean and the spread",
    "Line chart of Beta density on 0 to 1 animated over Beta(1,1), (2,2), (5,2), (2,5) and (10,10). The first is flat, the second is a symmetric hump, the next two lean right and left, and the last is a narrow hump at 0.5.",
    xb, [series("Beta density", fb[0]["series"][0]["y"])], at=3, xlab="x", ylab="density", ymin=0, ymax=3.8, frames=fb, ms=1400,
    caption="Press play. The mean is α/(α + β), so the mass leans toward the larger parameter. The sum α + β controls how tight the hump is."))

# s6: chi-square as Gamma, and t against the normal
xc = grid(0, 30, 120)
fc = []
for nu in (2, 4, 8, 16):
    c = stats.chi2(nu)
    assert abs(c.mean() - nu) < 1e-12 and abs(c.var() - 2 * nu) < 1e-12
    assert abs(c.pdf(5) - stats.gamma(a=nu / 2, scale=2).pdf(5)) < 1e-12          # Gamma(nu/2, rate 1/2)
    fc.append(frame("ν = %d" % nu, [c.pdf(xc)], "ν = %d: mean %d and variance %d, as Gamma(%s, rate 1/2)." % (nu, nu, 2 * nu, r(nu / 2, 1)), marks=[{"x": nu, "label": "mean %d" % nu}]))
assert max(stats.chi2(2).pdf(xc)) <= 0.5 + 1e-12
xt = grid(-5, 5, 100)
ftt = []
for nu in (1, 3, 10, 30):
    ftt.append(frame("ν = %d" % nu, [stats.t(nu).pdf(xt), stats.norm.pdf(xt)],
        "ν = %d: P(|t| > 3) is %s against %s for the normal." % (nu, r(2 * stats.t(nu).sf(3), 4), r(2 * stats.norm.sf(3), 4))))
assert 2 * stats.t(1).sf(3) > 2 * stats.t(30).sf(3) > 2 * stats.norm.sf(3)
VIS["s6"] = [
  chart("chisq-gamma", "line", "The chi-square is a Gamma with rate 1/2",
    "Line chart of the chi-square density from 0 to 30, animated over 2, 4, 8 and 16 degrees of freedom. The peak moves right and the mean equals the degrees of freedom, variance twice that.",
    xc, [series("χ² density", fc[0]["series"][0]["y"])], at=0, xlab="x", ylab="density", ymin=0, ymax=0.55, frames=fc, ms=1400,
    caption="Press play. With 2 degrees of freedom it is the exponential with mean 2. Each added pair of degrees of freedom adds 1 to the Gamma shape."),
  chart("t-vs-normal", "line", "Student t against the normal: heavy tails when the degrees of freedom are few",
    "Line chart of the density of t and of the standard normal on −5 to 5, animated over 1, 3, 10 and 30 degrees of freedom. The t curve has lower peak and heavier tails for few degrees of freedom, and approaches the normal by 30.",
    xt, [series("t density", ftt[0]["series"][0]["y"]), series("standard normal", ftt[0]["series"][1]["y"], "alt")], at=1, xlab="x", ylab="density", ymin=0, ymax=0.42,
    frames=ftt, ms=1400, caption="Press play. Each frame's note gives the chance of beyond ±3. With 1 degree of freedom it is about 0.2; the normal's is 0.0027.")]

write("seed/lesson_pr6.json", VIS, "1.10",
      "visuals added (visuals_pr6.py): rate against scale, Gamma and Beta shapes played over their parameters, the chi-square as a Gamma and the t against the normal. Asserts the Gamma mean and variance, the Beta moments, the chi-square equal to Gamma(nu/2, scale 2) pdf, and the t tail above the normal's.")
