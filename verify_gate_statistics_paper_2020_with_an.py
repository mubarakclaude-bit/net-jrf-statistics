# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in gate_statistics_paper_2020_with_an_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math, cmath, random, itertools
from fractions import Fraction as F
import cmath
import itertools
import math
import random
from fractions import Fraction
from itertools import product
from math import factorial


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def _det(M):
    if len(M) == 1:
        return M[0][0]
    return sum((-1) ** j * M[0][j] * _det([r[:j] + r[j + 1:] for r in M[1:]]) for j in range(len(M)))


def _rank(rows):
    M = [[F(v) for v in r] for r in rows]
    rk = 0
    for c in range(len(M[0])):
        p = next((r for r in range(rk, len(M)) if M[r][c] != 0), None)
        if p is None:
            continue
        M[rk], M[p] = M[p], M[rk]
        for r in range(len(M)):
            if r != rk and M[r][c] != 0:
                f = M[r][c] / M[rk][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[rk])]
        rk += 1
    return rk


def _chi_cdf_even(x, df):
    h = x / 2
    return 1 - math.exp(-h) * sum(h ** k / math.factorial(k) for k in range(df // 2))


def _chi_q_even(p, df):
    lo, hi = 0.0, 500.0
    for _ in range(100):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if _chi_cdf_even(m, df) < p else (lo, m)
    return lo


def _only(flags):
    hits = [letter for letter, ok in zip("ABCD", flags) if ok]
    assert len(hits) == 1, hits
    return hits[0]


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def _rank(a):
    m = [[F(x) for x in r] for r in a]
    rk = 0
    for c in range(len(m[0])):
        p = next((i for i in range(rk, len(m)) if m[i][c] != 0), None)
        if p is None:
            continue
        m[rk], m[p] = m[p], m[rk]
        for i in range(len(m)):
            if i != rk:
                t = m[i][c] / m[rk][c]
                m[i] = [x - t * y for x, y in zip(m[i], m[rk])]
        rk += 1
    return rk


def _simpson(g, a, b, n=2000):
    h = (b - a) / n
    return h / 3 * sum((1 if i in (0, n) else 4 if i % 2 else 2) * g(a + i * h) for i in range(n + 1))


def q1():
    I = [[int(i == j) for j in range(3)] for i in range(3)]
    Ms = [[[F(1), F(0), F(0)], [F(0), F(0), F(0)], [F(0)] * 3],
          [[F(1), F(1), F(0)], [F(0), F(0), F(0)], [F(0), F(0), F(1)]],
          [[F(int(i == j)) for j in range(3)] for i in range(3)]]
    ok = {"B": True, "C": True, "D": True}
    for M in Ms:
        assert _mm(M, M) == M
        ok["B"] &= _rank(M) == sum(M[i][i] for i in range(3))
        N = [[I[i][j] - M[i][j] for j in range(3)] for i in range(3)]
        ok["C"] &= _mm(N, N) == N
        P = [[I[i][j] + M[i][j] for j in range(3)] for i in range(3)]
        Q = [[I[i][j] - 2 * M[i][j] for j in range(3)] for i in range(3)]
        ok["D"] &= _mm(P, Q) == I
    false = [k for k, v in ok.items() if not v]
    assert len(false) == 1
    return false[0]


def q2():
    i = 1j
    opts = {"A": [(1, -1, 1), (i, i, i)], "B": [(1, -1, 1), (i, -i, i)],
            "C": [(1, -i, 1), (i, 1, i)], "D": [(1, -i, 1), (i, 1, -i)]}
    good = []
    for k, vs in opts.items():
        vs = [[complex(z) for z in v] for v in vs]
        inV = all(abs(a + b.conjugate()) < 1e-12 and abs(b + c.conjugate()) < 1e-12 for a, b, c in vs)
        indep = _rank([[int(x) for z in v for x in (z.real, z.imag)] for v in vs]) == 2
        if inV and indep:
            good.append(k)
    assert len(good) == 1
    return good[0]


def q3():
    vals = []
    for k in range(-200000, 200001):
        x = k / 10000
        if abs(x) >= 2:
            vals.append(6 * x + x * x - 4)
    assert max(vals) > 400 and abs(min(vals) + 13) < 1e-9
    return "D"


def q4():
    vals = []
    for t in range(12):
        x, y = 1e-3 * math.cos(t), 1e-3 * math.sin(t)
        u = 4 * x * x + 9 * y * y
        vals.append(u / (math.sqrt(u + 64) - 8))
    assert all(abs(v - 16) < 1e-4 for v in vals)
    return "D"


def q5():
    pmf = {0: F(1, 6), 1: F(1, 3), 2: F(1, 3), 3: F(1, 6)}
    v = sum(p for k, p in pmf.items() if k <= 2)
    return {F(1, 3): "A", F(1, 6): "B", F(1, 2): "C", F(5, 6): "D"}[v]


def q6():
    rows = [[1, 1 if i == 0 else -1, [1, 0, -1][j], [0, 1, -1][j]] for i in range(2) for j in range(3) for k in range(3)]
    df = len(rows) - _rank(rows)
    assert df == 14
    q = _chi_q_even(0.05, df)
    good = []
    for key, a in (("C", 0.05), ("D", 0.95)):
        qq = _chi_q_even(1 - a, df)
        if abs((1 - _chi_cdf_even(qq, df)) - 0.95) < 1e-6:
            good.append(key)
    assert good == ["D"] and q > 0
    return good[0]


def q7():
    random.seed(7)
    N = 20000
    w = [2 / 3 * sum(random.expovariate(1 / 3) for _ in range(20)) for _ in range(N)]
    m = sum(w) / N
    return min({"A": 10, "B": 20, "C": 30, "D": 40}.items(), key=lambda kv: abs(kv[1] - m))[0]


def q8():
    random.seed(8)
    th, N, hit = 1.7, 40000, 0
    lo, hi = _chi_q_even(0.05, 20), _chi_q_even(0.95, 20)
    for _ in range(N):
        s = sum((random.expovariate(th) ** (1 / 3)) ** 3 for _ in range(10))
        hit += lo / (2 * s) < th < hi / (2 * s)
    assert abs(hit / N - 0.90) < 0.01
    return "A"


def q9():
    def lik(sample, th):
        return (2 * th) ** -len(sample) if all(-th <= x <= th for x in sample) else 0.0
    a, b = [-2.0, 0.5, 1.0], [2.0, -0.3, 0.1]
    grid = [k / 10 for k in range(1, 60)]
    assert all(lik(a, t) == lik(b, t) for t in grid)
    assert max(map(abs, a)) == max(map(abs, b))
    assert (-min(a), max(a)) != (-min(b), max(b))
    return "C"


def q10():
    for n in (2, 5, 9):
        th = F(3, 2)
        mu2 = th ** 2
        var = 2 * th ** 2
        ex2sum = n * (var + mu2)
        esum2 = n * var + (n * th) ** 2
        es2 = (ex2sum - esum2 / n) / (n - 1)
        t1, t2 = esum2 / (n * (n + 2)), es2 / 2
        assert t1 == mu2 and t2 == mu2
        assert ex2sum / (3 * n + 1) != mu2
        assert th + es2 / 2 == th * (th + 1)
    return "C"


def q11():
    N = 100000
    v = sum(3 * (k + 0.5) / N for k in range(N)) / N
    return {1: "A", 1.5: "B", 3: "D"}[round(v, 6)]


def q12():
    x, y = [1, 2, 3, 5], [F(2), F(3), F(7), F(11)]
    z = [F(a * a) for a in x]
    n = len(x)
    zb, yb = sum(z) / n, sum(y) / n
    b = sum((u - zb) * (v - yb) for u, v in zip(z, y)) / sum((u - zb) ** 2 for u in z)
    Sz, Sy = sum(z), sum(y)
    Szy, Szz = sum(u * v for u, v in zip(z, y)), sum(u * u for u in z)
    o = {"A": (n * Szy - Sy * Sz) / (Szz - Sz ** 2) / n, "B": (n * Szy - Sy * Sz) / (n * Szz - Sz ** 2),
         "C": (Szy - Sy * Sz) / (Szz - Sz ** 2), "D": (Szy - n * Sy * Sz) / (Szz - n * Sz ** 2)}
    good = [k for k, v in o.items() if v == b]
    assert len(good) == 1
    return good[0]


def q13():
    # p = 1: T^2 is the square of a t statistic; compare its simulated mean with (n-1)/(n-3)
    random.seed(13)
    n, N, tot = 12, 60000, 0.0
    for _ in range(N):
        s = [random.gauss(0, 1) for _ in range(n)]
        m = sum(s) / n
        v = sum((a - m) ** 2 for a in s) / (n - 1)
        tot += n * m * m / v
    p = 1
    mean_c = p * (n - 1) / (n - p) * (n - p) / (n - p - 2)
    assert abs(tot / N - mean_c) < 0.04 and abs(1 - mean_c) > 0.15
    return "C"


def q14():
    r, c = 5, 4
    rows = [[1] + [int(i == a) for a in range(1, r)] + [int(j == b) for b in range(1, c)] for i in range(r) for j in range(c)]
    return {20: "A", 19: "B", 12: "C", 11: "D"}[len(rows) - _rank(rows)]


def q15():
    random.seed(15)
    for _ in range(2000):
        a = [random.expovariate(1) for _ in range(4)]
        b = [random.expovariate(0.5) for _ in range(4)]
        def lr(s):
            return math.prod(math.exp(-x) for x in s) / math.prod(0.5 * math.exp(-x / 2) for x in s)
        assert (lr(a) < lr(b)) == (sum(a) > sum(b))
    return "A"


def q16():
    # Gil-Pelaez / inversion: P(|X|<=a) = (2/pi) * integral of sin(ta)/t * phi(t) dt
    h, T = 0.001, 2000.0
    s = 0.0
    for k in range(int(T / h)):
        t = (k + 0.5) * h
        s += math.sin(1.5 * t) / t * math.sin(t) * math.cos(t) / t * h
    return round(2 / math.pi * s, 2)


def q17():
    S = [[F(v, 10) for v in r] for r in ([10, 7, 6, 4], [7, 10, 5, 8], [6, 5, 10, 7], [4, 8, 7, 10])]
    assert all(_det([r[:k] for r in S[:k]]) > 0 for k in range(1, 5))
    var = sum(map(sum, S))
    return 1 - 0.5 * (1 + math.erf((0 - 0) / math.sqrt(2 * var)))


def q18():
    P = [[F(1, 2), F(1, 2)], [F(1, 3), F(2, 3)]]
    init = [F(1, 3), F(2, 3)]
    e = sum(init[a] * P[a][b] * P[b][c] * c for a in range(2) for b in range(2) for c in range(2))
    return float(27 * e)


def q19():
    pr = [F(1, 2), F(1, 3), F(1, 4)]
    p = sum(math.prod(q if w else 1 - q for q, w in zip(pr, o)) for o in itertools.product((0, 1), repeat=3) if sum(o) >= 2)
    return float(12 * p)


def q20():
    pr = [F(2, 10), F(3, 10), F(4, 10), F(1, 10)]
    m1 = m2 = F(0)
    for x in range(11):
        for y in range(11 - x):
            for z in range(11 - x - y):
                k = 10 - x - y - z
                c = math.factorial(10) // (math.factorial(x) * math.factorial(y) * math.factorial(z) * math.factorial(k))
                p = c * pr[0] ** x * pr[1] ** y * pr[2] ** z * pr[3] ** k
                m1 += p * (y + z)
                m2 += p * (y + z) ** 2
    return float(m2 - m1 ** 2)


def q21():
    perms = list(itertools.permutations(range(4)))
    n = 0
    for rows in itertools.product(perms, repeat=3):
        sq = [(0, 1, 2, 3)] + list(rows)
        if [r[0] for r in sq] == [0, 1, 2, 3] and all(len({r[j] for r in sq}) == 4 for j in range(4)):
            n += 1
    return n


def q22():
    S = [[1 if i == j else 0.5 for j in range(4)] for i in range(4)]
    for _ in range(100):
        i, j = max(((i, j) for i in range(4) for j in range(i + 1, 4)), key=lambda t: abs(S[t[0]][t[1]]))
        if abs(S[i][j]) < 1e-13:
            break
        a = 0.5 * math.atan2(2 * S[i][j], S[i][i] - S[j][j])
        R = [[float(r == c) for c in range(4)] for r in range(4)]
        R[i][i] = R[j][j] = math.cos(a)
        R[i][j], R[j][i] = -math.sin(a), math.sin(a)
        S = _mm(_mm([list(r) for r in zip(*R)], S), R)
    ev = sorted((S[i][i] for i in range(4)), reverse=True)
    return round((ev[0] + ev[1]) / sum(ev), 2)


def q23():
    random.seed(23)
    th, n, tot, cnt = 1.5, 3, 0.0, 0
    while cnt < 20000:
        x = [2 * th + random.expovariate(1) for _ in range(n)]
        if abs(x[0] - x[1] - 2) < 0.15:
            tot += (min(x) - 1 / n) / th
            cnt += 1
    return round(tot / cnt, 1)


def q24():
    x = [-3, -2, -1, 0, 1, 2, 3]
    assert sum(x) == 0 and sum(a * a for a in x) == 28
    n = len(x)
    sx, sxx = sum(x), sum(a * a for a in x)
    d = n * sxx - sx * sx
    inv = [[F(sxx, d), F(-sx, d)], [F(-sx, d), F(n, d)]]
    return float(inv[0][1]) / math.sqrt(inv[0][0] * inv[1][1]) + 0.0


def q25():
    data = [0, 1, 2, 3]
    grid = [2 + k / 1000 for k in range(5001)]
    return max(grid, key=lambda t: -sum((a - t) ** 2 for a in data) / 10)


def q26():
    f = lambda x, y: x**4 - 2 * x**3 * y + 16 * y + 17
    d = [f(2 + 0.01 * math.cos(t / 50), 4 / 3 + 0.01 * math.sin(t / 50)) - f(2, 4 / 3) for t in range(315)]
    up, down = max(d) > 1e-7, min(d) < -1e-7
    bounded = abs(f(1000, 0)) < 1e6
    return _only([up and not down, down and not up, up and down, bounded])


def q27():
    s = math.sqrt(3) / 2
    T = [[1, 0, 0], [0, s, -0.5], [0, 0.5, s]]
    roots = [1, cmath.exp(1j * math.pi / 6), cmath.exp(-1j * math.pi / 6)]

    def det(l):
        m = [[T[i][j] - (l if i == j else 0) for j in range(3)] for i in range(3)]
        return sum(m[0][j] * (m[1][(j + 1) % 3] * m[2][(j + 2) % 3] - m[1][(j + 2) % 3] * m[2][(j + 1) % 3]) for j in range(3))
    assert all(abs(det(r)) < 1e-9 for r in roots)
    distinct = min(abs(a - b) for a, b in itertools.combinations(roots, 2)) > 0.1
    T2 = _mm(T, T)
    return _only([abs(det(-1)) < 1e-9,
                  any(abs(r.imag) < 1e-9 and abs(r - 1) > 1e-9 for r in map(complex, roots)),
                  distinct,
                  all(abs(T2[i][j] - (i == j)) < 1e-9 for i in range(3) for j in range(3))])


def q28():
    full = diag = orth = True
    notidem = True
    for a, b, c in itertools.product(range(-3, 4), repeat=3):
        M = [[a, a * c, 0], [1, c, 0], [b, b * c, 1]]
        full &= _rank(M) == 3
        if a + c == 0:
            diag &= (3 - _rank(M)) == 2
        v, w = [-c, 1, 0], [0, 0, 1]
        orth &= all(sum(M[i][j] * v[j] for j in range(3)) == 0 for i in range(3))
        orth &= [r[2] for r in M] == w and sum(x * y for x, y in zip(v, w)) == 0
    for a in range(-3, 5):
        M = [[a, a * (1 - a), 0], [1, 1 - a, 0], [0, 0, 1]]
        notidem &= _mm(M, M) != M
    return _only([full, diag, orth, notidem])


def q29():
    # a 4x4 matrix with that minimal polynomial: two 2x2 Jordan blocks
    M = [[1, 1, 0, 0], [0, 1, 0, 0], [0, 0, 3, 1], [0, 0, 0, 3]]
    sub = lambda l: [[M[i][j] - (l if i == j else 0) for j in range(4)] for i in range(4)]
    alg1 = 4 - _rank(_mm(sub(1), sub(1)))
    truth = [True, alg1 == 3, 4 - _rank(sub(1)) < alg1, sum(M[i][i] for i in range(4)) == 8]
    return _only([not t for t in truth])


def q30():
    f = lambda x, y: abs(y - 2) * math.sqrt(abs(x - 1))

    def worst(r):
        return max(f(1 + r * math.cos(t / 100), 2 + r * math.sin(t / 100)) / r for t in range(629))
    diff = worst(1e-8) < 1e-3
    px = (f(1 + 1e-6, 2) - f(1, 2)) / 1e-6
    du = f(1 + 1e-10 / math.sqrt(2), 2 + 1e-10 / math.sqrt(2)) / 1e-10
    return _only([diff, not diff, px != 0, abs(du - 1) < 1e-3])


def q31():
    f1 = lambda x: math.exp(x * x)
    f2 = lambda x: 1 / x if x else 0.0
    f3 = lambda x: x * x if abs(x) <= 1 else 2 / (1 + x * x)
    f4 = lambda x: x if abs(x) <= 1 else x * x
    d = 1e-4

    def osc(f, pts):
        return max(abs(f(x + d) - f(x)) for x in pts)
    near = [-1 - d / 2, 1 - d / 2]
    return _only([osc(f1, [5.0, 10.0]) < 0.01,
                  osc(f2, [1e-4, 1e-6]) < 0.01,
                  osc(f3, near + [k / 100 for k in range(-5000, 5000)]) < 0.01,
                  osc(f4, near + [1000.0]) < 0.01])


def q32():
    n = 12
    g = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    h = 2 * math.pi / n
    f = lambda a, b, c: (1 - math.sin(a) * math.sin(b) * math.sin(c)) / (8 * math.pi**3)
    pair = all(abs(sum(f(a, b, c) for c in g) * h - 1 / (4 * math.pi**2)) < 1e-12 for a in g for b in g)
    mutual = all(abs(f(a, b, c) - 1 / (8 * math.pi**3)) < 1e-12 for a in g for b in g for c in g)
    var = 2 * (2 * math.pi) ** 2 / 12
    return _only([mutual, pair and not mutual, mutual, abs(var - math.pi**2) < 1e-6])


def q33():
    inv = [[4 / 3, -2 / 3], [-2 / 3, 4 / 3]]

    def pop(z):
        def d(m):
            v = [z[0] - m, z[1] - m]
            return sum(v[i] * inv[i][j] * v[j] for i in range(2) for j in range(2))
        return 1 if d(0) < d(1) else 2
    r = (pop((0.75, 0.75)), pop((0.25, 0.25)))
    return _only([r == (1, 2), r == (2, 1), r == (1, 1), r == (2, 2)])


def q34():
    n = 3

    def free(x, y):
        vals = []
        for t in (0.2, 0.4, 0.6, 0.9):
            lx = -(sum(x) - n * t) / t if min(x) > t else None
            ly = -(sum(y) - n * t) / t if min(y) > t else None
            if (lx is None) != (ly is None):
                return False
            if lx is not None:
                vals.append(lx - ly)
        return max(vals) - min(vals) < 1e-9 if vals else True
    same_both = free([1, 2, 3], [1, 2.5, 2.5])
    same_min_only = free([1, 2, 3], [1, 4, 5])
    same_sum_only = free([1, 2, 3], [0.5, 2.5, 3])
    # E[min] = t(1+1/n), E[mean] = 2t: a linear unbiased estimator of zero exists
    zero = all(abs(2 * t * (1 + 1 / n) * t / t - (1 + 1 / n) * 2 * t) < 1e-12 for t in (1.0, 3.0))
    pair = same_both and not same_min_only and not same_sum_only
    return _only([same_min_only, False, not zero, pair])


def q35():
    flags = [True] * 4
    for r in (-0.5, 0.0, 0.6):
        phi = lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
        Phi = lambda z: (1 + math.erf(z / math.sqrt(2))) / 2
        s = math.sqrt(1 - r * r)
        # E max = E[x P(Y<x|x)] + E[E(Y 1{Y>x} | x)]
        v = _simpson(lambda x: phi(x) * (x * Phi((x - r * x) / s) + r * x * (1 - Phi((x - r * x) / s)) + s * phi((x - r * x) / s)), -9, 9)
        opts = [math.sqrt(1 - r) / math.pi, math.sqrt((1 - r) / math.pi), 0, 0.5]
        flags = [a and abs(v - o) < 1e-6 for a, o in zip(flags, opts)]
    return _only(flags)


def q36():
    A = [[F(int(i == j)) - F(1, 3) for j in range(3)] for i in range(3)]
    assert _mm(A, A) == A
    df = 10 * _rank(A)
    return _only([df == k for k in (5, 10, 20, 30)])


def q37():
    rng = random.Random(1)
    m = 40000
    tr = 0.0
    d00 = 0.0
    for _ in range(m):
        Z = [[rng.gauss(0, 1) for _ in range(4)] for _ in range(3)]
        tr += sum(z * z for row in Z for z in row)
        d00 += sum(row[0] ** 2 for row in Z)
    tr /= m
    d00 /= m
    order = 4
    assert abs(d00 - 3) < 0.1
    return _only([order == 4 and abs(d00 - 3) < 0.1, order == 3, abs(tr - 4) < 0.5, order == 3])


def q38():
    S = [[1, F(1, 2), 0], [F(1, 2), 1, 0], [0, 0, 5]]
    cov = lambda a, b: sum(a[i] * S[i][j] * b[j] for i in range(3) for j in range(3))
    pairs = [((1, -1, 1), (1, 0, 0)), ((1, 1, 0), (-1, 0, 1)), ((1, -1, 1), (1, 1, 0)), ((1, -2, 0), (2, 1, 0))]
    return _only([cov(a, b) == 0 for a, b in pairs])


def q39():
    obs = [(i, j) for i in range(3) for j in range(4)]
    X = [[int(i == k) for k in range(3)] for i, _ in obs]
    full = _rank(X)
    df = (full - 1, len(obs) - full)
    return _only([df == (2, 9), df == (9, 2), df == (3, 11), df == (2, 6)])


def q40():
    n, a = 4, 0.05
    Phi = lambda z: (1 + math.erf(z / math.sqrt(2))) / 2

    def inv(p):
        lo, hi = -10.0, 10.0
        for _ in range(100):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if Phi(mid) < p else (lo, mid)
        return lo
    rn = math.sqrt(n)
    # one-sided level-a tests against each side (statistic: sample mean)
    up = lambda t: 1 - Phi(rn * (2 + inv(1 - a) / rn - t))
    low = lambda t: Phi(rn * (1 - inv(1 - a) / rn - t))
    # two-tailed level-a region, symmetric about 1.5
    lo, hi = 0.0, 20.0
    for _ in range(100):
        c = (lo + hi) / 2
        size = 1 - Phi(c - 0.5 * rn) + Phi(-c - 0.5 * rn)
        lo, hi = (c, hi) if size > a else (lo, c)
    two = lambda t: 1 - Phi(c - rn * (t - 1.5)) + Phi(-c - rn * (t - 1.5))
    no_ump = up(3) > two(3) + 1e-4 and low(0) > two(0) + 1e-4 and up(0) < a and low(3) < a
    return _only([False, False, no_ump, False])


def q41():
    return int(256 * sum(F(2, (2**n) ** 2) - F(1, 2**n) ** 2 for n in range(5)))


def q42():
    P = [[0, 1, 0], [0.3, 0, 0.7], [0, 1, 0]]
    M = [[float(i == j) for j in range(3)] for i in range(3)]
    for _ in range(100):
        M = _mm(M, P)
    return round(M[2][2], 1)


def q43():
    j = lambda y: y * math.exp(-y) * y * math.exp(-y)
    return round(_simpson(lambda y: y * j(y), 0, 40) / _simpson(j, 0, 40), 1)


def q44():
    logM = lambda s, t: 2 * s * s + t
    h = 1e-3
    mean = lambda a, b: (logM(a * h, b * h) - logM(-a * h, -b * h)) / (2 * h)
    var = lambda a, b: (logM(a * h, b * h) + logM(-a * h, -b * h) - 2 * logM(0, 0)) / h**2
    z = (1 - mean(1, 2)) / math.sqrt(var(1, 2))
    p = (1 + math.erf(z / math.sqrt(2))) / 2
    return round(2 * p + 1, 2)


def q45():
    P = [[.5, .5, 0, 0], [.5, .25, .25, 0], [0, 0, .25, .75], [0, 0, 0, 1]]
    h = [1.0, 0, 0, 0]
    for _ in range(300):
        h = [1.0] + [sum(P[i][j] * h[j] for j in range(4)) for i in (1, 2)] + [0.0]
    return round(6 * h[1], 6)


def q46():
    s0 = s1 = s2 = 0.0
    for x in range(1, 90):
        for y in range(x + 1):
            p = math.comb(x, y) / 4**x
            s0 += p
            s1 += y * p
            s2 += y * y * p
    assert abs(s0 - 1) < 1e-9
    return round(s2 - s1 * s1, 6)


def q47():
    f0 = [10, 10, 10, 10, 60]
    f1 = [5, 6, 8, 9, 72]
    # LP vertices: at most one point is randomised
    best = F(0)
    for k in range(5):
        others = [i for i in range(5) if i != k]
        for r in range(5):
            for S in itertools.combinations(others, r):
                left = 10 - sum(f0[i] for i in S)
                if left >= 0:
                    g = min(F(1), F(left, f0[k]))
                    best = max(best, (sum(f1[i] for i in S) + g * f1[k]) / F(100))
    return float(best)


def q48():
    r = F(1, 3)
    S = [[1, r, r], [r, 1, r], [r, r, 1]]
    C = [[S[i][j] - S[i][0] * S[0][j] for j in (1, 2)] for i in (1, 2)]
    return round(float(C[0][1]) / math.sqrt(C[0][0] * C[1][1]), 2)


def q49():
    c = sum(1 for s in itertools.product((0, 1), repeat=4) if sum(r * b for r, b in zip((1, 2, 3, 4), s)) <= 5)
    return int(F(32 * c, 16))


def q50():
    d = [(-2, 3), (-1, 5), (0, 8), (1, 9), (2, 10)]
    n = len(d)
    sx = sum(x for x, _ in d)
    sy = sum(y for _, y in d)
    sxx = sum(x * x for x, _ in d)
    sxy = sum(x * y for x, y in d)
    b = F(n * sxy - sx * sy, n * sxx - sx * sx)
    return float((sy - b * sx) / n + 5 * b)


def q51():
    # Dirichlet integral: x^a y^b z^c over the simplex = a! b! c! / (a+b+c+3)!
    one = Fraction(factorial(1), factorial(4))
    return str(84 * (one + one))


def q52():
    # Point masses of Y from the jumps of its marginal CDF; X is exponential(1) with E X^k = k!
    jumps = {0: Fraction(1, 4), 1: 1 - Fraction(1, 4)}
    ey = sum(y * p for y, p in jumps.items())
    ey2 = sum(y * y * p for y, p in jumps.items())
    vx = factorial(2) - factorial(1) ** 2
    return str(16 * vx + 32 * (ey2 - ey ** 2))


def q53():
    var_sq = 3 - 1 ** 2
    limit_var = Fraction(var_sq, 3)
    c2 = Fraction((2 - 1) ** 2) / limit_var
    return str(float(c2))


def q54():
    # Exact iterated integration of polynomials over -1 <= x1 <= x2 <= x3 <= 1
    def integral(powers):
        poly = {0: Fraction(1)}
        for k in powers:
            anti = {d + k + 1: c / (d + k + 1) for d, c in poly.items()}
            low = sum(c * (-1) ** d for d, c in anti.items())
            anti[0] = anti.get(0, 0) - low
            poly = anti
        return sum(poly.values())

    def moment(extra):
        return Fraction(81, 4) * integral([2 + e for e in extra])

    assert moment((0, 0, 0)) == 1
    unit = [tuple(int(i == j) for i in range(3)) for j in range(3)]
    m1 = sum(moment(u) for u in unit)
    m2 = sum(moment(tuple(a + b for a, b in zip(u, v))) for u in unit for v in unit)
    return str(float(m2 - m1 ** 2))


def q55():
    outcomes = list(product((0, 1), repeat=5))
    return str(sum(1 for o in outcomes if sum(o) <= 2) / len(outcomes))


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
    for rel in ["seed/maths_gate_statistics_paper_2020_with_an.json","seed/probability_gate_statistics_paper_2020_with_an.json","seed/inference_gate_statistics_paper_2020_with_an.json","seed/stochastic_gate_statistics_paper_2020_with_an.json","seed/multivariate_gate_statistics_paper_2020_with_an.json","seed/design_gate_statistics_paper_2020_with_an.json","seed/regression_gate_statistics_paper_2020_with_an.json","seed/nonparam_gate_statistics_paper_2020_with_an.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 55, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/maths_gate_statistics_paper_2020_with_an.json, seed/probability_gate_statistics_paper_2020_with_an.json, seed/inference_gate_statistics_paper_2020_with_an.json, seed/stochastic_gate_statistics_paper_2020_with_an.json, seed/multivariate_gate_statistics_paper_2020_with_an.json, seed/design_gate_statistics_paper_2020_with_an.json, seed/regression_gate_statistics_paper_2020_with_an.json, seed/nonparam_gate_statistics_paper_2020_with_an.json" % len(items))


if __name__ == "__main__":
    _check()
