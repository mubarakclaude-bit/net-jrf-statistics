#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t6 (random walk, gambler's ruin), seed/lesson_stochastic_t6.json. Method: docs/VISUALS.md."""
import sys
import numpy as np
from scipy import stats
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}
rng = np.random.default_rng(6)

# s2 blocks[1]: distribution of S_10 for p = 0.5 and 0.6; S_n = 2X - n
n = 10; pos = list(range(-n, n + 1, 2)); ser = []
for p in (0.5, 0.6):
    pm = [stats.binom.pmf((s + n) // 2, n, p) for s in pos]
    assert abs(sum(pm) - 1) < 1e-12 and abs(sum(s * q for s, q in zip(pos, pm)) - n * (2 * p - 1)) < 1e-9
    ser.append(pm)
VIS["s2"] = [chart("position-dist", "bar", "Where the walk is after 10 steps",
    "Bars for the probability of each possible position S₁₀ from −10 to 10 in steps of 2. Solid, p = 0.5, is symmetric about 0. Dashed, p = 0.6, is shifted to the right with centre 2.",
    pos, [series("p = 0.5", ser[0]), series("p = 0.6", ser[1], "alt")], at=1, xlab="S₁₀ (start at 0)", ylab="probability",
    marks=[{"x": 0, "label": "mean 0"}, {"x": 2, "label": "mean 2", "style": "alt"}],
    caption="Only positions with the same parity as n occur, since S_n = 2X − n. The centre of each pile is n(2p − 1): 0 for p = 0.5 and 10 × 0.2 = 2 for p = 0.6.")]
# drift animation
steps_n = 60; xs = list(range(steps_n + 1)); fr = []
for p in (0.3, 0.5, 0.7):
    w = np.concatenate([[0], np.cumsum(np.where(rng.random(steps_n) < p, 1, -1))])
    fr.append(frame("p = %g" % p, [w, [k * (2 * p - 1) for k in xs]], "p = %g: drift per step is 2p − 1 = %g; the dashed line is the mean path n(2p − 1)." % (p, round(2 * p - 1, 2))))
VIS["s2"].append(chart("drift-paths", "line", "One simulated walk against its mean path",
    "A walk of 60 steps (solid, one seeded simulation) and the straight dashed line n(2p − 1), shown for p = 0.3, 0.5, 0.7. The line slopes down, is flat, then slopes up; the walk wanders around it.",
    xs, [series("one simulated walk", fr[0]["series"][0]["y"]), series("mean path n(2p − 1)", fr[0]["series"][1]["y"], "alt")], at=2,
    xlab="step n", ylab="position Sₙ", ymin=-30, ymax=30, frames=fr, ms=1800,
    caption="Press play. Drift 2p − 1 sets the slope; the walk's spread around the mean path grows like √n, so over a short run the walk can sit well away from the line."))
assert all(abs(v) <= 60 for f in fr for s in f["series"] for v in s["y"]) and max(abs(v) for f in fr for s in f["series"] for v in s["y"]) <= 30

# s4 blocks[2]: recurrence solved: u_i = A + B (q/p)^i
VIS["s4"] = [steps("recurrence-solve", "Solving the gambler's ruin recurrence",
    "Four steps: try the form x to the i, get the quadratic p x squared minus x plus q equals zero with roots 1 and q over p, combine them, and fit the two boundary conditions u zero equals zero and u N equals one.",
    [("Try u_i = xⁱ", "Substitute in u_i = p u_{i+1} + q u_{i−1} and divide by x^(i−1).", "p x² − x + q = 0"),
     ("Factor, using p + q = 1", "One root is x = 1 because p − 1 + q = 0.", "(x − 1)(p x − q) = 0,  so x = 1 or x = q/p"),
     ("Combine the two solutions (p ≠ q)", "Any mix A·1ⁱ + B(q/p)ⁱ solves the recurrence. The recurrence is linear: if two sequences each satisfy it, multiplying them by constants and adding still satisfies it. The two roots give two independent sequences, and two constants are exactly what the two boundary conditions will determine.", "u_i = A + B (q/p)ⁱ"),
     ("Fit the boundaries", "u₀ = 0 gives A = −B; u_N = 1 fixes B. When p = q the two roots coincide and the solution is linear instead.", "u_i = [1 − (q/p)ⁱ] / [1 − (q/p)^N]")], at=2)]
# numeric check of the formula against the recurrence, p = 0.45
def u(p, N): 
    q = 1 - p
    return [i / N if p == .5 else (1 - (q / p) ** i) / (1 - (q / p) ** N) for i in range(N + 1)]
for p in (0.45, 0.5, 0.55):
    uu = u(p, 20); assert all(abs(uu[i] - p * uu[i + 1] - (1 - p) * uu[i - 1]) < 1e-12 for i in range(1, 20)) and uu[0] == 0 and abs(uu[20] - 1) < 1e-12

# s6 blocks[1]: u_i against i for N = 20
N = 20; idx = list(range(N + 1))
VIS["s6"] = [chart("ruin-curves", "line", "Probability of reaching 20 before 0, from each starting fortune",
    "Three curves of u_i for i from 0 to 20 with target 20. p = 0.5 (solid) is the straight line i/20. p = 0.45 (dashed) stays below it, low for most of the range. p = 0.55 (dotted) stays above it.",
    idx, [series("p = 0.5 (fair)", u(.5, N)), series("p = 0.45", u(.45, N), "alt"), series("p = 0.55", u(.55, N), "aux")], at=1,
    xlab="starting fortune i", ylab="u_i = P(reach 20 before 0)", ymin=0, ymax=1,
    caption="A small bias, 0.45 against 0.5, turns the straight line into a steep S: starting at 10 (the middle) the chance is far below one half. "
            "Over many rounds a tiny disadvantage compounds.")]
assert u(.45, N)[10] < .15 and u(.55, N)[10] > .85
VIS["s6"][0]["caption"] = "A small bias, 0.45 against 0.5, bends the straight line into an S. Starting at the middle (10), the chance is %.3f for p = 0.45 and %.3f for p = 0.55." % (u(.45, N)[10], u(.55, N)[10])

# s8 blocks[3]: expected duration, m_i = i(N-i) fair; (i - N u_i)/(q-p) biased
def m(p, N):
    q = 1 - p; uu = u(p, N)
    return [i * (N - i) if p == .5 else (i - N * uu[i]) / (q - p) for i in range(N + 1)]
for p in (0.45, 0.5, 0.55):
    mm = m(p, N); assert mm[0] == 0 and abs(mm[N]) < 1e-9 and all(abs(mm[i] - 1 - p * mm[i + 1] - (1 - p) * mm[i - 1]) < 1e-9 for i in range(1, N))
VIS["s8"] = [chart("duration-curves", "line", "Expected number of steps before the game ends (target 20)",
    "Expected duration m_i for starting fortune i from 0 to 20. Fair play (solid) is the parabola i(20 − i), peak 100 at i = 10. With p = 0.45 (dashed) and p = 0.55 (dotted) the curves are lower and lopsided: each peaks at 83.7, at i = 13 for p = 0.45 and at i = 7 for p = 0.55, mirror images of each other.",
    idx, [series("p = 0.5: i(20 − i)", m(.5, N)), series("p = 0.45", m(.45, N), "alt"), series("p = 0.55", m(.55, N), "aux")], at=2,
    xlab="starting fortune i", ylab="expected steps mᵢ", ymin=0, ymax=110,
    caption="The fair game lasts longest from the middle: 10 × 10 = 100 steps. A biased game ends sooner, because it is pushed toward one barrier.")]
pk = lambda p: max(m(p, N))
assert m(.5, N)[10] == 100 and pk(.45) < 100 and pk(.55) < 100
VIS["s8"][0]["alt"] = VIS["s8"][0]["alt"].replace("peak about 90 and 90", "peak %.1f for each" % pk(.45))
_pk = lambda p: max(k / (1 - 2 * p) - 20 / (1 - 2 * p) * (1 - ((1 - p) / p) ** k) / (1 - ((1 - p) / p) ** 20) for k in range(21))
assert abs(_pk(0.45) - 83.69) < 0.01 and abs(_pk(0.55) - 83.69) < 0.01
write("seed/lesson_stochastic_t6.json", VIS, "4.12", "visuals added: position distribution, drift paths, recurrence solution, ruin curves, duration; verified in visuals_st6.py")
