# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in gate_statistics_paper_2022_with_an_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
import random
import itertools
from fractions import Fraction as F
import cmath
from itertools import product
from math import comb, factorial, sqrt
import math, cmath


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def _rank(a):
    a = [[F(x) for x in r] for r in a]
    rk = 0
    for c in range(len(a[0])):
        p = next((r for r in range(rk, len(a)) if a[r][c] != 0), None)
        if p is None:
            continue
        a[rk], a[p] = a[p], a[rk]
        for r in range(len(a)):
            if r != rk and a[r][c] != 0:
                f = a[r][c] / a[rk][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[rk])]
        rk += 1
    return rk


def _simpson(f, a, b, n=2000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def _det(m):
    if len(m) == 1:
        return m[0][0]
    return sum((-1) ** j * m[0][j] * _det([r[:j] + r[j + 1:] for r in m[1:]]) for j in range(len(m)))


def _pick(values, target):
    return "ABCD"[min(range(4), key=lambda i: abs(values[i] - target))]


def q11():
    opts = [F(3, 4), F(1, 3), F(1, 2), F(1, 4)]
    good = []
    M = [[F(3), F(1)], [F(0), F(0)]]
    for L, a in zip("ABCD", opts):
        P = [[(i == j) + M[i][j] for j in range(2)] for i in range(2)]
        Q = [[(i == j) - a * M[i][j] for j in range(2)] for i in range(2)]
        if _mm(P, Q) == [[1, 0], [0, 1]]:
            good.append(L)
    assert len(good) == 1
    return good[0]


def q12():
    # integrate the true process as N independent unit deaths at rate 5 and test the derivative formulas
    N, t, h = 4, 0.17, 1e-6

    def p(i, s):
        if i > N:
            return 0.0
        q = math.exp(-5 * s)
        return math.comb(N, i) * q ** i * (1 - q) ** (N - i)

    d = lambda i: (p(i, t + h) - p(i, t - h)) / (2 * h)
    minus = all(abs(d(i) - (5 * (i + 1) * p(i + 1, t) - 5 * i * p(i, t))) < 1e-4 for i in range(N)) and abs(d(N) + 5 * N * p(N, t)) < 1e-4
    start_top = p(N, 0) == 1
    assert minus
    return "B" if start_top else "D"


def q13():
    rng = random.Random(13)
    n, reps = 4, 100000
    s2 = s = 0.0
    for _ in range(reps):
        x = [rng.gauss(0, 1) for _ in range(n)]
        m = sum(x) / n
        v = sum((y - m) ** 2 for y in x) / (n - 1)
        s2 += v
        s += math.sqrt(v)
    one = abs(s2 / reps - 1) < 0.02 and abs(s / reps - 1) < 0.02
    ss = 7.3
    ll = lambda v: -n / 2 * math.log(v) - ss / (2 * v)
    best = max((k / 1000 for k in range(100, 10000)), key=ll)
    two = abs(best - ss / n) < 0.002
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(one, two)]


def q14():
    f = lambda x, y: x * x * y / (x * x + y * y)
    fx = lambda x, y: (f(x + 1e-6 * abs(x + y + 1e-9), y) - f(x - 1e-6 * abs(x + y + 1e-9), y)) / (2e-6 * abs(x + y + 1e-9))
    pts = lambda r: [(r * math.cos(k / 50 + 0.003), r * math.sin(k / 50 + 0.003)) for k in range(315)]
    fb = max(abs(f(*p)) for p in pts(1e6)) < 100
    db = max(abs(fx(*p)) for r in (1e-3, 1, 1e3) for p in pts(r)) < 10
    return {(True, False): "A", (False, True): "B", (False, False): "C", (True, True): "D"}[(fb, db)]


def q15():
    rng = random.Random(15)

    def D(u):
        u = sorted(u)
        n = len(u)
        return max(max((i + 1) / n - v, v - i / n) for i, v in enumerate(u))

    def mean(draw, cdf):
        return sum(D([cdf(draw()) for _ in range(20)]) for _ in range(8000)) / 8000

    a = mean(rng.random, lambda x: x)
    b = mean(lambda: rng.expovariate(2), lambda x: 1 - math.exp(-2 * x))
    one = abs(a - b) < 0.004
    two = D([rng.random() for _ in range(200000)]) < 0.01
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(one, two)]


