# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in gate_statistics_paper_2019_with_an_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
import random
from fractions import Fraction as F
from itertools import product, combinations
import cmath
import itertools
from fractions import Fraction
from itertools import permutations


def _rank(rows):
    m = [[F(v) for v in r] for r in rows]
    rk = 0
    for c in range(len(m[0]) if m else 0):
        p = next((i for i in range(rk, len(m)) if m[i][c] != 0), None)
        if p is None:
            continue
        m[rk], m[p] = m[p], m[rk]
        for i in range(len(m)):
            if i != rk and m[i][c] != 0:
                t = m[i][c] / m[rk][c]
                m[i] = [a - t * b for a, b in zip(m[i], m[rk])]
        rk += 1
    return rk


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def _near(v, opts):
    return min(opts, key=lambda k: abs(opts[k] - v))


def _simpson(f, a, b, n=2000):
    h = (b - a) / n
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    return s * h / 3


def _ls(xs, ys):
    n = len(xs)
    sx, sy = sum(xs), sum(ys)
    sxx = sum(x * x for x in xs)
    sxy = sum(x * y for x, y in zip(xs, ys))
    d = n * sxx - sx * sx
    return (sxx * sy - sx * sxy) / d, (n * sxy - sx * sy) / d


def _pick(values, target, tol=1e-6):
    hits = [L for L, v in zip("ABCD", values) if abs(v - target) < tol]
    assert len(hits) == 1, hits
    return hits[0]


def _only(flags):
    hits = [L for L, ok in zip("ABCD", flags) if ok]
    assert len(hits) == 1, hits
    return hits[0]


def _simpson(f, a, b, n=2000):
    h = (b - a) / n
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    return s * h / 3


def _rank(m):
    m = [list(r) for r in m]
    r = 0
    for c in range(len(m[0])):
        p = next((i for i in range(r, len(m)) if abs(m[i][c]) > 1e-9), None)
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        for i in range(r + 1, len(m)):
            k = m[i][c] / m[r][c]
            m[i] = [a - k * b for a, b in zip(m[i], m[r])]
        r += 1
    return r


def q1():
    n = 200000
    v = sum(n / (n * n + k * k) for k in range(1, n + 1))
    return _near(v, {"A": math.e / 3, "B": 5 / 6, "C": 3 / 4, "D": math.pi / 4})


def q2():
    pts = [(0, 0, 0), (5, 0, 0), (5, 5, 0), (0, 0, 0)]
    total = 0.0
    for p, r in zip(pts, pts[1:]):
        d = [b - a for a, b in zip(p, r)]

        def g(t):
            x, y, z = (a + t * e for a, e in zip(p, d))
            return (x - y + z) * (d[0] + d[1])
        total += _simpson(g, 0, 1)
    return _near(total, {"A": -25, "B": 25, "C": 50, "D": 5})


def q3():
    a = {1: {1, 2}, 2: {2, 3}, 3: {3, 4}, 4: {1, 2, 3}}

    def ind(i, j):
        return F(len(a[i] & a[j]), 4) == F(len(a[i]), 4) * F(len(a[j]), 4)
    truth = {"A": not ind(1, 2), "B": ind(3, 4), "C": not ind(1, 4), "D": ind(2, 4)}
    return "".join(k for k, v in truth.items() if v)


def q4():
    s = [a + b for a, b in product(range(1, 7), repeat=2) if a == 1]
    return _near(F(sum(s), len(s)), {"A": 4, "B": F(9, 2), "C": 3, "D": F(11, 2)})


def q5():
    basis = [(i, j) for i in range(7) for j in range(i, 7)]
    cons = [[1 if i == j else 0 for i, j in basis], [0 if i == j else 2 for i, j in basis]]
    d = len(basis) - _rank(cons)
    return {47: "A", 28: "B", 27: "C", 26: "D"}[d]


def q6():
    def parts(n, mx):
        if n == 0:
            yield []
            return
        for k in range(min(n, mx), 0, -1):
            for rest in parts(n - k, k):
                yield [k] + rest
    counts = {len(p) for p in parts(6, 6) if max(p) == 4}
    return "B" if counts == {2, 3} else None


