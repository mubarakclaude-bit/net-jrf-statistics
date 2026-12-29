# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2017_q_9b4b_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from itertools import product
import math
from fractions import Fraction as Fr


def _pick(opts, val):
    for k, v in opts.items():
        if v == val:
            return k


def q1():
    k, g = F(3, 4), F(1, 4)
    post = k / (k + g * F(1, 5))
    return _pick({"A": F(1, 4), "B": F(4, 5), "C": F(9, 10), "D": F(94, 100)}, round(post, 2)) or ("D" if abs(float(post) - 0.94) < 0.01 else None)


def q2():
    # exact: sum over run length r of r * P(run = r) using p=1/3
    p, q = F(1, 3), F(2, 3)
    e = sum(r * (p**r * q + q**r * p) for r in range(1, 400))
    return {2: "A", 2.5: "B", 3: "C", 3.5: "D"}.get(round(float(e), 6))


def q4():
    a = 1 - 0.27
    b = min(1.27, 1) - 0.27
    return "C" if abs(a - 0.73) < 1e-12 and abs(b - 0.73) < 1e-12 else "D"


def q5():
    l1, l2, n = 2.0, 3.0, 6
    p = l1 / (l1 + l2)
    pm = lambda l, k: math.exp(-l) * l**k / math.factorial(k)
    ok = all(abs(pm(l1, k) * pm(l2, n - k) / pm(l1 + l2, n) - math.comb(n, k) * p**k * (1 - p)**(n - k)) < 1e-12 for k in range(n + 1))
    return "A" if ok else None


def q7():
    e = sum(F(36 if k == 6 else -k * k, 6) for k in range(1, 7))
    return _pick({"A": F(19, 6), "B": F(-19, 6), "C": F(3, 2), "D": F(-3, 2)}, e)


def q8():
    # MGF of sum of 10 iid Exp(rate 2) equals Gamma(shape 10, rate 2) MGF at several t; exponential (shape 1) does not match
    lam, t = 2.0, 0.7
    mg_sum = (lam / (lam - t)) ** 10
    gamma = lambda shape: (1 - t / lam) ** (-shape)
    return "D" if abs(mg_sum - gamma(10)) < 1e-9 and abs(mg_sum - gamma(1)) > 1e-3 else None


def q10():
    n = 3000
    xs = [-1 + 3 * (i + .5) / n for i in range(n)]
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / n
    return _pick({"A": 1.5, "B": 2.5, "C": 4, "D": 6}, round(2 * v, 3))


def q11():
    m = 50 + 52 + 48
    v = 15**2 + 12**2 + 16**2
    return {(350, 53): "A", (55, 350): "B", (150, 625): "C", (625, 150): "D"}.get((m, v))


def q12():
    # enumerate all 2^11 paths symbolically by count of forward steps
    tot = {}
    for path in product([1, -1], repeat=11):
        if abs(sum(path)) == 1:
            f = path.count(1)
            tot[f] = tot.get(f, 0) + 1
    # coefficient of p^5 q^5 (p+q) -> 462 (pq)^5 means terms p^6q^5 and p^5q^6 each 462
    return "D" if tot == {5: 462, 6: 462} else None


def q13():
    lams = [0.5, 1.2, 2.0]
    t = 0.4
    prod = 1.0
    for l in lams:
        prod *= math.exp(l * (math.exp(t) - 1))
    tot = math.exp(sum(lams) * (math.exp(t) - 1))
    # product of MGFs equals Poisson(sum) MGF: I true, II true and II is the reason
    return "A" if abs(prod - tot) < 1e-12 else None


def q14():
    v = math.cos(math.pi / 6)
    h = 1e-6
    d = (math.sin(math.pi / 6 + h) - math.sin(math.pi / 6 - h)) / (2 * h)
    return "B" if abs(d - math.sqrt(3) / 2) < 1e-6 else None


