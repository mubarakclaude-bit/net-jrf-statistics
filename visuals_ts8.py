#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t8 (components, moving averages, smoothing), seed/lesson_ts8.json. Fixed seeds. Method: docs/VISUALS.md."""
import sys
from math import sin, pi, log
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}
g = np.random.default_rng(20261129)

# s1 body[2]: white noise and its five-term moving average (the Slutsky-Yule effect)
n = 200
e = g.standard_normal(n)
sm = np.convolve(e, np.ones(5) / 5, mode="valid")
ec = e[2:-2]
ratio = float(sm.var() / e.var())
sc = sm - sm.mean()
r1 = float((sc[:-1] * sc[1:]).sum() / (sc * sc).sum())
ew = e - e.mean()
r1w = float((ew[:-1] * ew[1:]).sum() / (ew * ew).sum())
assert 0.12 < ratio < 0.3 and 0.65 < r1 < 0.95 and abs(r1w) < 0.15
assert F(5 - 1, 5) == F(4, 5)
VIS["s1"] = [chart("slutsky-yule", "line", "White noise and its five-term moving average",
    "Line chart of 196 values of simulated white noise and of its five-term moving average. The noise jumps up and down; the average is much smaller and moves in long smooth waves, with a lag-1 autocorrelation of %.2f although the noise has %.2f." % (r1, r1w),
    list(range(3, n - 1)), [series("white noise", ec, "aux"), series("5-term moving average", sm)], at=2, xlab="t", ylab="value", hline=[{"y": 0, "label": "0"}],
    caption="There is no cycle in the noise. The average has %.0f%% of its variance and waves that rise and fall over several steps. The filter made the waves: consecutive averages share four of five terms." % (100 * ratio))]

# s2 body[3]: ACF of a k-term moving average of white noise is triangular
K = 12
lags = list(range(1, K + 1))
tri = lambda k: [F(max(k - j, 0), k) for j in lags]
assert [r(tri(3)[0], 4), r(tri(5)[0], 4), r(tri(12)[0], 4)] == [0.6667, 0.8, 0.9167] and tri(3)[1] == F(1, 3) and tri(3)[2] == 0
assert [float(x) for x in tri(5)[:5]] == [0.8, 0.6, 0.4, 0.2, 0.0]
ar = [F(4, 5) ** j for j in lags]
assert [r(x, 2) for x in ar[:4]] == [0.8, 0.64, 0.51, 0.41]
frames = [frame("k = %d" % k, [tri(k), ar], "A %d-term average of white noise has ρⱼ = (%d − j)/%d: ρ₁ = %s, and zero from lag %d on." % (k, k, k, r(tri(k)[0], 4), k)) for k in (3, 5, 12)]
VIS["s2"] = [chart("triangular-acf", "bar", "The ACF a moving average manufactures from white noise",
    "Bar chart of autocorrelations at lags 1 to 12 for a k term moving average of white noise, animated over k equal 3, 5 and 12, next to the geometric ACF of an AR(1) with phi 0.8. The moving average's bars fall in a straight line to zero at lag k.",
    lags, [series("k-term moving average of white noise", tri(3)), series("AR(1), φ = 0.8: geometric", ar, "alt")], at=3, xlab="lag", ylab="autocorrelation", ymin=0, ymax=1, frames=frames, ms=2200,
    caption="The filter's bars fall in a straight line and stop at lag k − 1. The AR(1) bars fall by a constant factor and never stop. On 100 noisy observations the two are hard to tell apart.")]

# s3 blocks[0]: additive against multiplicative seasonality
mths = list(range(1, 37))
T = [100 + 100 * t / 36 for t in mths]
S = [sin(2 * pi * t / 12) for t in mths]
add = [T[i] + 10 * S[i] for i in range(36)]
mul = [T[i] * (1 + 0.1 * S[i]) for i in range(36)]
swing = lambda y, i0: max(y[i0:i0 + 12]) - min(y[i0:i0 + 12])
sa = [swing([a - b for a, b in zip(add, T)], k) for k in (0, 24)]
sm_ = [swing([a - b for a, b in zip(mul, T)], k) for k in (0, 24)]
assert abs(sa[0] - sa[1]) < 1e-9 and sm_[1] > 1.25 * sm_[0]
assert all(abs(mul[i] / T[i] - 1 - 0.1 * S[i]) < 1e-12 for i in range(36))
frames = [frame("additive: T + S", [add, T], "Additive: the seasonal swing is about %.0f every year, whatever the level." % sa[0]),
          frame("multiplicative: T × S", [mul, T], "Multiplicative: the swing grows from about %.0f in year 1 to about %.0f in year 3, in step with the level." % (sm_[0], sm_[1]))]
