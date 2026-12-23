#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t11 (characteristic functions), seed/lesson_pr11.json. Method: docs/VISUALS.md."""
import sys
from math import exp, sin, cos, sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s2 blocks[3]: same variance, different characteristic functions
t = grid(0, 8, 80)
a = sqrt(3)                                     # Uniform(-a, a) has variance a^2/3 = 1
norm = lambda s: exp(-s * s / 2)
unif = lambda s: 1.0 if s == 0 else sin(a * s) / (a * s)
assert abs(a * a / 3 - 1) < 1e-12
h = 0.02
assert abs((norm(h) - 1) / (h * h / 2) + 1) < 1e-3 and abs((unif(h) - 1) / (h * h / 2) + 1) < 1e-3     # both curve as 1 - t²/2
assert all(abs(norm(s)) <= 1 and abs(unif(s)) <= 1 for s in t)
# s6: the sum of Bernoulli CFs, Lévy continuity: Binomial(n, 2/n) -> Poisson(2)
import cmath
lam = 2
tt = grid(0, 6, 60)
cb = lambda n, s: (1 - lam / n + (lam / n) * cmath.exp(1j * s))**n
cp = lambda s: cmath.exp(lam * (cmath.exp(1j * s) - 1))
frames = []
for n in (2, 5, 20, 100):
    gap = max(abs(cb(n, s) - cp(s)) for s in tt)
    frames.append(frame("n = %d" % n, [[cb(n, s).real for s in tt], [cp(s).real for s in tt]],
        "n = %d: the largest gap between the two characteristic functions over 0 ≤ t ≤ 6 is %s." % (n, r(gap, 3))))
gaps = [max(abs(cb(n, s) - cp(s)) for s in tt) for n in (2, 5, 20, 100)]
assert gaps == sorted(gaps, reverse=True) and gaps[-1] < 0.06
VIS["s2"] = [chart("same-variance-cf", "line", "Same variance, different shapes: the CFs agree only at the start",
    "Line chart of the characteristic functions of a standard normal, exp(−t²/2), and a uniform on (−√3, √3), sin(√3 t)/(√3 t), for t from 0 to 8. Both start at 1 and curve down identically near 0, then differ: the normal decays smoothly while the uniform oscillates.",
    t, [series("Normal(0, 1)", [norm(s) for s in t]), series("Uniform(−√3, √3), also variance 1", [unif(s) for s in t], "alt")],
    at=3, xlab="t", ylab="φ(t)", ymin=-0.4, ymax=1.05,
    caption="Both curve like 1 − t²/2 at the origin: the second derivative gives E(X²) = 1 for each. Beyond the origin the CF carries the rest of the shape, and it never exceeds 1 in size.")]
bnd = [1.0, 2.0, 4.0]
tw = grid(0, 6, 120)
frames_u = [frame("a = %s" % a_, [[1.0 if s == 0 else sin(a_ * s) / (a_ * s) for s in tw]],
                  "Uniform(−%s, %s): the first zero is at t = π/%s = %s." % (a_, a_, a_, r(3.141592653589793 / a_, 3))) for a_ in bnd]
VIS["s2"].append(chart("uniform-cf", "line", "A wider uniform gives a narrower characteristic function",
    "Line chart of sin(at)/(at) for t from 0 to 6, animated over a = 1, 2 and 4. As a grows the curve drops to zero sooner: the first zero is at pi over a, which is 3.142, 1.571 and 0.785.",
    tw, [series("φ(t) for Uniform(−a, a)", frames_u[0]["series"][0]["y"])], at=3, xlab="t", ylab="φ(t)", ymin=-0.4, ymax=1.05, frames=frames_u, ms=1400,
    caption="Press play. A distribution spread over a wide interval has a CF concentrated near t = 0, and the reverse."))
VIS["s6"] = [chart("levy", "line", "Lévy continuity, seen: Binomial(n, 2/n) characteristic functions approach the Poisson(2) one",
    "Line chart of the real part of the characteristic function of a binomial with n trials and success probability 2 over n, animated over n = 2, 5, 20 and 100, against the Poisson(2) characteristic function. The curves draw together as n grows.",
    tt, [series("Binomial(n, 2/n)", frames[0]["series"][0]["y"]), series("Poisson(2)", frames[0]["series"][1]["y"], "alt")],
    at=2, xlab="t", ylab="real part of φ(t)", ymin=-1, ymax=1.05, frames=frames, ms=1400,
    caption="Press play. The pointwise convergence of the CFs is the picture; the theorem says distributions converge too.")]

write("seed/lesson_pr11.json", VIS, "1.1",
      "visuals added (visuals_pr11.py): the normal and uniform CFs at equal variance, the uniform CF over its width, and the binomial CF converging to the Poisson CF. Asserts the common 1 - t^2/2 curvature at 0, |phi| at most 1, uniform variance 1 at a = sqrt 3, and the CF gap shrinking with n.")