def q16():
    P1 = [[1, 0, 0], [F(1, 3), F(1, 2), F(1, 6)], [0, 0, 1]]
    P2 = [[F(1, 6), F(1, 3), F(1, 2)], [F(1, 4), 0, F(3, 4)], [0, 1, 0]]
    uniq = lambda P: 3 - _rank([[P[j][i] - (i == j) for j in range(3)] for i in range(3)]) == 1
    return {(True, True): "A", (True, False): "B", (False, True): "C", (False, False): "D"}[(uniq(P1), uniq(P2))]


def q17():
    rng = random.Random(17)
    p, n, reps = 6, 20, 6000
    tr = tot = tot2 = 0.0
    for _ in range(reps):
        X = [[rng.gauss(0, 1) for _ in range(p)] for _ in range(n)]
        m = [sum(r[j] for r in X) / n for j in range(p)]
        W = [[sum((r[i] - m[i]) * (r[j] - m[j]) for r in X) for j in range(p)] for i in range(p)]
        tr += sum(W[i][i] for i in range(p))
        A = [[W[i][j] / (n - 1) for j in range(p)] + [X[2][i]] for i in range(p)]
        for c in range(p):
            for r in range(c + 1, p):
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
        z = [0.0] * p
        for r in range(p - 1, -1, -1):
            z[r] = (A[r][p] - sum(A[r][k] * z[k] for k in range(r + 1, p))) / A[r][r]
        q = sum(X[2][i] * z[i] for i in range(p))
        tot += q
        tot2 += q * q
    one = abs(tr / reps - 19 * p) < 1.5
    mean, var = tot / reps, tot2 / reps - (tot / reps) ** 2
    two = abs(mean - 6) < 0.4 and abs(var - 12) < 1.5
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(one, two)]


