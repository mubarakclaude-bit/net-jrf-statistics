#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t6 (autocorrelation, Durbin-Watson), seed/lesson_rg6.json. Method: docs/VISUALS.md."""
import numpy as np
from scipy import stats
from visuals_rg_common import *

V = Vis("seed/lesson_rg6.json")

def ar1(rho, eps):
    u = np.empty(len(eps)); u[0] = eps[0] / np.sqrt(1 - rho * rho)
    for t in range(1, len(eps)): u[t] = rho * u[t - 1] + eps[t]
    return u
def flips(u):
    return int((np.sign(u[1:]) != np.sign(u[:-1])).sum())
def r1(e):
    e = e - e.mean(); return (e[1:] @ e[:-1]) / (e @ e)
def dw(e):
    return ((e[1:] - e[:-1])**2).sum() / (e @ e)

n = 40
eps = np.random.default_rng(4).standard_normal(n)
us = {rho: ar1(rho, eps) for rho in (0.8, 0.0, -0.8)}
fl = {rho: flips(u) for rho, u in us.items()}
assert fl[0.8] < fl[0.0] < fl[-0.8], fl
V.add("s1", chart("runs-vs-alternation", "line", "The same shocks, three disturbance processes",
    "Line chart over 40 periods of a disturbance built from the same shocks with rho 0.8, 0 and minus 0.8. With rho 0.8 the series changes sign %d times and moves in long runs; with rho 0 it changes sign %d times; with rho minus 0.8 it changes sign %d times and alternates." % (fl[0.8], fl[0.0], fl[-0.8]),
    list(range(1, n + 1)), [series("ρ = 0.8: runs", us[0.8]), series("ρ = 0", us[0.0], "alt"), series("ρ = −0.8: alternation", us[-0.8], "aux")], at=1,
    xlab="time t", ylab="disturbance", caption="Same ε, three ρ. A positive ρ lets the last value carry forward, so the line wanders in runs. A negative ρ pushes each value against the last, so it zigzags."))

# s2: the lag plot of the rho = 0.8 series, and the correlogram as rho moves
nn = 60
e60 = ar1(0.8, np.random.default_rng(9).standard_normal(nn))
rr = r1(e60)
assert rr > 0.5
V.add("s2", chart("lag-plot", "scatter", "A lag plot of a series with ρ = 0.8",
    "Scatter chart of each value of a 60-period series against the value one period earlier. The points rise from lower left to upper right, with a sample lag-one correlation of %.2f." % rr,
    list(e60[:-1]), [series("eₜ against eₜ₋₁", e60[1:])], at=0, xlab="eₜ₋₁", ylab="eₜ",
    caption="The cloud rises: a high value is followed by a high value. Sample lag-one correlation %.2f; the true ρ is 0.8." % rr))
lags = list(range(1, 7)); frames = []
for rho in (-0.8, -0.4, 0.4, 0.8):
    ac = [rho**k for k in lags]
    frames.append(frame("ρ = %g" % rho, [ac], "ρ = %g: lag-k autocorrelation is ρ^k, so lag 1 is %g, lag 2 is %.2f, and the Durbin–Watson statistic will sit near 2(1 − ρ) = %.1f." % (rho, rho, rho**2, 2 * (1 - rho))))
V.add("s2", chart("correlogram", "bar", "How the dependence fades with the lag",
    "Bar chart of the lag-k autocorrelation rho to the power k for lags 1 to 6. With rho 0.8 the bars are positive and shrink slowly; with rho minus 0.8 they alternate in sign and shrink at the same rate.",
    lags, [series("autocorrelation at lag k", frames[0]["series"][0]["y"])], at=1, xlabels=[str(k) for k in lags], xlab="lag k", ylab="autocorrelation ρ^k".replace("^k", "ᵏ"),
    ymin=-1, ymax=1, frames=frames, ms=1300,
    caption="Press play. A positive ρ gives a slow positive fade; a negative ρ flips the sign at every lag. Both fade because |ρ| < 1, which is the stationarity condition."))

# s3 at=2: size distortion of the t test
rng = np.random.default_rng(12); N = 3000; nobs = 40
sizes = []
for rho in (0.0, 0.4, 0.8):
    # regressor AR(1) 0.8, errors AR(1) rho, true slope 0
    ex = rng.standard_normal((N, nobs)); eu = rng.standard_normal((N, nobs))
    x = np.empty((N, nobs)); u = np.empty((N, nobs))
    x[:, 0] = ex[:, 0] / np.sqrt(1 - 0.64); u[:, 0] = eu[:, 0] / np.sqrt(1 - rho * rho)
    for t in range(1, nobs):
        x[:, t] = 0.8 * x[:, t - 1] + ex[:, t]; u[:, t] = rho * u[:, t - 1] + eu[:, t]
    xc = x - x.mean(1, keepdims=True); yc = u - u.mean(1, keepdims=True)
    b = (xc * yc).sum(1) / (xc**2).sum(1)
    res = yc - b[:, None] * xc; s2 = (res**2).sum(1) / (nobs - 2)
    t = b / np.sqrt(s2 / (xc**2).sum(1))
    sizes.append(float((np.abs(t) > stats.t.ppf(0.975, nobs - 2)).mean()))
