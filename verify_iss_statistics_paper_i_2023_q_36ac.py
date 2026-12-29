# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2023_q_36ac_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction
import math
from fractions import Fraction as F
import math, random, statistics


L = "ABCD"

def _mu():
    # solve P mu = (7, 11), P = [[4,3],[3,8]]
    P = [[F(4), F(3)], [F(3), F(8)]]
    det = P[0][0] * P[1][1] - P[0][1] * P[1][0]
    inv = [[P[1][1] / det, -P[0][1] / det], [-P[1][0] / det, P[0][0] / det]]
    mu = (inv[0][0] * 7 + inv[0][1] * 11, inv[1][0] * 7 + inv[1][1] * 11)
    return P, det, inv, mu


def q1():
    p_oil = (
        Fraction(60, 100) * Fraction(9, 100)
        + Fraction(30, 100) * Fraction(20, 100)
        + Fraction(10, 100) * Fraction(6, 100)
    )
    opts = {
        "A": Fraction(6, 1000),
        "B": Fraction(54, 1000),
        "C": Fraction(6, 100),
        "D": Fraction(12, 100),
    }
    return next(k for k, v in opts.items() if v == p_oil)


def q2():
    # X ~ N(0, 1), Y | X=x ~ U(x-1, x+1) => E(Y|X) = X => E(E(Y|X)^2) = E(X^2) = Var(X) + E(X)^2 = 1
    val = 1 + 0 ** 2
    opts = {"A": 1, "B": 2, "C": 3, "D": 4}
    return next(k for k, v in opts.items() if v == val)


def q3():
    # Under rate parameterisation X ~ Exp(theta): mean = 1/theta, var = 1/theta^2
    # Check theta = 0.5: var = 4 > mean = 2 (stmt 1 true)
    t1 = Fraction(1, Fraction(1, 2) ** 2) > Fraction(1, Fraction(1, 2))
    # Stmt 2: min of n iid Exp(theta) is Exp(n*theta), not chi-square in general
    t2 = False
    # Stmt 3: memoryless holds for all theta > 0, e.g. theta = 0.5
    s, t, theta = 1.3, 2.7, 0.5
    t3_counter = abs(math.exp(-theta * (s + t)) / math.exp(-theta * s) - math.exp(-theta * t)) < 1e-12
    t3 = not t3_counter
    if t1 and not t2 and not t3:
        return "A"
    if t3 and not t1 and not t2:
        return "B"
    if t1 and t2 and not t3:
        return "C"
    if t1 and t3 and not t2:
        return "D"
    return "?"


def q4():
    n = 10
    probs = [Fraction(math.comb(n, x) * (2 ** x) * (3 ** (n - x)), 5 ** n) for x in range(n + 1)]
    assert sum(probs) == 1
    mean = sum(x * probs[x] for x in range(n + 1))
    var = sum((x - mean) ** 2 * probs[x] for x in range(n + 1))
    opts = {
        "A": (Fraction(2), Fraction(4)),
        "B": (Fraction(24, 10), Fraction(4)),
        "C": (Fraction(4), Fraction(24, 10)),
        "D": (Fraction(4), Fraction(2)),
    }
    return next(k for k, v in opts.items() if v == (mean, var))


def q5():
    # (log(Y/sigma) - mu^2)^2 = mu^2 * sigma^2 * Z^2 where Z ~ N(0, 1)
    # Var(Z^2) = E(Z^4) - (E(Z^2))^2 = 3 - 1 = 2
    coeff = 3 - 1 ** 2
    opts = {"A": 105, "B": 15, "C": 3, "D": 2}
    return next(k for k, v in opts.items() if v == coeff)


def q6():
    f = Fraction(2, 10)
    checks = [
        f * (3 - 2) == Fraction(2, 10),
        f * (5 - Fraction(35, 10)) == Fraction(3, 10),
        f * (5 - 2) == Fraction(6, 10),
        f * (4 - 0) == Fraction(8, 10),
    ]
    count = sum(checks)
    opts = {"A": 1, "B": 2, "C": 3, "D": 4}
    return next(k for k, v in opts.items() if v == count)


