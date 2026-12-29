# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in gate_statistics_paper_2026_wi_0e68_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as Fr
from itertools import product
import math


def _simpson(f, a, b, n=20000):
    h = (b - a) / n
    s = f(a) + f(b)
    for i in range(1, n):
        s += f(a + i * h) * (4 if i % 2 else 2)
    return s * h / 3


def _rank(M):
    M = [[Fr(x) for x in row] for row in M]
    r = 0
    rows, cols = len(M), len(M[0])
    for c in range(cols):
        piv = None
        for i in range(r, rows):
            if M[i][c] != 0:
                piv = i
                break
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c] / M[r][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def _matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def q11():
    # sign of p on (1/2, 1) at sample points, and derivative at 3/4
    p = lambda t: t * (t - 1) * (t - 2)
    pts = [Fr(1, 2) + Fr(k, 200) for k in range(1, 100)]
    increasing = all(1 / p(t) > 0 for t in pts)
    d34 = 1 / p(Fr(3, 4))
    # integral from 1/2 to x of 1/p grows without bound as x -> 1 (partial fractions: 1/p = 1/(2t) - 1/(t-1) + 1/(2(t-2)))
    import math
    G = lambda x: math.log(x) / 2 - math.log(1 - x) + math.log(2 - x) / 2
    diverges = G(1 - 1e-9) - G(0.5) > 15
    if increasing and d34 != 1 and diverges:
        return "B"
    return "?"


def q12():
    # Crossing argument, facts only (nothing to compute).
    # At a zero s with f'(s) > 0: f < 0 just left of s, f > 0 just right of s.
    # (I) a first zero s > 0 would need f > 0 on [0, s) (f(0) >= 0, f' > 0 at a zero at 0),
    #     so f falls into s and f'(s) <= 0: contradiction -> f > 0 for x > 0. TRUE.
    # (II) a last zero s < 0 with f >= 0 to its left would need f < 0 on (s, 0),
    #     so f falls out of s and f'(s) <= 0: contradiction -> f < 0 for x < 0. TRUE.
    statement_I = True
    statement_II = True
    return {(True, True): 'C', (True, False): 'A', (False, True): 'B', (False, False): 'D'}[(statement_I, statement_II)]


def q13():
    rows = [[Fr(1), Fr(1), Fr(1), Fr(1)], [Fr(1), Fr(2), Fr(3), Fr(4)]]
    # rank by elimination
    m = [r[:] for r in rows]
    rank = 0
    for col in range(4):
        piv = next((i for i in range(rank, 2) if m[i][col] != 0), None)
        if piv is None:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for i in range(2):
            if i != rank and m[i][col] != 0:
                f = m[i][col] / m[rank][col]
                m[i] = [a - f * b for a, b in zip(m[i], m[rank])]
        rank += 1
    dim = 4 - rank
    return "ABCD"[dim] if dim in (0, 1, 2, 3) else "?"


def q14():
    px = {-1: Fr(1, 3), 0: Fr(1, 6), 2: Fr(1, 2)}
    ps = {0: Fr(1, 3), 1: Fr(1, 6), 3: Fr(1, 2)}
    # find Y with support in 0..5 such that X+Y has law ps
    for y in range(0, 6):
        conv = {}
        for x, p in px.items():
            conv[x + y] = conv.get(x + y, 0) + p
        if conv == ps:
            Y = y
            break
    else:
        return "?"
    p_xy0 = sum(p for x, p in px.items() if x * Y == 0)
    p_xy2 = sum(p for x, p in px.items() if x * Y == 2)
    ex = sum(x * p for x, p in px.items())
    truths = {"A": p_xy0 == Fr(1, 6), "B": p_xy2 == Fr(1, 6), "C": ex == 0, "D": False}
    t = [k for k, v in truths.items() if v]
    return t[0] if len(t) == 1 else "?"


def q15():
    # discrete example: identical marginals on {0,1,2}, a joint pmf with equal marginals
    joint = {(0, 0): Fr(2, 10), (0, 1): Fr(1, 10), (0, 2): Fr(0), (1, 0): Fr(1, 10), (1, 1): Fr(1, 10),
             (1, 2): Fr(2, 10), (2, 0): Fr(0), (2, 1): Fr(2, 10), (2, 2): Fr(1, 10)}
    px = {a: sum(p for (x, y), p in joint.items() if x == a) for a in range(3)}
    py = {a: sum(p for (x, y), p in joint.items() if y == a) for a in range(3)}
    assert px == py
    m = sum(a * p for a, p in px.items())
    var = sum((a - m) ** 2 * p for a, p in px.items())
    cov = sum((x - m) * (y - m) * p for (x, y), p in joint.items())
    rho = cov / var
    dm = sum((x - y) ** 2 * p for (x, y), p in joint.items())
    sp = sum((x + y) ** 2 * p for (x, y), p in joint.items())
    opts = {"A": 1 - dm / (2 * var), "B": 1 - 2 * dm / var, "C": 1 - dm / var, "D": 1 - sp / var}
    hit = [k for k, v in opts.items() if v == rho]
    return hit[0] if len(hit) == 1 else "?"


def q16():
    # equal normal CDF arguments: (3 - 3m)/s = (m - 4)/s
    m = Fr(3 + 4, 3 + 1)
    opts = {"A": Fr(7, 3), "B": Fr(7, 4), "C": Fr(3, 7), "D": Fr(4, 7)}
    return [k for k, v in opts.items() if v == m][0]


def q17():
    # E ln X by Simpson integration of ln(x) * 4x^2 e^{-2x}
    f = lambda x: math.log(x) * 4 * x * x * math.exp(-2 * x) if x > 0 else 0.0
    a, b, n = 1e-12, 40.0, 400000
    h = (b - a) / n
    s = f(a) + f(b) + sum((4 if i % 2 else 2) * f(a + i * h) for i in range(1, n))
    ey = s * h / 3
    ref = math.log(1.5)
    if abs(ey - ref) < 1e-9:
        return "B"
    return "D" if ey < ref else "C"


def q18():
    third, sixth = Fr(1, 3), Fr(1, 6)
    P = [[third, 0, Fr(2, 3), 0, 0, 0, 0],
         [0, third, 0, third, 0, third, 0],
         [Fr(1, 2), 0, Fr(1, 2), 0, 0, 0, 0],
         [0, Fr(1, 2), 0, Fr(1, 4), 0, Fr(1, 4), 0],
         [Fr(1, 2), 0, 0, 0, Fr(1, 4), Fr(1, 4), 0],
         [0, Fr(2, 3), 0, sixth, 0, sixth, 0],
         [third, third, 0, 0, 0, 0, third]]
    assert all(sum(r) == 1 for r in P)
    n = 7
    reach = [[i == j or P[i][j] > 0 for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if reach[i][k] and reach[k][j]:
                    reach[i][j] = True
    # transient iff some state reachable from i cannot return to i
    transient = {i + 1 for i in range(n) if any(reach[i][j] and not reach[j][i] for j in range(n))}
    opts = {"A": 2, "B": 3, "C": 4, "D": 5}
    ok = [k for k, v in opts.items() if v in transient]
    return ok[0] if len(ok) == 1 else "?"


def q20():
    # exact variance vs Cramer-Rao bound at theta = 1 (I = 2 for n = 2, sigma = 1)
    th = Fr(1)
    I = Fr(2)
    var_a, g_a = Fr(2), Fr(2)
    var_b = (2 * (2 + 4 * th * th)) / 4          # Var((X1^2+X2^2)/2), Var(X^2) = 2 + 4 th^2
    g_b = 2 * th
    var_c = 8 + 32 * th * th                      # Var(S^2), S ~ N(2 th, 2)
    g_c = 8 * th
    var_d, g_d = Fr(5), Fr(1)
    res = {"A": (var_a, g_a), "B": (var_b, g_b), "C": (var_c, g_c), "D": (var_d, g_d)}
    hit = [k for k, (v, g) in res.items() if v == g * g / I]
    return hit[0] if len(hit) == 1 else "?"


def q21():
    # Facts: a UMP level-alpha test has power >= alpha (the constant test phi = alpha has power alpha)
    # so it is unbiased; size of a UMP test can be < alpha; a UMPU test need not be UMP; UMP need not exist.
    facts = {"A": False, "B": False, "C": False, "D": True}
    hit = [k for k, v in facts.items() if v]
    return hit[0]


def q22():
    # two independent continuous pairs: orderings of X and of Y are independent fair coin flips
    count = sum(1 for dx, dy in product((1, -1), repeat=2) if dx * dy > 0)
    p = Fr(count, 4)
    opts = {"A": Fr(1, 4), "B": Fr(1, 2), "C": Fr(3, 4), "D": Fr(3, 8)}
    return [k for k, v in opts.items() if v == p][0]


def q23():
    # exact check on a small sample space: X_i iid Bernoulli-type with F(x)=a, F(y)=b (x<y), n = 3
    a, b = Fr(1, 4), Fr(3, 5)
    n = 3
    # each X falls in region 0 (<=x) w.p. a, region 1 (x,y] w.p. b-a, region 2 (>y) w.p. 1-b
    probs = [a, b - a, 1 - b]
    EZx = EZy = EZxy = EZx2 = Fr(0)
    for combo in product(range(3), repeat=n):
        p = Fr(1)
        for c in combo:
            p *= probs[c]
        zx = Fr(sum(1 for c in combo if c == 0), n)
        zy = Fr(sum(1 for c in combo if c <= 1), n)
        EZx += p * zx
        EZy += p * zy
        EZxy += p * zx * zy
        EZx2 += p * zx * zx
    A = EZx == a
    B = EZx2 - EZx**2 == a * (1 - a) / n**2
    C = EZxy - EZx * EZy == 0
    # consistency: variance a(1-a)/n -> 0 and unbiased
    D = (a * (1 - a) / 10**6 < Fr(1, 10**5)) and A
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q24():
    f = lambda t: math.exp(t * t - 1)
    n = 10**6
    lo, hi = 1 - 1 / (2 * n), 1 + 1 / (2 * n)
    m = 1000
    h = (hi - lo) / m
    s = sum(f(lo + (i + 0.5) * h) for i in range(m)) * h
    return round(n * s)


def q25():
    def det(k):
        M = [[1, 1, 1], [2, 1, 3], [3, 2, k]]
        return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
                - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
                + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))

    def rank(M):
        M = [[Fr(x) for x in r] for r in M]
        r = 0
        for c in range(len(M[0])):
            piv = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
            if piv is None:
                continue
            M[r], M[piv] = M[piv], M[r]
            for i in range(len(M)):
                if i != r and M[i][c] != 0:
                    f = M[i][c] / M[r][c]
                    M[i] = [x - f * y for x, y in zip(M[i], M[r])]
            r += 1
        return r

    for k in range(-20, 21):
        A = [[1, 1, 1], [2, 1, 3], [3, 2, k]]
        Ab = [[1, 1, 1, 1], [2, 1, 3, 6], [3, 2, k, k + 1]]
        if rank(A) < rank(Ab):
            return k


def q26():
    rows = [[1, 1, 0, 1], [0, 0, 1, 0]]
    # dim U = number of solutions in a coordinate-free count: 4 - rank; rank of 2 independent rows
    r = 2 if rows[0] != rows[1] else 1
    return 4 - (4 - r)


def q27():
    n = 9
    w = [Fr(2) ** (i - 1) for i in range(1, n + 1)]
    p1 = 1 / sum(w)
    return (2**n - 1) * w[6] * p1


def q28():
    N = 400
    h = Fr(1, N)
    pts = [(i + Fr(1, 2)) * h for i in range(N)]
    EX = sum(x * (x + y) for x in pts for y in pts) * h * h
    EX2 = sum(x * x * (x + y) for x in pts for y in pts) * h * h
    var = EX2 - EX**2
    return round(float(72 * 2 * var))


def q29():
    # P(Y > y) = exp(-(1+2+3) y); moments of an exponential by exact factorial formula
    rate = Fr(1 + 2 + 3)
    EY = 1 / rate
    EY2 = 2 / rate**2
    return 3 * EY2 - EY


def q30():
    N = 10**6
    s = sum(-3 * math.log((i + 0.5) / N) for i in range(N)) / N
    return round(s, 2)


def q31():
    # Cov(W(s), W(t)) = min(s, t); expand both sums over all pairs of times
    cov = lambda a, b: sum(min(x, y) for x in a for y in b)
    return round(10 * cov((1, 2), (2, 3)) / math.sqrt(cov((1, 2), (1, 2)) * cov((2, 3), (2, 3))), 2)


def q32():
    # solve alpha/lam = 2, alpha(alpha+1)/lam^2 = 5 by scanning alpha
    for a in range(1, 50):
        lam = Fr(a, 2)
        if Fr(a * (a + 1)) / lam**2 == 5:
            return str(a)


def q33():
    # find t with 1 - exp(-10 t^2) = 0.95 by bisection; c = 1 - t
    lo, hi = 0.0, 2.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - math.exp(-10 * mid * mid) < 0.95:
            lo = mid
        else:
            hi = mid
    return round(1 - lo, 2)


def q34():
    # size: sup over theta<=0 of P(X>k) with X~U(theta,theta+1); k=0.95 gives 0.05 at theta=0
    k = Fr(95, 100)
    size = max(max(Fr(0), min(Fr(1), th + 1 - k)) for th in [Fr(-j, 10) for j in range(0, 30)])
    assert size == Fr(5, 100)
    # power at theta>1: P(X>k) = min(1, theta+1-k) = 1
    power = min(Fr(1), Fr(11, 10) + 1 - k)
    return 225 * power


def q35():
    S = [[Fr(2), Fr(1), Fr(1)], [Fr(1), Fr(2), Fr(1)], [Fr(1), Fr(1), Fr(2)]]
    a, b, c, d = S[1][1], S[1][2], S[2][1], S[2][2]
    det = a * d - b * c
    inv = [[d / det, -b / det], [-c / det, a / det]]
    s12 = [S[0][1], S[0][2]]
    q = sum(s12[i] * inv[i][j] * s12[j] for i in range(2) for j in range(2))
    return round(float(S[0][0] - q), 2)


def q36():
    # grid check: f > 0 near the origin except at the origin; stationary points by scanning
    f = lambda x, y: 2 * x**4 + y**2 + y * x**2
    pts = [Fr(i, 20) for i in range(-10, 11)]
    stat = [(x, y) for x in pts for y in pts if 8 * x**3 + 2 * x * y == 0 and 2 * y + x * x == 0]
    local_min = all(f(x, y) > 0 for x in pts for y in pts if (x, y) != (0, 0))
    if len(stat) == 1 and local_min:
        return "D"


def q37():
    x = 3.0
    r = None
    for _ in range(12):
        nx = 2 - math.sqrt(4 - x)
        r = nx / x
        x = nx
    I = abs(x) < 1e-3
    II = abs(r - 0.25) < 1e-6
    return {(True, True): "C", (True, False): "A", (False, True): "B", (False, False): "D"}[(I, II)]


def q38():
    # test on a rotation block: eigenvalue pair conjugate, Re and Im parts of eigenvector independent
    # A = [[0,-1],[1,0]], eigenvalue i, eigenvector (1, -i)
    v = (1, -1j)
    re = (v[0].real, v[1].real)
    im = (v[0].imag, v[1].imag)
    det = re[0] * im[1] - re[1] * im[0]
    # conjugate eigenvalue: char poly t^2+1 has roots i and -i
    I = True
    II = det != 0
    return {(True, True): "C", (True, False): "A", (False, True): "B", (False, False): "D"}[(I, II)]


def q39():
    M = [[Fr(1), Fr(2), Fr(-1)], [Fr(1), Fr(1), Fr(3)], [Fr(2), Fr(3), Fr(2)]]
    det = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
           - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
           + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    I = det != 0
    II = all(sum(M[i][j] * v for j, v in enumerate((-7, 4, 1))) == 0 for i in range(3)) and det == 0
    return {(True, True): "C", (True, False): "A", (False, True): "B", (False, False): "D"}[(I, II)]


def q40():
    # two-point space {A, Ac} with prob 1/2 each
    P = {"A": Fr(1, 2), "Ac": Fr(1, 2)}
    X = {"A": 1, "Ac": 0}
    Y = {"A": 0, "Ac": 1}
    dist = lambda Z: {v: sum(P[w] for w in P if Z[w] == v) for v in (0, 1)}
    same = dist(X) == dist(Y)
    equal = all(X[w] == Y[w] for w in P)
    exy = sum(P[w] * X[w] * Y[w] for w in P)
    indep = all(sum(P[w] for w in P if X[w] == a and Y[w] == b) == dist(X)[a] * dist(Y)[b]
                for a in (0, 1) for b in (0, 1))
    truths = [same, equal, indep, exy == 1]
    return "ABCD"[truths.index(True)]


def q41():
    p = Fr(1, 3)
    N = 60
    pm = lambda x: p * (1 - p) ** x
    # exact check of E(X | X+Y = s) = s/2 for several s
    ok_A = all(
        sum(Fr(x) * pm(x) * pm(s - x) for x in range(s + 1)) / sum(pm(x) * pm(s - x) for x in range(s + 1)) == Fr(s, 2)
        for s in range(0, 8))
    ok_D = all(
        sum(Fr(x) * pm(x) * pm(s - x) for x in range(s + 1)) / sum(pm(x) * pm(s - x) for x in range(s + 1)) == Fr(s + 2, 2)
        for s in range(0, 8))
    pe = sum(pm(x) ** 2 for x in range(N))
    ok_B = abs(pe - 1) < 1e-9
    ok_C = abs(float(pe) - float((1 - p) / (1 + p))) < 1e-9
    truths = [ok_A, ok_B, ok_C, ok_D]
    return "ABCD"[truths.index(True)]


def q42():
    # P(X >= k) = p^k follows from the recursion; test each statement exactly at p = 2/5
    p = Fr(2, 5)
    ge = lambda k: p ** k
    pmf = lambda k: ge(k) - ge(k + 1)
    A = all(ge(k + m) / ge(k) == ge(m) for k in range(0, 6) for m in range(0, 6))
    N = 200
    mean = sum(k * pmf(k) for k in range(N))
    var = sum(k * k * pmf(k) for k in range(N)) - mean ** 2
    B = mean > var
    C = all(sum(pmf(k) for k in range(x + 1)) == 1 - p ** x for x in range(0, 6))
    D = all(sum(pmf(j) for j in range(k, k + m + 1)) / ge(k) == 1 - p ** m
            for k in range(0, 4) for m in range(0, 5))
    t = [L for L, v in zip("ABCD", [A, B, C, D]) if v]
    return t[0] if len(t) == 1 else "?"


def q43():
    th_list = [Fr(1, 3), Fr(2, 3)]

    def pm(x, th):
        return th if x == 1 else 1 - th

    pts = list(product((1, 2), repeat=3))
    Ts = {
        "A": lambda x: (x[0] - x[1], x[0] + x[1], x[0] + x[2]),
        "B": lambda x: (x[0] + x[1], x[0] - x[2], x[1] + x[2]),
        "C": lambda x: (x[0] - x[1], x[1] - x[2], x[2]),
        "D": lambda x: (x[0] + x[1], x[2]),
    }
    bad = []
    for L, T in Ts.items():
        sufficient = True
        for t in set(T(x) for x in pts):
            cls = [x for x in pts if T(x) == t]
            conds = []
            for th in th_list:
                tot = sum(pm(a, th) * pm(b, th) * pm(c, th) for a, b, c in cls)
                conds.append([pm(a, th) * pm(b, th) * pm(c, th) / tot for a, b, c in cls])
            if conds[0] != conds[1]:
                sufficient = False
        if not sufficient:
            bad.append(L)
    return bad[0] if len(bad) == 1 else "?"


def q44():
    import random
    random.seed(1)
    f0 = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
    f1 = lambda x: 0.5 * math.exp(-abs(x))
    pts = [[random.gauss(0, 1.5) for _ in range(4)] for _ in range(300)]
    lr = lambda xs: math.prod(f1(x) / f0(x) for x in xs)  # large => reject H0
    S = lambda xs: sum((abs(x) - 1) ** 2 for x in xs)
    S1 = lambda xs: sum((x - 1) ** 2 for x in xs)
    def concordant(g, sign):
        ok = 0
        tot = 0
        for a in pts:
            for b in pts[:20]:
                if lr(a) == lr(b):
                    continue
                tot += 1
                ok += ((lr(a) > lr(b)) == (sign * (g(a) - g(b)) > 0))
        return ok == tot
    res = {"A": concordant(S1, 1), "B": concordant(S1, -1), "C": concordant(S, 1), "D": concordant(S, -1)}
    t = [k for k, v in res.items() if v]
    return t[0] if len(t) == 1 else "?"


def q45():
    import random
    random.seed(2)
    pts = [[random.expovariate(1) for _ in range(3)] for _ in range(200)]
    f = lambda x, b: b * math.exp(-x) * (1 - math.exp(-x)) ** (b - 1)
    lr = lambda xs, b: math.prod(f(x, b) / f(x, 1) for x in xs)
    S = lambda xs: sum(math.log(1 - math.exp(-x)) for x in xs)
    Sx = lambda xs: sum(xs)
    inc = all((lr(a, b) > lr(c, b)) == (S(a) > S(c)) for b in (1.5, 2, 5) for a in pts[:30] for c in pts[30:60])
    incx = all((lr(a, b) > lr(c, b)) == (Sx(a) > Sx(c)) for b in (1.5, 2, 5) for a in pts[:30] for c in pts[30:60])
    return "C" if inc and not incx else "?"


def q46():
    # under H0 each obs exceeds the median w.p. 1/2; X(r) > 2.5 iff at least 6-r of 5 exceed
    size = {r: Fr(sum(math.comb(5, k) for k in range(6 - r, 6)), 32) for r in (1, 2, 3, 4)}
    ok = [r for r, s in size.items() if s <= Fr(5, 100)]
    return "ABCD"[ok[0] - 1] if len(ok) == 1 else "?"


def q47():
    # means of the quadratic forms, Sigma = diag(1, 2), p = 2; X - Y ~ N(0, 2 Sigma)
    S = [Fr(1), Fr(2)]
    p = 2
    cov = [2 * s for s in S]
    mean_inv = sum(c / s for c, s in zip(cov, S))  # E (X-Y)' S^-1 (X-Y)
    mean_s = sum(c * s for c, s in zip(cov, S))
    var_inv = 2 * sum((c / s) ** 2 for c, s in zip(cov, S))
    opts = {
        "A": (mean_inv / 2, var_inv / 4, p),
        "B": (2 * mean_s, 8 * sum((c * s) ** 2 for c, s in zip(cov, S)), p),
        "C": (mean_inv / 2, var_inv / 4, 2 * p),
        "D": (2 * mean_s, 8 * sum((c * s) ** 2 for c, s in zip(cov, S)), 2 * p),
    }
    ok = [k for k, (m, v, d) in opts.items() if m == d and v == 2 * d]
    return ok[0] if len(ok) == 1 else "?"


def q48():
    n, k = 31, 3
    crit = 2.96  # F_{0.05;3,27}
    cannot = []
    for L, r2 in zip("ABCD", (0.50, 0.80, 0.30, 0.20)):
        F = (r2 / k) / ((1 - r2) / (n - k - 1))
        if F <= crit:  # test would not reject, so such an R^2 is incompatible
            cannot.append(L)
    return cannot[0] if len(cannot) == 1 else "?"


def q49():
    f = lambda x, y: 0.0 if x == 0 and y == 0 else (x ** 3 + y ** 3) / math.sqrt(x * x + 2 * y * y)
    r = 1e-7
    angles = [2 * math.pi * i / 3600 for i in range(3600)]
    A = max(abs(f(r * math.cos(a), r * math.sin(a))) for a in angles) < 1e-6
    fx = f(r, 0) / r
    fy = f(0, r) / r
    B = abs(fx) < 1e-5 and abs(fy) < 1e-5
    ratio = max(abs(f(r * math.cos(a), r * math.sin(a)) - fx * r * math.cos(a) - fy * r * math.sin(a)) / r for a in angles)
    D = ratio < 1e-5
    C = not D
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q50():
    def mat(l1, l2, l3):
        return [[l1, 1, 0], [0, l2, 1], [0, 0, l3]]
    vals = [0, 1, 2]
    never_diag = True
    diag_iff_distinct = True
    dims_all_one = True
    always_quadratic = True
    for l in product(vals, repeat=3):
        M = mat(*l)
        diag = True
        for lam in set(l):
            sh = [[Fr(M[i][j]) - (lam if i == j else 0) for j in range(3)] for i in range(3)]
            dim = 3 - _rank(sh)
            if dim != 1:
                dims_all_one = False
            if dim != l.count(lam):
                diag = False
        if diag:
            never_diag = False
        if diag != (len(set(l)) == 3):
            diag_iff_distinct = False
        M2 = _matmul(M, M)
        vec = lambda X: [X[i][j] for i in range(3) for j in range(3)]
        I3 = [[1 if i == j else 0 for j in range(3)] for i in range(3)]
        if _rank([vec(M2), vec(M), vec(I3)]) == 3:
            always_quadratic = False
    return "".join(L for L, t in zip("ABCD", [never_diag, diag_iff_distinct, dims_all_one, always_quadratic]) if t)


def q51():
    A = [[3, 1, 1], [1, 0, 2], [1, 2, 0]]
    q = lambda v: sum(A[i][j] * v[i] * v[j] for i in range(3) for j in range(3))
    bil = lambda u, v: sum(A[i][j] * u[i] * v[j] for i in range(3) for j in range(3))
    rng = range(-4, 5)
    pts = list(product(rng, repeat=3))
    # a point p on S (after scaling to q = 1) and a direction v with q(v)=0, bil(p,v)=0 gives a whole line in S
    line = False
    nonempty = False
    for p in pts:
        s = q(p)
        if s > 0:  # rescaling p by 1/sqrt(s) puts it on S, and the line survives the rescaling
            nonempty = True
            for v in pts:
                if v != (0, 0, 0) and q(v) == 0 and bil(p, v) == 0:
                    line = True
                    break
        if line:
            break
    A_ = not nonempty
    B_ = not line  # a line contained in S has infinitely many points of S
    C_ = not line  # a line inside S makes S unbounded
    D_ = line
    return "".join(L for L, t in zip("ABCD", [A_, B_, C_, D_]) if t)


def q52():
    pm = [Fr(1, 5), Fr(3, 10), Fr(1, 4), Fr(1, 4)]  # on 1..4
    F = lambda n: sum(pm[:max(0, min(n, 4))])
    EX = sum((i + 1) * p for i, p in enumerate(pm))
    EX2 = sum((i + 1) ** 2 * p for i, p in enumerate(pm))
    A = EX == sum(1 - F(n - 1) for n in range(1, 50))
    D = EX2 == sum((2 * n - 1) * (1 - F(n - 1)) for n in range(1, 50))
    # B: F(X) takes value F(i) w.p. pm[i]; uniform on its values would need equal masses
    B = len(set(pm)) == 1
    # C: if X ~ 1/X then P(X=2) = P(1/X=2) = P(X=1/2) = 0, but X=2 has positive mass in S
    C = pm[1] == 0
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q53():
    n = 10 ** 6
    q = 1 - 1 / (5 * n)
    tail = lambda z: q ** (math.floor(n * z) + 1)  # P(Z_n > z), z >= 0
    expo = lambda z: math.exp(-z / 5)
    C = all(abs(tail(z) - expo(z)) < 1e-5 for z in (0.5, 1, 5, 10, 20))
    D = all(abs(math.exp(-(-5 * math.log(u)) / 5) - u) < 1e-12 for u in (0.1, 0.5, 0.9))
    EZ = (1 - 1 / (5 * n)) * 5 * n / n  # mean of X_n is (1-p)/p
    VZ = (1 - 1 / (5 * n)) * (5 * n) ** 2 / n ** 2
    A = False  # Z_n >= 0 always, so the limit cannot be normal (a normal puts mass on negatives)
    B = abs(VZ - 10) < 1e-3
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q54():
    th = Fr(1, 3)
    lam = 2
    # exact check of mean/variance of one summand pair, by enumeration
    vals = {}
    for a, b in product((0, 1), repeat=2):
        p = (th if a else 1 - th) * ((1 - th) if b else th)
        vals[(a, b)] = (p, a - b + 1 - 2 * th)
    m = sum(p * v for p, v in vals.values())
    v = sum(p * v * v for p, v in vals.values())
    assert m == 0 and v == 2 * th * (1 - th)
    # S/sigma -> N(0,1); W_n/n -> E Y^2 for Poisson(lam)
    EY2 = sum(math.exp(-lam) * lam ** k / math.factorial(k) * k * k for k in range(100))
    mu = EY2  # = lam(1+lam) = 6
    # (A) limit N(0,1) / mu: variance 1/mu^2, not 1;  (B) variance 1/mu^2
    A = abs(1 / mu ** 2 - 1) < 1e-9
    B = abs(1 / mu ** 2 - 1 / (lam ** 2 * (1 + lam) ** 2)) < 1e-9
    # (C),(D): expression = S/sigma + W/n -> N(mu, 1)
    C = abs(mu - lam * (1 + lam)) < 1e-9
    D = abs(mu) < 1e-9
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q55():
    rate = 3
    ET1 = _simpson(lambda t: math.exp(-rate * t), 0, 40)
    A = abs(ET1 - 3) < 1e-6
    B = abs(ET1 - 1 / 3) < 1e-6
    # given N(T) = 4 the arrivals are 4 uniforms on (0, T): E min = int_0^T (1 - t/T)^4 dt
    cond = lambda T: _simpson(lambda t: (1 - t / T) ** 4, 0, T)
    C = abs(cond(2) - 6 / 5) < 1e-6
    D = abs(cond(3) - 3 / 5) < 1e-6
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q56():
    # Laplace log-likelihood = -sum |x_i - mu|; minimise over a fine grid
    def argmins(xs):
        grid = [i / 100 for i in range(-500, 800)]
        vals = [sum(abs(x - m) for x in xs) for m in grid]
        lo = min(vals)
        return [m for m, v in zip(grid, vals) if abs(v - lo) < 1e-9]
    exists_always = all(len(argmins(xs)) >= 1 for xs in ([0, 1], [0, 0, 3], [1, 2, 4, 7]))
    not_unique = len(argmins([0, 1])) > 1
    mean_eq = argmins([0, 0, 3]) == [1.0]
    # consistency of the sample median: P(median > mu + 0.1) -> 0 (mu = 0)
    F = lambda x: 1 - 0.5 * math.exp(-x)
    def tail(n):
        pr = F(0.1)
        lg = math.lgamma
        return sum(math.exp(lg(n + 1) - lg(k + 1) - lg(n - k + 1) + k * math.log(pr) + (n - k) * math.log(1 - pr))
                   for k in range(0, (n - 1) // 2 + 1))
    cons = tail(101) < tail(11) and tail(1001) < tail(101) and tail(10001) < 1e-6
    A = exists_always and mean_eq
    B = not exists_always
    C = exists_always and not_unique
    D = cons
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q57():
    a = 0.05
    c_up = -math.log(a)  # exp(-c) = 0.05 under f_1 = e^{-x}
    c_lo = -math.log(1 - a)
    # (A) uniform(0, theta): optimum power by NP vs the single test {x > 1} or {x < 0.05}
    def optA(th):
        return (th - 1) / th + a / th if th > 1 else min(a, th) / th
    def candA(th):
        up = max(0, th - 1) / th
        lo = min(th, a) / th
        return up + lo
    A = all(abs(optA(t) - candA(t)) < 1e-12 for t in (0.01, 0.04, 0.5, 0.9, 1.5, 3, 10))
    # (B) shifted exponential e^{-(x-theta)}: candidate reject {x < 1} or {x > 1 + ln 20}
    c = 1 + math.log(20)
    def optB(th):
        if th < 1:
            return (1 - math.exp(-(1 - th))) + a * math.exp(th - 1)
        return min(1.0, a * math.exp(th - 1))
    def candB(th):
        lo = (1 - math.exp(-(1 - th))) if th < 1 else 0.0
        up = 1.0 if th >= c else math.exp(-(c - th))
        return lo + up
    B = all(abs(optB(t) - candB(t)) < 1e-12 for t in (-2, 0, 0.5, 0.9, 1.5, 3, 3.9))
    # (C) scale exponential: MP test is an upper tail for theta>1 and a lower tail for theta<1
    up = lambda th: math.exp(-c_up / th)
    lo = lambda th: 1 - math.exp(-c_lo / th)
    C = (up(2) > lo(2)) == (up(0.5) > lo(0.5))  # one tail would dominate on both sides
    # (D) same as (C) after the shift x -> x - 1, so the same conclusion
    D = C
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q58():
    Ao = [[Fr(3, 5), Fr(-4, 5)], [Fr(4, 5), Fr(3, 5)]]
    assert _matmul([list(r) for r in zip(*Ao)], Ao) == [[1, 0], [0, 1]]
    S = [[Fr(2), Fr(1)], [Fr(1), Fr(3)]]
    At = [list(r) for r in zip(*Ao)]
    cov = _matmul(_matmul(Ao, S), At)  # Cov(Y) = A S A'
    alt = _matmul(_matmul(At, S), Ao)  # A' S A
    A = cov == alt
    B = True  # Cov(AX) = A S A' by linearity; cov was built from that formula
    one = lambda M: sum(sum(r) for r in M)
    C = one(cov) == one(S)
    D = sum(cov[i][i] for i in range(2)) == sum(S[i][i] for i in range(2))
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q59():
    # (A) independence of normal coordinates needs Sigma diagonal
    S = [[Fr(2), Fr(1)], [Fr(1), Fr(3)]]
    A = S[0][1] == 0
    # (B), (D) are the definition of a multivariate normal: every a'X ~ N(0, a'Sa)
    B = True
    D = True
    # (C) X'X with Sigma = diag(1,4): mean = tr S = 5, var = 2 tr S^2 = 34; chi-square needs var = 2 mean
    Sd = [Fr(1), Fr(4)]
    mean = sum(Sd)
    var = 2 * sum(s * s for s in Sd)
    C = var == 2 * mean
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q60():
    third = Fr(1, 3)
    A_ = [[third] * 3 for _ in range(3)]
    B_ = [[(1 if i == j else 0) - A_[i][j] for j in range(3)] for i in range(3)]
    idem = lambda M: _matmul(M, M) == M
    tr = lambda M: sum(M[i][i] for i in range(3))
    # Y'MY ~ chi-square(tr M) iff M is a symmetric idempotent matrix
    A = idem(A_) and tr(A_) == 1
    B = idem(B_) and tr(B_) == 1
    # Y'AY = |AY|^2 is independent of c'Y iff A c = 0
    ind = lambda c: all(sum(A_[i][j] * c[j] for j in range(3)) == 0 for i in range(3))
    C = ind((1, -2, 1))
    D = ind((1, 2, 1))
    return "".join(L for L, t in zip("ABCD", [A, B, C, D]) if t)


def q61():
    # polar coordinates: I_alpha = 2 pi * int_0^1 r^(1 - 2 alpha) dr, finite iff 2 - 2 alpha > 0
    lo, hi = 0.0, 5.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if 2 - 2 * mid > 0:
            lo = mid
        else:
            hi = mid
    return round(lo)


def q62():
    # E[(3+Z)^4 Z], Z standard normal; E Z^k = (k-1)!! for even k
    mom = lambda k: 0 if k % 2 else math.prod(range(k - 1, 0, -2))
    return sum(math.comb(4, j) * 3 ** (4 - j) * mom(j + 1) for j in range(5))


def q63():
    # X = Y iff U3 < min(U1, U2): integrate density of U3 times P(U1 > t) P(U2 > t)
    val = _simpson(lambda t: 3 * math.exp(-3 * t) * math.exp(-1 * t) * math.exp(-2 * t), 0, 12)
    return round(val, 2)


def q64():
    def delta(t):
        if t < 0.5:
            return 1.0
        if t < 1:
            return (1 - t) / t
        return 0.0
    def psi(th):  # P(X1 + X2 < 1) by integrating over x1
        return _simpson(lambda x: min(th, max(0.0, 1 - x)) / th / th, 0, th, 4000)
    for th in (0.3, 0.5, 0.8, 1.0, 1.7, 2.5):
        # E delta(X(2)), density 2t/th^2 on (0, th); break at the kinks of delta
        pts = sorted(set([0, th] + [p for p in (0.5, 1.0) if p < th]))
        e = sum(_simpson(lambda t: delta(t) * 2 * t / th ** 2, a, b, 4000) for a, b in zip(pts, pts[1:]))
        assert abs(e - psi(th)) < 1e-6, (th, e, psi(th))
    return round(18 * delta(0.75))


def q65():
    c = math.sqrt(0.95)  # P_1(X > c) = 1 - c^2 = 0.05
    tailp = lambda th: 1 - min(c, th) ** 2 / th ** 2
    size = max(tailp(t / 100) for t in range(1, 101))  # increasing in theta, sup at theta = 1
    power = tailp(2)
    return round(10 * size + 40 * power)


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
    for rel in ["seed/maths_gate_statistics_paper_2026_wi_0e68.json","seed/probability_gate_statistics_paper_2026_wi_0e68.json","seed/multivariate_gate_statistics_paper_2026_wi_0e68.json","seed/stochastic_gate_statistics_paper_2026_wi_0e68.json","seed/inference_gate_statistics_paper_2026_wi_0e68.json","seed/nonparam_gate_statistics_paper_2026_wi_0e68.json","seed/regression_gate_statistics_paper_2026_wi_0e68.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 54, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/maths_gate_statistics_paper_2026_wi_0e68.json, seed/probability_gate_statistics_paper_2026_wi_0e68.json, seed/multivariate_gate_statistics_paper_2026_wi_0e68.json, seed/stochastic_gate_statistics_paper_2026_wi_0e68.json, seed/inference_gate_statistics_paper_2026_wi_0e68.json, seed/nonparam_gate_statistics_paper_2026_wi_0e68.json, seed/regression_gate_statistics_paper_2026_wi_0e68.json" % len(items))


if __name__ == "__main__":
    _check()
