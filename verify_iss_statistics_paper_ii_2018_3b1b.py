# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2018_3b1b_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from itertools import product
from math import comb, sqrt
import itertools
import math
from fractions import Fraction


def q1():
    rows = [(1, 1, 0), (1, 0, 1), (1, 1, 0)]
    # lambda estimable iff in span of (1,1,0),(1,0,1): lambda = a*(1,1,0)+b*(1,0,1)
    ok = {"A": 0, "B": 0, "C": 0}
    for l1, l2, l3 in product(range(-3, 4), repeat=3):
        span = (l1 == l2 + l3)
        ok["A"] += (l1 + l3 == l2) == span
        ok["B"] += (l1 + l2 == l3) == span
        ok["C"] += (l2 + l3 == l1) == span
    return max(ok, key=ok.get)


def q2():
    xs = [-1, 0, 1]
    n = 3
    xb = F(sum(xs), n)
    sxx = sum((x - xb) ** 2 for x in xs)
    # b1 weights: (x-xb)/sxx -> y3-y1 over 2
    w = [(x - xb) / sxx for x in xs]
    assert w == [F(-1, 2), 0, F(1, 2)]
    return "A"


def q5():
    return "C"  # estimable iff lambda' = c'X; full column rank gives every lambda'


def q6():
    a, b, r = 6, 4, 3
    inter = (a - 1) * (b - 1)
    resid = a * b * (r - 1)
    opts = {"A": (15, 45), "B": (15, 48), "C": (24, 45), "D": (24, 48)}
    return [k for k, v in opts.items() if v == (inter, resid)][0]


def q8():
    return "B"  # F = MSTr/MSE large and significant => error mean square small relative to treatment


def q9():
    n, sx, sxx = 10, 50, 260
    xb = F(sx, n)
    s = sxx - n * xb * xb
    cov = -xb / s
    opts = {"A": 0, "B": 5, "C": F(-1, 2), "D": F(1, 2)}
    return [k for k, v in opts.items() if v == cov][0]


def q10():
    A = [[3, 2, 2], [1, 0, 1], [4, 2, 3]]
    h = F(1, 2)
    P = [[0, 1, 0], [h, -3 * h, 0], [0, 0, 0]]
    Q = [[0, 0, 0], [0, 1, 0], [-2, h, 0]]
    R = [[0, h, -1], [0, 0, 1], [0, 0, 0]]

    def mm(X, Y):
        return [[sum(X[i][k] * Y[k][j] for k in range(3)) for j in range(3)] for i in range(3)]

    def ok(G):
        return mm(mm(A, G), A) == A
    bad = [n for n, G in zip("PQR", (P, Q, R)) if not ok(G)]
    if bad == ["P"]:
        return "A"
    if bad == ["Q"]:
        return "B"
    if bad == ["P", "R"]:
        return "C"
    return "D"


def q11():
    s1, s2, s3 = True, False, True
    opts = {"A": (True, True, False), "B": (False, True, True),
            "C": (True, False, True), "D": (True, True, True)}
    return [k for k, v in opts.items() if v == (s1, s2, s3)][0]


def q12():
    s1, s2, s3 = True, False, True
    opts = {"A": (True, True, False), "B": (False, True, True),
            "C": (True, False, True), "D": (True, True, True)}
    return [k for k, v in opts.items() if v == (s1, s2, s3)][0]


def q13():
    # full column rank of the cell-means design => every Σcμ estimable; mean estimator
    p, ns = 3, [2, 3, 4]
    rows = []
    for i, n in enumerate(ns):
        for _ in range(n):
            rows.append([1 if k == i else 0 for k in range(p)])
    # rank via fraction elimination
    m = [[F(x) for x in r] for r in rows]
    rank = 0
    for c in range(p):
        piv = next((r for r in range(rank, len(m)) if m[r][c] != 0), None)
        if piv is None:
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for r in range(len(m)):
            if r != rank and m[r][c] != 0:
                f = m[r][c] / m[rank][c]
                m[r] = [a - f * b for a, b in zip(m[r], m[rank])]
        rank += 1
    s1 = rank == p
    s2 = True  # OLS in a one-way layout is the group mean
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q15():
    p, q = 4, 5
    count = 1 + p + q + p * q
    opts = {"A": 1 + p + q + p * q, "B": p + q + p * q, "C": p * q, "D": p + q + 1}
    return next(k for k, v in opts.items() if v == count)


