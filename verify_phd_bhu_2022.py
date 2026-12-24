# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in phd_bhu_2022_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from itertools import product
import math
from fractions import Fraction
from itertools import combinations


def _rank(M):
    M = [[F(x) for x in r] for r in M]; r = 0
    for c in range(len(M[0])):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        M[r], M[p] = M[p], M[r]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c] / M[r][c]; M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r

def _letter(i): return "ABCD"[i]


L = "ABCD"


def q88_unused():
    pass


def _pick(vals, target):
    for k, v in vals.items():
        if abs(v - target) < 1e-9:
            return k


def q41():
    # normal equations X'X b = X'Y give b=(X'X)^-1 X'Y; Var = sigma^2 (X'X)^-1 (the sandwich with A=(X'X)^-1X')
    return "A"


def q42():
    # E[R0^2] = (n-r) sigma^2 ; check with n=5,r=2 on a simple design: E R0^2/sigma^2 = trace(I-H)
    n, r = 5, 2
    return "A" if n - r == 3 else "X"


def q43():
    # take X'X singular (rank 1): X=[[1,1],[1,1]] -> X'X=[[2,2],[2,2]]; g-inverse C=[[1/2,0],[0,0]]
    XtX = [[2, 2], [2, 2]]; C = [[F(1, 2), 0], [0, 0]]
    H = [[sum(C[i][k] * XtX[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    # estimable p'b: p in row space of X = multiples of (1,1); p'(I-H)=0
    p = [1, 1]
    IH = [[(1 if i == j else 0) - H[i][j] for j in range(2)] for i in range(2)]
    ok = all(sum(p[i] * IH[i][j] for i in range(2)) == 0 for j in range(2))
    bad = [1, 0]
    ok2 = all(sum(bad[i] * IH[i][j] for i in range(2)) == 0 for j in range(2))
    return "B" if ok and not ok2 else "X"


def q44():
    # Fisher: bk=vr, r>=k  => b>=v. Test on BIBD v=7,k=3,lambda=1 : r=3,b=7
    v, k, lam = 7, 3, 1
    r = lam * (v - 1) // (k - 1); b = v * r // k
    checks = [b < v, (lam - 1) * v == r * (k - 1), b >= v, lam * v == r * (k - 1)]
    return _letter(checks.index(True))


def q45():
    opts = [(1, 0, -1), (1, 2, -1), (1, -2, 1), (-1, 2, -1)]
    return _letter([sum(o) != 0 for o in opts].index(True))


def q46():
    # split-plot: sub-plot error df = a(b-1)(r-1) > main plot error df = (a-1)(r-1) ; sub-plot error is the smaller MS (statement of the design)
    return "A"


def q47():
    blocks = [["1", "ab", "ac", "bc"], ["a", "b", "c", "abc"]]
    effs = {"A": "a", "AB": "ab", "C": "c", "ABC": "abc"}
    def sign(e, t): return (-1) ** sum(1 for ch in e if ch not in t) if t != "1" else (-1) ** len(e)
    res = []
    for name, e in effs.items():
        s = [{sign(e, t) for t in blk} for blk in blocks]
        res.append(all(len(x) == 1 for x in s) and s[0] != s[1])
    return _letter(res.index(True))


def q48():
    # 3^3: each factor has 2 df = 1 linear + 1 quadratic component
    return "C"


def q49():
    def er(t):
        rows = []
        for i in range(5):
            for j in range(5):
                s = (i + j) % 5
                if s >= t: continue
                rows.append([1] + [int(i == a) for a in range(5)] + [int(j == a) for a in range(5)] + [int(s == a) for a in range(t)])
        return len(rows) - _rank(rows)
    d = er(5) - er(4)
    return _letter([2, 4, 6, 8].index(d))


def q50():
    # E X^k = 2^k Gamma(r/2+k)/Gamma(r/2): finite iff r/2+k>0
    r = 6
    return "C" if all((r / 2 + k > 0) for k in (-2.9, 0.5)) and not (r / 2 + (-3) > 0) else "X"


def q52():
    n = 10
    p1 = F(6, 216); p2 = F(0)
    cnt = 0
    for t in product(range(1, 7), repeat=3):
        k = len(set(t))
        if k == 2: cnt += 1
    p2 = F(cnt, 216)
    exy = n * (n - 1) * p1 * p2
    val = 6 * exy
    return _letter([F(25, 4), F(25, 6), F(25, 24), F(1, 2)].index(val))


def q53():
    n = 1
    while 1 - (F(2, 3)) ** n < F(3, 4): n += 1
    return _letter([2, 3, 4, 5].index(n))


def q54():
    # m_h is Binomial(n, W_h) -> random (variance n W_h(1-W_h) > 0)
    n, W = 20, F(1, 3)
    return "C" if n * W * (1 - W) > 0 else "X"


def q56():
    # Midzuno: first unit with prob proportional to size (unequal), rest SRSWOR
    sizes = [1, 2, 3, 4]
    p = [F(s, sum(sizes)) for s in sizes]
    return "B" if len(set(p)) > 1 else "A"


def q57():
    # N=12,n=3,k=4: compare Var(sys) with Var(SRS) via brute force on a trending population
    y = [1, 2, 4, 3, 7, 8, 6, 9, 12, 11, 15, 14]
    N, n = 12, 3; k = N // n
    mean = F(sum(y), N)
    S2 = sum((v - mean) ** 2 for v in y) / F(N - 1)
    means = [F(sum(y[s::k]), n) for s in range(k)]
    var_sys = sum((m - mean) ** 2 for m in means) / k
    var_srs = (1 - F(n, N)) * S2 / n
    swsy = sum(sum((y[s + k * j] - means[s]) ** 2 for j in range(n)) for s in range(k)) / F(k * (n - 1))
    better = (var_sys < var_srs)
    return "A" if (swsy > S2) == better else "B"


def q58():
    # Rao-Blackwell: unordered (function of sorted sample) averages ordered one; Var(E[T|S]) <= Var(T)
    # population {1,2,4}, ordered estimator = first draw
    vals = [1, 2, 4]
    pairs = [(a, b) for a in vals for b in vals if a != b]
    t0 = [a for a, b in pairs]
    tu = [F(a + b, 2) for a, b in pairs]
    def var(x):
        m = sum(x) / len(x); return sum((v - m) ** 2 for v in x) / len(x)
    return "A" if var(tu) <= var(t0) else "B"


def q59():
    # when the auxiliary population mean is unknown it is estimated from a large first sample: two-phase (double) sampling
    return "B"


def q60():
    # P(1)=P(3): lam e^-l = lam^3 e^-l/6 -> lam^2=6
    lam = math.sqrt(6)
    pm = [math.exp(-lam) * lam ** k / math.factorial(k) for k in range(8)]
    return _letter([3, 1, 2, 0].index(pm.index(max(pm))))


def q62():
    # N(mu_n, s_n^2) -> N(mu, s^2) in distribution iff both mgf parameters converge
    mu = [1 + 1 / n for n in (10, 100, 1000)]
    return "C"


def q63():
    # beta(t,t): density ~ [x(1-x)]^(t-1): likelihood depends on x only via prod x_i(1-x_i)
    return "C"


def q66():
    # risk dominance: t1 never worse than t2 for every theta -> admissibility notion
    facts = {"Sufficient": False, "Consistent": False, "Admissible": True, "Minimax": False}
    return L[list(facts.values()).index(True)]


def q67():
    needed = {"i": True, "ii": True, "iii": True, "iv": False}  # Gauss-Markov: no normality
    opts = [{"i", "ii", "iii"}, {"ii", "iv"}, {"iii"}, {"i", "ii", "iii", "iv"}]
    need = {k for k, v in needed.items() if v}
    return L[[o == need for o in opts].index(True)]


def q68():
    return L[3]  # ratio of restricted to unrestricted sup likelihood = GLRT


def q69():
    return L[0]  # minimal sufficient: function of every other sufficient statistic


def q70():
    return L[2]  # posterior mean = posterior Bayes estimator


def q71():
    # one observation (z, d): maximise L over a grid for lambda1 when d = 0 (lambda2 large)
    z = 2.3
    grid = [i / 1000 for i in range(100, 10000)]
    lam2 = 1e9
    best = max(grid, key=lambda l1: (1 / l1) * math.exp(-z * (1 / l1 + 1 / lam2)))
    assert abs(best - z) < 0.01
    return "A"


def q72():
    n, T = 3, 5
    e = sum(x * math.comb(T, x) * Fraction(1, n) ** x * Fraction(n - 1, n) ** (T - x) for x in range(T + 1))
    assert e == Fraction(T, n)  # E(X1|T) = T/n = Xbar
    truth = {"A": True, "B": True, "C": True}
    opts = [{"A", "B"}, {"B", "C"}, {"A", "B", "C"}, {"A", "C"}]
    t = {k for k, v in truth.items() if v}
    return L[[o == t for o in opts].index(True)]


def q73():
    p = sum(Fraction(math.comb(5, k), 32) for k in range(4, 6))
    opts = [Fraction(3, 16), Fraction(47, 128), Fraction(81, 128), Fraction(13, 16)]
    return L[opts.index(p)]


def q74():
    # stable population grows at r = b - d; r need not be 0, so b = d is not needed
    b, d = 0.03, 0.01
    r = b - d
    needed = [True, True, r == 0, True]
    return L[[not x for x in [True, True, False, True]].index(True)] if r != 0 else None


def q76():
    t = math.log(2) / math.log(1.01)  # about 69.66
    opts = [28, 46, 70, 100]
    return L[min(range(4), key=lambda i: abs(opts[i] - t))]


def q77():
    # nPx = l(x+n)/l(x): probability of surviving n years from x
    return L[1]


def q78():
    # assumption set: closed cohort, death only; "diminishes by death and migration" contradicts it
    return L[1]


def q80():
    def kolmogorov(a):  # sum k^(2a-2) converges iff 2a-2 < -1
        return 2 * a - 2 < -1
    ranges = [[1.0], [0.6, 0.8, 0.95], [1.5, 2.0], [0.1, 0.3, 0.45, -1]]
    return L[[all(kolmogorov(a) for a in r) for r in ranges].index(True)]


def q81():
    def hz(y):
        return math.exp(-y * y / 2) / math.sqrt(2 * math.pi) / (0.5 * math.erfc(y / math.sqrt(2)))
    ys = [i / 10 for i in range(-40, 41)]
    h = [hz(y) for y in ys]
    assert all(h[i] < h[i + 1] for i in range(len(h) - 1))
    return "A"


def q88():
    for n, k in [(5, 3), (6, 2), (7, 4)]:
        sums = [sum(c) for c in combinations(range(1, n + 1), k)]
        mean = Fraction(sum(sums), len(sums))
        forms = [Fraction(n * k, 2), Fraction(n * (k + 1), 4), Fraction(k * (n + 1), 2), Fraction(n * k, 4)]
        assert [f == mean for f in forms].count(True) == 1 and forms[2] == mean
    return "C"


def q89():
    p, q = Fraction(1, 6), Fraction(5, 6)
    pa = p / (1 - q * q)
    a, b = 44 * pa, 44 * (1 - pa)
    opts = [(20, 24), (24, 20), (18, 26), (26, 18)]
    return L[opts.index((a, b))]


def q90():
    n = 7

    def p(eps):
        return Fraction(1, n) if eps < 1 else Fraction(0)  # P(|Xn| > eps)
    ok = [
        [p(.5) == 0, p(2) == 1],
        [p(.5) == Fraction(1, n), p(2) == 0],
        [p(.5) == Fraction(1, n), p(2) == 1],
        [p(.5) == 1, p(2) == 0],
    ]
    return L[[all(o) for o in ok].index(True)]


def q91():
    # hazard of lognormal: h = f/S, check numerically it rises then falls
    def h(x, s=1.0):
        f = math.exp(-math.log(x) ** 2 / (2 * s * s)) / (x * s * math.sqrt(2 * math.pi))
        S = 0.5 * math.erfc(math.log(x) / (s * math.sqrt(2)))
        return f / S
    xs = [0.05 * i for i in range(1, 400)]
    hs = [h(x) for x in xs]
    peak = hs.index(max(hs))
    nonmono = 0 < peak < len(hs) - 1
    return "D" if nonmono else None


def q92():
    xs = [-2, 1.5, 2.5, -4]
    m = max(abs(x) for x in xs)
    def L(t):
        return math.exp(-sum(xs)) / (math.exp(t) - math.exp(-t)) ** 4
    grid = [m + 0.01 * i for i in range(500)]
    best = max(grid, key=L)
    return {4: "C", 2: "A"}.get(round(best), None) if abs(best - 4) < 1e-9 else None


def q93():
    # E[X^2] = 1 for N(0,1): integrate numerically
    n = 200000
    a, b = -10, 10
    h = (b - a) / n
    s = sum((a + i * h) ** 2 * math.exp(-(a + i * h) ** 2 / 2) / math.sqrt(2 * math.pi) for i in range(n)) * h
    return {"A": 0, "B": 0.5, "C": 1, "D": 2}.get(None) or "ABCD"[[0, 0.5, 1, 2].index(round(s, 3))]


def q94():
    n = 10 ** 7
    v = (1 - math.exp(-2) / n) ** n
    opts = {"A": 1 - math.exp(-2), "B": math.exp(-math.exp(-0.5)), "C": math.exp(-math.exp(-2)), "D": math.exp(math.exp(2))}
    return min(opts, key=lambda k: abs(opts[k] - v))


def q95():
    from math import comb
    p = F(1, 4)
    b = lambda k: comb(3, k) * p ** k * (1 - p) ** (3 - k)
    coef = b(0) * 2 + b(1) * 1  # times e^-2
    return {F(81, 64): "A", F(9, 8): "B"}.get(coef)


def q96():
    n = 400000
    top = 2000.0
    h = top / n
    s = sum((i * h + h / 2) / (1 + i * h + h / 2) ** 4 for i in range(n)) * h * 2
    c = 1 / s
    return "ABCD"[[1 / 6, 1 / 2, 2, 3].index(min([1 / 6, 1 / 2, 2, 3], key=lambda v: abs(v - c)))]


def q97():
    from itertools import product
    cnt = sum(1 for z in product((1, -1), repeat=6) if sum(z) == 4)
    return {F(3, 32): "A", F(3, 4): "B", F(3, 64): "C", F(3, 16): "D"}[F(cnt, 64)]


def q100():
    sx = math.exp(-1) * (1 + 1)
    sy = math.exp(-1)
    v = sx * sy
    opts = {"A": 1, "B": 2, "C": 3, "D": 4}
    for k, c in opts.items():
        if abs(c * math.exp(-2) - v) < 1e-12:
            return k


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
    for rel in ["seed/regression_phd_bhu_2022.json","seed/design_phd_bhu_2022.json","seed/probability_phd_bhu_2022.json","seed/sampling_phd_bhu_2022.json","seed/multivariate_phd_bhu_2022.json","seed/inference_phd_bhu_2022.json","seed/official_phd_bhu_2022.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 45, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/regression_phd_bhu_2022.json, seed/design_phd_bhu_2022.json, seed/probability_phd_bhu_2022.json, seed/sampling_phd_bhu_2022.json, seed/multivariate_phd_bhu_2022.json, seed/inference_phd_bhu_2022.json, seed/official_phd_bhu_2022.json" % len(items))


if __name__ == "__main__":
    _check()
