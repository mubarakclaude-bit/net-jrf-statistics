#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t5 (multicollinearity), seed/lesson_rg5.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg5.json")
n = 50
rng = np.random.default_rng(21)

def std(v):
    v = v - v.mean(); return v * np.sqrt(len(v) / (v @ v))
x1 = std(rng.standard_normal(n))
u = rng.standard_normal(n); u = u - u.mean(); u = u - (u @ x1) / (x1 @ x1) * x1; u = std(u)
assert abs(x1 @ u) < 1e-9
def design(r):
    x2 = r * x1 + np.sqrt(1 - r * r) * u
    return np.column_stack([x1, x2])

# s2: x2 against x1 as the correlation rises
frames = []; allv = []
for r in (0, 0.5, 0.9, 0.99):
    D = design(r); assert abs(np.corrcoef(D.T)[0, 1] - r) < 1e-9
    vif = 1 / (1 - r * r); allv += list(D[:, 1])
    frames.append(frame("r = %g" % r, [D[:, 1]],
        "r = %g between the two regressors: Var(b₁) is multiplied by 1/(1 − r²) = %.2f relative to uncorrelated regressors, and the cloud is a %s." % (r, vif, "round blob" if r == 0 else "narrower and narrower band along one line")))
assert min(allv) > -4 and max(allv) < 4
V.add("s2", chart("regressors-overlap", "scatter", "Two regressors drifting onto one line",
    "Scatter chart of one regressor against another for 50 observations. As their correlation r goes from 0 to 0.5, 0.9 and 0.99, the round cloud collapses onto a narrow band along a straight line.",
    list(x1), [series("x₂ against x₁", frames[0]["series"][0]["y"])], at=1, xlab="x₁", ylab="x₂", ymin=-4, ymax=4, frames=frames, ms=1300,
    caption="Press play. When the band is thin, a change in x₁ with x₂ held fixed is a direction in which the data hardly extend. That is the direction in which the coefficients are poorly determined."))

# s7: what does not follow
V.add("s7", compare("does-and-doesnt", "What multicollinearity does to OLS, and what it leaves alone",
    "Two columns. Consequences: large variances of the affected coefficients, wide intervals and small t statistics, unstable estimates. Not consequences: bias in OLS, a low R squared, poor prediction inside the data range.",
    [("It does", "bad", ["Inflates Var(βⱼ) by 1/(1 − Rⱼ²)", "Widens confidence intervals; t statistics shrink", "Makes estimates swing when a few points change", "Makes extrapolation outside the data's pattern risky"]),
     ("It does not", "ok", ["Bias OLS when E(u|X) = 0 holds", "Lower R², which can stay high", "Spoil prediction inside the observed range", "Make coefficients large: only imprecise"])],
    at=0, caption="The damage is to separating effects, not to fitting. That is why high R² with weak t statistics is the textbook symptom."))

# s7 at=2: coefficient individually unstable, the combination stable (sigma = 1)
rs_ = [0, 0.9, 0.99]
sd_b1, sd_sum, sim_b1, sim_sum = [], [], [], []
rng2 = np.random.default_rng(8)
E = rng2.standard_normal((2000, n))
for r in rs_:
    D = design(r); XtXi = np.linalg.inv(D.T @ D)
    sd_b1.append(np.sqrt(XtXi[0, 0])); sd_sum.append(np.sqrt(XtXi.sum()))
    assert abs(XtXi[0, 0] - 1 / (n * (1 - r * r))) < 1e-9 and abs(XtXi.sum() - 2 / (n * (1 + r))) < 1e-9
    B = (XtXi @ D.T @ E.T).T                                              # estimates for 2000 samples, true beta = 0
    sim_b1.append(B[:, 0].std()); sim_sum.append((B[:, 0] + B[:, 1]).std())
    assert abs(sim_b1[-1] / sd_b1[-1] - 1) < 0.08 and abs(sim_sum[-1] / sd_sum[-1] - 1) < 0.08
