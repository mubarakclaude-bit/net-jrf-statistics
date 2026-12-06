#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t8 (linear rank tests for location and scale), seed/lesson_nonparam_t8.json. Method: docs/VISUALS.md."""
import sys, random
from math import exp, pi, sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1: location versus scale, played
pdf = lambda x, m, s: exp(-0.5 * ((x - m) / s) ** 2) / (s * sqrt(2 * pi))
xs = grid(-8, 8, 64)
base = [pdf(x, 0, 1) for x in xs]
f_loc = [pdf(x, 2, 1) for x in xs]; f_sc = [pdf(x, 0, 2.5) for x in xs]
assert max(f_loc) == max(base) and max(f_sc) < 0.5 * max(base)
VIS["s1"] = [chart("loc-scale", "line", "Location shift and scale change, two different alternatives",
    "Two bell curves over a common axis from −8 to 8. The solid curve is the first group, centred at 0. In the first frame the "
    "dashed curve is the second group with the same shape moved to centre 2. In the second frame the dashed curve has the same centre "
    "at 0 but is lower and wider.",
    xs, [series("group 1", base), series("group 2", f_loc, "alt")], at=0, xlab="value", ylab="density", ymin=0, ymax=0.45,
    frames=[frame("location shift", [base, f_loc], "Group 2 is group 1 moved right: it tends to take higher ranks."),
            frame("scale change", [base, f_sc], "Group 2 has the same centre but more spread: it takes the extreme ranks, high and low.")],
    ms=2200,
    caption="Press play. A location test looks for the first picture and a scale test for the second. Scores that rise with rank "
            "suit the first; scores that peak or dip in the middle suit the second.")]

# s2: the three score patterns for N = 8, as the lesson states them
N = 8
W = list(range(1, N + 1))
AB = [min(r_, N + 1 - r_) for r_ in W]
Mo = [(r_ - F(N + 1, 2)) ** 2 for r_ in W]
assert AB == [1, 2, 3, 4, 4, 3, 2, 1] and sum(W) == 36
assert Mo == [F(49, 4), F(25, 4), F(9, 4), F(1, 4), F(1, 4), F(9, 4), F(25, 4), F(49, 4)]
VIS["s2"] = [chart("score-patterns", "line", "Three score patterns for N = 8", 
    "Three lines over ranks 1 to 8 with a dot on each rank. The solid line, Wilcoxon scores, rises straight from 1 to 8. The dashed "
    "line, Ansari–Bradley scores, rises 1, 2, 3, 4 and falls 4, 3, 2, 1. The dotted line, Mood scores, falls from 12.25 to 0.25 "
    "at the middle ranks then rises again to 12.25.",
    W, [series("Wilcoxon: r", W), series("Ansari–Bradley: min(r, 9 − r)", AB, "alt"), series("Mood: (r − 4.5)²", Mo, "aux")],
    at=1, xlab="pooled rank, r", ylab="score", ymin=0, ymax=13,
    caption="The Wilcoxon line climbs with rank, so it rewards a group sitting high. Ansari–Bradley peaks in the middle. Mood is "
            "the mirror image, with its largest scores at both ends. Spread tests need scores that treat the two ends alike.")]
assert max(Mo) == F(49, 4) and min(Mo) == F(1, 4)

# s3 blocks[0]: the general statistic
VIS["s3"] = [anatomy("lrs-anatomy", "A linear rank statistic, piece by piece",
    "The formula T equals the sum over i from 1 to n sub 1 of a of R sub i, with each part labelled: T is the test statistic, the "
    "sum runs over the observations of sample 1, R sub i is the pooled rank and a is the chosen score function.",
    [("T", "the test statistic", "ac"), ("=", None, None), ("Σᵢ₌₁ⁿ¹", "over the n₁ observations of sample 1 only", "och"),
     ("a(", None, None), ("Rᵢ", "pooled rank of observation i", "ok"), (")", None, None)], at=0,
    caption="Two choices define the test: which sample is added up, and the score function a. With a(r) = r this is the "
            "Wilcoxon rank sum.")]

# s7: same centre, different spread: which scores react
rng = random.Random(8)
A = sorted(round(rng.gauss(0, 1), 2) for _ in range(8))
B = sorted(round(rng.gauss(0, 3), 2) for _ in range(8))
pool = sorted(A + B); assert len(set(pool)) == 16
rank = {v: i + 1 for i, v in enumerate(pool)}
n = 16
sAB = lambda S: sum(min(rank[v], n + 1 - rank[v]) for v in S)
sMo = lambda S: sum((rank[v] - F(n + 1, 2)) ** 2 for v in S)
assert sAB(A) > sAB(B) and sMo(A) < sMo(B) and sAB(A) + sAB(B) == sum(min(k, n + 1 - k) for k in range(1, n + 1))
VIS["s7"] = [chart("spread-strip", "scatter", "Same centre, different spread: which group gets the middle ranks",
    "Two rows of eight dots on one axis, both centred near 0. The lower row, the narrow group, sits close together around 0. "
    "The upper row, the wide group, is spread much further out to both sides.",
    None, [series("narrow group (lower row)", [1] * 8, "main", x=A), series("wide group (upper row)", [2] * 8, "alt", x=B)],
    at=1, xlab="value", ylab="group", ymin=0.4, ymax=2.6,
    caption="An illustration with made-up values. Pooling the 16 values, the narrow group takes the middle ranks, so its "
            "Ansari–Bradley sum is the larger, %d against %d; the wide group takes the extremes and has the larger Mood sum, "
            "%s against %s." % (sAB(A), sAB(B), r(float(sMo(B)), 2), r(float(sMo(A)), 2)))]

write("seed/lesson_nonparam_t8.json", VIS, "1.1",
      "visuals added: location vs scale frames, three score patterns, linear rank statistic anatomy, spread strip with scores; "
      "verified Ansari-Bradley scores 1,2,3,4,4,3,2,1 for N=8, Mood scores 12.25 to 0.25, and the strip's score sums computed from pooled ranks.")
