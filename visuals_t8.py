#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t8 (decision theory), seed/lesson_t8.json."""
import sys
from math import comb
from fractions import Fraction as F
from scipy.stats import norm
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

VIS["s3"] = [anatomy("risk-anatomy", "Risk and Bayes risk: the same loss, averaged twice",
    "Risk R of theta and delta is the expected loss over the data X given theta. Bayes risk r of pi and delta is the risk averaged over the prior pi on theta. The first is a function of theta; the second is one number.",
    [("R(θ, δ)", "a function of θ", "ac"), ("= E_θ[ L(θ, δ(X)) ]", "average over the data", "dim"), ("   r(π, δ)", "one number", "ok"),
     ("= ∫ R(θ, δ) π(θ) dθ", "then average over the parameter", "dim")], at=1,
    caption="Risk integrates over the data only. Bayes risk goes on and integrates over θ as well."),
  compare("loss-summary", "Which posterior summary the loss asks for",
    "Three columns: squared-error loss gives the posterior mean, absolute-error loss gives the posterior median, and 0-1 loss gives the posterior mode.",
    [("Squared error", "ac", ["L = (θ − a)²", "Bayes rule: posterior mean"]), ("Absolute error", "ok", ["L = |θ − a|", "Bayes rule: posterior median"]),
     ("0–1 loss", "och", ["L = 0 if right, 1 if wrong", "Bayes rule: posterior mode"])],
    at=4, caption="Find the posterior first. Then read the summary off the loss."),
  compare("admissible-minimax", "Admissible and minimax are different questions",
    "Two columns, with examples. A rule can be admissible without being minimax, like the always-answer-7 rule, and minimax without being admissible. The sample mean of a normal is both.",
    [("Admissible", "ac", ["No rule beats it at every θ", "Always answer 7: admissible (unbeatable at θ = 7), not minimax", "Shrinkage rule: admissible, worst case above 1.0"]),
     ("Minimax", "och", ["Lowest worst-case risk", "Sample mean of N(θ, 1), n = 1: worst case 1.0, minimax", "A minimax rule that is not unique need not be admissible"])],
    at=7, caption="Neither implies the other. The risk curves on the explore scene showed both failures in one picture.")]

# s7 blocks[0]: testing as a risk function, cut in two. z test of H0: d <= 0 (d = standardised effect)
ds = grid(-3, 5, 64)
pi_ = [1 - norm.cdf(norm.ppf(0.95) - d) for d in ds]
risk = [p if d <= 0 else 1 - p for d, p in zip(ds, pi_)]
assert abs(pi_[ds.index(0.0)] - 0.05) < 1e-12 and risk[ds.index(0.0)] == pi_[ds.index(0.0)] and risk[ds.index(0.125)] == 1 - pi_[ds.index(0.125)]
VIS["s7"] = [chart("test-risk", "line", "A test's risk under 0–1 loss: type I error on the H₀ side, type II error on the alternative side",
    "Line chart of risk against the standardised effect d for a one-sided z test at 5 percent. For d at most 0 the risk is the type I error probability, at most 0.05. For d above 0 it jumps to the type II error, 1 minus the power, which falls from near 0.95 to 0.",
    ds, [series("R(d, δ)", risk)], at=0, xlab="standardised effect d (H₀: d ≤ 0)", ylab="risk = P(error)", ymin=0, ymax=1,
    marks=[{"x": 0, "label": "boundary"}], shade={"from": -3, "to": 0, "series": 0, "label": "H₀: risk = type I"},
    caption="One risk function, cut in two by which hypothesis holds. Neyman–Pearson caps the left part at α and minimises the right part.")]

# s8 body[2]: Bin(9, p), squared error. MLE x/9 against delta_a, a = sqrt(n)/2 = 3/2
n = 9
def risk_f(p, a):
    return sum(comb(n, x) * p ** x * (1 - p) ** (n - x) * (F(x) + a - p * (n + 2 * a)) ** 2 for x in range(n + 1)) / (n + 2 * a) ** 2
a = F(3, 2)
ps = [F(k, 40) for k in range(0, 41)]
mle = [risk_f(p, 0) for p in ps]
bayes = [risk_f(p, a) for p in ps]
assert all(risk_f(p, a) == F(1, 64) for p in (F(1, 10), F(1, 3), F(1, 2), F(7, 9)))        # constant: a = sqrt(9)/2
assert all(m == p * (1 - p) / 9 for m, p in zip(mle, ps)) and max(mle) == F(1, 36) and F(1, 64) < F(1, 36)
VIS["s8"] = [chart("binomial-flat", "line", "Binomial n = 9: the MLE's risk against the flat risk of the Beta(3/2, 3/2) rule",
    "Two risk curves against p from 0 to 1. The MLE x over 9 has risk p times 1 minus p over 9, an arch peaking at 1/36, about 0.0278, at p = 1/2. The rule x plus 1.5 over 12 has constant risk 1/64, about 0.0156.",
    [float(p) for p in ps], [series("MLE X/9: p(1−p)/9", mle), series("(X + 3/2)/12: constant 1/64", bayes, "alt")], at=2, xlab="p", ylab="squared-error risk", ymin=0, ymax=0.035,
    caption="The flat rule is worse than the MLE near 0 and 1 and better in the middle, so neither dominates. Its worst case, 1/64 = 0.0156, is well below the MLE's worst case, 1/36 = 0.0278. Flat risk plus Bayes gives minimax.")]
assert float(F(1, 64)) == 0.015625 and round(1 / 36, 4) == 0.0278

write("seed/lesson_t8.json", VIS, "1.12",
      "visuals added (visuals_t8.py) — the risk and Bayes-risk anatomy, the loss-to-summary map, admissible against minimax, a test's risk cut in two by H₀ and H₁, and the flat binomial risk against the MLE's. Asserts the risk of X/9 is p(1 − p)/9 with maximum 1/36, and the risk of (X + 3/2)/12 is exactly 1/64 at four values of p.")
