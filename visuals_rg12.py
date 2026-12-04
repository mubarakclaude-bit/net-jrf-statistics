#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t12 (logistic regression), seed/lesson_rg12.json. Method: docs/VISUALS.md."""
import numpy as np
from math import exp, log, sqrt
from fractions import Fraction as F
from scipy import stats
from visuals_rg_common import *

V = Vis("seed/lesson_rg12.json")
sig = lambda t: 1 / (1 + exp(-t))

# data: n = 80, x uniform on (0, 10), P(y = 1) = sigma(-4 + 0.8 x)
rng = np.random.default_rng(12); n = 80
x = rng.uniform(0, 10, n); yb = (rng.uniform(size=n) < 1 / (1 + np.exp(-(-4 + 0.8 * x)))).astype(float)
def newton(X, y, it=50):
    b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p)
        step = np.linalg.solve(X.T @ (X * W[:, None]), X.T @ (y - p)); b = b + step
        if abs(step).max() < 1e-12: break
    return b
Xd = np.column_stack([np.ones(n), x]); bl = newton(Xd, yb); bo = np.linalg.lstsq(Xd, yb, rcond=None)[0]
xg = grid(-1, 11, 48)
lpm = [bo[0] + bo[1] * t for t in xg]; lgt = [sig(bl[0] + bl[1] * t) for t in xg]
assert min(lpm) < 0 and max(lpm) > 1 and 0 < min(lgt) and max(lgt) < 1
assert -0.4 < min(lpm) and max(lpm) < 1.4
V.add("s1", chart("lpm-vs-logit", "line", "A straight line for a probability leaves [0, 1]; the logistic curve cannot",
    "Line chart of fitted probability against x for 80 binary observations. The straight-line fit goes below 0 (to %.2f) at the left end and above 1 (to %.2f) at the right end of the axis. The S-shaped logistic fit stays between 0 and 1." % (min(lpm), max(lpm)),
    xg, [series("linear probability fit", lpm), series("logistic fit", lgt, "alt")], at=1, xlab="x", ylab="fitted P(y = 1)", ymin=-0.4, ymax=1.4,
    hline=[{"y": 0, "label": "0"}, {"y": 1, "label": "1"}],
    caption="Same data, two fits. The straight line is a fair summary in the middle, but at the ends it promises probabilities below 0 or above 1. The logistic curve flattens before it gets there."))

V.add("s2", compare("lpm-vs-logit-card", "Linear probability model and logit, side by side",
    "Two columns comparing the linear probability model and logistic regression on what is modelled, the shape of the curve, the range of fitted values and the error variance.",
    [("Linear probability", "och", ["Models P(y = 1) as X′β", "Straight line: constant probability slope", "Fitted values can leave [0, 1]", "Error variance p(1 − p) changes with x"]),
     ("Logit", "ac", ["Models log-odds as X′β", "S-shaped curve: slope largest near p = 0.5", "Fitted values always inside (0, 1)", "Fitted by maximum likelihood"])],
    at=3, caption="The logit trades a simple slope for a model that respects what a probability is."))

# s6 at=0: odds ratio anatomy, beta = ln 2, p = 0.5 -> 2/3
assert F(1, 2) / (1 - F(1, 2)) == 1 and F(2, 3) / (1 - F(2, 3)) == 2
V.add("s6", anatomy("odds-ratio-anatomy", "An odds ratio is the exponential of a coefficient",
    "The ratio of the odds at x plus 1 to the odds at x equals the exponential of beta. For beta equal to the natural log of 2, odds double: a probability of one half becomes two thirds.",
    [("odds at x + 1", "p/(1 − p) one unit higher", "ac"), ("÷", None, None), ("odds at x", "p/(1 − p) now", "dim"), ("=", None, None),
     ("exp(βⱼ)", "the same at every x: 2 when β = ln 2", "ok")], at=0,
    caption="The odds ratio is the same everywhere, but the probability change is not: p = 0.5 becomes 2/3 (up 0.167), while p = 0.9 becomes 18/19 (up only 0.047)."))
assert F(9, 10) / F(1, 10) * 2 == 18 and F(18, 19) - F(9, 10) < F(5, 100) and F(2, 3) - F(1, 2) == F(1, 6)