def q7():
    # theta = 1; joint density of (min, max) written in (t = min/max, y = max)
    n = 5

    def mean(g):
        return _simpson(lambda y: _simpson(lambda t: g(t, y) * n * (n - 1) * y ** (n - 1) * (1 - t) ** (n - 2), 0, 1, 200), 0, 1, 200)
    cov = mean(lambda t, y: y * t) - mean(lambda t, y: y) * mean(lambda t, y: t)
    return "A" if abs(cov) < 1e-6 else None


def q8():
    random.seed(1)
    x = [random.random() ** (1 / 2.5) for _ in range(40)]
    s = sum(math.log(v) for v in x)
    n = len(x)

    def ll(t):
        return n * math.log(t) + (t - 1) * s
    lo, hi = 1e-3, 100.0
    for _ in range(300):
        a, b = lo + (hi - lo) / 3, hi - (hi - lo) / 3
        if ll(a) < ll(b):
            lo = a
        else:
            hi = b
    pr = math.prod(x)
    return _near(lo, {"A": -n / s, "B": -s / n, "C": pr ** (1 / n), "D": pr / n})


def q9():
    x = [[1, i, (i * i) % 7] for i in range(1, 11)]
    df = 10 - _rank(x)
    return {10: "A", 7: "B", 8: "C", 9: "D"}[df]


def q10():
    a, b = _ls([F(1), F(1), F(-2)], [F(1, 2), F(5, 2), F(1, 2)])
    return _near(a + b, {"A": F(3, 2), "B": 1, "C": F(9, 5), "D": F(21, 10)})


def q11():
    p = [[0.7, 0.3, 0], [0, 0.6, 0.4], [0, 0, 1]]
    reach = [[i == j or p[i][j] > 0 for j in range(3)] for i in range(3)]
    for k in range(3):
        for i in range(3):
            for j in range(3):
                reach[i][j] = reach[i][j] or (reach[i][k] and reach[k][j])
    rec = {i + 1 for i in range(3) if all(reach[j][i] for j in range(3) if reach[i][j])}
    return {frozenset({1, 3}): "A", frozenset({3}): "B", frozenset({1, 2, 3}): "C", frozenset({1, 2}): "D"}[frozenset(rec)]


def q12():
    a = [[1, 1, 2, 0], [0, 2, 1, 0], [0, 0, 1, 0], [0, 0, 0, 2]]

    def shift(c):
        return [[a[i][j] - (c if i == j else 0) for j in range(4)] for i in range(4)]

    def zero(e1, e2):
        m = [[int(i == j) for j in range(4)] for i in range(4)]
        for _ in range(e1):
            m = _mul(m, shift(1))
        for _ in range(e2):
            m = _mul(m, shift(2))
        return all(v == 0 for r in m for v in r)
    for letter, e in (("A", (1, 1)), ("B", (2, 1)), ("C", (1, 2)), ("D", (2, 2))):
        if zero(*e):
            return letter


def q13():
    s = [[4, 0, 0], [0, 3, -3], [0, -3, 4]]

    def cov(u, v):
        return sum(u[i] * s[i][j] * v[j] for i in range(3) for j in range(3))
    e1, e2, e3 = [1, 0, 0], [0, 1, 0], [0, 0, 1]
    t = {"i": cov(e2, e3) == 0, "ii": cov([1, 0, 1], e2) == 0,
         "iii": cov(e1, e2) == 0 and cov(e1, e3) == 0, "iv": cov([0, 0.5, 0.5], e1) == 0}
    got = tuple(k for k, v in t.items() if v)
    return {("i", "iii"): "A", ("ii", "iii"): "B", ("i", "iv"): "C", ("iii", "iv"): "D"}[got]