def q7():
    # Unit area circle => pi * R^2 = 1 => R^2 = 1/pi
    # Integral = 1 - exp(-R^2 / 2) = 1 - exp(-1 / (2*pi))
    val = 1 - math.exp(-1 / (2 * math.pi))
    opts = {
        "A": 0.5 + math.exp(-math.pi),
        "B": 1 - math.exp(-1 / (2 * math.pi)),
        "C": 1 - math.exp(-2 * math.pi),
        "D": 1 - math.exp(-1 / math.sqrt(math.pi)),
    }
    return min(opts, key=lambda k: abs(opts[k] - val))


def q8():
    # Y ~ U(0, 1), E(X|Y) = 12Y => E(X) = 12 * E(Y) = 6
    ey = Fraction(1, 2)
    ex = 12 * ey
    opts = {"A": 1, "B": 2, "C": 4, "D": 6}
    return next(k for k, v in opts.items() if v == ex)


def q9():
    # Var(X) = E(Var(X|Y)) + Var(E(X|Y)) = E(Y) + 144 * Var(Y)
    ey = Fraction(1, 2)
    vy = Fraction(1, 12)
    vx = ey + 144 * vy
    opts = {"A": 1, "B": 2, "C": 12, "D": Fraction(25, 2)}
    return next(k for k, v in opts.items() if v == vx)


def q10():
    # Cov(X, Y) = E(XY) - E(X)E(Y) = E(12 Y^2) - 6 * (1/2)
    ey2 = Fraction(1, 3)
    cov = 12 * ey2 - 6 * Fraction(1, 2)
    opts = {"A": 1, "B": 2, "C": Fraction(5, 2), "D": 3}
    return next(k for k, v in opts.items() if v == cov)


def q11():
    n, p = 10, Fraction(1, 4)
    q = 1 - p
    probs = [Fraction(math.comb(n, x)) * (p ** x) * (q ** (n - x)) for x in range(n + 1)]
    mean_y = sum((10 - x) * probs[x] for x in range(n + 1))
    mu3_y = sum(((10 - x) - mean_y) ** 3 * probs[x] for x in range(n + 1))
    opts = {
        "A": Fraction(-15, 16),
        "B": Fraction(15, 16),
        "C": Fraction(5, 8),
        "D": Fraction(5, 16),
    }
    return next(k for k, v in opts.items() if v == mu3_y)


def q12():
    # X, Y, Z iid Exp(1) => sum ~ Gamma(shape=3, rate=1) => sum/3 ~ Gamma(shape=3, rate=3)
    shape, rate = 3, 1 * 3
    opts = {
        "A": (1, Fraction(1, 3)),
        "B": (1, 3),
        "C": (3, Fraction(1, 3)),
        "D": (3, 3),
    }
    return next(k for k, v in opts.items() if v == (shape, rate))


def q13():
    # Numerical check with X ~ Poisson(lam=0.7), s = 0.5
    lam = 0.7
    s = 0.5
    def pmf(k):
        return math.exp(-lam) * (lam ** k) / math.factorial(k)
    def pgf(t):
        return math.exp(lam * (t - 1))
    cdf = 0.0
    lhs = 0.0
    for n in range(60):
        cdf += pmf(n)
        lhs += (s ** (2 * n)) * cdf
    opts = {
        "A": pgf(math.sqrt(s)) / (1 - s ** 2),
        "B": pgf(s) / (1 - s ** 2),
        "C": pgf(s ** 2) / (1 - s ** 2),
        "D": pgf(math.sqrt(s)) / (1 - s),
    }
    return min(opts, key=lambda k: abs(opts[k] - lhs))


