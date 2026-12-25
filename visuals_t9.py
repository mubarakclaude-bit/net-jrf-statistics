#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t9 (Neyman-Pearson, MLR, UMP tests), seed/lesson_t9.json."""
import sys, math
from fractions import Fraction as F
from math import comb
sys.path.insert(0, "tools")
from visuals_lib import *
from scipy.stats import norm

VIS = {}

# s3 blocks[1]: simple vs simple, normal mean, sigma = 3, n = 9 (standard error 1), mu0 = 0, mu1 = 2
se = 3 / math.sqrt(9); mu0, mu1 = 0.0, 2.0
assert se == 1.0
c = mu0 + norm.ppf(0.95) * se
alpha_chk = 1 - norm.cdf((c - mu0) / se); power = 1 - norm.cdf((c - mu1) / se)
assert abs(alpha_chk - 0.05) < 1e-12 and abs(power - 0.6388) < 5e-4
xs = grid(-3.5, 5.5, 60)
d0 = [norm.pdf(x, mu0, se) for x in xs]; d1 = [norm.pdf(x, mu1, se) for x in xs]
VIS["s3"] = [chart("np-region", "line", "The best test is a cut-off on the data axis: one-sided example, σ = 3, n = 9",
    "Two normal density curves for the sample mean, both with standard error 1: the solid curve under H0 centred at 0 and the dashed curve under H1 centred at 2. A vertical line at 1.645 marks the cut-off. The part of the solid curve beyond it is shaded and has area 0.05.",
    xs, [series("x̄ under H₀ (μ = 0)", d0), series("x̄ under H₁ (μ = 2)", d1, "alt")], at=1, xlab="x̄", ylab="density",
    shade={"from": r(c, 4), "to": 5.5, "series": 0, "label": "α = 0.05"}, marks=[{"x": r(c, 4), "label": "c = 1.645", "style": "aux"}],
    caption="Reject when x̄ is beyond c. Under H₁ that same region holds 0.639 of the dashed curve: the power. No other region of area 0.05 under H₀ catches more of the H₁ curve.")]

# s3 blocks[2]: the likelihood ratio is increasing in x-bar, so Lambda > k is x-bar > c
lam_x = lambda x: math.exp(mu1 * x - mu1 ** 2 / 2)     # f1 / f0 for x-bar with standard error 1
chk = norm.pdf(0.7, mu1, se) / norm.pdf(0.7, mu0, se)
assert abs(chk - lam_x(0.7)) < 1e-12
xr = grid(-1, 3.5, 45)
lr = [lam_x(x) for x in xr]
assert all(b > a for a, b in zip(lr, lr[1:]))
k = lam_x(c)
VIS["s3"].append(chart("np-ratio", "line", "Step 3 of the recipe: the likelihood ratio rises with x̄, so 'Λ > k' means 'x̄ > c'",
    "Line chart of the likelihood ratio of the normal with mean 2 to the normal with mean 0, against the sample mean from minus 1 to 3.5. The curve rises steadily. A horizontal line at k equal to 3.63 meets it at x-bar equal to 1.645.",
    xr, [series("Λ(x̄) = exp(2x̄ − 2)", lr)], at=2, xlab="x̄", ylab="Λ",
    hline=[{"y": r(k, 3), "label": "k = 3.63"}], marks=[{"x": r(c, 4), "label": "c = 1.645", "style": "aux"}],
    caption="Because Λ only ever goes up with x̄, the ratio test and the 'large x̄' test are the same test. Fixing c from α under H₀ fixes k at the same time."))
assert round(k, 2) == 3.63

# s3 blocks[4]: binomial sizes are a short list
n = 10
tail = lambda t: F(sum(comb(n, j) for j in range(t, n + 1)), 2 ** n)
ts = list(range(6, 11))
assert float(tail(9)) < 0.05 < float(tail(8)) and round(float(tail(9)), 4) == 0.0107 and round(float(tail(8)), 4) == 0.0547
gamma = (F(1, 20) - tail(9)) / F(comb(n, 8), 2 ** n)
assert round(float(gamma), 3) == 0.893 and tail(9) + gamma * F(comb(n, 8), 2 ** n) == F(1, 20)
VIS["s3"].append(chart("achievable-sizes", "bar", "Binomial(10, 0.5): the sizes a plain test can have",
    "Bar chart of the upper-tail probability P(T at least t) for t from 6 to 10. The bars for 9 and 10 are 0.0107 and 0.0010, below the dashed line at 0.05, and the bar for 8 is 0.0547, just above it. No bar sits at 0.05.",
    ts, [series("P(T ≥ t)", [tail(t) for t in ts])], at=4, xlabels=["T ≥ %d" % t for t in ts], xlab="rejection region", ylab="size",
    ymin=0, ymax=0.4, hline=[{"y": 0.05, "label": "α = 0.05"}],
    caption="Reject for T ≥ 9 and the size is 0.0107. Reject for T ≥ 8 and it is 0.0547. To get exactly 0.05, reject at T ≥ 9 and also at T = 8 with probability γ = 0.893."))

