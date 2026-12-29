#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t4 (cluster sampling), seed/lesson_sampling_t4.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# s1 body[1]: 12 elements in 4 clusters of 3. Compare mean of 2 sampled clusters (6 elements) with SRS of 6 elements.
def var_mean(pop_samples):
    ms = [F(sum(s), len(s)) for s in pop_samples]; mu = sum(ms) / len(ms)
    assert mu == F(sum(sum(s) for s in pop_samples), len(pop_samples) * len(pop_samples[0]))
    return sum((m - mu) ** 2 for m in ms) / len(ms)
like = [[1, 2, 3], [4, 5, 6], [7, 8, 9], [10, 11, 12]]        # clusters hold similar values
mixed = [[1, 6, 11], [2, 5, 12], [3, 8, 9], [4, 7, 10]]       # each cluster spans the range
elems = list(range(1, 13))
v_srs = var_mean(list(itertools.combinations(elems, 6)))
v_like = var_mean([like[a] + like[b] for a, b in itertools.combinations(range(4), 2)])
v_mix = var_mean([mixed[a] + mixed[b] for a, b in itertools.combinations(range(4), 2)])
assert v_like > v_srs > v_mix and sum(map(sum, mixed)) == 78
VIS["s1"] = [chart("cluster-vs-srs", "bar", "Same 6 interviews, three designs",
    "Bar chart of the exact variance of the sample mean for 6 interviewed elements from 12. Left bar: simple random sample of 6, %s. Middle bar: 2 of 4 clusters when clusters hold similar values, %s. Right bar: 2 of 4 clusters when each cluster spans the whole range, %s." % (r(v_srs, 3), r(v_like, 3), r(v_mix, 3)),
    [1, 2, 3], [series("variance of the sample mean", [v_srs, v_like, v_mix])], at=1,
    xlabels=["SRS of 6 elements", "2 clusters, alike inside", "2 clusters, mixed inside"], ymin=0, ymax=float(v_like) * 1.1, ylab="variance of the mean",
    caption="Computed by listing every possible sample. When elements in a cluster resemble each other (middle) the variance is %.1f times that of the SRS, so the standard error is %.2f times larger. When each cluster already contains the whole range (right), clustering does better than the SRS (variance %.2f times as large), because each cluster already averages out the range." % (v_like / v_srs, float(v_like / v_srs) ** 0.5, v_mix / v_srs))]

# s3 blocks[2]: steps with different numbers from the lesson's worked scene
M, n, tj = 8, 2, [10, 14]
tbar = F(sum(tj), n); Yh = M * tbar; s2 = sum((t - tbar) ** 2 for t in tj) / (n - 1); vh = M ** 2 * (1 - F(n, M)) * s2 / n
assert (tbar, Yh, s2, vh) == (12, 96, 8, 192)
VIS["s3"] = [steps("cl-steps", "The cluster estimate, one move at a time (M = 8, n = 2, totals 10 and 14)",
    "Four steps: average the sampled cluster totals to get 12, multiply by M = 8 to get 96, find the variance among sampled totals, 8, and plug into M squared times one minus n over M, times s squared over n to get 192.",
    [("Average the sampled cluster totals", "Whole clusters are observed, so the totals are the data.", "t̄ = (10 + 14)/2 = 12"),
     ("Expand by the number of clusters", "Each sampled cluster stands for M/n = 4 clusters.", "Ŷ = 8 × 12 = 96"),
     ("Measure how the totals differ", "Between-cluster spread is the only source of variance.", "s_t² = (4 + 4)/1 = 8"),
     ("Plug into the variance formula", "Use 1 − n/M = 3/4 as the correction.", "v = 64 × (3/4) × 8 / 2 = 192")], at=2)]

# s7: design effect curves, exact formula
rho = grid(0, 0.5, 25)
ms = [5, 10, 20]
VIS["s7"] = [chart("deff-rho", "line", "The design effect grows with cluster size and with similarity",
    "Line chart of the design effect 1 + (m − 1)ρ against the intraclass correlation ρ from 0 to 0.5, for cluster sizes m = 5 (solid), m = 10 (dashed) and m = 20 (dotted). All start at 1 when ρ = 0 and rise in straight lines; the larger m, the steeper.",
    rho, [series("m = 5", [1 + 4 * p for p in rho]), series("m = 10", [1 + 9 * p for p in rho], "alt"), series("m = 20", [1 + 19 * p for p in rho], "aux")],
    at=1, xlab="intraclass correlation ρ", ylab="design effect", ymin=0, ymax=11, hline=[{"y": 1, "label": "SRS: 1"}],
    caption="At ρ = 0.1 the design effect is 1.4, 1.9 and 2.9 for m = 5, 10 and 20. Even a small ρ costs a lot when clusters are large.")]
assert [1 + (m - 1) * F(1, 10) for m in ms] == [F(7, 5), F(19, 10), F(29, 10)]
mm = list(range(1, 41))
neff = [200 / (1 + (m - 1) * 0.1) for m in mm]
assert neff[0] == 200 and neff[-1] < 41
VIS["s7"].append(chart("neff-m", "line", "Interview 200 people: how many are they worth?",
    "Line chart of the effective sample size 200 divided by 1 + (m − 1) times 0.1, against cluster size m from 1 to 40. It falls from 200 at m = 1 to about 41 at m = 40, a solid curve that flattens out.",
    mm, [series("effective sample size, ρ = 0.1", neff)], at=2, xlab="interviews per cluster, m", ylab="effective sample size", ymin=0, ymax=210,
    caption="With ρ = 0.1 and 200 interviews, the effective sample size is 200 when m = 1 and drops to about 41 when 40 people are interviewed in each cluster. More people per cluster buys less and less."))

write("seed/lesson_sampling_t4.json", VIS, "1.10", "visuals added: cluster vs SRS exact enumeration, estimator steps, design-effect curves; verified by listing all samples")
