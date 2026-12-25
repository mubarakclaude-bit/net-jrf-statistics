#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t4 (Spearman rho and Kendall tau), seed/lesson_np4.json. Method: docs/VISUALS.md."""
import sys, itertools
from math import asin, pi, comb
from fractions import Fraction as F
from collections import Counter
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
X = [5, 7, 8, 4, 1, 6, 2, 3, 9, 10]      # crude ranks, from the lesson
Y = [3, 2, 4, 1, 5, 8, 7, 6, 9, 10]      # gasoline ranks, from the lesson
n = 10
d = [a - b for a, b in zip(X, Y)]
assert d == [2, 5, 4, 3, -4, -2, -5, -3, 0, 0] and sum(d) == 0 and sorted(X) == sorted(Y) == list(range(1, 11))
d2 = [v * v for v in d]; S = sum(d2); assert S == 108
rho = 1 - F(6 * S, n * (n * n - 1)); assert r(rho) == 0.345455
# pearson on the ranks gives the same number
mx = F(n + 1, 2)
pear = sum((a - mx) * (b - mx) for a, b in zip(X, Y)) / sum((a - mx) ** 2 for a in X)
assert pear == rho
C = Dd = 0
pairs = {}
for i, j in itertools.combinations(range(n), 2):
    s = (X[i] - X[j]) * (Y[i] - Y[j])
    pairs[(i, j)] = s > 0
    C += s > 0; Dd += s < 0
tau = F(C - Dd, comb(n, 2)); assert (C, Dd) == (29, 16) and r(tau) == 0.288889

# exact null of sum d^2 by running through all permutations (any n)
def null(nn):
    cnt = Counter()
    base = range(1, nn + 1)
    for p in itertools.permutations(base):
        cnt[sum((a - b) ** 2 for a, b in zip(base, p))] += 1
    return cnt
c5 = null(5); assert F(sum(v for k, v in c5.items() if k <= 4), 120) == F(8, 120) and 1 - F(6 * 4, 5 * 24) == F(4, 5)
c10 = null(10); tot10 = sum(c10.values()); assert tot10 == 3628800
p_exact = F(sum(v for k, v in c10.items() if k <= S), tot10); assert r(p_exact, 3) == 0.165, r(p_exact, 4)
assert max(c10) == 10 * 99 // 3 == 330

# s1 body[0]: the rank table
cols = [str(i) for i in range(1, 11)] + ["Σ"]
dt = lambda v: "dim" if v == 0 else ("ac" if v > 0 else "och")
rows = [[{"t": v, "tone": "dim"} for v in X] + [{"t": sum(X), "tone": "dim"}],
        [{"t": v, "tone": "dim"} for v in Y] + [{"t": sum(Y), "tone": "dim"}],
        [{"t": v, "tone": dt(v)} for v in d] + [{"t": sum(d), "tone": "dim"}],
        [{"t": v, "tone": dt(d[i])} for i, v in enumerate(d2)] + [{"t": S, "tone": "ok"}]]
VIS["s1"] = [plotgrid("rank-table", "The ten pairs of ranks, their differences and squares",
    "A table with ten year columns and a total column. Rows: crude rank 5, 7, 8, 4, 1, 6, 2, 3, 9, 10; gasoline rank 3, 2, 4, 1, "
    "5, 8, 7, 6, 9, 10; difference 2, 5, 4, 3, −4, −2, −5, −3, 0, 0, which adds to 0; squared difference adding to 108.",
    rows, at=0, rowh=["crude rank", "gasoline rank", "d", "d²"], colh=cols,
    key=[("ac", "crude ranked higher"), ("och", "gasoline ranked higher"), ("ok", "Σd² = 108")],
    caption="The differences always add to 0, so that total checks the subtraction. The squares add to 108, and "
            "ρ = 1 − 6·108/990 = %s." % r(rho, 6)),
  chart("rank-scatter", "line", "The same ten pairs, as ranks",
    "Ten dots plotted with crude rank across and gasoline rank up, with a dashed diagonal line for perfect agreement. The dots "
    "follow the diagonal loosely and the last two sit at the top right, both on the line at ranks 9 and 10.",
    None, [series("years (dots)", Y, "main", x=X, dots=True), series("perfect agreement", [1, 10], "alt", x=[1, 10])],
    at=3, xlab="crude rank", ylab="gasoline rank", equal=True, xmin=0, xmax=11, ymin=0, ymax=11,
    caption="A rank scatter shows agreement of order only. The last two years sit on the line; the middle years fall well to "
            "either side of it, and that scatter is the 108.")]
# at 4: the exact null
xs = list(range(0, 331, 2)); assert all(k % 2 == 0 for k in c10)
ys = [F(c10[k], tot10) for k in xs]
VIS["s1"].append(chart("null-n10", "bar", "How often chance gives Σd² of 108 or less, for 10 ranks",
    "Bar chart of the exact distribution of the sum of squared rank differences for ten ranks, from 0 to 330, bell-shaped and "
    "centred at 165. The bars from 0 to 108 are shaded and a mark sits at 108.",
    xs, [series("probability", ys)], at=4, xlab="Σd²", ylab="probability", marks=[{"x": 108, "label": "108", "style": "alt"}],
    shade={"from": 0, "to": 108, "series": 0, "label": "0.165"}, ymin=0,
    caption="All 3,628,800 orderings were counted. The shaded share, %s, is the chance of agreeing at least this well with no "
            "relationship at all." % r(p_exact, 3)))
assert all(c10[k] == c10[330 - k] for k in xs) and sum(k * v for k, v in c10.items()) == 165 * tot10

