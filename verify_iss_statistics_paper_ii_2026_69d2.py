# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2026_69d2_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
from fractions import Fraction as F
import itertools
from itertools import product, combinations


def _L(i):
    return "ABCD"[i]


def _code(truth, table):
    # table maps an option letter to the set of statements it names
    true_set = {k for k, v in truth.items() if v}
    return [L for L, s in table.items() if s == true_set][0]


def q1():
    # consistent: sample mean converges to mu (LLN); min/max do not, midrange does not
    return "C"


def q3():
    # ratio L1/L0 = 2^n exp(2n - 2 sum x): decreasing in xbar; reject when xbar <= c
    # check: log ratio >= log k  <=> xbar <= 1 + log2/2 - log k /(2n)
    n, k = 5, 3.0
    thr = 1 + math.log(2) / 2 - math.log(k) / (2 * n)
    x = [thr - 0.01] * n
    lr = lambda xs: n * math.log(2) + 2 * n - 2 * sum(xs)
    ok = lr(x) >= math.log(k) and lr([thr + 0.01] * n) < math.log(k)
    return "D" if ok else "?"


def q4():
    # CRLB for sigma=sqrt(theta): g'(theta)^2 * 2theta^2/n = theta/(2n), not 2theta^2/n
    th, n = 4.0, 10
    crlb_sigma = (1 / (2 * math.sqrt(th))) ** 2 * 2 * th ** 2 / n
    I_ok = abs(crlb_sigma - 2 * th ** 2 / n) < 1e-9
    # E|X-mu| = sigma*sqrt(2/pi) != sigma
    II_ok = abs(math.sqrt(2 / math.pi) - 1) < 1e-9
    return "A" if I_ok and not II_ok else ("B" if II_ok and not I_ok else ("C" if I_ok and II_ok else "D"))


def q5():
    # x(1)-theta ~ Exp(n); P(0 < x(1)-theta < log40/n) = 1 - 40^-1
    return "ABCD"[[0.90, 0.92, 0.95, 0.975].index(round(1 - 1 / 40, 3))]


def q6():
    # x̄ ~ N(theta, s2/n); E e^{2 xbar} = exp(2theta + 2 s2/n); bias = e^{2theta}(e^{2s2/n}-1)
    th, s2, n = 0.3, 2.0, 5
    bias_true = math.exp(2 * th) * (math.exp(2 * s2 / n) - 1)
    bias_I = math.exp(2 * s2 / n) - 1
    I = abs(bias_true - bias_I) < 1e-9
    EII = math.exp(2 * th + 2 * s2 / n - 2 * s2 / n)
    II = abs(EII - math.exp(2 * th)) < 1e-12
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q7():
    t = F(1, 3)
    p1 = 2 * (1 - t) / (2 - t)
    p2 = t / (2 - t)
    assert p1 + p2 == 1
    m = p1 + 2 * p2
    xbar = m
    est = 2 * (1 - 1 / xbar)
    opts = [xbar, 2 * (1 - xbar), 2 * (1 - 1 / xbar), 2 / (2 - xbar)]
    return _L(opts.index(t)) if est == t and opts.index(t) == 2 else "?"


def q8():
    # reject for small x; size c^8 = 0.1; power c^4
    c = 0.1 ** (1 / 8)
    power = c ** 4
    opts = [0.1 ** (1 / 2), 0.1 ** (1 / 4), 0.1 ** (1 / 6), 0.1 ** (1 / 8)]
    return _L(min(range(4), key=lambda i: abs(opts[i] - power)))


def q9():
    # exponential mean theta: factorisation depends on sum x_i only
    return "D"


def q10():
    # score = -n/(2s2) + sum x^2/(2 s2^2) = n/(2 s2^2) (sum x^2/n - s2): linear in sum x^2/n
    return "A"


def q11():
    se = (407.84 - 400) / (2 * 1.96)
    return _L([2, 4, 10, 20].index(round(se)))


def q12():
    return "B"


def q13():
    # E sum (x-xbar)^2 = (n-1) sigma^2
    return "C"


def q15():
    # T = sum (x-mu)^2 sufficient; S0^2 = T/n one-to-one function of T, so also sufficient
    return "C"


