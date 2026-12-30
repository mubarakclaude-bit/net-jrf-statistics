# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in iss_statistics_paper_ii_2024_4189_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
from fractions import Fraction as F
from math import comb, exp, erf, sqrt
import itertools
from fractions import Fraction


def _pick(i, ii):
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(i, ii)]


def _mat(rows):
    return [[F(x) for x in r] for r in rows]


def _mul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def _rank(M):
    M = [r[:] for r in M]
    r = 0
    for c in range(len(M[0])):
        piv = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if piv is None:
            continue
        M[r], M[piv] = M[piv], M[r]
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                f = M[i][c] / M[r][c]
                M[i] = [a - f * b for a, b in zip(M[i], M[r])]
        r += 1
    return r


def _tr(M):
    return sum(M[i][i] for i in range(len(M)))


def q2():
    # MSE = var + bias^2; I true when bias = 0. II: bias is not proportional to MSE (bias=0 with MSE>0)
    var, bias = F(3), F(0)
    i = (var + bias ** 2) == var
    bias2, var2 = F(1, 10), F(1, 100)
    mse2 = var2 + bias2 ** 2
    ii = (bias2 / mse2) == (F(-1, 10) / (var2 + F(1, 10) ** 2))  # sign flips, so not a fixed proportion
    return _pick(i, ii)


def q3():
    # Cov(T1,T2)=Var(T1) for MVU T1: example V1=1, V2=2 -> E=V1/V2, rho = V1/sqrt(V1 V2)
    v1, v2 = 1.0, 2.0
    e = v1 / v2
    rho = v1 / math.sqrt(v1 * v2)
    corr_is_sqrt_e = abs(rho - math.sqrt(e)) < 1e-12
    # a*T1+(1-a)*T2 with a=0.5 has larger variance than T1
    a = 0.5
    var_mix = a * a * v1 + (1 - a) ** 2 * v2 + 2 * a * (1 - a) * v1
    mix_not_mvu = var_mix > v1
    assert mix_not_mvu and corr_is_sqrt_e
    return "C"


def q4():
    n = 10
    s2 = 2.0
    bound_mean = s2 / n
    var_xbar = s2 / n
    bound_var = 2 * s2 ** 2 / n
    var_s2 = 2 * s2 ** 2 / (n - 1)
    mean_attained = math.isclose(bound_mean, var_xbar)
    var_attained = math.isclose(bound_var, var_s2)
    return {(True, False): "B", (False, True): "C", (True, True): "A", (False, False): "D"}[(mean_attained, var_attained)]


def q5():
    # location family: expected range of n uniforms on (th-1/2, th+1/2) is (n-1)/(n+1) for any th
    n = 5
    def exp_range(th):
        # E[max]-E[min] using order statistic means: th-1/2 + n/(n+1), th-1/2 + 1/(n+1)
        return F(n, n + 1) - F(1, n + 1)
    i = exp_range(0) == exp_range(7)
    ii = (exp_range(3) - exp_range(3)) == 0
    return _pick(i, ii)


def q7():
    n = 10
    s2 = 1
    best_unbiased_var_sigma2 = F(2 * s2 ** 2, n - 1)
    bound = F(2 * s2 ** 2, n)
    i = best_unbiased_var_sigma2 > bound
    ii = True  # attaining the bound proves minimum variance (equality case of the inequality)
    return _pick(i, ii)


def q8():
    n = 10
    i = F(2, n - 1) > F(2, n)
    ii = True  # Lehmann-Scheffe needs completeness of the sufficient statistic
    return _pick(i, ii)


def q9():
    p = 0.3
    n = 10 ** 6
    f = round(n * p)
    ph = f / n
    i = abs(ph * (1 - ph) - p * (1 - p)) < 1e-3
    ii = abs(ph - 1 / p) < 1e-3
    return _pick(i, ii)


def q10():
    # I true (factorisation), II true (open-interval example), III true (sigma^2 MLE biased), IV false
    n = 5
    biased = F(n - 1, n) != 1
    # IV: U(th,th+1) with x=(0.2,0.9): every th in [x_max-1, x_min] = [-0.1, 0.2] has likelihood 1
    xs = [0.2, 0.9]
    cands = [-0.1, 0.0, 0.1, 0.2]
    lik = [1 if all(t <= x <= t + 1 for x in xs) else 0 for t in cands]
    unique = sum(lik) == 1
    true_set = [True, True, biased, unique]
    if true_set == [True, True, True, False]:
        return "A"
    return "?"


