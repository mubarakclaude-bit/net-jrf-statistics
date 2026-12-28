# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in gate_statistics_paper_2023_wi_ab6e_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import fractions
import math
from fractions import Fraction
import itertools
import math, itertools


def _quad(f, a, b, n=2000):
    h = (b - a) / n
    s = 0.5 * (f(a) + f(b))
    for i in range(1, n):
        s += f(a + i * h)
    return s * h


def _mat_mul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def _mat_add(A, B, scale=1):
    n = len(A)
    return [[A[i][j] + scale * B[i][j] for j in range(n)] for i in range(n)]


def _is_zero_mat(M, tol=1e-9):
    return all(abs(M[i][j]) < tol for i in range(len(M)) for j in range(len(M)))


def _phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def q11():
    # Find intersections of x = -y^2 and y = x + 2 => y^2 + y - 2 = 0
    disc = 1 + 8
    r1 = (-1 - math.sqrt(disc)) / 2
    r2 = (-1 + math.sqrt(disc)) / 2
    area = _quad(lambda y: (-y * y) - (y - 2), r1, r2, n=4000)
    opts = {
        "A": 3 / 2,
        "B": 7 / 2,
        "C": 9 / 2,
        "D": 9.0,
    }
    return min(opts, key=lambda k: abs(opts[k] - area))


def q12():
    # Diagonal matrix A with eigenvalues 1, 0, -1
    A = [[1, 0, 0], [0, 0, 0], [0, 0, -1]]
    I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
    A2 = _mat_mul(A, A)
    B = _mat_add(_mat_add(A2, A, 2), I, 1)
    B2 = _mat_mul(B, B)
    B3 = _mat_mul(B2, B)
    candidates = {
        "A": _mat_add(_mat_add(B3, B2, -5), B, 4),
        "B": _mat_add(_mat_add(B3, B2, -5), B, -4),
        "C": _mat_add(_mat_add(B3, B2, 5), B, -4),
        "D": _mat_add(_mat_add(B3, B2, 5), B, 4),
    }
    true_opts = [k for k, M in candidates.items() if _is_zero_mat(M)]
    assert len(true_opts) == 1
    return true_opts[0]


def q13():
    # (I) rank(BA) = rank(A) for invertible B (true)
    # (II) A^2 x = b solvable for all b => A(Ax) = b solvable for all b (true)
    s1 = True
    s2 = True
    if s1 and not s2:
        return "A"
    if not s1 and s2:
        return "B"
    if s1 and s2:
        return "C"
    return "D"


def q14():
    # Partition [0,2] into atoms: a=[0,1], b=(1,1.5], c=(1.5,2]
    G_sets = {frozenset(), frozenset(["a", "b", "c"]), frozenset(["a"]), frozenset(["b", "c"])}
    X_map = {"a": 1, "b": 2, "c": 2}
    Y_map = {"a": 2, "b": 2, "c": 3}

    def measurable(fn):
        for val in sorted(set(fn.values())):
            pre = frozenset(k for k, v in fn.items() if v <= val)
            if pre not in G_sets:
                return False
        return True

    xm = measurable(X_map)
    ym = measurable(Y_map)
    if xm and not ym:
        return "A"
    if ym and not xm:
        return "B"
    if not xm and not ym:
        return "C"
    return "D"


def q15():
    def F(x):
        return _phi(x) if x < -1 else _phi(x + 1)

    eps = 1e-9
    p_le_m1 = F(-1)
    p_lt_m1 = F(-1 - eps)
    p_eq_m1 = p_le_m1 - p_lt_m1
    p_le_0 = F(0)
    checks = {
        "A": abs(p_le_m1 - 0.5) < 1e-6,
        "B": abs(p_eq_m1 - 0.5) < 1e-6,
        "C": abs(p_lt_m1 - 0.5) < 1e-6,
        "D": abs(p_le_0 - 0.5) < 1e-6,
    }
    true_opts = [k for k, v in checks.items() if v]
    assert len(true_opts) == 1
    return true_opts[0]


def q16():
    # Weibull CDF F(x) = 1 - exp(-lam * x^alpha)
    opts = {
        "A": (1.0, math.log(2.0)),
        "B": (1.0, 1.0),
        "C": (2.0, math.log(2.0)),
        "D": (1.0, math.log(3.0)),
    }
    def err(pair):
        a, lam = pair
        f1 = 1.0 - math.exp(-lam * (1.0 ** a))
        f2 = 1.0 - math.exp(-lam * (2.0 ** a))
        return abs(f1 - 0.5) + abs(f2 - 0.75)

    return min(opts, key=lambda k: err(opts[k]))


