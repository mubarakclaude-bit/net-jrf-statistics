#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t11 (forecasting), seed/lesson_ts11.json. Method: docs/VISUALS.md."""
import sys
from math import sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}

# s1 body[4]: forecast decays, error variance rises, for four persistences
ks = list(range(0, 21))
def fvar(ph, k):
    return (1 - ph ** (2 * k)) / (1 - ph * ph)
frames = []
for ph in (F(3, 10), F(1, 2), F(7, 10), F(19, 20)):
    fc = [ph ** k for k in ks]
    vr = [fvar(ph, k) / (1 / (1 - ph * ph)) for k in ks]
    frames.append(frame("φ = %s" % r(ph, 2), [fc, vr], "φ = %s: after 5 steps %.0f%% of today's deviation is left in the forecast and the error variance is %.0f%% of γ₀." % (r(ph, 2), 100 * fc[5], 100 * vr[5])))
assert r(F(1, 2) ** 5, 2) == 0.03 and r(F(19, 20) ** 5, 2) == 0.77
p7 = F(7, 10)
assert [r(p7 ** k, 3) for k in (1, 5, 10)] == [0.7, 0.168, 0.028]
assert [r(fvar(p7, k), 3) for k in (1, 2, 5, 10)] == [1.0, 1.49, 1.905, 1.959] and r(1 / (1 - p7 * p7), 4) == 1.9608
VIS["s1"] = [chart("decay-and-rise", "line", "Forecast fades to the mean while the error variance rises to γ₀",
    "Line chart over horizons 0 to 20, animated over four values of phi. The solid curve is the share of today's deviation still in the forecast, phi to the power k. The dashed curve is the forecast error variance as a share of the process variance, rising from near zero to 1. The more persistent the process, the slower both move.",
    ks, [series("share of today's deviation in the forecast, φᵏ", frames[2]["series"][0]["y"]), series("error variance ÷ γ₀", frames[2]["series"][1]["y"], "alt")], at=2,
    xlab="k, steps ahead", ylab="share", ymin=0, ymax=1.05, frames=frames, ms=2400,
    caption="The two curves are mirror images: what the forecast loses, the error gains. At φ = 0.95 the forecast still holds 77% of the deviation at five steps. At φ = 0.3 it is gone by lag three.")]
assert F(3, 10) ** 3 < F(3, 100)

# s3 blocks[5]: AR(1) forecast with a 95% band, y_t = 2, phi = 0.7, sigma^2 = 1
yt = 2
kk = list(range(0, 16))
fc = [float(p7 ** k * yt) for k in kk]
sd = [sqrt(float(fvar(p7, k))) for k in kk]
up = [f + 1.96 * s for f, s in zip(fc, sd)]
lo = [f - 1.96 * s for f, s in zip(fc, sd)]
g0 = 1 / (1 - p7 * p7)
assert sd[0] == 0 and all(sd[i] < sd[i + 1] for i in range(15)) and sd[15] < sqrt(float(g0))
VIS["s3"] = [chart("ar1-band", "line", "An AR(1) forecast with its 95% band, from yₜ = 2",
    "Line chart of the forecast for horizons 0 to 15 starting at 2 and decaying towards the mean 0, with an upper and lower 95 percent bound that widen and level off near plus and minus 2.7.",
    kk, [series("forecast 0.7ᵏ · 2", fc), series("upper 95% bound", up, "alt"), series("lower 95% bound", lo, "alt")], at=5, xlab="k, steps ahead", ylab="value", hline=[{"y": 0, "label": "mean 0"}],
    caption="The band is zero width at k = 0, widens quickly, and flattens. In the limit it is ±1.96√γ₀ = ±2.74 about the mean, which is all anyone would say with no data at all.")]
assert round(1.96 * sqrt(float(g0)), 2) == 2.74