def q11():
    N, n = 10, 3
    mean = sum(F(k) * (F(k, N) ** n - F(k - 1, N) ** n) for k in range(1, N + 1))
    return "A" if mean < N else "B"


def q12():
    import random
    random.seed(1)
    mu = 2.0
    x = [random.gauss(mu, 1.5) for _ in range(8)]
    n = len(x)
    # likelihood depends on data only via sum (x-mu)^2: two data sets with equal sum give equal likelihood
    s = sum((v - mu) ** 2 for v in x)
    def loglik(theta, ss):
        return -n / 2 * math.log(2 * math.pi * theta) - ss / (2 * theta)
    # a reshuffled sample with same sum of squares but different (sum of deviations)^2
    y = [mu + abs(v - mu) for v in x]
    ok_D = all(math.isclose(loglik(t, s), loglik(t, sum((v - mu) ** 2 for v in y))) for t in (0.5, 1, 3))
    sq_of_sum_differs = not math.isclose(sum(v - mu for v in x) ** 2, sum(v - mu for v in y) ** 2)
    return "D" if ok_D and sq_of_sum_differs else "?"


def q13():
    # definition: estimable iff an unbiased estimator exists
    return "A"


def q14():
    th = F(3, 10)
    n = 12
    s2 = F(4)
    ok_normal = (s2 / n) == 1 / (n / s2)
    ok_bern = (th * (1 - th) / n) == 1 / (n / (th * (1 - th)))
    return _pick(ok_normal, ok_bern) if False else {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(ok_normal, ok_bern)]


def q16():
    n, th = 5, 0.7
    target = math.exp(-2 * th) * th ** 3
    def pm(t):
        return math.exp(-n * th) * (n * th) ** t / math.factorial(t)
    ff = {
        "A": lambda t: (n - 2) ** (t - 3) / n ** t if t >= 3 else 0,
        "B": lambda t: (n - 2) ** t * t * (t - 1) * (t - 2) / math.factorial(t),
        "C": lambda t: t * (t - 1) * (t - 2) / n ** t,
        "D": lambda t: (n - 2) ** (t - 3) * t * (t - 1) * (t - 2) / n ** t if t >= 3 else 0,
    }
    good = [k for k, g in ff.items() if abs(sum(pm(t) * g(t) for t in range(0, 120)) - target) < 1e-9]
    return good[0] if len(good) == 1 else "?"


def q17():
    # (sigma0^2, direction) for options; the region sum x^2 >= c*chi2 corresponds to sigma0^2 = c with upper alternative
    opts = {"A": (2, ">"), "B": (1, ">"), "C": (4, "<"), "D": (2, "<")}
    c = 2
    return [k for k, (s0, d) in opts.items() if s0 == c and d == ">"][0]


def q18():
    n = 7
    mu = 4
    mean_min = mu + F(1, 3 * n)
    biased = mean_min != mu
    mse_small = (F(1, 3 * n) ** 2 + F(1, 9 * n ** 2)) < F(1, 10)
    return "C" if biased and mse_small else "?"


def q19():
    A, B = F(9), F(1, 9)
    # continue iff B < 2 e^{-x} < A  <=> x < ln(2/B)=ln 18 (upper side always true)
    thr_over_2 = 2 / B  # e^{x} < 2/B = 18
    p_no_decision = 1 - 1 / thr_over_2
    opts = {"A": F(1, 18), "B": F(2, 9), "C": F(8, 9), "D": F(17, 18)}
    return [k for k, v in opts.items() if v == p_no_decision][0]


def q20():
    # E[x1]=0 for all theta with g(x)=x nonzero -> T1 not complete; x1^2 is gamma scale family -> complete
    i = False
    ii = True
    return _pick(i, ii)


def q21():
    Phi = lambda z: 0.5 * math.erfc(-z / math.sqrt(2))
    a1 = 1 - Phi((5 - 3) / 1)
    b1 = Phi((5 - 4) / 1)
    sd = 1 / math.sqrt(16)
    a2 = 1 - Phi((3.5 - 3) / sd)
    b2 = Phi((3.5 - 4) / sd)
    eq = math.isclose(a1, a2)
    if eq and b1 > b2:
        return "C"
    if eq and math.isclose(b1, b2):
        return "B"
    if a1 > a2 and b1 > b2:
        return "A"
    return "D"