VIS["s3"] = [chart("add-vs-mul", "line", "Additive or multiplicative: does the seasonal swing grow with the level?",
    "Line chart of three years of monthly values over a rising trend, animated between an additive and a multiplicative seasonal pattern. In the additive frame the seasonal swing is the same size each year. In the multiplicative frame it widens as the trend rises.",
    mths, [series("observed", add), series("trend", T, "aux")], at=0, xlab="month", ylab="value", ymin=70, ymax=230, frames=frames, ms=2400,
    caption="Switch between the frames and watch the width of the wave. Constant width means additive. Width that grows with the trend means multiplicative, and taking logs makes it additive.")]

# s3 blocks[1]: weights of centred moving averages
offs = list(range(-6, 7))
def w3():
    return [F(1, 3) if abs(o) <= 1 else F(0) for o in offs]
def w24():
    return [F(1, 8) if abs(o) == 2 else (F(1, 4) if abs(o) < 2 else F(0)) for o in offs]
def w212():
    return [F(1, 24) if abs(o) == 6 else F(1, 12) for o in offs]
for w in (w3(), w24(), w212()):
    assert sum(w) == 1
assert sum(1 for x in w212() if x) == 13 and sum(1 for x in w24() if x) == 5 and r(F(1, 24), 6) == 0.041667
frames = [frame("3-term average", [w3()], "Odd period: three equal weights of 1/3, centred on t. They sum to 1."),
          frame("2×4 filter", [w24()], "Period 4: five weights 1/8, 1/4, 1/4, 1/4, 1/8. The ends are halved. They sum to 1."),
          frame("2×12 filter", [w212()], "Period 12: thirteen weights, 1/24 at the two ends and 1/12 for the eleven inside. They sum to 1.")]
VIS["s3"].append(chart("filter-weights", "bar", "Weights of the centred moving averages, from the 3-term to the 2×12",
    "Bar chart of filter weights at offsets minus 6 to 6 from the centre, animated over three filters. The 3 term filter has three weights of one third. The 2 by 4 filter has five weights, one eighth at the ends. The 2 by 12 filter has thirteen weights, one twenty-fourth at the ends and one twelfth inside.",
    offs, [series("weight", w3())], at=1, xlab="offset from t", ylab="weight", ymin=0, ymax=0.4, frames=frames, ms=2200,
    caption="For an even period the two end observations carry half weight, which is what centres the average on a real time point."))

# s3 blocks[4]: exponential smoothing weights, half-life and average age
js = list(range(0, 21))
frames = []
for a in (F(1, 10), F(3, 10), F(1, 2)):
    wts = [a * (1 - a) ** j for j in js]
    hl = log(0.5) / log(float(1 - a))
    age = (1 - a) / a
    assert wts[0] == a and sum(a * (1 - a) ** j for j in range(2000)) > 0.999999
    frames.append(frame("α = %s" % r(a, 1), [wts], "α = %s: half-life %.3f steps, average age %.3f steps. The weight at lag 0 is %s." % (r(a, 1), hl, age, r(a, 1)),
                        marks=[{"x": round(hl, 3), "label": "half-life %.2f" % hl}]))
