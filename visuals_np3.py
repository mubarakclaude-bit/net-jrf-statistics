#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t3 (Kruskal-Wallis and Friedman), seed/lesson_nonparam_t3.json. Method: docs/VISUALS.md."""
import sys
from math import exp, log
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1: how each test ranks
VIS["s1"] = [compare("two-rankings", "Two designs, two ways of ranking",
    "Two columns. Kruskal–Wallis: independent groups, one pooled ranking of all observations, group rank sums, H on k−1 degrees of freedom. "
    "Friedman: the same units under every treatment, ranks 1 to k inside each block, treatment rank totals, Q.",
    [("Kruskal–Wallis", "ac", ["Design: different units in each group", "Rank: all N observations in one list",
                                "Add: ranks by group, giving R_j", "Compare: R_j with n_j(N+1)/2"]),
     ("Friedman", "och", ["Design: the same unit under every treatment", "Rank: 1 to k inside each block",
                           "Add: ranks by treatment, down the blocks, giving R_j", "Compare: R_j with b(k+1)/2"])],
    at=1, caption="The only difference is where the ranking happens: across everyone, or inside each block.")]

# s2: within-patient ranks and column totals (an illustration; patient 1 is the lesson's A=3, B=1, C=2)
blocks = [(3, 1, 2), (2, 1, 3), (1, 2, 3), (3, 1, 2)]
assert all(sorted(b) == [1, 2, 3] for b in blocks)
tot = [sum(b[j] for b in blocks) for j in range(3)]
assert tot == [9, 5, 10] and sum(tot) == 4 * (1 + 2 + 3) == 24
tc = ["ac", "och", "ok"]
rows = [[{"t": v, "tone": tc[j]} for j, v in enumerate(b)] for b in blocks]
rows.append([{"t": "R = %d" % t, "tone": tc[j]} for j, t in enumerate(tot)])
VIS["s2"] = [plotgrid("block-ranks", "Ranks inside each patient, then totals by treatment",
    "A table with four patients as rows and treatments A, B and C as columns. Each row holds the ranks 1, 2 and 3 once. "
    "Patient 1 has A = 3, B = 1, C = 2. A last row gives the treatment totals 9, 5 and 10, which add to 24.",
    rows, at=1, rowh=["Patient 1", "Patient 2", "Patient 3", "Patient 4", "Total"], colh=["A", "B", "C"],
    key=[("ac", "A"), ("och", "B"), ("ok", "C")],
    caption="An illustration with made-up ranks for patients 2 to 4. Every row uses 1, 2, 3 once, so the totals must add to "
            "4 × 6 = 24. Here A has the highest ranks overall and B the lowest.")]

# s3: chi-square reference for H, k = 3 groups (2 degrees of freedom)
crit = -2 * log(0.05); assert abs(crit - 5.991465) < 1e-5
xs = grid(0, 12, 60)
dens = [0.5 * exp(-x / 2) for x in xs]
VIS["s3"] = [chart("chi2-ref", "line", "What H is compared with: chi-square, k − 1 = 2 degrees of freedom",
    "A decreasing curve starting at 0.5 when H is 0 and falling toward 0 by H = 12. A mark at 5.99 and shading to the right of it "
    "show the upper 5% tail, the rejection region for three groups.",
    xs, [series("χ² density, 2 df", dens)], at=1, xlab="H", ylab="density", marks=[{"x": r(crit, 3), "label": "5.99", "style": "alt"}],
    shade={"from": r(crit, 3), "to": 12, "series": 0, "label": "5%"}, ymin=0,
    caption="For three groups H is judged against this curve. A value beyond 5.99 puts it in the top 5%. A small H means the "
            "group rank sums sit close to what chance would give.")]

# s4: the worked rank sums against their expected value
Rj = [10, 26, 42]; n = [4, 4, 4]; N = 12
assert sum(Rj) == N * (N + 1) // 2 == 78
E = [F(nj * (N + 1), 2) for nj in n]; assert E == [26, 26, 26]
H = F(12, N * (N + 1)) * sum(F(R * R, nj) for R, nj in zip(Rj, n)) - 3 * (N + 1)
assert H == F(128, 13) and abs(float(H) - 9.846154) < 1e-6
p = exp(-float(H) / 2); assert float(H) > crit and 0.007 < p < 0.008
VIS["s4"] = [chart("rank-sums", "bar", "Rank sums against what chance would give",
    "Bar chart of three group rank sums, 10, 26 and 42, for groups 1, 2 and 3. A dashed line at 26 marks the rank sum each group "
    "would have on average if the groups did not differ. Group 2 sits on the line, group 1 well below it and group 3 well above.",
    [1, 2, 3], [series("R_j", Rj)], xlab="group", ylab="rank sum", ymin=0, ymax=48, hline=[{"y": 26, "label": "expected, 26"}],
    xlabels=["Group 1", "Group 2", "Group 3"],
    caption="H adds up how far these bars sit from the line, squared and scaled: H = %s. That is past 5.99, with p ≈ %s. The ranks "
            "total 78 = 12·13/2, so the bars always balance around the line." % (r(H, 3), r(p, 4)))]

# s7: the Friedman procedure
VIS["s7"] = [steps("friedman-steps", "Friedman, one move at a time", "Four steps for the Friedman test: rank within each block, "
    "add ranks down each treatment, check the total, then compute Q and compare with chi-square on k minus 1 degrees of freedom.",
    [("Rank inside each block", "Give 1 to k to the k treatments of one block. Ties share an average rank.", "ranks 1, …, k per block"),
     ("Add down each treatment", "Sum each treatment's ranks over the b blocks.", "R_j = Σ ranks of treatment j"),
     ("Check the total", "Every block uses 1 + … + k, so the totals must add to b·k(k+1)/2.", "b = 4, k = 3: 4 × 6 = 24"),
     ("Form Q and compare", "Large spread in the R_j gives large Q.", "Q = 12/{bk(k+1)} ΣR_j² − 3b(k+1), on k − 1 df")],
    at=1)]
assert 4 * 3 * 4 // 2 == 24

write("seed/lesson_nonparam_t3.json", VIS, "1.10",
      "visuals added: ranking-design compare, within-block ranks grid, chi-square reference, rank-sum bars, Friedman steps; "
      "verified grid totals add to 24, 5% point of chi-square(2) is 5.99, H = 9.846 for rank sums 10, 26, 42 (p about 0.0073).")
