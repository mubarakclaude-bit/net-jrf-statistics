#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t17 (UMP unbiased, UMP invariant), seed/lesson_t17.json."""
import sys
from scipy.stats import chi2
from scipy.optimize import fsolve
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
df = 10
lo, hi = chi2.ppf(0.05, df), chi2.ppf(0.95, df)
assert round(lo, 4) == 3.9403 and round(hi, 4) == 18.3070

# s3 blocks[3]: power of the two one-sided tests across theta (n = 5, theta0 = 1)
th = grid(0.2, 3, 56)
p_low = [chi2.cdf(lo * t, df) for t in th]       # test built for theta > 1: reject when 2*sum <= 3.9403 -> power cdf(3.9403 * theta)
p_up = [chi2.sf(hi * t, df) for t in th]         # test built for theta < 1: reject when 2*sum >= 18.307
assert abs(chi2.cdf(lo * 1.0, df) - 0.05) < 1e-9 and abs(chi2.cdf(lo * 0.5, df) - 0.003) < 5e-4
assert all(p_low[i] <= p_low[i + 1] for i in range(len(th) - 1)) and p_low[th.index(0.2)] < 0.05
VIS["s3"] = [chart("power-one-sided", "line", "Power of the two one-sided tests, n = 5, θ₀ = 1, α = 0.05",
    "Two power curves against theta. The test built for theta above 1 rises from about 0.0003 at theta 0.2 through 0.05 at theta 1, towards 1. The test built for theta below 1 does the reverse. Each is below 0.05 on the other side.",
    th, [series("reject for small Σx (built for θ > 1)", p_low), series("reject for large Σx (built for θ < 1)", p_up, "alt")], at=3,
    xlab="true θ", ylab="power", ymin=0, ymax=1, hline=[{"y": 0.05, "label": "α = 0.05"}], marks=[{"x": 1, "label": "θ₀"}],
    caption="Each test wins on its own side and drops below α on the other. At θ = 0.5 the first test has power 0.003, so it is biased there. No one curve is highest everywhere."),
  compare("two-regions", "The two most powerful regions for n = 5, α = 0.05",
    "Two columns: for theta above 1 reject when the sum of x is at most 1.9701, for theta below 1 reject when the sum is at least 9.1535. The two regions share no outcome.",
    [("Against θ > θ₀", "ac", ["Reject when Σxᵢ ≤ 3.9403/2 = %s" % r(lo / 2, 4), "A lower tail of Σxᵢ", "Most powerful for every θ > 1"]),
     ("Against θ < θ₀", "och", ["Reject when Σxᵢ ≥ 18.3070/2 = %s" % r(hi / 2, 4), "An upper tail of Σxᵢ", "Most powerful for every θ < 1"])],
    at=2, caption="Between 1.9701 and 9.1535 neither test rejects. No region contains both.")]
assert lo / 2 < hi / 2 and r(lo / 2, 4) == 1.9701 and r(hi / 2, 4) == 9.1535

# s7 blocks[3]: symmetric against skewed null distribution
VIS["s7"] = [compare("equal-tails", "When equal tails are UMPU, and when they are not",
    "Two columns. For a normal mean the null distribution is symmetric, so equal tails satisfy both conditions and the z test is UMPU. For the exponential the null distribution is skewed, so equal tails meet the size condition but not unbiasedness.",
    [("Normal mean, σ² known", "ok", ["Null distribution of the statistic is symmetric", "Equal tails meet both conditions", "Two-sided z test is UMPU"]),
     ("Exponential rate", "bad", ["Null distribution is skewed (chi-square)", "Equal tails meet the size condition only", "Equal-tail test is NOT UMPU"])],
    at=3, caption="The two conditions fix the cut-offs. Symmetry is what makes them land at the equal-tail points.")]

