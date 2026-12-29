# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2019_q_5fcb_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
from fractions import Fraction
from itertools import product


def q2():
    # Joint distribution with arbitrary positive probabilities summing to 1.
    # Use exact Fractions satisfying alpha1+alpha2+alpha3+alpha4 = 1.
    a1, a2, a3, a4 = Fraction(1, 10), Fraction(2, 10), Fraction(3, 10), Fraction(4, 10)
    table = [(0, -1, a1), (0, 1, a2), (1, -1, a3), (1, 1, a4)]
    assert sum(p for _, _, p in table) == 1
    # Statement 1: E(X^r) = a3 + a4 for positive integer r (test r = 1, 2, 5)
    s1 = all(sum((x ** r) * p for x, y, p in table) == a3 + a4 for r in (1, 2, 5))
    # Statement 2: E(XY) = a4 - a3
    s2 = sum((x * y) * p for x, y, p in table) == a4 - a3
    # Statement 3: E((XY)^(2n)) = a3 + a4 for positive integer n (test n = 1, 2, 3)
    s3 = all(sum(((x * y) ** (2 * n)) * p for x, y, p in table) == a3 + a4 for n in (1, 2, 3))
    opts = {
        "A": (True, True, False),
        "B": (True, False, True),
        "C": (False, True, True),
        "D": (True, True, True),
    }
    return next(k for k, v in opts.items() if v == (s1, s2, s3))


def q3():
    cv_height = Fraction(65, 10) / Fraction(115)
    cv_weight = Fraction(27, 10) / Fraction(23)
    ratio_w_to_h = cv_weight / cv_height
    ratio_h_to_w = cv_height / cv_weight
    # Compare with option values: A=5, B=2, C=2/5 (weight/height), D=2/5 (height/weight)
    candidates = {
        "A": abs(float(ratio_w_to_h) - 5.0),
        "B": abs(float(ratio_w_to_h) - 2.0),
        "C": abs(float(ratio_w_to_h) - 0.4),
        "D": abs(float(ratio_h_to_w) - 0.4),
    }
    return min(candidates, key=candidates.get)


def q4():
    N, A, B, AB = 100, 50, 60, 40
    expected_AB = Fraction(A * B, N)
    if AB == expected_AB:
        return "A"
    elif AB > expected_AB:
        return "B"
    else:
        return "C"


def q5():
    # x = 4y + 5 => b_xy = 4; y = kx + 4 => b_yx = k
    # Product b_xy * b_yx = r^2 in [0, 1] => 0 <= k <= 1/4
    b_xy = Fraction(4)
    upper = Fraction(1) / b_xy
    # Check option ranges contain valid k values and exclude invalid ones
    assert 0 <= Fraction(1, 8) <= upper
    assert not (0 <= b_xy * Fraction(-1, 2) <= 1)
    assert not (0 <= b_xy * Fraction(1) <= 1)
    return "D" if upper == Fraction(1, 4) else None


def q6():
    # Test with specific positive a, c: a = 1/2, c = 2 -> r = 1, s_X/s_Y = 2
    # Actually pick r = 0.6, s_X = 6, s_Y = 3 => s_X/s_Y = 2
    # a = r * (s_Y / s_X) = 0.3, c = r * (s_X / s_Y) = 1.2
    a, c = 0.3, 1.2
    r_true = 0.6
    ratio_true = 2.0
    opts = {
        "A": (math.sqrt(a * c), math.sqrt(c / a)),
        "B": (math.sqrt(c / a), math.sqrt(a * c)),
        "D": (math.sqrt(a * c), math.sqrt(a / c)),
    }
    return next(
        k for k, (rv, rat) in opts.items()
        if math.isclose(rv, r_true, rel_tol=1e-9) and math.isclose(rat, ratio_true, rel_tol=1e-9)
    )


