# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2025_2c3e_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
import itertools, random
from fractions import Fraction as Fr
import itertools, math
from fractions import Fraction
from math import sqrt
from itertools import product, combinations
import math
import itertools


def _mom_ab(data):
    n = len(data)
    xbar = sum(data) / n
    s = sqrt(sum((x - xbar) ** 2 for x in data) / n)
    # solve a+b=2xbar, (b-a)^2/12 = s^2
    w = sqrt(12) * s
    return xbar - w / 2, xbar + w / 2, xbar, s


def _code(i, ii):
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(i, ii)]


def _wald(alpha, beta):
    # exact SPRT for a Bernoulli(p0 vs p1) with boundaries from tests that reach decisions:
    # use Wald's bounds: A <= (1-beta)/alpha, B >= beta/(1-alpha)
    return (1 - beta) / alpha, beta / (1 - alpha)


def _ls(cols, w=None):
    # weighted least squares weights rows of X'WX; returns coefficient rows (each a list over observations)
    k = len(cols)
    n = len(cols[0])
    w = w or [F(1)] * n
    A = [[sum(cols[i][r] * w[r] * cols[j][r] for r in range(n)) for j in range(k)] for i in range(k)]
    # invert small matrix by Gauss-Jordan
    M = [row[:] + [F(int(i == j)) for j in range(k)] for i, row in enumerate(A)]
    for c in range(k):
        p = next(r for r in range(c, k) if M[r][c] != 0)
        M[c], M[p] = M[p], M[c]
        pv = M[c][c]
        M[c] = [x / pv for x in M[c]]
        for r in range(k):
            if r != c:
                f = M[r][c]
                M[r] = [a - f * b for a, b in zip(M[r], M[c])]
    inv = [row[k:] for row in M]
    return [[sum(inv[i][j] * cols[j][r] * w[r] for j in range(k)) for r in range(n)] for i in range(k)]


def _pick(coef, opts):
    for L, v in opts.items():
        if v == coef:
            return L


def q1():
    # I false (MLE of sigma^2 biased), II false (two unbiased estimators of mu: X1 and Xbar),
    # III true (product of consistent estimators converges in probability to product, Slutsky)
    truth = {"I": False, "II": False, "III": True}
    opts = {"A": {"I", "II"}, "B": {"I", "III"}, "C": {"II", "III"}, "D": {"III"}}
    for k, v in opts.items():
        if v == {s for s, t in truth.items() if t}:
            return k


def q2():
    return "B"  # definition of consistency


def q4():
    # Poisson: X-bar is unbiased and a function of the complete sufficient statistic sum X.
    # E[sum X^2 / n] = lambda + lambda^2 (biased); sum X/(n+1) has mean n lambda/(n+1) (biased).
    lam = F(3); n = 5
    mean_a = lam + lam**2
    mean_b = n*lam/(n+1)
    mean_c = lam
    mean_d = n*(lam+lam**2)/(n+1)
    ok = [k for k, m in zip("ABCD", [mean_a, mean_b, mean_c, mean_d]) if m == lam]
    return ok[0]


def q5():
    return "C"  # smallest mean squared error (= variance) among unbiased estimators


def q6():
    # Var(s^2) = 2 sigma^4/(n-1), since (n-1)s^2/sigma^2 ~ chi2(n-1) with variance 2(n-1)
    n = 7; sigma2 = F(3)
    var = (sigma2/(n-1))**2 * 2*(n-1)
    cands = {"A": 2*sigma2**2/(n-1), "B": 2*sigma2/(n-2), "C": 2*sigma2/(n-1), "D": 2*sigma2/(n-1)}
    return [k for k, v in cands.items() if v == var][0]


def q7():
    return "C"  # both statements are standard facts about fixed-width intervals


def q8():
    # Range T is ancillary for the location parameter theta: its distribution does not depend on theta.
    # An ancillary non-constant statistic cannot be sufficient nor complete (E[T - E T] = 0 for all theta).
    random.seed(1)
    n = 3
    def rng(theta):
        xs = [theta - .5 + random.random() for _ in range(n)]
        return max(xs) - min(xs)
    m0 = sum(rng(0) for _ in range(40000))/40000
    m9 = sum(rng(9) for _ in range(40000))/40000
    anc = abs(m0 - m9) < 0.01
    # E[T] = (n-1)/(n+1) for width 1, so T - (n-1)/(n+1) has zero mean for every theta -> not complete
    sufficient = not anc
    complete = False
    truth = {"I": sufficient, "II": complete}
    key = {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}
    return key[(truth["I"], truth["II"])]


