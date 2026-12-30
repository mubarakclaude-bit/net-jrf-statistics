#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t4 (R², adjusted R², model comparison), seed/lesson_rg4.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg4.json")

V.add("s1", anatomy("R2-anatomy", "R² is the share of variation that is not left in the residuals",
    "The formula R squared equals 1 minus RSS over TSS, with RSS over TSS labelled as the share left over, and the result labelled as the share the fitted model accounts for. For R squared 0.70, 70 percent of the corrected variation is accounted for and 30 percent is left.",
    [("R²", "share of corrected variation the model accounts for", "ok"), ("=", None, None), ("1", "all of it", "dim"), ("−", None, None),
     ("RSS/TSS", "share left in the residuals", "bad")], at=1,
    caption="R² = 0.70 reads as 1 − 0.30: thirty percent of the variation about the mean is still in the residuals. It is a statement about the sample at hand, nothing more."))

# s2: RSS cannot rise when a regressor is added
rng = np.random.default_rng(5)
n = 20; X = rng.standard_normal((n, 6)); y = 2 + 1.2 * X[:, 0] + 0.5 * X[:, 1] + 1.5 * rng.standard_normal(n)
tss = ((y - y.mean())**2).sum(); rss = []
for m in range(0, 7):
    A = np.column_stack([np.ones(n)] + [X[:, j] for j in range(m)])
    b = np.linalg.lstsq(A, y, rcond=None)[0]; rss.append(((y - A @ b)**2).sum())
assert abs(rss[0] - tss) < 1e-9 and all(rss[i] >= rss[i + 1] - 1e-12 for i in range(6))
V.add("s2", chart("rss-never-rises", "bar", "Seven nested models, one sample: RSS only goes down",
    "Bar chart of the residual sum of squares for seven nested regressions on the same 20 observations, with 0 to 6 slope predictors. RSS starts at the total sum of squares %.1f for the intercept-only model and never rises as predictors are added, ending at %.1f." % (tss, rss[-1]),
    list(range(7)), [series("RSS", rss)], at=2, xlabels=[str(i) for i in range(7)], xlab="number of slope predictors added in order",
    ylab="RSS", ymin=0, ymax=round(tss * 1.1, 1), hline=[{"y": round(tss, 2), "label": "TSS (the same for every model)"}],
    caption="TSS is fixed because y and the sample are fixed. RSS is the minimum over a larger and larger set of fits, so each bar is no taller than the last. R² = 1 − RSS/TSS therefore never falls."))

# s3: adjusted R² anatomy with numbers n=25, k=3, R²=0.40
assert 1 - (1 - F(2, 5)) * F(24, 22) == F(19, 55)
V.add("s3", anatomy("adjR2-anatomy", "Adjusted R²: the same ratio, with each sum of squares divided by its degrees of freedom",
    "The compact formula adjusted R squared equals 1 minus (1 minus R squared) times (n minus 1) over (n minus k), with the (n minus 1) over (n minus k) factor labelled as the penalty. For n 25, k 3 and R squared 0.40, the factor is 24 over 22 and adjusted R squared is 19 over 55, about 0.345.",
    [("adj R²", "= 19/55 ≈ 0.345 when n = 25, k = 3, R² = 0.40", "ac"), ("=", None, None), ("1 −", None, None),
     ("(1 − R²)", "share left: 0.60", "bad"), ("×", None, None), ("(n − 1)/(n − k)", "penalty > 1: 24/22", "och")], at=3,
    caption="The penalty factor is always at least 1 and grows with k, so the share left over is inflated before it is subtracted from 1."))

# s5: adjusted R² against k with R² fixed; and against R² for n = 12, k = 4
n_, R2 = 50, F(11, 20)
ks = list(range(2, 31))
adjk = [1 - (1 - R2) * F(n_ - 1, n_ - k) for k in ks]
assert adjk[3] == 1 - F(9, 20) * F(49, 45) == F(51, 100)          # k = 5: 0.51
assert all(adjk[i] > adjk[i + 1] for i in range(len(ks) - 1)) and adjk[-1] < 0
V.add("s5", chart("adj-vs-k", "line", "The same R² is worth less as k grows (n = 50, R² = 0.55)",
    "Line chart of adjusted R squared against the number of parameters k from 2 to 30 for n = 50 and R squared fixed at 0.55. Adjusted R squared falls steadily from 0.54 at k = 2 to 0.51 at k = 5 and goes below zero from k = 28, ending at about minus 0.10 at k = 30; the flat dashed line is R squared.",
    ks, [series("adjusted R²", adjk), series("R² = 0.55 (held fixed)", [R2] * len(ks), "alt")], at=0,
    xlab="k, parameters including the intercept", ylab="value", ymin=-0.2, ymax=0.7, hline=[{"y": 0, "label": "0"}],
    caption="Holding the fit fixed and charging for more parameters lowers adjusted R² at every step. In this sample 28 or more parameters would push it below zero."))
