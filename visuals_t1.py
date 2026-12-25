#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t1 (sufficiency), seed/lesson_t1.json. Computes and asserts every plotted
number, then rebuilds `visuals` on the scenes named in VIS. Method: docs/VISUALS.md."""
import sys, itertools
from math import comb
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[7]: P(sequence) = p^7(1-p)^3 moves with p; P(sequence | T = 7) = 1/C(10,7) does not
ps = [r(0.02 * k, 2) for k in range(1, 50)]
seq = [p**7 * (1 - p)**3 for p in ps]
assert comb(10, 7) == 120
for p in (F(1, 10), F(1, 2), F(9, 10)):
    one = p**7 * (1 - p)**3
    assert one / (comb(10, 7) * one) == F(1, 120)        # every p cancels
i = max(range(len(ps)), key=lambda k: seq[k])
assert ps[i] == 0.7 and seq[i] < 1 / 120                 # peak at 7/10, below 1/120: one axis fits both
VIS["s1"] = [chart("count-cancels", "line", "Ten tosses, seven heads: what p changes, and what it cannot",
    "Two curves against p from 0 to 1. The probability of the observed sequence rises to a peak of about 0.0022 "
    "at p = 0.7 and falls to zero at both ends. The probability of the same sequence given seven heads is a flat "
    "line at 1/120, about 0.0083, for every p.",
    ps, [series("P(this sequence) = p⁷(1 − p)³", seq), series("P(this sequence | 7 heads) = 1/120", [F(1, 120)] * len(ps), "alt")],
    at=7, xlab="p, the chance of heads", ylab="probability", marks=[{"x": 0.7, "label": "p = 0.7"}], ymin=0, ymax=0.01,
    caption="The solid curve is the whole of what the sequence says about p, and it depends on the sequence only through "
            "the count. The dashed line is what is left once the count is known: flat, the same 1/120 at every p. A flat "
            "line is what 'carries no information about p' looks like.")]

# s5 blocks[1]: the definition animated over p. Four tosses, two heads, six arrangements.
arr = ["".join(a) for a in itertools.product("HT", repeat=4) if a.count("H") == 2]
assert arr == ["HHTT", "HTHT", "HTTH", "THHT", "THTH", "TTHH"] and len(arr) == comb(4, 2)
frames = []
for p in (F(1, 5), F(7, 20), F(1, 2), F(13, 20), F(4, 5)):
    each = p**2 * (1 - p)**2
    cond = each / (comb(4, 2) * each)
    assert cond == F(1, 6)                               # given T = 2, the same 1/6 at every p
    frames.append(frame("p = %s" % r(p, 2), [[each] * 6, [cond] * 6],
        "p = %s: each arrangement has probability %s on its own; given two heads, each has 1/6 ≈ %s, the same as "
        "at every other p." % (r(p, 2), r(each, 4), r(F(1, 6), 4))))
VIS["s5"] = [chart("definition-animated", "bar", "The definition, played over p: four tosses, two heads",
    "Bar chart of the six arrangements of two heads in four tosses. As p is animated from 0.2 to 0.8, the bars for "
    "the unconditional probability rise and fall, while the bars for the probability given two heads stay fixed at one sixth.",
    [1, 2, 3, 4, 5, 6], [series("P(arrangement)", frames[0]["series"][0]["y"]), series("P(arrangement | T = 2)", frames[0]["series"][1]["y"], "alt")],
    at=1, xlabels=arr, ymin=0, ymax=0.2, xlab="the six orders with T = 2", ylab="probability", frames=frames, ms=1300,
    caption="Press play. The P(arrangement) bars move with p; the P(arrangement | T = 2) bars never do. That is the "
            "definition of sufficiency in one picture: once T is known, the distribution of the rest of the sample has no p in it.")]

VIS["s2"] = [anatomy("coin-anatomy", "Where the data enter the coin's likelihood",
    "The formula f of x given p equals p to the power sum of x, times one minus p to the power n minus sum of x, times 1, "
    "with each piece labelled: the data enter only through the sum of x, and the factor 1 carries no p.",
    [("f(x | p)", "the whole sample's probability", "dim"), ("=", None, None), ("p^Σx", "data enter only as Σx", "ac"),
     ("·", None, None), ("(1 − p)^(n − Σx)", "again only Σx (n is fixed)", "ac"), ("·", None, None),
     ("1", "h(x): no p at all, safe to drop", "ok")], at=2,
    caption="Every piece that contains p touches the data only through Σx. That is the factorisation theorem before it "
            "has been stated, and it is why Σx is sufficient.")]

VIS["s5"].append(anatomy("theorem-anatomy", "The two conditions the theorem needs, one under each factor",
    "The factorisation f of x given theta equals g of T of x and theta, times h of x, with g labelled as touching the "
    "data only through T, and h labelled as free of theta.",
    [("f(x | θ)", "joint density of the sample", "dim"), ("=", None, None),
     ("g(T(x), θ)", "may hold θ, but sees the data only through T", "ac"), ("·", None, None),
     ("h(x)", "may hold the data any way it likes, but no θ", "ok")], at=2,
    caption="Check both labels in every answer. The common slip is a θ left inside h, or a raw xᵢ left inside g."))

VIS["s6"] = [compare("three-models", "One normal sample, three models, three different sufficient statistics",
    "Three columns comparing the sufficient statistic for a normal sample when sigma squared is known, when mu is known, "
    "and when both are unknown.",
    [("μ unknown, σ² known", "ac", ["The exponent's only μ-term is μΣxᵢ/σ²", "Σxᵢ² goes into h(x)", "Sufficient: Σxᵢ (or x̄)"]),
     ("μ known, σ² unknown", "och", ["σ² multiplies the whole of Σ(xᵢ − μ)²", "Nothing about the data can go into h", "Sufficient: Σ(xᵢ − μ)²"]),
     ("both unknown", "ok", ["σ² multiplies Σxᵢ² and μ multiplies Σxᵢ", "Both sums must be kept", "Sufficient: (Σxᵢ, Σxᵢ²), or (x̄, s²)"])],
    at=1, caption="Not one number in the sample changes from column to column. The family changes, and with it what counts as noise.")]

VIS["s9"] = [steps("ratio-method", "The ratio method, on the coin",
    "Four steps: form the ratio of the joint probabilities at two samples, cancel what has no p, ask when the remainder "
    "is free of p, and read the minimal sufficient statistic off that condition.",
    [("Form the ratio at two samples x and y of the same size", None, "f(x | p)/f(y | p) = p^Σx (1 − p)^(n − Σx) / [p^Σy (1 − p)^(n − Σy)]"),
     ("Collect the powers", None, "= [p/(1 − p)]^(Σx − Σy)"),
     ("Ask when it is free of p, for every p",
      "A positive number other than 1 raised to a non-zero power changes as p changes, so the exponent must vanish.",
      "free of p ⟺ Σx − Σy = 0 ⟺ Σx = Σy"),
     ("Read off the statistic", "The function of the data that must agree is the minimal sufficient statistic.", "T = Σxᵢ is minimal sufficient")],
    at=1, caption="The method hands you the statistic: whatever must match between x and y for θ to cancel is the answer."),
  compare("three-properties", "Sufficient, minimal, complete: three different questions",
    "Three columns: what sufficient, minimal sufficient and complete each mean, how each is checked, and an example that "
    "separates it from the others.",
    [("Sufficient", "ac", ["Given T, the sample's distribution has no θ", "Check: factorise f = g(T, θ) · h(x)", "(ΣXᵢ, X₁) is sufficient for the coin"]),
     ("Minimal sufficient", "ok", ["Sufficient, and a function of every other sufficient statistic",
                                   "Check: f(x | θ)/f(y | θ) free of θ ⟺ T(x) = T(y)", "(ΣXᵢ, X₁) is not; ΣXᵢ is"]),
     ("Complete", "och", ["No non-zero function of T has mean zero for every θ", "A separate property: minimal does not imply it",
                          "Uniform(θ, θ + 1): (min, max) is minimal, not complete"])],
    at=2, caption="The exam's multi-statement items test exactly these boundaries.")]

VIS["s1b"] = [compare("three-words", "Statistic, estimator, estimate: ten tosses, seven heads",
    "Three columns. A statistic is any quantity computed from the sample, such as 7 heads, 0.7 or the largest value. An estimator is a statistic chosen to guess a parameter, such as the proportion of heads for p. An estimate is its value for this sample, 0.7.",
    [("Statistic", "ac", ["Any quantity computed from the sample", "Uses no unknown parameter", "ΣXᵢ, X̄ and the maximum all qualify"]),
     ("Estimator", "ok", ["A statistic chosen to guess a parameter", "A rule, fixed before the data arrive", "X̄ for p"]),
     ("Estimate", "och", ["The number the rule gives for this sample", "Known only after the data arrive", "7/10 = 0.7"])],
    at=1, caption="Read it from left to right. Every estimator is a statistic, but ΣXᵢ = 7 is a statistic that cannot be an estimate of p.")]

write("seed/lesson_t1.json", VIS, "4.11",
      "visuals added (visuals_t1.py) — a chart of p⁷(1 − p)³ against the flat 1/120 in s1, an animated bar chart of the "
      "definition over p in s5, two formula anatomies, two comparisons and a stepped ratio method. Every plotted value is "
      "computed in the script, which also asserts C(10,7) = 120, the exact cancellation to 1/120 at p = 0.1, 0.5, 0.9, the "
      "peak at p = 0.7, and the conditional 1/6 at each animated p.")
