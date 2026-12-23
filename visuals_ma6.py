# -*- coding: utf-8 -*-
"""Visuals for maths-t6 (extrema), seed/lesson_ma6.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
x = np.round(np.linspace(-1, 1, 81), 4)
assert (3 * x**2 >= 0).all() and (4 * x**3)[x < 0].max() < 0 < (4 * x**3)[x > 0].min()
VIS["s7"] = [chart("flat-cases", "line", "x³ and x⁴ near 0: both have f″(0) = 0",
    "Two curves for x from -1 to 1. x³ is flat at 0 but keeps rising through it. x⁴ is flat at 0 and has its minimum there.",
    x, [series("x³ (no extremum)", x**3), series("x⁴ (minimum at 0)", x**4, "alt")], at=1, xlab="x", ylab="f(x)", marks=[{"x": 0, "label": "x = 0"}],
    caption="Same first and second derivative at 0, two different outcomes. The test is silent; the sign of f′ on each side decides: x³ stays rising, x⁴ goes from falling to rising.")]
f = lambda t: t**3 - 3 * t; df = lambda t: 3 * t**2 - 3
pts = [-2, -1, 1, 2]; vals = [f(t) for t in pts]; assert vals == [-2, 2, -2, 2] and df(-1) == 0 == df(1)
test = [-2, 0, 2]; sg = ["+" if df(t) > 0 else "−" for t in test]; assert sg == ["+", "−", "+"]
VIS["s5"] = [steps("sign-chart", "A sign chart for f(x) = x³ − 3x",
    "Four steps: factor the derivative to 3(x−1)(x+1), mark its zeros at -1 and 1, test one point in each interval, and read the turning points from the sign changes.",
    [("Factor the derivative", None, "f′(x) = 3x² − 3 = 3(x − 1)(x + 1)"), ("Mark the zeros", "They split the line into three intervals.", "x = −1 and x = 1"),
     ("Test one value in each interval", "f′(−2) = %d, f′(0) = %d, f′(2) = %d." % tuple(df(t) for t in test), "signs: %s" % " ".join(sg)),
     ("Read the changes", "+ to − at −1: local maximum, f(−1) = %d. − to + at 1: local minimum, f(1) = %d." % (f(-1), f(1)), None)], at=1)]
xs = np.round(np.linspace(-2.2, 2.2, 89), 3)
VIS["s11"] = [chart("closed-interval", "line", "x³ − 3x on [−2, 2]: compare turning points with endpoints",
    "Cubic curve on -2 to 2 with values -2 at x=-2, 2 at x=-1, -2 at x=1 and 2 at x=2, so the absolute maximum 2 is reached at both -1 and 2.",
    xs, [series("f(x) = x³ − 3x", xs**3 - 3 * xs)], at=1, xlab="x", ylab="f(x)",
    marks=[{"x": t, "label": "f(%d) = %d" % (t, f(t))} for t in pts], hline=[{"y": 2}, {"y": -2}],
    caption="List every candidate: the interior critical points −1 and 1 and the two endpoints. Compare the four values: maximum 2 (at −1 and at 2), minimum −2 (at −2 and at 1).")]
VIS["s11"][0]["series"] = [series("f(x) = x³ − 3x", xs**3 - 3 * xs)]
g = np.linspace(-1.6, 1.6, 321); gf = g**4 - 2 * g**2 + 0.5 * g
roots = np.roots([4, 0, -4, 0.5]); roots = sorted(r.real for r in roots if abs(r.imag) < 1e-9)
mn = [t for t in roots if 12 * t * t - 4 > 0]; mx = [t for t in roots if 12 * t * t - 4 < 0]
gl = min(mn, key=lambda t: t**4 - 2 * t**2 + 0.5 * t); lc = max(mn, key=lambda t: t**4 - 2 * t**2 + 0.5 * t)
F = lambda t: t**4 - 2 * t**2 + 0.5 * t; assert len(mn) == 2 and len(mx) == 1 and F(gl) < F(lc)
VIS["s2"] = [chart("local-vs-global", "line", "Two valleys: one local minimum, one absolute minimum",
    "Curve of x⁴ − 2x² + 0.5x on -1.6 to 1.6 with two valleys. The left valley at x = %.3f has value %.3f, the lowest on the interval; the right valley at x = %.3f has value %.3f, only lowest nearby." % (gl, F(gl), lc, F(lc)),
    g, [series("f(x) = x⁴ − 2x² + 0.5x", gf)], at=1, xlab="x", ylab="f(x)",
    marks=[{"x": round(gl, 3), "label": "absolute min %.3f" % F(gl)}, {"x": round(lc, 3), "label": "local min %.3f" % F(lc)}, {"x": round(mx[0], 3), "label": "local max"}],
    caption="Both valleys have f′ = 0 and f″ > 0, so both are local minima. Only the deeper one is absolute. To tell them apart you compare values, not derivatives.")]
write("seed/lesson_ma6.json", VIS, "1.1", "visuals added: flat cases, sign chart, closed-interval candidates; computed with numpy.")