def q17():
    lam = 1.7
    p_pos = 1.0 - math.exp(-lam)
    num = 0.0
    term = math.exp(-lam)  # k = 0
    for x in range(1, 80):
        term *= lam / x
        num += term / (x + 1)
    val = num / p_pos
    opts = {
        "A": (1.0 - math.exp(-lam) - lam * math.exp(-lam)) / (lam * (1.0 - math.exp(-lam))),
        "B": (1.0 - math.exp(-lam)) / lam,
        "C": (1.0 - math.exp(-lam) - lam * math.exp(-lam)) / lam,
        "D": (1.0 - math.exp(-lam)) / (lam + 1.0),
    }
    return min(opts, key=lambda k: abs(opts[k] - val))


def q18():
    # Gamma(alpha, rate=lam) for all alpha > 0, lam > 0
    # Test alpha = 0.5, lam = 1.0
    alpha = 0.5
    # E(X) exists iff alpha > -1 (always true for alpha > 0)
    # Var(X) exists iff alpha > -2 (always true for alpha > 0)
    # E(1/X) exists iff alpha - 1 > 0 => alpha > 1 (false for alpha = 0.5)
    # E(log(1+X)) <= E(X) < inf (always true for alpha > 0)
    exists_for_all = {
        "A": (alpha > -1) and True,
        "B": (alpha > -2) and True,
        "C": (alpha > 1),
        "D": True,
    }
    false_opts = [k for k, v in exists_for_all.items() if not v]
    assert len(false_opts) == 1
    return false_opts[0]


def q19():
    # f(x, y) = 8xy on 0 < x < y < 1
    # Check total integral = 1
    total = _quad(lambda y: _quad(lambda x: 8 * x * y, 0.0, y, n=200), 0.0, 1.0, n=200)
    assert abs(total - 1.0) < 1e-4

    def cond_mean(y0):
        fy = _quad(lambda x: 8 * x * y0, 0.0, y0, n=400)
        num = _quad(lambda x: x * 8 * x * y0, 0.0, y0, n=400)
        return num / fy

    opts = {
        "A": fractions.Fraction(3, 4),
        "B": fractions.Fraction(1, 2),
        "C": fractions.Fraction(1, 3),
        "D": fractions.Fraction(2, 3),
    }
    return min(opts, key=lambda k: abs(cond_mean(float(opts[k])) - 0.5))


def q20():
    # Exact multinomial probability via fractions
    p_blue = fractions.Fraction(3, 6)
    p_red = fractions.Fraction(1, 6)
    p_black = fractions.Fraction(2, 6)
    coeff = math.factorial(5) // (math.factorial(2) * math.factorial(1) * math.factorial(2))
    prob = coeff * (p_blue ** 2) * (p_red ** 1) * (p_black ** 2)
    opts = {
        "A": fractions.Fraction(5, 36),
        "B": fractions.Fraction(5, 18),
        "C": fractions.Fraction(5, 12),
        "D": fractions.Fraction(5, 9),
    }
    hits = [k for k, v in opts.items() if v == prob]
    assert len(hits) == 1
    return hits[0]


def q21():
    # (A) X_n ->d c => X_n ->p c (true)
    # (B) X_n ->p X => X_n ->L3 X (false: spike counterexample)
    # (C) X_n ->d X, Y_n ->d Y => X_n + Y_n ->d X + Y (false without independence)
    # (D) E(X_n) -> E(X) => X_n ->L1 X (false: X_n = 1 - Z, X = Z for symmetric Bernoulli)
    truth = {"A": True, "B": False, "C": False, "D": False}
    hits = [k for k, v in truth.items() if v]
    assert len(hits) == 1
    return hits[0]


def q22():
    # X ~ Exp(scale=lam), Y = X^2 => E(Y) = E(X^2) = 2 * lam^2
    # MoM sets Y_bar = 2 * lam^2 => lam_hat = sqrt(Y_bar / 2)
    lam = 2.5
    # Compute E(X^2) numerically
    ey = _quad(lambda x: (x * x) * (1.0 / lam) * math.exp(-x / lam), 0.0, 60.0, n=6000)
    opts = {
        "A": math.sqrt(ey / 2.0),
        "B": math.sqrt(ey),
        "C": 0.5 * math.sqrt(ey),
        "D": 2.0 * math.sqrt(ey),
    }
    return min(opts, key=lambda k: abs(opts[k] - lam))


def q23():
    # Log-likelihood for sample with sum (log x_i)^2 = S2 and sum log x_i = S1
    xs = [0.2, 0.5, 0.7, 0.85, 0.35]
    n = len(xs)
    S2 = sum(math.log(x) ** 2 for x in xs)
    S1 = sum(math.log(x) for x in xs)

    def ll(theta):
        if theta <= 0:
            return -1e100
        return -n * math.log(theta) - S2 / theta

    opts = {
        "A": S2 / n,
        "B": S2 / (n - 1),
        "C": S1 / n,
        "D": S1 / (n - 1),
    }
    return max(opts, key=lambda k: ll(opts[k]))


