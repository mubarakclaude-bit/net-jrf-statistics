#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t10 (general linear process, Wold), seed/lesson_ts10.json. Fixed seeds. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}
J = 10
js = list(range(J + 1))
cums = lambda p: [sum(p[:i + 1]) for i in range(len(p))]

# s1 body[1], body[3]: impulse responses and their running totals
mods = [("AR(1), φ = 0.7", psi_arma([F(7, 10)], [], J)), ("MA(1), θ = 0.5", psi_arma([], [F(1, 2)], J)), ("ARMA(1,1), φ = 0.6, θ = 0.2", psi_arma([F(3, 5)], [F(1, 5)], J)),
        ("AR(1), φ = 0.95", psi_arma([F(19, 20)], [], J))]
a, m, am, hp = [p for _, p in mods]
assert a[:4] == [1, F(7, 10), F(49, 100), F(343, 1000)] and r(a[3], 3) == 0.343
assert m == [1, F(-1, 2)] + [0] * 9 and sum(m) == F(1, 2)
assert am[:3] == [1, F(2, 5), F(3, 5) * F(2, 5)] and am[1] == F(3, 5) - F(1, 5)
assert [r(1 / (1 - p), 2) for p in (F(7, 10), F(19, 20))] == [3.33, 20.0] and F(1 - F(1, 5)) / (1 - F(3, 5)) == 2
notes = ["AR(1) with φ = 0.7: the weights are 1, 0.7, 0.49, 0.343. The total heads for 1/(1 − φ) = 3.33 (3.27 after eleven terms).",
         "MA(1) with θ = 0.5: the shock is felt once, partly reversed (−0.5), then gone. Total 0.5.",
         "ARMA(1,1): ψ₁ = φ − θ = 0.4, then each weight is 0.6 times the last. Total (1 − θ)/(1 − φ) = 2.",
         "AR(1) with φ = 0.95: it decays so slowly that the total is still far from its limit 1/(1 − φ) = 20 after eleven terms."]
VIS["s1"] = [chart("impulse-responses", "bar", "The weights ψⱼ are the response to one shock; the running total is the long-run effect",
    "Bar chart of the weights psi j for j from 0 to 10, with the running total of the weights, animated over four models. AR(1) with phi 0.7 decays geometrically towards a total of 3.33. MA(1) with theta 0.5 gives 1, minus 0.5, then zero. ARMA(1,1) heads to 2. AR(1) with phi 0.95 decays slowly.",
    js, [series("ψⱼ, the response j steps later", a), series("running total Σψ", cums(a), "alt")], at=1, xlab="j, steps after the shock", ylab="effect", ymin=-1, ymax=9,
    frames=[frame(l, [p, cums(p)], n) for (l, p), n in zip(mods, notes)], ms=2600,
    caption="The bars are the echo of one unit shock. The line of totals is the long-run effect once everything has sounded: 3.33 for the AR(1), 0.5 for the MA(1).")]
assert cums(hp)[-1] < 20 and cums(hp)[-1] > 8

# s3 blocks[1]: gamma_k as the overlap of the weights with a shifted copy, AR(1) phi = 0.7
phi = F(7, 10)
Jb = 12
psi = [phi ** j for j in range(Jb)]
frames = []
for k in range(4):
    shifted = [phi ** (j + k) for j in range(Jb)]
    gam = phi ** k / (1 - phi * phi)
    direct = sum(phi ** j * phi ** (j + k) for j in range(4000))
    assert abs(float(direct - gam)) < 1e-12
    frames.append(frame("shift k = %d" % k, [psi, shifted], "k = %d: Σ ψⱼψⱼ₊ₖ = %s, so γ%s = σ² × %s and ρ%s = %s." % (k, r(gam, 4), "ₖ" if k else "₀", r(gam, 4), "ₖ" if k else "₀", r(phi ** k, 3))))
assert [r(phi ** k / (1 - phi * phi), 4) for k in (0, 1)] == [1.9608, 1.3725]
VIS["s3"] = [chart("overlap", "bar", "γₖ is the weights times a copy of themselves shifted by k",
    "Bar chart of the weights psi j equal 0.7 to the power j and the same weights shifted by k places, for k from 0 to 3. Multiplying them bar by bar and adding gives gamma k over sigma squared: 1.9608 at k 0, 1.3725 at k 1.",
    list(range(Jb)), [series("ψⱼ", psi), series("ψⱼ₊ₖ, shifted copy", frames[0]["series"][1]["y"], "alt")], at=1, xlab="j", ylab="weight", ymin=0, ymax=1.05,
    frames=frames, ms=2200,
    caption="At k = 0 the two sets of bars coincide and the products are squares. Shift by one and every product is φ times the matching one at k = 0, so the total is φ times as large. A longer shift shrinks the overlap.")]

# s3 blocks[3]: deterministic against purely non-deterministic
VIS["s3"].append(compare("two-parts", "The two parts of a Wold decomposition",
    "Two columns: the deterministic part and the purely non-deterministic part, with examples, one-step forecast error from the infinite past, and how each looks in the spectrum.",
    [("Deterministic part dₜ", "och", ["Perfectly predictable from its own past", "A constant, or a sinusoid with amplitude and phase drawn once", "One-step forecast error variance: 0", "Spectrum: a line at one frequency"]),
     ("Purely non-deterministic part", "ac", ["The accumulated echo Σψⱼεₜ₋ⱼ of unpredictable shocks", "AR, MA and ARMA models live here", "One-step forecast error variance: σ² > 0", "Spectrum: a continuous density"])],
    at=3, caption="Applied work usually takes dₜ to be a constant, the mean. A fixed-frequency cycle that is exactly periodic belongs in the first column, not the second."))

