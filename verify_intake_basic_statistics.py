"""Checks the new figures added to designt2 (critical difference) and
probabilityt13 (regression coefficients and the angle between the lines).
Standard library only."""
import math
import random
from fractions import Fraction as F

# ---------- critical difference, on the RBD data of designt2 scene s5 ----------
y = [[8, 11, 9], [10, 12, 11], [7, 10, 9], [11, 13, 12]]  # rows = blocks
b, a = len(y), len(y[0])
G = sum(map(sum, y))
CF = F(G * G, a * b)
sst = sum(v * v for r in y for v in r) - CF
T = [sum(r[j] for r in y) for j in range(a)]
sstr = F(sum(t * t for t in T), b) - CF
ssb = F(sum(sum(r) ** 2 for r in y), a) - CF
df = (a - 1) * (b - 1)
ems = (sst - sstr - ssb) / df
assert ems == F(5, 36) and df == 6 and (sstr / (a - 1)) / ems == 45
means = [F(t, b) for t in T]
assert means == [9, F(23, 2), F(41, 4)]


def t_cdf(x, v, n=4000):
    """Student t CDF for x >= 0 by Simpson's rule."""
    c = math.gamma((v + 1) / 2) / (math.sqrt(v * math.pi) * math.gamma(v / 2))
    f = lambda u: c * (1 + u * u / v) ** (-(v + 1) / 2)
    h = x / n
    s = f(0) + f(x) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, n))
    return 0.5 + s * h / 3


def t_quantile(p, v):
    lo, hi = 0.0, 100.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_cdf(mid, v) < p else (lo, mid)
    return lo


tcrit = t_quantile(0.975, df)
assert round(tcrit, 3) == 2.447
var_d = 2 * ems / b
assert var_d == F(5, 72)
sed = math.sqrt(var_d)
cd = tcrit * sed
assert round(sed, 4) == 0.2635 and round(cd, 3) == 0.645
diffs = [means[1] - means[0], means[2] - means[0], means[1] - means[2]]
assert diffs == [F(5, 2), F(5, 4), F(5, 4)]
assert all(d > cd for d in diffs)
# unequal replication reduces to the equal-replication form when r_i = r_j
assert ems * (F(1, b) + F(1, b)) == var_d
# guided check in the scene: EMS = 8, r = 4 gives SE(d) = 2
assert math.sqrt(2 * 8 / 4) == 2.0

# ---------- two regression coefficients and the angle between the lines ----------
r, sx, sy = 0.6, 2.0, 3.0
byx, bxy = r * sy / sx, r * sx / sy
assert math.isclose(byx, 0.9) and math.isclose(bxy, 0.4)
assert math.isclose(byx * bxy, r * r)
tan_formula = (1 - r * r) / abs(r) * sx * sy / (sx * sx + sy * sy)
assert math.isclose(tan_formula, 32 / 65)
# independent route: direction angles of both lines in the (x, y) plane
angle = math.atan(1 / bxy) - math.atan(byx)
assert math.isclose(math.tan(angle), tan_formula)
assert round(math.degrees(angle), 1) == 26.2

random.seed(1)
for _ in range(20000):
    rr = random.choice([-1, 1]) * random.uniform(0.01, 0.999)
    u, v = random.uniform(0.1, 10), random.uniform(0.1, 10)
    p, q = rr * v / u, rr * u / v
    assert min(abs(p), abs(q)) <= 1 + 1e-12
    assert abs((p + q) / 2) >= abs(rr) - 1e-12
    gap = abs(math.atan(1 / q) - math.atan(p))
    gap = min(gap, math.pi - gap)
    assert math.isclose(math.tan(gap), (1 - rr * rr) / abs(rr) * u * v / (u * u + v * v),
                        rel_tol=1e-7, abs_tol=1e-9)

# question in the scene: slopes -0.8 and -0.45 give r = -0.6
assert math.isclose(-math.sqrt(0.8 * 0.45), -0.6)

print("intake basic statistics: all checks passed")