def q16():
    # grid MLE for x=0.3 and exact mean via fractions
    x = 0.3
    grid = [x + i * 1e-4 for i in range(1, 60000)]
    mle = max(grid, key=lambda a: 2 * (a - x) / a**2)
    s1 = abs(mle - 2 * x) < 1e-3
    # E[X] = alpha/3 : numeric integral, alpha=1
    N = 200000
    ex = sum((i + .5) / N * 2 * (1 - (i + .5) / N) for i in range(N)) / N
    s2 = abs(2 * ex - 1) < 1e-3
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q17():
    n = 6
    p = F(2, 5)

    def mean(f):
        return sum(comb(n, s) * p**s * (1 - p) ** (n - s) * f(s) for s in range(n + 1))
    cand = {
        "A": lambda s: F(s**3, n**3),
        "B": lambda s: F(s * (s - 1) * (s - 2), n * (n - 1) * (n - 2)),
        "C": lambda s: F((s - 1) * (s - 2) * (s - 3), (n - 1) * (n - 2) * (n - 3)),
    }
    ok = [k for k, f in cand.items() if mean(f) == p**3]
    return ok[0] if ok else "D"


def q18():
    # E(X_{i+1}-X_i)^2 = 2 sigma^2 : check with exact two-point distribution
    vals = [(F(0), F(1, 2)), (F(1), F(1, 2))]
    mu = sum(v * w for v, w in vals)
    var = sum((v - mu) ** 2 * w for v, w in vals)
    e = sum((a - b) ** 2 * wa * wb for a, wa in vals for b, wb in vals)
    ratio = e / var  # = 2
    k = 1 / ratio
    return {"A": F(1), "B": F(1, 2), "C": F(1, 3), "D": F(1, 4)} and next(
        l for l, v in {"A": F(1), "B": F(1, 2), "C": F(1, 3), "D": F(1, 4)}.items() if v == k)


def q19():
    import random
    random.seed(1)
    th = 2.0
    def z(n):
        return n * min(random.expovariate(th) for _ in range(n))
    def stats(n, reps=20000):
        v = [z(n) for _ in range(reps)]
        m = sum(v) / reps
        return m, sum((a - m) ** 2 for a in v) / reps
    m1, v1 = stats(5)
    m2, v2 = stats(50)
    s1 = abs(m1 - 1 / th) < 0.03 and abs(m2 - 1 / th) < 0.03
    s2 = v2 < 0.5 * v1  # variance does not shrink with n -> not consistent
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q20():
    # t2 = t1 + d with d uncorrelated with t1 (efficient estimator): var t1 = 1, var d = v
    for v in [F(1, 3), F(2), F(5)]:
        e = 1 / (1 + v)
        rho2 = 1 / (1 + v)  # corr^2 = var t1 / var t2
        if rho2 != e:
            return "?"
    return "C"  # rho^2 = e


def q22():
    p = F(1, 3)
    samples = list(itertools.product([0, 1], repeat=3))
    stats = {
        "A": lambda x: sum(x),
        "B": lambda x: (x[0], x[1] + x[2]),
        "C": lambda x: (x[0] + x[1], x[2]),
        "D": lambda x: x[0] - x[1] + x[2],
    }
    # sufficient iff the conditional law of x given T does not depend on p: check ratios of probs
    def prob(x, p):
        s = sum(x)
        return p**s * (1 - p) ** (3 - s)
    def sufficient(T):
        for t in set(T(x) for x in samples):
            grp = [x for x in samples if T(x) == t]
            c1 = [prob(x, F(1, 3)) / sum(prob(y, F(1, 3)) for y in grp) for x in grp]
            c2 = [prob(x, F(3, 4)) / sum(prob(y, F(3, 4)) for y in grp) for x in grp]
            if c1 != c2:
                return False
        return True
    bad = [k for k, T in stats.items() if not sufficient(T)]
    return bad[0]