# s3 blocks[4]: the decomposition formula
VIS["s3"].append(anatomy("wold-anatomy", "Wold's decomposition, piece by piece",
    "The formula y t equals d t plus the sum over j of psi j times epsilon t minus j, with d t labelled as the deterministic part, the sum as the general linear process, psi zero equal to 1, and the shocks as uncorrelated.",
    [("yₜ", "any weakly stationary process", "dim"), ("=", None, None), ("dₜ", "deterministic: perfectly predictable (often just the mean)", "och"), ("+", None, None),
     ("Σⱼ ψⱼ", "weights with ψ₀ = 1 and Σψⱼ² < ∞", "ac"), ("εₜ₋ⱼ", "uncorrelated, mean 0, variance σ², and uncorrelated with dₜ", "ok")],
    at=4, caption="The shocks are uncorrelated, not necessarily independent. That is what the next section's fine print is about."))

# s7 blocks[1]: uncorrelated is not independent: an ARCH(1) series
al, n = 0.5, 20000
g = np.random.default_rng(20261129)
z = g.standard_normal(n + 200)
y = np.zeros(n + 200)
for i in range(1, n + 200):
    y[i] = z[i] * np.sqrt(1 - al + al * y[i - 1] ** 2)       # ARCH(1) with unit variance
y = y[200:]
def sacf(x, K=10):
    xc = x - x.mean()
    return np.array([(xc[:-k] * xc[k:]).sum() / (xc * xc).sum() for k in range(1, K + 1)])
ay, ay2 = sacf(y), sacf(y ** 2)
assert max(abs(ay)) < 0.05 and ay2[0] > 0.25 and ay2[0] > 5 * max(abs(ay))
VIS["s7"] = [chart("arch-acf", "bar", "Returns uncorrelated, squared returns not: an ARCH(1) series",
    "Bar chart of sample autocorrelations at lags 1 to 10 of a simulated ARCH(1) series of 20000 values. The series itself has autocorrelations that are all near zero, within 0.05. Its square has a lag-1 autocorrelation of %.2f, decaying over later lags." % ay2[0],
    list(range(1, 11)), [series("autocorrelation of yₜ", ay), series("autocorrelation of yₜ²", ay2, "alt")], at=1, xlab="lag", ylab="sample autocorrelation", ymin=-0.1, ymax=0.6,
    caption="The Wold weights of yₜ are trivial: all linear dependence is zero. The squares are strongly dependent, which is the part of the structure Wold cannot see.")]

# s14 blocks[3]: common factor, phi = 0.6 and theta moves to meet it
frames = []
for th in (F(0), F(3, 10), F(3, 5), F(9, 10)):
    p = psi_arma([F(3, 5)], [th], J)
    if th == F(3, 5):
        assert p == [1] + [0] * J and p[1:] == [0] * J
        nt = "θ = φ = 0.6: the factor (1 − 0.6B) cancels. Every ψⱼ for j ≥ 1 is 0: this is white noise."
    else:
        nt = "θ = %s: ψ₁ = φ − θ = %s, then each weight is φ = 0.6 times the last." % (r(th, 1), r(F(3, 5) - th, 1))
    assert p[1] == F(3, 5) - th and all(p[j + 1] == p[j] * F(3, 5) for j in range(1, J))
    frames.append(frame("θ = %s" % r(th, 1), [p], nt))
VIS["s14"] = [chart("common-factor", "bar", "ARMA(1,1) weights with φ = 0.6, as θ moves up to φ",
    "Bar chart of the ARMA(1,1) weights psi j for j from 0 to 10 with phi 0.6, animated over theta 0, 0.3, 0.6 and 0.9. At theta 0 it is the AR(1) response. At theta 0.6, equal to phi, every weight after the first is zero. At theta 0.9 the weights are negative.",
    js, [series("ψⱼ", frames[0]["series"][0]["y"])], at=3, xlab="j", ylab="weight", ymin=-0.4, ymax=1.05, frames=frames, ms=2200,
    caption="Watch the bars shrink as θ approaches φ, vanish at θ = φ, and change sign beyond it. At θ = φ the model is white noise, and the likelihood cannot tell φ from θ.")]

write("seed/lesson_ts10.json", VIS, "1.10",
      "visuals added (visuals_ts10.py) — animated impulse responses with running totals for four models, the overlap picture of gamma_k, a comparison of the Wold "
      "parts, the decomposition anatomy, a seeded ARCH(1) autocorrelation chart and the ARMA(1,1) weights collapsing at theta = phi. "
      "Asserts the weights 1, 0.7, 0.49, 0.343, MA(1) total 0.5, the totals 3.33 and 20, ARMA(1,1) total 2, gamma_k = phi^k/(1 - phi^2) against a 4000-term sum "
      "(1.9608, 1.3725), psi_j = 0 for j >= 1 at theta = phi, and for 20000 simulated ARCH(1) values |acf of y| < 0.05 with acf of y^2 at lag 1 above 0.25.")