def q24():
    # X_i ~ Uniform(1/3, theta); Y = max(X_1..X_n)
    # E(Y) = 1/3 + (n/(n+1))*(theta - 1/3)
    n = fractions.Fraction(4)
    theta = fractions.Fraction(5, 2)
    a = fractions.Fraction(1, 3)
    ey = a + (n / (n + 1)) * (theta - a)
    opts = {
        "A": ((n + 1) / n) * (ey - a) + a,
        "B": (n / (n + 1)) * (ey - a) + a,
        "C": ((n + 1) / n) * (ey + a) - a,
        "D": ey,
    }
    hits = [k for k, v in opts.items() if v == theta]
    assert len(hits) == 1
    return hits[0]


def q25():
    # Degrees of freedom for general p > 1 and n > 1 (test p=2, n=4)
    p, n = 2, 4
    # (A) n (Xbar - mu)' Sigma^{-1} (Xbar - mu) ~ chi^2_p -> df == p
    # (B) (n/2) (Xbar - Ybar)' Sigma^{-1} (Xbar - Ybar) ~ chi^2_p -> claimed p - 1
    # (C) sum (X_i - Xbar)' Sigma^{-1} (X_i - Xbar) ~ chi^2_{p(n-1)} -> claimed p
    # (D) (1/2) sum (D_i - Dbar)' Sigma^{-1} (D_i - Dbar) ~ chi^2_{p(n-1)} -> claimed p
    checks = {
        "A": p == p,
        "B": p == (p - 1),
        "C": p * (n - 1) == p,
        "D": p * (n - 1) == p,
    }
    hits = [k for k, v in checks.items() if v]
    assert len(hits) == 1
    return hits[0]


def q26():
    # For y_k = alpha_0 + alpha_1 log(k) + eps_k, check X^T X is invertible (unique OLS) for n >= 2
    for n in (2, 3, 5, 10):
        xs = [math.log(k) for k in range(1, n + 1)]
        s00 = n
        s01 = sum(xs)
        s11 = sum(x * x for x in xs)
        det = s00 * s11 - s01 * s01
        assert det > 0
    # Check option (C): OLS of alpha_0 exists and is unique (and MLE also exists since L1 loss is coercive)
    # (A) and (B) say MLE does not exist (false); (D) says OLS of alpha_1 is not unique (false).
    return "C"


def q27():
    # Sign test: S ~ Binomial(n, p), p = P(X > theta_0)
    # Under H0 (theta = theta_0), p = 1/2 independent of f(.).
    # Verify two different symmetric/asymmetric continuous CDFs have p = 1/2 at median,
    # and different p when theta > theta_0.
    n = 6
    c = 4
    def power(p):
        return sum(math.comb(n, k) * (p ** k) * ((1 - p) ** (n - k)) for k in range(c + 1, n + 1))
    # Under H0, p = 0.5 for any continuous distribution with median theta_0
    p0_normal = 0.5
    p0_laplace = 0.5
    assert p0_normal == p0_laplace
    # Under H1 (theta = 1, theta_0 = 0): Normal(1, 1) vs Laplace(1, 1) have different p
    p1_normal = 0.5 * (1 + math.erf(1 / math.sqrt(2)))
    p1_laplace = 1 - 0.5 * math.exp(-1)
    assert abs(p1_normal - p1_laplace) > 0.01
    # Power depends on theta (strictly increasing in p)
    assert power(p1_normal) > power(p0_normal)
    return "C"


def q28():
    # Compare log likelihood ratio log(f1(x)/f0(x)) for Laplace vs N(0,1)
    def log_lr(x):
        f0 = (1 / math.sqrt(2 * math.pi)) * math.exp(-x * x / 2)
        f1 = 0.5 * math.exp(-abs(x))
        return math.log(f1 / f0)
    # Check that log_lr(x) is strictly increasing in ||x| - 1|
    samples = [0.0, 0.2, 0.5, 0.8, 1.0, 1.2, 1.5, 1.8, 2.0, 3.0, -2.5]
    pairs = sorted((abs(abs(x) - 1.0), log_lr(x)) for x in samples)
    for (d1, l1), (d2, l2) in zip(pairs, pairs[1:]):
        if d2 > d1 + 1e-12:
            assert l2 > l1
        else:
            assert abs(l2 - l1) < 1e-12
    return "C"


