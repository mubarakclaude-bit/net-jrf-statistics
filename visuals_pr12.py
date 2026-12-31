#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t12 (Bayes, conditional probability), seed/lesson_pr12.json. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[1]: screening tree, prevalence 1%, sensitivity 95%, specificity 90%
prev, sens, spec = F(1, 100), F(95, 100), F(9, 10)
leaf = {"D+": prev * sens, "D-": prev * (1 - sens), "H+": (1 - prev) * (1 - spec), "H-": (1 - prev) * spec}
assert sum(leaf.values()) == 1
ppv = leaf["D+"] / (leaf["D+"] + leaf["H+"])
assert leaf["D+"] == F(19, 2000) and leaf["H+"] == F(99, 1000) and r(ppv, 4) == 0.0876 and r(leaf["D+"] + leaf["H+"], 4) == 0.1085
VIS["s1"] = [tree("screening-tree", "Where the positives come from: 1% prevalence, 95% sensitivity, 90% specificity",
    "Probability tree. Diseased with probability 0.01, then positive 0.95 or negative 0.05. Healthy with probability 0.99, then positive 0.1 or negative 0.9. The positive paths have probabilities 0.0095 and 0.099, so only 0.0876 of positives are diseased.",
    [node("diseased", prev, [node("positive", sens), node("negative", 1 - sens)]),
     node("healthy", 1 - prev, [node("positive", 1 - spec), node("negative", spec)])],
    root="person", at=1,
    caption="Read the two 'positive' leaves: 0.0095 from the diseased and 0.099 from the healthy. Healthy people make up almost 91% of positives, so P(D | +) is only 0.0876.")]

# s2: anatomy of Bayes, steps, and PPV against prevalence
VIS["s2"] = [
  anatomy("bayes-anatomy", "Bayes' theorem, piece by piece",
    "P of A_j given B equals P of B given A_j times P of A_j, divided by P of B. The pieces are the posterior, likelihood, prior and total evidence.",
    [("P(Aⱼ | B)", "posterior: what we want", "ok"), ("=", None, None), ("P(B | Aⱼ)", "likelihood: how well Aⱼ predicts B", "ac"),
     ("·", None, None), ("P(Aⱼ)", "prior: before the evidence", "ac"), ("/", None, None),
     ("Σᵢ P(B | Aᵢ) P(Aᵢ)", "total evidence: every route to B", "och")], at=2,
    caption="The bottom is the sum over every way B can happen. Leaving out the false-positive route is the base-rate fallacy."),
  steps("bayes-steps", "A Bayes question, in four moves",
    "Four steps: list the partition, write the priors, write the likelihoods of the evidence under each cell, then multiply and divide by the total.",
    [("Name the partition", "The cells must be disjoint and cover everything.", "A₁, …, A_k"),
     ("Write the priors", "Before any evidence. They add to 1.", "P(A₁), …, P(A_k)"),
     ("Write the likelihoods", "The chance of the evidence under each cell, not the other way round.", "P(B | A₁), …, P(B | A_k)"),
     ("Multiply, then normalise", "Each product is one route to B; their sum is the denominator.", "P(Aⱼ | B) = P(B | Aⱼ)P(Aⱼ) / Σᵢ P(B | Aᵢ)P(Aᵢ)")],
    at=2, caption="Drawing the tree first does moves 1 to 3 at once.")]
prevs = [F(k, 1000) for k in range(1, 501, 5)]
pv = lambda pr, se, sp: pr * se / (pr * se + (1 - pr) * (1 - sp))
assert abs(float(pv(F(1, 100), sens, spec)) - 0.0876) < 1e-4 and pv(F(1, 2), sens, spec) > 0.9
VIS["s2"].append(chart("ppv-curve", "line", "The same test, read at different prevalence",
    "Line chart of the chance of disease given a positive test against prevalence from 0.1% to 50%. For a test with 95% sensitivity and 90% specificity, it is 0.0876 at 1% prevalence and over 0.9 at 50%. A more specific test, 99%, is far higher at every prevalence.",
    [float(p) for p in prevs], [series("sensitivity 95%, specificity 90%", [pv(p, sens, spec) for p in prevs]),
                                series("sensitivity 95%, specificity 99%", [pv(p, sens, F(99, 100)) for p in prevs], "alt")],
    at=5, xlab="prevalence", ylab="P(D | +)", ymin=0, ymax=1, marks=[{"x": 0.01, "label": "1%: 0.0876"}],
    caption="Nothing about the test changes along the curve. Only the base rate does. At low prevalence the false positives dominate."))

write("seed/lesson_pr12.json", VIS, "1.10",
      "visuals added (visuals_pr12.py): the screening tree, Bayes' theorem as an anatomy, the four moves of a Bayes question and the positive predictive value against prevalence. Asserts the leaf probabilities sum to 1, P(+) = 0.1085, PPV = 0.0876 at 1% and above 0.9 at 50%.")
