#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t8 (data frames, input/output, graphics), seed/lesson_rprog_t8.json. Every R output shown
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

DF = "df <- data.frame(id=1:5, group=c('A','B','A','B','A'), score=c(35,58,72,49,66), pass=c(FALSE,TRUE,TRUE,FALSE,TRUE))"
cols = ["id", "group", "score", "pass"]
data = {c_: Rv("df$" + c_, DF) for c_ in cols}
types = Rv("sapply(df, class)", DF)
assert types == ["integer", "character", "numeric", "logical"] and Rv("dim(df)", DF) == ["5", "4"]
assert data["score"] == ["35", "58", "72", "49", "66"] and data["pass"] == ["FALSE", "TRUE", "TRUE", "FALSE", "TRUE"]

# s0 body[0], body[1]: columns with their own types
body = [[C(data[c_][i]) for c_ in cols] for i in range(5)]
VIS["s0"] = [plotgrid("df-columns", "A data frame: equal-length columns, each with its own type",
    "A table with five rows and four columns. The first row gives each column's class: id is integer, group is character, score is numeric, pass is logical. "
    "Below it are the five observations. dim(df) is 5 and 4.",
    [[C(t, "ac") for t in types]] + body, at=1,
    rowh=["class"] + ["row %d" % (i + 1) for i in range(5)], colh=cols,
    caption="Every column has 5 entries, but the types differ from column to column. dim(df) gives 5 4: rows first, then columns.")]

# s1 body[0], body[1]: df[df$score>50,]
keep = Rv("which(df$score>50)", DF)
assert keep == ["2", "3", "5"] and Rv("df[df$score>50,]$id", DF) == ["2", "3", "5"]
assert Rv("df[2,3]", DF) == ["58"] and Rv("nrow(df[df$score>50,])", DF) == ["3"]
sel = [[C(data[c_][i], "ac" if str(i + 1) in keep else None) for c_ in cols] for i in range(5)]
VIS["s1"] = [plotgrid("row-condition", "df[df$score > 50, ] keeps whole rows",
    "The same five-row table of id, group, score and pass. Rows 2, 3 and 5, where score is 58, 72 and 66, are shaded as the rows kept by the condition. Rows 1 and 4, with scores 35 and 49, are dropped.",
    sel, at=1, rowh=["row %d" % (i + 1) for i in range(5)], colh=cols,
    key=[("ac", "kept by score > 50")],
    caption="The condition is TRUE for rows 2, 3 and 5. Placing it before the comma keeps those rows and every column. df$score alone is the whole third column; df[2, 3] is the single cell 58.")]

# s2 blocks[2]: drop = FALSE
exprs = [("df[, 3]", "df[,3]"), ("df[, 3, drop = FALSE]", "df[,3,drop=FALSE]"), ("df[\"score\"]", "df['score']"), ("df$score", "df$score")]
rr = []
for show, e in exprs:
    c_ = Rv("class(%s)" % e, DF)[0]
    shape = "length 5" if c_ == "numeric" else " x ".join(Rv("dim(%s)" % e, DF))
    rr.append((show, c_, shape))
assert [r_[1:] for r_ in rr] == [("numeric", "length 5"), ("data.frame", "5 x 1"), ("data.frame", "5 x 1"), ("numeric", "length 5")]
VIS["s2"] = [plotgrid("drop-false", "Choosing the score column: vector or data frame?",
    "A table of four ways to select the score column of a 5-row data frame. df[, 3] is a numeric vector of length 5. df[, 3, drop = FALSE] is a data frame, 5 x 1. "
    "df[\"score\"] is a data frame, 5 x 1. df$score is a numeric vector of length 5.",
    [[C(c_, "ok" if c_ == "data.frame" else "och"), C(s_)] for _, c_, s_ in rr], at=2,
    rowh=[r_[0] for r_ in rr], colh=["class", "shape"],
    key=[("ok", "stays a data frame"), ("och", "drops to a vector")],
    caption="Selecting one column with a comma silently drops to a vector. drop = FALSE, or single brackets with a name, keep the table shape.")]