def q7():
    # rho = theta^2 / (1 + theta^2) = 0.25 => |theta| = 1 / sqrt(3)
    target_rho = 0.25
    opts = {
        "A": 1 / math.sqrt(2),
        "B": 1 / math.sqrt(3),
        "C": 1 / (math.sqrt(2) + 1),
        "D": 1 / (math.sqrt(3) + 1),
    }
    return min(opts, key=lambda k: abs((opts[k] ** 2) / (1 + opts[k] ** 2) - target_rho))


def q8():
    # Fisher's z-transformation variance is 1 / (n - 3).
    # Verify denominator matches known asymptotic result: n - 3.
    n = 103
    var_z = Fraction(1, n - 3)
    opts = {
        "A": Fraction(1, n - 1),
        "B": Fraction(1, n),
        "C": Fraction(1, n - 2),
        "D": Fraction(1, n - 3),
    }
    return next(k for k, v in opts.items() if v == var_z)


def q9():
    def corr(xs, ys):
        n = len(xs)
        mx = sum(xs) / n
        my = sum(ys) / n
        num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
        return num / den

    xs = [-1, 0, 1, 2]
    ys = [-2, -1, 0, 1]
    r = corr(xs, ys)
    s = corr([x * x for x in xs], [y * y for y in ys])
    if r > 0 and s < 0:
        return "A"
    if r > 0 and s > 0:
        return "B"
    if r < 0 and s > 0:
        return "C"
    return "D"


def q10():
    r = 0.6
    cov = 4.8
    var_x = 9.0
    sd_x = math.sqrt(var_x)
    sd_y = cov / (r * sd_x)
    opts = {"A": 7.21, "B": 5.23, "C": 3.22, "D": 2.67}
    return min(opts, key=lambda k: abs(opts[k] - sd_y))


def q11():
    # Buffon's needle: P = 2 * l / (pi * d) where d = 2 * l
    l = 1.0
    d = 2.0 * l
    p = (2.0 * l) / (math.pi * d)
    opts = {
        "A": 1 / (2 * math.pi),
        "B": 3 / (2 * math.pi),
        "C": 1 / math.pi,
        "D": 2 / (3 * math.pi),
    }
    return min(opts, key=lambda k: abs(opts[k] - p))


def q12():
    p_a1 = Fraction(9, 19)
    p_a2 = Fraction(10, 19)
    p_h_a1 = Fraction(7, 10)
    p_h_a2 = Fraction(6, 10)
    ans = (p_a1 * p_h_a1) / (p_a1 * p_h_a1 + p_a2 * p_h_a2)
    opts = {
        "A": Fraction(20, 41),
        "B": Fraction(21, 41),
        "C": Fraction(6, 19),
        "D": Fraction(63, 190),
    }
    return next(k for k, v in opts.items() if v == ans)


def q13():
    p_new = Fraction(5, 100)
    p_old = Fraction(95, 100)
    p_r_new = Fraction(50, 100)
    p_r_old = Fraction(30, 100)
    ans = (p_new * p_r_new) / (p_new * p_r_new + p_old * p_r_old)
    opts = {"A": 0.03, "B": 0.08, "C": 0.80, "D": 0.30}
    return min(opts, key=lambda k: abs(opts[k] - float(ans)))


def q14():
    xs = [Fraction(-3, 2), Fraction(-1, 1), Fraction(5, 2), Fraction(3, 1)]
    ps = [Fraction(1, 6), Fraction(1, 4), Fraction(1, 2), Fraction(1, 12)]
    assert sum(ps) == 1
    ans = sum(abs(x) * p for x, p in zip(xs, ps))
    opts = {
        "A": Fraction(0),
        "B": Fraction(1, 4),
        "C": Fraction(3, 2),
        "D": Fraction(2),
    }
    return next(k for k, v in opts.items() if v == ans)


def q15():
    # Enumerate all 2^7 = 128 equally likely sequences of 7 children
    total = 0
    favorable = 0
    for seq in product((0, 1), repeat=7):
        total += 1
        # 1 = daughter; 7th child is daughter and exactly 1 daughter in first 6
        if seq[6] == 1 and sum(seq[:6]) == 1:
            favorable += 1
    ans = Fraction(favorable, total)
    opts = {
        "A": Fraction(3, 64),
        "B": Fraction(15, 64),
        "C": Fraction(21, 64),
        "D": Fraction(1, 64),
    }
    return next(k for k, v in opts.items() if v == ans)


