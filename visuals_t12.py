#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t12 (size and power), seed/lesson_t12.json."""
import sys
from math import comb, sqrt
from fractions import Fraction as F
from scipy.stats import norm
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s3 blocks[3]: five tosses, reject when X > 3: the same event under two values of p
pmf = lambda p, k: comb(5, k) * p ** k * (1 - p) ** (5 - k)
h, t4 = F(1, 2), F(3, 4)
size = pmf(h, 4) + pmf(h, 5); power = pmf(t4, 4) + pmf(t4, 5)
assert size == F(6, 32) and power == F(648, 1024) and round(float(power), 4) == 0.6328
xs = list(range(6))
VIS["s3"] = [chart("size-vs-power", "bar", "One rejection region, two parameter values: five tosses, reject when X > 3",
    "Bar chart of the number of heads from 0 to 5 under p = 1/2 and under p = 3/4. The region X of 4 or 5 holds 0.1875 of the first distribution, the size, and 0.6328 of the second, the power.",
    xs, [series("under H₀: p = ½", [pmf(h, k) for k in xs]), series("under H₁: p = ¾", [pmf(t4, k) for k in xs], "alt")], at=3,
    xlabels=["0", "1", "2", "3", "4 (reject)", "5 (reject)"], xlab="heads in 5 tosses", ylab="probability", ymin=0, ymax=0.5,
    caption="The same event, X = 4 or 5, under two parameters. Add the last two ½-bars for the size, 0.1875. Add the last two ¾-bars for the power, 0.6328. Mixing the two up is the common slip."),
  compare("beta-conventions", "Two conventions for β",
    "Two columns. In many Indian textbooks beta is the Type II error probability and power is 1 minus beta. In Casella and Berger, beta of theta is the power function itself.",
    [("β = Type II error", "ac", ["Power = 1 − β", "Common in Indian textbooks", "Check: power at the H₀ value is α"]),
     ("β(θ) = power function", "och", ["Power = β(θ)", "Casella and Berger", "Type II error = 1 − β(θ)"])],
    at=2, caption="Define your symbol in the first line of the answer, or write 'power' and 'Type II error' in words.")]

# s7 blocks[2]: composite null, sup at the boundary
mu0, sg, n, a = 100, 5, 25, 0.05
z = norm.ppf(1 - a)
mus = grid(90, 110, 40)
pw = [1 - norm.cdf(z - (m - mu0) * sqrt(n) / sg) for m in mus]
assert all(pw[i] <= pw[i + 1] for i in range(len(pw) - 1)) and abs(pw[mus.index(100.0)] - a) < 1e-12
assert max(pw[i] for i in range(len(mus)) if mus[i] <= mu0) == pw[mus.index(100.0)] and pw[mus.index(95.0)] < 1e-6
VIS["s7"] = [chart("sup-at-boundary", "line", "H₀: μ ≤ 100: the false-alarm rate is largest at the boundary",
    "Power curve of the one-sided z test with sigma 5 and n 25, against the true mean from 90 to 110. The region mu at most 100, H₀, is shaded. The curve climbs to its highest point in the shaded region, 0.05, exactly at 100.",
    mus, [series("π(μ)", pw)], at=2, xlab="true mean μ", ylab="probability of rejecting", ymin=0, ymax=1,
    shade={"from": 90, "to": 100, "series": 0, "label": "H₀: μ ≤ 100"}, hline=[{"y": 0.05, "label": "α = 0.05"}], marks=[{"x": 100, "label": "boundary"}],
    caption="Inside H₀ the rejection probability climbs towards 100 and tops out at 0.05 there. Computing the size at 95 would give almost 0, and understate the test's false-alarm rate.")]

# s11 blocks[2] and [4]
mus2 = grid(5, 15, 40)
m0, s0, n0 = 10, 4, 16
se = s0 / sqrt(n0)
za, zh = norm.ppf(0.95), norm.ppf(0.975)
one = [1 - norm.cdf(za - (m - m0) / se) for m in mus2]
two = [1 - norm.cdf(zh - (m - m0) / se) + norm.cdf(-zh - (m - m0) / se) for m in mus2]
assert abs(one[mus2.index(10.0)] - 0.05) < 1e-12 and abs(two[mus2.index(10.0)] - 0.05) < 1e-12 and min(two) >= 0.05 - 1e-12
VIS["s11"] = [chart("power-shapes", "line", "Two power-curve shapes: one-sided climbs, two-sided is a valley (σ = 4, n = 16, μ₀ = 10)",
    "Two power curves against the true mean from 5 to 15. The one-sided curve rises from near 0 through 0.05 at 10 to near 1. The two-sided curve has its minimum 0.05 at 10 and rises in both directions.",
    mus2, [series("one-sided, H₁: μ > 10", one), series("two-sided, H₁: μ ≠ 10", two, "alt")], at=2, xlab="true mean μ", ylab="power", ymin=0, ymax=1,
    hline=[{"y": 0.05, "label": "α = 0.05"}], marks=[{"x": 10, "label": "μ₀"}],
    caption="Both pass through 0.05 at μ₀. The one-sided curve is below 0.05 on the left; the two-sided one never goes below it.")]