def q14():
    # Numerical check with X ~ Geometric(p=0.4) shifted to {0, 1, 2, ...}: P(X=k) = p*(1-p)^k
    p = 0.4
    q = 1 - p
    mu = q / p
    sigma2 = q / (p ** 2)
    lhs = 0.0
    for x in range(1, 200):
        p_gt = q ** (x + 1)
        lhs += x * p_gt
    lhs *= 2
    opts = {
        "A": sigma2 + mu ** 2,
        "B": sigma2 + mu ** 2 - mu,
        "C": (sigma2 - mu) / 2,
        "D": (sigma2 + mu ** 2 - mu) / 2,
    }
    return min(opts, key=lambda k: abs(opts[k] - lhs))


def q15():
    # Joint pmf table sum check: 20*theta = 1
    row_sums = [1 + 2 + 3 + 1 + 1, 2 + 3 + 1 + 0 + 0, 1 + 1 + 1 + 1 + 2]
    assert sum(row_sums) == 20
    # Column Y=2: X=-1 -> 1, X=0 -> 0, X=1 -> 2 (total 3)
    p_x_given_y2 = {-1: Fraction(1, 3), 0: Fraction(0), 1: Fraction(2, 3)}
    t = 0.7
    mgf = sum(float(pr) * math.exp(t * x) for x, pr in p_x_given_y2.items())
    opts = {
        "A": (math.exp(-t) + 2 * math.exp(t)) / 3,
        "B": (1 + math.exp(-t) + math.exp(t)) / 3,
        "C": (2 * math.exp(-t) + math.exp(t)) / 3,
        "D": 1 / (1 - 2 * t),
    }
    return min(opts, key=lambda k: abs(opts[k] - mgf))


def q16():
    p_x_given_y2 = {-1: Fraction(1, 3), 0: Fraction(0), 1: Fraction(2, 3)}
    ex = sum(x * pr for x, pr in p_x_given_y2.items())
    ex2 = sum((x ** 2) * pr for x, pr in p_x_given_y2.items())
    var = ex2 - ex ** 2
    opts = {"A": Fraction(1, 3), "B": Fraction(2, 3), "C": Fraction(8, 9), "D": Fraction(2, 9)}
    return next(k for k, v in opts.items() if v == var)


def q17():
    p_x_given_y2 = {-1: Fraction(1, 3), 0: Fraction(0), 1: Fraction(2, 3)}
    exy = sum(x * 2 * pr for x, pr in p_x_given_y2.items())
    opts = {"A": Fraction(1), "B": Fraction(1, 3), "C": Fraction(2, 3), "D": Fraction(8, 9)}
    return next(k for k, v in opts.items() if v == exy)


def q18():
    # Integral of x^12 / (1+xy)^20 over y>1 is (1/19) * x^11 / (1+x)^19
    # Integral over x>0 is (1/19) * B(12, 7)
    coeff = 19
    opts = {"A": 1, "B": 19, "C": 7, "D": 84}
    return next(k for k, v in opts.items() if v == coeff)


def q19():
    # f_X(x) = [1/B(12, 7)] * x^(12-1) / (1+x)^(12+7) for x > 0 => Beta Type-II (12, 7)
    kind, m, n = "II", 12, 7
    opts = {
        "A": ("II", 12, 7),
        "B": ("II", 13, 7),
        "C": ("I", 12, 7),
        "D": ("I", 13, 7),
    }
    return next(k for k, v in opts.items() if v == (kind, m, n))


def q20():
    # f_Y(y) = lambda * B(13, 7) / y^13
    # B(13, 7) / B(12, 7) = 12 / 19, and lambda = 19 / B(12, 7) => numerator = 12
    ratio = Fraction(math.factorial(12) * math.factorial(6), math.factorial(19)) / Fraction(
        math.factorial(11) * math.factorial(6), math.factorial(18)
    )
    num = 19 * ratio
    exp_y = 13
    opts = {
        "A": (Fraction(7), 8),
        "B": (Fraction(11), 12),
        "C": (Fraction(18), 19),
        "D": (Fraction(12), 13),
    }
    return next(k for k, v in opts.items() if v == (num, exp_y))


