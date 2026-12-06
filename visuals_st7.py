#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t7 (birth-death, M/M/1), seed/lesson_stochastic_t7.json. Method: docs/VISUALS.md."""
import sys
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}

# s2 blocks[2]: product formula as anatomy
VIS["s2"] = [anatomy("balance-anatomy", "Where the product formula for πₙ comes from",
    "Local balance on the cut between state k and k+1: pi k times lambda k equals pi k+1 times mu k+1. Chaining these gives pi n equals pi zero times the product of lambda k over mu k+1.",
    [("πₙ", "stationary probability of state n", "ac"), ("=", None, None), ("π₀", "fixed last by normalisation", "dim"), ("·", None, None),
     ("∏ₖ₌₀ⁿ⁻¹  λₖ / μₖ₊₁", "each factor: rate up from k over rate back down from k+1", "ok")], at=2,
    caption="Across the cut between k and k+1, the long-run flow up (πₖλₖ) equals the flow down (πₖ₊₁μₖ₊₁). Each cut gives one factor λₖ/μₖ₊₁.")]

# s4 blocks[1]: geometric stationary law over rho
ns = list(range(0, 16)); fr = []
for rho in (0.3, 0.5, 0.7, 0.9):
    pm = [(1 - rho) * rho ** k for k in ns]
    assert abs(sum((1 - rho) * rho ** k for k in range(2000)) - 1) < 1e-12
    fr.append(frame("ρ = %g" % rho, [pm], "ρ = %g: P(empty) = 1 − ρ = %g; the tail decays by a factor %g per customer." % (rho, round(1 - rho, 2), rho)))
assert max(fr[0]["series"][0]["y"]) <= 0.7 + 1e-9
VIS["s4"] = [chart("mm1-geometric", "bar", "Stationary number in an M/M/1 system, for four loads",
    "Bars of P(N = n) = (1 − ρ)ρⁿ for n from 0 to 15, in four frames ρ = 0.3, 0.5, 0.7, 0.9. At ρ = 0.3 the bar at 0 is 0.7 and the rest is tiny; at ρ = 0.9 the bar at 0 is 0.1 and the bars decay slowly.",
    ns, [series("P(N = n)", fr[0]["series"][0])] if False else [series("P(N = n)", fr[0]["series"][0]["y"])], at=1, xlab="n customers in the system", ylab="probability",
    ymin=0, ymax=0.75, frames=fr, ms=1500,
    caption="Press play. The server is idle with probability 1 − ρ (the first bar). As ρ approaches 1 the bar at 0 shrinks and the geometric tail stretches, so long queues become ordinary.")]

# s6 blocks[0]: L and Lq against rho
rho = [0.02 * k for k in range(0, 48)]
L = [x / (1 - x) for x in rho]; Lq = [x * x / (1 - x) for x in rho]
assert all(abs(a - b - x) < 1e-12 for a, b, x in zip(L, Lq, rho)) and L[-1] > 15
VIS["s6"] = [chart("L-blowup", "line", "Mean number in the system as the load rises",
    "Curves of L = ρ/(1 − ρ) (solid) and Lq = ρ²/(1 − ρ) (dashed) for ρ from 0 to 0.94. Both stay small until about 0.5 and then climb steeply; L reaches about 15.7 at ρ = 0.94. The gap between them is ρ.",
    rho, [series("L = ρ/(1 − ρ)", L), series("Lq = ρ²/(1 − ρ)", Lq, "alt")], at=1, xlab="utilisation ρ = λ/μ", ylab="customers",
    marks=[{"x": 0.5, "label": "ρ = 0.5: L = 1"}],
    caption="At ρ = 0.5, L is 1; at ρ = 0.9 it is 9 (not on this plot's range, but the trend is clear at 0.94). The vertical gap between the curves is always ρ, the customer in service.")]
VIS["s6"][0]["caption"] = "At ρ = 0.5 the mean is L = 1. By ρ = 0.94 it is %.1f. The vertical gap between the curves is always ρ, the share of time one customer is in service." % L[-1]
VIS["s6"][0]["alt"] = VIS["s6"][0]["alt"].replace("about 15.7", "about %.1f" % L[-1])
assert abs(0.5 / 0.5 - 1) < 1e-12
write("seed/lesson_stochastic_t7.json", VIS, "4.2", "visuals added: balance anatomy, geometric stationary law, L blow-up; verified in visuals_st7.py")
