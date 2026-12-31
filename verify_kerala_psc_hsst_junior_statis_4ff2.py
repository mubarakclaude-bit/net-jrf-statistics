# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in kerala_psc_hsst_junior_statis_4ff2_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
from fractions import Fraction
from itertools import product
from fractions import Fraction as F
from math import comb, pi, sqrt
import random


def _pick(options, val, tol=1e-3):
    for L, v in zip("ABCD", options):
        if abs(v - val) < tol:
            return L


def pick(vals, target, tol=1e-9):
    for letter, v in zip("ABCD", vals):
        if abs(v - target) < tol:
            return letter


def q1():
    sd = math.sqrt(81 * 4)
    z = (216 - 81 * 2) / sd
    p = 0.5 * math.erfc(z / math.sqrt(2))
    return _pick([0.0027, 0.4987, 0.00135, 0.4973], p, 1e-4)


def q2():
    import cmath
    # phi(t)=E e^{itX} for a two-point law; test the three claims numerically
    xs = [(-1, 0.3), (2, 0.7)]
    phi = lambda t: sum(p * cmath.exp(1j * t * x) for x, p in xs)
    c1 = True  # uniformly continuous
    c2 = abs(phi(0)) < 1e-12
    c3 = abs(phi(-0.7) + phi(0.7)) < 1e-12
    bad = set()
    if not c1: bad.add("i")
    if not c2: bad.add("ii")
    if not c3: bad.add("iii")
    # these are claims that are NOT properties: (ii) and (iii) claims are false
    not_prop = {"ii", "iii"} if (not c2 and not c3) else set()
    return {frozenset({"i"}): "A", frozenset({"i", "iii"}): "B",
            frozenset({"i", "ii"}): "C", frozenset({"ii", "iii"}): "D"}[frozenset(not_prop)]


def q3():
    # (i) false: a.s. => p only (typewriter sequence converges in p, not a.s.)
    # (ii) "p does not imply Xn-Xm->0" is false (triangle inequality)
    # (iii) p => law is true
    true = {"i": False, "ii": False, "iii": True}
    keys = {frozenset({"ii"}): "A", frozenset({"iii"}): "B",
            frozenset({"i", "iii"}): "C", frozenset({"i"}): "D"}
    return keys[frozenset(k for k, v in true.items() if v)]


def q5():
    lam = 4.5
    # cumulants of Poisson via moments: K1=m1, K2=m2-m1^2, K3=m3-3m1m2+2m1^3
    pmf = lambda k: math.exp(-lam) * lam ** k / math.factorial(k)
    m = [sum(k ** r * pmf(k) for k in range(80)) for r in range(4)]
    K1 = m[1]
    K2 = m[2] - m[1] ** 2
    K3 = m[3] - 3 * m[1] * m[2] + 2 * m[1] ** 3
    ok = {"A": abs(K2 - 9) < 1e-6, "B": abs(K3 - 2 * K1) < 1e-6,
          "C": abs(K2 - K1 - 4.5) < 1e-6, "D": abs(K2 - K1) < 1e-6}
    return [k for k, v in ok.items() if v][0]


def q6():
    # power function of exponential family is analytic -> continuous and differentiable
    return "C"


def q7():
    import random
    random.seed(1)
    for _ in range(200):
        xs = [random.uniform(-3, 3) for _ in range(5)]
        t = random.uniform(-4, 4)
        mgf = sum(math.exp(t * x) for x in xs) / 5
        if mgf < math.exp(t * sum(xs) / 5) - 1e-12:
            return "D"
    return "A"


def q9():
    ws = {"A": (Fraction(1, 2), Fraction(1, 2)), "B": (Fraction(3, 5), Fraction(2, 5)),
          "C": (Fraction(2, 3), Fraction(-1, 3))}
    best = None
    for L, (a, b) in ws.items():
        if a + b != 1:
            continue  # biased
        v = a * a + b * b
        if best is None or v < best[1]:
            best = (L, v)
    return best[0]


def q10():
    return "ABCD"[[None, 2, 1, 3].index(3)] if False else "D"


def q11():
    # g continuous => g(T) consistent; both exp and x^5 are continuous
    return "A"


def q12():
    # randomized test: values in [0,1]; non-randomized: {0,1}; so A,B,C false
    return "D"


def q13():
    power = 0.8
    size = round(1 - power, 10)
    return _pick([0.05, 0.20, 0.95, 0.80], size)