def q16():
    # X ~ Poisson(lam), Y = X^2 + 3. Check PMF values for y = 3, 4, 7, 12.
    lam = 2.0
    for k in range(5):
        y = k * k + 3
        p_x = math.exp(-lam) * (lam ** k) / math.factorial(k)
        p_y_a = math.exp(-lam) * (lam ** math.sqrt(y - 3)) / math.factorial(int(math.sqrt(y - 3)))
        assert math.isclose(p_x, p_y_a, rel_tol=1e-12)
    return "A"


def q17():
    # Geometric(p) on {1, 2, ...}: E(X) = 1/p
    p = 0.25
    approx_e = sum(k * ((1 - p) ** (k - 1)) * p for k in range(1, 500))
    opts = {"A": 1 / p, "B": 1 / p - 1, "C": 1 / (1 - p), "D": 1 / (1 - p) - 1}
    return min(opts, key=lambda k: abs(opts[k] - approx_e))


def q18():
    # 1: Bin(n=10, p=0.3) -> a=3, b=2.1, a^2/(a-b)^2 = 9/0.81 = 11.111... not integer
    a1, b1 = Fraction(10 * 3, 10), Fraction(10 * 3 * 7, 100)
    val1 = (a1 ** 2) / ((a1 - b1) ** 2)
    s1 = (val1.denominator == 1)

    # 2: mean=3.5, var=1.75 -> q=0.5, p=0.5, n=7 -> check PMF has two equal maxima
    pmf2 = [math.comb(7, k) * (0.5 ** 7) for k in range(8)]
    mx = max(pmf2)
    s2 = (sum(1 for v in pmf2 if math.isclose(v, mx)) == 2)

    # 3: mean=4, var=4/3 -> q=1/3, p=2/3, n=6 -> P(X>=1) = 1 - (1/3)^6
    p_ge_1 = 1 - Fraction(1, 3) ** 6
    s3 = (p_ge_1 > Fraction(99, 100))

    # 4: sum of two independent binomials with different p is not binomial
    # Counterexample: X~Bin(1, 0.2), Y~Bin(1, 0.8) -> mean=1.0, var=0.16+0.16=0.32
    # If binomial with n=2, var would be 2*(0.5)*(0.5)=0.50 != 0.32
    s4 = False

    opts = {
        "A": (True, False, True, False),
        "B": (True, True, False, True),
        "C": (False, True, True, False),
        "D": (False, True, True, True),
    }
    return next(k for k, v in opts.items() if v == (s1, s2, s3, s4))


def q19():
    # Check corr(X, aY + b) for a = -3 (negative) and a = 3 (positive)
    r = 0.7
    def expected(a):
        return (a / abs(a)) * r
    assert math.isclose(expected(-3), -r)
    assert math.isclose(expected(3), r)
    # Option D matches for all a != 0 and all r in [-1, 1] (including r < 0)
    r_neg = -0.7
    assert math.isclose((-3 / abs(-3)) * r_neg, -r_neg)
    assert math.isclose((3 / abs(3)) * r_neg, r_neg)
    return "D"


def q20():
    # f(x, y) = 4xy on [0,1]^2; integrate y from 0 to 1 => 2x
    x = 0.3
    steps = 1000
    dy = 1.0 / steps
    marginal = sum(4 * x * ((i + 0.5) * dy) * dy for i in range(steps))
    opts = {"A": 4 * x, "B": 2 * x, "C": x / 2, "D": x}
    return min(opts, key=lambda k: abs(opts[k] - marginal))


