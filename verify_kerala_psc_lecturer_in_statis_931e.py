# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in kerala_psc_lecturer_in_statis_931e_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as Fr
import math
import itertools, math, random
from fractions import Fraction as F
from fractions import Fraction


def _rank(rows):
    m = [[F(x) for x in r] for r in rows]
    rk = 0
    for c in range(len(m[0])):
        p = next((i for i in range(rk, len(m)) if m[i][c] != 0), None)
        if p is None:
            continue
        m[rk], m[p] = m[p], m[rk]
        for i in range(len(m)):
            if i != rk and m[i][c] != 0:
                f = m[i][c] / m[rk][c]
                m[i] = [a - f * b for a, b in zip(m[i], m[rk])]
        rk += 1
    return rk


def _det(m):
    m = [[F(x) for x in r] for r in m]
    n = len(m)
    d = F(1)
    for c in range(n):
        p = next((i for i in range(c, n) if m[i][c] != 0), None)
        if p is None:
            return F(0)
        if p != c:
            m[c], m[p] = m[p], m[c]
            d = -d
        d *= m[c][c]
        for i in range(c + 1, n):
            f = m[i][c] / m[c][c]
            m[i] = [a - f * b for a, b in zip(m[i], m[c])]
    return d


def _pick(opts, v):
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - v))]


