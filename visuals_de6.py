#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for design-t6 (confounding, split plots, PBIBD), seed/lesson_design_t6.json. Method: docs/VISUALS.md."""
import sys, itertools, random
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
rng = random.Random(5)

# 2^3 treatment combinations with levels
combos = []
for c_, b_, a_ in itertools.product((0, 1), repeat=3):
    lab = "".join(ch for ch, lv in zip("abc", (a_, b_, c_)) if lv) or "(1)"
    combos.append((lab, {"A": a_, "B": b_, "C": c_}))

def sign(effect, lv):
    """+1 / -1 for a combination's level on an effect (product of the factors' +-1)."""
    s = 1
    for ch in effect: s *= 1 if lv[ch] else -1
    return s

def split(effect):
    plus = [lab for lab, lv in combos if sign(effect, lv) > 0]
    minus = [lab for lab, lv in combos if sign(effect, lv) < 0]
    assert len(plus) == len(minus) == 4
    return plus, minus

# s4: ABC confounded with blocks
p_, m_ = split("ABC")
assert sorted(p_) == ["a", "abc", "b", "c"] and sorted(m_) == ["(1)", "ab", "ac", "bc"]
# every other effect is balanced inside each block (2 plus, 2 minus), so it stays estimable
for eff in ["A", "B", "C", "AB", "AC", "BC"]:
    for blk in (p_, m_):
        lv = dict(combos)
        assert sum(sign(eff, lv[x]) for x in blk) == 0
VIS["s4"] = [plotgrid("abc-blocks", "A 2³ split into two blocks of four by the sign of ABC",
    "A table with two rows, one per block. Block 1 holds a, b, c and abc, the combinations with plus sign on ABC. Block 2 holds (1), ab, ac and bc, those with minus sign.",
    [[{"t": x, "tone": "ac"} for x in sorted(p_, key=len)], [{"t": x, "tone": "ok"} for x in sorted(m_, key=len)]], at=1,
    rowh=["Block 1 (ABC +)", "Block 2 (ABC −)"],
    caption="Block 1 is all the + combinations of ABC and block 2 all the − ones, so ABC and the block difference are the same contrast. "
            "Every other effect has two + and two − inside each block, so it is estimated within blocks.")]

# s2: complete vs partial confounding, 3 replicates
reps = [("ABC", "Rep 1"), ("AB", "Rep 2"), ("AC", "Rep 3")]
rows, rowh = [], []
for eff, rep in reps:
    p, m = split(eff)
    rows.append([{"t": x, "tone": "ac"} for x in sorted(p, key=len)]); rowh.append("%s · %s +" % (rep, eff))
    rows.append([{"t": x, "tone": "ok"} for x in sorted(m, key=len)]); rowh.append("%s · %s −" % (rep, eff))
unconf = {e: sum(1 for eff, _ in reps if eff != e) for e in ["A", "B", "C", "AB", "AC", "BC", "ABC"]}
assert unconf == {"A": 3, "B": 3, "C": 3, "AB": 2, "AC": 2, "BC": 3, "ABC": 2}
VIS["s2"] = [plotgrid("partial-confounding", "Partial confounding: a different effect is given up in each replicate",
    "A table of six rows, two blocks in each of three replicates of a 2³. Replicate 1 splits the blocks by the sign of ABC, replicate 2 by AB and replicate 3 by AC, so each replicate sacrifices a different effect.",
    rows, at=1, rowh=rowh,
    caption="Under complete confounding ABC would be the splitter in all three replicates and would never be estimable. Here ABC, AB and AC are each estimable from 2 of 3 replicates (2/3 of the information); "
            "A, B, C and BC from all 3.")]

# s6: split-plot layout: 3 replicates, A (2 levels) on whole plots, B (3 levels) on subplots
rows, rowh = [], []
for rep in range(1, 4):
    alev = ["a1", "a2"]; rng.shuffle(alev)
    for wp in range(2):
        b = ["b1", "b2", "b3"]; rng.shuffle(b)
        assert sorted(b) == ["b1", "b2", "b3"]
        rows.append(b); rowh.append("Rep %d · %s" % (rep, alev[wp]))
    assert sorted(alev) == ["a1", "a2"]
VIS["s6"] = [plotgrid("split-plot", "A split-plot layout: A on whole plots, B on the subplots inside",
    "A table of six rows, the whole plots, each labelled with its replicate and its level of A. Each row holds the three levels of B in a random order, the subplots.",
    rows, at=1, rowh=rowh, colh=["Subplot 1", "Subplot 2", "Subplot 3"], tones={"b1": "ac", "b2": "ok", "b3": "och"},
    caption="Stage 1: within each replicate, a1 and a2 are randomised over the two whole plots. Stage 2: inside each whole plot, b1, b2 and b3 are randomised again. "
            "Eighteen subplots, but only six whole plots carry A.")]

