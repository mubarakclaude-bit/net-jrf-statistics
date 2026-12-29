#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for timeseries-t3 (Yule-Walker equations), seed/lesson_ts3.json. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_ts import *

VIS = {}

# s1 body[4]: rho_2 = phi_2 (direct) + phi_1 rho_1 (indirect)
p1, p2 = F(3, 5), F(3, 10)
rh = ar_acf([p1, p2], 2)
assert r(rh[1], 3) == 0.857 and rh[2] == p2 + p1 * rh[1] and r(p1 * rh[1], 3) == 0.514 and r(rh[2], 4) == 0.8143
VIS["s1"] = [anatomy("two-routes", "Why ρ₂ is not φ₂: a direct route and an indirect one",
    "The identity rho two equals phi two plus phi one times rho one, labelled: phi two is the direct effect of two periods ago, 0.30, and phi one times rho one is the indirect effect through yesterday, 0.514, for phi equal 0.6 and 0.3.",
    [("ρ₂", "0.814 in all, for φ = (0.6, 0.3)", "dim"), ("=", None, None), ("φ₂", "direct: two periods ago acts on today, 0.300", "ac"), ("+", None, None),
     ("φ₁ρ₁", "indirect: two periods ago acts on yesterday, which acts on today, 0.514", "och")], at=4,
    caption="The Yule–Walker equations are this bookkeeping. ρ₁ = 0.857 is bigger than φ₁ = 0.6 for the same reason: lag 1 also carries part of the lag-2 effect.")]

# s2 blocks[3]: Yule-Walker solved for AR(2), exact
r1, r2 = F(7, 10), F(2, 5)
f1 = r1 * (1 - r2) / (1 - r1 * r1)
f2 = (r2 - r1 * r1) / (1 - r1 * r1)
assert (f1, f2) == (F(14, 17), F(-3, 17))
assert r1 == f1 + f2 * r1 and r2 == f1 * r1 + f2           # both Yule-Walker equations hold exactly
VIS["s2"] = [steps("solve-ar2", "Solving the AR(2) Yule–Walker system for ρ₁ = 0.7 and ρ₂ = 0.4",
    "Four steps: write the two equations, solve for the two coefficients with the common denominator one minus rho one squared, notice that the second coefficient is negative because rho two is below rho one squared, and check.",
    [("Write the two equations", "k = 1 and k = 2, with ρ₀ = 1 and ρ₋₁ = ρ₁.", "0.7 = φ₁ + 0.7φ₂,   0.4 = 0.7φ₁ + φ₂"),
     ("Common denominator", "1 − ρ₁² = 1 − 0.49 = 0.51, which is positive.", "φ₁ = ρ₁(1 − ρ₂)/(1 − ρ₁²) = 0.7(0.6)/0.51 = 0.8235"),
     ("The second coefficient", "The sign is the sign of ρ₂ − ρ₁² = 0.4 − 0.49 = −0.09.", "φ₂ = (ρ₂ − ρ₁²)/(1 − ρ₁²) = −0.09/0.51 = −0.1765"),
     ("Check against both equations", "Substitute back.", "0.8235 + 0.7(−0.1765) = 0.7000,   0.7(0.8235) − 0.1765 = 0.4000")],
    at=3, caption="Both correlations are comfortably positive and φ₂ is still negative. The sign comes from ρ₂ against ρ₁², not from ρ₂ alone."),
  ]

# s2 blocks[5]: sign rule, phi2 against rho2 at rho1 = 0.7
rho2s = [F(k, 50) for k in range(0, 51)]
phi2 = lambda x: (x - r1 * r1) / (1 - r1 * r1)
assert phi2(r1 * r1) == 0 and phi2(F(2, 5)) < 0 and phi2(F(3, 5)) > 0
assert all((phi2(x) > 0) == (x > r1 * r1) for x in rho2s)
VIS["s2"].append(chart("sign-rule", "line", "The sign of φ₂ is decided by ρ₂ against ρ₁²",
    "Line chart of phi two against rho two for rho one equal to 0.7. It is a straight rising line that crosses zero at rho two equal to 0.49, which is rho one squared. At rho two 0.4 it is minus 0.1765.",
    rho2s, [series("φ₂ = (ρ₂ − ρ₁²)/(1 − ρ₁²), with ρ₁ = 0.7", [phi2(x) for x in rho2s])], at=5, xlab="ρ₂", ylab="φ₂",
    hline=[{"y": 0, "label": "φ₂ = 0"}], marks=[{"x": 0.49, "label": "ρ₂ = ρ₁² = 0.49"}, {"x": 0.4, "label": "ρ₂ = 0.4"}],
    caption="Left of 0.49 the line is below zero: ρ₂ is smaller than ρ₁², so φ₂ is negative even though ρ₂ itself is positive. At exactly 0.49 it is an AR(1)."))