assert sd_b1[2] > 7 * sd_b1[0] and sd_sum[2] < sd_sum[0]
V.add("s7", chart("b1-vs-sum-sd", "bar", "A coefficient gets shaky; the sum of the two does not",
    "Bar chart of the standard deviation of the estimate of the first coefficient, and of the sum of the two coefficients, for n = 50 and sigma = 1, at regressor correlations 0, 0.9 and 0.99. The first grows from %.2f to %.2f, about seven times; the sum falls from %.2f to %.2f." % (sd_b1[0], sd_b1[2], sd_sum[0], sd_sum[2]),
    [1, 2, 3], [series("sd of b₁", sd_b1), series("sd of b₁ + b₂", sd_sum, "alt")], at=2, xlabels=["r = 0", "r = 0.9", "r = 0.99"],
    xlab="correlation between the two regressors", ylab="standard deviation of the estimate", ymin=0, ymax=1.1,
    caption="Both bars are exact (σ²(X′X)⁻¹) and a 2,000-sample simulation reproduces them. The data know the combined effect, which is a prediction-type quantity, far better than either part."))

# s8: VIF curve
Rg = grid(0, 0.97, 49)
assert 1 / (1 - F(4, 5)) == 5
V.add("s8", chart("vif-curve", "line", "VIF explodes as the auxiliary R² approaches 1",
    "Line chart of the variance inflation factor against the auxiliary R squared. It is 1 at 0, 2 at 0.5, 5 at 0.8, 10 at 0.9 and 33 at 0.97. A horizontal line marks the rule-of-thumb value 10.",
    Rg, [series("VIF = 1/(1 − Rⱼ²)", [1 / (1 - r) for r in Rg])], at=1, xlab="Rⱼ² from regressing xⱼ on the other regressors", ylab="VIF",
    ymin=0, ymax=36, hline=[{"y": 10, "label": "rule of thumb: 10"}], marks=[{"x": 0.8, "label": "VIF = 5"}],
    caption="VIF is flat while Rⱼ² is small and then climbs very fast. The line at 10 is a convention, not a theorem."))
assert abs(1 / (1 - 0.97) - 33.33) < 0.01 and 1 / (1 - 0.9) > 9.99

# s14: variance anatomy with the lesson's numbers
r = 0.99; D = design(r)
v11 = np.linalg.inv(D.T @ D)[0, 0]
assert abs(v11 - 1 / (50 * (1 - 0.9801))) < 1e-9 and abs(v11 - 1.0050) < 1e-4
V.add("s14", anatomy("variance-anatomy", "Var(bⱼ) taken apart: noise, spread, overlap",
    "The formula variance of b j equals sigma squared divided by S jj times one minus R j squared, labelled as noise over spread of x j left after the others are removed. With sigma squared 1, S jj 50 and R j squared 0.9801, the variance is 1.005.",
    [("Var(bⱼ)", "= 1.005 in this example", "ac"), ("=", None, None), ("σ²", "noise in y", "bad"), ("/", None, None),
     ("Sⱼⱼ", "total spread of xⱼ: 50", "ok"), ("×", None, None), ("(1 − Rⱼ²)", "share of that spread the other regressors leave: 0.0199", "och")], at=1,
    caption="Only the last factor is about multicollinearity. With r = 0.99 and n = 50 it is 0.0199, so the variance is 1/(50 × 0.0199) = 1.005, about 50 times what it would be with uncorrelated regressors."))

write("seed/lesson_rg5.json", V.out(), "1.12",
      "visuals added (visuals_rg5.py): an animated scatter of two regressors collapsing onto a line, a does/does-not comparison, exact and simulated standard deviations of b1 against b1 + b2, the VIF curve and the variance anatomy. Asserts Var(b1) = 1/(n(1 - r^2)) and Var(b1 + b2) = 2/(n(1 + r)) exactly, 1.005 at r = 0.99, and the 2,000-sample simulation within 8 percent.")