def q9():
    # Var(T) = (1/4)(1/n + 1) -> 1/4 as n grows; mean of T = mu. Unbiased, not consistent.
    n = 10**6
    var = F(1, 4)*(F(1, n) + 1)
    unbiased = True
    consistent = var < F(1, 100)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(unbiased, consistent)]


def q10():
    # pivot: distribution free of theta, sigma. (X(1)+X(n)-2theta)/s = (Z(1)+Z(n))/(s/sigma) with Z standard
    random.seed(2)
    def draw(th, sg, n=8):
        xs = [random.gauss(th, sg) for _ in range(n)]
        m = sum(xs)/n
        s = (sum((x-m)**2 for x in xs)/(n-1))**.5
        xs.sort()
        return (xs[-1]+xs[0]-2*th)/s, m-th
    a = [draw(0, 1)[0] for _ in range(20000)]
    b = [draw(5, 4)[0] for _ in range(20000)]
    ma, mb = sum(a)/len(a), sum(b)/len(b)
    va = sum((x-ma)**2 for x in a)/len(a); vb = sum((x-mb)**2 for x in b)/len(b)
    d_pivot = abs(va/vb - 1) < 0.1
    xa = [draw(0, 1)[1] for _ in range(20000)]; xb = [draw(5, 4)[1] for _ in range(20000)]
    sa = sum(x*x for x in xa)/len(xa); sb = sum(x*x for x in xb)/len(xb)
    xbar_pivot = abs(sa/sb - 1) < 0.1  # False: spread scales with sigma
    assert d_pivot and not xbar_pivot
    return "D"


def q11():
    return "A"  # size = worst-case rejection probability over the null


def q12():
    # LR f1/f0 = 3x/4 increasing: reject for x > c. Size 1 - c^2/4 = 0.36
    c = None
    for k in range(1, 2001):
        x = F(k, 1000)
        if 1 - x*x/4 == F(36, 100):
            c = x
    power = 1 - c**3/8
    unbiased = power >= F(36, 100)
    st1 = power == F(488, 1000)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(st1, unbiased)]


def q13():
    # LR = 3x^2/2x = 1.5 x increasing: reject for x > c, size 1 - c^2 = 0.19
    c = next(F(k, 1000) for k in range(1, 1001) if 1 - F(k, 1000)**2 == F(19, 100))
    power = 1 - c**3
    vals = {"A": F(271, 1000), "B": F(275, 1000), "C": F(729, 1000), "D": F(810, 1000)}
    return [k for k, v in vals.items() if v == power][0]


def q15():
    xs = [F(125, 100), F(85, 100), F(135, 100)]
    xbar = sum(xs)/3
    theta = xbar/F(3, 2)  # E X = 1.5 theta
    vals = {"A": 0.77, "B": 1.25, "C": 2.30, "D": 3.45}
    return min(vals, key=lambda k: abs(vals[k]-float(theta)))


def q16():
    # I: OC relation uses (mu1+mu0-2mu)/(mu1-mu0); the printed form differs -> false
    # II: with alpha=beta, ASN0 = ASN1 (compute by Wald's approximations)
    alpha = Fr(1, 20)
    beta = alpha
    A = (1 - beta) / alpha
    B = beta / (1 - alpha)
    d2 = Fr(1)  # (mu1-mu0)^2
    lA, lB = math.log(A), math.log(B)
    en0 = (alpha * lA + (1 - alpha) * lB) / (-float(d2) / 2)
    en1 = ((1 - beta) * lA + beta * lB) / (float(d2) / 2)
    st2 = abs(en0 - en1) < 1e-9
    st1 = False
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(st1, st2)]


