#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t7 (missing plot technique), seed/lesson_design_t7.json. Method: docs/VISUALS.md."""
import sys, random
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
rng = random.Random(3)

# ---- verify the estimators by minimising the residual SS directly (exact arithmetic)
def sse_rbd(M):                    # M: r blocks (rows) x t treatments (columns), no gaps
    r, t = len(M), len(M[0]); G = sum(map(sum, M)); CF = F(G * G, r * t)
    tot = sum(v * v for row in M for v in row) - CF
    st = sum(F(sum(M[i][j] for i in range(r)) ** 2, r) for j in range(t)) - CF
    sb = sum(F(sum(row) ** 2, t) for row in M) - CF
    return tot - st - sb

def vertex(f):                     # f quadratic in x: vertex from three exact evaluations
    f0, f1, f2 = f(0), f(1), f(2)
    a = (f2 - 2 * f1 + f0) / 2; b = f1 - f0 - a
    return -b / (2 * a), a, f(0) - (b * b) / (4 * a) * 0 - 0

def rbd_estimate(M, i, j):
    r, t = len(M), len(M[0])
    B = sum(M[i][k] for k in range(t) if k != j); T = sum(M[k][j] for k in range(r) if k != i)
    G = sum(M[k][l] for k in range(r) for l in range(t) if (k, l) != (i, j))
    return B, T, G, r, t

for (r, t) in [(3, 3), (3, 4), (5, 3)]:
    M = [[rng.randint(5, 20) for _ in range(t)] for _ in range(r)]
    def f(x, M=M):
        N = [row[:] for row in M]; N[1][1] = x; return sse_rbd(N)
    xv, a, _ = vertex(f)
    B, T, G, r_, t_ = rbd_estimate(M, 1, 1)
    right = F(r_ * B + t_ * T - G, (t_ - 1) * (r_ - 1))      # blocks r, treatments t: r*B + t*T - G
    swapped = F(t_ * B + r_ * T - G, (t_ - 1) * (r_ - 1))    # the form v4.2 printed (wrong unless t = r): tB + rT - G
    assert xv == right, (r, t)
    assert a == F((t - 1) * (r - 1), t * r)                  # curvature of SS_E in x
    if r != t: assert xv != swapped                           # differs from the lesson's printed form when t != r

# Latin square estimator, p = 4 and 3
def latin(p):
    L = [[(i + j) % p for j in range(p)] for i in range(p)]; return L
def sse_ls(M, L):
    p = len(M); G = sum(map(sum, M)); CF = F(G * G, p * p)
    tot = sum(v * v for row in M for v in row) - CF
    sr = sum(F(sum(row) ** 2, p) for row in M) - CF
    sc = sum(F(sum(M[i][j] for i in range(p)) ** 2, p) for j in range(p)) - CF
    st = sum(F(sum(M[i][j] for i in range(p) for j in range(p) if L[i][j] == k) ** 2, p) for k in range(p)) - CF
    return tot - sr - sc - st
for p in (3, 4, 5):
    L = latin(p); M = [[rng.randint(5, 20) for _ in range(p)] for _ in range(p)]
    def f(x, M=M, L=L):
        N = [row[:] for row in M]; N[0][0] = x; return sse_ls(N, L)
    xv, a, _ = vertex(f)
    R = sum(M[0][j] for j in range(1, p)); C = sum(M[i][0] for i in range(1, p))
    T = sum(M[i][j] for i in range(p) for j in range(p) if L[i][j] == L[0][0] and (i, j) != (0, 0))
    G = sum(M[i][j] for i in range(p) for j in range(p) if (i, j) != (0, 0))
    assert xv == F(p * (R + C + T) - 2 * G, (p - 1) * (p - 2))
    assert a == F((p - 1) * (p - 2), p * p)

# the lesson's worked values
assert F(3 * 20 + 3 * 18 - 48, 4) == F(33, 2)                 # s3: 16.5 (t = r = 3, so the printed form agrees)
assert F(3 * (14 + 12 + 13) - 2 * 30, 2 * 1) == F(57, 2)      # s5: 28.5

# ---- s2: where B, T and G sit around the missing cell (3 x 3 RBD)
cells = []
for i in range(3):
    row = []
    for j in range(3):
        if (i, j) == (1, 1): row.append({"t": "?", "tone": "bad"})
        elif i == 1: row.append({"t": "in B", "tone": "ac"})
        elif j == 1: row.append({"t": "in T", "tone": "ok"})
        else: row.append({"t": "G only", "tone": "dim"})
    cells.append(row)
VIS["s2"] = [plotgrid("rbd-missing-totals", "Which observed values go into B, T and G",
    "A three by three field with blocks as rows and treatments as columns. The centre cell is missing, shown as a question mark. The other two cells in its row are marked B, the other two in its column are marked T, and the four corner cells count only in G.",
    cells, at=1, rowh=["Block 1", "Block 2", "Block 3"], colh=["Treat. 1", "Treat. 2", "Treat. 3"],
    key=[("bad", "missing"), ("ac", "adds to B"), ("ok", "adds to T"), ("dim", "adds to G only")],
    caption="B is the block total of the observed cells in the missing cell's row. T is the treatment total of the observed cells in its column. "
            "G is every observed cell. The missing cell is in none of them.")]