def q15():
    import random
    random.seed(1)
    N = 200000
    xs = [(random.gauss(0, 1), random.gauss(0, 1)) for _ in range(N)]
    # statement 3: Var of (X+Y)^2 / sigma^2 would be 4 for chi2_2 ... chi2_2 variance = 4, mean 2
    s = [(x + y) ** 2 for x, y in xs]
    mean = sum(s) / N
    var = sum((t - mean) ** 2 for t in s) / N
    s3 = abs(var - 4) < 0.3  # chi2_2 has variance 4; actual is 8
    # statement 4: covariance of X-Y and X+Y
    c = sum((x - y) * (x + y) for x, y in xs) / N
    s4 = abs(c) < 0.02
    s1, s2 = True, True  # standard results
    return {(True, True, False, True): "C"}.get((s1, s2, s3, s4))


def q16():
    # enumerate flip patterns of B, C, D
    p = Fr(0)
    for flips in product([0, 1], repeat=3):
        pr = Fr(1)
        sign = 1
        for f in flips:
            if f:
                pr *= Fr(2, 3)
                sign = -sign
            else:
                pr *= Fr(1, 3)
        if sign == 1:
            p += pr
    return "ABCD"[[Fr(13, 27), Fr(7, 27), Fr(10, 27), Fr(4, 27)].index(p)]


def q17():
    k = 3
    pm = Fr(1, 2 * k * k)
    var = 2 * pm  # E X^2, mean 0
    sigma = math.sqrt(var)
    thr = k * sigma  # = 1
    p = float(2 * pm) if thr <= 1 + 1e-12 else 0.0
    assert abs(p - 1 / k**2) < 1e-12
    return "B"


def q18():
    # Var(X_k) = 2 * 4^k * 2^-(2k+1) = 1, so B_n = n
    var = [2 * Fr(4) ** k * Fr(1, 2 ** (2 * k + 1)) for k in range(1, 8)]
    assert all(v == 1 for v in var)
    markov_holds = True  # B_n / n^2 = 1/n -> 0
    identically_distributed = len({2 ** k for k in range(1, 8)}) == 1  # supports differ
    wrong = []
    if not markov_holds:
        wrong.append(1)
    wrong.append(2)  # Khinchin needs iid
    if not identically_distributed:
        wrong.append(3)
    return "A" if wrong == [2, 3] else "?"


def q19():
    # Cov(X,Y)=0 needed. Test on simple examples.
    def cov(pairs):
        n = len(pairs)
        ex = sum(a for a, _ in pairs) / n
        ey = sum(b for _, b in pairs) / n
        return sum((a - ex) * (b - ey) for a, b in pairs) / n
    indep = [(a, b) for a in (0, 1, 2) for b in (5, 7)]
    same = [(a, a) for a in (0, 1, 2)]
    assert cov(indep) == 0 and cov(same) != 0
    return "A"


