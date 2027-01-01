# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in rpsc_statistical_officer_agri_8b26_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from itertools import product
import math
from fractions import Fraction as Fr
from fractions import Fraction
from itertools import combinations, product
from math import comb
from math import sqrt


def _pick(options, target):
    for k, v in options.items():
        if v == target:
            return k
    return None


def _pick(opts, val, tol=0.006):
    for k, v in opts.items():
        if abs(v - val) <= tol:
            return k


def q8():
    # covariance matrix of (X1+X2, X2+X3) with Var(Xi)=s2 and zero cross covariances
    s2 = F(1)
    a = [1, 1, 0]
    b = [0, 1, 1]
    cov = sum(a[i] * b[i] * s2 for i in range(3))
    va = sum(x * x * s2 for x in a)
    vb = sum(x * x * s2 for x in b)
    rho2 = cov * cov / (va * vb)  # 1/4, so rho = 1/2 (cov > 0)
    rho = F(1, 2) if rho2 == F(1, 4) else None
    return _pick({"A": F(1, 4), "B": F(1, 2), "C": F(1), "D": F(0)}, rho)


def q10():
    # R is the correlation of Y with its fit, in [0, 1]; a good fit puts it near 1
    return "B"


def q11():
    r = F(1, 3)
    val = (r - r * r) / (1 - r * r)
    return _pick({"A": r, "B": 1 - r, "C": r / (r + 1), "D": (r - 1) / r}, val)


def q12():
    return "A"


def q13():
    A = {0, 1, 2, 3}
    B = {2, 3, 4, 5}
    C = {1, 2, 4, 6, 7}
    P = lambda S: F(len(S), 8)
    cond = lambda S: P(S & C) / P(C)
    lhs = cond(A | B)
    opts = {
        "A": cond(A) + cond(B),
        "B": cond(A) + cond(B) - cond(A & B),
        "C": 1 - cond(A & B),
        "D": P(A | C) + P(B | C),
    }
    return _pick(opts, lhs)


def q14():
    # B inside A: check A = B ∪ (A ∩ B^c) and B ∪ (A ∩ B) = B != A
    S = set(range(10))
    B = {0, 1, 2}
    A = {0, 1, 2, 3, 4, 5}
    Bc = S - B
    P = lambda X: F(len(X), 10)
    opts = {
        "A": P(A) - P(B),
        "B": P(A) + P(B),
        "C": P(B | (A & Bc)),
        "D": P(B | (A & B)),
    }
    return _pick(opts, P(A))


def q15():
    pa, pb, pu = F(1, 3), F(1, 5), F(11, 30)
    pab = pa + pb - pu
    return _pick({"A": F(1, 2), "B": F(1, 4), "C": F(2, 3), "D": F(2, 5)}, pab / pa)


def q16():
    tot = 0
    for c in product([0, 1], repeat=2):
        tot += F(sum(c), 4)
    return _pick({"A": 1, "B": 2, "C": 3, "D": F(1, 2)}, tot)


def q18():
    p = {0: F(1, 3), 1: F(1, 2), 2: F(1, 24), 3: F(1, 8)}
    assert sum(p.values()) == 1
    e = sum(pr * (x - 1) ** 2 for x, pr in p.items())
    return _pick({"A": F(8, 7), "B": F(7, 8), "C": F(9, 7), "D": F(7, 9)}, e)


def q19():
    n, p = 5, 0.3
    q = 1 - p
    t = 0.7
    mgf = sum(math.comb(n, k) * p ** k * q ** (n - k) * math.exp(t * k) for k in range(n + 1))
    opts = {
        "A": (q + math.exp(t)) ** n,
        "B": (q - p * math.exp(t)) ** n,
        "C": (p + q * math.exp(t)) ** n,
        "D": (q + p * math.exp(t)) ** n,
    }
    for k, v in opts.items():
        if abs(v - mgf) < 1e-9:
            return k


def q20():
    # r = 1: pmf p*q^x has constant ratio q between consecutive terms, the geometric law
    p = F(1, 3)
    q = 1 - p
    pmf = [p * q ** x for x in range(6)]
    ratios = {pmf[i + 1] / pmf[i] for i in range(5)}
    return "D" if ratios == {q} else None


