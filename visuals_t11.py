#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t11 (SPRT), seed/lesson_t11.json."""
import sys
from math import log
from scipy.optimize import brentq
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
p0, p1, al, be = 0.3, 0.6, 0.05, 0.10
A = (1 - be) / al; B = be / (1 - al)
assert abs(A - 18) < 1e-12 and abs(B - 0.105263) < 1e-6
k = log(p1 * (1 - p0) / (p0 * (1 - p1)))
slope = log((1 - p0) / (1 - p1)) / k; a_ = log(A) / k; b_ = -log(B) / k
assert round(slope, 5) == 0.44671 and round(a_, 4) == 2.3072 and round(b_, 4) == 1.7971      # the worked scene's lines
z1, z0 = log(p1 / p0), log((1 - p1) / (1 - p0))

# s3 blocks[2]: Wald's constants
VIS["s3"] = [anatomy("wald-constants", "Wald's two constants: both error rates appear in both",
    "A is approximately one minus beta over alpha, the chance of rejecting under H1 over the chance of rejecting under H0. B is approximately beta over one minus alpha, the chance of accepting under H1 over the chance of accepting under H0.",
    [("A ≈ (1 − β)/α", "rejects H₀ when Λₙ ≥ A: power over size", "ac"), ("   B ≈ β/(1 − α)", "accepts H₀ when Λₙ ≤ B: type II over 1 − size", "och")], at=2,
    caption="Smaller α pushes A up, smaller β pushes B down. Either way the corridor between B and A widens and the test takes longer."),
  chart("log-step", "bar", "What one Bernoulli observation adds to log Λₙ (p₀ = 0.3, p₁ = 0.6)",
    "Bar chart of the two possible steps. A success adds log 2, about plus 0.693. A failure adds log of 0.4 over 0.7, about minus 0.560.",
    [1, 2], [series("step zᵢ", [z1, z0])], at=4, xlabels=["success (xᵢ = 1): log(p₁/p₀)", "failure (xᵢ = 0): log((1−p₁)/(1−p₀))"], ylab="zᵢ", ymin=-0.8, ymax=0.9,
    caption="log Λₙ is a random walk with these two step sizes. It goes up 0.693 on each success and down 0.560 on each failure, until it leaves the corridor from log B = −2.251 to log A = 2.890.")]
assert abs(z1 - 0.693147) < 1e-6 and abs(z0 + 0.559616) < 1e-6 and abs(log(B) + 2.2513) < 1e-4 and abs(log(A) - 2.8904) < 1e-4

# s7: OC and ASN by Wald's approximations
r1, r0 = p1 / p0, (1 - p1) / (1 - p0)
ps = [r(0.05 + 0.01 * i, 2) for i in range(0, 91)]
OC, ASN = [], []
for p in ps:
    EZ = p * z1 + (1 - p) * z0
    EZ2 = p * z1 ** 2 + (1 - p) * z0 ** 2
    g = lambda h: p * r1 ** h + (1 - p) * r0 ** h - 1
    if abs(p - slope) < 1e-9:
        L = log(A) / (log(A) - log(B)); n_ = -log(A) * log(B) / EZ2
    else:
        h = brentq(g, 1e-7, 60) if EZ < 0 else brentq(g, -60, -1e-7)
        L = (A ** h - 1) / (A ** h - B ** h)
        n_ = (L * log(B) + (1 - L) * log(A)) / EZ
    OC.append(L); ASN.append(n_)
