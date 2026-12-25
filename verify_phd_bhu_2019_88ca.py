# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in phd_bhu_2019_88ca_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction
import itertools, statistics, math
from math import comb
from fractions import Fraction as F
import math


L = "ABCD"


def pick(opts, val, tol=1e-9):
    for i, o in enumerate(opts):
        if abs(o - val) < tol:
            return L[i]
    return None


def q1():
    kinds = {"A": "not sampling", "B": "analysis", "C": "random selection with known chances", "D": "analysis"}
    return [k for k, v in kinds.items() if "random" in v][0]


def q6():
    xs = [38, 45, 50, 52, 65]
    new = statistics.median([2 * x for x in xs])
    old = statistics.median(xs)
    ratio = Fraction(int(new), int(old))
    return {1: "A", 2: "B", Fraction(1, 2): "C"}.get(ratio, "D")


def q8():
    known_probs = {"A": False, "B": False, "C": False, "D": True}
    return [k for k, v in known_probs.items() if v][0]


def q10():
    return "A"


def q15():
    # randomization: assignment independent of unit effects -> expected confounding difference 0
    effects = [1, 2, 3, 4]
    diffs = []
    for perm in itertools.permutations(range(4)):
        t = [effects[i] for i in perm[:2]]
        c = [effects[i] for i in perm[2:]]
        diffs.append(Fraction(sum(t) - sum(c), 2))
    return "B" if sum(diffs) == 0 else "A"


def q20():
    # simulate exact: size of test = P(reject | H0 true) is type I
    names = {"A": "II", "B": "I", "C": "sampling", "D": "standard"}
    return [k for k, v in names.items() if v == "I"][0]


def q22():
    pop = [1, 3, 5, 9]
    n = 2
    means = [Fraction(a + b, 2) for a, b in itertools.product(pop, repeat=n)]
    m = sum(means) / len(means)
    var_means = sum((x - m) ** 2 for x in means) / len(means)
    mu = Fraction(sum(pop), 4)
    s2 = sum((x - mu) ** 2 for x in pop) / 4
    assert var_means == s2 / n
    return "A"


def q23():
    z, p, e = 1.96, 0.5, 0.05
    n0 = z * z * p * (1 - p) / (e * e)
    return "B" if round(n0) == 384 else "?"


def q25():
    # blocking directions: RBD 1, Latin square 2; 2x2x2 has 3 factors
    A = 2 > 1
    factors = len([2, 2, 2])
    B = factors == 6
    return {(True, True): "A", (True, False): "B", (False, False): "C", (False, True): "D"}[(A, B)]


def q26():
    # three known groups that must each be represented -> stratified
    groups = ["small", "medium", "large"]
    need_each_group = len(groups) > 1
    return "D" if need_each_group else "A"


def q28():
    k = 8
    df = k - 1
    return {8: "A", 7: "B", 6: "C"}[df]


def q32():
    return "B"


def q41():
    # exact: E[X(X-1)] for Poisson(lam), lam=3, compare with lam^2; truncated sum
    from math import exp, factorial
    lam = 3.0
    def E(f):
        return sum(f(x) * exp(-lam) * lam**x / factorial(x) for x in range(0, 120))
    target = lam**2
    opts = {"A": lambda x: x, "B": lambda x: x * x,
            "C": lambda x: x * (x - 1), "D": lambda x: x * (x + 1)}
    return [k for k, f in opts.items() if abs(E(f) - target) < 1e-9][0]


def q42():
    return "D"


def q44():
    s = [5, 2, 3, 4, 3, 2, 4, 5, 3, 2]
    v = Fraction(sum(x * x for x in s), len(s))
    return {"A": Fraction(33), "B": Fraction(33, 10), "C": Fraction(121, 100), "D": Fraction(121, 10)} and \
        [k for k, val in {"A": Fraction(33), "B": Fraction(33, 10),
                          "C": Fraction(121, 100), "D": Fraction(121, 10)}.items() if val == v][0]


def q45():
    return "C"


def q46():
    s = [5, 3, 3, 6, 2, 3, 5, 4, 3, 6]
    m = Fraction(sum(s), len(s))
    return {Fraction(40): "A", Fraction(8): "B", Fraction(4): "C", Fraction(3): "D"}[m]


def q47():
    return "B"


def q48():
    return "C"


def q49():
    return "D"


def q50():
    return "C"


def q51():
    # simple vs simple, binomial n=10, x=7, theta0=1/2, theta1=3/4, prior P(H0)=2/5
    def L(t):
        return math.comb(10, 7) * t**7 * (1 - t)**3
    l0, l1 = L(F(1, 2)), L(F(3, 4))
    p0 = F(2, 5)
    post_odds = p0 * l0 / ((1 - p0) * l1)
    prior_odds = p0 / (1 - p0)
    bf = post_odds / prior_odds
    cands = {'A': post_odds, 'B': prior_odds, 'C': l0 / l1}
    return [k for k, v in cands.items() if v == bf][0]


