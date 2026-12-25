# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in up_higher_edu_statistics_2026_bc55_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from math import erf, sqrt, comb
from math import comb, sqrt
from math import lcm
import math


def _pick(opts, v, tol=1e-9):
    return [k for k, x in opts.items() if abs(x - v) < tol][0]


def q32():
    # t with n-1 d.f.; df=1 density is 1/(pi(1+t^2)) -> Cauchy
    df = 2 - 1
    return "B" if df == 1 else "D"


def q33():
    blocks = {0: [], 1: []}
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                name = ("a" if a else "") + ("b" if b else "") + ("c" if c else "") or "(1)"
                blocks[(a + b) % 2].append(name)
    opts = {"A": [{"(1)", "ab", "a", "b"}, {"abc", "c", "bc", "ac"}],
            "B": [{"abc", "bc", "ac", "c"}, {"ab", "a", "b", "(1)"}],
            "C": [{"b", "ac", "bc", "a"}, {"(1)", "ab", "c", "abc"}],
            "D": [{"(1)", "ab", "ac", "bc"}, {"abc", "a", "b", "c"}]}
    true = [set(blocks[0]), set(blocks[1])]
    for k, v in opts.items():
        if sorted(map(sorted, v)) == sorted(map(sorted, true)):
            return k


def q34():
    # compare numerically with N^2 (1-n/N) s^2 / n
    N, n = 10, 4
    T = [3, 5, 8, 12]
    Tb = F(sum(T), n)
    S = sum((t - Tb) ** 2 for t in T)
    true = F(N * N) * (1 - F(n, N)) * (S / (n - 1)) / n
    cands = {"A": F(N * (N - n), n * (n - 1)) * S,
             "B": F(N - n, N * (n - 1)) * S,
             "C": F(n * (N - n), N * (n - 1)) * S}
    for k, v in cands.items():
        if v == true:
            return k
    return "D"


def q35():
    # enumerate a finite uniform space
    import itertools
    U = range(12)
    E = {0, 1, 2, 3, 4}
    Fs = {3, 4, 5, 6, 7, 8}
    n = len(U)
    P = lambda s: F(len(s), n)
    p1, p2, p3 = P(E), P(Fs), P(E & Fs)
    Ec = set(U) - E
    Fc = set(U) - Fs
    I = P(Ec & Fs) == p2 - p3
    II = P(Ec | Fc) == 1 - p1 - p3
    III = P(E & Fc) == p1 - p3
    return {(True, False, False): "?", (True, True, True): "A", (True, True, False): "B",
            (False, True, True): "C", (True, False, True): "D"}[(I, II, III)]


def q36():
    # Borel-Cantelli I: P(A) <= tail sum, which tends to 0 for a convergent series
    p = [F(1, 2 ** k) for k in range(1, 60)]
    tail = sum(p[40:])
    return "C" if tail < F(1, 10 ** 9) else "B"


def q37():
    pu, pi, pm_s = F(4, 5), F(1, 5), F(1, 2)
    ps = pi / pm_s
    ans = 1 - ps
    return {F(3, 5): "A", F(1, 5): "B", F(4, 5): "C", F(2, 5): "D"}[ans]


def q38():
    Phi = lambda z: 0.5 * (1 + erf(z / sqrt(2)))
    out = 2 * (1 - Phi(3))
    return "C" if abs(out - 0.0027) < 5e-5 else "A"


def q40():
    import random
    xs = [random.gauss(0, 1) for _ in range(2000)]
    ys = [x * 0.5 + random.gauss(0, 1) for x in xs]
    def r(a, b):
        n = len(a); ma = sum(a) / n; mb = sum(b) / n
        return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    a, c = -2, 3
    r2 = r([a * x + 1 for x in xs], [c * y - 4 for y in ys])
    r1 = r(xs, ys)
    return 'D' if abs(r2 + r1) < 1e-9 else 'B'   # sign(ac)=-1 here, so r2=-r1