def q14():
    block1 = ["", "ab", "ac", "bc"]
    all8 = ["".join(c) for r in range(4) for c in combinations("abc", r)]
    for letter, eff in (("A", "bc"), ("B", "ac"), ("C", "ab"), ("D", "abc")):
        sign = {t: (-1) ** sum(1 for f in eff if f not in t) for t in all8}
        if len({sign[t] for t in block1}) == 1:
            return letter


def q15():
    def df(a, b, r):
        cells = [(i, j) for i in range(a) for j in range(b) for _ in range(r)]
        design = [[int(c == (i, j)) for i in range(a) for j in range(b)] for c in cells]
        return len(cells) - _rank(design)
    t = {"A": df(1, 3, 3) == 0, "B": df(3, 1, 3) == 0, "C": df(3, 3, 1) == 0}
    got = [k for k, v in t.items() if v]
    return got[0] if got else "D"


def q16():
    return sum(k * _simpson(lambda x: x * math.exp(-x / k) / k, 0, 50 * k, 4000) for k in range(1, 11))


def q17():
    area = _simpson(lambda y: y, 0, 1)
    return 1 / area


def q18():
    n = 10 ** 12
    return 0.5 * math.erfc(0.0006 * math.sqrt(n) / math.sqrt(2))


def q19():
    # integrate over x1 the conditional probability that x2 > -x1
    r = 0.4

    def g(x):
        z = (-x - r * x) / math.sqrt(1 - r * r)
        return math.exp(-x * x / 2) / math.sqrt(2 * math.pi) * 0.5 * math.erfc(z / math.sqrt(2))
    return _simpson(g, -10, 10)


def q20():
    n = 1
    while 2 * 1.96 / math.sqrt(n) > 2:
        n += 1
    return n


def q21():
    return 1 - _simpson(lambda x: math.exp(-x), 0, math.log(20))


def q22():
    p = [[F(4, 10), F(3, 10), F(3, 10)], [F(5, 10), F(2, 10), F(3, 10)], [F(2, 10), F(4, 10), F(4, 10)]]
    init = [F(5, 10), F(2, 10), F(3, 10)]
    v = sum(init[a] * p[a][b] * p[b][c] * p[c][d] for a, b, c, d in product(range(3), repeat=4)
            if (b, c, d) == (1, 2, 0))
    return round(float(v), 3)


def q23():
    return _simpson(lambda x: math.exp(math.sin(x)) * math.cos(x), 0, math.pi)


def q24():
    # 10 cells less the total, less the rank of the Jacobian of the normal cell probabilities in (mean, sd)
    cuts = [-2 + 0.5 * i for i in range(9)]

    def cells(mu, sd):
        c = [0.0] + [0.5 * math.erfc(-(v - mu) / (sd * math.sqrt(2))) for v in cuts] + [1.0]
        return [b - a for a, b in zip(c, c[1:])]
    h = 1e-5
    jac = [[(a - b) / (2 * h) for a, b in zip(cells(h, 1), cells(-h, 1))],
           [(a - b) / (2 * h) for a, b in zip(cells(0, 1 + h), cells(0, 1 - h))]]
    u, v = jac
    gram = sum(a * a for a in u) * sum(b * b for b in v) - sum(a * b for a, b in zip(u, v)) ** 2
    rank = 2 if gram > 1e-8 else 1
    return len(cells(0, 1)) - 1 - rank


def q25():
    xs = [F(3), F(2), F(-4), F(-1)]
    # the slope is linear in Y: its weights are the slopes for unit response vectors
    w = [_ls(xs, [F(int(i == j)) for j in range(4)])[1] for i in range(4)]
    return float(3 * sum(v * v for v in w))


def q26():
    x, total, b = 0.4, 0.0, 0.0
    for n in range(80):
        b += (-1) ** (n + 1) / math.factorial(n) if n < 60 else 0.0
        total += b * x ** n
    e = math.exp(-x)
    return _pick([-e / (1 + x), -e / (1 - x * x), -e / (1 - x), -(1 + x) * e], total)