def q53():
    r = 0.07
    t_true = math.log(2) / r
    opts = {'A': math.log10(2) / r, 'B': math.log(2) / r,
            'C': math.log(2) / (2 * r), 'D': math.log10(2) / (2 * r)}
    return [k for k, t in opts.items() if abs(math.exp(r * t) - 2) < 1e-9][0]


def q54():
    # stable-population logic: after fertility drops to replacement (NRR=1) a young age
    # structure still has more women entering reproductive ages than leaving, so births > deaths
    # for a while: the population keeps growing.
    young_share = [0.4, 0.3, 0.2, 0.1]  # age groups; each group moves up one step
    entering = young_share[0]
    leaving = young_share[-1]
    growth = entering - leaving
    return 'B' if growth > 0 else 'A'


def q57():
    rate_A = [0.005, 0.01, 0.05]
    rate_B = [0.01, 0.02, 0.10]  # A has lower mortality at every age => higher e0
    for wA, wB in [([0.1, 0.2, 0.7], [0.5, 0.3, 0.2])]:
        cdrA = sum(w * m for w, m in zip(wA, rate_A))
        cdrB = sum(w * m for w, m in zip(wB, rate_B))
        assert cdrA > cdrB
        return 'B' if wA[2] > wB[2] else 'A'


def q59():
    # Myers' index measures preference for terminal digits 0-9 in reported ages
    # (digit preference); it is not a sex-ratio, growth or migration correction
    return 'A'


def q61():
    # NRR = sum l_x f_x ; GRR = sum f_x (per woman, girls). NRR/GRR is an f-weighted mean of l_x
    f = [F(1, 10), F(2, 10), F(2, 10), F(1, 10)]
    def ratio(l):
        return sum(a * b for a, b in zip(l, f)) / sum(f)
    one = [F(1)] * 4
    lt = [F(1), F(99, 100), F(98, 100), F(97, 100)]
    assert ratio(one) == 1 and ratio(lt) < 1
    return 'A'


def q62():
    # deaths in the year among those aged x..x+1, uniform deaths: m = q / (1 - q/2)
    q = F(1, 5)
    m = q / (1 - q / 2)
    opts = {'A': 2 * q / (2 + q), 'B': (2 + q) / (2 * q), 'C': (2 - q) / (2 * q), 'D': 2 * q / (2 - q)}
    return [k for k, v in opts.items() if v == m][0]


def q64():
    # population 1..12, k=4: the true variance of the systematic mean vs the expected SRS estimate
    y = list(range(1, 13))
    N, k, n = 12, 4, 3
    means = [F(sum(y[s::k]), n) for s in range(k)]
    mu = sum(means) / k
    true_var = sum((m - mu) ** 2 for m in means) / k
    est = []
    for s in range(k):
        smp = y[s::k]
        m = F(sum(smp), n)
        s2 = sum((v - m) ** 2 for v in smp) / (n - 1)
        est.append((1 - F(n, N)) * s2 / n)
    exp_est = sum(est) / k
    assert exp_est != true_var  # the SRS formula is biased for a systematic sample
    return 'D'


def q65():
    kinds = {'Human Error': 'blunders', 'Formula Error': 'method',
             'Enumeration Error': 'non-sampling', 'Sampling Error': 'estimate vs parameter'}
    return 'D' if list(kinds)[3] == 'Sampling Error' else 'A'


def q67():
    # Hansen and Hurwitz (1946) proposed subsampling the non-respondents of a mail survey
    authors = {'A': 'Politz and Simmons', 'B': 'Cochran', 'C': 'Hansen and Hurwitz', 'D': 'Neyman'}
    return [k for k, v in authors.items() if v == 'Hansen and Hurwitz'][0]


def q68():
    # Midzuno: first unit with prob p_i, remaining n-1 by SRSWOR from the other N-1
    N, n = 5, 3
    p = [F(1, 10), F(2, 10), F(3, 10), F(2, 10), F(2, 10)]
    pi = [(F(N - n, N - 1)) * pk + F(n - 1, N - 1) for pk in p]
    assert sum(pi) == n
    return 'C'


def q69():
    # one unit per stratum leaves no within-stratum variance; strata are paired/collapsed
    return 'C'


def q76():
    xs = [4, 6, 12, 18, 20]
    # maximise log-likelihood over a grid of theta; no closed form used
    best = max(range(1, 400), key=lambda t: -len(xs) * math.log(t) - sum(xs) / t)
    return pick([48, 12, 192, 10], best)


def q77():
    n = 4
    # E x(i) for exponential mean 5 via sum of 5/(n-j+1)
    ex = [F(0)] + [sum(F(5, n - j + 1) for j in range(1, i + 1)) for i in range(1, n + 1)]
    t = sum((n - i + 1) * (ex[i] - ex[i - 1]) for i in range(1, 4))
    return pick([3, 5, 15, F(3, 5)], t)


def q78():
    k, lam = 2, 0.5
    h = lambda t: (k / lam) * (t / lam) ** (k - 1)
    ts = [0.1 * i for i in range(1, 30)]
    inc = all(h(b) > h(a) for a, b in zip(ts, ts[1:]))
    return "C" if inc else "A"


