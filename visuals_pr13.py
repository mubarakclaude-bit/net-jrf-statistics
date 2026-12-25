#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t13 (sampling distributions, correlation), seed/lesson_pr13.json. Method: docs/VISUALS.md."""
import sys
from math import atanh, tanh, sqrt, cos, pi
import numpy as np
from scipy import stats
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s3 blocks[3]: critical r against n
crit = lambda n: stats.t.ppf(0.975, n - 2) / sqrt(n - 2 + stats.t.ppf(0.975, n - 2)**2)
for n, want in ((3, 0.997), (4, 0.950), (12, 0.576), (30, 0.361), (60, 0.254)):
    assert round(crit(n), 3) == want, (n, crit(n))
ns = list(range(3, 61))
VIS["s3"] = [chart("crit-r", "line", "How large r must be to be significant, by sample size",
    "Line chart of the 5% two-sided critical value of r against n from 3 to 60. It is 0.997 at n = 3, 0.950 at n = 4, 0.576 at n = 12, 0.361 at n = 30 and 0.254 at n = 60.",
    ns, [series("|r| needed at 5%", [crit(n) for n in ns])], at=3, xlab="n, the number of pairs", ylab="critical |r|", ymin=0, ymax=1,
    marks=[{"x": 12, "label": "n = 12: 0.576"}, {"x": 30, "label": "n = 30: 0.361"}],
    caption="The wall is steep at the left: with 3 or 4 pairs only a near-perfect correlation counts. By n = 30 a correlation of 0.36 is enough.")]

# s7: arctanh, steps, skewness before and after
rr = grid(-0.98, 0.98, 98)
assert round(atanh(0.6), 4) == 0.6931 and abs(tanh(atanh(0.6)) - 0.6) < 1e-12
rng = np.random.default_rng(20)
n, rho, N = 12, 0.9, 200000
x = rng.standard_normal((N, n))
y = rho * x + sqrt(1 - rho**2) * rng.standard_normal((N, n))
xc, yc = x - x.mean(1, keepdims=True), y - y.mean(1, keepdims=True)
rv = (xc * yc).sum(1) / np.sqrt((xc**2).sum(1) * (yc**2).sum(1))
zv = np.arctanh(rv)
sk_r, sk_z = stats.skew(rv), stats.skew(zv)
print("skew r %.3f  skew z %.3f" % (sk_r, sk_z))
assert -2.4 < sk_r < -1.8 and abs(sk_z) < 0.1
def hist(v):
    s = (v - v.mean()) / v.std()
    edges = np.linspace(-4, 4, 17)
    h, _ = np.histogram(s, bins=edges, density=True)
    return [(edges[i] + edges[i + 1]) / 2 for i in range(16)], list(h)
hx, hr = hist(rv); _, hz = hist(zv)
VIS["s7"] = [
  chart("arctanh", "line", "Fisher's z stretches the ends of (−1, 1)",
    "Line chart of z = arctanh(r) for r from −0.98 to 0.98. It is nearly straight near zero and climbs steeply near both ends. At r = 0.6 it gives z = 0.6931.",
    rr, [series("z = arctanh(r)", [atanh(v) for v in rr])], at=0, xlab="r", ylab="z", ymin=-2.5, ymax=2.5, marks=[{"x": 0.6, "label": "r = 0.6, z = 0.693"}],
    caption="Near zero the transformation barely changes anything. Near 1 it pulls r outwards without limit, which undoes the squashing against the wall."),
  chart("skew-removed", "bar", "r is piled against the wall at 1; z is nearly symmetric",
    "Bar chart of standardised histograms from 200,000 simulated samples of 12 pairs with true correlation 0.9. The histogram of r has a long tail to the left, with skewness about %s. The histogram of z is close to symmetric, with skewness about %s." % (r(sk_r, 1), r(sk_z, 2)),
    hx, [series("r (skewness %s)" % r(sk_r, 2), hr), series("z = arctanh r (skewness %s)" % r(sk_z, 2), hz, "alt")],
    at=1, xlab="standard deviations from the mean", ylab="density",
    caption="Simulated with a fixed seed, n = 12, ρ = 0.9. The r bars have a long left tail; the z bars are close to a bell."),
  steps("fisher-ci", "A confidence interval for ρ through z",
    "Four steps: transform r to z, build the interval on the z scale, transform the limits back with tanh, and note that the interval is not symmetric about r.",
    [("Transform the estimate", "Work where the distribution is nearly normal.", "z = arctanh(r) = ½ ln[(1 + r)/(1 − r)]"),
     ("Interval on the z scale", "The standard error is 1/√(n − 3), whatever ρ is.", "z ± 1.96/√(n − 3)"),
     ("Transform the limits back", "tanh is the inverse of arctanh.", "ρ_low = tanh(z − 1.96/√(n − 3)),  ρ_high = tanh(z + 1.96/√(n − 3))"),
     ("Do not centre it on r", "The back-transform is not linear, so the interval is longer on the side away from the wall.", None)],
    at=2, caption="Never add and subtract directly on r.")]

# s14 blocks[3]: flatness of the cosine
a1 = cos(0) - cos(0.5)
a2 = cos(pi / 2 - 0.25) - cos(pi / 2 + 0.25)
assert round(a1, 3) == 0.122 and round(a2, 3) == 0.495
th = grid(0, pi, 60)
VIS["s14"] = [chart("cos-flat", "line", "r = cos θ: a small angle spread is squashed near 1",
    "Line chart of cos θ for θ from 0 to π. It is flat near θ = 0 and steep near θ = π/2. A turn of 0.5 radians from 0 moves r by 0.122, but half a radian centred on π/2 moves it by 0.495.",
    th, [series("r = cos θ", [cos(t) for t in th])], at=3, xlab="θ, the angle between the two data vectors (radians)", ylab="r",
    marks=[{"x": 0, "label": "θ = 0: r = 1"}, {"x": r(pi / 2, 4), "label": "θ = π/2: r = 0"}],
    caption="The same spread of angle gives about four times the spread in r near π/2 as near 0 (0.495 against 0.122). "
            "When ρ is near 1 the angles are small, so r bunches below 1 and trails away: the skew.")]

write("seed/lesson_pr13.json", VIS, "1.12",
      "visuals added (visuals_pr13.py): the 5%% critical r by n, the arctanh curve, a seeded simulation of the skewness of r and z at n = 12, rho = 0.9, the interval steps and the flatness of the cosine. Asserts the critical values 0.997, 0.950, 0.576, 0.361, 0.254, z = 0.6931 at r = 0.6, skewness of r near -2.1 and of z near 0, and 0.122 against 0.495 for the cosine." .replace("%%", "%"))
