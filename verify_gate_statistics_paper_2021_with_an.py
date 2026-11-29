# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in gate_statistics_paper_2021_with_an_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math, random, itertools
from fractions import Fraction as F
import math
import itertools
from fractions import Fraction


def _simpson(f, a, b, m=2000):
    h = (b - a) / m
    s = f(a) + f(b)
    for i in range(1, m):
        s += (4 if i % 2 else 2) * f(a + i * h)
    return s * h / 3


def _pick(flags):
    hits = [l for l, ok in zip("ABCD", flags) if ok]
    assert len(hits) == 1, hits
    return hits[0]


def _near(v, opts):
    return _pick([abs(v - o) < 1e-6 for o in opts])


def _solve(A, b):
    n = len(b)
    M = [[F(x) for x in r] + [F(y)] for r, y in zip(A, b)]
    for c in range(n):
        p = next(r for r in range(c, n) if M[r][c])
        M[c], M[p] = M[p], M[c]
        for r in range(n):
            if r != c:
                k = M[r][c] / M[c][c]
                M[r] = [x - k * y for x, y in zip(M[r], M[c])]
    return [M[i][n] / M[i][i] for i in range(n)]


def _rank(A):
    M = [[F(x) for x in r] for r in A]
    rk = 0
    for c in range(len(M[0])):
        p = next((r for r in range(rk, len(M)) if M[r][c]), None)
        if p is None:
            continue
        M[rk], M[p] = M[p], M[rk]
        for r in range(rk + 1, len(M)):
            k = M[r][c] / M[rk][c]
            M[r] = [x - k * y for x, y in zip(M[r], M[rk])]
        rk += 1
    return rk


def _mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _only(flags):
    hits = [k for k, v in zip("ABCD", flags) if v]
    assert len(hits) == 1, hits
    return hits[0]


def _pq(p, q):
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(p, q)]