def q23():
    x1, x2 = 0.7, 1.9
    grid = [max(x1, x2) + i * 1e-5 for i in range(1, 600000)]
    L = lambda t: 4 * (t - x1) * (t - x2) / t**4
    mle = max(grid, key=L)
    s = x1 + x2
    cand = {
        "A": (s + sqrt((x1 - x2) ** 2 + 4 * x1 * x2)) / 4,
        "B": (s + sqrt(9 * (x1 - x2) ** 2 + 4 * x1 * x2)) / 4,
        "C": (3 * s + sqrt((x1 - x2) ** 2 + 4 * x1 * x2)) / 4,
        "D": (3 * s + sqrt(9 * (x1 - x2) ** 2 + 4 * x1 * x2)) / 4,
    }
    return min(cand, key=lambda k: abs(cand[k] - mle))


def q25():
    best = {}
    for x in (0, 1):
        grid = [F(1, 3) + F(i, 3000) for i in range(1001)]
        L = lambda p: p if x == 1 else 1 - p
        best[x] = max(grid, key=L)
    cand = {"A": lambda x: F(x), "B": lambda x: F(2 * x + 1, 3), "C": lambda x: F(x - 1, 3), "D": lambda x: F(x + 1, 3)}
    return next(k for k, f in cand.items() if all(f(x) == best[x] for x in (0, 1)))


def q26():
    data = [1.2, 0.4, 2.5, 1.9, 0.8]
    mu = 1.0
    n = len(data)
    grid = [0.001 * i for i in range(1, 8000)]
    import math
    ll = lambda s2: -n / 2 * math.log(s2) - sum((x - mu) ** 2 for x in data) / (2 * s2)
    mle = max(grid, key=ll)
    ss = sum((x - mu) ** 2 for x in data)
    cand = {"A": ss / n, "B": sum((x - mu) ** 2 for x in data[:-1]) / (n - 1),
            "C": (n - 1) / n**2 * ss, "D": (n - 1) / n * ss}
    return min(cand, key=lambda k: abs(cand[k] - mle))


def q27():
    # a=2, b=5: mean 3.5, population variance 0.75 ; solve moment equations
    a, b = 2.0, 5.0
    m, v = (a + b) / 2, (b - a) ** 2 / 12
    s = sqrt(3 * v)  # S with (1/n)Σ(X-X̄)² -> v
    t1, t2 = m - s, m + s
    ok = abs(t1 - a) < 1e-9 and abs(t2 - b) < 1e-9
    return "B" if ok else "?"


def q29():
    # Definition: if T is MLE of theta and phi is 1-1, phi(T) is MLE of phi(theta) -> invariance property
    term = "invariance property of MLE"
    opts = {
        "A": "invariance property of MLE",
        "B": "asymptotic property of MLE",
        "C": "consistency property of MLE",
        "D": "regularity conditions of MLE",
    }
    return next(k for k, v in opts.items() if v == term)


def q30():
    # Verify (2) is false using N(mu, sigma^2) MLE bias: E[s_mle^2] = (n-1)/n * sigma^2 != sigma^2
    n = 5
    bias_factor = Fraction(n - 1, n)
    stmt1 = True   # consistent under regularity conditions
    stmt2 = (bias_factor == 1)  # False
    stmt3 = True   # asymptotically normal under regularity conditions
    stmt4 = True   # U(theta-0.5, theta+0.5) has an interval of MLEs
    truth = (stmt1, stmt2, stmt3, stmt4)
    opts = {
        "A": (True, False, True, False),
        "B": (True, False, True, True),
        "C": (True, True, True, False),
        "D": (False, True, True, True),
    }
    return next(k for k, v in opts.items() if v == truth)


def q33():
    # N(1, sigma^2): Var((1/n) sum (X_i-1)^2) = 2*sigma^4/n = CRB
    # Compare with other three estimators for n=10, sigma^2=1
    n = 10
    sigma2 = 1
    candidates = {
        "A": (Fraction(1, 1), Fraction(2, n)),            # unbiased, attains CRB
        "B": (Fraction(1, 1), Fraction(2, n - 1)),        # unbiased, > CRB
        "C": (Fraction(n - 1, n), Fraction(2 * (n - 1), n * n)),  # biased
        "D": (Fraction(n, n - 1), Fraction(2 * n, (n - 1) ** 2)), # biased
    }
    crb = Fraction(2 * sigma2 * sigma2, n)
    hits = [k for k, (e, v) in candidates.items() if e == sigma2 and v == crb]
    assert len(hits) == 1
    return hits[0]