# ---- s2: the estimate is the value that minimises the error SS (lesson totals B = 20, T = 18, G = 48; t = r = 3)
# Any 3 x 3 table with those totals gives the same shape: fill the rest with two different sets and compare.
def table(fill):
    M = [[None] * 3 for _ in range(3)]
    M[1][0], M[1][2] = 9, 11            # block total B = 20
    M[0][1], M[2][1] = 8, 10            # treatment total T = 18
    M[0][0], M[0][2], M[2][0], M[2][2] = fill   # remaining four sum to G - B - T = 10
    return M
xs = [8 + 0.5 * i for i in range(0, 37)]
for fill in ([2, 3, 2, 3], [1, 1, 4, 4]):
    M = table(fill)
    assert sum(fill) == 48 - 20 - 18
    def f(x, M=M):
        N = [row[:] for row in M]; N[1][1] = F(x).limit_denominator(100); return sse_rbd(N)
    xv, a, _ = vertex(f)
    assert xv == F(33, 2) and a == F(4, 9)
    base = f(F(33, 2))
    for x in xs: assert f(F(x).limit_denominator(100)) - base == F(4, 9) * (F(x).limit_denominator(100) - F(33, 2)) ** 2
extra = [F(4, 9) * (F(x).limit_denominator(100) - F(33, 2)) ** 2 for x in xs]
VIS["s2"].append(chart("sse-parabola", "line", "The estimate is the value that makes the error SS smallest",
    "A U-shaped curve of extra error sum of squares against the guess x for the missing value, with its lowest point, zero, at x = 16.5. A mark labels that minimum. The curve is 4/9 times the squared distance from 16.5.",
    xs, [series("extra error SS = (4/9)(x − 16.5)²", extra)], at=2, xlab="trial value x for the missing cell", ylab="extra SS_E",
    marks=[{"x": 16.5, "label": "x̂ = 16.5", "style": "alt"}], ymin=0,
    caption="Using B = 20, T = 18, G = 48 with t = r = 3, the formula gives x̂ = (3·20 + 3·18 − 48)/4 = 16.5. "
            "For any table with those totals, trying other values of x only adds error SS. The estimator is the least-squares fit, not a guess."))

# ---- s4: the Latin square layout of the worked problem (p = 3)
p = 3
L = [["A", "B", "C"], ["B", "C", "A"], ["C", "A", "B"]]
miss = (0, 0)
cl = []
for i in range(3):
    row = []
    for j in range(3):
        if (i, j) == miss: row.append({"t": "?", "tone": "bad"})
        elif i == 0: row.append({"t": "%s · R" % L[i][j], "tone": "ac"})
        elif j == 0: row.append({"t": "%s · C" % L[i][j], "tone": "ok"})
        elif L[i][j] == L[0][0]: row.append({"t": "%s · T" % L[i][j], "tone": "och"})
        else: row.append({"t": L[i][j], "tone": "dim"})
    cl.append(row)
assert sum(1 for r_ in cl for c in r_ if c["tone"] if isinstance(c, dict) and c["tone"] == "och") == 2
VIS["s4"] = [plotgrid("latin-missing", "A 3 × 3 Latin square with its top-left plot missing",
    "A three by three Latin square whose top-left cell, treatment A, is missing and shown as a question mark. The two cells to its right are marked as in its row, the two below as in its column, and the two other cells with treatment A are marked as in its treatment.",
    cl, at=0, rowh=["Row 1", "Row 2", "Row 3"], colh=["Col 1", "Col 2", "Col 3"],
    key=[("bad", "missing"), ("ac", "row total R"), ("ok", "column total C"), ("och", "treatment total T"), ("dim", "G only")],
    caption="Three classifications meet at the missing plot: its row (R), its column (C) and its treatment (T). That is why the formula has R + C + T and a correction of 2G.")]

# ---- s7: df before and after one estimate (3 x 3 RBD)
a_, b_ = 3, 3
full = {"Treatments": a_ - 1, "Blocks": b_ - 1, "Error": (a_ - 1) * (b_ - 1), "Total": a_ * b_ - 1}
adj = dict(full); adj["Error"] -= 1; adj["Total"] -= 1
assert full["Treatments"] + full["Blocks"] + full["Error"] == full["Total"] == 8
assert adj["Treatments"] + adj["Blocks"] + adj["Error"] == adj["Total"] == 7 and adj["Error"] == 3
VIS["s7"] = [plotgrid("df-after-missing", "Degrees of freedom of a 3 × 3 RBD before and after one estimated plot",
    "A table with four rows. Treatments 2 and 2, blocks 2 and 2, error 4 and 3, total 8 and 7, for the complete layout and the layout with one estimated value.",
    [[str(full[k]), str(adj[k])] for k in full], at=1, rowh=list(full), colh=["complete", "one estimated"],
    tones={"4": "dim", "3": "bad", "8": "dim", "7": "bad"},
    caption="Error df drops from 4 to 3 because one fitted value is not an extra observation. Total df drops from 8 to 7 with it. Treatment and block df stay the same.")]
write("seed/lesson_design_t7.json", VIS, "4.13",
      "visuals added: layout of B, T and G around a missing RBD cell, error SS parabola minimised at 16.5, Latin-square missing cell with R, C, T, df table after one estimate; "
      "verified by exact least-squares minimisation that the RBD (rB + tT - G)/((t-1)(r-1)) and Latin-square estimators minimise SS_E, worked values 16.5 and 28.5, df counts.")
