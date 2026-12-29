#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t6 (random walk with and without drift), seed/lesson_ts6.json. Method: docs/VISUALS.md."""
import sys, random
from math import sqrt
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}

# s1 body[2]: a unit shock's effect, phi^k, as phi approaches 1
K = 40
frames = []
for ph in (F(1, 2), F(9, 10), F(99, 100), F(1)):
    y = [ph ** k for k in range(K + 1)]
    var = "σ²/(1 − φ²) = %s σ²" % r(1 / (1 - ph * ph), 1) if ph < 1 else "variance tσ², unbounded"
    frames.append(frame("φ = %s" % r(ph, 2), [y], "φ = %s: after %d steps the shock is worth %s. Variance: %s." % (r(ph, 2), K, r(y[-1], 3), var)))
assert r(1 / (1 - F(99, 100) ** 2), 1) == 50.3 and F(1) ** K == 1
VIS["s1"] = [chart("shock-fade", "line", "How long a shock lasts as φ approaches 1",
    "Line chart of the effect of a unit shock k steps later, phi to the power k, for k from 0 to 40. For phi 0.5 it is gone within ten steps, for 0.9 it is 0.015 at 40 steps, for 0.99 it is 0.669, and for phi equal 1 it stays at 1 forever.",
    list(range(K + 1)), [series("effect after k steps, φᵏ", frames[0]["series"][0]["y"])], at=2, xlab="k, steps after the shock", ylab="effect of the shock", ymin=0, ymax=1,
    frames=frames, ms=1500,
    caption="Play through φ = 0.5, 0.9, 0.99 and 1. The first three decay, the last never does. At 0.99 the variance is finite, about 50σ², but the shock lasts longer than the whole plot.")]
assert r(F(9, 10) ** 40, 3) == 0.015 and r(F(99, 100) ** 40, 3) == 0.669

# s1 body[3]: a stationary AR(1) with phi = 0.99 and a random walk, same shocks
rng = random.Random(11)
n = 100
eps = [rng.gauss(0, 1) for _ in range(n)]
rw, ar = [], []
a = b = 0.0
for e in eps:
    a += e
    b = 0.99 * b + e
    rw.append(a)
    ar.append(b)
A, B = np.array(rw), np.array(ar)
cor = float(np.corrcoef(A, B)[0, 1])
mx = float(np.abs(A - B).max())
assert cor > 0.99 and mx < 0.1 * (A.max() - A.min() + 1e-9) * 3
VIS["s1"].append(chart("rw-vs-ar99", "line", "A random walk and an AR(1) with φ = 0.99, driven by the same 100 shocks",
    "Line chart of two simulated paths of 100 observations built from the same shocks. The random walk and the stationary AR(1) with phi 0.99 are almost on top of each other; their correlation is %.3f and the largest gap is %.2f." % (cor, mx),
    list(range(1, n + 1)), [series("random walk, φ = 1", rw), series("AR(1), φ = 0.99", ar, "alt")], at=3, xlab="t", ylab="yₜ",
    caption="Over 100 observations the paths differ by at most %.2f and have correlation %.3f. Only the first is non-stationary. The eye cannot tell, so a test is needed." % (mx, cor)))

# s3 blocks[0]: the solution of the drift model
VIS["s3"] = [anatomy("rw-solution", "A random walk with drift, taken apart",
    "The solution y t equals t mu plus the sum of the shocks epsilon one to epsilon t, with t mu labelled as the deterministic line carrying the mean and the sum labelled as the running total of shocks, which carries the variance t sigma squared.",
    [("yₜ", "the value at time t, with y₀ = 0", "dim"), ("=", None, None), ("tμ", "a straight line: gives the mean E(yₜ) = tμ", "ac"), ("+", None, None),
     ("ε₁ + ε₂ + ⋯ + εₜ", "all shocks so far, none ever removed: gives the variance tσ²", "och")], at=0,
    caption="Drift sets the slope of the line. The accumulated shocks set the spread around it, and it widens with t. Set μ = 0 and only the second piece remains.")]

