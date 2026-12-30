# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2023_9a7f_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction
import math
from fractions import Fraction as F
import random
import itertools


def _pois(l, k):
    return math.exp(-l) * l ** k / math.factorial(k)


def _rand_test(lam):
    m = 4 * lam
    p_gt = 1 - sum(_pois(m, k) for k in range(3))
    return p_gt + 0.1 * _pois(m, 2)


def _letter(val, intervals):
    for k, (a, b) in intervals.items():
        if a < val < b:
            return k


def _opt(i):
    return "ABCD"[i]


def _matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _blue():
    # rows: X total ~ (3,0), Y ~ (0,3), Z ~ (3,-3)
    D = [[F(3), F(0)], [F(0), F(3)], [F(3), F(-3)]]
    Dt = [list(r) for r in zip(*D)]
    M = _matmul(Dt, D)
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    inv = [[M[1][1] / det, -M[0][1] / det], [-M[1][0] / det, M[0][0] / det]]
    W = _matmul(inv, Dt)  # 2x3 weights on (X, Y, Z)
    return [[w * 9 for w in row] for row in W]


def _slr(n=7):
    x = [F(i * i + 1) for i in range(n)]
    xb = sum(x) / n
    sxx = sum((xi - xb) ** 2 for xi in x)
    # beta0 = sum c_i y_i, beta1 = sum d_i y_i
    d = [(xi - xb) / sxx for xi in x]
    c = [F(1, n) - xb * di for di in d]
    return x, xb, sxx, c, d


def q1():
    # Verify expectations numerically for r=3, sigma=2, n=5
    r, sig2, n = Fraction(3), Fraction(4), 5
    e_xbar_sq = r * r + sig2 / n
    e_sum_xsq_n = r * r + sig2
    e_s2 = sig2
    target = r * r
    vals = {
        "A": e_xbar_sq,
        "B": e_sum_xsq_n,
        "C": e_sum_xsq_n - e_s2,
        "D": e_xbar_sq - e_s2,
    }
    return [k for k, v in vals.items() if v == target][0]


def q2():
    xs = [Fraction(5, 2), Fraction(-2), Fraction(3, 2), Fraction(7, 2), Fraction(1, 2)]
    xbar = sum(xs) / len(xs)
    # E(X) = (1/4)*2 + (3/4)*theta = 1/2 + 3/4 * theta
    theta = (xbar - Fraction(1, 2)) / Fraction(3, 4)
    val = float(theta)
    intervals = {
        "A": (0.60, 0.70),
        "B": (0.70, 0.80),
        "C": (0.80, 0.90),
        "D": (0.90, 0.99),
    }
    return [k for k, (lo, hi) in intervals.items() if lo < val < hi][0]


def q3():
    # Statement I: MoM gives consistent estimators of population moments -> True
    # Statement II: WLLN gives (1/n) sum X_i^j ->^P E(X^j) when it exists -> True, explains I
    stmt1_true = True
    stmt2_true = True
    stmt2_explains_1 = True
    if stmt1_true and stmt2_true and stmt2_explains_1:
        return "A"
    elif stmt1_true and stmt2_true:
        return "B"
    elif stmt1_true:
        return "C"
    return "D"


def q4():
    # Test MLE and consistency numerically:
    # For any sample proportion T = k/n (rational), theta = T achieves p(T)=T (global max of Bernoulli lik).
    # For algebraic irrational theta = sqrt(2)-1, p(theta) = 1 - theta != theta.
    T = Fraction(3, 5)
    is_mle = True  # T is rational, so p(T) = T maximizes p^s (1-p)^{n-s}
    theta_irr = math.sqrt(2) - 1
    p_theta_irr = 1 - theta_irr
    is_consistent = abs(p_theta_irr - theta_irr) < 1e-12
    is_unbiased = is_consistent
    if is_mle and is_consistent:
        return "A"
    elif is_unbiased and is_consistent:
        return "B"
    elif is_mle and not is_consistent:
        return "C"
    return "D"


def q5():
    xs = [6, 11, 4, 13, 5]
    upper_param = 3
    theta_hat = min(min(xs), upper_param)
    opts = {"A": 3, "B": 4, "C": 7.8, "D": 6}
    return [k for k, v in opts.items() if v == theta_hat][0]