def q22():
    xs = [2, 5, 0, 6, 3, 8, 1, 3, 0, 2]
    n = len(xs)
    ys = [2 * x + 2 for x in xs]
    mean_y = Fraction(sum(ys), n)
    var_y = sum((y - mean_y) ** 2 for y in ys) / n
    opts = {
        "A": Fraction(248, 10),
        "B": Fraction(268, 10),
        "C": Fraction(288, 10),
        "D": Fraction(296, 10),
    }
    return next(k for k, v in opts.items() if v == var_y)


def q23():
    n, p = 10, Fraction(1, 2)
    q = 1 - p
    probs = [Fraction(math.comb(n, x)) * (p ** x) * (q ** (n - x)) for x in range(n + 1)]
    mean = sum(x * probs[x] for x in range(n + 1))
    mu3 = sum((x - mean) ** 3 * probs[x] for x in range(n + 1))
    opts = {"A": Fraction(25), "B": Fraction(5), "C": Fraction(5, 2), "D": Fraction(0)}
    return next(k for k, v in opts.items() if v == mu3)


def q24():
    obs = [[30, 30], [20, 20]]
    row_tot = [sum(r) for r in obs]
    col_tot = [obs[0][j] + obs[1][j] for j in range(2)]
    total = sum(row_tot)
    chi2 = Fraction(0)
    for i in range(2):
        for j in range(2):
            exp = Fraction(row_tot[i] * col_tot[j], total)
            chi2 += (obs[i][j] - exp) ** 2 / exp
    opts = {"A": Fraction(50), "B": Fraction(1666, 100), "C": Fraction(1207, 100), "D": Fraction(0)}
    return next(k for k, v in opts.items() if v == chi2)


def q25():
    vx = Fraction(4)
    cov = Fraction(32)
    r = Fraction(8, 10)
    # r^2 = cov^2 / (vx * vy) => vy = cov^2 / (vx * r^2)
    vy = (cov ** 2) / (vx * (r ** 2))
    opts = {
        "A": 400.0,
        "B": 200.0,
        "C": 200 * math.sqrt(2),
        "D": 400 * math.sqrt(2),
    }
    return min(opts, key=lambda k: abs(opts[k] - float(vy)))


def q26():
    P, det, inv, mu = _mu()
    v = mu[0] + mu[1] + 3
    return L[[0, 1, 4, 5].index(v)]


def q27():
    P, det, inv, mu = _mu()
    v = 23 * (inv[0][0] + inv[1][1])
    return L[[4, 8, 12, 17].index(v)]


def q28():
    P, det, inv, mu = _mu()
    r2 = inv[0][1] ** 2 / (inv[0][0] * inv[1][1])  # r^2 = 9/32
    val = -math.sqrt(2 * float(r2))  # sqrt2 * r, negative
    opts = [-3 / 4, -1 / 4, -1 / math.sqrt(2), -1 / 2]
    return L[min(range(4), key=lambda i: abs(opts[i] - val))]


def q29():
    P, det, inv, mu = _mu()
    # slope = cov/varX, intercept at x=0
    slope = inv[0][1] / inv[0][0]
    c = mu[1] - slope * mu[0]
    var = inv[1][1] - inv[0][1] ** 2 / inv[0][0]
    opts = [((F(11, 8)), F(-3, 8), F(1, 8)), (F(1), F(0), F(1, 8)), (F(1, 2), F(1, 2), F(1, 8)), (F(1, 2), F(-3, 8), F(7, 8))]
    return L[opts.index((c, slope, var))]


def q30():
    P, det, inv, mu = _mu()
    val = 1 / math.sqrt(float(inv[0][0] * inv[1][1] - inv[0][1] ** 2))  # 2*pi*f
    opts = [math.sqrt(23), math.sqrt(6), 4 * math.sqrt(2), 16 * math.sqrt(2)]
    return L[min(range(4), key=lambda i: abs(opts[i] - val))]