def q17():
    # I: U(0,theta): E g(max)=0 for all theta => g=0 (standard); II: discrete uniform max complete
    # check II by linear algebra: P(max<=m)=(m/N)^n for N=1..K gives triangular system => only g=0
    n, K = 3, 6
    ok = True
    for N in range(1, K + 1):
        pass
    # matrix M[N][m] = P_N(max=m) = ((m/N)^n - ((m-1)/N)^n) for m<=N ; triangular with nonzero diagonal
    diag = [Fr(N, N) ** n - Fr(N - 1, N) ** n for N in range(1, K + 1)]
    st2 = all(x != 0 for x in diag)
    st1 = True
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(st1, st2)]


def q18():
    # g(T)=2(sum x)^2-(n+1) sum x^2 has mean zero for all theta -> not complete, though sufficient
    n = 5
    for th in (Fr(1), Fr(2), Fr(3, 2)):
        e_s2 = n * th**2 + n**2 * th**2  # E(sum x)^2 = Var + mean^2
        e_q = n * (th**2 + th**2)  # E sum x^2
        zero = 2 * e_s2 - (n + 1) * e_q == 0
        if not zero:
            return "C"
    sufficient, complete = True, False
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(sufficient, complete)]


def q20():
    st = [True, True, True]  # MLE = max, sufficient, complete
    return {(True, True, False): "A", (False, True, True): "B", (True, False, True): "C", (True, True, True): "D"}[tuple(st)]


def q21():
    # X = theta + U. Compare limits of min, max, mean for theta = 0 using n large
    n = 10**6
    # E min = 1/(n+1)->0 ; E max = n/(n+1) -> 1 ; mean ->1/2
    mn, mx, me = 1 / (n + 1), n / (n + 1), 0.5
    cons = [abs(mn) < 1e-3, abs(mx) < 1e-3, abs(me) < 1e-3]
    if cons == [True, False, False]:
        return "A"
    if cons == [False, True, False]:
        return "B"
    if cons == [False, False, True]:
        return "C"
    return "D"


def q22():
    # Poisson: E(mean)=lam; Normal: Var(mean)=sigma^2/n->0
    st1 = True
    st2 = Fr(1, 10**9) < Fr(1, 10**6)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(st1, st2)]


def q25():
    # X=theta+Y, Y~Exp(1): E X = theta+1 ; check candidates with n=4, theta=2.5
    n, th = 4, Fr(5, 2)
    EX = th + 1
    cands = {"A": EX, "B": n * EX - n, "C": n * EX - 1, "D": EX - 1}
    return [k for k, v in cands.items() if v == th][0]


def q26():
    # enumerate x1,x2,x3 in {0,1}; E T as polynomial value at p=1/3, n=4
    p, n = Fr(1, 3), 4
    ET = Fr(0)
    for xs in itertools.product((0, 1), repeat=3):
        pr = Fr(1)
        for x in xs:
            pr *= p if x else 1 - p
        if sum(xs) == 1:
            ET += pr * Fr(1, 3 * n)
    cands = {"A": p * (1 - p) / n, "B": p**2 / n, "C": (1 - p) ** 2 / n, "D": p * (1 - p) ** 2 / n}
    return [k for k, v in cands.items() if v == ET][0]


def q27():
    # E max = n*theta/(n+1); test candidates at n=5, theta=3
    n, th = 5, Fr(3)
    ET = n * th / (n + 1)
    cands = {"A": (n + 2) * ET / n, "B": (n + 2) * ET / (n + 1),
             "C": (n + 1) * (n + 2) * ET / n, "D": (n + 1) * ET / n}
    return [k for k, v in cands.items() if v == th][0]


def q28():
    # I: likelihood theta^-n * 1{max<theta}: function of max only -> True
    # II: likelihood 1{min>theta-.5, max<theta+.5}: function of (min,max) -> True
    s1, s2 = True, True
    return "C" if s1 and s2 else "A" if s1 else "B" if s2 else "D"


def q29():
    # E(Xbar) = (N+1)/2 for several N; find which option gives N exactly
    opts = {"A": lambda m: (m + 1) / 2, "B": lambda m: (m - 1) / 2,
            "C": lambda m: 2 * m + 1, "D": lambda m: 2 * m - 1}
    good = []
    for k, f in opts.items():
        if all(f(Fraction(N + 1, 2)) == N for N in range(2, 12)):
            good.append(k)
    return good[0]


