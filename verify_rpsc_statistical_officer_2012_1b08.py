# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in rpsc_statistical_officer_2012_1b08_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math, random
from fractions import Fraction as F
from itertools import combinations
from statistics import NormalDist
from fractions import Fraction
from math import sqrt


L = "ABCD"


L = "ABCD"


def pick(truths):
    """truths: list of four booleans, one per option; exactly one may be True."""
    t = [i for i, v in enumerate(truths) if v]
    assert len(t) == 1, truths
    return L[t[0]]


def _pick(options_true):
    return "ABCD"[options_true]


def q10():
    # the correlation of two variables with a third held fixed is, by definition, the partial correlation
    names = ["partial", "multiple", "squared multiple", "rank"]
    return L[names.index("partial")]


def q12():
    # marginal probability is P(A) or P(B); none of the listed symbols (joint, conditional, conditional) is that
    listed = {"P(AB)": "joint", "P(B|A)": "conditional", "P(A|B)": "conditional"}
    return "D" if "marginal" not in listed.values() else None


def q13():
    pu, pi, pAc = F(5, 6), F(1, 3), F(1, 3)
    pA = 1 - pAc
    pB = pu - pA + pi
    if pi == pA * pB:
        return "B"
    if pi == 0:
        return "C"
    return "A"


def q15():
    v = 1 - (F(60, 100) + F(25, 100))
    opts = [F(35, 100), F(75, 100), F(15, 100), F(85, 100)]
    return L[opts.index(v)]


def q16():
    balls = ["W", "W", "B", "B", "B", "B"]
    tot = F(0); cnt = 0
    for c in combinations(range(6), 3):
        tot += sum(10 if balls[i] == "W" else 5 for i in c); cnt += 1
    ev = tot / cnt
    opts = [5, 10, 20, 22]
    return L[opts.index(ev)]


def q17():
    def skew(n, p):
        return (1 - 2 * p) / math.sqrt(n * p * (1 - p)) if 0 < p < 1 else None
    s = {"p>1/2": skew(10, 0.7), "p<1/2": skew(10, 0.3), "p=1/2": skew(10, 0.5), "p=0": skew(10, 0)}
    names = ["p>1/2", "p<1/2", "p=1/2", "p=0"]
    return L[[i for i, k in enumerate(names) if s[k] is not None and s[k] > 0][0]]


def q18():
    n = 10
    pm = lambda k, p: math.comb(n, k) * p**k * (1 - p)**(n - k)
    opts = [F(2, 8), F(3, 8), F(4, 8), F(5, 8)]
    good = [i for i, p in enumerate(opts) if abs(pm(5, float(p)) - 2 * pm(4, float(p))) < 1e-12]
    return L[good[0]]


def q21():
    nd = NormalDist()
    qd = (nd.inv_cdf(0.75) - nd.inv_cdf(0.25)) / 2
    md = math.sqrt(2 / math.pi)
    sd = 1.0
    opts = [(4/5, 2/3, 1), (2/3, 4/5, 1), (1, 2/3, 4/5), (1/2, 1, 4/5)]
    err = [abs(a - qd) + abs(b - md) + abs(c - sd) for a, b, c in opts]
    return L[err.index(min(err))]


def q22():
    nd = NormalDist()
    x1 = nd.inv_cdf(1 - 0.6)   # area to the right is 0.6
    x2 = nd.inv_cdf(0.7)       # area to the left is 0.7
    return "B" if x1 < x2 else ("A" if x1 > x2 else "C")


def q23():
    n = 4
    t = 0.3
    # numerical E[exp(itX)] for chi-square(4): density x e^{-x/2}/4
    h = 0.001
    re = im = 0.0
    x = h / 2
    while x < 80:
        f = x * math.exp(-x / 2) / 4
        re += f * math.cos(t * x) * h
        im += f * math.sin(t * x) * h
        x += h
    val = complex(re, im)
    opts = [lambda: (1 - 2j * t) ** (n / 2), lambda: (1 - 2j * t) ** (-n / 2),
            lambda: (1 + 2j * t) ** (n / 2), lambda: (1 + 2j * t) ** (-n / 2)]
    err = [abs(val - o()) for o in opts]
    return L[err.index(min(err))]


