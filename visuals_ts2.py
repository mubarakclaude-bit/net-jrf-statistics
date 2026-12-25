#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t2 (ACF and PACF identification), seed/lesson_ts2.json. Method: docs/VISUALS.md."""
import sys
from math import sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}
K = 8

# s1 body[0]: MA(1) windows on the shock sequence overlap only for neighbours
th = F(1, 2)
w = {  # shock weights of y_t, y_{t-1}, y_{t-2} on (e_{t-3}, e_{t-2}, e_{t-1}, e_t)
    "yₜ": [0, 0, -th, 1], "yₜ₋₁": [0, -th, 1, 0], "yₜ₋₂": [-th, 1, 0, 0]}
cov = lambda a, b: sum(F(x) * F(y) for x, y in zip(a, b))
assert cov(w["yₜ"], w["yₜ₋₁"]) == -th                      # gamma_1 / sigma^2 = -theta
assert cov(w["yₜ"], w["yₜ₋₂"]) == 0                        # disjoint windows: gamma_2 = 0
assert cov(w["yₜ"], w["yₜ"]) == 1 + th * th
VIS["s1"] = [chart("ma-windows", "bar", "Which shocks each value is built from, for an MA(1) with θ = 0.5",
    "Bar chart with the four shocks from epsilon t minus 3 to epsilon t on the horizontal axis. Y t uses the last two, y t minus 1 the middle two, y t minus 2 the first two. Y t and y t minus 1 share one shock, y t and y t minus 2 share none.",
    [1, 2, 3, 4], [series("weights in yₜ", w["yₜ"]), series("weights in yₜ₋₁", w["yₜ₋₁"], "alt"), series("weights in yₜ₋₂", w["yₜ₋₂"], "aux")],
    at=0, xlabels=["εₜ₋₃", "εₜ₋₂", "εₜ₋₁", "εₜ"], xlab="shock", ylab="weight in the value", ymin=-1, ymax=1.2,
    caption="yₜ and yₜ₋₁ both use εₜ₋₁, so they are correlated: γ₁ = −θσ². yₜ and yₜ₋₂ have no shock in common, so γ₂ is exactly 0. "
            "That is why an MA(q) ACF stops at lag q.")]

# s3 blocks[0]: ACF and PACF of four models, animated
lags = list(range(1, K + 1))
models = [("AR(1), φ = 0.7", ar_acf([F(7, 10)], K)), ("AR(2), φ = (0.5, 0.3)", ar_acf([F(1, 2), F(3, 10)], K)),
          ("MA(1), θ = 0.5", ma1_acf(F(1, 2), K)), ("ARMA(1,1), φ = 0.6, θ = 0.3", arma11_acf(F(3, 5), F(3, 10), K))]
frames = []
notes = ["The ACF decays as 0.7ᵏ and never reaches zero. The PACF has one stem, then nothing: AR(1).",
         "The ACF decays. The PACF has two stems (0.7143, then 0.3) and stops: AR(2).",
         "The ACF has one stem, −0.4, then nothing. The PACF stays negative and decays: MA(1).",
         "Both decay. Neither cuts off, which is the sign of a mixed model."]
for (lab, rh), nt in zip(models, notes):
    pa = pacf_dl(rh, K)
    frames.append((lab, rh[1:], pa, nt))
a1, a2, m1, mx = frames
assert all(p == 0 for p in a1[2][1:]) and a1[2][0] == F(7, 10) and all(x != 0 for x in a1[1])
assert all(p == 0 for p in a2[2][2:]) and a2[2][1] == F(3, 10) and r(a2[2][0], 4) == 0.7143
assert [r(x, 4) for x in a2[1][:3]] == [0.7143, 0.6571, 0.5429]
assert all(x == 0 for x in m1[1][1:]) and m1[1][0] == F(-2, 5) and all(p != 0 for p in m1[2])
assert [r(p, 4) for p in m1[2][:4]] == [-0.4, -0.1905, -0.0941, -0.0469]      # NB the lesson text prints -0.0952, -0.0488 and says it alternates
assert all(x != 0 for x in mx[1]) and all(p != 0 for p in mx[2])
for k in range(1, 5):        # closed form -(-theta)^k (1-theta^2)/(1-theta^(2(k+1)))
    t = F(1, 2)
    assert m1[2][k - 1] == -t ** k * (1 - t * t) / (1 - t ** (2 * (k + 1)))   # all negative for theta > 0
VIS["s3"] = [chart("acf-pacf-four", "bar", "ACF and PACF of four models: which one stops",
    "Bar chart of the autocorrelation and partial autocorrelation at lags 1 to 8, animated over four models. For AR(1) and AR(2) the PACF stops at lag 1 and 2. For MA(1) the ACF stops at lag 1. For ARMA(1,1) neither stops.",
    lags, [series("ACF", a1[1]), series("PACF", a1[2], "alt")], at=0, xlab="lag", ylab="correlation", ymin=-0.6, ymax=1,
    frames=[frame(l, [ac, pa], n) for l, ac, pa, n in frames], ms=2200,
    caption="Step through the four frames. Find the plot that stops: the ACF stopping gives the MA order, the PACF stopping gives the AR order, and neither stopping means ARMA.")]