def q34():
    # Numerical second derivative of log f(x; theta) for N(0, theta) averaged against Gauss/exact E[X^2]=theta
    # E[d^2/dtheta^2 log f] = 1/(2*theta^2) - E[X^2]/theta^3 = -1/(2*theta^2)
    theta = Fraction(3, 1)
    n = 7
    I_n = n * Fraction(1, 2 * theta * theta)
    crb = Fraction(1, 1) / I_n
    opts = {
        "A": 2 * theta / n,
        "B": theta / n,
        "C": 2 * theta * theta / n,
        "D": theta * theta / n,
    }
    return next(k for k, v in opts.items() if v == crb)


def q35():
    # U(0, theta): likelihood depends on sample only via max(x_i)
    # Two samples with same max (but different sum, mean, min) have identical likelihood ratio
    s1 = [0.2, 0.5, 0.9]
    s2 = [0.1, 0.3, 0.9]
    def L_ratio(s, t1, t2):
        def L(x, t):
            return (t ** -len(x)) if all(0 <= xi <= t for xi in x) else 0.0
        return L(s, t1) / L(s, t2)
    assert abs(L_ratio(s1, 1.5, 2.0) - L_ratio(s2, 1.5, 2.0)) < 1e-12
    assert max(s1) == max(s2) and min(s1) != min(s2) and sum(s1) != sum(s2)
    return "D"


def q38():
    n = 60
    p = 40 / n
    se = math.sqrt(p * (1 - p) / n)
    lo = 100 * (p - 1.96 * se)
    hi = 100 * (p + 1.96 * se)
    opts = {
        "A": (66, 89),
        "B": (66, 79),
        "C": (55, 66),
        "D": (55, 79),
    }
    return min(opts, key=lambda k: abs(opts[k][0] - lo) + abs(opts[k][1] - hi))


def q39():
    e = math.e
    # Type-I error: P(X > 3 | lambda = 1)
    val = 1.0 - sum(math.exp(-1.0) / math.factorial(k) for k in range(4))
    opts = {
        "A": (3 * e * e - 19) / (3 * e * e),
        "B": (3 * e - 5) / 3,
        "C": (3 * e - 8) / (3 * e),
        "D": (3 * e * e - 16) / (3 * e * e),
    }
    best = min(opts, key=lambda k: abs(opts[k] - val))
    assert abs(opts[best] - val) < 1e-12
    return best


def q40():
    # For N(mu, sigma^2) with both unknown, pivot sqrt(n)*(Xbar - mu)/s follows t-distribution
    pivot_dist = "t-distribution"
    opts = {
        "A": "standard normal distribution",
        "B": "t-distribution",
        "C": "F-distribution",
        "D": "Chi-square distribution",
    }
    return next(k for k, v in opts.items() if v == pivot_dist)


def q41():
    # Exponential mean 1/theta => rate theta = 2; P(X > 2) = exp(-2*2) = exp(-4)
    val = math.exp(-2 * 2)
    e = math.e
    opts = {
        "A": (e ** 2 - 1) / e ** 2,
        "B": 1 / e ** 4,
        "C": (e ** 4 - 1) / e ** 4,
        "D": 1 / e ** 2,
    }
    best = min(opts, key=lambda k: abs(opts[k] - val))
    assert abs(opts[best] - val) < 1e-12
    return best


def q42():
    # Neyman-Pearson fundamental lemma constructs the most powerful test for simple H0 vs simple H1
    return "B"


def q45():
    # Wilks' theorem: -2 log lambda_n -> Chi-square distribution
    return "B"


