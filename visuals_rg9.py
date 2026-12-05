#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for regression-t9 (identification in simultaneous equations), seed/lesson_rg9.json. Method: docs/VISUALS.md."""
import numpy as np
from fractions import Fraction as F
from visuals_rg_common import *

V = Vis("seed/lesson_rg9.json")

# s1: what OLS of Q on P recovers, as the shock variances change.  demand slope -2, supply slope +1
def slope(vd, vs):
    return F(vd * 1 + vs * (-2)) / F(vd + vs)
cases = [("only demand shocks", F(1), F(0)), ("demand 3× as variable", F(3), F(1)), ("equal", F(1), F(1)),
         ("supply 3× as variable", F(1), F(3)), ("only supply shocks", F(0), F(1))]
sl = [slope(a, b) for _, a, b in cases]
assert sl == [1, F(1, 4), F(-1, 2), F(-5, 4), -2]
rng = np.random.default_rng(3); m = 200000
for (_, a, b), s in zip(cases, sl):                       # simulation agrees with the formula
    ud = rng.standard_normal(m) * float(a)**0.5; us = rng.standard_normal(m) * float(b)**0.5
    P = (ud - us) / 3; Q = P + us                          # fixed exogenous terms drop out
    assert abs(np.cov(P, Q)[0, 1] / P.var() - float(s)) < 0.02
V.add("s1", chart("ols-slope-mix", "bar", "What OLS of Q on P recovers depends on whose shocks dominate",
    "Bar chart of the probability limit of the OLS slope of quantity on price in a market with demand slope minus 2 and supply slope plus 1. It is plus 1, the supply slope, if only demand shocks occur; minus 2, the demand slope, if only supply shocks occur; and in between otherwise, minus 0.5 when the shocks have equal variance.",
    list(range(1, 6)), [series("plim of the OLS slope", sl)], at=2, xlabels=["demand only", "demand ×3", "equal", "supply ×3", "supply only"],
    ylab="OLS slope of Q on P", xlab="variance of the shocks", ymin=-2.5, ymax=1.5, hline=[{"y": 1, "label": "supply slope"}, {"y": -2, "label": "demand slope"}],
    caption="The regression recovers neither structural slope except in the two extreme cases. In general it returns a blend of the demand and supply slopes, weighted by the shock variances. That is the identification problem in one chart."))

# s2: reduced form anatomy (symbolic; check with random parameters)
rngf = np.random.default_rng(1)
for _ in range(20):
    a0, a1, a2, b0, b1, b3, Y, W, ud, us = rngf.integers(1, 9, 10).astype(float) * rngf.choice([-1, 1], 10)
    if abs(a1 - b1) < 1e-9: continue
    P = (b0 - a0) / (a1 - b1) - a2 / (a1 - b1) * Y + b3 / (a1 - b1) * W + (us - ud) / (a1 - b1)
    assert abs((a0 + a1 * P + a2 * Y + ud) - (b0 + b1 * P + b3 * W + us)) < 1e-8
V.add("s2", anatomy("reduced-form", "A reduced-form coefficient is a mixture of structural parameters",
    "The reduced-form price equation P equals pi zero plus pi one times Y plus pi two times W plus v, where pi one is minus alpha two over alpha one minus beta one and pi two is beta three over alpha one minus beta one, each mixing parameters from both the demand and supply equations.",
    [("P", "the endogenous variable", "dim"), ("=", None, None), ("π₁Y", "π₁ = −α₂/(α₁ − β₁): demand's own parameter, rescaled by both slopes", "ac"), ("+", None, None),
     ("π₂W", "π₂ = β₃/(α₁ − β₁): supply's parameter, rescaled by both slopes", "och"), ("+", None, None), ("v", "mixes both structural errors", "bad")], at=2,
    caption="Estimating π₁ and π₂ by OLS is easy. Getting α₁ out of them is the identification question: the π's are known, the α's and β's must be solved for."))