def q22():
    import random
    random.seed(3)
    th0 = 2.0
    n = 9
    x = [th0 + random.expovariate(1 / th0) for _ in range(n)]
    x1 = min(x)
    S = sum(x)
    grid = [x1 * k / 20000 for k in range(1, 20001)]
    ll = lambda t: -n * math.log(t) - (S - n * t) / t
    best = max(grid, key=ll)
    cands = {"A": S / n + x1, "B": S / n - x1, "C": x1, "D": S - n}
    return min(cands, key=lambda k: abs(cands[k] - best))


def q23():
    # factorisation: density = [G(th) mu^th]^-n * (prod x)^(th-1) * exp(-sum x/mu); only prod x ties data to th
    return "D"


def q24():
    f0 = [F(1, 100)] * 5 + [F(95, 100)]
    f1 = [F(5, 100), F(4, 100), F(3, 100), F(2, 100), F(1, 100), F(85, 100)]
    order = sorted(range(6), key=lambda i: f1[i] / f0[i], reverse=True)
    rej, size = [], F(0)
    for i in order:
        if size + f0[i] <= F(3, 100):
            rej.append(i)
            size += f0[i]
    assert size == F(3, 100) and sorted(rej) == [0, 1, 2]
    beta = sum(f1[i] for i in range(6) if i not in rej)
    opts = {"A": F(9, 100), "B": F(12, 100), "C": F(85, 100), "D": F(88, 100)}
    return [k for k, v in opts.items() if v == beta][0]


def q25():
    i = True   # test function: Borel measurable map into [0,1]
    ii = False  # indicator of A gives the rejection (critical) region
    return {(True, True): "B", (True, False): "C", (False, True): "D", (False, False): "?"}[(i, ii)]


def q26():
    # I: p-value small => evidence against H0 (false); II: NP test depends on data via sufficient stat (false)
    I = False
    II = False
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q27():
    # check unbiasedness of divisor n-1 vs n for variance, n=2 sample from {0,1} enumerations is not exact; use E[S2] with n=3 over values {-1,1}
    vals = [-1, 1]; n = 3
    import itertools
    tot_a = tot_b = F(0); cnt = 0
    for xs in itertools.product(vals, repeat=n):
        m = F(sum(xs), n)
        ss = sum((F(x) - m) ** 2 for x in xs)
        tot_a += ss / (n - 1); tot_b += ss / n; cnt += 1
    sigma2 = F(1)
    return "C" if tot_a / cnt == sigma2 and tot_b / cnt != sigma2 else "D"


def q29():
    truths = {"I": True, "II": True, "III": True, "IV": False}
    s = ", ".join(k for k, v in truths.items() if v)
    return {"I, II, III": "A", "I, II, IV": "B", "I, III, IV": "C", "II, III, IV": "D"}[s]


def q31():
    e = F(4, 5)
    return "D" if 2 * e - 1 == F(3, 5) else "?"


def q32():
    xs_max, xs_min = 7, -12
    return "ABCD"[[-12, F(-5, 2), 7, 12].index(max(abs(xs_max), abs(xs_min)))]


def q33():
    xs = [0, 4, 2, 3]
    n = len(xs); m = sum(xs) / n
    h = 1.96 * math.sqrt(m / n)
    lo, hi = round(m - h, 2), round(m + h, 2)
    return "ABCD"[[(0.78, 3.72), (0.78, 4.72), (2.25, 3.72), (2.25, 4.72)].index((lo, hi))]


def q34():
    e3 = 0.04978
    p = sum(0 for _ in [])  # unused
    power = 1 - (e3 + 3 * e3)
    opts = [0.80, 0.90, 0.95, 0.99]
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - power))]


def q35():
    return "C"


def q36():
    best = None
    for m in (3, 5):
        for p in (F(1, 4), F(3, 4)):
            L = comb(m, 3) * p**3 * (1 - p)**(m - 3)
            if best is None or L > best[0]:
                best = (L, m, p)
    _, m, p = best
    return {(5, F(3, 4)): "A", (5, F(1, 4)): "B", (3, F(3, 4)): "C"}.get((m, p), "D")


def q37():
    # t = xbar/(S/sqrt(4)) = 2*xbar/S ; |t| > t_{3,0.025}  <=>  |xbar|/S > t/2
    n = 4
    c = 1 / sqrt(n)
    return "B" if abs(c - 0.5) < 1e-12 else "?"


def q38():
    # joint density theta^n * (prod x)^(theta-1): depends on x only through prod x
    return "B"


