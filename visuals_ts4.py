#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t4 (autocovariance of AR processes), seed/lesson_ts4.json. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}

# s1 body[1]: amplification 1/(1 - phi^2)
amp = lambda p: 1 / (1 - p * p)
phis = [F(k, 100) for k in range(0, 98)]
assert [r(amp(F(p)), 4) for p in ("1/2", "4/5", "19/20")] == [1.3333, 2.7778, 10.2564]
assert amp(F(-7, 10)) == amp(F(7, 10))
VIS["s1"] = [chart("amplification", "line", "How much more variable than its shocks: 1/(1 − φ²)",
    "Line chart of one over one minus phi squared for phi from 0 to 0.97. It is 1.33 at phi 0.5, 2.78 at 0.8 and 10.26 at 0.95, and climbs steeply as phi approaches 1.",
    phis, [series("variance ÷ σ² = 1/(1 − φ²)", [amp(p) for p in phis])], at=1, xlab="|φ|", ylab="variance as a multiple of σ²", ymin=0, ymax=18,
    marks=[{"x": 0.5, "label": "1.33"}, {"x": 0.8, "label": "2.78"}, {"x": 0.95, "label": "10.26"}],
    caption="The curve is flat near zero and then turns sharply upward. Between φ = 0.8 and φ = 0.95 the factor goes from under 3 to over 10. The sign of φ does not appear.")]

# s1 body[2]: sign changes the pattern, not the variance
K = 8
a, b = ar_acf([F(7, 10)], K)[1:], ar_acf([F(-7, 10)], K)[1:]
assert [abs(x) for x in a] == [abs(x) for x in b] and all(b[i] * b[i + 1] < 0 for i in range(K - 1)) and all(x > 0 for x in a)
VIS["s1"].append(chart("sign-shape", "bar", "φ = 0.7 and φ = −0.7: same size of ACF, different sign pattern",
    "Bar chart of the autocorrelations at lags 1 to 8 for phi equal 0.7 and for phi equal minus 0.7. The magnitudes are identical, 0.7 to the power k. The first series is all positive and the second alternates in sign.",
    list(range(1, K + 1)), [series("φ = 0.7", a), series("φ = −0.7", b, "alt")], at=2, xlab="lag", ylab="ρₖ", ymin=-0.8, ymax=0.8,
    caption="The two sets of bars have the same heights, so the same variance 1/(1 − 0.49) = 1.96σ². The sign of φ only decides whether the bars alternate."))

# s14 blocks[3]: the AR(2) variance formula, factored
p1, p2 = F(1, 2), F(3, 10)
g0 = (1 - p2) / ((1 + p2) * ((1 - p2) ** 2 - p1 ** 2))
fac = [(1 + p2), (1 - p2 - p1), (1 - p2 + p1)]
assert g0 == (1 - p2) / (fac[0] * fac[1] * fac[2]) and r(g0, 4) == 2.2436 and r(fac[0] * fac[1] * fac[2], 3) == 0.312
assert (1 - p2) == F(7, 10) and fac == [F(13, 10), F(1, 5), F(6, 5)]
VIS["s14"] = [anatomy("ar2-variance", "The AR(2) variance, with each factor of the denominator tied to a stationarity condition",
    "The formula gamma zero equals sigma squared times one minus phi two, over the product of one plus phi two, one minus phi two minus phi one, and one minus phi two plus phi one. At phi equal 0.5 and 0.3 the factors are 1.3, 0.2 and 1.2 and the variance is 2.2436.",
    [("γ₀", "2.2436σ² at φ = (0.5, 0.3)", "dim"), ("=", None, None), ("σ²(1 − φ₂)", "numerator: 0.7", "ac"), ("/", None, None),
     ("(1 + φ₂)", "positive iff |φ₂| < 1: here 1.3", "ok"), ("(1 − φ₂ − φ₁)", "positive iff φ₁ + φ₂ < 1: here 0.2", "ok"), ("(1 − φ₂ + φ₁)", "positive iff φ₂ − φ₁ < 1: here 1.2", "ok")],
    at=3, caption="The variance is positive exactly when all three factors are. At (0.5, 0.3) the middle factor, 0.2, is the small one: the pair is close to the edge φ₁ + φ₂ = 1, which is why the variance is high.")]