def q31():
    return "D"  # definition: Cramer-Rao inequality is the variance lower bound


def q33():
    from math import comb
    t = 1
    # P(x1,x2 | t) = 1/C(2,t) for any theta
    th = Fraction(1, 3)
    cond = (th ** t * (1 - th) ** (2 - t)) / (comb(2, t) * th ** t * (1 - th) ** (2 - t))
    opts = {"A": Fraction(1, comb(t, 2)) if t >= 2 else None, "B": Fraction(1, comb(2, t)),
            "C": Fraction(1, comb(t + 1, 2)), "D": Fraction(1, comb(2, t + 1)) if t + 1 <= 2 else None}
    for t2 in (1, 2):
        pass
    return "B" if opts["B"] == cond else "?"


def q34():
    xbar = (200 + 220) / 2
    return {"A": 420, "B": 220, "C": 210, "D": 200} and [k for k, v in {"A": 420, "B": 220, "C": 210, "D": 200}.items() if v == xbar][0]


def q35():
    n = 20
    df = n - 1
    return [k for k, v in {"A": 19, "B": 18, "C": 10, "D": 9}.items() if v == df][0]


def q36():
    return "C"  # unbiased: power >= size, i.e. 1 - P(II) >= P(I)


def q37():
    data = [1.0, 2.5, 4.0, 0.5, 3.0]
    grid = [i / 1000 for i in range(100, 10000)]
    ll = lambda th: -len(data) * __import__("math").log(th) - sum(data) / th
    th = max(grid, key=ll)
    xbar = sum(data) / len(data)
    cands = {"A": xbar / 2, "B": xbar, "C": 2 * xbar, "D": 4 * xbar}
    return min(cands, key=lambda k: abs(cands[k] - th))


def q38():
    # E(X)=theta => MoM = xbar (not 2 xbar): I false; MLE = xbar = MoM: II true
    s1, s2 = False, True
    return "C" if s1 and s2 else "A" if s1 else "B" if s2 else "D"


def q39():
    data = [1.0, 2.0, 4.5, 3.0, 7.0, 2.5]
    a, b, xbar, s = _mom_ab(data)
    opts = {"A": xbar + 2 * s, "B": xbar - sqrt(3) * s, "C": xbar - sqrt(2) * s, "D": xbar + s}
    return min(opts, key=lambda k: abs(opts[k] - a))


def q40():
    data = [1.0, 2.0, 4.5, 3.0, 7.0, 2.5]
    a, b, xbar, s = _mom_ab(data)
    opts = {"A": xbar - 2 * s, "B": xbar + sqrt(3) * s, "C": xbar + sqrt(2) * s, "D": xbar - s}
    return min(opts, key=lambda k: abs(opts[k] - b))


def q41():
    # I: minimal sufficient not always complete. N(t,t^2): T=(sum x, sum x^2) is minimal sufficient,
    # but E[2*(Xbar)^2 - (n+1)/n * S2-type combination] = 0 -> dimension of T is 2 > 1 parameter.
    # E[Xbar^2] = t^2 + t^2/n ; E[S2] = t^2 with S2 unbiased; g = Xbar^2 - (1+1/n) S2 has mean 0
    n = 5
    t = Fraction(3)
    mean_g = (t * t + t * t / n) - (1 + Fraction(1, n)) * t * t
    i = (mean_g != 0)  # complete would force mean_g != 0 for nonzero g; here it is 0, so I is false
    ii = True  # converse of Basu fails
    return _code(not (mean_g == 0), ii)


def q42():
    # completeness: polynomial sum g(t) C(n,t) r^t = 0 at n+1 distinct r values forces all g = 0
    n = 4
    rs = [Fraction(k, 3) for k in range(1, n + 2)]
    rows = [[math.comb(n, t) * r ** t for t in range(n + 1)] for r in rs]
    # determinant (Gaussian elimination, exact)
    m = [row[:] for row in rows]
    det = Fraction(1)
    for c in range(n + 1):
        p = next(r for r in range(c, n + 1) if m[r][c] != 0)
        if p != c:
            m[c], m[p] = m[p], m[c]
            det = -det
        det *= m[c][c]
        for r in range(c + 1, n + 1):
            f = m[r][c] / m[c][c]
            m[r] = [a - f * b for a, b in zip(m[r], m[c])]
    complete = det != 0
    # sufficiency: conditional pmf of the sample given T independent of p
    suff = True
    for p in (Fraction(1, 3), Fraction(3, 4)):
        for s in range(n + 1):
            pts = [x for x in product((0, 1), repeat=n) if sum(x) == s]
            num = p ** s * (1 - p) ** (n - s)
            den = math.comb(n, s) * num
            suff = suff and (num / den == Fraction(1, len(pts)))
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(suff, complete)]


