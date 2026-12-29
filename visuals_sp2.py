#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t2 (stratified sampling), seed/lesson_sampling_t2.json. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

N1, N2, S1, S2, n = 100, 200, 4, 6, 30
N = N1 + N2; W = [F(N1, N), F(N2, N)]; S = [F(S1), F(S2)]; Ns = [N1, N2]
def vst(n1, n2):
    return sum(W[h] ** 2 * (1 - F(nh, Ns[h])) * S[h] ** 2 / nh for h, nh in enumerate((n1, n2)))
VIS = {}

# s2s2 body[2]: SRS vs proportional-allocation variance as the stratum means move apart (exact finite-population formulas)
def v_srs(gap):
    Ybar = W[0] * 0 + W[1] * gap          # stratum means 0 and gap
    ss = (N1 - 1) * S[0] ** 2 + (N2 - 1) * S[1] ** 2 + N1 * (0 - Ybar) ** 2 + N2 * (gap - Ybar) ** 2
    return (1 - F(n, N)) * ss / (N - 1) / n
vprop = vst(10, 20)
gaps = list(range(0, 21))
vs = [v_srs(g) for g in gaps]
assert abs(vs[0] / vprop - 1) < 0.005 and all(v > vprop for v in vs[1:]) and vs[-1] > 3 * vprop
VIS["s2s2"] = [chart("gap-gain", "line", "Stratifying pays when stratum means differ",
    "Line chart against the gap between the two stratum means, from 0 to 20. The solid line is the variance of the sample mean under simple random sampling of 30 from 300 and rises steeply with the gap. The dashed line is the variance under proportional stratified sampling with the same 30 units and is flat.",
    gaps, [series("simple random sample, n = 30", vs), series("proportional stratified, n = 30", [vprop] * len(gaps), "alt")],
    at=2, xlab="gap between the two stratum means", ylab="variance of the sample mean", ymin=0, ymax=float(vs[-1]) * 1.05,
    caption="The stratified variance depends only on the within-stratum spread, so it does not move. The simple-random-sample variance "
            "also absorbs the gap between the groups. With no gap the two are essentially equal (within 0.3%); the gain grows as the means separate.")]

# s2s4 blocks[2]
VIS["s2s4"] = [anatomy("vst-anatomy", "The variance of the stratified mean, term by term",
    "The formula V of y-bar-st equals the sum over strata of W sub h squared times one minus f sub h times S sub h squared over n sub h, with each factor labelled.",
    [("V(ȳ_st)", "variance of the combined mean", "dim"), ("= Σ_h", "add the strata: they are sampled independently", "ac"), ("W_h²", "share of the population, squared", "ok"),
     ("(1 − f_h)", "finite-population correction", "och"), ("S_h²", "spread inside the stratum", "bad"), ("/ n_h", "sample size in the stratum", "ac")], at=2,
    caption="Spread between strata does not appear anywhere. Only the spread inside each stratum, its size share and its sample size matter.")]

# s2s8: three allocations for the lesson's strata
eq = (F(15), F(15)); prop = (F(10), F(20)); ney = tuple(n * Ns[h] * S[h] / sum(Ns[g] * S[g] for g in range(2)) for h in range(2))
assert ney == (F(15, 2), F(45, 2)) and sum(ney) == 30
vals = [vst(*a) for a in (eq, prop, ney)]
assert vals[2] < vals[1] < vals[0]
VIS["s2s8"] = [chart("alloc-bars", "bar", "Where the 30 units go under each rule",
    "Grouped bars for three allocation rules: equal gives 15 and 15, proportional gives 10 and 20, Neyman gives 7.5 and 22.5. Solid bars are stratum 1 (N = 100, S = 4); dashed bars are stratum 2 (N = 200, S = 6).",
    [1, 2, 3], [series("stratum 1", [eq[0], prop[0], ney[0]]), series("stratum 2", [eq[1], prop[1], ney[1]], "alt")],
    at=2, xlabels=["equal", "proportional", "Neyman"], ymin=0, ymax=26, ylab="sample size n_h",
    caption="Proportional follows size alone. Neyman also follows spread, so the larger, more variable stratum 2 gets even more (22.5 of 30). Fractional sizes are the continuous solution; round for a real survey.")]
n1s = list(range(2, 29))
curve = [vst(a, 30 - a) for a in n1s]
VIS["s2s8"].append(chart("alloc-curve", "line", "Variance as the sample moves between strata",
    "Line chart of the variance of the stratified mean against n₁, the units given to stratum 1, with n₁ + n₂ = 30. The solid curve falls to its minimum at n₁ = 7.5 (Neyman), with marks at n₁ = 10 (proportional) and 15 (equal), both higher.",
    n1s, [series("V(ȳ_st) with n₁ + n₂ = 30", curve)], at=3, xlab="n₁ (units in stratum 1)", ylab="variance",
    marks=[{"x": 7.5, "label": "Neyman 7.5"}, {"x": 10, "label": "proportional 10", "style": "alt"}, {"x": 15, "label": "equal 15", "style": "aux"}],
    ymin=0, ymax=float(max(curve)) * 1.05,
    caption="The minimum sits at n₁ = 7.5. Moving to proportional costs little here; equal allocation costs more, because it gives too much to the small, less variable stratum."))
assert min(n1s, key=lambda a: vst(a, 30 - a)) in (7, 8)
assert vst(F(15, 2), F(45, 2)) <= min(curve)

write("seed/lesson_sampling_t2.json", VIS, "1.10", "visuals added: gain vs stratum gap, V(ybar_st) anatomy, allocation bars and variance curve; exact Fraction arithmetic")