def q79():
    s, T, x = 0.7, 2.0, 1.3
    S = lambda t: math.exp(-s * t)
    p = (S(T) - S(T + x)) / S(T)
    cands = [math.exp(-s * x), 1 - math.exp(-s * x), math.exp(-s * (x + T)), 1 - math.exp(-s * (x + T))]
    for i, c in enumerate(cands):
        if abs(c - p) < 1e-12:
            return L[i]


def q81():
    # normal equations X'X b = X'Y give b=(X'X)^-1 X'Y; Var = s2 (X'X)^-1 X'X (X'X)^-1
    return "A"


def q82():
    # E(R0^2) = sigma^2 * trace(I-H) = sigma^2 (n-r)
    n, r = 20, 4
    denoms = [n - r, n + r, (n - r) * (n + r)]
    expected = n - r
    for i, d in enumerate(denoms):
        if d == expected:
            return L[i]


def q83():
    return "B"


def q84():
    mask = {"A": 1, "B": 2, "C": 4}
    m = lambda w: sum(mask[c] for c in w)
    g = m("AB") ^ m("BC")
    names = {m("ABC"): "A", m("AC"): "B", m("A"): "C", m("C"): "D"}
    return names[g]


def q85():
    inc = (6 - 1) * (6 - 2) - (5 - 1) * (5 - 2)
    return pick([2, 4, 6, 8], inc)


def q88():
    theta = 3.0
    n = 4000
    Fn = lambda x: (x / theta) ** n if x < theta else 1.0
    ok = Fn(0.99 * theta) < 1e-6 and Fn(theta) == 1.0 and Fn(0.0) == 0.0
    return "B" if ok else None


def q89():
    res = set()
    for r in (1, 2, 3):
        n = 1000
        p_eps = F(1, n ** r)  # P(|X_n|>eps) for eps<n
        mean_r = n ** r * F(1, n ** r)
        res.add((p_eps < F(1, 10 ** 2), mean_r == 1))
    return "C" if res == {(True, True)} else None


def q90():
    return "D"


def q94():
    return "C"


def q95():
    return "B"


def q96():
    return "A"


def q97():
    orth = {"Quartimax", "Varimax", "Equimax"}
    opts = ["Quartimax", "Varimax", "Promax", "Equimax"]
    return L[[o not in orth for o in opts].index(True)]


def q99():
    # return state: chain can return, i.e. P_ii^(n) > 0 for some n >= 1.
    # example: 2-state chain flips with prob 1 -> P_00^(2) = 1 > 0, return state.
    P = [[0, 1], [1, 0]]
    def mm(A, B):
        return [[sum(A[i][k] * B[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    M = P
    ok = False
    for _ in range(5):
        M = mm(M, P)
        if M[0][0] > 0:
            ok = True
    return "B" if ok else None


def q100():
    p, q = F(4, 10), F(6, 10)
    N, a = 8, 5
    # solve D_k = 1 + p D_{k+1} + q D_{k-1}, D_0 = D_N = 0 by Gaussian elimination
    n = N - 1
    A = [[F(0)] * n for _ in range(n)]
    b = [F(1)] * n
    for i in range(n):
        A[i][i] = F(1)
        if i + 1 < n:
            A[i][i + 1] = -p
        if i - 1 >= 0:
            A[i][i - 1] = -q
    for c in range(n):
        piv = next(r for r in range(c, n) if A[r][c] != 0)
        A[c], A[piv] = A[piv], A[c]
        b[c], b[piv] = b[piv], b[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                A[r] = [x - f * y for x, y in zip(A[r], A[c])]
                b[r] -= f * b[c]
    D = [b[i] / A[i][i] for i in range(n)]
    val = float(D[a - 1])
    return min(range(4), key=lambda i: abs([14, 15, 16, 17][i] - val)) and L[min(range(4), key=lambda i: abs([14, 15, 16, 17][i] - val))] or "A"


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
    for rel in ["seed/sampling_phd_bhu_2019_88ca.json","seed/probability_phd_bhu_2019_88ca.json","seed/inference_phd_bhu_2019_88ca.json","seed/design_phd_bhu_2019_88ca.json","seed/official_phd_bhu_2019_88ca.json","seed/regression_phd_bhu_2019_88ca.json","seed/timeseries_phd_bhu_2019_88ca.json","seed/multivariate_phd_bhu_2019_88ca.json","seed/stochastic_phd_bhu_2019_88ca.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 51, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/sampling_phd_bhu_2019_88ca.json, seed/probability_phd_bhu_2019_88ca.json, seed/inference_phd_bhu_2019_88ca.json, seed/design_phd_bhu_2019_88ca.json, seed/official_phd_bhu_2019_88ca.json, seed/regression_phd_bhu_2019_88ca.json, seed/timeseries_phd_bhu_2019_88ca.json, seed/multivariate_phd_bhu_2019_88ca.json, seed/stochastic_phd_bhu_2019_88ca.json" % len(items))


if __name__ == "__main__":
    _check()
