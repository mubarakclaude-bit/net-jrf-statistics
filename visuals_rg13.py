#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t13 (restricted regression, linear hypotheses), seed/lesson_rg13.json. Method: docs/VISUALS.md."""
import numpy as np
from math import gamma, sqrt
from fractions import Fraction as F
from scipy import stats
from visuals_rg_common import *

V = Vis("seed/lesson_rg13.json")

# s1: cost of a restriction. X'X = I, unrestricted (3, 1), restriction b1 + b2 = 2
bu = np.array([3.0, 1.0]); R = np.array([[1.0, 1.0]]); r = np.array([2.0])
br = bu - (R.T @ np.linalg.inv(R @ R.T) @ (R @ bu - r)).ravel()
assert np.allclose(br, [2, 0])
extra = lambda t: (t - 3)**2 + (2 - t - 1)**2                     # RSS_R - RSS_U along the line (b1, 2 - b1)
assert extra(2) == 2 and abs(extra(2) - ((R @ bu - r)**2 / (R @ R.T)).item()) < 1e-12
assert all(extra(t) >= 2 for t in np.linspace(-1, 5, 61))
ts = grid(0, 4, 40)
V.add("s1", chart("restriction-cost", "line", "The price of a restriction: extra RSS along the constraint line",
    "Parabola of the extra residual sum of squares against b1 when the two coefficients are forced to satisfy b1 + b2 = 2 and the unrestricted fit is (3, 1). The minimum extra cost is 2, at b1 = 2, so the restricted estimate is (2, 0), not (3, 1) with one coefficient nudged.",
    ts, [series("RSS_R − RSS_U at (b₁, 2 − b₁)", [extra(t) for t in ts])], at=1, xlab="b₁, with b₂ = 2 − b₁", ylab="extra RSS", ymin=0, ymax=14,
    marks=[{"x": 2, "label": "best feasible: (2, 0)"}], hline=[{"y": 2, "label": "minimum cost 2"}],
    caption="Every point on the curve satisfies the restriction. The bottom is the restricted least-squares estimate; its height, 2, is the loss of fit the restriction forces. The F test asks whether that loss is large against the noise."))

# s2: redundant restrictions
A1 = np.array([[1, 1], [3, 3]]); A2 = np.array([[1, 1], [1, -1]])
assert np.linalg.matrix_rank(A1) == 1 and np.linalg.matrix_rank(A2) == 2
assert np.allclose(np.linalg.solve(A2, [4, 0]), [2, 2])
V.add("s2", compare("redundant-vs-independent", "Two rows in R, but not always two restrictions",
    "Two columns. The restrictions b1 + b2 = 4 and 3b1 + 3b2 = 12 have a matrix with rank 1: they say the same thing, so q = 1. The restrictions b1 + b2 = 4 and b1 − b2 = 0 have rank 2: they fix b = (2, 2), so q = 2.",
    [("Redundant: rank 1", "och", ["b₁ + b₂ = 4 and 3b₁ + 3b₂ = 12", "Second row is 3 × the first", "q = rank(R) = 1: one numerator degree of freedom"]),
     ("Independent: rank 2", "ok", ["b₁ + b₂ = 4 and b₁ − b₂ = 0", "Neither row is a multiple of the other", "q = rank(R) = 2, and together they fix b = (2, 2)"])],
    at=2, caption="Count rank, not rows: q is the number of independent restrictions."))

# s6: F anatomy and the reference distribution
RSS_R, RSS_U, q, df = 60, 40, 2, 20
Fv = F(RSS_R - RSS_U, q) / F(RSS_U, df)
assert Fv == 5
crit = stats.f.ppf(0.95, q, df); assert 3.4 < crit < 3.5 and 5 > crit
V.add("s6", anatomy("F-restrict-anatomy", "The restriction F in words, with numbers",
    "The statistic F equals the extra residual sum of squares per restriction divided by the unrestricted residual mean square. With RSS_R 60, RSS_U 40, q 2 and 20 residual degrees of freedom, the numerator is 10, the denominator 2 and F is 5.",
    [("F", "= 5", "ac"), ("=", None, None), ("(RSS_R − RSS_U)/q", "cost per restriction: (60 − 40)/2 = 10", "bad"), ("÷", None, None),
     ("RSS_U/(n − k)", "noise level: 40/20 = 2", "ok")], at=1,
    caption="The numerator is what the restrictions cost; the denominator is what an ordinary observation's noise looks like. A ratio of 5 means each restriction cost five times the noise."))
