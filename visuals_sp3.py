#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t3 (ratio and regression), seed/lesson_sampling_t3.json. Method: docs/VISUALS.md."""
import sys, itertools
import numpy as np
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# s2 body[2]: ratio estimate against Xbar for ybar = 12000, xbar = 3
xb = [2 + 0.1 * k for k in range(0, 41)]          # Xbar from 2 to 6
est = [12000 * v / 3 for v in xb]
assert 12000 * 4 / 3 == 16000
VIS["s2"] = [chart("ratio-line", "line", "The ratio estimate grows in proportion to X̄",
    "Line chart of the ratio estimate against the known population mean X̄ from 2 to 6, for sample means ȳ = 12,000 and x̄ = 3. The solid line passes through the origin with slope 4,000, equals 12,000 at X̄ = 3 and equals 16,000 at X̄ = 4.",
    xb, [series("ratio estimate = 12,000 × X̄ / 3", est)], at=2, xlab="known population mean X̄", ylab="ratio estimate", ymin=6000, ymax=26000,
    marks=[{"x": 3, "label": "X̄ = x̄: estimate = ȳ = 12,000", "style": "alt"}, {"x": 4, "label": "X̄ = 4: 16,000"}],
    caption="Where X̄ equals the sample mean x̄ = 3 the estimate is just ȳ. Each unit of X̄ above that adds 4,000, the ratio ȳ/x̄.")]

# s3: scatter with both lines. Population with an intercept, one SRSWOR sample.
rng = np.random.default_rng(7)
Npop, ns = 60, 12
X = rng.uniform(10, 50, Npop); Y = 25 + 1.0 * X + rng.normal(0, 4, Npop)
idx = rng.choice(Npop, ns, replace=False)
xs, ys = X[idx], Y[idx]
Xbar, Ybar = X.mean(), Y.mean()
xbar, ybar = xs.mean(), ys.mean()
b = np.cov(xs, ys)[0, 1] / np.var(xs, ddof=1); R = ybar / xbar
Rat, Reg = ybar * Xbar / xbar, ybar + b * (Xbar - xbar)
assert abs(R * 0 - 0) < 1e-12                        # ratio line y = R x passes through origin by construction
assert abs((ybar + b * (xbar - xbar)) - ybar) < 1e-12 and abs(R * xbar - ybar) < 1e-12   # both lines pass through (xbar, ybar)
assert abs(Reg - Ybar) < abs(Rat - Ybar), (Rat, Reg, Ybar)
gx = [0, 55]
VIS["s3"] = [chart("ratio-reg-scatter", "line", "Two lines through the same sample point, two different corrections",
    "Scatter of 12 sampled points (dotted-marker series) with y roughly 25 plus x. The solid line is the ratio line through the origin; the dashed line is the regression line with a nonzero intercept. Both pass through the sample mean point. A vertical mark shows the known population mean X̄; each estimate is the height of its line at X̄.",
    None, [series("sample points", ys, "aux", x=xs, dots=True), series("ratio line y = r·x (through the origin)", [R * g for g in gx], "main", x=gx),
           series("regression line y = ȳ + b(x − x̄)", [ybar + b * (g - xbar) for g in gx], "alt", x=gx)],
    at=2, xlab="auxiliary x", ylab="study variable y", xmin=0, xmax=55, ymin=0, ymax=115,
    marks=[{"x": float(r(Xbar, 2)), "label": "X̄"}], hline=[{"y": float(r(Ybar, 2)), "label": "true Ȳ"}],
    caption="At X̄ the ratio line reads %.1f, the regression line %.1f; the true mean is %.1f. The data have a positive intercept, which a line forced through the origin cannot follow, so the ratio estimate misses by more." % (Rat, Reg, Ybar)),
    compare("ratio-vs-reg", "Ratio estimator against regression estimator",
    "Two columns comparing the ratio estimator ȳ times X̄ over x̄, which assumes proportionality, with the regression estimator ȳ plus b times X̄ minus x̄, which allows an intercept.",
    [("Ratio  ȳ·X̄/x̄", "ac", ["Multiplies ȳ by the benchmark factor X̄/x̄.", "Line through the origin.", "Best when y is nearly proportional to x.", "Biased in finite samples."]),
     ("Regression  ȳ + b(X̄ − x̄)", "ok", ["Adds a slope times the gap X̄ − x̄ to ȳ.", "Line with its own intercept.", "Handles y = α + βx, α ≠ 0.", "Slope b is estimated, so also approximate."])], at=4)]

# s7 blocks[2]: exact bias by enumerating all samples of a small population
xp = [2, 4, 5, 7, 9, 12]; yp = [5, 6, 9, 10, 15, 16]; Np, n3 = 6, 3
Xb, Yb = F(sum(xp), Np), F(sum(yp), Np)
rat_l, reg_l = [], []
for s in itertools.combinations(range(Np), n3):
    xm = F(sum(xp[i] for i in s), n3); ym = F(sum(yp[i] for i in s), n3)
    sxy = sum((xp[i] - xm) * (yp[i] - ym) for i in s); sxx = sum((xp[i] - xm) ** 2 for i in s)
    rat_l.append(ym * Xb / xm); reg_l.append(ym + sxy / sxx * (Xb - xm))
m_rat, m_reg = sum(rat_l) / len(rat_l), sum(reg_l) / len(reg_l)
assert len(rat_l) == 20 and m_rat != Yb and m_reg != Yb
order = sorted(range(20), key=lambda k: rat_l[k])
VIS["s7"] = [chart("exact-bias", "bar", "All 20 samples of size 3: the ratio estimates do not average to the truth",
    "Bar chart over the 20 possible samples of size 3 from a population of 6 units, sorted by ratio estimate. Solid bars are ratio estimates and dashed bars are regression estimates. A horizontal line marks the true mean %.3f. The 20 ratio estimates average %.3f and the regression estimates %.3f; neither equals the true mean." % (Yb, m_rat, m_reg),
    list(range(1, 21)), [series("ratio estimate", [rat_l[k] for k in order]), series("regression estimate", [reg_l[k] for k in order], "alt")],
    at=2, xlab="the 20 samples, sorted by ratio estimate", ylab="estimate of the mean", ymin=0, ymax=16, hline=[{"y": float(Yb), "label": "true mean %.3f" % Yb}],
    caption="Averaging over every sample, the ratio estimator gives %.3f and the regression estimator %.3f against the true %.3f. Both are biased at n = 3. The bias is small compared with the spread of the estimates, which is why the lesson treats it as a first-order effect." % (m_rat, m_reg, Yb))]
assert abs(m_rat - Yb) < 0.1 * (max(rat_l) - min(rat_l))

write("seed/lesson_sampling_t3.json", VIS, "1.12", "visuals added: ratio line, ratio vs regression scatter and compare, exact-bias enumeration of all 20 samples")