# s3 blocks[4]: concordant and discordant pairs
rows = []
for i in range(n):
    rows.append([({"t": "C", "tone": "ok"} if pairs[(i, j)] else {"t": "D", "tone": "bad"}) if j > i else "" for j in range(n)])
VIS["s3"] = [plotgrid("pair-matrix", "Every pair of years: concordant or discordant",
    "A ten by ten table, filled above the diagonal only, one cell for each of the 45 pairs of years. A cell reads C when crude "
    "and gasoline order the two years the same way and D when they disagree. There are 29 C cells and 16 D cells.",
    rows, at=4, rowh=[str(i) for i in range(1, 11)], colh=[str(i) for i in range(1, 11)],
    key=[("ok", "concordant: 29"), ("bad", "discordant: 16")],
    caption="29 of the 45 pairs agree and 16 disagree, so τ = (29 − 16)/45 = %s. Each cell is one pair; ρ squares distances, τ "
            "just counts these cells." % r(tau, 6))]

# s7 blocks[1], [2]: population rank correlations under bivariate normality
rg = grid(0, 1, 50)
rhoS = lambda x: 6 / pi * asin(x / 2); tauf = lambda x: 2 / pi * asin(x)
assert r(rhoS(0.5), 6) == 0.482584 and r(tauf(0.5), 6) == 0.333333
assert r(1.5 * tauf(0.3), 6) == 0.29096 and r(rhoS(0.3), 6) == 0.287564
assert r(1.5 * tauf(0.8), 6) == 0.885502 and r(rhoS(0.8), 6) == 0.785939
ER = lambda x, nn=10: 6 / (pi * (nn + 1)) * (asin(x) + (nn - 2) * asin(x / 2))
assert r(ER(0.5), 6) == 0.441879
VIS["s7"] = [chart("pop-rank-corr", "line", "Population ρ_S and τ against Pearson's r, and the 3τ/2 rule",
    "Three curves against Pearson's r from 0 to 1. The solid curve is the population Spearman ρ_S, the dashed curve is 3τ/2, "
    "and the dotted curve is τ. The solid and dashed curves are close at small r and part company near r = 0.8, where the "
    "dashed curve is above 0.88 and the solid curve is about 0.79. The dashed curve ends at 1.5, above the line at 1.",
    rg, [series("ρ_S", [rhoS(v) for v in rg]), series("3τ/2", [1.5 * tauf(v) for v in rg], "alt"),
         series("τ", [tauf(v) for v in rg], "aux")],
    at=2, xlab="Pearson r", ylab="population value", marks=[{"x": 0.8, "label": "r = 0.8", "style": "alt"}], ymin=0, ymax=1.5, hline=[{"y": 1, "label": "largest possible value, 1"}],
    caption="Solid and dashed agree for weak correlation (0.288 against 0.291 at r = 0.3). At r = 0.8 the rule gives 0.886 "
            "and the truth is 0.786, so 3τ/2 should not be used for strong association. It even ends at 1.5, above the largest possible 1.")]
assert r(rhoS(0.3), 3) == 0.288 and r(1.5 * tauf(0.3), 3) == 0.291 and r(1.5 * tauf(0.8), 3) == 0.886 and r(rhoS(0.8), 3) == 0.786
assert max(1.5 * tauf(v) for v in rg) > max(rhoS(v) for v in rg) and 1.5 * tauf(1) == 1.5

# s14 blocks[2]: the derivation
VIS["s14"] = [steps("sigma-d-steps", "From Pearson's r on ranks to 1 − 6Σd²/[n(n² − 1)]",
    "Five steps that turn Pearson's correlation of two rank columns into the Spearman formula: known mean and variance of the ranks, "
    "expand the squared differences, solve for the product sum, divide by the known constant.",
    [("Ranks have known moments", "Both columns are the integers 1 to n in some order.", "mean = (n+1)/2, Σ(R − R̄)² = n(n² − 1)/12"),
     ("Expand Σd²", "The mean terms cancel in the difference R − S.", "Σd² = Σ(R − R̄)² + Σ(S − S̄)² − 2Σ(R − R̄)(S − S̄)"),
     ("Solve for the product sum", "The first two sums are each n(n² − 1)/12.", "Σ(R − R̄)(S − S̄) = n(n² − 1)/12 − Σd²/2"),
     ("Divide by the constant", "Pearson's r divides by n(n² − 1)/12, which needs no computing from data.", "ρ = 1 − 6Σd²/[n(n² − 1)]"),
     ("Check with n = 10", "Σd² = 108 gives the exam value.", "1 − 6·108/990 = 0.345455")],
    at=2, caption="The 6 is 12 ÷ 2: the 12 from the rank variance, the 2 from the cross term.")]
assert F(6 * 108, 990) == F(36, 55) and r(1 - F(36, 55)) == 0.345455
var_r = F(1, n - 1); var_t = F(2 * (2 * n + 5), 9 * n * (n - 1))
assert r(var_r, 6) == 0.111111 and r(var_t, 6) == 0.061728
assert max(sum((a - b) ** 2 for a, b in zip(range(1, m + 1), reversed(range(1, m + 1)))) for m in (5, 6, 10)) == 330
assert [m * (m * m - 1) // 3 for m in (5, 6, 10)] == [40, 70, 330]

write("seed/lesson_np4.json", VIS, "1.10",
      "visuals added: rank table, rank scatter, exact n=10 null of sum d^2, concordance matrix, population rho_S and tau curves, derivation steps; "
      "verified sum d^2 108, rho 0.345455, tau 0.288889 from C=29 and D=16, exact one-sided p 0.165 by enumerating 10! orderings, "
      "and the lesson's 0.482584, 0.333333, 0.441879, 0.290960, 0.885502 values.")