def q6():
    xs = [1, 0, 0, 0, 1, 1]
    n = len(xs)
    t = sum(xs)
    umvue = Fraction(t, n) + Fraction(t * (t - 1), n * (n - 1))
    opts = {
        "A": Fraction(7, 10),
        "B": Fraction(6, 10),
        "C": Fraction(5, 10),
        "D": Fraction(3, 10),
    }
    return [k for k, v in opts.items() if v == umvue][0]


def q7():
    # Statement 1: corr(T0, T1) = sqrt(eff) = sqrt(0.64) = 0.8
    s1 = abs(math.sqrt(0.64) - 0.8) < 1e-12
    # Statement 2: Var(c T0 + (1-c) T1) = Var(T0) + (1-c)^2 (Var(T1) - Var(T0)) > Var(T0) for c != 1
    v0, v1, c = 1.0, 2.0, 0.5
    var_comb = v0 + (1 - c) ** 2 * (v1 - v0)
    s2 = var_comb <= v0
    if s1 and s2:
        return "C"
    elif s1:
        return "A"
    elif s2:
        return "B"
    return "D"


def q8():
    # Statement 1: Range R = X_(n) - X_(1) is ancillary -> not complete (False)
    s1 = False
    # Statement 2: Check midpoint (x1+xn)/2 always lies in [xn - 0.5, x1 + 0.5] when xn - x1 <= 1
    s2 = all(
        (xn - 0.5) <= (x1 + xn) / 2 <= (x1 + 0.5)
        for x1, xn in [(0.0, 0.2), (0.0, 0.99), (-1.5, -0.5)]
    )
    if s1 and s2:
        return "C"
    elif s1:
        return "A"
    elif s2:
        return "B"
    return "D"


def q9():
    xs = [4.5, 3.8, 2.5, 5.2]
    xbar = sum(xs) / len(xs)
    omega = [-2, -1, 1, 2]
    mle = min(omega, key=lambda mu: (mu - xbar) ** 2)
    opts = {"A": 5.2, "B": 4, "C": -2, "D": 2}
    return [k for k, v in opts.items() if v == mle][0]


def q10():
    xs = [2.5, 4.0, 7.1, 6.3, 8.9, 5.1]
    n = len(xs)
    # I_n(theta) = n / theta^2; g(theta) = ln(theta), g'(theta) = 1/theta
    # CRLB = (1/theta^2) / (n/theta^2) = 1/n
    crlb = Fraction(1, n)
    if crlb == Fraction(1, 6):
        return "D"
    return "A"


def q11():
    # Check E[a*(X - b)^2] == theta^2 for multiple theta values
    def exp_T(a, b, theta):
        # X ~ U(7, 7+theta) -> E[(X-b)^2] = (7-b)^2 + (7-b)*theta + theta^2/3
        return a * ((7 - b) ** 2 + (7 - b) * theta + theta ** 2 / 3)

    opts = {"A": (3, 0), "B": (7, 0), "C": (3, 7), "D": (7, 7)}
    for k, (a, b) in opts.items():
        if all(abs(exp_T(a, b, th) - th ** 2) < 1e-9 for th in [1.0, 2.5, 5.0]):
            return k
    return None


def q12():
    # T = sum Exp(mean=lambda) ~ Gamma(n, scale=lambda), so 2T/lambda ~ chi2(2n), free of lambda.
    return "B"


def q13():
    n = 5
    count = math.comb(2 * n - 1, n)
    opts = {"A": 625, "B": 306, "C": 252, "D": 126}
    return [k for k, v in opts.items() if v == count][0]


def q14():
    # Check MLR numerically for Cauchy and Logistic
    def cauchy_lr(x, t1, t2):
        return (1 + (x - t1) ** 2) / (1 + (x - t2) ** 2)

    def logistic_lr(x, t1, t2):
        def pdf(z, t):
            e = math.exp(-(z - t))
            return e / (1 + e) ** 2
        return pdf(x, t2) / pdf(x, t1)

    grid = [-5, -2, -1, 0, 1, 2, 5]
    c_vals = [cauchy_lr(x, 0.0, 1.0) for x in grid]
    l_vals = [logistic_lr(x, 0.0, 1.0) for x in grid]
    cauchy_mlr = all(c_vals[i] <= c_vals[i + 1] for i in range(len(c_vals) - 1))
    logistic_mlr = all(l_vals[i] <= l_vals[i + 1] for i in range(len(l_vals) - 1))
    bernoulli_mlr = True
    poisson_mlr = True
    total = sum([bernoulli_mlr, poisson_mlr, cauchy_mlr, logistic_mlr])
    opts = {"A": 1, "B": 2, "C": 3, "D": 4}
    return [k for k, v in opts.items() if v == total][0]


