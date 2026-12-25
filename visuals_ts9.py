#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t9 (ergodicity), seed/lesson_ts9.json. Fixed seeds. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}
g = np.random.default_rng(20261129)

# s0 body[1], body[2]: stationary is not the same as ergodic
VIS["s0"] = [compare("stationary-vs-ergodic", "Stationary and ergodic are different properties",
    "Two columns comparing stationarity and ergodicity for the mean: what each says, how it fails, and the standard example.",
    [("Stationary", "ac", ["Mean, variance and autocovariance do not change with time", "A statement about the process, across realisations", "Fails: random walk, or a trend in the mean"]),
     ("Ergodic for the mean", "ok", ["The sample mean of ONE realisation converges to μ", "Equivalent to Var(ȳₙ) → 0", "Fails: yₜ = Z + εₜ with Z drawn once. Stationary, not ergodic"])],
    at=2, caption="Ergodicity is the extra step that lets one long series stand in for many. Stationarity alone does not give it.")]

# s1 body[2]: running means of Z + eps_t, three realisations, against an ergodic AR(1)
N = 500
ns = list(range(1, N + 1))
def runmean(y):
    return np.cumsum(y) / np.arange(1, len(y) + 1)
Zs = [float(z) for z in np.random.default_rng(9).standard_normal(3)]   # three draws of Z, chosen seed so they are visibly different
nonerg = [runmean(Z + g.standard_normal(N)) for Z in Zs]
def ar1(phi, nn):
    e = g.standard_normal(nn + 200)
    y = np.zeros(nn + 200)
    for i in range(1, nn + 200):
        y[i] = phi * y[i - 1] + e[i]
    return y[200:]
erg = [runmean(ar1(0.5, N)) for _ in range(3)]
assert all(abs(nonerg[i][-1] - Zs[i]) < 0.2 for i in range(3))             # converges to its own Z
assert min(abs(Zs[i] - Zs[j]) for i in range(3) for j in range(i)) > 0.3     # and the Zs differ
assert max(abs(x[-1]) for x in erg) < 0.2                                       # ergodic: all go to the process mean 0
labs = ["realisation %d" % (i + 1) for i in range(3)]
frames = [frame("yₜ = Z + εₜ (not ergodic)", [x for x in nonerg], "Each run settles on its own Z (%s), not on the process mean 0." % ", ".join("%.2f" % z for z in Zs)),
          frame("AR(1), φ = 0.5 (ergodic)", [x for x in erg], "Every run settles on the process mean 0, whatever its starting luck.")]
VIS["s1"] = [chart("running-means", "line", "Running sample means of three realisations",
    "Line chart of the running mean over 500 observations for three realisations. In the first frame, for the process Z plus noise, each of the three settles on a different value, its own Z. In the second frame, for an ergodic AR(1), all three settle on zero.",
    ns, [series(labs[i], nonerg[i], ["main", "alt", "aux"][i]) for i in range(3)], at=2, xlab="n, the number of observations used", ylab="running mean", ymin=-2, ymax=2,
    hline=[{"y": 0, "label": "process mean 0"}], frames=frames, ms=2800,
    caption="Press play to switch frames. In the first, more data does not bring the three runs together: each has locked onto its own Z. In the second, they converge to the same value.")]

# s1 body[4]: ACF of the counterexample against an ergodic AR(1)
lags = list(range(0, 31))
VIS["s1"].append(chart("acf-flat", "line", "The ACF of Z + εₜ never decays",
    "Line chart of the autocorrelation at lags 0 to 30. The process Z plus noise has autocorrelation one half at every lag after zero. An AR(1) with phi 0.9 decays from 0.9 towards 0.04.",
    lags, [series("yₜ = Z + εₜ", [F(1)] + [F(1, 2)] * 30), series("AR(1), φ = 0.9", [F(9, 10) ** k for k in lags], "alt")], at=4, xlab="lag", ylab="ρₖ", ymin=0, ymax=1,
    caption="The dashed curve forgets. The solid one stays at 1/2 forever: the realisation never forgets Z, so it holds one piece of information about the level however long it runs."))
assert round(0.9 ** 30, 2) == 0.04

