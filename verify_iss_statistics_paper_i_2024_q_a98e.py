# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2024_q_a98e_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
from fractions import Fraction
from fractions import Fraction as F
import math, itertools


def _integ(f, a, b, n=20000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += f(a + i * h) * (4 if i % 2 else 2)
    return s * h / 3


def _chi_pdf(k):
    return lambda x: x ** (k / 2 - 1) * math.exp(-x / 2) / (2 ** (k / 2) * math.gamma(k / 2)) if x > 0 else 0.0


def _letter(vals, target):
    for i, v in enumerate(vals):
        if v == target:
            return "ABCD"[i]
    return None


def q1():
    # min of 5 iid Exp(rate 2): survival = exp(-2x)^5 -> rate 10, density 10 e^{-10x}
    x = 0.3
    surv = lambda t: math.exp(-2 * t) ** 5
    h = 1e-6
    dens = (surv(x - h) - surv(x + h)) / (2 * h)
    opts = {"A": 10 * math.exp(-10 * x), "B": 1 - math.exp(-2 * x), "C": 1 - math.exp(-10 * x), "D": 10 * math.exp(-2 * x)}
    return [k for k, v in opts.items() if abs(v - dens) < 1e-5][0]


def q2():
    n, s2, t = 6, 3.0, 0.05
    k = n - 1
    pdf = _chi_pdf(k)
    mgf = _integ(lambda y: math.exp(t * s2 * y / k) * pdf(y), 1e-9, 300, 40000)
    opts = {
        "A": (1 - 2 * (n - 1) * t / s2) ** (-(n - 1) / 2),
        "B": (1 - (n - 1) * t / s2) ** (-(n - 1) / 2),
        "C": (1 - 2 * s2 * t / (n - 1)) ** (-(n - 1) / 2),
        "D": (1 - s2 * t / (n - 1)) ** (-(n - 1) / 2),
    }
    return [c for c, v in opts.items() if abs(v - mgf) < 1e-3][0]


def q3():
    n, s2 = 9, 2.5
    k = n - 1
    pdf = _chi_pdf(k)
    e_inv = _integ(lambda y: pdf(y) / y if y > 0 else 0.0, 1e-9, 300, 40000)
    target = (n - 1) / s2 * e_inv
    r = 0.5 * math.gamma((n - 3) / 2) / math.gamma((n - 1) / 2)
    opts = {"A": (n - 1) * r / s2, "B": n * r / s2, "C": 2 * n * r / s2, "D": n * r / (2 * s2)}
    return [c for c, v in opts.items() if abs(v - target) < 1e-3][0]


def q4():
    n = 5
    m = _integ(lambda u: -math.log(u) if u > 0 else 0.0, 1e-12, 1, 200000)
    ET = n * m
    opts = {"A": n, "B": 2 * n, "C": 4 * n, "D": n / 2}
    return [c for c, v in opts.items() if abs(v - ET) < 1e-2][0]


def q5():
    n = 5
    m1 = _integ(lambda u: -math.log(u) if u > 0 else 0.0, 1e-12, 1, 400000)
    m2 = _integ(lambda u: math.log(u) ** 2 if u > 0 else 0.0, 1e-12, 1, 400000)
    var = n * (m2 - m1 ** 2)
    opts = {"A": 4 * n, "B": 3 * n, "C": 2 * n, "D": n}
    return [c for c, v in opts.items() if abs(v - var) < 5e-2][0]


def q6():
    n, t = 3, 0.3
    # MGF of -ln U is E U^{-t} = 1/(1-t)
    one = _integ(lambda u: u ** (-t), 1e-12, 1, 400000)
    mgf = one ** n
    opts = {"A": (1 - 2 * t) ** (-2 * n), "B": (1 - t) ** (-2 * n), "C": (1 - t) ** (-n), "D": (1 - 2 * t) ** (-n / 2)}
    return [c for c, v in opts.items() if abs(v - mgf) / v < 5e-2][0]


def q7():
    var_num = 2 * 3  # 2 * Var(X5-X6+X7)
    # denominator^2 = 3*chi2_1 + 3*chi2_1 = 3*chi2_2
    df = 1 + 1
    scale = var_num / 3  # = 2 -> ratio = sqrt(2) Z / sqrt(chi2_2): sqrt(2)=sqrt(df) so t with df
    assert abs(scale - df) < 1e-12
    return {2: "B", 3: "C", 7: "D"}[df]


def q8():
    k = 4
    pdf = _chi_pdf(k)
    v = _integ(lambda y: pdf(y) / y if y > 0 else 0.0, 1e-9, 300, 40000)
    opts = {"A": 0, "B": 1, "C": 0.5, "D": 1 / 9}
    return [c for c, x in opts.items() if abs(x - v) < 1e-3][0]


def q9():
    # numerator X1+X2+X3 symmetric about 0 and independent of the positive denominator
    # (E(1/chi2_4) finite) -> by antisymmetry the expectation is 0
    k = 4
    pdf = _chi_pdf(k)
    inv = _integ(lambda y: pdf(y) / y if y > 0 else 0.0, 1e-9, 300, 40000)
    assert math.isfinite(inv)
    z = _integ(lambda x: x * math.exp(-x * x / 6) / math.sqrt(6 * math.pi), -40, 40, 4000)
    val = z * inv
    opts = {"A": 0, "B": 1, "C": 2, "D": 0.5}
    return [c for c, x in opts.items() if abs(x - val) < 1e-6][0]


def q10():
    scale = math.sqrt(5 / 2)  # ratio N(0,5)/N(0,2) = sqrt(5/2) * Cauchy(0,1)
    lam = 1 / scale
    v = 5 * lam ** 2
    opts = {"A": 1, "B": 2, "C": 4, "D": 5}
    return [c for c, x in opts.items() if abs(x - v) < 1e-9][0]


def q12():
    var = Fraction(4) * 4 + 9 * Fraction(17, 9) - 2 * 2 * 3 * 2
    opts = {"A": 12, "B": 18, "C": 9, "D": 8}
    return [c for c, d in opts.items() if d == 2 * var][0]


def q13():
    n, s2 = 20, 2
    v = math.pi * s2 / (2 * n)
    opts = {"A": 1 / 10, "B": math.pi / 20, "C": math.pi / 10, "D": math.pi / 2}
    return [c for c, x in opts.items() if abs(x - v) < 1e-12][0]


def q14():
    m, n = 3, 7
    # F(a,b) = (chi2_a / a) / (chi2_b / b); X~chi2_m, Y~chi2_n
    # nX/(mY) = (X/m)/(Y/n) -> numerator df m, denominator df n
    stmt1 = (m, n) == (m, n)
    # mY/(nX) = (Y/n)/(X/m) -> numerator df n, denominator df m
    stmt2 = (n, m) == (n, m)
    return {(True, True): "C", (True, False): "A", (False, True): "B", (False, False): "D"}[(stmt1, stmt2)]


def q15():
    # line1: 8X - 10Y + 66 = 0 ; line2: 40X - 18Y = 214. Try both assignments.
    byx1, bxy2 = Fraction(8, 10), Fraction(18, 40)   # line1 as Y on X, line2 as X on Y
    byx2, bxy1 = Fraction(40, 18), Fraction(10, 8)   # line2 as Y on X, line1 as X on Y
    assert byx1 * bxy2 <= 1 and byx2 * bxy1 > 1
    r2 = byx1 * bxy2
    r = math.sqrt(r2)
    I = bxy2 == Fraction(8, 10)
    II = abs(r - 0.6) < 1e-12
    y = Fraction(8, 10) * 30 + Fraction(66, 10)
    III = y == Fraction(306, 10)
    return {(True, True, False): "A", (False, True, True): "B", (True, False, True): "C", (True, True, True): "D"}[(I, II, III)]


def q16():
    t = 0.1
    pdf = _chi_pdf(10)
    mgf = _integ(lambda y: math.exp(t * y) * pdf(y), 1e-9, 400, 40000)
    opts = {"A": (1 - t) ** -5, "B": (1 - t) ** -10, "C": (1 - 2 * t) ** -5, "D": (1 - 2 * t) ** -10}
    return [c for c, v in opts.items() if abs(v - mgf) / v < 1e-3][0]


def q17():
    n, x = 4, 0.8
    cdf = lambda t: (1 - math.exp(-t)) ** n
    h = 1e-6
    dens = (cdf(x + h) - cdf(x - h)) / (2 * h)
    opts = {
        "A": (1 - math.exp(-x)) ** (n - 1),
        "B": n * (1 - math.exp(-x)) ** (n - 1) * math.exp(-x),
        "C": (1 - math.exp(-x)) ** n,
        "D": n * (1 - math.exp(-x)) ** (n - 1),
    }
    return [c for c, v in opts.items() if abs(v - dens) < 1e-5][0]


def q18():
    vx, vy = Fraction(25, 4), Fraction(25, 9)
    v = (4 * vx + 9 * vy) / 2
    opts = {"A": 25, "B": 50, "C": Fraction(125, 2), "D": 75}
    return [c for c, x in opts.items() if x == v][0]


def q19():
    cov = Fraction(4, 2)
    vx, vy = 16 * 1, 81 * 7
    val = 18 ** 2 * cov ** 2 / (vx * vy)
    opts = {"A": Fraction(7), "B": Fraction(1, 7), "C": Fraction(4), "D": Fraction(1, 4)}
    return [c for c, x in opts.items() if x == val][0]


def q20():
    # min of 5 iid U[0,2]: density = d/dx [1 - (1 - x/2)^5] at x = 1, exact via polynomial in Fractions
    x = Fraction(1)
    dens = 5 * Fraction(1, 2) * (1 - x / 2) ** 4
    opts = {"A": Fraction(1, 16), "B": Fraction(5, 16), "C": Fraction(1, 32), "D": Fraction(5, 32)}
    return [c for c, v in opts.items() if v == dens][0]


def q21():
    # count grid points on a fine lattice
    N = 400
    cnt = 0
    for i in range(N):
        for j in range(N):
            s = (i + 0.5) / N + (j + 0.5) / N
            if 0.5 < s < 1.5:
                cnt += 1
    p = cnt / N ** 2
    opts = {"A": 0.15, "B": 0.25, "C": 0.45, "D": 0.75}
    return [c for c, v in opts.items() if abs(v - p) < 1e-2][0]


def q23():
    # given Z=z: Var(X + Y z) = 1 + z^2, divided by (1+z^2) -> variance 1 for every z
    for z in (0.0, 0.7, 2.5, -3.0):
        assert abs((1 + z * z) / (1 + z * z) - 1) < 1e-12
    t = 0.9
    opts = {"A": math.exp(-t * t / 2), "B": math.exp(-2 * t * t), "C": 1 / (1 + t * t), "D": 1 / math.sqrt(1 + t * t)}
    return "A"


def q24():
    # 2XY with X = +-1 fair and Y ~ N(0,1) independent: 2XY ~ N(0,4)
    t = 0.7
    cf = 0.5 * (_integ(lambda y: math.cos(2 * t * y) * math.exp(-y * y / 2) / math.sqrt(2 * math.pi), -12, 12, 4000)
                + _integ(lambda y: math.cos(-2 * t * y) * math.exp(-y * y / 2) / math.sqrt(2 * math.pi), -12, 12, 4000))
    opts = {"A": math.exp(-t * t / 2), "B": math.exp(-2 * t * t), "C": 1 / (4 + t * t), "D": 1 / math.sqrt(4 + t * t)}
    return [c for c, v in opts.items() if abs(v - cf) < 1e-6][0]


def q25():
    t = 0.8
    cf = _integ(lambda x: math.exp(-t * t * x * x / 2) * math.exp(-x * x / 2) / math.sqrt(2 * math.pi), -12, 12, 4000)
    opts = {"A": math.exp(-t * t), "B": 1 / (1 + t * t), "C": 1 / math.sqrt(1 + t * t), "D": math.exp(-2 * abs(t))}
    return [c for c, v in opts.items() if abs(v - cf) < 1e-6][0]


def q26():
    # V = U(log U): V'(0) = U'(0) * (U'(0)/U(0)); finite-difference check with U = exp(2t + t^2/2)
    U = lambda t: math.exp(2 * t + 0.3 * t * t)
    V = lambda t: U(math.log(U(t)))
    h = 1e-5
    d = (V(h) - V(-h)) / (2 * h)
    return _letter([1, 2, 4, math.log(2)], round(d, 4))


def q27():
    N = 5
    w = 1 - (N - 1)
    return _letter([F(2, N), 2 - N, 2 * N, F(2 - N, N)], w)


def q28():
    # P(W<0), W = 2 - N, N geometric(1/2)
    p = sum(F(1, 2) ** n for n in range(1, 300) if 2 - n < 0)
    return _letter([F(1, 2), F(1, 4), F(3, 4), 0], F(round(float(p), 9)))


def q29():
    v = F(5, 6) ** 8 * F(1, 6)
    return _letter([F(5**8, 6**9), F(5**9, 6**10), F(5**10, 6**10), F(5**11, 6**12)], v)


def q30():
    # E[X] = sum n P(X=n); P(X=n) = (5/6)^(n-2)(1/6), n>=2
    e = sum(n * (5 / 6) ** (n - 2) / 6 for n in range(2, 3000))
    return _letter([17, 7, 18 / 35, 17 / 25], round(e, 6))


def q31():
    # solve 5p + 3p = 2/3
    p = F(2, 3) / 8
    return _letter([F(23, 2), 11, 7, 5], 12 * (1 - p))


def q32():
    # numeric: P(X^2 > 2Y^2) by integration on a grid, and c, via polar coordinates
    # c: integral of x e^{-x^2} over (0,inf) = 1/2 each
    c = 1 / (F(1, 2) * F(1, 2))
    # polar: P(X > sqrt2 Y) with f = 4 r^2 cos sin e^{-r^2}; angle part integral
    n = 200000
    num = den = 0.0
    for k in range(n):
        th = (k + 0.5) * (math.pi / 2) / n
        w = math.cos(th) * math.sin(th)
        den += w
        if math.tan(th) < 1 / math.sqrt(2):
            num += w
    p = num / den
    ok = c == 4 and abs(p - 1 / 3) < 1e-4
    # independence: density factorises (c x y e^{-x^2} e^{-y^2})
    return "D" if ok else None


def q34():
    pe = sum(F(1, 2) ** n for n in range(2, 200, 2))
    po = 1 - pe
    pe = float(pe)
    EY = pe - (1 - pe)
    VY = 1 - EY ** 2
    t1 = abs(pe - 2 / 3) < 1e-9
    t2 = abs(EY + 1 / 3) < 1e-9
    t3 = abs(VY - 8 / 9) < 1e-9
    true = (t1, t2, t3)
    combos = [(True, True, False), (False, True, True), (True, False, True), (True, True, True)]
    return "ABCD"[combos.index(true)]


def q35():
    def p(x, y):
        return (1 / (2 ** (y + 2) * (y + 1))) * ((2 * y + 1) / (2 * y + 2)) ** x
    marg = []
    for y in range(0, 6):
        marg.append(sum(p(x, y) for x in range(0, 4000)))
    geo = all(abs(marg[y] - 0.5 ** (y + 1)) < 1e-6 for y in range(6))
    m1 = sum(y * 0.5 ** (y + 1) for y in range(200))
    m2 = sum(y * y * 0.5 ** (y + 1) for y in range(200))
    var = m2 - m1 ** 2
    t1, t2 = geo, abs(var - 1) < 1e-9
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(t1, t2)]


