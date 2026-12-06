# -*- coding: utf-8 -*-
"""Visuals for maths-t12 (multiple integrals), seed/lesson_ma12.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from fractions import Fraction as F
from visuals_lib import *
VIS = {}
edges = np.arange(0, 3.01, 0.5); true = [np.pi * (edges[i + 1]**2 - edges[i]**2) for i in range(6)]
naive = [2 * np.pi * 0.5] * 6; assert abs(sum(true) - 9 * np.pi) < 1e-9 and abs(sum(naive) - 9 * np.pi) > 1
VIS["s1"] = [chart("polar-bands", "bar", "Area of six rings of width 0.5 in a disk of radius 3",
    "Bar chart for six rings of width 0.5 from the centre out to radius 3. The true areas are %s, growing with r. Counting every ring as dr times dθ would give a constant %.3f and a total of %.2f instead of 9π = %.2f." % (", ".join("%.3f" % v for v in true), naive[0], sum(naive), 9 * np.pi),
    [1, 2, 3, 4, 5, 6], [series("true area (π(r₂² − r₁²))", true), series("dr · dθ with no Jacobian", naive, "alt")], at=1, xlabels=["0–0.5", "0.5–1", "1–1.5", "1.5–2", "2–2.5", "2.5–3"], xlab="ring (r)", ylab="area", ymin=0,
    caption="Outer rings are bigger because the same angle spans more arc. The factor r in r dr dθ makes up that growth; without it the disk's area comes out as %.2f, not 9π = %.2f." % (sum(naive), 9 * np.pi))]
I1 = sum(F(1, 1) * 0 for _ in [0]); xs = np.linspace(0, 1, 2001); xm = (xs[1:] + xs[:-1]) / 2
a = float(np.sum(xm * xm**2 / 2) / 2000)                       # ∫0^1 x·(x²/2) dx
b = float(np.sum(xm * (1 - xm**2) / 2) / 2000)                  # ∫0^1 y·(1 − y²)/2 dy
assert abs(a - 1 / 8) < 1e-6 and abs(b - 1 / 8) < 1e-6
exa1 = F(1, 2) * F(1, 4); exa2 = F(1, 2) * (F(1, 2) - F(1, 4)); assert exa1 == exa2 == F(1, 8)
VIS["s4"] = [compare("two-orders", "One triangle, two orders, the same answer: ∬ xy dA over 0 ≤ y ≤ x ≤ 1",
    "Two columns for the triangle with corners (0,0), (1,0) and (1,1): integrating y first with y from 0 to x gives 1/8, and integrating x first with x from y to 1 also gives 1/8.",
    [("Type I: y first", "ac", ["0 ≤ x ≤ 1, 0 ≤ y ≤ x", "Inner: ∫₀ˣ xy dy = x³/2", "Outer: ∫₀¹ x³/2 dx = %s" % exa1]),
     ("Type II: x first", "ok", ["0 ≤ y ≤ 1, y ≤ x ≤ 1", "Inner: ∫ᵧ¹ xy dx = y(1 − y²)/2", "Outer: ∫₀¹ y(1 − y²)/2 dy = %s" % exa2])],
    at=2, caption="Reversing the order changes the limits, not the region or the value. Both come to %s = %.3f (midpoint sums: %.6f and %.6f)." % (exa1, 1 / 8, a, b))]
r, th = 1.7, 0.6; d = 1e-6
P = lambda rr, tt: np.array([rr * np.cos(tt), rr * np.sin(tt)])
Jm = np.column_stack([(P(r + d, th) - P(r - d, th)) / (2 * d), (P(r, th + d) - P(r, th - d)) / (2 * d)])
assert abs(np.linalg.det(Jm) - r) < 1e-6
VIS["s6"] = [anatomy("polar-anatomy", "Every piece of the polar double integral",
    "The integral over the region of f(x,y) dA becomes the integral over r and theta of f(r cos theta, r sin theta) times r dr dtheta: the integrand is rewritten, the region is rewritten, and the extra factor r is the Jacobian.",
    [("∬ f(x, y) dx dy", "in Cartesian form", "dim"), ("=", None, None), ("∬ f(r cosθ, r sinθ)", "rewrite the integrand", "ac"), (" ", None, None),
     ("r", "the Jacobian: extra area of wider sectors", "ok"), (" ", None, None), ("dr dθ over the new region", "rewrite the limits too", "och")], at=1,
    caption="Three things change together: the integrand, the region and the area element. Missing any one gives a wrong answer. A numerical Jacobian at r = 1.7 comes to %.4f." % np.linalg.det(Jm))]
Js = np.array([[0.5, 0.5], [0.5, -0.5]]); assert abs(abs(np.linalg.det(Js)) - 0.5) < 1e-12
VIS["s6"].append(steps("jacobian-run", "Finding a Jacobian: x = (u + v)/2, y = (u − v)/2",
    "Four steps: write the four partial derivatives, form the determinant, take its absolute value 1/2, and use dx dy = (1/2) du dv.",
    [("The four partials", None, "∂x/∂u = 1/2, ∂x/∂v = 1/2, ∂y/∂u = 1/2, ∂y/∂v = −1/2"), ("Determinant", None, "(1/2)(−1/2) − (1/2)(1/2) = %s" % np.linalg.det(Js)),
     ("Absolute value", "Area is never negative.", "|J| = %s" % abs(np.linalg.det(Js))), ("Area element", "A small square in (u, v) maps to a parallelogram half the size.", "dx dy = (1/2) du dv")], at=0))
# the same triangle, sliced two ways: a vertical strip (y first) morphs into a horizontal one (x first)
tri_x, tri_y = [0, 1, 1], [0, 0, 1]; h = 0.03
def vstrip(x): return [x - h, x + h, x + h, x - h], [0, 0, x + h, x - h]
def hstrip(y): return [y - h, 1, 1, y + h], [y - h, y - h, y + h, y + h]
def nI(x): return "inner ∫₀ˣ xy dy = x³/2 = %.4f" % (x**3 / 2)
def nII(y): return "inner ∫ᵧ¹ xy dx = y(1 − y²)/2 = %.4f" % (y * (1 - y * y) / 2)
fr = [frame("y first: strip at x = %g, y from 0 to %g" % (x, x), [tri_y, vstrip(x)[1]], xs=[None, vstrip(x)[0]], note=nI(x)) for x in (0.3, 0.6, 0.9)] + \
     [frame("x first: strip at y = %g, x from %g to 1" % (y, y), [tri_y, hstrip(y)[1]], xs=[None, hstrip(y)[0]], note=nII(y)) for y in (0.2, 0.5, 0.8)]
assert abs(0.6**3 / 2 - 0.108) < 1e-12
sx0, sy0 = vstrip(0.3)
VIS["s4"].append(chart("region-strips", "line", "One triangle, sliced two ways",
    "Animated plane picture of the shaded triangle with corners (0,0), (1,0) and (1,1). First a thin vertical strip moves across it, running from y = 0 up to the line y = x; then the strip turns horizontal and runs from the line x = y across to x = 1.",
    None, [series("region 0 ≤ y ≤ x ≤ 1", tri_y, x=tri_x, fill=True), series("the strip the inner integral adds up", sy0, "alt", x=sx0, fill=True)],
    at=2, equal=True, xmin=-0.05, xmax=1.05, ymin=-0.05, ymax=1.05, xlab="x", ylab="y", frames=fr, ms=1500,
    caption="Press play. A vertical strip runs from the bottom edge y = 0 to the slanted edge y = x, so the inner limits depend on x. A horizontal strip runs from the slanted edge x = y to the right edge x = 1. Same triangle, same total 1/8."))
write("seed/lesson_ma12.json", VIS, "1.2", "visual added: the triangle sliced by vertical then horizontal strips, animated; computed with numpy.")
