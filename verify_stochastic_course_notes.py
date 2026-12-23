"""Checks every number added to the lessons from the learning source "Stochastic Processes Course Notes".

Each value is computed exactly with fractions and, where possible, by a second route
(enumeration, convolution or polynomial composition) that does not use the formula being taught.
"""
from fractions import Fraction as F
from itertools import product
from math import comb, exp, factorial, isclose, sqrt

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    assert cond, label


def add(a, b):
    n = max(len(a), len(b))
    return [(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)]


def mul(a, b, cap=None):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out if cap is None else out[:cap]


def compose(outer, inner, cap=None):
    out, power = [0], [F(1)]
    for c in outer:
        out = add(out, [c * v for v in power])
        power = mul(power, inner, cap)
    return out if cap is None else out[:cap]


def moments(pmf):
    m = sum(k * p for k, p in enumerate(pmf))
    return m, sum(k * k * p for k, p in enumerate(pmf)) - m * m


# --- probabilityt8: continuity of probability -------------------------------------------------
p = F(1, 3)
for n in range(1, 8):
    seqs = list(product([1, 0], repeat=n))
    weight = lambda s: p ** sum(s) * (1 - p) ** (n - sum(s))
    ok(sum(weight(s) for s in seqs if all(s)) == p ** n, "all heads in the first n")
    ok(sum(weight(s) for s in seqs if any(s)) == 1 - (1 - p) ** n, "a head within n")
ok(float(p ** 40) < 1e-18 and 1 - float((1 - p) ** 100) > 1 - 1e-15, "limits 0 and 1")

# --- probabilityt6: distribution functions ----------------------------------------------------
cdf = lambda x: 0 if x <= 1 else 1 - F(1) / F(x) ** 3
ok(cdf(2) - cdf(F(3, 2)) == F(37, 216), "P(1.5<X<=2)")
# midpoint rule on the density 3/x^4, independent of the CDF
h = 0.5 / 20000
ok(isclose(sum(3 / (1.5 + (i + .5) * h) ** 4 * h for i in range(20000)), 37 / 216, abs_tol=1e-8), "integral")
pm = {0: F(2, 10), 1: F(5, 10), 2: F(3, 10)}
prob = lambda cond: sum(v for k, v in pm.items() if cond(k))
ok(prob(lambda k: 0 < k <= 2) == F(8, 10), "(0,2]")
ok(prob(lambda k: 0 <= k <= 2) == 1, "[0,2]")
ok(prob(lambda k: 0 < k < 2) == F(5, 10), "(0,2)")
ok(prob(lambda k: 0 <= k < 2) == F(7, 10), "[0,2)")

# --- probabilityt3: randomly stopped sums -----------------------------------------------------
claim = [F(0), F(5, 10), F(3, 10), 0, 0, F(2, 10)]
ex, vx = moments(claim)
ok((ex, vx, vx + ex ** 2) == (F(21, 10), F(229, 100), F(67, 10)), "claim moments")
ok((6 * ex, 6 * vx + 6 * ex ** 2) == (F(126, 10), F(402, 10)), "compound Poisson")
# numerical mixture over N ~ Poisson(6), building the law of T by repeated convolution
fx = [float(v) for v in claim]
law, m1, m2 = [1.0], 0.0, 0.0
for n in range(60):
    w = exp(-6) * 6 ** n / factorial(n)
    m1 += w * sum(k * v for k, v in enumerate(law))
    m2 += w * sum(k * k * v for k, v in enumerate(law))
    law = mul(law, fx)
ok(isclose(m1, 12.6, abs_tol=1e-8) and isclose(m2 - m1 ** 2, 40.2, abs_tol=1e-6), "mixture check")
# N ~ Binomial(10, 0.4), exact through PGF composition
bn = [comb(10, k) * F(4, 10) ** k * F(6, 10) ** (10 - k) for k in range(11)]
ok(moments(compose(bn, claim)) == (F(84, 10), F(19744, 1000)), "binomial-stopped sum")
ok(4 * vx == F(916, 100) and F(24, 10) * ex ** 2 == F(10584, 1000), "two terms")

# --- stochastict8: PGF toolkit ----------------------------------------------------------------
g = [F(1, 10), 0, F(6, 10), F(3, 10)]
ok(sum(g) == 1, "pmf")
d1 = sum(k * c for k, c in enumerate(g))
d2 = sum(k * (k - 1) * c for k, c in enumerate(g))
ok((d1, d2, d2 + d1 - d1 ** 2) == (F(21, 10), 3, F(69, 100)), "factorial moments")
ok(moments(g) == (F(21, 10), F(69, 100)), "direct moments")
pois = lambda lam, k: exp(-lam) * lam ** k / factorial(k)
for t in range(12):
    ok(isclose(sum(pois(2, i) * pois(3, t - i) for i in range(t + 1)), pois(5, t)), "Poisson sum")
for s in (-0.5, 0.3, 1.0):
    ok(isclose(sum(pois(4, k) * s ** k for k in range(80)), exp(4 * (s - 1))), "Poisson PGF")
    ok(isclose(sum(.8 * .2 ** k * s ** k for k in range(200)), .8 / (1 - .2 * s)), "geometric PGF")

# --- stochastict8: PGF of a randomly stopped sum ----------------------------------------------
theta, pp = F(3, 4), F(2, 5)
for t in range(6):
    direct = sum(float((1 - theta) * theta ** n * comb(n, t) * pp ** t * (1 - pp) ** (n - t))
                 for n in range(t, 400))
    ok(isclose(direct, float(F(5, 11) * F(6, 11) ** t), rel_tol=1e-9), "geometric thinning")