xg = grid(0.02, 8, 80)
def fpdf(t):
    return float(stats.f.pdf(t, q, df))
V.add("s6", chart("F-reference", "area", "Is 5 far enough out? The F(2, 20) reference curve",
    "Area chart of the F density with 2 and 20 degrees of freedom, falling from the left. The 5 percent rejection region starts at %.2f and is shaded; the observed F = 5 lies inside it." % crit,
    xg, [series("F(2, 20) density", [fpdf(t) for t in xg])], at=3, xlab="F", ylab="density", ymin=0, ymax=1.0,
    shade={"from": round(crit, 3), "to": 8, "label": "5% rejection region"}, marks=[{"x": 5, "label": "observed F = 5", "style": "alt"}],
    caption="Under the restrictions, F values of 5 or more happen less than 5%% of the time (the exact tail is %.3f), so the restrictions are rejected." % stats.f.sf(5, q, df)))
assert max(fpdf(t) for t in xg) < 1.0

V.add("s7", compare("exact-vs-stochastic", "An exact restriction against an uncertain one",
    "Two columns. An exact restriction R b = r holds with certainty and is imposed by restricted least squares. A stochastic restriction R b = r + v allows an error with covariance omega and is combined with the sample by mixed estimation.",
    [("Exact restriction", "ac", ["R β = r holds exactly", "Imposed by restricted least squares", "Tested with the RSS-increase F test"]),
     ("Stochastic restriction", "och", ["R β = r + v, with v ~ (0, Ω)", "Weighted against the sample by precision", "Tight Ω → exact; loose Ω → ignored"])],
    at=2, caption="Mixed estimation sits between the sample and the outside information; Ω says how much to trust the outside information."))

# s13 at=2: mixed estimate against the restriction variance
lg = grid(-2, 2, 40)
mix = [(3 * 10**t + 2) / (10**t + 1) for t in lg]
assert abs(mix[20] - 2.5) < 1e-9 and 2 < min(mix) < 2.05 and 2.95 < max(mix) < 3
assert F(3 * 1 + 2, 1 + 1) == F(5, 2)
V.add("s13", chart("mixed-limits", "line", "The mixed estimate slides from the restriction to the sample as Ω grows",
    "Line chart of the mixed estimate, between the external value 2 and the sample estimate 3, against the base-10 logarithm of the restriction variance Omega. It starts near 2 for tiny Omega, is 2.5 at Omega 1, where the two sources are equally precise, and approaches 3 for large Omega.",
    lg, [series("mixed estimate", mix)], at=2, xlab="log10 of Ω, the variance of the outside information (sample variance = 1)", ylab="estimate", ymin=1.8, ymax=3.2,
    hline=[{"y": 2, "label": "exact restriction: 2"}, {"y": 3, "label": "sample alone: 3"}], marks=[{"x": 0, "label": "Ω = 1: 2.5"}],
    caption="A very precise restriction (small Ω) pulls the estimate to 2, the restricted value; a very imprecise one (large Ω) leaves the sample's 3. In between is a precision-weighted average."))

write("seed/lesson_rg13.json", V.out(), "1.1",
      "visuals added (visuals_rg13.py): the extra-RSS cost along a constraint line (exact minimum 2 at (2, 0)), a redundant against independent restrictions card, the F anatomy (F = 5 from 60, 40, q = 2, 20 df) with its F(2, 20) reference curve, an exact against stochastic restriction card and the mixed estimate against Omega. Asserts the restricted estimate, ranks 1 and 2, and mixed = 2.5 at Omega = 1.")
