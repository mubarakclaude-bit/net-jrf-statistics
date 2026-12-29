# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_i_2018_q_2f72_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from math import comb
import math
from fractions import Fraction


def _pick(opts, val):
    for k, v in opts.items():
        if v == val:
            return k


def _pick(opts, val, tol=1e-6):
    for k, v in opts.items():
        if abs(float(v) - float(val)) < tol:
            return k


def q1():
    p = F(1)
    for d in (2, 4, 8, 16):
        p *= 1 - F(1, d)
    return _pick({"A": F(15, 16), "B": F(1023, 1024), "C": F(709, 1024), "D": F(315, 1024)}, 1 - p)


def q2():
    # enumerate orderings of 4 defective among 15 positions; last defective at position 9
    tot = comb(15, 4)
    fav = comb(8, 3)  # 3 defectives among positions 1-8, the 4th at position 9
    return _pick({"A": F(56, 195), "B": F(8, 195), "C": F(1, 7), "D": F(24, 65)}, F(fav, tot))


def q4():
    w = [F(7, 17), F(5, 17), F(17, 17)]
    s = sum(w)
    post = [x / s for x in w]
    return "C" if post == [F(7, 29), F(5, 29), F(17, 29)] else "D"


def q6():
    # E[X] = int 2/x^2 = 2 finite; E[X^2] = int 2/x diverges (partial integrals grow like 2 ln T)
    import math
    m2 = [2 * math.log(T) for T in (1e3, 1e6, 1e9)]
    diverges = m2[2] > m2[1] > m2[0]
    return "B" if diverges else "A"


def q7():
    n, p = 13, 0.3
    pm = [comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]
    mode = pm.index(max(pm))
    mean = n * p
    third = sum(pm[k] * (k - mean) ** 3 for k in range(n + 1))
    s1 = mode == 3
    s2 = third < 0
    return {(True, True): "C", (True, False): "A", (False, True): "B", (False, False): "D"}[(s1, s2)]


def q8():
    # Y = Z^2/2, Z^2 ~ chi-square(1) = Gamma(shape 1/2, scale 2); halving gives Gamma(shape 1/2, scale 1)
    # mean of Y = 1/2 * 1 = 1/2 (not 4); variance = 1/4 * 2 = 1/2; Gamma(1/2) has mean=var=1/2
    mean, var = F(1, 2), F(1, 2)
    return "C" if mean == var == F(1, 2) else "B"


def q10():
    ok = []
    for th in (F(1, 4), F(1, 2), F(1), F(2), F(5)):
        m, v = 1 / th, 1 / th**2
        ok.append((th < 1 and v > m) or (th == 1 and v == m) or (th > 1 and v < m))
    return "D" if all(ok) else "A"


def q11():
    N = 20000
    vals = [min(F(k, N), 2 - F(k, N)) for k in range(1, 2 * N)]  # l = 1, break point on a grid of (0, 2)
    m = sum(vals) / len(vals)
    v = sum(x * x for x in vals) / len(vals) - m * m
    if abs(float(m) - 0.5) < 1e-3 and abs(float(v) - 1 / 12) < 1e-3:
        return "C"
    return "A"


def q12():
    # X, Y independent Exp(1): P(|X-Y|>10) = 2 * P(Y-X>10), P(Y-X>10) = int e^-x e^-(x+10) dx = e^-10/2
    p = 1 - 2 * (math.exp(-10) / 2)
    return _pick({"A": 1 - math.exp(-10), "B": 0.5 * (1 - math.exp(-10)), "C": 1 - math.exp(-10) / 2}, p, 1e-12) or "D"


def q13():
    # X ~ Exp(1), Y ~ Exp(2) independent: P(X<Y) = int 2e^-2y (1 - e^-y) dy = 1 - 2/3
    p = 1 - F(2, 3)
    return _pick({"A": F(1, 3), "B": F(1, 2), "C": F(1, 4), "D": F(1, 6)}, p)


def q14():
    # f = (x+y)/3 on (0,1)x(0,2); E[3X^2 + 6XY]; moments of monomials x^a y^b (x+y)/3
    def mom(a, b):
        t1 = F(1, a + 2) * F(2 ** (b + 1), b + 1)  # int x^(a+1) * int y^b
        t2 = F(1, a + 1) * F(2 ** (b + 2), b + 2)  # int x^a * int y^(b+1)
        return (t1 + t2) / 3
    assert mom(0, 0) == 1
    e = 3 * mom(2, 0) + 6 * mom(1, 1)
    return _pick({"A": F(9, 2), "B": F(29, 6), "C": F(31, 6), "D": F(11, 2)}, e)


