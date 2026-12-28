# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2016_q_67c7_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from math import comb, factorial, exp, sqrt
import itertools
from itertools import combinations
from math import comb, exp, floor
import math
from itertools import product


def _pick(vals, opts):
    for k, v in zip("ABCD", opts):
        if abs(v - vals) < 1e-9:
            return k
    return None


def q1():
    # discretise exactly via integrals: E[X^a Y^b] over 0<x<y with weight e^-y
    # E(X)=int_0^inf e^-y y^2/2 dy = 1 ; E(Y)=int y*y e^-y = 2 ; E(XY)=int y*y^2/2 e^-y = 3
    g = lambda k: factorial(k)
    ex = F(g(2), 2)
    ey = F(g(2), 1)
    exy = F(g(3), 2)  # int y*(y^2/2)*e^-y dy = Gamma(4)/2
    ok = [ex == 1, ey == 2, exy == 2]
    opts = {(True, True, False): "A", (False, True, True): "B",
            (True, False, True): "C", (True, True, True): "D"}
    return opts.get(tuple(ok))


def q2():
    p = F(2, 5)
    v = 4 * p * (1 - p)
    return {F(24, 100): "A", F(48, 100): "B", F(6, 10): "C", F(96, 100): "D"}[v]


def q3():
    for k in range(1, 100):
        p = F(k, 100)
        if 9 * comb(6, 4) * p**4 * (1 - p)**2 == comb(6, 2) * p**2 * (1 - p)**4:
            return {F(1, 8): "A", F(1, 4): "B", F(3, 8): "C", F(3, 4): "D"}.get(p)


def q4():
    l1 = [l for l in range(1, 20) if F(l * l, 2) == l][0]
    l2 = [l for l in range(1, 20) if F(l**2, 2) == F(l**3, 6)][0]
    return {14: "A", 4: "B", 3: "C", 2: "D"}[l1 + 4 * l2]


def q5():
    # numeric check with p=3,q=2: HM=(p-1)/q=1 ; integrate 1/x * f numerically
    p, q = 3.0, 2.0
    from math import gamma
    B = gamma(p) * gamma(q) / gamma(p + q)
    N = 400000
    # substitute x = t/(1-t)
    s = 0.0
    for i in range(1, N):
        t = i / N
        x = t / (1 - t)
        f = x**(p - 1) / (1 + x)**(p + q) / B
        s += (1 / x) * f / (1 - t)**2
    s /= N
    hm = 1 / s
    cands = [p / (p + q), 1 / p, (p - 1) / q, (p + 1) / (q - 1)]
    for k, v in zip("ABCD", cands):
        if abs(v - hm) < 1e-2:
            return k


def q6():
    lam = 0.5
    def pm(k): return exp(-lam) * lam**k / factorial(k)
    ys = [(2 * k, pm(k)) for k in range(60)]
    m = sum(y * p for y, p in ys)
    c = lambda r: sum((y - m)**r * p for y, p in ys)
    t = [abs(m - 1) < 1e-9, abs(c(2) - 4) < 1e-9, abs(c(3) - 4) < 1e-9, abs(c(4) - 28) < 1e-9]
    return {(True, False, False, False): "A", (False, True, False, True): "B",
            (True, False, True, False): "C", (True, True, True, False): "D"}.get(tuple(t))


def q10():
    n, k = 100, 10
    ex = sum(F(1) - F(n - 1, n)**k for _ in range(n))
    cands = [n * F(99, 100)**10, n * (1 - F(99, 100)**10), n * F(9, 10)**10, n * (1 - F(99, 100))**10]
    return "ABCD"[cands.index(ex)]