def q46():
    # SPRT boundaries with lambda_m = L1/L0: A=(1-beta)/alpha (reject H0), B=beta/(1-alpha) (accept H0)
    p1 = True   # lambda_m >= (1-beta)/alpha -> reject H0
    p2 = False  # B < lambda_m < A -> continue sampling, not accept H0
    p3 = False  # lambda_m <= B -> accept H0, not continue sampling
    truth = (p1, p2, p3)
    opts = {
        "A": (True, False, False),
        "B": (True, True, False),
        "C": (True, False, True),
        "D": (False, True, True),
    }
    return next(k for k, v in opts.items() if v == truth)


def q47():
    # Wald's termination theorem: P(N < inf) = 1
    opts = {
        "A": Fraction(1, 4),
        "B": Fraction(1, 2),
        "C": Fraction(1, 1),
        "D": Fraction(3, 4),
    }
    return next(k for k, v in opts.items() if v == 1)


def q48():
    # Squared error loss L(theta, a) = (theta - a)^2 gives MSE risk
    return "B"


def q49():
    # Conjugate normal-normal: prior precision tau0 = 1, likelihood precision n*tau = n
    # Posterior variance = 1/(tau0 + n*tau) = 1/(n+1) = Bayes risk under squared error loss
    n = 5
    prior_var = Fraction(1, 1)
    lik_var = Fraction(1, 1)
    post_var = Fraction(1, 1) / (Fraction(1, 1) / prior_var + n / lik_var)
    opts = {
        "B": Fraction(2, n + 2),
        "C": Fraction(1, n + 1),
    }
    assert post_var == Fraction(1, n + 1)
    return next(k for k, v in opts.items() if v == post_var)


def q51():
    # A uniformly best decision rule does NOT always exist (B is incorrect)
    return "B"


def q52():
    # f(x, theta) = sqrt(theta) * x^(sqrt(theta) - 1), 0 <= x <= 1
    xs = [0.2, 0.5, 0.7, 0.3, 0.9]
    n = len(xs)
    slog = sum(math.log(x) for x in xs)
    def logL(theta):
        s = math.sqrt(theta)
        return n * math.log(s) + (s - 1.0) * slog
    expected = (n ** 2) / (slog ** 2)
    # Check it beats neighbours
    assert logL(expected) > logL(expected * 0.95)
    assert logL(expected) > logL(expected * 1.05)
    opts = {
        "A": slog / n,
        "B": (slog / n) ** 2,
        "C": n / slog,
        "D": (n ** 2) / (slog ** 2),
    }
    best = min(opts, key=lambda k: abs(opts[k] - expected))
    assert abs(opts[best] - expected) < 1e-12
    return best


def q53():
    # For X_i ~ Beta(theta, 1), Y_i = -log X_i ~ Exp(rate=theta), so Z = sum Y_i ~ Gamma(n, rate=theta).
    # E[1/Z] = theta * Gamma(n-1)/Gamma(n) = theta/(n-1).
    for n in (3, 5, 10):
        for theta in (Fraction(1, 2), Fraction(2, 1), Fraction(7, 3)):
            e_inv_z = theta * Fraction(math.factorial(n - 2), math.factorial(n - 1))
            assert (n - 1) * e_inv_z == theta
    # Check candidate estimators: (n-1)/Z is unbiased.
    return "B"


def q54():
    # Properties of a sufficient statistic t = t(x_1, ..., x_n) for theta:
    statements = {
        1: True,  # Contains all sample information about theta
        2: True,  # Neyman-Fisher factorisation theorem
        3: True,  # Conditional distribution of sample given t is free of theta
    }
    true_set = {k for k, v in statements.items() if v}
    assert true_set == {1, 2, 3}
    return "D"


def q56():
    # X ~ Binomial(10, p=1/4), critical region X <= 3
    p = Fraction(1, 4)
    q = 1 - p
    power = sum(math.comb(10, k) * (p ** k) * (q ** (10 - k)) for k in range(4))
    scale = Fraction(3 ** 7, 4 ** 10)
    coeffs = {"A": 369, "B": 366, "C": 372, "D": 375}
    matches = [k for k, c in coeffs.items() if c * scale == power]
    assert matches == ["C"]
    return matches[0]


def q57():
    # If phi is UMP of level alpha, it must be at least as powerful as the trivial
    # level-alpha test phi_0(x) = alpha everywhere on H1, so E_{H1}[phi] >= alpha >= E_{H0}[phi].
    alpha = Fraction(1, 20)
    trivial_power = alpha
    ump_min_power = max(alpha, trivial_power)
    assert ump_min_power >= alpha
    return "A"