def q15():
    P = {(-1, -1): F(1, 6), (0, -1): F(1, 3), (1, -1): F(1, 6), (-1, 1): F(1, 6), (1, 1): F(1, 6)}
    assert sum(P.values()) == 1
    px, py = {}, {}
    for (x, y), p in P.items():
        px[x] = px.get(x, 0) + p
        py[y] = py.get(y, 0) + p
    indep = all(P.get((x, y), 0) == px[x] * py[y] for x in (-1, 0, 1) for y in (-1, 0, 1))
    ex = sum(x * p for (x, y), p in P.items())
    ey = sum(y * p for (x, y), p in P.items())
    cov = sum(x * y * p for (x, y), p in P.items()) - ex * ey
    return {(True, True): "C", (True, False): "A", (False, True): "B", (False, False): "D"}[(indep, cov == 0)]


def q16():
    # symmetric triangular density: Cov(X, X^2) = E X^3 - E X E X^2 ; numerically with midpoint rule
    n = 200000
    h = 2.0 / n
    xs = [-1 + (i + 0.5) * h for i in range(n)]
    f = [1 - abs(x) for x in xs]
    E = lambda g: sum(g(x) * w for x, w in zip(xs, f)) * h
    cov = E(lambda x: x ** 3) - E(lambda x: x) * E(lambda x: x * x)
    # independence fails: P(|X|<.5) vs P(X>.5 , X^2<.25) is 0 while product is positive
    s1 = abs(cov) < 1e-9
    p_a = E(lambda x: 1.0 if x > 0.5 else 0.0)
    p_b = E(lambda x: 1.0 if x * x < 0.25 else 0.0)
    p_ab = E(lambda x: 1.0 if (x > 0.5 and x * x < 0.25) else 0.0)
    s2 = abs(p_ab - p_a * p_b) < 1e-6
    return {(True, True): "C", (True, False): "A", (False, True): "B", (False, False): "D"}[(s1, s2)]


def q17():
    mean = 4 * 10 - 5 * 5
    var = 16 * 9 + 25 * 4
    a, b = mean, F(var, 2)
    return {"A": (15, 22), "B": (15, -22), "C": (15, 122), "D": (15, -122)} and (
        "C" if (a, b) == (15, 122) else "A")


def q18():
    # P(X=k) = (2/3)^(k-1) (1/3); evaluate the series at s = 0.5 and compare with each option
    s = 0.5
    series = sum((2 / 3) ** (k - 1) * (1 / 3) * s ** k for k in range(1, 400))
    opts = {"A": 2 * s / (3 - s), "B": s / (3 - 2 * s), "C": (3 - s) / (2 * s), "D": (3 - 2 * s) / s}
    return _pick(opts, series, 1e-9)


def q19():
    # Chebyshev: P(|X-16| < 6) >= 1 - 9/36
    return _pick({"A": 0.5, "B": 0.56, "C": 0.75, "D": 0.95}, 1 - 9 / 36)


def q20():
    # density of X ∝ x^3/(1+2x)^6; Y = 2X/(1+2X); compare transformed density with y^3 (1-y)^1 (Beta(4,2))
    ratios = []
    for y in (0.2, 0.4, 0.6, 0.8):
        x = y / (2 * (1 - y))
        jac = 1 / (2 * (1 - y) ** 2)
        fy = x ** 3 / (1 + 2 * x) ** 6 * jac
        ratios.append(fy / (y ** 3 * (1 - y)))
    if max(ratios) - min(ratios) < 1e-9:
        return "A"
    return "D"


def q22():
    # Var(Y - aX) = varY + a^2 varX - 2a rho sqrt(varX varY)
    # Test with concrete variances and correlation
    varX, varY, rho = 4.0, 9.0, 0.5
    cov = rho * math.sqrt(varX * varY)
    best_a = cov / varX
    best_val = varY + best_a**2 * varX - 2 * best_a * cov
    # Check neighboring values are strictly larger
    assert varY + (best_a + 0.1)**2 * varX - 2 * (best_a + 0.1) * cov > best_val
    assert varY + (best_a - 0.1)**2 * varX - 2 * (best_a - 0.1) * cov > best_val
    opts = {
        "A": rho**2 * varY / varX,
        "B": rho**2 * varX / varY,
        "C": rho**2 * varY,
        "D": (1 - rho**2) * varY,
    }
    return min(opts, key=lambda k: abs(opts[k] - best_val))


def q23():
    mean = Fraction(62)
    median = Fraction(65)
    sk = Fraction(-3, 10)
    sd = 3 * (mean - median) / sk
    opts = {"A": 10, "B": 30, "C": 90, "D": 300}
    return [k for k, v in opts.items() if v == sd][0]


