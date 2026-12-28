#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t4 (BIBD, incidence matrices), seed/lesson_design_t4.json. Method: docs/VISUALS.md."""
import sys, itertools
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

def params(blocks):
    tr = sorted({x for b in blocks for x in b})
    rep = {t: sum(t in b for b in blocks) for t in tr}
    lam = {(a, b): sum(a in B and b in B for B in blocks) for a, b in itertools.combinations(tr, 2)}
    ks = {len(b) for b in blocks}
    assert len(ks) == 1 and len(set(rep.values())) == 1 and len(set(lam.values())) == 1
    return dict(v=len(tr), b=len(blocks), r=rep[tr[0]], k=ks.pop(), lam=lam[(tr[0], tr[1])])

# s1: the Fano plane as a BIBD (7, 7, 3, 3, 1)
fano = [sorted(((i + d) % 7) + 1 for d in (0, 1, 3)) for i in range(7)]
P = params(fano)
assert P == dict(v=7, b=7, r=3, k=3, lam=1)
assert P["b"] * P["k"] == P["v"] * P["r"] and P["lam"] * (P["v"] - 1) == P["r"] * (P["k"] - 1)
VIS["s1"] = [plotgrid("bibd-fano", "A BIBD with v = 7, b = 7, r = 3, k = 3, λ = 1",
    "A table of seven blocks, one per row, each listing three treatments from 1 to 7. Every treatment appears in three blocks and every pair of treatments shares exactly one block.",
    [[str(x) for x in b] for b in fano], at=1, rowh=["Block %d" % (i + 1) for i in range(7)], check="bibd",
    bibd={"v": 7, "b": 7, "r": 3, "k": 3, "lambda": 1},
    caption="All five parameters are counts you can make on this table: 7 treatments, 7 blocks, each treatment 3 times, each block 3 treatments, each pair once.")]

# s4: second identity, for treatment 1 in the Fano design
with1 = [b for b in fano if 1 in b]
partners = [[x for x in b if x != 1] for b in with1]
flat = sorted(x for p in partners for x in p)
assert flat == [2, 3, 4, 5, 6, 7] and len(with1) == P["r"]
assert P["r"] * (P["k"] - 1) == P["lam"] * (P["v"] - 1) == 6
VIS["s4"] = [plotgrid("partners-of-1", "Counting treatment 1's partners two ways",
    "A table of the three blocks that contain treatment 1, with its two partners in each: 3 and 5 in the first... listed per row. Together the six partners are exactly 2, 3, 4, 5, 6 and 7, each once.",
    [[str(x) for x in p] for p in partners], at=1, rowh=["Block %d" % (fano.index(b) + 1) for b in with1], colh=["partner", "partner"],
    caption="Count by blocks: r(k − 1) = 3 × 2 = 6 partner slots. Count by treatments: λ(v − 1) = 1 × 6 = 6, each of the six others once. "
            "The two counts must agree.")]
VIS["s4"][0]["alt"] = ("A table of the three blocks that contain treatment 1, two partner treatments per row. "
    "Read together, the six partners are 2, 3, 4, 5, 6 and 7, each exactly once.")

# s6 / s7: v = 4, blocks of two = all pairs
blocks4 = [[1, 2], [1, 3], [1, 4], [2, 3], [2, 4], [3, 4]]
P4 = params(blocks4)
assert P4 == dict(v=4, b=6, r=3, k=2, lam=1)
inc = [["1" if t in b else "0" for b in blocks4] for t in range(1, 5)]
assert all(row.count("1") == P4["r"] for row in inc)
assert all(sum(inc[t][j] == "1" for t in range(4)) == P4["k"] for j in range(6))
assert sum(row.count("1") for row in inc) == P4["v"] * P4["r"] == P4["b"] * P4["k"] == 12
VIS["s6"] = [plotgrid("incidence-4", "The incidence matrix N for the four-treatment design",
    "A four by six table of ones and zeros. Rows are treatments 1 to 4, columns are the blocks 12, 13, 14, 23, 24, 34. Each row has three ones and each column has two.",
    inc, at=1, rowh=["Treatment %d" % t for t in range(1, 5)], colh=["12", "13", "14", "23", "24", "34"], tones={"1": "ac", "0": "dim"},
    caption="Rows sum to r = 3, columns sum to k = 2, and the whole matrix holds vr = bk = 12 ones.")]
