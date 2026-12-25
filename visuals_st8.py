#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t8 (branching processes), seed/lesson_stochastic_t8.json. Method: docs/VISUALS.md."""
import sys
import numpy as np
from scipy.optimize import brentq
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}
G = lambda s, m: np.exp(m * (s - 1))                 # Poisson(m) offspring PGF
def qlim(m):
    if m <= 1: return 1.0
    return brentq(lambda s: G(s, m) - s, 0, 1 - 1e-9)
def qseq(m, n):
    q = [0.0]
    for _ in range(n): q.append(float(G(q[-1], m)))
    return q
for m in (0.6, 1.5, 2.0): assert abs(qseq(m, 400)[-1] - qlim(m)) < 1e-6 or m <= 1

# s5 body[1]: PGF anatomy for f(s) = 0.2 + 0.5 s + 0.3 s^2
assert abs(0.2 + 0.5 + 0.3 - 1) < 1e-12
VIS["s5"] = [anatomy("pgf-anatomy", "Reading f(s) = 0.2 + 0.5s + 0.3s²",
    "The polynomial 0.2 plus 0.5 s plus 0.3 s squared, each term labelled: the constant 0.2 is the probability of no offspring, 0.5 of one, 0.3 of two, and the coefficients add to f(1) = 1.",
    [("0.2", "p₀: f(0), the chance of no offspring", "bad"), ("+", None, None), ("0.5 s", "p₁: exactly one offspring", "ac"), ("+", None, None),
     ("0.3 s²", "p₂: exactly two offspring", "ac"), ("=", None, None), ("f(s)", "set s = 1: 0.2 + 0.5 + 0.3 = 1", "ok")], at=3)]   # after blocks[3], "Read the polynomial"

# s7 blocks[1] and blocks[3]: q_n climbing, and the fixed-point picture
ns = list(range(0, 21))
ser = [series("m = 0.8", qseq(0.8, 20)), series("m = 1", qseq(1.0, 20), "alt"), series("m = 1.5", qseq(1.5, 20), "aux")]
assert qseq(1.5, 20)[-1] < qlim(1.5) and abs(qlim(1.5) - 0.4172) < 1e-3
VIS["s7"] = [chart("qn-climb", "line", "Probability of extinction by generation n, Poisson offspring",
    "Three increasing curves of qₙ over generations 0 to 20 with Poisson offspring. For means 0.8 (solid) and 1 (dashed) the curve climbs toward 1, slowly for mean 1. For mean 1.5 (dotted) it levels off near 0.42.",
    ns, ser, at=1, xlab="generation n", ylab="qₙ = P(extinct by n)", ymin=0, ymax=1,
    caption="Each curve is the recursion qₙ₊₁ = f(qₙ) from q₀ = 0. Only the supercritical curve stops below 1, at q = %.3f." % qlim(1.5))]
grid_s = grid(0, 1, 50); fr = []
def stair(m, k=14):
    q = qseq(m, k); xs = [0.0]; ys = [0.0]
    for i in range(k): xs += [q[i], q[i + 1]]; ys += [q[i + 1], q[i + 1]]
    return xs, ys
for m in (0.6, 1.0, 1.5, 2.5):
    sx, sy = stair(m)
    fr.append(frame("mean m = %g" % m, [[G(s, m) for s in grid_s], grid_s, sy],
        ("m = %g: the curve stays above the diagonal until s = 1, so the smallest fixed point is 1 (certain extinction)." % m) if m <= 1
        else "m = %g: the curve crosses the diagonal at s = %.3f, below 1. The staircase from 0 stops there." % (m, qlim(m)),
        marks=[{"x": qlim(m), "label": "q = %.3f" % qlim(m)}], xs=[None, None, sx]))
x0, y0 = stair(0.6)
VIS["s7"].append(chart("fixed-point", "line", "Extinction probability: the smallest fixed point of s = f(s)",
    "Square plot on [0, 1]. Solid: y = f(s) for Poisson offspring. Dashed: the diagonal y = s. Dotted: a staircase from s = 0 bouncing between them. For mean 0.6 it climbs to the corner (1, 1); for means 1.5 and 2.5 it stops at the lower crossing.",
    None, [series("y = f(s)", [G(s, 0.6) for s in grid_s], x=grid_s), series("y = s", grid_s, "alt", x=grid_s), series("iteration q₀ = 0, qₙ₊₁ = f(qₙ)", y0, "aux", x=x0)],
    at=3, equal=True, xmin=0, xmax=1, ymin=0, ymax=1, xlab="s", ylab="y", frames=fr, ms=2000,
    caption="Press play and change the mean. The staircase is the sequence q₀, q₁, q₂, …; it climbs until it meets the diagonal, so it ends at the smallest fixed point. "
            "For mean at most 1 that point is 1; above 1 it is below 1."))
for m in (0.6, 1.0): assert min(G(s, m) - s for s in grid_s[:-1]) > 0     # strictly above diagonal before s = 1

# s9 blocks[3]: compare, with computed extinction probabilities for Poisson offspring
VIS["s9"] = [compare("regimes", "Three regimes and what the mean does and does not decide",
    "Three columns. Subcritical m below 1 and critical m equal to 1: extinction is certain. Supercritical m above 1: extinction probability q is below 1 when p0 is positive, found from s equals f of s. Poisson examples with means 0.8, 1 and 1.5 give 1, 1 and 0.417.",
    [("m < 1: subcritical", "ok", ["Extinction probability 1", "Mean size mⁿ shrinks to 0", "Poisson(0.8): q = 1"]),
     ("m = 1: critical", "och", ["Extinction probability 1 (unless K = 1 always)", "Mean size stays at 1, yet the family dies out", "Poisson(1): q = 1"]),
     ("m > 1: supercritical", "ac", ["Survival has positive probability if p₀ > 0", "Extinction probability is the smallest root of s = f(s)", "Poisson(1.5): q = %.3f" % qlim(1.5)])], at=3,
    caption="The mean sorts the cases; only the fixed-point equation gives the value of q.")]
write("seed/lesson_stochastic_t8.json", VIS, "4.10", "visuals added: PGF anatomy, extinction by generation, fixed-point animation, regimes; verified in visuals_st8.py")