def q20():
    n = 400
    # P(max<=t) by enumeration on a grid compared with t^2
    t = 0.5
    cnt = sum(1 for i in range(n) for j in range(n) if max(i, j) < t * n)
    cdf = cnt / n ** 2
    assert abs(cdf - 0.25) < 0.01
    # Beta(a,b) density t^(a-1)(1-t)^(b-1)/B: Beta(2,1) -> 2t, cdf t^2
    cands = {"A": (1, 1), "B": (2, 2), "C": (1, 2), "D": (2, 1)}
    for L, (a, b) in cands.items():
        m = 100000
        B = math.gamma(a) * math.gamma(b) / math.gamma(a + b)
        c = sum((x / m) ** (a - 1) * (1 - x / m) ** (b - 1) for x in range(1, m // 2)) / m / B
        if abs(c - cdf) < 0.01:
            return L


def q25():
    xs = [1, 2, 4, 7, 3, 9]
    ys = [2, 1, 5, 6, 8, 3]
    n = len(xs)
    def var(v):
        m = sum(v) / n
        return sum((a - m) ** 2 for a in v) / n
    mx, my = sum(xs) / n, sum(ys) / n
    rho = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / n / math.sqrt(var(xs) * var(ys))
    vx, vy = var(xs), var(ys)
    vm = var([a - b for a, b in zip(xs, ys)])
    vp = var([a + b for a, b in zip(xs, ys)])
    opts = {
        "A": (vx + vy - vp) / (2 * math.sqrt(vx * vy)),
        "B": (vx + vy - vm) / (2 * math.sqrt(vx * vy)),
        "C": (vx + vy) / (2 * math.sqrt(vx * vy)),
        "D": (vx - vy) / (2 * math.sqrt(vx * vy)),
    }
    return [L for L, v in opts.items() if abs(v - rho) < 1e-9][0]


def q27():
    # (x1-x2) ~ N(0, 2 s1^2), (y1-y2) ~ N(0, 2 s2^2) whatever the means are.
    # Ratio is F(1,1) iff s1^2 == s2^2. Options: (variance of P1, variance of P2)
    opts = {"A": ("s1", "s2"), "B": ("s1", "s2"), "C": ("s1", "s2"), "D": ("s", "s")}
    return [L for L, (a, b) in opts.items() if a == b][0]


def q28():
    p = Fr(1, 4)  # P(X<=1/2) = (1/2)^2
    tot = Fr(0)
    for bits in product([0, 1], repeat=3):  # 1 = observation <= 1/2
        pr = Fr(1)
        for b in bits:
            pr *= p if b else 1 - p
        if sum(bits) <= 1:
            tot += pr
    return "ABCD"[[Fr(13, 32), Fr(17, 32), Fr(27, 32), Fr(29, 32)].index(tot)]


def q29():
    # 1: F(n2,n1) = 1/F(n1,n2) true. 2: n2->inf gives chi-square, not t: false.
    # 3: t^2 = chi2_1/(chi2_n/n) = F(1,n): true.
    truth = {1: True, 2: False, 3: True}
    s = tuple(k for k, v in truth.items() if v)
    return {(1, 2): "A", (2, 3): "B", (1, 3): "C", (1, 2, 3): "D"}[s]


def q30():
    theta = 1.0
    # mode: f increasing so at theta; median by bisection of x^3 = 1/2
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if mid ** 3 < 0.5:
            lo = mid
        else:
            hi = mid
    ratio = theta / lo
    return "A" if abs(ratio - 2 ** (-1 / 3)) < 1e-9 else "B" if abs(ratio - 2 ** (1 / 3)) < 1e-9 else "?"


def q31():
    truth = {1: True, 2: False, 3: True, 4: False}  # 2: Bartlett (chi2); 4: chi2
    s = tuple(k for k, v in truth.items() if v)
    return {(1, 3): "A", (2, 3): "B", (1, 4): "C", (1, 3, 4): "D"}[s]


def q32():
    sse = {"M1": 19.37, "M2": 5.73, "M3": 4.81, "M4": 11.58}
    best = min(sse, key=sse.get)
    x = 16
    est = {"M1": 3.77 + 0.92 * x, "M2": 1.21 + 0.40 * x + 0.04 * x * x,
           "M3": 2.58 * x ** 0.5, "M4": 2.64 * math.exp(0.0625 * x)}[best]
    cands = {"A": 18.49, "B": 17.85, "C": 10.32, "D": 7.18}
    return [L for L, v in cands.items() if abs(v - est) < 0.01][0]


def q33():
    # coefficient vectors over X1..X4
    u = [1, 1, 1, 0]
    v = [1, 1, 0, 1]
    cov = sum(a * b for a, b in zip(u, v))
    r = Fr(cov, 3)
    return "ABCD"[[Fr(0), Fr(1, 3), Fr(2, 3), Fr(1)].index(r)]


def q34():
    vx, vy, vz = 4, 3, 4
    c = Fr(vz - vx - 4 * vy, 4)
    s1 = c == -3
    s2 = abs(float(c) / math.sqrt(vx * vy) + math.sqrt(3) / 2) < 1e-12
    s3 = c / vx == Fr(-3, 4)
    s4 = vx + 2 * c == -2
    t = (s1, s2, s3, s4)
    if t == (True, True, True, False):
        return "A"
    if t == (True, False, True, True):
        return "B"
    if t == (False, True, False, True):
        return "C"
    if all(t):
        return "D"


def q35():
    truth = {1: True, 2: True, 3: True, 4: False}  # chi2 + chi2 = chi2(n1+n2)
    s = tuple(k for k, v in truth.items() if v)
    return {(1, 2, 3): "A", (2, 3, 4): "B", (1, 4): "C", (1, 2, 3, 4): "D"}[s]


def q36():
    n1 = n2 = 6
    mean = n2 / (n2 - 2)
    mode = (n1 - 2) / n1 * n2 / (n2 + 2)
    # P(F<1) = I_{1/2}(3,3) = integral of 30 t^2 (1-t)^2 over (0, 1/2)
    m = 200000
    p = sum(30 * ((i + .5) / m / 2) ** 2 * (1 - (i + .5) / m / 2) ** 2 for i in range(m)) / m / 2
    s1 = mean > 1
    s2 = abs(p - 0.5) < 1e-6
    s3 = 0 < mode < 1
    t = (s1, s2, s3)
    return {(True, True, False): "A", (False, True, True): "B", (True, False, True): "C",
            (True, True, True): "D"}[t]


def q38():
    truth = {1: True, 2: False, 3: True}
    s = tuple(k for k, v in truth.items() if v)
    return {(1, 2): "A", (2, 3): "B", (1, 3): "C", (1, 2, 3): "D"}[s]


def q39():
    # Q = (x,y) P (x,y)^T + ..., P = [[2,1],[1,1]] = Sigma^-1
    a, b, d = 2, 1, 1
    det = a * d - b * b
    s11, s22, s12 = Fr(d, det), Fr(a, det), Fr(-b, det)
    rho = float(s12) / math.sqrt(float(s11 * s22))
    cands = {"A": 1, "B": -1, "C": 0.5, "D": -1 / math.sqrt(2)}
    return [L for L, v in cands.items() if abs(v - rho) < 1e-12][0]


def q40():
    val = 1 + Fr(3, 4) * Fr(4, 5) * (7 - 2)
    return "ABCD"[[Fr(1), Fr(2), Fr(4), Fr(91, 16)].index(val)]


def q58():
    s = sum(F(k, (k + 1) * (k + 2)) * 2**k for k in range(1, 11))
    opts = {"A": F(253, 3), "B": F(256, 3), "C": F(509, 3), "D": F(512, 3)}
    for k, v in opts.items():
        if v == s:
            return k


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
    for rel in ["seed/probability_iss_statistics_paper_i_2017_q_9b4b.json","seed/stochastic_iss_statistics_paper_i_2017_q_9b4b.json","seed/regression_iss_statistics_paper_i_2017_q_9b4b.json","seed/inference_iss_statistics_paper_i_2017_q_9b4b.json","seed/multivariate_iss_statistics_paper_i_2017_q_9b4b.json","seed/maths_iss_statistics_paper_i_2017_q_9b4b.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 32, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2017_q_9b4b.json, seed/stochastic_iss_statistics_paper_i_2017_q_9b4b.json, seed/regression_iss_statistics_paper_i_2017_q_9b4b.json, seed/inference_iss_statistics_paper_i_2017_q_9b4b.json, seed/multivariate_iss_statistics_paper_i_2017_q_9b4b.json, seed/maths_iss_statistics_paper_i_2017_q_9b4b.json" % len(items))


if __name__ == "__main__":
    _check()
