#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t7 (heteroscedasticity and GLS), seed/lesson_rg7.json. Method: docs/VISUALS.md."""
import numpy as np
from math import sqrt, pi, exp
from fractions import Fraction as F
from scipy import stats
from visuals_rg_common import *

V = Vis("seed/lesson_rg7.json")

# s2: spread against x as the variance exponent grows
n = 60
x = np.linspace(1, 10, n); z = np.random.default_rng(6).standard_normal(n)
frames = []; allv = []
for g in (0, 0.5, 1, 1.5):
    e = z * (x / 5)**g
    allv += list(e)
    c = np.corrcoef(np.abs(e), x)[0, 1]
    frames.append((g, e, c))
assert min(allv) > -8 and max(allv) < 8
assert frames[0][2] < frames[3][2] and frames[3][2] > 0.5
fr = [frame("sd ∝ xᵞ, γ = %g" % g, [e], "γ = %g: the error sd is proportional to x^%g. Correlation between |error| and x is %.2f; %s." % (g, g, c, "no fan: homoscedastic" if g == 0 else "the fan opens as x grows")) for g, e, c in frames]
V.add("s2", chart("fan-opens", "scatter", "The vertical spread, as it changes with x",
    "Scatter chart of 60 errors against x from 1 to 10 with the same draws throughout. At gamma 0 the band has constant width; as gamma rises to 0.5, 1 and 1.5 the points stay centred on zero but the band opens like a fan to the right.",
    list(x), [series("error uᵢ", frames[0][1])], at=0, xlab="x", ylab="error", ymin=-8, ymax=8, frames=fr, ms=1300,
    caption="Press play. The centre stays at zero in every frame: this is a change in spread only. A fan like this is the signature to look for in a residual plot."))

# s3: OLS vs WLS variance, y = beta x + u, sigma_i^2 = x_i^2
xi = [F(k) for k in range(1, 11)]
Sx2 = sum(v**2 for v in xi); Sx4 = sum(v**4 for v in xi)
v_ols = Sx4 / Sx2**2; v_wls = 1 / sum(v**2 / v**2 for v in xi)
assert Sx2 == 385 and Sx4 == 25333 and v_wls == F(1, 10) and v_ols > v_wls
xg = grid(-1.5, 1.5, 150)
def dn(v):
    return [exp(-t * t / (2 * v)) / sqrt(2 * pi * v) for t in xg]
peak = max(dn(float(v_wls)))
assert peak < 1.4
V.add("s3", chart("ols-vs-wls", "line", "Same unbiased target, a tighter estimator after weighting",
    "Two normal densities centred on the true slope. The weighted least squares density is taller and narrower, with variance 0.100; the OLS density is shorter and wider, with variance %.3f. Setting: y = beta x + u with x from 1 to 10 and error variance equal to x squared." % float(v_ols),
    xg, [series("OLS, variance %.3f" % float(v_ols), dn(float(v_ols))), series("WLS, variance 0.100", dn(float(v_wls)), "alt")], at=1,
    xlab="estimate minus the true slope", ylab="density", ymin=0, ymax=1.4,
    caption="Both are unbiased. OLS is not wrong, only wasteful: it treats a noisy x = 10 observation like a precise x = 1 one. Weighting by 1/σᵢ² cuts the variance from %.3f to 0.100." % float(v_ols)))

