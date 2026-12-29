#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t2 (Gauss-Markov, BLUE, estimability), seed/lesson_rg2.json. Method: docs/VISUALS.md."""
import numpy as np
from math import sqrt, pi, exp
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg2.json")

# ---- Q11 numbers: X = [[1,1],[2,0],[1,-1]], weights for beta1
X = np.array([[1, 1], [2, 0], [1, -1]], float)
w = np.array([1, 2, 1]) / 6
z = np.array([1, -1, 1]) / sqrt(3)
assert np.allclose(X.T @ z, 0)
assert np.allclose(np.linalg.inv(X.T @ X) @ X.T @ np.eye(3)[:, :], np.linalg.inv(X.T @ X) @ X.T)
assert np.allclose((np.linalg.inv(X.T @ X) @ X.T)[0], w)                 # OLS weights for beta1
for t in (0, 0.5, 1, 2, -1.3):
    c = w + t * z
    assert np.allclose(c @ X, [1, 0])                                     # unbiased for beta1
    assert abs(c @ c - (1 / 6 + t * t)) < 1e-12                           # variance / sigma^2
assert F(1, 6) + 1 == F(7, 6) and F(1, 6) + 4 == F(25, 6)

ts = grid(-2, 2, 40)
V.add("s14", chart("variance-parabola", "line", "Every competitor for β₁ pays t² on top of OLS",
    "Parabola of the variance, in units of sigma squared, of the linear unbiased estimator with weights c = (1,2,1)/6 + t z. It has its minimum 1/6 at t = 0, which is OLS, and rises to 7/6 at t = 1 and 25/6 at t = 2.",
    ts, [series("variance / σ² = 1/6 + t²", [F(1, 6) + F(t)**2 for t in ts])], at=1,
    xlab="t, the distance of the weights from OLS", ylab="variance / σ²", ymin=0, ymax=4.5,
    marks=[{"x": 0, "label": "OLS: 1/6"}, {"x": 1, "label": "7/6", "style": "alt"}, {"x": 2, "label": "25/6", "style": "alt"}],
    caption="Every point on the curve is an unbiased linear estimator of β₁. The bottom of the bowl is OLS; moving along z in either direction adds t² and nothing else."))

# ---- s7: sampling densities, OLS vs competitor, sigma = 1
xg = grid(-4, 4, 160)
def dens(v):
    return [exp(-x * x / (2 * v)) / sqrt(2 * pi * v) for x in xg]
base = dens(1 / 6)
peak = max(base)
frames = []
for t in (0, 0.5, 1, 2):
    v = 1 / 6 + t * t
    d = dens(v)
    assert max(d) <= peak + 1e-12
    frames.append(frame("t = %g" % t, [base, d],
        "t = %g: the competitor is also centred on β₁ (unbiased) but its variance is %s·σ² against 1/6·σ² for OLS, so its density is %s as tall."
        % (t, fs(F(1, 6) + F(t).limit_denominator(10)**2), "the same height" if t == 0 else "%.2f times" % (sqrt((1 / 6) / v)))))
V.add("s7", chart("ols-vs-competitor", "line", "Same centre, different spread: OLS against a competitor",
    "Two normal densities centred at zero. The OLS density is tall and narrow with variance 1/6. The competitor's density starts identical at t = 0 and flattens as t grows to 0.5, 1 and 2, with variance 1/6 + t squared.",
    xg, [series("OLS (variance 1/6)", base), series("competitor (variance 1/6 + t²)", frames[0]["series"][1]["y"], "alt")], at=3,
    xlab="estimate minus β₁, with σ = 1", ylab="density", ymin=0, ymax=1.05, frames=frames, ms=1400,
    caption="Press play. Both estimators are unbiased, so both curves are centred on the truth. Only the width differs, and OLS is never the wider one."))

