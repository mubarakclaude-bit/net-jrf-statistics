#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t9 (convergence, WLLN, SLLN, CLT), seed/lesson_pr9.json. Method: docs/VISUALS.md."""
import sys
from math import sqrt, comb, floor
from fractions import Fraction as F
import numpy as np
from scipy import stats
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[1], body[2]: mean of n Exponential(1) variables is Gamma(n, rate n); the scaled error settles
ns = (1, 4, 16, 64)
x = grid(0, 3, 60)
fr1 = []
for n in ns:
    ys = stats.gamma.pdf(x, a=n, scale=1 / n)
    assert abs(stats.gamma.mean(a=n, scale=1 / n) - 1) < 1e-12 and abs(stats.gamma.std(a=n, scale=1 / n) - 1 / sqrt(n)) < 1e-12
    fr1.append(frame("n = %d" % n, [ys], "n = %d: the sample mean has standard deviation 1/√%d = %s, centred on 1." % (n, n, r(1 / sqrt(n), 3))))
assert max(stats.gamma.pdf(x, a=64, scale=1 / 64)) < 4.5
z = grid(-3, 3, 60)
fr2 = []
for n in ns:
    # density of sqrt(n)(Xbar - 1) for Exp(1): Xbar = 1 + z/sqrt(n)
    ys = [stats.gamma.pdf(1 + zz / sqrt(n), a=n, scale=1 / n) / sqrt(n) for zz in z]
    fr2.append(frame("n = %d" % n, [ys, stats.norm.pdf(z)], "n = %d: the scaled error √n(X̄ − 1) has mean 0 and standard deviation 1, and the density is closer to the normal curve." % n))
assert max(abs(a - b) for a, b in zip(fr2[-1]["series"][0]["y"], stats.norm.pdf(z))) < 0.05
VIS["s1"] = [
  chart("mean-shrinks", "line", "The sample mean piles up on μ as n grows",
    "Line chart over 0 to 3 of the density of the mean of n exponential variables with mean 1, animated over n = 1, 4, 16 and 64. The curve narrows around 1, with standard deviation 1 over the square root of n.",
    x, [series("density of X̄ (exponential parent)", fr1[0]["series"][0]["y"])], at=0, xlab="value of the sample mean", ylab="density", ymin=0, ymax=4.5,
    frames=fr1, ms=1400, marks=[{"x": 1, "label": "μ = 1"}],
    caption="Press play. This is the law of large numbers: the spread shrinks like 1/√n and the mean settles on μ."),
  chart("scaled-error", "line", "Scaled by √n, the error stops shrinking and becomes the normal curve",
    "Line chart over −3 to 3 of the density of the scaled error square root of n times the sample mean minus 1, for exponential data, animated over n = 1, 4, 16 and 64, against the standard normal density. The scaled curve moves onto the normal.",
    z, [series("√n(X̄ − μ)/σ, exponential parent", fr2[0]["series"][0]["y"]), series("standard normal", stats.norm.pdf(z), "alt")], at=1,
    xlab="scaled error", ylab="density", ymin=0, ymax=1.05, frames=fr2, ms=1400,
    caption="Press play. The same distribution as before, but multiplied by √n so that its width stays 1. What was a spike is a bell, and that bell is the CLT.")]

# s2 blocks[2]: WLLN with Chebyshev, exact and CLT for Exp(1), eps = 0.1
eps = 0.1
nn = list(range(5, 401, 5))
exact = lambda n: stats.gamma.cdf(1 - eps, a=n, scale=1 / n) + stats.gamma.sf(1 + eps, a=n, scale=1 / n)
clt = lambda n: 2 * stats.norm.sf(eps * sqrt(n))
cheb = lambda n: min(1.0, 1 / (n * eps**2))
assert all(exact(n) <= cheb(n) + 1e-12 for n in nn) and exact(400) < 0.06 and abs(cheb(400) - 0.25) < 1e-9
VIS["s2"] = [chart("wlln-bound", "line", "The weak law, with Chebyshev's bound and the truth, for Exponential(1)",
    "Line chart over n from 5 to 400 of P(|X̄ − 1| ≥ 0.1) for exponential data with mean 1. Chebyshev's bound 1/(0.01 n) is capped at 1 and falls slowly, reaching 0.25 at n = 400. The exact probability and the normal approximation fall much faster, to about 0.05 at n = 400.",
    nn, [series("Chebyshev bound σ²/(nε²), capped at 1", [cheb(n) for n in nn], "aux"), series("exact probability", [exact(n) for n in nn]),
         series("CLT approximation", [clt(n) for n in nn], "alt")],
    at=2, xlab="n", ylab="P(|X̄ − μ| ≥ 0.1)", ymin=0, ymax=1.05,
    caption="All three go to zero, which is the WLLN. Chebyshev proves it but is loose by a factor of five at n = 400; the CLT approximation tracks the truth closely.")]