# s7 blocks[1]: three regimes of the AR(2) ACF
K = 15
regs = [("two real roots, φ = (0.5, 0.3)", (F(1, 2), F(3, 10))), ("a repeated root, φ = (0.8, −0.16)", (F(4, 5), F(-4, 25))), ("complex roots, φ = (0.3, −0.7)", (F(3, 10), F(-7, 10)))]
acfs = [ar_acf(list(p), K) for _, p in regs]
d = [p[0] ** 2 + 4 * p[1] for _, p in regs]
assert d[0] > 0 and d[1] == 0 and d[2] < 0
assert all(x > 0 for x in acfs[0]) and all(x > 0 for x in acfs[1])
sc = sum(1 for i in range(K) if acfs[2][i] * acfs[2][i + 1] < 0)
assert sc >= 3
notes = ["Two real roots: a smooth decay.", "A repeated root: still a smooth, positive decay.", "Complex roots: a damped sine wave that crosses zero %d times in 15 lags." % sc]
VIS["s7"] = [chart("three-regimes", "line", "The AR(2) ACF in its three regimes",
    "Line chart of the autocorrelation at lags 0 to 15, animated over three AR(2) processes. With real roots and with a repeated root it decays smoothly and stays positive. With complex roots it oscillates around zero, crossing it several times, while it dies out.",
    list(range(K + 1)), [series("ρₖ", acfs[0])], at=1, xlab="lag k", ylab="ρₖ", ymin=-0.8, ymax=1,
    frames=[frame(l, [ac], n) for (l, _), ac, n in zip(regs, acfs, notes)], ms=2200, hline=[{"y": 0, "label": "0"}],
    caption="All three have a PACF that cuts off at lag 2. An oscillating ACF comes from the roots, not from an MA component.")]

# s11 blocks[3]: forecast error variance rises to gamma_0 (AR(1), phi = 0.7)
ph = F(7, 10)
g0 = 1 / (1 - ph * ph)
ks = list(range(1, 16))
mse = [(1 - ph ** (2 * k)) / (1 - ph * ph) for k in ks]
assert mse[0] == 1 and r(mse[1], 2) == 1.49 and all(mse[i] < mse[i + 1] < g0 for i in range(len(ks) - 1)) and r(g0, 4) == 1.9608
VIS["s11"] = [chart("mse-to-gamma0", "line", "The k-step forecast error variance rises to γ₀",
    "Line chart of the forecast error variance of an AR(1) with phi 0.7 and sigma squared 1, for horizons 1 to 15. It starts at 1, is 1.49 at two steps, and rises towards a dashed line at gamma zero, 1.9608.",
    ks, [series("error variance of the k-step forecast", mse), series("γ₀ = 1.9608", [g0] * len(ks), "alt")], at=3, xlab="k, the forecast horizon", ylab="variance", ymin=0, ymax=2.2,
    caption="At k = 1 the error is the unpredictable shock, σ² = 1. By k = 10 the forecast knows no more than the mean does, and the error variance has reached the process variance.")]

write("seed/lesson_ts4.json", VIS, "1.1",
      "visuals added (visuals_ts4.py) — the variance amplification curve 1/(1 - phi^2), the sign pattern at phi = +-0.7, the factored AR(2) variance, "
      "an animated ACF over the three AR(2) root regimes and the forecast error variance rising to gamma0. Asserts 1.3333, 2.7778, 10.2564, identical |rho| at +-0.7, "
      "alternating signs, the three factors 1.3, 0.2, 1.2 giving 2.2436, the discriminant signs and sign changes of each regime, and the error variances 1 and 1.49 with the limit 1.9608.")
