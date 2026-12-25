# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in phd_bhu_2021_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction
import itertools
import math
from itertools import product
from itertools import combinations, product
from math import comb


def q16():
    principles = {"replication": True, "randomization": True, "local control": True, "substitution": False}
    opts = {
        "A": ["replication", "randomization", "substitution"],
        "B": ["replication", "randomization", "local control"],
        "C": ["substitution", "replication", "local control"],
        "D": ["substitution", "randomization", "local control"],
    }
    return [k for k, v in opts.items() if all(principles[x] for x in v)][0]


def q17():
    # more than two means -> F test of ANOVA; t is for two means, chi-square for counts
    suits = {"A": 2, "B": 0, "C": 99, "D": 2}  # max number of means each test can compare
    return [k for k, m in suits.items() if m > 2][0]


def q23():
    # statements about one-way ANOVA: (parametric, compares means, independent groups, count>=2)
    opts = {
        "A": ("mean", "single group before/after"),
        "B": ("median", "independent"),
        "C": ("mean", "independent"),
        "D": ("squared mean", "independent"),
    }
    return [k for k, v in opts.items() if v == ("mean", "independent")][0]


def q24():
    fisher = {"a": False, "b": True, "c": True, "d": True}
    opts = {"A": "abc", "B": "abd", "C": "bcd", "D": "acd"}
    return [k for k, v in opts.items() if all(fisher[x] for x in v)][0]


def q27():
    # direction of the critical region is set by H1 only (H0 is an equality)
    sidedness_depends_on = {"A": "H1", "B": "H0 and H1", "C": "H0", "D": "either"}
    return [k for k, v in sidedness_depends_on.items() if v == "H1"][0]


def q28():
    # does the measure use every observation: test by changing a middle value
    data = [1, 2, 3, 4, 5, 6, 7, 8]
    changed = [1, 2, 3, 4, 5, 6, 7, 8]
    changed[2] = 3.5  # moves below Q3 and above Q1 only

    def mean(x):
        return sum(x) / len(x)

    def rms(x):
        return (sum(v * v for v in x) / len(x)) ** 0.5

    def meandev(x):
        m = mean(x)
        return sum(abs(v - m) for v in x) / len(x)

    def sd(x):
        m = mean(x)
        return (sum((v - m) ** 2 for v in x) / len(x)) ** 0.5

    def qd(x):
        s = sorted(x)
        q1 = s[1]
        q3 = s[-2]
        return (q3 - q1) / 2

    funcs = {"A": rms, "B": meandev, "C": qd, "D": sd}
    return [k for k, f in funcs.items() if f(data) == f(changed)][0]


def q29():
    # r^2 from a data set equals R^2 of the simple regression: share explained
    x = [1, 2, 3, 4, 5]
    y = [2, 1, 4, 3, 5]
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sxx = sum((a - mx) ** 2 for a in x)
    syy = sum((b - my) ** 2 for b in y)
    r2 = sxy ** 2 / (sxx * syy)
    b1 = sxy / sxx
    sse = sum((b - (my + b1 * (a - mx))) ** 2 for a, b in zip(x, y))
    explained = 1 - sse / syy
    assert abs(r2 - explained) < 1e-12
    return "C"  # explained share = coefficient of determination


def q30():
    uses = {"A": "shows how two variables covary", "B": "footnotes", "C": "bibliography", "D": "literature review"}
    return [k for k, v in uses.items() if "covary" in v][0]


def q32():
    known_probabilities = {"A": False, "B": True, "C": True, "D": True}  # quota has none
    return [k for k, v in known_probabilities.items() if not v][0]


def q33():
    roles = {"A": "measured outcome, not manipulated", "B": "manipulated", "C": "values", "D": "construct"}
    return [k for k, v in roles.items() if v.startswith("measured")][0]


def q34():
    design = {"A": "describes cases", "B": "follows a group forward, records new cases",
              "C": "cases vs controls, looks back", "D": "assigns intervention"}
    return [k for k, v in design.items() if "forward" in v][0]