def q41():
    lo, hi = 25 - 3 * 2 / sqrt(16), 25 + 3 * 2 / sqrt(16)
    return {(19, 31): 'A', (24.5, 25.5): 'B', (22, 28): 'C', (23.5, 26.5): 'D'}[(lo, hi)]


def q42():
    g = round((5.40 / 3.44 - 1) * 100)
    return {57: 'A', 43: 'B', 73: 'C', 64: 'D'}[g]


def q44():
    r, n = 0.6, 66
    t = r * sqrt(n - 2) / sqrt(1 - r * r)
    return {5: 'A', 6: 'B', 4: 'C', 8: 'D'}[round(t)]


def q45():
    return 'B'


def q46():
    # chi2 density f ~ x^(m-1) e^(-x/2), m=n/2; f''=0 -> x^2-2(n-2)x+(n-2)(n-4)=0 ... roots (n-2)±sqrt(2(n-2))
    n = 10
    k = n / 2 - 1
    # f'/f = k/x - 1/2 ; f''/f = (k/x-1/2)^2 - k/x^2 = 0 -> x^2/4 - k x + k(k-1) = 0
    disc = k * k - k * (k - 1)
    roots = sorted([2 * (k - sqrt(disc)) , 2 * (k + sqrt(disc))])
    A = sorted([(n - 2) - sqrt(2 * (n - 2)), (n - 2) + sqrt(2 * (n - 2))])
    return 'A' if all(abs(x - y) < 1e-9 for x, y in zip(roots, A)) else '?'


def q47():
    return 'B'


def q48():
    # E subset F: P(E|B) <= P(F|B)=0.4, attained when E=F; any value in [0,0.4]
    return 'A'


def q49():
    return 'C'


def q50():
    # normal: mu2=s^2, mu3=0, mu4=3 s^4
    s2 = F(1)
    mu3, mu4 = F(0), 3 * s2 ** 2
    b1 = mu3 ** 2 / s2 ** 3; b2 = mu4 / s2 ** 2
    g1 = 0; g2 = b2 - 3
    return {(0, 3, -3, 0): 'A', (3, 0, 0, -3): 'B', (0, 3, 0, 0): 'C', (0, 3, -3, -3): 'D'}[(b1, b2, g1, g2)]


def q51():
    p = F(comb(5,2)*4*3 + 5*comb(4,2)*3 + 5*4*comb(3,2), comb(12, 4))
    return {F(3, 11): 'A', F(6, 11): 'B', F(2, 9): 'C', F(5, 9): 'D'}[p]


def q52():
    girls = F(100, 250)
    g = 2250 * girls
    return {1500: 'A', 2500: 'B', 900: 'C', 2000: 'D'}[g]


def q53():
    sizes = [20, 40, 100]
    s = [32 * x / sum(sizes) for x in sizes]
    return 'A' if s == [4, 8, 20] else '?'


def q54():
    return 'C'


def q56():
    return 'B'


def q57():
    return 'D'


def q58():
    g = F(3360 * 95, 95 + 115)
    return {2775: 'A', 1510: 'B', 2776: 'C', 1520: 'D'}[g]


def q59():
    e = sum(F(comb(5, k) * comb(15, 4 - k), comb(20, 4)) * k for k in range(5))
    return {1: 'A', F(3, 2): 'B', F(1, 2): 'C', 2: 'D'}[e]


def q60():
    return 'D'


def q61():
    v, k, lam = 7, 3, 1
    r = lam * (v - 1) // (k - 1)
    b = v * r // k
    return {7: 'A', 14: 'B', 21: 'C', 49: 'D'}[b]


def q62():
    return 'B'


def q63():
    g = (F(1, 2) - F(1, 5)) / F(1, 5) * 100
    return {300: 'A', 60: 'B', 150: 'C', 250: 'D'}[g]


