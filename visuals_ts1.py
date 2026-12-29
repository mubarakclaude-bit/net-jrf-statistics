#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t1 (stationarity and invertibility), seed/lesson_ts1.json. Method: docs/VISUALS.md."""
import sys
from math import sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}

# s1 body[2]: rho1 = -theta/(1+theta^2) is unchanged by theta -> 1/theta
rho = lambda t: -t / (1 + t * t)
ths = [F(k, 10) for k in range(1, 41)]
assert rho(F(1, 2)) == rho(F(2)) == F(-2, 5)
assert all(rho(t) == rho(1 / t) for t in ths)
assert min(rho(t) for t in ths) == F(-1, 2) and rho(F(1)) == F(-1, 2)
VIS["s1"] = [
  chart("rho1-vs-theta", "line", "An MA(1)'s lag-1 autocorrelation, for θ from 0.1 to 4",
    "Line chart of rho one equal to minus theta over one plus theta squared, for theta from 0.1 to 4. It dips to minus 0.5 at theta equal to 1 and rises on both sides. The values at theta 0.5 and theta 2 are both minus 0.4.",
    ths, [series("ρ₁ = −θ/(1 + θ²)", [rho(t) for t in ths])], at=2, xlab="θ", ylab="ρ₁", ymin=-0.6, ymax=0,
    marks=[{"x": 0.5, "label": "θ = 0.5"}, {"x": 2, "label": "θ = 2"}],
    caption="θ = 0.5 and θ = 2 sit at the same height, −0.4. Every θ has a partner 1/θ on the other side of the dip at θ = 1, "
            "so the data cannot tell the pair apart. Only one of each pair has |θ| < 1."),
]

# s1 body[0]: how a unit shock is carried forward, phi^k
frames = []
for ph, txt in ((F(1, 2), "damped quickly"), (F(9, 10), "damped slowly"), (F(1), "never damped: a unit root"), (F(6, 5), "amplified: explosive")):
    y = [ph ** k for k in range(11)]
    frames.append(frame("φ = %s" % r(ph, 2), [y], "φ = %s: after ten steps a unit shock is worth %s (%s)." % (r(ph, 2), r(y[-1], 3), txt)))
assert (F(6, 5)) ** 10 > 6 and F(1, 2) ** 10 < F(1, 1000) and F(1) ** 10 == 1
VIS["s1"].append(chart("shock-carried", "line", "A unit shock carried forward k steps in an AR(1)",
    "Line chart of phi to the power k against k from 0 to 10. For phi 0.5 it falls to nearly zero, for 0.9 it falls slowly, for 1 it stays at 1, and for 1.2 it climbs to about 6.2 after ten steps.",
    list(range(11)), [series("effect of the shock after k steps, φᵏ", frames[0]["series"][0]["y"])], at=0, xlab="k, steps after the shock",
    ylab="effect of the shock", ymin=0, ymax=7, frames=frames, ms=1300,
    caption="Press play and watch the curve as φ crosses 1. Below 1 the shock fades and the variance is finite. At 1 it stays forever. Above 1 it grows, so there is no stable distribution."))

# s3 blocks[2]: the triangle seen from the side: upper edge 1 - |phi1|, lower edge -1
up = lambda a: 1 - abs(a)
xs = [F(k, 10) for k in range(-20, 21)]
assert up(F(6, 5)) == F(-1, 5) and F(-2, 5) < up(F(6, 5)) and not (F(-1, 5) < up(F(6, 5)))
assert up(F(0)) == 1 and up(F(2)) == -1 and up(F(-2)) == -1          # vertices (0,1), (2,-1), (-2,-1)
VIS["s3"] = [chart("triangle-edges", "line", "The stationarity triangle: how high φ₂ may go at each φ₁",
    "Line chart of the triangle's two edges. The upper edge, one minus the absolute value of phi one, peaks at 1 when phi one is 0 and falls to minus 1 at phi one equal to 2 and to minus 2. The lower edge is the flat line at minus 1. At phi one equal to 1.2 the upper edge is minus 0.2.",
    xs, [series("upper edge: φ₂ must stay below 1 − |φ₁|", [up(a) for a in xs]), series("lower edge: φ₂ must stay above −1", [F(-1)] * len(xs), "alt")],
    at=2, xlab="φ₁", ylab="φ₂", ymin=-1.2, ymax=1.2, marks=[{"x": 1.2, "label": "φ₁ = 1.2: φ₂ must be below −0.2"}],
    caption="A pair (φ₁, φ₂) is stationary when it lies between the two lines. At φ₁ = 1.2 the ceiling is −0.2: φ₂ = −0.4 is under it, "
            "φ₂ = −0.2 is exactly on it, and that is the unit root.")]