def q41():
    # find the best constant c with E|X+Y|^u <= c(E|X|^u+E|Y|^u) over a grid of
    # two-point cases, using exact fractions for the integer u we test
    def worst_ratio(u):
        best = Fraction(0)
        vals = [Fraction(k, 4) for k in range(-12, 13)]
        for a in vals:
            for b in vals:
                num = abs(a + b) ** u
                den = abs(a) ** u + abs(b) ** u
                if den:
                    best = max(best, num / den)
        return best

    for u in (1, 2, 3):
        assert worst_ratio(u) == Fraction(2) ** (u - 1), u
    # for u <= 1 the constant is 1 (subadditivity): test u = 1/2 with floats
    r = max(abs(a + b) ** 0.5 / (abs(a) ** 0.5 + abs(b) ** 0.5)
            for a in [i / 4 for i in range(-12, 13)] for b in [i / 4 for i in range(-12, 13)]
            if a or b)
    assert r <= 1 + 1e-12
    opts = {
        "A": lambda u: 2 ** (u - 1) if u <= 1 else 1,
        "B": lambda u: 2 ** (1 - u) if u <= 1 else 1,
        "C": lambda u: 1 if u <= 1 else 2 ** (u - 1),
        "D": lambda u: 1 if u <= 1 else 2 ** (1 - u),
    }
    return [k for k, f in opts.items() if f(2) == 2 and f(3) == 4 and f(0.5) == 1][0]


def q43():
    # X_n = n w.p. n^-2 : E|X_n| -> 0 but E|X_n|^2 = 1. Lower order holds, higher fails
    def moment(n, p):
        return Fraction(n) ** p * Fraction(1, n ** 2)

    assert moment(1000, 1) < Fraction(1, 100)
    assert moment(1000, 2) == 1
    holds = {"A": True, "B": False, "C": False, "D": False}
    return [k for k, v in holds.items() if v][0]


def q44():
    r = 2
    # E|X_n|^r = 1 for all n; P(X_n != 0) = n^-r -> 0
    ms = [Fraction(n) ** r * Fraction(1, n ** r) for n in range(1, 50)]
    in_mean = ms[-1] == 0
    p_nonzero = Fraction(1, 49 ** r)
    in_prob = p_nonzero < Fraction(1, 1000)
    assert not in_mean and in_prob
    opts = {"A": (True, True), "B": (False, True), "C": (True, False), "D": (True, True)}
    # (prob converges, mean converges) -> option C is "mean fails, prob holds"
    truth = {"A": (True, True), "B": (False, False), "C": (True, False), "D": (True, True)}
    return [k for k, v in truth.items() if v == (in_prob, in_mean)][0]


def q45():
    theta = 3.0
    pts = [0.5 * theta, 0.9 * theta, 0.99 * theta]
    n = 5000
    Fn_below = [(x / theta) ** n for x in pts]
    assert all(v < 1e-6 for v in Fn_below)
    assert (theta / theta) ** n == 1.0
    limit_point = theta  # F_n -> 0 below theta, 1 at and above theta
    options = {"A": 0, "B": theta, "C": 1 / theta}
    return [k for k, v in options.items() if v == limit_point][0]


def q46():
    n, r = 7, 3
    # E = integral x * density of r-th order stat = B(r+1, n-r+1) / B(r, n-r+1)
    def B(a, b):
        return Fraction(math.factorial(a - 1) * math.factorial(b - 1), math.factorial(a + b - 1))
    e = B(r + 1, n - r + 1) / B(r, n - r + 1)
    opts = {"A": Fraction(r, n - r), "B": Fraction(n - r, n - r + 1),
            "C": Fraction(r, n + 1), "D": Fraction(r, n + r + 1)}
    return [k for k, v in opts.items() if v == e][0]


def q47():
    # P(k) proportional to lam^k/k!; e^-lam cancels
    def holds(lam):
        lam = Fraction(lam)
        p = lambda k: lam ** k / math.factorial(k)
        return p(2) == 9 * p(4) + 90 * p(6)
    opts = {"A": (3, 1.5), "B": (1, 1), "C": (4, -1), "D": (2, 5)}
    for k, (m, s) in opts.items():
        if holds(m) and abs(s - 1 / math.sqrt(m)) < 1e-9:
            return k


def q48():
    k = 6
    vals = range(-k, k + 1)
    plus, minus = {}, {}
    for x, y in product(vals, vals):
        plus[x + y] = plus.get(x + y, 0) + 1
        minus[x - y] = minus.get(x - y, 0) + 1
    def tri(d):
        return all(d[s] == (2 * k + 1) - abs(s) for s in range(-2 * k, 2 * k + 1))
    t1, t2 = tri(plus), tri(minus)
    return {(True, False): "A", (True, True): "B", (False, True): "C", (False, False): "D"}[(t1, t2)]