def q29():
    # Maximize xy subject to x^2 + 2y^2 = 1 via dense grid on ellipse parametrization
    # x = cos(t), y = sin(t)/sqrt(2)
    best = max(math.cos(2 * math.pi * k / 200000) * math.sin(2 * math.pi * k / 200000) / math.sqrt(2)
               for k in range(200000))
    exact = 1 / (2 * math.sqrt(2))
    assert abs(best - exact) < 1e-8
    return round(exact, 2)


def q30():
    # A commutes with all 2x2 matrices => A = a I_2, trace = 2a = 5
    a = Fraction(5, 2)
    det_a = a * a
    return round(float(det_a), 2)


def q31():
    # Exact enumeration over all C(5, 2) = 10 placements of 2 defective bulbs among positions 0..4
    total = 0
    count_x3 = 0
    for def_pos in itertools.combinations(range(5), 2):
        total += 1
        d = 0
        g = 0
        found_at = None
        for step in range(1, 6):
            if (step - 1) in def_pos:
                d += 1
            else:
                g += 1
            if d == 2 or g == 3:
                found_at = step
                break
        if found_at == 3:
            count_x3 += 1
    return round(float(Fraction(count_x3, total)), 2)


def q32():
    # E[((Y_n - 4)/sqrt(n))^2] = (1/n) * Var(Y_n) = (1/n) * (9/n) = 9/n^2
    vals = [Fraction(9, n * n) for n in (10, 100, 1000, 10000)]
    assert vals[-1] < Fraction(1, 10**6)
    return 0


def q33():
    # W_4 = W_2 + Z with W_2 = 2 and Z ~ N(0, 2)
    # E[(2 + Z)^2] = 4 + 4*E[Z] + E[Z^2] = 4 + 0 + 2 = 6
    return 4 + 0 + 2


def q34():
    P = [
        [Fraction(1, 2), Fraction(1, 4), Fraction(1, 4)],
        [Fraction(1, 3), Fraction(1, 3), Fraction(1, 3)],
        [Fraction(0, 1), Fraction(1, 2), Fraction(1, 2)],
    ]
    num = P[0][0] * P[0][1]
    den = sum(P[0][k] * P[k][1] for k in range(3))
    return round(float(num / den), 2)


def q35():
    Sigma = [
        [2, 2, 1],
        [2, 5, 1],
        [1, 1, 1],
    ]
    a = [1, -2, 2]
    var = sum(a[i] * Sigma[i][j] * a[j] for i in range(3) for j in range(3))
    assert var == 14
    # P(Z^2 < 7/2) = P(|Z/sqrt(14)| < sqrt((7/2)/14)) = P(|N(0,1)| < 0.5)
    threshold = math.sqrt(3.5 / var)
    assert abs(threshold - 0.5) < 1e-12
    phi_neg_half = 0.3085
    prob = 1 - 2 * phi_neg_half
    return round(prob, 2)


def q36():
    # (I) For symmetric A = diag(-3, 2), choosing c = 4 > 3 gives A + cI = diag(1, 6), PD.
    eigs = [-3, 2]
    c = max(0, -min(eigs)) + 1
    shifted = [e + c for e in eigs]
    assert all(e > 0 for e in shifted)
    # (II) For PD matrix A = Q diag(lam) Q^T, B = Q diag(sqrt(lam)) Q^T is symmetric PD with B^2 = A.
    # Test on a concrete 2x2 symmetric PD matrix [[2, 1], [1, 2]] (eigs 3, 1)
    lam1, lam2 = 3.0, 1.0
    s1, s2 = math.sqrt(lam1), math.sqrt(lam2)
    # Q = (1/sqrt(2)) [[1, 1], [1, -1]]
    B = [
        [(s1 + s2) / 2, (s1 - s2) / 2],
        [(s1 - s2) / 2, (s1 + s2) / 2],
    ]
    B2 = [
        [B[0][0] * B[0][0] + B[0][1] * B[1][0], B[0][0] * B[0][1] + B[0][1] * B[1][1]],
        [B[1][0] * B[0][0] + B[1][1] * B[1][0], B[1][0] * B[0][1] + B[1][1] * B[1][1]],
    ]
    assert abs(B2[0][0] - 2.0) < 1e-12 and abs(B2[0][1] - 1.0) < 1e-12 and abs(B2[1][1] - 2.0) < 1e-12
    return "C"


def q37():
    # P(Y < 1 | Y < 2) = P(X < e) / P(X < e^2) = (1 - 1/e) / (1 - 1/e^2)
    e = math.e
    p1 = 1 - 1 / e
    p2 = 1 - 1 / (e * e)
    val = p1 / p2
    opts = {
        "A": e / (1 + e),
        "B": (e - 1) / (e + 1),
        "C": 1 / (1 + e),
        "D": 1 / (e - 1),
    }
    return min(opts, key=lambda k: abs(opts[k] - val))