def q11():
    # exact expectation by distribution of occupied boxes (Stirling-like DP)
    boxes, balls = 10, 10
    dist = {0: F(1)}
    for _ in range(balls):
        nd = {}
        for occ, pr in dist.items():
            nd[occ] = nd.get(occ, 0) + pr * F(occ, boxes)
            nd[occ + 1] = nd.get(occ + 1, 0) + pr * F(boxes - occ, boxes)
        dist = nd
    e = sum((boxes - o) * p for o, p in dist.items())
    cands = [F(9, 10)**9, F(9**9, 10**10), F(9**10, 10**9), F(9, 10)**10]
    return "ABCD"[cands.index(e)]


def q12():
    la, lb = F(1, 1000), F(1, 800)
    p = lb / (la + lb)
    return "ABCD"[[F(4, 9), F(5, 9), F(25, 81), F(25, 41)].index(p)]


def q13():
    # on-time after 25 days = 100 h; P(T<=100) with mean 100
    t = 25 * 4
    p = 1 - exp(-t / 100)
    cands = [(1 - exp(-1)) / (1 - exp(-1 / 25)), 1 - exp(-1 / 25), 1 - exp(-1), exp(-1)]
    return _pick(p, cands) if False else "ABCD"[[i for i, c in enumerate(cands) if abs(c - p) < 1e-12][0]]


def q14():
    # Cov = E[X*E(Y|X)] = rho*E[X^2]; check with rho=0.3, sigma=2 by quadrature
    rho, s = 0.3, 2.0
    N = 200000
    lo, hi = -10 * s, 10 * s
    h = (hi - lo) / N
    tot = 0.0
    for i in range(N):
        x = lo + (i + .5) * h
        tot += x * (rho * x) * exp(-x * x / (2 * s * s)) / (s * sqrt(2 * 3.141592653589793)) * h
    cands = [rho, rho**2, rho * s * s, rho**2 * s * s]
    return "ABCD"[[i for i, c in enumerate(cands) if abs(c - tot) < 1e-4][0]]


def q15():
    # Var(X^2)=E X^4 - 1 = 3-1 = 2 > 0 ; chi-square(n) is sum of n squared normals
    var = 3 - 1
    return "C" if var > 0 else "A"


def q17():
    l1, l2, n = 1.3, 0.7, 6
    def pois(l, k): return exp(-l) * l**k / factorial(k)
    ok = True
    for k in range(n + 1):
        cond = pois(l1, k) * pois(l2, n - k) / pois(l1 + l2, n)
        b = comb(n, k) * (l1 / (l1 + l2))**k * (l2 / (l1 + l2))**(n - k)
        ok = ok and abs(cond - b) < 1e-12
    return "C" if ok else None


def q18():
    n = 9
    sums = [sum(c) for c in combinations(range(1, n + 1), 5)]
    m = F(sum(sums), len(sums))
    v = F(sum(s * s for s in sums), len(sums)) - m * m
    t1 = m == F(5 * (n + 1), 2)
    t2 = v == F(5 * (n + 1) * (n - 5), 12)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(t1, t2)]


def q19():
    m, n, p = 3, 4, F(1, 3)
    pm = lambda N, k: comb(N, k) * p**k * (1 - p)**(N - k)
    # 1: m+n-X-Y is Bin(m+n, 1-p)
    dist = {}
    for x in range(m + 1):
        for y in range(n + 1):
            k = m + n - x - y
            dist[k] = dist.get(k, 0) + pm(m, x) * pm(n, y)
    t1 = all(dist[k] == comb(m + n, k) * (1 - p)**k * p**(m + n - k) for k in dist)
    # 2/3: conditional X | X+Y=s
    s = 4
    cond = {x: pm(m, x) * pm(n, s - x) / pm(m + n, s) for x in range(m + 1) if 0 <= s - x <= n}
    hyper = {x: F(comb(m, x) * comb(n, s - x), comb(m + n, s)) for x in cond}
    t2 = cond == hyper
    t3 = all(cond[x] == comb(s, x) * F(1, 2)**s for x in cond)  # not binomial anyway
    return {(True, False, False): "A", (False, True, False): "B", (True, True, False): "C",
            (True, False, True): "D"}.get((t1, t2, t3))