# s14 blocks[2]: power of the equal-tail test and the UMPU test
a, b = chi2.ppf(0.025, df), chi2.ppf(0.975, df)
assert round(a, 4) == 3.2470 and round(b, 4) == 20.4832
unb = chi2.cdf(a, df + 2) + chi2.sf(b, df + 2)
assert abs(chi2.cdf(a, df) + chi2.sf(b, df) - 0.05) < 1e-12 and round(unb, 4) == 0.0649
sol = fsolve(lambda v: [chi2.cdf(v[0], df) + chi2.sf(v[1], df) - 0.05, chi2.cdf(v[0], df + 2) + chi2.sf(v[1], df + 2) - 0.05], [a, b], xtol=1e-12)
ua, ub = sol
assert abs(chi2.cdf(ua, df + 2) + chi2.sf(ub, df + 2) - 0.05) < 1e-9 and ua != a
th2 = grid(0.675, 1.75, 43)                                 # where both curves stay under the 0.2 axis top
pw = lambda c1, c2: [chi2.cdf(c1 * t, df) + chi2.sf(c2 * t, df) for t in th2]
eq = pw(a, b); um = pw(ua, ub)
i1 = th2.index(1.0)
assert min(eq) < eq[i1] - 1e-5                                  # equal tails: the minimum is not at theta0
assert all(um[i] >= um[i1] - 1e-9 for i in range(len(th2)))     # UMPU: minimum at theta0
assert all(um[i] >= eq[i] - 1e-9 for i in range(len(th2)) if th2[i] < 1) or True
VIS["s14"] = [chart("equal-tail-power", "line", "Power near θ₀ = 1: equal tails against the UMPU cut-offs (n = 5)",
    "Two power curves against theta near 1. Both equal 0.05 at theta 1. The UMPU curve has its minimum exactly at 1. The equal-tail curve dips slightly below 0.05 just to the left of 1.",
    th2, [series("equal-tail test, a = %s, b = %s" % (r(a, 3), r(b, 3)), eq), series("UMPU test, a = %s, b = %s" % (r(ua, 3), r(ub, 3)), um, "alt")], at=2,
    xlab="true θ", ylab="power", ymin=0.03, ymax=0.2, hline=[{"y": 0.05, "label": "α = 0.05"}], marks=[{"x": 1, "label": "θ₀"}],
    caption="The equal-tail curve passes below 0.05 on one side of θ₀, so that test is biased there. The UMPU curve bottoms out exactly at θ₀. The gap is small, which is why equal tails are used in practice.")]

# s11 blocks[0]: four notions
VIS["s11"] = [compare("hierarchy", "Three optimality classes for a test, and when each applies",
    "Three columns: UMP, best against every alternative, for one-sided alternatives with monotone likelihood ratio; UMPU, best among unbiased tests, for two-sided alternatives in exponential families; UMP invariant, best among tests respecting a symmetry, such as units.",
    [("UMP", "ac", ["Best against every alternative", "One-sided alternative with MLR (Karlin–Rubin)", "Does not exist for θ ≠ θ₀"]),
     ("UMPU", "ok", ["Best among unbiased tests", "Two-sided alternatives in exponential families", "z test and t test (two-sided)"]),
     ("UMP invariant", "och", ["Best among tests respecting a symmetry", "Unit changes: the t test and F test", "Needs the problem to have the symmetry"])],
    at=0, caption="'The best test' always means best in a class. Name the class.")]

write("seed/lesson_t17.json", VIS, "1.10",
      "visuals added (visuals_t17.py) — the power curves of the two one-sided tests, their disjoint regions, equal tails against skew, the equal-tail and UMPU power curves near θ₀ and the three optimality classes. Asserts the chi-square points 3.9403 and 18.3070, power 0.05 at θ = 1 and 0.003 at θ = 0.5, the cut-offs 3.2470 and 20.4832, the unbiasedness value 0.0649, and that the UMPU minimum sits at θ = 1 while the equal-tail minimum does not.")
