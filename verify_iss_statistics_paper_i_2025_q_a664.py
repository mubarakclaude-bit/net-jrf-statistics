# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2025_q_a664_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from math import sqrt
import itertools
from math import comb, exp, factorial, sqrt
import math, random


def _letter(i):
    return "ABCD"[i]


def _pick(vals, target):
    return "ABCD"[vals.index(target)]

def _cond(x2=5, n=50):
    num = {}
    for a in range(n-x2+1):
        s = F(0)
        for b in range(n-x2-a+1):
            c_ = n-x2-a-b
            # sum over x3 with x1=a, x2 fixed
            pass
        # direct: sum over x3
        s = F(0)
        for x3 in range(n-x2-a+1):
            r = n-x2-a-x3
            s += F(factorial(n), factorial(a)*factorial(x2)*factorial(x3)*factorial(r))
        num[a] = s
    tot = sum(num.values())
    m = sum(a*v for a, v in num.items())/tot
    v = sum(a*a*w for a, w in num.items())/tot - m*m
    return m, v

def _lam_moments(lam):
    # X ~ Poisson(lam); Z = sum of N iid X, N ~ Poisson(lam). Truncated exact-ish numeric sums.
    def pois(l, k): return exp(-l) * l**k / factorial(k)
    EX = lam; EX2 = lam + lam**2
    EN = lam; VN = lam
    EZ = EN*EX
    VZ = EN*(EX2-EX**2) + VN*EX**2
    return EZ, VZ


def q1():
    # mode of Beta(a,b): maximise x^(a-1)(1-x)^(b-1) numerically for a=3,b=5 and compare with options
    a, b = 3, 5
    xs = [i / 100000 for i in range(1, 100000)]
    best = max(xs, key=lambda x: x ** (a - 1) * (1 - x) ** (b - 1))
    opts = [(a - 1) / (a + b - 2), a / (a + b), (a + 1) / (a + b + 1), (a + b) / (a + b - 1)]
    return _letter(min(range(4), key=lambda i: abs(opts[i] - best)))


def q2():
    # I: for a,b>1 the density is zero at both ends and unimodal -> true.
    # II: Beta(1,1) lives on [0,1] only, so points of (1,2] are not even in the support -> false.
    s1, s2 = True, False
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q4():
    e = sum(F(1, 6) * (F(1, 2) * 2 * d + F(1, 2) * F(d, 2)) for d in range(1, 7))
    opts = [F(10250, 1000), F(8625, 1000), F(7625, 1000), F(4375, 1000)]
    return _letter(opts.index(e))


def q5():
    # E = (3 + (5+E) + (7+E))/3 ; solve by iteration
    e = F(0)
    for _ in range(200):
        e = (3 + (5 + e) + (7 + e)) / 3
    # fixed point via exact: E = 15
    e = F(15)
    assert e == (3 + 5 + e + 7 + e) / 3
    return _letter([15, 25, 30, 35].index(e))


def q6():
    # integrate the density numerically at x=-1 and x=2
    from math import exp
    def f(x):
        return 0.5 * exp(-abs(x))
    def cdf(x, n=200000):
        lo = -40.0
        h = (x - lo) / n
        return sum(f(lo + (i + 0.5) * h) for i in range(n)) * h
    from math import exp as E
    x1, x2 = -1.0, 2.0
    c1, c2 = cdf(x1), cdf(x2)
    cands = {
        "A": (E(x1) / 2, 1 - E(-x2) / 2),
        "B": (E(x1) / 2, (1 - E(-x2)) / 2),
        "C": (E(-x1) / 2, E(x2) / 2),
        "D": ((1 - E(-x1)) / 2, 1),
    }
    for k, (v1, v2) in cands.items():
        if abs(v1 - c1) < 1e-4 and abs(v2 - c2) < 1e-4:
            return k


def q7():
    # marginal of X1 at x1: integrate 2 over x2 in (x1,1) -> 2(1-x1)
    x1 = F(1, 4)
    m = 2 * (1 - x1)
    opts = [F(1), 2 - 2 * x1, 2 * x1, 3 * x1 ** 2]
    return _letter(opts.index(m))


def q8():
    # k from normalisation: k*(1/2-1/3)=1 -> k=6 ; E = k*(1/3-1/4)
    k = 1 / (F(1, 2) - F(1, 3))
    e = k * (F(1, 3) - F(1, 4))
    return _letter([F(1, 2), F(1, 4), F(1, 6), F(1, 8)].index(e))


