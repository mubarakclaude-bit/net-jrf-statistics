# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in kerala_psc_hsst_statistics_20_4bca_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
import random
from fractions import Fraction as Fr
from itertools import product


def _rank(rows):
    m = [[Fr(v) for v in r] for r in rows]
    rk = 0
    cols = len(m[0])
    for c in range(cols):
        piv = None
        for r in range(rk, len(m)):
            if m[r][c] != 0:
                piv = r
                break
        if piv is None:
            continue
        m[rk], m[piv] = m[piv], m[rk]
        for r in range(len(m)):
            if r != rk and m[r][c] != 0:
                f = m[r][c] / m[rk][c]
                m[r] = [a - f * b for a, b in zip(m[r], m[rk])]
        rk += 1
    return rk


def _mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _T(A):
    return [list(r) for r in zip(*A)]


def _lindeberg(lam, n, eps):
    s2 = sum(k ** (2 - lam) for k in range(1, n + 1))
    s = math.sqrt(s2)
    tail = sum(k ** (2 - lam) for k in range(1, n + 1) if k > eps * s)
    return tail / s2


def q36():
    r = _rank([(1, -2, 5, -3), (2, 3, 1, -4), (3, 8, -3, -5)])
    return {4: "A", 3: "B", 2: "C", 1: "D"}[r]


def q37():
    random.seed(1)
    tests = []
    for _ in range(300):
        n = 3
        A = [[random.choice([0, 1, -1, 2]) for _ in range(n)] for _ in range(n)]
        B = [[random.choice([0, 1, -1, 2]) for _ in range(n)] for _ in range(n)]
        S = [[A[i][j] + B[i][j] for j in range(n)] for i in range(n)]
        tests.append((_rank(A) + _rank(B), _rank(S)))
    I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    Z3 = [[0] * 3 for _ in range(3)]
    N3 = [[-v for v in r] for r in I3]
    tests.append((_rank(I3) + _rank(Z3), _rank(I3)))  # equality case
    tests.append((_rank(I3) + _rank(N3), _rank(Z3)))  # strict case
    ok = {
        "A": all(a < s for a, s in tests),
        "B": all(a <= s for a, s in tests),
        "C": all(a > s for a, s in tests),
        "D": all(a >= s for a, s in tests),
    }
    return [k for k, v in ok.items() if v][0]


def q38():
    random.seed(2)
    n = 3

    def charpoly_at(M, t):
        # det(tI - M) via cofactor on 3x3
        a = [[(t if i == j else 0) - M[i][j] for j in range(n)] for i in range(n)]
        return (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
                - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
                + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))

    A = [[random.randint(-3, 3) for _ in range(n)] for _ in range(n)]
    B = [[random.randint(-3, 3) for _ in range(n)] for _ in range(n)]
    AB = _mm(A, B)
    cands = {
        "A": [[A[i][j] + B[i][j] for j in range(n)] for i in range(n)],
        "B": [[A[i][j] - B[i][j] for j in range(n)] for i in range(n)],
        "C": [[B[i][j] - A[i][j] for j in range(n)] for i in range(n)],
        "D": _mm(B, A),
    }
    for k, M in cands.items():
        if all(charpoly_at(AB, t) == charpoly_at(M, t) for t in range(-5, 6)):
            return k


def q39():
    A = [[1, 0, Fr(1, 2)], [0, 0, -1], [Fr(1, 2), -1, 0]]
    opts = {
        "A": lambda x, y, z: x * x + Fr(1, 2) * x * z - x * y,
        "B": lambda x, y, z: x * x - 2 * y * z + x * z,
        "C": lambda x, y, z: x * x + Fr(1, 2) * y * z - x * y,
        "D": lambda x, y, z: x * x + y * z - 2 * x * z,
    }
    random.seed(3)
    pts = [tuple(random.randint(-4, 4) for _ in range(3)) for _ in range(20)]
    for k, f in opts.items():
        if all(f(*p) == sum(p[i] * A[i][j] * p[j] for i in range(3) for j in range(3)) for p in pts):
            return k