def q18():
    # simulate coverage with chi-square quantiles found from the exact even-df survival function
    def quant(alpha, df):
        sf = lambda x: math.exp(-x / 2) * sum((x / 2) ** k / math.factorial(k) for k in range(df // 2))
        lo, hi = 0.0, 300.0
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if sf(mid) > alpha else (lo, mid)
        return lo

    rng = random.Random(18)
    th, reps = 2.5, 20000
    T = [sum(rng.expovariate(1 / th) for _ in range(18)) for _ in range(reps)]
    good = []
    for L, (c, df) in zip("ABCD", [(2, 36), (2, 18), (1, 36), (1, 18)]):
        a, b = quant(0.01, df), quant(0.99, df)
        cov = sum(c * t / a < th < c * t / b for t in T) / reps
        if abs(cov - 0.98) < 0.006:
            good.append(L)
    assert len(good) == 1
    return good[0]


def q19():
    # exact moments in N(theta, theta^2): a non-zero function of (T1, T2) with mean zero for every theta
    def zero(theta, n):
        ET1sq = n * theta ** 2 + (n * theta) ** 2
        ET2 = n * 2 * theta ** 2
        return 2 * ET1sq - (n + 1) * ET2

    incomplete = all(zero(F(t, 3), n) == 0 for t in range(1, 10) for n in range(2, 8))
    x = (1, 3)
    nonzero = 2 * sum(x) ** 2 - 3 * sum(v * v for v in x) != 0
    return "B" if incomplete and nonzero else "?"


def q20():
    p = F(sum(sum(w) >= 4 for w in itertools.product((0, 1), repeat=6)), 64)
    return "ABCD"[[F(21, 32), F(9, 64), F(11, 32), F(7, 64)].index(p)]


def q21():
    a = [3.0]
    for _ in range(300):
        a.append(8 / (7 / a[-1] + a[-1] ** 2 / 343))
    one = all(y > x for x, y in zip(a, a[1:]) if 7 - x > 1e-9)
    two = 3 <= a[-1] <= 7 + 1e-9 and abs(a[-1] - a[-2]) < 1e-9
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(one, two)]


def q22():
    # try Jordan forms: nilpotent of index at most 2 with b blocks of size 2 and s of size 1
    best = 0
    for b in range(0, 20):
        for s in range(0, 20):
            if b + s == 6:
                best = max(best, 2 * b + s)
    n = 12
    M = [[1 if (i % 2 == 0 and j == i + 1) else 0 for j in range(n)] for i in range(n)]
    assert not any(any(r) for r in _mm(M, M)) and n - _rank(M) == 6
    return best


def q23():
    basis = [(1, -1, 0, 0), (0, 1, -1, 0), (0, 0, 1, -1)]
    w = (1, 1, 1, 1)
    assert all(sum(a * b for a, b in zip(w, s)) == 0 for s in basis)
    v = (1, -2, 1, 1)
    return float(F(sum(a * b for a, b in zip(v, w)) ** 2, sum(a * a for a in w)))


def q24():
    c = [1, 2]
    t = [2, 3]
    return sum(c[i] * c[j] * min(t[i], t[j]) for i in range(2) for j in range(2))


def q25():
    lx, ly = math.sqrt(2 / 0.5), math.sqrt(2 / (2 / 9))
    h = 1e-4
    s = sum(ly * math.exp(-ly * y) * (1 - math.exp(-lx * 2 * y)) * h for y in ((k + 0.5) * h for k in range(150000)))
    return round(s, 2)


def q26():
    cdf = lambda k: 1 - 0.75 ** k
    return round(sum(cdf(n + 3) - cdf(n) for n in range(400)), 2)


def q27():
    # raw moments of N(1, 4) by the recursion m_k = mu*m_(k-1) + (k-1)*var*m_(k-2)
    m = [1, 1]
    for k in range(2, 5):
        m.append(m[k - 1] + (k - 1) * 4 * m[k - 2])
    return (m[4] - m[2] ** 2) - m[2] ** 2


def q28():
    one = sum(math.exp(-2) * 2 ** k / math.factorial(k) for k in (0, 1))
    return round(math.exp(10) * one ** 5)


def q29():
    mid = lambda a, b: sum((a + (i + .5) * (b - a) / 1000) % 1 for i in range(1000)) * (b - a) / 1000
    total = sum(mid(k, k + 1) for k in range(3))
    return round((mid(0.5, 1) + mid(1, 2)) / total, 2)


def q30():
    def mgf_y(t):
        # any X with mean 1/2 and variance 1/4: Bernoulli(1/2)
        return (0.75 * math.exp(2 * t) + 0.25) * (0.5 + 0.5 * math.exp(t))
    h = 1e-4
    k = lambda t: math.log(mgf_y(t))
    return round((k(h) - 2 * k(0) + k(-h)) / h ** 2)


def q31():
    shape, scale = F(1, 6), 8
    mean, var = shape * scale, shape * scale ** 2
    assert mean * (3 - mean) == F(20, 9)
    h = F(1, 1000)
    g = lambda m: m * (3 - m)
    slope = (g(mean + h) - g(mean - h)) / (2 * h)
    return round(float(slope ** 2 * var), 2)


def q32():
    pm = lambda m, k: math.exp(-m) * m ** k / math.factorial(k)
    # joint law of N(3) and the independent increment N(5) - N(3)
    exy = ex = ey = 0.0
    for a in range(70):
        for b in range(50):
            p = pm(12, a) * pm(8, b)
            exy += p * a * (a + b)
            ex += p * a
            ey += p * (a + b)
    return round(exy - ex * ey)


def q33():
    unit_mean = _simpson(lambda u: u * 2 * (1 - u), 0, 1)
    return round(F(6 + 5 + 3 + 6, 4) / unit_mean)


def q34():
    paid, unpaid = 1.0, 0.0
    for _ in range(200):
        paid, unpaid = 0.7 * paid + 0.5 * unpaid, 0.3 * paid + 0.5 * unpaid
    return round(unpaid, 3)


def q35():
    p = F(2 ** 2, 16)
    pmf = [math.comb(8, k) * p ** k * (1 - p) ** (8 - k) for k in range(9)]
    m = sum(F(k, 8) * pmf[k] for k in range(9))
    v = sum(F(k, 8) ** 2 * pmf[k] for k in range(9)) - m ** 2
    return int(128 * v)


def q36():
    lam = [F(-1), F(1), F(2)]
    x = [r / l for r, l in zip([1, 2, 2], lam)]
    y = [r / l ** 2 for r, l in zip([1, -1, -2], lam)]
    val = sum((a + b) ** 2 for a, b in zip(x, y))
    return _pick([1.25, 0.25, 0.75, 1], float(val))


def q37():
    out = []
    for term in (lambda n: n / (n * n + 4), lambda n: 1 / (math.sqrt(n * n + 1) + n)):
        decreasing = all(term(n + 1) < term(n) for n in range(2, 5000))
        to_zero = term(10 ** 7) < 1e-6
        # n*term tends to a positive limit, so the absolute series diverges like the harmonic series
        harmonic = (10 ** 7) * term(10 ** 7) > 0.4
        out.append(decreasing and to_zero and harmonic)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[tuple(out)]


def q38():
    d = [(3, 6), (4, 4), (5, 7), (4, 7)]
    mu = [F(sum(p[i] for p in d), 4) for i in range(2)]
    s = [[sum((p[i] - mu[i]) * (p[j] - mu[j]) for p in d) / 4 for j in range(2)] for i in range(2)]
    r = [float(s[i][0] * mu[0] + s[i][1] * mu[1]) for i in range(2)]
    opts = [(3.5, 10), (7.5, 4), (4, 13.5), (10, 3.5)]
    return "ABCD"[opts.index(tuple(r))]


def q39():
    good = []
    for letter, a in zip("ABCD", [F(1), F(3, 2), F(2), F(1, 2)]):
        s = [[4, -1, 1], [-1, 2, a], [1, a, 2]]
        # partial correlation from the cofactors of the covariance matrix
        cof = lambda i, j: (-1) ** (i + j) * _det([[s[r][c] for c in range(3) if c != j] for r in range(3) if r != i])
        if _det(s) <= 0:
            continue
        rho = -float(cof(1, 2)) / math.sqrt(float(cof(1, 1) * cof(2, 2)))
        if abs(rho - 5 / 7) < 1e-9:
            good.append(letter)
    assert len(good) == 1
    return good[0]


def q40():
    def left(a):
        return _simpson(lambda y: min(y / a, math.sqrt(y)), 0, 2)
    total = _simpson(lambda t: 2 * t * t, 0, math.sqrt(2))
    lo, hi = math.sqrt(2), 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if left(mid) > total / 2:
            lo = mid
        else:
            hi = mid
    r = math.sqrt(2)
    return _pick([3 / r, 2 * r, r, 5 / (2 * r)], lo)


def q41():
    pts = [(F(4, 7), F(1, 3), F(1, 3)), (F(6, 7), F(2, 3), F(2, 3)),
           (F(1, 2), F(1, 3), F(2, 3)), (F(1, 2), F(2, 3), F(1, 3))]
    good = []
    for letter, (x, y, z) in zip("ABCD", pts):
        c = 3 * y + z
        mean = (F(2, 3) + c / 2) / (1 + c)
        if mean == x:
            good.append(letter)
    assert len(good) == 1
    return good[0]


def q42():
    opts = [(10.541, 31.623), (10.987, 31.126), (11.345, 30.524), (11.267, 30.542)]
    lo, hi = 10 / math.sqrt(0.9), 10 / math.sqrt(0.1)
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i][0] - lo) + abs(opts[i][1] - hi))]