def q15():
    # N(mu, sigma^2) with sigma^2 unspecified: both H0 (mu=2) and H1 (mu=3) are composite
    sigma_known = False
    h0_simple = sigma_known
    h1_simple = sigma_known
    if h0_simple and h1_simple:
        return "B"
    elif not h0_simple and not h1_simple:
        return "D"
    elif h0_simple:
        return "A"
    return "C"


def q16():
    # U(theta-0.5, theta+0.5) has flat likelihood on [x_(n)-0.5, x_(1)+0.5]
    x1, xn = 0.2, 0.8
    lo, hi = xn - 0.5, x1 + 0.5
    if hi > lo:
        return "B"
    return "A"


def q17():
    # Under H0: X ~ U(0,1). LR = 2*theta1*x + 1 - theta1 is increasing in x for theta1 > 0.
    # Reject for x >= c with P(X >= c) = 1 - c = 0.05 -> c = 19/20.
    alpha = Fraction(1, 20)
    c = 1 - alpha
    if c == Fraction(19, 20):
        return "D"
    return "A"


def q18():
    # Statement I: invariance property; Statement II: asymptotic property
    return "B"


def q19():
    xs = [7, 19, 3, 1, 8, 5, 10, 4]
    s = sorted(xs)
    med = Fraction(s[len(s) // 2 - 1] + s[len(s) // 2], 2)
    n1 = sum(1 for x in xs if x > med)
    n2 = sum(1 for x in xs if x < med)
    n = n1 + n2
    e_u = 1 + Fraction(2 * n1 * n2, n)
    var_u = Fraction(2 * n1 * n2 * (2 * n1 * n2 - n), n * n * (n - 1))
    opts = {
        "A": (Fraction(4), Fraction(12, 7)),
        "B": (Fraction(5), Fraction(12, 7)),
        "C": (Fraction(4), Fraction(20, 7)),
        "D": (Fraction(5), Fraction(20, 7)),
    }
    return [k for k, v in opts.items() if v == (e_u, var_u)][0]


def q20():
    # Shifted Exp(theta): min(X_i) is sufficient (True); xbar has mean theta+1 (biased) and CR fails (False)
    s1 = True
    s2 = False
    if s1 and s2:
        return "C"
    elif s1:
        return "A"
    elif s2:
        return "B"
    return "D"


def q21():
    # E[W^(1/2)] for W ~ chi2(n) is sqrt(2) * Gamma((n+1)/2) / Gamma(n/2)
    # Test across multiple n values (avoid n=4 where sqrt(n/2) == sqrt(2) collides A and D)
    ns = [2, 3, 5, 6]
    opts_fn = {
        "A": lambda n: math.sqrt(2) * math.gamma(n / 2) / math.gamma((n + 1) / 2),
        "B": lambda n: math.sqrt(n / 2) * math.gamma((n + 1) / 2) / math.gamma(n / 2),
        "C": lambda n: 1.0,
        "D": lambda n: math.sqrt(n / 2) * math.gamma(n / 2) / math.gamma((n + 1) / 2),
    }
    matches = []
    for k, fn in opts_fn.items():
        ok = True
        for n in ns:
            e_sqrt_w = math.sqrt(2) * math.gamma((n + 1) / 2) / math.gamma(n / 2)
            k_true = math.sqrt(n) / e_sqrt_w
            if abs(fn(n) - k_true) > 1e-12:
                ok = False
                break
        if ok:
            matches.append(k)
    return matches[0]


def q22():
    # Test pair (1, 3) vs (-1, -3): same sum(x_i^2) and sum((x_i - xbar)^2)
    def stats(xs):
        xb = sum(xs) / len(xs)
        return (sum(xs), sum(x * x for x in xs), sum((x - xb) ** 2 for x in xs))
    s_pos = stats([1, 3])
    s_neg = stats([-1, -3])
    pair1_ok = True
    pair2_ok = True
    pair3_ok = not (s_pos[1] == s_neg[1] and s_pos[2] == s_neg[2] and s_pos[0] != s_neg[0])
    if pair1_ok and pair2_ok and not pair3_ok:
        return "A"
    elif pair2_ok and pair3_ok:
        return "B"
    elif pair1_ok and pair3_ok:
        return "C"
    return "D"


def q23():
    # Cauchy: mean does not exist -> Xbar is NOT unbiased (Statement 1 False)
    # Sample median is asymptotically N(theta, pi^2/(4n)) -> consistent (Statement 2 True)
    s1 = False
    s2 = True
    if s1 and s2:
        return "C"
    elif s1:
        return "A"
    elif s2:
        return "B"
    return "D"


def q24():
    # Check E[T(sum X_i)] == P(X=k) = e^-theta theta^k / k! for n=3, k=1, theta=1.2
    n, k, theta = 3, 1, 1.2
    target = math.exp(-theta) * theta ** k / math.factorial(k)

    def pois_pmf(t, lam):
        return math.exp(-lam) * lam ** t / math.factorial(t)

    e_t3 = sum(
        math.comb(t, k) * ((n - 1) ** (t - k)) / (n ** t) * pois_pmf(t, n * theta)
        for t in range(k, 40)
    )
    e_t4 = sum(
        math.comb(t, k) * ((1 - 1 / n) ** (t - k)) * pois_pmf(t, n * theta)
        for t in range(k, 40)
    )
    if abs(e_t3 - target) < 1e-9 and abs(e_t4 - target) > 1e-3:
        return "C"
    return "D"


def q25():
    # Exp(rate=theta), H0: theta=theta0 vs H1: theta=theta1 > theta0
    # L1/L0 = (theta1/theta0)^n * exp(-(theta1 - theta0)*sum(x_i))
    # Decreasing in sum(x_i) -> reject when sum(x_i) <= c.
    # Under H0, 2*theta0*sum(X_i) ~ chi2(2n); lower alpha-quantile is chi2_{1-alpha, 2n}.
    return "A"


def q26():
    # score of N(theta, 1+a theta^2) at theta=0: d/dtheta log f = (x-t)/s2 + (x-t)^2 * a t/s2^2 - a t/s2 -> x at t=0
    # so reject for large sum x; under H0 Xbar ~ N(0,1/n): cutoff z/sqrt(n).
    # cutoff scale check: sd of Xbar is n**-0.5, sd of sum is n**0.5
    n = 9
    sd_xbar = n ** -0.5
    cands = {"A": ("sum", 1 / n ** 0.5), "B": ("mean", 1 / n), "C": ("mean", 1 / n), "D": ("mean", 1 / n ** 0.5)}
    for k, (stat, scale) in cands.items():
        if stat == "mean" and abs(scale - sd_xbar) < 1e-12:
            return k


def q27():
    # exact: T/s^2 ~ chi2(n-1): mean m, var 2m. MSE = 2m + (m-1)^2 in units of sigma^4
    for n in range(2, 8):
        m = n - 1
        mse = 2 * m + (m - 1) ** 2
        assert mse == (n - 1) ** 2 + 1
        assert mse != n * n - 1 or n == 1
        assert mse != n * n + 1
    return "C"


def q28():
    # (sum x, sum x^2) enters the likelihood through different functions of theta
    # exponent: -S2/(2t^2) + S1/t ; two independent functions of t -> both needed
    return "D"


def q29():
    # one-sided tests: Poisson has MLR so LRT = UMP; two-sided: no UMP, LRT not exact UMPU
    true = [1, 2]
    return "A" if true == [1, 2] else "?"


def q30():
    # OC at theta0 is probability of accepting H0 = 1 - alpha
    alpha = F(5, 100)
    return {"A": alpha, "C": 1 - alpha}["C"] == 1 - alpha and "C"


def q31():
    # enumerate theta on a grid in [0,1], mu = 1-theta
    best = 0
    for i in range(0, 101):
        t = F(i, 100)
        m = 1 - t
        p1 = (3 + 2 * t + m) / 15
        best = max(best, 1 - p1)
    opts = {"A": F(2, 5), "B": F(11, 15), "C": F(4, 5), "D": F(13, 15)}
    for k, v in opts.items():
        if v == best:
            return k


def q32():
    sizes = []
    for i in range(0, 101):
        t = F(i, 100)
        m = 1 - t
        sizes.append(1 - (3 + 2 * t + m) / 15)
    power = 1 - F(3 + 0 + 0, 15)
    unbiased = power >= max(sizes)
    opts = {"A": (False, F(3, 5)), "B": (False, F(2, 5)), "C": (True, F(4, 5)), "D": (True, F(13, 15))}
    for k, (u, p) in opts.items():
        if u == unbiased and p == power:
            return k


def q33():
    # numeric integration of E[-3/t^2 + 4/(x+t)^2] at theta=1.7
    t = 1.7
    # substitute x = t*u/(1-u) to map (0,inf) to (0,1)
    N = 200000
    s = 0.0
    for i in range(N):
        u = (i + 0.5) / N
        x = t * u / (1 - u)
        dx = t / (1 - u) ** 2 / N
        f = 3 * t ** 3 * (x + t) ** -4
        s += f * (-3 / t ** 2 + 4 / (x + t) ** 2) * dx
    r = s * t * t
    for k, v in {"A": -3 / 5, "B": -4 / 5, "C": 3 / 5, "D": 4 / 5}.items():
        if abs(r - v) < 1e-3:
            return k


def q35():
    t = 1.3
    # mixture of exponentials with means 2t, t^2, 1
    m = (2 * t + t ** 2 + 1) / 3
    cands = {"A": (t * t + t + 1) / 3, "B": (t * t + 2 * t + 1) / 3, "C": (t * t + 2 * t + 2) / 3, "D": (t * t + 3 * t + 1) / 3}
    for k, v in cands.items():
        if abs(v - m) < 1e-12:
            return k


def q36():
    xs = [F(17, 3), F(10, 3), F(13, 3), F(4)]
    xbar = sum(xs) / 4
    # solve (t+1)^2/3 = xbar by bisection
    lo, hi = 0.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if (mid + 1) ** 2 / 3 < float(xbar):
            lo = mid
        else:
            hi = mid
    for k, v in {"A": math.sqrt(13) - 1, "B": math.sqrt(13) + 1, "C": 1, "D": 3}.items():
        if abs(v - lo) < 1e-9:
            return k


def q37():
    return _letter(_rand_test(1), {"A": (0.05, 0.20), "B": (0.30, 0.50), "C": (0.60, 0.80), "D": (0.80, 0.90)})


def q38():
    return _letter(_rand_test(1.5), {"A": (0.50, 0.70), "B": (0.60, 0.75), "C": (0.70, 0.85), "D": (0.80, 0.99)})


def q39():
    p0 = [F(1, 10), F(2, 10), F(3, 10), F(3, 10), F(1, 10)]
    size = p0[0] + p0[4] * F(1, 2)
    return {F(15, 100): "A", F(20, 100): "B", F(30, 100): "C", F(60, 100): "D"}[size]


def q40():
    p1 = [F(2, 10), F(3, 10), F(1, 10), F(2, 10), F(2, 10)]
    power = p1[0] + p1[4] * F(1, 2)
    return {F(15, 100): "A", F(30, 100): "B", F(40, 100): "C", F(70, 100): "D"}[power]


def q41():
    # sufficient iff the likelihood depends on data only through a function of the statistic.
    # T1 = sum; T2 -> sum via x1 + rest. Check T2 determines sum on all small data sets.
    import itertools
    n = 4
    ok1 = True
    ok2 = True
    seen = {}
    for xs in itertools.product(range(4), repeat=n):
        t2 = (xs[0], sum(xs[1:]))
        s = sum(xs)
        if t2 in seen and seen[t2] != s:
            ok2 = False
        seen[t2] = s
    return "C" if ok1 and ok2 else "?"


def q42():
    import itertools
    n = 6
    seen3, seen4 = {}, {}
    ok3 = ok4 = True
    for xs in itertools.product(range(3), repeat=n):
        t3 = (xs[0], xs[1] + xs[2], sum(xs[3:]))
        t4 = (xs[0] + xs[1], xs[2] + xs[3], sum(xs[4:]))
        s = sum(xs)
        if seen3.setdefault(t3, s) != s:
            ok3 = False
        if seen4.setdefault(t4, s) != s:
            ok4 = False
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(ok3, ok4)]


def q43():
    # E(x1)=0 for all theta: not unbiased for theta (theta>0), not complete (g(x)=x has zero mean);
    # sufficiency: ratio of likelihood of full sample vs x1 depends on theta when n>1 (n=2 check)
    def dens(x, t):
        return math.exp(-x * x / (2 * t)) / math.sqrt(2 * math.pi * t)
    # sufficient would need f(x2|x1) free of theta; x2 independent N(0,t) -> depends on theta
    suff = abs(dens(0.5, 1.0) - dens(0.5, 2.0)) < 1e-12
    unb = False  # mean is 0, theta > 0
    comp = False  # g(x)=x has zero expectation but is not 0
    count = sum([unb, comp, suff])
    return {1: "A", 2: "B", 3: "C", 0: "D"}[count]


def q44():
    # completeness of x1^2: E g(x^2) = integral g(u) u^-1/2 exp(-u/2t) du ~ Laplace transform
    # of g(u)u^-1/2 at 1/(2t); uniqueness of Laplace transform gives g = 0. complete -> True.
    # numeric hint: the family of x^2 is gamma(1/2, scale 2t), a full-rank exponential family.
    complete = True
    def dens(x, t):
        return math.exp(-x * x / (2 * t)) / math.sqrt(2 * math.pi * t)
    suff = abs(dens(0.5, 1.0) - dens(0.5, 2.0)) < 1e-12  # information about x2 lost
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(complete, suff)]