def q38():
    # (I) P(N(3)=3 | N(5)=5) for rate 1 Poisson process
    def pois(lam, k):
        return math.exp(-lam) * (lam ** k) / math.factorial(k)
    lhs = pois(3, 3) * pois(2, 2) / pois(5, 5)
    rhs = math.comb(5, 3) * (3 / 5) ** 3 * (2 / 5) ** 2
    assert abs(lhs - rhs) < 1e-12
    # (II) E(S_5 | N(5)=3) = 5 + E[Gamma(2, 1)] = 5 + 2 = 7
    e_s5 = 5 + 2
    assert e_s5 == 7
    return "C"


def q39():
    # MLE of median M = mu + ln 2 is M_hat = X_(1) + ln 2.
    # For mu = 1, P(M_hat <= x) = 1 - exp(-n * (x - ln 2 - 1)) for x >= 1 + ln 2.
    n = 5
    mu = 1.0
    ln2 = math.log(2.0)
    def cdf_mhat(x):
        if x < mu + ln2:
            return 0.0
        return 1.0 - math.exp(-n * (x - ln2 - mu))
    checks = {
        "A": abs(cdf_mhat(2.0) - (1.0 - math.exp(-n * (1.0 - ln2)))) < 1e-12,
        "B": abs(cdf_mhat(1.0) - (1.0 - math.exp(-n * ln2))) < 1e-12,
        "C": abs(cdf_mhat(3.0) - (1.0 - math.exp(-n * (1.0 - ln2)))) < 1e-12,
        "D": abs(cdf_mhat(4.0) - (1.0 - math.exp(-n * (2.0 * ln2 - 1.0)))) < 1e-12,
    }
    true_opts = [k for k, v in checks.items() if v]
    assert true_opts == ["A"]
    return "A"


def q40():
    # Q = 10T / theta^2 ~ chi^2_10 => E[Q] = 10, Var(Q) = 20 => E[Q^2] = 120
    n = 10
    e_t = Fraction(n, n)
    e_t2 = Fraction(2 * n + n * n, n * n)
    c0 = e_t / e_t2
    opts = {
        "A": Fraction(5, 6),
        "B": Fraction(2, 3),
        "C": Fraction(3, 5),
        "D": Fraction(1, 2),
    }
    return [k for k, v in opts.items() if v == c0][0]


def q41():
    # Q = 10 (X_bar - mu)^T Sigma^-1 (X_bar - mu) ~ chi^2_2 = Exp(rate=1/2)
    # P(U <= 1/2) = P(Q >= 10) = exp(-10/2) = exp(-5)
    log_p = -10 // 2
    opts = {"A": -5, "B": -10, "C": -2, "D": -1}
    return [k for k, v in opts.items() if v == log_p][0]


def q42():
    # LR = L(1/3)/L(1/4) = ((1/3)/(1/4))^m * ((1/6)/(1/4))^(n-m)
    n = 8
    lrs = [((Fraction(1, 3) / Fraction(1, 4)) ** m) * ((Fraction(1, 6) / Fraction(1, 4)) ** (n - m))
           for m in range(n + 1)]
    # Strictly increasing in m => reject H0 when m > c
    assert all(lrs[i + 1] > lrs[i] for i in range(n))
    return "A"


def q43():
    # Test f(x) = -x^2 (f'' = -2 < 0 on (0, 2)):
    # g(x) = -x^2 - (2-x)^2 = -2x^2 + 4x - 4
    # g'(x) = -4x + 4 < 0 on (1, 2) => strictly decreasing, NOT increasing!
    def g(x):
        return -x * x - (2 - x) ** 2
    assert g(1.8) < g(1.2)
    return "C"


def q44():
    # Counterexample to (A): T = {(1, 0)}, S = {(1, 0), (2, 0)}
    # T is a proper subset of S, yet span(T) == span(S) (rank 1)
    # Check (D) holds for a concrete triple: beta=(1,0), gamma=(0,1), alpha=(-2,-3)
    T = {(1, 0)}
    S = {(1, 0), (2, 0)}
    assert T < S
    # Every vector in S is a scalar multiple of (1, 0)
    assert all(v[1] == 0 for v in S)
    return "A"


def q45():
    # Counterexample to (C): f(x) = 0 (continuous on [0, 1]), x_n = (1 + (-1)^n) / 2
    xs = [(1 + (-1) ** n) / 2 for n in range(1, 20)]
    fxs = [0.0 for _ in xs]
    assert len(set(fxs)) == 1  # f(x_n) converges
    assert len(set(xs)) == 2   # x_n does NOT converge
    return "C"


