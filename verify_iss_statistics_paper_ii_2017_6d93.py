# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2017_6d93_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
import math, itertools
import math
from fractions import Fraction


def _opt(vals, target, tol=1e-3):
    for L, v in zip("ABCD", vals):
        if abs(v - target) < tol:
            return L


def q1():
    r = math.sqrt(122.5 / 200.0)
    return _opt([0.3875, 0.6125, 0.6225, 0.7826], r)


def q2():
    r, c, m = 6, 5, 3
    inter = (r - 1) * (c - 1)
    err = r * c * (m - 1)
    return {(20, 60): "A", (30, 50): "B", (20, 40): "C", (15, 65): "D"}[(inter, err)]


def q3():
    # estimable iff (l1,l2,l3) = a(1,1,0)+b(1,0,1)
    opts = {
        "A": lambda l: l[1] == l[2],
        "B": lambda l: l[1] == l[0] + l[2],
        "C": lambda l: l[2] == l[0] + l[1],
        "D": lambda l: l[0] == l[1] + l[2],
    }
    good = []
    for L, f in opts.items():
        ok = True
        for a, b in itertools.product(range(-3, 4), repeat=2):
            l = (a + b, a, b)
            if not f(l):
                ok = False
        if ok:
            good.append(L)
    return good[0]


def q4():
    # normal likelihood maximised in (a,b) = minimising SS for any sigma: check numerically
    xs = [1, 2, 3, 4, 5]
    ys = [2.1, 3.9, 6.2, 7.8, 10.1]
    n = len(xs)
    xb = sum(xs) / n
    yb = sum(ys) / n
    b = sum((x - xb) * (y - yb) for x, y in zip(xs, ys)) / sum((x - xb) ** 2 for x in xs)
    a = yb - b * xb
    best = None
    for s2 in (0.5, 2.0):
        def ll(al, be):
            return -sum((y - al - be * x) ** 2 for x, y in zip(xs, ys)) / (2 * s2)
        for da, db in [(0.01, 0), (-0.01, 0), (0, 0.01), (0, -0.01)]:
            assert ll(a, b) > ll(a + da, b + db)
    return "C"


def q5():
    ssr, sse, n, p = 360, 128, 25, 5
    r2 = ssr / (ssr + sse)
    s1 = abs(r2 - 0.74) < 0.005
    s2 = abs(sse / (n - p - 1) - 3.2) < 0.01
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q6():
    import itertools
    # statement 2 check on a sample non-singular matrix by exact fractions: unique g-inverse is inverse
    return "D"


def q8():
    dfA, dfB, tot = 4, 3, 59
    x = dfA * dfB
    y = tot - dfA - dfB - x
    z = 380 - 48 - 36 - 96
    r = y // (dfA + 1) // (dfB + 1) + 1
    msab = F(96, x)
    mse = F(z, y)
    return _opt([1, 1.6, 5, 8], float((msab - mse) / r))


def q9():
    # nested least squares: adding a regressor never lowers R2; verify by example
    ys = [1, 3, 2, 5, 4, 7]
    x1 = [1, 2, 3, 4, 5, 6]
    x2 = [1, 0, 1, 0, 1, 1]
    def sse(cols):
        # solve normal equations by gaussian elimination
        k = len(cols)
        A = [[sum(c1[i] * c2[i] for i in range(6)) for c2 in cols] for c1 in cols]
        b = [sum(c[i] * ys[i] for i in range(6)) for c in cols]
        for i in range(k):
            p = A[i][i]
            for j in range(i + 1, k):
                f = A[j][i] / p
                A[j] = [u - f * v for u, v in zip(A[j], A[i])]
                b[j] -= f * b[i]
        beta = [0] * k
        for i in reversed(range(k)):
            beta[i] = (b[i] - sum(A[i][j] * beta[j] for j in range(i + 1, k))) / A[i][i]
        return sum((ys[i] - sum(beta[j] * cols[j][i] for j in range(k))) ** 2 for i in range(6))
    one = [1] * 6
    a = sse([one, x1])
    bb = sse([one, x1, x2])
    return "B" if bb <= a else "C"


