# -*- coding: utf-8 -*-
"""Visuals for maths-t7 (Riemann, improper integrals), seed/lesson_ma7.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
def Fin(p, R):     # integral of x^-p from 1 to R
    return np.log(R) if p == 1 else (1 - R**(1 - p)) / (p - 1)
def num(p, R, n=200001):
    t = np.linspace(1, R, n); y = t**-p; return float(((y[1:] + y[:-1]) / 2 * np.diff(t)).sum())
assert abs(num(2, 50) - Fin(2, 50)) < 1e-6 and abs(num(1, 50) - Fin(1, 50)) < 1e-4
R = np.linspace(1, 40, 79)
VIS["s11"] = [chart("area-to-R", "line", "Area under x⁻ᵖ from 1 to R, for three decay rates",
    "Three accumulating areas against R up to 40: for 1/x the area is ln R and keeps growing, reaching %.2f; for x^-1.5 it levels off towards 2; for 1/x² it levels off towards 1." % np.log(40),
    R, [series("1/x: ln R, no limit", Fin(1, R)), series("x⁻¹·⁵: tends to 2", Fin(1.5, R), "alt"), series("1/x²: tends to 1", Fin(2, R), "aux")],
    at=1, xlab="R", ylab="area from 1 to R", hline=[{"y": 1, "label": "limit for p = 2"}, {"y": 2, "label": "limit for p = 1.5"}],
    caption="All three integrands tend to zero. Only the area for p = 1 never settles. p > 1 is the dividing line.")]
fr = []
for p in (0.5, 1, 1.5, 2, 3):
    y = np.clip(Fin(p, R), 0, 12); lim = "tends to %s" % (round(1 / (p - 1), 3) if p > 1 else "no limit")
    fr.append(frame("p = %g" % p, [y], "p = %g: area from 1 to R %s%s." % (p, lim, "; it diverges" if p <= 1 else "; it converges")))
assert abs(Fin(3, 1e9) - 0.5) < 1e-9
VIS["s4"] = [chart("p-at-infinity", "line", "∫₁ᴿ x⁻ᵖ dx as R grows, played over p",
    "Animated line chart of the area from 1 to R for p = 0.5, 1, 1.5, 2 and 3, R up to 40. For p of 1 or less the curve keeps rising; for p above 1 it flattens at 1/(p - 1).",
    R, [series("area", fr[0]["series"][0]["y"])], at=1, xlab="R", ylab="area (clipped at 12)", ymin=0, ymax=12, frames=fr, ms=1300,
    caption="Press play. For p = 0.5 and p = 1 the curve never levels. From p = 1.5 on it flattens at 1/(p − 1): 2, 1, 0.5.")]
E = np.logspace(-3, 0, 61); fr = []
for p in (0.25, 0.5, 0.75, 1, 1.5):
    I = np.log(1 / E) if p == 1 else (1 - E**(1 - p)) / (1 - p)
    fr.append(frame("p = %g" % p, [np.clip(I, 0, 12)], "p = %g: area from ε to 1 as ε shrinks %s." % (p, "tends to %.3g" % (1 / (1 - p)) if p < 1 else "grows without bound")))
VIS["s6"] = [chart("p-near-zero", "line", "∫ᵋ¹ x⁻ᵖ dx as the cut-off ε shrinks to 0, played over p",
    "Animated chart of the area from epsilon to 1 against epsilon from 0.001 to 1, for p = 0.25, 0.5, 0.75, 1 and 1.5. For p below 1 the area levels off at 1/(1 - p) as epsilon shrinks; for p of 1 or more it keeps growing.",
    E, [series("area", fr[0]["series"][0]["y"])], at=0, xlab="ε (read right to left: ε → 0)", ylab="area (clipped at 12)", ymin=0, ymax=12, frames=fr, ms=1300,
    caption="Here the danger is at 0, so the rule flips: converges only for p < 1. For p = 0.5 the area tends to 2; for p = 1 and above it grows without limit.")]
Xg = np.linspace(1, 6, 101); f = 1 / (1 + Xg**2); g = 1 / Xg**2
assert (f <= g).all() and abs(np.pi / 2 - np.pi / 4 - np.pi / 4) < 1e-12
VIS["s8"] = [chart("direct-comparison", "line", "Direct comparison: 1/(1 + x²) ≤ 1/x² for x ≥ 1",
    "Two curves for x from 1 to 6. The solid curve 1/(1+x²) stays below the dashed curve 1/x² everywhere. The integral of 1/x² from 1 to infinity is 1, so the smaller one converges too, to π/4 = 0.7854.",
    Xg, [series("f = 1/(1 + x²)", f), series("g = 1/x²", g, "alt")], at=0, xlab="x", ylab="value",
    caption="Area under the dashed curve is 1 (finite), so the area under the solid curve, which is trapped beneath it, is finite. It equals π/4 = %.4f." % (np.pi / 4))]
Fx = lambda t: -1 / t
naive = Fx(1) - Fx(-1); assert naive == -2
VIS["s6"].append(steps("interior-singularity", "Interior singularity: ∫₋₁¹ x⁻² dx",
    "Four steps: spot the singularity at 0, split there, test each half, and conclude it diverges even though a naive antiderivative gives a negative number.",
    [("Spot the singularity", "x⁻² is unbounded at 0, which is inside [−1, 1].", None), ("Split at 0", "Each half is a separate one-sided improper integral.", "∫₋₁⁰ + ∫₀¹"),
     ("Test each half", "∫₀¹ x⁻² dx has p = 2 ≥ 1, so it diverges; so does the other half by symmetry.", None),
     ("Do not plug in blindly", "Using F(x) = −1/x straight through gives F(1) − F(−1) = %d, a negative answer for a positive integrand, which is impossible." % naive, None)],
    at=2))
write("seed/lesson_ma7.json", VIS, "1.10", "visuals added: area to R, p-integral animations (infinity and zero), comparison, interior singularity; computed with numpy.")