# s3 blocks[5]: two polynomials, same condition
VIS["s3"].append(compare("two-parts", "An ARMA process has two parts, each with its own condition",
    "Three columns: the AR part and stationarity, the MA part and invertibility, and what the two together give.",
    [("AR part: stationarity", "ac", ["Polynomial φ(B) = 1 − φ₁B − ⋯ − φₚBᵖ", "All roots of φ(B) = 0 outside the unit circle", "AR(1): |φ| < 1", "Fails: no finite variance, no ACF"]),
     ("MA part: invertibility", "ok", ["Polynomial θ(B) = 1 − θ₁B − ⋯ − θ_q B^q", "All roots of θ(B) = 0 outside the unit circle", "MA(1): |θ| < 1", "Fails: shocks not recoverable, parameters not identified"]),
     ("Together", "och", ["Same inequalities, different polynomial", "The two checks are independent", "Four outcomes: both, one, the other, neither"])],
    at=5, caption="Check each part on its own. Passing one says nothing about the other."))

# s7 blocks[0]: partial sums of sigma^2 phi^(2j) converge, to 1/(1-phi^2)
frames = []
J = 31
for ph in (F(1, 2), F(4, 5), F(19, 20)):
    lim = 1 / (1 - ph ** 2)
    ps = [sum(ph ** (2 * j) for j in range(n + 1)) for n in range(J)]
    assert lim == F(1) / (1 - ph * ph) and ps[-1] < lim
    frames.append(frame("φ = %s" % r(ph, 2), [ps, [lim] * J],
        "φ = %s: the sum settles at 1/(1 − φ²) = %s. After %d terms it has reached %s." % (r(ph, 2), r(lim, 4), J, r(ps[-1], 4))))
assert [r(1 / (1 - F(p) ** 2), 4) for p in (F(1, 2), F(4, 5), F(19, 20))] == [1.3333, 2.7778, 10.2564]
VIS["s7"] = [chart("variance-sum", "line", "Adding up σ²φ²ʲ: the variance of the infinite MA converges when |φ| < 1",
    "Line chart of the partial sum of phi to the power 2j, for j up to 30, rising towards a dashed flat line at one over one minus phi squared. For phi 0.5 the limit is 1.3333, for 0.8 it is 2.7778 and for 0.95 it is 10.2564.",
    list(range(J)), [series("partial sum of φ²ʲ", frames[0]["series"][0]["y"]), series("limit 1/(1 − φ²)", frames[0]["series"][1]["y"], "alt")],
    at=0, xlab="number of terms added, j", ylab="partial sum", ymin=0, ymax=11, frames=frames, ms=1500,
    caption="The solid line is the running sum, the dashed line what it converges to. The closer φ is to 1, the more terms it needs and the higher the limit. At φ = 1 the sum never stops growing.")]

# s14 blocks[2]: real versus complex roots at the two worked points
def roots(p1, p2):
    d = p1 * p1 + 4 * p2
    return d
d1, d2 = roots(F(6, 5), F(-2, 5)), roots(F(6, 5), F(-1, 5))
assert d1 == F(-4, 25) and d2 == F(16, 25)
assert abs(1 / sqrt(0.4) - 1.5811) < 1e-4
assert (1 - 1) * (1 - F(1, 5)) == 0 and F(6, 5) - F(1, 5) == 1        # (1-B)(1-0.2B) = 1 - 1.2B + 0.2B^2, roots 1 and 5
VIS["s14"] = [compare("real-vs-complex", "The two worked points, by the sign of the discriminant φ₁² + 4φ₂",
    "Two columns comparing the point (1.2, -0.4) with complex roots of modulus 1.5811 and the point (1.2, -0.2) with real roots 1 and 5.",
    [("(1.2, −0.4)", "ok", ["Discriminant 1.44 − 1.6 = −0.16, negative", "Roots are a complex pair", "Modulus 1/√0.4 = 1.5811 for both", "|φ₂| = 0.4 < 1, so stationary"]),
     ("(1.2, −0.2)", "bad", ["Discriminant 1.44 − 0.8 = 0.64, positive", "Real roots: 1 and 5", "φ(B) = (1 − B)(1 − 0.2B)", "One root on the unit circle, so not stationary"])],
    at=2, caption="The same φ₁ and a φ₂ that differs by 0.2 land on opposite sides. In the complex case the product of the roots decides, in the real case the edges do.")]

write("seed/lesson_ts1.json", VIS, "1.14",
      "visuals added (visuals_ts1.py) — the lag-1 autocorrelation against θ (θ and 1/θ equal), an animated shock decay over φ, "
      "the triangle's edges against φ₁, a comparison of the AR and MA conditions, an animated partial-sum of the infinite-MA variance, "
      "and the two worked points compared. Asserts rho1(0.5) = rho1(2) = -0.4 and rho1(theta) = rho1(1/theta) on the grid, the minimum -1/2 at theta = 1, "
      "the triangle's vertices and the ceiling -0.2 at phi1 = 1.2, phi^10 for each frame, and the limits 1.3333, 2.7778, 10.2564.")