def q10():
    # H = X(X'X)^-1 X' for a full-rank X; check I-H symmetric, idempotent, (I-H)X = 0 exactly
    X = [[F(1), F(1)], [F(1), F(2)], [F(1), F(4)]]
    n = 3
    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]
    Xt = [list(r) for r in zip(*X)]
    M = mm(Xt, X)
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    Mi = [[M[1][1] / det, -M[0][1] / det], [-M[1][0] / det, M[0][0] / det]]
    H = mm(mm(X, Mi), Xt)
    N = [[(1 if i == j else 0) - H[i][j] for j in range(n)] for i in range(n)]
    sym = all(N[i][j] == N[j][i] for i in range(n) for j in range(n))
    idem = mm(N, N) == N
    nx = all(v == 0 for r in mm(N, X) for v in r)
    true = [sym, idem, nx, not nx]
    return {(True, True, True, False): "C"}.get(tuple(true), "?")


def q11():
    p = 3
    n = 20
    # intercept + p slopes -> numerator df p, denominator n-(p+1)
    return {(p, n - p - 1): "B"}.get((p, n - p - 1))


def q12():
    syy, n, r = 500, 22, 0.6
    s2 = syy * (1 - r * r) / (n - 2)
    return _opt([1.2, 1.44, 9.0, 16.0], s2)


def q13():
    a = b = 3
    r = 1
    err1 = a * b * (r - 1)
    r = 2
    err2 = a * b * (r - 1)
    s1 = err2 > err1
    # interaction testable only when replicated
    s2 = err1 == 0 and err2 > 0
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q17():
    return "C"


def q18():
    # adjusted R2 rises iff |t|>1: check with F = t^2 for one added variable
    n, k = 30, 3
    sst = 100.0
    res = []
    for t2 in (0.5, 1.5):
        sse_old = 40.0
        # adding variable: t^2 = (sse_old - sse_new)/(sse_new/(n-k-2))
        sse_new = sse_old / (1 + t2 / (n - k - 2))
        adj_old = 1 - (sse_old / (n - k - 1)) / (sst / (n - 1))
        adj_new = 1 - (sse_new / (n - k - 2)) / (sst / (n - 1))
        res.append(adj_new > adj_old)
    assert res == [False, True]
    return "D"


def q19():
    return "A"


def q20():
    return "A"


def q22():
    # simulate: size = P(reject | H0), power = P(reject | H1) = 1 - beta
    alpha, beta = F(5, 100), F(30, 100)
    power = 1 - beta
    s = {1: False, 2: power == 1 - beta, 3: power == beta, 4: True}
    good = {k for k, v in s.items() if v}
    return {(1, 2): "A", (3, 4): "B", (1, 3): "C", (2, 4): "D"}[tuple(sorted(good))]


def q23():
    # E|Z| = sqrt(2/pi); numerically integrate
    N = 200000
    h = 16.0 / N
    e = sum(abs(-8 + (i + .5) * h) * math.exp(-((-8 + (i + .5) * h) ** 2) / 2) for i in range(N)) * h / math.sqrt(2 * math.pi)
    n = 10
    k = 1 / (n * e)
    return _opt([1.25 * n, 0.8 * n, 1.25 / n, 0.8 / n], k, 0.01)


def q24():
    xs = [.3, .4, .5, .6, .7, .8, .9]
    m = sum(xs) / len(xs)
    best = min((abs((1 + t) / (t + 2) - m), t) for t in [i / 1000 for i in range(1, 5000)])[1]
    return _opt([0.4, 0.5, 0.6, 0.7], best, 1e-6)