# s7 blocks[4]: power functions, n = 25, sigma = 10, mu0 = 50 (standard error 2)
mus = grid(40, 60, 40)
z1, z2 = norm.ppf(0.95), norm.ppf(0.975)
d = [(m - 50) / 2 for m in mus]
up = [1 - norm.cdf(z1 - x) for x in d]
lo = [norm.cdf(-z1 - x) for x in d]
two = [1 - norm.cdf(z2 - x) + norm.cdf(-z2 - x) for x in d]
i0 = mus.index(50.0)
assert all(abs(s[i0] - 0.05) < 1e-12 for s in (up, lo, two))
assert all(u < 0.05 for u, m in zip(up, mus) if m < 50) and all(l < 0.05 for l, m in zip(lo, mus) if m > 50)
assert all(t >= 0.05 - 1e-12 for t in two)
assert all(u > t for u, t, m in zip(up, two, mus) if m > 50) and all(l > t for l, t, m in zip(lo, two, mus) if m < 50)
VIS["s7"] = [chart("power-crossing", "line", "Power against μ for three level-0.05 tests of μ = 50 (σ = 10, n = 25)",
    "Line chart of power against the true mean from 40 to 60. All three curves pass through 0.05 at mu equal to 50. The solid curve, the upper one-sided test, is best on the right and drops below 0.05 on the left. The dashed curve, the lower one-sided test, is the mirror image. The dotted curve, the two-sided test, is lower than each of them on its own side but never falls below 0.05.",
    mus, [series("reject for x̄ large", up), series("reject for x̄ small", lo, "alt"), series("reject for |x̄ − 50| large", two, "aux")],
    at=4, xlab="true μ", ylab="power", ymin=0, ymax=1, hline=[{"y": 0.05, "label": "α"}], marks=[{"x": 50, "label": "μ₀"}],
    caption="Each one-sided test wins on its own side and loses badly on the other, where its power is below α. The two-sided test is second best on both sides. No curve is on top everywhere, so no UMP test exists.")]

# s7 blocks[6]: monotone versus non-monotone likelihood ratio
xc = grid(-3, 4, 56)
norm_lr = [x - 0.5 for x in xc]                       # N(theta, 1): ln f(x;1)/f(x;0) = x - 1/2
chk = math.log(norm.pdf(1.3, 1, 1) / norm.pdf(1.3, 0, 1)); assert abs(chk - (1.3 - 0.5)) < 1e-12
cau = lambda x: math.log((1 + x * x) / (1 + (x - 1) ** 2))
cau_lr = [cau(x) for x in xc]
top = (1 + math.sqrt(5)) / 2
assert cau(top) > cau(top - 0.1) and cau(top) > cau(top + 0.1)
assert cau(-0.618) < cau(-1.5) and cau(-0.618) < cau(0.5)      # falls then rises then falls: not monotone
assert round(cau(top), 3) == 0.962
VIS["s7"].append(chart("mlr-vs-cauchy", "line", "Log of f(x; 1)/f(x; 0): monotone for the normal, not for the Cauchy",
    "Line chart of the log likelihood ratio against x for the alternative 1 versus the null 0. The solid line for the normal with known variance is a straight rising line. The dashed curve for the Cauchy rises, peaks near x equal to 1.6 at about 0.96, then falls back, so it is not monotone.",
    xc, [series("normal: x − ½", norm_lr), series("Cauchy", cau_lr, "alt")], at=6, xlab="x", ylab="log likelihood ratio", ymin=-4, ymax=4,
    caption="For the normal, 'ratio large' always means 'x large'. For the Cauchy, a very large x looks no more like θ = 1 than a typical one, so the region that is best against θ = 1 is not the one best against θ = 5. That is why MLR matters."))

write("seed/lesson_t9.json", VIS, "1.11",
      "visuals added (visuals_t9.py) — the Neyman–Pearson region with α shaded (σ = 3, n = 9, 0 versus 2), the likelihood ratio rising with x̄, the Binomial(10, 0.5) sizes, three power functions crossing (σ = 10, n = 25, μ₀ = 50), and the log ratio for the normal against the Cauchy. Asserts c = 1.645 gives α = 0.05 and power 0.639, Λ increasing with k = 3.63, sizes 0.0107 and 0.0547 with γ = 0.893, every power curve equal to 0.05 at μ₀ and each one-sided test below α on the wrong side, the two-sided test never below α, and the Cauchy ratio not monotone.")
