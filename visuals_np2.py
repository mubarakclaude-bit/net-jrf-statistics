#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t2 (sign and signed-rank tests), seed/lesson_nonparam_t2.json. Method: docs/VISUALS.md."""
import sys, itertools
from math import comb
from fractions import Fraction as F
from collections import Counter
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s2: signed ranks of 4, -1, 3, -2, 5, -6
d = [4, -1, 3, -2, 5, -6]
order = sorted(d, key=abs)
assert [abs(v) for v in order] == [1, 2, 3, 4, 5, 6]
ranks = {v: i + 1 for i, v in enumerate(order)}
Wp = sum(ranks[v] for v in d if v > 0); Wm = sum(ranks[v] for v in d if v < 0)
assert (Wp, Wm) == (12, 9) and Wp + Wm == 21 and sum(1 for v in d if v > 0) == 3
tn = lambda v: "ac" if v > 0 else "och"
rows = [[{"t": abs(v), "tone": "dim"} for v in order],
        [{"t": "+" if v > 0 else "−", "tone": tn(v)} for v in order],
        [{"t": ranks[v], "tone": tn(v)} for v in order]]
VIS["s2"] = [plotgrid("signed-ranks", "The six differences ordered by size, with signs restored",
    "A table of the absolute differences 1 to 6 in order. Under each is its sign: minus for 1, 2 and 6, plus for 3, 4 and 5. "
    "The ranks equal the absolute values. Plus signs carry ranks 3, 4 and 5, adding to 12. Minus signs carry ranks 1, 2 and 6, adding to 9.",
    rows, at=1, rowh=["|difference|", "sign", "rank"], colh=["1st", "2nd", "3rd", "4th", "5th", "6th"],
    key=[("ac", "positive: W⁺ = 3 + 4 + 5 = 12"), ("och", "negative: W⁻ = 1 + 2 + 6 = 9")],
    caption="Three plus and three minus: the sign test sees a tie. The ranks do not: the largest change, 6, is a decrease, and the "
            "two small decreases add to it. W⁺ = 12 and W⁻ = 9 add to 21 = 6·7/2.")]

# s3: sign test null, six improve, two worsen (m = 8)
m = 8
pm = [F(comb(m, k), 2 ** m) for k in range(m + 1)]
assert sum(pm) == 1 and m * F(1, 2) == 4 and m * F(1, 4) == 2
tail = sum(pm[:3]); assert tail == F(37, 256)
p2 = 2 * tail; assert p2 == F(37, 128) and r(p2, 4) == 0.2891
VIS["s3"] = [chart("sign-null", "bar", "Sign test null: 8 nonzero pairs, 6 improve",
    "Bar chart of the Binomial(8, 1/2) probabilities for X from 0 to 8, symmetric and tallest at 4 with probability 70/256. "
    "Marks at 2 and 6 show the observed split of 6 plus and 2 minus. The bars for X = 0, 1 and 2 are shaded.",
    list(range(m + 1)), [series("P(X = x)", pm)], at=2, xlab="number of plus signs, X", ylab="probability",
    marks=[{"x": 2, "label": "2", "style": "alt"}, {"x": 6, "label": "6", "style": "alt"}],
    shade={"from": 0, "to": 2, "series": 0, "label": "P(X ≤ 2) = 37/256"}, ymin=0,
    caption="Six plus and two minus is 2 away from the middle either way. The shaded tail is 37/256; doubling it for two sides "
            "gives p = 37/128 ≈ %s. Six against two is not rare enough to reject." % r(p2, 3))]

# s7: exact null of W+ for m = 6
m = 6
cnt = Counter()
for signs in itertools.product((0, 1), repeat=m):
    cnt[sum(i + 1 for i, s in enumerate(signs) if s)] += 1
tot = 2 ** m; assert sum(cnt.values()) == tot == 64
xs = list(range(0, m * (m + 1) // 2 + 1)); ys = [F(cnt[w], tot) for w in xs]
mean = sum(w * p for w, p in zip(xs, ys)); var = sum((w - mean) ** 2 * p for w, p in zip(xs, ys))
assert mean == F(m * (m + 1), 4) == F(21, 2) and var == F(m * (m + 1) * (2 * m + 1), 24) == F(91, 4)
lo = sum(cnt[w] for w in range(0, 10)); assert lo == 27   # P(W+ <= 9)
pw = min(F(1), 2 * F(lo, tot)); assert pw == F(27, 32)
assert cnt[0] == 1 and cnt[21] == 1
VIS["s7"] = [chart("w-null", "bar", "Exact null distribution of W⁺ for 6 pairs",
    "Bar chart of the 64 equally likely sign patterns for 6 pairs. W⁺ runs from 0 to 21, symmetric about 10.5, with the tallest "
    "bars, 5 of 64 each, at 9, 10, 11 and 12. A mark at 10.5 shows the mean. The bars from 0 to 9 are shaded.",
    xs, [series("P(W⁺ = w)", ys)], at=2, xlab="W⁺", ylab="probability", marks=[{"x": 10.5, "label": "mean 10.5", "style": "alt"}],
    shade={"from": 0, "to": 9, "series": 0, "label": "P(W⁺ ≤ 9) = 27/64"}, ymin=0,
    caption="Each of the 64 sign patterns is equally likely when nothing is going on. The mean is 10.5 = 6·7/4 and the variance "
            "is 22.75 = 6·7·13/24, as the formulas say. The worked data have W⁺ = 12 and W⁻ = 9; P(W⁺ ≤ 9) = 27/64, so the "
            "two-sided p-value is 27/32 ≈ %s: no evidence of a shift." % r(pw, 2))]
assert cnt[9] == cnt[10] == cnt[11] == cnt[12] == 5 == max(cnt.values()) and r(pw, 2) == 0.84

# s11: choosing between the two paired tests
VIS["s11"] = [compare("paired-tests", "Sign test or signed-rank test?",
    "Two columns comparing the sign test and the Wilcoxon signed-rank test: what each uses from the differences, what each "
    "assumes, and when to choose it.",
    [("Sign test", "ac", ["Uses: only the sign of each difference", "Null: X ~ Binomial(m, 1/2)",
                           "Assumes: independent pairs, no symmetry needed", "Choose when symmetry is doubtful or only direction is trusted"]),
     ("Signed-rank test", "och", ["Uses: signs and the ranks of |differences|", "Null: W⁺ has mean m(m+1)/4",
                                   "Assumes: independent pairs, differences roughly symmetric", "Choose when symmetry is plausible and size matters"])],
    at=2, caption="The same pairs, two questions. The sign test asks how many went up. The signed-rank test also asks by how much.")]

write("seed/lesson_nonparam_t2.json", VIS, "1.1",
      "visuals added: signed-rank grid, sign-test binomial null, exact W+ null, paired-test compare; "
      "verified W+ 12, W- 9, binomial tail 37/256, W+ null mean 10.5 and variance 22.75 by enumeration of 64 patterns.")
