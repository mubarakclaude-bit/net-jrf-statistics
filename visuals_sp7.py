#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t7 (multistage and double sampling), seed/lesson_sampling_t7.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# s2 body[1]: the path tree 1/2, 1/3, 1/4
a, b, c = F(1, 2), F(1, 3), F(1, 4)
assert a * b * c == F(1, 24)
VIS["s2"] = [tree("path-tree", "One household's path through three stages",
    "Probability tree. District selected with probability 1/2; given that, the village is selected with probability 1/3; given that, the household is selected with probability 1/4. The leaf on the selected path has probability 1/24; the other leaves show where the household is lost.",
    [node("district chosen", a, pl="1/2", children=[node("village chosen", b, pl="1/3", children=[node("household chosen", c, pl="1/4"), node("household missed", 1 - c, pl="3/4")]), node("village missed", 1 - b, pl="2/3")]),
     node("district missed", 1 - a, pl="1/2")], root="start", at=2,
    caption="Multiply down the branches: (1/2)(1/3)(1/4) = 1/24. A household is in the sample only if it survives all three stages; every other leaf is a way of not being selected.")]
assert sum([a * b * c, a * b * (1 - c), a * (1 - b), 1 - a]) == 1

# s3 blocks[1] anatomy
VIS["s3"] = [anatomy("pij-anatomy", "The overall probability of an element in a two-stage design",
    "The formula pi sub ij equals pi sub i times pi sub j given i: the chance the PSU is selected, times the chance that element is selected given its PSU was selected. For equal probabilities this is n over M times m sub i over N sub i.",
    [("π_ij", "overall chance element (i, j) is in the sample", "dim"), ("=", None, None), ("πᵢ", "stage 1: the PSU is selected", "ac"), ("×", None, None),
     ("π_{j|i}", "stage 2: element chosen, given its PSU was", "ok"), ("=", None, None), ("(n/M)", "SRSWOR of PSUs", "ac"), ("(mᵢ/Nᵢ)", "SRSWOR inside PSU i", "ok")], at=1,
    caption="Stage-two probabilities are conditional. They only apply once the PSU has been selected, which is why they are multiplied rather than added.")]
# exact enumeration for a tiny two-stage population
y = [[3, 5], [8, 12], [4, 10]]; Y = sum(map(sum, y))
est = []
for pair in itertools.combinations(range(3), 2):
    for js in itertools.product(range(2), repeat=2):
        est.append(sum(F(y[i][j]) / (F(2, 3) * F(1, 2)) for i, j in zip(pair, js)))
assert len(est) == 12 and sum(est) / 12 == Y == 42
es = sorted(est)
VIS["s3"].append(chart("two-stage-unbiased", "bar", "Every two-stage sample of a small population: the estimates average to the total",
    "Bar chart of the 12 equally likely Horvitz–Thompson estimates in a population of 3 PSUs with 2 elements each, selecting 2 PSUs and 1 element in each. The estimates are sorted from %s to %s; a horizontal line marks the true total 42, which is exactly their average." % (r(es[0], 0), r(es[-1], 0)),
    list(range(1, 13)), [series("HT estimate for each possible sample", es)], at=3, xlab="the 12 possible samples, sorted", ylab="estimated total", ymin=0, ymax=float(es[-1]) * 1.1,
    hline=[{"y": Y, "label": "true total 42"}],
    caption="Each element has overall probability (2/3)(1/2) = 1/3, so each selected value is weighted by 3. No single sample hits 42, but the average of all 12 does."))

# s0 body[2]: stages vs phases
VIS["s0"] = [compare("stage-vs-phase", "Stages are levels of units; phases are rounds of measurement",
    "Two columns comparing multistage sampling, which selects successive levels of units, with two-phase sampling, which measures a sample and then a subsample.",
    [("Stages (multistage)", "ac", ["Districts, then villages, then households.", "Each stage selects units inside the previous one.", "Overall probability: multiply the stage probabilities."]),
     ("Phases (double sampling)", "ok", ["Large sample gets a cheap measurement x.", "A subsample of it gets the costly y.", "Overall probability: (n′/N)(n/n′) = n/N."])], at=2)]

# s7 blocks[2]: two-phase. Exact enumeration for N = 6, n' = 3, n = 2, then the tree for N = 600.
N, n1, n2 = 6, 3, 2
hit = F(0); tot = 0
for s1 in itertools.combinations(range(N), n1):
    for s2 in itertools.combinations(s1, n2):
        tot += 1; hit += (0 in s2)
assert hit / tot == F(n2, N)
p1, p2 = F(120, 600), F(30, 120)
assert p1 * p2 == F(30, 600) == F(1, 20)
VIS["s7"] = [tree("two-phase-tree", "Two phases: N = 600, phase one 120, phase two 30",
    "Probability tree. A farm is in the phase-one sample with probability 120/600 = 1/5; given that, it is in the phase-two subsample with probability 30/120 = 1/4. The leaf of being measured in both phases has probability 1/20, which equals 30/600.",
    [node("in phase one", p1, [node("in phase two", p2), node("phase one only", 1 - p2)]), node("not in phase one", 1 - p1)], root="a farm", at=2,
    caption="The two fractions telescope: (120/600)(30/120) = 30/600. The phase-one size cancels, so the chance of the expensive measurement is the same as a direct SRS of 30 from 600. Checked by listing every pair of nested samples for N = 6, n′ = 3, n = 2 (probability 1/3).")]
write("seed/lesson_sampling_t7.json", VIS, "1.11", "visuals added: stage path tree, pi_ij anatomy, two-stage enumeration of 12 samples, stage vs phase compare, two-phase tree; exact Fractions")
