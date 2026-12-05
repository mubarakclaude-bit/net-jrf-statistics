# -*- coding: utf-8 -*-
"""Visuals for maths-t11 (saddles, Lagrange), seed/lesson_ma11.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
t = np.round(np.linspace(-1, 1, 41), 3)
H = lambda fxx, fyy, fxy: (fxx * fyy - fxy**2)
assert H(2, -2, 0) == -4
VIS["s1"] = [chart("saddle-slices", "line", "Two slices through the saddle of f(x, y) = x² − y²",
    "Two curves for t from -1 to 1. Along the x-axis the surface is t², a valley with minimum 0 at the origin. Along the y-axis it is -t², a hill with maximum 0 at the origin. Same point, opposite curvature.",
    t, [series("along the x-axis: f(t, 0) = t²", t**2), series("along the y-axis: f(0, t) = −t²", -t**2, "alt")], at=0, xlab="t", ylab="f", marks=[{"x": 0, "label": "origin"}],
    caption="A minimum along one line and a maximum along another is a saddle. Here fₓₓ = 2 and fᵧᵧ = −2, so D = %d < 0." % H(2, -2, 0))]
cases = [("x² + 2y²", 2, 4, 0), ("x² − y²", 2, -2, 0), ("x⁴ + y⁴", 0, 0, 0)]
Ds = [H(*c[1:]) for c in cases]; assert Ds == [8, -4, 0]
VIS["s2"] = [compare("hessian-cases", "The three outcomes of D at a stationary point (0, 0)",
    "Three columns: x² + 2y² has fxx = 2 and D = 8, a local minimum; x² − y² has D = -4, a saddle; x⁴ + y⁴ has fxx = 0 and D = 0, inconclusive although it is in fact a minimum.",
    [("x² + 2y²: D = %d" % Ds[0], "ok", ["fₓₓ = 2, fᵧᵧ = 4, fₓᵧ = 0", "D > 0 and fₓₓ > 0", "Local minimum"]),
     ("x² − y²: D = %d" % Ds[1], "bad", ["fₓₓ = 2, fᵧᵧ = −2, fₓᵧ = 0", "D < 0", "Saddle point"]),
     ("x⁴ + y⁴: D = %d" % Ds[2], "och", ["fₓₓ = fᵧᵧ = fₓᵧ = 0 at the origin", "D = 0: the test is silent", "Values are ≥ 0 nearby: in fact a minimum, found by inspection"])],
    at=1, caption="D = fₓₓfᵧᵧ − fₓᵧ² only decides when it is not zero. When it is zero, compare values nearby.")]
a = np.arange(0, 361, 5); u = np.radians(a); fv = np.cos(u) + np.sin(u); assert abs(fv.max() - np.sqrt(2)) < 1e-3 and abs(fv.min() + np.sqrt(2)) < 1e-3
VIS["s6"] = [chart("circle-values", "line", "f = x + y along the circle x² + y² = 1",
    "Curve of x + y against the angle around the unit circle from 0 to 360 degrees. It peaks at about 1.414, root 2, at 45 degrees and bottoms at -1.414 at 225 degrees, where the gradients of f and g are parallel.",
    a, [series("f(cos θ, sin θ) = cos θ + sin θ", fv)], at=1, xlab="position on the circle, θ (degrees)", ylab="f on the constraint",
    marks=[{"x": 45, "label": "max √2 = %.4f" % np.sqrt(2)}, {"x": 225, "label": "min −√2"}], hline=[{"y": 0}],
    caption="Walk round the constraint and f rises, peaks, falls and bottoms out. At each turning point f cannot change to first order, so ∇f is perpendicular to the curve, parallel to ∇g.")]
lam = 1 / (2 * np.sqrt(0.5)); assert abs(lam - np.sqrt(2) / 2) < 1e-12
VIS["s6"].append(steps("lagrange-run", "Lagrange's method: maximise x + y subject to x² + y² = 1",
    "Four steps: write the gradient equations 1 = 2λx and 1 = 2λy, deduce x = y, substitute into the constraint to get x = ±1/√2, and compare the values √2 and −√2.",
    [("Gradient equations", "∇f = λ∇g, with ∇f = (1, 1) and ∇g = (2x, 2y).", "1 = 2λx,  1 = 2λy"), ("Eliminate λ", "Both equal 1/(2λ), so x = y.", None),
     ("Use the constraint", "2x² = 1.", "x = y = ±1/√2 = ±%.4f" % np.sqrt(0.5)), ("Compare values", "f is %.4f at the plus point and %.4f at the minus point." % (2 * np.sqrt(0.5), -2 * np.sqrt(0.5)), "max = √2, min = −√2, with λ = ±%.4f" % lam)], at=0))
write("seed/lesson_ma11.json", VIS, "1.1", "visuals added: saddle slices, Hessian cases, circle values, Lagrange run; computed with numpy.")