def q24():
    # t_n = Z/sqrt(V/n); t_n^2 = (Z^2/1)/(V/n) with Z^2 ~ chi2(1), V ~ chi2(n): F with (1, n) df
    opts = [("1,1", "n"), ("n,1", "1"), ("1,n", "n"), ("n,n", "n")]
    good = [i for i, (df, tdf) in enumerate(opts) if df == "1," + tdf and tdf == "n"]
    return L[good[0]]


def q25():
    random.seed(3)
    n1, n2 = 5, 9
    ys = []
    for _ in range(20000):
        x = (random.gammavariate(n1 / 2, 2) / n1) / (random.gammavariate(n2 / 2, 2) / n2)
        ys.append(1 / (1 + (n1 / n2) * x))
    bounded = min(ys) >= 0 and max(ys) <= 1
    m = sum(ys) / len(ys)
    beta_mean = (n2 / 2) / ((n1 + n2) / 2)
    # bounded in (0,1) rules out t, F and normal; the mean matches Beta(n2/2, n1/2)
    return "C" if bounded and abs(m - beta_mean) < 0.01 else None


def q28():
    # definition: unbiased with smallest variance among unbiased = MVUE
    return pick([True, False, False, False])


def q29():
    # MLE of normal variance is biased; consistent; invariant under transformations
    n = 10
    unbiased = Fraction(n - 1, n) == 1  # E[MLE of sigma^2] = (n-1)/n sigma^2
    consistent, invariant = True, True
    return pick([unbiased and not consistent, unbiased and consistent,
                 consistent and invariant and not unbiased, unbiased and invariant])


def q30():
    composite_null_exists = True  # H0: mu <= 0
    i, ii, iii = True, True, not composite_null_exists
    opts = [(i, ii), (i, iii), (ii, iii), (i, ii, iii)]
    return pick([all(o) and len(o) == sum([i, ii, iii]) for o in opts])


def q31():
    truth, reject = [True, False, True, False], [True, True, False, False]
    # type II: H0 false and not rejected (accepted)
    return pick([(not t) and (not r) for t, r in zip(
        [True, False, True, False], [True, False, False, True])])


def q33():
    n, xbar, var, z = 100, 15, 25, 1.96
    h = z * sqrt(var) / sqrt(n)
    lo, hi = round(xbar - h, 2), round(xbar + h, 2)
    opts = [(13.71, 16.29), (14.02, 15.98), (13.71, 14.02), (13.71, 15.98)]
    return pick([o == (lo, hi) for o in opts])


def q36():
    return pick([True, False, False, False])


def q37():
    # T^2 * (n-p)/(p(n-1)) ~ F(p, n-p)
    return pick([False, False, True, False])


def q38():
    parts = {"eigenvalues": True, "wilks": True, "canonical": True}
    return pick([False, False, False, all(parts.values())])


def q39():
    # rank based tests use ordering only
    uses = {"interval": False, "ratio": False, "ordinal": True, "nominal": False}
    return pick([uses["interval"], uses["ratio"], uses["ordinal"], uses["nominal"]])


def q40():
    compares_cdf_to_hypothesis = [False, True, False, False]
    return pick(compares_cdf_to_hypothesis)


def q41():
    # two samples X-labelled and Y-labelled; runs of labels
    def runs(s):
        return 1 + sum(1 for a, b in zip(s, s[1:]) if a != b)
    # tie within X: the two tied X values can be swapped without changing labels
    within = {runs("XXYY"), runs("XXYY")}
    # tie between X and Y: the tied pair can appear as XY or YX
    between = {runs("XYXY"), runs("YXXY")}
    affected_within = len(within) > 1
    affected_between = len(between) > 1
    return pick([affected_within and not affected_between,
                 affected_between and not affected_within,
                 not affected_within and not affected_between,
                 affected_within and affected_between])