# s3 blocks[4]: MA(1) is forecastable for one step only
Kk = list(range(1, 7))
th = F(3, 5)
ma_var = [F(1) if k == 1 else 1 + th * th for k in Kk]
ar_var = [fvar(p7, k) for k in Kk]
assert ma_var[0] == 1 and ma_var[1] == F(34, 25) and r(ma_var[1], 2) == 1.36 and all(v == ma_var[1] for v in ma_var[1:])
VIS["s3"].append(chart("ma-vs-ar-error", "bar", "Forecast error variance: an MA(1) is done after two steps, an AR(1) keeps climbing",
    "Bar chart of the forecast error variance for horizons 1 to 6. The MA(1) with theta 0.6 has variance 1 at one step and 1.36 at every later step. The AR(1) with phi 0.7 rises 1, 1.49, 1.73, 1.85, 1.91, 1.93.",
    Kk, [series("MA(1), θ = 0.6", ma_var), series("AR(1), φ = 0.7", ar_var, "alt")], at=4, xlab="k, steps ahead", ylab="error variance", ymin=0, ymax=2.2,
    caption="After q steps an MA(q) has used up everything it knew: the forecast is the mean and the variance is γ₀ = 1.36. The AR(1) approaches its γ₀ = 1.96 gradually."))
assert [r(v, 2) for v in ar_var] == [1.0, 1.49, 1.73, 1.85, 1.91, 1.93]

# s7 blocks[3]: random walk against a stationary AR(1), 95% forecast bands
hs = list(range(0, 31))
last = 2.0
frames = []
for lab, nt, ph in (("stationary AR(1), φ = 0.95", "The forecast decays to the mean 0 and the band levels off at ±1.96√γ₀ = ±6.3.", F(19, 20)), ("random walk", "The forecast stays at the last value and the band widens like ±1.96√k, with no limit.", None)):
    if ph is not None:
        fc = [float(ph ** h * last) for h in hs]
        s = [sqrt(float(fvar(ph, h))) for h in hs]
    else:
        fc = [last] * len(hs)
        s = [sqrt(h) for h in hs]
    frames.append((lab, nt, fc, [f + 1.96 * x for f, x in zip(fc, s)], [f - 1.96 * x for f, x in zip(fc, s)]))
assert round(1.96 * sqrt(float(1 / (1 - F(19, 20) ** 2))), 1) == 6.3 and round(frames[1][3][30] - last, 2) == round(1.96 * sqrt(30), 2)
VIS["s7"] = [chart("fan-compare", "line", "Forecast bands: stationary against a random walk",
    "Line chart of a forecast with 95 percent bounds over 30 steps from a last value of 2, animated between a stationary AR(1) with phi 0.95 and a random walk. The AR(1) forecast decays to 0 and its band levels off near plus and minus 6.3. The random walk's forecast stays at 2 and its band keeps widening to about plus and minus 10.7.",
    hs, [series("forecast", frames[0][2]), series("upper 95% bound", frames[0][3], "alt"), series("lower 95% bound", frames[0][4], "alt")], at=3, xlab="k, steps ahead", ylab="value", ymin=-12, ymax=14,
    frames=[frame(l, [f, u, d], n) for l, n, f, u, d in frames], ms=2800,
    caption="Both bands start at zero width. One has a ceiling, set by the process variance, and the forecast heads for the mean. The other has neither: no mean to return to and no limit to the uncertainty.")]

# s11 blocks[0]: the module as one procedure
VIS["s11"] = [steps("module-order", "A complete analysis, in order",
    "Six steps: check stationarity and difference, identify orders from the ACF and PACF, estimate the coefficients, check the implied autocovariances, confirm ergodicity, then forecast with the weight representation.",
    [("Stationary? Difference if not", "Topics 7.1, 7.5, 7.6.", "unit root test, d = 0, 1 or 2"),
     ("Identify p and q", "Topic 7.2: the ACF stops for an MA, the PACF stops for an AR.", "ACF and PACF of the differenced series"),
     ("Estimate the coefficients", "Topic 7.3: Yule–Walker first, then maximum likelihood.", "R φ = r"),
     ("Compare implied and sample autocovariances", "Topic 7.4.", "γₖ(φ̂) against the sample γₖ"),
     ("Check that one realisation can carry all this", "Topic 7.9: ergodicity.", "γₖ → 0"),
     ("Forecast with its uncertainty", "This topic, using the weights of topic 7.10.", "ŷₜ(k) = μ + Σ(j≥k)ψⱼεₜ₊ₖ₋ⱼ,   variance σ²Σ(j<k)ψⱼ²")],
    at=0, caption="Each earlier topic is a gate. The forecast is only as good as the identification, estimation and stationarity behind it.")]