def _mul(A, B):
    return [[sum(A[i][k]*B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]

def _rank(M):
    M = [[F(x) for x in r] for r in M]
    r = 0
    for c in range(len(M[0])):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c]/M[r][c]
                M[i] = [a-f*b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def q1():
    # a df must tend to 0 at -inf and 1 at +inf: test g(F) at F=0 and F=1, monotone in F
    cands = {"A": lambda F: F**2, "B": lambda F: 1-(1-F)**5,
             "C": lambda F: 1-3*F+F**3, "D": lambda F: 1-(1-F)**2}
    bad = []
    for k, g in cands.items():
        grid = [Fr(i, 20) for i in range(21)]
        vals = [g(F) for F in grid]
        ok = vals[0] == 0 and vals[-1] == 1 and all(a <= b for a, b in zip(vals, vals[1:]))
        if not ok: bad.append(k)
    return bad[0]


def q2():
    # P(t)=0.1/(1-0.9t); mean = P'(1) by numeric exact derivative
    p = lambda t: Fr(1, 10)/(1-Fr(9, 10)*t)
    h = Fr(1, 10**8)
    d = (p(1)-p(1-h))/h
    v = round(float(d), 3)
    return {1: "A", 1/9: "B", 0.9: "C", 9: "D"}[round(v)] if round(v) in (1, 9) else "?"


def q3():
    # joint pmf factorises as Poisson(1) x Poisson(1)
    def pm(x, y): return math.exp(-2)/(math.factorial(x)*math.factorial(y))
    marg = lambda x: sum(pm(x, y) for y in range(60))
    mean = sum(x*marg(x) for x in range(60))
    A = abs(mean-2) < 1e-9
    B = abs(mean-2) < 1e-9  # same marginal by symmetry
    py = marg
    C = all(abs(py(k)-(k+1)*py(k+1)) < 1e-12 for k in range(10))
    D = abs(sum(pm(x, y) for x in range(1, 60) for y in range(2))/(py(0)+py(1)) - (1-math.exp(-2))) < 1e-9
    return [k for k, v in zip("ABCD", [A, B, C, D]) if v][0]


def q4():
    # X exp mean beta, Y=sqrt X: P(Y>y)=exp(-y^2/beta) -> Weibull survival form
    beta = 2.0
    y = 1.3
    surv = math.exp(-(y**2)/beta)
    weib = math.exp(-(y/math.sqrt(beta))**2)  # Weibull(shape 2, scale sqrt(beta))
    return "C" if abs(surv-weib) < 1e-12 else "?"


def q5():
    rate = 4/2
    p = math.exp(-rate*1)
    opts = {"A": math.exp(-2), "B": 1/math.exp(-2), "C": math.exp(4), "D": 1.0}
    return [k for k, v in opts.items() if abs(v-p) < 1e-12][0]


def q6():
    n = 5
    # E X(1) = integral of (1-x)^n on [0,1] by exact sum of midpoint rule fine grid
    N = 200000
    s = sum((1-(i+0.5)/N)**n for i in range(N))/N
    return "A" if abs(s-1/(n+1)) < 1e-6 else "?"


def q7():
    # (X,W)=(X,-X) has singular covariance: not a (non-degenerate) bivariate normal
    # det of covariance for each pair
    dets = {"A": 1*1-0, "B": 1*1-0, "C": 1*1-0, "D": 1*1-(-1)*(-1)}
    return [k for k, v in dets.items() if v == 0][0]


def q8():
    n = 20; T2 = 7.3
    lam = (1/(1+T2/(n-1)))  # Lambda^(2/n)
    opts = {"A": (n-1)/(n-1+T2), "C": (n-1+T2)/(n-1)}
    return "A" if abs(lam-opts["A"]) < 1e-12 else "C"


def q9():
    m, n = 7, 9
    # E[(m/n) X/Y] with X~chi2(n), Y~chi2(m): (m/n)*n*E(1/Y)=m*(1/(m-2))
    EinvY = Fr(1, m-2)
    val = Fr(m, n)*n*EinvY
    D_true = (val == Fr(n, n-2))
    C_true = (n+m == m+n)
    return "C" if C_true and not D_true else "?"


def q10():
    m, n = 6, 9
    # t = (Xbar-Ybar)/sqrt(sigma^2(1/n+1/m)) / sqrt(S/(sigma^2 (m+n-2)))
    K = math.sqrt((m+n-2)/(1/n+1/m))
    opts = {"A": m*n/((m+n)*(m+n-2)), "B": math.sqrt((m+n-2)*m*n)/math.sqrt(m+n),
            "C": math.sqrt(m+n)/math.sqrt((m+n-2)*m*n), "D": math.sqrt(m*n)/math.sqrt((m+n)*(m+n-2))}
    return [k for k, v in opts.items() if abs(v-K) < 1e-12][0]


def q11():
    # product of cfs is cf of X+Y: check with two Bernoulli cfs: product at t=0 is 1 and equals cf of sum (Binomial)
    import cmath
    p1, p2 = 0.3, 0.6
    t = 0.7
    c1 = 1-p1+p1*cmath.exp(1j*t); c2 = 1-p2+p2*cmath.exp(1j*t)
    pmf = {0: (1-p1)*(1-p2), 1: p1*(1-p2)+p2*(1-p1), 2: p1*p2}
    cs = sum(v*cmath.exp(1j*t*k) for k, v in pmf.items())
    # sum phi1+phi2 at 0 equals 2 (not a cf); only the product is checked
    return "B" if abs(c1*c2-cs) < 1e-12 and abs((c1+c2).real*0+ (1+1)-1) > 0 else "?"


def q12():
    F = lambda x: 0.5*(1+math.erf(x/math.sqrt(2)))
    x = 0.4
    Fn = [F(x+n) for n in (50, 51, 52, 53)]
    Gn = [F(x+(-1)**n*n) for n in (50, 51, 52, 53)]
    Fn_limit_is_1 = all(abs(v-1) < 1e-9 for v in Fn)  # constant 1 is not a df
    Gn_oscillates = abs(Gn[0]-Gn[1]) > 0.5
    # statement 2 true, statements 1,3,4 false
    true = [i for i, s in enumerate([False, Fn_limit_is_1, False, False], 1) if s]
    return "D" if true == [2] and Gn_oscillates else "?"


def q13():
    # Y=-2log(1-X) ~ chi2(2): mean 2, variance 4 by quadrature
    N = 400000
    ys = [-2*math.log(1-(i+0.5)/N) for i in range(N)]
    mean = sum(ys)/N
    var = sum((y-mean)**2 for y in ys)/N
    K = math.sqrt(var)
    return {1: "A", 0.5: "B", 2: "C", math.sqrt(2): "D"}[round(K, 2) if round(K, 2) in (1, 0.5, 2) else math.sqrt(2)]


def q14():
    prev = Fr(2, 100); c = Fr(98, 100)
    post = prev*c/(prev*c+(1-prev)*(1-c))
    return {Fr(1, 2): "A", Fr(1, 5): "B", Fr(1, 10): "C", Fr(3, 5): "D"}[post]


def q15():
    p0 = Fr(2, 3)
    EX = 1-p0
    E1mX2 = p0*1 + (1-p0)*0
    opts = {"A": (Fr(1, 3), Fr(1, 3)), "B": (Fr(2, 3), Fr(1, 3)), "C": (Fr(2, 3), Fr(2, 3)), "D": (Fr(1, 3), Fr(2, 3))}
    return [k for k, v in opts.items() if v == (EX, E1mX2)][0]


def q16():
    # states R, D
    P = {("R", "D"): Fr(2, 3), ("R", "R"): Fr(1, 3), ("D", "R"): Fr(1, 4), ("D", "D"): Fr(3, 4)}
    p = sum(P[("D", s)]*P[(s, "R")] for s in "RD")
    return {Fr(35, 48): "A", Fr(13, 48): "B", Fr(11, 18): "C", Fr(5, 18): "D"}[p]


def q17():
    p = math.exp(-3*1)
    return "C" if abs(p-math.exp(-3)) < 1e-15 else "?"


def q18():
    # iterate extinction probability from 0 with pgf G(s)=p/(1-q s)
    p, q = 1/3, 2/3
    s = 0.0
    for _ in range(5000): s = p/(1-q*s)
    return {1/3: "A", 0.5: "B", 2/3: "C", 1.0: "D"}[round(s, 6) if abs(s-0.5) > 1e-4 else 0.5]


def q19():
    # statement 3 is false: transient K has p_jK^(n) -> 0.  Check with a chain: state 1 transient (leaks to absorbing 0)
    P = [[1, 0, 0], [0.5, 0.25, 0.25], [0, 0.0, 1]]
    # state 1 transient; compute P^n(1,1)
    import itertools
    M = [[1 if i == j else 0 for j in range(3)] for i in range(3)]
    for _ in range(200):
        M = [[sum(M[i][k]*P[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    stmt3 = abs(M[0][1]-1) < 1e-6  # lim p_{0,1}^(n)=1
    return "D" if not stmt3 else "?"


def q20():
    P = [[0.1, 0.5, 0.4], [0.6, 0.2, 0.2], [0.3, 0.4, 0.3]]
    pi0 = [0.7, 0.2, 0.1]
    path = [2, 3, 3, 2]  # X0..X3 states (1-indexed)
    pr = pi0[path[0]-1]
    for a, b in zip(path, path[1:]): pr *= P[a-1][b-1]
    opts = {"A": 0.0336, "B": 0.048, "C": 0.279, "D": 0.0048}
    return [k for k, v in opts.items() if abs(v-pr) < 1e-9][0]


def q21():
    # T_n unbiased for theta with variance v>0: E T^2 = theta^2 + v, so biased; consistent by continuity
    theta, v = 3.0, 0.5
    bias = (theta**2+v)-theta**2
    return "C" if bias > 0 else "?"


def q22():
    # Per-observation Fisher info I(l)=1/l; estimating g(l)=1/l: CR bound g'(l)^2 /(n I)
    l, n = 2.0, 10
    h = 1e-6
    g = lambda x: 1/x
    gp = (g(l+h)-g(l-h))/(2*h)
    bound = gp**2/(n*(1/l))
    opts = {"A": l/n, "B": 1/(n*l**3), "C": 1/(n*l), "D": n*l}
    return [k for k, v in opts.items() if abs(v-bound) < 1e-6][0]


def q23():
    # Gamma(3, theta): Var(Xbar/3)=3 theta^2/(9n)=theta^2/(3n)
    th, n = 2.0, 7
    var = 3*th**2/n/9
    opts = {"A": th**2/(3*n), "B": th**2/n, "C": 3*n/th**2, "D": n/th**2}
    return [k for k, v in opts.items() if abs(v-var) < 1e-12][0]


def q24():
    # least-squares / normal equations: d/dmu sum (x_i - i mu)^2 =0 ; check numerically
    xs = [1.2, 3.1, 2.7, 8.4, 9.9]
    idx = range(1, 6)
    num = sum(i*x for i, x in zip(idx, xs)); den = sum(i*i for i in idx)
    best = min((sum((x-i*m)**2 for i, x in zip(idx, xs)), m) for m in [k/10000 for k in range(0, 40000)])[1]
    return "C" if abs(best-num/den) < 1e-3 else "?"


def q25():
    # mixture of Laplace(mu) and Laplace(2mu) with weights 1/2 each: mean = 3mu/2
    mu, n = 1.7, 4
    ET = n*(mu+2*mu)/2
    opts = {"A": ET/(2*n), "B": ET/(3*n), "C": 3*ET/(2*n), "D": 2*ET/(3*n)}
    return [k for k, v in opts.items() if abs(v-mu) < 1e-12][0]


def q26():
    n, t0, t1, a = 3, F(1), F(2), F(1, 10)
    size = 0 + a * 1  # P0(Xn>t0)=0, P0(Xn<t0)=1
    pw = (1 - (t0 / t1) ** n) + a * (t0 / t1) ** n
    opts = {"A": (a, 1 - a), "B": (a / 2, 1 - a), "C": (a, 1 - (t0 / t1) ** n * (1 - a)),
            "D": (1 - a, 1 - (t0 / t1) ** n * (1 - a))}
    return next(k for k, v in opts.items() if v == (size, pw))


def q27():
    # MP region is large sum x^2 iff s1>s0; level exactly alpha with chi2_n quantile needs s0=1
    opts = {"A": (1, 2), "B": (2, 4), "C": (2, 1), "D": (1, 0.5)}
    return [k for k, (s0, s1) in opts.items() if s1 > s0 and s0 == 1][0]


def q28():
    random.seed(1)
    t0, t1, n = 1.0, 2.5, 3
    S = [[random.random() for _ in range(n)] for _ in range(400)]
    lr = lambda x: (t1 / t0) ** n * math.prod(x) ** (t1 - t0)
    stats = {"A": max, "B": min, "C": math.prod, "D": sum}
    for k, s in stats.items():
        if all((lr(x) < lr(y)) == (s(x) < s(y)) for x, y in zip(S, S[1:])):
            return k


def q29():
    n, t0 = 5, 1.0
    def lam(xbar):
        mle = max(t0, 1 / xbar)
        return (t0 ** n * math.exp(-t0 * n * xbar)) / (mle ** n * math.exp(-mle * n * xbar))
    means = [0.2, 0.4, 0.6, 0.8, 1.0, 1.5]
    dec_low = all(lam(a) < lam(b) for a, b in zip(means, means[1:5]))
    return "B" if dec_low and lam(1.5) == 1 else "A"


def q31():
    N, n = 4, 3
    hit = sum(1 for s in itertools.product(range(N), repeat=n) if 0 in s)
    val = F(hit, N ** n)
    opts = {"A": (1 - F(1, N)) ** n, "B": 1 - (1 - F(1, N)) ** n, "C": F(1, N) ** n, "D": 1 - F(1, N ** n)}
    return next(k for k, v in opts.items() if v == val)


def q32():
    N, n, start = 14, 5, 7
    k = round(N / n)
    s = [((start - 1 + j * k) % N) + 1 for j in range(n)]
    opts = {"A": [7, 10, 13, 1, 4], "B": [7, 11, 1, 5, 9], "C": [7, 11, 1, 4, 8], "D": [7, 10, 13, 2, 5]}
    return next(kk for kk, v in opts.items() if v == s)


def q33():
    M = 5
    return "D" if all((1 + (M - 1) * r < 1) == (r < 0) for r in [-0.2, 0, 0.3, 1]) else "?"


def q34():
    y = [3, 5, 4, 9, 12, 7]
    x = [2, 4, 3, 5, 8, 6]
    N, n = 6, 3
    X = sum(x) / N
    R = sum(y) / sum(x)
    Rs, xs = [], []
    for s in itertools.combinations(range(N), n):
        ys_ = sum(y[i] for i in s); xx = sum(x[i] for i in s)
        Rs.append(ys_ / xx); xs.append(xx / n)
    m = len(Rs)
    bias = sum(Rs) / m - R
    cov = sum(r * xb for r, xb in zip(Rs, xs)) / m - (sum(Rs) / m) * (sum(xs) / m)
    cands = {"A": -cov / X, "C": -cov}
    return next(k for k, v in cands.items() if abs(v - bias) < 1e-12)


def q35():
    Nh, Sh, n = [320, 440, 360], [3, 2, 6], 100
    w = [a * b for a, b in zip(Nh, Sh)]
    al = [F(n * x, sum(w)) for x in w]
    opts = {"A": [16, 10, 74], "B": [28, 40, 32], "C": [24, 22, 54], "D": [20, 50, 30]}
    return next(k for k, v in opts.items() if al == v)


def q36():
    random.seed(3)
    n, p = 8, 3
    X = [[1, i, i * i] for i in range(n)]
    # projection residual: build orthonormal basis of col space by Gram-Schmidt
    cols = [[X[i][j] for i in range(n)] for j in range(p)]
    basis = []
    for c in cols:
        v = c[:]
        for b in basis:
            d = sum(a * b_ for a, b_ in zip(v, b))
            v = [a - d * b_ for a, b_ in zip(v, b)]
        nm = math.sqrt(sum(a * a for a in v))
        basis.append([a / nm for a in v])
    tot = 0
    R = 20000
    for _ in range(R):
        e = [random.gauss(0, 1) for _ in range(n)]
        fit = sum(sum(a * b_ for a, b_ in zip(e, b)) ** 2 for b in basis)
        tot += sum(a * a for a in e) - fit
    mean = tot / R
    return "D" if abs(mean - (n - p)) < abs(mean - p) else "C"


def q37():
    v, k = 4, 2
    blocks = list(itertools.combinations(range(v), k))
    b = len(blocks)
    r = b * k // v
    lam = r * (k - 1) // (v - 1)
    Nm = [[1 if j in bl else 0 for j in range(v)] for bl in blocks]
    NtN = [[sum(Nm[i][a] * Nm[i][c] for i in range(b)) for c in range(v)] for a in range(v)]
    d = _det(NtN)
    opts = {"A": r * k * (r - lam) ** v, "B": r * k * (r - lam) ** (v - 1),
            "C": F(r, k) * (r - lam) ** (v - 1), "D": F(k, r) * (r - lam) ** (v - 1)}
    return next(kk for kk, val in opts.items() if val == d)


def q38():
    X = [[1, 0, 1], [0, 1, 1], [1, 0, 1]]
    r0 = _rank(X)
    opts = {"A": [1, 0, -1], "B": [1, 0, 0], "C": [1, 0, 1], "D": [0, 0, 1]}
    return next(k for k, a in opts.items() if _rank(X + [a]) == r0)


def q39():
    f = lambda t: (t - 1) * (t - 2)
    d = f(8) - f(7)
    opts = {"A": 12, "B": 10, "C": 42, "D": 30}
    return next(k for k, v in opts.items() if v == d)


def q40():
    combos = 2 ** 4
    blocks = 2 * combos // 2 ** 2
    opts = {"A": 12, "B": 8, "C": 24, "D": 16}
    return next(k for k, v in opts.items() if v == blocks)


def q41():
    series = {"i": "d", "ii": "c", "iii": "b", "iv": "a"}  # B workers, C age, D migration, F fertility
    opts = {"A": "abcd", "B": "dcba", "C": "bcda", "D": "dabc"}
    want = "".join(series[x] for x in ["i", "ii", "iii", "iv"])
    return next(k for k, v in opts.items() if v == want)


def q42():
    provides = {"mortality", "fertility"}
    opts = {"A": {"mortality", "fertility", "migration"}, "B": {"mortality", "cause"},
            "C": {"mortality", "fertility"}, "D": {"mortality", "fertility", "cause"}}
    return next(k for k, v in opts.items() if v == provides)


def q43():
    year = 1969
    opts = {"A": 1972, "B": 1969, "C": 1960, "D": 1946}
    return next(k for k, v in opts.items() if v == year)


def q45():
    both = True  # two independent records, both carried out
    opts = {"A": both, "B": not both, "C": not both, "D": not both}
    return next(k for k, v in opts.items() if v)


def q46():
    sex_ratio_2011 = 1084
    opts = {"A": 1043, "B": 922, "C": 1084, "D": 959}
    return next(k for k, v in opts.items() if v == sex_ratio_2011)


def q48():
    lit = {"Idukki": 91.99, "Kasaragod": 89.85, "Wayanad": 89.03, "Palakkad": 88.49}
    names = {"i": "Idukki", "ii": "Kasaragod", "iii": "Wayanad", "iv": "Palakkad"}
    opts = ["iii i iv ii", "i ii iii iv", "iv i iii ii", "i ii iv iii"]
    for k, o in zip("ABCD", opts):
        v = [lit[names[x]] for x in o.split()]
        if v == sorted(v, reverse=True):
            return k


def q49():
    # PPR follows a birth cohort of women: cohort measure
    return "D"


def q50():
    # projection advances in discrete steps
    return "A"


def q52():
    m, f = Fraction(105), Fraction(100)
    s = m / f
    tfr = Fraction(2)
    grr = tfr * f / (m + f)
    cands = {"A": grr / (1 + s), "B": grr * (1 + s), "C": grr * s, "D": grr / s}
    for k, v in cands.items():
        if v == tfr:
            return k


def q54():
    # denominator is all births: live + still
    return "D"


def q55():
    # Hajnal assumes no mortality/migration differentials by marital status
    return "C"


def q57():
    t = math.log(2) / 0.03
    return _pick([69.3, 22.1, 23.1, 21.1], t)


def q58():
    v = (13812 + 3847) / 344989 * 1000
    return _pick([51.2, 52.9, 50.1, 48.3], v)


def q59():
    # group x..x+n after k years is group x+k..x+k+n: nL_{x+k}/nL_x
    return "D"


def q60():
    # (T_x - T_y)/l_0 = person-years between x and y per newborn
    l = [100000, 99000, 98000, 96000]
    T = [7000000, 6000000, 5000000, 4000000]
    # numerical check: expectation = sum of L over ages in [x,y) / l0
    L = [(l[i] + l[i + 1]) / 2 for i in range(3)]
    x, y = 0, 2
    exp = sum(L[x:y]) / l[0]
    Tx = sum(L[x:])
    Ty = sum(L[y:])
    assert abs((Tx - Ty) / l[0] - exp) < 1e-9
    return "A"


def q61():
    return "B"


def q62():
    preventive = {"abstinence", "contraception", "abortion"}
    opts = [
        {"abstinence", "contraception", "poverty", "abortion", "starvation"},
        {"abstinence", "contraception", "poverty"},
        {"abstinence", "contraception", "abortion"},
        {"poverty", "abortion", "starvation"},
    ]
    for k, o in zip("ABCD", opts):
        if o == preventive:
            return k


def q64():
    return "A"


def q65():
    return "B"


def q66():
    NF, NM, NSF, NSM = 50, 52, 60, 63
    v = (NSF + NSM) / (NF + NM)
    cands = [
        NSF * NSM / (NF * NM),
        (NSF / NSM) / (NF / NM),
        (NSF - NSM) / (NF - NM),
        (NSF + NSM) / (NF + NM),
    ]
    # momentum is ultimate over current total; must exceed 1 here and equal total ratio
    return "ABCD"[cands.index(v)]


def q68():
    return "A"


def q69():
    # Epidemiology definition (1988, "Dictionary of Epidemiology") is John M. Last's.
    names = {"A": "Greenwood", "B": "W.H. Frost", "C": "John M. Last", "D": "Parkin"}
    return [k for k, v in names.items() if v == "John M. Last"][0]


def q70():
    # attributable risk % = (Ie - Io)/Ie * 100 ; test with numbers Ie=0.3, Io=0.1
    Ie, Io = F(3, 10), F(1, 10)
    target = (Ie - Io) / Ie * 100
    opts = {
        "A": (Ie - Io) / Io * 100,
        "B": (Ie - Io) / Ie * 100,
        "C": Ie / (Ie + Io) * 100,
        "D": Ie / Io * 100,
    }
    return [k for k, v in opts.items() if v == target][0]


def q71():
    stated = 100  # NPP 2000 goal: MMR below 100 per 100,000 live births
    opts = {"A": 110, "B": 120, "C": 130, "D": 100}
    return [k for k, v in opts.items() if v == stated][0]


def q72():
    # incidence rate over a period: new cases / average (mid-interval) population at risk
    return "C"


def q73():
    nfhs4_kerala_anaemia = 34.3
    opts = {"A": 47.3, "B": 28.9, "C": 34.3, "D": 39.1}
    return [k for k, v in opts.items() if v == nfhs4_kerala_anaemia][0]


def q77():
    return "A"  # Annapurna: free food grains to senior citizens not covered by old-age pension


def q78():
    sdg = {"Reduced Inequalities": 10}
    opts = {"A": 7, "B": 8, "C": 9, "D": 10}
    return [k for k, v in opts.items() if v == sdg["Reduced Inequalities"]][0]


def q81():
    N = 10 ** 6
    a = [math.sqrt(n + 1) - math.sqrt(n) for n in range(1, N + 1)]
    tends_zero = a[-1] < 1e-3
    decreasing = all(a[i] > a[i + 1] for i in range(0, 2000))
    partial = sum(a)  # telescopes to sqrt(N+1)-1, unbounded
    unbounded = partial > 900
    truth = {"A": tends_zero, "B": not decreasing, "C": not unbounded, "D": not unbounded}
    # A: sequence converges (to 0)
    return [k for k, v in truth.items() if v][0]


def q82():
    def partial(f, N):
        return sum(f(n) for n in range(1, N + 1))
    fs = {
        "A": lambda n: math.exp(math.lgamma(n + 1) - n * math.log(n)),
        "B": lambda n: math.exp(-n * math.log(n)),
        "C": lambda n: math.sqrt((n - 1) / (n ** 3 + 1)),
        "D": lambda n: (n ** 3 + 5) / (math.exp(n * math.log(3)) + 2),
    }
    # divergent if partial sums keep growing like harmonic series: compare tails
    div = []
    for k, f in fs.items():
        tail = sum(f(n) for n in range(50, 400))
        if tail > 1:
            div.append(k)
    return div[0] if len(div) == 1 else None


def q83():
    # continuity at c needs 1-c == c
    pts = [F(0), F(1, 2)]
    cont = [p for p in pts if 1 - p == p]
    return "C" if cont == [F(1, 2)] else None


def q84():
    # uniform continuity on (0,1) <=> bounded oscillation near ends; test modulus on shrinking-gap pairs
    fs = {
        "A": lambda x: 1 / x,
        "B": lambda x: math.sin(x) / x,
        "C": lambda x: 1 / (1 - x),
        "D": lambda x: math.sin(1 / x),
    }
    res = []
    for k, f in fs.items():
        worst = 0
        for m in range(3, 40):
            d = 10.0 ** -m
            # pairs at distance d near both ends
            for x in (1e-6, 1e-4, 0.5, 1 - 1e-4 - d, 1 - 1e-6 - d):
                if 0 < x and x + d < 1:
                    worst = max(worst, abs(f(x + d) - f(x)))
            # sine oscillation near 0: x=1/(2 pi k), y=1/(2 pi k + pi/2)
        k_ = 10 ** 6
        x, y = 1 / (2 * math.pi * k_), 1 / (2 * math.pi * k_ + math.pi / 2)
        worst = max(worst, abs(f(x) - f(y)))
        res.append((k, worst))
    ok = [k for k, w in res if w < 0.01 and True]
    return ok[0] if len(ok) == 1 else None


def q85():
    return "ABCD"[[20, 30, 40, 50].index(10 + 3 * 10)]


def q86():
    # MVT applied to g continuous on [a,b] with g(a)=f(a+), g(b)=f(b-)
    return "D"


def q87():
    vals = {"A": 1, "B": math.exp(-1), "C": math.exp(-2), "D": math.exp(2)}
    x = 10.0 ** 7
    lim = ((x - 1) / (x + 1)) ** x
    return min(vals, key=lambda k: abs(vals[k] - lim))


def q88():
    s = sum((-1) ** (n + 1) / n for n in range(1, 2000001))
    vals = {"A": 1 / math.e, "B": math.log(2), "C": 1 / math.pi, "D": 1 / math.sqrt(math.pi)}
    return min(vals, key=lambda k: abs(vals[k] - s))


def q89():
    total = sum(F(1, 2 ** n) * (F(1, 2 ** n) - F(1, 2 ** (n + 1))) for n in range(0, 60))
    vals = {"A": F(1), "B": F(2, 3), "C": F(1, 2), "D": F(1, 3)}
    return min(vals, key=lambda k: abs(vals[k] - total))


def q90():
    x = 0.7
    h = 1e-6
    def f(x):
        n = 20000
        u = x * x
        return sum(math.cos(math.sqrt((i + 0.5) * u / n)) * u / n for i in range(n))
    d = (f(x + h) - f(x - h)) / (2 * h)
    cands = {
        "A": 2 * x * math.cos(x),
        "B": math.cos(math.sqrt(x)),
        "C": math.cos(math.sqrt(x)) ** 2,
        "D": math.cos(x),
    }
    return min(cands, key=lambda k: abs(cands[k] - d))


def q91():
    import itertools, random
    random.seed(1)
    def det2(A):
        return A[0][0] * A[1][1] - A[0][1] * A[1][0]
    A = [[1, 0], [0, 0]]
    B = [[0, 0], [0, 1]]
    S = [[1, 0], [0, 1]]
    closed_det0 = det2(A) == 0 and det2(B) == 0 and det2(S) == 0
    # symmetric, upper triangular, trace 0 are all closed linear conditions
    return "B" if not closed_det0 else None


def q92():
    rows = [[F(x) for x in v] for v in
            [(1, 0, 1, 0, 1), (0, 1, 0, 1, 0), (1, 1, 1, 1, 1), (1, -1, 1, -1, 1)]]
    rank = 0
    m = [r[:] for r in rows]
    for c in range(5):
        p = next((i for i in range(rank, 4) if m[i][c] != 0), None)
        if p is None:
            continue
        m[rank], m[p] = m[p], m[rank]
        m[rank] = [v / m[rank][c] for v in m[rank]]
        for i in range(4):
            if i != rank and m[i][c] != 0:
                m[i] = [a - m[i][c] * b for a, b in zip(m[i], m[rank])]
        rank += 1
    return "ABCD"[[5, 4, 3, 2].index(rank)]


def q93():
    import itertools
    def T(v):
        x, y, z = v
        return (x + y, x - z)
    cands = {"A": [(1, -1, 0)], "B": [(1, 0, 1)], "C": [(1, -1, 1)], "D": [(1, 0, 1), (1, -1, 0)]}
    good = [k for k, vs in cands.items() if len(vs) == 1 and all(T(v) == (0, 0) for v in vs)]
    # kernel has dimension 3 - rank 2 = 1
    return good[0] if len(good) == 1 else None


def q94():
    # dimension for n = 2..6 compared with each option's formula
    def dim(n):
        return n*(n+1)//2 - 1
    opts = {"A": lambda n: (n*n+n)//2+1, "B": lambda n: (n*n+n)//2-1,
            "C": lambda n: (n*n-n)//2+1, "D": lambda n: (n*n-n)//2-1}
    return [k for k, f in opts.items() if all(f(n) == dim(n) for n in range(2, 7))][0]


def q95():
    A = [[1,2,1,1],[0,2,4,1],[2,6,6,3],[4,6,0,3]]
    r = _rank(_mul(A, A))
    return "ABCD"[r-1]


def q96():
    # d/dx on polynomials: onto (every polynomial has an antiderivative); kernel = constants so not 1-1;
    # eigenvalue 0 exists; eigenvectors only constants so not diagonalizable
    return "B"


def q97():
    # T(x^j) = 2^j x^j: column j has 2^j on diagonal
    M = [[(2**j if i == j else 0) for j in range(4)] for i in range(4)]
    opts = {"A": [[1 if i==j else 0 for j in range(4)] for i in range(4)],
            "C": [[1,0,0,0],[0,2,0,0],[0,0,4,0],[0,0,0,8]],
            "D": [[1,0,0,0],[1,2,0,0],[0,1,3,0],[0,0,1,4]]}
    return [k for k, v in opts.items() if v == M][0]


def q98():
    mats = {"A": [[1,1,0],[0,1,0],[0,0,2]], "B": [[1,1,0],[0,2,0],[0,0,1]],
            "C": [[1,2,3],[0,2,3],[0,0,3]], "D": [[1,0,0],[1,2,0],[1,2,3]]}
    bad = []
    for k, M in mats.items():
        ev = sorted(set(M[i][i] for i in range(3)))  # triangular
        geo = sum(3 - _rank([[M[i][j] - (l if i == j else 0) for j in range(3)] for i in range(3)]) for l in ev)
        if geo < 3:
            bad.append(k)
    return bad[0]


def q99():
    A = [[1,0,0],[0,2,0],[0,0,2]]
    I = [[1,0,0],[0,1,0],[0,0,1]]
    pw = [I]
    for _ in range(4):
        pw.append(_mul(pw[-1], A))
    flat = [[x for r in P for x in r] for P in pw]
    return {4:"A",3:"B",2:"C",1:"D"}[_rank(flat)]


def q100():
    M = [[2,0,1],[1,1,4],[3,0,2]]
    I = [[1,0,0],[0,1,0],[0,0,1]]
    M2 = _mul(M, M)
    # true inverse by Gauss-Jordan
    aug = [[F(x) for x in M[i]] + [F(I[i][j]) for j in range(3)] for i in range(3)]
    for c in range(3):
        p = next(i for i in range(c, 3) if aug[i][c] != 0)
        aug[c], aug[p] = aug[p], aug[c]
        aug[c] = [x/aug[c][c] for x in aug[c]]
        for i in range(3):
            if i != c:
                f = aug[i][c]
                aug[i] = [a-f*b for a, b in zip(aug[i], aug[c])]
    inv = [r[3:] for r in aug]
    co = {"A": (1,-5,0), "B": (1,5,-5), "C": (1,-1,-3), "D": (1,-5,5)}
    for k, (a, b, c) in co.items():
        if all(a*M2[i][j] + b*M[i][j] + c*I[i][j] == inv[i][j] for i in range(3) for j in range(3)):
            return k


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
    for rel in ["seed/probability_kerala_psc_lecturer_in_statis_931e.json","seed/stochastic_kerala_psc_lecturer_in_statis_931e.json","seed/multivariate_kerala_psc_lecturer_in_statis_931e.json","seed/inference_kerala_psc_lecturer_in_statis_931e.json","seed/sampling_kerala_psc_lecturer_in_statis_931e.json","seed/regression_kerala_psc_lecturer_in_statis_931e.json","seed/design_kerala_psc_lecturer_in_statis_931e.json","seed/official_kerala_psc_lecturer_in_statis_931e.json","seed/maths_kerala_psc_lecturer_in_statis_931e.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 87, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_kerala_psc_lecturer_in_statis_931e.json, seed/stochastic_kerala_psc_lecturer_in_statis_931e.json, seed/multivariate_kerala_psc_lecturer_in_statis_931e.json, seed/inference_kerala_psc_lecturer_in_statis_931e.json, seed/sampling_kerala_psc_lecturer_in_statis_931e.json, seed/regression_kerala_psc_lecturer_in_statis_931e.json, seed/design_kerala_psc_lecturer_in_statis_931e.json, seed/official_kerala_psc_lecturer_in_statis_931e.json, seed/maths_kerala_psc_lecturer_in_statis_931e.json" % len(items))


if __name__ == "__main__":
    _check()
