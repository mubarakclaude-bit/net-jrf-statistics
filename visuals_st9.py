#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t9 (renewal processes), seed/lesson_stochastic_t9.json. Method: docs/VISUALS.md."""
import sys
import numpy as np
from fractions import Fraction as F
from scipy import stats
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}
rng = np.random.default_rng(9)

# s4 body[1]: one realised path, with epochs marked; N(t) >= n iff S_n <= t
mu = 2.0; X = rng.exponential(mu, 8); S = np.cumsum(X); T = 12.0
Sn = [s for s in S if s <= T][:5]
for t in np.linspace(0, T, 241):
    Nt = int((S <= t).sum())
    assert all((Nt >= n) == (S[n - 1] <= t) for n in range(1, 9))
xs = [0.0]; ys = [0]
for k, e in enumerate(Sn, 1): xs += [e, e]; ys += [k - 1, k]
xs.append(T); ys.append(len(Sn))
VIS["s4"] = [chart("renewal-path", "line", "One realised renewal path: N(t) jumps at the epochs Sₙ",
    "A step function N(t) for t from 0 to 12 with gaps of mean 2 (one seeded simulation). It rises by one at each epoch S₁, S₂, … with unequal spacing, and it has risen by n exactly when Sₙ ≤ t.",
    None, [series("N(t)", ys, x=xs)], at=1, xlab="time t", ylab="N(t)",
    marks=[{"x": s, "label": "S%d" % (i + 1)} for i, s in enumerate(Sn)],
    caption="Reading the picture: at any time t, N(t) ≥ n exactly when the epoch Sₙ is at or to the left of t. Seeded simulation, for illustration.")]

# s7 blocks[1]: same mean gap, different law of N(t): fixed gap 2 versus exponential gap with mean 2, at t = 10
c, t = 2, 10
ks = list(range(0, 13))
det = [1.0 if k == t // c else 0.0 for k in ks]
poi = [stats.poisson.pmf(k, t / mu) for k in ks]
assert t // c == 5 and abs(sum(poi) - 1) < 5e-3 and abs(poi[5] - 0.1755) < 1e-3
VIS["s7"] = [chart("same-mean-different-law", "bar", "Same mean gap 2, different law of N(10)",
    "Bars for P(N(10) = k), k from 0 to 12. With fixed gaps of 2 (solid) all the probability is on k = 5. With exponential gaps of mean 2 (dashed) it spreads over 0 to 12, tallest at 4 and 5 at about 0.175.",
    ks, [series("fixed gaps, c = 2", det), series("exponential gaps, mean 2", poi, "alt")], at=2, xlab="k = number of renewals by t = 10", ylab="probability",
    caption="Both models renew five times on average by t = 10 (mean 5), and both have long-run rate 1/2. But the fixed-gap count is always 5, while the exponential-gap count is Poisson with mean 5.")]
assert sum(k * q for k, q in zip(ks, poi)) > 4.9

# s8 blocks[0]: m(t)/t -> 1/mu for gap 1 or 2 with probability 1/2 each (mu = 3/2, rate 2/3)
pr = {1: F(1, 2), 2: F(1, 2)}; mu_ = sum(x * p for x, p in pr.items()); assert mu_ == F(3, 2)
m = [F(0)]
for tt in range(1, 41): m.append(sum(p * (1 + m[tt - x]) for x, p in pr.items() if x <= tt))
tt = list(range(1, 41)); ratio = [m[i] / i for i in tt]
assert abs(float(ratio[-1]) - 2 / 3) < 0.02 and all(rr != F(2, 3) for rr in ratio[:10])
VIS["s8"] = [chart("elementary-renewal", "line", "m(t)/t approaches 1/μ but is not equal to it",
    "Line of the renewal function divided by t, for t from 1 to 40, when gaps are 1 or 2 hours with probability one half each. The values start at 0.5 and 0.75, bounce, and settle close to the dashed level 2/3 (mean gap 3/2).",
    tt, [series("m(t)/t", ratio, dots=True)], at=2, xlab="time t", ylab="expected renewals per unit time",
    hline=[{"y": 2 / 3, "label": "1/μ = 2/3"}],
    caption="Computed exactly from the renewal equation for integer t. At t = 40 the value is %.3f against 2/3 ≈ 0.667; the theorem is a limit, so it never claims equality at a finite t." % float(ratio[-1]))]
VIS["s8"][0]["alt"] = VIS["s8"][0]["alt"].replace("start at 0.5 and 0.75", "start at %.2f and %.2f" % (float(ratio[0]), float(ratio[1])))

# s10 body[1]: renewal-reward anatomy
VIS["s10"] = [anatomy("reward-anatomy", "Long-run reward per unit time: a ratio of two averages",
    "The formula long-run reward rate equals E of R over E of X, with the numerator labelled expected reward per cycle and the denominator expected cycle length.",
    [("long-run reward per unit time", "what we want", "dim"), ("=", None, None), ("E[R]", "average reward in one cycle", "ok"), ("/", None, None),
     ("E[X]", "average length of one cycle", "ac")], at=1,
    caption="The same shape as the renewal rate 1/E[X]: that is the case R = 1 (one renewal earned per cycle).")]
write("seed/lesson_stochastic_t9.json", VIS, "4.11", "visuals added: renewal path, same-mean different-law bars, m(t)/t convergence, reward anatomy; verified in visuals_st9.py")