# s2 blocks[3] (SLLN): running means of fair-coin tosses, fixed seed
rng = np.random.default_rng(7)
T = 300
tosses = rng.integers(0, 2, size=(3, T))
run = np.cumsum(tosses, axis=1) / np.arange(1, T + 1)
assert all(abs(run[i, -1] - 0.5) < 0.1 for i in range(3))
idx = list(range(0, T, 3))
VIS["s2"].append(chart("running-means", "line", "Three runs of coin tosses: each running mean settles on 1/2",
    "Line chart of the running proportion of heads in three separate runs of 300 fair-coin tosses. Each starts far from 0.5 and swings widely at first, then every one settles close to 0.5: %s, %s and %s after 300 tosses." % tuple(r(run[i, -1], 3) for i in range(3)),
    [i + 1 for i in idx], [series("run %d" % (k + 1), run[k, idx], ["main", "alt", "aux"][k]) for k in range(3)], at=3, xlab="n, the number of tosses", ylab="proportion of heads",
    ymin=0, ymax=1, hline=[{"y": 0.5, "label": "μ = 0.5"}],
    caption="The strong law says each single run, followed forever, converges to 0.5 with probability 1. Here are three runs, fixed by a seed."))

# s6 blocks[2]: how far the normal is off, skewed against symmetric parent
def irwin_cdf(n, s):                     # P(sum of n U(0,1) <= s), exact
    if s <= 0: return F(0)
    if s >= n: return F(1)
    return sum((-1)**k * comb(n, k) * (s - k)**n for k in range(0, floor(s) + 1)) / F(factorial_(n))
def factorial_(n):
    out = 1
    for i in range(2, n + 1): out *= i
    return out
grid_z = [-4 + 8 * i / 160 for i in range(161)]
def dist_exp(n):
    return max(abs(stats.gamma.cdf(n + zz * sqrt(n), a=n) - stats.norm.cdf(zz)) for zz in grid_z)
def dist_uni(n):
    mu, sd = n / 2, sqrt(n / 12)
    return max(abs(float(irwin_cdf(n, F(mu + zz * sd).limit_denominator(10**6))) - stats.norm.cdf(zz)) for zz in grid_z)
nk = [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30]
de = [dist_exp(n) for n in nk]; du = [dist_uni(n) for n in nk]
assert all(a > b for a, b in zip(de[1:], du[1:])) and de[-1] < de[0] and du[-1] < du[0]
VIS["s6"] = [chart("clt-error", "line", "How far the normal is off: a skewed parent against a symmetric one",
    "Line chart of the largest gap between the cdf of the standardised sum and the standard normal cdf, for sums of n variables, n from 1 to 30. The exponential parent, which is skewed, stays above the uniform parent at every n from 2. At n = 30 the gaps are %s and %s." % (r(de[-1], 3), r(du[-1], 3)),
    nk, [series("exponential parent (skewed)", de), series("uniform parent (symmetric)", du, "alt")], at=2, xlab="n, the number summed", ylab="largest gap in cdf",
    ymin=0, ymax=0.25,
    caption="Both go to zero, but the skewed parent needs far more terms for the same accuracy. This is the statement that the approximation depends on the parent.")]

write("seed/lesson_pr9.json", VIS, "1.11",
      "visuals added (visuals_pr9.py): the mean of n exponentials narrowing and its scaled form settling onto the normal curve, Chebyshev against the exact and CLT values for P(|X-bar - 1| >= 0.1), seeded coin-toss running means, and the largest cdf gap to the normal for exponential and uniform parents. Asserts the Gamma mean and sd, Chebyshev's bound above the truth at every n, and the skewed parent's gap above the symmetric one from n = 2.")