# s6: supply shifters trace the demand curve (demand Q = 16 - 2P at Y = 1, supply Q = 1 + P + 3W)
Pg = grid(0, 8, 40)
dem = [16 - 2 * p for p in Pg]
frames = []
for W in (0, 1, 2, 3):
    Pst = F(15 - 3 * W, 3); Qst = 16 - 2 * Pst
    assert Pst == 5 - W and Qst == 6 + 2 * W and Qst == 1 + Pst + 3 * W
    sup = [1 + p + 3 * W for p in Pg]; assert max(sup) <= 20 and min(dem) >= 0
    frames.append(frame("W = %d" % W, [dem, sup], "W = %d: supply sits higher by 3W and the market clears at price %s and quantity %s. The point has slid along the demand curve." % (W, fs(Pst), fs(Qst)),
                        marks=[{"x": float(Pst), "label": "P = %s" % fs(Pst)}]))
V.add("s6", chart("supply-shifter", "line", "A variable in supply only moves the market along the demand curve",
    "Line chart over price of a fixed demand curve Q = 16 minus 2P, and a supply curve Q = 1 + P + 3W that shifts up as W goes from 0 to 3. The equilibrium price moves from 5 to 4, 3 and 2 and each equilibrium lies on the demand curve.",
    Pg, [series("demand, Q = 16 − 2P (Y fixed)", dem), series("supply, Q = 1 + P + 3W", frames[0]["series"][1]["y"], "alt")], at=2,
    xlab="price P", ylab="quantity Q", ymin=0, ymax=20, frames=frames, ms=1500, marks=[{"x": 5, "label": "P = 5"}],
    caption="Press play. W appears only in supply, so it shifts supply and leaves demand alone. The equilibria it produces all lie on the demand curve, which is why an excluded variable identifies the demand slope."))

V.add("s6", compare("order-classes", "The order condition sorts equations into three classes",
    "Three columns: k less than m is underidentified, k equal to m is exactly identified by order, and k greater than m is overidentified by order, with a market example for each. In every case the rank condition must still hold.",
    [("k < m: under", "bad", ["Fewer excluded exogenous variables than endogenous right-hand variables", "Example: demand with P, Y, W all in it, and nothing excluded", "Cannot be identified; no rank check can save it"]),
     ("k = m: exactly", "ok", ["One excluded exogenous variable per endogenous regressor", "Example: demand with P and Y, excludes W", "Identified if the rank condition holds"]),
     ("k > m: over", "och", ["More exclusions than needed", "Example: demand with P, excludes W and a second cost variable", "Identified if rank holds; the extra exclusion can be tested"])],
    at=1, caption="Count only the excluded exogenous variables. Included ones are not instruments for this equation."))

# s7: order passes, rank fails
good = np.array([[2, 4], [1, 3]]); bad = np.array([[3, 6], [1, 2]])
assert np.linalg.matrix_rank(good) == 2 and np.linalg.matrix_rank(bad) == 1
assert round(np.linalg.det(good)) == 2 and round(np.linalg.det(bad)) == 0
V.add("s7", compare("rank-pass-fail", "Two exclusions each time, two different outcomes",
    "Two columns. A coefficient matrix with rows (2, 4) and (1, 3) has determinant 2 and rank 2, so two independent directions identify two endogenous coefficients. A matrix with rows (3, 6) and (1, 2) has determinant 0 and rank 1, so the second column adds nothing.",
    [("Rank 2: identified", "ok", ["Matrix [[2, 4], [1, 3]]", "Determinant 2 ≠ 0: the columns point in different directions", "Two exclusions give two independent equations for two unknown coefficients"]),
     ("Rank 1: not identified", "bad", ["Matrix [[3, 6], [1, 2]]", "Determinant 0: the second column is twice the first", "Two exclusions carry one piece of information; order passes, rank fails"])],
    at=1, caption="The order condition counts exclusions. The rank condition asks whether they are independent."))

write("seed/lesson_rg9.json", V.out(), "1.1",
      "visuals added (visuals_rg9.py): the OLS slope of Q on P against shock mix (exact formula, checked by a 200,000-draw simulation), the reduced-form anatomy, an animated supply shifter tracing the demand curve, an order-condition comparison and a rank pass/fail comparison. Asserts the five slopes 1, 1/4, -1/2, -5/4, -2, the equilibria 5 - W, and determinants 2 and 0.")