# s3 blocks[2]: Corr(y_t, y_{t+k}) = sqrt(t/(t+k)), t = 100
t = 100
ks = list(range(0, 51))
cr = [sqrt(t / (t + k)) for k in ks]
assert [round(cr[k], 3) for k in (1, 5, 10, 20, 50)] == [0.995, 0.976, 0.953, 0.913, 0.816]
ar95 = [0.95 ** k for k in ks]
VIS["s3"].append(chart("rw-correlation", "line", "Correlation of a random walk with its own future, t = 100",
    "Line chart against the lag k from 0 to 50. The random walk's correlation sqrt(t over t plus k) is 0.995 at lag 1, 0.953 at lag 10, 0.913 at lag 20 and 0.816 at lag 50. The stationary AR(1) with phi 0.95 falls to 0.077 at lag 50.",
    ks, [series("random walk, √(t/(t + k)) at t = 100", cr), series("stationary AR(1), φ = 0.95: φᵏ", ar95, "alt")], at=2, xlab="lag k", ylab="correlation", ymin=0, ymax=1,
    caption="The random walk's correlation is still 0.82 fifty steps out. That is what a slowly decaying sample ACF looks like, and unlike the AR(1) it also depends on t."))
assert round(0.95 ** 50, 3) == 0.077

# s3 blocks[4]: trend-stationary against difference-stationary, same shocks
rng = random.Random(5)
n = 100
eps = [rng.gauss(0, 1) for _ in range(n)]
line = [5 + 0.2 * i for i in range(1, n + 1)]
ts = [line[i] + eps[i] for i in range(n)]
rwd, s = [], 0.0
for i in range(n):
    s += 0.2 + eps[i]
    rwd.append(5 + s)
dev_ts = max(abs(ts[i] - line[i]) for i in range(n))
dev_rw = max(abs(rwd[i] - line[i]) for i in range(n))
assert all(abs((ts[i] - line[i]) - eps[i]) < 1e-12 for i in range(n))      # trend-stationary: deviation IS the shock
assert dev_rw > 2 * dev_ts
VIS["s3"].append(chart("two-trends", "line", "Both rise by 0.2 per step on average, but only one returns to its line",
    "Line chart of three series over 100 steps built from the same shocks: the straight line 5 plus 0.2 t, a trend-stationary series that stays within %.1f of it, and a random walk with drift 0.2 that wanders up to %.1f away." % (dev_ts, dev_rw),
    list(range(1, n + 1)), [series("line 5 + 0.2t", line, "aux"), series("trend-stationary: 5 + 0.2t + εₜ", ts), series("random walk with drift 0.2", rwd, "alt")], at=4, xlab="t", ylab="yₜ",
    caption="Largest gap from the line: %.1f for the trend-stationary series, %.1f for the random walk. A shock to the first is forgotten at once. A shock to the second moves every later value. De-trend the first, difference the second." % (dev_ts, dev_rw)))

# s7 blocks[2]: the three weak-stationarity conditions, three processes
VIS["s7"] = [compare("which-condition-fails", "Which weak-stationarity condition each process fails",
    "Three columns: the driftless random walk, the trend-stationary series 5 plus 0.2 t plus epsilon, and a stationary AR(1). For each, the mean, the variance and the autocovariance, and which pass.",
    [("Driftless random walk", "bad", ["Mean: E(yₜ) = 0, passes", "Variance: tσ², fails", "Cov(yₜ, yₜ₊ₖ) = tσ², depends on t, fails"]),
     ("5 + 0.2t + εₜ", "och", ["Mean: 5 + 0.2t, fails", "Variance: σ², passes", "Autocovariance depends on the lag only (zero beyond 0), passes"]),
     ("Stationary AR(1)", "ok", ["Mean: constant, passes", "Variance: σ²/(1 − φ²), passes", "Autocovariance φᵏγ₀, passes"])],
    at=2, caption="A constant mean is necessary and far from enough. One failed condition is enough to rule a process out, and the failed one tells you the repair: de-trend for the second, difference for the first.")]

