#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t2 (completeness, exponential families, ancillarity, Basu), seed/lesson_t2.json."""
import sys, math
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
from scipy import integrate

VIS = {}

# s1 body[4]: the Lehmann-Scheffe route
VIS["s1"] = [steps("ls-route", "Rao-Blackwell plus completeness: the route to the one best unbiased estimator",
    "Four steps: find a complete sufficient statistic, find any unbiased estimator, average it over the statistic, and note that the answer is the same whichever estimator you started from.",
    [("Find a complete sufficient T", "Sufficient so that nothing is lost; complete so that nothing can hide.", None),
     ("Take any unbiased estimator W of θ", "It can be crude. It only has to be unbiased.", "E[W] = θ"),
     ("Condition on T", "Rao–Blackwell: the variance cannot rise.", "φ(T) = E[W | T]"),
     ("Stop: φ(T) is the only unbiased function of T", "Two unbiased functions of T would differ by a g with E[g(T)] = 0 for every θ, and completeness forces g = 0.", None)],
    at=4, caption="Whichever W you start from, the road ends at the same φ(T). Without completeness it could end in different places.")]

# s2 body[3]: a family with only two parameter values is not complete
# T ~ Binomial(2, p), p restricted to {1/4, 1/2}
def pmf(p): return [(1 - p) ** 2, 2 * p * (1 - p), p ** 2]
pa, pb = F(1, 4), F(1, 2)
# solve g0,g1,g2 with E_p[g]=0 at both p; from the two equations g is proportional to (1,-2,3)
g = [1, -2, 3]
ex = lambda p: sum(gi * q for gi, q in zip(g, pmf(p)))
assert ex(pa) == 0 and ex(pb) == 0 and any(g)
# E_p[g] = (4p-1)(2p-1) for every p
for p in (F(1, 3), F(3, 4), F(1, 10)):
    assert ex(p) == (4 * p - 1) * (2 * p - 1)
ps = grid(0, 1, 50)
ys = [float(ex(F(p).limit_denominator(10000))) for p in ps]
assert min(ys) < 0 and max(ys) > 0
VIS["s2"] = [chart("two-values-fail", "line", "Two parameter values cannot pin g down: E[g(T)] for T ~ Binomial(2, p)",
    "Line chart of E of g of T against p for the function g equal to 1, minus 2, 3 at t equal to 0, 1, 2. The curve is a parabola that crosses zero at p equal to 1 over 4 and p equal to 1 over 2 and is not zero in between or outside.",
    ps, [series("E_p[g(T)]", ys)], at=3, xlab="p", ylab="E_p[g(T)]",
    marks=[{"x": 0.25, "label": "p = 1/4"}, {"x": 0.5, "label": "p = 1/2", "style": "alt"}], hline=[{"y": 0, "label": "0"}],
    caption="g = (1, −2, 3) is not zero, yet its mean is zero at both allowed values of p. Allow any other p and the mean is no longer zero, so the failure belongs to the two-point family, not to T.")]

# s7 blocks[0]: anatomy
VIS["s7"] = [anatomy("expfam-anatomy", "A k-parameter exponential family, piece by piece",
    "The density h of x times c of theta times the exponential of the sum of w_j of theta times t_j of x, with each piece labelled.",
    [("f(x; θ)", "the density", "dim"), ("=", None, None), ("h(x)", "free of θ: just the data", "dim"), ("·", None, None),
     ("c(θ)", "free of x: normalising constant", "och"), ("·", None, None),
     ("exp( Σⱼ wⱼ(θ) tⱼ(x) )", "θ and x meet only here, through the wⱼ and the tⱼ", "ac")], at=0,
    caption="The tⱼ(x), summed over the sample, are the sufficient statistic. The wⱼ(θ) are the natural parameter, and whether they fill a rectangle decides completeness.")]

# s7 blocks[3]: curved family N(theta, theta^2)
def w(th): return (-1 / (2 * th ** 2), 1 / th)
nw = 41
w2s = grid(-4, 4, nw)
assert all(abs(x) > 1e-9 for x in w2s)
ths = [1 / x for x in w2s]
pts = [w(t) for t in ths]
for a, b in pts:
    assert abs(a + b * b / 2) < 1e-9          # w1 = -w2^2/2