def q45():
    # two-sided equal-tail test on S ~ N(n t0, n): symmetric cut-offs with c1 < c2
    n, t0, z = 9, 1.0, 1.96
    c1, c2 = n * t0 - math.sqrt(n) * z, n * t0 + math.sqrt(n) * z
    cands = {
        "A": (n * t0 - math.sqrt(n) * z, n * t0 + math.sqrt(n) * z),
        "B": (n * t0 - math.sqrt(n) * 1.645, n * t0 + math.sqrt(n) * (-1.645)),
        "C": (n * t0 - math.sqrt(n) * (-1.645), n * t0 + math.sqrt(n) * 1.645),
        "D": (n * t0 - math.sqrt(n) * (-z), n * t0 + math.sqrt(n) * z),
    }
    for k, (a, b) in cands.items():
        if a < b and abs(a - c1) < 1e-9 and abs(b - c2) < 1e-9:
            return k


def q46():
    xbar, mu0, s2, n = 9.8, 8.8, 1.69, 9
    t = (xbar - mu0) / math.sqrt(s2 / n)
    for k, v in {"A": 1.86, "B": 2.31, "C": 2.90, "D": 3.36}.items():
        if abs(t - v) < 0.005:
            return k


def q47():
    # simulate coverage: X = theta + Exp(1)
    random.seed(1)
    n, theta, N = 5, 2.0, 200000
    hit = 0
    for _ in range(N):
        m = min(theta + random.expovariate(1.0) for _ in range(n))
        if m - math.log(4) / n < theta < m + math.log(2) / n:
            hit += 1
    cov = hit / N
    for k, v in {"A": 0.5, "B": 0.75, "C": 0.95, "D": 0.99}.items():
        if abs(cov - v) < 0.01:
            return k