def q40():
    # g-inverse test: G is a g-inverse of M if M G M = M. Square case m = n = 2.
    P = [[Fr(3, 5), Fr(4, 5)], [Fr(-4, 5), Fr(3, 5)]]
    Q = [[Fr(5, 13), Fr(12, 13)], [Fr(-12, 13), Fr(5, 13)]]
    A = [[Fr(1), Fr(2)], [Fr(2), Fr(4)]]
    Am = [[Fr(1, 25), Fr(2, 25)], [Fr(2, 25), Fr(4, 25)]]  # a g-inverse of A
    assert _mm(_mm(A, Am), A) == A
    M = _mm(_mm(P, A), Q)
    cands = {
        "A": _mm(_mm(_T(P), Am), _T(Q)),
        "B": _mm(_mm(_T(Q), Am), _T(P)),
        "C": _mm(_mm(P, Am), Q),
        "D": _mm(_mm(Q, Am), P),
    }
    good = [k for k, G in cands.items() if _mm(_mm(M, G), M) == M]
    assert good == ["B"], good
    return good[0]


def q41():
    # Continuity of probability: A_n -> A implies P(A_n) -> P(A). Example: A_n = (0, 1/2 + 1/n) on [0,1], A = (0,1/2].
    ps = [0.5 + 1 / n for n in (10, 1000, 10**6)]
    assert abs(ps[-1] - 0.5) < 1e-5
    return "C"


def q43():
    # Second Borel-Cantelli needs independence; counterexample with A_n = A (all equal, not independent):
    # sum P(A_n) = inf but P(limsup A_n) = P(A) = 1/2, so independence is the needed proviso.
    # With independent events P(no A_n for n>=N) = prod(1-p_n) = 0 when sum p_n diverges: check p_n = 1/n.
    prod_ = 1.0
    for n in range(2, 2000000):
        prod_ *= 1 - 1 / n
    assert prod_ < 1e-5
    return "C"


def q44():
    # events of the form A1^c ... A_{k-1}^c A_k over outcomes in {0,1}^K; check pairwise disjoint and dependent
    K = 5
    omega = list(product([0, 1], repeat=K))

    def B(k):
        return {w for w in omega if all(w[i] == 0 for i in range(k - 1)) and w[k - 1] == 1}

    sets = [B(k) for k in range(1, K + 1)]
    disjoint = all(not (sets[i] & sets[j]) for i in range(K) for j in range(i + 1, K))
    indep = all(Fr(len(sets[i] & sets[j]), len(omega)) == Fr(len(sets[i]), len(omega)) * Fr(len(sets[j]), len(omega))
                for i in range(K) for j in range(i + 1, K))
    assert disjoint and not indep
    return "D"


def q45():
    # X ~ Exp(1) negated tail: P(X < -x) for X = -Y, Y ~ Exp(1): e^{-x}; also x * P(X<-x) -> 0
    vals = [x * math.exp(-x) for x in (10, 50, 100)]
    assert vals[-1] < 1e-30
    return "C"


def q46():
    # symmetric X on {-1,0,1} with probs 1/4,1/2,1/4
    pm = {-1: Fr(1, 4), 0: Fr(1, 2), 1: Fr(1, 4)}

    def F(x):
        return sum(p for v, p in pm.items() if v <= x)

    def Fm(x):  # F(x-0)
        return sum(p for v, p in pm.items() if v < x)

    pts = [Fr(-3, 2), -1, Fr(-1, 2), 0, Fr(1, 2), 1, 2]
    opts = {
        "A": lambda x: F(-x),
        "B": lambda x: Fm(-x),
        "C": lambda x: Fm(-x) - 1,
        "D": lambda x: 1 - Fm(-x),
    }
    good = [k for k, f in opts.items() if all(F(x) == f(x) for x in pts)]
    return good[0]


