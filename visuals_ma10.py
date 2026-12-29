# -*- coding: utf-8 -*-
"""Visuals for maths-t10 (partial derivatives), seed/lesson_ma10.json. Running example f = x²y."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
f = lambda x, y: x**2 * y; fx = lambda x, y: 2 * x * y; fy = lambda x, y: x**2
t = np.round(np.linspace(0, 2, 41), 3)
hh = 1e-6; assert abs((f(1 + hh, 2) - f(1 - hh, 2)) / (2 * hh) - fx(1, 2)) < 1e-6 and abs((f(1, 2 + hh) - f(1, 2 - hh)) / (2 * hh) - fy(1, 2)) < 1e-6
VIS["s1"] = [chart("slices", "line", "Two slices of f(x, y) = x²y through the point (1, 2)",
    "Two curves against t from 0 to 2. Freezing y = 2 and moving x gives 2t², whose slope at t = 1 is 4, the partial derivative f_x. Freezing x = 1 and moving y gives t, whose slope is 1, the partial f_y.",
    t, [series("f(t, 2) = 2t²: slope %d at t = 1 is fₓ" % fx(1, 2), f(t, 2)), series("f(1, t) = t: slope %d is fᵧ" % fy(1, 2), f(1, t), "alt")], at=0, xlab="t", ylab="value", marks=[{"x": 1, "label": "the point (1, 2)"}],
    caption="A partial derivative is the slope of one slice, with the other variable frozen. The two slices at the same point generally have different slopes.")]
h = np.round(np.linspace(-0.5, 0.5, 41), 3)
ex = f(1 + h, 2 + h) - f(1, 2); dz = fx(1, 2) * h + fy(1, 2) * h; assert abs(dz[-1] - 2.5) < 1e-9 and abs(ex[-1] - 3.625) < 1e-9
VIS["s4"] = [chart("total-differential", "line", "Exact change Δz and total differential dz, x and y both up by h",
    "Two curves against h from -0.5 to 0.5 for f = x squared times y at (1, 2): the exact change Δz curves, the total differential dz = 5h is a straight line, and they touch at h = 0 and agree closely for small h.",
    h, [series("exact Δz = f(1 + h, 2 + h) − f(1, 2)", ex), series("dz = fₓh + fᵧh = 5h", dz, "alt")], at=0, xlab="h (the step in x and in y)", ylab="change in z",
    caption="dz is the tangent-plane estimate. At h = 0.1 the exact change is %.3f and dz is %.3f; at h = 0.5 they are %.3f and %.3f." % (f(1.1, 2.1) - 2, dz[list(h).index(0.1)], ex[-1], dz[-1]))]
tt = 1.3; x_, y_ = tt**2, tt**3; chain = fx(x_, y_) * 2 * tt + fy(x_, y_) * 3 * tt**2
num = ((tt + hh)**7 - (tt - hh)**7) / (2 * hh); assert abs(chain - 7 * tt**6) < 1e-9 and abs(num - chain) / chain < 1e-6
VIS["s4"].append(steps("chain-run", "The chain rule on f = x²y with x = t², y = t³",
    "Four steps: partials fx = 2xy and fy = x², path rates 2t and 3t², weight and add to get 4t⁶ + 3t⁶ = 7t⁶, and check against z = t⁷.",
    [("Partials", None, "fₓ = 2xy = 2t⁵,  fᵧ = x² = t⁴"), ("Path rates", None, "dx/dt = 2t,  dy/dt = 3t²"),
     ("Weight and add", "Each partial times the rate of its own input.", "dz/dt = 2t⁵·2t + t⁴·3t² = 4t⁶ + 3t⁶ = 7t⁶"),
     ("Check by substituting first", "Substituting gives z = (t²)²·t³ = t⁷, so dz/dt = 7t⁶.", "at t = 1.3: %.4f" % chain)], at=1))
th = np.radians(np.arange(0, 361, 5)); g = np.array([fx(1, 2), fy(1, 2)], float); D = g[0] * np.cos(th) + g[1] * np.sin(th)
ga = np.degrees(np.arctan2(g[1], g[0])); assert abs(D.max() - np.hypot(*g)) < 0.01 and abs(ga - 14.036) < 0.01
VIS["s10"] = [chart("directional", "line", "Directional derivative of x²y at (1, 2) as the direction turns",
    "Curve of the directional derivative against direction angle from 0 to 360 degrees. It is the sine-like curve 4cosθ + sinθ, peaks near %.1f degrees at about %.3f, the length of the gradient, and is zero in the two perpendicular directions." % (ga, np.hypot(*g)),
    np.degrees(th), [series("Dᵤf = 4cosθ + sinθ", D)], at=1, xlab="direction θ (degrees)", ylab="rate of change", hline=[{"y": 0}],
    marks=[{"x": round(float(ga), 2), "label": "gradient direction %.1f°" % ga}],
    caption="The highest point is |∇f| = √17 = %.3f, reached along the gradient. The curve is zero at %.1f° and %.1f°, perpendicular to it: along the level curve." % (np.hypot(*g), ga + 90, ga + 270))]
write("seed/lesson_ma10.json", VIS, "1.10", "visuals added: slices, total differential, chain rule run, directional derivative; computed with numpy.")