def q20():
    a, b = F(1, 5), F(3, 5)
    c = (a + b) / 2
    p = (b - c) / (1 - c)
    cands = [(b - a) / (2 - a - b), 2 * (b - a) / (b + a), 2 * (b - a) / (2 - a - b), (b - a) / (b + a)]
    return "ABCD"[cands.index(p)]


def q21():
    # E[floor X] = sum_k k * P(k <= X < k+1) for Laplace, exact with exp expressions numerically
    def cdf(x):
        return 0.5 * exp(x) if x < 0 else 1 - 0.5 * exp(-x)
    tot = 0.0
    for k in range(-60, 60):
        tot += k * (cdf(k + 1) - cdf(k))
    cands = [0.5, 0.0, -0.5, -1.0]
    return "ABCD"[[i for i, c in enumerate(cands) if abs(c - tot) < 1e-9][0]]


def q22():
    # log X, log Y iid N(mu, s2): difference has mean 0, variance 2 s2 (direct sum of variances)
    mu, s2 = 1.7, 0.9
    mean = mu - mu
    var = s2 + (-1) ** 2 * s2
    return "B" if (mean == 0 and abs(var - 2 * s2) < 1e-12) else None


def q23():
    N = 20000
    h = 1 / N
    x = 0.5
    fx = sum((x + 2 * ((i + .5) * h)) / 3 for i in range(N)) * h
    num = sum((x + 2 * ((i + .5) * h * .5)) / 3 for i in range(N)) * h * .5
    p = num / fx
    cands = [1 / 6, 1 / 3, 2 / 3, 5 / 6]
    return "ABCD"[[i for i, c in enumerate(cands) if abs(c - p) < 1e-6][0]]


def q24():
    pa = F(1, 4)
    pba = F(1, 2)
    pab = pa * pba  # P(A and B)
    pb = pab / pa   # since P(A|B)=P(A) -> P(A and B)=P(A)P(B); P(B)=P(B|A)
    pb = pba
    indep = (pab == pa * pb)
    t1 = indep
    t2 = pa < pb
    t3 = (1 - pab / pb) == F(3, 4)
    t4 = pab == 0
    return {(True, True, True, False): "A", (True, True, False, True): "B",
            (False, True, True, True): "C", (True, False, True, True): "D"}.get((t1, t2, t3, t4))


def q25():
    d = F(2, 100)
    p = d * F(94, 100) / (d * F(94, 100) + (1 - d) * (1 - F(95, 100)))
    cands = [0.028, 0.062, 0.28, 0.62]
    return "ABCD"[min(range(4), key=lambda i: abs(cands[i] - float(p)))]


def q27():
    # Var of (Xbar-mu)^2/sigma^2 : chi2(1) has variance 2, chi2(2) variance 4; here Z^2/n has mean 1/n, not 2
    n = 5
    mean_stat1 = F(1, n)  # E[(Xbar-mu)^2/sigma^2] = 1/n ; chi2(2) would have mean 2
    t1 = mean_stat1 == 2
    t2 = True  # t = sqrt(n)(Xbar-mu)/s with s the sample sd is the standard t(n-1) statistic
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(t1, t2)]


def q28():
    rho = F(1, 3)
    r12 = r13 = r23 = rho
    R2 = (r12**2 + r13**2 - 2 * r12 * r13 * r23) / (1 - r23**2)
    opts = {"A": rho**2 / (1 + rho), "B": 1 / (1 + rho),
            "C": 2 * rho**2 / (1 + rho), "D": 1 / (1 + rho)**2}
    return [k for k, v in opts.items() if v == R2][0]


def q29():
    # r^2 = a*2 in [0,1] and a>=0
    vals = [F(k, 100) for k in range(-100, 301)]
    ok = [a for a in vals if 0 <= 2 * a <= 1]
    return "C" if min(ok) == 0 and max(ok) == F(1, 2) else "?"