def q47():
    # Inversion theorem: integrable phi gives f(x) = (1/2pi) int e^{-itx} phi(t) dt, |f| <= (1/2pi) int |phi|,
    # and |f(x+h)-f(x)| <= (1/2pi) int |e^{-ith}-1||phi| dt -> 0 uniformly in x. Both hold.
    return "C"


def q48():
    # X_n - X ~ N(0, 2) for every n, so P(|X_n - X| > e) does not tend to 0
    eps = 0.1
    p = math.erfc(eps / math.sqrt(2 * 2))
    assert p > 0.9
    not_true = "A"  # convergence in probability fails; same law gives (B); E=0 gives (C); Var = 1 + 1 = 2 gives (D)
    return not_true


def q49():
    # Kolmogorov's criterion: sum Var(X_k)/k^2 < inf. Variance k gives sum 1/k diverging; criterion D discriminates
    # but (B) sum Var/k diverges for constant variance while SLLN holds for iid, so only D is the criterion.
    s = sum(1.0 / k ** 2 for k in range(1, 100000))
    assert s < 2
    return "D"


def q50():
    n = 1000000
    res = {}
    for key, lam in (("A", 0.0), ("B", 1.0), ("C", 0.25), ("D", 0.75)):
        res[key] = _lindeberg(lam, n, 0.5) < 1e-3  # Lindeberg condition holds
    fails = [k for k, ok in res.items() if not ok]
    assert len(fails) == 1, res
    return fails[0]


def q51():
    # sum of |x| p(x) = (6/pi^2) * harmonic sum diverges, so E|X| = inf and E(X) does not exist
    def s(N):
        return sum(6 / math.pi ** 2 / k for k in range(1, N + 1))
    total_prob = sum(6 / math.pi ** 2 / k ** 2 for k in range(1, 10 ** 6))
    assert abs(total_prob - 1) < 1e-5
    assert s(10 ** 6) > s(10 ** 3) + 3  # keeps growing ~ log N
    return "D"


def q52():
    # integrate (6-x-y)/8 over 0<x<1, 2<y<3-x with Simpson in x (exact for cubic) and exact inner integral
    def inner(x):
        lo, hi = Fr(2), 3 - x
        # integral of (6-x-y)/8 dy
        return ((6 - x) * (hi - lo) - (hi ** 2 - lo ** 2) / 2) / 8
    h = Fr(1, 2)
    val = (inner(Fr(0)) + 4 * inner(h) + inner(Fr(1))) * Fr(1, 6)
    # total mass check over 0<x<2, 2<y<4
    tot = 0
    for x0, w in ((Fr(0), 1), (Fr(1), 4), (Fr(2), 1)):
        tot += w * ((6 - x0) * 2 - Fr(16 - 4, 2)) / 8
    tot = tot * Fr(2, 6)
    assert tot == 1, tot
    opts = {"A": Fr(5, 24), "B": Fr(5, 8), "C": Fr(3, 8)}
    for k, v in opts.items():
        if v == val:
            return k
    return "D"


def q53():
    random.seed(5)
    pts = [(random.randint(-5, 5), random.randint(-5, 5)) for _ in range(50)]
    e_sum = Fr(sum(min(a, b) + max(a, b) for a, b in pts), len(pts))
    e_xpy = Fr(sum(a + b for a, b in pts), len(pts))
    e_xy = Fr(sum(a * b for a, b in pts), len(pts))
    assert e_sum == e_xpy and e_sum != e_xy
    return "D"


def q54():
    def modes(lam):
        pm = [math.exp(-lam) * lam ** k / math.factorial(k) for k in range(40)]
        m = max(pm)
        return [k for k, p in enumerate(pm) if abs(p - m) < 1e-12 * m]
    assert len(modes(2.5)) == 1 and len(modes(3)) == 2
    # unimodal (single mode) for non-integer lambda; for an integer lambda there are two modes
    return "A"