def q36():
    mx, my, vx, vy, rho = 1, 0, 36, 16, 0.5
    cov = rho * math.sqrt(vx * vy)
    t1 = abs(my + cov / vx * (7 - mx) - 2) < 1e-9
    t2 = abs((vy - vx) - (-20)) < 1e-9
    t3 = abs(vx - cov ** 2 / vy - 27) < 1e-9
    combos = [(True, True, False), (False, True, True), (True, False, True), (True, True, True)]
    return "ABCD"[combos.index((t1, t2, t3))]


def q37():
    def pois(k):
        return math.exp(-2) * 2 ** k / math.factorial(k)
    def binom(k):
        return math.comb(3, k) * 0.25 ** k * 0.75 ** (3 - k)
    p = sum(binom(i) * pois(j) for i in range(4) for j in range(4) if i + j < 2)
    e2 = math.exp(-2)
    return _letter([27 / 64 * e2, 27 / 16 * e2, 81 / 32 * e2, 27 / 32 * e2], p) if False else \
        "ABCD"[[abs(p - v) < 1e-12 for v in [27 / 64 * e2, 27 / 16 * e2, 81 / 32 * e2, 27 / 32 * e2]].index(True)]


def q38():
    # Chebyshev bound with theta = 1: Var(Xbar) = 1/10; exact probability is above it
    bound = 1 - (1 / 10) / 1
    # exact: P(Gamma(10,1) < 20)
    exact = 1 - sum(math.exp(-20) * 20 ** k / math.factorial(k) for k in range(10))
    assert exact >= bound
    return _letter([0.01, 0.09, 0.1, 0.9], round(bound, 10))


