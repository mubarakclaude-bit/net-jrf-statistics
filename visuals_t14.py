#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t14 (chi-square goodness of fit), seed/lesson_t14.json."""
import sys
from math import comb, exp, log, pi, sqrt
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# The lesson's own data: four coins tossed 160 times
O = [17, 52, 54, 31, 6]
E = [F(160 * comb(4, k), 16) for k in range(5)]
assert E == [10, 40, 60, 40, 10] and sum(O) == 160
d = [o - e for o, e in zip(O, E)]
assert sum(d) == 0                                          # raw differences cancel
terms = [x * x / e for x, e in zip(d, E)]
assert sum(terms) == F(12725, 1000)                         # 12.725, as in the worked scene
labels = ["0 heads", "1 head", "2 heads", "3 heads", "4 heads"]
VIS["s1"] = [chart("raw-diffs", "bar", "Observed minus expected for the four-coin data: they cancel",
    "Bar chart of observed minus expected counts for 0 to 4 heads: plus 7, plus 12, minus 6, minus 9 and minus 4. They add to exactly zero.",
    [1, 2, 3, 4, 5], [series("O − E", d)], at=1, xlabels=labels, xlab="number of heads", ylab="O − E",
    caption="Bars above and below the axis cancel to a total of 0 (7 + 12 − 6 − 9 − 4), however far off the fit is. The sum of raw differences cannot measure misfit."),
  chart("scaled-terms", "bar", "Each squared gap divided by what was expected, same data",
    "Bar chart of the five terms (O minus E) squared over E: 4.9, 3.6, 0.6, 2.025 and 1.6. They add to 12.725.",
    [1, 2, 3, 4, 5], [series("(O − E)²/E", terms)], at=3, xlabels=labels, xlab="number of heads", ylab="term",
    caption="Every term is positive, so nothing cancels. The first cell, off by only 7, contributes most because only 10 were expected there. The five terms add to 12.725.")]

# s3 blocks[2]: df = k - 1 - m
VIS["s3"] = [anatomy("df-anatomy", "Degrees of freedom, one deduction at a time",
    "The formula df equals k minus 1 minus m, where k is the number of categories after pooling, the 1 is the total fixed at n, and m is the number of parameters estimated from the data.",
    [("df", "the chi-square's degrees of freedom", "dim"), ("=", None, None), ("k", "categories you actually tested, after pooling", "ac"),
     ("− 1", "expected counts must total n", "och"), ("− m", "one for each parameter estimated from the data", "bad")], at=2,
    caption="Count k after any merge. Count m only for parameters the data supplied; a ratio or probabilities given in the question cost nothing."),
  compare("df-cases", "The same rule on three cases from the lesson",
    "Three columns: four coins with nothing estimated gives df 4 from 5 categories; a Poisson with lambda estimated and 7 classes gives 5; a normal with both parameters estimated gives k minus 3.",
    [("Fully specified", "ac", ["Four coins: k = 5, m = 0", "df = 5 − 1 − 0 = 4"]),
     ("Poisson, λ estimated", "och", ["k = 7 classes, m = 1", "df = 7 − 1 − 1 = 5"]),
     ("Normal, μ and σ² estimated", "bad", ["m = 2", "df = k − 3", "(k = 8 would give 5)"])],
    at=3, caption="Same statistic, three reference distributions. Only the bookkeeping changes.")]
assert 5 - 1 - 0 == 4 and 7 - 1 - 1 == 5 and 8 - 3 == 5

# s14 blocks[2]: a count with expectation 1 is not normal
n, p = 100, 0.01
pm = [comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(0, 9)]
mu, sd = n * p, sqrt(n * p * (1 - p))
nd = [exp(-(k - mu) ** 2 / (2 * sd * sd)) / (sd * sqrt(2 * pi)) for k in range(0, 9)]
assert abs(pm[0] - 0.366) < 1e-3 and abs(pm[1] - 0.370) < 1e-3 and pm[0] - nd[0] > 0.1 and nd[1] > pm[1]
VIS["s14"] = [chart("lumpy-count", "line", "A count with expectation 1 against the normal curve that is supposed to describe it",
    "Line chart over 0 to 8 of the binomial probabilities for n = 100, p = 0.01 and the normal density with the same mean and variance. The binomial is skewed, with 0.37 at zero and 0.37 at one, then falls away. The normal curve peaks at 1 and is symmetric.",
    list(range(9)), [series("Binomial(100, 0.01)", pm), series("normal, same mean and variance", nd, "alt")], at=2, xlab="count", ylab="probability",
    caption="The count is 0 about 37% of the time, a skew the bell curve does not have. That is why a cell with a small expected count breaks the chi-square approximation.")]

# s14 blocks[3]: LR statistic vs Pearson on the lesson data
lr = 2 * sum(o * log(o / float(e)) for o, e in zip(O, E))
pear = float(sum(terms))
assert abs(lr - pear) < 1.5
VIS["s14"].append(anatomy("lr-expansion", "From the likelihood ratio to Pearson's statistic",
    "Minus 2 log lambda equals 2 times the sum of O log of O over E. With O equal to E plus d, expanding the logarithm gives approximately the sum of d squared over E, which is Pearson's chi-square.",
    [("−2 log λ", "likelihood ratio statistic", "dim"), ("=", None, None), ("2 Σ Oᵢ log(Oᵢ/Eᵢ)", "exact", "ac"),
     ("≈", None, None), ("Σ dᵢ²/Eᵢ", "second-order term: Pearson's χ²", "ok")], at=3,
    caption="On the four-coin data the exact value is %s and Pearson's is %s: close, as the expansion says they should be." % (r(lr, 2), r(pear, 3))))

write("seed/lesson_t14.json", VIS, "1.11",
      "visuals added (visuals_t14.py) — the four-coin differences that cancel and the scaled terms that do not, the degrees-of-freedom formula and its three cases, a lumpy Binomial(100, 0.01) against the normal curve, and the likelihood-ratio-to-Pearson expansion. Asserts E = 10, 40, 60, 40, 10, the differences sum to 0, the terms sum to 12.725, P(0) = 0.366, and the LR statistic within 1.5 of Pearson's.")