VIS["s7"].append(chart("curved-family", "line", "N(θ, θ²): the natural parameter is a curve, not an area",
    "Plane with w2 across and w1 up. The natural parameter of N(theta, theta squared) traces the downward parabola w1 equals minus w2 squared over 2. A dashed shaded rectangle shows the open area a full-rank family would need to fill; the curve cuts through it but fills none of it.",
    None, [series("natural parameter: w₁ = −w₂²/2", [p[0] for p in pts], x=[p[1] for p in pts]),
           series("a rectangle, as full rank needs", [-4, -4, -1, -1, -4], x=[1, 3, 3, 1, 1], style="alt", fill=True)],
    at=3, xlab="w₂ = 1/θ", ylab="w₁ = −1/(2θ²)", ymin=-8, ymax=0, xmin=-4, xmax=4,
    caption="Two sufficient statistics, one parameter: the pair (w₁, w₂) moves along a single curve. No rectangle sits inside it, so the full-rank theorem does not apply and T is not complete."))

# s7 blocks[5]: Basu's chain
VIS["s7"].append(steps("basu-route", "Using Basu's theorem: the chain of four checks",
    "Four steps: find a sufficient statistic, show it is complete, find a statistic whose distribution is free of the parameter, then conclude the two are independent.",
    [("Pick T sufficient for θ", "From the factorisation, or from the exponential-family form.", None),
     ("Show T is complete", "Full rank, or the direct argument from section 4.", "E_θ[g(T)] = 0 for all θ ⟹ g = 0"),
     ("Find A ancillary", "Differences for a location family, ratios for a scale family: θ cancels.", "distribution of A free of θ"),
     ("Conclude", "No joint density, no Jacobian.", "T and A are independent for every θ")],
    at=5, caption="Drop step 2 and the conclusion is unjustified: a sufficient statistic that is not complete can depend on an ancillary one."))

# s8 body[2]: ancillary ratio, U(0, theta), n = 4
n = 4
def fmax(x, th): return n * x ** (n - 1) / th ** n if 0 < x < th else 0.0
def fR(r): return (n - 1) * (1 - r) ** (n - 2)
# check the ratio has CDF 1-(1-r)^(n-1) for several theta by integrating the joint density of (min, max)
def cdfR(r, th):
    inner = lambda a, b: n * (n - 1) * (b - a) ** (n - 2) / th ** n
    val, _ = integrate.dblquad(inner, 0, th, lambda b: 0, lambda b: r * b)
    return val
for th in (1, 2, 4):
    for r in (0.2, 0.5, 0.8):
        assert abs(cdfR(r, th) - (1 - (1 - r) ** (n - 1))) < 1e-7
assert abs(integrate.quad(fR, 0, 1)[0] - 1) < 1e-9
thetas = [1, 2, 4]
rx = grid(0, 1, 40)
rd = [fR(r) for r in rx]
def xs_th(th): return grid(0, th, 40)
frames = []
for th in thetas:
    xx = xs_th(th)
    assert abs(integrate.quad(lambda x: fmax(x, th), 0, th)[0] - 1) < 1e-9
    frames.append(frame("θ = %d" % th, [[fmax(x, th) for x in xx], rd], xs=[xx, rx],
                        note="X₍ₙ₎ lives on (0, %d) and its density is rescaled to fit; the ratio's density has not moved." % th))
x0 = xs_th(1)
VIS["s8"] = [chart("ancillary-ratio", "line", "Changing θ moves X₍ₙ₎ but leaves the ratio X₍₁₎/X₍ₙ₎ alone (n = 4)",
    "Two density curves for four observations from a uniform on 0 to theta, played for theta equal to 1, 2 and 4. The solid curve, the density of the sample maximum, stretches out to theta and flattens. The dashed curve, the density of the ratio of minimum to maximum, stays identical in every frame.",
    None, [series("density of X₍ₙ₎", [fmax(x, 1) for x in x0], x=x0), series("density of X₍₁₎/X₍ₙ₎", rd, "alt", x=rx)],
    at=2, xlab="value", ylab="density", ymin=0, ymax=4.2, xmin=0, xmax=4.1, frames=frames, ms=1500,
    caption="The ratio has density 3(1 − r)² however large θ is, because changing θ rescales every observation and a ratio cancels the scale. The maximum is the opposite: it tracks θ completely.")]

write("seed/lesson_t2.json", VIS, "1.14",
      "visuals added (visuals_t2.py) — the Lehmann–Scheffé route, a two-value family where E[g(T)] = 0 for g = (1, −2, 3) yet g is not zero, the exponential-family anatomy, the curved N(θ, θ²) natural parameter, Basu's chain, and the ratio X(1)/X(n) staying fixed as θ moves. Asserts E_p[g] = (4p − 1)(2p − 1) = 0 at p = 1/4 and 1/2, w₁ = −w₂²/2 along the curve, and (by numerical integration of the joint density of the min and max) that the ratio's CDF is 1 − (1 − r)^(n−1) for θ = 1, 2, 4.")