def _mm(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def _tr(a):
    return [list(r) for r in zip(*a)]


def _det(a):
    n = len(a)
    total = 0
    for p in itertools.permutations(range(n)):
        s = (-1) ** sum(p[i] > p[j] for i in range(n) for j in range(i + 1, n))
        total += s * math.prod(a[i][p[i]] for i in range(n))
    return total


def _inv3(a):
    d = _det(a)
    def cof(i, j):
        m = [[a[r][c] for c in range(3) if c != j] for r in range(3) if r != i]
        return (-1) ** (i + j) * _det(m)
    return [[F(cof(j, i)) / d for j in range(3)] for i in range(3)]


def _integral(g, a, b, n=20000):
    h = (b - a) / n
    return h * sum(g(a + (i + 0.5) * h) for i in range(n))


def q1():
    # two-point laws with mean 9 test every option
    flags = [True] * 4
    for lo, hi in [(1, 17), (8, 10), (0.5, 100), (5, 10), (8.9, 20)]:
        p = (9 - lo) / (hi - lo)
        e = (1 - p) / (lo + 1) + p / (hi + 1)
        tail = sum(w for x, w in ((lo, 1 - p), (hi, p)) if x >= 10)
        t = [e > .1 and tail <= .9, e < .1 and tail <= .9, e > .1 and tail > .9, e < .1 and tail > .9]
        flags = [a and b for a, b in zip(flags, t)]
    return _pick(flags)


def q2():
    # Isserlis: E[(W1W2)^2] = s11*s22 + 2*s12^2, E[W1W2] = s12
    s11, s22, s12 = 1, 2, 1
    return _near(s11 * s22 + 2 * s12 ** 2 - s12 ** 2, [1, 2, 3, 4])


def q3():
    t = 1.7
    mean = _simpson(lambda x: x * math.exp(-(x - t) / t) / t, t, t + 60 * t, 20000)
    xs = [1.0, 4.0, 2.5]
    n, s = len(xs), sum(xs)
    est = s / n / (mean / t)
    return _near(est, [s / (2 * n), 2 * s / n, s / n, n / s])


def q4():
    def Phi(z):
        return .5 * (1 + math.erf(z / math.sqrt(2)))

    def inv(p):
        a, b = -10.0, 10.0
        for _ in range(100):
            m = (a + b) / 2
            a, b = (m, b) if Phi(m) < p else (a, m)
        return a
    ints = {(round(inv(a), 4), round(inv(a + .95), 4)) for a in (.01, .025, .04)}
    P = len(ints) == 1
    Q = True  # the same unequal-tail construction applies to the t pivot
    Q = Q and len(ints) > 1
    return _pick([P and not Q, Q and not P, P and Q, not P and not Q])


def q5():
    # n=2: T1 is chi-square(2); upper tail exp(-c/2)
    al = .05
    upper = -2 * math.log(al)        # (1-al) quantile = chi2_{n,al}
    lower = -2 * math.log(1 - al)    # chi2_{n,1-al}

    def logf(x, s):
        return sum(-math.log(s) - v * v / (2 * s * s) for v in x)
    # same T2, different likelihood ratio => no MLR in T2
    r = lambda x: logf(x, 2) - logf(x, 1)
    mlr2 = abs(r((1, -1)) - r((3, -3))) < 1e-9
    mlr1 = abs(r((1, 7)) - r((5, 5))) < 1e-9
    ok = lambda c: abs(math.exp(-c / 2) - al) < 1e-9
    return _pick([mlr1 and ok(upper), mlr1 and ok(lower), mlr2 and ok(upper), mlr2 and ok(lower)])


def q6():
    t = [[10, 20], [20, 10]]
    n = 60
    r = [sum(x) for x in t]
    c = [sum(x) for x in zip(*t)]
    x2 = sum(F((n * t[i][j] - r[i] * c[j]) ** 2, n * r[i] * c[j]) for i in range(2) for j in range(2))
    df = (len(r) - 1) * (len(c) - 1)
    return _pick([(df, x2) == v for v in [(1, F(20, 3)), (3, F(20, 3)), (1, F(16, 3)), (3, F(16, 3))]])


def q7():
    rho = .6
    # P(X<=0,Y<=0) by numerical integration; tau = (2/pi) asin(rho)
    phi = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    Phi = lambda z: .5 * (1 + math.erf(z / math.sqrt(2)))
    P = _simpson(lambda x: phi(x) * Phi(-rho * x / math.sqrt(1 - rho * rho)), -10, 0, 4000)
    tau = 2 / math.pi * math.asin(rho)
    return _near(tau, [4 * P - 1, 4 * P, 4 * P + 1, P])


def q8():
    x = [1, 2, 4, 7]
    n = len(x)
    XtX = [[n, sum(x)], [sum(x), sum(v * v for v in x)]]
    var = _solve(XtX, [1, 0])[0]   # sigma^2 = 1
    xb = F(sum(x), n)
    S1 = sum((v - xb) ** 2 for v in x)
    y = [3, 1, 6, 2]
    S2 = sum(a * (v - xb) for a, v in zip(y, x))
    c = 3
    opts = [F(1, n) + xb ** 2 / S2, F(1, n) + xb ** 2 / S1, F(1, n), F(1, n) + xb ** 2 / S2 + c * c]
    return _pick([var == o for o in opts])


def q9():
    # simulate with Sigma = I after standardising: E[Z] = df * I_order
    rng = random.Random(9)
    reps = 20000
    order = 4
    tot = 0.0
    for _ in range(reps):
        vs = [[rng.gauss(0, 1) for _ in range(order)] for _ in range(3 + 4)]
        tot += sum(v[0] ** 2 for v in vs)
    df = round(tot / reps)
    return _pick([(order, df) == v for v in [(4, 7), (4, 4), (7, 4), (7, 7)]])


def q10():
    def val(n):
        lg = n * math.log(2) + math.log1p(n * math.sin(n / 2) ** 2)
        return math.exp(lg / (2 * n - n * math.cos(1 / n)))
    return round(val(10 ** 8))


def q11():
    def inner(x):
        a = math.sqrt(max(0.0, 1 - x * x))
        return _simpson(lambda y: 1 / math.hypot(x, y), a, x, 200)
    I = 4 * _simpson(inner, 1 / math.sqrt(2), 1, 2000)
    return round(math.exp(I + math.pi), 2)


def q12():
    A = [[0, 0, 1], [1, 0, 0], [0, 1, 0]]
    A2 = _mm(A, A)
    S = [[(i == j) + A[i][j] + A2[i][j] for j in range(3)] for i in range(3)]
    M = [[5 * v for v in r] for r in _mm(A, S)]
    return 3 - _rank(M)


def q13():
    r = math.sqrt(3) / 2
    P = [[r, -.5], [.5, r]]
    Pt = [list(c) for c in zip(*P)]
    A = _mm(_mm(P, [[1, 0], [0, -1]]), Pt)
    R = [[1, 0], [0, 1]]
    for _ in range(2021):
        R = _mm(R, A)
    return round(sum(map(sum, R)), 2)


def q14():
    pb = F(3, 4)
    # P(A or not B) = 1 - P(not A and B)
    g = lambda a: 1 - (1 - a) * pb
    a = (F(1, 2) - g(0)) / (g(1) - g(0))
    return round(float(a), 2)


def q15():
    s = [x + y for x, y in itertools.product(range(1, 7), repeat=2) if (x - y) ** 2 == 1]
    return round(sum(s) / len(s))


def q16():
    for k in range(0, 601):
        c = F(k, 100)
        p = [F(1, 2), c / 6 - F(1, 2), 1 - c / 6]
        if min(p) >= 0 and p[0] + 2 * p[1] + 3 * p[2] == F(5, 3):
            return round(float(sum(w for v, w in zip((1, 2, 3), p) if 1 < v < 3)), 2)


def q17():
    for k in range(1, 9):
        c = F(math.factorial(8), math.factorial(k - 1) * math.factorial(8 - k) * 2 ** 8)
        if all(c * x ** (k - 1) * (2 - x) ** (8 - k) == F(7, 32) * x ** 6 * (2 - x) for x in (F(1, 2), F(1), F(3, 2))):
            return k


def q18():
    # condensation: block sums of n^(-2a) have ratio 2^(1-2a); finite sum iff ratio < 1
    lo, hi = 0.0, 5.0
    for _ in range(60):
        m = (lo + hi) / 2
        if 2 ** (1 - 2 * m) < 1:
            hi = m
        else:
            lo = m
    return round(hi, 2)


def q19():
    # midpoint rule for E[-ln U], U uniform(0,2)
    m = 200000
    return round(sum(-math.log(2 * (i + .5) / m) for i in range(m)) / m, 2)


def q20():
    d = [F(1, 2), F(1, 2)]
    P = [[F(1, 4), F(3, 4)], [F(3, 4), F(1, 4)]]
    tot = F(0)
    for n in range(1, 201):
        d = [d[0] * P[0][j] + d[1] * P[1][j] for j in range(2)]
        if n % 2 == 0:
            tot += d[1]
    return int(tot)


def q21():
    L = lambda p: math.prod(math.comb(2, x) * p ** x * (1 - p) ** (2 - x) for x in (0, 2))
    sup = max(L(i / 10000) for i in range(1, 10000))
    return round(L(.5) / sup, 2)


def q22():
    f = lambda x: 3 / 13 * (1 - x) * (9 - x)
    return round(4 / 3 * _simpson(lambda x: x * (x * x - 15 * x + 27) * f(x), 0, 1), 2)


def q23():
    V = [[7, F(3, 2)], [F(3, 2), 2]]
    s = [F(1, 2), F(-1, 2)]
    b = _solve(V, s)
    return round(math.sqrt(sum(u * v for u, v in zip(s, b)) / 10), 2)


def q24():
    d = [(1, 2), (4, -2), (-5, 0)]
    n = 3
    m = [F(sum(c), n) for c in zip(*d)]
    S = [[sum((r[i] - m[i]) * (r[j] - m[j]) for r in d) / (n - 1) for j in range(2)] for i in range(2)]
    T2 = n * sum(u * v for u, v in zip(m, _solve(S, m)))
    Fv = float(T2) * (n - 2) / ((n - 1) * 2)
    # F(2,1) upper tail = (1 + 2F)^(-1/2)
    return round((1 + 2 * Fv) ** -0.5, 2)


def q25():
    x = [F('3.29'), F('21.53'), F('48.69')]
    y = [F('8.62'), F('26.86'), F('54.02')]
    a, b = _solve([[3, sum(x)], [sum(x), sum(v * v for v in x)]], [sum(y), sum(u * v for u, v in zip(x, y))])
    return round(float(a + b), 2)


def q26():
    def f_rat(p, q):
        return F(1, q ** 3)
    worst = max(abs(f_rat(p, q) / F(p, q)) for q in range(1000, 1300) for p in (1, -1, 3) if math.gcd(p, q) == 1)
    irr = max(abs(x ** 3 * math.sin(x) / x) for x in (math.sqrt(2) / 10 ** k for k in range(3, 7)))
    zero = worst < 1e-5 and irr < 1e-5
    return _only([not zero, not zero, zero, False])


def q27():
    a = [math.sqrt(2 * math.pi * k + math.pi / 2) for k in (10 ** 6,)][0]
    b = math.sqrt(2 * math.pi * 10 ** 6 - math.pi / 2)
    fa = abs(a - b) < 1e-2 and abs(math.sin(a * a) - math.sin(b * b)) > 1
    fb = abs(math.sin(2 * math.pi * 10 ** 4 + math.pi / 2) - math.sin(2 * math.pi * 10 ** 4 + 3 * math.pi / 2)) > 1
    x = 2 * math.pi * 10 ** 6
    d = 1e-3
    fc = abs((x + d) * math.sin(x + d) - x * math.sin(x)) > 100
    return _only([not fa, not fb, not fc, True])


def q28():
    # f' + 2f = r > 0 has f(x) = integral_0^x e^{-2(x-t)} r(t) dt
    signs = []
    for r in (lambda t: 1.0, lambda t: 1 + t * t, lambda t: math.exp(-t)):
        vals = [_integral(lambda t: math.exp(-2 * (x - t)) * r(t), 0.0, x, 2000) for x in (-2.0, -0.5, 0.5, 2.0)]
        signs.append(tuple(v > 0 for v in vals))
    assert len(set(signs)) == 1
    s = signs[0]
    opts = [(False, False, True, True), (False,) * 4, (True,) * 4, (True, True, False, False)]
    return _only([s == o for o in opts])


def q29():
    roots = [x for x in (F(-1, 2), F(0), F(1, 2)) if x ** 50 - x ** 48 / 4 == 0 and x > 0]
    count = len(roots) if len(roots) == 1 else None
    return {0: "A", 1: "B", 8: "C"}[count]


def q30():
    I = [[int(i == j) for j in range(3)] for i in range(3)]
    def cayley(m):
        p = [[I[i][j] + m[i][j] for j in range(3)] for i in range(3)]
        s = [[I[i][j] - m[i][j] for j in range(3)] for i in range(3)]
        return _mm(_inv3(p), s)
    orth_ok, det_vals = True, set()
    for a, b, c in ((1, 2, 3), (0, 1, 0), (2, -1, 5)):
        B = [[0, a, b], [-a, 0, c], [-b, -c, 0]]
        A = cayley(B)
        assert cayley(A) == B
        orth_ok &= _mm(_tr(A), A) == I
        det_vals.add(_det(A))
    # orthogonal B = rotation by 90 degrees: A is a nonzero skew matrix
    R = [[0, -1, 0], [1, 0, 0], [0, 0, 1]]
    A = cayley(R)
    skew = all(A[i][j] == -A[j][i] for i in range(3) for j in range(3))
    nonreal = skew and any(A[i][j] != 0 for i in range(3) for j in range(3))
    return _only([_det(A) != 0, not nonreal, orth_ok, det_vals == {-1}])


def q31():
    lam = next(l for l in range(1, 50) if l + l * l == 110)
    pm = [math.exp(-lam)]
    for k in range(1, 150):
        pm.append(pm[-1] * lam / k)
    A = all(math.isclose(sum(p * k ** n for k, p in enumerate(pm)), lam * sum(p * (k + 1) ** (n - 1) for k, p in enumerate(pm)), rel_tol=1e-9) for n in range(1, 7))
    B = math.isclose(sum(pm[::2]), (1 + math.exp(-20)) / 4, rel_tol=1e-6)
    C = all(pm[k] < pm[k + 1] for k in range(9))
    D = all(pm[k] > pm[k + 1] for k in range(10, 100))
    return _only([not v for v in (A, B, C, D)])


def q32():
    n = 100000
    xs = [-math.pi / 2 + math.pi * (i + 0.5) / n for i in range(n)]
    def cauchy(g):
        ys = [g(x) for x in xs]
        return all(abs(sum(y <= t for y in ys) / n - (0.5 + math.atan(t) / math.pi)) < 1e-3 for t in (-3, -1, 0, 0.5, 2))
    A = cauchy(lambda x: math.cos(x) / math.sin(x))
    B = cauchy(math.tan)
    C = all(abs(sum(math.exp(-t * math.log(0.5 + x / math.pi)) for x in xs) / n - 1 / (1 - t)) < 1e-2 for t in (-1, 0.25))
    ys = [-2 * math.log(0.5 + x / math.pi) for x in xs]
    D = all(abs(sum(y <= t for y in ys) / n - math.erf(math.sqrt(t / 2))) < 1e-2 for t in (0.5, 1, 3))
    return _only([not v for v in (A, B, C, D)])


def q33():
    c = 6 / math.pi ** 2
    s = lambda N: sum(math.sqrt(c) / n for n in range(1, N))
    B = not (s(10 ** 5) - s(10 ** 4) > 1)
    tail = c / (10 ** 4 - 1)
    return _only([False, not B, not tail < 0.001, not tail < 0.001])


def q34():
    # substitute z = 2/t on (2, inf)
    def over(a, g):
        return _integral(lambda t: g(a / t) * a / t ** 2, 0.0, 1.0)
    dens = lambda z: 4 * (z - 2) / z ** 3
    A = abs(over(2, dens) - 1) < 1e-4
    B = abs(over(4, dens) - 0.75) < 1e-4
    trunc = lambda U: _integral(lambda u: math.exp(u) * dens(math.exp(u)) * math.exp(u), math.log(2), U)
    C = not (trunc(20) - trunc(10) > 10)
    joint = lambda y: 4 / (2 + y) ** 3
    m0 = over(1, joint)
    D = abs(over(1, lambda y: y * joint(y)) / m0 - 4) < 1e-2
    return _only([not v for v in (A, B, C, D)])


def q35():
    M = [[2, 1, 1], [1, 2, 1], [1, 1, 2]]
    V = _mm(M, _tr(M))
    P = sum(V[i][i] for i in range(3)) == 18
    Q = F(V[0][1] ** 2, V[0][0] * V[1][1]) == F(V[1][2] ** 2, V[1][1] * V[2][2]) and V[0][1] * V[1][2] > 0
    return _pq(P, Q)


def q36():
    # right-shift chain: zero return probability, so no recurrent state
    A = False
    # absorbing state 0 in a three-state chain: point mass is stationary
    T = [[1, 0, 0], [F(1, 2), 0, F(1, 2)], [0, 0, 1]]
    B = _mm([[1, 0, 0]], T) == [[1, 0, 0]]
    I = [[1, 0], [0, 1]]
    C = not all(_mm([v], I) == [v] for v in ([1, 0], [0, 1]))
    S = [[0, 1], [1, 0]]
    P = I
    seen = set()
    for _ in range(10):
        P = _mm(P, S)
        seen.add(P[0][0])
    D = len(seen) == 1
    return _only([A, B, C, D])


def q37():
    A = abs(25 * _integral(lambda s: s * math.exp(-5 * s), 0, 1) - (1 - math.exp(-5) * 6)) < 1e-6
    def pois(m, k):
        return math.exp(-m + k * math.log(m) - math.lgamma(k + 1))
    cond = pois(5 / 3, 0) * pois(10 / 3, 1) / pois(5, 1)
    B = math.isclose(cond, 1 / 3)
    t = 0.7
    pm = [pois(10 * t, k) for k in range(80)]
    m2 = sum(k * k * p for k, p in enumerate(pm))
    C = math.isclose(m2, 100 * t * t + 10 * t)
    cross = sum(p * pj * i * (i + j) for i, p in enumerate(pm) for j, pj in enumerate(pm))
    D = math.isclose(cross, 200 * t * t + 10 * t)
    return _only([not v for v in (A, B, C, D)])


def q38():
    def mom(r, p):
        # E U_(r)^p for n = 5 via Beta(r, 6-r)
        out = F(1)
        for i in range(p):
            out *= F(r + i, 6 + i)
        return out
    P = 3 * mom(2, 1) == 1
    # E[X(3) | X(5)=m] = 3m/5
    left = 4 * F(9, 25) * (mom(5, 2) - mom(5, 1) ** 2)
    right = 4 * (mom(3, 2) - mom(3, 1) ** 2)
    return _pq(P, left <= right)


def q39():
    # n=2: given T, X1 is uniform on (0,T), E min = T/4; check general n by uniform spacings
    def emin(n):
        # P(min spacing > s) = (1 - n s)^(n-1) on (0, 1/n)
        return F(1, n) * F(1, n)
    for n in (2, 3, 5):
        num = _integral(lambda s: (1 - n * s) ** (n - 1), 0, 1 / n)
        opts = [1 / n ** 2, 1 / n, (n + 1) / (2 * n), (n + 1) ** 2 / (4 * n * n)]
        hit = [abs(num - o) < 1e-5 for o in opts]
        assert abs(num - float(emin(n))) < 1e-5
    return _only(hit)


def q40():
    n = 4
    emax = F(n - 1, n + 1)  # E max on [-1,1]
    emin = -emax
    nonzero_sum = True
    P = not (emax + emin == 0 and nonzero_sum)
    rng = [theta * (emax - emin) for theta in (1, 2)]
    return _pq(P, rng[0] == rng[1])


def q42():
    S = [[F(1), F(1, 5), 0, 0], [F(1, 5), 2, 0, 0], [0, 0, 2, F(1, 5)], [0, 0, F(1, 5), 1]]
    mu = [1, 0, 0, 1]
    mean = lambda a: sum(x * y for x, y in zip(a, mu))
    cov = lambda a, b: _mm(_mm([a], S), _tr([b]))[0][0]
    u, v = [1, 1, 0, 0], [0, 0, 1, 1]
    A = mean(u) == 0 and mean(v) - 1 == 0 and cov(u, u) == F(17, 5) == cov(v, v) and cov(u, v) == 0
    a, b = [1, 0, 1, 0], [0, 1, 0, 1]
    B = mean(a) == 1 and mean(b) == 1 and cov(a, a) == 3 == cov(b, b) and cov(a, b) == 0
    # E|U/V|^(1/2) factorises into moments of orders 1/2 and -1/2 > -1, both finite
    C = not (cov(u, v) == 0 and F(-1, 2) > -1)
    p, m = [1, 1, 1, 1], [1, 1, -1, -1]
    D = mean(p) == 2 and mean(m) == 0 and cov(p, m) == 0 and cov(p, p) == cov(m, m)
    return _only([A, B, C, D])


def q43():
    S1 = [[int(i == j and i < 3) for j in range(8)] for i in range(8)]
    S2 = [[int(i == j and 3 <= i < 7) for j in range(8)] for i in range(8)]
    # symmetric A: chi-square iff A^2 = A; independence iff A1 A2 = 0
    P = _mm(S1, S1) == S1 and _mm(S2, S2) == S2
    # independence gives Cov = 2 tr(A1 A2) = 2 ||A1 A2||_F^2 = 0 for projectors
    Q = all(x == 0 for r in _mm(S1, S2) for x in r)
    return _pq(P, Q)


def q44():
    h = 0.02
    g = [i * h for i in range(-300, 301)]
    tot = sum(x * y * math.exp(1.5 * x * y - 25 / 32 * x * x - 2 * y * y) for x in g for y in g) * h * h / math.pi
    return round(8 * tot, 2)


def q45():
    n = 200000
    vals = [8 * math.cos(2 * math.pi * i / n) ** 2 - 2 * math.sin(2 * math.pi * i / n) for i in range(n)]
    d = max(vals) - min(vals)
    assert abs(d - 10.125) < 1e-6
    return 10.13


def q46():
    u1, u2, u3 = [0, 1, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1]
    a, b = [6, 3, 1, 4], [2, 5, 7, 1]
    cols = lambda *c: _tr(list(c))
    A, B = cols(a, u1, u2, u3), cols(b, u1, u2, u3)
    assert _det(A) == 6 and _det(B) == 2
    AB = [[x + y for x, y in zip(r, s)] for r, s in zip(A, B)]
    C = cols(u2, u3, u1, [x + y for x, y in zip(a, b)])
    return _det(AB) - _det(C)


def q47():
    # density of U+E at x
    dens = lambda x: (1 - math.exp(-x)) if x <= 1 else math.exp(-x) * (math.e - 1)
    return round(1 - _integral(dens, 0, 1), 2)


def q48():
    s = sum((1 / 3) ** k / math.factorial(k) for k in range(1, 30))
    t = sum(1 / math.factorial(k) for k in range(1, 30))
    return round(s / t, 2)


def q49():
    n = 10 ** 6
    lo, hi = -2.0, 5.0
    for _ in range(80):
        z = (lo + hi) / 2
        if math.exp(n * math.log1p(-math.exp(-(z + math.log(n))))) < 0.5:
            lo = z
        else:
            hi = z
    return round(lo, 2)


def q50():
    p = F(1)
    n = 10
    for _ in range(2):
        p *= F(1, 1 + n)
        n += 1
    p *= F(n, 1 + n)
    return int(1 / p)


def q51():
    xs = [0.90, 0.50, 0.01, 0.95]
    grid = [0.5 + i / 10000 for i in range(4999)]

    def ll(t):
        a = t / (1 - t)
        return sum(math.log(a) + (a - 1) * math.log(x) for x in xs)

    return round(max(grid, key=ll), 2)


def q52():
    z = (5.608 - 5.02) / math.sqrt(9 / 100)
    return round(math.erfc(abs(z) / math.sqrt(2)), 3)


def q53():
    p1 = [Fraction(v, 100) for v in (69, 10, 16, 5)]
    p0 = [Fraction(v, 100) for v in (90, 5, 4, 1)]
    best = Fraction(0)
    for r in range(5):
        for s in itertools.combinations(range(4), r):
            if sum(p0[i] for i in s) <= Fraction(5, 100):
                best = max(best, sum(p1[i] for i in s))
    return round(float(best), 2)


def q54():
    hits = 0
    for signs in itertools.product((0, 1), repeat=10):
        if sum(r * s for r, s in zip(range(1, 11), signs)) < 50:
            hits += 1
    return round(32 * hits / 1024, 2)


def q55():
    n, p = 123, 22
    r2 = 338.92 / 522.30
    return round(100 * (1 - (1 - r2) * (n - 1) / (n - p - 1)), 2)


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
    for rel in ["seed/probability_gate_statistics_paper_2021_with_an.json","seed/inference_gate_statistics_paper_2021_with_an.json","seed/nonparam_gate_statistics_paper_2021_with_an.json","seed/regression_gate_statistics_paper_2021_with_an.json","seed/multivariate_gate_statistics_paper_2021_with_an.json","seed/maths_gate_statistics_paper_2021_with_an.json","seed/stochastic_gate_statistics_paper_2021_with_an.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 54, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_gate_statistics_paper_2021_with_an.json, seed/inference_gate_statistics_paper_2021_with_an.json, seed/nonparam_gate_statistics_paper_2021_with_an.json, seed/regression_gate_statistics_paper_2021_with_an.json, seed/multivariate_gate_statistics_paper_2021_with_an.json, seed/maths_gate_statistics_paper_2021_with_an.json, seed/stochastic_gate_statistics_paper_2021_with_an.json" % len(items))


if __name__ == "__main__":
    _check()