def q43():
    # K = chi2_2 / (chi2_2 + chi2_5) is Beta(1, 5/2), density 2.5*(1-k)**1.5
    dens = lambda k: 2.5 * (1 - k) ** 1.5
    ek2 = _simpson(lambda k: k * k * dens(k), 0, 1, 20000)
    third = abs(ek2 - 8 / 63) < 1e-6
    # F(2,7) has mean 7/5, so compare it with E(7K/2) under the Beta law
    second = abs(_simpson(lambda k: 3.5 * k * dens(k), 0, 1, 20000) - 7 / 5) < 1e-3
    # independence: the joint density of (K, S), built from chi2_2 and chi2_5, must factorise
    chi = lambda x, d: x ** (d / 2 - 1) * math.exp(-x / 2) / (2 ** (d / 2) * math.gamma(d / 2))
    joint = lambda k, t: chi(k * t, 2) * chi((1 - k) * t, 5) * t
    first = all(math.isclose(joint(.2, t) * joint(.7, 9), joint(.2, 9) * joint(.7, t)) for t in (1, 4, 15))
    key = (first, second, third)
    return {(True, True, False): "A", (True, False, True): "B", (False, True, True): "C", (True, False, False): "D"}[key]


def q44():
    # (I): |CF of Exp(1)|^2 equals the Laplace CF
    one = all(abs(abs(1 / (1 - 1j * t)) ** 2 - 1 / (1 + t * t)) < 1e-12 for t in (0.3, 1, 4))
    # (II): a difference of iid variables has CF |phi|^2 >= 0
    two = all(math.sin(2 * t) / (2 * t) >= 0 for t in [i / 100 for i in range(1, 600)])
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(one, two)]