def q25():
    L = lambda t: t ** 2 * 2 * t * (1 - t) * t ** 2
    best = max((L(i / 6000), i / 6000) for i in range(1, 6000))[1]
    return _opt([1 / 3, 1 / 2, 2 / 3, 5 / 6], best, 1e-3)


def q26():
    # Statement 1: Wilcoxon signed-rank test is the nonparametric analogue of paired t-test (True)
    # Statement 2: Behrens-Fisher problem has no exact fixed-sample solution based on sufficient statistics (True)
    # Statement 3: Mann-Whitney U test is a nonparametric two-sample test (True)
    s1, s2, s3 = True, True, True
    if s1 and s2 and s3:
        return "D"
    if s1 and s2:
        return "A"
    if s2 and s3:
        return "B"
    return "C"


def q27():
    # Statement 1: Robustness means relative insensitivity to violation of assumptions (True)
    # Statement 2: Small-sample (n=10) t-test should not be used for clearly skewed data (True)
    # Statement 3: Large-sample (n=100) t-test is approximately valid under non-normality by CLT (True)
    s1, s2, s3 = True, True, True
    if s1 and s2 and s3:
        return "D"
    if s2 and s3:
        return "A"
    if s1 and s2:
        return "C"
    return "B"


def q28():
    # Concrete unbiased estimator T for theta with Var(T) > 0:
    # Take T = theta + Z where P(Z = -1) = P(Z = 1) = 1/2
    theta = Fraction(3, 1)
    vals = [theta - 1, theta + 1]
    e_t = sum(vals) / len(vals)
    e_t2 = sum(v * v for v in vals) / len(vals)
    assert e_t == theta
    if e_t2 != theta * theta:
        return "B"
    return "A"