# s3 at=2: standard errors in a simulation
rng = np.random.default_rng(15); N = 3000; m = 50
xs = np.sort(np.random.default_rng(1).lognormal(0, 0.6, m)); X = np.column_stack([np.ones(m), xs])
XtXi = np.linalg.inv(X.T @ X); H = XtXi @ X.T
U = rng.standard_normal((N, m)) * (xs**1.0)          # error sd proportional to x
B = U @ H.T; true_sd = B[:, 1].std()
E = U - B @ X.T
s2 = (E**2).sum(1) / (m - 2); se_cl = np.sqrt(s2 * XtXi[1, 1])
assert abs(B[:, 1].mean()) < 0.05                          # unbiased: true slope is 0
lev = np.einsum('ij,ji->i', X, H)                         # leverages h_ii
Hi = (H[1]**2)[None, :] * (E / (1 - lev))**2             # HC3
se_hc = np.sqrt(Hi.sum(1))
cl, hc = se_cl.mean(), se_hc.mean()
assert abs(cl / true_sd - 1) > 0.10 and abs(hc / true_sd - 1) < 0.10, (true_sd, cl, hc)
V.add("s3", chart("three-sds", "bar", "The usual standard error against the truth",
    "Bar chart of three numbers for the slope in a simulation with error standard deviation proportional to x: the true standard deviation of the OLS slope %.3f, the average conventional standard error %.3f and the average robust (sandwich, HC3) standard error %.3f." % (true_sd, cl, hc),
    [1, 2, 3], [series("slope standard error", [true_sd, cl, hc])], at=2, xlabels=["true sd", "conventional", "robust"],
    ylab="standard error of the slope", ymin=0, ymax=round(max(true_sd, cl, hc) * 1.25, 2),
    caption="Over 3,000 simulated samples the conventional formula is %s the truth by %.0f%%; the sandwich estimator is within %.0f%% of it. The slope estimate itself was unbiased throughout." % ("below" if cl < true_sd else "above", 100 * abs(cl / true_sd - 1), 100 * abs(hc / true_sd - 1))))

# s5: BP statistic against its chi-square(2) reference
crit = -2 * np.log(0.05); assert abs(crit - stats.chi2.ppf(0.95, 2)) < 1e-9
LM = 100 * 0.05; assert LM == 5.0 < crit
xc = grid(0, 12, 60)
V.add("s5", chart("chi2-two", "area", "The reference distribution of the LM statistic with two restrictions",
    "Area chart of the chi-square density with 2 degrees of freedom, 0.5 exp(-x/2), with the 5 percent rejection region beyond %.2f shaded. An LM statistic of 5, from n = 100 and an auxiliary R squared of 0.05, falls to the left of it." % crit,
    xc, [series("χ² density, 2 df", [0.5 * exp(-t / 2) for t in xc])], at=1, xlab="LM = n × R² of the auxiliary regression", ylab="density", ymin=0, ymax=0.55,
    shade={"from": round(crit, 3), "to": 12, "label": "5% rejection region"}, marks=[{"x": 5, "label": "LM = 5", "style": "alt"}],
    caption="Multiply n by the auxiliary R² and look at the shaded tail. Here 100 × 0.05 = 5 is inside the unshaded part: no evidence of heteroscedasticity in this auxiliary model."))

V.add("s8", anatomy("gls-anatomy", "The GLS formula, piece by piece",
    "The GLS estimator equals the inverse of X prime omega inverse X, times X prime omega inverse y, with omega inverse labelled as the weights: noisy observations count less. If omega is the identity matrix, the formula reduces to OLS.",
    [("β̂_GLS", "the estimate", "ac"), ("=", None, None), ("(X′Ω⁻¹X)⁻¹", "information, with each row weighted by 1/variance", "ok"),
     ("X′Ω⁻¹y", "the data, weighted the same way", "ok")], at=1,
    caption="Replace Ω by σ²I and the weights cancel, leaving (X′X)⁻¹X′y: OLS is GLS with equal weights."))

V.add("s11", compare("three-responses", "Three responses to heteroscedasticity",
    "Three columns comparing OLS with robust standard errors, weighted least squares with a known variance form, and feasible GLS with an estimated variance form, on what they change, what they need and the main risk.",
    [("OLS + robust SEs", "ok", ["Keeps β̂ from OLS, fixes the standard errors", "Needs no variance model", "Not more efficient than OLS"]),
     ("WLS, known form", "ac", ["Reweights by 1/σᵢ²: BLUE if the form is right", "Needs a defensible variance function", "Wrong weights lose some or all of the gain"]),
     ("FGLS, estimated form", "och", ["Estimates the variance function, then reweights", "Efficient in large samples if the model is right", "Treat estimated weights as an estimate, not the truth"])],
    at=2, caption="With no reliable variance function, start in the left column."))

write("seed/lesson_rg7.json", V.out(), "4.10",
      "visuals added (visuals_rg7.py): an animated fan of errors as the variance exponent grows, OLS against WLS variance (exact 25333/148225 against 1/10), simulated standard errors (3,000 samples, fixed seed), a chi-square(2) rejection region for a Breusch-Pagan statistic, the GLS anatomy and a three-response comparison.")
