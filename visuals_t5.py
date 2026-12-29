#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t5 (moments, minimum chi-square, least squares), seed/lesson_t5.json."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

VIS["s3"] = [compare("mme-promises", "What the method of moments guarantees, and what it does not",
    "Two columns: the method of moments guarantees consistency and asymptotic normality, but not unbiasedness, efficiency, uniqueness or an answer inside the parameter space.",
    [("Guaranteed", "ok", ["Consistent: sample moments converge, and θ̃ is a continuous function of them", "Asymptotically normal: large-sample intervals exist"]),
     ("Not guaranteed", "bad", ["Unbiased (σ̃² and the exponential rate are both biased)", "Efficient: only k moments are used", "Unique: other moments give other estimators", "Inside the parameter space (section 9)"])],
    at=6, caption="Use the method to get an estimator. Then ask the four questions in the right column before calling it good.")]

VIS["s7"] = [anatomy("chisq-anatomy", "The minimum chi-square criterion, piece by piece",
    "The formula chi-square of theta equals the sum over cells of observed minus n times p of theta, squared, divided by n times p of theta, with each piece labelled.",
    [("χ²(θ)", "the distance to minimise over θ", "dim"), ("=", None, None), ("Σᵢ", "over the k cells", "dim"),
     ("(Oᵢ − n pᵢ(θ))²", "gap between observed and fitted count", "ac"), ("/", None, None),
     ("n pᵢ(θ)", "fitted count; θ sits here too", "och")], at=1,
    caption="θ sits in both the numerator and the denominator. The modified criterion puts Oᵢ in the denominator, so θ stays only in the numerator.")]

# s7 blocks[5]: least squares line on a small data set
xs = [1, 2, 3, 4, 5]; ys = [2, 4, 5, 4, 5]
n = len(xs); xb = F(sum(xs), n); yb = F(sum(ys), n)
sxy = sum((x - xb) * (y - yb) for x, y in zip(xs, ys)); sxx = sum((x - xb) ** 2 for x in xs)
b1 = sxy / sxx; b0 = yb - b1 * xb
assert (sxx, sxy, b1, b0) == (10, 6, F(3, 5), F(11, 5))
res = [y - b0 - b1 * x for x, y in zip(xs, ys)]
assert sum(res) == 0 and sum(x * e for x, e in zip(xs, res)) == 0      # residuals orthogonal to 1 and x
VIS["s7"].append(chart("ls-line", "scatter", "Least squares on five points: the line that makes the squared gaps smallest",
    "Scatter of five points (1,2), (2,4), (3,5), (4,4), (5,5) with the fitted line y equals 2.2 plus 0.6 x. The residuals sum to zero.",
    xs, [series("data", ys), series("fit: 2.2 + 0.6x", [b0 + b1 * x for x in xs], "alt")], at=5, xlab="x", ylab="y",
    caption="S_xy = 6 and S_xx = 10 give slope 0.6, and the line passes through (x̄, ȳ) = (3, 4). The five gaps from the line add to zero, as they must when there is an intercept."))

VIS["s7"].append(compare("pearson-vs-modified", "Two chi-square criteria, one denominator apart",
    "Two columns comparing the minimum chi-square, with the fitted count in the denominator, and the modified version, with the observed count in the denominator.",
    [("Minimum chi-square", "ac", ["Denominator n pᵢ(θ)", "θ in numerator and denominator", "Harder to minimise by hand"]),
     ("Modified", "ok", ["Denominator Oᵢ", "θ only in the numerator", "Solvable by hand", "Same large-n behaviour: both BAN"])],
    at=2, caption="Both are asymptotically equivalent to the MLE for multinomial data. They differ only at finite n."))

# s11b blocks[2]: X rows (1, 1)
null = (1, -1)
dot = lambda a, b: sum(p * q for p, q in zip(a, b))
assert dot((1, 1), null) == 0 and dot((1, 0), null) == 1 and dot((0, 1), null) == -1
VIS["s11b"] = [compare("estimable", "Every row of X is (1, 1): what the data can and cannot pin down",
    "Two columns. β₁ + β₂ is estimable, because (1,1) is orthogonal to the vector (1,−1) that X sends to zero. β₁ alone and β₂ alone are not, because their dot products with it are 1 and −1.",
    [("Estimable: β₁ + β₂", "ok", ["c′ = (1, 1) is a row of X", "c′v = 1 − 1 = 0 for v = (1, −1), which X sends to zero", "Every fitted mean equals this sum"]),
     ("Not estimable: β₁ or β₂ alone", "bad", ["c′ = (1, 0) gives c′v = 1, not 0", "c′ = (0, 1) gives c′v = −1, not 0", "Add 1 to β₁ and take 1 from β₂: same fit"])],
    at=2, caption="Move along v = (1, −1) and no fitted mean changes. Only combinations that ignore that direction are identified.")]

# s11c blocks[2], [3]: variances of mean and 75th percentile, U(theta-1, theta+1)
ns = [10, 20, 40, 80, 160]
vmean = [F(1, 3 * n) for n in ns]
f75 = F(1, 2); vq = [F(3, 16) / f75 ** 2 / n for n in ns]
assert F(3, 16) / f75 ** 2 == F(3, 4)                  # p(1-p)/f^2 = (3/16)/(1/4)
assert all(q / m == F(9, 4) for q, m in zip(vq, vmean))
VIS["s11c"] = [chart("mean-vs-quantile", "line", "Two consistent estimators of θ: asymptotic variance against n",
    "Line chart of asymptotic variance against n. The sample 75th percentile, minus one half, sits above the sample mean at every n, by a constant factor of 9 over 4. Both fall as n grows.",
    ns, [series("sample mean: 1/(3n)", vmean), series("sample 75th percentile − ½: 3/(4n)", vq, "alt")], at=3, xlab="n", ylab="asymptotic variance",
    caption="Both curves go to zero, so both estimators are consistent. The quantile estimator's curve is 9/4 times higher everywhere, so it needs 2.25 times the data for the same precision.")]

write("seed/lesson_t5.json", VIS, "1.23",
      "visuals added (visuals_t5.py) — what the method of moments does and does not guarantee, the chi-square criterion anatomy and the modified version, a least-squares fit, an estimability comparison and the mean-versus-quantile variance chart. Asserts S_xx = 10, S_xy = 6, the fit 2.2 + 0.6x, residuals orthogonal to 1 and x, c′v = 0 for (1,1) and not for (1,0), and the 9/4 variance ratio.")
