#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t3 (conditional expectation, total variance, mixtures), seed/lesson_pr3.json. Method: docs/VISUALS.md."""
import sys
from math import comb, exp, factorial, sqrt, pi
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
pois = lambda lam, k: exp(-lam) * lam**k / factorial(k)

# two machines: A 0.6 Poisson(2), B 0.4 Poisson(5)
pA, pB = F(3, 5), F(2, 5)
ks = list(range(0, 16))
mix = [0.6 * pois(2, k) + 0.4 * pois(5, k) for k in ks]
EY = pA * 2 + pB * 5
within = pA * 2 + pB * 5                                   # E[Var(Y|X)], Poisson variance = mean
between = pA * 2**2 + pB * 5**2 - EY**2                    # Var[E(Y|X)]
assert EY == F(16, 5) and within == F(16, 5) and between == F(54, 25) and within + between == F(134, 25)
assert abs(sum(k * m for k, m in zip(ks, mix)) - 3.2) < 5e-3
vm = sum(k * k * m for k, m in zip(ks, mix)) - 3.2**2
assert abs(vm - 5.36) < 5e-2
VIS["s1"] = [chart("two-machines", "bar", "One average, two machines: the mixture is wider than a Poisson with mean 3.2",
    "Bar chart of defect counts 0 to 15. The mixture of 60 percent Poisson(2) and 40 percent Poisson(5) has mean 3.2 and variance 5.36. A single Poisson with mean 3.2 has variance 3.2 and is more concentrated.",
    ks, [series("mixture: 0.6 Poisson(2) + 0.4 Poisson(5)", mix), series("one Poisson with the same mean, 3.2", [pois(3.2, k) for k in ks], "alt")],
    at=2, xlabels=[str(k) for k in ks], xlab="defects in a batch", ylab="probability",
    caption="Same mean, 3.2. The mixture has more mass at both ends (variance 5.36 against 3.2): 3.2 from within the machines, plus 2.16 from the difference between them.")]

# s2: the tower property as a tree, and the anatomy of the law of total variance
p0A, p0B = exp(-2), exp(-5)
p0 = 0.6 * p0A + 0.4 * p0B
assert abs(p0 - sum(0 for _ in ()) - mix[0]) < 1e-12 and round(p0, 4) == 0.0839
VIS["s2"] = [
  tree("tower-tree", "Total probability for one batch: P(no defects)",
    "Probability tree. Machine A with probability 0.6 then no defects with probability e to the minus 2; machine B with probability 0.4 then no defects with probability e to the minus 5. The paths to no defects have probability 0.0813 and 0.0027, adding to 0.0839.",
    [node("machine A", 0.6, [node("no defects", p0A), node("some defects", 1 - p0A)]),
     node("machine B", 0.4, [node("no defects", p0B), node("some defects", 1 - p0B)])],
    root="batch", at=1,
    caption="E(Y | X) at work: average inside each machine, then over machines. The two 'no defects' leaves add to 0.0839, the mixture's probability at zero."),
  anatomy("lotv-anatomy", "The law of total variance, piece by piece",
    "Var of Y equals the mean of the conditional variances plus the variance of the conditional means; the first is the within term and the second the between term.",
    [("Var(Y)", "the total", "dim"), ("=", None, None), ("E[Var(Y | X)]", "within: average scatter inside each X", "ac"),
     ("+", None, None), ("Var[E(Y | X)]", "between: how far the conditional means move", "ok")], at=2,
    caption="Both terms are at least zero. The second is zero exactly when the conditional mean does not move with X.")]

# s6 blocks[2]: beta-binomial against binomial
from math import lgamma
def bb(n, a, b, k):
    return F(comb(n, k)) * F(factorial(k + a - 1) * factorial(n - k + b - 1) * factorial(a + b - 1), factorial(n + a + b - 1) * factorial(a - 1) * factorial(b - 1))
