#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t5 (systematic sampling), seed/lesson_sampling_t5.json. Method: docs/VISUALS.md."""
import sys, itertools
from math import comb
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# s2 body[0]: N = 20, k = 5, animated over the random start. y rises with position, so the start matters.
N, k, n = 20, 5, 4
yv = [10 + 2 * i + (3 if i % 5 == 0 else 0) for i in range(N)]       # position i+1
Ybar = F(sum(yv), N)
means, frames = [], []
seen = []
for rs_ in range(1, k + 1):
    pos = [rs_ + j * k for j in range(n)]; seen += pos
    m = F(sum(yv[p - 1] for p in pos), n); means.append(m)
    frames.append(frame("start %d" % rs_, [yv, [yv[i] if (i + 1) in pos else 0 for i in range(N)]],
        "Start %d selects positions %s. Their mean is %s; the population mean is %s." % (rs_, ", ".join(map(str, pos)), r(m, 2), r(Ybar, 2))))
assert sorted(seen) == list(range(1, N + 1)) and sum(means) / k == Ybar     # each unit in exactly one sample; mean of means is Ybar
assert len(set(means)) == k
VIS["s2"] = [chart("start-anim", "bar", "The five possible systematic samples, played",
    "Bar chart of 20 ordered values rising with position. Solid bars show all values; dashed bars highlight the four selected positions for the current random start. As the start moves from 1 to 5 the selected positions shift by one place, and each position is chosen under exactly one start.",
    list(range(1, N + 1)), [series("every unit", frames[0]["series"][0]["y"]), series("selected for this start", frames[0]["series"][1]["y"], "alt")],
    at=1, xlab="position in the list", ylab="value", ymin=0, ymax=60, frames=frames, ms=1500,
    caption="Press play. Each start gives a different sample and a different mean, so the estimate depends on the random start. Across the five starts every position is picked exactly once, and the five means average to the population mean %s." % r(Ybar, 2))]

# s3 blocks[9]: circular design, N = 12, n = 3, all 12 starts
N2, n2, k2 = 12, 3, 4
y2 = [4, 9, 5, 12, 8, 15, 7, 11, 6, 14, 10, 13]
cnt = [0] * N2; cm = []
for R in range(1, N2 + 1):
    pos = [((R - 1 + j * k2) % N2) + 1 for j in range(n2)]
    for p in pos: cnt[p - 1] += 1
    cm.append(F(sum(y2[p - 1] for p in pos), n2))
    if R == 11: assert pos == [11, 3, 7]
assert cnt == [3] * N2 and sum(cm) / N2 == F(sum(y2), N2)
VIS["s3"] = [chart("circ-means", "bar", "Twelve possible circular samples, twelve possible means",
    "Bar chart of the sample mean for each of the 12 equally likely random starts in the circular design with N = 12, n = 3. The bars differ, and the horizontal line marks their average, equal to the population mean %s. The start R = 11 is marked: it selects positions 11, 3 and 7." % r(F(sum(y2), N2), 2),
    list(range(1, N2 + 1)), [series("sample mean for start R", cm)], at=9, xlab="random start R", ylab="sample mean", ymin=0, ymax=16,
    hline=[{"y": float(F(sum(y2), N2)), "label": "population mean %s" % r(F(sum(y2), N2), 2)}], marks=[{"x": 11, "label": "R = 11: positions 11, 3, 7"}],
    caption="Every unit appears in exactly 3 of the 12 samples, so π = 3/12 = 1/4 and the 12 means average to the population mean: unbiased. A single sample, though, is one bar, and gives no direct view of the spread.")]

# s7 blocks[1]/[3]: SRSWOR vs systematic sample space; periodic frame
assert comb(20, 4) == 4845
VIS["s7"] = [compare("sys-vs-srs", "Same first-order probability, very different designs",
    "Two columns comparing simple random sampling without replacement of 4 from 20, which allows 4845 samples, with linear systematic sampling, which allows 5. Both give each unit probability 1/5.",
    [("SRSWOR of 4 from 20", "ac", ["C(20, 4) = 4845 possible samples. C(20,4) means the number of ways to choose 4 different units from 20 when order does not matter. It equals 20·19·18·17 divided by 4·3·2·1, which is 4,845; systematic sampling allows only its 5 start-based samples.", "Every pair can occur: πᵢⱼ > 0.", "πᵢ = 4/20 = 1/5.", "Variance does not depend on the order of the list."]),
     ("Systematic, k = 5", "ok", ["5 possible samples, one per start.", "Only pairs 5 apart can occur; other πᵢⱼ = 0.", "πᵢ = 1/5 as well.", "Variance depends on how values are ordered."])], at=1)]
# periodic vs trending frame, N=60, k=5, n=12
N3, k3, n3 = 60, 5, 12
trend = [i for i in range(N3)]
per = [30 + 10 * ((i % 5) - 2) + (i % 3) for i in range(N3)]
def sysmeans(y): return [F(sum(y[(r_ - 1) + j * k3] for j in range(n3)), n3) for r_ in range(1, k3 + 1)]
def stats(y):
    Y = F(sum(y), N3); ms = sysmeans(y); assert sum(ms) / k3 == Y
    v = sum((m - Y) ** 2 for m in ms) / k3
    S2 = sum((F(t) - Y) ** 2 for t in y) / (N3 - 1); vs = (1 - F(n3, N3)) * S2 / n3
    return Y, ms, v, vs
(Yt, mt, vt, vst), (Yp, mp, vp, vsp) = stats(trend), stats(per)
assert vp > 5 * vsp and vt < vst
VIS["s7"].append(chart("periodic-starts", "bar", "The five start-specific means for two frames",
    "Bar chart of the five possible sample means (one per random start, k = 5, n = 12) for two frames of 60 units. Solid bars: a frame with a steady upward trend, whose means are close together. Dashed bars: a frame with a repeating cycle of length 5, whose means differ widely from each other and from the population mean.",
    [1, 2, 3, 4, 5], [series("trending frame", mt), series("frame cycling every 5 units", mp, "alt")], at=3, xlabels=["start 1", "start 2", "start 3", "start 4", "start 5"],
    ymin=0, ymax=55, ylab="sample mean",
    caption="Both frames have a population mean near %s and %s. For the trending frame the systematic variance is %s against %s for SRSWOR, so ordering helps. For the cycling frame it is %s against %s: about %.0f times as large (the standard error about %.0f times), since the interval 5 locks onto the cycle." % (r(Yt, 1), r(Yp, 1), r(vt, 2), r(vst, 2), r(vp, 2), r(vsp, 2), float(vp / vsp), float(vp / vsp) ** 0.5)))
assert abs(Yt - Yp) < 3

write("seed/lesson_sampling_t5.json", VIS, "1.14", "visuals added: start animation, circular means, SRS vs systematic compare, periodic frame; all starts enumerated")
