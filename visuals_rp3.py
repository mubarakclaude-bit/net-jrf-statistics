#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for rprog-t3 (scoping rules), seed/lesson_rprog_t3.json. Every R output shown is produced by
running the R code; the script asserts the displayed value equals R's. Method: docs/VISUALS.md."""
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

# s1 body[0]: enclosing versus calling environment
pre = "rate <- 0.1; price <- function() 100*rate; calc <- function() { rate <- 0.5; price() }"
assert Rv("calc()", pre) == ["10"] and Rv("price()", pre) == ["10"]       # calc's rate is never used
assert Rv("100*0.5", pre) == ["50"]
VIS["s1"] = [{"id": "enclosing-vs-calling", "kind": "flow", "title": "Who is searched: the enclosing chain, not the caller",
    "alt": "A diagram. The global environment holds rate = 0.1 and is the parent of both calc and price. calc sets its own rate to 0.5 and calls price. "
           "price has no rate of its own, so it looks in global and finds 0.1, giving 10. calc's rate of 0.5 is never searched.",
    "at": 0,
    "nodes": [{"id": "g", "r": 0, "c": 1, "label": "Global: rate = 0.1, price, calc", "kind": "start"},
              {"id": "c", "r": 1, "c": 0, "label": "calc() runs: its own rate = 0.5, then it calls price()", "kind": "step"},
              {"id": "p", "r": 1, "c": 2, "label": "price() runs: no rate of its own", "kind": "step"},
              {"id": "d", "r": 2, "c": 2, "label": "rate found in Global: 100 * 0.1 = 10", "kind": "end"},
              {"id": "n", "r": 2, "c": 0, "label": "calc's rate = 0.5 is not on price's chain", "kind": "note"}],
    "edges": [{"from": "g", "to": "c", "label": "encloses"}, {"from": "g", "to": "p", "label": "encloses"},
              {"from": "p", "to": "d", "label": "look up rate"}, {"from": "c", "to": "n"}],
    "caption": "price was created at the top level, so its parent is Global. That calc happens to call it changes nothing about where price looks: both routes end at 10, never 50."}]

# s2 blocks[0]: where each name is found
pre = "y <- 100; f <- function(a) { b <- 2; e <- environment(); loc <- sapply(c('a','b','y'), function(nm) exists(nm, envir=e, inherits=FALSE)); cat(loc, sep=' '); cat(intToUtf8(10)); a + b + y }"
out = R(pre + "; v <- f(1); cat(v)")
assert out == ["TRUE TRUE FALSE", "103"]
assert Rv("exists('y', envir=globalenv(), inherits=FALSE)", pre) == ["TRUE"]
VIS["s2"] = [plotgrid("lookup-table", "Where each name is found when f(1) runs",
    "A table for f <- function(a) { b <- 2; a + b + y } called as f(1) with y <- 100 at the top level. The name a is found in the function's own "
    "environment as an argument with value 1. The name b is found in the function's own environment with value 2. The name y is not local, so lookup moves to Global and finds 100. The result is 103.",
    [[C("a"), C("its argument", "ok"), C(1)], [C("b"), C("its locals", "ok"), C(2)], [C("y"), C("Global", "och"), C(100)]],
    at=0, colh=["name", "found in", "value"],
    key=[("ok", "found inside the function itself"), ("och", "found by following the parent link")],
    caption="Only y needs the parent chain. The function's own frame answers for a and b, and f(1) = 1 + 2 + 100 = 103.")]

# s7 blocks[0]: <- versus <<-
r1 = R("a <- 5; f <- function() { a <- 99; a }; inside <- f(); cat(5, inside, a)")[0].split()
r2 = R("a <- 5; f <- function() { a <<- 99; a }; inside <- f(); cat(5, inside, a)")[0].split()
r3 = R("f <- function() { total <<- 7; total }; had <- exists('total'); inside <- f(); cat(had, inside, total, exists('total'))")[0].split()
assert r1 == ["5", "99", "5"] and r2 == ["5", "99", "99"] and r3 == ["FALSE", "7", "7", "TRUE"]
VIS["s7"] = [plotgrid("assign-vs-superassign", "What each assignment does to the global value",
    "A table of three function bodies run once. With a <- 99 inside the function, the global a stays 5. With a <<- 99, the global a changes from 5 to 99. "
    "With total <<- 7 when no total exists anywhere, R creates total in Global and it becomes 7.",
    [[C("5"), C(r1[1]), C(r1[2], "ok")], [C("5"), C(r2[1]), C(r2[2], "bad")], [C("none"), C(r3[1]), C(r3[2], "bad")]],
    at=0, rowh=["a <- 99", "a <<- 99", "total <<- 7  (no total yet)"], colh=["Global before", "value inside", "Global after"],
    key=[("ok", "Global unchanged"), ("bad", "Global changed as a side effect")],
    caption="The single arrow stays inside the call. The double arrow reaches out: it overwrites the first match up the chain, and with no match it creates a new global.")]

# s9 blocks[0]: two counters, two separate environments
pre = "make_counter <- function() { n <- 0; function() { n <<- n + 1; n } }; c1 <- make_counter(); c2 <- make_counter()"
vals = R(pre + "; v <- c(c1(), c1(), c1(), c2(), c1()); cat(v)")[0].split()
assert vals == ["1", "2", "3", "1", "4"]
VIS["s9"] = [plotgrid("two-counters", "Each counter keeps its own n",
    "A table of five calls to two counters made by make_counter. Calling c1 three times returns 1, 2 and 3. The first call to c2 returns 1, because c2 has its own n. "
    "Calling c1 again returns 4.",
    [[C(c), C(v, "ac" if c.startswith("c1") else "och")] for c, v in zip(["c1()", "c1()", "c1()", "c2()", "c1()"], vals)],
    at=0, rowh=["call 1", "call 2", "call 3", "call 4", "call 5"], colh=["call", "returns"],
    key=[("ac", "counter c1"), ("och", "counter c2")],
    caption="Both counters came from the same code, but each call to make_counter built a fresh n. c2 starting again at 1 and c1 carrying on to 4 shows the two environments are separate.")]

write("seed/lesson_rprog_t3.json", VIS, "1.1",
      "added 4 visuals (enclosing versus calling flow, lookup table, assignment versus superassignment table, two-counter table); "
      "every R output shown was run in R and asserted equal to the value displayed.")