# s5 blocks[2]: row.names in write.csv
pre = "d <- data.frame(id=c(1,2), score=c(70,85))"
with_rn = R(pre + "; write.csv(d)"); without = R(pre + "; write.csv(d, row.names=FALSE)")
assert with_rn == ['"","id","score"', '"1",1,70', '"2",2,85'] and without == ['"id","score"', "1,70", "2,85"]
VIS["s5"] = [compare("csv-row-names", "The file write.csv produces, with and without row names",
    "Two columns showing the text written for a two-row data frame. By default the first column holds the row names 1 and 2 under an empty heading. "
    "With row.names = FALSE the file has only the id and score columns.",
    [("write.csv(d, \"out.csv\")", "bad", with_rn), ("write.csv(d, \"out.csv\", row.names = FALSE)", "ok", without)],
    at=2, caption="By default each line starts with the row number and the header begins with an empty name, so reading the file back gives an extra column. row.names = FALSE writes only the data.")]

# s7 blocks[0]: a histogram, binned by R
pre = "x <- c(52,55,58,60,61,62,63,63,65,66,67,68,70,71,72,74,76,79,83,90)"
brk = Rv("hist(x, plot=FALSE)$breaks", pre); cnt = Rv("hist(x, plot=FALSE)$counts", pre)
assert brk == ["50", "55", "60", "65", "70", "75", "80", "85", "90"] and cnt == ["2", "2", "5", "4", "3", "2", "1", "1"]
brk = [int(b) for b in brk]; cnt = [int(c_) for c_ in cnt]
assert sum(cnt) == int(Rv("length(x)", pre)[0]) == 20 and len(cnt) == len(brk) - 1
mids = [(brk[i] + brk[i + 1]) / 2 for i in range(len(cnt))]
assert mids == [float(v) for v in Rv("hist(x, plot=FALSE)$mids", pre)]
labels = ["(%d, %d]" % (brk[i], brk[i + 1]) for i in range(len(cnt))]
tallest = max(range(len(cnt)), key=lambda i: cnt[i])
VIS["s7"] = [chart("hist-bins", "bar", "What hist(x) draws: counts of observations in equal-width bins",
    "A bar chart of 20 values in the bins %s with counts %s. The tallest bar is %s, with %d observations." % (", ".join(labels), ", ".join(map(str, cnt)), labels[tallest], cnt[tallest]),
    mids, [series("observations in bin", cnt)], at=0, xlabels=labels, xlab="bin of x", ylab="frequency", ymin=0,
    caption="The bars add up to the 20 observations. hist() picks the bins; the tallest bar, %s, is where the data are most crowded." % labels[tallest])]
VIS["s7"].append({"id": "which-plot", "kind": "flow", "title": "Which plot for which question",
    "alt": "A decision diagram. Start from how many variables you have and what you want to see. One variable, its distribution: use hist(x) for shape or boxplot(x) for median, quartiles and outliers. "
           "Two paired numeric variables, their relationship: use plot(x, y). One series in order: use plot(x, type = 'l').",
    "at": 2,
    "nodes": [{"id": "a", "r": 0, "c": 1, "label": "What do you want to see?", "kind": "decision"},
              {"id": "b", "r": 1, "c": 0, "label": "The distribution of one variable", "kind": "step"},
              {"id": "c", "r": 1, "c": 1, "label": "How two paired variables relate", "kind": "step"},
              {"id": "d", "r": 1, "c": 2, "label": "How one series changes in order", "kind": "step"},
              {"id": "e", "r": 2, "c": 0, "label": "hist(x) for shape; boxplot(x) for median, quartiles, outliers", "kind": "end"},
              {"id": "f", "r": 2, "c": 1, "label": "plot(x, y)", "kind": "end"},
              {"id": "g", "r": 2, "c": 2, "label": "plot(x, type = 'l')", "kind": "end"}],
    "edges": [{"from": "a", "to": "b"}, {"from": "a", "to": "c"}, {"from": "a", "to": "d"},
              {"from": "b", "to": "e"}, {"from": "c", "to": "f"}, {"from": "d", "to": "g"}],
    "caption": "Start from the question, not the function name. The data you have and the thing you want to see together decide the call."})

write("seed/lesson_rprog_t8.json", VIS, "1.2",
      "added 6 visuals (data frame columns and types, row condition, drop=FALSE table, write.csv comparison, histogram bins, plot-choice flow); "
      "every R output shown was run in R and asserted equal to the value displayed.")
