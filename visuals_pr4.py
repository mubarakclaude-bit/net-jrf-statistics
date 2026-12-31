#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t4 (MGFs, cumulants, central moments), seed/lesson_pr4.json. Method: docs/VISUALS.md."""
import sys
from math import exp, log, factorial
from fractions import Fraction as F
from scipy import integrate
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[2]: Exponential(rate 1): cumulants (r - 1)! against central moments
kap = [factorial(k - 1) for k in range(1, 5)]                  # K(t) = -ln(1 - t)  =>  kappa_r = (r - 1)!
mu = [integrate.quad(lambda x, k=k: (x - 1)**k * exp(-x), 0, 60)[0] for k in range(1, 5)]
assert kap == [1, 1, 2, 6] and [round(m, 6) for m in mu] == [0, 1, 2, 9]
assert round(mu[3], 6) == kap[3] + 3 * kap[1]**2               # mu4 = kappa4 + 3 kappa2^2
VIS["s1"] = [chart("cum-vs-central", "bar", "Cumulants and central moments agree to order 3 and part at order 4",
    "Bar chart for an exponential with rate 1, orders 1 to 4. Cumulants are 1, 1, 2 and 6. Central moments are 0, 1, 2 and 9. They match at orders 2 and 3, differ at order 1 because the first central moment is always 0, and differ at order 4 by 3 times the variance squared.",
    [1, 2, 3, 4], [series("cumulant κᵣ", kap), series("central moment μᵣ", [round(m, 6) for m in mu], "alt")], at=2,
    xlabels=["order 1", "order 2", "order 3", "order 4"], xlab="order r", ylab="value",
    caption="Order 4 is where they split: μ₄ = κ₄ + 3κ₂² = 6 + 3 = 9. Orders 2 and 3 coincide, so only the fourth needs the correction.")]

# s2 blocks[3]: cumulant functions add
ts = grid(-1, 1, 40)
K = lambda lam, t: lam * (exp(t) - 1)
assert all(abs(K(1, t) + K(2, t) - K(3, t)) < 1e-12 for t in ts)
# M adds as a product: log of the product equals the sum
assert all(abs(log(exp(K(1, t)) * exp(K(2, t))) - K(3, t)) < 1e-12 for t in ts)
VIS["s2"] = [chart("k-adds", "line", "Cumulant functions add: Poisson(1) plus Poisson(2) is Poisson(3)",
    "Line chart over t from −1 to 1 of three cumulant functions: Poisson(1), Poisson(2) and Poisson(3), where K is lambda times e to the t minus 1. The curve for Poisson(3) is exactly the sum of the other two at every t.",
    ts, [series("K for Poisson(1)", [K(1, t) for t in ts], "aux"), series("K for Poisson(2)", [K(2, t) for t in ts], "aux"),
         series("K for the sum = Poisson(3)", [K(3, t) for t in ts])],
    at=3, xlab="t", ylab="K(t)",
    caption="At every t, the height of the top curve is the sum of the heights of the other two. The same sum on the MGF scale would be a product.")]
tm = grid(-2, 0.9, 58)
M = lambda t: 1 / (1 - t)
assert M(0) == 1 and M(0.9) < 10.001
VIS["s2"].append(chart("expo-mgf", "line", "The exponential's MGF exists only up to the rate",
    "Line chart of M(t) = 1/(1 − t), the MGF of an exponential with rate 1, for t from −2 to 0.9. It equals 1 at t = 0, falls towards 0 for negative t and climbs steeply towards t = 1, where it is no longer finite.",
    tm, [series("M(t) = 1/(1 − t)", [M(t) for t in tm])], at=5, xlab="t", ylab="M(t)", ymin=0, ymax=10.5, hline=[{"y": 1, "label": "M(0) = 1"}],
    caption="The curve blows up as t approaches the rate, 1. Only on an open interval around 0 do the derivatives at 0 give moments."))

# s6 blocks[2]: excess kurtosis kappa4/kappa2^2 for common laws
uni = F(1, 80) / F(1, 144) - 3
assert uni == F(-6, 5)
fams = [("Uniform", uni), ("Normal", F(0)), ("Poisson(2)", F(1, 2)), ("Laplace", F(3)), ("Exponential", F(6))]
assert F(kap[3], kap[1]**2) == 6 and F(24 - 3 * 4, 4) == 3 and F(2, 2**2) == F(1, 2)   # exponential; Laplace mu4 = 24b^4, var = 2b^2; Poisson lam/lam^2
VIS["s6"] = [chart("excess-kurt", "bar", "κ₄/κ₂²: the normal is the zero line",
    "Bar chart of the fourth cumulant divided by the variance squared for five laws: uniform −1.2, normal 0, Poisson with mean 2 0.5, Laplace 3 and exponential 6. Only the normal is exactly zero.",
    list(range(1, 6)), [series("κ₄/κ₂²", [v for _, v in fams])], at=2, xlabels=[n for n, _ in fams], xlab="distribution", ylab="κ₄ ÷ κ₂²",
    caption="For a normal, every cumulant above order 2 is zero, so this is 0. Flatter than normal is negative, heavier-tailed or more skewed is positive.")]

write("seed/lesson_pr4.json", VIS, "1.12",
      "visuals added (visuals_pr4.py): cumulants against central moments for the exponential, the additivity of Poisson cumulant functions, the exponential MGF up to its pole and the standardised fourth cumulant of five laws. Asserts kappa = 1, 1, 2, 6 and mu = 0, 1, 2, 9 with mu4 = kappa4 + 3 kappa2^2, K additivity, and the uniform value -6/5.")