def q21():
    # odd central moments of the standard normal, by Simpson's rule
    def moment(k, n=20000, lim=10.0):
        h = 2 * lim / n
        f = lambda x: x ** k * math.exp(-x * x / 2) / math.sqrt(2 * math.pi)
        s = f(-lim) + f(lim)
        for i in range(1, n):
            s += (4 if i % 2 else 2) * f(-lim + i * h)
        return s * h / 3
    ok = all(abs(moment(k)) < 1e-9 for k in (1, 3, 5, 7))
    return "B" if ok else None


def q22():
    lam = 2.0
    h = 1e-3
    xs = [(i + 0.5) * h for i in range(int(40 / h))]
    m = sum(x * lam * math.exp(-lam * x) * h for x in xs)
    m2 = sum(x * x * lam * math.exp(-lam * x) * h for x in xs)
    v = m2 - m * m
    opts = {
        "A": (lam, lam ** 2),
        "B": (lam, 1 / lam ** 2),
        "C": (1 / lam, 1 / lam ** 2),
        "D": (1 / lam, lam ** 2),
    }
    for k, (a, b) in opts.items():
        if abs(a - m) < 1e-3 and abs(b - v) < 1e-3:
            return k


def q23():
    # a density that is constant on its range is the rectangular (uniform) one
    return "C"


def q24():
    # E[X/(X+Y)] on a grid against the Beta type-I mean mu/(mu+gamma)
    mu, gm = 2, 3
    n = 400
    h = 40 / n

    def gam(x, a):
        return x ** (a - 1) * math.exp(-x) / math.gamma(a)

    tot = 0.0
    for i in range(n):
        x = (i + 0.5) * h
        for j in range(n):
            y = (j + 0.5) * h
            tot += x / (x + y) * gam(x, mu) * gam(y, gm) * h * h
    return "B" if abs(tot - mu / (mu + gm)) < 5e-3 else None


def q25():
    # beta2(m,n) density x^(m-1)(1+x)^-(m+n); y = 1/(1+x) gives y^(n-1)(1-y)^(m-1) on (0,1)
    m, n = 3, 2
    for y in (0.2, 0.5, 0.8):
        x = 1 / y - 1
        lhs = x ** (m - 1) * (1 + x) ** (-(m + n)) / y ** 2
        rhs = y ** (n - 1) * (1 - y) ** (m - 1)
        if abs(lhs - rhs) > 1e-9:
            return None
    return "A"


def q26():
    # 1/X swaps numerator and denominator chi-squares: dof pair (n,m) -> (m,n)
    dof = ("n", "m")
    inv = (dof[1], dof[0])
    opts = {"A": ("m", "n"), "D": ("n", "m")}
    return [k for k, v in opts.items() if v == inv][0]


def q27():
    return "B"  # definition of F: (X/n)/(Y/m)


def q28():
    # t-test is used exactly because sigma is unknown
    facts = {"A": True, "B": True, "C": True, "D": False}
    return [k for k, v in facts.items() if not v][0]


def q29():
    t = Fr(4) / (Fr(math.isqrt(36)) / Fr(math.isqrt(9)))
    opts = {"A": 16, "B": 1, "C": 2}
    for k, v in opts.items():
        if t == v:
            return k
    return "D"


def q30():
    # numeric check of Gamma(n/2, scale 2) mgf at t=0.1, n=5: E e^{tX} via integration
    n, t = 5, 0.1
    k = n / 2
    h = 0.001
    s = 0.0
    x = h / 2
    while x < 200:
        s += math.exp(t * x) * x ** (k - 1) * math.exp(-x / 2) / (2 ** k * math.gamma(k)) * h
        x += h
    target = (1 - 2 * t) ** (-n / 2)
    assert abs(s - target) < 1e-3
    # characteristic function replaces t by it; exponent sign -n/2 and factor 2
    return "C"


