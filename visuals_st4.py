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
# s0 body[1]: reading classes off the graph (a fresh chain, so the worked example is not given away)
from fractions import Fraction as F
Q = [[F(1, 2), F(1, 2), 0, 0], [F(1, 3), 0, F(2, 3), 0], [0, 0, 0, 1], [0, 0, 1, 0]]
reach = [[Q[i][j] > 0 or i == j for j in range(4)] for i in range(4)]
for k in range(4):
    for i in range(4):
        for j in range(4):
            reach[i][j] = reach[i][j] or (reach[i][k] and reach[k][j])
cls = {frozenset(j for j in range(4) if reach[i][j] and reach[j][i]) for i in range(4)}
closed = {c for c in cls if all(not reach[i][j] or j in c for i in c for j in range(4))}
assert cls == {frozenset({0, 1}), frozenset({2, 3})} and closed == {frozenset({2, 3})}
Qn = np.array(Q, dtype=float); rets = [n for n in range(1, 13) if np.linalg.matrix_power(Qn, n)[2, 2] > 0]
assert reduce(gcd, rets) == 2 and all(sum(r) == 1 for r in Q)
VIS["s0"] = [states("classes-graph", "Reading the classes off the graph",
    "State diagram with four states. States 1 and 2 reach each other: 1 stays with probability 1/2 or moves to 2 with 1/2; 2 returns to 1 with 1/3 or moves to 3 with 2/3. States 3 and 4 swap with probability 1. Nothing leads from 3 or 4 back to 1 or 2.",
    [("1", None, "och"), ("2", None, "och"), ("3", None, "ok"), ("4", None, "ok")], matrix_edges(["1", "2", "3", "4"], Q), at=1, stochastic=True,
    key=[("och", "transient: {1, 2} can be left for good"), ("ok", "recurrent: {3, 4} is closed")],
    caption="Follow the arrows. 1 and 2 reach each other, so they form one class; so do 3 and 4. The arrow from 2 to 3 has no way back, so {1, 2} is eventually left for good. {3, 4} cannot be left, and returns to 3 happen only at even times: period 2.")]
write("seed/lesson_stochastic_t4.json", VIS, "4.10", "visuals added: classes state diagram, period bars, transient vs recurrent, classification steps; verified in visuals_st4.py")