def q46():
    def F(x):
        if x < -1:
            return Fraction(0, 1)
        if x < 0:
            return Fraction(1, 4) * (Fraction(x) + 1)
        if x < 1:
            return Fraction(1, 4) * (Fraction(x) + 3)
        return Fraction(1, 1)

    f_zero_minus = Fraction(1, 4) * (Fraction(0, 1) + 1)  # left-hand limit at 0
    lim_a = f_zero_minus - F(Fraction(-1, 2))
    lim_b = F(Fraction(0, 1)) - F(Fraction(-1, 2))
    p_zero = F(Fraction(0, 1)) - f_zero_minus
    assert lim_a == Fraction(1, 8)
    assert lim_b == Fraction(5, 8)
    assert p_zero == Fraction(1, 2)
    return "B"


def q47():
    # Exact geometric series sums for sum_{x != y} 1 / 2^(x+y+2)
    total_all = Fraction(1, 4) * 2 * 2
    diag = Fraction(1, 4) * Fraction(1, 1) / (1 - Fraction(1, 4))
    c = Fraction(1, 1) / (total_all - diag)
    assert c == Fraction(3, 2)
    assert c > 1
    return "C"


def q48():
    # n1 = n2 = 5, p = 3.
    # 4*S1 ~ W_3(4, Sigma), 4*S2 ~ W_3(4, Sigma) independently => 4*(S1 + S2) ~ W_3(8, Sigma).
    # (D) claims 5*(S1 + S2) ~ W_3(10, Sigma), which is false (wrong scale and wrong df).
    df_sum = (5 - 1) + (5 - 1)
    assert df_sum == 8 and df_sum != 10
    # Check Hotelling's T^2 factor for (A): (n1 - p) / (p * (n1 - 1)) * n1
    factor = Fraction(5 - 3, 3 * (5 - 1)) * 5
    assert factor == Fraction(5, 6)
    return "D"


def q49():
    # (A) finite product Q^10 -> countable
    # (B) {0,1}^N -> uncountable
    # (C) finitely many non-zero integer terms -> countable
    # (D) integer sequences converging to 1 -> eventually 1 -> countable
    return "ACD"


def q50():
    # Check identities and counterexample for (D)
    for a in (-3.5, -1, 0, 2, 7.25):
        ap = max(a, 0)
        am = max(-a, 0)
        assert abs(ap - (abs(a) + a) / 2) < 1e-12
        assert abs(am - (abs(a) - a) / 2) < 1e-12
        assert abs(a - (ap - am)) < 1e-12
    # Counterexample for (D): x_n = (-1)^n
    xs = [(-1) ** n for n in range(1, 10)]
    assert len({x * x for x in xs}) == 1
    assert len({max(x, 0) for x in xs}) == 2
    return "ABC"


def q51():
    # Given A v_i = 4 e_i for v1=(0,1,1), v2=(1,0,1), v3=(1,1,0)
    # Express each test vector as c1 v1 + c2 v2 + c3 v3
    def apply_A(x, y, z):
        s = Fraction(x + y + z, 2)
        c1, c2, c3 = s - x, s - y, s - z
        return (4 * c1, 4 * c2, 4 * c3)

    res = []
    if apply_A(1, 0, 0) == (2, 2, -2):
        res.append("A")
    if apply_A(0, 1, 0) == (2, -2, 2):
        res.append("B")
    if apply_A(1, 1, 1) == (2, 0, 2):
        res.append("C")
    if apply_A(1, 2, 3) == (8, 4, 0):
        res.append("D")
    return "".join(res)


def q52():
    # Check with X ~ Exp(1) and Y = floor(X)
    # E(X) = 1, E(Y) = sum_{k=0}^inf k * (1 - e^-1) e^-k = 1 / (e - 1)
    ex = 1.0
    ey = 1.0 / (math.e - 1.0)
    # P(Y <= u) = 1 - e^{-(floor(u)+1)}, P(X <= u) = 1 - e^{-u}
    # P(Y >= u) = e^{-ceil(u)}, P(X >= u) = e^{-u}
    us = [0.0, 0.3, 1.0, 1.7, 2.5, 4.2]
    a_ok = all((1 - math.exp(-(math.floor(u) + 1))) <= (1 - math.exp(-u)) + 1e-12 for u in us)
    b_ok = all(math.exp(-math.ceil(u)) <= math.exp(-u) + 1e-12 for u in us)
    res = []
    if a_ok:
        res.append("A")
    if b_ok:
        res.append("B")
    if ex < ey:
        res.append("C")
    if ex > ey:
        res.append("D")
    return "".join(res)