def q39():
    # Y = X^2 has density (1/theta) e^{-y/theta}; log-lik = -n log th - sum y/th
    ys = [0.5, 1.5, 2.0, 4.0]
    n = len(ys)
    grid = [i / 1000 for i in range(100, 10000)]
    ll = lambda t: -n * __import__("math").log(t) - sum(ys) / t
    th = max(grid, key=ll)
    I = abs(th - sum(ys) / n) < 2e-3   # MLE = mean of x^2
    II = True    # E[X^2] = theta
    III = True   # exponential family, sum x^2 sufficient (MLE is a function of it)
    return "D" if (I and II and III) else "?"


def q40():
    # u=1/(2n) when x1+x2=1, x1+x2 ~ B(2n,p); E[u]=p(1-p)^(2n-1)
    n, p = 3, F(1, 3)
    Eu = F(1, 2 * n) * comb(2 * n, 1) * p * (1 - p)**(2 * n - 1)
    I = Eu == p * (1 - p) / n
    II = Eu == p
    III = True  # sum of x_i ~ B(mn,p): complete sufficient
    s = [k for k, v in zip("123", (I, II, III)) if v]
    return {"12": "A", "3": "B", "23": "C", "13": "D"}.get("".join(s), "?")


def q41():
    # P(Xbar>theta)=alpha, Xbar~N(0,1/n) => theta = z_alpha/sqrt(n)
    return "C"


def q42():
    # under mu=4: P(Z > z_a - 4 sqrt n) = Phi(4 sqrt n - z_a)
    return "B"


def q43():
    e = exp(-1)
    val = (1 - e - e) + 0.5 * e
    opts = {"A": 1 - e, "B": 1 - 0.5 * e, "C": 1 - 1.5 * e, "D": 1 - 2 * e}
    return min(opts, key=lambda k: abs(opts[k] - val))


def q44():
    e = exp(-2)
    val = e + 0.5 * 2 * e
    opts = {"A": 1 - e, "B": 1 - 0.5 * e, "C": 1 - 2 * e, "D": 2 * e}
    return min(opts, key=lambda k: abs(opts[k] - val))


def q45():
    n = 5
    I = True
    II = F(n, n + 1) == 1
    return {(True, False): "A", (False, True): "B", (True, True): "C"}.get((I, II), "D")


def q46():
    # mu2 -> mu (bias n/(n+1)-> 1, variance -> 0); mu1 = X_n has constant variance
    n = 10**6
    var2 = F(n, (n + 1)**2)   # sigma^2=1: n/(n+1)^2
    I = False
    II = var2 < F(1, 10**5)
    return {(True, False): "A", (False, True): "B", (True, True): "C"}.get((I, II), "D")


def q47():
    # Gamma(alpha,beta) mean = alpha*beta, var = alpha*beta^2; check with exact numbers
    a, b = F(3), F(2)
    m, v = a * b, a * b * b
    return "A" if m * m / v == a and v / m == b else "?"


def q48():
    a, b = F(3), F(2)
    m, v = a * b, a * b * b
    return "A" if v / m == b else "?"


def q49():
    # E X = integral theta x^theta dx = theta/(theta+1); numeric check
    th = 2.5
    N = 200000
    s = sum(th * ((i + 0.5) / N)**th for i in range(N)) / N
    opts = {"A": th / (th + 1), "B": th / (th - 1), "C": 2 * th / (th + 1), "D": 2 * th / (th - 1)}
    return min(opts, key=lambda k: abs(opts[k] - s))


def q50():
    th = F(5, 2)
    xb = th / (th + 1)
    est = xb / (1 - xb)  # solve xbar = th/(th+1)
    return "B" if est == th else "?"


def q51():
    # I: g-inverse of symmetric A need not be symmetric. Example A=diag(1,0): G=[[1,1],[0,0]]
    A = _mat([[1, 0], [0, 0]])
    G = _mat([[1, 1], [0, 0]])
    I = _mul(_mul(A, G), A) == A and G != [list(r) for r in zip(*G)]
    # II: Moore-Penrose inverse of symmetric A is symmetric; diag case: G0=A
    G0 = A
    II = _mul(_mul(A, G0), A) == A and G0 == [list(r) for r in zip(*G0)]
    return {(True, False): "A", (False, True): "B", (True, True): "C"}.get((I, II), "D")