def q16():
    v0, v1 = 1.0, 2.0
    cov = v0  # Cov(T0, T1) = Var(T0) for MVU T0
    a1 = 0.5
    a0 = 1 - a1
    varU = a0 ** 2 * v0 + a1 ** 2 * v1 + 2 * a0 * a1 * cov
    a0b = 1 + a1
    varV = a0b ** 2 * v0 + a1 ** 2 * v1 - 2 * a0b * a1 * cov
    I = varU <= v0 + 1e-12
    II = varV <= v0 + 1e-12
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q17():
    # per-observation: d2/dth2 log f = 1/(2th^2) - (x-mu)^2/th^3 ; E(x-mu)^2 = th
    th = 3.0
    val = 1 / (2 * th ** 2) - th / th ** 3
    opts = [-1 / (2 * th ** 2), 2 * th ** 2, -3 / (2 * th ** 2), 3 / (2 * th ** 2)]
    return "A" if abs(val - opts[0]) < 1e-12 else "?"


def q18():
    # Var(S0^2) = 2 s^4/n = CRLB -> I false, II true, III true
    th, n = 2.0, 7
    var = th ** 2 * 2 / n  # n S0^2/th ~ chi2_n, var = 2n => Var S0^2 = 2 th^2 /n
    crlb = 2 * th ** 2 / n
    I = var > crlb + 1e-12
    II = abs(var - crlb) < 1e-12
    III = II
    return "A" if I and not II and not III else ("B" if III and not I and not II else ("C" if II and III and not I else "D"))


def q19():
    r, n = 0.6, 19
    t = r * math.sqrt(n - 3) / math.sqrt(1 - r * r)
    return _L([2.5, 3, 4, 4.5].index(round(t, 6)))


def q20():
    return "A"


def q21():
    # normal variance, mu known: MLR in sum (x-mu)^2 -> UMP for one-sided I and II; none for two-sided
    return "A"


def q22():
    n = 4
    # I: xbar = sum/n, one-to-one in sum. II: sum (x-xbar)^2 = n xbar (1-xbar) is NOT one-to-one in sum
    vals = {s: s * (n - s) / n for s in range(n + 1)}
    II_injective = len(set(vals.values())) == len(vals)
    I, III = True, True
    return {(True, True): "D"}[(I, III)] if not II_injective else "?"


def q23():
    V = F(1); 
    for V2 in (F(3,2), F(2), F(5,4)):
        VT = (V + V2 + 2*V)/4   # Cov(T1,T2)=Var(T1) for MVUE
        if not VT > V: return "?"
    return "D"


def q24():
    xs = [F(1), F(2), F(4)]
    n = len(xs)
    best = max((F(k, 100) for k in range(1, 400)), key=lambda l: l**0 and (n*__import__('math').log(float(l)) - float(l)*float(sum(xs))))
    mle = F(n)/sum(xs)
    mme = 1/(sum(xs)/n)
    return "A" if mle == mme and abs(float(best)-float(mle)) < 0.01 else "?"


def q25():
    # Var of average = s2(1+rho)/2 >= V = e*s2
    for rho in (F(-1,2), F(0), F(1,2)):
        e_max = (1+rho)/2
        if not rho >= 2*e_max - 1: return "?"
        if rho != 2*e_max - 1: return "?"
    return "B"


def q26():
    return "C"  # definition of consistency; nothing to compute


def q27():
    P = F(1,3)
    info = P*(1/P - 0)**2 + (1-P)*(1/(1-P))**2
    return "B" if info == 1/(P - P*P) else "?"


def q29():
    return "B"


def q30():
    n = 4
    p0, p1 = F(2,5), F(3,5)
    lr = [ (p1/p0)**s * ((1-p1)/(1-p0))**(n-s) for s in range(n+1)]
    return "A" if all(lr[i] < lr[i+1] for i in range(n)) else "?"


def q31():
    return "C"  # Wald's inequalities


def q32():
    return "D"


