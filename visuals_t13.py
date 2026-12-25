#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t13 (confidence intervals), seed/lesson_t13.json."""
import sys
from math import sqrt, log
from scipy.stats import chi2, t as tdist, beta
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s3 blocks[3]: the trap and its rearrangement
VIS["s3"] = [anatomy("trap-anatomy", "From the trap on the pivot to the interval for μ",
    "The pivot x bar minus mu over s over root n sits between minus t and plus t. Multiplying through and rearranging puts mu in the middle, between x bar minus t s over root n and x bar plus t s over root n.",
    [("x̄ − t·s/√n", "lower end: estimate minus margin", "ac"), ("<", None, None), ("μ", "the fixed unknown, now isolated", "ok"), ("<", None, None),
     ("x̄ + t·s/√n", "upper end: estimate plus margin", "ac"), ("= 1 − α", "probability over samples, before the data are drawn", "dim")], at=3,
    caption="The probability statement is about the two ends, which move from sample to sample. μ does not move.")]

VIS["s3"].append(compare("one-vs-two-sided", "Two-sided interval, upper bound and lower bound",
    "Three columns comparing a two-sided interval, which splits alpha between tails and uses the alpha over 2 point, with an upper bound, which is an interval minus infinity to U, and a lower bound, which is an interval L to infinity.",
    [("Two-sided", "ac", ["(L, U)", "Uses t(α/2, n−1)", "x̄ ± t(α/2) s/√n"]),
     ("Upper bound", "ok", ["(−∞, U): finite end on top", "Uses t(α, n−1)", "U = x̄ + t(α) s/√n"]),
     ("Lower bound", "och", ["(L, ∞): finite end below", "Uses t(α, n−1)", "L = x̄ − t(α) s/√n"])],
    at=4, caption="The name says which end is finite. An upper bound runs up to x̄ + …, not down."))

# s7 blocks[2]: the readings
VIS["s7"] = [compare("readings", "Four readings of '95% confidence', one of them right",
    "Two columns. The right reading is that about 95 percent of intervals built this way cover the parameter. The wrong readings are that 95 percent of the data lie in it, that 95 percent of sample means lie in it, and that there is a 95 percent chance this interval holds mu.",
    [("Right", "ok", ["The method covers μ in about 95% of repeated samples", "A statement about the procedure, over samples"]),
     ("Wrong", "bad", ["95% of the data lie in the interval", "95% of sample means lie in the interval", "There is a 95% chance μ is in this interval (μ is fixed; this interval is fixed)"])],
    at=2, caption="Whenever an option talks about this interval and a probability, it is wrong in this framework.")]

# s11 blocks[2]: uniform pivot, U = X(n)/theta, P(U <= u) = u^n
us = grid(0, 1, 50)
alpha = 0.05
fr = []
for n in (2, 5, 10, 20):
    u0 = alpha ** (1 / n)
    assert abs((1 - u0 ** n) - (1 - alpha)) < 1e-12           # P(U > alpha^(1/n)) = 1 - alpha
    fr.append(frame("n = %d" % n, [[u ** n for u in us]], "n = %d: the cut point α^(1/n) is %s. Above it lies probability 0.95." % (n, r(u0, 3)),
                    marks=[{"x": r(u0, 4), "label": "cut point %s" % r(u0, 3)}]))
VIS["s11"] = [chart("unif-pivot", "line", "The uniform pivot X₍ₙ₎/θ: its distribution function uⁿ, and the 5% cut",
    "Line chart of the distribution function u to the power n on 0 to 1, for n from 2 to 20. A mark at 0.05 to the power 1 over n, which rises towards 1 as n grows, cuts off 5 percent below it.",
    us, [series("P(U ≤ u) = uⁿ", fr[0]["series"][0]["y"])], at=2, xlab="u = X₍ₙ₎/θ", ylab="P(U ≤ u)", ymin=0, ymax=1,
    marks=fr[0]["marks"], hline=[{"y": 0.05, "label": "α = 0.05"}], frames=fr, ms=1400,
    caption="Press play. The curve uⁿ hugs the axis longer as n grows, so the cut α^(1/n) moves towards 1: X₍ₙ₎ is closer and closer to θ, and the interval (X₍ₙ₎, X₍ₙ₎/α^(1/n)) gets narrower.")]

# s11b blocks[2]: expected length of the variance interval, df = 9
df = 9; conf = 0.95
a1 = [0.0025 * k for k in range(1, 20)]                          # lower-tail mass 0.0025 .. 0.0475
lens = []
for t in a1:
    a = chi2.ppf(t, df); b = chi2.ppf(t + conf, df)
    assert abs(chi2.cdf(b, df) - chi2.cdf(a, df) - conf) < 1e-9
    lens.append(df * (1 / a - 1 / b))
k = min(range(len(a1)), key=lambda i: lens[i])
eq = a1.index(0.025) if 0.025 in a1 else min(range(len(a1)), key=lambda i: abs(a1[i] - 0.025))
assert k != eq and lens[k] < lens[eq]                             # equal tails are not the shortest
best = a1[k]
VIS["s11b"] = [chart("shortest-var", "line", "Expected length of a 95% variance interval, by how the 5% is split between the tails",
    "Line chart of expected length divided by sigma squared against the lower-tail probability from 0.0025 to 0.0475, for 9 degrees of freedom. The curve is lowest at about %s, not at the equal-tail split 0.025." % best,
    a1, [series("(n−1)(1/a − 1/b), df = 9", lens)], at=2, xlab="lower-tail probability (upper tail is 0.05 minus this)", ylab="expected length / σ²",
    marks=[{"x": 0.025, "label": "equal tails"}, {"x": best, "label": "shortest here", "style": "alt"}],
    caption="Every point on this curve has coverage exactly 0.95. Only the split changes, and with it the length. Equal tails (0.025) are not the minimum.")]

# s14 blocks[4]: zero successes in 30 trials
n = 30; z = 1.96
wald = (0.0, 0.0)
wil_hi = z * z / (n + z * z)
cp_hi = beta.ppf(0.975, 1, n)
assert abs(wil_hi - 0.1135) < 5e-4 and abs(cp_hi - (1 - 0.025 ** (1 / n))) < 1e-9 and 0.115 < cp_hi < 0.116
VIS["s14"] = [compare("zero-of-thirty", "Zero successes in thirty trials: what each interval for p reports",
    "Three columns. The Wald interval is the single point 0. The Wilson score interval runs from 0 to about 0.114. The Clopper-Pearson interval runs from 0 to about 0.116.",
    [("Wald", "bad", ["(0, 0): zero width", "Claims certainty that p = 0", "Standard error is 0 when p̂ = 0"]),
     ("Wilson score", "ok", ["(0, %s)" % r(wil_hi, 3), "Uses p, not p̂, in the standard error", "Behaves well at small counts"]),
     ("Clopper–Pearson", "ac", ["(0, %s)" % r(cp_hi, 3), "Exact: inverts the binomial test", "Conservative, never too short"])],
    at=4, caption="Thirty failures cannot show that p is exactly zero. Only the first interval says they can.")]

write("seed/lesson_t13.json", VIS, "1.12",
      "visuals added (visuals_t13.py) — the trap-and-rearrange anatomy, one- versus two-sided bounds, the readings of 95%, the uniform pivot played over n, the expected length of a variance interval over tail splits, and the intervals for zero of thirty. Asserts P(U > α^(1/n)) = 1 − α, coverage 0.95 at every split, equal tails not shortest, and the Wilson and Clopper–Pearson upper ends.")
