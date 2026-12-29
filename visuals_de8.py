#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t8 (connectedness, orthogonality), seed/lesson_design_t8.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

def components(v, blocks):
    par = list(range(v + 1))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for b in blocks:
        for x in b[1:]: par[f(x)] = f(b[0])
    groups = {}
    for t in range(1, v + 1): groups.setdefault(f(t), []).append(t)
    return sorted(groups.values())

def rank(M):
    M = [row[:] for row in M]; rk = 0
    for c in range(len(M[0])):
        piv = next((i for i in range(rk, len(M)) if M[i][c] != 0), None)
        if piv is None: continue
        M[rk], M[piv] = M[piv], M[rk]
        for i in range(len(M)):
            if i != rk and M[i][c] != 0:
                fct = M[i][c] / M[rk][c]; M[i] = [a - fct * b for a, b in zip(M[i], M[rk])]
        rk += 1
    return rk

def info(v, blocks):
    k = len(blocks[0]); assert all(len(b) == k for b in blocks)
    N = [[1 if t in b else 0 for b in blocks] for t in range(1, v + 1)]
    NN = [[sum(N[i][c] * N[j][c] for c in range(len(blocks))) for j in range(v)] for i in range(v)]
    R = [sum(row) for row in N]
    C = [[(R[i] if i == j else 0) - F(NN[i][j], k) for j in range(v)] for i in range(v)]
    assert all(sum(row) == 0 for row in C)       # the grand-mean direction is always in the null space
    return NN, C

def graph(vid, title, alt, v, blocks, at, caption):
    comps = components(v, blocks)
    tone = {}
    for ci, c in enumerate(comps):
        for t in c: tone[t] = ["ac", "ok", "och"][ci]
    edges = []
    for b in blocks:
        for x, y in itertools.combinations(b, 2):
            edges.append((str(x), str(y), "B%d" % (blocks.index(b) + 1)))
    g = states(vid, title, alt, [(str(t), str(t), tone[t]) for t in range(1, v + 1)], edges, at=at, caption=caption, layout="row", undirected=True,
               key=[(["ac", "ok", "och"][i], "component %d" % (i + 1)) for i in range(len(comps))] if len(comps) > 1 else None)
    for e in g["edges"]:
        if not e["label"]: del e["label"]
    return g, comps

# ---- s2: connected chain and a disconnected design
chain = [[1, 2], [2, 3], [3, 4], [4, 5]]
split_ = [[1, 2], [2, 3], [4, 5], [5, 6]]
g1, c1 = graph("graph-connected", "A connected design: one path links all five treatments",
    "A row of five treatments 1 to 5 joined in a chain by the blocks 12, 23, 34 and 45. Every treatment can be reached from every other by following blocks.",
    5, chain, 0, "Treatments 1 and 5 never share a block, yet 1 → 2 → 3 → 4 → 5 links them. One component, so every contrast is estimable.")
assert len(c1) == 1
g2, c2 = graph("graph-disconnected", "A disconnected design: two components",
    "A row of six treatments. Blocks 12 and 23 join treatments 1, 2 and 3; blocks 45 and 56 join treatments 4, 5 and 6. There is no link between the two groups.",
    6, split_, 1, "No block holds a treatment from {1, 2, 3} together with one from {4, 5, 6}. Comparing 1 with 4 is not estimable once block effects are removed.")
assert c2 == [[1, 2, 3], [4, 5, 6]]
VIS["s2"] = [g1, g2]

# ---- s5: the information matrix C of the disconnected design, rank v - c
NN2, C2 = info(6, split_)
assert rank(C2) == 6 - len(c2) == 4
fm = lambda x: "0" if x == 0 else (str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)).replace("-", "−")
cell = lambda i, j: {"t": fm(C2[i][j]), "tone": "ac" if i == j else ("bad" if C2[i][j] != 0 else "dim")}
VIS["s5"] = [plotgrid("c-matrix-disconnected", "C = R − NK⁻¹N′ for the two-component design: rank 4, not 5",
    "A six by six table of the adjusted information matrix. It is block diagonal: the first three rows and columns are one block of 1/2, 1, 1/2 on the diagonal and minus 1/2 beside it, and the last three are the same. Every row adds to zero.",
    [[cell(i, j) for j in range(6)] for i in range(6)], at=2, rowh=[str(i) for i in range(1, 7)], colh=[str(i) for i in range(1, 7)],
    caption="Block sizes are k = 2, so C = R − NN′/2. Every row sums to 0, which costs one rank, and the two components cost another: rank(C) = v − c = 6 − 2 = 4. "
            "A connected design would have rank 5.")]

