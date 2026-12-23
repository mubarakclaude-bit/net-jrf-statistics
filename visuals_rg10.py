#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t10 (2SLS), seed/lesson_rg10.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg10.json")

# simulated data: ability a raises schooling X and earnings Y; instrument Z moves X only
rng = np.random.default_rng(10); n = 200
Z = rng.standard_normal(n); a = rng.standard_normal(n); v = rng.standard_normal(n); e = rng.standard_normal(n)
X = 0.8 * Z + a + v; Y = 1 + 2 * X + 1.5 * a + e
A = np.column_stack([np.ones(n), Z]); Xh = A @ np.linalg.lstsq(A, X, rcond=None)[0]
assert abs(np.corrcoef(Xh, a)[0, 1]) < abs(np.corrcoef(X, a)[0, 1]) and abs(np.corrcoef(Xh, a)[0, 1]) < 0.15
assert abs(np.corrcoef(Xh, X - Xh)[0, 1]) < 1e-9                      # fitted part ⟂ leftover
def ols(xv, yv):
    B = np.column_stack([np.ones(len(xv)), xv]); return np.linalg.lstsq(B, yv, rcond=None)[0]
b_ols, b_2sls = ols(X, Y)[1], ols(Xh, Y)[1]
assert b_ols > 2.4 and abs(b_2sls - 2) < 0.4, (b_ols, b_2sls)
sel = slice(0, 60)
V.add("s1", chart("first-stage-split", "scatter", "The first stage keeps the part of X that the instrument explains",
    "Scatter chart against the instrument Z for 60 observations: the observed regressor X, widely scattered, and the first-stage fitted values, which lie exactly on a straight line. In the full sample of 200 the correlation of X with unobserved ability is %.2f and that of the fitted values is %.2f." % (np.corrcoef(X, a)[0, 1], np.corrcoef(Xh, a)[0, 1]),
    list(Z[sel]), [series("observed X", X[sel]), series("fitted X̂ (first stage)", Xh[sel], "alt")], at=1, xlab="instrument Z", ylab="schooling X",
    caption="The solid dots carry ability; the dashed dots are the part of X that Z can explain, and they do not. Regressing Y on X̂ instead of X gives %.2f in this sample (truth 2) where OLS on X gives %.2f." % (b_2sls, b_ols)))

V.add("s2", compare("X-and-Z", "What goes in X, and what goes in Z",
    "Two columns for Y = b0 + b1 X + b2 W + u, with X endogenous, W exogenous and Z1, Z2 excluded instruments. The structural regressors are a constant, X and W. The instrument matrix is a constant, W, Z1 and Z2: the included exogenous variables appear in both.",
    [("Structural regressors X", "ac", ["constant", "X: endogenous, replaced by its fitted value", "W: exogenous, stays as it is"]),
     ("Instrument matrix Z", "ok", ["constant: instruments itself", "W: instruments itself", "Z₁, Z₂: the excluded instruments"])],
    at=2, caption="W is in both. Dropping it from Z, because it is not an excluded instrument, is the common slip."))

V.add("s6", anatomy("2sls-anatomy", "The 2SLS formula as project, then regress",
    "The estimator equals the inverse of X prime P Z X, times X prime P Z Y, where P Z is the projection onto the instrument space: the first stage replaces X by P Z X, and the second regresses Y on it.",
    [("β̂_2SLS", "the estimate", "ac"), ("=", None, None), ("(X′P_Z X)⁻¹", "second stage: cross-products of the fitted regressors", "ok"),
     ("X′P_Z Y", "the same, with the outcome", "ok")], at=0,
    caption="P_Z is symmetric and idempotent, so X′P_Z X = (P_Z X)′(P_Z X): regressing Y on the fitted values and this formula agree."))