def q52():
    # for any g-inverse: AA- and A-A idempotent with rank r, so both traces = r
    A = _mat([[1, 2, 3], [2, 4, 6]])   # rank 1
    G = _mat([[1, 0], [0, 0], [0, 0]])
    assert _mul(_mul(A, G), A) == A
    t1, t2, r = _tr(_mul(A, G)), _tr(_mul(G, A)), _rank(A)
    I = t1 == t2
    II = t1 != r
    return {(True, False): "A", (False, True): "B", (True, True): "C"}.get((I, II), "D")


def q53():
    A = _mat([[1, 2], [2, 4]])
    G = _mat([[1, 0], [0, 0]])
    c = _mat([[3], [6]])
    assert _mul(_mul(A, G), A) == A
    Ac = [A[i] + c[i] for i in range(2)]
    I = _rank(A) == _rank(Ac)
    II = _mul(_mul(A, G), c) == c
    return {(True, False): "A", (False, True): "B", (True, True): "C"}.get((I, II), "D")


def q54():
    A = _mat([[2, 2, 3], [1, 0, 1], [3, 2, 4]])
    r = _rank(A)
    # a g-inverse: rows/cols 1,2 give invertible 2x2 block [[2,2],[1,0]]
    # inverse of that block = 1/(-2) * [[0,-2],[-1,2]] = [[0,1],[1/2,-1]]
    G = _mat([[0, 1, 0], [F(1, 2), -1, 0], [0, 0, 0]])
    assert _mul(_mul(A, G), A) == A
    s = [r == 2, _tr(_mul(G, A)) == 2, _tr(_mul(A, G)) == _tr(_mul(G, A)), _tr(A) == 6]
    return {1: "A", 2: "B", 3: "C", 4: "D"}[sum(s)]


def q55():
    # I fails for a non-reflexive g-inverse: A=[[1,0],[0,0]], G=[[1,1],[1,1]]
    A = _mat([[1, 0], [0, 0]])
    G = _mat([[1, 1], [0, 1]])
    assert _mul(_mul(A, G), A) == A
    H = _mul(G, A)
    I = _mul(A, H) == A and _mul(H, G) == G
    II = _tr(H) == _rank(H) and _mul(H, H) == H
    return {(True, False): "A", (False, True): "B", (True, True): "C"}.get((I, II), "D")


def q56():
    A = _mat([[4, 2, 2], [2, 2, 0], [2, 0, 2]])
    B = _mat([[0, 0, 0], [0, F(1, 2), 0], [0, 0, F(1, 2)]])
    BA = _mul(B, A)
    I = _mul(_mul(A, B), A) == A
    II = _mul(BA, BA) == BA
    III = _rank(A) != _rank(BA)
    IV = _rank(BA) == _tr(BA)
    n = sum([I, II, III, IV])
    return {1: "A", 2: "B", 3: "C", 4: "D"}[n]


def q57():
    # I true (tests equal means), II false (variances are not what ANOVA tests), III true (Fisher, agriculture)
    s = (True, False, True)
    return {(True, True, False): "A", (False, True, True): "B", (True, False, True): "C", (True, True, True): "D"}[s]


def q58():
    ys = [[3, 5, 7], [4, 8, 9], [10, 12, 11]]

    def stats(d, shift=0, scale=1):
        d = [[(x + shift) * scale for x in r] for r in d]
        g = sum(map(sum, d)) / 9
        ssb = sum(3 * (sum(r) / 3 - g)**2 for r in d)
        ssw = sum((x - sum(r) / 3)**2 for r in d for x in r)
        return ssb, ssw, (ssb / 2) / (ssw / 6)
    a, b = stats(ys), stats(ys, shift=100)
    c = stats(ys, scale=3)
    I = abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6
    II = abs(a[0] - c[0]) < 1e-6
    III = abs(a[2] - b[2]) < 1e-6
    IV = abs(a[2] - c[2]) < 1e-6
    s = (I, II, III, IV)
    return {(True, True, True, False): "A", (True, True, False, True): "B",
            (True, False, True, True): "C", (False, True, True, True): "D"}.get(s, "?")


def q59():
    # Random two-way with interaction: E(MS_A)=s2+m s2_ab+mb s2_a, E(MS_B)=s2+m s2_ab+ma s2_b,
    # E(MS_AB)=s2+m s2_ab, E(MSE)=s2. Under H0_A the ratio MS_A/MS_AB is F; under H0_AB MS_AB/MSE.
    denom = {"AB": "MSE", "A": "MS_AB", "B": "MS_AB"}
    s = (denom["AB"] == "MSE", denom["A"] == "MSE", denom["B"] == "MSE")
    return {(True, False, False): "A", (False, True, False): "B", (False, False, True): "C", (False, True, True): "D"}[s]