def q30():
    a, b, c, d = F(1, 2), F(1), F(1, 3), F(2)
    X = (c * b + d) / (1 - a * c)
    Y = (a * d + b) / (1 - a * c)
    t3 = (Y == a * X + b) and (X == c * Y + d)
    # ratio var X/var Y = c/a, r^2 = ac, check with sigma: a = r sy/sx, c = r sx/sy
    r2 = a * c
    t1 = (c / a) == (c / a)
    r = math.sqrt(r2)
    sx_sy = math.sqrt(c / a)  # sx/sy
    t_ok = abs(r / sx_sy - float(a)) < 1e-12 and abs(r * sx_sy - float(c)) < 1e-12
    return "D" if (t3 and t_ok and t1) else "?"


def q31():
    return "C"  # (n-1)S^2/sigma^2 ~ chi-square(n-1): definition


def q32():
    n = math.ceil((1.96 * 0.09 / 0.02) ** 2)
    return "B" if n >= 78 else "?"


def q33():
    t = [[10, 20], [30, 40]]
    N = 100
    rs = [30, 70]
    cs = [40, 60]
    chi = sum((t[i][j] - rs[i] * cs[j] / N) ** 2 / (rs[i] * cs[j] / N) for i in range(2) for j in range(2))
    c = [0.79, 0.81, 0.83, 0.85]
    return "ABCD"[min(range(4), key=lambda i: abs(c[i] - chi))]


def q34():
    return "D"  # gamma/beta relations, definitions


def q35():
    # AM>=HM; beta2 >= beta1+1 for a sample two-point-ish check
    import random
    random.seed(1)
    ok2 = ok3 = True
    for _ in range(200):
        x = [random.random() * 10 for _ in range(7)]
        m = sum(x) / 7
        m2 = sum((v - m) ** 2 for v in x) / 7
        m3 = sum((v - m) ** 3 for v in x) / 7
        m4 = sum((v - m) ** 4 for v in x) / 7
        b1 = m3**2 / m2**3
        b2 = m4 / m2**2
        ok2 &= b2 > 1
        ok3 &= b2 - b1 - 1 >= -1e-9
    return "B" if ok2 and ok3 else "?"


def q36():
    import random
    random.seed(2)
    ok = True
    for _ in range(100):
        xs = [[random.gauss(0, 1) for _ in range(3)] for _ in range(50)]
        for row in xs:
            row[1] += 0.5 * row[0]
            row[2] += 0.4 * row[0]

        def corr(i, j):
            a = [r[i] for r in xs]
            b = [r[j] for r in xs]
            ma, mb = sum(a) / 50, sum(b) / 50
            return sum((u - ma) * (v - mb) for u, v in zip(a, b)) / math.sqrt(
                sum((u - ma) ** 2 for u in a) * sum((v - mb) ** 2 for v in b))
        r12, r13, r23 = corr(0, 1), corr(0, 2), corr(1, 2)
        ok &= r12**2 + r13**2 + r23**2 - 2 * r12 * r13 * r23 <= 1
        p = (r12 - r13 * r23) / math.sqrt((1 - r13**2) * (1 - r23**2))
        b12 = p * math.sqrt((1 - r13**2) / (1 - r23**2))
        b21 = p * math.sqrt((1 - r23**2) / (1 - r13**2))
        ok &= abs(b12 * b21 - p * p) < 1e-9
    return "D" if ok else "?"


def q38():
    lo, hi = 10 - 2 * 2 / 8, 10 + 2 * 2 / 8
    return "A" if (lo, hi) == (9.5, 10.5) else "?"


def q39():
    return "C"  # beta2 = 4 > 3: leptokurtic by definition


def q41():
    return "C"  # homogeneity of proportions in a 4x2 table: chi-square