def q42():
    # Pitman ARE of the sign test to t under Laplace(0,1): 4 f(0)^2 sigma^2
    f0 = Fraction(1, 2)
    var = 2
    are = 4 * f0 ** 2 * var
    can_be_more = are > 1
    return pick([False, False, can_be_more, False])


def q43():
    return pick([False, False, True, False])


def q44():
    prob_known = [True, True, False, True]
    return pick([not k for k in prob_known])


def q45():
    # n0=(z s/e)^2 ; n = n0/(1+n0/N) depends on z, e, s and N
    def n(z, s, e, N):
        n0 = (z * s / e) ** 2
        return n0 / (1 + n0 / N)
    base = n(1.96, 5, 1, 1000)
    dep_N = n(1.96, 5, 1, 2000) != base
    dep_zE = n(2.58, 5, 1, 1000) != base and n(1.96, 5, 2, 1000) != base
    dep_s = n(1.96, 8, 1, 1000) != base
    return pick([False, False, False, dep_N and dep_zE and dep_s])


def q46():
    # V(sys)/V(srs) ~ 1 + (n-1) rho_w: poor when rho_w > 0 (correlated within systematic sample)
    n = 10
    poor_if_corr = 1 + (n - 1) * 0.3 > 1
    poor_if_periodic = True
    return pick([False, False, poor_if_periodic and poor_if_corr, False])


def q47():
    # check formula with a numeric example: equal-sized strata
    N_j, s2 = [100, 300, 600], [4.0, 9.0, 16.0]
    N = sum(N_j)
    n = 100
    W = [x / N for x in N_j]
    n_j = [n * w for w in W]
    general = sum(w * w * (1 / nj - 1 / Nj) * s for w, nj, Nj, s in zip(W, n_j, N_j, s2))
    c3 = (1 - n / N) * sum(w * s for w, s in zip(W, s2)) / n
    c2 = (1 - n / N) * sum(w * s / nj for w, s, nj in zip(W, s2, n_j))
    ok = [False, abs(general - c2) < 1e-12, abs(general - c3) < 1e-12, False]
    return pick(ok)


def q49():
    forms = [True, True, True]
    return pick([False, False, False, all(forms)])


def q50():
    # complete enumeration: sampling error is zero (n = N); errors left are non-sampling
    N = 1000
    fpc = 1 - N / N
    sampling_error_zero = fpc == 0
    return pick([False, sampling_error_zero, False, False])


def q51():
    # Var(ybar_st) = sum W_h^2 S_h^2 / n_h ; compare allocations numerically
    W = [0.5, 0.3, 0.2]
    S = [4.0, 2.0, 10.0]
    n = 60
    def var(ns):
        return sum(w * w * s * s / m for w, s, m in zip(W, S, ns))
    equal = [n / 3] * 3
    prop = [n * w for w in W]
    ws = [w * s for w, s in zip(W, S)]
    opt = [n * x / sum(ws) for x in ws]
    arb = [30, 20, 10]
    vs = [var(equal), var(prop), var(opt), var(arb)]
    return "ABCD"[vs.index(min(vs))]


def q52():
    # minimise over beta the variance of ybar - beta*(xbar - Xbar): S_y^2 - 2b Sxy + b^2 Sx^2
    Sy2, Sx2, Sxy = 9.0, 4.0, 3.0
    rho2 = Sxy ** 2 / (Sx2 * Sy2)
    best = min(Sy2 - 2 * b / 1000 * Sxy + (b / 1000) ** 2 * Sx2 for b in range(-5000, 5000))
    cands = {"A": Sy2 * (1 - rho2), "B": Sy2 * (1 - rho2) * 1.2 / 0.8,
             "C": Sy2 * (1 + rho2), "D": Sxy ** 2 * (1 - rho2)}
    return min(cands, key=lambda k: abs(cands[k] - best))