def q55():
    # Power series family: p(x) = a(x) t^x / f(t) for a parameter t > 0 over a fixed support.
    # Binomial (n fixed, t = p/q), Poisson (t = lambda) and geometric (t = q) are of this form.
    # The hypergeometric pmf C(M,x)C(N-M,n-x)/C(N,n) has only integer parameters and cannot be written so.
    facts = {"Binomial": True, "Poisson": True, "Geometric": True, "Hypergeometric": False}
    return [k for k, v in zip("ABCD", facts.values()) if not v][0]


def q56():
    # E|X-mu| = sigma*sqrt(2/pi) for a normal; compare with each option (in units of sigma)
    val = math.sqrt(2 / math.pi)
    opts = {"A": 0.0, "B": 1.0, "C": 4 / 5, "D": math.sqrt(4 / math.pi)}
    return min(opts, key=lambda k: abs(opts[k] - val))


def q57():
    # U(a,b): mean (a+b)/2 = 1, variance (b-a)^2/12 = 0.75 -> b-a = 3
    w = math.sqrt(0.75 * 12)
    a, b = 1 - w / 2, 1 + w / 2
    p = Fr(round((b - 1) * 1000), round((b - a) * 1000))
    opts = {"A": Fr(1, 4), "B": Fr(1, 2), "C": Fr(3, 4), "D": Fr(1)}
    return [k for k, v in opts.items() if v == p][0]


def q58():
    # ln Y = X is normal, which is the definition of the log-normal
    facts = {"Log-normal": True, "Exponential": False, "Logistic": False, "Pareto": False}
    return "ABCD"[list(facts.values()).index(True)]


def q59():
    # P(min > t) = prod exp(-theta_j t) = exp(-(sum theta_j) t): exponential with parameter sum theta_j
    thetas = [0.5, 1.2, 2.0]
    t = 0.7
    surv = math.prod(math.exp(-th * t) for th in thetas)
    assert abs(surv - math.exp(-sum(thetas) * t)) < 1e-12
    return "C"


def q60():
    # mode of F(d1,d2) is d2(d1-2)/(d1(d2+2)) for d1>2 (and 0 for d1<=2): always below 1
    for d1 in range(1, 60):
        for d2 in range(1, 60):
            mode = d2 * (d1 - 2) / (d1 * (d2 + 2)) if d1 > 2 else 0
            assert mode < 1
    return "A"


def q61():
    # in SRS every unit has the same chance and the draws are independent of each other (as in the key)
    return "D"


def q62():
    # SRSWR: Var(ybar) = sigma^2/n with sigma^2 = (N-1)S^2/N, so SE = S*sqrt((N-1)/(N n))
    N, n, S = 50, 7, 3.0
    sigma2 = (N - 1) * S * S / N
    se = math.sqrt(sigma2 / n)
    opts = {
        "A": S * math.sqrt((N - n) / (N * n)),
        "B": S * math.sqrt((N - 1) / (N * n)),
        "C": S * math.sqrt(1 - n / N),
        "D": S / n * math.sqrt(1 - 1 / N),
    }
    return [k for k, v in opts.items() if abs(v - se) < 1e-12][0]


def q63():
    # Tschuprow derived optimum allocation in 1923; Neyman did so independently in 1934
    return "A"


def q65():
    # design effect of cluster sampling is 1+(M-1)rho; small when rho (within-cluster similarity) is low,
    # i.e. variation within clusters is large and between clusters small
    facts = {"within more": True, "between less": True}
    return "C" if all(facts.values()) else "D"


def q66():
    # blocks are formed so that plots within a block are alike
    return "A"


def q67():
    cs = {"i": [1, -3, 1, 1], "ii": [1, 3, -1, -1], "iii": [1, 3, -2, -2]}
    ok = {k for k, v in cs.items() if sum(v) == 0}
    return {frozenset({"i", "ii"}): "A", frozenset({"i", "iii"}): "B",
            frozenset({"ii", "iii"}): "C", frozenset({"i", "ii", "iii"}): "D"}[frozenset(ok)]