# s6 blocks[2]: the AR(2) edge seen from the side
xs = [F(k, 10) for k in range(-20, 21)]
VIS["s6"] = [chart("ar2-ceiling", "line", "For each φ₁, how high may φ₂ go? The ceiling is 1 − |φ₁|",
    "Line chart of the largest stationary phi two, one minus the absolute value of phi one, against phi one from minus 2 to 2, with the floor at minus 1. At phi one equal to 1 the ceiling is 0, so a pair like (1.0, 0.1) fails.",
    xs, [series("ceiling: φ₂ < 1 − |φ₁|", [1 - abs(a) for a in xs]), series("floor: φ₂ > −1", [F(-1)] * len(xs), "alt")], at=3,
    xlab="φ₁", ylab="φ₂", ymin=-1.2, ymax=1.2, marks=[{"x": 1, "label": "φ₁ = 1: ceiling 0"}],
    caption="φ₁ can be as large as 2 if φ₂ is pushed to −1. Checking |φ₁| < 1 alone, as for an AR(1), would wrongly reject much of the triangle.")]
assert 1 - abs(F(1)) == 0 and 1 - abs(F(2)) == -1

# s11 blocks[2]: PACF = last coefficient of the order-k fit; AR(2) (0.6, 0.3)
K = 4
rh = ar_acf([p1, p2], K)
fits = []
for k in range(1, K + 1):
    # solve the order-k Yule-Walker system exactly (Gauss elimination on Fractions)
    n = k
    A = [[rh[abs(i - j)] for j in range(n)] + [rh[i + 1]] for i in range(n)]
    for c in range(n):
        piv = next(i for i in range(c, n) if A[i][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        A[c] = [x / A[c][c] for x in A[c]]
        for i in range(n):
            if i != c:
                A[i] = [x - A[i][c] * y for x, y in zip(A[i], A[c])]
    fits.append([A[i][n] for i in range(n)])
pa = pacf_dl(rh, K)
assert [f[-1] for f in fits] == pa and fits[1] == [p1, p2] and fits[2][2] == 0 and fits[3][3] == 0 and r(pa[0], 3) == 0.857
frames = [frame("order %d" % (k + 1), [fits[k] + [F(0)] * (K - k - 1)],
                "Order %d fit: coefficients %s. The last one, %s, is the PACF at lag %d." % (k + 1, ", ".join(str(r(c, 3)) for c in fits[k]), r(fits[k][-1], 3), k + 1)) for k in range(K)]
VIS["s11"] = [chart("pacf-last-coefficient", "bar", "Fit AR(1), AR(2), AR(3), AR(4) to an AR(2): the newest coefficient is the PACF",
    "Bar chart of the coefficients of AR fits of order 1 to 4 to a process with phi equal 0.6 and 0.3, animated over the order. The order 1 fit gives 0.857. The order 2 fit gives 0.6 and 0.3. The order 3 and 4 fits give zero for every new coefficient.",
    [1, 2, 3, 4], [series("fitted coefficients", frames[0]["series"][0]["y"])], at=2, xlab="lag", ylab="coefficient", ymin=-0.1, ymax=1, frames=frames, ms=2000,
    caption="At order 3 and 4 the new coefficient is zero while the first two do not move. That zero is the PACF cutting off at lag 2.")]

# s14 blocks[1]: R phi = r in matrix form, AR(2)
R = [[1, r1], [r1, 1]]
det = 1 - r1 * r1
assert det == F(51, 100) and f1 == (R[1][1] * r1 - R[0][1] * r2) / det and f2 == (-R[1][0] * r1 + R[0][0] * r2) / det
VIS["s14"] = [anatomy("matrix-form", "The Yule–Walker system as one matrix equation, for an AR(2)",
    "The equation R times phi equals r, with R the two by two matrix with ones on the diagonal and rho one off it, phi the coefficient vector and r the vector of rho one and rho two. The determinant is one minus rho one squared.",
    [("[[1, ρ₁], [ρ₁, 1]]", "R: ones on the diagonal, constant along each diagonal (Toeplitz)", "ac"), ("·", None, None), ("(φ₁, φ₂)′", "the unknowns", "ok"),
     ("=", None, None), ("(ρ₁, ρ₂)′", "the first p autocorrelations", "och"), ("det R = 1 − ρ₁²", "the shared denominator of both solutions, nonzero unless |ρ₁| = 1", "dim")],
    at=1, caption="Inverting the 2 × 2 matrix gives the two closed forms of section 4. With ρ₁ = 0.7 the determinant is 0.51.")]

write("seed/lesson_ts3.json", VIS, "1.16",
      "visuals added (visuals_ts3.py) — the direct and indirect routes of rho2, the AR(2) solve with exact checks, the sign of phi2 against rho2, "
      "the stationarity ceiling, an animated fit of AR orders 1 to 4 showing the PACF as the last coefficient, and the matrix form. "
      "Asserts rho2 = phi2 + phi1 rho1 (0.8143), phi = (14/17, -3/17) satisfying both equations, the sign of phi2 on a grid, "
      "the order-k solutions equal the Durbin-Levinson PACF, and det R = 0.51.")