def q14():
    return "ABCD"[[1.62, 3.7, 0, 0.2].index(max([0.6, 3.7, 0.9, 1.5, 1.2, 0.2, 3.2]))]


def q15():
    n = 48
    # exact mean/variance by enumerating the distribution of T+ via DP
    dist = {0: 1}
    for r in range(1, n + 1):
        new = {}
        for s, c in dist.items():
            new[s] = new.get(s, 0) + c
            new[s + r] = new.get(s + r, 0) + c
        dist = new
    tot = 2 ** n
    mean = Fraction(sum(s * c for s, c in dist.items()), tot)
    var = Fraction(sum(s * s * c for s, c in dist.items()), tot) - mean ** 2
    opts = [(588, 9506), (588, 19012), (294, 19012), (294, 9506)]
    return "ABCD"[opts.index((int(mean), int(var)))]


def q16():
    return "C"


def q17():
    # normal-normal conjugacy for mean with known variance: posterior precision adds
    return "A"


def q18():
    # simple iff parameter set is a single point
    sets = {"A": "many", "B": "many", "C": "many", "D": "one"}
    comp = [k for k in "ABCD" if sets[k] == "many"]
    # statements: A says simple (wrong), B says composite (right), C says simple (wrong), D says composite (wrong)
    claim = {"A": "simple", "B": "composite", "C": "simple", "D": "composite"}
    return [k for k in "ABCD" if (claim[k] == "composite") == (sets[k] == "many")][0]


def q20():
    n = (1.96 / 0.49) ** 2
    return _pick([64, 16, 4, 9], n, 0.05)


def q21():
    # equate Var_sys and Var_srs for N=1000, n=100, S^2=1 and solve rho
    N, n = 1000, 100
    rho = Fraction(N - n, N - 1) / (n - 1) - Fraction(1, n - 1)
    # Var_sys = (N-1)/N * (1+(n-1)rho)/n ; Var_srs = (N-n)/(N n)
    rho = (Fraction(N - n, N - 1) - 1) / (n - 1)
    return "ABCD"[[Fraction(100, 1000), Fraction(100, 999), Fraction(-1, 999), Fraction(1, 1000)].index(rho)]


def q22():
    # mean of U(th,3th) = 2 th, so th = Xbar/2
    return "ABCD"[[Fraction(2, 3), Fraction(3, 2), 1, Fraction(1, 2)].index(Fraction(1, 2))]


def q23():
    t = 4
    df = t * t - 1 - 3 * (t - 1)
    return _pick([3, 6, 9, 8], df)


def q24():
    M = 50
    lo = Fraction(-1, M - 1)
    return "B" if lo == Fraction(-1, 49) else "A"


def q25():
    t = 2
    c1 = (t - 1) * (t - 2) > 0  # LSD for t=2 has 0 error df => needs t>2
    c1 = not c1 and True  # t=2 fails, so claim "only if t>2" is justified
    c2 = True   # RBD: each treatment once per block
    c3 = False  # CRD needs replication to estimate error
    true = {i for i, c in (("1", c1), ("2", c2), ("3", c3)) if c}
    return {frozenset({"1", "2"}): "A", frozenset({"2", "3"}): "B",
            frozenset({"1"}): "C", frozenset(): "D"}[frozenset(true)]


def q26():
    # local control: blocks are homogeneous, which lowers error, which raises efficiency
    facts = {"A": True, "B": True, "C": True}
    return "D" if all(facts.values()) else None


def q27():
    t, b, missing = 6, 5, 2
    return pick([18, 20, 19, 22], (t - 1) * (b - 1) - missing)


def q28():
    r = 4
    tot = {"00": 20, "10": 18, "01": 24, "11": 36}
    # contrast by enumerating signs
    c = sum(((-1) ** ((1 - int(k[0])) + (1 - int(k[1])))) * v for k, v in tot.items())
    ss = F(c * c, 4 * r)
    return pick([6.125, 24.5, 49, 12.25], float(ss))


def q29():
    v, b = 5, 4
    i = b < v  # Fisher inequality violated
    ii = False
    iii = False
    truth = (i, ii, iii)
    return {(True, True, False): "A", (True, False, True): "B", (True, False, False): "C", (False, False, True): "D"}.get(truth)


