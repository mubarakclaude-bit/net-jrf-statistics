#!/usr/bin/env python3
"""Every number in the passages teach_gaps2.py added to four lessons (December 2026), by exact arithmetic, simulation-free enumeration or least squares.

Run from the repository root:  python verify_lesson_gaps2.py"""
import itertools as it, math, statistics as st
from fractions import Fraction as F
import numpy as np
def near(a, b, t=5e-5): assert abs(a - b) <= t, (a, b)

# design-t2: relative efficiency. The formula equals the average CRD error variance over random re-allocations of treatment-free plots.
assert F(6, 6) == F(10, 10) == 1 and F(10, 6) == F(5, 3) and 10 - 6 == 4 and F(20) / F(5, 4) == 16
SSB = (28**2 + 33**2 + 26**2 + 36**2) / F(3) - F(123**2, 12); assert SSB == F(251, 12)
MSE = F(5, 36); a, b = 3, 4
s2 = (SSB + b * (a - 1) * MSE) / (a * b - 1); near(float(s2), 2.0025); assert s2 / MSE == F(793, 55); near(793 / 55, 14.4, .05); near(5 / 36, .1389)
# plots = block effect + error with E(error MS) = MSE: the pooled variance of the ab plots, blocks ignored, has mean [SSB + b(a-1)MSE]/(ab-1)
rng = np.random.default_rng(1); blk = rng.normal(0, 2, 5); e = rng.normal(0, 1, (4, 5)); y = blk + e
ssb = 4 * ((y.mean(0) - y.mean()) ** 2).sum(); sse = ((y - y.mean(0)) ** 2).sum(); mse = sse / (5 * 3)
near((ssb + 5 * 3 * mse) / 19, y.var(ddof=1), 1e-9)     # uniformity data: exactly the variance a CRD would face
# Latin square, rows as the only blocks: columns go back into error, p-1 df of columns + (p-1)^2 of the rest
p = 5; z = rng.normal(0, 1, (p, p)) + rng.normal(0, 2, p); r, c, g = z.mean(1), z.mean(0), z.mean()
ssc = p * ((c - g) ** 2).sum(); rest = ((z - r[:, None] - c + g) ** 2).sum(); msc, m2 = ssc / (p - 1), rest / (p - 1) ** 2
rbd = ((z - r[:, None]) ** 2).sum() / (p * (p - 1)); near((msc + (p - 1) * m2) / p, rbd, 1e-9)
assert (3 - 1) * (3 - 1) == 4 and (3 - 1) * (3 - 2) == 2

# design-t4: Fisher's inequality
v, b_, r_, k, lam = 16, 8, 3, 6, 1; assert b_ * k == v * r_ == 48 and lam * (v - 1) == r_ * (k - 1) == 15 and b_ < v
for v, r_, k, lam in ((7, 3, 3, 1), (9, 4, 3, 1), (4, 3, 2, 1), (16, 6, 6, 2)):
    M = (r_ - lam) * np.eye(v) + lam * np.ones((v, v)); d = r_ * k * (r_ - lam) ** (v - 1); near(np.linalg.det(M) / d, 1, 1e-8); assert r_ > lam and v * r_ // k >= v
bad = [(v, k, r_) for v in range(3, 40) for k in range(2, v) for r_ in range(1, 40) if v * r_ % k == 0 and r_ * (k - 1) % (v - 1) == 0]
assert all((v * r_ // k >= v) == (r_ >= k) for v, k, r_ in bad) and any(r_ < k for v, k, r_ in bad) and all(r_ > r_ * (k - 1) // (v - 1) for v, k, r_ in bad)

# maths-t4: the listing of fractions by p + q reaches every fraction once
seen = [];
for s in range(2, 60):
    for p_ in range(1, s):
        q = F(p_, s - p_)
        if q not in seen: seen.append(q)
assert seen[:3] == [1, F(1, 2), 2] and seen[3:5] == [F(1, 3), 3] and seen[5:9] == [F(1, 4), F(2, 3), F(3, 2), 4]
assert all(F(x, y) in seen for x in range(1, 20) for y in range(1, 20)) and len(set(seen)) == len(seen)
assert all(m + n * math.sqrt(2) != m2_ + n2 * math.sqrt(2) for (m, n), (m2_, n2) in it.combinations(list(it.product(range(-4, 5), repeat=2)), 2))

# probability-t4: data
x = [2, 3, 3, 5, 7]; n = len(x); mean = F(sum(x), n); med = st.median(x)
assert (mean, med, st.mode(x)) == (4, 3, 3) and sum(i * i for i in x) == 96 and F(96, 5) - 16 == F(16, 5) and st.pvariance(x) == 3.2 and st.variance(x) == 4; near(math.sqrt(3.2), 1.788854, 1e-6)
def chain(x):
    m, d = sum(x) / len(x), st.median(x); return abs(m - d), sum(abs(i - d) for i in x) / len(x), sum(abs(i - m) for i in x) / len(x), st.pstdev(x), (max(x) - min(x)) / 2
for u, w in zip(chain(x), (1, 1.4, 1.6, 1.788854, 2.5)): near(u, w, 1e-6)
for size in (1, 2, 3, 4, 5, 6):
    for t in it.combinations_with_replacement(range(7), size):
        ch = chain(t); assert all(ch[i] <= ch[i + 1] + 1e-9 for i in range(4)), t
for ones in range(26):
    t = [10] * ones + [5] * (25 - ones); pr = F(ones, 25); assert F(sum(t), 25) == 5 + 5 * pr and near(st.pvariance(t), float(25 * pr * (1 - pr)), 1e-9) is None and st.median(t) == st.mode(t)
assert 290 / 10 - 25 == 4 and 3 * 20 - 5 == 55 and 3 * 4 == 12 and st.median([10] * 10 + [5] * 15) == 5 and st.pvariance([10] * 10 + [5] * 15) == 6 and st.mean([10] * 10 + [5] * 15) == 7 and 44 - 40 > 3
print("lesson gaps 2: every number holds")
