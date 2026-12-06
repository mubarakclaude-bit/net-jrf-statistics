#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t1 (sort, rank, order, which, range), seed/lesson_rprog_t1.json. Every R output shown
is produced by running the R code; the script asserts the displayed value equals R's. Method: docs/VISUALS.md."""
import sys, subprocess
sys.path.insert(0, "tools")
from visuals_lib import *

RSCRIPT = "C:/Program Files/R/R-4.5.1/bin/Rscript.exe"

def R(code):
    """Run R code; return its printed lines. Every R behaviour shown in a visual comes from here."""
    p = subprocess.run([RSCRIPT, "--vanilla", "-e", code], capture_output=True, text=True, encoding="utf-8")
    assert p.returncode == 0, p.stderr
    return p.stdout.splitlines()

def Rv(expr, pre=""):
    """Evaluate an R expression and return its elements as strings (NA stays 'NA')."""
    if ";" in expr:   # statements before the last one are set-up
        head, expr = expr.rsplit(";", 1)
        pre = (pre + "; " if pre else "") + head
    return R((pre + "; " if pre else "") + "cat(as.character(" + expr + "), sep=intToUtf8(10))")

def C(t, tone=None):
    return {"t": str(t), "tone": tone} if tone else str(t)

VIS = {}

# s1 body[2]: one vector, four answers
x = [3, 1, 2]
pre = "x <- c(3,1,2)"
srt = Rv("sort(x)", pre); odr = Rv("order(x)", pre); rnk = Rv("rank(x)", pre); gt = Rv("x>1", pre)
assert srt == ["1", "2", "3"] and odr == ["2", "3", "1"] and rnk == ["3", "1", "2"] and gt == ["TRUE", "FALSE", "TRUE"]
assert Rv("x[order(x)]", pre) == srt
VIS["s1"] = [plotgrid("four-answers", "One vector, four different answers",
    "A table for x = c(3, 1, 2) with columns for positions 1 to 3. Row x: 3, 1, 2. Row sort(x): 1, 2, 3. Row order(x): 2, 3, 1. "
    "Row rank(x): 3, 1, 2. Row x > 1: TRUE, FALSE, TRUE. Values, positions and ranks are shaded differently.",
    [[C(v, "ac") for v in map(int, x)],
     [C(v, "ac") for v in srt],
     [C(v, "och") for v in odr],
     [C(v, "ok") for v in rnk],
     list(gt)],
    at=2, rowh=["x", "sort(x)", "order(x)", "rank(x)", "x > 1"], colh=["pos 1", "pos 2", "pos 3"],
    key=[("ac", "a data value"), ("och", "a position in x"), ("ok", "a rank")],
    caption="The same three numbers appear in every row, but they mean different things. Read the first cell of order(x): it is 2 "
            "because the smallest value sits at position 2. The first cell of rank(x) is 3 because x[1] is the largest.")]

# s2 blocks[1]: order() is a permutation of positions; x[order(x)] sorts
pre = "x <- c(5,9,2,7)"
o_up = Rv("order(x)", pre); o_dn = Rv("order(x,decreasing=TRUE)", pre)
assert o_up == ["3", "1", "4", "2"] and o_dn == ["2", "4", "1", "3"]
s_up = Rv("x[order(x)]", pre); s_dn = Rv("x[order(x,decreasing=TRUE)]", pre)
assert s_up == ["2", "5", "7", "9"] and s_dn == ["9", "7", "5", "2"]
assert Rv("sort(x)", pre) == s_up and Rv("sort(x,decreasing=TRUE)", pre) == s_dn
VIS["s2"] = [plotgrid("order-permutation", "order() lists positions; indexing with it sorts",
    "A table for x = c(5, 9, 2, 7). Row order(x): 3, 1, 4, 2. Row x[order(x)]: 2, 5, 7, 9. Row order(x, decreasing = TRUE): 2, 4, 1, 3. "
    "Row x[order(x, decreasing = TRUE)]: 9, 7, 5, 2. The positions rows and the values rows are shaded differently.",
    [[C(v, "och") for v in o_up], [C(v, "ac") for v in s_up], [C(v, "och") for v in o_dn], [C(v, "ac") for v in s_dn]],
    at=1, rowh=["order(x)", "x[order(x)]", "order(x, decreasing = TRUE)", "x[order(x, decreasing = TRUE)]"],
    colh=["1st", "2nd", "3rd", "4th"], key=[("och", "positions"), ("ac", "values")],
    caption="For x = c(5, 9, 2, 7), order(x) starts with 3 because x[3] = 2 is the smallest. Feeding the positions back "
            "into x gives the sorted values, the same as sort(x).")]

