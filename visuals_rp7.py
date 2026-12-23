#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t7 (lists, factors, formatting), seed/lesson_rprog_t7.json. Every R output shown is
produced by running the R code; the script asserts the displayed value equals R's. Method: docs/VISUALS.md."""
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

def class_len(expr, pre):
    return Rv("class(%s)" % expr, pre)[0], Rv("length(%s)" % expr, pre)[0]

# s1 body[0], body[1]: x[1], x[[1]], x$name
pre = "x <- list(score=c(72,81),name='Asha')"
rows = []
for e in ("x[1]", "x[[1]]", "x$name"):
    c_, n_ = class_len(e, pre)
    rows.append((e, c_, n_))
assert rows == [("x[1]", "list", "1"), ("x[[1]]", "numeric", "2"), ("x$name", "character", "1")]
assert Rv("x[[1]]", pre) == ["72", "81"] and Rv("x$name", pre) == ["Asha"]
VIS["s1"] = [plotgrid("bracket-types", "What each extraction hands back",
    "A table for x = list(score = c(72, 81), name = \"Asha\"). x[1] is a list of length 1. x[[1]] is a numeric vector of length 2, the values 72 and 81. "
    "x$name is a character vector of length 1, Asha.",
    [[C(c_, "och" if c_ == "list" else "ok"), C(n_)] for _, c_, n_ in rows], at=1,
    rowh=[e for e, _, _ in rows], colh=["class", "length"],
    key=[("och", "still a list"), ("ok", "the element itself")],
    caption="Single brackets keep the list wrapper: x[1] is a list holding the score vector. Double brackets and $ open it and give the element itself. This is the difference to read first in any output question.")]

# s2 blocks[2]: a chain of extractions
pre = "x <- list(p=list(q=c(10,20,30)), r='z')"
chain = ["x[[\"p\"]]", "x[[\"p\"]][[\"q\"]]", "x[[\"p\"]][[\"q\"]][2]", "x$p$q"]
rr = []
for e in chain:
    e_r = e.replace('"', "'")
    c_, n_ = class_len(e_r, pre)
    val = "a list" if c_ == "list" else " ".join(Rv(e_r, pre))
    rr.append((e, c_, n_, val))
assert [r_[1:] for r_ in rr] == [("list", "1", "a list"), ("numeric", "3", "10 20 30"), ("numeric", "1", "20"), ("numeric", "3", "10 20 30")]
assert Rv("identical(x$p$q, x[['p']][['q']])", pre) == ["TRUE"]
VIS["s2"] = [plotgrid("extraction-chain", "Peeling a nested list one layer at a time",
    "A table for x = list(p = list(q = c(10, 20, 30)), r = \"z\"). x[[\"p\"]] is a list of length 1. x[[\"p\"]][[\"q\"]] is the numeric vector 10, 20, 30. "
    "Adding [2] gives the number 20. x$p$q gives the same vector 10, 20, 30 as the double-bracket chain.",
    [[C(c_, "och" if c_ == "list" else "ok"), C(n_), C(v)] for _, c_, n_, v in rr], at=2,
    rowh=[r_[0] for r_ in rr], colh=["class", "length", "result"],
    key=[("och", "still a list"), ("ok", "a plain vector")],
    caption="Each [[ ]] or $ removes one layer. Only after the list layers are gone can [2] pick a number. x$p$q and x[[\"p\"]][[\"q\"]] are two ways of writing the same walk.")]

# s5 blocks[0], blocks[1]: codes depend on levels
pre = "v <- c('M','S','L','S'); f1 <- factor(v, levels=c('S','M','L')); f2 <- factor(v)"
vals = Rv("as.character(f1)", pre); c1 = Rv("as.integer(f1)", pre); c2 = Rv("as.integer(f2)", pre)
l1 = Rv("levels(f1)", pre); l2 = Rv("levels(f2)", pre)
assert vals == ["M", "S", "L", "S"] and c1 == ["2", "1", "3", "1"] and l1 == ["S", "M", "L"] and c2 == ["2", "3", "1", "3"] and l2 == ["L", "M", "S"]
assert Rv("o <- factor(v, levels=c('S','M','L'), ordered=TRUE); o[1] < o[3]", pre) == ["TRUE"]
VIS["s5"] = [plotgrid("levels-and-codes", "The same four values, two different sets of integer codes",
    "A table for the values M, S, L, S. With levels set to S, M, L the codes are 2, 1, 3, 1. With the default levels, which are alphabetical, L, M, S, the codes are 2, 3, 1, 3.",
    [[C(v) for v in vals], [C(v, "ac") for v in c1], [C(v, "och") for v in c2]], at=1,
    rowh=["value", "code, levels S M L", "code, default levels"], colh=["1", "2", "3", "4"],
    key=[("ac", "codes with levels = c(\"S\",\"M\",\"L\")"), ("och", "codes with default levels L M S")],
    caption="A factor stores the position of each value in its levels. Change the levels and the codes change, even though the labels read the same. With ordered = TRUE and levels S, M, L, M < L is TRUE.")]

# s7 blocks[2]: formatting returns text
pre = "x <- 2.71828"
rd = Rv("round(x,2)", pre)[0]; rdc = Rv("class(round(x,2))", pre)[0]
sp = Rv("sprintf('%.2f', x)", pre)[0]; spc = Rv("class(sprintf('%.2f', x))", pre)[0]
add = Rv("round(x,2)+1", pre)[0]
err = R("x <- 2.71828; r <- tryCatch(sprintf('%.2f', x) + 1, error=function(e) conditionMessage(e)); cat(r)")[0]
assert (rd, rdc, sp, spc, add) == ("2.72", "numeric", "2.72", "character", "3.72") and err == "non-numeric argument to binary operator"
VIS["s7"] = [plotgrid("display-vs-number", "Rounded to look the same, but not the same kind of object",
    "A table for x = 2.71828. round(x, 2) shows 2.72 and is numeric, and adding 1 to it gives 3.72. sprintf(\"%.2f\", x) shows 2.72 and is character, and adding 1 to it is an error: "
    "non-numeric argument to binary operator.",
    [[C(rd), C(rdc, "ok"), C(add)], [C(sp), C(spc, "bad"), C("error", "bad")]], at=2,
    rowh=["round(x, 2)", "sprintf(\"%.2f\", x)"], colh=["shows", "class", "+ 1"],
    key=[("ok", "a number you can compute with"), ("bad", "text only")],
    caption="Both print as 2.72. The difference is the class: a formatted string is text for display, so arithmetic on it fails. The stored x is 2.71828 throughout.")]

write("seed/lesson_rprog_t7.json", VIS, "1.2",
      "added 4 visuals (extraction types, nested extraction chain, levels and codes, display versus number); "
      "every R output shown was run in R and asserted equal to the value displayed.")