# s14 blocks[0]: spurious regression, rejection rate rises with n
g = np.random.default_rng(20261129)
sizes, reps = [25, 50, 100, 200, 400], 1500
rate = []
for T in sizes:
    x = np.cumsum(g.standard_normal((reps, T)), axis=1)
    y = np.cumsum(g.standard_normal((reps, T)), axis=1)
    xm, ym = x - x.mean(1, keepdims=True), y - y.mean(1, keepdims=True)
    b = (xm * ym).sum(1) / (xm * xm).sum(1)
    res = ym - b[:, None] * xm
    se = np.sqrt((res ** 2).sum(1) / (T - 2) / (xm * xm).sum(1))
    rate.append(float((np.abs(b / se) > 1.96).mean()))
assert all(rate[i] < rate[i + 1] for i in range(4)) and rate[0] > 0.5 and rate[-1] > 0.8
VIS["s14"] = [chart("spurious-rate", "line", "Independent random walks: how often the slope looks significant",
    "Line chart of the share of simulated regressions of one random walk on an independent one in which the slope's t statistic exceeds 1.96 in absolute value, against the sample size. It rises from %.0f percent at n equal 25 to %.0f percent at n equal 400, far above the nominal 5 percent." % (100 * rate[0], 100 * rate[-1]),
    sizes, [series("share of regressions with |t| > 1.96", rate)], at=0, xlab="n, the sample size", ylab="rejection rate", ymin=0, ymax=1, hline=[{"y": 0.05, "label": "nominal 5%"}],
    caption="1500 simulated pairs at each n, all truly unrelated. Rejection climbs from %.0f%% to %.0f%% as n grows. More data makes the illusion stronger." % (100 * rate[0], 100 * rate[-1]))]

# s14 blocks[4]: forecasts from a random walk with drift
mu, hs = 0.2, list(range(0, 31))
pt = [mu * h for h in hs]
up = [mu * h + 1.96 * sqrt(h) for h in hs]
lo = [mu * h - 1.96 * sqrt(h) for h in hs]
assert abs(up[30] - lo[30] - 2 * 1.96 * sqrt(30)) < 1e-9 and round(up[30] - pt[30], 2) == 10.74
VIS["s14"].append(chart("rw-fan", "line", "Forecasts from a random walk with drift 0.2: the interval widens like √k",
    "Line chart of the point forecast, rising by 0.2 per step from 0, with a 95 percent band that widens without limit. At 30 steps ahead the band is 10.74 either side of the forecast of 6.",
    hs, [series("point forecast: last value + kμ", pt), series("upper 95% bound", up, "alt"), series("lower 95% bound", lo, "alt")], at=4, xlab="k, steps ahead", ylab="forecast of the change from the last value",
    caption="The centre line is the drift. The band's half-width is 1.96σ√k, which is 10.7 at k = 30 and has no limit. A stationary series would stop at 1.96√γ₀."))

write("seed/lesson_ts6.json", VIS, "1.12",
      "visuals added (visuals_ts6.py) — an animated shock fade over phi, a random walk against an AR(1) at phi = 0.99 on the same shocks, the drift-model anatomy, "
      "the random walk's correlation sqrt(t/(t+k)), trend- against difference-stationary paths, a three-condition comparison, a seeded spurious-regression simulation and a drift forecast fan. "
      "Asserts 0.995, 0.976, 0.953, 0.913, 0.816, 0.015 and 0.669 for phi^40, the 50 sigma-squared variance at 0.99, the shared-shock identities, "
      "and monotone rejection rates in the simulation.")