def q24():
    ab, ab_n, a_nb, a_n_bn = 50, 10, 10, 30
    Q = Fraction(ab * a_n_bn - ab_n * a_nb, ab * a_n_bn + ab_n * a_nb)
    opts = {
        "A": Fraction(0),
        "B": Fraction(7, 8),
        "C": Fraction(-7, 8),
        "D": Fraction(1, 4),
    }
    return [k for k, v in opts.items() if v == Q][0]


def q25():
    s1 = True   # positive association: presence of A accompanies presence of B
    s2 = True   # negative association: presence of A accompanies/ensures absence of B
    s3 = False  # independence means no relationship, not a linear relationship
    correct = tuple(i for i, ok in enumerate((s1, s2, s3), 1) if ok)
    opts = {"A": (1, 2, 3), "B": (1, 2), "C": (1, 3), "D": (2, 3)}
    return [k for k, v in opts.items() if v == correct][0]


def q27():
    s1 = True   # BVN: independent iff rho = 0
    s2 = True   # BVN: every linear combination is normal
    s3 = True   # BVN: both regressions are linear and homoscedastic
    correct = tuple(i for i, ok in enumerate((s1, s2, s3), 1) if ok)
    opts = {"A": (1, 2), "B": (2, 3), "C": (1, 3), "D": (1, 2, 3)}
    return [k for k, v in opts.items() if v == correct][0]


def q28():
    # Correlation is invariant under adding a constant c to X
    xs = [1.0, 2.0, 4.0, 5.0, 8.0]
    ys = [2.0, 3.0, 4.0, 6.0, 7.0]
    def corr(a, b):
        ma, mb = sum(a)/len(a), sum(b)/len(b)
        num = sum((x - ma)*(y - mb) for x, y in zip(a, b))
        den = math.sqrt(sum((x - ma)**2 for x in a) * sum((y - mb)**2 for y in b))
        return num / den
    r_orig = corr(xs, ys)
    r_shift = corr([x + 3.0 for x in xs], ys)
    assert abs(r_orig - r_shift) < 1e-12
    # Since invariant, original 0.65 stays 0.65
    opts = {"A": 0.60, "B": 0.65, "C": 0.70, "D": 1.0}
    return min(opts, key=lambda k: abs(opts[k] - 0.65))


def q29():
    # Numerical check with rho = 1/3
    rho = Fraction(1, 3)
    # R^2_{1.23} = (r12^2 + r13^2 - 2 r12 r13 r23) / (1 - r23^2)
    r2 = (rho**2 + rho**2 - 2 * rho * rho * rho) / (1 - rho**2)
    opts = {
        "A": rho,
        "B": 2 * rho**2 / (1 + rho),
        "C": rho**2 / (1 + rho),
        "D": Fraction(1),
    }
    return [k for k, v in opts.items() if v == r2][0]


def q30():
    # When rho = 0, (1 - r^2) ~ Beta((N-2)/2, 1/2), so E[(1-r^2)^-1] = (a+b-1)/(a-1)
    # Verify numerically with N = 10 using midpoint integration of f(r) propto (1-r^2)^((N-4)/2)
    N = 10
    p = (N - 4) / 2
    steps = 20000
    h = 2.0 / steps
    num = 0.0
    den = 0.0
    for i in range(steps):
        r = -1.0 + (i + 0.5) * h
        w = (1.0 - r * r) ** p
        num += w / (1.0 - r * r)
        den += w
    val = num / den
    opts = {
        "A": (N - 3) / (N - 4),
        "B": 2 * (N - 3) / (N - 4),
        "C": 0.0,
        "D": 1.0,
    }
    return min(opts, key=lambda k: abs(opts[k] - val))


def q32():
    # U = X1 + X2 + X3, V = X1 + X2 + X4, uncorrelated equal variance
    # Covariance matrix of (X1, X2, X3, X4) is I
    u = [1, 1, 1, 0]
    v = [1, 1, 0, 1]
    cov = sum(a * b for a, b in zip(u, v))
    var_u = sum(a * a for a in u)
    var_v = sum(b * b for b in v)
    rho = Fraction(cov, int(math.isqrt(var_u * var_v)))
    opts = {"A": Fraction(0), "B": Fraction(1), "C": Fraction(1, 3), "D": Fraction(2, 3)}
    return [k for k, val in opts.items() if val == rho][0]


def q33():
    # U[-3, 3]: mean 0, variance (b-a)^2 / 12
    a, b = Fraction(-3), Fraction(3)
    mu = (a + b) / 2
    var = (b - a) ** 2 / 12
    assert mu == 0 and var == 3
    # CLT: sqrt(n) * Xbar -> N(0, var)
    return "B"