n_, a_, b_ = 10, 2, 3
kk = list(range(11))
pbb = [bb(n_, a_, b_, k) for k in kk]
assert sum(pbb) == 1
m = sum(k * p for k, p in zip(kk, pbb)); v = sum(k * k * p for k, p in zip(kk, pbb)) - m * m
assert m == 4 and v == 6
pbin = [comb(10, k) * F(2, 5)**k * F(3, 5)**(10 - k) for k in kk]
assert sum(k * k * p for k, p in zip(kk, pbin)) - 16 == F(12, 5)
# s6 blocks[3]: normal over normal
xs = grid(-8, 8, 80)
npdf = lambda x, var: exp(-x * x / (2 * var)) / sqrt(2 * pi * var)
frames = []
for s2 in (1, 2, 3):
    frames.append(frame("σ² = %d" % s2, [[npdf(x, 1 + s2) for x in xs], [npdf(x, 1) for x in xs]],
                        "σ² = %d: the marginal is N(0, %d), standard deviation %s, against 1 for the conditional spread alone." % (s2, 1 + s2, r(sqrt(1 + s2), 3))))
VIS["s6"] = [
  chart("beta-binomial", "bar", "Beta-binomial against binomial: same mean 4, more spread",
    "Bar chart of counts 0 to 10. The beta-binomial with n = 10, a = 2, b = 3 has mean 4 and variance 6, and puts more mass at both ends than the binomial with p = 0.4, whose variance is 2.4.",
    kk, [series("beta-binomial (n = 10, a = 2, b = 3)", pbb), series("binomial (n = 10, p = 0.4)", pbin, "alt")], at=2,
    xlabels=[str(k) for k in kk], xlab="successes", ylab="probability",
    caption="Letting the success probability vary between units fattens both tails. Variance 6 against 2.4."),
  chart("normal-mix", "line", "Normal over normal: the marginal widens as σ² grows",
    "Line chart over y from −8 to 8 of the density of N(0, 1 + σ²) against N(0, 1), animated over σ² = 1, 2 and 3. The wider curve has standard deviations 1.414, 1.732 and 2.",
    xs, [series("marginal of Y, N(0, 1 + σ²)", frames[0]["series"][0]["y"]), series("conditional spread alone, N(0, 1)", frames[0]["series"][1]["y"], "alt")],
    at=3, xlab="y", ylab="density", ymin=0, ymax=0.45, frames=frames, ms=1400,
    caption="Press play. The dashed curve is the within term alone. The solid one adds the between term σ² to the variance.")]

# s13 blocks[3]: squared error of predictors
ps = {"A": (pA, 2), "B": (pB, 5)}
mse = lambda g: sum(p * (lam + (lam - g[m])**2) for m, (p, lam) in ps.items())     # E[(Y - g)^2 | machine] = Var + bias^2
assert mse({"A": 2, "B": 5}) == within and mse({"A": EY, "B": EY}) == within + between == F(134, 25)
ds = grid(-2, 2, 40)
VIS["s13"] = [chart("mse-parabola", "line", "Squared-error cost of missing the conditional mean by δ",
    "Line chart of the mean squared prediction error against the shift δ added to the conditional mean E(Y given X), for the two-machine example. It is a parabola with minimum 3.2 at δ = 0. The constant predictor 3.2 gives 5.36.",
    ds, [series("MSE of E(Y | X) + δ", [within + F(d).limit_denominator(1000)**2 for d in ds])], at=3, xlab="δ", ylab="mean squared error",
    ymin=0, ymax=8, hline=[{"y": 5.36, "label": "constant predictor 3.2: 5.36"}], marks=[{"x": 0, "label": "E(Y | X): 3.2"}],
    caption="The minimum is the within term, 3.2. A constant predictor costs 5.36, the total variance: the within term plus the between term, 2.16.")]

write("seed/lesson_pr3.json", VIS, "1.10",
      "visuals added (visuals_pr3.py): the two-machine mixture against a Poisson, the tower property as a tree, the law of total variance as an anatomy, beta-binomial against binomial, normal over normal played over sigma squared, and the squared-error cost of missing the conditional mean. Asserts E(Y) = 16/5, within 16/5 and between 54/25 summing to 134/25 = 5.36, the beta-binomial mean 4 and variance 6 against 12/5, and the MSE of E(Y|X) as 3.2 and of the constant as 5.36.")