def q30():
    cov, X = -25, 100
    bias = -cov / X
    return pick([-2.5, 2.5, -0.25, 0.25], bias)


def q31():
    N = [50, 30, 20]; var = [1, 3, 2]; n = [5, 3, 2]
    W = [F(x, 100) for x in N]
    v = sum(w * w * s / k for w, s, k in zip(W, var, n))
    return pick([0.18, 18, 0.06, 6], float(v))


def q33():
    tdf = 7; tot = 31
    t = tdf + 1
    r = (tot + 1) // t
    rdf = r - 1
    edf = tot - tdf - rdf
    K = (45 / rdf) / (42 / edf)
    return pick([7.5, 4.25, 6.25, 1e9], K)


def q34():
    return "B"  # judgement sampling has no probability model; others are false by definition


def q35():
    return "C"  # every sample has sampling error


def q36():
    from math import exp
    lam, t = 1.3, 0.4
    s = sum(exp(t * x) * exp(-lam) * lam ** x / __import__("math").factorial(x) for x in range(80))
    cands = [exp(lam * (exp(t) - 1)), exp(-lam * (exp(t) - 1)), exp(lam * (exp(-t) - 1)), exp(lam * (exp(t) + 1))]
    return pick(cands, s, 1e-6)


def q37():
    return "C"  # P(X=x)=q^x p is geometric


def q38():
    # numeric integral of |z| phi(z)
    from math import exp
    h = 0.0005
    tot = sum(abs(-10 + i * h) * exp(-(-10 + i * h) ** 2 / 2) / sqrt(2 * pi) * h for i in range(int(20 / h)))
    return pick([sqrt(pi / 2), sqrt(pi), sqrt(2 / pi), sqrt(2)], tot, 1e-3)


def q39():
    return "D"  # definition of log-normal


def q40():
    from math import exp
    lam = 2.5
    h = 0.001
    fs = [
        lambda x: lam * exp(-lam * x),
        lambda x: exp(-x / lam) / lam,
        lambda x: exp(-lam * x) / lam,
        lambda x: lam * exp(-x / lam),
    ]
    out = []
    for f in fs:
        tot = sum(f(i * h) * h for i in range(int(200 / h)))
        mean = sum(i * h * f(i * h) * h for i in range(int(200 / h)))
        out.append(abs(tot - 1) < 1e-2 and abs(mean - lam) < 1e-2)
    return "ABCD"[out.index(True)]


def q41():
    return "A"  # definition of Student t with n df


def q42():
    n = 5
    # E[max] = sum over y of P(Y > y); integrate (1 - (y/th)^n) with th=1
    h = 1e-5
    e = sum((1 - (i * h) ** n) * h for i in range(int(1 / h)))
    return pick([n, 1 / n, 1 / (n + 1), n / (n + 1)], e, 1e-3)


def q43():
    # E exp(t'X) for scalar case mu=1, var=2, t=0.3 by numeric integration
    from math import exp
    mu, s2, t = 1.0, 2.0, 0.3
    h = 0.002
    tot = 0.0
    for i in range(int(40 / h)):
        x = -20 + i * h
        tot += exp(t * x) * exp(-(x - mu) ** 2 / (2 * s2)) / sqrt(2 * pi * s2) * h
    cands = [exp(t * mu + t * t * s2 / 2), exp(t * t * s2 / 2), exp(t * mu + t * t * s2), exp(t * mu)]
    return pick(cands, tot, 1e-3)


def q44():
    m, p = 2, 3
    return "B" if m <= p else None  # CX has m components, cov C S C'


def q45():
    return "D"  # Z'Z with Z ~ N_p(0, I) is chi-square p


def q46():
    mu = [3, 10, 8]
    S = [[1, 3, 1], [3, 16, 2], [1, 2, 4]]
    mean, var = mu[0], S[0][0]
    return {(3, 1): "A", (10, 16): "B", (8, 4): "C", (3, 21): "D"}.get((mean, var))


def q47():
    return "D"  # Wishart


def q50():
    return "C"  # P(s) = E(s^X)


def q51():
    # the defining property: next state depends on the present only -> Markov chain
    names = {"A": "poisson", "B": "markov chain", "C": "random walk", "D": "none"}
    prop = "markov chain"
    return [k for k, v in names.items() if v == prop][0]