# power needs sqrt(n): the smallest detectable gap at 80% power, sigma = 10, alpha = 0.05
ns = [4, 16, 36, 64, 100]
need = [(norm.ppf(0.95) + norm.ppf(0.80)) * 10 / sqrt(m) for m in ns]
assert abs(need[0] / need[1] - 2) < 1e-12 and abs(need[1] / need[3] - 2) < 1e-12 and abs(need[2] / need[4] - 10 / 6) < 1e-12
VIS["s11"].append(chart("sqrt-n", "line", "Smallest gap detected with 80% power against n (σ = 10, α = 0.05, one-sided)",
    "Line chart of the smallest gap detected with 80 percent power against n at 4, 16, 36, 64 and 100. It falls from 12.4 at n = 4 to 6.2 at n = 16 and 3.1 at n = 64: each fourfold increase in n halves it.",
    ns, [series("gap = (z_α + z_β)σ/√n", need)], at=4, xlab="n", ylab="gap detectable at 80% power", ymin=0,
    caption="From 4 to 16 to 64, n goes up fourfold each time and the gap halves each time: 12.4, 6.2, 3.1. To halve the gap you need four times the data."))
assert [round(x, 1) for x in need[:2]] == [12.4, 6.2] and round(need[3], 1) == 3.1

# s14 blocks[1..3]: the randomised test sits on the line between the achievable (size, power) points
pw_ge = lambda p, k: sum(pmf(p, j) for j in range(k, 6))
pts = [(F(0), F(0))] + [(pw_ge(h, k), pw_ge(t4, k)) for k in (5, 4, 3, 2, 1, 0)]
gam = (F(5, 100) - F(1, 32)) / F(5, 32)
assert gam == F(3, 25) and float(gam) == 0.12
rp = pw_ge(t4, 5) + gam * pmf(t4, 4)
assert round(float(rp), 4) == 0.2848 and pts[1] == (F(1, 32), F(243, 1024)) and pts[2] == (F(6, 32), F(648, 1024))
assert rp == pts[1][1] + (F(5, 100) - pts[1][0]) * (pts[2][1] - pts[1][1]) / (pts[2][0] - pts[1][0])     # on the straight line
xs2 = [p[0] for p in pts[:5]] + [F(5, 100)]
order = sorted(set(xs2))
ys2 = []
for xv in order:
    ys2.append(next(p[1] for p in pts if p[0] == xv) if any(p[0] == xv for p in pts) else rp)
VIS["s14"] = [chart("randomised-power", "line", "Power against size for five tosses: the straight lines between non-randomised tests are reachable by randomising",
    "Line chart of power against size, rising through the points (0.031, 0.237), (0.1875, 0.633) and (0.5, 0.897). Randomising at size 0.05 lands on the straight line between the first two points at power 0.2848.",
    order, [series("best power at each size", ys2)], at=3, xlab="size α", ylab="power at p = ¾", ymin=0, ymax=1,
    marks=[{"x": 0.05, "label": "size 0.05, power 0.2848"}],
    caption="Without randomising, only the corner points are available. Randomising on the boundary joins them with straight lines, so size 0.05 gets power 0.2848, on the line, between 0.2373 and 0.6328.")]

write("seed/lesson_t12.json", VIS, "1.10",
      "visuals added (visuals_t12.py) — one rejection region under two parameter values, the two β conventions, a composite null with its supremum at the boundary, one-sided and two-sided power shapes, the fourfold-n-halves-the-gap line, and the randomised power on the size-power line. Asserts size 6/32, power 648/1024, γ = 0.12, randomised power 0.2848 on the straight line, power 0.05 at the boundary and the 12.4, 6.2, 3.1 gaps.")
