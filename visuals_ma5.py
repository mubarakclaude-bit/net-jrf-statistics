# -*- coding: utf-8 -*-
"""Visuals for maths-t5 (continuity, MVT), seed/lesson_ma5.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
h = np.array([x for x in np.round(np.arange(-1, 1.001, 0.05), 2) if abs(x) > 1e-9])
cbrt = lambda t: np.sign(t) * np.abs(t)**(1 / 3)
q_sq = h**2 / h; q_abs = np.abs(h) / h; q_cb = cbrt(h) / h
assert (q_abs[h < 0] == -1).all() and (q_abs[h > 0] == 1).all() and q_cb[abs(h) == 0.05][0] > 7
VIS["s4"] = [chart("quotients", "line", "The difference quotient at 0 from both sides",
    "Three curves of [f(h) − f(0)]/h for h from -1 to 1. For x squared the quotient is h and tends to 0 from both sides. For |x| it jumps from -1 to +1. For the cube root of x it grows without bound, clipped at 6.",
    h, [series("x²: quotient = h, both sides → 0", q_sq), series("|x|: −1 from the left, +1 from the right", q_abs, "alt"), series("cube root of x: unbounded near 0 (clipped at 6)", np.clip(q_cb, -6, 6), "aux")],
    at=1, xlab="h", ylab="[f(h) − f(0)] / h", ymin=-6, ymax=6, hline=[{"y": 0}],
    caption="Differentiable means the curve has one finite limit as h → 0. x² has it. |x| has two different one-sided limits (a corner). The cube root has none (a vertical tangent). All three are continuous at 0.")]
e = 1e-7; f1 = lambda x: (x * x - 1) / (x - 1); lim = (f1(1 - e), f1(1 + e)); assert all(abs(t - 2) < 1e-5 for t in lim)
sg = (np.sign(-e), np.sign(e)); inf = (1 / -e, 1 / e); assert sg == (-1, 1) and inf[0] < -1e6 < 1e6 < inf[1]
VIS["s2"] = [compare("discontinuity-types", "Three kinds of discontinuity, with the one-sided limits",
    "Three columns: removable, for (x²−1)/(x−1) at 1 with both one-sided limits 2 but no value; jump, for sign of x at 0 with limits -1 and +1; infinite, for 1/x at 0 with limits going to minus and plus infinity.",
    [("Removable", "ok", ["(x² − 1)/(x − 1) at x = 1", "Left limit %.3f, right limit %.3f" % lim, "Equal limits; no value at 1. Redefine f(1) = 2 to repair"]),
     ("Jump", "och", ["sign(x) at x = 0", "Left limit %d, right limit %d" % sg, "Finite but different; cannot be repaired"]),
     ("Infinite", "bad", ["1/x at x = 0", "Left side → −∞, right side → +∞", "No finite limit at all"])],
    at=2, caption="Check the two one-sided limits first. Equal means removable; unequal and finite means a jump; unbounded means infinite.")]
x = np.linspace(0, 4, 81); f = x**2 - 4 * x + 3; assert f[0] == 3 and abs(f[-1] - 3) < 1e-9 and abs(f.min() + 1) < 1e-9
VIS["s6"] = [chart("rolle", "line", "Rolle's theorem on f(x) = x² − 4x + 3, [0, 4]",
    "Parabola with f(0) = f(4) = 3, falling to a minimum of -1 at x = 2. At x = 2 the tangent is horizontal.",
    x, [series("f(x)", f), series("tangent at x = 2: y = −1", [-1] * len(x), "alt")], at=2, xlab="x", ylab="f(x)",
    marks=[{"x": 2, "label": "c = 2, f'(c) = 0"}], hline=[{"y": 3, "label": "f(0) = f(4) = 3"}],
    caption="Equal heights at the ends force a flat tangent somewhere inside. Here f'(x) = 2x − 4 is zero at c = 2.")]
xx = np.linspace(0, 2, 81); c = 2 / np.sqrt(3); sl = (2**3 - 0) / 2; assert sl == 4 and abs(3 * c * c - sl) < 1e-12
VIS["s11"] = [chart("mvt", "line", "Mean value theorem for f(x) = x³ on [0, 2]",
    "Cubic curve from (0,0) to (2,8), its secant line of slope 4, and the parallel tangent at x about 1.155.",
    xx, [series("f(x) = x³", xx**3), series("secant, slope 4", sl * xx, "alt"), series("tangent at c, slope 3c² = 4", sl * (xx - c) + c**3, "aux")],
    at=0, xlab="x", ylab="f(x)", marks=[{"x": float(c), "label": "c = %.4f" % c}], ymin=-4, ymax=9,
    caption="The secant joins the endpoints and has slope 4. The tangent at c = 2/√3 = %.4f has the same slope. Another c, if any, would be a different point; here it is unique." % c)]
VIS["s8"] = [dict(id="mvt-family", kind="flow", title="How the three theorems nest",
    alt="Three boxes top to bottom: Cauchy MVT, which gives Lagrange MVT when g(x) = x, which gives Rolle's theorem when f(a) = f(b).",
    at=2, nodes=[{"id": "c", "r": 0, "c": 0, "label": "Cauchy MVT: f'(c)/g'(c) = [f(b) − f(a)]/[g(b) − g(a)]", "kind": "start"},
                 {"id": "l", "r": 1, "c": 0, "label": "Lagrange MVT: f'(c) = [f(b) − f(a)]/(b − a)", "kind": "step"},
                 {"id": "r", "r": 2, "c": 0, "label": "Rolle: f'(c) = 0", "kind": "end"}],
    edges=[{"from": "c", "to": "l", "label": "take g(x) = x"}, {"from": "l", "to": "r", "label": "f(a) = f(b)"}],
    caption="Each theorem is the one above it with a special choice. Rolle needs the most conditions on the data and gives the simplest conclusion.")]
write("seed/lesson_ma5.json", VIS, "1.11", "visuals added: difference quotients, discontinuity types, Rolle, MVT, theorem nesting; computed with numpy.")
