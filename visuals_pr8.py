#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t8 (independence, inclusion-exclusion), seed/lesson_pr8.json. Method: docs/VISUALS.md."""
import sys, itertools
from math import comb
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1: at least one of n independent events at 0.3, against the sum of the probabilities
p = F(3, 10)
ns = list(range(1, 11))
atl = [1 - (1 - p)**n for n in ns]
assert r(atl[-1], 4) == 0.9718 and r((1 - p)**10, 4) == 0.0282 and p * 10 == 3 and 2**10 - 1 == 1023
VIS["s1"] = [chart("atleast-one", "line", "At least one of n events at 0.3: the sum runs away, the complement does not",
    "Line chart over n from 1 to 10 of two curves. The sum of the probabilities rises in a straight line to 3.0 at n = 10. The true probability of at least one, 1 − 0.7ⁿ, flattens towards 1 and is 0.9718 at n = 10.",
    ns, [series("sum of probabilities, 0.3n", [p * n for n in ns], "alt"), series("P(at least one) = 1 − 0.7ⁿ", atl)],
    at=2, xlab="n, the number of events", ylab="value", ymin=0, ymax=3.2, hline=[{"y": 1, "label": "1"}],
    caption="The dashed sum passes 1 at n = 4, which no probability can do. The solid curve bends over because overlaps are removed. "
            "At n = 10 it is 0.9718.")]

# s2 blocks[0]: independent versus mutually exclusive
VIS["s2"] = [compare("indep-vs-excl", "Independent is not the same as mutually exclusive",
    "Two columns comparing independent events and mutually exclusive events: the defining equation, whether they can occur together, and what one tells you about the other.",
    [("Independent", "ac", ["P(A ∩ B) = P(A)P(B)", "Can happen together, with probability P(A)P(B)", "Learning A happened leaves P(B) unchanged"]),
     ("Mutually exclusive", "och", ["A ∩ B = ∅, so P(A ∩ B) = 0", "Cannot happen together", "Learning A happened sets P(B) to 0: strongly dependent"])],
    at=0, caption="With positive probabilities the two conditions cannot both hold, since P(A)P(B) > 0 while P(A ∩ B) = 0.")]
# s6 blocks[1]: Bernstein's coins as a tree
leaves = {}
for a, b in itertools.product("HT", repeat=2):
    A, B, C = a == "H", b == "H", a == b
    leaves[a + b] = (A, B, C)
inA = [k for k, v in leaves.items() if v[0]]; inB = [k for k, v in leaves.items() if v[1]]; inC = [k for k, v in leaves.items() if v[2]]
q4 = F(1, 4)
assert len(inA) == len(inB) == len(inC) == 2
assert len(set(inA) & set(inB)) * q4 == q4 and len(set(inA) & set(inC)) * q4 == q4 and len(set(inB) & set(inC)) * q4 == q4
assert len(set(inA) & set(inB) & set(inC)) * q4 == q4 and F(1, 2)**3 == F(1, 8) != q4
def lab(k):
    ev = "".join(n for n, f in zip("ABC", leaves[k]) if f)
    return "%s: %s" % (k[1], ev or "none")
VIS["s6"] = [tree("bernstein", "Bernstein's coins: every pair is independent, the triple is not",
    "Probability tree for two fair coins. Each of the four outcomes has probability 1/4. HH lies in all of A, B and C, so the three events together have probability 1/4, not 1/8.",
    [node("first H", F(1, 2), [node(lab("HH"), F(1, 2)), node(lab("HT"), F(1, 2))]),
     node("first T", F(1, 2), [node(lab("TH"), F(1, 2)), node(lab("TT"), F(1, 2))])],
    root="two coins", at=1,
    caption="A is first heads, B is second heads, C is agreement. Each event appears in two leaves, each pair in one, so every pair has probability 1/4. "
            "But all three appear together only in HH, which has probability 1/4 rather than 1/8.")]

# s10 blocks[1]: false positives over m tests
ms = list(range(1, 41))
fp = [1 - F(95, 100)**m for m in ms]
assert r(fp[19], 4) == 0.6415
VIS["s10"] = [chart("false-pos", "line", "Chance of at least one false positive across m tests at 5%",
    "Line chart of 1 − 0.95 to the power m for m from 1 to 40 tests. It is 0.05 at m = 1, reaches 0.6415 at m = 20 and is above 0.87 by m = 40.",
    ms, [series("1 − 0.95ᵐ", fp)], at=1, xlab="m, the number of tests", ylab="probability", ymin=0, ymax=1,
    marks=[{"x": 20, "label": "m = 20: 0.6415"}], hline=[{"y": 0.05, "label": "α = 0.05"}],
    caption="One test carries 5% risk. Twenty carry 64%. That climb is what Bonferroni's α/m is built to stop.")]
assert fp[39] > 0.87

# s13 blocks[1]/[2]: partial sums of inclusion-exclusion, seven components at 0.2
pr = F(1, 5)
S = [comb(7, k) * pr**k for k in range(1, 8)]
part, run = [], F(0)
for k, s in enumerate(S, 1):
    run += s if k % 2 == 1 else -s
    part.append(run)
exact = 1 - (1 - pr)**7
assert part[0] == F(7, 5) and part[1] == F(14, 25) and r(exact, 4) == 0.7903 and part[-1] == exact
assert all((part[i] >= exact) == (i % 2 == 0) for i in range(7))     # odd stops over-estimate, even under-estimate
VIS["s13"] = [chart("bonferroni-partial", "line", "Truncating inclusion–exclusion: the bounds close in from both sides",
    "Line chart of the partial sums of inclusion–exclusion for seven components each failing with probability 0.2, after 1 to 7 terms. The first is 1.4, the second 0.56, and they swing around the exact value 0.7903, with the seventh equal to it.",
    list(range(1, 8)), [series("sum stopped after j terms", part), series("exact 1 − 0.8⁷", [exact] * 7, "alt")],
    at=2, xlab="j, the number of sums kept", ylab="value", ymin=0, ymax=1.5,
    caption="Odd stops sit above the exact value and even stops below, as the text says. The first two bound it as 0.56 ≤ P ≤ 1.4; the fuller sums tighten it, "
            "and all seven give 0.7903 exactly.")]

write("seed/lesson_pr8.json", VIS, "1.11",
      "visuals added (visuals_pr8.py): the sum against the complement for at least one, independent versus exclusive, Bernstein's coins as a tree, false positives across m tests and the inclusion-exclusion partial sums. Asserts 0.9718 and 0.0282, the pairwise 1/4 and triple 1/4 against 1/8, 0.6415 at m = 20, and the partial sums 1.4, 0.56 alternating about 0.7903.")
