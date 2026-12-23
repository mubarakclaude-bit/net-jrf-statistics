#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t1 (Horvitz-Thompson), seed/lesson_sampling_t1.json. Method: docs/VISUALS.md."""
import sys, itertools
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
# s1 body[1]: unequal chances. Poisson sampling, pi = (0.8, 0.5, 0.2), y = (10, 20, 30): enumerate all 8 samples
y = [10, 20, 30]; pi = [F(4, 5), F(1, 2), F(1, 5)]
raw = ht = F(0); tot = F(0)
for I in itertools.product([0, 1], repeat=3):
    pr = F(1)
    for i, b in enumerate(I): pr *= pi[i] if b else 1 - pi[i]
    tot += pr
    raw += pr * sum(y[i] for i in range(3) if I[i]); ht += pr * sum(F(y[i]) / pi[i] for i in range(3) if I[i])
assert tot == 1 and ht == 60 and raw == sum(p * v for p, v in zip(pi, y)) == 24
VIS["s1"] = [chart("raw-vs-ht", "bar", "Unequal chances: the raw sum falls short, the weighted sum does not",
    "Bar chart for three units with values 10, 20 and 30, selected independently with probabilities 0.8, 0.5 and 0.2. "
    "Solid bars: each unit's average contribution to the raw sample sum, 8, 10 and 6. Dashed bars: its average contribution "
    "to the weighted sum, 10, 20 and 30, equal to its own value.",
    [1, 2, 3], [series("average contribution to the raw sum", [pi[i] * y[i] for i in range(3)]),
                series("average contribution to the weighted sum", y, "alt")],
    at=1, xlabels=["unit 1 (π = 0.8)", "unit 2 (π = 0.5)", "unit 3 (π = 0.2)"], ymin=0, ymax=35, ylab="average over all samples",
    caption="Averaged over all eight possible samples, the raw sum gives 24 against a true total of 60, because unit 3 is rarely "
            "in the sample. Weighting each selected value by 1/π restores each unit's full contribution, so the average is 60.")]

VIS["s3"] = [anatomy("ht-anatomy", "The Horvitz–Thompson total, piece by piece",
    "The formula Y-hat equals the sum over sampled units of y sub i divided by pi sub i, with labels: the sum runs over the sample only, y is the observed value, pi is the inclusion probability, and 1 over pi is the weight.",
    [("Ŷ_HT", "the estimate of the total Y", "dim"), ("=", None, None), ("Σ_{i∈s}", "sampled units only", "ac"),
     ("yᵢ", "observed value", "ok"), ("/", None, None), ("πᵢ", "chance unit i is in the sample", "och"),
     ("(= yᵢ × 1/πᵢ)", "1/πᵢ is the weight: units it stands for", "ac")], at=1,
    caption="Only the sample enters the sum, but each term is inflated by 1/πᵢ. A unit with πᵢ = 1/4 stands for four units.")]

# s7 body[3]: first order is not enough. SRSWOR N=3 n=2 vs the design that never picks {1,2}
VIS["s7"] = [compare("pi-vs-pij", "What each condition buys you",
    "Two columns. First-order probabilities positive: the total can be estimated unbiasedly. Second-order probabilities positive: the usual unbiased variance estimator is defined for every pair.",
    [("πᵢ > 0 for every unit", "ac", ["Every unit can be selected.", "Ŷ_HT is design-unbiased for the total.", "Says nothing about pairs."]),
     ("πᵢⱼ > 0 for every pair", "ok", ["Every pair can be selected together.", "The usual unbiased variance estimator can use every pair.", "A pair with πᵢⱼ = 0 leaves its term unrecoverable."])],
    at=3, caption="Estimating the total needs the first column; estimating its variance unbiasedly needs the second as well.")]

write("seed/lesson_sampling_t1.json", VIS, "1.1", "visuals added: raw vs HT bars, HT anatomy, pi vs pi_ij compare; verified by enumeration of all samples")
