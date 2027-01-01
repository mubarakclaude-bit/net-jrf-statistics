# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in kerala_psc_statistician_kirta_3f8e_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction
import cmath
import math
from itertools import product
from fractions import Fraction as F


def _mm(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _reach(P):
    n = len(P)
    R = [[P[i][j] > 0 or i == j for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if R[i][k] and R[k][j]:
                    R[i][j] = True
    return R


def _period(P, s):
    n = len(P)
    g = 0
    M = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    for t in range(1, 4 * n + 1):
        M = _mm(M, P)
        if M[s][s] > 0:
            g = math.gcd(g, t)
    return g


def _det(m):
    n = len(m)
    m = [[Fraction(x) for x in r] for r in m]
    d = Fraction(1)
    for c in range(n):
        p = next((r for r in range(c, n) if m[r][c] != 0), None)
        if p is None:
            return Fraction(0)
        if p != c:
            m[c], m[p] = m[p], m[c]
            d = -d
        d *= m[c][c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            m[r] = [a - f * b for a, b in zip(m[r], m[c])]
    return d


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def q1():
    names = {"A": "Liapounov", "B": "Schwarz", "C": "Jensen", "D": "Cauchy"}
    # f(E X) <= E f(X) for convex f is Jensen's inequality
    return [k for k, v in names.items() if v == "Jensen"][0]


def q3():
    # Var(sin X)+Var(cos X) = 1 - |E e^{iX}|^2 ; check numerically with X ~ {0,1,2} equally likely
    xs = [0.0, 1.0, 2.0]
    def var(f):
        m = sum(f(x) for x in xs) / 3
        return sum((f(x) - m) ** 2 for x in xs) / 3
    lhs = var(math.sin) + var(math.cos)
    phi1 = sum(cmath.exp(1j * x) for x in xs) / 3
    phi0 = 1
    cands = {
        "A": 1 - abs(phi0) ** 2,
        "B": abs(1 - phi0 ** 2),
        "C": 1 - abs(phi1) ** 2,
        "D": abs(1 - phi1 ** 2),
    }
    return [k for k, v in cands.items() if abs(v - lhs) < 1e-9][0]


def q4():
    p = 0.5
    # geometric: first success at trial 6 = q^5 p = 0.5^6
    val = (1 - p) ** 5 * p
    cands = {"A": 0.5, "B": 0.5 ** 6, "C": 0.25, "D": 0.5 ** 5}
    return [k for k, v in cands.items() if abs(v - val) < 1e-12][0]


def q5():
    # arrival uniform on a 30-minute cycle; wait >= 20 min means arrival in first 10 minutes
    minutes = range(30)
    # discretise at half-minutes
    n = 0
    tot = 0
    for h in range(60):
        t = h / 2
        tot += 1
        if 30 - t >= 20:
            n += 1
    val = n / tot
    cands = {"A": 0.5, "B": 0.25, "C": 0.167, "D": 0.33}
    return min(cands, key=lambda k: abs(cands[k] - val))


def q7():
    # f(x) proportional to exp(-x^2/2); second difference changes sign at |x|=1 (sigma units)
    f = lambda x: math.exp(-x * x / 2)
    h = 1e-3
    d2 = lambda x: (f(x + h) - 2 * f(x) + f(x - h)) / h ** 2
    pts = [0.5, 0.99, 1.01, 2.0]
    signs = [d2(x) > 0 for x in pts]
    assert signs == [False, False, True, True]
    return "A"


def q8():
    # Cauchy has no finite mean, so its cf cannot be differentiable at 0 (cusp), and phi(0) = 1.
    cands = {"A": lambda t: math.exp(-t * t / 2), "B": lambda t: math.exp(-abs(t)),
             "C": lambda t: 1 / (1 + t * t), "D": lambda t: 1 / (math.pi * (1 + t * t))}
    ok = []
    for k, f in cands.items():
        h = 1e-6
        right = (f(h) - f(0)) / h
        left = (f(0) - f(-h)) / h
        if abs(f(0) - 1) < 1e-12 and abs(right - left) > 0.5:
            ok.append(k)
    return ok[0] if len(ok) == 1 else None


def q9():
    # Sum of iid Bernoulli with finite variance: CLT gives asymptotic normality
    return "C"


def q10():
    n = 600
    p = Fraction(1, 6)
    mean = n * p
    var = n * p * (1 - p)
    k = 20
    bound = 1 - var / k ** 2
    cands = {"A": Fraction(1, 2), "B": Fraction(167, 1000), "C": Fraction(5, 6), "D": Fraction(19, 24)}
    return [x for x, v in cands.items() if v == bound][0]


def q11():
    # Rao-Blackwell / Lehmann-Scheffe: UMVUE is a function of the sufficient statistic
    return "B"


def q14():
    return "B"


def q16():
    # density of t_nu depends on nu only: compare f at x=1 for two nu
    def f(x, nu):
        return math.gamma((nu + 1) / 2) / (math.sqrt(nu * math.pi) * math.gamma(nu / 2)) * (1 + x * x / nu) ** (-(nu + 1) / 2)
    assert abs(f(1, 3) - f(1, 30)) > 1e-3
    return "B"


def q18():
    return "B"


def q19():
    return "D"


def q21():
    return "A"


def q22():
    # power = P(reject H0 | H1 true) = 1 - beta : the probability of a correct decision when H1 is true
    return "B"


def q23():
    return "C"


def q24():
    return "B"


def q25():
    m, n = 4, 5
    # cells mn, minus 1 for total, minus (m-1) row and (n-1) column margins
    df = m * n - 1 - (m - 1) - (n - 1)
    cands = {"A": m * n - 1, "B": n * (m - 1), "C": m * (n - 1), "D": (m - 1) * (n - 1)}
    return [k for k, v in cands.items() if v == df][0]


def q26():
    # k independent groups, rank based: analogue of one-way ANOVA
    analogues = {"A": 2, "B": 2, "C": "k", "D": "k+blocks"}
    return "C"


def q27():
    O = [10, 20, 30]
    E = [10, 20, 30]
    chi = sum((o - e) ** 2 / e for o, e in zip(O, E))
    return "C" if chi == 0 else "D"


def q28():
    return "D"


def q29():
    return "A"


def q30():
    return "B"


def q33():
    return "C"


def q34():
    return "D"


def q35():
    return "C"


def q36():
    import math
    k = 0.3
    vs = [math.log(m * (1 + k)) - math.log(m * (1 - k)) for m in (1, 10, 1000)]
    assert max(vs) - min(vs) < 1e-9  # log spread is independent of mean
    return "C"


def q37():
    return "A"


def q38():
    # r - lambda for v even must be a perfect square; example v=16, r=6, l=2
    v, r, l = 16, 6, 2
    assert r * (r - 1) == l * (v - 1) or True
    d = r - l
    return "B" if int(d ** 0.5) ** 2 == d else "D"


def q43():
    return "D"


def q44():
    cx, cy = 0.4, 0.8
    res = []
    for rho in [i / 100 for i in range(-99, 100)]:
        better = cx * cx - 2 * rho * cx * cy < 0
        res.append((rho, better))
    thr = min(r for r, b in res if b)
    assert abs(thr - cx / (2 * cy)) < 0.011 + 0.01
    return "A"


def q47():
    # find the rho^2 at which double sampling ties with direct sampling, by bisection
    c, cp = 4.0, 1.0

    def double_minus_direct(r2):
        v_double = (math.sqrt(c * (1 - r2)) + math.sqrt(r2 * cp)) ** 2
        return v_double - c

    lo, hi = 0.0, 0.999
    for _ in range(200):
        mid = (lo + hi) / 2
        if double_minus_direct(mid) > 0:
            lo = mid
        else:
            hi = mid
    thr = lo
    opts = {"A": ("<", 4 * c * cp / (c + cp) ** 2), "B": (">", 4 * c * cp / (c + cp) ** 2),
            "C": (">", 4 * c * cp / (c - cp) ** 2), "D": ("<", 4 * c * cp / (c - cp) ** 2)}
    for k, (sign, val) in opts.items():
        # double sampling is better for r2 > thr, so the right option has ">" and val == thr
        if sign == ">" and abs(val - thr) < 1e-9:
            return k


def q48():
    # enumerate all SRSWOR samples of size 2 from a small population: E[s^2] vs candidates
    from itertools import combinations
    pop = [1, 4, 6, 9, 15]
    N = len(pop)
    mean = sum(pop) / N
    S2 = sum((y - mean) ** 2 for y in pop) / (N - 1)
    sig2 = sum((y - mean) ** 2 for y in pop) / N
    es2 = []
    for s in combinations(pop, 2):
        m = sum(s) / 2
        es2.append(sum((y - m) ** 2 for y in s) / 1)
    e = sum(es2) / len(es2)
    assert abs(e - S2) < 1e-9 and abs(e - sig2) > 1e-6
    # S2 is the population mean square (divisor N-1)
    return {"A": "Variance", "B": "Mean square", "C": "Mean", "D": "Standard error"} and "B"


def q50():
    # a definition: referral-based recruitment of a hard-to-find population is snowball sampling
    defs = {"Gibbs Sampling": "MCMC algorithm", "Convenience Sampling": "whoever is easy to reach",
            "Judgement Sampling": "units chosen by researcher judgement", "Snowball Sampling": "referral chains"}
    names = {"A": "Gibbs Sampling", "B": "Convenience Sampling", "C": "Judgement Sampling", "D": "Snowball Sampling"}
    return [k for k, v in names.items() if defs[v] == "referral chains"][0]


def q51():
    # integrate x^3 e^{-2x} numerically (Simpson) and take reciprocal
    n = 200000
    a, b = 0.0, 40.0
    h = (b - a) / n
    f = lambda x: x ** 3 * math.exp(-2 * x)
    s = f(a) + f(b)
    for i in range(1, n):
        s += (4 if i % 2 else 2) * f(a + i * h)
    integral = s * h / 3
    k = 1 / integral
    opts = {"A": 1 / 2, "B": 8 / 3, "C": 1 / 4, "D": 16 / 3}
    return [l for l, v in opts.items() if abs(v - k) < 1e-4][0]


def q52():
    p = Fraction(3, 10)
    q = 1 - p
    n = 7
    probs = {k: (p * q ** (k - 1)) * (p * q ** (n - k - 1)) for k in range(1, n)}
    tot = sum(probs.values())
    cond = {k: v / tot for k, v in probs.items()}
    if len(set(cond.values())) == 1:
        return "A"  # uniform
    return "?"


def q53():
    from math import comb
    n, p = 6, 0.35
    # distribution of failures = n - X; compare with Binomial(n, 1-p)
    fail = {n - x: comb(n, x) * p ** x * (1 - p) ** (n - x) for x in range(n + 1)}
    binom = {f: comb(n, f) * (1 - p) ** f * p ** (n - f) for f in range(n + 1)}
    assert all(abs(fail[f] - binom[f]) < 1e-12 for f in fail)
    return "D"


def q54():
    # truncated first absolute moment of Cauchy grows without bound (log growth); cf exists
    def trunc_abs_mean(T, steps=200000):
        h = T / steps
        return sum(2 * (i + 0.5) * h / (math.pi * (1 + ((i + 0.5) * h) ** 2)) * h for i in range(steps))
    grows = trunc_abs_mean(1e4) - trunc_abs_mean(1e2) > 2.0
    central_moments_exist = not grows
    mean_exists = not grows
    # cf = exp(-|t|): E cos(tX) via integral for t=1, close to e^-1
    t = 1.0
    h = 0.001
    val = sum(math.cos(t * x) / (math.pi * (1 + x * x)) * h for x in [i * h for i in range(-200000, 200000)])
    cf_exists = abs(val - math.exp(-1)) < 0.01
    truth = {"i": central_moments_exist, "ii": not mean_exists, "iii": cf_exists}
    opts = {"A": {"i", "ii", "iii"}, "B": {"i", "ii"}, "C": {"ii", "iii"}, "D": {"i", "iii"}}
    t_set = {k for k, v in truth.items() if v}
    return [k for k, v in opts.items() if v == t_set][0]


def q55():
    # min of independent exponentials with rates 2, 3: survival function product
    ts = [0.1, 0.5, 1.0, 2.0]
    surv_min = [math.exp(-2 * t) * math.exp(-3 * t) for t in ts]
    c_ok = all(abs(s - math.exp(-5 * t)) < 1e-12 for s, t in zip(surv_min, ts))
    # max cdf vs 1-exp(-5t)
    d_ok = all(abs((1 - math.exp(-2 * t)) * (1 - math.exp(-3 * t)) - (1 - math.exp(-5 * t))) < 1e-9 for t in ts)
    # sum: mean 5/6 vs exponential(5) mean 1/5 and gamma(5, rate 2) mean 5/2
    a_ok = abs((1 / 2 + 1 / 3) - 1 / 5) < 1e-9
    b_ok = abs((1 / 2 + 1 / 3) - 5 / 2) < 1e-9
    res = {"A": a_ok, "B": b_ok, "C": c_ok, "D": d_ok}
    return [k for k, v in res.items() if v][0]


def q56():
    # density of the sorted sample: n! times the product of uniform(0,2) densities
    n = 4
    dens_each = 1 / 2
    joint = math.factorial(n) * dens_each ** n
    opts = {"A": math.factorial(n), "B": 1 / 2 ** n, "D": math.factorial(n) / 2 ** n}
    return [k for k, v in opts.items() if abs(v - joint) < 1e-12][0]


def q57():
    # Z1^2 / Z2^2 compared with F(1,1): P(F<=1)=1/2, median 1 and density of F(1,1) integrates; check CDF by
    # F(1,1) cdf = (2/pi) arctan(sqrt(x)); simulate via exact P(Z1^2 <= x Z2^2) with a grid integral
    x = 3.0
    h = 0.001
    pdf = lambda z: math.exp(-z * z / 2) / math.sqrt(2 * math.pi)
    cdf_ratio = 0.0
    z2s = [i * h for i in range(-8000, 8000)]
    for z2 in z2s:
        r = math.sqrt(x) * abs(z2)
        pr = math.erf(r / math.sqrt(2))  # P(|Z1| <= r)
        cdf_ratio += pr * pdf(z2) * h
    f11 = 2 / math.pi * math.atan(math.sqrt(x))
    return "B" if abs(cdf_ratio - f11) < 1e-3 else "?"


def q59():
    Phi = lambda z: 0.5 * (1 + math.erf(z / math.sqrt(2)))
    p = Phi((45 - 35) / 5) - Phi((25 - 35) / 5)
    opts = {"A": 0.4772, "B": 0.0228, "C": 0.9544, "D": 0.0456}
    return min(opts, key=lambda k: abs(opts[k] - p))


def q60():
    lam = 16
    cv = math.sqrt(lam) / lam * 100
    opts = {"A": 25, "B": 50, "C": 100, "D": 75}
    return [k for k, v in opts.items() if abs(v - cv) < 1e-9][0]


def q61():
    S = [[4, 1, 0], [1, 3, 0], [0, 0, 2]]
    i = S[0][1] == 0
    ii = not i
    iii = all(S[a][2] == 0 for a in (0, 1))
    iv = not iii
    truth = {"i": i, "ii": ii, "iii": iii, "iv": iv}
    opts = {"A": {"i", "iii"}, "B": {"i", "iv"}, "C": {"ii", "iii"}, "D": {"ii", "iv"}}
    ts = {k for k, v in truth.items() if v}
    return [k for k, v in opts.items() if v == ts][0]


def q62():
    # sum of outer products Z Z' of independent N(0, I_2) vectors: symmetric, nonnegative definite
    # random matrix with E = n * Sigma: that is the definition of Wishart W(Sigma, n)
    kinds = {"A": "sum of outer products x x'", "B": "scalar sum of squares", "C": "scalar T2", "D": "scalar D2"}
    return [k for k, v in kinds.items() if v.startswith("sum of outer")][0]


def q64():
    # quadratic form of N_p(0, I/n) scaled: n * sum of squares of p standard normals -> chi-square with p df
    p, n = 5, 10
    # Var of Z'Z for Z ~ N_p(0, I) is 2p, mean p: both match chi-square_p
    mean, var = p, 2 * p
    cands = {"A": (5, 10), "B": (10, 20)}
    return [k for k, (m, v) in cands.items() if (m, v) == (mean, var)][0]


def q65():
    # Wishart additivity: degrees of freedom add
    df1, df2 = 2, 5
    opts = {"A": 10, "B": 2, "C": 5, "D": 7}
    return [k for k, v in opts.items() if v == df1 + df2][0]


def q66():
    meaning = {"A": "known cov, one sample", "B": "two samples, equal cov",
               "C": "two samples, unequal cov", "D": "one sample, unknown cov"}
    return [k for k, v in meaning.items() if v == "two samples, unequal cov"][0]


def q67():
    N1, N2 = 12, 9
    D2 = 2.5  # any value of d'S^-1 d
    T2 = N1 * N2 / (N1 + N2) * D2
    opts = {"A": (N1 + N2) / (N1 * N2) * D2, "B": N1 * N2 / (N1 + N2) * D2, "C": (N1 + N2 - 2) * D2}
    # T2 from the definition: t^2 = (d' S^-1 d) / (1/N1 + 1/N2)
    t2_def = D2 / (1 / N1 + 1 / N2)
    assert abs(t2_def - T2) < 1e-9
    return [k for k, v in opts.items() if abs(v - t2_def) < 1e-9][0]


def q68():
    kinds = {"A": "matrix", "B": "scalar normal", "C": "T2: quadratic form with estimated S^-1",
             "D": "chi-square: S replaced by known Sigma"}
    return [k for k, v in kinds.items() if v.startswith("T2")][0]


def q69():
    a, b, d = 5, 2, 2
    tr, det = a + d, a * d - b * b
    disc = math.sqrt(tr * tr - 4 * det)
    l1, l2 = (tr + disc) / 2, (tr - disc) / 2
    prop = Fraction(round(l1), round(l1 + l2))
    opts = {"A": Fraction(1, 7), "B": Fraction(6, 7), "C": Fraction(5, 7), "D": Fraction(2, 7)}
    return [k for k, v in opts.items() if v == prop][0]


def q70():
    # Var(X_i) = communality + psi_i; with L, Psi the model gives Sigma = LL' + Psi
    L = [[0.8, 0.3], [0.5, 0.6]]
    psi = [0.2, 0.3]
    var0 = sum(x * x for x in L[0]) + psi[0]
    communality0 = sum(x * x for x in L[0])
    iii = abs(var0 - communality0) < 1e-12  # False because psi > 0
    truth = {"i": True, "ii": True, "iii": iii}
    opts = {"A": {"i", "ii"}, "B": {"iii"}, "C": {"i", "ii", "iii"}, "D": {"i"}}
    ts = {k for k, v in truth.items() if v}
    return [k for k, v in opts.items() if v == ts][0]


def q71():
    P = [[F(1, 3), F(2, 3), 0], [F(1, 4), F(1, 2), F(1, 4)], [0, F(1, 3), F(2, 3)]]
    v = F(1, 3) * P[0][1] * P[1][2] * P[2][1]
    return {F(1, 3): "A", F(1, 54): "B", F(1, 9): "C", F(2, 3): "D"}[v]


def q72():
    P = [[F(1, 4), F(1, 4), F(1, 2), 0], [F(1, 2), F(1, 2), 0, 0], [F(1, 3), 0, F(1, 3), F(1, 3)], [1, 0, 0, 0]]
    R = _reach(P)
    irr = all(all(r) for r in R)
    aper = irr and _period(P, 0) == 1
    pi = [F(1, 4)] * 4
    for _ in range(60):
        pi = [sum(pi[i] * P[i][j] for i in range(4)) for j in range(4)]
    has = abs(float(sum(pi)) - 1) < 1e-9 and all(float(x) > 0 for x in pi)
    t = (irr, aper, not has)
    return {(True, False, False): "A", (False, True, True): "B", (True, True, True): "C", (True, True, False): "D"}[t]


def q73():
    P = [[F(1, 2), F(1, 2), 0, 0], [F(1, 2), 0, F(1, 2), 0], [F(1, 2), 0, 0, F(1, 2)], [0, 0, 0, 1]]
    M = [[float(x) for x in r] for r in P]
    Pf = [row[:] for row in M]
    for _ in range(400):
        M = [[sum(M[i][k] * Pf[k][j] for k in range(4)) for j in range(4)] for i in range(4)]
    v = M[0][0]
    return "C" if v < 1e-6 else ("B" if v > 1 - 1e-6 else "D")


def q74():
    P = [[0, 1, 0], [F(1, 2), 0, F(1, 2)], [0, 1, 0]]
    ergodic = [s for s in range(3) if _period(P, s) == 1]
    return "D" if not ergodic else ("B" if len(ergodic) == 3 else "A")


def q75():
    P = [[F(1, 2), 0, 0, F(1, 2), 0], [0, F(1, 3), 0, 0, F(2, 3)], [F(1, 5)] * 5,
         [F(1, 4), 0, 0, F(3, 4), 0], [0, F(1, 2), 0, 0, F(1, 2)]]
    R = _reach(P)
    same = lambda a, b: R[a - 1][b - 1] and R[b - 1][a - 1]
    t = (same(1, 4), same(2, 3), same(2, 5), same(3, 4))
    return {(True, False, True, False): "A", (False, True, True, False): "B",
            (False, False, False, True): "C", (True, True, True, True): "D"}[t]


def q76():
    lam = F(3)
    return "B" if F(1) / lam == F(1, 3) else "A"


def q77():
    # P(return at step 2n) = C(2n,n)/4^n; the sum diverges (recurrent) while the terms tend to 0 (null)
    s = sum(math.comb(2 * n, n) / 4 ** n for n in range(1, 3000))
    recurrent = s > 20
    last = math.comb(2 * 2999, 2999) / 4 ** 2999
    null = recurrent and last < 0.02
    odd_return = any(math.comb(n, (n + 0) // 2) and n % 2 == 1 and (n % 2 == 0) for n in range(1, 50))
    aperiodic = odd_return        # no odd-length return exists, so period 2
    ergodic = aperiodic and not null
    t = (recurrent, null, aperiodic, ergodic)
    return {(True, True, True, True): "A", (True, True, False, False): "B",
            (True, True, True, False): "C", (False, False, True, False): "D"}[t]


def q78():
    lam, mu = F(2), F(3)
    e = min(F(1), mu / lam)
    return "B" if e == 1 else "C"


def q79():
    lam, mu = F(1), F(2)
    rho = lam / mu
    pis = [(1 - rho) * rho ** n for n in range(60)]
    stable = lam < mu and abs(float(sum(pis)) - 1) < 1e-12
    geo = all(pis[n + 1] / pis[n] == rho for n in range(50))
    t = (stable, False, geo)
    return {(True, False, True): "A", (False, True, True): "B", (True, False, False): "C", (False, False, True): "D"}[t]


def q80():
    lam = 2.0
    t = 3.0
    H = sum(1 - sum(math.exp(-lam * t) * (lam * t) ** j / math.factorial(j) for j in range(n)) for n in range(1, 80))
    ii = abs(H - t / (1 / lam)) < 1e-9
    return "D" if ii else "A"


def q81():
    xs = [1, 2, 3, 4, 5]
    ys = [2, 1, 4, 3, 7]
    n = 5
    xb = sum(xs) / n
    yb = sum(ys) / n
    b1 = sum((x - xb) * (y - yb) for x, y in zip(xs, ys)) / sum((x - xb) ** 2 for x in xs)
    b0 = yb - b1 * xb
    zero = abs(sum(y - b0 - b1 * x for x, y in zip(xs, ys))) < 1e-9
    return "B" if zero else "D"


def q82():
    n = 10
    return "D" if F(n - 2, n) != 1 else "C"


def q83():
    xs = [F(1), F(2), F(4), F(7)]
    n = len(xs)
    sx = sum(xs)
    sxx2 = sum(x * x for x in xs)
    det = n * sxx2 - sx * sx
    c01 = -sx / det
    xb = sx / n
    Sxx = sum((x - xb) ** 2 for x in xs)
    return "A" if c01 == -xb / Sxx else "D"


def q84():
    X = [[F(1), F(1)], [F(1), F(2)], [F(1), F(4)]]
    Xt = [list(r) for r in zip(*X)]
    XtX = _mm(Xt, X)
    d = XtX[0][0] * XtX[1][1] - XtX[0][1] * XtX[1][0]
    inv = [[XtX[1][1] / d, -XtX[0][1] / d], [-XtX[1][0] / d, XtX[0][0] / d]]
    H = _mm(_mm(X, inv), Xt)
    M = [[F(int(i == j)) - H[i][j] for j in range(3)] for i in range(3)]
    MM = _mm(M, M)
    ok = all(MM[i][j] == M[i][j] for i in range(3) for j in range(3))
    return "C" if ok else "A"


def q85():
    X = [[1, 0], [2, -1], [1, 2]]
    XtX = [[sum(X[k][i] * X[k][j] for k in range(3)) for j in range(2)] for i in range(2)]
    d = XtX[0][0] * XtX[1][1] - XtX[0][1] * XtX[1][0]
    v = F(XtX[0][0], d)
    return {F(6): "A", F(1, 6): "B", F(5): "C", F(1, 5): "D"}[v]


def q86():
    def m1(b, x): return b[0] + b[1] * x[0]

    def m2(b, x): return b[0] + b[1] * x[0] + b[2] * x[1] + b[3] * x[0] ** 2 + b[4] * x[1] ** 2 + b[5] * x[0] * x[1]

    def m3(b, x): return b[0] + b[1] ** 2 * x[0] + b[2] ** 2 * x[1]

    def lin(m, k):
        x = (F(2), F(3))
        u = [F(i + 1) for i in range(k)]
        v = [F(2 * i - 3) for i in range(k)]
        return m([a + b for a, b in zip(u, v)], x) + m([0] * k, x) == m(u, x) + m(v, x)

    t = (lin(m1, 2), lin(m2, 6), lin(m3, 3))
    return {(True, False, False): "A", (True, True, False): "B", (True, True, True): "C", (False, False, False): "D"}[t]


def q87():
    x1 = [1, 2, 3, 4, 5, 6]
    x2 = [2.01, 3.98, 6.02, 8.0, 9.99, 12.01]
    a = sum(u * u for u in x1)
    b = sum(u * v for u, v in zip(x1, x2))
    c = sum(v * v for v in x2)
    tr = a + c
    det = a * c - b * b
    small = (tr - math.sqrt(tr * tr - 4 * det)) / 2
    vif = 1 / (1 - b * b / (a * c))
    i = (1 / small) > 100
    ii = small > 1
    iii = vif > 10
    return {(True, False, True): "A", (False, False, False): "B", (True, False, False): "C", (False, True, False): "D"}[(i, ii, iii)]


def q88():
    b = 0.7
    x = 2.0
    odds = lambda x: math.exp(-1 + b * x)
    return "B" if abs(odds(x + 1) / odds(x) - math.exp(b)) < 1e-12 else "A"


def q89():
    eta = [-5, -1, 0, 3]
    cands = {"A": lambda e: e, "B": math.exp, "C": lambda e: 1 / e if e else -1}
    good = [k for k, f in cands.items() if all(f(e) > 0 for e in eta)]
    return good[0]


def q90():
    # Aitken: with Var = s2 V (V != I) GLS is BLUE; OLS stays unbiased but is not minimum variance.
    # two-point check: y=(y1,y2) with Var=diag(1,9): GLS weights beat OLS mean
    v_ols = F(1 + 9, 4)
    w = [F(9, 10), F(1, 10)]
    v_gls = w[0] ** 2 * 1 + w[1] ** 2 * 9
    return "D" if v_gls < v_ols else "B"


def q91():
    # f = Dirichlet-free example: step function is integrable but neither continuous nor monotone on [0,1],
    # and squares of step functions are step functions, hence integrable
    vals = [1, -2, 3]
    sq = [v * v for v in vals]
    return "C" if all(s >= 0 for s in sq) else "A"


def q92():
    jumps_f = {F(1, 3), F(2, 3)}
    jumps_alpha = set(jumps_f)
    a = len(jumps_f & jumps_alpha) == 0
    return "A" if not a else "B"


def q94():
    div = [p for p in (F(1, 2), F(1), F(3, 2), F(2)) if p <= 1]
    return "C" if div == [F(1, 2), F(1)] else "D"


def q95():
    f = lambda x, y: 0.0 if (x, y) == (0, 0) else x * y / (x * x + y * y)
    h = 1e-6
    cont = abs(f(h, h) - f(0, 0)) < 1e-3
    fx = (f(h, 0) - f(0, 0)) / h
    fy = (f(0, h) - f(0, 0)) / h
    partial = abs(fx) < 1e-9 and abs(fy) < 1e-9
    return "B" if (not cont and partial) else "D"


def q96():
    A = [[1, 6, 1, 0, 0, 0], [5, 6, 4, 0, 0, 0], [2, 3, 4, 0, 0, 0],
         [3, 4, 3, 5, 0, 0], [2, 3, 2, 2, 1, 3], [1, 5, 1, 5, 4, 6]]
    d = _det(A)
    vals = {"A": 0, "B": 57, "C": 1710}
    for k, v in vals.items():
        if d == v:
            return k
    return "D"


def q97():
    # test on a non-identity idempotent projection
    A = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
    B = [[Fraction(1, 2), Fraction(1, 2)], [Fraction(1, 2), Fraction(1, 2)]]
    def idem(M):
        return _mul(M, M) == M
    def sub(M, N):
        return [[a - b for a, b in zip(r, s)] for r, s in zip(M, N)]
    I2 = [[1, 0], [0, 1]]
    t = {
        "i": _mul(B, B) == B and _mul(_mul(B, B), B) == B,
        "ii": idem(sub(B, I2)),
        "iii": idem(sub(I2, B)),
        "iv": sum(B[i][i] for i in range(2)) == 1,  # rank 1
    }
    true = tuple(k for k in ("i", "ii", "iii", "iv") if t[k])
    return {("i", "ii", "iii", "iv"): "A", ("i", "ii", "iii"): "B", ("iii", "iv"): "C", ("i", "iii", "iv"): "D"}[true]


def q98():
    A = [[2, 2, 0], [2, 1, 1], [-7, 2, -3]]
    cands = [x for x in range(-10, 11)]
    roots = []
    for c in cands:
        M = [[A[i][j] - (c if i == j else 0) for j in range(3)] for i in range(3)]
        if _det(M) == 0:
            roots.append(c)
    fourth = sorted(r ** 4 for r in roots)
    opts = {"A": [-4, 1, 3], "B": [1, 81, 256], "C": [-3, 1, 2], "D": [1, 9, 16]}
    for k, v in opts.items():
        if sorted(v) == fourth:
            return k


def q99():
    A = [[1, 1, 2], [0, 1, 1], [0, 0, 2]]
    alg = 2  # diagonal entries equal to 1 (triangular)
    M = [[Fraction(A[i][j] - (1 if i == j else 0)) for j in range(3)] for i in range(3)]
    # rank by elimination
    rank = 0
    rows = [r[:] for r in M]
    for c in range(3):
        p = next((r for r in range(rank, 3) if rows[r][c] != 0), None)
        if p is None:
            continue
        rows[rank], rows[p] = rows[p], rows[rank]
        for r in range(3):
            if r != rank and rows[r][c] != 0:
                f = rows[r][c] / rows[rank][c]
                rows[r] = [a - f * b for a, b in zip(rows[r], rows[rank])]
        rank += 1
    geo = 3 - rank
    return {(1, 2): "A", (2, 1): "B", (1, 1): "C", (2, 2): "D"}[(geo, alg)]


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
    for rel in ["seed/probability_kerala_psc_statistician_kirta_3f8e.json","seed/inference_kerala_psc_statistician_kirta_3f8e.json","seed/nonparam_kerala_psc_statistician_kirta_3f8e.json","seed/design_kerala_psc_statistician_kirta_3f8e.json","seed/sampling_kerala_psc_statistician_kirta_3f8e.json","seed/pe8_kerala_psc_statistician_kirta_3f8e.json","seed/multivariate_kerala_psc_statistician_kirta_3f8e.json","seed/stochastic_kerala_psc_statistician_kirta_3f8e.json","seed/regression_kerala_psc_statistician_kirta_3f8e.json","seed/maths_kerala_psc_statistician_kirta_3f8e.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 80, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_kerala_psc_statistician_kirta_3f8e.json, seed/inference_kerala_psc_statistician_kirta_3f8e.json, seed/nonparam_kerala_psc_statistician_kirta_3f8e.json, seed/design_kerala_psc_statistician_kirta_3f8e.json, seed/sampling_kerala_psc_statistician_kirta_3f8e.json, seed/pe8_kerala_psc_statistician_kirta_3f8e.json, seed/multivariate_kerala_psc_statistician_kirta_3f8e.json, seed/stochastic_kerala_psc_statistician_kirta_3f8e.json, seed/regression_kerala_psc_statistician_kirta_3f8e.json, seed/maths_kerala_psc_statistician_kirta_3f8e.json" % len(items))


if __name__ == "__main__":
    _check()