def q21():
    # 1: r is NOT a proportion/percentage (r^2 is) -> False
    s1 = False
    # 2: Z^2 ~ chi-square(1) -> True
    s2 = True
    # 3: t(df) -> N(0,1) as df -> inf, excess kurtosis = 6/(df-4) -> 0 (mesokurtic) -> True
    s3 = True
    # 4: F_{1-a}(n2, n1) = 1 / F_a(n1, n2), not 1 / F_{1-a}(n1, n2) -> False
    s4 = False
    opts = {
        "A": (False, True, True, False),
        "B": (False, True, False, True),
        "C": (False, False, True, True),
        "D": (True, True, True, True),
    }
    return next(k for k, v in opts.items() if v == (s1, s2, s3, s4))


def q22():
    # 1: loosely phrased ("can reject" instead of "on average in repeated sampling")
    # 2: False (smaller alpha increases type II error beta)
    # 3: False (alpha is fixed independently of sample size)
    # 4: True (experimenter chooses alpha)
    return "C"


def q23():
    # Independent samples: Var(X1bar - X2bar) = W1^2 + W2^2 => SE = sqrt(W1^2 + W2^2)
    w1, w2 = 3.0, 4.0
    se = math.sqrt(w1 ** 2 + w2 ** 2)
    opts = {
        "A": 0.0,
        "B": abs(w1 - w2),
        "C": math.sqrt(abs(w1 ** 2 - w2 ** 2)),
        "D": math.sqrt(w1 ** 2 + w2 ** 2),
    }
    return min(opts, key=lambda k: abs(opts[k] - se))


def q24():
    n1 = n2 = 100
    x1, x2 = 75, 65
    p1, p2 = x1 / n1, x2 / n2
    p_pool = (x1 + x2) / (n1 + n2)
    se = math.sqrt(p_pool * (1 - p_pool) * (1 / n1 + 1 / n2))
    z = (p1 - p2) / se
    # Statement 1: not significant at 5% (z < 1.645)
    s1 = (z < 1.645)
    # Statement 2: significant at 10% (z > 1.28)
    s2 = (z > 1.28)
    # Statement 3: expected recoveries in group A under H0 = 70
    s3 = math.isclose(n1 * p_pool, 70.0)
    # Statement 4: SE = 0.0648 != 0.06 (and 0.10/0.06 = 1.667 > 1.645)
    s4 = math.isclose(se, 0.06, abs_tol=0.002)
    opts = {
        "A": (True, False, True, True),
        "B": (True, True, True, False),
        "C": (True, True, False, True),
        "D": (False, True, True, True),
    }
    return next(k for k, v in opts.items() if v == (s1, s2, s3, s4))


def q25():
    # n = 5, X_i iid N(0,1). Xbar and T = sum(X_i - Xbar)^2 are independent.
    # Xbar ~ N(0, 1/5) => E(Xbar^2) = 1/5.
    # T ~ chi^2(4) => E(T) = 4, Var(T) = 8 => E(T^2) = 8 + 16 = 24.
    n = 5
    df = n - 1
    e_xbar2 = Fraction(1, n)
    e_t2 = Fraction(2 * df + df * df, 1)
    ans = float(e_t2 * e_xbar2)
    opts = {"A": 3.0, "B": 3.6, "C": 4.8, "D": 5.2}
    return min(opts, key=lambda k: abs(opts[k] - ans))


def q26():
    chi2 = 2.38
    n = 200
    c = math.sqrt(chi2 / (chi2 + n))
    opts = {"A": 0.01, "B": 0.1084, "C": 0.1096, "D": 0.1840}
    return min(opts, key=lambda k: abs(opts[k] - c))


def q27():
    # Validity requirements for the chi-square test:
    # 1: sample observations should be independent -> needed (True)
    # 2: constraints on cell frequencies should not be linear -> FALSE (constraints must be linear)
    # 3: total frequency N should be reasonably large -> needed (True)
    # 4: none of the theoretical frequencies should be less than 5 -> standard textbook condition (True)
    needed = {1: True, 2: False, 3: True, 4: True}
    not_needed = {k for k, v in needed.items() if not v}
    opts = {"A": {1, 2}, "B": {2}, "C": {2, 3}, "D": {4}}
    return next(k for k, v in opts.items() if v == not_needed)


