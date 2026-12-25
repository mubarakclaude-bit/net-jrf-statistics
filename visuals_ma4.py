# -*- coding: utf-8 -*-
"""Visuals for maths-t4 (series), seed/lesson_ma4.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from math import factorial, log
from visuals_lib import *
VIS = {}
# s1: partial sums of the geometric series, clipped to the plotted window
xs = np.round(np.arange(-1.5, 1.51, 0.05), 2); lo, hi = -6, 6
tr = [float(np.clip(1 / (1 - x), lo, hi)) if abs(x - 1) > 1e-9 else hi for x in xs]
def S(N, x): return sum(x**k for k in range(N))
fr = []
for N in (1, 2, 4, 8, 16):
    ys = [float(np.clip(S(N, x), lo, hi)) for x in xs]
    fr.append(frame("N = %d terms" % N, [ys, tr], "N = %d: inside (−1, 1) the sum sits on 1/(1 − x); outside it swings further from any fixed curve." % N))
assert abs(S(40, 0.5) - 2) < 1e-9 and abs(S(40, -1.4)) > 1e5
VIS["s1"] = [chart("geo-partial", "line", "Partial sums of Σxⁿ against 1/(1 − x)",
    "Animated line chart over x from -1.5 to 1.5. As the number of terms grows from 1 to 16 the partial sums of the geometric series hug 1/(1-x) for x between -1 and 1 and blow up beyond that range, clipped at plus or minus 6.",
    xs, [series("partial sum of Σxⁿ", fr[0]["series"][0]["y"]), series("1/(1 − x)", tr, "alt")], at=2, xlab="x", ylab="value (clipped at ±6)", ymin=lo, ymax=hi,
    marks=[{"x": -1, "label": "x = −1"}, {"x": 1, "label": "x = 1"}], frames=fr, ms=1200,
    caption="Press play. Between the marks, more terms means a better fit. Outside them, more terms means a worse one: the radius is the edge of the identity.")]
n = np.arange(1, 31)
a1 = [3.0**k / 3.0**(k + 1) for k in n]; a2 = [2.0**(k + 1) / 2.0**k for k in n]; a3 = [(k + 3) / (k + 1) for k in n]
assert abs(a3[-1] - 1) < 0.1 and a1[-1] == a1[0]
VIS["s3"] = [chart("ratio-limits", "line", "The ratio |aₙ / aₙ₊₁| that gives the radius",
    "Three curves against n from 1 to 30. For coefficients 3^n the ratio is 1/3 throughout, for 1/2^n it is 2 throughout, and for 1/((n+1)(n+2)) it falls from 2 towards 1.",
    n, [series("aₙ = 3ⁿ: ratio 1/3, so R = 1/3", a1), series("aₙ = 1/2ⁿ: ratio 2, so R = 2", a2, "alt"), series("aₙ = 1/((n+1)(n+2)): ratio → 1, so R = 1", a3, "aux")],
    at=1, xlab="n", ylab="|aₙ / aₙ₊₁|", ymin=0, ymax=2.5,
    caption="Each line settles at the radius. The polynomial coefficients approach 1 slowly (%.3f at n = 30) and never go anywhere else." % a3[-1])]
VIS["s3"].append(compare("endpoint-outcomes", "The three shapes an interval of convergence can take",
    "Three columns: both endpoints diverge gives an open interval, for the sum of (x+3)^n over 2^n on (-5,-1); one converges gives half-open, for (x-2)^n over n on [1,3); both converge gives closed, for |x-5|^n over (n+1)(n+2) on [4,6].",
    [("Open: (−5, −1)", "bad", ["Σ(x + 3)ⁿ/2ⁿ, radius 2", "At each end the terms are ±1: they do not tend to 0", "Both ends diverge"]),
     ("Half-open: [1, 3)", "och", ["Σ(x − 2)ⁿ/n, radius 1", "x = 1: alternating harmonic, converges", "x = 3: harmonic, diverges"]),
     ("Closed: [4, 6]", "ok", ["Σ|x − 5|ⁿ/((n+1)(n+2)), radius 1", "Each end gives Σ1/((n+1)(n+2)) = 1", "Both ends converge"])],
    at=2, caption="Same radius test, three different endings. The ends are always a separate check."))
assert all(abs(((-5 + 3) / 2)**k) == 1 for k in range(5)) and abs(((-1 + 3) / 2)) == 1
N = np.arange(1, 201)
h = np.cumsum(1 / N); p2 = np.cumsum(1 / N**2); al = np.cumsum((-1.0)**(N + 1) / N)
assert abs(al[-1] - log(2)) < 0.003 and p2[-1] < 1.645
VIS["s7"] = [chart("series-partials", "line", "Partial sums of three reference series, N up to 200",
    "Partial sums against the number of terms N. The harmonic sum keeps climbing and reaches about %.2f at 200; the sum of 1/n² levels off near 1.64; the alternating harmonic sum levels off near 0.69, which is ln 2." % h[-1],
    N, [series("Σ1/n (harmonic, diverges)", h), series("Σ1/n² (converges to π²/6 ≈ 1.645)", p2, "alt"), series("Σ(−1)ⁿ⁺¹/n (converges to ln 2)", al, "aux")],
    at=0, xlab="number of terms N", ylab="partial sum", hline=[{"y": 1.644934, "label": "π²/6"}, {"y": log(2), "label": "ln 2"}],
    caption="The harmonic curve slows but never stops. After 200 terms it is at %.2f, and it keeps rising without limit." % h[-1])]
M = np.arange(1, 31); zz = np.cumsum((-1.0)**(M + 1) / M)
assert all(zz[i] > log(2) for i in range(0, 30, 2)) and all(zz[i] < log(2) for i in range(1, 30, 2))
VIS["s7"].append(chart("alt-zigzag", "line", "Alternating harmonic series: partial sums zig-zag onto ln 2",
    "Partial sums of the alternating harmonic series for N from 1 to 30 alternate above and below ln 2 = 0.693, with swings shrinking: 1, 0.5, 0.833, 0.583 and so on.",
    M, [series("partial sum", zz)], at=1, xlab="N", ylab="partial sum", hline=[{"y": log(2), "label": "ln 2 = 0.6931"}], ymin=0.4, ymax=1.05,
    caption="Odd partial sums sit above ln 2, even ones below, and the gap shrinks with the terms. That is why the alternating series test works."))
xa = np.linspace(0, 1, 41)
def part(n): return [sum((-1)**(k + 1) * v**k / k for k in range(1, n + 1)) for v in xa]
p3, p10 = part(3), part(10)
assert abs(p10[-1] - 0.6456) < 1e-4 and abs(p3[-1] - 5 / 6) < 1e-9 and abs(part(2000)[-1] - log(2)) < 3e-4 and abs(p10[20] - log(1.5)) < 1e-4
VIS["s14"] = [chart("abel-endpoint", "line", "Σ(−1)ⁿ⁺¹xⁿ/n against ln(1 + x), up to the endpoint x = 1",
    "The curve ln(1 + x) from x = 0 to 1 with the partial sums of 3 and 10 terms. All three agree near 0. At x = 1 the curve is 0.693, 3 terms give 0.833 and 10 terms give 0.646.",
    [round(float(v), 4) for v in xa], [series("ln(1 + x)", [log(1 + v) for v in xa]), series("3 terms", p3, "alt"), series("10 terms", p10, "aux")],
    at=2, xlab="x", ylab="value", ymin=0, ymax=0.9, hline=[{"y": log(2), "label": "ln 2"}],
    caption="At x = 0.5 ten terms are already correct to four decimals. At x = 1 the partial sums still close in on ln 2, but slowly. Abel's theorem says the curve reaches the same value there.")]

write("seed/lesson_ma4.json", VIS, "1.10", "visuals added: geometric partial sums (animated), radius ratios, endpoint outcomes, reference series, alternating zig-zag; computed with numpy.")