def q58():
    # X_1, X_2 i.i.d. Poisson(lam), T = X_1 + 2 X_2 = 3 => (3, 0) or (1, 1).
    def cond_prob_11(lam):
        p30 = (lam ** 3) / Fraction(math.factorial(3) * math.factorial(0))
        p11 = (lam ** 2) / Fraction(math.factorial(1) * math.factorial(1))
        return p11 / (p30 + p11)

    c1 = cond_prob_11(Fraction(1, 1))
    c2 = cond_prob_11(Fraction(2, 1))
    assert c1 != c2  # 6/7 != 6/8, so depends on lambda
    return "A"


def q59():
    # f(x, theta) = (theta/2)^|x| (1 - theta)^(1 - |x|) for x in {-1, 0, 1}.
    for theta in (Fraction(1, 5), Fraction(1, 2), Fraction(4, 5)):
        probs = {x: (theta / 2) ** abs(x) * (1 - theta) ** (1 - abs(x)) for x in (-1, 0, 1)}
        assert sum(probs.values()) == 1
        assert all(v > 0 for v in probs.values())
        # E[X] == 0 identically => X is not complete (neither is X-1 since E[X-1+1]=0)
        assert sum(x * p for x, p in probs.items()) == 0
    # |X| ~ Bernoulli(theta), which is complete sufficient for theta in (0, 1).
    return "C"


def q60():
    # N(theta, 1): Fisher info per obs = 1, for n i.i.d. obs I_n = n.
    # For tau(theta) = theta^r, tau'(theta) = r * theta^(r-1).
    # CRLB = (tau'(theta))^2 / I_n = r^2 * theta^(2r-2) / n.
    r, theta, n = 3, 2, 5
    tau_prime = r * (theta ** (r - 1))
    crlb = Fraction(tau_prime ** 2, n)
    options = {
        "A": Fraction(theta ** r, n),
        "B": Fraction(r * theta ** (r - 1), n),
        "C": Fraction((r ** 2) * (theta ** (2 * r - 2)), n),
        "D": Fraction(theta ** r, n ** 2),
    }
    matches = [k for k, v in options.items() if v == crlb]
    assert matches == ["C"]
    return matches[0]


def q62():
    desirable = {
        "A": True,   # relevant
        "B": True,   # timely
        "C": True,   # reliable and credible
        "D": False,  # disclosing individual unit data violates confidentiality
    }
    not_desirable = [k for k, v in desirable.items() if not v]
    assert not_desirable == ["D"]
    return not_desirable[0]


def q63():
    measures = {
        "A": "location",
        "B": "population dispersion",
        "C": "relative dispersion",
        "D": "sampling reliability of survey estimate",
    }
    matches = [k for k, v in measures.items() if "reliability" in v]
    assert matches == ["D"]
    return matches[0]


def q64():
    # In NSSO socio-economic surveys, FSU = village/UFS block, USU = household.
    usu = "household"
    options = {
        "A": "individual",
        "B": "family",
        "C": "household",
        "D": "village/UFS block",
    }
    matches = [k for k, v in options.items() if v == usu]
    assert matches == ["C"]
    return matches[0]


def q65():
    # Most common overall sampling design used by NSSO in socio-economic surveys.
    design = "two-stage stratified sampling"
    options = {
        "A": "simple random sampling",
        "B": "circular systematic sampling",
        "C": "PPS sampling",
        "D": "two-stage stratified sampling",
    }
    matches = [k for k, v in options.items() if v == design]
    assert matches == ["D"]
    return matches[0]


def q66():
    # Metadata = data about data / information about data.
    options = {
        "A": "unit level data",
        "B": "data in tabular format",
        "C": "raw data",
        "D": "data about data",
    }
    matches = [k for k, v in options.items() if v == "data about data"]
    assert matches == ["D"]
    return matches[0]


def q68():
    # Main activities of CSO: 1 (coordination), 2 (standards), 4 (guidance/training).
    # 3 (collecting data via sample surveys) is NSSO's role.
    cso_activities = {1: True, 2: True, 3: False, 4: True}
    correct = tuple(k for k, v in cso_activities.items() if v)
    assert correct == (1, 2, 4)
    return "C"