# crossing: 1-0.45*49/(50-k) = 0  -> 50-k = 22.05 -> k > 27.95
kneg = next(k for k, v in zip(ks, adjk) if v < 0)
assert kneg == 28
n2, k2 = 12, 4
zero = F(k2 - 1, n2 - 1)
assert 1 - (1 - zero) * F(n2 - 1, n2 - k2) == 0 and zero == F(3, 11)
rr = grid(0, 0.6, 30)
V.add("s5", chart("adj-negative", "line", "Adjusted R² below zero (n = 12, k = 4)",
    "Line chart of adjusted R squared against R squared for n = 12 and k = 4. It is a straight line that starts at about minus 0.375 when R squared is 0, crosses zero at R squared = 3/11 (0.273), and reaches about 0.45 at R squared 0.6.",
    rr, [series("adjusted R²", [1 - (1 - F(r).limit_denominator(1000)) * F(n2 - 1, n2 - k2) for r in rr])], at=2,
    xlab="R²", ylab="adjusted R²", ymin=-0.5, ymax=0.6, hline=[{"y": 0, "label": "0"}], marks=[{"x": round(float(zero), 4), "label": "R² = 3/11"}],
    caption="Below R² = (k − 1)/(n − 1) the residual mean square exceeds the total mean square, and adjusted R² is negative: valid, just uninformative."))
assert abs((1 - 1 * F(11, 8)) + F(3, 8)) == 0

V.add("s9", compare("three-yardsticks", "Three ways to judge a model, three different questions",
    "Three columns: R squared, adjusted R squared and a held-out error. What each measures, whether it can fall when a predictor is added, and what it cannot tell you.",
    [("R²", "ac", ["Share of in-sample variation accounted for", "Never falls in nested OLS", "Cannot say a bigger model is better"]),
     ("Adjusted R²", "och", ["Residual mean square against total mean square", "Can fall when a predictor is added", "A descriptive guide, not a universal rule"]),
     ("Held-out error", "ok", ["Error on observations the model has not seen", "Rewards a model that predicts, not one that fits", "The check that in-sample fit cannot give"])],
    at=1, caption="Move down a column to see what the measure is for; move across a row to see why the three can disagree."))

# s14: break-even at |t| = 1
nn, kold, knew, TSS, RSSn = 30, 3, 4, F(100), F(40)
mm1 = nn - knew
def adj(rss, k):
    return 1 - (rss / (nn - k)) / (TSS / (nn - 1))
ts = grid(0, 2.5, 50)
dif = []
for t in ts:
    tt = F(t).limit_denominator(100000)
    rss_old = RSSn * (1 + tt * tt / mm1)
    dif.append(adj(RSSn, knew) - adj(rss_old, kold))
one = F(1)
assert adj(RSSn, knew) == adj(RSSn * (1 + one / mm1), kold)           # break-even exactly at t² = 1
assert dif[0] < 0 and dif[-1] > 0 and -0.03 < min(dif) and max(dif) < 0.1
V.add("s14", chart("break-even", "line", "Adjusted R² rises exactly when |t| of the new predictor exceeds 1",
    "Line chart of the gain in adjusted R squared from adding one predictor, against the absolute t statistic of that predictor, for n = 30. The gain is negative for t below 1, exactly zero at t = 1 and positive above it.",
    ts, [series("adjusted R² of the larger model minus the smaller", dif)], at=2,
    xlab="|t| of the added predictor", ylab="change in adjusted R²", ymin=-0.03, ymax=0.1, hline=[{"y": 0, "label": "no change"}], marks=[{"x": 1, "label": "|t| = 1"}],
    caption="Adding a predictor with |t| < 1 lowers adjusted R²; with |t| > 1 it raises it."))

write("seed/lesson_rg4.json", V.out(), "1.10",
      "visuals added (visuals_rg4.py): the R-squared anatomy, RSS across seven nested models, the adjusted R-squared anatomy with exact 19/55, adjusted R-squared against k and against R-squared (zero at 3/11), a three-yardstick comparison and the break-even at |t| = 1. Asserts RSS never rises, adjusted R-squared 0.51 at k = 5, the zero at 3/11 and the exact break-even at t squared = 1.")