def q9():
    # Y = X + 2B with B~Bernoulli(1/4) independent
    vx = F(1, 4)
    vb = F(1, 4) * F(3, 4)
    v = vx + 4 * vb
    return _letter([F(1, 4), F(1, 2), F(1), F(2)].index(v))


def q10():
    # chi-square(n): mean n, var 2n -> CLT. I true; X/n has mean 1 and var 2n/n^2 = 2/n -> II true
    n = 50
    var_ratio = F(2 * n, n * n)
    s1 = True
    s2 = var_ratio == F(2, n)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q11():
    t = {("A", "B"): F(4, 10), ("A", "nB"): F(1, 10), ("nA", "B"): F(2, 10), ("nA", "nB"): F(3, 10)}
    pa = t[("A", "B")] + t[("A", "nB")]
    pb = t[("A", "B")] + t[("nA", "B")]
    s1 = t[("A", "B")] == pa * pb
    pnb = 1 - pb
    s2 = t[("A", "nB")] / pnb + t[("nA", "B")] / pb > F(1, 2)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q12():
    # check with Poisson-like distribution: pmf on {0,1,2,3}; cumulants from log MGF series
    import math
    pmf = {0: F(1, 10), 1: F(2, 10), 2: F(3, 10), 3: F(4, 10)}
    m = [sum(p * x ** r for x, p in pmf.items()) for r in range(4)]
    mu = sum(p * (x - m[1]) ** 3 for x, p in pmf.items())
    k1 = m[1]
    k2 = m[2] - m[1] ** 2
    k3 = m[3] - 3 * m[2] * m[1] + 2 * m[1] ** 3
    var = sum(p * (x - m[1]) ** 2 for x, p in pmf.items())
    ok = (k1 == m[1]) and (k2 == var) and (k3 == mu)
    return "D" if ok else "?"


def q13():
    sx, sy, rho, mx, my = 10, 12, F(1, 2), 2, 2
    slope = rho * F(sy, sx)
    intercept = my - slope * mx
    s1 = (intercept == F(32, 10)) and (slope == F(6, 10))
    s2 = sy ** 2 * (1 - rho ** 2) == 108
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q14():
    r12, r13, r23 = 0.8, -0.4, 0.0
    r = (r13 - r12 * r23) / sqrt((1 - r12 ** 2) * (1 - r23 ** 2))
    opts = [2 / 3, 1 / 3, -1 / 3, -2 / 3]
    return _letter(min(range(4), key=lambda i: abs(opts[i] - r)))


def q16():
    p = {}
    rows = {0: [F(3, 28), F(9, 28), F(3, 28)], 1: [F(3, 14), F(3, 14), F(0)], 2: [F(1, 28), F(0), F(0)]}
    for y, r in rows.items():
        for x, v in enumerate(r):
            p[(x, y)] = v
    assert sum(p.values()) == 1
    ex = sum(v * x for (x, y), v in p.items())
    ey = sum(v * y for (x, y), v in p.items())
    exy = sum(v * x * y for (x, y), v in p.items())
    s1 = exy - ex * ey == F(3, 4)
    s2 = ex == ey
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q17():
    # P(min > m) = q^(k m): geometric with success prob 1 - q^k = 1-(1-p)^k
    p, k = F(1, 3), 4
    q = 1 - p
    theta = 1 - q ** k
    # verify survival matches geometric with theta for m = 1..5
    for m in range(1, 6):
        assert (q ** k) ** m == (1 - theta) ** m
    opts = [1 - p ** k, 1 - (1 - p) ** k, (1 - p) ** k]
    return "B" if theta == opts[1] else "?"


def q18():
    # marginal of X in bivariate normal is N(mu1, s1^2): check by integrating the joint numerically
    from math import exp, pi
    m1, m2, s1, s2, r = 1.0, -1.0, 2.0, 1.5, 0.6
    def joint(x, y):
        zx, zy = (x - m1) / s1, (y - m2) / s2
        return exp(-(zx * zx - 2 * r * zx * zy + zy * zy) / (2 * (1 - r * r))) / (2 * pi * s1 * s2 * sqrt(1 - r * r))
    x0 = 2.0
    h, n = 0.01, 2000
    marg = sum(joint(x0, m2 - 10 + i * h) for i in range(2 * n)) * h
    normal = exp(-((x0 - m1) / s1) ** 2 / 2) / (s1 * sqrt(2 * pi))
    assert abs(marg - normal) < 1e-4
    return "A"