i0, i1 = ps.index(0.3), ps.index(0.6)
assert abs(OC[i0] - 0.95) < 1e-6 and abs(OC[i1] - 0.10) < 1e-6
assert all(a >= b - 1e-9 for a, b in zip(OC, OC[1:]))                     # OC falls as p rises
imax = max(range(len(ps)), key=lambda i: ASN[i])
assert 0.3 < ps[imax] < 0.6 and ASN[imax] > ASN[i0] and ASN[imax] > ASN[i1]
assert ASN[i0] < 22 and ASN[i1] < 22
VIS["s7"] = [chart("oc", "line", "Operating characteristic: the chance of accepting H₀, against the true p",
    "Decreasing curve from near 1 on the left to near 0 on the right. It passes through 0.95 at p = 0.3 and 0.10 at p = 0.6.",
    ps, [series("L(p) = P(accept H₀)", OC)], at=0, xlab="true p", ylab="P(accept H₀)", ymin=0, ymax=1,
    marks=[{"x": 0.3, "label": "p₀: 1 − α = 0.95"}, {"x": 0.6, "label": "p₁: β = 0.10", "style": "alt"}],
    caption="Two points are fixed by design: 0.95 at p₀ and 0.10 at p₁. Between them it falls smoothly, the sequential version of the power curve turned upside down."),
  chart("asn", "line", "Average sample number against the true p (Wald's approximation)",
    "Curve of expected sample size against p. It is %s at p = 0.3 and %s at p = 0.6, peaks at %s near p = %s, and is below the fixed-sample size of 22 at both hypotheses." % (r(ASN[i0], 1), r(ASN[i1], 1), r(ASN[imax], 1), ps[imax]),
    ps, [series("E(N | p)", ASN)], at=1, xlab="true p", ylab="expected number of observations", ymin=0,
    hline=[{"y": 22, "label": "fixed-sample test: n = 22"}], marks=[{"x": 0.3, "label": "p₀"}, {"x": 0.6, "label": "p₁", "style": "alt"}],
    caption="At the two hypotheses the average is about %d and %d observations, against 22 for the fixed-sample test. In between, where the evidence per observation is weakest, it peaks at about %d: that is where the test spends its observations." % (int(round(ASN[i0])), int(round(ASN[i1])), int(round(ASN[imax]))))]

# s14 blocks[0], [3]
VIS["s14"] = [steps("wald-proof", "Why A ≤ (1 − β)/α, one line at a time",
    "Four steps: take the set R of paths that reject H0, note that on each the ratio is at least A, sum over R to get P1 of R at least A times P0 of R, and read off one minus beta at least A alpha.",
    [("Take the rejecting paths", "R is the set of sample paths on which the test stops by rejecting H₀.", None),
     ("On each, Λ ≥ A", "So each path is at least A times as likely under H₁ as under H₀.", "P₁(path) ≥ A · P₀(path)"),
     ("Add over R", None, "P₁(R) ≥ A · P₀(R)"),
     ("Read off the error rates", "P₁(R) is the power, 1 − β. P₀(R) is the size, α.", "1 − β ≥ A α, so A ≤ (1 − β)/α")],
    at=0, caption="Wald treats the inequality as an equality. That is exact only when Λ stops exactly on the boundary, not beyond it.")]
a_up, b_up = al / (1 - be), be / (1 - al)
assert round(a_up, 4) == 0.0556 and round(b_up, 4) == 0.1053 and a_up + b_up <= al + be + 0.0109
VIS["s14"].append(chart("true-errors", "bar", "Nominal error rates and Wald's bounds on the true ones (α = 0.05, β = 0.10)",
    "Bar chart with two groups. For the first error: nominal 0.05, true value at most 0.0556. For the second: nominal 0.10, true value at most 0.1053.",
    [1, 2], [series("nominal", [al, be]), series("upper bound on the true rate", [a_up, b_up], "alt")], at=3, xlabels=["α", "β"], ylab="error rate", ymin=0, ymax=0.14,
    caption="The true rates can be a little above the nominal ones, by 0.0056 and 0.0053 at most. Both bounds are tight enough that the nominal values are reported in practice."))
assert round(a_up - al, 4) == 0.0056 and round(b_up - be, 4) == 0.0053

VIS["s11"] = [compare("np-or-sprt", "One likelihood ratio, two questions",
    "Two columns. Neyman-Pearson fixes the sample size and the size of the test and maximises power. The SPRT fixes both error rates and minimises the expected sample size at both hypotheses.",
    [("Neyman–Pearson test", "ac", ["Fixed: the sample size n and α", "Best at: power", "Looks at the data once, after all n observations"]),
     ("SPRT", "ok", ["Fixed: α and β", "Best at: expected sample size, under H₀ and under H₁", "Looks after every observation, and may stop"])],
    at=1, caption="Both compare the likelihoods of two simple hypotheses. What is held fixed, and what is made best, is different.")]

write("seed/lesson_t11.json", VIS, "1.10",
      "visuals added (visuals_t11.py) — Wald's constants, the two step sizes of log Λₙ, the OC and ASN curves by Wald's approximations, the proof of A ≤ (1 − β)/α and the true-error bounds. Asserts A = 18, B = 0.1053, the worked lines (slope 0.44671, intercepts 2.3072 and 1.7971), OC = 0.95 at p₀ and 0.10 at p₁, ASN below 22 at both hypotheses with its peak between them, and the bounds 0.0556 and 0.1053.")