def q45():
    # P(X_n > e/2 log n) = n**(-e); Borel-Cantelli: the p-series sum diverges iff exponent <= 1
    res = []
    for letter, greater, eps_list in (("A", True, [0.3, 1]), ("B", False, [0.3, 1]),
                                      ("C", True, [1.5, 3]), ("D", False, [1.5, 3])):
        ok = True
        for e in eps_list:
            assert abs(math.exp(-2 * (e / 2) * math.log(50)) - 50 ** (-e)) < 1e-12
            diverges = (e <= 1) if greater else 1 - (10 ** 9) ** (-e) > 0.5  # terms do not tend to 0
            ok = ok and diverges
        if ok:
            res.append(letter)
    return "".join(res)


def q46():
    n = 10 ** 8
    out = []
    tail = 1 / (n + 1)
    if tail < 1e-6:
        out += ["A", "B"]
    if abs(n * F(1, n + 1) - 0) < 1e-3:
        out.append("C")
    # subsequence n_k = k^2: tail probabilities are summable, so Borel-Cantelli applies
    if sum(1 / (k * k + 1) for k in range(1, 100000)) < 2:
        out.append("D")
    return "".join(out)


def q47():
    # a real eigenvalue lam of N with eigenvector x gives 2*lam*x'Mx = 3|x|^2, so lam is in [3/(2*3), 3/(2*1)]
    lo, hi = F(3, 6), F(3, 2)
    vals = [F(1, 4), F(3, 4), F(1, 2), F(7, 4)]
    return "".join([l for l, v in zip("ABCD", vals) if not lo <= v <= hi])


def q48():
    sv = [math.sqrt(3), 1.0]
    rank = sum(s > 1e-12 for s in sv)
    truth = [rank == 1, abs(sum(s * s for s in sv) - 4) < 1e-12,
             abs(max(1 / s for s in sv) - 1) < 1e-12, 2 - rank == 1]
    return "".join([l for l, t in zip("ABCD", truth) if t])


def q49():
    a = 3.0
    support = {-1: 0.2, 0: 0.3, 2: 0.5}  # X = 2*pi*k/a
    phi = lambda t: sum(p * cmath.exp(1j * t * 2 * math.pi * k / a) for k, p in support.items())
    A = abs(phi(a) - 1) < 1e-9
    B = all(abs(phi(t + a) - phi(t)) < 1e-9 for t in (0.1, 1.7, -2.2))
    C = all(abs(phi(t)) < 1 - 1e-9 for t in (0.0, 1.0, 2 * a))
    h = 2 * math.pi / 4000
    n = 2
    integral = sum(cmath.exp(-1j * (i + .5) * h * n) * phi((i + .5) * h) for i in range(4000)) * h
    D = abs(integral - math.pi * support[n]) < 1e-6
    return "".join([l for l, t in zip("ABCD", [A, B, C, D]) if t])


def q50():
    funcs = [lambda x: math.sin(x) ** 2, lambda x: x * math.sin(x),
             lambda x: math.sin(math.sin(x)), lambda x: math.sin(x * math.sin(x))]
    out = []
    for letter, f in zip("ABCD", funcs):
        # largest change over a step of 1/K near x = 2*pi*K stays large if not uniformly continuous
        worst = 0.0
        for K in (1000, 10000):
            x0 = 2 * math.pi * K
            worst = max(worst, abs(f(x0 + 1 / (4 * K)) - f(x0)))
        if worst < 0.01:
            out.append(letter)
    return "".join(out)


def q51():
    a = [18, 20, 16, 20, 17, 18, 14]
    b = [17, 18, 14, 20, 14, 13, 16]
    pooled = sorted(a + b)

    def rank(v):
        return F(2 * pooled.index(v) + pooled.count(v) + 1, 2)

    u1 = sum(rank(v) for v in a) - 28
    return str(int(min(u1, 49 - u1)))