# s8: degrees of freedom by stratum (r = 3, a = 2, b = 3)
r_, a_, b_ = 3, 2, 3
dfs = [("Replicates", r_ - 1, "whole plot"), ("A", a_ - 1, "whole plot"), ("Error(a)", (r_ - 1) * (a_ - 1), "whole plot"),
       ("B", b_ - 1, "subplot"), ("A × B", (a_ - 1) * (b_ - 1), "subplot"), ("Error(b)", a_ * (b_ - 1) * (r_ - 1), "subplot")]
total = r_ * a_ * b_ - 1
assert sum(d for _, d, _ in dfs) == total == 17
assert sum(d for _, d, s in dfs if s == "whole plot") == r_ * a_ - 1 == 5
assert dfs[2][1] == 2 and dfs[5][1] == 8
VIS["s8"] = [plotgrid("split-plot-df", "Two error terms: whole-plot error has 2 df, subplot error has 8",
    "A table of six sources with their degrees of freedom and stratum. Whole-plot stratum: replicates 2, A 1, Error(a) 2. Subplot stratum: B 2, A by B 2, Error(b) 8. Total 17.",
    [[str(d), s] for _, d, s in dfs], at=0, rowh=[n for n, _, _ in dfs], colh=["df", "stratum"],
    tones={"whole plot": "och", "subplot": "ac"},
    caption="Example: 3 replicates, 2 levels of A, 3 levels of B. Six whole plots give 5 df; 18 subplots give 17 in total. "
            "A is tested against Error(a), with only 2 df; B and A × B are tested against Error(b), with 8.")]

# s9 / s10: a PBIBD with two associate classes and lambda1 = 2, lambda2 = 1
blocks = [[1, 2, 3, 4], [1, 2, 5, 6], [3, 4, 5, 6]]
groups = [{1, 2}, {3, 4}, {5, 6}]
Nm = [[1 if t in b else 0 for b in blocks] for t in range(1, 7)]
NN = [[sum(Nm[i][k] * Nm[j][k] for k in range(3)) for j in range(6)] for i in range(6)]
same = lambda i, j: any((i + 1) in g and (j + 1) in g for g in groups)
assert all(NN[i][j] == 2 for i in range(6) for j in range(6) if i != j and same(i, j))
assert all(NN[i][j] == 1 for i in range(6) for j in range(6) if i != j and not same(i, j))
assert all(NN[i][i] == 2 for i in range(6))
VIS["s9"] = [plotgrid("pbibd-blocks", "A PBIBD with 6 treatments in 3 blocks of 4",
    "A table of three blocks. Block 1 holds 1, 2, 3 and 4; block 2 holds 1, 2, 5 and 6; block 3 holds 3, 4, 5 and 6. The treatment pairs 1 and 2, 3 and 4, 5 and 6 occur together twice; every other pair once.",
    [[str(x) for x in b] for b in blocks], at=1, rowh=["Block 1", "Block 2", "Block 3"],
    caption="Treatments 1 and 2 meet in two blocks, but 1 and 3 meet in only one. Pair counts are not all equal, so this is not a BIBD.")]
VIS["s10"] = [plotgrid("pbibd-concurrence", "Concurrence by associate class",
    "A six by six table of how many blocks hold each pair. The diagonal is 2. Pairs inside the groups 1 and 2, 3 and 4, 5 and 6, the first associates, show 2. All other pairs, the second associates, show 1.",
    [[{"t": str(NN[i][j]), "tone": "dim" if i == j else ("ok" if same(i, j) else "ac")} for j in range(6)] for i in range(6)], at=2,
    rowh=[str(i) for i in range(1, 7)], colh=[str(i) for i in range(1, 7)],
    key=[("dim", "own replication r = 2"), ("ok", "first associates: λ₁ = 2"), ("ac", "second associates: λ₂ = 1")],
    caption="The value in a cell depends only on the pair's associate class: 2 for first associates, 1 for second. "
            "This is the pattern the lesson's last worked problem describes.")]
write("seed/lesson_design_t6.json", VIS, "4.12",
      "visuals added: ABC-confounded blocks, partial confounding over 3 replicates, split-plot layout and df by stratum, a PBIBD with lambda1 = 2 and lambda2 = 1 and its concurrence table; "
      "verified block signs of ABC/AB/AC, balance of all other effects inside blocks, df sum 17, and the PBIBD pair counts.")
