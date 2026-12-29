#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t15 (choosing the right test), seed/lesson_t15.json."""
import sys
from math import sqrt
from scipy.stats import norm
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s2 body[2]: power against n for a fifth of a standard deviation (one-sided, alpha = 0.05, sigma = 1)
z = norm.ppf(0.95)
power = lambda n: 1 - norm.cdf(z - 0.2 * sqrt(n))
assert [round(power(n), 2) for n in (4, 16, 40, 120)] == [0.11, 0.20, 0.35, 0.71]
ns = list(range(1, 301, 3))
VIS["s2"] = [chart("power-vs-n", "line", "Power against n for the same effect: a fifth of a standard deviation",
    "Curve of power against n from 1 to 300, with the gap fixed at 0.2 and sigma at 1. Power is 0.11 at n = 4, 0.20 at 16, 0.35 at 40 and 0.71 at 120, and approaches 1.",
    ns, [series("power at gap = 0.2σ", [power(n) for n in ns])], at=2, xlab="n", ylab="power", ymin=0, ymax=1,
    marks=[{"x": 4, "label": "0.11"}, {"x": 16, "label": "0.20"}, {"x": 40, "label": "0.35"}, {"x": 120, "label": "0.71"}],
    caption="One trivial, unchanging effect. Power runs from 0.11 to near 1 only because n grows. 'Significant' measures the sample size at least as much as the effect.")]

# s3 blocks[1]: assumptions depend on the test
VIS["s3"] = [compare("assumptions-by-test", "Why the hypothesis must come first: each test needs different assumptions",
    "Three columns: a t test on a mean needs approximate normality, which is mild; a chi-square goodness-of-fit test needs adequate expected counts; a test on a variance needs normality, and it is critical.",
    [("t test, a mean", "ok", ["Approximate normality", "Mild: the CLT helps for n ≥ 30", "Independence"]),
     ("Chi-square, counts", "ac", ["Expected counts at least 5", "Independence; each item in one cell", "Normality not needed"]),
     ("Test on a variance", "bad", ["Normality of the population", "Critical: no CLT rescue", "Independence"])],
    at=1, caption="No list of assumptions exists until the hypothesis has picked the test. That is the order: hypothesis, then assumptions.")]

# s7 blocks[2] and [4]
VIS["s7"] = [anatomy("reject-equivalence", "Three ways to say the same decision",
    "Reject H0 if and only if the statistic falls in the critical region, if and only if the p-value is at most alpha. The p-value route is the critical-value route read backwards.",
    [("reject H₀", "the decision", "dim"), ("⟺", None, None), ("statistic in the critical region", "fixed by α, the H₀ distribution and the alternative's direction: before the data", "ac"),
     ("⟺", None, None), ("p-value ≤ α", "the same event, read backwards", "ok")], at=2,
    caption="The two routes never disagree. The critical region does not depend on the observed value.")]
ms = [1, 2, 5, 10, 20, 50]
fw = [1 - (1 - 0.05) ** m for m in ms]
bon = [1 - (1 - 0.05 / m) ** m for m in ms]
assert [round(1 - 0.95 ** m, 3) for m in (5, 10, 20)] == [0.226, 0.401, 0.642] and all(0.048 < b <= 0.05 + 1e-12 for b in bon[1:])
VIS["s7"].append(chart("family-wise", "bar", "Chance of at least one false rejection in m tests at α = 0.05",
    "Bar chart over m equal to 1, 2, 5, 10, 20 and 50 tests. Without correction the chance rises from 0.05 to 0.098, 0.226, 0.401, 0.642 and 0.923. With Bonferroni, each test at 0.05 over m, it stays between 0.048 and 0.05.",
    [1, 2, 3, 4, 5, 6], [series("each test at α = 0.05", fw), series("Bonferroni: each test at 0.05/m", bon, "alt")], at=4,
    xlabels=["m = %d" % m for m in ms], xlab="number of independent true H₀ tested", ylab="P(at least one rejection)", ymin=0, ymax=1,
    caption="Twenty uncorrected tests give a 64% chance of a false alarm. Cutting each test's level to α/m puts the family-wise rate back at about 0.05."))
assert round(fw[-1], 3) == 0.923 and round(fw[1], 3) == 0.098

# s11 blocks[2]: paired against two-sample
VIS["s11"] = [compare("paired-vs-two-sample", "Paired against two-sample: a question about independence",
    "Two columns: the paired test, for two measurements on the same subject, which are dependent, and the two-sample test, for two separate independent groups.",
    [("Paired t", "ac", ["Two measurements on the same subject", "The pair is dependent", "Analyse the differences: one sample", "Required, not just tidier"]),
     ("Two-sample t", "och", ["Two separate groups of subjects", "Groups are independent", "Compare the two means", "Wrong if the data are really paired"])],
    at=2, caption="Ask whether the same unit appears in both columns of the data. If it does, the observations are dependent.")]

# s14 blocks[2]: nominal 5% one-sided test on a variance, large n, excess kurtosis k
# (n-1)s^2/sigma0^2 has variance (n-1)(2 + k) not 2(n-1): real size = P(Z > z * sqrt(2/(2 + k)))
ks = [0, 1, 2, 3, 6]
real = [norm.sf(z * sqrt(2 / (2 + k))) for k in ks]
assert abs(real[0] - 0.05) < 1e-12 and real[-1] > 0.2 and all(a < b for a, b in zip(real, real[1:]))
VIS["s14"] = [chart("variance-test-size", "bar", "Real size of a nominal 5% test on a variance, for populations with heavier tails",
    "Bar chart of the real size of the upper-tail test against the excess kurtosis of the population: 0.05 for the normal (0), 0.09 at 1, 0.12 at 2, 0.15 at 3 and 0.205 at 6, a large-n approximation.",
    [1, 2, 3, 4, 5], [series("real size, large n", real)], at=2, xlabels=["normal (κ = 0)", "κ = 1", "κ = 2", "κ = 3", "κ = 6"], xlab="excess kurtosis of the population", ylab="real size",
    ymin=0, ymax=0.3, hline=[{"y": 0.05, "label": "nominal 5%"}],
    caption="The statistic's spread depends on the fourth moment. With κ = 6 the test rejects a true H₀ about 20% of the time, four times the 5% claimed. A test on a mean has no such problem for moderate n.")]
assert [round(x, 3) for x in real] == [0.05, 0.09, 0.122, 0.149, 0.205]

write("seed/lesson_t15.json", VIS, "1.11",
      "visuals added (visuals_t15.py) — power against n for a fifth of a standard deviation, assumptions by test, the reject-equivalence anatomy, family-wise error against m, paired against two-sample and the real size of a variance test under heavy tails. Asserts powers 0.11, 0.20, 0.35, 0.71, family-wise 0.226, 0.401, 0.642, and a large-n real size of 0.05 to 0.205 across kurtosis 0 to 6.")
