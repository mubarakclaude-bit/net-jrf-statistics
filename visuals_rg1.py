#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t1 (hat matrix), seed/lesson_rg1.json. Every plotted number is computed and
asserted below. Method: docs/VISUALS.md."""
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg1.json")

def fit(xs, ys):
    n = len(xs); xb = sum(xs) / n; yb = sum(ys) / n
    sxx = sum((x - xb)**2 for x in xs)
    b = sum((x - xb) * (y - yb) for x, y in zip(xs, ys)) / sxx
    a = yb - b * xb
    return a, b, [a + b * x for x in xs], [F(1, n) + (x - xb)**2 / sxx for x in xs]

xs = [F(k) for k in range(1, 7)]
ys = [F(v) for v in (2, 1, 4, 3, 6, 5)]
a, b, yh, h = fit(xs, ys)
e = [y - f for y, f in zip(ys, yh)]
assert b == F(29, 35) and a == F(3, 5)
assert sum(e) == 0 and sum(x * ee for x, ee in zip(xs, e)) == 0          # X'e = 0
assert sum(f * ee for f, ee in zip(yh, e)) == 0                           # fitted ⟂ residual
tot = sum(y * y for y in ys)
assert tot == sum(f * f for f in yh) + sum(ee * ee for ee in e)           # y'y = ŷ'ŷ + e'e
assert sum(h) == 2                                                        # tr(H) = k

V.add("s1", anatomy("y-splits", "One vector, two perpendicular pieces",
    "The identity y equals H y plus M y, with H y labelled as the fitted part inside the column space of X and M y labelled as the residual part perpendicular to it.",
    [("y", "the response", "dim"), ("=", None, None), ("Hy", "fitted part: lies in C(X)", "ok"), ("+", None, None),
     ("My", "residual part: perpendicular to C(X)", "bad")], at=1,
    caption="H keeps what the columns of X can build; M keeps what they cannot. Because the two pieces are perpendicular, their squared lengths add."),
 chart("six-points-split", "scatter", "Six points, the fitted values and what is left over",
    "Scatter chart of six observations at x = 1 to 6 and their fitted values on the least-squares line. Each fitted value sits on the line y = 0.6 + 0.83x; the gap between a dot and its fitted value is the residual.",
    [float(x) for x in xs], [series("observed y", ys), series("fitted ŷ = Hy", yh, "alt")], at=2,
    xlab="x", ylab="y", ymin=0, ymax=7,
    caption="The gap from each dot to its fitted partner is a residual. The residuals add to 0 and are uncorrelated with x (X′e = 0), and y′y = ŷ′ŷ + e′e = %s + %s = %s: the split is exact." % (fs(sum(f * f for f in yh)), fs(sum(ee * ee for ee in e)), fs(tot))))

# s7: leverage h_ii and the trace; animate the last x moving away
frames = []
for x6 in (6, 8, 10, 14, 20):
    xx = xs[:5] + [F(x6)]
    _, _, _, hh = fit(xx, ys)
    assert sum(hh) == 2 and all(0 < t < 1 for t in hh)
    frames.append(frame("x₆ = %d" % x6, [hh], "x₆ = %d: the diagonal of H sums to %d, and point 6 holds h₆₆ = %.3f of it. Leverage moves between points; the total stays k = 2." % (x6, 2, float(hh[5]))))
V.add("s7", chart("leverage-trace", "bar", "The diagonal of H always sums to k, whoever holds the leverage",
    "Bar chart of the six diagonal entries of the hat matrix for a straight-line fit. As the sixth x value moves from 6 to 20, its bar grows toward 1 and the other five shrink, while the six bars always add to 2.",
    list(range(1, 7)), [series("h_ii", frames[0]["series"][0]["y"])], at=2, xlabels=["1", "2", "3", "4", "5", "6"],
    xlab="observation", ylab="leverage h_ii", ymin=0, ymax=1, frames=frames, ms=1300,
    caption="Press play. The bars always add to tr(H) = k = 2, so a point far from the others takes leverage from everyone else, and its own h_ii climbs toward 1."))

# s8: H and M side by side (n = 6, k = 2 straight-line example)
V.add("s8", compare("H-vs-M", "The two matrices, same rows",
    "Two columns comparing the hat matrix H and the residual maker M on symmetry, idempotence, what each returns, rank, trace and product, using the six-point straight-line example with n = 6 and k = 2.",
    [("H = X(X′X)⁻¹X′", "ac", ["Maps y to the fitted vector ŷ", "Symmetric and idempotent: H′ = H, H² = H", "Rank = trace = k (here 2)", "HM = 0: its output is perpendicular to M's"]),
     ("M = I − H", "och", ["Maps y to the residual vector e", "Symmetric and idempotent: M′ = M, M² = M", "Rank = trace = n − k (here 4)", "X′M = 0: it wipes out every column of X"])],
    at=2, caption="Together they split every vector and every identity: H + M = I, HM = MH = 0."))

# s14: eigenvalues of M are n-k ones and k zeros
V.add("s14", chart("M-eigenvalues", "bar", "The eigenvalues of M: n − k ones, k zeros",
    "Bar chart of the six eigenvalues of the residual maker M for n = 6 and k = 2: two zeros and four ones, so the trace is 4.",
    list(range(1, 7)), [series("eigenvalue of M", [0, 0, 1, 1, 1, 1])], at=0, xlabels=["λ₁", "λ₂", "λ₃", "λ₄", "λ₅", "λ₆"],
    ymin=0, ymax=1.2, xlab="eigenvalue", ylab="value",
    caption="Four ones and two zeros: that is why u′Mu is a sum of exactly n − k squared N(0, σ²) terms. The ones keep four directions of the error; the zeros discard the two the model absorbs."))
# check the claim numerically
import numpy as np
X = np.column_stack([np.ones(6), np.arange(1, 7.0)])
M = np.eye(6) - X @ np.linalg.inv(X.T @ X) @ X.T
ev = np.sort(np.linalg.eigvalsh(M))
assert np.allclose(ev, [0, 0, 1, 1, 1, 1]) and abs(np.trace(M) - 4) < 1e-9

write("seed/lesson_rg1.json", V.out(), "1.10",
      "visuals added (visuals_rg1.py): the split y = Hy + My, six points with their fitted values, an animated leverage bar chart, H against M, and the eigenvalues of M. Asserts exact X'e = 0, y'y = fitted + residual squares, tr(H) = 2 at every animated frame, and eigenvalues 0,0,1,1,1,1.")
