#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t6 (PPS), seed/lesson_sampling_t6.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
sizes = [1, 2, 3]; T = sum(sizes); p = [F(m, T) for m in sizes]
# sequential PPSWOR, n = 2: second draw proportional to size among the remaining units
pi = [F(0)] * 3; leaves = {}
for a, b in itertools.permutations(range(3), 2):
    pr = p[a] * p[b] / (1 - p[a]); leaves[(a, b)] = pr; pi[a] += pr; pi[b] += pr
assert sum(leaves.values()) == 1 and sum(pi) == 2
assert all(pi[i] != 2 * p[i] for i in range(3))
VIS["s0"] = [chart("p-vs-pi", "bar", "Draw probability is not inclusion probability",
    "Grouped bars for three units with sizes 1, 2 and 3. Solid bars: the per-draw probabilities p, which are 1/6, 1/3 and 1/2. Dashed bars: the inclusion probabilities π when two units are drawn without replacement, %s, %s and %s; they sum to 2." % tuple(r(x, 3) for x in pi),
    [1, 2, 3], [series("draw probability p (one draw)", p), series("inclusion probability π (sample of 2, no replacement)", pi, "alt")],
    at=2, xlabels=["size 1", "size 2", "size 3"], ymin=0, ymax=1, ylab="probability",
    caption="The p values sum to 1; the π values sum to the sample size 2. The largest unit has π = %s, not 2p = 1, and the smallest has π = %s, more than p = %s. After the first draw the remaining units become more likely to be taken, so p cannot stand in for π." % (r(pi[2], 3), r(pi[0], 3), r(p[0], 3)))]
assert pi[0] > p[0] and pi[2] < 2 * p[2]

# s7 blocks[2]: the sequential-draw tree
br = []
for a in range(3):
    ch = [node("unit %d" % (b + 1), p[b] / (1 - p[a])) for b in range(3) if b != a]
    br.append(node("unit %d" % (a + 1), p[a], ch))
VIS["s7"] = [tree("wor-tree", "Two draws without replacement, sizes 1, 2 and 3",
    "Probability tree. The first draw picks unit 1, 2 or 3 with probabilities 1/6, 1/3 and 1/2. The second draw picks among the other two in proportion to their sizes. The six leaves give the probability of each ordered pair and sum to 1.",
    br, root="draw 1", at=2,
    caption="Second-draw probabilities are the sizes renormalised after removing the first unit, so each branch pair sums to 1. A unit's π adds the leaves where it appears, in either position.")]
# cumulative-total and Lahiri worked with fresh sizes
ms = [4, 1, 3, 2]; cum = [sum(ms[:i + 1]) for i in range(4)]; Mx = max(ms)
assert cum == [4, 5, 8, 10]
accept = [F(1, 4) * F(m, Mx) for m in ms]; tot = sum(accept)
assert [a / tot for a in accept] == [F(m, 10) for m in ms] and tot == F(5, 8)
VIS["s7"] += [steps("cum-steps", "Cumulative-total method, sizes 4, 1, 3, 2",
    "Three steps: cumulative totals 4, 5, 8, 10 give intervals; a random number such as 6.2 between 0 and 10 falls in the interval (5, 8], so unit 3 is selected, and unit 3 has probability 3/10.",
    [("Cumulate the sizes", "Each unit owns an interval whose length is its size.", "C = 4, 5, 8, 10  →  (0,4], (4,5], (5,8], (8,10]"),
     ("Draw a random number", "Uniform over 0 to the grand total 10.", "u = 6.2"),
     ("Find its interval", "The unit whose interval contains u is selected.", "5 < 6.2 ≤ 8  →  unit 3"),
     ("Why it is PPS", "Interval length over total length is the draw probability.", "p₃ = 3/10")], at=0),
    steps("lahiri-steps", "Lahiri's method, sizes 4, 1, 3, 2",
    "Steps: pick a unit uniformly and a number up to the maximum size 4; accept if the number is at most the unit's size. Each attempt succeeds with probability 5/8 overall, and the accepted unit has probability proportional to size.",
    [("Pick a unit at random, all equally likely", "Chance 1/4 each.", "i uniform on {1, 2, 3, 4}"),
     ("Pick a number up to the largest size", "M_max = 4.", "u uniform on (0, 4]"),
     ("Accept or retry", "Accept when u ≤ M_i, otherwise start again.", "P(accept i in one attempt) = (1/4)(M_i/4) = 4/16, 1/16, 3/16, 2/16"),
     ("The accepted unit is PPS", "Divide by the total acceptance chance 5/8.", "P(i | accepted) = M_i/10 = 0.4, 0.1, 0.3, 0.2")], at=1)]

# s1 body[1]: when does PPS help? exact variance of HH (n = 2 draws) vs equal-probability with replacement, total estimator
def v_hh(y, pp, nd=2):
    Y = sum(y); return (sum(pp[i] * (F(y[i]) / pp[i]) ** 2 for i in range(3)) - Y ** 2) / nd
def v_eq(y, nd=2):
    Y = F(sum(y)); return (sum((3 * F(v) - Y) ** 2 for v in y) / 3) / nd
yprop, yodd = [10, 20, 30], [30, 20, 10]
a = [v_hh(yprop, p), v_eq(yprop)]; b = [v_hh(yodd, p), v_eq(yodd)]
assert a[0] == 0 and a[1] > 0 and b[0] > b[1]
VIS["s1"] = [chart("pps-help", "bar", "PPS pays only when the study variable follows size",
    "Grouped bars of the exact variance of a total estimated from 2 draws with replacement. When values are proportional to size (10, 20, 30) PPS has variance %s against %s for equal-probability draws. When values run against size (30, 20, 10) PPS has variance %s against %s. Solid bars are PPS; dashed bars are equal probability." % (r(a[0], 1), r(a[1], 1), r(b[0], 1), r(b[1], 1)),
    [1, 2], [series("PPS with replacement (Hansen–Hurwitz)", [a[0], b[0]]), series("equal probability with replacement", [a[1], b[1]], "alt")],
    at=1, xlabels=["y proportional to size", "y falls as size rises"], ymin=0, ymax=float(max(a + b)) * 1.1, ylab="variance of the estimated total",
    caption="When y ∝ size every draw gives the same estimate, so the variance is zero. When y runs against size, PPS is worse than equal probabilities: the variance is %.1f times as large here (the standard error %.2f times)." % (float(b[0] / b[1]), float(b[0] / b[1]) ** 0.5))]

# s3 blocks[4]
VIS["s3"] = [compare("hh-vs-ht", "Hansen–Hurwitz or Horvitz–Thompson?",
    "Two columns. Hansen-Hurwitz: draws with replacement, uses the per-draw probability p. Horvitz-Thompson: distinct units, uses the final inclusion probability pi.",
    [("Hansen–Hurwitz", "ac", ["With replacement, n independent draws.", "Weight 1/pᵢ per draw, averaged over n.", "A unit drawn twice counts twice.", "Variance estimated from the n draws."]),
     ("Horvitz–Thompson", "ok", ["Without replacement, distinct units.", "Weight 1/πᵢ per unit.", "πᵢ is the chance of appearing in the final sample.", "Variance needs πᵢⱼ."])], at=4)]
write("seed/lesson_sampling_t6.json", VIS, "1.12", "visuals added: p vs pi bars, PPSWOR tree, cumulative and Lahiri steps, PPS variance comparison, HH vs HT compare; exact Fractions")