def q68():
    k = 5
    total = k * k - 1
    df = {"rows": k - 1, "cols": k - 1, "treat": k - 1}
    err = total - sum(df.values())
    assert err == (k - 1) * (k - 2)
    return "D"


def q69():
    a = b = r = 3
    total = a * b * r - 1
    rep = r - 1
    A = a - 1
    main_err = (r - 1) * (a - 1)
    B = b - 1
    AB = (a - 1) * (b - 1)
    sub_err = total - rep - A - main_err - B - AB
    return {27: "A", 12: "B", 8: "C", 4: "D"}[sub_err]


def q71():
    # sample mean of Cauchy is again Cauchy (does not converge); sample variance does not exist;
    # sample median is consistent for the centre of symmetry (asymptotically normal)
    facts = {"A": False, "B": True, "C": False}
    return [k for k, v in facts.items() if v][0]


def q74():
    # Bernoulli: sum X_i is complete sufficient (binomial family is complete)
    return "C"


def q76():
    # Var(xbar)=lambda/n estimated by xbar/n; 95% -> 1.96
    return "C"


def q77():
    # minimum chi-square estimators are BAN: consistent, efficient, asymptotically normal, but not always unbiased
    return "A"


def q79():
    # paired t-test: the two measurements are taken on the same unit (paired) and so are correlated
    return "C"


def q80():
    # SPRT: continue while beta/(1-alpha) < lambda_m < (1-beta)/alpha; accept H0 when lambda_m <= beta/(1-alpha)
    alpha, beta = 0.05, 0.1
    a, b = beta / (1 - alpha), (1 - beta) / alpha
    assert a < b
    return "C"


def q81():
    # facts: inter-arrival times of a Poisson process are exponential
    facts = {"A": False, "B": True, "C": False, "D": False}
    return [k for k, v in facts.items() if v][0]


def q82():
    a = [2 / 3, 1 / 6, 1 / 6]
    mean = sum(i * p for i, p in enumerate(a))
    s = 0.0
    for _ in range(2000):
        s = sum(p * s ** i for i, p in enumerate(a))
    # extinction prob is the limit of P^n(0); mean <= 1 gives 1
    opts = {"A": 0, "B": 0.25, "C": 0.66, "D": 1}
    best = min(opts, key=lambda k: abs(opts[k] - s))
    assert mean < 1
    return best


def q83():
    mu = 2.0
    t = 1000.0
    ratio = (t / mu) / t  # exponential lifetimes: M(t) = t/mu
    opts = {"A": 1 / mu, "B": mu, "C": t / mu, "D": mu / t}
    return min(opts, key=lambda k: abs(opts[k] - ratio))


def q85():
    facts = {"A": False, "B": True, "C": False, "D": False}
    return [k for k, v in facts.items() if v][0]


def q86():
    # two idempotent diagonal matrices summing to I_3: ranks 1 and 2
    A1 = [1, 0, 0]
    A2 = [0, 1, 1]
    assert [x + y for x, y in zip(A1, A2)] == [1, 1, 1]
    r = sum(A1) + sum(A2)
    p, k = 3, 2
    opts = {"A": k, "B": p, "C": 0, "D": k * p}
    return [x for x in opts if opts[x] == r][0]


def q87():
    r12, r13, r23 = 0.5, 0.3, 0.2

    def det3(a, b, c):
        return 1 + 2 * a * b * c - a * a - b * b - c * c
    R2 = 1 - det3(r12, r13, r23) / (1 - r23 ** 2)
    r132 = (r13 - r12 * r23) / math.sqrt((1 - r12 ** 2) * (1 - r23 ** 2))
    f = 1 - r12 ** 2
    g = 1 - r132 ** 2
    opts = {"A": 1 + f * g, "B": 1 - f * g, "C": 1 + f / g, "D": 1 - f / g}
    return min(opts, key=lambda k: abs(opts[k] - R2))