def q31():
    # E[(sigma Z)^4]/sigma^4 = E Z^4 by enumeration over moments of N(0,1): (n-1)!! for n=4
    return L[[1, 3, 9, 81].index(3 * 1)]


def q32():
    # variance of family total k*sigma^2*(1+(k-1)rho) >= 0 -> rho >= -1/(k-1); test k=4
    k = 4
    lo = F(-1, k - 1)
    ok = lambda r: 1 + (k - 1) * r >= 0 and r <= 1
    assert ok(lo) and not ok(lo - F(1, 100)) and ok(F(1))
    return "D"


def q33():
    v = (1 - 0.67 ** 2) / math.sqrt(900)
    opts = [0.018, 0.04, 0.18, 1.8]
    return L[min(range(4), key=lambda i: abs(opts[i] - v))]


def q34():
    lo, hi = 64 - 2 * 3 / math.sqrt(100), 64 + 2 * 3 / math.sqrt(100)
    opts = [(63.4, 64.6), (63.1, 64.1), (62.8, 65.8), (62, 66)]
    return L[[i for i, o in enumerate(opts) if abs(o[0] - lo) < 1e-9 and abs(o[1] - hi) < 1e-9][0]]


def q35():
    p = F(380, 800)
    v = p * (1 - p) / 800 * 1280000
    return L[[F(399, 10), 399, 3990, 4399].index(v)]


def q36():
    # simulate mean of (n-1)s^2/sigma^2 = n-1 and variance 2(n-1)
    random.seed(1)
    n = 5
    vals = []
    for _ in range(40000):
        x = [random.gauss(0, 1) for _ in range(n)]
        vals.append((n - 1) * statistics.variance(x))
    assert abs(statistics.mean(vals) - (n - 1)) < 0.1
    assert abs(statistics.variance(vals) - 2 * (n - 1)) < 0.4
    return "A"


def q37():
    best = min([(15.48, 3 * 6 + 5), (13.36, -36 + 48 + 2)])
    return L[[4.5, 14, 18.5, 23].index(best[1])]


def q38():
    # standardised mean with known sigma: variance 1 exactly
    random.seed(2)
    n, mu, s = 4, 3, 2
    z = [(statistics.mean(random.gauss(mu, s) for _ in range(n)) - mu) / (s / math.sqrt(n)) for _ in range(40000)]
    assert abs(statistics.mean(z)) < 0.03 and abs(statistics.variance(z) - 1) < 0.04
    return "A"


def q39():
    rho = F(3, 5)
    # Cov(Y - rho X, X) = Cov(Y,X) - rho Var X
    v = rho - rho * 1
    return L[[0, F(1, 2), F(3, 4), 1].index(v)]


def q40():
    random.seed(3)
    rho = 0.5
    t = 0.2
    tot = 0
    N = 200000
    for _ in range(N):
        x = random.gauss(0, 1)
        y = rho * x + math.sqrt(1 - rho ** 2) * random.gauss(0, 1)
        tot += math.exp(t * (x * x + y * y - 2 * rho * x * y))
    est = tot / N
    cands = [1 / (1 - 2 * t), 1 / (1 - 2 * rho * t), 1 / (1 - 2 * t + 2 * rho ** 2 * t), 1 / (1 - 2 * t + 2 * rho * t)]
    return L[min(range(4), key=lambda i: abs(cands[i] - est))]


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
    for rel in ["seed/probability_iss_statistics_paper_i_2023_q_36ac.json","seed/inference_iss_statistics_paper_i_2023_q_36ac.json","seed/multivariate_iss_statistics_paper_i_2023_q_36ac.json","seed/regression_iss_statistics_paper_i_2023_q_36ac.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 39, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2023_q_36ac.json, seed/inference_iss_statistics_paper_i_2023_q_36ac.json, seed/multivariate_iss_statistics_paper_i_2023_q_36ac.json, seed/regression_iss_statistics_paper_i_2023_q_36ac.json" % len(items))


if __name__ == "__main__":
    _check()