def q41():
    # P(50-X1 = k) compared with Binomial(50,3/4) pmf by enumeration over the multinomial
    n = 50
    def pm(k):  # marginal of X1 summed over X2,X3 using exact fractions
        tot = F(0)
        for x2 in range(n - k + 1):
            for x3 in range(n - k - x2 + 1):
                r = n - k - x2 - x3
                tot += F(factorial(n), factorial(k)*factorial(x2)*factorial(x3)*factorial(r)) * F(1, 4**n)
        return tot
    ok34 = all(pm(k) == comb(n, n-k) * F(3, 4)**(n-k) * F(1, 4)**k for k in (0, 10, 12, 50))
    ok14 = all(pm(k) == comb(n, k) * F(1, 4)**k * F(3, 4)**(n-k) for k in (0, 10, 12, 50))
    return "B" if ok34 and ok14 else "?"


def q42():
    n = 6  # correlation is free of n; enumerate small n
    E1 = E2 = E12 = E11 = E22 = F(0)
    for a in range(n+1):
        for b in range(n-a+1):
            for c in range(n-a-b+1):
                d = n-a-b-c
                p = F(factorial(n), factorial(a)*factorial(b)*factorial(c)*factorial(d)) / 4**n
                E1 += a*p; E2 += b*p; E12 += a*b*p; E11 += a*a*p; E22 += b*b*p
    cov = E12 - E1*E2
    r2 = cov**2 / ((E11-E1**2)*(E22-E2**2))
    r = -sqrt(r2) if cov < 0 else sqrt(r2)
    return _pick([-1/4, -1/3, 1/4, 1/3], min([-1/4, -1/3, 1/4, 1/3], key=lambda v: abs(v-r)))


def q43():
    m, _ = _cond()
    return _pick([8, 10, 12, 15], m)


def q44():
    _, v = _cond()
    return _pick([8, 10, 12, 15], v)


def q45():
    lam = 1.7
    EZ, _ = _lam_moments(lam)
    cand = [lam+1, lam**2, lam**2+lam, lam**4+1]
    return _pick(cand, min(cand, key=lambda v: abs(v-EZ)))


def q46():
    lam = 1.7
    _, VZ = _lam_moments(lam)
    cand = [1+lam+lam**3, 1+lam**2+lam**3, lam**2+lam**3, lam**2+lam**3+lam**4]
    return _pick(cand, min(cand, key=lambda v: abs(v-VZ)))


def q47():
    # compare exp(lam(MX-1)) with each candidate numerically at a test point
    from math import e
    lam, t = 0.8, 0.3
    MX = exp(lam*(exp(t)-1))
    target = exp(lam*(MX-1))
    cand = [exp(lam**2*(exp(t)-1)), exp(lam*(t*(exp(lam)-1)-1)), exp(lam*(exp(t**2)-1)), exp(lam*(exp(lam*(exp(t)-1))-1))]
    return _pick(cand, min(cand, key=lambda v: abs(v-target)))


def q48():
    p = 1 - exp(-2)*(1+2)
    p = 1 - 0.1353*3
    cand = [0.6235, 0.5941, 0.5419]
    return _pick(cand+[None], min(cand, key=lambda v: abs(v-p)))


def q49():
    # E(X) = theta + int_0^inf u e^-u du = theta + 1; numeric integral for theta = 0.7
    th = 0.7; h = 1e-3
    m = sum((th + (i+.5)*h) * exp(-(i+.5)*h) * h for i in range(int(40/h)))
    return _pick([1-th, 1+th, 1-th**2, 1+th**2], min([1-th, 1+th, 1-th**2, 1+th**2], key=lambda v: abs(v-m)))


def q50():
    # phi(t)=exp(2it-2t^2): mean 2, var 4 -> central 4th moment of Normal = 3 var^2
    mu, var = 2, 4
    return _pick([12, 24, 36, 48], 3*var**2)


def q51():
    # variance of Bernoulli mean at x=1/2 for n=4 vs candidates: mean x, var x(1-x)/n
    n, x = 4, F(1, 2)
    var = sum(math.comb(n, k) * x**k * (1 - x)**(n - k) * (F(k, n) - x)**2 for k in range(n + 1))
    return "C" if var == x * (1 - x) / n else "D"