V.add("s1", compare("what-BLUE-claims", "What Gauss–Markov promises, and what it does not",
    "Two columns. What the theorem promises: smallest variance among linear unbiased estimators, with no normality needed. What it does not promise: best among all estimators, among biased ones, or when errors are correlated.",
    [("The theorem says", "ok", ["Among estimators that are linear in y and unbiased, OLS has the smallest variance", "True for every linear combination c′β at once", "Needs E(u|X) = 0, V(u|X) = σ²I and rank(X) = k", "No normality of u is needed"]),
     ("It does not say", "bad", ["OLS is best among all estimators: a biased or nonlinear one can have a smaller variance", "OLS is best when errors are correlated or have unequal variances", "OLS is the maximum-likelihood estimator unless u is normal", "The estimate is close to β in any one sample"])],
    at=2, caption="The word best is a statement about a class. Each item in the right column steps outside the class or the assumptions."))

# ---- s8: estimability as row-space membership (X rows (1,2) and (2,4))
Xd = np.array([[1, 2], [2, 4]], float)
rk = np.linalg.matrix_rank
assert rk(Xd) == 1
def est(a):
    return rk(np.vstack([Xd, a])) == rk(Xd)
assert est([1, 2]) and est([3, 6]) and not est([1, 0]) and not est([0, 1]) and not est([1, -1])
V.add("s8", compare("estimable-or-not", "Same design, two kinds of linear function",
    "Two columns for a design whose rows are (1, 2) and (2, 4): a combination is estimable when its coefficient vector is a multiple of (1, 2), and not otherwise. Examples: β₁ + 2β₂ is estimable; β₁ and β₂ separately are not.",
    [("In the row space: estimable", "ok", ["X has rows (1, 2) and (2, 4), so rank 1 and row space = multiples of (1, 2)", "β₁ + 2β₂ = a′β with a = (1, 2): estimable", "3β₁ + 6β₂ with a = (3, 6): estimable", "Adding a to the rows of X leaves the rank at 1"]),
     ("Outside it: not estimable", "bad", ["β₁ alone, a = (1, 0): adding it raises the rank to 2", "β₂ alone, a = (0, 1): same", "β₁ − β₂, a = (1, −1): same", "The data fix only β₁ + 2β₂, so many (β₁, β₂) fit equally well"])],
    at=1, caption="Test any a′β the same way: stack a under the rows of X and see whether the rank rises. If it does, a is outside the row space."))

# ---- s16: the two regression lines close up as r grows
xs = grid(-1.5, 1.5, 30)
frames = []
for rr in (0.5, 0.7, 0.9, 0.99):
    yon = [rr * x for x in xs]          # Y on X, standardised: slope r
    xon = [x / rr for x in xs]          # X on Y, drawn in the same axes: slope 1/r
    assert abs(rr * (1 / rr) - 1) < 1e-12 and abs(rr * rr - rr**2) < 1e-12
    assert max(abs(v) for v in xon) <= 3.0 + 1e-9
    frames.append(frame("r = %g" % rr, [yon, xon],
        "r = %g: the slope of Y on X is %g; the slope of X on Y is also %g in its own units, which is 1/%g = %.2f when drawn with Y up. Their product is r² = %.4f."
        % (rr, rr, rr, rr, 1 / rr, rr * rr)))
V.add("s16", chart("two-regressions", "line", "The two simple regressions are two different lines",
    "Two straight lines through the origin for standardised data. The line for Y on X has slope r and the line for X on Y, drawn on the same axes, has slope 1 over r. They coincide only when r is 1; the gap closes as r goes from 0.5 to 0.99.",
    xs, [series("Y on X (slope r)", frames[0]["series"][0]["y"]), series("X on Y (slope 1/r)", frames[0]["series"][1]["y"], "alt")], at=0,
    xlab="X, standardised", ylab="Y, standardised", ymin=-3, ymax=3, frames=frames, ms=1300,
    caption="Press play. The solid line is the regression of Y on X; the dashed line is the regression of X on Y drawn on the same axes. In its own units the X on Y slope is r, so the two slopes multiply to r² ≤ 1; drawn together the second line is steeper, with slope 1/r, and the gap vanishes only at r = 1."))

write("seed/lesson_rg2.json", V.out(), "4.11",
      "visuals added (visuals_rg2.py): the variance parabola 1/6 + t² of every competitor for β₁, an animated density of OLS against a competitor, two comparison cards, and the two simple-regression lines closing up as r grows. Asserts X′z = 0, c·X = (1, 0), variance 1/6 + t² at six values of t, and the rank test for estimability.")
