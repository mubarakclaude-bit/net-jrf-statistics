# -*- coding: utf-8 -*-
"""Visuals for maths-t9 (Taylor, L'Hopital, uniform continuity), seed/lesson_ma9.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from math import factorial, e
from visuals_lib import *
VIS = {}
x = np.round(np.linspace(-3, 3, 121), 3); lo, hi = -4, 12
T = lambda n, t: sum(t**k / factorial(k) for k in range(n + 1))
fr = [frame("n = %d" % n, [np.clip(T(n, x), lo, hi), np.clip(np.exp(x), lo, hi)],
            "Degree %d: at x = 1 it gives %.4f against e = %.4f; at x = −3 it gives %.3f against e⁻³ = %.3f." % (n, T(n, 1), e, T(n, -3), np.exp(-3))) for n in range(0, 7)]
assert abs(T(6, 1) - e) < 0.001
VIS["s2"] = [chart("taylor-exp", "line", "Taylor polynomials of eˣ at 0, degree 0 to 6",
    "Animated chart over x from -3 to 3: as the degree rises from 0 to 6 the polynomial hugs the curve e^x on a wider and wider stretch around 0, and misses worst far from 0 (clipped at -4 and 12).",
    x, [series("Tₙ(x)", fr[0]["series"][0]["y"]), series("eˣ", fr[0]["series"][1]["y"], "alt")], at=0, xlab="x", ylab="value (clipped)", ymin=lo, ymax=hi, frames=fr, ms=1200,
    caption="Press play. Each added term fixes the fit a little further from 0. Near x = 0 the fit is excellent at once; the error grows with |x − a|.")]
ns = list(range(0, 9)); act = [abs(e - T(n, 1)) for n in ns]; bd = [e / factorial(n + 1) for n in ns]
assert all(a <= b + 1e-15 for a, b in zip(act, bd))
VIS["s2"].append(chart("remainder-bound", "line", "Remainder at x = 1 for eˣ: actual error and the Lagrange bound",
    "Two curves against degree n from 0 to 8. The actual error |e − Tₙ(1)| stays below the bound e/(n+1)!; at n = 4 they are %.4f and %.4f." % (act[4], bd[4]),
    ns, [series("actual error", act), series("bound M/(n+1)!, M = e", bd, "alt")], at=2, xlab="degree n", ylab="error", ymin=0,
    caption="The bound is not exact but it is safe, and it shrinks as fast as the true error. Use it to choose n for a target accuracy."))
xs = np.linspace(-2 * np.pi, 2 * np.pi, 161); S = lambda n, t: sum((-1)**k * t**(2 * k + 1) / factorial(2 * k + 1) for k in range(n + 1))
def reach(n):
    t = np.linspace(0, 2 * np.pi, 2001); bad = np.where(np.abs(S(n, t) - np.sin(t)) > 0.05)[0]
    return t[bad[0]] if len(bad) else 2 * np.pi
fr = [frame("up to x^%d" % (2 * n + 1), [np.clip(S(n, xs), -2, 2), np.sin(xs)], "Terms up to degree %d: the error stays under 0.05 out to |x| = %.1f." % (2 * n + 1, reach(n))) for n in range(4)]
assert reach(0) < reach(1) < reach(2) < reach(3)
assert abs(S(3, 1.9) - np.sin(1.9)) < 1e-3 and abs(S(0, 1.9) - np.sin(1.9)) > 0.01
VIS["s4"] = [chart("taylor-sin", "line", "Maclaurin polynomials of sin x: x, then x − x³/3!, and so on",
    "Animated chart of sin x from -2π to 2π with the Taylor polynomial of degree 1, 3, 5 and 7, clipped at ±2. The polynomial follows the sine over a wider range each time.",
    xs, [series("polynomial", fr[0]["series"][0]["y"]), series("sin x", fr[0]["series"][1]["y"], "alt")], at=1, xlab="x", ylab="value (clipped at ±2)", ymin=-2, ymax=2, frames=fr, ms=1300,
    caption="Each odd term lets the curve bend one more time. Outside the stretch it follows, the polynomial leaves the picture.")]
xl = np.round(np.concatenate([np.linspace(-3, -0.1, 30), np.linspace(0.1, 3, 30)]), 3)
VIS["s6"] = [chart("lhopital-ratios", "line", "0/0 at x = 0: sin x / x and the ratio of derivatives cos x / 1",
    "Two curves for x from -3 to 3 with x = 0 left out. Both sin(x)/x and cos(x)/1 approach 1 as x goes to 0, although they differ elsewhere.",
    xl, [series("f/g = sin x / x", np.sin(xl) / xl), series("f′/g′ = cos x", np.cos(xl), "alt")], at=0, xlab="x", ylab="value", marks=[{"x": 0, "label": "x = 0: both → 1"}],
    caption="The two ratios are different functions but have the same limit at the 0/0 point. That is all the rule claims: the limits agree, not the functions.")]
xg = np.linspace(0, 10, 101); need = np.sqrt(xg**2 + 1) - xg
assert abs(need[0] - 1) < 1e-12 and need[-1] < 0.06
VIS["s10"] = [chart("delta-needed", "line", "Largest δ that keeps |f(x + δ) − f(x)| ≤ 1",
    "Two curves against x from 0 to 10. For f(x) = 2x the allowed δ is constant at 0.5. For f(x) = x² the allowed δ falls from 1 at x = 0 to about %.3f at x = 10." % need[-1],
    xg, [series("f(x) = 2x: δ = 0.5 for all x", [0.5] * len(xg)), series("f(x) = x²: δ shrinks like 1/(2x)", need, "alt")], at=1, xlab="x", ylab="δ allowed", ymin=0, ymax=1.1,
    caption="Uniform continuity needs one positive δ below the whole curve. The line has one; for x² the curve falls towards 0, so no single δ works.")]
write("seed/lesson_ma9.json", VIS, "1.10", "visuals added: Taylor exp and sin animations, remainder bound, L'Hopital ratios, delta needed; computed with numpy.")