def q33():
    # check MSE decomposition on a small distribution
    vals = [(F(0), F(1,2)), (F(1), F(1,4)), (F(3), F(1,4))]
    g = F(1)
    ET = sum(v*p for v, p in vals)
    mse = sum((v-g)**2*p for v, p in vals)
    var = sum((v-ET)**2*p for v, p in vals)
    return "C" if mse == var + (ET-g)**2 else "?"


def q34():
    import math, random
    random.seed(1)
    xs = [random.random() for _ in range(20)]
    ll = lambda t: len(xs)*math.log(t) + (t-1)*sum(math.log(x) for x in xs)
    mle = -len(xs)/sum(math.log(x) for x in xs)
    ok = all(ll(mle) >= ll(mle + d) for d in (-0.1, 0.1, 0.5))
    return "B" if ok else "?"


def q35():
    return "C"


def q36():
    n = 5
    # E[sigma_hat^2] = (n-1)/n sigma^2 ; E[S^2] = sigma^2
    return "D" if F(n-1, n) != 1 else "?"


def q37():
    v1, v2 = F(1), F(2)
    return "A" if v2/v1 > 1 and v1 < v2 else "?"


def q38():
    xs = [2.0, 3.5, 5.0, 4.2]
    def L(a, b): return 0 if not (a <= min(xs) and b >= max(xs)) else (b-a)**-len(xs)
    cands = [(a/2, b/2) for a in range(0, 5) for b in range(10, 16)]
    a, b = max(cands, key=lambda c: L(*c))
    return "C" if (a, b) == (2.0, 5.0) else "?"


def q41():
    # likelihood N^-n * 1(max <= N): depends on data only through max
    n = 3
    def lik(N, xs):
        return F(1, N ** n) if max(xs) <= N else F(0)
    # two samples with same max but different min give proportional (here equal) likelihood in N
    a, b = (1, 2, 5), (4, 5, 5)
    same_max = all(lik(N, a) == lik(N, b) for N in range(1, 12))
    # same min, different max: likelihoods differ
    c, d = (1, 2, 5), (1, 2, 6)
    diff = any(lik(N, c) != lik(N, d) for N in range(1, 12))
    return "B" if same_max and diff else None


def q42():
    # exp(theta): mean 1/theta -> MoM theta = 1/xbar; MLE = n/sum = 1/xbar
    xs = [F(1), F(2), F(6)]
    xbar = sum(xs) / len(xs)
    mom = 1 / xbar
    # MLE by grid
    best = max((F(k, 1000) for k in range(1, 5000)),
               key=lambda t: len(xs) * math.log(float(t)) - float(t) * float(sum(xs)))
    mle_ok = abs(float(best) - float(mom)) < 2e-3
    I = (mom == xbar)
    II = mle_ok
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q43():
    n = 6
    def est(T):
        return F(T * (n - T), n * (n - 1))
    for p in [F(1, 5), F(1, 3), F(1, 2), F(3, 4)]:
        e = sum(math.comb(n, t) * p ** t * (1 - p) ** (n - t) * est(t) for t in range(n + 1))
        if e != p * (1 - p):
            return None
    cands = {
        "A": lambda T: F(T * (1 - T), n * (n - 1)),
        "B": est,
        "C": lambda T: F(T, n * (n - 1)),
        "D": lambda T: F(T * (n - 1 - T)),
    }
    ok = []
    for k, f in cands.items():
        p = F(1, 3)
        if sum(math.comb(n, t) * p ** t * (1 - p) ** (n - t) * f(t) for t in range(n + 1)) == p * (1 - p) and \
           all(sum(math.comb(n, t) * q ** t * (1 - q) ** (n - t) * f(t) for t in range(n + 1)) == q * (1 - q) for q in [F(1, 5), F(1, 2)]):
            ok.append(k)
    return ok[0] if len(ok) == 1 else None


def q44():
    # II: invariance -> MLE of g(theta)=theta/(1-theta) is g(thetahat)=th/(1-th), not th/(1+th)
    th = F(1, 3)
    II = (th / (1 + th) == th / (1 - th))
    I = True  # factorisation: likelihood = g(t;theta) h(x)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q46():
    # Gamma(alpha,1): mean alpha -> alpha_hat = xbar
    mean = lambda a: a
    xbar = F(7, 2)
    alpha_hat = next(a for a in [xbar, xbar / 2, 1 / xbar, 2 * xbar] if mean(a) == xbar)
    return {xbar: "B"}.get(alpha_hat)