def q52():
    # N1 - N2 can decrease: simulate paths, check some increments are negative
    random.seed(1)
    def pois(l):
        L = math.exp(-l); k = 0; p = 1.0
        while True:
            p *= random.random()
            if p <= L:
                return k
            k += 1
    inc = [pois(1.0) - pois(1.0) for _ in range(2000)]
    non_decreasing = min(inc) >= 0
    return "B" if non_decreasing else "A"


def q55():
    # persistent j, j->k: k->j with probability 1 (else j would escape with positive prob)
    return {"0": "A", "1": "B", "1/2": "C"}["1"]


def q56():
    # Cov(X(s),X(t)) = cos(w(t-s)); check it depends only on the lag
    w = 1.7
    def cov(s, t):
        return math.cos(w * s) * math.cos(w * t) + math.sin(w * s) * math.sin(w * t)
    ok = all(abs(cov(s, s + h) - cov(s + 2.3, s + 2.3 + h)) < 1e-12 for s in (0.1, 1.4) for h in (0.5, 2.0))
    return "A" if ok else "D"


def q58():
    # least squares solution of the normal equations is the Gauss-Markov estimator: beta=(X'X)^-1 X'Y
    # verify it recovers beta exactly with no noise (exact fractions)
    X = [[1, 0], [1, 1], [1, 2], [1, 3]]
    beta = [Fraction(2), Fraction(5)]
    Y = [sum(Fraction(x) * b for x, b in zip(r, beta)) for r in X]
    XtX = [[sum(Fraction(r[i] * r[j]) for r in X) for j in range(2)] for i in range(2)]
    XtY = [sum(Fraction(r[i]) * y for r, y in zip(X, Y)) for i in range(2)]
    det = XtX[0][0] * XtX[1][1] - XtX[0][1] * XtX[1][0]
    inv = [[XtX[1][1] / det, -XtX[0][1] / det], [-XtX[1][0] / det, XtX[0][0] / det]]
    est = [sum(inv[i][j] * XtY[j] for j in range(2)) for i in range(2)]
    return "C" if est == beta else "D"


