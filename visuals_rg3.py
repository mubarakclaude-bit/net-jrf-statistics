#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t3 (ANOVA and overall F), seed/lesson_rg3.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from scipy.stats import f as fdist
from visuals_rg_common import *

V = Vis("seed/lesson_rg3.json")

def ols_simple(x, y):
    n = len(x); xb = sum(x) / n; yb = sum(y) / n
    b = sum((a - xb) * (c - yb) for a, c in zip(x, y)) / sum((a - xb)**2 for a in x)
    a0 = yb - b * xb
    fit = [a0 + b * a for a in x]
    tss = sum((c - yb)**2 for c in y); rss = sum((c - f)**2 for c, f in zip(y, fit))
    reg = sum((f - yb)**2 for f in fit)
    return a0, b, fit, tss, reg, rss, yb

# s1: exact decomposition on eight points
x = [F(k) for k in range(1, 9)]
y = [F(v) for v in (3, 5, 4, 8, 9, 8, 12, 11)]
a0, b, fit, tss, reg, rss, yb = ols_simple(x, y)
assert tss == reg + rss                                           # TSS = RegSS + RSS, exactly
assert sum((f - yb) * (c - f) for f, c in zip(fit, y)) == 0        # e ⟂ fitted deviations
r2 = reg / tss
V.add("s1", chart("fit-vs-mean", "scatter", "Eight points: the data, the fitted line and what each explains",
    "Scatter chart of eight observations and their fitted values on the least-squares line. The mean of y is %.3f. Total variation about the mean is %s, of which %s is explained by the line and %s is left in the residuals." % (float(yb), fs(tss), fs(reg), fs(rss)),
    [float(v) for v in x], [series("observed y", y), series("fitted ŷ", fit, "alt")], at=1, xlab="x", ylab="y", ymin=0, ymax=14,
    caption="Total variation %s = explained %s + unexplained %s (R² = %.3f). The fitted deviations ŷ − ȳ and the residuals are perpendicular, so the squared lengths simply add." % (fs(tss), fs(reg), fs(rss), float(r2))))

# animated noise: R² and F as the noise grows
rng = np.random.default_rng(3)
xn = np.arange(1, 13.0); eps = rng.standard_normal(12); n = 12
frames = []; allv = []
for sd in (0.5, 1, 2, 4, 8):
    yy = 1 + 2 * xn + sd * eps
    A = np.column_stack([np.ones(n), xn]); beta = np.linalg.lstsq(A, yy, rcond=None)[0]
    fit_n = A @ beta; tot = ((yy - yy.mean())**2).sum(); res = ((yy - fit_n)**2).sum(); rg = tot - res
    assert abs(((fit_n - yy.mean())**2).sum() - rg) < 1e-8
    R2 = rg / tot; Fv = (rg / 1) / (res / (n - 2))
    s2 = res / (n - 2); t = beta[1] / np.sqrt(s2 / ((xn - xn.mean())**2).sum())
    assert abs(t * t - Fv) < 1e-6 * Fv                                     # F = t² with one slope
    allv += list(yy)
    frames.append((sd, yy, fit_n, R2, Fv))