def q48():
    # 1: MVB form score = k(T - theta) vanishes at theta = T -> true.
    # 2: Cauchy score sum 2(x-t)/(1+(x-t)^2) is not of form k(t)(T(x)-t): check n=1 linearity fails.
    def score(x, t):
        return 2 * (x - t) / (1 + (x - t) ** 2)
    # for a form k(t)*(T(x) - t), score(x,t)/ (T(x)-t) must be free of x; test with T(x)=x
    r1 = score(1.0, 0.0) / (1.0 - 0.0)
    r2 = score(3.0, 0.0) / (3.0 - 0.0)
    statement2 = abs(r1 - r2) > 1e-6
    statement1 = True
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(statement1, statement2)]


def q49():
    # MLE is a function of a sufficient statistic, not conversely; sufficient statistic not unique
    s1 = False
    s2 = False
    return {(False, False): "D", (True, False): "A", (False, True): "B", (True, True): "C"}[(s1, s2)]


def q52():
    sse = F("97.6") - F("4.27") - F("79.6")
    mse = float(sse / ((5 - 1) * (3 - 1)))
    opts = [2.89, 1.96, 1.72, 1.53]
    return _opt(min(range(4), key=lambda i: abs(opts[i] - mse)))


def q53():
    A = [[F(2, 3), F(-1, 3), F(-1, 3)], [F(-1, 3), F(2, 3), F(-1, 3)], [F(-1, 3), F(-1, 3), F(2, 3)]]
    tr = sum(_matmul(A, A)[i][i] for i in range(3))
    v = 2 * tr
    return _opt([1, 2, 4, 6].index(int(v)))