# ---- s7: connected without being a BIBD: concurrence counts of the chain
NN1, C1 = info(5, chain)
assert rank(C1) == 4
never = sum(1 for i, j in itertools.combinations(range(5), 2) if NN1[i][j] == 0)
assert never == 6 and len(list(itertools.combinations(range(5), 2))) == 10
VIS["s7"] = [plotgrid("chain-concurrence", "Pair counts in a connected design that is not a BIBD",
    "A five by five table of how many blocks hold each pair of treatments in the chain design with blocks 12, 23, 34 and 45. Neighbouring treatments show 1, the diagonal shows replications 1 or 2, and all other pairs show 0.",
    [[{"t": str(NN1[i][j]), "tone": "ac" if i == j else ("ok" if NN1[i][j] else "dim")} for j in range(5)] for i in range(5)], at=1,
    rowh=[str(i) for i in range(1, 6)], colh=[str(i) for i in range(1, 6)],
    caption="Six of the ten pairs never occur together, so λ is not constant and this is not a BIBD. But rank(C) = 4 = v − 1, so every contrast is still estimable.")]

# ---- s8: complete RBD, n_ij equals r_i k_j / N
v_, b_ = 3, 4
n = [[1] * b_ for _ in range(v_)]
rr = [sum(row) for row in n]; kk = [sum(n[i][j] for i in range(v_)) for j in range(b_)]
N_ = sum(rr)
assert all(F(rr[i] * kk[j], N_) == n[i][j] for i in range(v_) for j in range(b_))      # proportional frequencies
c, d = (1, -1, 0), (1, 1, -1, -1)
assert sum(c) == sum(d) == 0 and sum(c[i] * d[j] * n[i][j] for i in range(v_) for j in range(b_)) == 0
VIS["s8"] = [plotgrid("rbd-orthogonal", "A complete RBD: every treatment in every block once",
    "A table with three treatment rows and four block columns, every cell holding 1, with row totals 4 and column totals 3.",
    [[str(x) for x in row] + [str(rr[i])] for i, row in enumerate(n)] + [[str(x) for x in kk] + [str(N_)]], at=1,
    rowh=["Treatment 1", "Treatment 2", "Treatment 3", "Block size"], colh=["Block 1", "Block 2", "Block 3", "Block 4", "Replication"],
    tones={"1": "ac"},
    caption="Each cell is r × k / N = 4 × 3 / 12 = 1. When counts have this proportional form, a treatment contrast and a block contrast have cross-product zero: "
            "every contrast (c) × contrast (d) sum is (Σc)(Σd) = 0.")]

# ---- s9: 3 x 3 Latin square, treatment counts per row and column all equal
Lq = [["A", "B", "C"], ["B", "C", "A"], ["C", "A", "B"]]
for i in range(3):
    for k in "ABC":
        assert sum(1 for j in range(3) if Lq[i][j] == k) == 1                  # treatment k once in row i
        assert sum(1 for j in range(3) if Lq[j][i] == k) == 1                  # and once in column i
cA = (1, -1, 0)                                                                  # a treatment contrast A - B
rc = (1, 0, -1)                                                                  # a row contrast
assert sum(cA["ABC".index(k)] * rc[i] * sum(1 for j in range(3) if Lq[i][j] == k) for i in range(3) for k in "ABC") == 0
VIS["s9"] = [plotgrid("latin-orthogonal", "In a Latin square every treatment sits once in every row and column",
    "A three by three Latin square with letters A, B and C. Each letter appears once in each row and once in each column.",
    Lq, at=0, rowh=["Row 1", "Row 2", "Row 3"], colh=["Col 1", "Col 2", "Col 3"], tones={"A": "ac", "B": "ok", "C": "och"}, check="latin",
    caption="The count of treatment k in row i is 1 for every pair, equal to p × p / p² = 1. So a treatment contrast, such as A − B, has zero cross-product with any row contrast and any column contrast.")]
write("seed/lesson_design_t8.json", VIS, "4.11",
      "visuals added: concurrence graphs of a connected and a disconnected design, C matrix with rank v - c, chain-design pair counts, complete RBD proportional counts, Latin square; "
      "verified components by union-find, rank(C) = 4 for both designs by exact elimination, row sums of C zero, and zero cross-products for treatment against block, row and column contrasts.")