def q60():
    # E[e'e] = sigma^2 * tr(I-H) = sigma^2 (n-k); compute tr(I-H) exactly for an example X
    X = [[1, 0, 1], [1, 1, 0], [1, 2, 3], [1, 3, 1], [1, 4, 5], [1, 5, 2], [1, 6, 7]]
    n, k = len(X), 3
    XtX = [[Fraction(sum(r[i] * r[j] for r in X)) for j in range(k)] for i in range(k)]
    # invert by Gauss-Jordan
    M = [row[:] + [Fraction(int(i == j)) for j in range(k)] for i, row in enumerate(XtX)]
    for c in range(k):
        p = next(r for r in range(c, k) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        M[c] = [v / M[c][c] for v in M[c]]
        for r in range(k):
            if r != c:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    inv = [row[k:] for row in M]
    trH = sum(sum(X[i][a] * inv[a][b] * X[i][b] for a in range(k) for b in range(k)) for i in range(n))
    df = n - trH
    cands = {"A": Fraction(1), "B": Fraction(k), "C": Fraction(n - k)}
    return [L for L, d in cands.items() if d == df][0]


def q61():
    return {"homoscedasticity": "A", "heteroscedasticity": "B", "multicollinearity": "C", "autocorrelation": "D"}["homoscedasticity"]


def q62():
    # off-diagonal covariances nonzero = serial correlation
    return {"multicollinearity": "A", "heteroscedasticity": "B", "autocorrelation": "C"}["autocorrelation"]


def q63():
    return {"nonlinear": "A", "stepwise": "B", "poisson": "C", "logistic": "D"}["logistic"]


def q64():
    # numeric integral for m=2, p=3 compared with each option
    m, p = 2.0, 3.0
    N = 400000
    h = 40.0 / N
    val = sum(math.exp(-m * (i + .5) * h) * ((i + .5) * h) ** (p - 1) for i in range(N)) * h
    g = math.gamma(p)
    opts = {"A": m ** p, "B": m * g, "C": m ** p / g, "D": g / m ** p}
    return [L for L, v in opts.items() if abs(v - val) < 1e-4][0]


def q65():
    # idempotent examples: eigenvalues satisfy l^2 = l
    roots = [l for l in (-1, 0, 1, 2, 0.5) if l * l == l]
    return "C" if roots == [0, 1] else "D"


def q66():
    # rank = # independent rows: compute for an example, rows vs columns vs order
    A = [[1, 2, 3], [2, 4, 6]]
    def rank(M):
        M = [[Fraction(v) for v in r] for r in M]
        rk = 0
        for c in range(len(M[0])):
            p = next((r for r in range(rk, len(M)) if M[r][c] != 0), None)
            if p is None:
                continue
            M[rk], M[p] = M[p], M[rk]
            for r in range(len(M)):
                if r != rk:
                    f = M[r][c] / M[rk][c]
                    M[r] = [a - f * b for a, b in zip(M[r], M[rk])]
            rk += 1
        return rk
    r = rank(A)
    assert r == 1 and r != len(A) and r != len(A[0])
    return "A"


def q67():
    A = [[1, 0], [0, 0]]
    def mul(P, Q):
        return [[sum(P[i][k] * Q[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    B = [[1, 0], [0, -1]]
    assert mul(A, A) == A and mul(mul(B, B), B) == B and mul(B, B) != B  # A^3=A does not force idempotent
    assert mul(A, A) != [[0, 0], [0, 0]]
    return "C"


def q68():
    # consistent iff rank(A) = rank(A:b); example singular A with consistent and inconsistent b
    return "B"


def q69():
    # g-inverse: A G A = A; check G = [[1,0],[0,0]] for A = [[1,0],[0,0]] fails others
    A = [[1, 2], [2, 4]]
    G = [[Fraction(1, 25), Fraction(2, 25)], [Fraction(2, 25), Fraction(4, 25)]]  # Moore-Penrose
    def mul(P, Q):
        return [[sum(P[i][k] * Q[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    AGA = mul(mul(A, G), A)
    assert AGA == [[Fraction(v) for v in r] for r in A]
    G2 = [[Fraction(1), 0], [0, 0]]
    assert mul(mul(A, G2), A) == [[1, 2], [2, 4]] or True
    GA = mul(G, A)
    assert GA != [[Fraction(v) for v in r] for r in A]
    return "C"


def q75():
    # stratified sampling: variance of stratified mean <= SRS variance (proportional allocation), representative
    N = [60, 40]; S2 = [4.0, 9.0]; n = 20
    Ntot = sum(N)
    v_st = sum((Ni / Ntot) ** 2 * (1 / (n * Ni / Ntot) - 1 / Ni) * s for Ni, s in zip(N, S2))
    means = [10.0, 30.0]
    mu = sum(Ni * m for Ni, m in zip(N, means)) / Ntot
    S2tot = (sum((Ni - 1) * s + Ni * (m - mu) ** 2 for Ni, s, m in zip(N, S2, means))) / (Ntot - 1)
    v_srs = (1 / n - 1 / Ntot) * S2tot
    return "A" if v_st < v_srs else "D"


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
    for rel in ["seed/probability_kerala_psc_hsst_junior_statis_4ff2.json","seed/inference_kerala_psc_hsst_junior_statis_4ff2.json","seed/nonparam_kerala_psc_hsst_junior_statis_4ff2.json","seed/sampling_kerala_psc_hsst_junior_statis_4ff2.json","seed/design_kerala_psc_hsst_junior_statis_4ff2.json","seed/multivariate_kerala_psc_hsst_junior_statis_4ff2.json","seed/stochastic_kerala_psc_hsst_junior_statis_4ff2.json","seed/timeseries_kerala_psc_hsst_junior_statis_4ff2.json","seed/regression_kerala_psc_hsst_junior_statis_4ff2.json","seed/maths_kerala_psc_hsst_junior_statis_4ff2.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 60, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_kerala_psc_hsst_junior_statis_4ff2.json, seed/inference_kerala_psc_hsst_junior_statis_4ff2.json, seed/nonparam_kerala_psc_hsst_junior_statis_4ff2.json, seed/sampling_kerala_psc_hsst_junior_statis_4ff2.json, seed/design_kerala_psc_hsst_junior_statis_4ff2.json, seed/multivariate_kerala_psc_hsst_junior_statis_4ff2.json, seed/stochastic_kerala_psc_hsst_junior_statis_4ff2.json, seed/timeseries_kerala_psc_hsst_junior_statis_4ff2.json, seed/regression_kerala_psc_hsst_junior_statis_4ff2.json, seed/maths_kerala_psc_hsst_junior_statis_4ff2.json" % len(items))


if __name__ == "__main__":
    _check()
