#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t11 (dummy variables), seed/lesson_rg11.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg11.json")

wage = {"A": [18, 20, 22, 20], "B": [22, 24, 23, 23], "C": [16, 18, 17, 17], "D": [25, 27, 26, 26]}
reg = list("ABCD")
y = np.array([w for r_ in reg for w in wage[r_]], float)
grp = np.array([r_ for r_ in reg for _ in range(4)])
mean = {r_: F(sum(wage[r_]), 4) for r_ in reg}
assert mean == {"A": 20, "B": 23, "C": 17, "D": 26}
def fit(ref):
    others = [r_ for r_ in reg if r_ != ref]
    X = np.column_stack([np.ones(16)] + [(grp == o).astype(float) for o in others])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    return dict(zip(["const"] + others, b)), X @ b
bA, fA = fit("A"); bD, fD = fit("D")
assert abs(bA["const"] - 20) < 1e-9 and all(abs(bA[o] - (float(mean[o]) - 20)) < 1e-9 for o in "BCD")
assert abs(bD["const"] - 26) < 1e-9 and all(abs(bD[o] - (float(mean[o]) - 26)) < 1e-9 for o in "ABC")
assert np.allclose(fA, fD)                                              # same fitted values, different coefficients

V.add("s1", chart("region-means", "bar", "Four regions, one reference: the dummies are gaps from region A",
    "Bar chart of the mean wage of four regions: A 20, B 23, C 17 and D 26. A horizontal line at 20 marks the intercept, the mean of the reference region A. The dummy coefficients are the gaps of each other bar from that line: plus 3, minus 3 and plus 6.",
    [1, 2, 3, 4], [series("mean wage", [mean[r_] for r_ in reg])], at=1, xlabels=["A (reference)", "B", "C", "D"], ylab="mean wage", ymin=0, ymax=30,
    hline=[{"y": 20, "label": "intercept = mean of A"}],
    caption="With A as reference the fitted model is wage = 20 + 3·D_B − 3·D_C + 6·D_D: the intercept is A's mean, each dummy coefficient is a gap from the dashed line."))

# s2 at=1: the dummy trap
Xtrap = np.column_stack([np.ones(16)] + [(grp == r_).astype(float) for r_ in reg])
assert np.allclose(Xtrap[:, 1:].sum(1), Xtrap[:, 0]) and np.linalg.matrix_rank(Xtrap) == 4 < Xtrap.shape[1]
V.add("s2", anatomy("trap", "The dummy-variable trap as one equation between columns",
    "The column of ones equals the sum of the four category indicator columns, so with an intercept and all four indicators the design matrix has 5 columns but rank 4 and X prime X cannot be inverted.",
    [("1", "the intercept column", "dim"), ("=", None, None), ("D_A + D_B + D_C + D_D", "the four indicators add to 1 in every row", "bad")], at=1,
    caption="Five columns, rank 4: one column is a sum of the others, so no unique β̂ exists. Dropping any one dummy removes the exact relation."),
 compare("reference-swap", "Change the reference: new coefficients, same fitted values",
    "Two columns for the four-region wage example. With A as reference the intercept is 20 and the dummies are B +3, C −3, D +6. With D as reference the intercept is 26 and the dummies are A −6, B −3, C −9. The fitted values are identical.",
    [("Reference A", "ac", ["Intercept 20 = mean of A", "B: +3, C: −3, D: +6", "Fitted value for a B worker: 20 + 3 = 23"]),
     ("Reference D", "och", ["Intercept 26 = mean of D", "A: −6, B: −3, C: −9", "Fitted value for a B worker: 26 − 3 = 23"])],
    at=3, caption="The question the model answers is unchanged; only the starting point of the descriptions moved."))

# s6 at=1: interaction lines, y = 2 + 3x + 4D - 1.0 D x
xs = grid(0, 8, 32)
l0 = [2 + 3 * x for x in xs]; l1 = [6 + 2 * x for x in xs]
assert 2 + 3 * 4 == 6 + 2 * 4 == 14                                       # lines cross at x = 4
V.add("s6", chart("interaction-lines", "line", "A dummy with an interaction: different intercept and different slope",
    "Two straight lines from the model y = 2 + 3x + 4D − Dx. The line for group 0 has intercept 2 and slope 3; the line for group 1 has intercept 6 and slope 2. Group 1 starts higher but rises more slowly, and the lines cross at x = 4.",
    xs, [series("D = 0: 2 + 3x", l0), series("D = 1: 6 + 2x", l1, "alt")], at=1, xlab="x", ylab="predicted y", ymin=0, ymax=32,
    marks=[{"x": 4, "label": "lines cross at x = 4"}],
    caption="The gap between the lines is δ + γx = 4 − x. It is 4 at x = 0, zero at x = 4 and negative beyond: no single 'group effect' exists."))

# s7 at=1: animate the interaction
frames = []
for g in (0, -0.5, -1, -2):
    d1 = [6 + (3 + g) * x - 4 + 4 for x in xs]   # 2 + 3x + 4 + g x
    d1 = [2 + 3 * x + 4 + g * x for x in xs]
    assert max(d1) <= 32 and min(d1) >= 0
    frames.append(frame("γ = %g" % g, [l0, d1], "γ = %g: group 1's slope is %g against 3 for group 0, and the gap at x = 4 is %g." % (g, 3 + g, 4 + 4 * g)))
V.add("s7", chart("interaction-anim", "line", "Parallel lines until the interaction pulls them apart",
    "Two lines against x. Group 0 is fixed at 2 + 3x. Group 1 has intercept 6 and a slope that falls from 3 to 2.5, 2 and 1 as the interaction coefficient moves from 0 to minus 0.5, minus 1 and minus 2. At zero the lines are parallel.",
    xs, [series("D = 0", l0), series("D = 1", frames[0]["series"][1]["y"], "alt")], at=1, xlab="x", ylab="predicted y", ymin=0, ymax=32, frames=frames, ms=1300,
    caption="Press play. At γ = 0 the dummy only shifts the line and the lines stay parallel. A negative γ tilts group 1 down; the dummy alone cannot do that."))

write("seed/lesson_rg11.json", V.out(), "1.1",
      "visuals added (visuals_rg11.py): four regional means with the reference-region intercept, the dummy-trap identity (5 columns, rank 4), a reference-swap comparison, interaction lines crossing at x = 4 and an animated interaction coefficient. Asserts dummy coefficients equal gaps of group means for references A and D, identical fitted values, and the rank deficiency.")