assert 0.03 < sizes[0] < 0.07 and sizes[2] > 0.15 and sizes[0] < sizes[1] < sizes[2], sizes
V.add("s3", chart("test-size", "bar", "What the usual t test does when the errors are autocorrelated",
    "Bar chart of how often a nominal 5 percent t test on a true zero slope rejects, in a simulation of 3,000 samples of 40 observations with an autocorrelated regressor. At rho 0 it rejects %.1f percent of the time, at rho 0.4 %.1f percent and at rho 0.8 %.1f percent." % tuple(100 * s for s in sizes),
    [1, 2, 3], [series("share of samples rejecting a true null", sizes)], at=2, xlabels=["ρ = 0", "ρ = 0.4", "ρ = 0.8"], xlab="autocorrelation of the errors",
    ylab="rejection rate", ymin=0, ymax=0.5, hline=[{"y": 0.05, "label": "nominal 5%"}],
    caption="With ρ = 0 the test keeps its 5%% level. As ρ grows it rejects true nulls far too often: %.0f%% at ρ = 0.8. The coefficients are fine; the standard errors are not." % (100 * sizes[2])))

# s5 at=1: DW ≈ 2(1 - r)
big = np.random.default_rng(2)
xb = ar1(0.8, big.standard_normal(200)); ub = ar1(0.7, big.standard_normal(200))
yb = 1 + 2 * xb + ub
A = np.column_stack([np.ones(200), xb]); eb = yb - A @ np.linalg.lstsq(A, yb, rcond=None)[0]
d, rhat = dw(eb), r1(eb)
assert abs(d - 2 * (1 - rhat)) < 0.03, (d, rhat)
rg = grid(-1, 1, 40)
V.add("s5", chart("dw-line", "line", "Durbin–Watson as a function of the residual correlation",
    "Straight line of DW = 2(1 − r) against the lag-one residual correlation r. DW is 4 at r = −1, 2 at r = 0 and 0 at r = 1. In a regression with 200 observations DW was %.3f against 2(1 − r̂) = %.3f." % (d, 2 * (1 - rhat)),
    rg, [series("DW ≈ 2(1 − r̂₁)", [2 * (1 - r) for r in rg])], at=1, xlab="lag-one residual correlation r̂₁", ylab="DW", ymin=0, ymax=4,
    marks=[{"x": 0, "label": "DW = 2: none"}], caption="DW below 2 means positive correlation, above 2 negative. On a simulated regression with 200 observations the exact DW was %.3f and 2(1 − r̂₁) was %.3f." % (d, 2 * (1 - rhat))))

# s7: decision regions as an anatomy (illustrative bounds)
V.add("s7", anatomy("bounds-regions", "The bounds test splits the DW axis into three regions",
    "The three regions for the one-sided test of positive autocorrelation: d below the lower bound dL means reject; d between dL and dU is inconclusive; d above dU means do not reject. Illustrative bounds dL 1.10 and dU 1.54.",
    [("d < d_L", "reject H₀: positive autocorrelation", "bad"), ("|", None, None), ("d_L ≤ d ≤ d_U", "inconclusive: the bounds cannot decide", "och"),
     ("|", None, None), ("d > d_U", "do not reject for positive autocorrelation", "ok")], at=0,
    caption="Two cut-offs, not one, because the exact distribution of d depends on X. With d_L = 1.10 and d_U = 1.54, say, a d of 1.30 would be inconclusive."))

V.add("s10", compare("three-diagnostics", "Which test for which setting",
    "Three columns comparing the Durbin–Watson bounds test, the Breusch–Godfrey LM test and Durbin's h on the order of serial correlation they test, whether they allow a lagged dependent variable, and their main limit.",
    [("Durbin–Watson", "ac", ["First-order only", "Not valid with a lagged dependent variable", "Has an inconclusive zone"]),
     ("Breusch–Godfrey", "ok", ["Any order you choose, such as 2", "Fine with a lagged dependent variable", "Large-sample (LM) test"]),
     ("Durbin's h", "och", ["First-order, for models with yₜ₋₁", "Needs a usable variance expression", "If it fails, use Breusch–Godfrey"])],
    at=0, caption="Dynamic model, or order above 1: reach for Breusch–Godfrey first."))

write("seed/lesson_rg6.json", V.out(), "4.9",
      "visuals added (visuals_rg6.py): runs against alternation for three values of rho, a lag plot, an animated correlogram, the rejection rate of the usual t test under autocorrelation (3,000 simulated samples, fixed seed), DW = 2(1 - r) with a 200-observation check, the three bounds regions and a diagnostics comparison. Asserts sign-change ordering, size 5 percent at rho 0 and above 15 percent at rho 0.8, and DW within 0.03 of 2(1 - r).")