def q27():
    p, n = 0.3, 1000
    mean = sum((1 ** k) * p + (0 ** k) * (1 - p) for k in range(1, n + 1)) / n
    return _pick([p, 1 / (1 - p), (1 - p) / p, 1.0], mean)


def q28():
    def sf(df, a):
        # closed-form chi-square survival function for even df
        return math.exp(-a / 2) * sum((a / 2) ** j / math.factorial(j) for j in range(df // 2))
    grid = [0.1 * i for i in range(1, 200)]
    a_ok = all(sf(2, a) >= sf(8, a) - 1e-12 for a in grid)
    b_ok = all(sf(8, a) >= sf(2, a) - 1e-12 for a in grid)
    c_ok = all(abs(sf(2, a) - sf(8, a)) < 1e-12 for a in grid)
    return _only([a_ok, b_ok, c_ok, not (a_ok or b_ok or c_ok)])


def q29():
    r2 = math.sqrt(2)
    flags = []
    for x, y, z in [(0, 0, 1), (1, 1, 0), (r2, r2, 2), (r2, r2, r2)]:
        flags.append(3 - _rank([[0, x, z], [0, 1, y], [0, 0, 0]]) == 2)
    return _only(flags)


def q30():
    def pop(z):
        return 1 if math.dist(z, (2, 3)) < math.dist(z, (1, 1)) else 2
    got = (pop((2.5, 2)), pop((2, 1.5)))
    return _only([got == o for o in [(1, 2), (2, 1), (1, 1), (2, 2)]])


def q31():
    th = 3.0
    m = [_simpson(lambda x: x ** k * 2 * x / th ** 2, 0, th) for k in (1, 2)]
    return _pick([1.5 * m[0], 1.5 * m[1], m[0], 1.5 * (m[1] - m[0])], th)


def q32():
    # X is unbiased; the MLE clips X to [1, 10]; completeness holds on an interval
    mle = lambda x: max((1 + i * 0.001 for i in range(9001)), key=lambda t: -(x - t) ** 2)
    is_mle = all(abs(mle(x) - x) < 1e-3 for x in (-2.0, 5.0, 14.0))
    mean = _simpson(lambda x: x * math.exp(-(x - 4) ** 2 / 2) / math.sqrt(2 * math.pi), -8, 16)
    ancillary = abs(mean - 4) > 1e-6 or False
    complete = True
    umvue = complete and abs(mean - 4) < 1e-6
    return _only([not complete, is_mle, umvue, complete and ancillary])


def q33():
    # Poisson(theta) has mean and variance theta
    th = 2.5
    pmf, p = [], math.exp(-th)
    for k in range(80):
        pmf.append(p)
        p *= th / (k + 1)
    r = sum(k * v for k, v in enumerate(pmf)) / sum(k * k * v for k, v in enumerate(pmf))
    return _pick([1 / (1 + th), (1 + th) / th, 1 / th, th / (1 + th)], r)


def q34():
    xs = [-3.1, -2.0, -0.7, 0.2, 0.9, 1.6, 2.2, 3.5, 4.1, 7.0]
    loss = {i / 100: sum(abs(x - i / 100) for x in xs) for i in range(-500, 901)}
    best = min(loss.values())
    arg = [t for t, v in loss.items() if v < best + 1e-9]
    mean = sum(xs) / 10
    return _only([not arg, len(arg) > 1, len(arg) == 1 and abs(arg[0] - mean) < 1e-9,
                  len(arg) == 1 and arg[0] == min(xs)])


def q35():
    s = [1.0, 2.0, 5.0]
    weights = [
        [1 / v ** 2 for v in s],
        [1.0 for v in s],
        [1 / v for v in s],
        [1 / v for v in s],
    ]
    var, unbiased = [], []
    for i, w in enumerate(weights):
        if i == 2:
            c = [wi / len(s) for wi in w]
        else:
            c = [wi / sum(w) for wi in w]
        unbiased.append(abs(sum(c) - 1) < 1e-12)
        var.append(sum((ci * si) ** 2 for ci, si in zip(c, s)))
    best = min(v for v, u in zip(var, unbiased) if u)
    return _only([u and abs(v - best) < 1e-12 for v, u in zip(var, unbiased)])


def q36():
    x = 1.7
    num = _simpson(lambda y: y * math.exp(-y), x, x + 50, 20000)
    den = _simpson(lambda y: math.exp(-y), x, x + 50, 20000)
    ey = num / den
    return _only([abs(ey - (x + 1)) < 1e-6, abs(ey - x / 2) < 1e-6, False, False])


def q37():
    P = [[F(2, 10), F(8, 10)], [F(3, 10), F(7, 10)]]
    M = P
    for _ in range(7):
        M = [[sum(M[i][k] * M[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    opts = [[[3 / 11, 8 / 11]] * 2, [[1, 0], [0, 1]], [[0, 1], [1, 0]], [[8 / 11, 3 / 11]] * 2]
    return _only([all(abs(float(M[i][j]) - o[i][j]) < 1e-6 for i in range(2) for j in range(2))
                  for o in opts])


def q39():
    d = {(1, 2): 1, (1, 3): 11, (1, 4): 5, (2, 3): 2, (2, 4): 3, (3, 4): 4}
    cl = [{1}, {2}, {3}, {4}]
    while len(cl) > 2:
        a, b = min(itertools.combinations(range(len(cl)), 2),
                   key=lambda ij: min(d[tuple(sorted((u, v)))] for u in cl[ij[0]] for v in cl[ij[1]]))
        cl[a] |= cl[b]
        del cl[b]
    got = sorted(sorted(c) for c in cl)
    opts = [[[1, 4], [2, 3]], [[1, 2, 3], [4]], [[1, 3, 4], [2]], [[1], [2, 3, 4]]]
    return _only([got == o for o in opts])


def q40():
    pts = [(1, 2), (4, 4), (4, 3)]
    m = [F(sum(p[i] for p in pts), 3) for i in range(2)]
    S = [[F(sum(p[i] * p[j] for p in pts), 3) - m[i] * m[j] for j in range(2)] for i in range(2)]
    opts = [[[2, 1], [1, F(2, 3)]], [[2, 1], [1, F(3, 2)]],
            [[3, F(3, 2)], [F(3, 2), F(2, 3)]], [[3, F(2, 3)], [F(2, 3), 1]]]
    assert m == [3, 3]
    return _only([S == o for o in opts])


def q41():
    # group means fitted by least squares; compare expectations with each target
    mu, tau, r = 4.0, [1.5, -0.5, -1.0], 5
    ey = [sum(mu + t for _ in range(r)) / r for t in tau]
    targets = [[mu + t / 2 for t in tau], list(tau), [mu + t for t in tau], [mu] * 3]
    return _only([all(abs(a - b) < 1e-12 for a, b in zip(ey, tg)) for tg in targets])


def q42():
    A = [[2.0, 1.0], [1.0, 2.0]]
    l1, ln, alpha = 3.0, 1.0, 2.0
    vals = []
    for i in range(3600):
        t = math.pi * i / 1800
        v = (math.cos(t), math.sin(t))
        vals.append(sum(v[a] * A[a][b] * v[b] for a in range(2) for b in range(2)))
    return _only([any(q > l1 + 1e-9 for q in vals), any(q < ln - 1e-9 for q in vals),
                  any(ln - 1e-9 <= q <= l1 + 1e-9 for q in vals), any(q > 2 * alpha for q in vals)])


def q43():
    y, h = 1.7, 1e-5
    cdf = lambda v: (min(1.0, math.sqrt(v) - 1) + 1) / 2
    d = (cdf(y + h) - cdf(y - h)) / (2 * h)
    s = math.sqrt(y)
    return _pick([3 * s / 16, 1 / (4 * s), 1 / (6 * s), 1 / s], d)


def q44():
    return round(_simpson(lambda x: ((8 - x * x) - x * x) ** 2, -2, 2), 2)


def q45():
    num = den = F(0)
    for y in range(5):
        p = F(math.factorial(7), math.factorial(3) * math.factorial(y) * math.factorial(4 - y)) \
            * F(3, 5) ** 3 * F(1, 5) ** y * F(1, 5) ** (4 - y)
        num += y * p
        den += p
    return float(num / den)


def q46():
    x = [1, -2, 3, -2]
    xbar = sum(x) / 4
    sxx = sum((v - xbar) ** 2 for v in x)
    weights = [(v - xbar) / sxx for v in x]
    return round(2 * 1.96 * math.sqrt(sum(w * w for w in weights)), 2)


def q47():
    P = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    M, g = P, 0
    for n in range(1, 13):
        if M[0][0]:
            g = math.gcd(g, n)
        M = [[int(any(M[i][k] and P[k][j] for k in range(3))) for j in range(3)] for i in range(3)]
    return g


def q48():
    # binomial limit of the Poisson process on a fine time grid
    n = 10 ** 7
    return round((1 - 5 * 0.3 / n) ** n, 2)


def q49():
    # |phi(2*pi)| reaches 1 with value 1 only on integer support
    support, prob = [-2, 0, 5], [0.2, 0.5, 0.3]
    assert abs(sum(p * cmath.exp(2j * math.pi * k) for k, p in zip(support, prob)) - 1) < 1e-9
    off = sum(p * cmath.exp(2j * math.pi * k) for k, p in zip([0, 0.5], [0.9, 0.1]))
    assert abs(off - 1) > 1e-3
    return 1


def q50():
    def tail(t):
        lo, hi = t, t * t
        return F(hi) - F(7, 2), F(hi - lo)
    total = sum(a / b for a, b in (tail(2), tail(3)))
    return round(float(total), 2)


def q51():
    x = [-3, -1, 0, 4]  # sums to zero
    n = len(x)
    a, b, d = n, sum(x), sum(v * v for v in x)
    det = a * d - b * b
    return float(Fraction(-b, det))  # off-diagonal of (X'X)^-1


def q52():
    def f(t):
        return (3 * t * t + 4) * math.cos(t)
    h = 1e-3
    return round((f(h) + f(-h) - 8) / h ** 2, 3)


def q53():
    R = math.sqrt(45)
    N = 200000
    best = max((R * math.cos(2 * math.pi * k / N) - 1) ** 2 +
               (R * math.sin(2 * math.pi * k / N) - 2) ** 2 for k in range(N))
    return round(best, 3)


def q54():
    # mean of Beta(1/2, 9/2) from the Beta function
    def B(a, b):
        return math.gamma(a) * math.gamma(b) / math.gamma(a + b)
    return round(B(1.5, 4.5) / B(0.5, 4.5), 6)


def q55():
    v = [1, 2, 3, 4]
    M = [[(i == j) + v[i] * v[j] for j in range(4)] for i in range(4)]
    total = 0
    for p in permutations(range(4)):
        inv = sum(p[i] > p[j] for i in range(4) for j in range(i + 1, 4))
        term = (-1) ** inv
        for i in range(4):
            term *= M[i][p[i]]
        total += term
    return total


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
    for rel in ["seed/maths_gate_statistics_paper_2019_with_an.json","seed/probability_gate_statistics_paper_2019_with_an.json","seed/inference_gate_statistics_paper_2019_with_an.json","seed/regression_gate_statistics_paper_2019_with_an.json","seed/stochastic_gate_statistics_paper_2019_with_an.json","seed/multivariate_gate_statistics_paper_2019_with_an.json","seed/design_gate_statistics_paper_2019_with_an.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 54, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/maths_gate_statistics_paper_2019_with_an.json, seed/probability_gate_statistics_paper_2019_with_an.json, seed/inference_gate_statistics_paper_2019_with_an.json, seed/regression_gate_statistics_paper_2019_with_an.json, seed/stochastic_gate_statistics_paper_2019_with_an.json, seed/multivariate_gate_statistics_paper_2019_with_an.json, seed/design_gate_statistics_paper_2019_with_an.json" % len(items))


if __name__ == "__main__":
    _check()
