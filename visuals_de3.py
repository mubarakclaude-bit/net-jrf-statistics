#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t3 (factorial experiments), seed/lesson_design_t3.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# lesson data (s5): cell means
y = {("-", "-"): 9, ("+", "-"): 13, ("-", "+"): 11, ("+", "+"): 19}   # (A level, B level)
Aeff = F(y["+", "-"] + y["+", "+"] - y["-", "-"] - y["-", "+"], 2)
Beff = F(y["-", "+"] + y["+", "+"] - y["-", "-"] - y["+", "-"], 2)
simA_lo, simA_hi = y["+", "-"] - y["-", "-"], y["+", "+"] - y["-", "+"]
AB = simA_hi - simA_lo
assert (Aeff, Beff, simA_lo, simA_hi, AB) == (6, 4, 4, 8, 4)

# s1: the four treatment combinations as a 2 x 2 layout
VIS["s1"] = [plotgrid("combos-2x2", "The four treatment combinations of a 2² design",
    "A two by two table. Columns are the two levels of A, low and high; rows are the two levels of B. The cells hold (1) for both low, a for A high only, b for B high only and ab for both high.",
    [["(1)", "a"], ["b", "ab"]], at=0, rowh=["B low", "B high"], colh=["A low", "A high"],
    tones={"(1)": "dim", "a": "ac", "b": "ok", "ab": "och"},
    caption="Standard labels: a letter is written when that factor is at its high level, (1) means all low. These four cells are the whole experiment.")]

# s2: cell means with marginals
mA = {l: F(y[l, "-"] + y[l, "+"], 2) for l in "-+"}
mB = {l: F(y["-", l] + y["+", l], 2) for l in "-+"}
assert (mA["-"], mA["+"], mB["-"], mB["+"]) == (10, 16, 11, 15)
assert mA["+"] - mA["-"] == Aeff and mB["+"] - mB["-"] == Beff
s = lambda v: str(int(v))
VIS["s2"] = [plotgrid("marginals", "Main effects are differences of marginal means",
    "A three by three table. Inner cells are the four cell means 9, 13, 11 and 19. The last column gives B marginal means 11 and 15; the last row gives A marginal means 10 and 16. The A effect is 16 minus 10, which is 6, and the B effect is 15 minus 11, which is 4.",
    [[s(y["-", "-"]), s(y["+", "-"]), s(mB["-"])], [s(y["-", "+"]), s(y["+", "+"]), s(mB["+"])], [s(mA["-"]), s(mA["+"]), ""]],
    at=1, rowh=["B low", "B high", "A margin"], colh=["A low", "A high", "B margin"],
    tones={"10": "ac", "16": "ac", "11": "ok", "15": "ok"},
    caption="Average down each column to get A's marginal means: 10 and 16, so A = 6. Average across each row to get B's: 11 and 15, so B = 4. "
            "Cell means are the worked example's 9, 13, 11, 19.")]

# s3: interaction plot, and the additive-effect bar chart
VIS["s3"] = [
 chart("interaction-plot", "line", "Interaction plot of the worked 2² cell means",
    "Two lines against the level of A, from low at 0 to high at 1. The solid line for B low rises from 9 to 13, a rise of 4. The dashed line for B high rises from 11 to 19, a rise of 8. The lines are not parallel.",
    [0, 1], [series("B low", [y["-", "-"], y["+", "-"]]), series("B high", [y["-", "+"], y["+", "+"]], "alt")], at=1,
    xlab="level of A (0 = low, 1 = high)", ylab="mean response", ymin=6, ymax=22,
    caption="Slopes are the simple effects of A: 4 at B low, 8 at B high. The interaction is the difference of slopes, 8 − 4 = 4. "
            "Parallel lines would mean no interaction."),
 chart("additive-effect", "bar", "An additive that helps at low temperature and hurts at high",
    "Two bars. At low temperature the additive's effect on yield is plus 2; at high temperature it is minus 3. A line at minus 0.5 marks their average, the marginal effect of the additive.",
    [1, 2], [series("effect of the additive", [2, -3])], at=2, xlabels=["low temp", "high temp"], ylab="change in yield",
    hline=[{"y": -0.5, "label": "average −0.5"}], ymin=-4, ymax=3,
    caption="The average, −0.5, says the additive does almost nothing. Neither bar says that. The interaction contrast is (−3) − 2 = −5. "
            "Report the simple effects.")]
assert (2 + -3) / 2 == -0.5 and -3 - 2 == -5

# s4: sign table of the 2^3 factorial
rows, cells = [], []
names = []
cols = ["A", "B", "C", "AB", "AC", "BC", "ABC"]
vec = {c: [] for c in cols}
for c_, b_, a_ in itertools.product((-1, 1), repeat=3):   # a fastest
    lab = "".join(ch for ch, lv in zip("abc", (a_, b_, c_)) if lv == 1) or "(1)"
    names.append(lab)
    lv = {"A": a_, "B": b_, "C": c_}
    row = []
    for c in cols:
        sgn = 1
        for ch in c: sgn *= lv[ch]
        vec[c].append(sgn); row.append("+" if sgn > 0 else "−")
    cells.append(row)
assert len(names) == 8 and names[:4] == ["(1)", "a", "b", "ab"]
assert all(sum(v) == 0 for v in vec.values())
for c1, c2 in itertools.combinations(cols, 2):
    assert sum(p * q for p, q in zip(vec[c1], vec[c2])) == 0
assert len(cols) == 7 == 8 - 1
VIS["s4"] = [plotgrid("signs-2cubed", "The seven effects of a 2³ design as sign columns",
    "A table with eight rows, the treatment combinations, and seven columns: A, B, C, AB, AC, BC and ABC. Each cell is plus or minus. Every column has four plus and four minus signs.",
    cells, at=1, rowh=names, colh=cols, tones={"+": "ok", "−": "bad"},
    caption="An interaction's sign is the product of its factors' signs. Every column has four + and four −, and any two columns multiply to zero over the eight rows: "
            "seven orthogonal contrasts, 7 df.")]

# s6: df for the replicated 2^2 with r = 2 (the lesson's s7 layout)
rep = 2; Nn = 4 * rep
dfs = [("A", 1), ("B", 1), ("AB", 1), ("Pure error", 4 * (rep - 1)), ("Total", Nn - 1)]
assert 1 + 1 + 1 == 3 and 3 + dfs[3][1] == dfs[4][1] == 7
VIS["s6"] = [plotgrid("df-2x2-r2", "Degrees of freedom for a 2² factorial with 2 replicates",
    "A table with five rows: A, B and AB each have 1 degree of freedom, pure error has 4 and the total is 7, for 8 observations.",
    [[str(d)] for _, d in dfs], at=1, rowh=[n for n, _ in dfs], colh=["df"],
    caption="Three factorial contrasts use the 3 treatment df. Pure error is 4(r − 1) = 4. 3 + 4 = 7 = N − 1 with N = 8.")]
write("seed/lesson_design_t3.json", VIS, "4.12",
      "visuals added: 2x2 layout, marginal-means table, interaction plot, additive-effect bars, 2^3 sign table, 2x2 df table; "
      "verified A = 6, B = 4, AB = 4 from the lesson's cell means, column sums and pairwise orthogonality of the seven 2^3 contrasts, df sums.")