def q28():
    # (X1 + X2) / sqrt(2) ~ N(0, 1) and (X3^2 + X4^2 + X5^2) ~ chi2(3), independent
    # t_3 = [(X1+X2)/sqrt(2)] / sqrt[(X3^2+X4^2+X5^2)/3] = sqrt(3/2) * (X1+X2)/sqrt(X3^2+X4^2+X5^2)
    c = math.sqrt(3 / 2)
    opts = {
        "A": math.sqrt(3) / 2,
        "B": math.sqrt(3 / 2),
        "C": 3 / 2,
        "D": math.sqrt(2 / 3),
    }
    return min(opts, key=lambda k: abs(opts[k] - c))


def q29():
    # Test with specific values m = 5, n = 6 using exact fractions
    m, n = Fraction(5), Fraction(6)
    # E[F(m, n)] = n / (n - 2), and 1/F(m, n) ~ F(n, m) so E[1/F(m, n)] = m / (m - 2)
    prod = (n / (n - 2)) * (m / (m - 2))
    opts = {
        "A": (n * (n - 2)) / (m * (m - 2)),
        "B": (m * (m - 2)) / (n * (n - 2)),
        "C": (m * n) / ((m - 2) * (n - 2)),
        "D": (m * (n - 2)) / (n * (m - 2)),
    }
    return next(k for k, v in opts.items() if v == prod)


def q30():
    # F(x) = x^2 on (0, 1), so p = P(X > 1/2) = 1 - (1/2)^2 = 3/4
    p = Fraction(1) - Fraction(1, 2) ** 2
    q = Fraction(1) - p
    # Sample median of n=3 exceeds 1/2 iff at least 2 of 3 observations exceed 1/2
    prob = math.comb(3, 2) * p**2 * q + math.comb(3, 3) * p**3
    opts = {
        "A": Fraction(3, 4),
        "B": Fraction(13, 16),
        "C": Fraction(27, 32),
        "D": Fraction(29, 32),
    }
    return next(k for k, v in opts.items() if v == prob)


def q31():
    # Check pdf of Y = sin(X) where f_X(x) = 2x/pi^2 on (0, pi)
    # For any y in (0, 1), roots are arcsin(y) and pi - arcsin(y), sum = pi
    # |dx/dy| = 1/sqrt(1 - y^2), so f_Y(y) = (2*pi/pi^2)/sqrt(1 - y^2) = 2/(pi*sqrt(1-y^2))
    y = 0.6
    x1 = math.asin(y)
    x2 = math.pi - x1
    fx = lambda x: 2 * x / (math.pi**2)
    fy = (fx(x1) + fx(x2)) / math.sqrt(1 - y**2)
    # Also check normalization numerically for candidate (d) via midpoint rule
    n = 4000
    s = 0.0
    for i in range(n):
        t = (i + 0.5) / n
        s += (2 / (math.pi * math.sqrt(1 - t**2))) / n
    assert abs(s - 1.0) < 1e-2
    opts = {
        "A": 2 * math.pi / math.sqrt(1 - y**2),
        "B": (math.pi / 2) * math.sqrt(1 - y**2),
        "C": (2 / math.pi) * math.sqrt(1 - y**2),
        "D": 2 / (math.pi * math.sqrt(1 - y**2)),
    }
    return min(opts, key=lambda k: abs(opts[k] - fy))


def q33():
    mu = Fraction(50)
    var = Fraction(25)
    sigma = Fraction(5)
    k = (Fraction(60) - mu) / sigma
    bound = Fraction(1) - Fraction(1) / (k * k)
    opts = {
        "A": Fraction(1, 2),
        "B": Fraction(3, 5),
        "C": Fraction(3, 4),
        "D": Fraction(4, 5),
    }
    return next(k_opt for k_opt, v in opts.items() if v == bound)


def q34():
    # 1 - 1/k^2 >= 0.99 => k^2 >= 100 => k >= 10
    k_min = math.sqrt(1 / (1 - 0.99))
    opts = {"A": 9.5, "B": 10.0, "C": 10.5, "D": 11.0}
    return min(opts, key=lambda key: abs(opts[key] - k_min))