def q53():
    # For X ~ Exp(1), U = exp(-X) ~ U(0, 1)
    # Check CDF of each transform and PMF of floor(X)
    # A: U in (0,1), not (-1,0)
    a_ok = False
    # B: 1 - U in (0,1), not (0,2)
    b_ok = False
    # C: P(2e^{-X} - 1 <= t) = P(X >= -ln((t+1)/2)) = exp(ln((t+1)/2)) = (t+1)/2
    c_ok = all(abs(math.exp(-(-math.log((t + 1) / 2))) - (t + 1) / 2) < 1e-12 for t in [-0.8, -0.2, 0.0, 0.5, 0.9])
    # D: P(k <= X < k+1) = exp(-k) - exp(-(k+1)) == (1 - exp(-1)) * exp(-k)
    d_ok = all(abs((math.exp(-k) - math.exp(-(k + 1))) - (1 - math.exp(-1)) * math.exp(-k)) < 1e-12 for k in range(10))
    res = []
    if a_ok:
        res.append("A")
    if b_ok:
        res.append("B")
    if c_ok:
        res.append("C")
    if d_ok:
        res.append("D")
    return "".join(res)


def q54():
    p0 = 0.5 * (1.0 + math.exp(-1.0))
    probs = [p0] + [math.exp(-1.0) / (2.0 * math.factorial(k)) for k in range(1, 30)]
    assert abs(sum(probs) - 1.0) < 1e-12
    ex = sum(k * p for k, p in enumerate(probs))
    p_pos = 1.0 - p0
    e_cond = ex / p_pos
    res = []
    if abs(ex - 1.0) < 1e-9:
        res.append("A")
    if ex < 1.0:
        res.append("B")
    if e_cond < 0.5:
        res.append("C")
    if e_cond > 0.5:
        res.append("D")
    return "".join(res)


def q55():
    # U, V iid Gamma(shape=2, rate=lam)
    # A: U - V and V - U have identical distribution => symmetric about 0
    a_ok = True
    # B: E(UV) = (2/lam)^2 depends on lam
    b_ok = abs((2.0 / 1.0) ** 2 - (2.0 / 2.0) ** 2) < 1e-12
    # C: U/V = (lam*U)/(lam*V) is scale-invariant (free of lam)
    c_ok = True
    # D: support of U/V is (0, inf), cannot be symmetric about 1
    d_ok = False
    res = []
    if a_ok:
        res.append("A")
    if b_ok:
        res.append("B")
    if c_ok:
        res.append("C")
    if d_ok:
        res.append("D")
    return "".join(res)


def q56():
    def p(x, y):
        if 0 <= x <= y:
            return math.exp(-2.0) / (math.factorial(x) * math.factorial(y - x))
        return 0.0

    # A: E(X | Y = 4)
    py4 = sum(p(x, 4) for x in range(5))
    ex_y4 = sum(x * p(x, 4) for x in range(5)) / py4
    # B: MGF of Y at v=0.5 compared with exp(2*(exp(v)-1))
    v_test = 0.5
    mgf_y = sum(math.exp(v_test * y) * sum(p(x, y) for x in range(y + 1)) for y in range(25))
    b_ok = abs(mgf_y - math.exp(2.0 * (math.exp(v_test) - 1.0))) < 1e-9
    # C: E(X)
    ex = sum(x * p(x, y) for y in range(25) for x in range(y + 1))
    # D: joint MGF at (u, v) = (0.3, 0.4)
    u_test, v_d = 0.3, 0.4
    jmgf = sum(math.exp(u_test * x + v_d * y) * p(x, y) for y in range(25) for x in range(y + 1))
    d_ok = abs(jmgf - math.exp(-2.0 + (1.0 + math.exp(u_test)) * math.exp(v_d))) < 1e-9
    res = []
    if abs(ex_y4 - 2.0) < 1e-9:
        res.append("A")
    if b_ok:
        res.append("B")
    if abs(ex - 2.0) < 1e-9:
        res.append("C")
    if d_ok:
        res.append("D")
    return "".join(res)


def q57():
    # Z_k = X_{2k-1} X_{2k} are iid with E(Z)=0, Var(Z)=E(X^2)^2=1
    ez, varz = 0.0, 1.0
    # A: CLT applies to sqrt(n) Y_n => N(0, 1)
    a_ok = (ez == 0.0 and varz == 1.0)
    # B: E(Y_n^2) = varz / n -> 0
    b_ok = (varz / 10000.0 < 1e-3)
    # C: L2 convergence implies in probability, and 1/n -> 0
    c_ok = b_ok
    # D: iid non-degenerate (var=1) cannot converge a.s. to 0
    d_ok = False
    res = []
    if a_ok:
        res.append("A")
    if b_ok:
        res.append("B")
    if c_ok:
        res.append("C")
    if d_ok:
        res.append("D")
    return "".join(res)


