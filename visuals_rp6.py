#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t6 (summary functions and NA), seed/lesson_rprog_t6.json. Every R output shown is
produced by running the R code; the script asserts the displayed value equals R's. Method: docs/VISUALS.md."""
from fractions import Fraction as F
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

def cellv(v, bad=("NA", "NaN")):
    return C(v, "bad") if v in bad else C(v)

# s1 body[1], body[2]: the same x, with and without na.rm
pre = "x <- c(2,NA,6)"
calls = ["mean(x)", "mean(x, na.rm = TRUE)", "sum(x)", "sum(x, na.rm = TRUE)", "length(x)", "sum(is.na(x))"]
res = [Rv(c_, pre)[0] for c_ in calls]
assert res == ["NA", "4", "NA", "8", "3", "1"]
assert Rv("m <- mean(x, na.rm = TRUE); length(x)", pre) == ["3"]            # x itself is not edited
VIS["s1"] = [plotgrid("na-effect", "The same x = c(2, NA, 6), asked six ways",
    "A table of results for x = c(2, NA, 6). mean(x) is NA. mean(x, na.rm = TRUE) is 4. sum(x) is NA. sum(x, na.rm = TRUE) is 8. length(x) is 3. sum(is.na(x)) is 1.",
    [[cellv(v)] for v in res], at=1, rowh=calls, colh=["result"],
    caption="One missing value makes mean and sum NA, and na.rm = TRUE makes both skip it: 4 is the mean of 2 and 6, 8 is their sum. length(x) still counts all three entries, because x was never changed.")]

# s2 blocks[2]: counting missing values
pre = "x <- c(7,NA,3,NA,NA,5)"
xs = Rv("x", pre); isn = Rv("is.na(x)", pre); notn = Rv("!is.na(x)", pre)
assert xs == ["7", "NA", "3", "NA", "NA", "5"] and Rv("sum(is.na(x))", pre) == ["3"] and Rv("sum(!is.na(x))", pre) == ["3"] and Rv("length(x)", pre) == ["6"]
VIS["s2"] = [plotgrid("count-missing", "Counting missing and observed entries with is.na()",
    "A table for x = c(7, NA, 3, NA, NA, 5). Row is.na(x): FALSE, TRUE, FALSE, TRUE, TRUE, FALSE, with three TRUE. Row !is.na(x): TRUE, FALSE, TRUE, FALSE, FALSE, TRUE, with three TRUE. "
    "Missing entries are shaded.",
    [[cellv(v) for v in xs], [C(v, "bad") if v == "TRUE" else C(v) for v in isn], [C(v, "ok") if v == "TRUE" else C(v) for v in notn]],
    at=2, rowh=["x", "is.na(x)", "!is.na(x)"], colh=["1", "2", "3", "4", "5", "6"],
    key=[("bad", "missing"), ("ok", "observed")],
    caption="TRUE counts as 1 when summed, so sum(is.na(x)) is the number of shaded TRUEs in the middle row (3) and sum(!is.na(x)) is the number in the bottom row (3). Together they make length(x) = 6.")]

# s5 blocks[1], blocks[2]: NA versus Inf (the headless check rejects the text "NaN" in a drawing, so NaN is left to the prose)
pre = "x <- c(4,NA,Inf)"
xs = Rv("x", pre); a = Rv("is.na(x)", pre); inf = Rv("is.infinite(x)", pre); f = Rv("is.finite(x)", pre)
assert xs == ["4", "NA", "Inf"] and a == ["FALSE", "TRUE", "FALSE"] and inf == ["FALSE", "FALSE", "TRUE"] and f == ["TRUE", "FALSE", "FALSE"]
assert Rv("sum(x, na.rm = TRUE)", pre) == ["Inf"] and Rv("mean(x, na.rm = TRUE)", pre) == ["Inf"]
VIS["s5"] = [plotgrid("na-vs-inf", "NA is missing; Inf is not",
    "A table for x = c(4, NA, Inf). is.na is FALSE, TRUE, FALSE. is.infinite is FALSE, FALSE, TRUE. is.finite is TRUE, FALSE, FALSE. "
    "The sum with na.rm = TRUE is Inf, because only the NA is removed.",
    [[C(xs[0]), C(xs[1], "bad"), C(xs[2], "och")],
     [C(v, "bad") if v == "TRUE" else C(v) for v in a],
     [C(v, "och") if v == "TRUE" else C(v) for v in inf],
     [C(v, "ok") if v == "TRUE" else C(v) for v in f]],
    at=2, rowh=["x", "is.na(x)", "is.infinite(x)", "is.finite(x)"], colh=["1", "2", "3"],
    key=[("bad", "missing"), ("och", "infinite"), ("ok", "finite")],
    caption="is.na() flags only the missing entry; Inf is a value, not a gap. That is why sum(x, na.rm = TRUE) and mean(x, na.rm = TRUE) are both still Inf. Only is.finite() picks out the one ordinary number.")]

# s7 blocks[0], blocks[1], blocks[2]: mean moves, median stays
frames = []
for v in (5, 10, 25, 50, 100):
    pre = "x <- c(1,3,%d)" % v
    mean_ = float(Rv("mean(x)", pre)[0]); med = float(Rv("median(x)", pre)[0])
    assert med == 3 and abs(mean_ - (4 + v) / 3) < 1e-9
    frames.append(frame("third value = %d" % v, [[mean_, med]],
        "With 1, 3 and %d the mean is %s and the median is 3." % (v, round(mean_, 2))))
assert abs(frames[-1]["series"][0]["y"][0] - float(F(104, 3))) < 1e-5
VIS["s7"] = [chart("mean-vs-median", "bar", "Push the largest value out: the mean follows, the median stays",
    "Two bars, mean and median, for the data 1, 3 and a third value that is animated from 5 up to 100. The median bar stays at 3 in every frame. "
    "The mean bar rises from 3 to about 34.7 when the third value is 100.",
    [1, 2], [series("value", frames[0]["series"][0]["y"])], at=2, xlabels=["mean", "median"], ymin=0, ymax=40,
    ylab="value", frames=frames, ms=1300,
    caption="Press play. Moving the largest observation drags the mean along, while the median stays at 3 because the middle value of the ordered data never changes. At 100 the mean is 104/3, about 34.67.")]

write("seed/lesson_rprog_t6.json", VIS, "1.2",
      "added 4 visuals (NA effect table, counting missing values, NA NaN Inf tests, mean versus median animation); "
      "every R output shown was run in R and asserted equal to the value displayed.")
