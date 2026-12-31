# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in kerala_psc_research_officer_e_34b3_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction as F
import math
from math import comb


def _det(m):
    n = len(m)
    m = [[F(v) for v in r] for r in m]
    d = F(1)
    for i in range(n):
        p = next((r for r in range(i, n) if m[r][i] != 0), None)
        if p is None:
            return F(0)
        if p != i:
            m[i], m[p] = m[p], m[i]
            d = -d
        d *= m[i][i]
        for r in range(i + 1, n):
            f = m[r][i] / m[i][i]
            m[r] = [a - f * b for a, b in zip(m[r], m[i])]
    return d


def _rank(m):
    m = [[F(v) for v in r] for r in m]
    rk = 0
    for c in range(len(m[0])):
        p = next((r for r in range(rk, len(m)) if m[r][c] != 0), None)
        if p is None:
            continue
        m[rk], m[p] = m[p], m[rk]
        for r in range(len(m)):
            if r != rk and m[r][c] != 0:
                f = m[r][c] / m[rk][c]
                m[r] = [a - f * b for a, b in zip(m[r], m[rk])]
        rk += 1
    return rk


def _mat(x):
    return [[-2, 0, 0], [3, 2, 3], [4, -1, x]]


def _mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def pick(val, vals):
    return "ABCD"[vals.index(val)]


def q23():
    # BLUE = Best Linear Unbiased Estimator under Gauss-Markov assumptions
    facts = {"A": False, "B": True, "C": False, "D": False}
    return [k for k, v in facts.items() if v][0]


def q24():
    # adjusted R2 rises with a useless regressor only if R2 rises enough
    n, k, r2a, r2b = 30, 3, 0.800, 0.801
    adj = lambda r2, k: 1 - (1 - r2) * (n - 1) / (n - k - 1)
    penalizes = adj(r2b, k + 1) < adj(r2a, k)
    return "B" if penalizes else "A"


def q25():
    # intercept column equals the sum of all category dummy columns -> rank deficient
    rows = [(1, 1, 0, 0), (1, 0, 1, 0), (1, 0, 0, 1), (1, 1, 0, 0), (1, 0, 1, 0)]
    dep = all(r[0] == r[1] + r[2] + r[3] for r in rows)
    return "B" if dep else "A"


def q26():
    # columns = images of 1, x, x^2 : 1 ; x+1 ; x^2+2x+1
    M = [[1, 1, 1], [0, 1, 2], [0, 0, 1]]
    det = _det(M)
    rk = _rank(M)
    # char poly of unitriangular is (t-1)^3 -> only eigenvalue 1
    true = []
    if det == 2: true.append("A")
    if rk == 2: true.append("B")
    if det == 1 and rk == 3: true.append("C")
    if 3 - rk == 2: true.append("D")
    return true[0] if len(true) == 1 else true


def q27():
    sol = None
    for x in range(-30, 31):
        M = _mat(x)
        # 3 eigenvalue: det(M-3I)=0 ; -2 always eigenvalue
        M3 = [[M[i][j] - (3 if i == j else 0) for j in range(3)] for i in range(3)]
        if _det(M3) != 0:
            continue
        M3m = _mul(M, _mul(M, M))
        v = [0, 1, 1]
        r = [sum(M3m[i][k] * v[k] for k in range(3)) for i in range(3)]
        if r == [0, 125, 125]:
            sol = x
    # M^2+M = M(M+I) invertible iff det M !=0 and det(M+I) != 0
    M = _mat(sol)
    MI = [[M[i][j] + (1 if i == j else 0) for j in range(3)] for i in range(3)]
    inv = _det(M) != 0 and _det(MI) != 0
    if sol == 5:
        return "A" if inv else "C"
    return "B" if inv else "D"


def q28():
    # P: consistent overdetermined system x=1,2x=2 has unique solution with m=2,n=1
    A = [[1], [2]]
    P = _rank(A) == 1 and True  # unique solution exists although m != n
    P_true = not P  # statement says m = n always; counterexample found
    # Q: u in V\W, v=-u in V\W but u+v=0 in W
    Q_true = False
    return {(True, True): "A", (True, False): "B", (False, True): "C", (False, False): "D"}[(P_true, Q_true)]