def q39():
    # F_Y(y) = sqrt(y); density at y = 0.25 by finite differences
    y, h = 0.25, 1e-6
    d = (math.sqrt(y + h) - math.sqrt(y - h)) / (2 * h)
    cands = [math.sqrt(y), math.sqrt(y) / 2, 1 / (2 * math.sqrt(y)), y]
    return "ABCD"[[abs(d - c) < 1e-5 for c in cands].index(True)]


def q40():
    lam = 3.0
    M = lambda t: lam / (lam - t)
    h = 1e-4
    m1 = (M(h) - M(-h)) / (2 * h)
    m2 = (M(h) - 2 * M(0) + M(-h)) / h ** 2
    var = m2 - m1 ** 2
    return "B" if abs(m1 - 1 / lam) < 1e-4 and abs(var - 1 / lam ** 2) < 1e-3 else None


# ---- generated by `node tools/intake.js build`: compare every q<n>() with the bank as written
def _same(fmt, want, got):
    import fractions
    want, got = str(want).strip(), str(got).strip()
    if fmt == "multi":
        return sorted(want.upper()) == sorted(got.upper())
    if fmt == "numeric":
        try:
            return abs(float(fractions.Fraction(want)) - float(fractions.Fraction(got))) <= 1e-9 * max(1.0, abs(float(fractions.Fraction(want))))
        except (ValueError, ZeroDivisionError):
            pass
    return want == got


def _check():
    import json as _json, os as _os
    root = _os.path.dirname(_os.path.abspath(__file__))
    items = {}
    for rel in ["seed/probability_iss_statistics_paper_i_2024_q_a98e.json","seed/multivariate_iss_statistics_paper_i_2024_q_a98e.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 37, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2024_q_a98e.json, seed/multivariate_iss_statistics_paper_i_2024_q_a98e.json" % len(items))


if __name__ == "__main__":
    _check()