def q52():
    r2 = 18.6 / 79.23
    return "%.3f" % ((r2 / 3) / ((1 - r2) / 48))


def q53():
    # U = X^2 is uniform; max >= 2 min in X means Umax >= 4 Umin.
    # For 3 uniforms, P(min/max <= c) = 1 - (1 - c)^2 (min/max given max: two uniforms).
    c = F(1, 4)
    p = 1 - (1 - c) ** 2
    assert p == F(7, 16)
    return "0.438"


def q54():
    x = [0, 1, 2, 3, 4]
    n, s, ss = len(x), sum(x), sum(v * v for v in x)
    det = F(n * ss - s * s)
    c = (ss - 2 * 6 * s + 36 * n) / det
    return "%.1f" % float(c)


def q55():
    data = [0, 1, 1, 2, 0]
    t, n = sum(data), len(data)
    # enumerate all multinomial allocations of t events to n observations
    good = sum(1 for alloc in product(range(n), repeat=t) if alloc.count(0) <= 1)
    return str(int(F(good, n ** t) * 625))


def q57():
    p = F(2, 5)
    for _ in range(2):
        p = p * F(7, 10) + (1 - p) * F(1, 2)
    return "%.1f" % float(100 * p)


def q58():
    theta = max([3, 6, 4, 7, 5])
    lo, hi = 0.0, float(theta)
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if (mid / theta) ** 3 < 0.125 else (lo, mid)
    return "%.1f" % lo


def q59():
    # MVUE-type estimator: S ~ Gamma(40, beta), S^2/(40*41) is unbiased; CRLB from the score of S
    beta, k = 2, 40
    info = F(k * beta ** 2, beta ** 4)  # Var(score) = Var(S)/beta^4
    return "%.1f" % float((2 * beta) ** 2 / info)


def q60():
    def power(th):
        return sum(th ** sum(v) * (1 - th) ** (4 - sum(v)) for v in product((0, 1), repeat=4) if sum(v) > 2)
    return str(int(16 * power(F(1, 4)) + 7 * power(F(1, 2))))


def q61():
    n = 1
    while 10 + 1.645 * 2 / sqrt(n) > 12 - 2.33 * 2 / sqrt(n):
        n += 1
    return str(n)


def q62():
    n = 1
    while True:
        ok = sum(1 for s in product((0, 1), repeat=n) if 0 < sum(s) < n)
        if F(ok, 2 ** n) >= F(99, 100):
            return str(n)
        n += 1


def q63():
    best = None
    for i in range(-4000, 4001):
        s = i / 1000
        q = -4 - s
        disc = s * s - 4 * q
        if disc < 0:
            continue
        x, y = (s + sqrt(disc)) / 2, (s - sqrt(disc)) / 2
        d = x * x + y * y + (1 - x - y) ** 2
        best = d if best is None else min(best, d)
    return str(round(sqrt(best)))


def q64():
    # Y = (X^2/4) V with V uniform(0,1), independent of X = 4W
    ev2 = F(1, 3)
    ew4 = F(1, 5)
    return "%.3f" % float(ev2 * ew4 * F(4 ** 4, 16))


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
    for rel in ["seed/maths_gate_statistics_paper_2022_with_an.json","seed/stochastic_gate_statistics_paper_2022_with_an.json","seed/inference_gate_statistics_paper_2022_with_an.json","seed/nonparam_gate_statistics_paper_2022_with_an.json","seed/multivariate_gate_statistics_paper_2022_with_an.json","seed/probability_gate_statistics_paper_2022_with_an.json","seed/regression_gate_statistics_paper_2022_with_an.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 53, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/maths_gate_statistics_paper_2022_with_an.json, seed/stochastic_gate_statistics_paper_2022_with_an.json, seed/inference_gate_statistics_paper_2022_with_an.json, seed/nonparam_gate_statistics_paper_2022_with_an.json, seed/multivariate_gate_statistics_paper_2022_with_an.json, seed/probability_gate_statistics_paper_2022_with_an.json, seed/regression_gate_statistics_paper_2022_with_an.json" % len(items))


if __name__ == "__main__":
    _check()
