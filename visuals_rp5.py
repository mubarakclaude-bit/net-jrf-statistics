#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t5 (statement ordering and output tracing), seed/lesson_rprog_t5.json. Every R output
shown is produced by running the R code; the script asserts the displayed value equals R's. Method: docs/VISUALS.md."""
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

def trace(stmts, names):
    """Run each statement at top level in R; for each: the values of `names` afterwards ('-' if not yet created)
    and what a top-level run would print (the visible value), or '-'."""
    vec = "c(" + ",".join("'%s'" % s for s in stmts) + ")"
    nm = "c(" + ",".join("'%s'" % n for n in names) + ")"
    code = ("for (s in %s) { r <- withVisible(eval(parse(text=s), envir=globalenv())); "
            "vals <- sapply(%s, function(n) if (exists(n, envir=globalenv())) format(get(n, envir=globalenv())) else '-'); "
            "cat(paste(c(vals, if (r$visible) paste0('[1] ', format(r$value)) else '-'), collapse=' | ')); cat(intToUtf8(10)) }") % (vec, nm)
    return [l.split(" | ") for l in R(code)]

def trace_cells(tr, nvars):
    prev = ["-"] * nvars
    rows = []
    for t in tr:
        row = []
        for k in range(nvars):
            row.append(C(t[k], "ac" if t[k] != prev[k] and t[k] != "-" else None))
        row.append(C(t[nvars], "ok") if t[nvars] != "-" else C("nothing"))
        prev = t[:nvars]
        rows.append(row)
    return rows

# s1 body[0], body[1]: x <- 2; x <- x+3; x*2
tr = trace(["x <- 2", "x <- x+3", "x*2"], ["x"])
assert tr == [["2", "-"], ["5", "-"], ["5", "[1] 10"]]
VIS["s1"] = [plotgrid("state-trace", "The binding moves; the print happens only on the last line",
    "A trace table for x <- 2; x <- x + 3; x * 2. After line 1 x is 2 and nothing prints. After line 2 x is 5 and nothing prints. "
    "Line 3 leaves x at 5 and prints [1] 10.",
    trace_cells(tr, 1), at=1, rowh=["x <- 2", "x <- x+3", "x*2"], colh=["x afterwards", "R prints"],
    key=[("ac", "x changed on this line"), ("ok", "output shown")],
    caption="Line 3 is computed from the new x, 5, not the old 2, which is why it prints 10 and not 4. The two assignments print nothing.")]

# s2 blocks[2]: a trace table with two variables
tr = trace(["a <- 4", "b <- a*2", "a <- b-1", "a+b"], ["a", "b"])
assert tr == [["4", "-", "-"], ["4", "8", "-"], ["7", "8", "-"], ["7", "8", "[1] 15"]]
VIS["s2"] = [plotgrid("two-variable-trace", "A trace table for two variables",
    "A trace table for a <- 4; b <- a * 2; a <- b - 1; a + b. After line 1: a is 4, b does not exist yet. After line 2: a 4, b 8. After line 3: a is 7, b 8. "
    "Line 4 prints [1] 15.",
    trace_cells(tr, 2), at=2, rowh=["a <- 4", "b <- a*2", "a <- b-1", "a+b"], colh=["a", "b", "R prints"],
    key=[("ac", "value set or changed on this line"), ("ok", "output shown")],
    caption="Fill one row per line and carry unchanged values down. The dash means the name does not exist yet. The last line uses the current a, 7, so a + b is 7 + 8 = 15.")]

# s5 blocks[1]: next in a loop
tr = R("total <- 0; for (i in 1:6) { if (i %% 2 == 0) { cat(i, 'skipped', total, sep='|'); cat(intToUtf8(10)); next }; "
       "total <- total + i; cat(i, 'added', total, sep='|'); cat(intToUtf8(10)) }; cat(total)")
final = tr[-1]; steps_ = [l.split("|") for l in tr[:-1]]
assert final == "9" and [s[1] for s in steps_] == ["added", "skipped", "added", "skipped", "added", "skipped"]
assert [s[2] for s in steps_] == ["1", "1", "4", "4", "9", "9"]
VIS["s5"] = [plotgrid("next-trace", "Which passes run the update when next is used",
    "A table for total <- 0; for (i in 1:6) { if (i %% 2 == 0) next; total <- total + i }. Passes with i = 1, 3 and 5 add i, giving totals 1, 4 and 9. "
    "Passes with i = 2, 4 and 6 are skipped by next and the total stays 1, 4 and 9. The final total is 9.",
    [[C(s[0]), C(s[1], "ok" if s[1] == "added" else "dim"), C(s[2], "ac" if s[1] == "added" else None)] for s in steps_],
    at=1, rowh=["pass 1", "pass 2", "pass 3", "pass 4", "pass 5", "pass 6"], colh=["i", "update line", "total after"],
    key=[("ok", "update ran"), ("dim", "skipped by next"), ("ac", "total changed")],
    caption="next jumps straight to the following i, so the update total <- total + i is missed on every even pass. The total changes only on the odd passes and ends at 9.")]

# s7 blocks[1], blocks[2]: print inside a function versus the returned value
pre = "f <- function(x) { y <- x*2; print(y); y+1 }"
alone = R(pre + "; cat(capture.output(f(3)), sep='|')")[0].split("|")
assigned = R(pre + "; cat(capture.output(v <- f(3)), sep='|'); cat(intToUtf8(10)); cat(v)")
assert alone == ["[1] 6", "[1] 7"] and assigned == ["[1] 6", "7"]
VIS["s7"] = [plotgrid("print-vs-return", "Two ways of calling the same function",
    "A table for f <- function(x) { y <- x * 2; print(y); y + 1 }. Typing f(3) alone prints [1] 6 from the print call, then prints [1] 7, the returned value. "
    "Typing v <- f(3) prints only [1] 6, and v holds 7.",
    [[C(alone[0], "och"), C(alone[1], "ok"), C("none")], [C(assigned[0], "och"), C("nothing"), C(assigned[1], "ok")]],
    at=2, rowh=["f(3)", "v <- f(3)"], colh=["1st line shown", "2nd line shown", "v afterwards"],
    key=[("och", "printed by print()"), ("ok", "the returned value")],
    caption="print(y) always shows 6. The function's returned value, y + 1 = 7, is shown only when the call is typed on its own. Assigning it to v keeps it quiet.")]

write("seed/lesson_rprog_t5.json", VIS, "1.12",
      "added 4 visuals (state trace, two-variable trace, next-loop trace, print versus return); "
      "every R output shown was run in R and asserted equal to the value displayed.")