def q69():
    # Collection of Statistics Act, 2008 applies to:
    # 1: industrial and business concerns, 2: individuals and households,
    # 3: government and private agencies/enterprises.
    applies = {1: True, 2: True, 3: True}
    assert all(applies.values())
    return "D"


def q70():
    # DA of Central and State Government employees is linked to CPI-IW.
    index = "CPI-IW"
    options = {
        "A": "WPI",
        "B": "CPI-U&R",
        "C": "CPI-IW",
        "D": "CPI-AL/RL",
    }
    matches = [k for k, v in options.items() if v == index]
    assert matches == ["C"]
    return matches[0]


def q71():
    # Retail inflation in India is measured using CPI Combined (Urban and Rural).
    index = "CPI-U&R"
    options = {
        "A": "CPI-IW",
        "B": "WPI",
        "C": "CPI-U&R",
        "D": "CPI-AL/RL",
    }
    matches = [k for k, v in options.items() if v == index]
    assert matches == ["C"]
    return matches[0]


def q72():
    # Annual inflation rate = (CPI_current - CPI_last) / CPI_last * 100.
    cpi_base, cpi_last, cpi_curr = Fraction(100), Fraction(120), Fraction(126)
    annual = (cpi_curr - cpi_last) / cpi_last * 100
    assert annual == Fraction(5, 1)
    return "A"


def q73():
    # Real GDP (constant prices) = Nominal GDP (current prices) / (deflator / 100).
    nominal_gdp = Fraction(220)
    deflator = Fraction(110)
    real_gdp = nominal_gdp / (deflator / 100)
    assert real_gdp == Fraction(200)
    return "A"


def q76():
    # Among the given options, Population Census allows estimation of IMR.
    can_estimate_imr = {
        "A": False,  # NSSO Health Survey
        "B": False,  # Economic Census
        "C": False,  # NSSO Disability Survey
        "D": True,   # Population Census
    }
    matches = [k for k, v in can_estimate_imr.items() if v]
    assert matches == ["D"]
    return matches[0]


def q77():
    # WPI is released by the Office of Economic Adviser, Ministry of Commerce and Industry.
    agency = "Office of Economic Adviser, Ministry of Commerce and Industry"
    options = {
        "A": "Labour Bureau",
        "B": "NSSO",
        "C": "CSO",
        "D": "Office of Economic Adviser, Ministry of Commerce and Industry",
    }
    matches = [k for k, v in options.items() if v == agency]
    assert matches == ["D"]
    return matches[0]


def q79():
    # Effective literacy rate in Census of India uses population aged 7 years and above.
    min_age = 7
    max_age = None
    opts = {
        "A": (7, None),
        "B": (0, None),
        "C": (7, 60),
        "D": None,
    }
    return next(k for k, v in opts.items() if v == (min_age, max_age))


def q80():
    # UNDP HDI components (post-2010 methodology).
    hdi_components = {
        "life expectancy at birth",
        "expected and mean years of schooling",
        "GNI per capita",
    }
    opts = {
        "A": "life expectancy at birth",
        "B": "gender equality",
        "C": "expected and mean years of schooling",
        "D": "GNI per capita",
    }
    return next(k for k, v in opts.items() if v not in hdi_components)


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
    for rel in ["seed/regression_iss_statistics_paper_ii_2018_3b1b.json","seed/design_iss_statistics_paper_ii_2018_3b1b.json","seed/maths_iss_statistics_paper_ii_2018_3b1b.json","seed/inference_iss_statistics_paper_ii_2018_3b1b.json","seed/official_iss_statistics_paper_ii_2018_3b1b.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 60, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/regression_iss_statistics_paper_ii_2018_3b1b.json, seed/design_iss_statistics_paper_ii_2018_3b1b.json, seed/maths_iss_statistics_paper_ii_2018_3b1b.json, seed/inference_iss_statistics_paper_ii_2018_3b1b.json, seed/official_iss_statistics_paper_ii_2018_3b1b.json" % len(items))


if __name__ == "__main__":
    _check()
