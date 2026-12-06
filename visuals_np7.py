#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t7 (empirical distribution function), seed/lesson_nonparam_t7.json. Method: docs/VISUALS.md."""
import sys, random
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

def step_xy(sample, lo, hi):
    """Vertices of the empirical CDF as a staircase from lo to hi (jumps drawn vertical)."""
    s = sorted(sample); n = len(s)
    xs, ys = [lo], [0.0]
    for i, v in enumerate(s):
        xs += [v, v]; ys += [i / n, (i + 1) / n]
    xs.append(hi); ys.append(1.0)
    return xs, ys

def Fn(sample, x): return F(sum(1 for v in sample if v <= x), len(sample))

# s2: the lesson's sample 2, 3, 3, 4, 6
smp = [2, 3, 3, 4, 6]
assert Fn(smp, 3) == F(3, 5) and Fn(smp, 2.999) == F(1, 5) and Fn(smp, 3) - Fn(smp, 2.999) == F(2, 5)
xs, ys = step_xy(smp, 1, 7)
# the value Fn takes at each distinct observation (the closed end of each step)
dx = [2, 3, 4, 6]; dy = [Fn(smp, v) for v in dx]; assert dy == [F(1, 5), F(3, 5), F(4, 5), F(1)]
VIS["s2"] = [chart("ecdf-steps", "line", "The empirical CDF of 2, 3, 3, 4, 6",
    "A staircase from 0 at the left to 1 at the right. It is flat at 0.2 from 2 to 3, jumps by 0.4 at x = 3 to 0.6 because two "
    "observations are tied there, then rises to 0.8 at 4 and to 1 at 6. Dots mark the value the function takes at each observation.",
    None, [series("Fₙ(x), the step curve", ys, "main", x=xs), series("value at each observation", dy, "alt", x=dx, dots=True)],
    at=1, xlab="x", ylab="Fₙ(x)", xmin=1, xmax=7, ymin=0, ymax=1, marks=[{"x": 3, "label": "jump 2/5", "style": "aux"}],
    caption="The jump at 3 is double the others because two observations sit there. Just before 3 the function is 1/5; at 3 it "
            "is 3/5. The dots show that the value at a jump is the top of the step: Fₙ is right-continuous.")]

# s3 blocks[4]: Glivenko-Cantelli on uniform(0,1) samples, so that F(x) = x
def draw(seed, m): rng = random.Random(seed); return [rng.random() for _ in range(m)]
def sup_gap(sample):
    s = sorted(sample); n = len(s)
    return max(max((i + 1) / n - v, v - i / n) for i, v in enumerate(s))
sizes = [5, 15, 50, 200]
for seed in range(1, 200):
    big = draw(seed, 200)
    Ds = [sup_gap(big[:m]) for m in sizes]
    if all(a > b for a, b in zip(Ds, Ds[1:])): break
assert all(a > b for a, b in zip(Ds, Ds[1:])), "no monotone seed"
frames = []
for m, D in zip(sizes, Ds):
    xs_, ys_ = step_xy(big[:m], 0, 1)
    frames.append(frame("n = %d" % m, [ys_, [0, 1]], "n = %d: the largest gap from the diagonal is %s." % (m, r(D, 3)),
                        xs=[xs_, [0, 1]]))
x0, y0 = step_xy(big[:sizes[0]], 0, 1)
VIS["s3"] = [chart("gc-frames", "line", "The empirical CDF closing in on the true CDF as n grows",
    "A staircase drawn for random samples of 5, 15, 50 and 200 draws from a uniform distribution, against the true CDF, a dashed "
    "diagonal from 0 to 1. With 5 draws the staircase wanders well off the diagonal; with 200 it hugs it. The note under each "
    "frame gives the largest gap.",
    None, [series("Fₙ, the sample's step curve", y0, "main", x=x0), series("F, the true CDF", [0, 1], "alt", x=[0, 1])],
    at=4, xlab="x", ylab="cumulative proportion", xmin=0, xmax=1, ymin=0, ymax=1, frames=frames, ms=1600,
    caption="Press play. The largest gap over all x falls from %s at n = 5 to %s at n = 200 for this sample. The theorem says "
            "the whole curve converges, not just one point." % (r(Ds[0], 2), r(Ds[-1], 2)))]
assert Ds[0] > 0.1 and Ds[-1] < 0.1

# s7 blocks[1]: variance of Fn(x) by the value of F(x)
Fg = grid(0, 1, 50)
ns = [10, 40, 160]
var = lambda f, n: F(f).limit_denominator(1000) * (1 - F(f).limit_denominator(1000)) / n
for n in ns:
    assert max(float(var(f, n)) for f in Fg) == 1 / (4 * n)
assert r(float(F(1, 40)), 4) == 0.025 and F(1, 4 * 10) == F(1, 40) and F(1, 4 * 40) == F(1, 160)
VIS["s7"] = [chart("var-fn", "line", "Var[Fₙ(x)] by the value of F(x), for three sample sizes",
    "Three arches over F(x) from 0 to 1, each zero at both ends and highest at F(x) = 0.5. The solid arch is for n = 10 and peaks at "
    "0.025. The dashed arch is for n = 40 and peaks at 0.00625. The dotted arch is for n = 160 and peaks at 0.0015625.",
    Fg, [series("n = 10", [var(f, 10) for f in Fg]), series("n = 40", [var(f, 40) for f in Fg], "alt"),
         series("n = 160", [var(f, 160) for f in Fg], "aux")],
    at=1, xlab="F(x)", ylab="Var[Fₙ(x)]", marks=[{"x": 0.5, "label": "F = 0.5", "style": "aux"}], ymin=0,
    caption="The estimate is least certain where F(x) is near one half, and each fourfold increase in n cuts the variance to a "
            "quarter. At F(x) near 0 or 1 almost every observation falls on the same side, so there is little to vary.")]
assert F(1, 160) == F(1, 4 * 40) and r(1 / 160, 7) == 0.00625 and r(1 / 640, 7) == 0.0015625 and r(1 / 40, 4) == 0.025

# s11: pointwise or uniform
VIS["s11"] = [compare("pointwise-uniform", "Pointwise or uniform?",
    "Two columns. Pointwise: fix one x, ask whether Fₙ(x) is close to F(x); this gives unbiasedness and the variance F(1−F)/n. "
    "Uniform: ask whether the largest gap over all x is small; this is Glivenko–Cantelli and what the KS statistic measures.",
    [("Pointwise", "ac", ["Fix one value x", "Ask: is Fₙ(x) near F(x)?", "Gives E[Fₙ(x)] = F(x) and Var = F(1 − F)/n",
                           "A small gap here says nothing about other x"]),
     ("Uniform", "och", ["Look at every x at once", "Ask: is the largest gap small?", "Gives Glivenko–Cantelli",
                          "This is the quantity the KS statistic measures"])],
    at=1, caption="Pointwise statements are about one place on the curve. The uniform statement controls the whole curve at once.")]

write("seed/lesson_nonparam_t7.json", VIS, "1.2",
      "visuals added: staircase for 2, 3, 3, 4, 6, Glivenko-Cantelli frames, variance arches, pointwise vs uniform compare; "
      "verified Fn(3) = 3/5, Fn(3-) = 1/5, jump 2/5, variance peaks 1/(4n) at F = 0.5, sup gap falls across the frames.")