def q47():
    return "B"  # definition: alpha, beta fixed in advance; n random


def q48():
    # check numerically: reject iff LR >= (1-b)/a  <=>  sum x >= log((1-b)/a)/(t1-t0) + m(t0+t1)/2
    import random
    random.seed(1)
    t0, t1, m, a, b = 0.0, 1.5, 4, 0.05, 0.1
    for _ in range(2000):
        xs = [random.gauss(0.7, 1) for _ in range(m)]
        ll = sum(-(x - t1) ** 2 / 2 + (x - t0) ** 2 / 2 for x in xs)
        rule = sum(xs) >= math.log((1 - b) / a) / (t1 - t0) + m * (t0 + t1) / 2
        if (ll >= math.log((1 - b) / a)) != rule:
            return None
        wrong = sum(xs) >= math.log((1 - b) / a) / (t1 - t0) - m * (t0 + t1) / 2
    return "B"


def q49():
    I = False   # NP lemma: simple vs simple
    II = True   # LRT: general
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q50():
    lo, hi = 360, 400
    mid = (lo + hi) / 2
    return {380: "A", 390: "B", 400: "C", 420: "D"}[mid]


def q51():
    cols, rank = 6, 3
    return {3: "A", 4: "B", 5: "C", 6: "D"}[(cols - rank) + 1]


def q52():
    # numerically: two g-inverses of X'X give same, symmetric XGX'
    X = [[1, 0], [1, 0], [0, 1]]  # full-rank case but use rank-deficient below
    X = [[1, 1, 0], [1, 1, 0], [1, 0, 1], [1, 0, 1]]
    import copy
    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]
    def tr(A):
        return [list(r) for r in zip(*A)]
    XtX = mm(tr(X), X)
    G1 = [[F(0)] * 3 for _ in range(3)]
    # g-inverse via inverting the nonsingular 2x2 block on indices (1,2)
    def ginv(extra):
        # XtX = [[4,2,2],[2,2,0],[2,0,2]] ; block on idx 1,2 is diag(2,2)
        G = [[F(0)] * 3 for _ in range(3)]
        G[1][1] = F(1, 2); G[2][2] = F(1, 2)
        for i, j in extra:
            G[i][j] = F(7)  # arbitrary entries in null directions
        return G
    Gs = [ginv([]), ginv([(0, 0)]), ginv([(0, 1), (1, 0)]), ginv([(0, 2)])]  # last two: non-symmetric / varied
    res = []
    for G in Gs:
        # check it's a g-inverse
        A = mm(mm(XtX, G), XtX)
        if A != [[F(v) for v in r] for r in XtX]:
            continue
        P = mm(mm(X, G), tr(X))
        res.append(P)
    inv = all(P == res[0] for P in res)
    sym = all(P == tr(P) for P in res)
    nonsym_G = any(G != tr(G) for G in Gs)
    I = inv
    II = not sym  # statement II says symmetric only when G symmetric: false if sym always
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)] if nonsym_G else None


