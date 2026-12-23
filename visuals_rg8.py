#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t8 (endogeneity and IV), seed/lesson_rg8.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg8.json")

# s2: plim of OLS against Cov(X, u), beta = 2
cs = grid(0, 1, 20)
assert 2 + F(1) / 4 == F(9, 4) and 2 + F(1) / 1 == 3
V.add("s2", chart("plim-vs-cov", "line", "The bias in OLS grows with Cov(X, u) and shrinks with Var(X)",
    "Line chart of the probability limit of the OLS slope against Cov(X, u) from 0 to 1, for a true slope of 2. With Var(X) = 4 the limit rises from 2 to 2.25; with Var(X) = 1 it rises from 2 to 3.",
    cs, [series("Var(X) = 1", [2 + c / 1 for c in cs]), series("Var(X) = 4", [2 + c / 4 for c in cs], "alt")], at=0,
    xlab="Cov(X, u)", ylab="plim of the OLS slope", ymin=1.8, ymax=3.2, hline=[{"y": 2, "label": "true β = 2"}],
    caption="At Cov(X, u) = 0 OLS lands on the truth. Otherwise the gap is Cov(X, u)/Var(X): a regressor with a lot of its own variation dilutes the contamination."))

V.add("s6", anatomy("iv-ratio", "The IV estimate as a ratio of two effects of Z",
    "The IV slope equals the covariance of Z and Y divided by the covariance of Z and X, which is the effect of the instrument on the outcome divided by the effect of the instrument on the regressor; the denominator must be non-zero.",
    [("β̂_IV", "effect of X on Y", "ac"), ("=", None, None), ("Cov(Z, Y)", "how far Z moves the outcome (reduced form)", "ok"), ("/", None, None),
     ("Cov(Z, X)", "how far Z moves the regressor (first stage): relevance", "och")], at=0,
    caption="Z only matters because it moves X. The outcome shift is credited to X in proportion to how much of the X shift Z produced, and that is only legitimate if Z has no other route to Y (exclusion)."),
 compare("relevance-vs-exclusion", "The two instrument conditions answer different questions",
    "Two columns comparing relevance and exclusion: what each requires, how it is checked, and what goes wrong when it fails.",
    [("Relevance", "ok", ["Z moves X: Cov(Z, X) ≠ 0 given the controls", "Checked in the data: the first stage", "Fails: a weak instrument, an unstable and uninformative estimate"]),
     ("Exclusion", "bad", ["Z is unrelated to u and affects Y only through X", "An argument from design or theory: no test settles it", "Fails: the estimate is biased even in huge samples"])],
    at=2, caption="A large first-stage statistic helps only the left column. Nothing in the data proves the right one."))

# s7: OLS vs IV in repeated samples
rng = np.random.default_rng(31)
N, n = 400, 500
z = rng.standard_normal((N, n)); a = rng.standard_normal((N, n)); v = rng.standard_normal((N, n)); e = rng.standard_normal((N, n))
X = 0.8 * z + 0.8 * a + v; Y = 2 * X + 1.0 * a + e
ols = (X * Y).sum(1) / (X * X).sum(1); iv = (z * Y).sum(1) / (z * X).sum(1)
plim = 2 + 0.8 / (0.64 + 0.64 + 1)
assert abs(ols.mean() - plim) < 0.03 and abs(iv.mean() - 2) < 0.03, (ols.mean(), iv.mean())
V.add("s7", chart("ols-iv-means", "bar", "Average estimate over 400 samples: OLS misses, IV does not",
    "Bar chart of three numbers: the true slope 2, the average OLS estimate %.2f and the average IV estimate %.2f, in a simulation where unobserved ability raises both schooling and earnings." % (ols.mean(), iv.mean()),
    [1, 2, 3], [series("slope", [2, ols.mean(), iv.mean()])], at=1, xlabels=["truth", "OLS", "IV"], ylab="average estimate", ymin=0, ymax=2.8,
    caption="Both estimators use the same data. OLS credits education with the ability effect (it settles near the limit %.2f); IV uses only the variation in education that the instrument moved, and averages to the truth." % plim))

# s7 at=2: weak instruments, histogram of IV estimates
bins = np.arange(-6, 10.01, 0.5); mid = (bins[:-1] + bins[1:]) / 2
M, n2 = 3000, 200
rng = np.random.default_rng(32)
z = rng.standard_normal((M, n2)); a = rng.standard_normal((M, n2)); v = rng.standard_normal((M, n2)); e = rng.standard_normal((M, n2))
frames = []; stats_ = []
for pi_ in (1.0, 0.3, 0.1, 0.03):
    X = pi_ * z + a + v; Y = 2 * X + a + e
    est = (z * Y).sum(1) / (z * X).sum(1)
    cnt = np.histogram(est, bins)[0] / M
    q1, med, q3 = np.percentile(est, [25, 50, 75])
    stats_.append((pi_, med, q3 - q1, 1 - cnt.sum()))
    frames.append((pi_, cnt))
assert all(stats_[i][2] < stats_[i + 1][2] for i in range(3)), stats_       # IQR grows as the first stage weakens
assert stats_[3][1] > stats_[0][1]                                         # median pulled toward OLS
ymax = round(max(c.max() for _, c in frames) * 1.1, 2)
fr = [frame("first stage π = %g" % p, [c], "π = %g: the middle half of IV estimates spans %.2f (median %.2f); %.0f%% fall outside the range shown." % (p, s[2], s[1], 100 * s[3])) for (p, c), s in zip(frames, stats_)]
V.add("s7", chart("weak-iv-hist", "bar", "Weaken the first stage and the IV estimates scatter",
    "Histogram of IV estimates from 3,000 samples of 200 observations with a true slope of 2, as the first-stage coefficient falls from 1 to 0.3, 0.1 and 0.03. The histogram is a tight spike at 2 for a strong instrument and becomes wide and flat with a median pulled up toward the OLS value for a weak one.",
    list(mid), [series("share of samples", frames[0][1])], at=2, xlab="IV estimate (slope)", ylab="share of samples", ymin=0, ymax=ymax, frames=fr, ms=1500,
    caption="Press play. With a strong instrument the estimates pile up on the truth. As the first stage weakens the spread explodes and the typical value drifts back toward the OLS answer: weak instruments give back the bias IV was meant to remove."))

write("seed/lesson_rg8.json", V.out(), "1.1",
      "visuals added (visuals_rg8.py): the OLS probability limit against Cov(X, u), the IV ratio anatomy, relevance against exclusion, OLS against IV averages and an animated histogram of IV estimates as the first stage weakens (400 and 3,000 simulated samples, fixed seeds). Asserts the OLS average against 2 + Cov/Var, the IV average against 2, and the interquartile range rising as the instrument weakens.")