# s5 blocks[1]: ties
pre = "x <- c(4,4,9)"
avg = Rv("rank(x)", pre); first = Rv("rank(x,ties.method='first')", pre)
mn = Rv("rank(x,ties.method='min')", pre); mx = Rv("rank(x,ties.method='max')", pre)
assert avg == ["1.5", "1.5", "3"] and first == ["1", "2", "3"] and mn == ["1", "1", "3"] and mx == ["2", "2", "3"]
def tied(row):
    return [C(v, "och") if i < 2 else C(v) for i, v in enumerate(row)]
VIS["s5"] = [plotgrid("tie-methods", "How a tie is ranked, method by method",
    "A table for x = c(4, 4, 9). Default average ranks: 1.5, 1.5, 3. Method first: 1, 2, 3. Method min: 1, 1, 3. Method max: 2, 2, 3. "
    "The two tied cells in each row are shaded.",
    [[C(4, "ac"), C(4, "ac"), C(9)], tied(avg), tied(first), tied(mn), tied(mx)],
    at=1, rowh=["x", "rank(x)  (average)", "ties.method = \"first\"", "ties.method = \"min\"", "ties.method = \"max\""],
    colh=["pos 1", "pos 2", "pos 3"],
    caption="The two 4s share ranks 1 and 2. Only the shaded pair changes between methods: 1.5 and 1.5 by default, 1 and 2 with first, "
            "1 and 1 with min, 2 and 2 with max. The 9 is rank 3 every time.")]

# s7 blocks[0]: which() versus logical indexing, and which.max
pre = "x <- c(2,-1,4,-6)"
cond = Rv("x>0", pre); wh = Rv("which(x>0)", pre); sel = Rv("x[x>0]", pre); wm = Rv("which.max(x)", pre); mxv = Rv("max(x)", pre)
assert cond == ["TRUE", "FALSE", "TRUE", "FALSE"] and wh == ["1", "3"] and sel == ["2", "4"] and wm == ["3"] and mxv == ["4"]
pos = [i + 1 for i, c in enumerate(cond) if c == "TRUE"]
assert [str(p) for p in pos] == wh and [str(v) for v in (2, 4)] == sel
VIS["s7"] = [plotgrid("which-vs-values", "One condition, two different answers",
    "A table for x = c(2, -1, 4, -6) over positions 1 to 4. Row x > 0: TRUE, FALSE, TRUE, FALSE. Row which(x > 0) puts the positions 1 and 3 "
    "under the TRUE cells. Row x[x > 0] puts the values 2 and 4 under the same cells. Row which.max(x) puts position 3, where the maximum 4 sits.",
    [[C(v, "ok") if v == "TRUE" else C(v) for v in cond],
     [C(str(i + 1), "och") if c == "TRUE" else "" for i, c in enumerate(cond)],
     [C(x_, "ac") if c == "TRUE" else "" for x_, c in zip([2, -1, 4, -6], cond)],
     ["", "", C(wm[0], "och"), ""]],
    at=1, rowh=["x > 0", "which(x > 0)", "x[x > 0]", "which.max(x)"], colh=["pos 1", "pos 2", "pos 3", "pos 4"],
    key=[("ok", "condition is TRUE"), ("och", "returned: a position"), ("ac", "returned: a value")],
    caption="Both rows come from the same TRUE cells. which() hands back where they are, 1 and 3; the logical index hands back what is "
            "there, 2 and 4. which.max(x) is also a position, 3, not the maximum 4.")]

# s9 blocks[2]: range is two endpoints, not a width
pre = "x <- c(1,6,-14,-154,0)"
rg = Rv("range(x)", pre); df = Rv("diff(range(x))", pre)
assert rg == ["-154", "6"] and df == ["160"]
VIS["s9"] = [chart("range-endpoints", "scatter", "range() gives two endpoints; diff(range()) gives the width",
    "A number line with the five values 1, 6, -14, -154 and 0 plotted as points. A shaded band runs from the lowest value, -154, to the "
    "highest, 6. The two ends are marked as the two numbers range(x) returns, and the band's length is 160.",
    [1, 6, -14, -154, 0], [series("x values", [0, 0, 0, 0, 0])], at=2, xlab="value of x", ylab="", ymin=-1, ymax=1,
    marks=[{"x": -154, "label": "range(x)[1] = -154"}, {"x": 6, "label": "range(x)[2] = 6"}],
    shade={"from": -154, "to": 6, "series": 0, "label": "diff(range(x)) = 160"},
    caption="range(x) is the pair of ends of the band, c(-154, 6). The statistical range is the length of the band, 160.")]

write("seed/lesson_rprog_t1.json", VIS, "1.1",
      "added 5 visuals (four-answers table, order permutation table, tie methods table, which versus values table, range number line); "
      "every R output shown was run in R and asserted equal to the value displayed.")
