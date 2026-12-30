#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t14 (errors in variables), seed/lesson_rg14.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg14.json")

# s1: the naive line flattens as the noise in the regressor grows. Var(X) = 9, beta = 2, n = 120
rng = np.random.default_rng(14); n = 120
Xt = 3 * rng.standard_normal(n); u = 2 * rng.standard_normal(n); vv = rng.standard_normal(n)
Y = 2 * Xt + u
def slope(w, y):
    wc = w - w.mean(); return (wc @ (y - y.mean())) / (wc @ wc)
frames = []; allp = list(Y)
for sd in (0, 1.5, 3, 6):
    W = Xt + sd * vv; b = slope(W, Y); lam = 9 / (9 + sd * sd)
    assert abs(b - 2 * lam) < 0.3, (sd, b, 2 * lam)
    fit = Y.mean() + b * (Xt - Xt.mean()); allp += list(fit)
    frames.append((sd, b, lam, fit))
assert frames[0][1] > frames[1][1] > frames[2][1] > frames[3][1] > 0
fr = [frame("noise sd = %g" % sd, [Y, fit], "Noise sd %g: reliability λ = 9/(9 + %g) = %.2f, so the naive slope should be about 2λ = %.2f; in this sample it is %.2f." % (sd, sd * sd, lam, 2 * lam, b)) for sd, b, lam, fit in frames]
V.add("s1", chart("flattening-line", "scatter", "More noise in the regressor, a flatter fitted line",
    "Scatter chart of 120 outcomes against the true regressor X, with the line fitted to the noisy measurement W = X + noise drawn through the same axes. With no noise the fitted points follow a slope of %.2f; as the noise sd grows to 1.5, 3 and 6 they flatten to fitted slopes of %.2f, %.2f and %.2f." % tuple(f[1] for f in frames),
    list(Xt), [series("observed Y", Y), series("line fitted on the noisy W", frames[0][3], "alt")], at=1, xlab="true X", ylab="Y",
    ymin=float(np.floor(min(allp)) - 1), ymax=float(np.ceil(max(allp)) + 1), frames=fr, ms=1400,
    caption="Press play. The cloud of Y against the true X never moves. The dashed line, fitted on the noisy measure, tilts toward the horizontal: that is attenuation, not extra uncertainty."))

# s2: naive slope against the error variance (Var X = 16, beta = 3)
vs = grid(0, 48, 48)
naive = [3 * 16 / (16 + t) for t in vs]
assert 3 * F(16) / (16 + 16) == F(3, 2)
V.add("s2", chart("attenuation-curve", "line", "The naive slope shrinks as the error variance grows",
    "Line chart of the probability limit of the naive slope against the measurement-error variance, for a true slope of 3 and Var(X) = 16. It starts at 3, passes 1.5 when the error variance equals 16, and keeps falling toward zero but never reaches it.",
    vs, [series("naive slope = β·λ", naive)], at=3, xlab="Var(v), the measurement-error variance", ylab="plim of the naive slope", ymin=0, ymax=3.2,
    hline=[{"y": 3, "label": "true β = 3"}], marks=[{"x": 16, "label": "Var(v) = Var(X): λ = 1/2"}],
    caption="λ = Var(X)/(Var(X) + Var(v)) is the share of the observed variance that is signal. When noise matches signal, half the slope is lost."))

# s6 at=1: simulation, errors in X vs errors in Y. beta = 2, Var X = 9, noise variance 9
rng = np.random.default_rng(5); R_, m = 600, 100
Xs = 3 * rng.standard_normal((R_, m)); us = 2 * rng.standard_normal((R_, m)); ev = 3 * rng.standard_normal((R_, m)); ee = 3 * rng.standard_normal((R_, m))
Ys = 2 * Xs + us
def msl(Wm, Ym):
    Wc = Wm - Wm.mean(1, keepdims=True); Yc = Ym - Ym.mean(1, keepdims=True)
    return ((Wc * Yc).sum(1) / (Wc * Wc).sum(1))