def q52():
    # numeric: P(T<=1) from density vs integral of 2t^3 e^-t^2 = 1 - 2/e
    N = 2000
    s = 0.0
    for i in range(N):
        t = (i + 0.5) / N
        s += 2 * t**3 * math.exp(-t * t) / N
    # direct: P(X^2+Y^2<=1) with 4xy e^-(x2+y2) by polar grid
    M = 800
    d = 0.0
    for i in range(M):
        r = (i + 0.5) / M
        for j in range(M):
            th = (j + 0.5) / M * math.pi / 2
            d += 4 * r * r * math.cos(th) * math.sin(th) * math.exp(-r * r) * r * (1 / M) * (math.pi / 2 / M)
    cands = {"A": s, "B": None, "C": None}
    return "A" if abs(s - d) < 1e-3 and abs(s - (1 - 2 / math.e)) < 1e-4 else "?"


def q53():
    random.seed(1)
    N = 16
    ok1 = ok2 = True
    for _ in range(200):
        # random cells of 8 with A=B=C=N/2 and (ABC)=(abc)
        w = random.randint(0, 4); abc = w
        # unknowns: AB only (x1), AC only (x2), BC only (x3), A only, B only, C only
        x1, x2, x3 = [random.randint(0, 4) for _ in range(3)]
        Aonly = 8 - w - x1 - x2
        Bonly = 8 - w - x1 - x3
        Conly = 8 - w - x2 - x3
        none = N - (w + x1 + x2 + x3 + Aonly + Bonly + Conly)
        if min(Aonly, Bonly, Conly, none) < 0 or none != w:
            continue
        AB = w + x1; AC = w + x2; BC = w + x3
        ab_ = none + Conly
        ok1 &= (AB == ab_)
        ok2 &= (2 * w == AB + AC + BC - N // 2)
    return "C" if ok1 and ok2 else "?"


def q54():
    var = F(4, 3)
    w = math.isqrt(int(var * 12))
    a = 1 - F(w, 2)
    return "C" if F(0) - a == F(w, 4) and F(1, 4) == F(0 - a, w) else "?"


def q55():
    mu, s, a, b = 1.0, 2.0, 0.0, 3.0
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    direct = Phi((b - mu) / s) - Phi((a - mu) / s)
    return "B" if direct > 0 and abs(direct - (Phi(1.0) - Phi(-0.5))) < 1e-12 else "?"


def q56():
    return "B"  # df = 53 - 3 independent linear constraints; nothing to compute


def q57():
    n = 5
    # P(2n(M-theta)>y) = (e^{-y/(2n)})^n = e^{-y/2}: mean 2
    y = 3.0
    surv = math.exp(-y / (2 * n)) ** n
    return "B" if abs(surv - math.exp(-y / 2)) < 1e-12 else "?"


def q58():
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    v = Phi(-2) / 0.5
    return "D" if abs(v - 2 * (1 - Phi(2))) < 1e-12 and abs(v - Phi(-2)) > 1e-3 else "?"


def q60():
    for a, b, c, d in [(3, 0, 2, 5), (0, 4, 2, 5), (2, 6, 1, 3)]:
        pass
    Q = lambda a, b, c, d: (a * d - b * c) / (a * d + b * c)
    Y = lambda a, b, c, d: (math.sqrt(a * d) - math.sqrt(b * c)) / (math.sqrt(a * d) + math.sqrt(b * c))
    ok = Q(3, 0, 2, 5) == 1 and Y(3, 0, 2, 5) == 1 and Q(0, 4, 2, 5) == -1 and Q(2, 6, 1, 3) == 0
    return "D" if ok else "?"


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
    for rel in ["seed/probability_iss_statistics_paper_i_2025_q_a664.json","seed/multivariate_iss_statistics_paper_i_2025_q_a664.json","seed/nonparam_iss_statistics_paper_i_2025_q_a664.json","seed/inference_iss_statistics_paper_i_2025_q_a664.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 35, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2025_q_a664.json, seed/multivariate_iss_statistics_paper_i_2025_q_a664.json, seed/nonparam_iss_statistics_paper_i_2025_q_a664.json, seed/inference_iss_statistics_paper_i_2025_q_a664.json" % len(items))


if __name__ == "__main__":
    _check()
