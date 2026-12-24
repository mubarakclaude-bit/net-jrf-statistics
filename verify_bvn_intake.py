#!/usr/bin/env python3
"""Checks every number added to multivariatet1 from the BVN intake (bivariate normal derivations and examples)."""
import json, math
from fractions import Fraction as F
from pathlib import Path
R = Path(__file__).resolve().parent
L = json.loads((R / "seed/lesson_multivariate_t1.json").read_text(encoding="utf-8"))
assert L["id"] == "multivariatet1" and [s["id"] for s in L["scenes"] if s.get("ext")] == ["s16", "s17"]
txt = json.dumps(L, ensure_ascii=False)
Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))

# 1. Density integrates to 1 (numeric, rho=0.6, sigma1=5, sigma2=4, means 10,20).
m1, m2, s1, s2, r = 10, 20, 5, 4, 0.6
def f(x, y):
    u, v = (x - m1) / s1, (y - m2) / s2
    return math.exp(-(u*u - 2*r*u*v + v*v) / (2*(1 - r*r))) / (2*math.pi*s1*s2*math.sqrt(1 - r*r))
h = 0.25; tot = 0; cov = 0; mgf = 0; t1, t2 = 0.05, -0.03
for i in range(-160, 161):
    for j in range(-160, 161):
        x, y = m1 + i*h, m2 + j*h
        p = f(x, y) * h * h
        tot += p; cov += (x-m1)*(y-m2)*p; mgf += math.exp(t1*x + t2*y)*p
assert abs(tot - 1) < 1e-6
assert abs(cov - r*s1*s2) < 1e-4          # Cov = rho s1 s2 = 12
closed = math.exp(m1*t1 + m2*t2 + 0.5*(s1**2*t1**2 + s2**2*t2**2 + 2*r*s1*s2*t1*t2))
assert abs(mgf - closed) < 1e-6
# Completing the square identity: u^2-2ruv+v^2 = (u-rv)^2 + (1-r^2)v^2 at a test point.
u, v = 0.7, -1.3
assert abs((u*u - 2*r*u*v + v*v) - ((u - r*v)**2 + (1 - r*r)*v*v)) < 1e-12
# (a^2(1-r^2)+(b+ar)^2) = a^2+b^2+2rab
a, b = 0.9, -0.4
assert abs(a*a*(1-r*r) + (b + a*r)**2 - (a*a + b*b + 2*r*a*b)) < 1e-12

# 2. Worked example: rho and parameters from conditionals.
# s1^2=25, s2^2=16, Var(X|Y)=16 -> rho^2 = 1-16/25 = 9/25; E(X|Y=24)=13, mu1=10, mu2=20.
assert 1 - F(16, 25) == F(9, 25)
rho = F(3, 5)
assert 10 + rho*F(5, 4)*(24 - 20) == 13          # positive sign, since 13 > 10 with Y above its mean
assert 10 - rho*F(5, 4)*(24 - 20) == 7           # the negative root would give 7, not 13
p = Phi(1) - Phi(-1)                             # X|Y=24 ~ N(13,16): 9<X<17 is +-1 sd
assert abs(p - 0.6827) < 5e-5

# 3. Exponent reading: mu=(1,-2), s1^2=4, s2^2=9, rho=1/2.
s1sq, s2sq, rr = F(4), F(9), F(1, 2)
k = 1 - rr**2
assert k == F(3, 4)
assert 1/(2*s1sq*k) == F(1, 6)
assert 1/(2*s2sq*k) == F(2, 27)
assert rr/(math.isqrt(36)*k) == F(1, 9)           # rho/(s1 s2 (1-rho^2)), s1 s2 = 6
assert (F(1, 6)/F(2, 27)) == s2sq/s1sq            # ratio of squared coefficients
assert (F(1, 9)**2) / (F(1, 6)*F(2, 27)) == 1     # cross^2 / (a*c)... check below with rho
# cross^2/(coef_x*coef_y) = 4 rho^2 ... here (1/81)/(1/81)=1 -> 4*rho^2 = 1 -> rho^2 = 1/4
assert 4*rr**2 == 1
c = 1/(2*math.pi*6*math.sqrt(0.75)); assert abs(c - 1/(6*math.pi*math.sqrt(3))) < 1e-15
assert abs(c - 0.030629) < 1e-6

# 4. P(X-Y>0): mu=(5,3), s1^2=9, s2^2=4, rho=1/2 -> Var=9+4-2*(1/2)*6=7, mean 2.
var = 9 + 4 - 2*0.5*3*2
assert var == 7
pr = 1 - Phi((0 - 2)/math.sqrt(7))
assert abs(pr - 0.7752) < 5e-4, pr

# 5. The lesson text contains the figures used.
for s in ["0.6827", "≈ 0.775", "N(13,16)", "ρσ₁σ₂", "6π√3"]:
    assert s in txt, s
print("ok", round(pr, 4), round(p, 4))