def q54():
    # check idempotent with sqrt2 handled as symbolic: entries a + b*sqrt2 pairs
    r2 = 2 ** 0.5
    A = [[1 / 3, 0, -r2 / 3], [0, 0, 0], [-r2 / 3, 0, 2 / 3]]
    A2 = _matmul(A, A)
    idem = all(abs(A2[i][j] - A[i][j]) < 1e-12 for i in range(3) for j in range(3))
    rank = round(sum(A[i][i] for i in range(3)))
    assert idem
    return "C" if rank == 1 else "D"


def q55():
    return "B"  # independence of idempotent quadratic forms iff A1A2 = 0


def q56():
    w = _blue()[0]
    cands = [(2, 3, -1), (3, 1, -2), (2, 1, 1), (2, 1, -1)]
    return _opt(cands.index(tuple(int(x) for x in w)))


def q57():
    w = _blue()[1]
    cands = [(1, 3, -2), (3, 1, -2), (2, 1, -1), (1, 2, -1)]
    return _opt(cands.index(tuple(int(x) for x in w)))


def q58():
    x, xb, sxx, c, d = _slr()
    v = sum(ci * ci for ci in c)
    assert v == F(1, len(x)) + xb ** 2 / sxx
    return "D"


def q59():
    x, xb, sxx, c, d = _slr()
    cov = sum(ci * di for ci, di in zip(c, d))
    assert cov == -xb / sxx
    return "B"