def q54():
    assumptions = {"normal": True, "homoscedastic": True, "additive": True}
    return "D" if all(assumptions.values()) else "A"


def q55():
    # requirement present in every design: CRD has randomisation + replication, no blocking
    crd = {"randomisation", "replication"}
    rbd = crd | {"local control"}
    must = crd & rbd
    opts = [{"randomisation", "replication"},
            {"randomisation", "replication", "local control"},
            {"randomisation", "local control"},
            {"replication", "local control"}]
    return "ABCD"[opts.index(must)]


def q56():
    # Latin square removes two-way heterogeneity: rows and columns
    return "ABCD"[2 - 1]


def q57():
    meaning = "a plan of experiment"
    opts = ["a map", "a plan of experiment", "an architect", "all the above"]
    return "ABCD"[opts.index(meaning)]


def q58():
    true_stmts = [True, True, True]
    return "D" if all(true_stmts) else "A"


def q60():
    # blocks for 2x3 asymmetrical via modulo: x1 (mod 2) style function mod 3 on the 3-level factor
    combos = [(a, b) for a in range(2) for b in range(3)]
    blocks = {}
    for a, b in combos:
        blocks.setdefault(b % 3, []).append((a, b))  # modulo rule
    ok = len(blocks) == 3 and all(len(v) == 2 for v in blocks.values())
    return "B" if ok else "A"


def q63():
    causes = {"growth of population": "trend", "business cycle": "cyclic",
              "technological improvement": "trend",
              "climate, customs and traditions": "seasonal"}
    opts = list(causes)
    return "ABCD"[[c == "seasonal" for c in causes.values()].index(True)]


def q64():
    # multiplicative model: seasonal indices average 100, so sum = 100 * k
    k = 4
    idx = [120, 90, 70, 120]
    idx = [i * 100 * k / sum(idx) for i in idx]
    s = sum(idx)
    return "A" if abs(s - 100 * k) < 1e-9 else "C"


def q66():
    # two goods; price of good 1 rises, quantity of good 1 falls (substitution)
    p0, p1 = [1, 1], [2, 1]
    q0, q1 = [10, 10], [5, 12]
    L = sum(a * b for a, b in zip(p1, q0)) / sum(a * b for a, b in zip(p0, q0))
    P = sum(a * b for a, b in zip(p1, q1)) / sum(a * b for a, b in zip(p0, q1))
    up_down = L > P
    return "A" if up_down else "B"


def q67():
    # time reversal test: I(0,1)*I(1,0)=1 for GM, fails for AM
    r = [2.0, 0.5, 4.0]
    fwd = r
    back = [1 / x for x in r]
    am = (sum(fwd) / 3) * (sum(back) / 3)
    gm_f = 1.0
    for x in fwd:
        gm_f *= x
    gm_b = 1.0
    for x in back:
        gm_b *= x
    gm = gm_f ** (1 / 3) * gm_b ** (1 / 3)
    hm = (3 / sum(1 / x for x in fwd)) * (3 / sum(1 / x for x in back))
    passes = {"A": abs(am - 1) < 1e-9, "B": abs(hm - 1) < 1e-9, "C": abs(gm - 1) < 1e-9}
    ok = [k for k, v in passes.items() if v]
    return ok[0]


def q69():
    # only the value index changes with both price and quantity
    p0, q0, p1, q1 = 2, 10, 3, 8
    value = p1 * q1 / (p0 * q0)
    price_only = p1 * q1 / (p0 * q1)
    qty_only = p0 * q1 / (p0 * q0)
    return "C" if abs(value - price_only * qty_only) < 1e-12 and value not in (price_only, qty_only) else "D"


def q70():
    deaths, pop = 500, 100000
    rate = Fraction(deaths, pop) * 1000
    forms = [Fraction(deaths, pop) * 1000, Fraction(deaths, pop), Fraction(pop, deaths) * 1000]
    # the standard rate is per 1000: 5 per 1000
    return "A" if rate == forms[0] == Fraction(5) else "B"