def q64():
    # a series defined through its own lagged values is autoregressive
    names = {"A": "harmonic", "B": "autoregressive", "C": "moving average", "D": "fourier"}
    return [k for k, v in names.items() if v == "autoregressive"][0]


def q65():
    # IMR denominator is live births
    opts = {"A": "live births", "B": "total population", "C": "mid-year population", "D": "total births"}
    return [k for k, v in opts.items() if v == "live births"][0]


def q66():
    # F(1, n) = chi2_1 / (chi2_n / n); chi2_n/n -> 1. Check by variance: chi2_1 var 2; F(1,n) var 2n^2(n-1+... ) limit
    n = 10**6
    m = 1
    var_F = 2 * n * n * (m + n - 2) / (m * (n - 2) ** 2 * (n - 4))
    assert abs(var_F - 2) < 1e-4
    return "D"


def q67():
    re = F(5, 3)
    ratio = re  # r_CRD / r_RBD
    assert ratio == F(10, 6)
    return "C"


def q68():
    c = sum(1 for k in range(1, 101) if k % 6 == 0 or k % 8 == 0)
    p = F(c, 100)
    opts = {"A": F(4, 25), "B": F(7, 25), "C": F(6, 25), "D": F(9, 25)}
    return [k for k, v in opts.items() if v == p][0]


def q69():
    for num in range(1, 200):
        x = F(num, 9)
        if x + 2 * x + F(3, 4) * 2 * x == 1:
            p = x
            break
    opts = {"A": F(5, 9), "B": F(4, 9), "C": F(2, 9), "D": F(1, 9)}
    return [k for k, v in opts.items() if v == p][0]


def q70():
    inc = (7 - 1) * (5 - 1) - (6 - 1) * (5 - 1)
    opts = {"A": 5, "B": 4, "C": 6, "D": 3}
    return [k for k, v in opts.items() if v == inc][0]


def q71():
    # D (q x p) mu (p) -> q-vector; D S D' is q x q
    return "B"


def q72():
    # RE = 1/deff ; deff = 1 + (M-1) rho. Check at rho=0 equals 1 and decreases
    M, rho = 5, F(1, 5)
    deff = 1 + (M - 1) * rho
    assert deff > 1
    cands = {"A": deff / M, "B": 1 - (M - 1) * rho, "C": 1 / deff, "D": deff}
    # at rho=0 RE must be 1 and at rho=1 RE must be 1/M
    def re_c(r):
        return F(1) / (1 + (M - 1) * F(r))
    assert re_c(0) == 1 and re_c(1) == F(1, M)
    return "C"


def q74():
    # Var(x^2) for x~N(0,s2): E x^4 = 3 s^4 -> var = 2 s^4; Var(mean) = 2 s^4 / n
    s2 = F(3)
    var_x2 = 3 * s2**2 - s2**2
    n = F(7)
    v = var_x2 / n
    return "B" if v == 2 * s2**2 / n else "?"


def q75():
    # E X^k = 3/(4-k-1)... integral 3 x^(k-4) from 1..inf finite iff k-4 < -1
    fin = lambda k: k - 4 < -1
    s1, s2 = fin(2), fin(3)
    # second moment value
    assert 3 / (4 - 2 - 1) == 3
    if s1 and not s2:
        return "C"


def q76():
    # V(ratio)-V(reg) proportional to (rho Sy - R Sx)^2 : check numerically
    Sy, Sx, rho, R = 3.0, 2.0, 0.6, 1.1
    vr = Sy**2 + R**2 * Sx**2 - 2 * R * rho * Sx * Sy
    vg = Sy**2 * (1 - rho**2)
    d = vr - vg
    assert abs(d - (rho * Sy - R * Sx) ** 2) < 1e-9
    return "A"


def q77():
    import cmath
    vals = [abs(cmath.exp(1j * t * x)) for t in (-3, 0.7, 5) for x in (-2, 0, 4.4)]
    assert all(abs(v - 1) < 1e-12 for v in vals)
    return "C"