ok((1 - theta * (1 - pp), theta * pp) == (F(55, 100), F(3, 10)), "denominator")
ok(F(25, 100) / F(55, 100) == F(5, 11) and F(3, 10) / F(55, 100) == F(6, 11), "reduction")
ok(F(6, 11) / F(5, 11) == theta / (1 - theta) * pp == F(6, 5), "mean")

# --- stochastict8: n-fold iterate and variance ------------------------------------------------
f = [F(1, 4), F(1, 2), F(1, 4)]
f2 = compose(f, f)
ok(f2 == [F(c, 64) for c in (25, 20, 14, 4, 1)], "f2 coefficients")
brute = [F(0)] * 5
for z1 in range(3):
    for kids in product(range(3), repeat=z1):
        w = f[z1]
        for k in kids:
            w *= f[k]
        brute[sum(kids)] += w
ok(brute == f2, "enumeration of Z2")
ok(compose(f2, f) == compose(f, f2), "two orders of composition")


def iterate(off, n):
    out = [F(0), F(1)]
    for _ in range(n):
        out = compose(out, off)
    return out


bino = [F(16, 100), F(48, 100), F(36, 100)]
m, v = moments(bino)
ok((m, v) == (F(6, 5), F(12, 25)), "offspring moments")
for n in range(1, 5):
    ok(moments(iterate(bino, n)) == (m ** n, v * m ** (n - 1) * (1 - m ** n) / (1 - m)), "variance, m != 1")
ok(moments(iterate(bino, 3))[1] == F(2515968, 1000000), "V3")
ok((v * m ** 2, 1 + m + m ** 2) == (F(6912, 10000), F(364, 100)), "V3 factors")
ok(moments(f) == (1, F(1, 2)), "critical offspring")
for n in range(1, 6):
    ok(moments(iterate(f, n)) == (1, F(n, 2)), "variance, m = 1")

# --- stochastict8: extinction time ------------------------------------------------------------
half = lambda s: F(1, 2) / (1 - F(1, 2) * s)
for s in (F(0), F(1, 3), F(7, 10)):
    val = s
    for n in range(1, 12):
        val = half(val)
        ok(val == (n - (n - 1) * s) / (n + 1 - n * s), "closed form, p = 1/2")
for n in range(1, 30):
    qn, prev = F(n, n + 1), F(n - 1, n)
    ok(qn - prev == F(1, n * (n + 1)), "P(T=n)")
    ok(1 - prev == F(1, n), "P(T>=n)")
ok([F(1, n * (n + 1)) for n in (1, 2, 3)] == [F(1, 2), F(1, 6), F(1, 12)], "first values")
pg = F(3, 5)
mg = (1 - pg) / pg
for s in (F(0), F(1, 4), F(9, 10)):
    val = s
    for n in range(1, 10):
        val = pg / (1 - (1 - pg) * val)
        closed = ((mg ** n - 1) - mg * (mg ** (n - 1) - 1) * s) / ((mg ** (n + 1) - 1) - mg * (mg ** n - 1) * s)
        ok(val == closed, "closed form, p != 1/2")
ok(pg / (1 - (1 - pg) * pg) == F(15, 19), "q2")
ok(F(15, 19) - F(3, 5) == F(18, 95), "P(T=2)")
pb = F(7, 10)
for n in range(1, 10):
    qn = iterate([1 - pb, pb], n)[0]
    ok(qn == 1 - pb ** n, "binary splitting")
    ok(qn - iterate([1 - pb, pb], n - 1)[0] == (1 - pb) * pb ** (n - 1), "binary extinction time")


# --- stochastict6: PGF of the first reaching time ---------------------------------------------
def first_hit(target, steps, p_up):
    """P(first arrival at `target` happens at step t), by dynamic programming over paths."""
    dist, out = {0: F(1)}, [F(0)]
    for _ in range(steps):
        new, hit = {}, F(0)
        for x, w in dist.items():
            for y, pr in ((x + 1, p_up), (x - 1, 1 - p_up)):
                if y == target:
                    hit += w * pr
                else:
                    new[y] = new.get(y, 0) + w * pr
        dist = new
        out.append(hit)
    return out


h1 = first_hit(1, 11, F(1, 2))
ok([h1[t] for t in (1, 3, 5, 7)] == [F(1, 2), F(1, 8), F(1, 16), F(5, 128)], "first-passage probabilities")
ok(all(h1[t] == 0 for t in range(0, 12, 2)), "even times impossible")
# the series satisfies H = s/2 + (s/2) H^2 term by term
rhs = add([0, F(1, 2)], mul([0, F(1, 2)], mul(h1, h1)))
ok(rhs[:12] == h1, "quadratic")
h2 = first_hit(2, 11, F(1, 2))
ok(mul(h1, h1)[:12] == h2, "T02 has PGF H^2")
ok((h2[2], h2[4]) == (F(1, 4), F(1, 8)), "T02 values")
for s in (0.2, 0.6, 0.9):
    ser = sum(float(c) * s ** t for t, c in enumerate(first_hit(1, 61, F(1, 2))))
    ok(isclose(ser, (1 - sqrt(1 - s * s)) / s, abs_tol=1e-3 if s > .8 else 1e-9), "closed form")
ok((1 + sqrt(1 - 1e-8)) / 1e-4 > 1e4, "plus root blows up at 0")
for pu in (F(3, 10), F(7, 10)):
    qd = 1 - pu
    series = first_hit(1, 21, pu)
    ok(add([0, pu], mul([0, qd], mul(series, series)))[:22] == series, "biased quadratic")
    at_one = (1 - sqrt(float(1 - 4 * pu * qd))) / float(2 * qd)
    ok(isclose(at_one, float(min(1, pu / qd))), "H(1)")
ok(F(3, 10) / F(7, 10) == F(3, 7), "reach probability at p = 0.3")

print(f"ALL {checks} CHECKS PASSED")