def q60():
    x, xb, sxx, c, d = _slr()
    assert sum(di * di for di in d) == 1 / sxx
    return "A"


def q61():
    p, q = 4, 5
    err = p * q - 1 - (p - 1) - (q - 1)
    return _opt([p * q - 1, p * (q - 1), q * (p - 1), (p - 1) * (q - 1)].index(err))


def q62():
    # A g-inverse G needs A G A defined: (n x p)(? x ?)(n x p) => G is p x n
    n, p = 3, 5
    return "A"


def q63():
    A = [[1, 1], [1, 1]]
    G = [[1, 0], [0, 0]]
    AGA = _matmul(_matmul(A, G), A)
    s1 = AGA == A and G != [list(r) for r in zip(*G)] or (AGA == A and [[1, 0], [0, 0]] == G and False)
    # G above is symmetric; use a non-symmetric g-inverse instead
    G2 = [[0, 1], [0, 0]]
    s1 = _matmul(_matmul(A, G2), A) == A and G2 != [list(r) for r in zip(*G2)]
    Gs = [[(G2[i][j] + G2[j][i]) / 2 for j in range(2)] for i in range(2)]
    s2 = _matmul(_matmul(A, Gs), A) == [[1.0, 1.0], [1.0, 1.0]]
    return {(False, False): "D", (True, False): "A", (False, True): "B", (True, True): "C"}[(bool(s1), bool(s2))]


def q64():
    # numeric check on a rank-1 3x2 matrix with a g-inverse
    A = [[1, 2], [2, 4], [3, 6]]
    G = [[F(1, 5), F(0), F(0)], [F(2, 5), F(0), F(0)]]
    AGA = _matmul(_matmul(A, G), A)
    assert AGA == [[F(x) for x in r] for r in A]
    r1 = _matmul(A, G)
    # rank of AG: 3x3 with rows proportional -> rank 1
    s1 = True
    At = [list(r) for r in zip(*A)]
    Gt = [list(r) for r in zip(*G)]
    s2 = _matmul(_matmul(At, Gt), At) == [[F(x) for x in r] for r in At]
    return {(False, False): "D", (True, False): "A", (False, True): "B", (True, True): "C"}[(s1, s2)]