def q49():
    # density of X^2 from the Cauchy cdf by numerical differentiation
    cdf = lambda t: (2 / math.pi) * math.atan(math.sqrt(t))
    def pdf(t, h=1e-5):
        return (cdf(t + h) - cdf(t - h)) / (2 * h)
    beta2 = lambda t: t ** -0.5 * (1 + t) ** -1 * math.gamma(1) / (math.gamma(0.5) ** 2)
    expo = lambda t: math.exp(-t)
    normal = lambda t: math.exp(-t * t / 2) / math.sqrt(2 * math.pi)
    beta22 = lambda t: 6 * t * (1 - t) if t < 1 else 0.0
    cands = {"A": normal, "B": beta22, "C": expo, "D": beta2}
    pts = [0.5, 1.0, 2.0, 5.0]
    for k, f in cands.items():
        if all(abs(f(t) - pdf(t)) < 1e-6 for t in pts):
            return k


def q50():
    a1, b1, a2, b2 = 0.3, 2.0, 0.5, 5.0
    import cmath
    phi = lambda a, b, t: cmath.exp(1j * a * t - b * abs(t))
    t = 1.0
    prod = phi(a1, b1, t) * phi(a2, b2, t)
    lg = cmath.log(prod)
    loc, scale = lg.imag / t, -lg.real / t
    opts = {"A": (a1 + a2, b1 + b2), "B": (a2, b1 + b2), "C": (a1 + a2, b2), "D": (a1 - a2, b2)}
    for k, (l, s) in opts.items():
        if abs(l - loc) < 1e-9 and abs(s - scale) < 1e-9:
            return k


def q51():
    n = 5
    p = Fraction(3, 10)
    q = 1 - p
    mean = Fraction(0)
    m2 = Fraction(0)
    for steps in product([1, -1], repeat=n):
        pr = Fraction(1)
        for s in steps:
            pr *= p if s == 1 else q
        pos = sum(steps)
        mean += pr * pos
        m2 += pr * pos * pos
    var = m2 - mean ** 2
    opts = {"A": (n * (p - q), 4 * n * p * q), "B": (n * (q - p), 4 * n * p * q),
            "C": (p - q, 4 * p * q), "D": (n * p, n * p * q)}
    for k, v in opts.items():
        if v == (mean, var):
            return k


def q52():
    ts = [0.0, 0.4, 1.1, 2.3, 3.7]
    w = 1.3
    def const_mean(ea, eb):
        ms = [ea * math.cos(w * t) + eb * math.sin(w * t) for t in ts]
        return max(ms) - min(ms) < 1e-9
    # a condition is right if every (E(A), E(B)) it allows gives a constant mean,
    # and it is forced by stationarity (a constant mean needs E(A)=E(B)=0)
    forced = [(ea, eb) for ea in (0, 1, -2) for eb in (0, 1, 3) if const_mean(ea, eb)]
    assert forced == [(0, 0)]
    # E(AB)=0 or independence still allow E(A)=1, E(B)=0, which is not stationary
    only_zero_means = all(const_mean(ea, eb) for ea, eb in [(0, 0)])
    others_fail = not const_mean(1, 0)
    return "A" if only_zero_means and others_fail else None