# s6 at=1: marginal effect curve beta p (1-p), beta = ln 2
ps = grid(0.01, 0.99, 98)
me = [log(2) * p * (1 - p) for p in ps]
assert abs(max(me) - log(2) / 4) < 1e-6 and abs(log(2) / 4 - 0.1733) < 1e-4
V.add("s6", chart("marginal-effect", "line", "The marginal effect β·p(1 − p) is largest at p = 0.5",
    "Line chart of the marginal effect of x on the probability against the fitted probability p, for a coefficient of ln 2. It is an upside-down bowl that peaks at 0.173 when p is 0.5 and falls toward zero as p approaches 0 or 1.",
    ps, [series("marginal effect", me)], at=1, xlab="fitted probability p", ylab="∂p/∂x", ymin=0, ymax=0.2,
    marks=[{"x": 0.5, "label": "peak: β/4 = 0.173"}],
    caption="One coefficient, many marginal effects. Someone at p = 0.5 moves by up to β/4 per unit of x; someone at p = 0.05 moves by about 1/5 of that."))
assert abs(0.05 * 0.95 / 0.25 - 0.19) < 1e-9

# s7 at=1: same shift of the log-odds, different change in probability
eg = grid(-7, 7, 70); curve = [sig(t) for t in eg]
frames = []; deltas = []
for e0 in (-5, -3, -0.5, 1.5, 3.5):
    d = sig(e0 + 1) - sig(e0); deltas.append(d)
    frames.append(frame("start at η = %g" % e0, [curve], "Start at η = %g (p = %.3f). Adding 1 to the log-odds moves p to %.3f: a change of %.3f." % (e0, sig(e0), sig(e0 + 1), d),
                        marks=[{"x": e0, "label": "η = %g" % e0}, {"x": e0 + 1, "label": "η + 1", "style": "alt"}]))
assert max(deltas) == deltas[2] and deltas[0] < 0.012 and deltas[4] < 0.02 and abs(deltas[2] - 0.245) < 0.001
V.add("s7", chart("same-shift", "line", "One unit on the log-odds scale, different distances on the probability scale",
    "Line chart of the logistic curve p = 1 over 1 + exp(minus eta). Two vertical markers one unit apart slide along the curve. Near the middle they sit on the steep part and the probability changes by about 0.24; at the two far ends the same shift changes it by only about 0.01 to 0.02.",
    eg, [series("p = 1/(1 + exp(−η))", curve)], at=1, xlab="linear predictor η (log-odds)", ylab="probability p", ymin=0, ymax=1, frames=frames, ms=1500,
    caption="Press play. The two markers are always one unit apart on the horizontal axis, which is what a coefficient of 1 does. Their vertical gap is the probability change, and it changes with where you stand."))

# s13 at=0: log-likelihood of the slope, with the 1.92 line
xc = x - 5; 
def ll(b):
    eta = b * xc; return float((yb * eta - np.log1p(np.exp(eta))).sum())
bh = newton(xc[:, None], yb)[0]
lmax = ll(bh)
bg = np.linspace(bh - 0.45, bh + 0.45, 91)
L = [ll(b) for b in bg]
assert max(L) <= lmax + 1e-9 and L[0] < lmax - 1.92 and L[-1] < lmax - 1.92
crit = stats.chi2.ppf(0.95, 1) / 2; assert abs(crit - 1.92) < 0.001
V.add("s13", chart("loglik-curve", "line", "The log-likelihood of the slope has one peak, and the peak is the MLE",
    "Line chart of the Bernoulli log-likelihood against the slope for the 80-observation example, with the intercept held at zero on centred x. It is a single hill with its top at the maximum-likelihood slope %.2f. A horizontal line 1.92 below the top meets the curve at the ends of the 95 percent likelihood-ratio interval." % bh,
    [float(b) for b in bg], [series("log-likelihood ℓ(β)", L)], at=2, xlab="slope β", ylab="log-likelihood", ymin=float(np.floor(min(L)) - 1), ymax=round(lmax + 0.5, 1),
    hline=[{"y": round(lmax - 1.92, 2), "label": "ℓ max − 1.92"}], marks=[{"x": round(float(bh), 3), "label": "MLE %.2f" % bh}],
    caption="The likelihood-ratio test compares 2(ℓ_full − ℓ_restricted) with χ²(1) = 3.84, which is the same as asking whether the restricted value sits more than 1.92 below the top."))

write("seed/lesson_rg12.json", V.out(), "1.1",
      "visuals added (visuals_rg12.py): linear probability against logistic fit on 80 simulated binary observations (fixed seed), a model comparison card, the odds-ratio anatomy (odds 1 to 2, probability 1/2 to 2/3), the marginal effect curve peaking at ln 2 / 4 = 0.173, an animated one-unit log-odds shift and the log-likelihood with its 1.92 line. Newton fit, chi-square(1)/2 = 1.92 asserted.")