lo, hi = min(allv), max(allv)
ymin, ymax = int(lo // 5 * 5 - 5), int(hi // 5 * 5 + 10)
assert ymin < lo and ymax > hi
R2s = [f[3] for f in frames]; Fs = [f[4] for f in frames]
assert all(R2s[i] > R2s[i + 1] for i in range(4)) and all(Fs[i] > Fs[i + 1] for i in range(4))
fr = [frame("noise sd = %g" % sd, [yy, ft], "Noise sd %g: R² = %.2f and F = %.1f on (1, 10) degrees of freedom. The slope is the same, the points are further from it." % (sd, R2, Fv)) for sd, yy, ft, R2, Fv in frames]
V.add("s1", chart("noise-grows", "scatter", "Same line, growing noise: R² and F fall together",
    "Scatter chart of twelve points around the line y = 1 + 2x, with the fitted values. As the noise standard deviation grows from 0.5 to 8 the points scatter away from the line, R squared falls from about %.2f to %.2f and F falls from about %.0f to %.1f." % (R2s[0], R2s[-1], Fs[0], Fs[-1]),
    list(xn), [series("observed y", frames[0][1]), series("fitted ŷ", frames[0][2], "alt")], at=2, xlab="x", ylab="y", ymin=ymin, ymax=ymax, frames=fr, ms=1300,
    caption="Press play. The explained part stays roughly put while the residual part grows, so the ratio RegSS : RSS, and with it F, shrinks."))

# s2: the identity as an anatomy
V.add("s2", anatomy("tss-anatomy", "The three sums of squares as three squared lengths",
    "The identity of squared lengths: the squared length of y minus its mean equals the squared length of the fitted deviation plus the squared length of the residual vector, labelled TSS, RegSS and RSS.",
    [("(y − ȳ1)′(y − ȳ1)", "TSS: total variation about the mean", "dim"), ("=", None, None),
     ("(ŷ − ȳ1)′(ŷ − ȳ1)", "RegSS: what the model explains", "ok"), ("+", None, None),
     ("e′e", "RSS: what is left", "bad")], at=2,
    caption="A right-angled triangle in n dimensions: TSS is the hypotenuse squared, RegSS and RSS the legs squared."))

# s3: F anatomy with numbers
RegSS, RSSv, df1, df2 = 120, 90, 2, 18
assert F(RegSS, df1) / F(RSSv, df2) == 12
V.add("s3", anatomy("F-anatomy", "F as a ratio of two mean squares, with numbers",
    "The formula F equals MSR over MSE, where MSR is regression sum of squares divided by k minus 1 and MSE is residual sum of squares divided by n minus k. With RegSS 120 on 2 degrees of freedom and RSS 90 on 18, MSR is 60, MSE is 5 and F is 12.",
    [("F", "the overall test statistic: 12", "ac"), ("=", None, None),
     ("RegSS/(k − 1)", "MSR: explained per slope = 120/2 = 60", "ok"), ("÷", None, None),
     ("RSS/(n − k)", "MSE: unexplained per residual df = 90/18 = 5", "bad")], at=2,
    caption="Each sum of squares is divided by the number of directions it occupies. F says how many times larger the explained mean square is than the leftover mean square."))

# s5: F as a function of R² (n = 40, k = 4)
n_, k_ = 40, 4
crit = fdist.ppf(0.95, k_ - 1, n_ - k_)
def Ff(R):
    return (R / (k_ - 1)) / ((1 - R) / (n_ - k_))
assert Ff(F(1, 2)) == 12 and Ff(F(1, 4)) == 4
rc = crit * (k_ - 1) / (crit * (k_ - 1) + n_ - k_)
assert abs(Ff(rc) - crit) < 1e-9
rs_ = grid(0, 0.9, 45)
V.add("s5", chart("F-vs-R2", "line", "F climbs steeply as R² rises (n = 40, k = 4)",
    "Line chart of the F statistic against R squared for n = 40 and k = 4. F is 4 at R squared 0.25, 12 at 0.5 and passes 100 near 0.9. A horizontal line marks the 5 percent critical value of F with 3 and 36 degrees of freedom, %.2f, reached at R squared %.2f." % (crit, rc),
    rs_, [series("F = [R²/(k − 1)] / [(1 − R²)/(n − k)]", [Ff(F(r).limit_denominator(1000)) for r in rs_])], at=3,
    xlab="R²", ylab="F", ymin=0, ymax=110, hline=[{"y": round(crit, 3), "label": "5%% critical value %.2f" % crit}],
    marks=[{"x": 0.25, "label": "F = 4"}, {"x": 0.5, "label": "F = 12", "style": "alt"}],
    caption="F is a steep function of R². In a sample of this size an R² of only %.2f already beats the 5%% critical value; the curve then rises fast." % rc))

# s9: overall F vs t tests
V.add("s9", compare("F-vs-t", "The overall F test and the individual t tests answer different questions",
    "Two columns comparing the overall F test with individual t tests on the null hypothesis, the question asked, what a rejection means and the special case of one slope where F equals t squared.",
    [("Overall F", "ac", ["H₀: β₂ = … = βₖ = 0, all slopes at once", "One statistic with (k − 1, n − k) degrees of freedom", "Rejecting says at least one slope is non-zero", "With one slope: F = t²"]),
     ("Individual t", "och", ["H₀: βⱼ = 0, one slope at a time", "One statistic per coefficient with n − k degrees of freedom", "Rejecting says that slope matters given the others", "Can all be insignificant while F is significant, when regressors overlap"])],
    at=1, caption="The F test is a joint statement; the t tests are separate ones. The two lists can disagree, and that is not an error."))

# s12: adjusted R² as pure-noise predictors are added
rng = np.random.default_rng(11)
nn = 20
x1 = rng.standard_normal(nn); noise = rng.standard_normal((nn, 7)); yv = 1 + 1.0 * x1 + 1.5 * rng.standard_normal(nn)
R2l, adj = [], []
for m in range(1, 9):
    Xm = np.column_stack([np.ones(nn), x1, noise[:, :m - 1]])
    beta = np.linalg.lstsq(Xm, yv, rcond=None)[0]
    rs2 = ((yv - Xm @ beta)**2).sum(); ts2 = ((yv - yv.mean())**2).sum(); kk = Xm.shape[1]
    R2l.append(1 - rs2 / ts2); adj.append(1 - (rs2 / (nn - kk)) / (ts2 / (nn - 1)))
assert all(R2l[i] <= R2l[i + 1] + 1e-12 for i in range(7))              # R² never falls
assert any(adj[i + 1] < adj[i] for i in range(7))                       # adjusted R² does fall
assert all(adj[i] < R2l[i] for i in range(8))
V.add("s12", chart("R2-vs-adjR2", "line", "Adding predictors: R² only rises, adjusted R² can fall",
    "Line chart over one to eight slope predictors in a sample of 20. The first predictor is real and the rest are pure noise. R squared never falls, from %.2f to %.2f. Adjusted R squared sits below it and falls once noise predictors enter, ending at %.2f." % (R2l[0], R2l[-1], adj[-1]),
    list(range(1, 9)), [series("R²", R2l), series("adjusted R²", adj, "alt")], at=2,
    xlab="number of slope predictors (first real, rest noise)", ylab="fit", ymin=-0.1, ymax=1,
    caption="The solid line cannot drop: each extra column can only lower RSS. The dashed line pays for each lost degree of freedom and turns down when the gain in fit is too small."))

write("seed/lesson_rg3.json", V.out(), "1.11",
      "visuals added (visuals_rg3.py): eight points with exact TSS = RegSS + RSS, an animated noise chart of R² and F, the sums-of-squares and F anatomies, F against R² with the 5% critical value, an F-against-t comparison, and R² against adjusted R² as noise predictors enter. Asserts the exact decomposition, F = t² at each animated frame, F(0.25) = 4 and F(0.5) = 12.")