# s6 at=2: naive and correct standard errors
Bm = np.column_stack([np.ones(n), Xh]); bh = np.linalg.lstsq(Bm, Y, rcond=None)[0]
naive_s2 = ((Y - Bm @ bh)**2).sum() / (n - 2)
Bx = np.column_stack([np.ones(n), X])
true_s2 = ((Y - Bx @ bh)**2).sum() / (n - 2)
se_naive = np.sqrt(naive_s2 * np.linalg.inv(Bm.T @ Bm)[1, 1]); se_ok = np.sqrt(true_s2 * np.linalg.inv(Bm.T @ Bm)[1, 1])
assert se_naive > se_ok * 1.1
V.add("s6", chart("se-naive-vs-correct", "bar", "The second-stage regression reports the wrong standard error",
    "Bar chart of two standard errors for the same 2SLS slope in a sample of 200: the one printed by the second-stage OLS regression, %.3f, and the correct 2SLS one, %.3f, which uses residuals computed with the original X." % (se_naive, se_ok),
    [1, 2], [series("standard error of the slope", [se_naive, se_ok])], at=2, xlabels=["second-stage OLS (naive)", "2SLS (correct)"], ylab="standard error",
    ymin=0, ymax=round(se_naive * 1.25, 2),
    caption="The point estimate is identical in both. The naive standard error measures noise with the residuals Y − a − bX̂, which include the part of X the first stage threw away; the correct one uses Y − a − bX."))

# s6 at=3: the lesson's tiny example as steps, exact
Zs = [F(-1), F(0), F(1)]; Xs = [F(1), F(2), F(4)]; Ys = [F(2), F(5), F(8)]
def sl(u, w):
    ub = sum(u) / 3; wb = sum(w) / 3
    return sum((p - ub) * (q - wb) for p, q in zip(u, w)) / sum((p - ub)**2 for p in u)
fs1, rf = sl(Zs, Xs), sl(Zs, Ys)
xh = [sum(Xs) / 3 + fs1 * z for z in Zs]
b2 = sl(xh, Ys)
assert fs1 == F(3, 2) and rf == 3 and rf / fs1 == 2 and b2 == 2
V.add("s6", steps("just-identified", "With one instrument, the two stages collapse into a ratio",
    "Four steps on the three-observation example Z = (-1, 0, 1), X = (1, 2, 4), Y = (2, 5, 8): first-stage slope 3/2, reduced-form slope 3, their ratio 2, and the same 2 from regressing Y on the fitted values.",
    [("First stage: X on Z", "The slope says how far one unit of Z moves X.", "slope = Σ(Z − Z̄)(X − X̄)/Σ(Z − Z̄)² = 3/2"),
     ("Reduced form: Y on Z", "The slope says how far one unit of Z moves Y.", "slope = 3"),
     ("Divide", "Each unit of Z moves X by 3/2 and Y by 3, so a unit of X is worth 3 ÷ 3/2.", "β̂ = 3 ÷ (3/2) = 2"),
     ("Check: second stage", "The fitted values are X̂ = 7/3 + (3/2)Z = (5/6, 7/3, 23/6). Regress Y on them.", "slope of Y on X̂ = 2")],
    at=3, caption="One instrument, one endogenous regressor: 2SLS is the Wald ratio of the reduced form to the first stage."))
assert xh == [F(5, 6), F(7, 3), F(23, 6)]

# s7: what exclusion failure does, strong and weak first stage
gs = grid(0, 0.5, 25)
V.add("s7", chart("iv-bias-direct", "line", "A small direct effect of Z on Y is magnified by a weak first stage",
    "Line chart of the probability limit of the IV slope against the direct effect gamma of the instrument on the outcome, for a true slope of 2. With first stage 1 the limit rises from 2 to 2.5 as gamma goes from 0 to 0.5; with first stage 0.2 it rises from 2 to 4.5.",
    gs, [series("first stage π = 1", [2 + g / 1 for g in gs]), series("first stage π = 0.2", [2 + g / 0.2 for g in gs], "alt")], at=1,
    xlab="direct effect γ of Z on Y (exclusion fails)", ylab="plim of the IV slope", ymin=1.8, ymax=5, hline=[{"y": 2, "label": "true β = 2"}],
    caption="The IV limit is β + γ/π. The same small violation of exclusion costs five times as much when π is five times smaller. 2SLS repairs neither failure."))
assert 2 + 0.5 / 0.2 == 4.5

write("seed/lesson_rg10.json", V.out(), "1.1",
      "visuals added (visuals_rg10.py): the first-stage split of X on 60 simulated points, the X and Z column lists, the 2SLS anatomy, a naive against correct standard error bar chart, the exact just-identified steps (3/2, 3, 2 and fitted values 5/6, 7/3, 23/6) and the exclusion-failure bias beta + gamma/pi. Fixed seed 10.")