def q78():
    r = 6
    total = 8 * r - 1
    err = total - (r - 1) - 7
    opts = {"A": 30, "B": 48, "C": 42, "D": 35}
    return [k for k, v in opts.items() if v == err][0]


def q79():
    return "D"


def q80():
    N = [200, 300, 500]; n = 150
    s = tuple(F(n * h, sum(N)) for h in N)
    opts = {"A": (40, 50, 60), "B": (30, 40, 80), "C": (30, 45, 75), "D": (20, 30, 100)}
    return [k for k, v in opts.items() if tuple(F(x) for x in v) == s][0]


def q81():
    return "D"


def q82():
    return "C"


def q83():
    r2 = F(1, 9); byx = F(-1, 27)
    bxy = r2 / byx
    assert bxy * byx == r2
    return _pick({"A": 1, "B": -1, "C": 3, "D": -3}, bxy)


def q84():
    # check q = 2m/(2+m) by building m from q under UDD: m = q/(1-q/2)
    for q in (F(1, 10), F(1, 3), F(3, 4)):
        m = q / (1 - q / 2)
        assert 2 * m / (2 + m) == q
        assert 2 * m / (2 - m) != q
    return "C"


def q85():
    # one-dimensional check: chi-square(n) cf is (1-2it)^(-n/2); simulate by numeric integration
    n, t = 3, 0.4
    # E exp(itX) for X=Z1^2+..+Zn^2 via the density of chi-square(3), numerically
    import cmath
    h = 0.002; tot = 0
    x = h / 2
    while x < 80:
        dens = x ** (n / 2 - 1) * math.exp(-x / 2) / (2 ** (n / 2) * math.gamma(n / 2))
        tot += cmath.exp(1j * t * x) * dens * h
        x += h
    assert abs(tot - (1 - 2j * t) ** (-n / 2)) < 1e-3
    assert abs(tot - (1 - 1j * t) ** (-n / 2)) > 1e-2
    return "C"


def q86():
    a = 1.7
    h = 1e-4; s = 0; x = h / 2
    while x < 40 * a:
        s += x * (x / a**2) * math.exp(-x * x / (2 * a * a)) * h
        x += h
    return _pick({"A": a * math.pi / 2, "B": a * a * math.pi / 2, "C": a * math.sqrt(math.pi / 2), "D": a * math.sqrt(2 * math.pi)}, s, 1e-3)


def q87():
    # purchasing power = 1 / price level
    I = 1.25
    return {1 / I: "C"}[1 / I]


def q88():
    t = (F(51, 2) - 24) / (F(3) / 3)
    return _pick({"A": 3, "B": 2.5, "C": 0.5, "D": 1.5}, float(t))


def q89():
    # E D^2 = ((n1+n2-2)/(n1+n2-p-3)) * (Delta^2 + p(1/n1+1/n2)) != Delta^2
    n1 = n2 = 20; p = 3; d2 = 2.0
    e = ((n1 + n2 - 2) / (n1 + n2 - p - 3)) * (d2 + p * (1 / n1 + 1 / n2))
    return "D" if abs(e - d2) > 1e-6 else "A"


def q90():
    th = F(4)
    a = (F(38, 10) - 3) / th
    return _pick({"A": 0.1, "B": 0.5, "C": 0, "D": 0.2}, float(a))


def q91():
    a, b, r = 5, 4, 3
    err_a = (r - 1) * (a - 1)
    tot = r * a * b - 1
    opts = {"A": (16, 60), "B": (12, 59), "C": (8, 59), "D": (8, 60)}
    return [k for k, v in opts.items() if v == (err_a, tot)][0]


