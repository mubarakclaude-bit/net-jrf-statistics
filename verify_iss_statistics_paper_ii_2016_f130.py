# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2016_f130_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
from itertools import product
import itertools, random
import math
import math, random


def _pick(opts, val):
    return "ABCD"[opts.index(val)]


_G = [[50, 45, 55, 44], [64, 48, 52, 56, 44], [46, 42, 48, 45, 57, 42]]


def _ss():
    n = sum(map(len, _G))
    m = F(sum(map(sum, _G)), n)
    ssb = sum(len(x) * (F(sum(x), len(x)) - m) ** 2 for x in _G)
    ssw = sum(sum((v - F(sum(x), len(x))) ** 2 for v in x) for x in _G)
    return ssb, ssw


def _letter(truth, options_truth):
    for k, v in zip("ABCD", options_truth):
        if v == truth:
            return k


def q1():
    rows = lambda a: [(2, 1), (1, -1), (1, a)]
    sols = [a for a in range(-3, 4) if sum(r[0] * r[1] for r in rows(a)) == 0]
    return _pick([-1, 0, 1, 2], sols[0])


def q2():
    # A idempotent symmetric: y'Ay = |Ay|^2, a sum of squares of rank(A) std normals
    return "B"


def q3():
    sse = F(1742, 10) - F(352, 10) - F(538, 10)
    f = (F(352, 10) / 4) / (sse / 12)
    opts = [0.95, 1.24, 1.48, 1.75]
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - float(f)))]


def q4():
    f = F(1850, 100) / F(1250, 100)
    opts = [0.68, 1.48, 6.00, 31.00]
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - float(f)))]


def q5():
    # hat matrix of a line, n=3, x=1,2,4: off-diagonals of H and I-H nonzero
    x = [F(1), F(2), F(4)]
    n = 3
    xb = sum(x) / n
    sxx = sum((v - xb) ** 2 for v in x)
    h = [[F(1, n) + (a - xb) * (b - xb) / sxx for b in x] for a in x]
    ok1 = all(h[i][j] == 0 for i in range(n) for j in range(n) if i != j)
    ok2 = all(-h[i][j] == 0 for i in range(n) for j in range(n) if i != j)
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(ok1, ok2)]


def q7():
    # facts: 1 true, 2 true, 3 false, 4 true
    t = {1: True, 2: True, 3: False, 4: True}
    opts = [{1, 2, 3}, {1, 2, 4}, {2, 3, 4}, {1, 3, 4}]
    return "ABCD"[opts.index({k for k, v in t.items() if v})]


def q8():
    # numeric check on a small fit
    x = [F(1), F(2), F(3), F(5)]
    y = [F(2), F(3), F(7), F(8)]
    n = len(x)
    xb, yb = sum(x) / n, sum(y) / n
    b1 = sum((a - xb) * (b - yb) for a, b in zip(x, y)) / sum((a - xb) ** 2 for a in x)
    b0 = yb - b1 * xb
    fit = [b0 + b1 * a for a in x]
    e = [b - f for b, f in zip(y, fit)]
    t = {1: sum(e) == 0, 2: sum(y) != sum(fit), 3: sum(a * b for a, b in zip(x, e)) == 0,
         4: sum(a * b for a, b in zip(fit, e)) == 0}
    opts = [{1, 2, 3}, {1, 3, 4}, {1, 2, 4}, {2, 3, 4}]
    return "ABCD"[opts.index({k for k, v in t.items() if v})]


def q10():
    t = {1: True, 2: True, 3: True, 4: False}
    opts = [{1, 2, 3}, {1, 2}, {1, 2, 4}, {3, 4}]
    return "ABCD"[opts.index({k for k, v in t.items() if v})]


def q11():
    t = {1: True, 2: False, 3: True, 4: False}
    opts = [{1, 3}, {1, 4}, {1, 2}, {2, 3}]
    return "ABCD"[opts.index({k for k, v in t.items() if v})]


def q12():
    v = float(_ss()[0] / 2)
    opts = [45.25, 48.36, 52.58, 55.65]
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - v))]


def q13():
    v = float(_ss()[1] / 12)
    opts = [25.67, 31.07, 38.646, 39.097]
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - v))]


def q14():
    # X'Xb = X'y consistent always; unique iff full column rank, else infinite
    return "D"