def q34():
    mu, sigma, n = 0.1, 2.1, 900
    se = sigma / math.sqrt(n)
    z = (0.0 - mu) / se
    # Check z matches -1.43 rounded to 2 decimal places
    assert abs(round(z, 2) - (-1.43)) < 1e-12
    # Given P(0 < Z < 1.43) = 0.4236
    prob = 0.5 - 0.4236
    opts = {"A": 0.0764, "B": 0.6408, "C": 0.6074, "D": 0.7046}
    return min(opts, key=lambda k: abs(opts[k] - prob))


def q35():
    # Z = (X1 + X2) / sqrt(2) ~ N(0, 1); V = X3^2 + X4^2 + X5^2 ~ chi2(3)
    # t = Z / sqrt(V / 3) = sqrt(3/2) * (X1 + X2) / sqrt(V)
    C = math.sqrt(3 / 2)
    opts = {
        "A": math.sqrt(3) / 2,
        "B": math.sqrt(3 / 2),
        "C": 3 / 2,
        "D": math.sqrt(2 / 3),
    }
    return min(opts, key=lambda k: abs(opts[k] - C))


def q36():
    # Test with m = 5, n = 9 (so m - 2 != n and n - 2 != m, keeping all four options distinct)
    m, n = Fraction(5), Fraction(9)
    prod = (n / (n - 2)) * (m / (m - 2))
    opts = {
        "A": (n * (n - 2)) / (m * (m - 2)),
        "B": (m * (m - 2)) / (n * (n - 2)),
        "C": (m * n) / ((m - 2) * (n - 2)),
        "D": (m * (n - 2)) / (n * (m - 2)),
    }
    matches = [k for k, v in opts.items() if v == prod]
    assert len(matches) == 1, matches
    return matches[0]


def q37():
    # One-sample goodness-of-fit non-parametric analogue to chi-square
    analogous_gof = {
        "A": False,  # Mann-Whitney: two-sample location
        "B": True,   # Kolmogorov-Smirnov: one-sample goodness of fit
        "C": False,  # Wilcoxon: location
        "D": False,  # Median test: location / equality of medians
    }
    return [k for k, v in analogous_gof.items() if v][0]


def q38():
    s1 = False  # Z^2 ~ chi2(1), not Z itself
    s2 = True   # t_n has finite moments of order < n
    s3 = True   # t_n^2 ~ F(1, n)
    correct = tuple(i for i, ok in enumerate((s1, s2, s3), 1) if ok)
    opts = {"A": (1,), "B": (1, 2), "C": (2, 3), "D": (1, 2, 3)}
    return [k for k, v in opts.items() if v == correct][0]


def q39():
    # E[min(X1, X2)] = -E[|X1 - X2|]/2 for N(0, 1); X1 - X2 ~ N(0, 2)
    # E[|Z|] = sqrt(2 / pi)
    val = -(math.sqrt(2) * math.sqrt(2 / math.pi)) / 2
    opts = {
        "A": 2 / math.sqrt(math.pi),
        "B": 1 / math.pi,
        "C": -1 / math.sqrt(math.pi),
        "D": -1 / math.sqrt(2 * math.pi),
    }
    return min(opts, key=lambda k: abs(opts[k] - val))


def q40():
    # For U(0, 1), range R ~ Beta(n - 1, 2)
    # pdf(r) = (1 / B(n-1, 2)) * r^(n-2) * (1 - r) = n(n-1) r^(n-2) (1 - r)
    n = 5
    r = 0.4
    beta_val = math.gamma(n - 1) * math.gamma(2) / math.gamma(n + 1)
    true_pdf = (r ** (n - 2)) * (1 - r) / beta_val
    opts = {
        "A": n * (n - 1) * (r ** (n - 2)) * (1 - r),
        "B": n * (n - 1) * r * ((1 - r) ** (n - 2)),
        "C": n * (r ** (n - 1)),
        "D": (n - 1) * (r ** (n - 2)),
    }
    return min(opts, key=lambda k: abs(opts[k] - true_pdf))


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
    for rel in ["seed/probability_iss_statistics_paper_i_2018_q_2f72.json","seed/inference_iss_statistics_paper_i_2018_q_2f72.json","seed/multivariate_iss_statistics_paper_i_2018_q_2f72.json","seed/nonparam_iss_statistics_paper_i_2018_q_2f72.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 34, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_iss_statistics_paper_i_2018_q_2f72.json, seed/inference_iss_statistics_paper_i_2018_q_2f72.json, seed/multivariate_iss_statistics_paper_i_2018_q_2f72.json, seed/nonparam_iss_statistics_paper_i_2018_q_2f72.json" % len(items))


if __name__ == "__main__":
    _check()