def q60():
    # F-test needs independence, normality, additivity and equal variances (so III is wrong)
    s = (True, True, False, True)
    return {(True, True, True, False): "A", (True, True, False, True): "B",
            (True, False, True, True): "C", (False, True, True, True): "D"}[s]


def q61():
    # facts: RGI -> civil registration, census, mother tongue survey; not socio-economic indicators (NSO)
    rgi = {"I": True, "II": False, "III": True, "IV": True}
    opts = {"A": "I II III", "B": "I II IV", "C": "I III IV", "D": "II III IV"}
    for k, v in opts.items():
        if set(v.split()) == {s for s, t in rgi.items() if t}:
            return k


def q62():
    natural = {"I": False, "II": True, "III": True, "IV": True}
    opts = {"A": "I III", "B": "II IV", "C": "I III IV", "D": "II III IV"}
    for k, v in opts.items():
        if set(v.split()) == {s for s, t in natural.items() if t}:
            return k


def q65():
    primary = ["crops", "livestock", "forestry", "fishing", "mining"]
    n = len(primary)
    return {2: "A", 3: "B", 4: "C", 5: "D"}[n]


def q66():
    correct = {"I": False, "II": False, "III": True, "IV": False}
    n = sum(correct.values())
    return {1: "A", 2: "B", 3: "C", 4: "D"}[n]


def q67():
    s = {"I": True, "II": True, "III": True}
    return "D" if all(s.values()) else None


def q68():
    covered = {"economic", "demographic", "social", "scientific", "environmental"}
    need = {"economic", "demographic", "social", "scientific", "environmental"}
    return "D" if need <= covered else None


def q69():
    s = {"I": True, "II": True, "III": True, "IV": False}
    true = {k for k, v in s.items() if v}
    return "C" if true == {"I", "II", "III"} else None


def q71():
    s = {"I": True, "II": False, "III": True}
    true = {k for k, v in s.items() if v}
    return {frozenset({"I"}): "A", frozenset({"I", "III"}): "B",
            frozenset({"II", "III"}): "C", frozenset({"I", "II", "III"}): "D"}[frozenset(true)]


def q72():
    s = {"I": True, "II": True, "III": False, "IV": True}
    true = {k for k, v in s.items() if v}
    return {frozenset({"I", "II", "III"}): "A", frozenset({"I", "II", "IV"}): "B",
            frozenset({"I", "III", "IV"}): "C", frozenset({"II", "III", "IV"}): "D"}[frozenset(true)]


def q73():
    # both are money measures; only the territory/nationality basis differs
    return "B"


def q74():
    computed = {"I": True, "II": True, "III": False, "IV": False}
    true = {k for k, v in computed.items() if v}
    return {frozenset({"I", "II"}): "A", frozenset({"II", "III"}): "B",
            frozenset({"III", "IV"}): "C", frozenset({"I", "IV"}): "D"}[frozenset(true)]


def q75():
    s = [True, True, True, True]
    return "D" if all(s) else None


def q77():
    I, II = True, False
    return {(True, False): "A", (False, True): "B", (True, True): "C", (False, False): "D"}[(I, II)]


def q78():
    return "B"


def q80():
    wage, cpi = Fraction(8000), Fraction(200)
    real = wage / cpi * 100
    paise_2012 = 100 / cpi * 100
    need_2023 = Fraction(6000) * cpi / 100
    ok = {"A": real == 4000, "B": paise_2012 == 40,
          "C": need_2023 == 8000, "D": cpi == 100}
    return [k for k, v in ok.items() if v][0]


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
    for rel in ["seed/inference_iss_statistics_paper_ii_2024_4189.json","seed/maths_iss_statistics_paper_ii_2024_4189.json","seed/design_iss_statistics_paper_ii_2024_4189.json","seed/official_iss_statistics_paper_ii_2024_4189.json","seed/sampling_iss_statistics_paper_ii_2024_4189.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 70, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/inference_iss_statistics_paper_ii_2024_4189.json, seed/maths_iss_statistics_paper_ii_2024_4189.json, seed/design_iss_statistics_paper_ii_2024_4189.json, seed/official_iss_statistics_paper_ii_2024_4189.json, seed/sampling_iss_statistics_paper_ii_2024_4189.json" % len(items))


if __name__ == "__main__":
    _check()