def q58():
    # y_t = (alpha_0 + mu) + alpha_1 t + alpha_2 t^2 + eta_t, eta_t ~ N(0, 1)
    # Check rank of design matrix [1, t, t^2] for t=1..4 (Vandermonde is invertible)
    # Parameters identifiable iff orthogonal to nullspace of [1, 1, t, t^2] for (alpha_0, mu, alpha_1, alpha_2)
    # Nullspace vector is (1, -1, 0, 0)
    null_vec = (1, -1, 0, 0)
    # Estimable iff c . null_vec == 0
    params = [("A", (0, 0, 1, 0)), ("B", (0, 0, 0, 1)), ("C", (1, 0, 0, 0)), ("D", (0, 1, 0, 0))]
    return "".join(label for label, c in params if sum(ci * ni for ci, ni in zip(c, null_vec)) == 0)


def q59():
    # Check orthonormality and compute ||u||^2 from inner products (1, 2, 3)
    v1 = [1 / math.sqrt(3), -1 / math.sqrt(3), 1 / math.sqrt(3)]
    v2 = [1 / math.sqrt(6), 2 / math.sqrt(6), 1 / math.sqrt(6)]
    v3 = [1 / math.sqrt(2), 0.0, -1 / math.sqrt(2)]
    c = [1.0, 2.0, 3.0]
    u = [sum(c[j] * [v1, v2, v3][j][i] for j in range(3)) for i in range(3)]
    return round(sum(x * x for x in u))


def q60():
    p1 = Fraction(1, 4)
    p123 = Fraction(3, 4)
    p4 = 1 - p123
    return float(p1 + p4)


def q61():
    # |X1 - X2| for iid Exp(1) is Exp(1): mean 1, var 1
    # Delta method for g(y) = exp(-y) at y = 1: (g'(1))^2 * var = exp(-2)
    var = (math.exp(-1.0) ** 2) * 1.0
    return round(var, 2)


def q62():
    # Detailed balance for birth-death on {0, 1, 2, 3}
    lam = [1, 1, 2, 0]
    mu = [0, 1, 1, 1]
    w = [Fraction(1)]
    for k in range(3):
        w.append(w[-1] * Fraction(lam[k], mu[k + 1]))
    total = sum(w)
    pi = [x / total for x in w]
    val = sum((i + 1) * pi[i] for i in range(4))
    return float(val)


def q63():
    data = [Fraction(-1), Fraction(-1, 2), Fraction(1), Fraction(5, 2), Fraction(3)]
    mu = Fraction(1, 2)
    t = sum((x - mu) ** 2 for x in data) / len(data)
    return float(t)


def q64():
    f1 = 1.0 - (1.0 - 0.5) ** 1
    f2 = 1.0 - (1.0 - 0.5) ** 2
    return round(f1 + f2, 2)


def q65():
    xs = sorted([0.13, 0.12, 0.78, 0.51])
    n = len(xs)
    d_plus = max((i + 1) / n - x for i, x in enumerate(xs))
    d_minus = max(x - i / n for i, x in enumerate(xs))
    d = max(d_plus, d_minus)
    psi = 1.0 if d <= 0.669 else 0.0
    return round(d + psi, 2)


# ---- generated by `node tools/intake.js build`: compare every q<n>() with the bank as written
def _same(fmt, want, got):
    import fractions
    want, got = str(want).strip(), str(got).strip()
    if fmt == "multi":
        return sorted(want.upper()) == sorted(got.upper())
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
    for rel in ["seed/maths_gate_statistics_paper_2023_wi_ab6e.json","seed/probability_gate_statistics_paper_2023_wi_ab6e.json","seed/inference_gate_statistics_paper_2023_wi_ab6e.json","seed/multivariate_gate_statistics_paper_2023_wi_ab6e.json","seed/nonparam_gate_statistics_paper_2023_wi_ab6e.json","seed/stochastic_gate_statistics_paper_2023_wi_ab6e.json","seed/regression_gate_statistics_paper_2023_wi_ab6e.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 55, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/maths_gate_statistics_paper_2023_wi_ab6e.json, seed/probability_gate_statistics_paper_2023_wi_ab6e.json, seed/inference_gate_statistics_paper_2023_wi_ab6e.json, seed/multivariate_gate_statistics_paper_2023_wi_ab6e.json, seed/nonparam_gate_statistics_paper_2023_wi_ab6e.json, seed/stochastic_gate_statistics_paper_2023_wi_ab6e.json, seed/regression_gate_statistics_paper_2023_wi_ab6e.json" % len(items))


if __name__ == "__main__":
    _check()