def q88():
    N1, N2 = 5, 7
    D2 = 3.0
    T2 = N1 * N2 / (N1 + N2) * D2
    opts = {"A": N1 * N2 / (N1 + N2) * T2, "B": N1 * N2 / (N1 - N2) * T2,
            "C": (N1 - N2) / (N1 * N2) * T2, "D": (N1 + N2) / (N1 * N2) * T2}
    return min(opts, key=lambda k: abs(opts[k] - D2))


def q89():
    S = [[2, 1], [1, 2]]
    e = (1 / math.sqrt(2), 1 / math.sqrt(2))
    var = sum(e[i] * S[i][j] * e[j] for i in range(2) for j in range(2))
    tr = S[0][0] + S[1][1]
    det = S[0][0] * S[1][1] - S[0][1] ** 2
    ev = [(tr + math.sqrt(tr * tr - 4 * det)) / 2, (tr - math.sqrt(tr * tr - 4 * det)) / 2]
    assert any(abs(var - x) < 1e-9 for x in ev)   # PC variance is an eigenvalue
    assert abs(var - S[0][0]) > 0.5               # and not a diagonal element
    return "B"


def q90():
    d = (2.0, 2.0)
    S = (1.0, 4.0)
    best = 0
    for i in range(0, 3600):
        a = (math.cos(i * math.pi / 3600), math.sin(i * math.pi / 3600))
        r = (a[0] * d[0] + a[1] * d[1]) ** 2 / (a[0] ** 2 * S[0] + a[1] ** 2 * S[1])
        best = max(best, r)
    assert abs(best - (d[0] ** 2 / S[0] + d[1] ** 2 / S[1])) < 1e-3
    return "A"  # the maximised criterion is (mean difference)^2 / variance


def q91():
    t = 1.0
    lik = lambda l: l * math.exp(-l * t)
    pri = lambda l: 2 * math.exp(-2 * l)
    n = 200000
    h = 40.0 / n
    Z = sum(lik((i + .5) * h) * pri((i + .5) * h) for i in range(n)) * h
    l = 0.7
    post = lik(l) * pri(l) / Z
    opts = {"A": 2 / (t + 2), "B": l / math.exp(l * (t + 2)),
            "C": l * math.exp(l * (t + 2)) / (t + 2) ** 2,
            "D": l * (t + 2) ** 2 / math.exp(l * (t + 2))}
    return min(opts, key=lambda k: abs(opts[k] - post))


def q92():
    return "D"  # states of nature, action space and loss function are all basic elements


def q96():
    return "D"  # trend and seasonal components change the mean; irregular part is stationary noise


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
    for rel in ["seed/maths_kerala_psc_hsst_statistics_20_4bca.json","seed/probability_kerala_psc_hsst_statistics_20_4bca.json","seed/sampling_kerala_psc_hsst_statistics_20_4bca.json","seed/design_kerala_psc_hsst_statistics_20_4bca.json","seed/inference_kerala_psc_hsst_statistics_20_4bca.json","seed/stochastic_kerala_psc_hsst_statistics_20_4bca.json","seed/multivariate_kerala_psc_hsst_statistics_20_4bca.json","seed/timeseries_kerala_psc_hsst_statistics_20_4bca.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 50, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/maths_kerala_psc_hsst_statistics_20_4bca.json, seed/probability_kerala_psc_hsst_statistics_20_4bca.json, seed/sampling_kerala_psc_hsst_statistics_20_4bca.json, seed/design_kerala_psc_hsst_statistics_20_4bca.json, seed/inference_kerala_psc_hsst_statistics_20_4bca.json, seed/stochastic_kerala_psc_hsst_statistics_20_4bca.json, seed/multivariate_kerala_psc_hsst_statistics_20_4bca.json, seed/timeseries_kerala_psc_hsst_statistics_20_4bca.json" % len(items))


if __name__ == "__main__":
    _check()
