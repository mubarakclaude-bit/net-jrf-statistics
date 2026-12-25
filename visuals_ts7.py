#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t7 (spectral density, periodogram), seed/lesson_ts7.json. Fixed seeds throughout. Method: docs/VISUALS.md."""
import sys
from math import pi, sqrt, cos
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}
g = np.random.default_rng(20261129)
f0 = 1 / (2 * pi)

def pgram(y):
    """I(w_j) = |sum y_t e^{-i w_j t}|^2 / (2 pi n) at Fourier frequencies j = 1..n/2 - 1 (rows of y are series)."""
    n = y.shape[-1]
    z = np.fft.rfft(y, axis=-1)
    return (np.abs(z) ** 2 / (2 * pi * n))[..., 1:n // 2]

# s1 body[1]: a weak 12-period cycle in noise, seen in the ACF and in the periodogram
n = 240
t = np.arange(n)
y = 0.8 * np.cos(2 * pi * t / 12 + 0.7) + g.standard_normal(n)
yc = y - y.mean()
acf = np.array([(yc[:n - k] * yc[k:]).sum() / (yc * yc).sum() for k in range(0, 37)])
I = pgram(y)
j = np.arange(1, n // 2)
assert j[np.argmax(I)] == 20                                      # 240/12 = 20: omega = 2 pi/12
assert I.max() > 3 * np.sort(I)[-2]
assert acf[12] > 0 and acf[24] > 0 and acf[36] > 0 and acf[6] < 0 and acf[18] < 0
assert max(abs(acf[1:37])) < 0.7
VIS["s1"] = [
  chart("cycle-acf", "bar", "The ACF of a series with a weak 12-period cycle: bumps at 12, 24, 36",
    "Bar chart of the sample autocorrelation at lags 1 to 36 for one simulated series of 240 observations with a cycle of period 12 buried in noise. Lags 12, 24 and 36 are positive, with lag 6 and 18 negative, but the pattern is hard to see.",
    list(range(1, 37)), [series("sample ACF", acf[1:])], at=1, xlab="lag", ylab="autocorrelation", ymin=-0.6, ymax=0.8,
    caption="The cycle is there, spread over many lags, each bump small. It is easy to dismiss."),
  chart("cycle-periodogram", "line", "The periodogram of the same series: one peak at ω = 2π/12",
    "Line chart of the periodogram of the same series against frequency from 0 to pi. A single tall peak sits at omega equal to 2 pi over 12, about 0.524. Everywhere else the ordinates are small.",
    [2 * pi * k / n for k in j], [series("periodogram", I)], at=1, xlab="frequency ω", ylab="periodogram", ymin=0,
    marks=[{"x": round(2 * pi / 12, 4), "label": "2π/12 ≈ 0.524"}],
    caption="The same information, gathered in one place. The peak is %.1f times the next largest ordinate." % (I.max() / np.sort(I)[-2]))]

# s3 blocks[4]: MA(1), theta = 0.7, minus against plus convention
th = 0.7
w = [k * pi / 40 for k in range(41)]
minus = [(1 + th * th - 2 * th * cos(x)) / (2 * pi) for x in w]
plus = [(1 + th * th + 2 * th * cos(x)) / (2 * pi) for x in w]
assert round(2 * pi * minus[0], 2) == 0.09 and round(2 * pi * minus[-1], 2) == 2.89 and round(2 * pi * plus[0], 2) == 2.89
assert abs(sum(minus[i] + minus[i + 1] for i in range(40)) * (pi / 40) / 2 * 2 - 1.49) < 1e-6      # area over (-pi, pi) = gamma0
VIS["s3"] = [chart("ma1-conventions", "line", "The MA(1) spectrum, θ = 0.7: the two sign conventions mirror each other",
    "Line chart of the MA(1) spectral density for theta 0.7 from omega 0 to pi. With the minus convention it is 0.014 at 0 and rises to 0.460 at pi. With the plus convention it starts at 0.460 and falls to 0.014.",
    w, [series("minus convention: yₜ = εₜ − θεₜ₋₁", minus), series("plus convention: yₜ = εₜ + θεₜ₋₁", plus, "alt")], at=4, xlab="frequency ω", ylab="f(ω)", ymin=0,
    caption="Same θ, same process shape, opposite picture. Under the minus convention a positive θ takes variance away from low frequencies. The answer key fixes the minus convention, so check which one a question uses.")]
assert round(minus[0], 3) == 0.014 and round(minus[-1], 3) == 0.460

# s7 blocks[1]: the periodogram ordinate at omega = pi/2 does not settle as n grows (white noise, sigma^2 = 1)
reps = 2000
ns = [64, 256, 1024, 4096, 16384]
mean, sd = [], []
for nn in ns:
    vals = []
    for _ in range(reps // 250):
        yy = g.standard_normal((250, nn))
        re = yy[:, 0::4].sum(1) - yy[:, 2::4].sum(1)
        im = yy[:, 1::4].sum(1) - yy[:, 3::4].sum(1)
        vals.append((re * re + im * im) / (2 * pi * nn))
    v = np.concatenate(vals)
    mean.append(float(v.mean()))
    sd.append(float(v.std()))
assert all(abs(m - f0) < 0.012 for m in mean) and all(0.13 < s < 0.19 for s in sd)
VIS["s7"] = [chart("inconsistent", "bar", "Periodogram at ω = π/2 for white noise: the mean is right, the spread does not shrink",
    "Bar chart for sample sizes 64, 256, 1024, 4096 and 16384 of the mean and the standard deviation of the periodogram ordinate at one frequency over 2000 simulated series. The mean stays near 0.159 and the standard deviation stays near 0.16 at every n.",
    [1, 2, 3, 4, 5], [series("mean of I(ω)", mean), series("standard deviation of I(ω)", sd, "alt")], at=1, xlabels=[str(x) for x in ns], xlab="n", ylab="value",
    hline=[{"y": round(f0, 4), "label": "true f = 0.1592"}], ymin=0, ymax=0.25,
    caption="A 256-fold increase in n leaves the standard deviation where it was. Both sets of bars sit on the true density: unbiased, but not consistent.")]

# s7 blocks[3]: smoothing m ordinates cuts the sd by sqrt(m)
nn, reps = 4096, 800
yy = g.standard_normal((reps, nn))
Iy = pgram(yy)                                                    # columns j = 1..2047
j0 = 1024 - 1                                                     # index of j = 1024, omega = pi/2
ms = [1, 5, 21, 81]
meas, pred = [], []
for m in ms:
    h = (m - 1) // 2
    sm = Iy[:, j0 - h: j0 + h + 1].mean(1)
    meas.append(float(sm.std()))
    pred.append(f0 / sqrt(m))
assert all(abs(a / b - 1) < 0.15 for a, b in zip(meas, pred))
VIS["s7"].append(chart("smoothing", "bar", "Averaging m neighbouring ordinates: the sd falls like 1/√m",
    "Bar chart for m equal 1, 5, 21 and 81 of the measured standard deviation of the smoothed periodogram and the prediction f over square root of m. They agree closely: about 0.16, 0.07, 0.035 and 0.018.",
    [1, 2, 3, 4], [series("measured sd", meas), series("prediction f/√m", pred, "alt")], at=3, xlabels=["m = %d" % m for m in ms], xlab="ordinates averaged", ylab="standard deviation",
    caption="Each increase in m by a factor of about four roughly halves the bar. That is the repair: smooth, and let m grow with n more slowly than n. The price is bias at sharp peaks."))

# s7 blocks[5]: cumulative periodogram, white noise against AR(1) phi = 0.8
nn = 256
e = g.standard_normal(nn + 200)
ar = np.zeros(nn + 200)
for i in range(1, nn + 200):
    ar[i] = 0.8 * ar[i - 1] + e[i]
ar = ar[200:]
wn = g.standard_normal(nn)
def cum(y):
    p = pgram(y)
    c = np.cumsum(p) / p.sum()
    return c
cw, ca = cum(wn), cum(ar)
m = len(cw)
lin = np.arange(1, m + 1) / m
dw, da = float(np.abs(cw - lin).max()), float(np.abs(ca - lin).max())
bound = 1.36 / sqrt(m)
assert dw < bound < da
VIS["s7"].append(chart("cumulative-periodogram", "line", "The cumulative periodogram: white noise hugs the line, an AR(1) bows away",
    "Line chart of the normalised cumulative periodogram against frequency fraction, for simulated white noise and for an AR(1) with phi 0.8, each with 256 observations, together with the straight diagonal expected under white noise. The white noise stays within %.2f of the diagonal. The AR(1) departs by %.2f, more than the bound %.2f." % (dw, da, bound),
    [float(x) for x in lin], [series("white noise", cw), series("AR(1), φ = 0.8", ca, "alt"), series("straight line: flat spectrum", lin, "aux")], at=5, xlab="fraction of the frequency range 0 to π", ylab="cumulative share of the periodogram", ymin=0, ymax=1,
    caption="Largest gap from the line: %.2f for white noise, %.2f for the AR(1). The test bound is about ±%.2f. The AR(1) piles its variance at low frequencies, so its curve starts steeply." % (dw, da, bound)))

u = np.linspace(0, 1, 41)
bart = 1 - u
hann = (1 + np.cos(np.pi * u)) / 2
parz = np.where(u <= .5, 1 - 6 * u**2 + 6 * u**3, 2 * (1 - u)**3)
assert bart[0] == hann[0] == parz[0] == 1 and max(bart[-1], hann[-1], parz[-1]) < 1e-12 and abs(bart[20] - .5) < 1e-9 and abs(hann[20] - .5) < 1e-9 and abs(parz[20] - .25) < 1e-9
VIS["s14"] = [chart("lag-windows", "line", "The three lag windows: how much weight each lag keeps",
    "Weight against lag divided by the cut-off M. All three windows start at 1 and end at 0. Bartlett falls in a straight line, Tukey-Hanning as a raised cosine, and Parzen falls fastest: halfway they stand at 0.5, 0.5 and 0.25.",
    [round(float(v), 4) for v in u], [series("Bartlett", bart), series("Tukey–Hanning", hann, "alt"), series("Parzen", parz, "aux")],
    at=3, xlab="lag k / cut-off M", ylab="weight on γ̂ₖ", ymin=0, ymax=1,
    caption="Each window trusts the short lags and removes the long ones. Halfway to the cut-off Parzen keeps 0.25 of the weight and the other two keep 0.5, so at the same M Parzen smooths the most.")]

write("seed/lesson_ts7.json", VIS, "1.10",
      "visuals added (visuals_ts7.py) — a seeded 12-period cycle in noise as an ACF and as a periodogram, the MA(1) spectrum under both sign conventions, "
      "the periodogram's non-shrinking spread, the 1/sqrt(m) smoothing, and the cumulative periodogram. All simulations use a fixed numpy seed. "
      "Asserts the periodogram peak at j = 20 (omega = 2 pi/12), 0.09 and 2.89 for the MA(1) density x 2 pi, area 1.49, mean near 1/(2 pi) and sd in 0.13-0.19 for each n, "
      "measured within 15% of f/sqrt(m), and white noise inside the 1.36/sqrt(m) bound with the AR(1) outside.")
