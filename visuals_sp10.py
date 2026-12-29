#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t10 (SRSWR vs SRSWOR), seed/lesson_sampling_t10.json. Method: docs/VISUALS.md."""
import sys, itertools
from math import comb
from collections import Counter
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# s10s2 body[2]: distribution of the sample mean, N = 6, n = 3, y = 1..6 (values chosen fresh; the lesson's worked population has N = 5)
yv = [1, 2, 3, 4, 5, 6]; N = 6; n = 3
wr = Counter(F(sum(s), n) for s in itertools.product(yv, repeat=n)); wo = Counter(F(sum(s), n) for s in itertools.combinations(yv, n))
tw, to = sum(wr.values()), sum(wo.values()); assert (tw, to) == (216, 20)
Yb = F(sum(yv), N); assert sum(m * c for m, c in wr.items()) / tw == Yb == sum(m * c for m, c in wo.items()) / to
vwr = sum((m - Yb) ** 2 * c for m, c in wr.items()) / tw; vwo = sum((m - Yb) ** 2 * c for m, c in wo.items()) / to
sig2 = sum((F(v) - Yb) ** 2 for v in yv) / N; S2 = sig2 * N / (N - 1)
assert vwr == sig2 / n and vwo == (1 - F(n, N)) * S2 / n and vwo == F(N - n, N - 1) * sig2 / n
xs = sorted(set(wr) | set(wo))
VIS["s10s2"] = [chart("mean-pmf", "bar", "Same centre, different spread",
    "Bar chart of the probability of each possible sample mean when 3 values are drawn from the population 1 to 6. Solid bars: with replacement, spread widely with variance %s. Dashed bars: without replacement, bunched closer to the centre 3.5 with variance %s. Both are centred at 3.5." % (r(vwr, 3), r(vwo, 3)),
    [float(m) for m in xs], [series("with replacement", [F(wr[m], tw) for m in xs]), series("without replacement", [F(wo[m], to) for m in xs], "alt")],
    at=2, xlabels=[str(r(m, 2)) for m in xs], xlab="sample mean", ylab="probability", ymin=0, ymax=0.2,
    caption="Both designs average to 3.5, so both are unbiased. Without replacement the extreme means (all small or all large values) are less likely, so the variance falls from %s to %s: a variance ratio of %s, a standard-error ratio of %.3f." % (r(vwr, 3), r(vwo, 3), r(vwo / vwr, 1), float(vwo / vwr) ** 0.5))]
assert F(N - n, N - 1) == F(3, 5) and vwo / vwr == F(3, 5)

VIS["s10s3"] = [compare("wr-vs-wor", "Counting samples: with and without replacement",
    "Two columns comparing with replacement, which has N to the power n ordered sequences and allows repeats, with without replacement, which has N times N minus 1 and so on ordered sequences or C(N, n) unordered sets, and no repeats.",
    [("With replacement", "ac", ["N^n ordered sequences (for N = 6, n = 3: 216).", "Each has probability (1/N)^n.", "A unit can repeat.", "Draws are independent."]),
     ("Without replacement", "ok", ["N(N−1)…(N−n+1) ordered sequences (120).", "C(N, n) unordered sets (20).", "No repeats.", "Draws are dependent."])], at=2)]
assert (N ** n, N * (N - 1) * (N - 2), comb(N, n)) == (216, 120, 20)

# s10s5 body[4]: variance against n for N = 30, sigma_N^2 = 16
N2, s2 = 30, 16.0
nn = list(range(1, N2 + 1))
vw = [s2 / m for m in nn]; vo = [(N2 - m) / (N2 - 1) * s2 / m for m in nn]
assert vo[0] == vw[0] and vo[-1] == 0 and all(vo[i] < vw[i] for i in range(1, N2))
VIS["s10s5"] = [chart("fpc-curve", "line", "Without replacement the variance reaches zero at n = N",
    "Line chart of the variance of the sample mean against n from 1 to 30, with N = 30 and σ² = 16. The solid curve (with replacement) is 16/n, falling slowly. The dashed curve (without replacement) equals it at n = 1 and falls faster, reaching exactly 0 at n = 30.",
    nn, [series("with replacement, σ²/n", vw), series("without replacement, (N − n)/(N − 1) · σ²/n", vo, "alt")], at=4, xlab="sample size n", ylab="variance of the sample mean", ymin=0, ymax=17,
    caption="The gap is the factor (N − n)/(N − 1): 1 at n = 1 (no difference with a single draw), 0.5 when n is about half of N, and 0 at n = N, where the sample is the census. At n = 15 the variance without replacement is %.2f of the variance with replacement." % ((N2 - 15) / (N2 - 1)))]