s_clean, s_x, s_y = msl(Xs, Ys), msl(Xs + ev, Ys), msl(Xs, Ys + ee)
assert abs(s_clean.mean() - 2) < 0.05 and abs(s_y.mean() - 2) < 0.08 and abs(s_x.mean() - 1) < 0.08
assert s_y.std() > s_clean.std()
V.add("s6", chart("where-the-error-sits", "bar", "Noise in X attenuates the slope; noise in Y only blurs it",
    "Bar chart of the average slope over 600 simulated samples of 100 observations with a true slope of 2: %.2f with no measurement error, %.2f with noise in the outcome Y and %.2f with equally large noise in the regressor X, where the theory gives 1.0." % (s_clean.mean(), s_y.mean(), s_x.mean()),
    [1, 2, 3, 4], [series("average slope", [2, s_clean.mean(), s_y.mean(), s_x.mean()])], at=1, xlabels=["true β", "no error", "error in Y", "error in X"], ylab="average estimated slope", ymin=0, ymax=2.5,
    caption="Noise in Y is absorbed by the residual: the slope stays on 2, with a larger spread (sd %.2f against %.2f). Noise in X of the same size halves the slope." % (s_y.std(), s_clean.std())),
 compare("error-in-X-vs-Y", "Where the measurement error sits changes the answer",
    "Two columns comparing classical error in the regressor and classical error in the outcome on what happens to the slope, the residual variance and the fix.",
    [("Error in X (W = X + v)", "bad", ["Slope shrinks to λβ, toward zero", "Bias does not fade as n grows", "Fix: an instrument for X, or a known reliability"]),
     ("Error in Y (Y* = Y + e)", "ok", ["Slope stays unbiased: Cov(X, Y*) = Cov(X, Y)", "Residual variance rises: wider intervals", "Fix: usually none needed for the slope"])],
    at=2, caption="Ask first which variable is measured with error. The rest follows."))

# s7 at=1: classical against Berkson
rng = np.random.default_rng(77); R2, m2 = 600, 100
Xc = 3 * rng.standard_normal((R2, m2)); vc = 3 * rng.standard_normal((R2, m2)); u2 = 2 * rng.standard_normal((R2, m2))
sc = msl(Xc + vc, 2 * Xc + u2)                               # classical: W = X + v
Wb = 3 * rng.standard_normal((R2, m2)); Xb = Wb + vc          # Berkson: X = W + v
sb = msl(Wb, 2 * Xb + u2)
assert abs(sc.mean() - 1.0) < 0.08 and abs(sb.mean() - 2) < 0.08
V.add("s7", compare("classical-vs-berkson", "Classical and Berkson error are different structures",
    "Two columns. Classical error: the observed measure is the truth plus noise, W = X + v, and the naive slope averages %.2f in a simulation with true slope 2. Berkson error: the truth is the assigned value plus noise, X = W + v, and the naive slope averages %.2f." % (sc.mean(), sb.mean()),
    [("Classical: W = X + v", "bad", ["Noise sits in the regressor you observe", "W and v are correlated, so W is correlated with the error", "Simulated slope: %.2f (theory 1.00)" % sc.mean()]),
     ("Berkson: X = W + v", "ok", ["The observed W is the assigned value; noise sits in the truth", "W is unrelated to v and so to the error", "Simulated slope: %.2f (theory 2.00)" % sb.mean()])],
    at=1, caption="Same size of noise, opposite effect on the slope. Do not move a formula from one setting to the other."))

# s13 at=1: attenuation toward zero from either side (Var X = 9)
vg = grid(0, 27, 27)
V.add("s13", chart("toward-zero", "line", "Attenuation is toward zero, from either side",
    "Line chart of the naive slope against the measurement-error variance for a true slope of 2 and one of minus 2, with Var(X) = 9. The positive slope falls from 2 toward 0; the negative slope rises from minus 2 toward 0.",
    vg, [series("true β = 2", [2 * 9 / (9 + t) for t in vg]), series("true β = −2", [-2 * 9 / (9 + t) for t in vg], "alt")], at=1,
    xlab="Var(v)", ylab="plim of the naive slope", ymin=-2.2, ymax=2.2, hline=[{"y": 0, "label": "0"}],
    caption="The naive slope keeps the sign of the true slope and loses size. A slope near zero in the data may be a larger one, shrunk."))

write("seed/lesson_rg14.json", V.out(), "1.10",
      "visuals added (visuals_rg14.py): an animated naive line flattening as the regressor's noise grows (n = 120, fixed seed), the attenuation curve beta*lambda (lambda = 1/2 at Var(v) = Var(X)), a 600-sample simulation of error in X against error in Y, a comparison of the two, a classical against Berkson card and attenuation from both signs. Asserts sample slopes within 0.3 of 2*lambda and simulated averages within 0.08 of theory.")
