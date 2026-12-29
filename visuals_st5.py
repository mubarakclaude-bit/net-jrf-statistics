#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t5 (Poisson process), seed/lesson_stochastic_t5.json. Method: docs/VISUALS.md."""
import sys
import numpy as np
from math import exp, factorial
from scipy import stats
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}
rng = np.random.default_rng(5)

# s1 body[2]: sample counting paths, rate 2 on [0, 6]
lam, T = 2.0, 6.0
def path(rng):
    t = np.cumsum(rng.exponential(1 / lam, 40)); t = t[t < T]
    xs = [0.0]; ys = [0]
    for k, e in enumerate(t, 1): xs += [e, e]; ys += [k - 1, k]
    xs.append(T); ys.append(len(t)); return xs, ys
p1, p2 = path(rng), path(rng)
VIS["s1"] = [chart("poisson-paths", "line", "Two possible histories of calls at rate 2 per hour",
    "Step functions of the count N(t) for t from 0 to 6. Two simulated paths (solid and dashed) climb in jumps of one with uneven gaps, around the dotted straight line 2t.",
    None, [series("path 1", p1[1], x=p1[0]), series("path 2", p2[1], "alt", x=p2[0]), series("mean count 2t", [0, lam * T], "aux", x=[0, T])], at=2,
    xlab="time t (hours)", ylab="N(t) = calls so far",
    caption="Simulated with a fixed seed; only an illustration. Each path jumps by one at an arrival, with a mix of short and long gaps, and stays near the dotted mean line 2t without ever being regular.")]

# s4 blocks[0]: pmf of N(t) over t, mean = variance = lam t
ks = list(range(0, 21)); fr = []
for t in (0.5, 1, 2, 4):
    m = lam * t; pm = [stats.poisson.pmf(k, m) for k in ks]
    big = range(200); assert abs(sum(k * stats.poisson.pmf(k, m) for k in big) - m) < 1e-9 and abs(sum((k - m) ** 2 * stats.poisson.pmf(k, m) for k in big) - m) < 1e-9
    fr.append(frame("t = %g" % t, [pm], "Rate 2, t = %g: N(t) is Poisson with mean %g and variance %g, equal." % (t, m, m), marks=[{"x": m, "label": "mean = variance = %g" % m}]))
assert max(fr[0]["series"][0]["y"]) < 0.4
VIS["s4"] = [chart("pmf-over-t", "bar", "How the count distribution grows with t (rate 2)",
    "Bars of P(N(t) = k) for k from 0 to 20, in four frames t = 0.5, 1, 2 and 4. The bars centre on 2t and spread out, with mean and variance both equal to 2t.",
    ks, [series("P(N(t) = k)", fr[0]["series"][0]["y"])], at=0, xlab="k", ylab="probability", ymin=0, ymax=0.4, frames=fr, ms=1400,
    caption="Press play. The centre moves right as λt grows and the spread grows with it; for a Poisson count the mean and the variance are always the same number.")]

# s6 blocks[1]: exponential density, mean 1/lambda
ts = grid(0, 4, 60)
VIS["s6"] = [chart("exp-density", "line", "Gap density λe^(−λt) for two rates", 
    "Two decreasing curves of the exponential density against t from 0 to 4. Rate 1 (solid) starts at 1 with mean 1; rate 2 (dashed) starts at 2 with mean 0.5. Both are highest at t = 0.",
    ts, [series("λ = 1", [np.exp(-t) for t in ts]), series("λ = 2", [2 * np.exp(-2 * t) for t in ts], "alt")], at=1,
    xlab="gap t", ylab="density", marks=[{"x": 1, "label": "mean 1/λ = 1"}, {"x": 0.5, "label": "mean 0.5", "style": "alt"}],
    caption="Short gaps are the most likely, yet the tail is long. A bigger rate gives a taller start and a smaller mean 1/λ.")]
VIS["s6"][0]["title"] = "Gap density λ·exp(−λt) for two rates"

# s8 blocks[1] and blocks[3]
lam = 2.0; ts = grid(0, 5, 60); fr = []
for k in (1, 2, 3, 5):
    fr.append(frame("k = %d" % k, [stats.gamma.pdf(ts, k, scale=1 / lam)],
        "k = %d: mean k/λ = %g, variance k/λ² = %g." % (k, k / lam, k / lam ** 2), marks=[{"x": k / lam, "label": "mean %g" % (k / lam)}]))
assert max(max(f["series"][0]["y"]) for f in fr) < 2.01
t4 = grid(0, 6, 60); k, l = 4, 1.5
sf = [stats.gamma.sf(t, k, scale=1 / l) for t in t4]; cdfsum = [stats.poisson.cdf(k - 1, l * t) for t in t4]
assert max(abs(a - b) for a, b in zip(sf, cdfsum)) < 1e-9
VIS["s8"] = [chart("erlang-anim", "area", "Waiting for the kth event: the density as k grows (rate 2)",
    "Density of the time to the kth event, rate 2, for k = 1, 2, 3, 5. The curve starts as a falling exponential for k = 1 and becomes a hump moving right, with peak position near k/2 and growing spread.",
    ts, [series("density of Tₖ", fr[0]["series"][0]["y"])], at=1, xlab="time t", ylab="density", ymin=0, ymax=2.05, xmax=5, frames=fr, ms=1400,
    caption="Press play. Tₖ is a sum of k independent gaps, so its mean k/λ and variance k/λ² both grow with k; the standard deviation √k/λ grows more slowly than the mean, and the hump becomes relatively narrower."),
    chart("count-identity", "line", "Same number, two routes: P(T₄ > t) and P(N(t) ≤ 3), rate 1.5",
    "Two curves against t from 0 to 6 that lie exactly on top of each other: the Gamma tail probability of the fourth event (solid) and the Poisson probability of at most three events (dashed). Both fall from 1 to nearly 0.",
    t4, [series("P(T₄ > t), Gamma tail", sf), series("P(N(t) ≤ 3), Poisson", cdfsum, "alt")], at=3, xlab="t", ylab="probability",
    caption="The curves coincide (checked to 1e-9): the fourth event has not happened by t exactly when at most three events have.")]
write("seed/lesson_stochastic_t5.json", VIS, "4.12", "visuals added: counting paths, pmf over t, exponential density, Erlang animation, count identity; verified in visuals_st5.py")
