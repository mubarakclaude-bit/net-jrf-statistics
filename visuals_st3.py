#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t3 (first passage), seed/lesson_stochastic_t3.json. Method: docs/VISUALS.md."""
import sys
import numpy as np
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}

# s1 body[0]: first arrival f(n) versus being there at time n, p13(n). 3-state chain, target state 3.
P = np.array([[.5, .3, .2], [.2, .5, .3], [.3, .3, .4]])
N = 12
Q = P[:2, :2]; b = P[:2, 2]                       # taboo matrix: avoid state 3 until the last step
f = [float(np.linalg.matrix_power(Q, n - 1)[0] @ b) for n in range(1, N + 1)]
p = [np.linalg.matrix_power(P, n)[0, 2] for n in range(1, N + 1)]
p33 = [np.linalg.matrix_power(P, n)[2, 2] for n in range(0, N + 1)]
for n in range(1, N + 1):                         # first-passage decomposition p13(n) = sum_k f(k) p33(n-k)
    assert abs(p[n - 1] - sum(f[k - 1] * p33[n - k] for k in range(1, n + 1))) < 1e-12 and f[n - 1] <= p[n - 1] + 1e-15
h = np.linalg.solve(np.eye(2) - Q, np.ones(2))
assert sum(f) > 0.96 and sum(f) < 1 and abs(h[0] - 4.2105) < 1e-3 and f[0] == P[0, 2]
VIS["s1"] = [chart("first-vs-occupancy", "bar", "Being in state 3 at time n is not the same as arriving there at time n",
    "Bars by n from 1 to 12 for a three-state chain started in state 1: the probability of first reaching state 3 at time n (solid) and of being in state 3 at time n (dashed). The dashed bars are never lower and level off near 0.3 while the solid ones shrink steadily from 0.2 to about 0.01.",
    list(range(1, N + 1)), [series("first arrival at n", f), series("in state 3 at n", p, "alt")], at=0,
    xlab="n", ylab="probability", ymin=0, ymax=0.4,
    caption="The solid bars shrink steadily, and the twelve shown already add to more than 0.96 (the chain reaches state 3 for sure, in the end). The dashed bars count every visit, "
            "including returns after a first arrival, so they stay up.")]

# s2 blocks[1]: expected hitting time method, fresh chain (1 -> 2 w.p. 1/4, 1 -> 3 w.p. 3/4; 2 -> 1 w.p. 1/2, 2 -> 3 w.p. 1/2)
h1, h2 = F(10, 7), F(12, 7)
assert h1 == 1 + F(1, 4) * h2 and h2 == 1 + F(1, 2) * h1
VIS["s2"] = [steps("hitting-steps", "Expected time to hit a target: four moves",
    "Steps for a chain with states 1 and 2 and target 3. Write h3 = 0, the two first-step equations, substitute, and solve to h1 = 10/7 and h2 = 12/7.",
    [("Fix the boundary", "The target costs nothing more once reached.", "h₃ = 0"),
     ("Count one step, then look ahead", "From each other state, add 1 and average over where you land. Chain: 1→2 (1/4), 1→3 (3/4); 2→1 (1/2), 2→3 (1/2).",
      "h₁ = 1 + ¼h₂ + ¾·0,   h₂ = 1 + ½h₁ + ½·0"),
     ("Substitute", "Put h₂ into the first equation.", "h₁ = 1 + ¼(1 + ½h₁) = 5/4 + h₁/8"),
     ("Solve and check", "7/8 h₁ = 5/4, so h₁ = 10/7 ≈ 1.43. Then h₂ = 1 + 5/7 = 12/7.", "h₁ = 10/7,  h₂ = 12/7")], at=1)]

# boundary values differ. In s2: a guided scene does not print the paragraph this was placed after, so nobody saw it
VIS["s2"].append(compare("g-vs-h", "A hitting probability and an expected hitting time",
    "Two columns comparing hitting probability g and expected hitting time h: boundary g equals 1 versus h equals 0, range between 0 and 1 versus zero to infinity, and the equation form.",
    [("Hitting probability gᵢ", "ac", ["Boundary: gⱼ = 1", "Lies in [0, 1]", "gᵢ = Σₖ pᵢₖ gₖ (no +1: nothing is counted)", "Answers: will it get there?"]),
     ("Expected time hᵢ", "ok", ["Boundary: hⱼ = 0", "Any value ≥ 0, possibly infinite", "hᵢ = 1 + Σₖ pᵢₖ hₖ (each step costs 1)", "Answers: how long if it does?"])], at=2))
write("seed/lesson_stochastic_t3.json", VIS, "4.12", "visuals added: first arrival vs occupancy, hitting-time steps, g vs h; verified in visuals_st3.py")
