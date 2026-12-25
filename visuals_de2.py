#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t2 (CRD, RBD, Latin square), seed/lesson_design_t2.json. Method: docs/VISUALS.md."""
import sys, random
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
rng = random.Random(7)
TONES = {"A": "ac", "B": "ok", "C": "och", "D": "dim"}

# s3: CRD, 3 treatments x 4 units = 12 units in a 3 x 4 field
units = list("ABC" * 4); rng.shuffle(units)
crd = [units[i * 4:(i + 1) * 4] for i in range(3)]
assert all(sum(row.count(t) for row in crd) == 4 for t in "ABC")
VIS["s3"] = [plotgrid("crd-field", "A CRD: twelve plots, treatments dropped in at random",
    "A 3 by 4 field of twelve plots. Treatments A, B and C each occupy four plots, scattered with no pattern: rows and columns carry no rule.",
    crd, at=0, rowh=["Strip 1", "Strip 2", "Strip 3"], colh=["Plot 1", "Plot 2", "Plot 3", "Plot 4"], tones={t: TONES[t] for t in "ABC"},
    caption="Each treatment has n = 4 plots, N = an = 12. Nothing stops one treatment landing mostly in one strip. If that strip is poor soil, "
            "the error variance absorbs it.")]

# s4: RBD, 3 treatments in each of 4 blocks (the operators of the worked RBD)
rbd = []
for _ in range(4):
    p = list("ABC"); rng.shuffle(p); rbd.append(p)
assert all(sorted(p) == list("ABC") for p in rbd)
VIS["s4"] = [plotgrid("rbd-field", "An RBD: four blocks, each holding all three treatments",
    "Four rows, one per block, each containing A, B and C once in its own random order.",
    rbd, at=0, rowh=["Block 1", "Block 2", "Block 3", "Block 4"], colh=["Position 1", "Position 2", "Position 3"], tones={t: TONES[t] for t in "ABC"},
    caption="Randomise inside each row, never across rows. Every row is a complete comparison of A, B and C under similar conditions, "
            "so block-to-block differences cancel out of the treatment comparisons.")]

# s6: 4 x 4 Latin square; and a square that fails
p = 4
ls = [[chr(65 + (i + j) % p) for j in range(p)] for i in range(p)]
assert all(len(set(r)) == p for r in ls) and all(len({ls[i][j] for i in range(p)}) == p for j in range(p))
bad = [["A", "B", "C"], ["B", "A", "C"], ["C", "C", "A"]]   # A repeats? check below
rows_ok = all(len(set(r)) == 3 for r in bad)
cols_ok = all(len({bad[i][j] for i in range(3)}) == 3 for j in range(3))
assert not (rows_ok and cols_ok)
badc = []
for i in range(3):
    row = []
    for j in range(3):
        dup = bad[i].count(bad[i][j]) > 1 or [bad[k][j] for k in range(3)].count(bad[i][j]) > 1
        row.append({"t": bad[i][j], "tone": "bad"} if dup else bad[i][j])
    badc.append(row)
n_bad = sum(1 for r in badc for c in r if isinstance(c, dict))
assert n_bad == 4, n_bad
df = {"CRD": (3, None, None, None, 12, 15), "RBD": (3, None, None, 3, 9, 15), "LSD": (3, 3, 3, None, 6, 15)}
for k, (t, ro, co, bl, e, tot) in df.items():
    assert t + (ro or 0) + (co or 0) + (bl or 0) + e == tot
assert (4 - 1) * (4 - 2) == 6 and 16 - 1 == 15 and 4 * 3 == 12 and 3 * 3 == 9
d = lambda x: "–" if x is None else str(x)
VIS["s6"] = [
 plotgrid("latin-4", "A 4 × 4 Latin square",
    "A four by four table filled with the letters A to D so that each letter appears exactly once in every row and every column; each row is the previous row shifted one place left.",
    ls, at=0, rowh=["Row 1", "Row 2", "Row 3", "Row 4"], colh=["Col 1", "Col 2", "Col 3", "Col 4"], tones=TONES, check="latin",
    caption="The coloured diagonals show the rule: every letter once per row and once per column. This one is cyclic; any row and column order may be shuffled before use."),
 plotgrid("latin-fail", "Not a Latin square: letters repeat",
    "x",
    badc, at=4, rowh=["Row 1", "Row 2", "Row 3"], colh=["Col 1", "Col 2", "Col 3"],
    caption="Cells in red repeat a letter within their row or column. Without the one-per-row, one-per-column rule, row and column effects get mixed into treatment effects."),
 plotgrid("df-compare", "Degrees of freedom for four treatments under each design",
    "A table with rows CRD, RBD and Latin square for four treatments. Treatments always use 3. CRD error has 12, RBD error 9 after 3 for blocks, Latin square error 6 after 3 for rows and 3 for columns. Total is 15 in all.",
    [[d(df[k][0]), d(df[k][1]), d(df[k][2]), d(df[k][3]), d(df[k][4]), d(df[k][5])] for k in ("CRD", "RBD", "LSD")],
    at=3, rowh=["CRD (N = 16)", "RBD (4 blocks)", "Latin square 4×4"], colh=["Treat.", "Rows", "Columns", "Blocks", "Error", "Total"],
    caption="Total df is 15 every time. Each blocking factor moves df out of error, in return for removing its variation from the error sum of squares. "
            "The error df is (p − 1)(p − 2) = 6 for the Latin square.")]
VIS["s6"][1]["alt"] = ("A three by three table of letters A, B and C. Row 3 has C twice and column 3 has C twice, so four cells are flagged red: "
                       "the table is not a Latin square.")
write("seed/lesson_design_t2.json", VIS, "4.11",
      "visuals added: CRD, RBD and Latin-square field layouts, a failing Latin square, df comparison table; "
      "verified every row and column of the 4x4 square, treatment counts, the failing square, and df sums to 15 for each design.")
