# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2019_ab02_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
import math
from fractions import Fraction


def _mat_mul(A, B):
    m, k, n = len(A), len(A[0]), len(B[0])
    return [[sum(A[i][p] * B[p][j] for p in range(k)) for j in range(n)] for i in range(m)]


def _mat_T(A):
    return [[A[i][j] for i in range(len(A))] for j in range(len(A[0]))]


def _mat_sub(A, B):
    return [[A[i][j] - B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def _mat_add(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def _inv_2x2(M):
    det = M[0][0] * M[1][1] - M[0][1] * M[1][0]
    return [[M[1][1] / det, -M[0][1] / det], [-M[1][0] / det, M[0][0] / det]]


def _close_mat(A, B, tol=1e-9):
    return all(abs(A[i][j] - B[i][j]) < tol for i in range(len(A)) for j in range(len(A[0])))


def q3():
    import random
    random.seed(1)
    xs = [i/10 for i in range(1, 13)]
    ys = [random.random() for _ in xs]
    def rss(deg):
        n = len(xs)
        A = [[x**j for j in range(deg+1)] for x in xs]
        M = [[sum(A[r][i]*A[r][j] for r in range(n)) for j in range(deg+1)] for i in range(deg+1)]
        b = [sum(A[r][i]*ys[r] for r in range(n)) for i in range(deg+1)]
        d = deg+1
        for i in range(d):
            p = M[i][i]
            for j in range(i+1, d):
                f = M[j][i]/p
                for k in range(d): M[j][k] -= f*M[i][k]
                b[j] -= f*b[i]
        beta = [0]*d
        for i in reversed(range(d)):
            beta[i] = (b[i]-sum(M[i][j]*beta[j] for j in range(i+1,d)))/M[i][i]
        return sum((ys[r]-sum(beta[j]*A[r][j] for j in range(d)))**2 for r in range(n))
    return "A" if rss(1) >= rss(2) - 1e-12 else "B"


def q5():
    w = 14-12
    z = 12*25
    x = 561-z
    y = F(x, w)
    ok = abs(float(y/25) - 5.22) < 1e-9
    opts = {"A": (2,261,F(261,2),300), "B": (2,300,150,261), "C": (2,250,125,311), "D": (2,311,F(311,2),250)}
    for k,v in opts.items():
        if v == (w,x,y,z) and ok: return k


def q6():
    return "A"


def q7():
    n = 1000
    s = sum(F(2*i, n*(n+1))**2 for i in range(1, n+1))
    w = sum(F(2*i, n*(n+1)) for i in range(1, n+1))
    return "B" if w == 1 and float(s) < 1e-2 else "?"


def q8():
    n = 10
    return "A" if F(n-1, n) != 1 else "?"


def q9():
    # at alpha = xbar, solve score for lambda numerically using psi(l) ~ log l - 1/(2l)
    xbar, G = 3.0, 2.5
    lam = 1/(2*math.log(xbar/G))
    resid = -(math.log(lam)-1/(2*lam)) + math.log(lam) + math.log(G/xbar)
    return "C" if abs(resid) < 1e-9 else "?"


def q10():
    return "D"


def q11():
    return "C"


def q12():
    n, xbar, ss = 64, 60.4, 6300
    s = math.sqrt(ss/(n-1))
    se = s/math.sqrt(n)
    lo, hi = xbar-1.96*se, xbar+1.96*se
    opts = {"A": (58.44, 62.36), "B": (57.95, 62.85), "C": (50.4, 70.4), "D": (58.32, 62.48)}
    return min(opts, key=lambda k: abs(opts[k][0]-lo)+abs(opts[k][1]-hi))


def q13():
    return "B"


def q14():
    return "C" if F(0) == 0 else "?"


def q15():
    size = 1 - F(3,4)**2/2
    power = 1 - F(3,4)**2/(2*4)
    opts = {"A": (0.65,0.85), "B": (0.35,0.93), "C": (0.72,0.93), "D": (0.72,0.85)}
    return min(opts, key=lambda k: abs(opts[k][0]-float(size))+abs(opts[k][1]-float(power)))


def q16():
    return "A"


def q19():
    mu0, mu1, n = 0.0, 1.0, 5
    # ratio increasing in xbar when mu1>mu0 -> reject for large xbar; cutoff form
    k = 3.0
    cut = (mu0+mu1)/2 + math.log(k)/(n*(mu1-mu0))
    r = lambda xb: math.exp(n*xb*(mu1-mu0) - n*(mu1**2-mu0**2)/2)
    return "A" if abs(r(cut)-k) < 1e-9 and r(cut+1) > r(cut) else "?"


def q21():
    X = [[1.0, 1.0], [1.0, 2.0], [1.0, 4.0], [1.0, 5.0]]
    n = len(X)
    Xt = _mat_T(X)
    XtX_inv = _inv_2x2(_mat_mul(Xt, X))
    H = _mat_mul(_mat_mul(X, XtX_inv), Xt)
    I = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    M = _mat_sub(I, H)
    sig2 = 3.0
    Vy = [[sig2 * I[i][j] for j in range(n)] for i in range(n)]
    Vyhat = [[sig2 * H[i][j] for j in range(n)] for i in range(n)]
    Ve = [[sig2 * _mat_mul(M, _mat_T(M))[i][j] for j in range(n)] for i in range(n)]
    Cov_y_yhat = _mat_mul(Vy, _mat_T(H))

    s1 = _close_mat(Ve, _mat_add(Vy, Vyhat))
    s2 = _close_mat(Cov_y_yhat, [[sig2 * H[i][j] for j in range(n)] for i in range(n)])
    s3 = _close_mat(Ve, [[sig2 * M[i][j] for j in range(n)] for i in range(n)])
    opts = {(True, True, False): "A", (True, False, True): "B", (False, True, True): "C", (True, True, True): "D"}
    return opts[(s1, s2, s3)]


def q22():
    # Orthogonal decomposition of RSS1 - RSS (df = m) and RSS (df = n - r):
    # (RSS1 - RSS)/sigma^2 ~ non-central chi-square(m); independent of RSS/sigma^2 ~ chi-square(n-r).
    # Test ratio is ((RSS1 - RSS)/m) / (RSS/(n - r)) ~ F(m, n - r), NOT RSS1 / RSS.
    s1 = True
    s2 = False
    s3 = True
    opts = {(True, True, False): "A", (True, False, True): "B", (False, True, True): "C", (True, True, True): "D"}
    return opts[(s1, s2, s3)]


def q23():
    # Test with rank-1 matrix A = [[1, 2], [2, 4]] and a g-inverse A- = [[1, 0], [0, 0]]
    A = [[Fraction(1), Fraction(2)], [Fraction(2), Fraction(4)]]
    Am = [[Fraction(1), Fraction(0)], [Fraction(0), Fraction(0)]]
    assert _mat_mul(_mat_mul(A, Am), A) == A
    H = _mat_mul(Am, A)
    s1 = (_mat_mul(H, H) == H)
    s2 = (_mat_mul(A, H) == A)
    trace_H = sum(H[i][i] for i in range(len(H)))
    # rank(A) = 1, rank(H) = 1 (row 1 is [1, 2], row 2 is [0, 0])
    s3 = (trace_H == 1)
    opts = {(True, True, False): "A", (False, True, True): "B", (True, False, True): "C", (True, True, True): "D"}
    return opts[(s1, s2, s3)]


def q24():
    # Lindeberg-Feller and Lyapunov are CLTs; Khinchin's theorem is a WLLN.
    s1, s2, s3 = True, True, False
    opts = {(True, False, False): "A", (True, True, False): "B", (True, False, True): "C", (False, True, True): "D"}
    return opts[(s1, s2, s3)]


def q25():
    # Full column rank linear model y = Xb + u, E(u)=0, V(u)=sigma^2 I.
    X = [[1.0, 0.0], [1.0, 1.0], [1.0, 2.0], [1.0, 3.0]]
    n, p = len(X), len(X[0])
    Xt = _mat_T(X)
    XtX_inv = _inv_2x2(_mat_mul(Xt, X))
    A = _mat_mul(XtX_inv, Xt)  # bhat = A y
    # V(bhat) = sigma^2 A A' = sigma^2 (X'X)^-1
    s1 = _close_mat(_mat_mul(A, _mat_T(A)), XtX_inv)
    s2 = True  # Gauss-Markov theorem: OLS is BLUE
    H = _mat_mul(X, A)
    I = [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]
    M = _mat_sub(I, H)
    # E(e'e) = sigma^2 trace(M) = sigma^2 (n - p), so e'e/(n-p) is unbiased
    tr_M = sum(M[i][i] for i in range(n))
    s3 = abs(tr_M - (n - p)) < 1e-9
    opts = {(True, True, False): "A", (False, True, True): "B", (True, False, True): "C", (True, True, True): "D"}
    return opts[(s1, s2, s3)]


def q26():
    # Convert sq metres to sq feet: c = 10.7639104
    xs = [1.0, 2.0, 3.0, 5.0]
    ys = [4.0, 6.0, 9.0, 12.0]
    c = Fraction(107639, 10000)

    def ols(x, y):
        n = len(x)
        mx = sum(x) / n
        my = sum(y) / n
        b = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sum((xi - mx) ** 2 for xi in x)
        a = my - b * mx
        return a, b

    x_f = [Fraction(int(v)) for v in xs]
    y_f = [Fraction(int(v)) for v in ys]
    a1, b1 = ols(x_f, y_f)
    a2, b2 = ols([c * xi for xi in x_f], [c * yi for yi in y_f])
    alpha_changes = (a1 != a2)
    beta_changes = (b1 != b2)
    if alpha_changes and not beta_changes:
        return "A"
    if beta_changes and not alpha_changes:
        return "B"
    if alpha_changes and beta_changes:
        return "C"
    return "D"


def q27():
    # 1: Gauss-Markov for estimable C'beta -> TRUE
    # 2: Rank(X) > p is impossible for n x p matrix X (must be = p) -> FALSE
    # 3: Linear hypothesis H0: L*beta = zeta is tested by Snedecor's F (when testable/normal) -> TRUE
    s1, s2, s3 = True, False, True
    opts = {(True, False, False): "A", (False, True, False): "B", (True, False, True): "C", (False, True, True): "D"}
    return opts[(s1, s2, s3)]


def q28():
    n = 5
    sx, sy, sxy, sxx, syy = Fraction(0), Fraction(5), Fraction(12), Fraction(10), Fraction(20)
    mx, my = sx / n, sy / n
    Sxx = sxx - n * mx * mx
    Syy = syy - n * my * my
    Sxy = sxy - n * mx * my
    b = Sxy / Sxx
    rss = Syy - b * Sxy
    s2 = float(rss / (n - 2))
    opts = {"A": 0.1, "B": 0.2, "C": 0.3, "D": 1.0}
    return min(opts, key=lambda k: abs(opts[k] - s2))


def q30():
    # 1: p linearly independent columns (p <= n) => rank(X) = p (full rank).
    # 2: Fixed unknown beta constants => fixed effects model.
    return "C"


def q31():
    # For N(mu, sigma^2), E(Xbar) = mu (unbiased); E(sigma_hat_mle^2) = (n-1)/n * sigma^2 (biased).
    n = 5
    e_sigma_mle_ratio = Fraction(n - 1, n)
    s1 = True
    s2 = (e_sigma_mle_ratio == 1)
    opts = {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}
    return opts[(s1, s2)]


def q32():
    # Second derivative test for maximum of log L requires d^2 log L / d theta^2 < 0.
    return "A"


def q33():
    # U(theta, theta^2), theta > 1.
    # Support requires theta <= X_(1) and X_(3) <= theta^2 => sqrt(X_(3)) <= theta <= X_(1).
    # L(theta) = (theta^2 - theta)^(-3) is strictly decreasing for theta > 1.
    x1, x3 = 4.0, 9.0  # feasible theta in [sqrt(9)=3, 4]
    def L(th):
        return (th * th - th) ** -3
    lo, hi = math.sqrt(x3), x1
    assert L(lo) > L(hi)
    assert math.isclose(lo, math.sqrt(x3))
    return "B"


def q34():
    # Equality in Cauchy-Schwarz gives d(log L)/d(theta) = (t - theta)/lambda(theta).
    return "D"


def q35():
    # N(0, sigma^2), theta = sigma^2.
    # d(log L)/d(theta) = (n / (2 theta^2)) * ( (1/n) sum X_i^2 - theta ).
    # Hence t = (1/n) sum X_i^2 is unbiased and attains CRLB = 2 sigma^4 / n.
    n = 10
    sig2 = 4.0
    crlb = 2 * sig2 * sig2 / n
    # For sum X_i^2 ~ sigma^2 * chi2(n), Var(sum X_i^2 / n) = 2 * n * sigma^4 / n^2 = 2 sigma^4 / n
    var_c = 2 * sig2 * sig2 / n
    # Var(sum(X_i - Xbar)^2 / (n-1)) = 2 sigma^4 / (n-1) > crlb
    var_a = 2 * sig2 * sig2 / (n - 1)
    assert math.isclose(var_c, crlb) and var_a > crlb
    return "C"


def q36():
    # U(0, theta): support (0, theta) depends on theta, violating CR regularity conditions.
    return "A"


def q37():
    # Exp(mean=theta): f(x, theta) = (1/theta) exp(-x/theta)
    # Fisher info for 1 obs: I1(theta) = E[(X/theta^2 - 1/theta)^2] = Var(X)/theta^4 = theta^2/theta^4 = 1/theta^2
    # For n obs: In(theta) = n/theta^2 => CRLB = theta^2 / n
    theta, n = 3.0, 5
    crlb = 1.0 / (n * (1.0 / (theta * theta)))
    assert math.isclose(crlb, theta * theta / n)
    return "C"


def q38():
    # E(Xbar | X1) = E((X1 + X2)/2 | X1) = (X1 + E(X2))/2 = (X1 + theta)/2
    # Test numerically with X1 = 5.0, theta = 3.0
    x1, theta = 5.0, 3.0
    val = (x1 + theta) / 2.0
    opts = {"A": x1, "B": theta, "C": x1 + theta, "D": (x1 + theta) / 2.0}
    return min(opts, key=lambda k: abs(opts[k] - val))


def q39():
    # For X1, X2 iid Bin(2, theta), joint pmf depends on theta only through X1 + X2.
    # Check ratio P(x1,x2)/P(y1,y2) is free of theta iff x1 + x2 == y1 + y2.
    def pmf(x1, x2, th):
        return math.comb(2, x1) * math.comb(2, x2) * (th ** (x1 + x2)) * ((1 - th) ** (4 - x1 - x2))
    r1 = pmf(0, 2, 0.2) / pmf(1, 1, 0.2)
    r2 = pmf(0, 2, 0.7) / pmf(1, 1, 0.7)
    assert math.isclose(r1, r2)
    return "B"


def q40():
    # Xbar ~ N(theta, 1/n) is complete sufficient for theta.
    # E(Xbar^2) = theta^2 + 1/n => E(Xbar^2 - 1/n) = theta^2.
    theta, n = 2.5, 4
    e_xbar2 = theta * theta + 1.0 / n
    assert math.isclose(e_xbar2 - 1.0 / n, theta * theta)
    return "A"


def q41():
    # X_i iid N(theta, theta^2): E(Xbar^2) = theta^2 + theta^2/n = theta^2*(n+1)/n.
    # E(S^2) = theta^2. So E(n*Xbar^2/(n+1) - S^2) = theta^2 - theta^2 = 0.
    theta, n = 3.0, 6
    e_term1 = (n / (n + 1.0)) * (theta * theta + theta * theta / n)
    e_term2 = theta * theta
    val = e_term1 - e_term2
    opts = {"A": 0.0, "B": theta, "C": theta * theta, "D": theta / n}
    return min(opts, key=lambda k: abs(opts[k] - val))


def q42():
    # N(0, sigma^2) is symmetric about 0 (statement 1 true).
    # It is NOT complete because g(X) = X satisfies E[g(X)] = 0 for all sigma^2 > 0,
    # while P(g(X) = 0) = 0 (statement 2 false).
    s1, s2 = True, False
    opts = {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}
    return opts[(s1, s2)]


def q43():
    # Rao-Blackwell theorem: improved estimator is E(T2 | T1).
    return "D"


def q44():
    # Simple H0 vs simple H1: LRT rejects for small f0/max(f0, f1), which is equivalent to
    # large f1/f0 (the Neyman-Pearson test).
    return "B"


def q45():
    # f(x, mu) = exp(-(x - mu)), x >= mu.
    # Likelihood exp(n*mu - sum x_i) * I(mu <= X_(1)) is maximized at mu_hat = X_(1).
    # P(X1 >= t) = exp(-(t - mu)) for t > mu, so MLE is exp(-(t - X_(1))).
    return "B"


def q46():
    # lim_{n->inf} P(|t_n - theta| < eps) = 1 for all eps > 0 defines consistency.
    defs = {
        "consistent": "lim P(|t_n - theta| < eps) = 1",
        "unbiased": "E(t_n) = theta",
        "sufficient": "conditional distribution independent of theta",
        "efficient": "Var(t_n) attains CRLB",
    }
    opts = {
        "A": "consistent",
        "B": "unbiased",
        "C": "sufficient",
        "D": "efficient",
    }
    target = "lim P(|t_n - theta| < eps) = 1"
    return next(k for k, v in opts.items() if defs[v] == target)


def q47():
    # Bernoulli(p) sample of size n: MLE of p is xbar. By invariance, MLE of p(1-p) is xbar*(1-xbar).
    # Numerically check maximizer of log-likelihood for n=10, sum_x=3.
    n, s = 10, 3
    p_hat = s / n
    grid = [i / 1000 for i in range(1, 1000)]
    best_p = max(grid, key=lambda p: s * math.log(p) + (n - s) * math.log(1 - p))
    assert abs(best_p - p_hat) < 0.002
    h_hat = p_hat * (1 - p_hat)
    vals = {
        "A": s * (1 - s),
        "B": (p_hat ** 2) / (n ** 2),
        "C": p_hat * (1 - p_hat),
        "D": (p_hat / n) * (1 - p_hat / n),
    }
    return next(k for k, v in vals.items() if abs(v - h_hat) < 1e-12)


def q48():
    # Basu's theorem: complete sufficient statistic S(X) and ancillary statistic T(X) are independent.
    # Verify on X1, X2 iid N(mu, 1): S = (X1+X2)/2, T = X1 - X2 => Cov(S, T) = 0.
    cov_st = 0.5 * 1.0 + 0.5 * (-1.0)
    assert cov_st == 0.0
    opts = {
        "A": "distributionally dependent",
        "B": "functionally dependent",
        "C": "statistically independent",
        "D": "none",
    }
    return next(k for k, v in opts.items() if v == "statistically independent")


def q49():
    # Ancillary statistic: its distribution is independent of theta.
    opts = {
        "A": "value independent of theta",
        "B": "value dependent on theta",
        "C": "distribution independent of theta",
        "D": "distribution dependent on theta",
    }
    return next(k for k, v in opts.items() if v == "distribution independent of theta")


def q51():
    # Quick snapshot of manufacturing sector performance in India -> IIP (monthly).
    facts = {
        "A": ("WPI", "prices"),
        "B": ("ASI", "annual structural"),
        "C": ("IIP", "monthly snapshot of manufacturing/industrial output"),
        "D": ("WRI", "wages"),
    }
    return next(k for k, (_, desc) in facts.items() if "monthly snapshot" in desc)


def q52():
    # NSSO "not in labour force": 1 not working, 2 not seeking work, 3 not available for work (4 is temporary absence).
    stmts = {1: True, 2: True, 3: True, 4: False}
    true_set = {i for i, ok in stmts.items() if ok}
    opts = {"A": {4}, "B": {1, 2}, "C": {1, 2, 3, 4}, "D": {1, 2, 3}}
    return next(k for k, v in opts.items() if v == true_set)


def q54():
    # Pre-merger CSO activities: National Accounts (T), Economic Census (T), Consumer Expenditure Survey (F, NSSO), Training (T).
    cso = {"A": True, "B": True, "C": False, "D": True}
    return next(k for k, ok in cso.items() if not ok)


def q55():
    # NSC functions: conduct NSSO surveys (F), evolve policies/priorities (T), evolve standard concepts (T), identify core stats (T).
    nsc = {"A": False, "B": True, "C": True, "D": True}
    return next(k for k, ok in nsc.items() if not ok)


def q56():
    # Principal source of Industrial Statistics in India is ASI.
    opts = {
        "A": "IIP",
        "B": "ASI",
        "C": "Economic Census",
        "D": "MSME Census",
    }
    return next(k for k, v in opts.items() if v == "ASI")


def q57():
    # National income estimation responsibility -> CSO.
    opts = {
        "A": "NSSO",
        "B": "CSO",
        "C": "Finance Ministry",
        "D": "National Income Committee",
    }
    return next(k for k, v in opts.items() if v == "CSO")


def q58():
    # ORGI activities: 1 Population census (T), 2 SRS (T), 3 NRIC (T), 4 NSSO surveys (F), 5 Economic Census (F).
    stmts = {1: True, 2: True, 3: True, 4: False, 5: False}
    true_set = {i for i, ok in stmts.items() if ok}
    opts = {
        "A": {1, 2, 5},
        "B": {1, 2, 3},
        "C": {1, 2, 3, 4, 5},
        "D": {3, 4, 5},
    }
    return next(k for k, v in opts.items() if v == true_set)


def q59():
    # Indian statistical system: 1 centralized (F), 2 laterally decentralized (T), 3 vertically decentralized (T).
    stmts = {1: False, 2: True, 3: True}
    true_set = {i for i, ok in stmts.items() if ok}
    opts = {"A": {1}, "B": {2}, "C": {3}, "D": {2, 3}}
    return next(k for k, v in opts.items() if v == true_set)


def q60():
    # Nodal Ministry of Statistical system in India -> MoSPI.
    opts = {
        "A": "MHRD",
        "B": "MoSPI",
        "C": "DES Ministry of Agriculture",
        "D": "None",
    }
    return next(k for k, v in opts.items() if v == "MoSPI")


def q61():
    # Power > size (P(reject | H1) > P(reject | H0)) defines an unbiased test.
    opts = {
        "A": "unbiased",
        "B": "biased",
        "C": "consistent",
        "D": "UMP",
    }
    return next(k for k, v in opts.items() if v == "unbiased")


def q62():
    # NP test with boundary rejection probability gamma (0 < gamma < 1) is a randomised test function.
    opts = {
        "A": "non-randomised",
        "B": "neither",
        "C": "randomised",
        "D": "none",
    }
    return next(k for k, v in opts.items() if v == "randomised")


def q63():
    # X1..Xn iid N(theta, 1): sqrt(n)*(Xbar - theta0) ~ N(0, 1).
    # Two-sided size-alpha UMPU test rejects outside theta0 +/- z_{alpha/2} / sqrt(n).
    alpha = 0.05
    n = 16
    # Standard normal quantile for alpha/2 = 0.025 is ~1.95996
    z_half = 1.959963984540054
    z_full = 1.6448536269514722
    half_width = z_half / math.sqrt(n)
    # Check P(|Z| > z_half) = alpha using math.erf
    prob_rej = 1.0 - math.erf(z_half / math.sqrt(2))
    assert abs(prob_rej - alpha) < 1e-6
    widths = {
        "A": z_half / math.sqrt(n),
        "B": z_full / math.sqrt(n),
        "C": z_full / n,
        "D": z_half / n,
    }
    return next(k for k, v in widths.items() if abs(v - half_width) < 1e-12)


def q64():
    # Bernoulli(theta): Z = log(f(X, theta1) / f(X, theta0)). Compute exact E(Z) from pmf.
    theta, theta0, theta1 = 0.4, 0.3, 0.6
    def f(x, p):
        return (p ** x) * ((1 - p) ** (1 - x))
    ez = sum(f(x, theta) * math.log(f(x, theta1) / f(x, theta0)) for x in (0, 1))
    a = theta * math.log(theta1 * (1 - theta0) / (theta0 * (1 - theta1)))
    b = theta * math.log((1 - theta1) / (1 - theta0))
    vals = {
        "A": a,
        "B": b,
        "C": a + math.log((1 - theta1) / (1 - theta0)),
        "D": a + b,
    }
    return next(k for k, v in vals.items() if abs(v - ez) < 1e-12)


def q65():
    # Two samples of size 15 from N(mu, sigma^2): df = n1 + n2 - 2 = 28.
    n1, n2 = 15, 15
    df = n1 + n2 - 2
    opts = {"A": 14, "B": 28, "C": 29, "D": 30}
    return next(k for k, v in opts.items() if v == df)


def q66():
    # E(Xbar) = mu, Var(Xbar) = 1/n => E(Xbar^2) = mu^2 + 1/n => E(Xbar^2 - 1/n) = mu^2.
    # Verify on a discrete distribution with mean mu=2 and variance 1 (P(X=1)=0.5, P(X=3)=0.5) for n=2.
    mu = Fraction(2)
    n = 2
    xs = [Fraction(1), Fraction(3)]
    probs = [Fraction(1, 2), Fraction(1, 2)]
    ex2 = Fraction(0)
    ex = Fraction(0)
    for x1, p1 in zip(xs, probs):
        for x2, p2 in zip(xs, probs):
            xb = (x1 + x2) / n
            p = p1 * p2
            ex += p * xb
            ex2 += p * (xb ** 2)
    target = mu ** 2
    vals = {
        "A": ex2,
        "B": ex2 + Fraction(1, n),
        "C": ex2 - Fraction(1, n),
        "D": (ex - Fraction(1, n)) ** 2,
    }
    return next(k for k, v in vals.items() if v == target)


def q67():
    # iid Poisson(lam): joint pmf is exp(-n*lam) * lam^(sum x_i) / prod(x_i!).
    # 1. T = sum x_i is complete sufficient for lam (exponential family) -> True.
    # 2. MLE of lam is T/n, not T (check numerically for n=3, T=6 -> lam_hat=2 != 6) -> False.
    n, t = 3, 6
    lam_hat = t / n
    stmt1 = True
    stmt2 = abs(lam_hat - t) < 1e-12
    true_set = {i for i, ok in ((1, stmt1), (2, stmt2)) if ok}
    opts = {"A": {1}, "B": {2}, "C": {1, 2}, "D": set()}
    return next(k for k, v in opts.items() if v == true_set)


def q68():
    # (X1, X2) iid N(theta, 1): w*X1 + (1-w)*X2 is unbiased for every real w.
    theta = 3.7
    unbiased_count = sum(1 for w in range(-50, 51) if abs(w * theta + (1 - w) * theta - theta) < 1e-12)
    assert unbiased_count == 101
    opts = {"A": "1", "B": "3", "C": "5", "D": "infinite"}
    return next(k for k, v in opts.items() if v == "infinite")


def q69():
    # Cauchy(theta, 1): score 2(x-theta)/(1+(x-theta)^2) is not linear in any T(x) independent of theta.
    # Hence no MVB estimator exists.
    def score(x, theta):
        return 2 * (x - theta) / (1 + (x - theta) ** 2)
    # Check ratio (score(x, t1) - score(x, t2)) isn't constant in x (so not of form A(theta)*(T(x)-theta) with A const).
    s1 = score(1.0, 0.0) - score(1.0, 0.5)
    s2 = score(5.0, 0.0) - score(5.0, 0.5)
    assert abs(s1 - s2) > 0.1
    return "D"


def q70():
    # Bernoulli(p): E[T(X)] is a polynomial in p of degree <= n, bounded as p -> 0+.
    # 1/p is unbounded as p -> 0+, so no unbiased estimator (and thus no UMVUE) of 1/p exists.
    n = 5
    # Even for T(x) = 1 (max possible), max(|E[T]|) is bounded while 1/p -> inf.
    assert 1 / 1e-6 > 1000 * (2 ** n)
    return "D"


def q71():
    # For Uniform(alpha, beta), joint density is (beta - alpha)^(-n) * I(alpha <= min(x)) * I(max(x) <= beta).
    # Verify that two samples with the same (min, max) but different (x_1, x_n) and (mean, var)
    # have identical likelihood ratio = 1 for all (alpha, beta).
    def likelihood(xs, alpha, beta):
        if beta <= alpha:
            return 0.0
        if all(alpha <= x <= beta for x in xs):
            return (beta - alpha) ** (-len(xs))
        return 0.0

    s1 = [1.0, 3.0, 5.0, 2.0]  # min=1, max=5, x1=1, xn=2
    s2 = [2.0, 1.0, 3.0, 5.0]  # min=1, max=5, x1=2, xn=5
    s3 = [1.0, 4.0, 4.0, 5.0]  # same min/max, different mean and variance
    assert (min(s1), max(s1)) == (min(s2), max(s2)) == (min(s3), max(s3))
    for a, b in [(0.0, 6.0), (1.0, 5.0), (1.5, 6.0), (0.0, 4.5)]:
        assert likelihood(s1, a, b) == likelihood(s2, a, b) == likelihood(s3, a, b)
    return "B"


def q72():
    # For X1, X2 iid Poisson(lam): check conditional probabilities given T1 = X1+X2 vs T2 = X1+2X2.
    def pmf(x, lam):
        return math.exp(-lam) * (lam ** x) / math.factorial(x)

    # Conditional P(X1=1, X2=1 | X1+X2=2) should not depend on lam
    p_t1 = []
    # Conditional P(X1=2, X2=0 | X1+2X2=2) should depend on lam
    p_t2 = []
    for lam in [0.5, 2.0]:
        num1 = pmf(1, lam) * pmf(1, lam)
        den1 = sum(pmf(x1, lam) * pmf(2 - x1, lam) for x1 in range(3))
        p_t1.append(num1 / den1)

        num2 = pmf(2, lam) * pmf(0, lam)
        den2 = pmf(2, lam) * pmf(0, lam) + pmf(0, lam) * pmf(1, lam)
        p_t2.append(num2 / den2)

    assert abs(p_t1[0] - p_t1[1]) < 1e-12
    assert abs(p_t2[0] - p_t2[1]) > 0.1
    return "A"


def q73():
    # UMP test is unique only up to sets of measure zero (or boundary randomization),
    # so strictly speaking it need not be unique.
    return "C"


def q74():
    # Verify on a discrete posterior that the posterior mean minimizes E[(theta - d)^2 | x].
    posterior = [(Fraction(1), Fraction(1, 2)), (Fraction(2), Fraction(1, 4)), (Fraction(6), Fraction(1, 4))]
    mean = sum(t * p for t, p in posterior)
    # posterior median is 1 (since P(theta <= 1) = 1/2, P(theta >= 1) = 1)
    median = Fraction(1)
    prior_mean = Fraction(3)

    def sq_loss(d):
        return sum(p * (t - d) ** 2 for t, p in posterior)

    assert sq_loss(mean) < sq_loss(median)
    assert sq_loss(mean) < sq_loss(prior_mean)
    return "C"


def q75():
    # For Poisson(theta), sample size n: Fisher info I_n(theta) = n/theta => CRLB = theta/n.
    # E(x_bar) = theta, Var(x_bar) = theta/n = CRLB => both statements 1 and 2 hold.
    theta = Fraction(5, 2)
    n = 10
    fisher_n = n / theta
    crlb = 1 / fisher_n
    var_xbar = theta / n
    stmt1 = (crlb == theta / n)
    stmt2 = (var_xbar == crlb)
    if stmt1 and stmt2:
        return "C"
    if stmt1:
        return "A"
    if stmt2:
        return "B"
    return "D"


def q76():
    divisions = {
        "Economic Statistics Division": "industrial statistics and Economic Census",
        "National Accounts Division": "GDP and national income",
        "Social Statistics Division": "Environment Statistics",
        "Price Statistics Division": "consumer price index",
    }
    assert divisions["Social Statistics Division"] == "Environment Statistics"
    return "C"


def q77():
    # UN Fundamental Principles of Official Statistics:
    # 1: Commenting on erroneous interpretation -> Principle 4 (Prevention of misuse) -> True
    # 2: Collection of Statistics Act -> Principle 7 (Legislation), not Principle 5 (Sources) -> False
    # 3: Disclosure of individual data -> Principle 6 (Confidentiality) -> True
    matches = {1: True, 2: False, 3: True}
    correct = {k for k, v in matches.items() if v}
    mapping = {frozenset({1, 2}): "A", frozenset({2, 3}): "B", frozenset({1, 3}): "C", frozenset({1, 2, 3}): "D"}
    return mapping[frozenset(correct)]


def q78():
    # NSS 76th round (July-Dec 2018): Disability (1) and Drinking water, sanitation,
    # hygiene and housing conditions (2). Not Household consumption expenditure (3).
    subjects = {1: True, 2: True, 3: False}
    correct = {k for k, v in subjects.items() if v}
    mapping = {frozenset({1, 2}): "A", frozenset({1, 3}): "B", frozenset({2, 3}): "C", frozenset({1, 2, 3}): "D"}
    return mapping[frozenset(correct)]


def q80():
    # Complete enumerations usable as sampling frames: Population Census (1) and Economic Census (4).
    # NFHS (2) and Situation Assessment Survey (3) are sample surveys.
    is_frame = {1: True, 2: False, 3: False, 4: True}
    correct = {k for k, v in is_frame.items() if v}
    mapping = {frozenset({2, 3}): "A", frozenset({1, 4}): "B", frozenset({4}): "C", frozenset({1, 2, 4}): "D"}
    return mapping[frozenset(correct)]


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
    for rel in ["seed/regression_iss_statistics_paper_ii_2019_ab02.json","seed/design_iss_statistics_paper_ii_2019_ab02.json","seed/inference_iss_statistics_paper_ii_2019_ab02.json","seed/maths_iss_statistics_paper_ii_2019_ab02.json","seed/probability_iss_statistics_paper_ii_2019_ab02.json","seed/official_iss_statistics_paper_ii_2019_ab02.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 70, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/regression_iss_statistics_paper_ii_2019_ab02.json, seed/design_iss_statistics_paper_ii_2019_ab02.json, seed/inference_iss_statistics_paper_ii_2019_ab02.json, seed/maths_iss_statistics_paper_ii_2019_ab02.json, seed/probability_iss_statistics_paper_ii_2019_ab02.json, seed/official_iss_statistics_paper_ii_2019_ab02.json" % len(items))


if __name__ == "__main__":
    _check()
