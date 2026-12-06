#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t15 (k-class, LIML, Fuller), seed/lesson_rg15.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg15.json")

# s1: scalar k-class path, X'X = 12, X'M X = 6, X'Y = 18, X'M Y = 3
XX, XMX, XY, XMY = F(12), F(6), F(18), F(3)
beta = lambda k: (XY - k * XMY) / (XX - k * XMX)
assert beta(F(0)) == F(3, 2) and beta(F(1)) == F(5, 2) and beta(F(1, 2)) == F(11, 6)
ks = grid(-0.2, 1.2, 28)
bs = [beta(F(k).limit_denominator(1000)) for k in ks]
assert all(bs[i] < bs[i + 1] for i in range(len(bs) - 1))              # increasing in κ over this range
V.add("s1", chart("kclass-path", "line", "One family: the estimate as κ moves from OLS to 2SLS and beyond",
    "Line chart of a scalar k-class estimate against kappa, using X prime X 12, X prime M X 6, X prime Y 18 and X prime M Y 3. It is 1.5 at kappa 0, the OLS value, 1.83 at kappa 0.5 and 2.5 at kappa 1, the 2SLS value, and keeps rising for kappa above 1.",
    ks, [series("β̂(κ)", bs)], at=1, xlab="κ", ylab="estimate", ymin=1, ymax=3.2,
    marks=[{"x": 0, "label": "κ = 0: OLS"}, {"x": 1, "label": "κ = 1: 2SLS", "style": "alt"}],
    caption="OLS and 2SLS are two points on one curve. Other members, including LIML, sit at other values of κ (LIML's is usually a little above 1)."))

V.add("s2", anatomy("kclass-anatomy", "The k-class formula with κ as a dial",
    "The estimator is the inverse of X prime times the identity minus kappa M Z times X, then X prime times the identity minus kappa M Z times y. The matrix identity minus kappa M Z is the dial: kappa 0 gives the identity, kappa 1 gives the projection P Z.",
    [("β̂(κ)", "the estimator", "ac"), ("=", None, None), ("[X′(I − κM_Z)X]⁻¹", "κ = 0: X′X;  κ = 1: X′P_Z X", "ok"),
     ("X′(I − κM_Z)Y", "κ = 0: X′Y;  κ = 1: X′P_Z Y", "ok")], at=0,
    caption="The only thing κ does is decide how much of the instrument-residual part M_Z (the part of the data the instruments cannot explain) is subtracted from the cross-products."))
assert abs(beta(F(0)) - F(XY, XX)) < 1e-12

V.add("s6", compare("ols-2sls-liml", "Three members of the k-class family",
    "Three columns: OLS at kappa 0, 2SLS at kappa 1 and LIML or Fuller with kappa chosen by a criterion, on how kappa is set, what each removes and its finite-sample behaviour.",
    [("OLS, κ = 0", "bad", ["Removes nothing from the cross-products", "Uses all variation in X, including the endogenous part", "Inconsistent when X is endogenous"]),
     ("2SLS, κ = 1", "ac", ["Keeps only the instrument-explained part of X", "Consistent with valid, relevant instruments", "Biased toward OLS when instruments are weak or many"]),
     ("LIML / Fuller, κ chosen", "ok", ["κ from a likelihood or eigenvalue criterion", "Fuller shrinks κ a little for better finite-sample behaviour", "Often less median-biased than 2SLS; still needs valid instruments"])],
    at=2, caption="Move left to right and κ moves from 0 to 1 to a data-chosen value."))

# s13: scalar algebra at three values of kappa, exact
assert beta(F(1, 2)) == F(33, 2) / 9 == F(11, 6)
V.add("s13", steps("scalar-three-kappas", "Plug three values of κ into the scalar formula",
    "Three evaluations of the scalar k-class formula with X prime X 12, X prime M X 6, X prime Y 18 and X prime M Y 3: 18 over 12 at kappa 0, 16.5 over 9 at kappa one half, and 15 over 6 at kappa 1.",
    [("κ = 0: nothing subtracted", "The M_Z terms vanish, leaving the OLS ratio.", "β̂(0) = 18/12 = 3/2"),
     ("κ = 1/2: half subtracted", "Numerator 18 − 3/2 = 33/2; denominator 12 − 3 = 9.", "β̂(1/2) = (33/2)/9 = 11/6"),
     ("κ = 1: all of M_Z subtracted", "Numerator 18 − 3 = 15; denominator 12 − 6 = 6. This is the 2SLS ratio.", "β̂(1) = 15/6 = 5/2")],
    at=1, caption="The intermediate value is not the average of the endpoints, but it does lie between them here because the estimate rises steadily with κ."))

# s7: median of the k-class estimate over repeated weak-instrument samples
rng = np.random.default_rng(15); N, n, kz = 2000, 100, 4
Z = rng.standard_normal((N, n, kz)); a = rng.standard_normal((N, n)); v = rng.standard_normal((N, n)); e = rng.standard_normal((N, n))
X = Z @ np.full(kz, 0.12) + a + v; Y = 2 * X + a + e
G = np.einsum('rni,rnj->rij', Z, Z); Zx = np.einsum('rni,rn->ri', Z, X); Zy = np.einsum('rni,rn->ri', Z, Y)
XPX = np.einsum('ri,ri->r', Zx, np.linalg.solve(G, Zx[..., None])[..., 0])
XPY = np.einsum('ri,ri->r', Zx, np.linalg.solve(G, Zy[..., None])[..., 0])
XX_, XY_ = (X * X).sum(1), (X * Y).sum(1)
XMX_, XMY_ = XX_ - XPX, XY_ - XPY
kk = np.round(np.arange(0, 1.01, 0.1), 2)
med = [float(np.median((XY_ - k * XMY_) / (XX_ - k * XMX_))) for k in kk]
assert med[0] > med[10] > 2 and all(med[i] >= med[i + 1] - 0.01 for i in range(len(med) - 1)), med
V.add("s7", chart("kclass-median", "line", "With weak instruments, raising κ from 0 toward 1 pulls the typical estimate back toward the truth",
    "Line chart of the median k-class estimate over 2,000 simulated samples with four weak instruments and a true slope of 2, for kappa from 0 to 1. At kappa 0, OLS, the median is %.2f; at kappa 1, 2SLS, it is %.2f." % (med[0], med[10]),
    [float(k) for k in kk], [series("median of β̂(κ)", med)], at=1, xlab="κ", ylab="median estimate", ymin=1.8, ymax=round(max(med) + 0.1, 1),
    hline=[{"y": 2, "label": "true slope 2"}], marks=[{"x": 0, "label": "OLS"}, {"x": 1, "label": "2SLS", "style": "alt"}],
    caption="The estimate falls steadily from the OLS value to the 2SLS value, but 2SLS still sits above the truth: with weak instruments it is biased toward OLS. LIML and Fuller choose κ from the data to reduce that. No κ rescues an invalid instrument."))

write("seed/lesson_rg15.json", V.out(), "1.1",
      "visuals added (visuals_rg15.py): the scalar k-class path from OLS (1.5) to 2SLS (2.5) with exact endpoints, the k-class anatomy, an OLS/2SLS/LIML comparison and a 2,000-sample simulation of the median estimate against kappa with four weak instruments (fixed seed). Asserts the endpoints, monotonicity in kappa, and the median falling toward the truth.")