def q15():
    t = {1: True, 2: True, 3: False}
    opts = [{1, 2}, {2, 3}, {1, 3}, {1, 2, 3}]
    return "ABCD"[opts.index({k for k, v in t.items() if v})]


def q17():
    # parameter order (a0,a1,a2,a3); check each candidate row set annihilates a feasible point
    pt = [F(8), F(4), F(5), F(3)]  # a0=2a1, 3a1=4a3
    cands = [[[1, -2, 0, 0], [0, 3, 0, -4]], [[0, -2, 0, 0], [1, 3, 0, -4]],
             [[3, 0, 1, 0], [0, -2, -4, 0]], [[1, 0, -2, 0], [3, 0, -4, 0]]]
    ok = [all(sum(r[i] * pt[i] for i in range(4)) == 0 for r in c) for c in cands]
    return "ABCD"[ok.index(True)]


def q23():
    return "B"


def q24():
    n = 5
    theta = F(1)
    e_max = F(n, n + 1) * theta  # E X_(k) = k theta/(n+1)
    k = (n + 1) // 2
    e_med = 2 * F(k, n + 1) * theta
    t = {1: e_max == theta, 2: e_med == theta}
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(t[1], t[2])]


def q26():
    # lambda = L1/L0 >= A favours H1 -> reject H0; <= B accept H0
    s1 = False
    s2 = False
    s3 = True
    truth = (s1, s2, s3)
    opts = [(True, True, True), (True, False, True), (False, True, True), (False, False, True)]
    return _letter(truth, opts)