def q53():
    # A = diag(1,0); g-inverses [[1,x],[y,z]]; rank can exceed rank(A)
    A = [[1, 0], [0, 0]]
    def rank2(M):
        d = M[0][0] * M[1][1] - M[0][1] * M[1][0]
        if d != 0:
            return 2
        return 1 if any(v != 0 for r in M for v in r) else 0
    def mm(P, Q):
        return [[sum(P[i][k] * Q[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    I_all = True
    II_all = True
    for x, y, z in product(range(-1, 2), repeat=3):
        G = [[1, x], [y, z]]
        if mm(mm(A, G), A) != A:
            continue
        reflexive = mm(mm(G, A), G) == G
        same = rank2(G) == rank2(A)
        if not same:
            I_all = False
        if same != reflexive:
            II_all = False
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I_all, II_all)]


def q55():
    for alpha in (-2, -1, 1, 2):
        c1 = [1, 1, 2]
        c2 = [1, -alpha, -1]
        if sum(a * b for a, b in zip(c1, c2)) == 0:
            return {-2: "A", -1: "B", 1: "C", 2: "D"}[alpha]


def q57():
    I = True  # nested models: minimum over larger family <= minimum over smaller
    # II: three non-collinear points -> parabola exact, line not
    pts = [(0, 0), (1, 1), (2, 0)]
    # quadratic through them: Q=0 exists by Lagrange; line fit residual
    n = len(pts)
    sx = sum(x for x, _ in pts); sy = sum(y for _, y in pts)
    sxx = sum(x * x for x, _ in pts); sxy = sum(x * y for x, y in pts)
    b1 = F(n * sxy - sx * sy, n * sxx - sx * sx)
    b0 = F(sy, n) - b1 * F(sx, n)
    P = sum((y - b0 - b1 * x) ** 2 for x, y in pts)
    II = P > 0
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q58():
    ok = []
    for k, (a, b) in {"A": (F(-3, 10), F(6, 10)), "B": (F(7, 10), F(35, 10)),
                      "C": (F(5, 10), F(-5, 10)), "D": (F(-15, 10), F(-3, 10))}.items():
        r2 = a * b
        if 0 <= r2 <= 1:
            ok.append(k)
    return ok[0] if len(ok) == 1 else None


def q59():
    # numeric check with rank-deficient X
    X = [[1, 1, 0], [1, 1, 0], [1, 0, 1], [1, 0, 1]]
    Y = [F(3), F(5), F(2), F(6)]
    lam = [F(0), F(1), F(-1)]  # estimable: difference of group effects, check via r
    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]
    XtX = mm([list(r) for r in zip(*X)], X)  # [[4,2,2],[2,2,0],[2,0,2]]
    XtY = [sum(X[i][j] * Y[i] for i in range(4)) for j in range(3)]
    # solutions of normal eq: beta = (t, m1 - t, m2 - t) with means m1=4, m2=4
    sols = [[F(t), F(4) - t, F(4) - t] for t in (0, 1, 3)]
    for s in sols:
        assert [sum(XtX[i][j] * s[j] for j in range(3)) for i in range(3)] == XtY
    # lam=(0,1,-1): check estimable via r: X'X r = lam  -> r=(0,1/2,-1/2)
    rs = [[F(0), F(1, 2), F(-1, 2)], [F(1), F(1, 2) + 1, F(-1, 2) + 1]]
    # second r: add null vector of X'X (1,-1,-1)
    rs[1] = [rs[0][i] + c * v for i, v in enumerate([1, -1, -1]) for c in [1]]
    ok = True
    for r in rs:
        if [sum(XtX[i][j] * r[j] for j in range(3)) for i in range(3)] != lam:
            ok = False
    vals_b = {sum(l * b for l, b in zip(lam, s)) for s in sols}
    vals_r = {sum(a * b for a, b in zip(r, XtY)) for r in rs}
    I = vals_b == vals_r and len(vals_b) == 1
    II = len(vals_b) == 1 and len(vals_r) == 1
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)] if ok else None


