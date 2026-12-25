#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t5 (standard discrete distributions), seed/lesson_pr5.json. Method: docs/VISUALS.md."""
import sys
from math import comb, exp, factorial
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
pois = lambda lam, k: exp(-lam) * lam**k / factorial(k)

# s3 blocks[3]: geometric ratio q/p against p
ps = [r(0.05 * k, 2) for k in range(1, 20)]
ratio = lambda p: (1 - F(p).limit_denominator(100)) / F(p).limit_denominator(100)
for p, want in ((0.2, 4), (0.3, F(7, 3)), (0.5, 1), (0.7, F(3, 7)), (0.9, F(1, 9))):
    assert ratio(p) == want
assert ratio(0.5) == 1 and ratio(0.4) > 1 and ratio(0.6) < 1
VIS["s3"] = [chart("geo-ratio", "line", "The geometric's variance-to-mean ratio changes with p",
    "Line chart of q over p against p from 0.05 to 0.95. The curve falls from 19 at p = 0.05, crosses the line at 1 exactly at p = 0.5, and is 0.43 at p = 0.7.",
    ps, [series("q/p", [ratio(p) for p in ps])], at=3, xlab="p, the chance of success", ylab="variance ÷ mean",
    ymin=0, ymax=20, hline=[{"y": 1, "label": "Poisson, ratio 1"}], marks=[{"x": 0.5, "label": "p = 0.5"}],
    caption="Binomial and negative binomial each sit on one side of the line for every parameter. The geometric crosses it, at p = 0.5, "
            "which is why no single slogan fits it.")]

# s7: additivity, memoryless, finite-population correction
ks = list(range(0, 15))
conv = [sum(pois(2, j) * pois(3, k - j) for j in range(k + 1)) for k in ks]
assert all(abs(conv[k] - pois(5, k)) < 1e-12 for k in ks) and round(pois(5, 4), 4) == 0.1755
q = F(7, 10)
G = lambda n: q**n
assert G(5) / G(3) == G(2) == F(49, 100)
pk = lambda k: q**(k - 1) * F(3, 10)
cond = [(G(3 + k - 1) - G(3 + k)) / G(3) for k in range(1, 9)]
assert cond == [pk(k) for k in range(1, 9)]
Ns = list(range(11, 201, 4))
fpc = lambda N, n=10: F(N - n, N - 1)
assert round(float(fpc(50)), 3) == 0.816 and round(float(fpc(100000)), 5) == 0.99991
Ns = [N for N in Ns]
VIS["s7"] = [
  chart("poisson-sum", "line", "Poisson(2) + Poisson(3) lands exactly on Poisson(5)",
    "Line chart of three Poisson probability curves for counts 0 to 14, with means 2, 3 and 5. The distribution of the sum of the first two, computed by convolution, coincides with the one for mean 5, where the probability of 4 is 0.1755.",
    ks, [series("Poisson(2)", [pois(2, k) for k in ks], "aux"), series("Poisson(3)", [pois(3, k) for k in ks], "aux"),
         series("sum of the two (convolution) = Poisson(5)", conv)],
    at=2, xlab="count", ylab="probability",
    caption="Adding the two counts shifts and widens the curve to the Poisson(5) shape. The convolution matches Poisson(5) at every count, "
            "P(sum = 4) = 0.1755."),
  chart("memoryless", "bar", "Memoryless: after three failures the waiting time starts afresh",
    "Bar chart over k from 1 to 8 of the geometric probabilities with p = 0.3. The bars for P(X = k) and for P(X = k + 3 given X > 3) are identical, falling from 0.3 at k = 1.",
    list(range(1, 9)), [series("P(X = k)", [pk(k) for k in range(1, 9)]),
                        series("P(X = 3 + k | X > 3)", cond, "alt")],
    at=3, xlabels=[str(k) for k in range(1, 9)], xlab="k, further trials needed", ylab="probability",
    caption="Knowing the first three trials all failed leaves the same distribution for the trials still to come. "
            "P(X > 5 | X > 3) = 0.49 = P(X > 2)."),
  chart("fpc", "line", "The finite-population correction, with 10 drawn",
    "Line chart of (N − 10)/(N − 1) against the population size N from 11 to 199. It rises from near 0 and reaches 0.816 at N = 50 and about 0.95 at N = 200.",
    Ns, [series("(N − n)/(N − 1), n = 10", [fpc(N) for N in Ns])], at=4, xlab="population size N", ylab="correction",
    ymin=0, ymax=1, marks=[{"x": 51, "label": "N = 51"}] if False else [],
    caption="The correction climbs slowly. At N = 50 it is 0.816, still far from 1; it takes a population in the tens of thousands to reach 0.9999.")]

# s14 blocks[0]: binomial to Poisson
ks = list(range(0, 9))
binp = lambda n, k: comb(n, k) * (F(2, n))**k * (1 - F(2, n))**(n - k)
assert [r(binp(n, 2), 4) for n in (20, 100, 1000)] == [0.2852, 0.2734, 0.2709] and round(pois(2, 2), 4) == 0.2707
frames = [frame("n = %d" % n, [[binp(n, k) for k in ks], [pois(2, k) for k in ks]],
                "n = %d, p = 2/n: P(X = 2) is %s against the Poisson's 0.2707." % (n, r(binp(n, 2), 4))) for n in (5, 20, 100, 1000)]
VIS["s14"] = [chart("bin-to-poisson", "bar", "Binomial with np = 2 turns into the Poisson as n grows",
    "Bar chart of the binomial probabilities for counts 0 to 8 with mean 2, animated over n = 5, 20, 100 and 1000, against the Poisson(2) bars. The probability of 2 goes 0.2852, 0.2734, 0.2709 for n = 20, 100, 1000, towards 0.2707.",
    ks, [series("Binomial(n, 2/n)", frames[0]["series"][0]["y"]), series("Poisson(2)", frames[0]["series"][1]["y"], "alt")],
    at=0, xlabels=[str(k) for k in ks], xlab="count k", ylab="probability", ymin=0, ymax=0.4, frames=frames, ms=1300,
    caption="Press play. The binomial bars settle onto the Poisson bars; by n = 1000 they are hard to tell apart.")]

write("seed/lesson_pr5.json", VIS, "1.11",
      "visuals added (visuals_pr5.py): the geometric's ratio against p, Poisson additivity, memorylessness, the finite-population correction and an animated binomial-to-Poisson limit. Asserts the exact ratios at p = 0.2 to 0.9, the convolution equal to Poisson(5), the conditional geometric equal to the unconditional, 40/49 and 0.99991, and 0.2852, 0.2734, 0.2709 against 0.2707.")
