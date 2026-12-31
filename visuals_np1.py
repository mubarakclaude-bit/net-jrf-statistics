#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t1 (Mann-Whitney U), seed/lesson_nonparam_t1.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
from collections import Counter
sys.path.insert(0, "tools")
from visuals_lib import *

def midranks(vals):
    s = sorted(vals); out = {}
    for v in set(vals):
        pos = [i + 1 for i, t in enumerate(s) if t == v]
        out[v] = F(sum(pos), len(pos))
    return [out[v] for v in vals]

def fm(x):
    x = F(x); return str(x.numerator) if x.denominator == 1 else str(float(x))

VIS = {}

# s0: independent vs linked
VIS["s0"] = [compare("design-compare", "Independent groups or linked observations?",
    "Two columns. Independent groups: different units in each group, compare the whole groups, Mann–Whitney U. "
    "Linked observations: the same or matched units, analyse the within-pair differences, a signed-rank or sign test.",
    [("Independent groups", "ac", ["Different units in each group", "Nothing ties one value to one value in the other group",
                                   "Pool all values and rank them together", "Mann–Whitney U"]),
     ("Linked observations", "och", ["The same unit twice, or matched pairs", "Each value belongs with a partner",
                                      "Take the difference within each pair", "Signed-rank or sign test, not Mann–Whitney"])],
    at=1, caption="Decide the design first. Only the left column is a Mann–Whitney problem.")]

# s2: the pooled ranking
g1, g2 = [4, 8, 10], [5, 8, 12]
pool = sorted(g1 + g2)
rk = dict(zip(pool, midranks(pool)))
assert pool == [4, 5, 8, 8, 10, 12] and rk[8] == F(7, 2)
# attach group labels in pooled order; the two 8s are one from each group
lab = ["1", "2", "1", "2", "1", "2"]
assert [v for v, l in zip(pool, lab) if l == "1"] == g1 and [v for v, l in zip(pool, lab) if l == "2"] == g2
R1 = sum(rk[v] for v in g1); R2 = sum(rk[v] for v in g2)
assert (R1, R2) == (F(19, 2), F(23, 2)) and R1 + R2 == F(21)
tone = {"1": "ac", "2": "och"}
rows = [[{"t": v, "tone": tone[l]} for v, l in zip(pool, lab)],
        [{"t": "G" + l, "tone": tone[l]} for l in lab],
        [{"t": i + 1, "tone": "dim"} for i in range(6)],
        [{"t": fm(rk[v]), "tone": tone[l]} for v, l in zip(pool, lab)]]
VIS["s2"] = [plotgrid("pooled-ranks", "The pooled sample, sorted, with ranks",
    "A table of the six pooled values 4, 5, 8, 8, 10, 12 in order, each coloured by group. Below are the positions 1 to 6 "
    "and the ranks 1, 2, 3.5, 3.5, 5, 6: the two tied 8s share rank 3.5. Group 1 ranks add to 9.5 and group 2 ranks to 11.5.",
    rows, at=0, rowh=["value", "group", "position", "rank"], colh=["1st", "2nd", "3rd", "4th", "5th", "6th"],
    key=[("ac", "Group 1"), ("och", "Group 2")],
    caption="The tied 8s hold positions 3 and 4, so each gets the average, 3.5. Group 1's ranks add to 9.5 and group 2's to "
            "11.5; together 21 = 1 + 2 + … + 6.")]

# s3: U as a pair count
def cmpc(x, y): return F(1) if x > y else (F(1, 2) if x == y else F(0))
M = [[cmpc(x, y) for y in g2] for x in g1]
U1 = sum(sum(r) for r in M)
U2 = R2 - F(3 * 4, 2)
assert U1 == R1 - F(3 * 4, 2) == F(7, 2) and U2 == F(11, 2) and U1 + U2 == 9 == 3 * 3
cells = {F(1): ("1", "ac"), F(1, 2): ("0.5", "och"), F(0): ("0", "dim")}
rows = [[{"t": cells[c][0], "tone": cells[c][1]} for c in r] for r in M]
VIS["s3"] = [plotgrid("pair-count", "U₁ counts the pairs where group 1 is higher",
    "A three by three table comparing each group 1 value (4, 8, 10) with each group 2 value (5, 8, 12). A cell is 1 when the "
    "group 1 value is larger, 0.5 for a tie and 0 otherwise. The cells add to 3.5, which is U₁. The other 5.5 of the nine "
    "pairs belong to U₂.",
    rows, at=3, rowh=["x = 4", "x = 8", "x = 10"], colh=["y = 5", "y = 8", "y = 12"],
    key=[("ac", "group 1 higher: 1"), ("och", "tie: 0.5"), ("dim", "group 2 higher: 0")],
    caption="U₁ is a count of pairs, and the nine pairs are shared between the two groups: U₁ = 3.5 here, U₂ = 5.5, and "
            "3.5 + 5.5 = 9 = n₁n₂. The rank-sum route, 9.5 − 6 = 3.5, gives the same number.")]