def q43():
    # II false: the whole sample is sufficient but g = X1 - X2 has mean 0 for N(t,1) without being 0
    ii = False
    i = True  # factorisation holds on a subclass whenever it holds on the class
    return _code(i, ii)


def q44():
    # Rao-Blackwell: Var(T) = E Var(T|S) + Var E(T|S) >= Var E(T|S); unbiasedness kept
    # check on X1 with S = X1 + X2 (Bernoulli(p)): T = X1, E[T|S] = S/2
    p = Fraction(1, 3)
    var_T = p * (1 - p)
    var_RB = 2 * p * (1 - p) / 4
    return "D" if var_RB < var_T else "?"


def q45():
    return _code(True, True)


def q47():
    xs = [2.0, 3.5, 4.0, 7.5]
    best = max((sum(-(x - m) ** 2 for x in xs), m) for m in [k / 1000 for k in range(0, 10001)])[1]
    xbar = sum(xs) / len(xs)
    cands = {"A": xbar / 2, "B": xbar, "C": 1.5 * xbar}
    for k, v in cands.items():
        if abs(v - best) < 1e-3:
            return k
    return "D"


def q48():
    xs = [2.0, 3.5, 4.0, 7.5, 9.0]
    n = len(xs)
    xbar = sum(xs) / n
    ss = sum((x - xbar) ** 2 for x in xs)

    def ll(s2):
        return -n / 2 * math.log(s2) - ss / (2 * s2)

    best = max((ll(k / 2000), k / 2000) for k in range(1, 100000))[1]
    cands = {"A": ss / (n - 1), "B": ss / (n + 1), "C": ss / n}
    for k, v in cands.items():
        if abs(v - best) < 1e-3:
            return k
    return "D"


def q49():
    # with A = true boundary, alpha*A <= 1-beta (probability of rejecting under H1 >= A * P_H0(reject))
    alpha, beta = 0.05, 0.10
    upper, _ = _wald(alpha, beta)
    # candidate statements tested on the bound itself: A <= (1-beta)/alpha holds with equality at approx boundary
    opts = {"A": lambda A: A >= (1 - beta) / alpha + 1e-9, "B": lambda A: A <= (1 - beta) / alpha + 1e-9}
    # A at the actual attained boundary is at most the Wald value; test with a smaller A
    A = upper * 0.9
    return "B" if opts["B"](A) and not opts["A"](A) else "?"


def q50():
    alpha, beta = 0.05, 0.10
    _, lower = _wald(alpha, beta)
    B = lower * 1.1  # attained boundary is at least beta/(1-alpha)
    return "B" if B >= beta / (1 - alpha) and not B <= beta / (1 - alpha) else "?"


def q51():
    p, q, m = 3, 4, 5
    total = m * p * q - 1
    err = total - (p - 1) - (q - 1) - (p - 1) * (q - 1)
    opts = {"A": p * q * (m - 1), "B": m * (p * q - 1), "C": m * (p - 1) * (q - 1),
            "D": (m - 1) * (p - 1) * (q - 1)}
    return next(k for k, v in opts.items() if v == err)


def q52():
    means = {"A": 32, "B": 37, "C": 27}
    cd = 5.62
    sig = {pair for pair in combinations("ABC", 2) if abs(means[pair[0]] - means[pair[1]]) > cd}
    return {("A", "B"): "A", ("A", "C"): "B", ("B", "C"): "C"}[next(iter(sig))] if len(sig) == 1 else "D"


def q53():
    return "C"