VIS["s7"] = [plotgrid("bibd-4-blocks", "The six blocks, checked as a BIBD",
    "A table of six blocks of two treatments each, the pairs 12, 13, 14, 23, 24 and 34. Every treatment appears three times and every pair once.",
    [[str(x) for x in b] for b in blocks4], rowh=["Block %d" % (i + 1) for i in range(6)], check="bibd",
    bibd={"v": 4, "b": 6, "r": 3, "k": 2, "lambda": 1},
    caption="v = 4, b = 6, r = 3, k = 2, λ = 1. Check: bk = 12 = vr, and λ(v − 1) = 3 = r(k − 1) = 3.")]
assert P4["lam"] * 3 == P4["r"] * 1

# s8: NN' for the Fano design
Nm = [[1 if t in b else 0 for b in fano] for t in range(1, 8)]
NN = [[sum(Nm[i][k] * Nm[j][k] for k in range(7)) for j in range(7)] for i in range(7)]
assert all(NN[i][j] == (P["r"] if i == j else P["lam"]) for i in range(7) for j in range(7))
assert all(NN[i][j] == (P["r"] - P["lam"]) * (i == j) + P["lam"] for i in range(7) for j in range(7))
VIS["s8"] = [plotgrid("nn-transpose", "NN′ for the 7-treatment BIBD: r on the diagonal, λ off it",
    "A seven by seven table. Every diagonal entry is 3 and every other entry is 1.",
    [[{"t": str(NN[i][j]), "tone": "ac" if i == j else "dim"} for j in range(7)] for i in range(7)], at=2,
    rowh=[str(i) for i in range(1, 8)], colh=[str(i) for i in range(1, 8)],
    caption="This is (r − λ)I + λJ with r = 3 and λ = 1: 2I + J. Entry (i, j) counts the blocks that hold both treatments i and j.")]

# s9: parameters pass the two equations; a construction proves existence (affine plane of order 3)
pts = [(x, y) for y in range(3) for x in range(3)]
idx = {p: i + 1 for i, p in enumerate(pts)}
lines = set()
for (x0, y0) in pts:
    for dx, dy in [(1, 0), (0, 1), (1, 1), (1, 2)]:
        lines.add(tuple(sorted(idx[((x0 + t * dx) % 3, (y0 + t * dy) % 3)] for t in range(3))))
lines = sorted(lines)
P9 = params([list(l) for l in lines])
assert P9 == dict(v=9, b=12, r=4, k=3, lam=1)
assert 9 * 4 == 12 * 3 and 1 * 8 == 4 * 2
VIS["s9"] = [plotgrid("bibd-9-12", "A construction for v = 9, k = 3, r = 4: twelve blocks",
    "A table of twelve blocks of three treatments from 1 to 9. Every treatment appears in four blocks and every pair of treatments in exactly one block.",
    [[str(x) for x in l] for l in lines], at=1, rowh=["B%d" % (i + 1) for i in range(12)], check="bibd",
    bibd={"v": 9, "b": 12, "r": 4, "k": 3, "lambda": 1},
    caption="The numbers v = 9, k = 3, r = 4 pass both equations (b = vr/k = 12, λ = r(k − 1)/(v − 1) = 1), and here is an actual design. "
            "These blocks are the lines of a 3 × 3 grid of points.")]
write("seed/lesson_design_t4.json", VIS, "4.10",
      "visuals added: BIBD block lists (7,7,3,3,1), (4,6,3,2,1) and (9,12,4,3,1) with bibd checks, treatment-1 partner count, incidence matrix, NN' table; "
      "verified bk = vr, lambda(v-1) = r(k-1), row and column sums of N, and NN' = (r - lambda)I + lambda J.")