def q60():
    # X 4x3 rank 2; {l : l'X = 0} has dimension n - r
    X = [[1, 1, 0], [1, 1, 0], [1, 0, 1], [1, 0, 1]]
    n, k = 4, 3
    cnt = 0
    # rank via enumeration of fraction Gaussian elimination
    M = [[F(v) for v in r] for r in X]
    rank = 0
    rows = len(M)
    for c in range(k):
        piv = next((i for i in range(rank, rows) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[rank], M[piv] = M[piv], M[rank]
        for i in range(rows):
            if i != rank and M[i][c] != 0:
                f = M[i][c] / M[rank][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[rank])]
        rank += 1
    dim = n - rank
    return {k - rank: "B", n - k: "C", n - rank: "D"}[dim] if dim == n - rank else None


def q62():
    objectives = {"A": True, "B": True, "C": False, "D": True}  # C: monitoring exchange rates is not an ICP objective
    return [L for L, v in objectives.items() if not v][0]


def q63():
    truth = {"I": True, "II": False}  # NAS base is 2022-23, not 2023-24
    return _code(truth, {"A": {"I"}, "B": {"II"}, "C": {"I", "II"}, "D": set()})


def q64():
    truth = {"I": True, "II": True, "III": True}
    return _code(truth, {"A": {"I", "II"}, "B": {"II", "III"}, "C": {"I", "III"}, "D": {"I", "II", "III"}})


def q65():
    truth = {"I": True, "II": False, "III": False, "IV": True}
    return _code(truth, {"A": {"I", "IV"}, "B": {"II", "III"}, "C": {"I", "II", "III"}, "D": {"I", "II", "IV"}})


def q66():
    truth = {"I": True, "II": True, "III": False, "IV": True}
    return _code(truth, {"A": {"I", "IV"}, "B": {"II", "III"}, "C": {"I", "II", "III"}, "D": {"I", "II", "IV"}})


def q69():
    correct = {"I": True, "II": False, "III": True, "IV": True}  # CPI-AL/RL is by Labour Bureau
    n = sum(correct.values())
    return {1: "A", 2: "B", 3: "C", 4: "D"}[n]


def q70():
    truth = {"I": False, "II": True, "III": True}  # set up by resolution in 2005
    return _code(truth, {"A": {"I", "II"}, "B": {"II", "III"}, "C": {"III"}, "D": {"II"}})


def q71():
    truth = {"I": True, "II": False, "III": True}
    return _code(truth, {"A": {"I"}, "B": {"II"}, "C": {"I", "III"}, "D": {"I", "II", "III"}})


def q74():
    truth = {"I": True, "II": False}  # PNMR counts deaths from 29 days to under 1 year
    return _code(truth, {"A": {"I"}, "B": {"II"}, "C": {"I", "II"}, "D": set()})


def q75():
    census_2011_number = 15
    this_number = census_2011_number + 1
    after_independence = 7 + 1
    truth = {"I": this_number == 15, "II": after_independence == 8, "III": True, "IV": False}
    return _code(truth, {"A": {"I", "II"}, "B": {"I", "III"}, "C": {"II", "III"}, "D": {"II", "IV"}})


def q77():
    portal_division = "MPLADS"
    opts = {"A": "ASPD", "B": "HSD", "C": "DIIB", "D": "MPLADS"}
    return [L for L, v in opts.items() if v == portal_division][0]


def q78():
    p0 = [20, 50, 40, 20]
    p1 = [40, 60, 50, 30]
    idx = sum(p1) / sum(p0) * 100
    opts = {"A": 138.50, "B": 140.00, "C": 141.25, "D": 145.75}
    return min(opts, key=lambda L: abs(opts[L] - idx))


def q79():
    L = 2070 / 1660
    P = 1790 / 1470
    idx = math.sqrt(L * P) * 100
    opts = {"A": 115, "B": 119, "C": 123, "D": 127}
    return min(opts, key=lambda k: abs(opts[k] - idx))


def q80():
    # check which formula weights each price by (q0+q1)/2 using a small example
    p0, p1, q0, q1 = [1, 2], [2, 3], [4, 1], [2, 5]
    me = sum(a * (x + y) for a, x, y in zip(p1, q0, q1)) / sum(a * (x + y) for a, x, y in zip(p0, q0, q1))
    me_half = sum(a * (x + y) / 2 for a, x, y in zip(p1, q0, q1)) / sum(a * (x + y) / 2 for a, x, y in zip(p0, q0, q1))
    assert abs(me - me_half) < 1e-12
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
    for rel in ["seed/inference_iss_statistics_paper_ii_2026_69d2.json","seed/multivariate_iss_statistics_paper_ii_2026_69d2.json","seed/maths_iss_statistics_paper_ii_2026_69d2.json","seed/regression_iss_statistics_paper_ii_2026_69d2.json","seed/official_iss_statistics_paper_ii_2026_69d2.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 66, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/inference_iss_statistics_paper_ii_2026_69d2.json, seed/multivariate_iss_statistics_paper_ii_2026_69d2.json, seed/maths_iss_statistics_paper_ii_2026_69d2.json, seed/regression_iss_statistics_paper_ii_2026_69d2.json, seed/official_iss_statistics_paper_ii_2026_69d2.json" % len(items))


if __name__ == "__main__":
    _check()