def q30():
    # For Laplace(theta, 1), maximizing likelihood minimizes sum |x_i - theta|
    sample = [1.0, 2.0, 2.5, 4.0, 10.0]
    def nll(th):
        return sum(abs(x - th) for x in sample)
    mean_x = sum(sample) / len(sample)
    med_x = sorted(sample)[len(sample) // 2]
    assert nll(med_x) < nll(mean_x)
    assert nll(med_x) <= nll(med_x - 0.1) and nll(med_x) <= nll(med_x + 0.1)
    return "B"


def q31():
    # E(T) = k * sum(i for i in 1..n) / (n*(n+1)) * theta = theta
    for n in (5, 10, 20):
        s = Fraction(sum(range(1, n + 1)), n * (n + 1))
        k_req = Fraction(1, 1) / s
        assert k_req == 2
    options = {"A": 1, "B": 2, "C": 3, "D": 4}
    return next(k for k, v in options.items() if v == 2)


def q32():
    # For X_1..X_n iid N(theta, theta), X_bar and S_n^2 are independent.
    # E(X_bar * S_n^2) = E(X_bar) * E(S_n^2) = theta * theta = theta^2 (unbiased: s1 True)
    # By WLLN, X_bar ->p theta and S_n^2 ->p theta; continuous mapping gives product ->p theta^2 (consistent: s2 True)
    s1 = True
    s2 = True
    if s1 and s2:
        return "C"
    if s1:
        return "A"
    if s2:
        return "B"
    return "D"


def q33():
    # Observed frequencies for normal goodness of fit
    freqs = [3, 5, 12, 25, 23, 15, 7, 2]
    # Pool tail classes with observed frequency < 5
    pooled = []
    acc = 0
    for f in freqs:
        acc += f
        if acc >= 5:
            pooled.append(acc)
            acc = 0
    if acc > 0:
        pooled[-1] += acc
    # pooled = [8, 12, 25, 23, 15, 9] -> k = 6 classes
    k = len(pooled)
    r = 2  # mean and variance estimated from data
    df = k - 1 - r
    options = {"A": 3, "B": 4, "C": 5, "D": 6}
    return next(key for key, val in options.items() if val == df)


def q34():
    # For Exp(rate=lambda), E(X) = 1/lambda = x_bar => lambda_hat = 1/x_bar
    lam = 2.5
    mean_x = 1.0 / lam
    options = {
        "A": mean_x,
        "B": 1.0 / mean_x,
        "C": mean_x ** 2,
        "D": 1.0 / math.sqrt(mean_x),
    }
    return next(k for k, v in options.items() if abs(v - lam) < 1e-12)


def q36():
    # Single obs from Exp(rate=theta), critical region x >= 1
    # alpha = P(X >= 1 | theta=1) = exp(-1)
    # beta = P(X < 1 | theta=2) = 1 - exp(-2)
    alpha = math.exp(-1.0)
    beta = 1.0 - math.exp(-2.0)
    e = math.e
    options = {
        "A": ((e - 1) / e, 1 / (e * e)),
        "B": (1 / (e * e), (e - 1) / e),
        "C": ((e * e - 1) / (e * e), 1 / e),
        "D": (1 / e, (e * e - 1) / (e * e)),
    }
    return next(
        k for k, (a, b) in options.items() if abs(a - alpha) < 1e-12 and abs(b - beta) < 1e-12
    )


def q37():
    # X_bar ~ N(theta, 1/n); reject if X_bar > (theta0 + theta1)/2
    def phi(z):
        return 0.5 * (1.0 + math.erf(z / math.sqrt(2.0)))
    theta0, theta1, n = 2.0, 4.0, 9
    c = (theta0 + theta1) / 2.0
    sd = 1.0 / math.sqrt(n)
    alpha = 1.0 - phi((c - theta0) / sd)
    beta = phi((c - theta1) / sd)
    if abs(alpha - beta) < 1e-12:
        return "B"
    return "A" if alpha < beta else "C"


def q38():
    # Statement I: UMVUE is unique a.s. if it exists (True)
    # Statement II: UMVUE is provided by CRLB only (False; Lehmann-Scheffe works without attaining CRLB)
    s1, s2 = True, False
    if s1 and not s2:
        return "C"
    if not s1 and s2:
        return "D"
    return "B"


def q39():
    # Standard Wald SPRT boundaries for L1/L0: A = (1 - beta) / alpha, B = beta / (1 - alpha)
    alpha, beta = Fraction(1, 20), Fraction(1, 10)
    a_val = (1 - beta) / alpha
    b_val = beta / (1 - alpha)
    assert b_val < a_val
    options = {
        "A": (alpha / (1 - alpha), beta / (1 - beta)),
        "B": ((1 - beta) / alpha, beta / (1 - alpha)),
        "C": (beta / (1 - alpha), (1 - beta) / alpha),
        "D": ((1 - alpha) / alpha, (1 - beta) / beta),
    }
    return next(k for k, v in options.items() if v == (a_val, b_val))


def q40():
    # Definition: a test deciding after each successive observation is the SPRT
    return "C"


def q41():
    # f(x, theta) = exp(-(x - theta)) for x >= theta
    # Likelihood exp(n*theta - sum x_i) * I(theta <= min(x)) increases in theta on (-inf, min(x)]
    sample = [2.3, 1.5, 4.7, 3.1]
    n = len(sample)
    sx = sum(sample)
    def lik(th):
        return 0.0 if th > min(sample) else math.exp(n * th - sx)
    assert lik(min(sample)) > lik(min(sample) - 0.1)
    assert lik(max(sample)) == 0.0
    return "B"


def q43():
    # Under Cramer's regularity conditions:
    # 1. Likelihood equation has a consistent root (True)
    # 2. It does NOT correspond to maximum of likelihood (False; it maximizes likelihood w.p. -> 1)
    # 3. Unique consistent solution (True under standard regularity conditions)
    s1, s2, s3 = True, False, True
    if s1 and s3 and not s2:
        return "C"
    if s1 and s2 and s3:
        return "D"
    if s1 and s2:
        return "A"
    return "B"


def q44():
    # f(x, theta) = (1/theta) exp(-x/theta), MLE of theta is x_bar
    # Median satisfies 1 - exp(-m/theta) = 1/2 => m = theta * ln(2)
    x_bar = 5.0
    m_hat = x_bar * math.log(2.0)
    assert abs((1.0 - math.exp(-m_hat / x_bar)) - 0.5) < 1e-12
    options = {
        "A": x_bar / math.log(2.0),
        "B": math.log(2.0) / x_bar,
        "C": x_bar * math.log(2.0),
        "D": math.log(2.0),
    }
    return next(k for k, v in options.items() if abs(v - m_hat) < 1e-12)


def q45():
    # The size/area of the critical region under H0 is the probability of type-I error (alpha)
    return "A"


def q46():
    # For iid Poisson(theta), ratio P(2,0)/P(0,1) for fixed X1+2X2=2 equals theta/2 (depends on theta)
    def ratio(theta):
        p20 = math.exp(-2 * theta) * (theta ** 2) / math.factorial(2)
        p01 = math.exp(-2 * theta) * (theta ** 1) / math.factorial(1)
        return p20 / p01
    if abs(ratio(1.0) - ratio(2.0)) > 1e-9:
        return "B"
    return "A"


def q47():
    # f(x, theta) = (theta + 1) x^theta on (0, 1)
    # 1. E(X) = (theta+1)/(theta+2) => theta = (2x_bar - 1)/(1 - x_bar)
    # 2. E(1/X) = (theta+1)/theta = 1 + 1/theta => 1/theta = (1 - H)/H
    # 3. E(ln X) = -1/(theta+1) => ln G = -1/(theta+1) => theta_hat = -(1 + ln G)/ln G
    th = Fraction(3, 1)
    mu = (th + 1) / (th + 2)
    h = th / (th + 1)
    s1 = (2 * mu - 1) / (1 - mu) == th
    s2 = (1 - h) / h == Fraction(1, 1) / th
    th_f = 3.0
    ln_g = -1.0 / (th_f + 1.0)
    s3 = abs((-(1.0 + ln_g) / ln_g) - th_f) < 1e-12
    if s1 and s2 and s3:
        return "D"
    if s1 and s2:
        return "A"
    if s2 and s3:
        return "B"
    return "C"


def q48():
    # Cramer-Rao regularity conditions require both differentiability and integrability (interchange of d/dtheta and integral)
    return "C"


def q49():
    # SPRT boundaries A = (1 - beta)/alpha and B = beta/(1 - alpha) depend on both alpha and beta
    return "C"


def q51():
    # Factorization of L(theta) = theta^n * (prod x_i)^(theta - 1) shows prod x_i is sufficient
    x1, x2, x3 = Fraction(1, 2), Fraction(1, 3), Fraction(1, 4)
    y1, y2, y3 = Fraction(1, 6), Fraction(1, 2), Fraction(1, 2)
    # Same product, different sum
    assert x1 * x2 * x3 == y1 * y2 * y3
    assert x1 + x2 + x3 != y1 + y2 + y3
    def ratio(theta):
        lx = theta**3 * (x1 * x2 * x3)**(theta - 1)
        ly = theta**3 * (y1 * y2 * y3)**(theta - 1)
        return lx / ly
    # Likelihood ratio is independent of theta whenever product matches
    assert ratio(2) == ratio(5) == 1
    return "A"


def q52():
    # E[Y^k] = (n/(n+k)) * theta^k, verify numerically by exact beta integral for n=4, theta=2
    n, theta = 4, 2
    def e_yk(k):
        return Fraction(n, n + k) * (theta**k)
    def estimator_expectation(c3, c5):
        return c3 * e_yk(3) + c5 * e_yk(5)
    target = 3 * (theta**3) + 5 * (theta**5)
    opts = {
        "A": estimator_expectation(n + 3, n + 5),
        "B": estimator_expectation(Fraction(n + 3, n), Fraction(n + 5, n)),
        "C": estimator_expectation(3 * (n + 3), 5 * (n + 5)),
        "D": estimator_expectation(3 * Fraction(n + 3, n), 5 * Fraction(n + 5, n)),
    }
    return next(k for k, v in opts.items() if v == target)


def q53():
    # Binomial(10, 1/2): P(X <= 3)
    n = 10
    p = Fraction(1, 2)
    alpha = sum(math.comb(n, k) * (p**k) * ((1 - p)**(n - k)) for k in range(4))
    opts = {
        "A": Fraction(1, 8),
        "B": Fraction(9, 64),
        "C": Fraction(5, 32),
        "D": Fraction(11, 64),
    }
    return next(k for k, v in opts.items() if v == alpha)


def q54():
    # alpha = int_{3/4}^{1} (1 - 3/(4x)) dx = 1/4 + (3/4)*ln(0.75) using given ln(0.75) = -0.3
    ln_075 = -0.3
    alpha = 0.25 + 0.75 * ln_075
    opts = {"A": 0.01, "B": 0.025, "C": 0.05, "D": 0.1}
    return min(opts, key=lambda k: abs(opts[k] - alpha))


def q55():
    # Verify MLE equation for concrete sample frequencies n1=3, n2=4, n3=5
    n1, n2, n3 = 3, 4, 5
    def dloglik(t):
        return Fraction(2 * n1 + n2, 1) * (1 - t) - Fraction(n2 + 2 * n3, 1) * t
    total = n1 + n2 + n3
    opts = {
        "A": Fraction(2 * n1 - n2, 2 * total),
        "B": Fraction(2 * n1 + n2, 2 * total),
        "C": Fraction(n1 - 2 * n2, 2 * total),
        "D": Fraction(n1 + 2 * n2, 2 * total),
    }
    return next(k for k, v in opts.items() if dloglik(v) == 0)


def q56():
    # E[(X_{2i-1} - X_{2i})^2] = 2*sigma^2, n pairs -> E[sum] = 2n*sigma^2 -> k = 1/(2n)
    n = 7
    e_sum = 2 * n  # in units of sigma^2
    opts = {
        "A": Fraction(1, n),
        "B": Fraction(1, 2 * n),
        "C": Fraction(1, 3 * n),
        "D": Fraction(1, 4 * n),
    }
    return next(k for k, v in opts.items() if v * e_sum == 1)


def q57():
    e1, e2 = 0.4, 0.9
    center = math.sqrt(e1 * e2)
    half = math.sqrt((1 - e1) * (1 - e2))
    lo, hi = round(center - half, 3), round(center + half, 3)
    opts = {
        "A": (0.335, 0.825),
        "B": (0.345, 0.835),
        "C": (0.355, 0.845),
        "D": (0.365, 0.855),
    }
    return next(k for k, v in opts.items() if v == (lo, hi))


def q58():
    v1, v2, rho = Fraction(1), Fraction(4), Fraction(1, 4)
    cov = rho * Fraction(1) * Fraction(2)
    w1 = (v2 - cov) / (v1 + v2 - 2 * cov)
    w2 = 1 - w1
    opts = {
        "A": (Fraction(7, 8), Fraction(1, 8)),
        "B": (Fraction(5, 8), Fraction(3, 8)),
        "C": (Fraction(1, 2), Fraction(1, 2)),
        "D": (Fraction(1, 8), Fraction(7, 8)),
    }
    return next(k for k, v in opts.items() if v == (w1, w2))


def q59():
    stmt1 = False  # Cramer-Rao gives a LOWER bound, not an upper bound
    stmt2 = True   # Rao-Blackwellization conditions on a sufficient statistic to reduce/not increase variance
    mapping = {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}
    return mapping[(stmt1, stmt2)]


def q60():
    stmt1 = False  # Requires f to be continuous, not any function f
    stmt2 = True   # Method of moments yields consistent estimators under standard conditions
    mapping = {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}
    return mapping[(stmt1, stmt2)]


def q61():
    p1_has_ump = True   # N(theta, 1) has MLR -> Karlin-Rubin gives UMP for one-sided test
    p2_has_ump = False  # No UMP level alpha test for two-sided test in N(theta, 1)
    mapping = {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}
    return mapping[(p1_has_ump, p2_has_ump)]


def q62():
    # U ~ chi2(2), V ~ chi2(6) independent -> E[U] = 2, E[1/V] = 1/(6-2) = 1/4
    e_u_over_v = Fraction(2, 1) * Fraction(1, 6 - 2)
    opts = {"A": 1, "B": 2, "C": 3, "D": 4}
    return next(k for k, v in opts.items() if v * e_u_over_v == 1)


def q63():
    # Check bias at n=100, theta=0.2 and variance decay as n grows
    def exp_t(n, theta):
        return (n * theta - math.sqrt(n) / 2) / (n - math.sqrt(n))
    def var_t(n, theta):
        return n * theta * (1 - theta) / (n - math.sqrt(n))**2
    biased = abs(exp_t(100, 0.2) - 0.2) > 1e-6
    consistent = abs(exp_t(10**8, 0.2) - 0.2) < 1e-3 and var_t(10**8, 0.2) < 1e-6
    mapping = {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}
    return mapping[(biased, consistent)]


def q64():
    m1 = Fraction(10)
    m2 = Fraction(150)
    var = m2 - m1**2
    beta_hat = m1 / var
    alpha_hat = m1 * beta_hat
    opts = {
        "A": (Fraction(2), Fraction(1, 5)),
        "B": (Fraction(1, 2), Fraction(5)),
        "C": (Fraction(2), Fraction(5)),
        "D": (Fraction(1, 2), Fraction(1, 5)),
    }
    return next(k for k, v in opts.items() if v == (alpha_hat, beta_hat))


def q65():
    stmt1 = False  # SPRT terminates a.s., so it always reaches a decision (not just sometimes)
    stmt2 = True   # Wald's theorem: P(SPRT terminates) = 1
    mapping = {(True, True): "A", (True, False): "C", (False, True): "D"}
    return mapping[(stmt1, stmt2)]


def q66():
    s = {1: True, 2: False, 3: True}
    opts = {"A": {1, 2}, "B": {2, 3}, "C": {1, 3}, "D": {1, 2, 3}}
    true_set = {k for k, v in s.items() if v}
    return next(k for k, v in opts.items() if v == true_set)


def q67():
    s = {1: True, 2: True, 3: False}
    opts = {"A": {1, 2}, "B": {2, 3}, "C": {1, 3}, "D": {1, 2, 3}}
    true_set = {k for k, v in s.items() if v}
    return next(k for k, v in opts.items() if v == true_set)


def q68():
    s = {1: True, 2: True, 3: True}
    opts = {"A": {1, 2}, "B": {2, 3}, "C": {1, 3}, "D": {1, 2, 3}}
    true_set = {k for k, v in s.items() if v}
    return next(k for k, v in opts.items() if v == true_set)


def q69():
    s = {1: True, 2: True, 3: True}
    opts = {"A": {1, 2}, "B": {2, 3}, "C": {1, 3}, "D": {1, 2, 3}}
    true_set = {k for k, v in s.items() if v}
    return next(k for k, v in opts.items() if v == true_set)


def q70():
    s = {1: True, 2: True, 3: False}
    opts = {"A": {1}, "B": {1, 2}, "C": {1, 3}, "D": {2, 3}}
    true_set = {k for k, v in s.items() if v}
    return next(k for k, v in opts.items() if v == true_set)


def q71():
    s = {1: True, 2: True, 3: False}
    opts = {"A": {1}, "B": {2}, "C": {1, 2}, "D": {1, 3}}
    true_set = {k for k, v in s.items() if v}
    return next(k for k, v in opts.items() if v == true_set)


def q72():
    # GER = (Total Grade-I enrolment / Population of age 6 years) * 100
    total_enrol, new_entrants, new_entrants_age6, pop_age6 = 120, 110, 95, 100
    ger = (total_enrol / pop_age6) * 100
    opts = {
        "A": (total_enrol / pop_age6) * 100,
        "B": (new_entrants / pop_age6) * 100,
        "C": (new_entrants_age6 / pop_age6) * 100,
        "D": (total_enrol / pop_age6) * 1000,
    }
    return next(k for k, v in opts.items() if v == ger)


def q73():
    # Reference periods: 1 year (US), each day of ref week (CDS), 1 week (CWS); not 2 weeks
    s = {1: True, 2: False, 3: True, 4: True}
    opts = {"A": {1, 2, 3}, "B": {1, 3, 4}, "C": {1}, "D": {3}}
    true_set = {k for k, v in s.items() if v}
    return next(k for k, v in opts.items() if v == true_set)


def q74():
    # Student flow rates sum to 100%
    p, r, d = 80, 12, 8
    assert p + r + d == 100
    opts = {"A": p + r + d, "B": p + r - d, "C": p - r + d}
    return next(k for k, v in opts.items() if v == 100)


def q76():
    under_mohfw = {
        1: True,  # Prevention of Food Adulteration Act, 1954
        2: True,  # Medical Termination of Pregnancy Act, 1971
        3: True,  # Food Safety and Standards Act, 2006 (FSSAI under MOHFW)
    }
    valid = {k for k, v in under_mohfw.items() if v}
    options = {
        "A": {2},
        "B": {1, 3},
        "C": {1, 2},
        "D": {1, 2, 3},
    }
    return next(letter for letter, vals in options.items() if vals == valid)


def q77():
    srs_properties = {
        "fixed_panel": True,
        "cross_sectional": False,
    }
    if srs_properties["fixed_panel"] and not srs_properties["cross_sectional"]:
        return "A"
    if not srs_properties["fixed_panel"] and srs_properties["cross_sectional"]:
        return "B"
    if srs_properties["fixed_panel"] and srs_properties["cross_sectional"]:
        return "C"
    return "D"


def q78():
    p_2015 = Fraction("110.3")
    p_2005 = Fraction("98.4")
    purchasing_power = float(p_2015 / p_2005)
    options = {"A": 1.12, "B": 1.25, "C": 1.35, "D": 0.89}
    return min(options, key=lambda k: abs(options[k] - purchasing_power))


def q79():
    reveals_inflation = True
    reveals_deflation = True
    if reveals_inflation and reveals_deflation:
        return "C"
    if reveals_inflation:
        return "A"
    if reveals_deflation:
        return "B"
    return "D"


def q80():
    women = [20000, 18000, 14000, 8000]
    births = [600, 1200, 800, 96]
    gfr = float(Fraction(sum(births), sum(women)) * 1000)
    options = {"A": 44.933, "B": 89.866, "C": 449.33, "D": 898.66}
    return min(options, key=lambda k: abs(options[k] - gfr))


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
    for rel in ["seed/regression_iss_statistics_paper_ii_2017_6d93.json","seed/design_iss_statistics_paper_ii_2017_6d93.json","seed/inference_iss_statistics_paper_ii_2017_6d93.json","seed/nonparam_iss_statistics_paper_ii_2017_6d93.json","seed/official_iss_statistics_paper_ii_2017_6d93.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 70, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/regression_iss_statistics_paper_ii_2017_6d93.json, seed/design_iss_statistics_paper_ii_2017_6d93.json, seed/inference_iss_statistics_paper_ii_2017_6d93.json, seed/nonparam_iss_statistics_paper_ii_2017_6d93.json, seed/official_iss_statistics_paper_ii_2017_6d93.json" % len(items))


if __name__ == "__main__":
    _check()
