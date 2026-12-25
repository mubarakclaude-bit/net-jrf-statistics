#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t7 (Jensen, Markov, Chebyshev, Cauchy-Schwarz), seed/lesson_pr7.json. Method: docs/VISUALS.md."""
import sys
from math import exp, log
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[0]: Jensen on X in {1, 3}
xs = grid(0.5, 3.5, 60)
g = lambda x: 1 / x
chord = lambda x: F(1) + (F(1, 3) - 1) * (F(x).limit_denominator(1000) - 1) / 2
EX = F(1, 2) * 1 + F(1, 2) * 3
EgX = F(1, 2) * 1 + F(1, 2) * F(1, 3)
assert EX == 2 and g(EX) == F(1, 2) and EgX == F(2, 3) and EgX > g(EX) and chord(2) == EgX
VIS["s1"] = [chart("jensen-chord", "line", "Why E(1/X) is larger: the chord sits above the curve",
    "Line chart of 1/x from 0.5 to 3.5 with the straight chord joining the points at x = 1 and x = 3. At the midpoint x = 2 the curve is at 0.5 and the chord at 0.667.",
    xs, [series("1/x", [g(x) for x in xs]), series("chord from (1, 1) to (3, 1/3)", [chord(x) for x in xs], "alt")],
    at=1, xlab="x", ylab="value", ymin=0, ymax=2.2, marks=[{"x": 2, "label": "E(X) = 2"}],
    caption="Averaging the two end values gives the chord's height, 2/3, at the midpoint. Applying 1/x to the mean gives the curve's height, 0.5. "
            "A convex curve lies below its chords, so E(g(X)) is at least g(E(X)).")]

# s3: Markov on Exponential(1); tail identity
a_ = grid(1, 6, 40)
for a, tail, bound in ((2, 0.13534, 0.5), (5, 0.00674, 0.2)):
    assert round(exp(-a), 5) == tail and 1 / a == bound
xe = grid(0, 8, 64)
dx = 8 / 64
area = sum(exp(-(k + 0.5) * dx) * dx for k in range(64))
assert abs(area - (1 - exp(-8))) < 1e-3 and abs(area - 1) < 1e-3
VIS["s3"] = [
  chart("markov-slack", "line", "Markov's bound against the true tail, Exponential(1)",
    "Line chart over a from 1 to 6 of Markov's bound 1/a and the true tail exp(−a). At a = 2 the bound is 0.5 against a truth of 0.135, and at a = 5 it is 0.2 against 0.0067.",
    a_, [series("Markov bound E(X)/a = 1/a", [1 / x for x in a_]), series("true P(X ≥ a) = e^(−a)", [exp(-x) for x in a_], "alt")],
    at=2, xlab="a", ylab="probability", ymin=0, ymax=1, marks=[{"x": 2, "label": "a = 2"}],
    caption="The bound falls like 1/a, the truth like e^(−a). The gap widens as a grows: it only needs the mean, so it cannot see how fast this tail dies."),
  chart("tail-area", "area", "E(X) is the area under the survival function",
    "Area chart of the survival function e^(−x) for Exponential(1) from 0 to 8. The shaded area under the curve is 1, which is E(X).",
    xe, [series("1 − F(x) = e^(−x)", [exp(-x) for x in xe])], at=5, xlab="x", ylab="survival", ymin=0, ymax=1,
    shade={"from": 0, "to": 8, "series": 0, "label": "area = 1 = E(X)"},
    caption="Slice the area into vertical strips and you get ∫(1 − F). Slice the same region the other way and you get ∫x f(x)dx. Both are E(X).")]

# s7 blocks[0]: extremal three-point distribution at k = 2
k = 2
pm = F(1, 2 * k * k)
mass = [pm, 1 - 2 * pm, pm]
assert mass == [F(1, 8), F(3, 4), F(1, 8)] and sum(mass) == 1
assert sum(m * v * v for m, v in zip(mass, (-2, 0, 2))) == 1 and 2 * pm == F(1, 4) == F(1, k * k)
VIS["s7"] = [chart("extremal-3pt", "bar", "The distribution that attains Chebyshev at k = 2",
    "Bar chart of three masses at −2, 0 and 2: 0.125, 0.75 and 0.125. The distribution has mean 0, variance 1, and probability 0.25 of lying at distance 2 or more.",
    [-2, 0, 2], [series("probability", mass)], at=0, xlabels=["−2", "0", "2"], xlab="value", ylab="probability", ymin=0, ymax=1,
    caption="Variance is exactly 1, and the two outer bars add to 1/4 = 1/k². Push any mass off the outer points and the tail shrinks. "
            "This is the worst case the bound has to cover.")]

# s14: tangent proof of Jensen; Cauchy-Schwarz quadratic
xt = grid(0.5, 3.5, 60)
tan = lambda x: F(1, 2) - F(1, 4) * (F(x).limit_denominator(1000) - 2)
assert all(F(1) / F(x).limit_denominator(1000) >= tan(x) for x in xt)
ts = grid(-1, 4, 50)
EX2, EXY, EY2 = 4, F(3, 2), 1
q = lambda t: EX2 - 2 * t * EXY + t * t * EY2
assert 4 * EXY**2 - 4 * EX2 * EY2 < 0 and min(q(F(t).limit_denominator(1000)) for t in ts) >= 0
assert q(F(3, 2)) == F(7, 4) and all(q(F(t).limit_denominator(1000)) > 0 for t in ts)
VIS["s14"] = [
  chart("tangent-proof", "line", "The tangent at m = E(X) lies under a convex curve",
    "Line chart of 1/x and its tangent line at x = 2, which has height 0.5 there. The curve stays on or above the tangent everywhere from 0.5 to 3.5.",
    xt, [series("g(x) = 1/x", [F(1) / F(x).limit_denominator(1000) for x in xt]), series("tangent at m = 2", [tan(x) for x in xt], "alt")],
    at=2, xlab="x", ylab="value", ymin=0, ymax=2.2, marks=[{"x": 2, "label": "m = E(X)"}],
    caption="Take expectations of the tangent line and its slope term vanishes, leaving g(m). The curve is above the tangent, so E(g(X)) is at least g(m)."),
  chart("cs-quadratic", "line", "Cauchy–Schwarz: a quadratic that never goes below zero",
    "Line chart of E((X − tY)²) = 4 − 3t + t² against t from −1 to 4. It is a parabola with its lowest point 1.75 at t = 1.5, above the zero line, so it has no real roots.",
    ts, [series("E((X − tY)²)", [q(F(t).limit_denominator(1000)) for t in ts])], at=3, xlab="t", ylab="value", ymin=-1, ymax=9,
    hline=[{"y": 0, "label": "zero"}], marks=[{"x": 1.5, "label": "lowest point 1.75"}],
    caption="Here E(X²) = 4, E(Y²) = 1 and E(XY) = 1.5. The curve never reaches zero, so the discriminant is negative: 4(1.5)² − 4(4)(1) = −7. "
            "Equality would need the curve to touch zero.")]

write("seed/lesson_pr7.json", VIS, "1.10",
      "visuals added (visuals_pr7.py): Jensen's chord and tangent for 1/x, Markov against the Exponential(1) tail, the tail area, the extremal three-point distribution and the Cauchy-Schwarz quadratic. Asserts E(1/X) = 2/3 > 0.5, the Markov values at a = 2 and 5, the three masses 1/8, 3/4, 1/8 with variance 1, the tangent below the curve, and a negative discriminant.")
