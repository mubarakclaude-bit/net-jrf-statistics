#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t2 (loops, functions, return values), seed/lesson_rprog_t2.json. Every R output shown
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

# s2 blocks[2]: trace of the accumulator, x <- 1; for (i in 1:4) x <- x*i
tr = R("x <- 1; for (i in 1:4) { x <- x*i; cat(i, x, sep=' '); cat(intToUtf8(10)) }")
rows = [l.split() for l in tr]
assert rows == [["1", "1"], ["2", "2"], ["3", "6"], ["4", "24"]]
assert Rv("x", "x <- 1; for (i in 1:4) x <- x*i") == ["24"]
VIS["s2"] = [plotgrid("accumulator-trace", "The accumulator, pass by pass",
    "A table of the loop x <- 1; for (i in 1:4) x <- x * i. Before the loop x is 1. After pass i = 1 x is 1, after i = 2 it is 2, "
    "after i = 3 it is 6, and after i = 4 it is 24, the final value.",
    [[C("-"), C(1, "dim")]] + [[C(i), C(v, "ac" if i != "4" else "ok")] for i, v in rows],
    at=2, rowh=["before loop", "pass 1", "pass 2", "pass 3", "pass 4"], colh=["i", "x afterwards"],
    caption="Each pass multiplies the old x by the current i, so x runs 1, 2, 6, 24. Only the last value, 24, is left when the loop ends.")]

# s5 blocks[0]: while loop trace
tr = R("i <- 1; while (i < 10) { b <- i; i <- i*3; cat(b, b < 10, i, sep=' '); cat(intToUtf8(10)) }; cat(i, i < 10, sep=' ')")
w = [l.split() for l in tr]
assert w == [["1", "TRUE", "3"], ["3", "TRUE", "9"], ["9", "TRUE", "27"], ["27", "FALSE"]]
zero = Rv("n <- 0; i <- 20; while (i < 10) { n <- n + 1; i <- i*3 }; n")
assert zero == ["0"]
VIS["s5"] = [plotgrid("while-trace", "A while loop checks first, then updates",
    "A table tracing i <- 1; while (i < 10) { i <- i * 3 }. Pass 1: i is 1, the test i < 10 is TRUE, i becomes 3. Pass 2: i is 3, TRUE, i becomes 9. "
    "Pass 3: i is 9, TRUE, i becomes 27. Final check: i is 27, the test is FALSE, so the loop stops without running the body.",
    [[C(w[0][0]), C("TRUE", "ok"), C(w[0][2])],
     [C(w[1][0]), C("TRUE", "ok"), C(w[1][2])],
     [C(w[2][0]), C("TRUE", "ok"), C(w[2][2])],
     [C(w[3][0]), C("FALSE", "bad"), C("not run", "dim")]],
    at=0, rowh=["pass 1", "pass 2", "pass 3", "final check"], colh=["i before", "i < 10 ?", "i after body"],
    caption="The test comes before every pass, including the last one. Here it fails when i is 27, so the body runs three times. "
            "Had i started at 20, the test would fail at once and the body would run 0 times.")]

# s7 blocks[2]: return() exits at once
pre = ("reached <- FALSE; g <- function(x) { if (x > 0) return('positive'); reached <<- TRUE; 'not positive' }")
res = {}
for xv in (2, 0, -1):
    out = R(pre + "; v <- g(%d); cat(v, reached, sep='|')" % xv)
    res[xv] = out[0].split("|")
assert res[2] == ["positive", "FALSE"] and res[0] == ["not positive", "TRUE"] and res[-1] == ["not positive", "TRUE"]
VIS["s7"] = [plotgrid("return-exits", "return() ends the call on the spot",
    "A table for g <- function(x) { if (x > 0) return(\"positive\"); \"not positive\" }. For x = 2 the call returns positive and the last line never runs. "
    "For x = 0 and x = -1 the if test fails, the last line runs, and the call returns not positive.",
    [[C(2), C(res[2][0], "ok"), C("no", "bad")], [C(0), C(res[0][0], "ac"), C("yes", "ok")], [C(-1), C(res[-1][0], "ac"), C("yes", "ok")]],
    at=2, colh=["call g(x)", "value returned", "last line runs?"], rowh=["x = 2", "x = 0", "x = -1"],
    caption="When x > 0, return() leaves the function before the final line is reached, so the final line never gets evaluated. "
            "Otherwise the function falls through and returns its last expression.")]

# s9 blocks[0]: 1:n versus seq_len(n)
cols = []
for n in (0, 1, 3):
    a = Rv("1:%d" % n); b = R("print(seq_len(%d))" % n)
    passes_a = Rv("p <- 0; for (i in 1:%d) p <- p + 1; p" % n)[0]
    passes_b = Rv("p <- 0; for (i in seq_len(%d)) p <- p + 1; p" % n)[0]
    cols.append((" ".join(a), "integer(0)" if n == 0 else " ".join(Rv("seq_len(%d)" % n)), passes_a, passes_b, b))
assert cols[0][:4] == ("1 0", "integer(0)", "2", "0") and cols[0][4] == ["integer(0)"]
assert cols[1][:4] == ("1", "1", "1", "1") and cols[2][:4] == ("1 2 3", "1 2 3", "3", "3")
VIS["s9"] = [plotgrid("seq-len-trap", "1:n against seq_len(n) when n is 0, 1 and 3",
    "A table for n = 0, 1 and 3. Row 1:n gives 1 0, then 1, then 1 2 3. Row seq_len(n) gives integer(0), then 1, then 1 2 3. "
    "The for loop over 1:n runs 2 times when n is 0; over seq_len(n) it runs 0 times. For n = 1 and n = 3 both loops run n times.",
    [[C(c[0], "bad" if k == 0 else None) for k, c in enumerate(cols)],
     [C(c[1], "ok") for c in cols],
     [C(c[2], "bad" if k == 0 else None) for k, c in enumerate(cols)],
     [C(c[3], "ok") for c in cols]],
    at=0, rowh=["1:n", "seq_len(n)", "passes of for (i in 1:n)", "passes of for (i in seq_len(n))"], colh=["n = 0", "n = 1", "n = 3"],
    caption="Only n = 0 separates the two. 1:0 counts down to c(1, 0), so the loop body runs twice with i = 1 and then i = 0, while seq_len(0) is empty and the body never runs.")]

# s9 blocks[1]: break versus return
pre = "g1 <- function() { for (i in 1:5) { if (i == 3) break }; i*10 }; g2 <- function() { for (i in 1:5) { if (i == 3) return(i) }; i*10 }"
v1 = Rv("g1()", pre)[0]; v2 = Rv("g2()", pre)[0]
assert (v1, v2) == ("30", "3")
VIS["s9"].append(compare("break-vs-return", "break leaves the loop; return() leaves the function",
    "Two columns. With break at i = 3, the loop stops, the line i * 10 still runs, and the function returns 30. "
    "With return(i) at i = 3, the function stops immediately and returns 3.",
    [("if (i == 3) break", "ac", ["Loop stops with i = 3", "The next line, i * 10, still runs", "The function returns %s" % v1]),
     ("if (i == 3) return(i)", "och", ["Function stops with i = 3", "i * 10 is never evaluated", "The function returns %s" % v2])],
    at=1, caption="Same loop, same i = 3, two different results. break only ends the loop; return() ends the whole call."))

write("seed/lesson_rprog_t2.json", VIS, "1.1",
      "added 5 visuals (accumulator trace, while trace, return exit table, 1:n versus seq_len table, break versus return comparison); "
      "every R output shown was run in R and asserted equal to the value displayed.")