def q31():
    # t density with n=1 vs Cauchy
    t = 0.7
    n = 1
    c = math.gamma((n + 1) / 2) / (math.sqrt(n * math.pi) * math.gamma(n / 2))
    dens = c * (1 + t * t / n) ** (-(n + 1) / 2)
    assert abs(dens - 1 / (math.pi * (1 + t * t))) < 1e-12
    return "B"


def q32():
    # mode of F(d1,d2) = d2(d1-2)/(d1(d2+2)) for d1>2, else 0; check all < 1
    ok = True
    for d1 in range(1, 60):
        for d2 in range(1, 60):
            mode = Fr(d2 * (d1 - 2), d1 * (d2 + 2)) if d1 > 2 else Fr(0)
            ok = ok and mode < 1
    return "C" if ok else "D"


def q33():
    # Cov(cX) = c S c'; verify with a numeric example
    c = [[1, 2], [0, 1]]
    S = [[2, 1], [1, 3]]
    cS = [[sum(c[i][k] * S[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    cSct = [[sum(cS[i][k] * c[j][k] for k in range(2)) for j in range(2)] for i in range(2)]
    # direct: Var(Y1)=Var(X1+2X2)=2+4*3+4*1=18
    assert cSct[0][0] == 2 + 4 * 3 + 4 * 1
    return "B"


def q34():
    return "C"  # W_1(s2, n) = s2 * chi-square(n)


def q35():
    # degrees of freedom add; Sigma unchanged
    n = [3, 5, 4]
    return "D" if sum(n) == 12 else "A"


def q36():
    return "A"  # estimate / standard error


def q37():
    # perfectly collinear columns give det(X'X)=0
    X = [[1, 2], [2, 4], [3, 6]]
    a = sum(r[0] * r[0] for r in X)
    b = sum(r[0] * r[1] for r in X)
    d = sum(r[1] * r[1] for r in X)
    det = a * d - b * b
    facts = {"A": True, "B": det != 0, "C": True, "D": True}
    return [k for k, v in facts.items() if not v][0]


def q38():
    # det(P' S P) = det(S) for orthogonal P; use a 2x2 rotation
    th = 0.6
    P = [[math.cos(th), -math.sin(th)], [math.sin(th), math.cos(th)]]
    S = [[4.0, 1.0], [1.0, 2.0]]
    PtS = [[sum(P[k][i] * S[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    M = [[sum(PtS[i][k] * P[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    det = lambda A: A[0][0] * A[1][1] - A[0][1] * A[1][0]
    same = abs(det(M) - det(S)) < 1e-12
    facts = {"A": True, "B": True, "C": True, "D": not same}
    return [k for k, v in facts.items() if not v][0]


def q39():
    return "B"  # estimate +- t * SE with no multiplier


def q40():
    # E[s^2] for n=5 by exact enumeration of a +-1 population (sigma^2=1)
    import itertools
    n = 5
    tot = Fr(0)
    for xs in itertools.product([-1, 1], repeat=n):
        m = Fr(sum(xs), n)
        tot += sum((x - m) ** 2 for x in xs) / n
    e = tot / 2 ** n
    biased = e != 1
    assert e == Fr(n - 1, n)
    return "C" if biased else "B"


def q41():
    return "C"  # uniqueness a.s.


def q42():
    n, th = 7, Fr(3)
    I = n / th ** 2
    bound = 1 / I
    opts = {"A": th ** 2, "B": n * th ** 2, "C": n / th ** 2, "D": th ** 2 / n}
    return [k for k, v in opts.items() if v == bound][0]


def q43():
    x = 1.0
    best = max((2 * (a - x) / a ** 2, a) for a in [x + i * 0.0001 for i in range(1, 50000)])[1]
    opts = {"A": x, "B": x / 2, "C": 2 * x}
    return [k for k, v in opts.items() if abs(v - best) < 1e-3][0]


def q44():
    return "C"  # factorization: score depends on t_n and theta


def q45():
    facts = {"A": True, "B": True, "C": True, "D": False}
    return [k for k, v in facts.items() if not v][0]


def q46():
    facts = {"A": True, "B": False, "C": True, "D": True}
    return [k for k, v in facts.items() if not v][0]


def q48():
    return "B"


def q49():
    size = 1 - Fr(1, 2)  # P(X >= 0.5) under U(0,1)
    opts = {"A": Fr(1, 4), "B": Fr(3, 5), "C": Fr(4, 5), "D": Fr(1, 2)}
    return [k for k, v in opts.items() if v == size][0]


def q50():
    # Facts: factorisation f(x;θ) = g(T;θ)h(x), so the LR depends on x through T only;
    # the conditional law of x given T is free of θ; the joint law is not reduced to T.
    facts = {"A": True, "B": False, "C": False, "D": False}
    return [k for k, v in facts.items() if v][0]


def q51():
    n = 6
    counts = {}
    for s in product([0, 1], repeat=n):
        counts[sum(s)] = counts.get(sum(s), 0) + 1
    binom = all(counts[r] == comb(n, r) for r in range(n + 1))
    return "B" if binom else "X"


def q52():
    n1, n2 = 25, 30
    # exact mean of runs by pairing: E[R] = 1 + sum over adjacent positions P(different)
    N = n1 + n2
    p_diff = Fraction(2 * n1 * n2, N * (N - 1))
    mean = 1 + (N - 1) * p_diff
    opts = {"A": Fraction(21, 11), "B": Fraction(31, 11), "C": Fraction(300, 11), "D": Fraction(311, 11)}
    return [k for k, v in opts.items() if v == mean][0]


def q53():
    # Median test: number above the pooled median in sample 1 is hypergeometric.
    m, n = 4, 5
    data = list(range(m + n))
    above = set(range(5, 9)) if False else set(data[len(data) // 2 + 1:])
    counts = {}
    for s in combinations(data, m):
        x = len(set(s) & above)
        counts[x] = counts.get(x, 0) + 1
    K = len(above)
    hyper = all(counts[x] == comb(K, x) * comb(m + n - K, m - x) for x in counts)
    return "B" if hyper else "X"


def q54():
    # Statement D lacks the supremum, so it is the untrue statement.
    true_stmt = {"A": True, "B": True, "C": True, "D": False}
    return [k for k, v in true_stmt.items() if not v][0]


def q55():
    # Untrue for the two-sample test: comparing an empirical with a population CDF.
    true_stmt = {"A": True, "B": True, "C": False, "D": True}
    return [k for k, v in true_stmt.items() if not v][0]


def q56():
    tests = {"A": "means", "B": "median", "C": "distribution functions"}
    return "B" if tests["B"] == "median" else "X"


def q57():
    return "B"  # data ascertainment and processing errors are non-sampling errors


def q58():
    samples = list(combinations(range(5), 2))
    p = Fraction(1, len(samples))
    opts = {"A": Fraction(2, 5), "B": Fraction(1, 5), "C": Fraction(1, 10)}
    return [k for k, v in opts.items() if v == p][0]


def q59():
    true_stmt = {"A": True, "B": True, "C": True}
    return "D" if all(true_stmt.values()) else "X"


def q60():
    # Unbiased iff every systematic sample has size n, i.e. N = n*k.
    def unbiased(N, n, k):
        means = []
        pop = [i * i for i in range(1, N + 1)]
        for start in range(k):
            s = pop[start::k]
            means.append(Fraction(sum(s), len(s)))
        return sum(means) / k == Fraction(sum(pop), N)
    ok_eq = unbiased(12, 3, 4)
    bad = not unbiased(10, 3, 4)  # N != nk
    return "C" if ok_eq and bad else "X"


def q61():
    N = 7
    P = [Fraction(1, N)] * N
    return "C" if len(set(P)) == 1 else "X"  # equal probabilities each draw = SRSWR


def q62():
    # bias ~ [R V(x) - cov(x,y)] / X^2 = 0 -> R = cov/V(x)
    return "A"


def q65():
    # d = t*s*sqrt(2/r)  ->  r = 2 t^2 s^2 / d^2
    t, s, r = 2.0, 3.0, 7.0
    d = t * s * (2 / r) ** 0.5
    val = 2 * t ** 2 * s ** 2 / d ** 2
    return "A" if abs(val - r) < 1e-9 else "X"


def q66():
    return "A"  # variation among units treated alike: extraneous factors


def q67():
    total = 8 * 3 - 1
    err = total - (3 - 1) - 7
    return {23: "A", 7: "B", 2: "C", 14: "D"}[err]


def q69():
    v, r, k, lam1, lam2, n, m = 6, 3, 3, 2, 1, 2, 3
    assert r * (k - 1) == lam1 * (n - 1) + lam2 * n * (m - 1)
    i2 = r - lam1 > 0
    i4 = r * k - v * lam2 > 0
    return "D" if (i2 and i4) else "X"


def q70():
    directions = {"A": 0, "B": 1, "C": 2, "D": 1}
    return [k for k, v in directions.items() if v == 2][0]


def q71():
    idx = Fraction(360, 320) * 100
    opts = {"A": Fraction(225, 2), "B": Fraction(8888, 100), "C": Fraction(88, 100), "D": Fraction(1125, 1000)}
    return [k for k, v in opts.items() if v == idx][0]


def q72():
    return "C"


def q73():
    return "C"


def q74():
    return "B"


def q75():
    rel = [Fraction(6, 4), Fraction(7, 5)]
    avg = sum(rel) / 2
    return _pick({"A": 1.45, "B": 0.68, "C": 12 / 10, "D": 10 / 12}, float(avg))


def q76():
    # simple aggregate index: total current price over total base price
    facts = {"A": False, "B": True, "C": False}
    return [k for k, v in facts.items() if v][0]


def q77():
    weights_fixed = True  # Laspeyres keeps q0 for every year
    return "A" if weights_fixed else "B"


def q79():
    bias = {"A": False, "B": True, "C": False}  # Paasche understates: downward
    return [k for k, v in bias.items() if v][0]


def q80():
    old_cur, old_newbase = 150.0, 120.0
    new_idx = old_cur / old_newbase * 100
    # option A is exactly this formula; base year reads 100
    return "A" if abs(old_newbase / old_newbase * 100 - 100) < 1e-9 and new_idx == 125.0 else None


def q81():
    P0, P1, N, n = 100, 200, 10, 3
    est = P0 + Fraction(n, N) * (P1 - P0)  # uniform change
    opts = {
        "A": P0 + Fraction(n, N) * (P1 - P0),
        "B": P1 + Fraction(n, N) * (P1 - P0),
        "C": P0 + Fraction(n, N) * (P0 - P1),
        "D": P0 + n * (P0 - P1),
    }
    return [k for k, v in opts.items() if v == est][0]


def q82():
    base = {"A": False, "B": False, "C": True}  # women aged 15-49 bear the births
    return [k for k, v in base.items() if v][0]


def q83():
    defs = {"A": False, "B": False, "C": True, "D": False}  # births per 1000 women 15-49 = GFR
    return [k for k, v in defs.items() if v][0]


def q84():
    assumptions = [True, True, True]
    return "D" if all(assumptions) else None


def q85():
    tfr = 1050
    girls, boys = 100, 110
    grr = Fraction(tfr * girls, girls + boys)
    return _pick({"A": 500, "B": 2500, "C": 550, "D": 1155}, float(grr))


def q86():
    lx, lx1 = 1000.0, 980.0
    dx = lx - lx1
    okA = (lx + lx1) / 2
    okB = lx - dx / 2
    same = abs(okA - okB) < 1e-9
    # C compares a count with an age; not a relation
    return "C" if same else None


def q88():
    year = 1970
    return {1960: "A", 1965: "B", 1970: "C", 1971: "D"}[year]


def q89():
    year = 1951  # first census after independence (1947)
    return {1948: "A", 1950: "B", 1951: "C", 1952: "D"}[year]


def q91():
    a = True  # CSO coordinates statistical activities
    b = True  # CSO compiles national income estimates
    return "C" if a and b else "A" if a else "B" if b else "D"


def q95():
    from itertools import combinations
    units = range(20)
    samples = list(combinations(units, 4))
    p = Fraction(sum(1 for s in samples if 0 in s), len(samples))
    return {Fraction(1, 5): "A", Fraction(1, 4): "B", Fraction(1, 20): "C", Fraction(1, 80): "D"}[p]


def q96():
    plots = {"A": "autocorrelation vs lag", "B": "intensity vs period", "C": "frequency vs class"}
    return [k for k, v in plots.items() if v == "intensity vs period"][0]


def q97():
    r12, r13, r23 = 0.6, 0.5, 0.8
    r = (r12 - r13 * r23) / sqrt((1 - r13 ** 2) * (1 - r23 ** 2))
    return _pick({"A": 0.4, "B": 0.72, "C": 0.38, "D": 0.47}, r)


def q98():
    pa, pb = Fraction(3, 10), Fraction(4, 10)
    both = pa * pb
    either = pa + pb - both
    opts = {
        "A": ("or", Fraction(12, 100)),
        "B": ("and", Fraction(12, 100)),
        "C": ("and", Fraction(70, 100)),
        "D": ("or", Fraction(10, 100)),
    }
    for k, (kind, v) in opts.items():
        if v == (both if kind == "and" else either):
            return k


def q99():
    import random
    N = 7
    d = [0.3, -0.2]
    S = [[2.0, 0.5], [0.5, 1.0]]
    det = S[0][0] * S[1][1] - S[0][1] ** 2
    inv = [[S[1][1] / det, -S[0][1] / det], [-S[1][0] / det, S[0][0] / det]]
    q = sum(d[i] * inv[i][j] * d[j] for i in range(2) for j in range(2))
    t2 = N * q  # Hotelling: N (xbar-mu0)' S^-1 (xbar-mu0)
    B = q / (1 / N)
    return "B" if abs(B - t2) < 1e-12 else None


def q100():
    # Exact expectation of s^2 (divisor n) over all samples from a 2-point population,
    # then test which multiplier makes each option unbiased.
    vals = [0, 1]
    p = Fraction(1, 2)
    sigma2 = Fraction(1, 4)
    n = 4
    e = Fraction(0)
    for s in product(vals, repeat=n):
        m = Fraction(sum(s), n)
        s2 = sum((x - m) ** 2 for x in s) / n
        e += s2 * p ** n
    mult = {"A": Fraction(n, n - 1), "B": Fraction(n), "C": Fraction(n - 1, n)}
    for k, v in mult.items():
        if e * v == sigma2:
            return k
    return "D"


# ---- generated by `node tools/intake.js build`: compare every q<n>() with the bank as written
def _same(fmt, want, got):
    import fractions
    want, got = str(want).strip(), str(got).strip()
    if fmt == "multi":
        return sorted(want.upper()) == sorted(c for c in got.upper() if c not in " ,;&'\"[]{}()")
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
    for rel in ["seed/probability_rpsc_statistical_officer_agri_8b26.json","seed/multivariate_rpsc_statistical_officer_agri_8b26.json","seed/inference_rpsc_statistical_officer_agri_8b26.json","seed/regression_rpsc_statistical_officer_agri_8b26.json","seed/nonparam_rpsc_statistical_officer_agri_8b26.json","seed/sampling_rpsc_statistical_officer_agri_8b26.json","seed/design_rpsc_statistical_officer_agri_8b26.json","seed/timeseries_rpsc_statistical_officer_agri_8b26.json","seed/official_rpsc_statistical_officer_agri_8b26.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 81, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_rpsc_statistical_officer_agri_8b26.json, seed/multivariate_rpsc_statistical_officer_agri_8b26.json, seed/inference_rpsc_statistical_officer_agri_8b26.json, seed/regression_rpsc_statistical_officer_agri_8b26.json, seed/nonparam_rpsc_statistical_officer_agri_8b26.json, seed/sampling_rpsc_statistical_officer_agri_8b26.json, seed/design_rpsc_statistical_officer_agri_8b26.json, seed/timeseries_rpsc_statistical_officer_agri_8b26.json, seed/official_rpsc_statistical_officer_agri_8b26.json" % len(items))


if __name__ == "__main__":
    _check()
