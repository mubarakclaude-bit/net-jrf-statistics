#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t5 (unit roots, differencing, ARIMA), seed/lesson_ts5.json. Method: docs/VISUALS.md."""
import sys, random
from math import sqrt
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}

# s1 body[1]: a random walk and its changes, one fixed-seed path
rng = random.Random(7)
n = 100
eps = [rng.gauss(0, 1) for _ in range(n)]
lvl = []
s = 0.0
for e in eps:
    s += e
    lvl.append(s)
diff = [lvl[0]] + [lvl[i] - lvl[i - 1] for i in range(1, n)]
assert all(abs(d - e) < 1e-12 for d, e in zip(diff, eps))                  # the change IS the shock
rg_l, rg_d = max(lvl) - min(lvl), max(diff) - min(diff)
assert rg_l > 2 * rg_d
VIS["s1"] = [chart("level-vs-change", "line", "One random walk: the level wanders, the change does not",
    "Line chart of one simulated random walk of 100 steps and its first differences on the same axis. The level drifts through a range of %.1f, while the differences stay in a band of width %.1f around zero." % (rg_l, rg_d),
    list(range(1, n + 1)), [series("level yₜ", lvl), series("change Δyₜ", diff, "alt")], at=1, xlab="t", ylab="value", hline=[{"y": 0, "label": "0"}],
    caption="Same shocks, two views. The level range is %.1f and has no centre to return to. The changes have range %.1f and sit on zero. Model the changes." % (rg_l, rg_d))]

# s1 body[3]: forecast uncertainty grows without limit for a random walk, settles for a stationary AR(1)
hs = list(range(1, 21))
ph = F(7, 10)
rw = [sqrt(h) for h in hs]
st = [sqrt(float((1 - ph ** (2 * h)) / (1 - ph * ph))) for h in hs]
assert rw[19] > 4.4 and st[19] < sqrt(float(1 / (1 - ph * ph))) and st[19] > 1.39 and st[0] == 1
VIS["s1"].append(chart("sd-grows", "line", "Forecast standard deviation: random walk against a stationary AR(1)",
    "Line chart of the standard deviation of the forecast error for horizons 1 to 20, in units of sigma. The random walk's curve is the square root of h and keeps rising to 4.47. The stationary AR(1) with phi 0.7 levels off near 1.4.",
    hs, [series("random walk: σ√h", rw), series("AR(1), φ = 0.7: settles at σ/√(1 − φ²)", st, "alt")], at=3, xlab="h, the forecast horizon", ylab="standard deviation of the error (units of σ)", ymin=0,
    caption="Both start at σ. The stationary curve bends over and stops near 1.4σ. The random walk's never stops: that is the price of having no mean to return to."))

# s2 blocks[3]: extracting the unit-root factor, (1.2, -0.2)
a, b = F(6, 5), F(-1, 5)
assert a + b == 1
# (1 - B)(1 - 0.2B) = 1 - 1.2B + 0.2B^2  -> coefficients
assert [1, -(1 + F(1, 5)), F(1, 5)] == [1, -a, -b]
VIS["s2"] = [steps("extract-factor", "Extracting the unit root from φ = (1.2, −0.2)",
    "Four steps: add the coefficients and find the sum is 1, factor out one minus B to leave one minus 0.2 B, divide through so the differenced series follows an AR(1) with phi 0.2, and check that this is stationary.",
    [("Add the coefficients", "A sum of 1 means z = 1 is a root.", "1.2 + (−0.2) = 1"),
     ("Factor out (1 − B)", "The other factor is what is left.", "1 − 1.2B + 0.2B² = (1 − B)(1 − 0.2B)"),
     ("Move (1 − B) onto the series", "(1 − B)yₜ is the difference Δyₜ.", "(1 − 0.2B)Δyₜ = εₜ,   that is   Δyₜ = 0.2Δyₜ₋₁ + εₜ"),
     ("Check what remains", "An AR(1) with |φ| = 0.2 < 1 is stationary, so d = 1 and the model is ARIMA(1, 1, 0).", "ψ(B) = 1 − 0.2B has its root at B = 5")],
    at=3, caption="The sum rule finds the unit root, the factorisation removes it, and what remains is an ordinary AR(1).")]

# s2 blocks[4]: three ARIMA labels
VIS["s2"].append(compare("arima-labels", "Three ARIMA(p, 1, q) labels from this lesson",
    "Three columns comparing ARIMA(0,1,0), ARIMA(1,1,0) and ARIMA(2,1,0): what the differenced series is, and which example gives it.",
    [("ARIMA(0, 1, 0)", "ac", ["Δyₜ is white noise (plus a drift if there is one)", "The random walk", "No AR terms, one difference, no MA terms"]),
     ("ARIMA(1, 1, 0)", "ok", ["Δyₜ is an AR(1)", "Both worked examples: Δyₜ = 0.2Δyₜ₋₁ + εₜ for φ = (1.2, −0.2)", "One AR term, one difference"]),
     ("ARIMA(2, 1, 0)", "och", ["Δyₜ is an AR(2)", "Needs one differencing, then a pure AR(2)", "Two AR terms, one difference"])],
    at=4, caption="The middle number is always the count of differences. The outer two describe what is left after them."))