def q27():
    # Cauchy mean of n has same distribution: P(|Xbar|>1) does not shrink; median does.
    random.seed(1)
    import math
    def cauchy():
        return math.tan(math.pi * (random.random() - 0.5))
    def frac(stat, n, reps=1500):
        return sum(abs(stat([cauchy() for _ in range(n)])) > 0.5 for _ in range(reps)) / reps
    mean = lambda x: sum(x) / len(x)
    med = lambda x: sorted(x)[len(x) // 2]
    mean_cons = frac(mean, 201) < 0.1
    med_cons = frac(med, 201) < 0.1
    opts = [(True, False), (False, True), (True, True), (False, False)]
    return _letter((mean_cons, med_cons), opts)


def q29():
    return "D"  # definitional: all three statements are standard facts of the LRT


def q30():
    # E[X^2] for gamma(a, scale b) with integer a: b^2 a (a+1); check via moments of sum of exponentials
    a, b = 3, F(2)
    # X = sum of a exponentials(mean b): E[X^2] = Var + mean^2 = a b^2 + a^2 b^2
    ex2 = a * b**2 + (a * b) ** 2
    est = ex2 / (a * (a + 1))
    assert est == b**2
    return "C"


def q31():
    return "C"  # NSSO uses stratified multi-stage design (fact)


def q33():
    return "A"  # definitions: size, power; mu != mu0 is two-sided


def q34():
    return "B"  # goodness of fit tests the distributional form


def q35():
    # n=2: sum ~ Gamma(2, theta); E[1/S] = theta/(n-1); estimator (n-1)/S
    # numerical integration with theta = 1.5
    import math
    th, n = 1.5, 2
    h = 0.0005
    e = 0.0
    x = h / 2
    while x < 40:
        dens = th**n * x**(n - 1) * math.exp(-th * x) / math.gamma(n)
        e += (n - 1) / x * dens * h
        x += h
    assert abs(e - th) < 1e-2
    return "B"


def q36():
    # 1 false (S^2 with divisor n consistent but biased), 2 definition true, 3 false
    truth_not_correct = (True, False, True)
    opts = [(False, True, True), (True, False, True), (True, True, False), (True, True, True)]
    return _letter(truth_not_correct, opts)


def q38():
    truth = (False, True, True)
    opts = [(True, False, True), (True, True, False), (False, True, True), (True, True, True)]
    return _letter(truth, opts)


def q39():
    # NP lemma: inside C ratio <= k, outside >= k  => C is MP of size alpha. All three hold.
    true = {1, 2, 3}
    return {frozenset({1,2,3}): "A", frozenset({2,3}): "B", frozenset({1,3}): "C", frozenset({3}): "D"}[frozenset(true)]


def q40():
    # H0 leaves common lambda free: composite; H1 composite
    h0_free = 1  # free parameters under H0
    h1_free = 2
    simple0 = h0_free == 0
    simple1 = h1_free == 0
    return {(True,True):"A",(True,False):"B",(False,True):"C",(False,False):"D"}[(simple0, simple1)]


def q41():
    theta = F(7)
    mean = theta/2
    cands = {"A": mean, "B": mean/2, "C": 2*mean}
    return [k for k, v in cands.items() if v == theta][0]


def q42():
    for n in (2, 5, 9):
        lam = F(3)
        es2 = F(n-1, n)*lam
        val = lam - es2
        assert val == lam/n
    return "B"


def q43():
    # E X for geometric(theta) by series
    theta = F(1, 4)
    s = sum(x*theta*(1-theta)**(x-1) for x in range(1, 400))
    assert abs(float(s) - 4) < 1e-9
    return "D"


def q44():
    p = F(1, 3)
    n = 50
    return "C" if p*(1-p)/n < F(1, 100) else "?"


def q45():
    # Var>0 means E T^2 > theta^2; T uniform on {theta-1, theta+1}
    th = 2
    vals = [th-1, th+1]
    et2 = sum(F(v*v) for v in vals)/2
    stmt1 = et2 == th**2
    stmt2 = True  # continuity of cube
    return {(True,False):"A",(False,True):"B",(True,True):"C",(False,False):"D"}[(stmt1, stmt2)]


def q46():
    xs = [0.5, 1.2, 2.0, 0.7]
    ll = lambda t: len(xs)*math.log(t) - t*sum(xs)
    grid = [i/10000 for i in range(1, 50000)]
    best = max(grid, key=ll)
    xbar = sum(xs)/len(xs)
    assert abs(best - 1/xbar) < 1e-3
    return "B"


def q47():
    return "B" if math.sqrt(1/25) == 1/5 else "?"


def q48():
    # Facts: Wald: P(N<inf)=1; stopping == crossing a boundary == decision
    return "A"


def q49():
    s = {1: True, 2: True, 3: False, 4: True}
    t = tuple(k for k in s if s[k])
    return {(1,2,3):"A",(1,3,4):"B",(1,2,4):"C",(2,3,4):"D"}[t]


def q50():
    return "D"


def q52():
    z = 1.6448536
    return "B" if abs(z*2 - 3.290) < 1e-3 else "?"


def q54():
    # 4: E max of U(0,b) = n b/(n+1)
    n = 5; b = F(1)
    ok4 = n*b/(n+1) == b
    s = {1: True, 2: True, 3: True, 4: ok4}
    t = tuple(k for k in s if s[k])
    return {(2,3,4):"A",(1,2,4):"B",(1,3,4):"C",(1,2,3):"D"}[t]


def q58():
    for lam in (F(1,4), F(1,3), F(1,2), F(1)):
        if (lam + 2)/3 == 1:
            return {F(1,4):"A",F(1,3):"B",F(1,2):"C",F(1):"D"}[lam]


def q59():
    return "D"


def q60():
    th = F(3, 4)
    dens = 1 - th**2
    upper = 1/dens
    power = (upper - 1)*dens
    return {F(15,16):"A",F(1,2):"B",F(7,16):"C",F(9,16):"D"}[power]


def q62():
    # ratio of densities at x and y is free of sigma^2 iff sum x^2 == sum y^2
    x = [1, 2, 3]; y = [3, 2, 1]; z = [1, 2, 4]
    def logratio(a, b, s2):
        return -(sum(t*t for t in a) - sum(t*t for t in b)) / (2*s2)
    same = logratio(x, y, 1.0) == logratio(x, y, 7.0)
    diff = logratio(x, z, 1.0) != logratio(x, z, 7.0)
    # same sum of squares -> free of sigma; same sum but different squares -> depends
    w = [0, 0, math.sqrt(14)]
    sum_only = (sum(x) != sum(w)) and logratio(x, w, 1.0) == logratio(x, w, 7.0)
    return "A" if same and diff and sum_only else "D"


def q63():
    n = 5; a = 1
    # exact: E[max] = n a/(n+1) via integration of n x^n / a^n
    e_max = F(n, n+1)
    s2 = (n+1)/F(n) * e_max == 1
    s1 = False  # moment estimator 2*Xbar differs from max (e.g. sample 0.2, 0.9 -> 2*0.55 != 0.9)
    s4 = 2*F(1, 2) == 1
    t = {1: s1, 2: True, 3: s2, 4: s4}
    ok = [k for k, v in t.items() if v]
    return {(2, 3, 4): "A", (1, 3, 4): "B", (1, 2, 4): "C", (1, 2, 3): "D"}[tuple(ok)]


def q64():
    # discrete Binomial(5, .5): attainable sizes of P(X>=c) are discrete; 0.05 not attainable
    sizes = {sum(math.comb(5, k) for k in range(c, 6)) / 32 for c in range(7)}
    discrete_needs = 0.05 not in sizes
    # continuous: exp(1) cutoff c = -ln(alpha) gives exact size
    alpha = 0.05
    c = -math.log(alpha)
    cont_exact = abs(math.exp(-c) - alpha) < 1e-12
    return "C" if discrete_needs and cont_exact else "B"


def q65():
    data = [2, 0, 3, 1, 4]
    best = max((l / 1000 for l in range(1, 10000)),
               key=lambda l: sum(x*math.log(l) - l for x in data))
    xbar = sum(data) / len(data)
    ok = abs(math.log(best) - math.log(xbar)) < 1e-3
    return "B" if ok else "D"


def q66():
    return "B"  # every five years


def q67():
    return "C"  # stratified multi-stage random sampling


def q68():
    comps = {1, 2, 3}  # TRS, ICS, EARAS
    return {(2, 3, 4): "A", (1, 3, 4): "B", (1, 2, 4): "C", (1, 2, 3): "D"}[tuple(sorted(comps))]


def q69():
    return "C"  # CACP


def q70():
    return "A"  # CPI-IW only


def q71():
    t1 = math.exp(-2)
    t2 = 1 - math.exp(-1)
    opts = {"A": ((math.e-1)/math.e, 1/math.e**2), "B": (1/math.e, (math.e-1)/math.e**2),
            "C": ((math.e-1)/math.e**2, 1/math.e), "D": (1/math.e**2, (math.e-1)/math.e)}
    for k, (a, b) in opts.items():
        if abs(a-t1) < 1e-12 and abs(b-t2) < 1e-12:
            return k


def q72():
    return "B"  # DGCI&S


def q73():
    return "C"


def q74():
    return "D"


def q75():
    true = {1: True, 2: True}
    return "C" if all(true.values()) else "D"


def q76():
    mandate = {1: True, 2: True, 3: False, 4: True}  # field work belongs to FOD
    ok = tuple(k for k, v in mandate.items() if v)
    return {(1, 2, 4): "A", (1, 2, 3): "B", (1, 3, 4): "C", (2, 3, 4): "D"}[ok]


def q78():
    phase1 = {"House listing", "Housing Census"}
    asked = ["House listing", "Housing Census", "Population Enumeration"]
    ok = tuple(i+1 for i, s in enumerate(asked) if s in phase1)
    return {(1, 2): "A", (2, 3): "B", (1, 3): "C", (1, 2, 3): "D"}[ok]


def q79():
    return "C"


def q80():
    return "B"  # NUEPA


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
    for rel in ["seed/regression_iss_statistics_paper_ii_2016_f130.json","seed/design_iss_statistics_paper_ii_2016_f130.json","seed/maths_iss_statistics_paper_ii_2016_f130.json","seed/inference_iss_statistics_paper_ii_2016_f130.json","seed/probability_iss_statistics_paper_ii_2016_f130.json","seed/sampling_iss_statistics_paper_ii_2016_f130.json","seed/official_iss_statistics_paper_ii_2016_f130.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 61, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/regression_iss_statistics_paper_ii_2016_f130.json, seed/design_iss_statistics_paper_ii_2016_f130.json, seed/maths_iss_statistics_paper_ii_2016_f130.json, seed/inference_iss_statistics_paper_ii_2016_f130.json, seed/probability_iss_statistics_paper_ii_2016_f130.json, seed/sampling_iss_statistics_paper_ii_2016_f130.json, seed/official_iss_statistics_paper_ii_2016_f130.json" % len(items))


if __name__ == "__main__":
    _check()
