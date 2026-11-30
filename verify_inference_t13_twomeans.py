#!/usr/bin/env python3
"""Checks every number in the two-mean interval scene (s16) of inferencet13. Standard library only."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def t_cdf(x, df):
    """Student t cdf for x >= 0, by Simpson integration of the density; df may be fractional."""
    c = math.exp(math.lgamma((df + 1) / 2) - math.lgamma(df / 2)) / math.sqrt(df * math.pi)
    n = 2000
    h = x / n
    f = lambda u: c * (1 + u * u / df) ** (-(df + 1) / 2)
    total = f(0) + f(x) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, n))
    return 0.5 + total * h / 3


def upper_point(cdf, alpha):
    lo, hi = 0.0, 50.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if cdf(mid) < 1 - alpha else (lo, mid)
    return (lo + hi) / 2


def t_point(df):
    return upper_point(lambda x: t_cdf(x, df), 0.025)


z = upper_point(lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2))), 0.025)
t7, t14 = t_point(7), t_point(14)
assert (f"{z:.2f}", f"{t7:.3f}", f"{t14:.3f}") == ("1.96", "2.365", "2.145")


def ends(centre, mult, se):
    return f"({centre - mult * se:.3f}, {centre + mult * se:.3f})".replace("-", "−")


# Paired example.
d = [5, 2, 4, 0, 6, 3, 1, 3]
n = len(d)
dbar = sum(d) / n
s2d = sum((v - dbar) ** 2 for v in d) / (n - 1)
assert (n, dbar, s2d) == (8, 3, 4)
se_d = math.sqrt(s2d / n)
paired = ends(dbar, 2.365, se_d)

# Independent samples.
nx, ny, xbar, ybar, s2x, s2y = 10, 6, 54.0, 49.0, 20.0, 48.0
diff = xbar - ybar
# Known variances.
se_k = math.sqrt(25 / nx + 36 / ny)
known = ends(diff, 1.96, se_k)
# Pooled.
sp2 = ((nx - 1) * s2x + (ny - 1) * s2y) / (nx + ny - 2)
assert sp2 == 30 and nx + ny - 2 == 14
se_p = math.sqrt(sp2 * (1 / nx + 1 / ny))
assert math.isclose(se_p, math.sqrt(8))
pooled = ends(diff, 2.145, se_p)
# Unequal variances (Welch).
a, b = s2x / nx, s2y / ny
assert (a, b) == (2, 8)
se_w = math.sqrt(a + b)
nu = (a + b) ** 2 / (a * a / (nx - 1) + b * b / (ny - 1))
assert 7 < nu < 8 and f"{nu:.2f}" == "7.55"
welch = ends(diff, 2.365, se_w)
assert t_point(nu) < t7  # rounding the df down gives the wider interval
assert se_p < se_w       # the smaller sample has the larger variance
assert (f"{se_d:.4f}", f"{se_k:.4f}", f"{se_p:.4f}", f"{se_w:.4f}") == ("0.7071", "2.9155", "2.8284", "3.1623")
half = [f"{m * s:.3f}" for m, s in ((2.365, se_d), (1.96, se_k), (2.145, se_p), (2.365, se_w))]

# Equal sample sizes: pooled and unpooled standard errors coincide.
for m, u, v in ((5, 3.0, 11.0), (12, 7.5, 2.0)):
    p = ((m - 1) * u + (m - 1) * v) / (2 * m - 2)
    assert math.isclose(p * (2 / m), u / m + v / m)

L = json.loads((ROOT / "seed/lesson_t13.json").read_text(encoding="utf-8"))
S = {s["id"]: s for s in L["scenes"]}
assert len(S) == len(L["scenes"]) and L["scenes"][-1]["id"] == "s15"
text = json.dumps(S["s16"], ensure_ascii=False)
for value in [paired, known, pooled, welch, "0.7071", "2.9155", "2.8284", "3.1623", "7.55", "2.365", "2.145", "1.96", *half]:
    assert value in text, value
print("paired", paired, "known", known, "pooled", pooled, "welch", welch, "half-widths", half, "df", f"{nu:.2f}")
print("OK")