# s2 blocks[5]: over-differencing white noise
assert -F(1) / (1 + F(1) ** 2) == F(-1, 2)          # MA(1) with theta = 1: rho1 = -1/2
VIS["s2"].append(chart("over-difference", "bar", "What differencing does to white noise",
    "Bar chart with two groups, variance and lag-1 autocorrelation. For white noise they are 1 and 0. After differencing they are 2 and minus 0.5.",
    [1, 2], [series("white noise εₜ", [1, 0]), series("differenced, Δεₜ = εₜ − εₜ₋₁", [2, F(-1, 2)], "alt")], at=5, xlabels=["variance (units of σ²)", "lag-1 autocorrelation"],
    ymin=-1, ymax=2.5, caption="Differencing white noise, which is already stationary, doubles the variance and creates a lag-1 autocorrelation of −1/2: an MA(1) with θ = 1, exactly on the invertibility boundary."))

# s10 blocks[0], blocks[2]: determine d first
VIS["s10"] = [flow("determine-d-first", "Decide d before p and q",
    "Flow diagram: a slowly decaying sample ACF or a unit-root test failing sends the series to differencing and back; only a stationary series goes on to reading p and q from the ACF and PACF, fitting, and checking the residuals, which can send you back.",
    [("a", 0, 0, "Series", "start"), ("b", 1, 0, "Slow ACF decay, or unit-root test does not reject?", "decision"),
     ("c", 2, 1, "Difference once, then run this test again on the differenced series", "note"),
     ("d", 2, 0, "Read p and q from the ACF and PACF", "step"), ("e", 3, 0, "Fit ARIMA(p, d, q)", "step"), ("f", 4, 0, "Residuals white noise?", "decision"),
     ("g", 5, 0, "Forecast", "end"), ("h", 5, 1, "Back to the ACF and PACF, with the residual ACF in view", "note")],
    [("a", "b", None), ("b", "c", "yes"), ("b", "d", "no"), ("d", "e", None), ("e", "f", None), ("f", "g", "yes"), ("f", "h", "no")],
    at=2, caption="An ACF read before the unit root is dealt with is dominated by the slow decay and says nothing about p and q.")]

# s13 blocks[3]: simulated Dickey-Fuller statistic, constant included, n = 100
nrep, T = 4000, 100
g = np.random.default_rng(20261129)
e = g.standard_normal((nrep, T + 1))
y = np.cumsum(e, axis=1)
dy, yl = np.diff(y, axis=1), y[:, :-1]
ym = yl - yl.mean(axis=1, keepdims=True)
dm = dy - dy.mean(axis=1, keepdims=True)
beta = (ym * dm).sum(1) / (ym * ym).sum(1)
res = dm - beta[:, None] * ym
se = np.sqrt((res ** 2).sum(1) / (T - 2) / (ym * ym).sum(1))
tau = beta / se
q05 = float(np.quantile(tau, 0.05))
frac_t = float((tau < -1.65).mean())
assert -3.0 < q05 < -2.8 and -1.7 < tau.mean() < -1.3 and frac_t > 0.35
edges = np.linspace(-6, 4, 41)
cent = (edges[:-1] + edges[1:]) / 2
dens = np.histogram(tau, bins=edges, density=True)[0]
nd = np.exp(-cent ** 2 / 2) / sqrt(2 * np.pi)
VIS["s13"] = [chart("df-distribution", "area", "Dickey–Fuller statistic under a unit root, against the normal curve",
    "Density of the simulated Dickey Fuller statistic for a random walk with a constant fitted, 4000 samples of 100 observations. It is centred near minus 1.5, skewed to the left, and its 5 percent point is %.2f. The standard normal curve is centred on 0." % q05,
    [float(c) for c in cent], [series("simulated t statistic when a unit root is present", [float(d) for d in dens]), series("standard normal", [float(d) for d in nd], "alt")], at=3,
    xlab="t statistic", ylab="density", marks=[{"x": round(q05, 2), "label": "5%% point: %.2f" % q05}, {"x": -1.65, "label": "t table: −1.65"}],
    caption="The simulated curve sits well to the left of the normal. The true 5%% point is %.2f, not −1.65, and a t table would reject a true unit root in about %d%% of samples." % (q05, round(100 * frac_t))) ]

write("seed/lesson_ts5.json", VIS, "1.14",
      "visuals added (visuals_ts5.py) — a seeded random-walk level against its changes, forecast standard deviation of a random walk against an AR(1), "
      "the unit-root extraction steps, ARIMA label comparison, the over-differencing bars, a determine-d-first flow and a seeded Dickey-Fuller simulation. "
      "Asserts the differences equal the shocks, the level range exceeds twice the change range, sqrt(h) growth against the AR(1) limit, (1-B)(1-0.2B) coefficients, "
      "rho1 = -1/2 at theta = 1, and for 4000 simulated samples a 5% point between -3.0 and -2.8 and a left-skewed mean.")