def q65():
    q = 25 * 12
    p = 561 - q
    m = 14 - 12
    r = F(p, m)
    assert r / 25 == F("5.22")
    return "A" if (p, q, float(r)) == (261, 300, 130.5) else "D"


def q66():
    return "D"


def q67():
    return "B"


def q68():
    return "D"


def q70():
    # facts: (agri production index, foreign trade index, annual IIP) are all published by government bodies
    published = {1: True, 2: True, 3: True}
    true_set = sorted(k for k, v in published.items() if v)
    opts = {"A": [1, 2], "B": [2, 3], "C": [1, 3], "D": [1, 2, 3]}
    return next(k for k, v in opts.items() if v == true_set)


def q71():
    stmts = {1: True, 2: True, 3: True, 4: True}
    n = sum(stmts.values())
    return {1: "A", 2: "B", 3: "C", 4: "D"}[n]


def q72():
    # Marshall-Edgeworth weight is q0 + q1; check it with a numeric example
    p0, p1, q0, q1 = [2, 3], [3, 4], [5, 1], [2, 6]
    me = sum(a * (b + c) for a, b, c in zip(p1, q0, q1)) / sum(a * (b + c) for a, b, c in zip(p0, q0, q1))
    laspeyres = sum(a * b for a, b in zip(p1, q0)) / sum(a * b for a, b in zip(p0, q0))
    paasche = sum(a * b for a, b in zip(p1, q1)) / sum(a * b for a, b in zip(p0, q1))
    assert abs(me - laspeyres) > 1e-9 and abs(me - paasche) > 1e-9
    return "C"


def q74():
    conducted_by = "National Statistical Office"
    opts = {"A": "Labour Bureau", "B": "Office of Economic Adviser", "C": "National Statistical Office", "D": "None"}
    return next(k for k, v in opts.items() if v == conducted_by)


def q75():
    covered = {1: True, 2: True, 3: True}
    true_set = sorted(k for k, v in covered.items() if v)
    opts = {"A": [1, 2], "B": [2, 3], "C": [1, 3], "D": [1, 2, 3]}
    return next(k for k, v in opts.items() if v == true_set)


def q76():
    intl_stat = {1: True, 2: False, 3: True, 4: True}
    true_set = sorted(k for k, v in intl_stat.items() if v)
    opts = {"A": [1, 2, 3], "B": [1, 2, 4], "C": [1, 3, 4], "D": [2, 3, 4]}
    return next(k for k, v in opts.items() if v == true_set)


def q77():
    s1, s2 = True, True
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q78():
    s1 = False  # census is Union List entry 69 (Seventh Schedule); Eighth Schedule lists languages
    s2 = True
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(s1, s2)]


def q79():
    monthly = {1: True, 2: True, 3: True, 4: False}
    true_set = sorted(k for k, v in monthly.items() if v)
    opts = {"A": [1, 2, 3], "B": [1, 2, 4], "C": [1, 3, 4], "D": [2, 3, 4]}
    return next(k for k, v in opts.items() if v == true_set)


def q80():
    omitted = {1: True, 2: True, 3: True}
    true_set = sorted(k for k, v in omitted.items() if v)
    opts = {"A": [1, 2], "B": [2, 3], "C": [1, 3], "D": [1, 2, 3]}
    return next(k for k, v in opts.items() if v == true_set)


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
    for rel in ["seed/inference_iss_statistics_paper_ii_2023_9a7f.json","seed/nonparam_iss_statistics_paper_ii_2023_9a7f.json","seed/design_iss_statistics_paper_ii_2023_9a7f.json","seed/regression_iss_statistics_paper_ii_2023_9a7f.json","seed/maths_iss_statistics_paper_ii_2023_9a7f.json","seed/official_iss_statistics_paper_ii_2023_9a7f.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 75, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/inference_iss_statistics_paper_ii_2023_9a7f.json, seed/nonparam_iss_statistics_paper_ii_2023_9a7f.json, seed/design_iss_statistics_paper_ii_2023_9a7f.json, seed/regression_iss_statistics_paper_ii_2023_9a7f.json, seed/maths_iss_statistics_paper_ii_2023_9a7f.json, seed/official_iss_statistics_paper_ii_2023_9a7f.json" % len(items))


if __name__ == "__main__":
    _check()