assert [round(log(0.5) / log(1 - x), 3) for x in (0.1, 0.3, 0.5)] == [6.579, 1.943, 1.0]
assert [round((1 - x) / x, 3) for x in (0.1, 0.3, 0.5)] == [9.0, 2.333, 1.0]
VIS["s3"].append(chart("es-weights", "bar", "Exponential smoothing weights α(1 − α)ʲ for three values of α",
    "Bar chart of the weights on observations j steps back, j from 0 to 20, animated over alpha 0.1, 0.3 and 0.5. Each weight is the previous one times one minus alpha. A marker shows the half-life: 6.58, 1.94 and 1.00 steps.",
    js, [series("weight on yₜ₋ⱼ", frames[0]["series"][0]["y"])], at=4, xlab="j, steps back", ylab="weight", ymin=0, ymax=0.55, frames=frames, ms=2200,
    caption="Small α spreads weight over many past values and is slow to react. Large α puts almost all of it on the latest few. The weights sum to 1 in the limit."))

# s7 blocks[1]: SES tracking a moving level, for four alphas
n = 60
level = np.cumsum(0.3 * g.standard_normal(n)) + 10
y = level + g.standard_normal(n)
frames = []
for a in (0.1, 0.3, 0.5, 0.9):
    S = np.empty(n)
    S[0] = y[0]
    for t_ in range(1, n):
        S[t_] = a * y[t_] + (1 - a) * S[t_ - 1]
        assert abs(S[t_] - (S[t_ - 1] + a * (y[t_] - S[t_ - 1]))) < 1e-12        # error-correction form
    sse = float(((y[1:] - S[:-1]) ** 2).sum())
    frames.append((a, S, sse))
best = min(frames, key=lambda f: f[2])[0]
S_ = lambda f: f[1]
VIS["s7"] = [chart("ses-alpha", "line", "Simple exponential smoothing of one noisy series, for four values of α",
    "Line chart of 60 simulated observations of a slowly moving level plus noise, and the smoothed value, animated over alpha 0.1, 0.3, 0.5 and 0.9. Small alpha gives a smooth, slow line. Large alpha follows the data closely.",
    list(range(1, n + 1)), [series("smoothed Ŝₜ", frames[0][1]), series("data yₜ", y, "aux")], at=1, xlab="t", ylab="value",
    frames=[frame("α = %s" % f[0], [f[1], y], "α = %s: sum of squared one-step errors %.1f." % (f[0], f[2])) for f in frames], ms=2200,
    caption="Each step moves Ŝ by α times the latest error. α = 0.1 barely reacts, α = 0.9 nearly copies the data. Here the one-step errors are smallest at α = %s of these four." % best)]

# s14 blocks[4]: transfer function of a 12-term average vanishes at the seasonal frequencies
H = lambda w, k=12: abs(sin(k * w / 2) / (k * sin(w / 2)))
ws = [pi * i / 240 for i in range(1, 241)]
assert all(H(2 * pi * j / 12) < 1e-12 for j in range(1, 6)) and abs(H(1e-6) - 1) < 1e-6
VIS["s14"] = [chart("transfer-function", "line", "How a 12-term average treats each frequency",
    "Line chart of the absolute gain of a 12 term moving average against frequency from 0 to pi. It is 1 at the lowest frequencies, falls to zero at 2 pi over 12, rises a little, and returns to zero at each multiple of 2 pi over 12 up to 5 pi over 6.",
    ws, [series("|gain| of the 12-term average", [H(w) for w in ws])], at=4, xlab="frequency ω", ylab="gain", ymin=0, ymax=1,
    marks=[{"x": round(2 * pi / 12, 4), "label": "annual cycle 2π/12"}, {"x": round(4 * pi / 12, 4), "label": "4π/12"}],
    caption="Slow movements pass, with a gain near 1. The gain is exactly zero at 2π/12 and at every multiple of it, which are the seasonal frequency and its harmonics. That is why the filter erases a seasonal component of period 12.")]

write("seed/lesson_ts8.json", VIS, "1.11",
      "visuals added (visuals_ts8.py) — a seeded white-noise path against its 5-term average, an animated triangular ACF of moving averages, additive against multiplicative "
      "seasonality, centred filter weights, exponential smoothing weights with half-lives, a seeded SES animation and the 12-term transfer function. "
      "Asserts rho1 = 2/3, 4/5, 11/12 and the triangle, filter weights summing to exactly 1 with 13 and 5 terms, half-lives 6.579, 1.943, 1.0 and average ages 9, 2.333, 1, "
      "the error-correction form of SES at every step, constant additive swing against growing multiplicative swing, and gain zero at 2 pi j/12.")