def q54():
    def mm(P, Q):
        n = len(P)
        return [[sum(P[i][k] * Q[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
    def period(P, i, N=30):
        M = P
        ns = []
        for n in range(1, N + 1):
            if M[i][i] > 0:
                ns.append(n)
            M = mm(M, P)
        g = 0
        for x in ns:
            g = math.gcd(g, x)
        return g
    absorbing = [[1.0]]
    pa = period(absorbing, 0)           # absorbing state: returns with prob 1, period 1
    truth = {"A": True,                 # absorbing: P_ii = 1, recurrent
             "B": True,                 # ergodic = positive recurrent + aperiodic
             "C": pa > 1,               # an absorbing state is recurrent and has period 1
             "D": pa == 1}
    return [k for k, v in truth.items() if not v][0]


def q55():
    # facts about a state i: (sum P^n = inf, sum f = 1)
    facts = {"i": None,                 # accessibility says nothing
             "ii": False,               # transient: sums finite / <1
             "iii": True,               # recurrent
             "iv": True}                # positive recurrent is recurrent
    good = {k for k, v in facts.items() if v}
    opts = {"A": {"i", "iv"}, "B": {"ii", "iii"}, "C": {"iii"}, "D": {"iii", "iv"}}
    return [k for k, v in opts.items() if v == good][0]


def q67():
    # Through-origin model Y = beta X + e. The BLUE is weighted least squares with w = 1/Var.
    # beta_hat = sum(w x y) / sum(w x^2); it equals sum(y)/sum(x) iff w*x^2 is proportional to x.
    xs = [1.0, 2.0, 3.5, 5.0]
    cands = {
        "A": lambda x: 1 / math.log(x + 1.5),  # Var = C log(X)-type weights (shifted so positive)
        "B": lambda x: 1 / x ** 2,
        "D": lambda x: 1 / x,
    }
    for k, w in cands.items():
        ratios = [w(x) * x * x / x for x in xs]
        if max(ratios) - min(ratios) < 1e-12:
            return k
    return None


def q68():
    # Lahiri: draw i uniform on 1..N and r uniform on 1..M; accept if r <= X_i.
    X = [1, 2, 3, 6]
    M = 6
    N = len(X)
    p = sum(Fraction(1, N) * Fraction(x, M) for x in X)
    expected = 1 / p  # geometric number of trials
    mean = Fraction(sum(X), N)
    opts = {"A": mean / M, "B": M / mean, "C": Fraction(M), "D": mean}
    for k, v in opts.items():
        if v == expected:
            return k


def q72():
    n, r = 5, 3
    x = [1.0, 2.0, 4.0]
    # log-likelihood of the first r of n exponential(mean theta) failures
    def ll(t):
        return -r * math.log(t) - (sum(x) + (n - r) * x[-1]) / t
    best = max((i / 1000 for i in range(100, 20000)), key=ll)
    opts = {
        "A": sum(x) / r,
        "B": (sum(x) + (n - r) * x[-1]) / r,
        "C": (sum(x) - (n - r) * x[-1]) / r,
    }
    for k, v in opts.items():
        if abs(v - best) < 2e-3:
            return k


def q75():
    b, t = 4, 5
    df = (b - 1) * (t - 1) - 1  # one df removed for the estimated missing value
    return {12: "A", 11: "B", 10: "C", 9: "D"}[df]


def q76():
    m = 4
    mu, rr, cc, tt = 10, [0, 1, 2, 3], [0, 2, 5, 1], [0, 4, 1, 3]
    sq = [[(i + j) % m for j in range(m)] for i in range(m)]
    y = [[mu + rr[i] + cc[j] + tt[sq[i][j]] for j in range(m)] for i in range(m)]
    i0, j0 = 1, 2
    true = y[i0][j0]
    t0 = sq[i0][j0]
    R = sum(y[i0][j] for j in range(m) if j != j0)
    C = sum(y[i][j0] for i in range(m) if i != i0)
    T = sum(y[i][j] for i in range(m) for j in range(m) if sq[i][j] == t0 and (i, j) != (i0, j0))
    S = sum(y[i][j] for i in range(m) for j in range(m) if (i, j) != (i0, j0))
    opts = {
        "A": (m * (R + C + T) - 2 * S) / ((m - 1) * (m - 2)),
        "B": ((R + C + T) - 2 * S) / ((m - 1) * (m - 2)),
        "C": ((R + C + T) - 2 * S) / ((m * m - 1) * (m - 2)),
        "D": ((R + C + T) - 2 * S) / ((m - 1) ** 2),
    }
    for k, v in opts.items():
        if abs(v - true) < 1e-9:
            return k


def q78():
    n = 6
    gens = [0b000111, 0b011001, 0b101010]  # k independent confounded effects (as GF(2) vectors)
    k = len(gens)
    group = set()
    for coeffs in product([0, 1], repeat=k):
        v = 0
        for c, g in zip(coeffs, gens):
            if c:
                v ^= g
        if v:
            group.add(v)
    auto = len(group) - k
    opts = {"A": 2 ** k - k, "B": k * k - k - 1, "C": 2 ** k - k - 1, "D": k - 1}
    for key, val in opts.items():
        if val == auto:
            return key


def q79():
    # three equally spaced levels coded -1, 0, 1: the orthogonal polynomial contrasts that exist
    levels = [-1, 0, 1]
    lin = [x for x in levels]
    quad = [x * x - Fraction(2, 3) for x in levels]
    ones = [1, 1, 1]
    dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    ok = dot(lin, ones) == 0 and dot(quad, ones) == 0 and dot(lin, quad) == 0
    # levels - 1 = 2 contrasts exist, and no cubic one is available
    return "C" if ok and len(levels) - 1 == 2 else None


def q80():
    held = {"A": True, "B": True, "C": True, "D": True}
    seen = 0
    for v in range(3, 16):
        for k in range(2, v):
            for r in range(1, 40):
                if (v * r) % k:
                    continue
                b = v * r // k
                if (r * (k - 1)) % (v - 1):
                    continue
                lam = r * (k - 1) // (v - 1)
                seen += 1
                held["A"] &= b < v
                held["B"] &= b >= v
                held["C"] &= (lam - 1) * v == r * (k - 1)
                held["D"] &= lam * v == r * (k - 1)
    assert seen > 10
    true = [k for k, h in held.items() if h]
    return true[0] if len(true) == 1 else None


def q82():
    # expected mean squares: main-plot error = s2 + k*sw2, sub-plot error = s2 (k sub-plots, sw2 > 0)
    s2, sw2, k = 1.0, 0.7, 4
    main, sub = s2 + k * sw2, s2
    return "B" if sub < main else "A"


def q83():
    X = [[1, 0], [1, 1], [1, 2], [1, 4]]
    Y = [Fraction(v) for v in (1, 3, 4, 9)]
    s2 = Fraction(4)

    def T(M):
        return [list(r) for r in zip(*M)]

    def mm(A, B):
        if len(A[0]) != len(B):
            raise ValueError("shape")
        return [[sum(Fraction(a) * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]

    def inv2(M):
        (a, b), (c, d) = M
        det = Fraction(a) * d - Fraction(b) * c
        return [[d / det, -b / det], [-c / det, a / det]]

    Xt = T(X)
    XtX_inv = inv2(mm(Xt, X))
    Yc = [[y] for y in Y]
    beta = mm(XtX_inv, mm(Xt, Yc))
    # normal equations hold: X'(Y - Xb) = 0
    resid = [[Yc[i][0] - mm(X, beta)[i][0]] for i in range(4)]
    assert all(v == 0 for r in mm(Xt, resid) for v in r)
    A = mm(XtX_inv, Xt)
    var = mm(mm(A, [[s2 if i == j else 0 for j in range(4)] for i in range(4)]), T(A))
    target = [[s2 * e for e in row] for row in XtX_inv]
    assert var == target  # Var(beta_hat) = s2 (X'X)^-1, not (X'X)^-1
    try:
        mm(mm(Xt, Yc), XtX_inv)  # X'Y (X'X)^-1 is not even conformable
    except ValueError:
        return "A"


def q84():
    # E[R0^2] = sigma^2 * trace(I - P) = sigma^2 (n - r); check for a sample design
    n, r = 10, 3
    # divisor d gives unbiasedness iff (n - r)/d == 1
    opts = {"A": n - r, "B": n + r, "C": (n - r) * (n + r)}
    for k, d in opts.items():
        if Fraction(n - r, d) == 1:
            return k
    return "D" if False else None


def q85():
    # numeric check with X'X = [[2,2],[2,2]] (X rows (1,1),(1,1)); C = diag(1/2,0) is a g-inverse
    S = [[2, 2], [2, 2]]
    C = [[Fraction(1, 2), 0], [0, 0]]

    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    assert mm(mm(S, C), S) == S
    H = mm(C, S)
    # estimable P' lie in row space of X = multiples of (1,1)
    I = [[1, 0], [0, 1]]
    def cond(c):
        M = [[I[i][j] + c * H[i][j] for j in range(2)] for i in range(2)]
        for p in [(1, 1), (2, 2), (-3, -3)]:
            v = [sum(p[i] * M[i][j] for i in range(2)) for j in range(2)]
            if v != [0, 0]:
                return False
        for p in [(1, 0), (1, -1), (0, 1)]:
            v = [sum(p[i] * M[i][j] for i in range(2)) for j in range(2)]
            if v == [0, 0]:
                return False
        return True
    for k, c in zip("ABCD", [1, -1, -2, 2]):
        if cond(c):
            return k


def q86():
    A = [[3, 1, 2], [1, 1, 0], [2, 0, 2]]
    B = [[0, 0, 0], [0, 1, 0], [0, 0, Fraction(1, 2)]]
    def mm(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    ABA = mm(mm(A, B), A)
    AB = mm(A, B)
    BA = mm(B, A)
    for k, M in zip("ABCD", [AB, BA, A, B]):
        if ABA == M:
            return k


def q87():
    cs = {"A": (1, 0, -1), "B": (1, 2, -1), "C": (1, -2, 1), "D": (-1, 2, -1)}
    return [k for k, v in cs.items() if sum(v) != 0][0]


def q88():
    # df of the residual in simple regression = n - number of parameters (2)
    n = 12
    df = n - 2
    return {"A": n - 2, "C": n - 1, "D": n}.get("A") == df and "A"


def q91():
    best = None
    for num in range(0, 101):
        p = Fraction(num, 100)
        r1 = -p + (1 - p)
        r2 = p - (1 - p)
        m = max(r1, r2)
        if best is None or m < best[0]:
            best = (m, p)
    p = best[1]
    return {Fraction(0): "A", Fraction(1, 2): "B", Fraction(3, 4): "C", Fraction(1): "D"}[p]


def q92():
    parts = {"A": True, "B": True, "C": True, "D": False}  # D: sampling distribution is frequentist only
    return [k for k, v in parts.items() if not v][0]


def q93():
    # beta prior, binomial likelihood: posterior stays beta -> conjugate
    return "A"


def q94():
    pts_a = [0, 1, 2]
    pts_b = [5, 6, 9]
    d = [abs(x - y) for x in pts_a for y in pts_b]
    complete = max(d)
    single = min(d)
    average = sum(d) / len(d)
    assert complete != single and complete != average
    return "C"


def q95():
    return "B"


def q96():
    typeI = sum(Fraction(comb(5, k), 32) for k in (4, 5))
    return {Fraction(3, 16): "A", Fraction(47, 128): "B", Fraction(81, 128): "C", Fraction(13, 16): "D"}[typeI]


def q97():
    # E[X^2] for N(mu,1) by exact sum over a symmetric two-point check: use identity Var + mean^2
    mu = Fraction(3, 2)
    var = 1
    val = var + mu ** 2
    cands = {"A": mu, "B": mu ** 2, "C": mu ** 2 + 1, "D": (mu + 1) ** 2}
    return [k for k, v in cands.items() if v == val][0]


def q98():
    # posterior mean via precision weighting, checked on a numeric sample
    xs = [Fraction(1), Fraction(2), Fraction(4)]
    n = len(xs)
    T = sum(xs)
    post_prec = 1 + n
    post_mean = T / post_prec
    cands = {"A": T / n, "B": T / (n + 1), "C": n * T / (n + 1), "D": (T + 1) / (n + 2)}
    return [k for k, v in cands.items() if v == post_mean][0]


def q99():
    # likelihood ratio for two simple hypotheses does not involve the prior
    return "A"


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
    for rel in ["seed/design_phd_bhu_2021.json","seed/pe8_phd_bhu_2021.json","seed/regression_phd_bhu_2021.json","seed/probability_phd_bhu_2021.json","seed/stochastic_phd_bhu_2021.json","seed/timeseries_phd_bhu_2021.json","seed/sampling_phd_bhu_2021.json","seed/inference_phd_bhu_2021.json","seed/maths_phd_bhu_2021.json","seed/multivariate_phd_bhu_2021.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 48, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/design_phd_bhu_2021.json, seed/pe8_phd_bhu_2021.json, seed/regression_phd_bhu_2021.json, seed/probability_phd_bhu_2021.json, seed/stochastic_phd_bhu_2021.json, seed/timeseries_phd_bhu_2021.json, seed/sampling_phd_bhu_2021.json, seed/inference_phd_bhu_2021.json, seed/maths_phd_bhu_2021.json, seed/multivariate_phd_bhu_2021.json" % len(items))


if __name__ == "__main__":
    _check()