# s3 blocks[3]: long-run variance inflation 1/(1 - phi)^2
phis = [F(k, 100) for k in range(0, 96)]
infl = lambda p: 1 / (1 - p) ** 2
assert [infl(F(1, 2)), infl(F(4, 5)), infl(F(9, 10))] == [4, 25, 100]
VIS["s3"] = [chart("long-run-factor", "line", "Variance of the mean, relative to σ²/n: 1/(1 − φ)²",
    "Line chart of the long run variance factor one over one minus phi squared for phi from 0 to 0.95. It is 4 at phi 0.5, 25 at 0.8 and 100 at 0.9, rising steeply.",
    phis, [series("Var(ȳₙ) ÷ (σ²/n) → 1/(1 − φ)²", [infl(p) for p in phis])], at=3, xlab="φ", ylab="inflation factor", ymin=0, ymax=400,
    marks=[{"x": 0.5, "label": "4"}, {"x": 0.8, "label": "25"}, {"x": 0.9, "label": "100"}],
    caption="At φ = 0.9 the sample mean is a hundred times as variable as independent data would give, with the same σ².")]

# s3 blocks[4] and s14 blocks[4]: exact variance of the mean of an AR(1), against the asymptotic formula
def neff(phi, n):
    rho = [phi ** k for k in range(1, n)]
    br = 1 + 2 * sum((1 - F(k, n)) * rho[k - 1] for k in range(1, n))
    return n / br
def varmean(phi, n):                     # sigma^2 = 1
    g0 = 1 / (1 - phi * phi)
    return g0 / n * (1 + 2 * sum((1 - F(k, n)) * phi ** k for k in range(1, n)))
n = 200
phs = [F(1, 2), F(4, 5), F(9, 10), F(19, 20)]
asy = [n * (1 - p) / (1 + p) for p in phs]
ex = [neff(p, n) for p in phs]
assert [r(a, 1) for a in asy] == [66.7, 22.2, 10.5, 5.1]
assert r(ex[2], 1) == 11.0 and r(ex[3], 1) == 5.7
VIS["s3"].append(chart("effective-n", "bar", "What 200 observations are worth: the effective sample size",
    "Bar chart of the effective sample size for n equal 200 at phi 0.5, 0.8, 0.9 and 0.95. The asymptotic formula gives 66.7, 22.2, 10.5 and 5.1. The exact values are 11.0 at 0.9 and 5.7 at 0.95.",
    [1, 2, 3, 4], [series("formula n(1 − φ)/(1 + φ)", [F(x).limit_denominator(10000) for x in asy]), series("exact", [float(x) for x in ex], "alt")], at=4,
    xlabels=["φ = 0.5", "φ = 0.8", "φ = 0.9", "φ = 0.95"], xlab="persistence", ylab="effective n", ymin=0, ymax=80,
    caption="Two hundred observations at φ = 0.9 are worth about eleven independent ones. The formula is a guide, a little low at high persistence."))

v50, v200 = varmean(F(9, 10), 50), varmean(F(9, 10), 200)
a50, a200 = F(100, 50), F(100, 200)
assert (r(v50, 3), r(v200, 4)) == (1.623, 0.4763) and (round(float(1 - v50 / a50), 2), round(float(1 - v200 / a200), 2)) == (0.19, 0.05)
VIS["s14"] = [chart("exact-vs-asymptotic", "bar", "Variance of the sample mean at φ = 0.9: exact and asymptotic",
    "Bar chart for n equal 50 and n equal 200 of the exact variance of the sample mean of an AR(1) with phi 0.9, 1.623 and 0.4763, against the asymptotic values 2.000 and 0.5000. The exact value is 19 percent below at n equal 50 and 5 percent below at n equal 200.",
    [1, 2], [series("exact", [v50, v200]), series("asymptotic σ²/(n(1 − φ)²)", [a50, a200], "alt")], at=4, xlabels=["n = 50", "n = 200"], xlab="sample size", ylab="Var(ȳₙ), σ² = 1", ymin=0, ymax=2.4,
    caption="The weights (1 − k/n) shave 19% off the asymptotic variance at n = 50 and 5% at n = 200. The asymptotic formula needs a long series when memory is long.")]

write("seed/lesson_ts9.json", VIS, "1.11",
      "visuals added (visuals_ts9.py) — a stationary-against-ergodic comparison, seeded running means of three realisations (not ergodic, then ergodic), "
      "the flat ACF of Z + eps against an AR(1), the long-run variance factor, the effective sample size and the exact against asymptotic variance of the mean. "
      "Asserts each non-ergodic run ends within 0.2 of its own Z and the Zs differ, the ergodic runs end near 0, factors 4, 25, 100, effective n 66.7, 22.2, 10.5, 5.1 "
      "(formula) and 11.0, 5.7 (exact), and the variances 1.623, 0.4763 against 2.0 and 0.5.")