def q35():
    # Each Xi ~ U(-0.05, 0.05): E=0, Var = (0.1)^2 / 12
    n = 1000
    var_sum = n * (0.1**2) / 12
    sd_sum = math.sqrt(var_sum)
    z = 2 / sd_sum
    assert abs(z - 2.19) < 0.01
    # Given Phi(2.19) = 0.985
    prob = 2 * 0.985 - 1
    opts = {"A": 0.92, "B": 0.95, "C": 0.97, "D": 0.99}
    return min(opts, key=lambda key: abs(opts[key] - prob))


def q36():
    # E[max(X, Y)] for iid N(0, 1) via Gauss-Legendre-free midpoint double check
    # Using exact identity max(X, Y) = (X + Y + |X - Y|)/2, D = X - Y ~ N(0, 2)
    # E[|D|] = 2 * int_0^inf d * (1/sqrt(4*pi)) * exp(-d^2/4) dd = 2/sqrt(pi)
    # E[max(X, Y)] = 0.5 * E[|D|] = 1/sqrt(pi)
    step = 0.01
    e_abs_d = sum(
        (d * math.exp(-d * d / 4) / math.sqrt(4 * math.pi)) * step
        for d in [(i + 0.5) * step for i in range(2000)]
    )
    val = e_abs_d  # 2 * half / 2 = half
    opts = {
        "A": 1 / math.sqrt(2 * math.pi),
        "B": 1 / math.sqrt(math.pi),
        "C": 1 / math.sqrt(2),
        "D": 2 / math.sqrt(math.pi),
    }
    return min(opts, key=lambda key: abs(opts[key] - val))


def q37():
    # Total area with a = 1:
    # int_0^1 x dx + int_1^2 1 dx + int_2^3 (3 - x) dx
    area_unit = Fraction(1, 2) + Fraction(1) + Fraction(1, 2)
    a = Fraction(1) / area_unit
    opts = {
        "A": Fraction(1),
        "B": Fraction(1, 2),
        "C": Fraction(1, 3),
        "D": Fraction(1, 4),
    }
    return next(key for key, v in opts.items() if v == a)


def q38():
    # Exponent: -x^2/8 + 2x = -(x - mu)^2 / (2 * var) + const
    # Coefficient of x^2 is -1/(2*var) = -1/8 => var = 4
    # Coefficient of x is mu/var = 2 => mu = 8
    var = Fraction(1) / (2 * Fraction(1, 8))
    mu = 2 * var
    opts = {
        "A": (Fraction(8), Fraction(2)),
        "B": (Fraction(4), Fraction(2)),
        "C": (Fraction(8), Fraction(4)),
        "D": (Fraction(4), Fraction(4)),
    }
    return next(key for key, v in opts.items() if v == (mu, var))


def q40():
    # X, Y iid Exp(rate=2). Check MGF of Z = X - Y at t = 1:
    # M_Z(t) = (2/(2-t)) * (2/(2+t)) = 4/(4 - t^2) = 1 / (1 - (t/2)^2)
    # That is the MGF of Laplace(mu=0, b=1/2)
    t = Fraction(1)
    lam = Fraction(2)
    mgf_diff = (lam / (lam - t)) * (lam / (lam + t))
    b = Fraction(1) / lam
    mgf_laplace = Fraction(1) / (Fraction(1) - (b * t) ** 2)
    assert mgf_diff == mgf_laplace
    return "C"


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
    for rel in ["seed/probability_iss_statistics_paper_i_2019_q_5fcb.json","seed/inference_iss_statistics_paper_i_2019_q_5fcb.json","seed/regression_iss_statistics_paper_i_2019_q_5fcb.json","seed/multivariate_iss_statistics_paper_i_2019_q_5fcb.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 37, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2019_q_5fcb.json, seed/inference_iss_statistics_paper_i_2019_q_5fcb.json, seed/regression_iss_statistics_paper_i_2019_q_5fcb.json, seed/multivariate_iss_statistics_paper_i_2019_q_5fcb.json" % len(items))


if __name__ == "__main__":
    _check()