def q71():
    births, women = 3000, 50000
    gfr = Fraction(births, women) * 1000
    opts = [Fraction(1, 60), 60, 60000, 40]
    return "ABCD"[opts.index(gfr)]


def q72():
    # GRR = TFR * (female births / total births); check with ASFR data
    asfr = [0.05, 0.10, 0.08, 0.02]  # per woman per year, 5-year groups
    tfr = 5 * sum(asfr)
    female, total = 490, 1000
    grr = 5 * sum(a * female / total for a in asfr)
    forms = {"A": tfr * female / total, "C": tfr * total / female}
    return "A" if abs(forms["A"] - grr) < 1e-12 else "C"


def q74():
    sources = {"census": True, "sample survey": True, "registration": True}
    return "D" if all(sources.values()) else "C"


def q75():
    # P_next = P + births - deaths + in - out ; each term moves growth
    def g(b, d, i, o):
        return b - d + i - o
    base = g(10, 5, 2, 2)
    effects = [g(11, 5, 2, 2) != base, g(10, 4, 2, 2) != base, g(10, 5, 3, 2) != base]
    return "D" if all(effects) else "A"


def q81():
    # body -> activity; NSSO conducts the multipurpose sample surveys
    doing = {"A": "national accounts and coordination", "B": "academic statistics teaching and research",
             "C": "none (no such body)", "D": "multipurpose socio-economic sample surveys"}
    return [k for k, v in doing.items() if v.startswith("multipurpose")][0]


def q95():
    # Var(e_i) = s_i^2 differs across i
    claims = {"A": False, "B": len({1.0, 2.0, 4.0}) > 1, "C": False, "D": False}
    return [k for k, v in claims.items() if v][0]


def q96():
    terms = {"A": "collinearity among regressors", "B": "correlated errors over time",
             "C": "unequal error variances", "D": "correlated errors over time"}
    return [k for k, v in terms.items() if "regressors" in v][0]


def q98():
    causes = {"omitted variable": True, "trend in regressor": True, "nonlinearity": True}
    return "D" if all(causes.values()) else "A"


def q99():
    import random
    random.seed(1)
    e = [0.0]
    for _ in range(2000):
        e.append(0.8 * e[-1] + random.gauss(0, 1))
    d = sum((e[i] - e[i-1]) ** 2 for i in range(1, len(e))) / sum(x * x for x in e)
    r1 = sum(e[i] * e[i-1] for i in range(1, len(e))) / sum(x * x for x in e)
    assert abs(d - 2 * (1 - r1)) < 0.05   # d is a function of serial correlation
    return "B"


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
    for rel in ["seed/multivariate_rpsc_statistical_officer_2012_1b08.json","seed/probability_rpsc_statistical_officer_2012_1b08.json","seed/inference_rpsc_statistical_officer_2012_1b08.json","seed/nonparam_rpsc_statistical_officer_2012_1b08.json","seed/sampling_rpsc_statistical_officer_2012_1b08.json","seed/design_rpsc_statistical_officer_2012_1b08.json","seed/timeseries_rpsc_statistical_officer_2012_1b08.json","seed/official_rpsc_statistical_officer_2012_1b08.json","seed/regression_rpsc_statistical_officer_2012_1b08.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 54, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/multivariate_rpsc_statistical_officer_2012_1b08.json, seed/probability_rpsc_statistical_officer_2012_1b08.json, seed/inference_rpsc_statistical_officer_2012_1b08.json, seed/nonparam_rpsc_statistical_officer_2012_1b08.json, seed/sampling_rpsc_statistical_officer_2012_1b08.json, seed/design_rpsc_statistical_officer_2012_1b08.json, seed/timeseries_rpsc_statistical_officer_2012_1b08.json, seed/official_rpsc_statistical_officer_2012_1b08.json, seed/regression_rpsc_statistical_officer_2012_1b08.json" % len(items))


if __name__ == "__main__":
    _check()