# s4: the exam data
ES = [65, 57, 74, 43, 39, 88, 62, 69, 70, 72, 59, 60, 80, 83, 50]
LC = [85, 87, 92, 98, 90, 88, 75, 72, 60, 93, 88, 89, 96, 73, 62]
allv = ES + LC
rr = midranks(allv)
RE = sum(rr[:15]); RL = sum(rr[15:])
assert RE + RL == F(30 * 31, 2)
UE = RE - F(15 * 16, 2); UL = RL - F(15 * 16, 2)
assert UE + UL == 225
Umin = min(UE, UL)
yE = [1] * 15; yL = [2] * 15
assert (min(ES), max(ES), min(LC), max(LC)) == (39, 88, 60, 98)
sc = chart("exam-strip", "scatter", "June 2026 Q42: where each group sits on the score line",
    "Two rows of dots on a common score axis from 39 to 98. The lower row, ES, has 15 scores mostly between 39 and 88. "
    "The upper row, LC, has 15 scores mostly between 60 and 98. The LC dots sit clearly to the right.",
    None, [series("ES (lower row)", yE, "main", x=ES), series("LC (upper row)", yL, "alt", x=LC)],
    xlab="score", ylab="group (1 = ES, 2 = LC)", ymin=0.4, ymax=2.6, xmin=35, xmax=100, at=None,
    caption="Pooling the 30 scores and ranking them is what turns this picture into a number. The LC row sits to the "
            "right, so it takes the higher ranks: rank sums R_ES = %s and R_LC = %s, giving U_ES = %s and U_LC = %s." % (
            fm(RE), fm(RL), fm(UE), fm(UL)))
VIS["s4"] = [sc]

# s7: exact null for n1 = n2 = 4, and the derivation of E(U)
n1 = n2 = 4; N = 8
cnt = Counter()
for c in itertools.combinations(range(1, N + 1), n1):
    cnt[sum(c) - n1 * (n1 + 1) // 2] += 1
tot = sum(cnt.values()); assert tot == 70
xs = list(range(0, n1 * n2 + 1)); ys = [F(cnt[u], tot) for u in xs]
mean = sum(u * p for u, p in zip(xs, ys)); var = sum((u - mean) ** 2 * p for u, p in zip(xs, ys))
assert mean == F(n1 * n2, 2) == 8 and var == F(n1 * n2 * (N + 1), 12) == 12
tail = sum(cnt[u] for u in (0, 1)); assert tail == 2
VIS["s7"] = [
  steps("mean-steps", "Why E(U) = n₁n₂/2", "Four steps: U counts pairs where group 1 is higher, there are n₁n₂ pairs, "
    "each pair is equally likely to go either way under the null, so the expected count is half of n₁n₂.",
    [("U₁ is a pair count", "U₁ adds 1 for every pair (x, y) with x above y, and 0.5 for a tie.", None),
     ("There are n₁n₂ pairs", "Every group 1 value meets every group 2 value once. With 4 and 4 that is 16 pairs.", "n₁n₂ = 4 × 4 = 16"),
     ("Under H₀ each pair is a fair coin", "If the groups come from one distribution, either value is equally likely to be the larger.", "P(x above y) = 1/2"),
     ("Add the expectations", "The mean of a sum is the sum of the means.", "E(U₁) = n₁n₂ × 1/2 = 8")], at=0,
    caption="This is the mean of the bar chart below: with 4 and 4, E(U) = 8."),
  chart("u-null", "bar", "Exact null distribution of U for 4 and 4 observations",
    "Bar chart of the 70 equally likely rank arrangements of 4 and 4 observations. U runs from 0 to 16, symmetric, tallest "
    "at 8 with probability 8/70. A mark at 8 shows the mean, and the two lowest bars, U = 0 and U = 1, are shaded.",
    xs, [series("P(U = u)", ys)], at=2, xlab="U", ylab="probability", marks=[{"x": 8, "label": "E(U) = 8", "style": "alt"}],
    shade={"from": 0, "to": 1, "series": 0, "label": "2/70"}, ymin=0,
    caption="Counting all 70 ways to place the 4 ranks of group 1 among 8 gives mean 8 and variance 12 = 4·4·9/12, exactly "
            "the formulas. The shaded tail P(U ≤ 1) = 2/70 ≈ %s, so a two-sided p-value for U = 1 is about %s." % (
            r(F(2, 70), 4), r(F(4, 70), 3)))]
assert cnt[8] == 8 and r(F(2, 70), 4) == 0.0286 and r(F(4, 70), 3) == 0.057

write("seed/lesson_nonparam_t1.json", VIS, "1.11",
      "visuals added: design compare, pooled ranking grid, pair-count grid, exam-data strip, E(U) steps, exact U null; "
      "verified rank sums 9.5 and 11.5, U1 3.5 and U2 5.5, exam rank sums add to 465, exact null mean 8, variance 12, P(U<=1)=2/70.")