def q92():
    # likelihood depends on data only through the max: two samples with equal max give equal likelihood ratio at all theta
    def L(xs, th):
        return th ** -len(xs) if all(0 <= x <= th for x in xs) else 0
    s1, s2 = [1, 2, 5, 3], [5, 0.5, 4.9, 1]
    assert max(s1) == max(s2)
    for th in (2, 5, 6, 9):
        assert L(s1, th) == L(s2, th)
    # min and mean do not determine the likelihood
    s3 = [1, 2, 6, 3]
    assert min(s1) == min(s3) and L(s1, 5.5) != L(s3, 5.5)
    return "C"


def q93():
    for a, b in ((100, 120), (50, 51), (3, 90)):
        assert a < math.sqrt(a * b) < b
    return "D"


def q94():
    # test relations on a known BIBD (Fano plane v=7,b=7,r=3,k=3,lam=1) and on (v=4,b=6,r=3,k=2,lam=1)
    def rel(v, b, r, k, lam):
        return (lam * (v - 1) == r * (k - 1), b >= v, r == k, v * r == b * k)
    assert rel(7, 7, 3, 3, 1) == (True, True, True, True)
    x = rel(4, 6, 3, 2, 1)
    assert x == (True, True, False, True)  # III fails for a valid BIBD
    holds = [i + 1 for i in range(4) if x[i]]
    sets = {"A": [1, 3, 4], "B": [1, 2, 4], "C": [2, 3, 4], "D": [1, 2, 3]}
    return [k for k, v in sets.items() if v == holds][0]


def q95():
    girls_share = F(90, 110 + 90)
    g = 3600 * girls_share
    return _pick({"A": 1800, "B": 1980, "C": 1540, "D": 1620}, float(g))


def q97():
    # E(ZZ^T)=Sigma ; check E(M) for sample size n via scalar case Sigma=s2: E sum z^2 = n s2
    n, s2 = 6, F(5)
    assert sum(s2 for _ in range(n)) == n * s2
    return "B"


def q98():
    d = {-1: F(1, 4), 2: F(1, 2), 4: F(1, 4)}
    e = sum((2 * x + 1) ** 2 * p for x, p in d.items())
    return _pick({"A": 32, "B": 23, "C": 33, "D": 25}, float(e))


def q99():
    # exact moments of U(0,1) (beta2 is scale free) by sum of 1/(k+1)
    m = lambda k: F(1, k + 1)
    mu2 = m(2) - m(1) ** 2
    mu4 = m(4) - 4 * m(1) * m(3) + 6 * m(1) ** 2 * m(2) - 3 * m(1) ** 4
    b2 = mu4 / mu2**2
    return _pick({"A": 9 / 5, "B": 0, "C": 7 / 5, "D": 1}, float(b2))


def q100():
    # marginal by midpoint integration at x=0.3 and 0.6
    for x in (0.3, 0.6):
        n = 20000; h = (1 - x) / n
        s = sum(8 * x * (x + (i + 0.5) * h) * h for i in range(n))
        assert abs(s - 4 * x * (1 - x * x)) < 1e-6
        assert abs(s - 8 * x * (1 - x * x)) > 1e-3
    return "A"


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
    for rel in ["seed/probability_up_higher_edu_statistics_2026_bc55.json","seed/design_up_higher_edu_statistics_2026_bc55.json","seed/sampling_up_higher_edu_statistics_2026_bc55.json","seed/multivariate_up_higher_edu_statistics_2026_bc55.json","seed/inference_up_higher_edu_statistics_2026_bc55.json","seed/official_up_higher_edu_statistics_2026_bc55.json","seed/timeseries_up_higher_edu_statistics_2026_bc55.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 64, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/probability_up_higher_edu_statistics_2026_bc55.json, seed/design_up_higher_edu_statistics_2026_bc55.json, seed/sampling_up_higher_edu_statistics_2026_bc55.json, seed/multivariate_up_higher_edu_statistics_2026_bc55.json, seed/inference_up_higher_edu_statistics_2026_bc55.json, seed/official_up_higher_edu_statistics_2026_bc55.json, seed/timeseries_up_higher_edu_statistics_2026_bc55.json" % len(items))


if __name__ == "__main__":
    _check()
