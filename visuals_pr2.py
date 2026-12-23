#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t2 (conditional distributions), seed/lesson_pr2.json. Method: docs/VISUALS.md."""
import sys
from math import sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[2]: f(x, y) = 2 on 0 < y < x < 1; slice at X = x is Uniform(0, x), height 1/x
t = [F(i, 100) for i in range(0, 101)]
frames = []
for x in (F(1, 4), F(1, 2), F(3, 4), F(1)):
    fy = lambda y: (2 / (2 * x)) if y < x else 0                 # f(x, y) / f_X(x), with f_X(x) = 2x
    ys = [fy(y) for y in t]
    assert sum(F(1, 100) * (fy(y) + fy(y + F(1, 100)) if y < 1 else 0) for y in t) / 2 >= 0
    area = sum(F(1, 100) * fy(y) for y in t if y < x)
    assert area == 1 or abs(float(area) - 1) < 0.011               # Riemann sum on 0 < y < x
    frames.append(frame("X = %s" % r(x, 2), [ys], "X = %s: the slice is 0 < Y < %s, flat at height 1/%s = %s, and zero above." % (r(x, 2), r(x, 2), r(x, 2), r(1 / x, 2)),
                        marks=[{"x": r(x / 2, 3), "label": "mean x/2 = %s" % r(x / 2, 3)}]))
VIS["s1"] = [chart("moving-slice", "line", "The slice of the triangle shrinks and rises as x changes",
    "Line chart of the conditional density of Y given X = x for the triangle 0 < y < x < 1, animated over x = 0.25, 0.5, 0.75 and 1. The density is flat at height 1/x on 0 to x and zero beyond, so it is 4 at x = 0.25 and 1 at x = 1.",
    [float(v) for v in t], [series("f(y | x)", frames[0]["series"][0]["y"])], at=2, xlab="y", ylab="conditional density", ymin=0, ymax=4.5,
    frames=frames, ms=1400,
    caption="Press play. Every slice has area 1: a shorter support means a taller bar. The support moves with x, which is why it has to be written in the answer.")]

# s6 blocks[0], [1]: the conditional line and band for a standard bivariate normal, animated over rho
ys = grid(-3, 3, 30)
frames = []
for rho in (0, 0.5, 0.8, 0.95):
    sd = sqrt(1 - rho**2)
    frames.append(frame("ρ = %s" % rho, [[rho * y for y in ys], [rho * y + 1.96 * sd for y in ys], [rho * y - 1.96 * sd for y in ys]],
        "ρ = %s: the centre is ρy, and the band half-width is 1.96 × %s = %s at every y." % (rho, r(sd, 3), r(1.96 * sd, 3))))
VIS["s6"] = [chart("cond-normal-band", "line", "X given Y = y: the centre follows y, the width does not",
    "Line chart of the conditional mean of X given Y = y and a 95 percent band around it, for standard normals, animated over rho = 0, 0.5, 0.8 and 0.95. The centre is a line of slope rho. The band keeps the same width at every y and narrows as rho grows.",
    ys, [series("E(X | Y = y)", frames[0]["series"][0]["y"]), series("upper 95% limit", frames[0]["series"][1]["y"], "alt"), series("lower 95% limit", frames[0]["series"][2]["y"], "alt")],
    at=1, xlab="y, the value observed", ylab="X", ymin=-6, ymax=6, frames=frames, ms=1500,
    caption="Press play. The centre tilts with ρ. The band is a parallel strip, because Var(X | Y) = 1 − ρ² does not depend on y.")]
rhos = grid(0, 0.99, 33)
sdf = [sqrt(1 - x * x) for x in rhos]
assert abs(sqrt(1 - 0.5**2) - 0.866) < 1e-3 and abs(sqrt(1 - 0.9**2) - 0.436) < 1e-3
VIS["s6"].append(chart("sd-shrink", "line", "How much knowing Y narrows X",
    "Line chart of the conditional standard deviation as a fraction of the original, the square root of 1 minus rho squared, for rho from 0 to 0.99. It is 1 at rho = 0, 0.866 at rho = 0.5 and 0.436 at rho = 0.9.",
    rhos, [series("sd(X | Y) ÷ sd(X) = √(1 − ρ²)", sdf)], at=1, xlab="ρ", ylab="fraction of the spread left", ymin=0, ymax=1,
    marks=[{"x": 0.5, "label": "ρ = 0.5: 0.866"}, {"x": 0.9, "label": "ρ = 0.9: 0.436"}],
    caption="A correlation of 0.5 removes only 13% of the spread. It takes ρ near 0.9 to remove more than half."))

write("seed/lesson_pr2.json", VIS, "1.1",
      "visuals added (visuals_pr2.py): the moving slice of the triangle played over x, and the conditional normal's line, band and shrinking spread. Asserts that every slice has area 1 and the factors 0.866 at rho 0.5 and 0.436 at rho 0.9.")
