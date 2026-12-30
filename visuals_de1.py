#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t1 (ANOVA tables and df), seed/lesson_design_t1.json. Method: docs/VISUALS.md."""
import sys, math, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# --- s4 worked CRD data (taken from the lesson text)
data = {"A": [8, 9, 6, 7], "B": [10, 12, 9, 11], "C": [7, 8, 5, 6]}
a, n = 3, 4; N = a * n
G = sum(sum(v) for v in data.values()); assert G == 98
CF = F(G * G, N)
SST = sum(y * y for v in data.values() for y in v) - CF
SSTr = sum(F(sum(v) ** 2, n) for v in data.values()) - CF
SSE = SST - SSTr
assert (SST, SSTr, SSE) == (F(149, 3), F(104, 3), 15)
MSTr, MSE = SSTr / (a - 1), SSE / (N - a)
Fobs = MSTr / MSE
assert Fobs == F(52, 5) and (a - 1) + (N - a) == N - 1
means = {k: F(sum(v), n) for k, v in data.items()}
gm = F(G, N)
assert [float(means[k]) for k in "ABC"] == [7.5, 10.5, 6.5]
xs, ys = [], []
for i, k in enumerate("ABC"):
    for y in data[k]:
        xs.append(i + 1); ys.append(y)
VIS["s4"] = [chart("crd-points", "scatter", "The worked CRD: twelve yields, three groups",
    "Scatter plot of the twelve yields, four each for treatments A, B and C at x = 1, 2, 3. Treatment A ranges from 6 to 9, "
    "B from 9 to 12 and C from 5 to 8. Three dashed-style points mark the group means 7.5, 10.5 and 6.5 and a dotted line the grand mean, about 8.17.",
    None,
    [series("yields", ys, "main", x=xs),
     series("group means", [means["A"], means["B"], means["C"]], "alt", x=[1, 2, 3]),
     series("grand mean 98/12", [gm, gm], "aux", x=[0.5, 3.5])],
    xlab="treatment (1 = A, 2 = B, 3 = C)", ylab="yield", xmin=0.5, xmax=3.5, ymin=4, ymax=13,
    caption="SS_Treatment (104/3 ≈ 34.67) is the spread of the three group means about the grand mean. SS_Error (15) is the spread of points "
            "about their own group mean. B sits well above A and C, while the spread inside each group is small, so F = 52/5 = 10.4 is large.")]
# the scatter series with own x needs line/scatter: group-mean segments drawn as a scatter would be dots; keep as dots
# --- s3 skeleton ANOVA table (generic, one-way CRD)
VIS["s3"] = [plotgrid("crd-table", "The one-way ANOVA table, cell by cell",
    "A table with three rows, Treatment, Error and Total, and columns for degrees of freedom, sum of squares, mean square and F. "
    "Treatment has a minus 1 degrees of freedom, error N minus a, total N minus 1. F is the treatment mean square over the error mean square.",
    [["a−1", "ΣTᵢ²/nᵢ−CF", "SS_Tr/(a−1)", "MS_Tr/MS_E"],
     ["N−a", "SS_Tot−SS_Tr", "SS_E/(N−a)", ""],
     ["N−1", "Σy²−CF", "", ""]],
    at=5, rowh=["Treatment", "Error", "Total"], colh=["df", "SS", "MS", "F"],
    caption="Fill the table from the left. The df column adds down: (a − 1) + (N − a) = N − 1. The SS column adds down too, and Error is what is left over.")]

# F(2, 9) density with the observed F = 10.4 from the worked CRD
d1, d2 = a - 1, N - a
assert (d1, d2) == (2, 9)
def pdf(x):
    c = math.exp(math.lgamma((d1 + d2) / 2) - math.lgamma(d1 / 2) - math.lgamma(d2 / 2)) * (d1 / d2) ** (d1 / 2)
    return c * x ** (d1 / 2 - 1) * (1 + d1 * x / d2) ** (-(d1 + d2) / 2)