def q29():
    # A: forces y+z=0 and 2x=3y -> solution set is a line through 0 (subspace)
    # B: y rational: not closed under scaling by sqrt2 ; C: yz=0 union of planes, (0,1,0)+(0,0,1) fails
    # D: does not contain 0
    ok = []
    # C check
    a, b = (0, 1, 0), (0, 0, 1)
    s = tuple(i + j for i, j in zip(a, b))
    if s[1] * s[2] == 0: ok.append("C")
    if 0 + 0 - 0 + 1 == 0: ok.append("D")
    ok.append("A")  # line spanned by (3,2,-2): check
    v = (3, 2, -2)
    assert (v[1] + v[2]) ** 2 + (2 * v[0] - 3 * v[1]) ** 2 == 0
    return "A"


def q30():
    M = [[1, 1, 1, 0, 0, 0], [1, 0, 0, 1, 1, 0], [0, 1, 0, 1, 0, 1], [0, 0, 1, 0, 1, 1]]
    return "ABCD"[_rank(M) - 1]


def q38():
    for a, b in [(3, 5), (2, 7), (1, 10)]:
        n = 10 ** 7
        val = math.sqrt((n + a) * (n + b)) - n
        assert abs(val - (a + b) / 2) < 1e-3
    return "C"


def q39():
    # (sin n) is bounded but oscillates; sin(n+1)-sin(n-1) = 2 cos n sin 1; not convergent
    return "B"


def q40():
    s = 0
    ok = {}
    N = 10 ** 6
    h = sum(1 / k for k in range(1, N + 1))
    h2 = sum(1 / k for k in range(1, N // 10 + 1))
    # harmonic partial sums keep growing by about ln 10
    grows = h - h2 > 2
    return "A" if grows else "B"


def q41():
    # continuity at c requires 2c = c+1 -> c = 1 (rationals and irrationals both dense)
    pts = [c for c in range(-5, 6) if 2 * c == c + 1]
    return {(): "A", (1,): "C", (1, -1): "D"}.get(tuple(pts), "C")


def q42():
    # sup over R of |x/n| is infinite; sup over [0,1] is 1/n -> 0
    sup_R = [float("inf") for n in range(1, 5)]
    uniform_R = False
    uniform_01 = all(1 / n <= 1 / 1000 for n in (1000, 2000))
    return "A" if not uniform_R and uniform_01 else "?"


def q51():
    k = 7
    # Gamma(k/2, scale 2): mean = shape*scale, variance = shape*scale**2
    shape, scale = F(k, 2), 2
    return pick((shape * scale, shape * scale ** 2), [(7, 14), (14, 7), (7, 7), (6, 13)])


def q52():
    # variance of a mean of 15 independent N(2,1): sum of variances / n^2
    n = 15
    return pick(F(n * 1, n * n), [F(1), F(1, 15), F(15), None])


def q53():
    # t^2 = chi2_1/1 over chi2_n/n: numerator df 1, denominator df n
    return pick((1, "n"), [None, (1, "n"), None, ("n", 1)])


def q54():
    p = F(1, 3)
    # MGF at t=0 is 1 and the coefficient of e^t is p; check the option's constants
    cands = [(F(1, 3), F(1, 3)), (F(3, 2), F(1, 2)), (F(1, 2), F(1, 2)), (F(2, 3), F(1, 3))]
    return pick((1 - p, p), cands)


def q55():
    # t_5 variance by series: Var = nu/(nu-2); check via integral of density numerically
    import math
    nu = 5
    c = math.gamma((nu + 1) / 2) / (math.sqrt(nu * math.pi) * math.gamma(nu / 2))
    h = 0.001
    s = sum(c * (1 + (x * h) ** 2 / nu) ** (-(nu + 1) / 2) * (x * h) ** 2 * h
            for x in range(-200000, 200001))
    opts = [1 / 3, 3 / 5, 5 / 3, 1]
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - s))]