# s3 blocks[2]: |rho1| <= 1/2 for any MA(1)
ths = [F(k, 10) for k in range(-30, 31)]
rho1 = lambda t: -t / (1 + t * t)
assert max(abs(rho1(t)) for t in ths) == F(1, 2) and rho1(F(1)) == F(-1, 2) and rho1(F(-1)) == F(1, 2)
assert [r(rho1(t), 4) for t in (F(1, 2), F(7, 10), F(-1, 2))] == [-0.4, -0.4698, 0.4]
VIS["s3"].append(chart("ma1-bound", "line", "An MA(1) cannot have |ρ₁| above 0.5",
    "Line chart of rho one equal to minus theta over one plus theta squared for theta from minus 3 to 3. It is bounded between minus 0.5 and 0.5, touching them at theta equal to 1 and minus 1.",
    ths, [series("ρ₁ = −θ/(1 + θ²)", [rho1(t) for t in ths])], at=2, xlab="θ", ylab="ρ₁", ymin=-0.6, ymax=0.6,
    hline=[{"y": 0.5, "label": "0.5"}, {"y": -0.5, "label": "−0.5"}], marks=[{"x": -1, "label": "θ = −1"}, {"x": 1, "label": "θ = 1"}],
    caption="The curve never leaves the band between −0.5 and 0.5. A sample ρ₁ of 0.7 cannot come from any MA(1)."))

# s3 blocks[5]: significance band 1.96/sqrt(n)
ns = list(range(20, 401, 10))
assert r(1.96 / sqrt(100), 3) == 0.196 and r(1.96 / sqrt(400), 3) == 0.098
VIS["s3"].append(chart("bands", "line", "The ±1.96/√n band narrows with the sample size",
    "Line chart of 1.96 over the square root of n against n from 20 to 400. It falls from about 0.44 at n equal 20 to 0.196 at n equal 100 and 0.098 at n equal 400.",
    ns, [series("1.96/√n", [1.96 / sqrt(n) for n in ns])], at=5, xlab="n, the number of observations", ylab="band half-width", ymin=0,
    marks=[{"x": 100, "label": "n = 100: ±0.196"}, {"x": 400, "label": "n = 400: ±0.098"}],
    caption="Four times the data halves the band. A sample autocorrelation is worth reading only if it leaves the band, and one in twenty lags will do so by chance."))

# s14 blocks[1]: Durbin-Levinson on AR(2) (0.5, 0.3)
rh = ar_acf([F(1, 2), F(3, 10)], 2)
p11 = rh[1]
p22 = (rh[2] - p11 * rh[1]) / (1 - p11 * rh[1])
p21 = p11 - p22 * p11
assert (r(rh[1], 4), r(rh[2], 4), r(p11, 4), p22, p21) == (0.7143, 0.6571, 0.7143, F(3, 10), F(1, 2))
assert pacf_dl(rh, 2) == [p11, p22]
VIS["s14"] = [steps("durbin-levinson", "Durbin–Levinson on an AR(2) with φ = (0.5, 0.3)",
    "Three steps: the first partial autocorrelation equals rho one, 0.7143; the second is 0.3 from the recursion; the first coefficient is then updated to 0.5. The two final coefficients are the true AR(2) coefficients.",
    [("Start from the autocorrelations", "These come from the AR(2) formulas ρ₁ = φ₁/(1 − φ₂) and ρ₂ = φ₁ρ₁ + φ₂.", "ρ₁ = 0.5/0.7 = 0.7143,   ρ₂ = 0.5(0.7143) + 0.3 = 0.6571"),
     ("Order 1", "With one lag the regression coefficient is the correlation.", "φ₁₁ = ρ₁ = 0.7143"),
     ("Order 2: the new last coefficient", "Subtract what lag 1 already explains, divide by what it leaves.", "φ₂₂ = (ρ₂ − φ₁₁ρ₁)/(1 − φ₁₁ρ₁) = (0.6571 − 0.5102)/(1 − 0.5102) = 0.3000"),
     ("Order 2: update the old coefficient", "Use the recursion for φ₂₁.", "φ₂₁ = φ₁₁ − φ₂₂φ₁₁ = 0.7143 − 0.3(0.7143) = 0.5000"),
     ("Read the result", "At the cut-off lag the last PACF value is the last coefficient.", "(φ₂₁, φ₂₂) = (0.5, 0.3) = (φ₁, φ₂)")],
    at=1, caption="Each order reuses the one before, so the whole PACF comes from one pass. For an AR(2) the second step returns φ₂ exactly.")]

write("seed/lesson_ts2.json", VIS, "1.10",
      "visuals added (visuals_ts2.py) — MA(1) shock windows, an animated ACF and PACF of four models, the |rho1| <= 0.5 curve, the 1.96/sqrt(n) band and a "
      "Durbin–Levinson worked step list. Exact asserts: gamma1 = -theta, gamma2 = 0 for the windows; PACF cut-offs and the MA(1) closed form "
      "-0.4, -0.1905, -0.0941, -0.0469 (all negative); rho = 0.7143, 0.6571, 0.5429 and PACF 0.7143, 0.3 for (0.5, 0.3); max |rho1| = 1/2 at theta = +-1; bands 0.196 and 0.098.")
