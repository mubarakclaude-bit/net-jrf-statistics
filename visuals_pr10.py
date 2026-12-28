#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for probability-t10 (transformations, Jacobians), seed/lesson_pr10.json. Method: docs/VISUALS.md."""
import sys
from math import comb, exp, sqrt, pi
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s1 body[2]: along x + y = 2 the joint density is flat, and the conditional density loses the rate
xs = grid(0.0, 2.0, 40)
frames = []
for lam in (0.5, 1, 2):
    joint = lam**2 * exp(-2 * lam)                 # f(x, 2 - x), the same at every x
    fsum = 2 * lam**2 * exp(-2 * lam)              # Gamma(2, lam) density at 2
    cond = joint / fsum
    assert abs(cond - 0.5) < 1e-12
    frames.append(frame("λ = %s" % lam, [[joint] * len(xs), [cond] * len(xs)],
        "λ = %s: the joint density on the line is %s everywhere, and divided by the density of the sum, %s, it is 0.5, the Uniform(0, 2) height." % (lam, r(joint, 4), r(fsum, 4))))
VIS["s1"] = [chart("flat-line", "line", "Along x + y = 2 the density is flat, and the rate drops out",
    "Line chart over x from 0 to 2 of two flat lines, animated over the rate 0.5, 1 and 2. The joint density on the line x + y = 2 changes with the rate. The conditional density of X given X + Y = 2 stays at 0.5, the Uniform(0, 2) height.",
    xs, [series("joint density along x + y = 2", frames[0]["series"][0]["y"]), series("density of X given X + Y = 2", frames[0]["series"][1]["y"], "alt")],
    at=2, xlab="x, the first waiting time", ylab="density", ymin=0, ymax=0.6, frames=frames, ms=1500,
    caption="Press play. The lower line moves with λ; the upper one does not. Both are flat in x, because the joint density depends only on x + y.")]

# s3 blocks[0]: minimum of n exponentials
tt = grid(0, 2, 40)
lam = 1.5
frames = []
for n in (1, 3, 7):
    assert r(1 / (n * lam), 4) == {1: 0.6667, 3: 0.2222, 7: 0.0952}[n]
    frames.append(frame("n = %d" % n, [[exp(-n * lam * t) for t in tt]],
        "n = %d: P(min > t) = e^(−%st), so the minimum is exponential with rate %s and mean %s." % (n, r(n * lam, 1), r(n * lam, 1), r(1 / (n * lam), 4)),
        marks=[{"x": r(1 / (n * lam), 4), "label": "mean %s" % r(1 / (n * lam), 4)}]))
VIS["s3"] = [chart("min-survival", "line", "The minimum of n exponentials: the rate multiplies by n",
    "Line chart of the survival function of the minimum of n exponential variables with rate 1.5, animated over n = 1, 3 and 7. The curve drops faster as n grows; the mean falls from 0.6667 to 0.2222 to 0.0952.",
    tt, [series("P(min > t)", frames[0]["series"][0]["y"])], at=0, xlab="t", ylab="probability", ymin=0, ymax=1, frames=frames, ms=1500,
    caption="Rate nλ, not λ/n. More components in the race means an earlier first finish, so the curve falls faster.")]

# s7: Poisson split, binomial conditional
bn = [comb(4, j) * F(1, 3)**j * F(2, 3)**(4 - j) for j in range(5)]
assert bn[1] == F(32, 81) and r(bn[1], 5) == 0.39506 and sum(bn) == 1
hy = [F(comb(6, j) * comb(4, 3 - j), comb(10, 3)) for j in range(4)]
assert [r(h, 4) for h in hy] == [0.0333, 0.3, 0.5, 0.1667]
fr = []
for p in (F(1, 5), F(1, 2), F(4, 5)):
    jt = [comb(6, j) * p**j * (1 - p)**(6 - j) * comb(4, 3 - j) * p**(3 - j) * (1 - p)**(1 + j) for j in range(4)]
    assert [x / sum(jt) for x in jt] == hy                       # p cancels exactly
    fr.append(frame("p = %s" % r(p, 1), [jt, hy], "p = %s: the joint probabilities that X = j and X + Y = 3 add to %s, but divided by that total they are the same hypergeometric bars." % (r(p, 1), r(sum(jt), 4))))
VIS["s7"] = [
  chart("poisson-split", "bar", "Four events from two streams: how many came from the first?",
    "Bar chart of Binomial(4, 1/3) for counts 0 to 4: 0.1975, 0.3951, 0.2963, 0.0988 and 0.0123. The probability of exactly 1 from the first stream is 32/81 = 0.3951.",
    list(range(5)), [series("P(N₁ = j | total = 4)", bn)], at=1, xlabels=[str(j) for j in range(5)], xlab="j, events from the first stream", ylab="probability",
    caption="The first stream has a third of the total rate, so each event comes from it with probability 1/3. The tallest bar is j = 1, at 32/81 = 0.3951."),
  chart("binom-to-hyper", "bar", "Two binomials given a total of 3: the common p cancels",
    "Bar chart of six and four trial binomials given a total of three, animated over p = 0.2, 0.5 and 0.8. The raw joint bars change with p; the conditional bars stay 0.0333, 0.3, 0.5, 0.1667.",
    list(range(4)), [series("P(X = j and X + Y = 3)", fr[0]["series"][0]["y"]), series("P(X = j | X + Y = 3)", hy, "alt")],
    at=2, xlabels=[str(j) for j in range(4)], xlab="j, the count in X", ylab="probability", ymin=0, ymax=0.6, frames=fr, ms=1500,
    caption="Press play. The first bars move with p. The second set, the conditional probabilities, are the hypergeometric and never change.")]

# s14 blocks[4]: Y = X^2, both branches
ys = grid(0.1, 4, 39)
phi = lambda x: exp(-x * x / 2) / sqrt(2 * pi)
full = [(phi(sqrt(y)) + phi(-sqrt(y))) / (2 * sqrt(y)) for y in ys]
one = [phi(sqrt(y)) / (2 * sqrt(y)) for y in ys]
chi1 = [y**-0.5 * exp(-y / 2) / sqrt(2 * pi) for y in ys]
assert all(abs(a - b) < 1e-12 for a, b in zip(full, chi1)) and all(abs(2 * a - b) < 1e-12 for a, b in zip(one, full))
assert max(full) < 1.3
VIS["s14"] = [chart("two-branch", "line", "Y = X²: both branches count",
    "Line chart over y from 0.1 to 4 of two curves. The full density of the square of a standard normal, the chi-square with one degree of freedom, and a curve for one branch only, exactly half as high.",
    ys, [series("both branches (χ² with 1 df)", full), series("positive branch only", one, "alt")],
    at=4, xlab="y", ylab="density", ymin=0, ymax=1.4,
    caption="Keeping only x > 0 gives a curve exactly half as high everywhere. It would integrate to 1/2, not 1.")]

write("seed/lesson_pr10.json", VIS, "1.10",
      "visuals added (visuals_pr10.py): the flat conditional density over the rate, the minimum of n exponentials, the Poisson split, the binomial pair given a total and the two branches of Y = X squared. Asserts the conditional height 0.5 at every rate, the minimum's means 0.6667, 0.2222, 0.0952, 32/81, the exact cancellation of p, and the chi-square match.")
