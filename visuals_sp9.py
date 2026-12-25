#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t9 (nonnegative variance estimation, Des Raj), seed/lesson_sampling_t9.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# s2 body[0..2]: SYG coefficient (pi_i pi_j - pi_ij)/pi_ij as pi_ij varies, pi_i = 0.4, pi_j = 0.5
pi_, pj = F(2, 5), F(1, 2)
coef = lambda q: (pi_ * pj - q) / q
assert coef(F(3, 20)) == F(1, 3) and coef(F(1, 4)) == F(-1, 5) and coef(pi_ * pj) == 0
qs = [0.02 + 0.01 * k for k in range(0, 39)]            # 0.02 .. 0.40 = min(pi_i, pi_j)
VIS["s2"] = [chart("syg-coef", "line", "The SYG coefficient changes sign at π_ij = π_iπ_j",
    "Line chart of the coefficient (0.20 − π_ij)/π_ij against π_ij from 0.02 to 0.40, for π_i = 0.4 and π_j = 0.5. It falls from large positive values, crosses zero at π_ij = 0.20, and is negative beyond. Marks at π_ij = 0.15 (coefficient 1/3) and at π_ij = 0.25 (coefficient −0.2).",
    qs, [series("(π_iπ_j − π_ij)/π_ij", [(0.2 - q) / q for q in qs])], at=2, xlab="joint inclusion probability π_ij", ylab="SYG coefficient", ymin=-1.5, ymax=10,
    hline=[{"y": 0, "label": "0"}], marks=[{"x": 0.15, "label": "0.15: 1/3"}, {"x": 0.25, "label": "0.25: −0.20", "style": "alt"}, {"x": 0.2, "label": "π_iπ_j = 0.20", "style": "aux"}],
    caption="Pairs that are selected together less often than independence would give (π_ij below 0.20) get a positive coefficient. Pairs selected together more often get a negative one, and then the pair's contribution can be negative.")]

# s3 blocks[3]: exact design, N = 4, n = 2, where the first and second pair are favoured together
P = {(1, 2): F(3, 10), (3, 4): F(3, 10), (1, 3): F(1, 10), (1, 4): F(1, 10), (2, 3): F(1, 10), (2, 4): F(1, 10)}
assert sum(P.values()) == 1
pi = {i: sum(q for s, q in P.items() if i in s) for i in range(1, 5)}
assert all(v == F(1, 2) for v in pi.values())
yv = {1: 10, 2: 12, 3: 20, 4: 30}
dlt = {s: pi[s[0]] * pi[s[1]] - P[s] for s in P}
assert dlt[(1, 2)] < 0 and dlt[(1, 3)] > 0
ht = lambda s: sum(F(yv[i]) / pi[i] for i in s)
Y = sum(yv.values()); EH = sum(q * ht(s) for s, q in P.items()); assert EH == Y
Vtrue = sum(q * (ht(s) - Y) ** 2 for s, q in P.items())
syg = {s: dlt[s] / P[s] * (F(yv[s[0]]) / pi[s[0]] - F(yv[s[1]]) / pi[s[1]]) ** 2 for s in P}
htv = {}
for s in P:
    i, j = s
    v = F(0)
    for a in s:
        for b in s:
            pab = pi[a] if a == b else P[s]
            v += (pab - pi[a] * pi[b]) / pab * (F(yv[a]) / pi[a]) * (F(yv[b]) / pi[b])
    htv[s] = v
assert sum(q * syg[s] for s, q in P.items()) == Vtrue == sum(q * htv[s] for s, q in P.items())
neg = [s for s in P if syg[s] < 0]
assert (1, 2) in neg and (3, 4) in neg
order = list(P)
VIS["s3"] = [chart("syg-negative", "bar", "A design where the unbiased variance estimate goes negative",
    "Bar chart of the Sen–Yates–Grundy variance estimate for each of the 6 possible samples of 2 units from 4, in a design that selects pairs (1,2) and (3,4) with probability 3/10 each and the other four pairs with probability 1/10 each. The estimate for sample (1,2) is negative, %s. A horizontal line marks the true variance %s, which is the probability-weighted average of the six estimates." % (r(syg[(1, 2)], 2), r(Vtrue, 2)),
    list(range(1, 7)), [series("SYG variance estimate", [syg[s] for s in order])], at=3,
    xlabels=["(%d,%d)" % s for s in order], xlab="the sample drawn", ylab="variance estimate", ymin=float(min(syg.values())) * 1.3, ymax=float(max(syg.values())) * 1.1,
    hline=[{"y": float(Vtrue), "label": "true variance %s" % r(Vtrue, 1)}],
    caption="Here π_12 = 3/10 exceeds π_1π_2 = 1/4, so the pair (1,2) has a negative coefficient. The estimator is still unbiased: weighting the six bars by their probabilities gives exactly the true variance %s. Unbiased does not mean nonnegative." % r(Vtrue, 1))]

# s7: Des Raj, sizes p = (0.1, 0.3, 0.6) (initial probabilities), y = (10, 14, 30), n = 2 ordered draws
p = [F(1, 10), F(3, 10)] + [F(3, 5)]; y = [10, 14, 30]; Yt = sum(y)
leaf = {}; est = {}
for a, b in itertools.permutations(range(3), 2):
    leaf[(a, b)] = p[a] * p[b] / (1 - p[a])
    t1 = F(y[a]) / p[a]; t2 = y[a] + F(y[b]) / p[b] * (1 - p[a])
    est[(a, b)] = (t1 + t2) / 2
assert sum(leaf.values()) == 1 and sum(leaf[s] * est[s] for s in leaf) == Yt
assert est[(0, 1)] != est[(1, 0)]
br = [node("unit %d" % (a + 1), p[a], [node("unit %d" % (b + 1), p[b] / (1 - p[a])) for b in range(3) if b != a]) for a in range(3)]
VIS["s7"] = [tree("desraj-tree", "Sequential draws with p = 0.1, 0.3, 0.6",
    "Probability tree for two draws without replacement from three units with initial probabilities 0.1, 0.3 and 0.6. The second-draw probabilities are the initial ones divided by what is left after the first draw. Six leaves show each ordered pair's probability.",
    br, root="draw 1", at=1,
    caption="The Des Raj estimate depends on the order, because t₂ uses the first draw's p and the first unit's value. The tree gives each ordered sample its probability; the bars below give the estimate for each.")]
srt = sorted(est, key=lambda s: float(est[s]))
VIS["s7"].append(chart("desraj-bars", "bar", "Des Raj estimates for all six ordered samples",
    "Bar chart of the Des Raj estimate of the total for each of the 6 ordered samples from three units with y = 10, 14, 30, sorted from smallest to largest. A horizontal line marks the true total 54. The probability-weighted average of the six estimates is exactly 54.",
    list(range(1, 7)), [series("Des Raj estimate", [est[s] for s in srt])], at=4, xlabels=["%d then %d" % (a + 1, b + 1) for a, b in srt],
    xlab="order of selection", ylab="estimate of the total", ymin=0, ymax=float(max(est.values())) * 1.1, hline=[{"y": Yt, "label": "true total 54"}],
    caption="Samples (1,2) and (2,1) contain the same two units yet give %s and %s. Order matters to this estimator, and averaging with weights equal to each order's probability recovers 54 exactly." % (r(est[(0, 1)], 2), r(est[(1, 0)], 2))))
write("seed/lesson_sampling_t9.json", VIS, "1.10", "visuals added: SYG coefficient curve, negative SYG estimate (exact design), Des Raj tree and all-order estimates; exact Fractions")
