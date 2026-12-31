#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t1 (Markov chains, n-step), seed/lesson_stochastic_t1.json. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

P = [[F(1, 2), F(1, 2)], [F(1, 4), F(3, 4)]]
def mul(A, B): return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]
def step(a): return [sum(a[i] * P[i][j] for i in range(2)) for j in range(2)]
VIS = {}

# s3 blocks[2]: reading an entry of P
VIS["s3"] = [anatomy("entry-anatomy", "Reading one entry of the transition matrix",
    "The entry p of 2 and 1 equals 1/4. The first subscript is the row, today's state Rainy; the second is the column, tomorrow's state Sunny. Each row sums to one.",
    [("p₂₁", "row 2 = today (Rainy), column 1 = tomorrow (Sunny)", "ac"), ("=", None, None),
     ("P(Xₙ₊₁ = Sunny | Xₙ = Rainy)", "one conditional probability", "ok"), ("=", None, None),
     ("1/4", "row 2 is (1/4, 3/4), and 1/4 + 3/4 = 1", "och")], at=2,
    caption="The first index names the row you stand in; the second names where you go next. Rows add to one because tomorrow has to be something.")]

# s7 blocks[0]: the two-step paths as a tree; the leaves ending in Rainy add up to the (Sunny, Rainy) entry of P squared
P2 = mul(P, P)
assert P2[0][1] == F(1, 2) * F(1, 2) + F(1, 2) * F(3, 4) == F(5, 8)
VIS["s7"] = [tree("two-step-paths", "Two days from Sunny: every route, with its probability",
    "A probability tree from Sunny. Day one: Sunny 1/2 or Rainy 1/2. Day two from Sunny: Sunny 1/2, Rainy 1/2. Day two from Rainy: Sunny 1/4, Rainy 3/4. The four route probabilities are 1/4, 1/4, 1/8 and 3/8.",
    [node("Sunny", F(1, 2), [node("Sunny", F(1, 2)), node("Rainy", F(1, 2))]),
     node("Rainy", F(1, 2), [node("Sunny", F(1, 4)), node("Rainy", F(3, 4))])], root="Sunny today", at=0,
    caption="The two routes that end Rainy have probabilities 1/4 and 3/8. They add to 5/8, which is the (Sunny, Rainy) entry of P². "
            "Summing over the middle state k is the Chapman–Kolmogorov sum.")]

# s11 blocks[0]: alpha_n = alpha_0 P^n from two starting distributions, converging to the same pi
pi = [F(1, 3), F(2, 3)]
assert step(pi) == pi
starts = [[F(1), F(0)], [F(0), F(1)]]
ns = [0, 1, 2, 3, 5, 8, 12]
traj = {}
for s in range(2):
    a = starts[s]; traj[0] = traj.get(0, []) + [a]
    for n in range(1, max(ns) + 1):
        a = step(a); traj.setdefault(n, []).append(a)
assert all(abs(float(traj[12][s][0] - pi[0])) < 1e-3 for s in range(2))      # both within 0.001 of pi at n = 12
assert traj[1][0] == [F(1, 2), F(1, 2)] and traj[1][1] == [F(1, 4), F(3, 4)]
frames = [frame("n = %d" % n, [traj[n][0], traj[n][1]],
    "After %d step%s: starting Sunny gives (%s, %s); starting Rainy gives (%s, %s)." % (n, "" if n == 1 else "s",
    r(traj[n][0][0], 3), r(traj[n][0][1], 3), r(traj[n][1][0], 3), r(traj[n][1][1], 3))) for n in ns]
VIS["s11"] = [chart("alpha-converges", "bar", "Two starting distributions, one limit",
    "Bars for the probabilities of Sunny and Rainy after n steps, for two starts. Solid starts certain Sunny, dashed starts certain Rainy. Over n from 0 to 12 both pairs of bars move to about 0.333 and 0.667.",
    [1, 2], [series("start Sunny", traj[0][0]), series("start Rainy", traj[0][1], "alt")], at=0, xlabels=["Sunny", "Rainy"],
    xlab="state", ylab="P(Xₙ = state)", ymin=0, ymax=1, frames=frames, ms=1100,
    caption="Press play. The two starts pull apart from each other at first and then merge. The common limit (1/3, 2/3) satisfies πP = π: "
            "it is the stationary distribution, and here the chain also converges to it.")]
VIS["s11"].append(compare("stationary-vs-limit", "Stationary is not the same as converging",
    "Two columns. Stationary: unchanged by one step, solves pi P equals pi, may be many or not attract. Convergent: alpha zero P to the n tends to pi from every start, needs irreducibility and aperiodicity.",
    [("πP = π (stationary)", "ac", ["A property of the vector π alone", "Checked by one multiplication", "Say nothing about where other starts go"]),
     ("α₀Pⁿ → π (convergence)", "ok", ["A property of the whole chain", "Needs irreducible and aperiodic", "Then every starting α₀ ends at the same π"])], at=2,
    caption="The example above has both. A chain can have a stationary distribution and still never converge to it (period 2, for instance)."))
# s2 body[0]: the same matrix as a picture
assert all(sum(row) == 1 for row in P)
VIS["s2"] = [states("weather-diagram", "The weather chain as a picture",
    "State diagram with two states, Sunny and Rainy. Sunny stays Sunny with probability 1/2 and moves to Rainy with 1/2. Rainy stays Rainy with probability 3/4 and moves to Sunny with 1/4.",
    [("S", "Sunny", None), ("R", "Rainy", None)], matrix_edges(["S", "R"], P), at=0, stochastic=True,
    caption="Each arrow is one entry of P: row = where you are, column = where you go. The arrows leaving a state carry its row, so they add to 1.")]
write("seed/lesson_stochastic_t1.json", VIS, "1.11", "visuals added: weather state diagram, entry anatomy, two-step tree, convergence animation, stationary vs convergence; verified in visuals_st1.py")
