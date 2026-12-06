#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t4 (classification of states), seed/lesson_stochastic_t4.json. Method: docs/VISUALS.md."""
import sys
from math import gcd
from functools import reduce
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}

# s2 blocks[1]: p00(n) for a period-2 chain and an aperiodic chain
A = np.array([[0, 1, 0], [.5, 0, .5], [0, 1, 0]])         # 0 <-> 1 <-> 2: returns to 0 only at even times
B = np.array([[.5, .5, 0], [.5, 0, .5], [0, 1, 0]])       # self-loop at 0
N = 12
pa = [np.linalg.matrix_power(A, n)[0, 0] for n in range(1, N + 1)]
pb = [np.linalg.matrix_power(B, n)[0, 0] for n in range(1, N + 1)]
per = lambda p: reduce(gcd, [n for n in range(1, N + 1) if p[n - 1] > 1e-12])
assert per(pa) == 2 and per(pb) == 1 and all(pa[n - 1] == 0 for n in range(1, N + 1, 2))
VIS["s2"] = [chart("period-bars", "bar", "Return probabilities p₀₀(n): a period-2 chain and an aperiodic one",
    "Bars of the probability of being back at state 0 after n steps, for n from 1 to 12. Solid bars (period 2) are zero at every odd n and positive at every even n. Dashed bars (self-loop at state 0) are positive at every n.",
    list(range(1, N + 1)), [series("period 2: state 0 reached only by 0→1→0 and longer even routes", pa), series("self-loop at 0 (period 1)", pb, "alt")], at=1,
    xlab="n", ylab="P(back at 0 at time n)",
    caption="Period d(i) = gcd{n : pᵢᵢ(n) > 0}. The solid bars are positive only at 2, 4, 6, …, so the gcd is 2. "
            "One self-loop puts a positive bar at n = 1, so the gcd is 1.")]
VIS["s2"].append(compare("transient-recurrent", "Finite chain: transient and recurrent states side by side",
    "Two columns. Transient states are outside closed classes, the chain leaves and never returns with positive probability. Recurrent states are in a finite closed communicating class and return with probability one.",
    [("Transient", "bad", ["Outside every closed class", "Some route leads out and never comes back", "Visited only finitely often", "Mass drains away from it"]),
     ("Recurrent (finite chain)", "ok", ["Inside a closed communicating class", "Returns with probability 1", "Visited infinitely often", "All states of the class share one period"])], at=2))
VIS["s2"].append(steps("classify-steps", "Classifying a finite chain, in order",
    "Four steps: draw an arrow for each positive entry, split into communicating classes, mark each class closed or open, then take the gcd of return times for each closed class.",
    [("Draw the graph", "An arrow i → j for every pᵢⱼ > 0.", None),
     ("Find the communicating classes", "Group states that can reach each other in both directions; a state alone is its own class.", None),
     ("Mark each class closed or open", "Closed: no arrow leaves it. In a finite chain closed means recurrent, open means transient.", None),
     ("Find the period of each closed class", "Take the gcd of the return times of any one state; the others agree.", "d = gcd{n ≥ 1 : pᵢᵢ(n) > 0}")], at=2))
write("seed/lesson_stochastic_t4.json", VIS, "4.2", "visuals added: period bars, transient vs recurrent, classification steps; verified in visuals_st4.py")