# s10s5 body[5]: E[p(1-p)] / (P(1-P)) as n varies, exact hypergeometric
Nn, K = 10, 3; P = F(K, Nn)
def Epq(m):
    return sum(F(comb(K, x) * comb(Nn - K, m - x), comb(Nn, m)) * (F(x, m) * (1 - F(x, m))) for x in range(0, min(K, m) + 1))
ms = list(range(2, Nn + 1)); ratio = [Epq(m) / (P * (1 - P)) for m in ms]
assert all(rt == F(Nn * (m - 1), m * (Nn - 1)) for rt, m in zip(ratio, ms))
assert all(rt * F(m * (Nn - 1), Nn * (m - 1)) == 1 for rt, m in zip(ratio, ms))
VIS["s10s5"].append(chart("pq-bias", "line", "The plain p(1 − p) falls short of P(1 − P)",
    "Line chart for a population of 10 units with P = 0.3, against sample size n from 2 to 10. The solid curve is the exact average of p(1 − p) divided by P(1 − P): it starts at 0.556 for n = 2, rises, and reaches 1 only at n = 10, always below 1 before then. The dashed flat line at 1 is the corrected estimator's average divided by P(1 − P).",
    ms, [series("E[p(1−p)] / (P(1−P))", ratio), series("corrected estimator, same ratio", [1] * len(ms), "alt")], at=5, xlab="sample size n", ylab="average divided by the target",
    ymin=0, ymax=1.1, caption="Exact average over every possible sample. The ratio equals N(n − 1)/(n(N − 1)), e.g. %s at n = 2 and %s at n = 5, so p(1 − p) is biased downward. Multiplying by the inverse of that factor makes the average exactly 1 at every n." % (r(ratio[0], 3), r(ratio[3], 3))))
assert ratio[0] == F(10, 18)

# s10s5 body[7]: hypergeometric likelihood m = 40, n = 30, x = 10
m_, n_, x_ = 40, 30, 10
L = lambda Nn_: F(comb(Nn_ - m_, n_ - x_), comb(Nn_, n_))
assert L(119) == L(120) and L(119) > L(118) and L(120) > L(121)
assert all((L(k + 1) / L(k) - 1) * (119 - k) >= 0 for k in range(60, 400))     # sign of R(N) - 1 is the sign of 119 - N
Ns = list(range(70, 201, 2)); Lv = [L(k) for k in Ns]
top = max(Lv)
VIS["s10s5"].append(chart("hyper-lik", "line", "A likelihood with two equal peaks",
    "Line chart of the hypergeometric likelihood of the population size N from 70 to 200, for 40 marked units, a sample of 30 and 10 marked in the sample. The curve rises steeply to a flat top near N = 119 and 120 and then declines slowly. A mark at 119.5 says L(119) = L(120).",
    Ns, [series("likelihood L(N), scaled", [v / top for v in Lv])], at=7, xlab="population size N", ylab="likelihood (peak = 1)", ymin=0, ymax=1.1,
    marks=[{"x": 119.5, "label": "L(119) = L(120)"}],
    caption="The ratio L(N+1)/L(N) exceeds 1 up to N = 118 and falls below 1 from N = 120. At N = 119 it equals 1, so L(119) = L(120) exactly, and both integers maximise the likelihood. The curve is drawn at even N for light data; the tie itself was checked with exact fractions."))
write("seed/lesson_sampling_t10.json", VIS, "1.10", "visuals added: sample-mean pmf WR vs WOR, count compare, FPC curve, p(1-p) bias, hypergeometric likelihood; exact enumeration and Fractions")