# s14 blocks[3]: AR(2) forecast function with complex roots oscillates about the mean
a1, a2 = F(3, 10), F(-2, 5)
assert a1 * a1 + 4 * a2 < 0
fy = [F(0), F(2)]                      # y_{t-1} = 0, y_t = 2
for k in range(1, 16):
    fy.append(a1 * fy[-1] + a2 * fy[-2])
fct = [float(x) for x in fy[1:]]       # horizons 0..15
sg = sum(1 for i in range(15) if fct[i] * fct[i + 1] < 0)
assert sg >= 4 and abs(fct[15]) < 0.01 and abs(fct[3]) < abs(fct[1]) * 1.5
VIS["s14"] = [chart("ar2-oscillation", "line", "AR(2) with complex roots: the forecast oscillates about the mean as it damps out",
    "Line chart of the forecast function of an AR(2) with phi 0.3 and minus 0.4, starting from y t equal 2 and y t minus 1 equal 0, over horizons 0 to 15. It alternates above and below zero, %d sign changes, and shrinks to under 0.01 by horizon 15." % sg,
    list(range(16)), [series("ŷₜ(k)", fct)], at=3, xlab="k, steps ahead", ylab="forecast", hline=[{"y": 0, "label": "mean 0"}],
    caption="The forecast crosses the mean %d times in 15 steps, shrinking each time. This is the model's answer, not an error. The damping factor is √0.4 = 0.63 per step." % sg)]
assert round(sqrt(0.4), 2) == 0.63

# s14 blocks[4]: AR(2) weights and error variances at (0.5, 0.3)
w = psi_arma([F(1, 2), F(3, 10)], [], 4)
vv = [sum(x * x for x in w[:k]) for k in range(1, 6)]
g0 = (1 - F(3, 10)) / ((1 + F(3, 10)) * ((1 - F(3, 10)) ** 2 - F(1, 4)))
assert [r(x, 4) for x in w] == [1, 0.5, 0.55, 0.425, 0.3775] and [r(x, 4) for x in vv] == [1, 1.25, 1.5525, 1.7331, 1.8756] and r(g0, 4) == 2.2436
VIS["s14"].append(chart("ar2-weights-variance", "bar", "AR(2) with φ = (0.5, 0.3): the weights and the error variances they build",
    "Bar chart for horizons 1 to 5 of the weights psi k minus 1, 1, 0.5, 0.55, 0.425, 0.3775, and the forecast error variance, 1, 1.25, 1.5525, 1.7331, 1.8756, rising towards gamma zero 2.2436.",
    [1, 2, 3, 4, 5], [series("weight ψₖ₋₁", w), series("error variance σ²Σψⱼ²", vv, "alt")], at=4, xlab="k, steps ahead", ylab="value", ymin=0, ymax=2.6,
    hline=[{"y": round(float(g0), 4), "label": "γ₀ = 2.2436"}],
    caption="Each new variance is the last one plus the square of one more weight. The sum climbs towards γ₀ = 2.2436, the value topic 7.4 gave by another route."))

write("seed/lesson_ts11.json", VIS, "1.12",
      "visuals added (visuals_ts11.py) — an animated forecast decay and error-variance rise over four phi, an AR(1) band, MA(1) against AR(1) error variance, "
      "a stationary against random-walk fan, a six-step module summary, an AR(2) oscillating forecast and the AR(2) weights with error variances. "
      "Asserts 0.7, 0.168, 0.028 and 3% and 77% shares, variances 1, 1.49, 1.905, 1.959 to 1.9608, the band limit 2.74, MA(1) 1.36, AR(2) weights 1, 0.5, 0.55, 0.425, 0.3775 "
      "with variances 1, 1.25, 1.5525, 1.7331, 1.8756 and gamma0 2.2436, and sign changes of the oscillating forecast.")
