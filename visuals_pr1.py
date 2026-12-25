#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t1 (order statistics), seed/lesson_pr1.json. Method: docs/VISUALS.md."""
import sys
from math import comb, factorial
from fractions import Fraction as F
from scipy import integrate, stats
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[2]: the largest creeps, the mean settles
ns = list(range(1, 61))
mx = lambda n: F(n, n + 1)
assert [r(mx(n), 3) for n in (5, 10, 50)] == [0.833, 0.909, 0.980]
VIS["s1"] = [chart("max-creeps", "line", "The largest of n uniform values keeps climbing; the mean stays put",
    "Line chart over n from 1 to 60 of the expected maximum of n uniform values, n over n plus 1, against the expected sample mean, which is flat at 0.5. The maximum is 0.833 at n = 5, 0.909 at n = 10 and 0.980 at n = 50.",
    ns, [series("E(largest) = n/(n + 1)", [mx(n) for n in ns]), series("E(sample mean) = 1/2", [F(1, 2)] * len(ns), "alt")],
    at=2, xlab="n, the sample size", ylab="expected value", ymin=0, ymax=1, marks=[{"x": 5, "label": "0.833"}, {"x": 50, "label": "0.980"}],
    caption="The mean's expected value does not move with n. The maximum keeps moving towards 1, though ever more slowly.")]

# s3 blocks[0]: cdfs of max and min, n = 5, U(0,1)
xs = grid(0, 1, 50)
n = 5
assert (F(1, 2)**n, 1 - F(1, 2)**n) == (F(1, 32), F(31, 32))
VIS["s3"] = [chart("extreme-cdfs", "line", "The maximum and minimum of five uniforms against a single one",
    "Line chart of three cumulative distribution functions on 0 to 1: one observation, x; the maximum of five, x to the fifth; and the minimum of five, 1 minus the fifth power of 1 minus x. At x = 0.5 they are 0.5, 0.03125 and 0.96875.",
    xs, [series("one observation, F(x) = x", xs, "aux"), series("maximum of 5, x⁵", [x**5 for x in xs]), series("minimum of 5, 1 − (1 − x)⁵", [1 - (1 - x)**5 for x in xs], "alt")],
    at=0, xlab="x", ylab="P(order statistic ≤ x)", ymin=0, ymax=1, marks=[{"x": 0.5, "label": "x = 0.5"}],
    caption="At x = 0.5 the maximum is below with probability 1/32 (all five must be), and the minimum is below with probability 31/32 (any one will do).")]

# s7: the range, and the covariance that cannot be dropped
nn = list(range(2, 31))
ER = lambda n: F(n - 1, n + 1)
assert [r(ER(n), 3) for n in (2, 5, 10, 20)] == [0.333, 0.667, 0.818, 0.905]
D = lambda n: (n + 1)**2 * (n + 2)
var1 = lambda n: F(n, D(n))                    # variance of the min = of the max, Beta(1, n)
cov = lambda n: F(1, D(n))
varR = lambda n: 2 * var1(n) - 2 * cov(n)
assert varR(2) == F(1, 18) and varR(3) == F(1, 20)    # R ~ Beta(n-1, 2): n = 2 gives 1/18, n = 3 gives 1/20
for n_ in range(2, 12):
    a, b = n_ - 1, 2
    assert varR(n_) == F(a * b, (a + b)**2 * (a + b + 1))
VIS["s7"] = [
  chart("range-mean", "line", "The expected range of n uniform values approaches the full interval",
    "Line chart of the expected range (n − 1)/(n + 1) for n from 2 to 30. It is 0.333 at n = 2, 0.667 at n = 5, 0.818 at n = 10 and 0.905 at n = 20, always below 1.",
    nn, [series("E(R) = (n − 1)/(n + 1)", [ER(n) for n in nn])], at=2, xlab="n", ylab="expected range", ymin=0, ymax=1,
    hline=[{"y": 1, "label": "full width"}], caption="Linearity gives this mean with no joint density. Each extra observation closes part of the remaining gap."),
  chart("range-var", "line", "Treating the minimum and maximum as independent gets the variance wrong",
    "Line chart of the variance of the range of n uniform values for n from 2 to 30. The correct value, 2(n − 1)/((n + 1)²(n + 2)), lies below the value 2n/((n + 1)²(n + 2)) that independence would give, by exactly twice the covariance.",
    nn, [series("correct Var(R)", [varR(n) for n in nn]), series("if min and max were independent", [2 * var1(n) for n in nn], "alt")],
    at=3, xlab="n", ylab="variance",
    caption="Their covariance is positive, 1/((n + 1)²(n + 2)), so subtracting twice of it lowers the variance. The means are unaffected; the variances are not.")]

# s14 blocks[3]: variance of each order statistic, n = 5, relative to the population variance
n = 5
uni = [F(r_ * (n - r_ + 1), (n + 1)**2 * (n + 2)) * 12 for r_ in range(1, n + 1)]
def normvar(rr):
    c = factorial(n) / (factorial(rr - 1) * factorial(n - rr))
    f = lambda x: c * stats.norm.cdf(x)**(rr - 1) * stats.norm.sf(x)**(n - rr) * stats.norm.pdf(x)
    m1 = integrate.quad(lambda x: x * f(x), -10, 10)[0]
    m2 = integrate.quad(lambda x: x * x * f(x), -10, 10)[0]
    return m2 - m1**2
nor = [normvar(k) for k in range(1, n + 1)]
assert r(uni[0] / 12, 4) == 0.0198 and r(uni[2] / 12, 4) == 0.0357
assert uni[2] == max(uni) and nor[0] == max(nor) and nor[0] > nor[2]
VIS["s14"] = [chart("variance-flip", "bar", "Which order statistic is the most variable depends on the population",
    "Bar chart of the variance of each of the five order statistics, divided by the population variance. For the uniform the middle is largest, 0.429 at r = 3 against 0.238 at the ends. For the normal the extremes are largest, %s at r = 1 against %s at r = 3." % (r(nor[0], 3), r(nor[2], 3)),
    list(range(1, 6)), [series("uniform", uni), series("normal", nor, "alt")], at=3, xlabels=[str(k) for k in range(1, 6)],
    xlab="r, the position in the sorted sample (n = 5)", ylab="variance ÷ population variance",
    caption="On the uniform scale the middle is the most variable. Stretching by 1/f(x) multiplies the extremes of a normal enormously, which reverses the order.")]

write("seed/lesson_pr1.json", VIS, "1.10",
      "visuals added (visuals_pr1.py): the expected maximum against the mean, the cdfs of the extremes, the expected range, the range's variance with and without the covariance, and the variance of each order statistic for the uniform and the normal. Asserts n/(n+1) at 5, 10, 50, (n-1)/(n+1) at 2, 5, 10, 20, Var(R) = 1/18 and 1/20 and the Beta(n-1, 2) variance, and that the uniform's middle and the normal's extreme are the most variable.")
