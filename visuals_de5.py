#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t5 (principles of design), seed/lesson_design_t5.json. Method: docs/VISUALS.md."""
import sys, itertools, random
from fractions import Fraction as F
from math import comb
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
rng = random.Random(11)
TONES = {"A": "ac", "B": "ok", "C": "och", "D": "dim"}

# s2: replication versus repeated readings (the lesson's 5 treatments x 4 units)
t, u, readings = 5, 4, 4
assert t * u == 20 and t * u - t == 15
assert t * 1 - t == 0          # one unit per treatment: no unit-level error df however many readings
VIS["s2"] = [compare("replicate-vs-reread", "Four units per treatment is not four readings of one unit",
    "Two columns. Replication: 5 treatments with 4 independent units each gives 20 units and 15 error degrees of freedom. Repeated readings: 5 treatments on one unit each, read 4 times, gives 20 readings but only 5 units and 0 error degrees of freedom.",
    [("Replication", "ok", ["5 treatments × 4 independent units", "20 experimental units", "error df = 20 − 5 = 15", "unit-to-unit variation is measured"]),
     ("Repeated readings", "bad", ["5 treatments × 1 unit × 4 readings", "20 readings, but only 5 units", "error df = 5 − 5 = 0", "readings share one unit's quirks; they measure the instrument, not the unit-to-unit spread"])],
    at=2, caption="Count units, not readings. Error df comes from the units that were separately assigned a treatment.")]

# s4: randomisation unbiased in expectation, but not identical groups. Hypothetical fertility scores 1..8, four units per treatment.
quality = list(range(1, 9))
tot = sum(quality)
counts = {}
allocs = list(itertools.combinations(quality, 4))
assert len(allocs) == comb(8, 4) == 70
for al in allocs:
    d = F(2 * sum(al) - tot, 4)          # mean(A) - mean(B)
    counts[d] = counts.get(d, 0) + 1
ds = sorted(counts)
assert sum(counts.values()) == 70
assert sum(d * c for d, c in counts.items()) == 0           # unbiased in expectation
assert max(ds) == 4 and counts[4] == 1 and counts[-4] == 1 and counts[F(0)] == 8
p_near = sum(counts[d] for d in ds if abs(d) <= 1)
VIS["s4"] = [chart("random-spread", "bar", "All 70 ways to randomise 8 units into two groups of 4",
    "Bar chart of the 70 equally likely allocations by the difference in average fertility between group A and group B, for eight units with fertility scores 1 to 8. "
    "The bars are symmetric about 0, tallest at 0 with 8 allocations, and the two extreme differences, minus 4 and plus 4, each occur once.",
    [r(d, 2) for d in ds], [series("number of allocations", [counts[d] for d in ds])], at=2,
    xlabels=[("%g" % float(d)) for d in ds], xlab="average fertility of group A minus group B", ylab="allocations (of 70)",
    caption="Hypothetical fertility scores 1 to 8. The average difference over all 70 is exactly 0: randomisation does not favour either group. "
            "But a single draw is rarely exactly 0 (8 in 70), and a lopsided draw (a gap of 4) is possible, once in 70 each way. Chosen allocation, by contrast, can always give the best units to one treatment.")]

# s6: three principles compare
VIS["s6"] = [compare("three-principles", "Three principles, three different jobs",
    "Three columns. Replication gives an estimate of error and precision. Randomisation protects against allocation bias. Blocking removes a known nuisance source from the comparisons.",
    [("Replication", "ac", ["asks: how many independent units per treatment?", "gives: an estimate of error, and precision", "does not: stop bias"]),
     ("Randomisation", "ok", ["asks: how are treatments assigned?", "gives: protection against systematic allocation bias", "does not: make groups identical"]),
     ("Blocking", "och", ["asks: which units are alike?", "gives: a nuisance source taken out of error", "does not: replace randomisation inside blocks"])],
    at=0, caption="Each principle answers one question. A good design answers all three.")]

# s8: RBD randomised within blocks, Latin square randomised by permuting, and independent assignment failing
rbd = []
for _ in range(3):
    p = list("ABCD"); rng.shuffle(p); rbd.append(p)
assert all(sorted(p) == list("ABCD") for p in rbd)
std = [[chr(65 + (i + j) % 4) for j in range(4)] for i in range(4)]
rp, cp = [2, 0, 3, 1], [1, 3, 0, 2]
lat = [[std[rp[i]][cp[j]] for j in range(4)] for i in range(4)]
assert all(len(set(r)) == 4 for r in lat) and all(len({lat[i][j] for i in range(4)}) == 4 for j in range(4))
ind = [list("ACBD"), list("DBAB"), list("CADC"), list("BDCA")]
dup = lambda i, j: ind[i].count(ind[i][j]) > 1 or [ind[k][j] for k in range(4)].count(ind[i][j]) > 1
indc = [[{"t": ind[i][j], "tone": "bad"} if dup(i, j) else ind[i][j] for j in range(4)] for i in range(4)]
nbad = sum(isinstance(c, dict) for r in indc for c in r)
assert nbad > 0 and not (all(len(set(r)) == 4 for r in ind) and all(len({ind[i][j] for i in range(4)}) == 4 for j in range(4)))
VIS["s8"] = [
 plotgrid("random-rbd", "RBD randomisation: shuffle within each block",
    "Three rows, one per block, each a different random order of treatments A, B, C and D.", rbd, at=1,
    rowh=["Block 1", "Block 2", "Block 3"], tones=TONES,
    caption="Each row is its own shuffle, so every treatment appears once per block."),
 plotgrid("random-latin", "Latin square randomisation: shuffle whole rows and columns",
    "A four by four table in which every letter appears once per row and once per column. It was made by permuting the rows and columns of a standard cyclic square.", lat, at=2,
    rowh=["Row 1", "Row 2", "Row 3", "Row 4"], colh=["Col 1", "Col 2", "Col 3", "Col 4"], tones=TONES, check="latin",
    caption="Permuting entire rows and entire columns keeps the Latin property, and the layout is still random."),
 plotgrid("independent-latin", "Cell-by-cell random assignment breaks the layout",
    "A four by four table filled cell by cell at random. Cells in red repeat a letter in their row or column, so it is not a Latin square.", indc, at=2,
    rowh=["Row 1", "Row 2", "Row 3", "Row 4"], colh=["Col 1", "Col 2", "Col 3", "Col 4"],
    caption="Red cells repeat a letter in their row or column. Independent assignment loses the one-per-row, one-per-column balance.")]
write("seed/lesson_design_t5.json", VIS, "4.11",
      "visuals added: replication vs repeated readings, randomisation spread over 70 allocations, three-principles comparison, randomised RBD and Latin square layouts, a broken layout; "
      "verified error df 15 vs 0, 70 allocations with mean difference exactly 0, row and column properties of the randomised Latin square.")