sf = lambda f: (1 + 2 * f / 9) ** (-4.5)            # exact tail for numerator df 2
crit = 4.5 * (0.05 ** (-1 / 4.5) - 1)
assert abs(sf(crit) - 0.05) < 1e-12 and 4.25 < crit < 4.27
pval = sf(float(Fobs)); assert 0.004 < pval < 0.005
# check the closed-form tail against numerical integration of pdf
xs_ = [i * 0.001 for i in range(1, 60000)]
num = sum(pdf(x) for x in xs_ if x > float(Fobs)) * 0.001
assert abs(num - pval) < 5e-4
fx = [0.2 * i for i in range(0, 61)]
fy = [pdf(max(x, 0.01)) for x in fx]
assert abs(fy[0] - 1) < 0.02 and fy[-1] < 0.003
VIS["s3"].append(chart("f-tail", "line", "The F distribution with (2, 9) df, and where the worked F falls",
    "A curve falling from 1 at zero to nearly zero by F = 12, the F distribution with 2 and 9 degrees of freedom. "
    "The area to the right of 4.26 is shaded, the 5 percent rejection region. A mark at 10.4 shows the worked example's F, far inside that region.",
    fx, [series("F(2, 9) density", fy)], at=8, xlab="F", ylab="density", ymin=0,
    shade={"from": r(crit, 2), "to": 12, "series": 0, "label": "5% rejection region"},
    marks=[{"x": 10.4, "label": "F = 10.4", "style": "alt"}],
    caption="Numerator df a − 1 = 2 and denominator df N − a = 9 come from the worked CRD. The 5% cut-off is about 4.26; "
            "the observed F = 10.4 has a tail area of about 0.0045."))

# --- s7 RBD: a = 4 treatments, b = 3 blocks (the worked RBD's size)
ta, bb = 4, 3
dfT, dfB, dfE, dfTot = ta - 1, bb - 1, (ta - 1) * (bb - 1), ta * bb - 1
assert (dfT, dfB, dfE, dfTot) == (3, 2, 6, 11) and dfT + dfB + dfE == dfTot
perms = [["T2", "T4", "T1", "T3"], ["T3", "T1", "T4", "T2"], ["T1", "T3", "T2", "T4"]]
assert all(sorted(p) == ["T1", "T2", "T3", "T4"] for p in perms)
VIS["s7"] = [plotgrid("rbd-layout", "A complete RBD with 4 treatments in 3 blocks",
    "Three rows, one per block, each holding all four treatments T1 to T4 once, in a different random order in every row.",
    perms, at=0, rowh=["Block 1", "Block 2", "Block 3"], colh=["Plot 1", "Plot 2", "Plot 3", "Plot 4"],
    tones={"T1": "ac", "T2": "ok", "T3": "och", "T4": "dim"},
    caption="Every row holds every treatment once, so treatment totals are balanced across blocks. Order inside a block is random. "
            "This is the size of the worked RBD: a = 4, b = 3, N = 12."),
    plotgrid("rbd-df", "Where the 11 degrees of freedom go in this RBD",
    "A table with four rows. Treatments use 3 degrees of freedom, blocks 2, error 6 and total 11.",
    [[str(dfT), "a−1"], [str(dfB), "b−1"], [str(dfE), "(a−1)(b−1)"], [str(dfTot), "ab−1"]],
    at=2, rowh=["Treatments", "Blocks", "Error", "Total"], colh=["df", "formula"],
    caption="3 + 2 + 6 = 11. The block row takes 2 df out of what a CRD would call error (11 − 3 = 8), leaving 6.")]
assert 11 - 3 == 8

# --- s14 negative estimate of tau^2
rr, MSW = 10, 9
bx = [2 + 0.25 * i for i in range(0, 49)]
by = [(b - MSW) / rr for b in bx]
assert (4 - MSW) / rr == -0.5 and (9 - MSW) / rr == 0
VIS["s14"] = [chart("tau-negative", "line", "The ANOVA estimate of τ² as MS_B moves, with MS_W = 9 and r = 10",
    "A straight line rising from about minus 0.7 at MS_B = 2 to about 0.5 at MS_B = 14, crossing zero at MS_B = 9. "
    "A mark at MS_B = 4 shows the estimate minus 0.5, below zero.",
    bx, [series("τ̂² = (MS_B − 9)/10", by)], at=4, xlab="MS_B", ylab="τ̂²",
    hline=[{"y": 0, "label": "0"}], marks=[{"x": 4, "label": "MS_B = 4 gives −0.5", "style": "alt"}],
    caption="The estimate is a straight line in MS_B. It goes below zero for every MS_B under MS_W = 9. The line has no floor at 0, "
            "which is why the unbiased estimator can be negative while a constrained MLE cannot.")]

write("seed/lesson_design_t1.json", VIS, "4.15",
      "visuals added: CRD scatter, ANOVA skeleton, F(2,9) tail, RBD layout and df table, negative variance component line; "
      "verified SS and F of the worked CRD (F = 52/5), df sums, F tail at 10.4 and the 5 percent cut-off, 4 - 9 over 10 = -0.5.")