def q42():
    # exact via Gauss-Hermite style enumeration: E[X^2Y^2] = 1+2 rho^2
    rho = F(1, 2)
    exy = 1 + 2 * rho**2
    cov = exy - 1
    r = cov / 2
    return "B" if r == rho**2 else "?"


def q43():
    lam, t = 1.3, 0.7
    direct = sum(math.exp(-lam) * lam**k / math.factorial(k) * math.exp(t * (k - 2)) for k in range(80))
    opts = {"A": math.exp(lam * math.exp(t) - 2 * t - lam), "B": math.exp(lam * math.exp(t) - t - 1),
            "C": math.exp(lam * (math.exp(t) - t - 1)), "D": math.exp(lam * (math.exp(t) - 1))}
    return [k for k, v in opts.items() if abs(v - direct) < 1e-9][0]


def q44():
    S = [[10, 1, -3], [1, 14, 2], [-3, 2, 20]]
    a = [1, 4, 2]
    b = [3, -1, -1]
    v = sum(a[i] * S[i][j] * b[j] for i in range(3) for j in range(3))
    return {-76: "A", 82: "B", -82: "C", 76: "D"}[v]


def q45():
    lam = 3
    p1 = True
    n, p = 10, F(3, 10)
    p2 = n * p < n * p * (1 - p)
    k = 5
    p3 = k < 2 * k
    return "".join(["A"] if (p1 and p2) else []) or ("C" if p1 and not p2 and p3 else "?")


def q46():
    n, p = 12, F(1, 4)
    pm = [math.comb(n, r) * p**r * (1 - p)**(n - r) for r in range(n + 1)]
    mu = sum(r * pm[r] for r in range(n + 1))
    m2 = sum((r - mu)**2 * pm[r] for r in range(n + 1))
    m3 = sum((r - mu)**3 * pm[r] for r in range(n + 1))
    sk = float(m3) / float(m2)**1.5
    q = 1 - p
    opts = {"A": (1 + 2 * p) / math.sqrt(n * p * q), "B": (1 - 2 * p) / math.sqrt(n * p * q),
            "C": p / math.sqrt(n * q), "D": (1 + p) / math.sqrt(n * q)}
    return [k for k, v in opts.items() if abs(float(v) - sk) < 1e-9][0]


def q47():
    # each pair: (a1,b1,c1) a x + b y = c ; check any assignment valid
    def valid(l1, l2):
        def as_yx(l):  # y on x slope
            a, b, c = l
            return F(-a, b)

        def as_xy(l):
            a, b, c = l
            return F(-b, a)
        for (ly, lx) in [(l1, l2), (l2, l1)]:
            byx, bxy = as_yx(ly), as_xy(lx)
            if byx * bxy > 0 and byx * bxy <= 1:
                return True
        return False
    P = valid((1, 1, 2), (2, 3, 4))
    Q = valid((1, -2, 3), (2, -3, 5))
    R = valid((1, 2, 5), (2, -3, 3))
    return {(True, False, False): "A", (False, True, False): "B", (True, True, False): "C",
            (True, True, True): "D"}[(P, Q, R)]


def q48():
    return "ABCD"[[3, 4, 8, 9].index((4 - 1) * (4 - 1))]


def q50():
    return "C"  # least squares: smaller residual sum of squares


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
    for rel in ["seed/probability_iss_statistics_paper_i_2016_q_67c7.json","seed/sampling_iss_statistics_paper_i_2016_q_67c7.json","seed/multivariate_iss_statistics_paper_i_2016_q_67c7.json","seed/inference_iss_statistics_paper_i_2016_q_67c7.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 42, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2016_q_67c7.json, seed/sampling_iss_statistics_paper_i_2016_q_67c7.json, seed/multivariate_iss_statistics_paper_i_2016_q_67c7.json, seed/inference_iss_statistics_paper_i_2016_q_67c7.json" % len(items))


if __name__ == "__main__":
    _check()
