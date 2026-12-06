#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t6 (Kolmogorov-Smirnov and runs tests), seed/lesson_nonparam_t6.json. Method: docs/VISUALS.md."""
import sys, itertools
from math import comb
from fractions import Fraction as F
from collections import Counter
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

def runs_of(s): return [("".join(g)) for _, g in itertools.groupby(s)]

def runrow(s):
    cells = []
    for i, (k, g) in enumerate(itertools.groupby(s)):
        cells += [{"t": k, "tone": "ac" if i % 2 == 0 else "och"} for _ in g]
    return cells

# s1 body[1]: clustering and alternation, 5 + 5 labels
a, b = "PPPPPFFFFF", "PFPFPFPFPF"
assert len(runs_of(a)) == 2 and len(runs_of(b)) == 10 and a.count("P") == b.count("P") == 5
VIS["s1"] = [plotgrid("cluster-alternate", "Clustered and alternating sequences of the same labels",
    "Two rows of ten symbols with five P and five F each. The top row, PPPPPFFFFF, is two runs: all the P then all the F. The bottom "
    "row, PFPFPFPFPF, is ten runs: the labels alternate at every step.",
    [runrow(a), runrow(b)], at=1, rowh=["clustered: 2 runs", "alternating: 10 runs"],
    key=[("ac", "odd-numbered runs"), ("och", "even-numbered runs")],
    caption="Same labels, same counts, opposite order. The runs test reads this difference: too few runs means clustering, too "
            "many means alternation.")]

# s3 blocks[1]: D as the largest vertical gap
VIS["s3"] = [anatomy("d-anatomy", "The one-sample KS statistic, piece by piece",
    "The formula D equals the supremum over x of the absolute value of F n of x minus F zero of x, with each part labelled: the "
    "largest value over all x, of the gap, between the sample's step curve and the reference curve.",
    [("D", "the test statistic", "ac"), ("=", None, None), ("sup ₓ", "the largest value over all x", "och"),
     ("|", None, None), ("Fₙ(x)", "the sample's step curve", "ok"), ("−", None, None), ("F₀(x)", "the reference curve", "bad"),
     ("|", None, None)], at=1,
    caption="One number: how far apart the two curves get, at their worst point.")]

# s4: worked KS, drawn on the probability scale (u = F0(x))
u = [F(10, 100), F(35, 100), F(55, 100), F(75, 100), F(95, 100)]; n = 5
up = [(F(i + 1, n) - ui) for i, ui in enumerate(u)]       # F_n(x_i) - F0(x_i)
dn = [(ui - F(i, n)) for i, ui in enumerate(u)]           # F0(x_i) - F_n(x_i-)
D = max(up + dn); assert D == F(15, 100) and F(4, 5) - F(3, 4) == F(1, 20)
where = [r(ui) for ui, d1, d2 in zip(u, up, dn) if d2 == D or d1 == D]
assert where == [0.35, 0.55, 0.75, 0.95]
xs, ys = [0.0], [0.0]
for i, ui in enumerate(u):
    xs += [r(ui), r(ui)]; ys += [r(F(i, n)), r(F(i + 1, n))]
xs.append(1.0); ys.append(1.0)
assert ys[-1] == 1 and len(xs) == len(ys) == 12
VIS["s4"] = [chart("ks-steps", "line", "The sample steps against the reference line",
    "A staircase that rises by 0.2 at each of five points on the axis, 0.10, 0.35, 0.55, 0.75 and 0.95, and a dashed straight "
    "diagonal from 0 to 1 for the reference CDF, drawn on the scale of F₀. The largest vertical gap between them is 0.15, just before "
    "the jumps at 0.35, 0.55, 0.75 and 0.95.",
    None, [series("sample step curve Fₙ", ys, "main", x=xs), series("reference F₀", [0, 1], "alt", x=[0, 1])],
    xlab="reference CDF value, F₀(x)", ylab="cumulative proportion", xmin=0, xmax=1, ymin=0, ymax=1,
    marks=[{"x": 0.35, "label": "gap 0.15", "style": "aux"}, {"x": 0.55, "style": "aux"}, {"x": 0.75, "style": "aux"}, {"x": 0.95, "style": "aux"}],
    caption="The horizontal axis is F₀ itself, so the reference is the diagonal. The staircase sits below it by 0.15 just before "
            "each of four jumps, and no gap is bigger, so D = 0.15. At each observation the gap above the line is at most 0.10.")]
assert max(up) == F(1, 10) and min(F(i, n) for i in range(1)) == 0
assert all(x <= F(1, 10) for x in up)

# s7: runs
# blocks[0]: PPPFFP
s = "PPPFFP"; assert runs_of(s) == ["PPP", "FF", "P"]
VIS["s7"] = [plotgrid("pppffp", "PPPFFP has three runs", "A single row of six symbols P P P F F P, coloured by run: PPP, then FF, then P, so three runs.",
    [runrow(s)], at=0, key=[("ac", "run 1 and run 3"), ("och", "run 2")], caption="The row shows the definition in the text: PPP, FF and P.")]
n1 = n2 = 5; N = 10
cnt = Counter()
for pos in itertools.combinations(range(N), n1):
    sq = ["F"] * N
    for q in pos: sq[q] = "P"
    cnt[len(runs_of("".join(sq)))] += 1
tot = comb(N, n1); assert sum(cnt.values()) == tot == 252
xs = list(range(2, 11)); ys = [F(cnt[k], tot) for k in xs]
mean = sum(k * p for k, p in zip(xs, ys)); var = sum((k - mean) ** 2 * p for k, p in zip(xs, ys))
assert mean == 1 + F(2 * n1 * n2, N) == 6 and var == F(2 * n1 * n2 * (2 * n1 * n2 - N), N * N * (N - 1)) == F(20, 9)
low = sum(cnt[k] for k in (2, 3)); assert cnt[2] == 2 and cnt[10] == 2 and low == 2 + 8
VIS["s7"].append(chart("runs-null", "bar", "Exact null distribution of the number of runs, 5 labels of each kind",
    "Bar chart of the number of runs, 2 to 10, over all 252 equally likely orderings of five P and five F. It is symmetric and "
    "tallest at 6, with probability 72/252. A mark at 6 shows the mean, and the bars at 2 and 3 are shaded.",
    xs, [series("P(R = r)", ys)], at=3, xlab="number of runs, R", ylab="probability", marks=[{"x": 6, "label": "E(R) = 6", "style": "alt"}],
    shade={"from": 2, "to": 3, "series": 0, "label": "10/252"}, ymin=0,
    caption="The mean is 6 = 1 + 2·5·5/10 and the variance 20/9 ≈ %s, the same as the formulas. Both extremes, clustering "
            "(R = 2) and strict alternation (R = 10), have probability 2/252. Three runs or fewer has probability 10/252 ≈ %s." % (
            r(var, 3), r(F(10, 252), 3))))
assert cnt[6] == 72 == max(cnt.values()) and r(F(10, 252), 3) == 0.04

write("seed/lesson_nonparam_t6.json", VIS, "1.1",
      "visuals added: clustered and alternating rows, KS formula anatomy, step curve with largest gap, PPPFFP run row, exact runs null; "
      "verified D = 0.15 in the worked data, run counts 2 and 10, runs null mean 6 and variance 20/9 over 252 orderings.")