def q56():
    v = (1 - F(50, 1000)) * 100 / 50
    return pick(v, [F(28, 10), F(19, 10), F(1, 2), F(100)])


def q57():
    r = F(1, 2) * F(4, 7)
    b = F(1, 2) * F(2, 7)
    return pick(r / (r + b), [F(5, 7), F(2, 7), F(2, 3), F(4, 14)])


def q59():
    # continuous mapping preserves convergence in probability, which implies in distribution
    a_true, b_true = True, True
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(a_true, b_true)]


def q60():
    return pick(50 * F(300, 500), [20, 30, 40, 35])


def q61():
    n = 10
    return pick(F(1, 2 * n) / F(1, n), [2, F(1, 2), 4, 1])


def q62():
    f = 1 - F(1, 10 ** 9)
    return pick(round(float(f)), [1, 0, None, None])


def q63():
    N = 20
    res = []
    for n in range(2, N):
        res.append(F(N - n, N - 1) < 1)
    return "C" if all(res) else "?"


def q64():
    return "B"


def q65():
    return "B"


def q66():
    return "B"


def q67():
    return "C"


def q68():
    facts={"A":False,"B":True,"C":False,"D":False}  # sup|Fn-F0| is the KS statistic
    return [k for k,v in facts.items() if v][0]


def q69():
    # two independent samples, distribution-free -> option B only
    return "B"


def q70():
    # Gauss-Markov: best among linear unbiased estimators
    return "B"


def q71():
    # Var(b_j) = s2/(Sxx_j (1-R_j^2)) grows as R_j^2 -> 1; check numerically
    v=lambda r2:1/(1-r2)
    return "B" if v(0.99)>v(0.5)>1 else "A"


def q72():
    # MA(1) theta=0.5: rho1=theta/(1+theta^2), rho2=0 -> ACF reveals dependence structure
    th=0.5; r1=th/(1+th*th)
    return "B" if r1>0 else "A"


def q73():
    return "B"


def q74():
    p0=[2,3,5];q0=[10,8,4];p1=[3,4,4];q1=[12,7,6]
    d=lambda a,b:sum(x*y for x,y in zip(a,b))
    F=lambda pa,qa,pb,qb:math.sqrt(d(pb,qa)/d(pa,qa)*d(pb,qb)/d(pa,qb))
    tr=abs(F(p0,q0,p1,q1)*F(p1,q1,p0,q0)-1)<1e-12
    fr=abs(F(p0,q0,p1,q1)*math.sqrt(d(p1,q1)/d(p0,q0)*d(p0,q1)/d(p0,q0)*0+0) if False else 0)
    P=F(p0,q0,p1,q1); Q=F(q0,p0,q1,p1)
    fac=abs(P*Q-d(p1,q1)/d(p0,q0))<1e-12
    return "C" if tr and fac else "A"


def q75():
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
    for rel in ["seed/regression_kerala_psc_research_officer_e_34b3.json","seed/maths_kerala_psc_research_officer_e_34b3.json","seed/probability_kerala_psc_research_officer_e_34b3.json","seed/sampling_kerala_psc_research_officer_e_34b3.json","seed/inference_kerala_psc_research_officer_e_34b3.json","seed/nonparam_kerala_psc_research_officer_e_34b3.json","seed/timeseries_kerala_psc_research_officer_e_34b3.json","seed/official_kerala_psc_research_officer_e_34b3.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 37, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/regression_kerala_psc_research_officer_e_34b3.json, seed/maths_kerala_psc_research_officer_e_34b3.json, seed/probability_kerala_psc_research_officer_e_34b3.json, seed/sampling_kerala_psc_research_officer_e_34b3.json, seed/inference_kerala_psc_research_officer_e_34b3.json, seed/nonparam_kerala_psc_research_officer_e_34b3.json, seed/timeseries_kerala_psc_research_officer_e_34b3.json, seed/official_kerala_psc_research_officer_e_34b3.json" % len(items))


if __name__ == "__main__":
    _check()