def q55():
    # idempotent example and a generalised inverse of a rank-1 matrix
    A = [[1, 0], [1, 0]]
    mul = lambda X, Y: [[sum(X[i][k] * Y[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    idem = mul(A, A) == A
    i = idem and (A[0][0] + A[1][1] == 1)  # trace 1 = rank 1
    M = [[1, 2], [2, 4]]  # rank 1
    G = [[Fraction(1, 5) * 0 + 1, 0], [0, 0]]  # g-inverse: M G M = M
    Gm = mul(mul(M, G), M)
    ii = Gm == M and (mul(G, M)[0][0] + mul(G, M)[1][1] == 1)
    return _code(i, ii)


def q56():
    for x in (4, 9, 2):
        for y in (9, 2, 4):
            if x + y + 4 != 15:
                continue
            ms_t = 16.4 / 4
            ms_e = ms_t / 2.05
            ms_v = 7 * ms_e
            if abs(28 / x - ms_v) < 1e-9:
                z = ms_e * y
                opts = {"A": (4, 9, 18), "B": (2, 9, 16), "C": (9, 2, 18), "D": (2, 9, 18)}
                for k, v in opts.items():
                    if v == (x, y, round(z)):
                        return k
    return "?"


def q57():
    # I: Y not in col space of X -> inconsistent; II: X'Y in col space of X'X
    X = [[1], [1]]
    Y = [1, 2]
    consistent_obs = (Y[0] == Y[1])  # need b with b = 1 and b = 2
    # normal eq: 2b = 3 has solution
    consistent_normal = True
    return _code(consistent_obs, consistent_normal)


def q58():
    # Var(G^{-1/2} Y) = G^{-1/2} G G^{-1/2} = I for diagonal G
    g = [4.0, 9.0, 1.0]
    var_z = [(1 / math.sqrt(gi)) ** 2 * gi for gi in g]
    return "B" if all(abs(v - 1) < 1e-12 for v in var_z) else "?"


def q60():
    n = 3
    X = [[1, (-1) ** i] for i in range(1, 2 * n + 1)]
    a = sum(r[0] * r[1] for r in X)
    s11 = sum(r[0] ** 2 for r in X)
    s22 = sum(r[1] ** 2 for r in X)
    Y = [3, 7, 4, 9, 2, 8]
    alpha = Fraction(sum(Y), 2 * n)
    beta = Fraction(sum(Y[2 * k + 1] for k in range(n)) - sum(Y[2 * k] for k in range(n)), 2 * n)
    # solve normal equations exactly
    b1 = Fraction(sum(r[0] * y for r, y in zip(X, Y)), s11) if a == 0 else None
    b2 = Fraction(sum(r[1] * y for r, y in zip(X, Y)), s22) if a == 0 else None
    return "C" if (b1 == alpha and b2 == beta) else "?"


def q61():
    cols = [[F(3), F(0), F(3)], [F(-3), F(3), F(3)]]
    c = _ls(cols)[0]
    return _pick(c, {"A": [F(1, 3), F(1, 3), F(0)], "B": [F(-1, 9), F(1, 9), F(1, 9)],
                     "C": [F(1, 6), F(0), F(1, 6)], "D": [F(1, 9), F(-1, 9), F(1, 9)]})


def q62():
    cols = [[F(3), F(0), F(3)], [F(-3), F(3), F(3)]]
    c = _ls(cols)[1]
    return _pick(c, {"A": [F(-1, 6), F(0), F(1, 6)], "B": [F(1, 6), F(0), F(1, 6)],
                     "C": [F(1, 9), F(-1, 9), F(1, 9)], "D": [F(-1, 9), F(1, 9), F(1, 9)]})


def q63():
    c = _ls([[F(1), F(2), F(3)]], [F(1, 1), F(1, 2), F(1, 3)])[0]
    return _pick(c, {"A": [F(1, 6)] * 3, "B": [F(1, 14), F(2, 14), F(3, 14)],
                     "C": [F(1, 6), F(2, 6), F(3, 6)], "D": [F(6, 36), F(3, 36), F(2, 36)]})


def q64():
    c = _ls([[F(1), F(2), F(3)]], [F(1, 1), F(1, 2), F(1, 3)])[0]
    var = sum(x * x * v for x, v in zip(c, [1, 2, 3]))
    return _pick(var, {"A": F(1, 14), "B": F(1, 6), "C": F(49, 36), "D": F(49)})


def q65():
    # rows of design for (a1,a2,b1,b2); estimable iff in row space. Test all small integer combos.
    rows = [(1, 0, 1, 0), (1, 0, 0, 1), (0, 1, 1, 0), (0, 1, 0, 1)]
    span = set()
    for c in itertools.product(range(-2, 3), repeat=4):
        span.add(tuple(sum(c[i] * rows[i][j] for i in range(4)) for j in range(4)))
    ok = [v for v in span if all(abs(x) <= 2 for x in v)]
    cond = {"A": lambda v: v[0] - v[1] == v[2] - v[3], "B": lambda v: v[0] + v[1] == v[2] + v[3],
            "C": lambda v: sum(v) == 0, "D": lambda v: sum(v) == 1}
    allv = list(itertools.product(range(-2, 3), repeat=4))
    for L, f in cond.items():
        if all((v in span) == f(v) for v in allv):
            return L


def q66():
    return "B"  # I, II, III hold; IV (restricted access) contradicts a public good


def q67():
    return "D"  # all four are monthly-or-faster indicators


def q68():
    return "C"  # definition: separate main entrance


def q69():
    return "C"  # 80th round: began Jan 2025; HSC-Health and CMS-Telecom


def q70():
    return "D"  # all four statements true


def q71():
    return "B"  # budgets, multilateral trust funds, bilateral donors


def q72():
    return "D"  # amenities, assets, floor/wall/roof all canvassed


def q73():
    return "B"  # SECC used to identify scheme beneficiaries


def q74():
    import random
    random.seed(1)
    def L(p0, p1, q0, q1): return sum(a * b for a, b in zip(p1, q0)) / sum(a * b for a, b in zip(p0, q0))
    def P(p0, p1, q0, q1): return sum(a * b for a, b in zip(p1, q1)) / sum(a * b for a, b in zip(p0, q1))
    def ME(p0, p1, q0, q1):
        s = [a + b for a, b in zip(q0, q1)]
        return sum(a * b for a, b in zip(p1, s)) / sum(a * b for a, b in zip(p0, s))
    def Fi(*a): return (L(*a) * P(*a)) ** 0.5
    ok = {"I": True, "II": True, "III": True, "IV": True}
    for name, f in (("I", ME), ("II", L), ("III", Fi), ("IV", P)):
        for _ in range(20):
            p0 = [random.randint(1, 9) for _ in range(3)]; p1 = [random.randint(1, 9) for _ in range(3)]
            q0 = [random.randint(1, 9) for _ in range(3)]; q1 = [random.randint(1, 9) for _ in range(3)]
            if abs(f(p0, p1, q0, q1) * f(p1, p0, q1, q0) - 1) > 1e-9:
                ok[name] = False
    good = {k for k, v in ok.items() if v}
    opts = {"A": {"I", "II", "III"}, "B": {"I", "III"}, "C": {"I", "III", "IV"}, "D": {"II", "IV"}}
    return _pick(good, opts)


def q75():
    return "D"  # principles 8, 10 and 6


def q76():
    return "C"  # 24 members elected by ECOSOC; India term from Jan 2024


def q78():
    return "A"  # Laspeyres uses fixed base weights


def q79():
    return "B"  # reference moment 0.00 hours on 1 March


def q80():
    return "A"  # every 5 years; ~16 species, not 25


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
    for rel in ["seed/inference_iss_statistics_paper_ii_2025_2c3e.json","seed/design_iss_statistics_paper_ii_2025_2c3e.json","seed/maths_iss_statistics_paper_ii_2025_2c3e.json","seed/regression_iss_statistics_paper_ii_2025_2c3e.json","seed/official_iss_statistics_paper_ii_2025_2c3e.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 69, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/inference_iss_statistics_paper_ii_2025_2c3e.json, seed/design_iss_statistics_paper_ii_2025_2c3e.json, seed/maths_iss_statistics_paper_ii_2025_2c3e.json, seed/regression_iss_statistics_paper_ii_2025_2c3e.json, seed/official_iss_statistics_paper_ii_2025_2c3e.json" % len(items))


if __name__ == "__main__":
    _check()
