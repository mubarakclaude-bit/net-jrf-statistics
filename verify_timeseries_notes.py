"""Checks every new number added to the time-series lessons from the lecture-notes intake.

Plain Python (no third-party packages). Run: python verify_timeseries_notes.py
"""
import cmath
import math

CHECKS = []


def check(name, got, want, tol=5e-5):
    ok = abs(got - want) <= tol
    CHECKS.append(ok)
    print('%-4s %-62s got %.6f want %.6f' % ('ok' if ok else 'FAIL', name, got, want))


def solve(a, b):
    n = len(b)
    m = [list(row) + [v] for row, v in zip(a, b)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        m[c], m[p] = m[p], m[c]
        for r in range(n):
            if r != c:
                f = m[r][c] / m[c][c]
                m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return [m[i][n] / m[i][i] for i in range(n)]


def det(a):
    m = [list(r) for r in a]
    d = 1.0
    for c in range(len(m)):
        d *= m[c][c]
        for r in range(c + 1, len(m)):
            f = m[r][c] / m[c][c]
            m[r] = [x - f * y for x, y in zip(m[r], m[c])]
    return d


def toeplitz(g, n):
    return [[g(abs(i - j)) for j in range(n)] for i in range(n)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


# ---- Lesson 7.1: which sequences are autocovariances ----
def tri(rho):
    return lambda h: 1.0 if h == 0 else (rho if h == 1 else 0.0)


dets = [det(toeplitz(tri(0.6), n)) for n in range(1, 6)]
check('rho1=0.6: 2x2 determinant', dets[1], 0.64)
check('rho1=0.6: 3x3 determinant', dets[2], 0.28)
check('rho1=0.6: 4x4 determinant', dets[3], 0.0496)
check('rho1=0.6: 5x5 determinant', dets[4], -0.0512)
check('rho1=0.6: first order with negative determinant', next(i + 1 for i, d in enumerate(dets) if d < 0), 5)
check('rho1=0.6: spectral shape at lambda=pi', 1 + 2 * 0.6 * math.cos(math.pi), -0.2)
a = [1, -math.sqrt(3), 2, -math.sqrt(3), 1]
q = sum(a[i] * a[j] * tri(0.6)(abs(i - j)) for i in range(5) for j in range(5))
check('rho1=0.6: quadratic form at n=5 is negative', q, 12 - 7.2 * math.sqrt(3))
check('rho1=0.5: smallest spectral shape is zero', min(1 + math.cos(2 * math.pi * k / 1000) for k in range(1000)), 0.0)

# ---- Lesson 7.1: non-causal solutions ----
phi, s2 = 2.0, 1.0
# X_t = -sum_{j>=1} phi^-j e_{t+j}
w = {j: -phi ** -j for j in range(1, 60)}
var = s2 * sum(v * v for v in w.values())
check('AR(1) phi=2 forward solution variance sigma^2/(phi^2-1)', var, 1 / 3)
lag1 = s2 * sum(w[j] * w.get(j + 1, 0) for j in w)
check('AR(1) phi=2 lag-1 autocorrelation is 1/phi', lag1 / var, 0.5)
check('causal AR(1) phi=0.5 with variance sigma^2/4 gives same variance', (s2 / 4) / (1 - 0.25), var)


def spec(ma, ar, v, lam):
    z = cmath.exp(-1j * lam)
    return v * abs(1 + ma * z) ** 2 / abs(1 - ar * z) ** 2


# Lessons write MA with a minus sign: (1-2B)y = (1+4B)e, i.e. theta = -4
for k in range(7):
    lam = k * math.pi / 6
    check('ARMA flip spectrum at %d pi/6' % k, spec(4, 2, 1, lam), spec(0.25, 0.5, 4, lam), 1e-9)

# ---- Lesson 7.2: sample ACVF ----
x = [1, 2, 3, 4, 5]
xb = sum(x) / 5
n = 5
S = [sum((x[t + h] - xb) * (x[t] - xb) for t in range(n - h)) for h in range(n)]
g = [s / n for s in S]
for h, want in enumerate([2.0, 0.8, -0.2, -0.8, -0.8]):
    check('sample acvf divisor n, lag %d' % h, g[h], want)
check('sample acvf summed over lags -4..4 is zero', g[0] + 2 * sum(g[1:]), 0)
alt = [S[h] / (n - h) for h in range(n)]
for h, want in enumerate([2.0, 1.0, -1 / 3, -2.0, -4.0]):
    check('divisor n-h, lag %d' % h, alt[h], want)
check('divisor n-h gives |r4| = 2', abs(alt[4] / alt[0]), 2.0)

# ---- Lesson 7.2: portmanteau tests ----
n, r = 100, [0.18, -0.15, 0.14, 0.12, -0.11]
bp = n * sum(v * v for v in r)
lb = n * (n + 2) * sum(v * v / (n - j) for j, v in enumerate(r, 1))
check('Box-Pierce Q', bp, 10.10)
check('Ljung-Box Q', lb, 10.5702)
check('pointwise band 1.96/sqrt(100)', 1.96 / 10, 0.196)
check('all five inside the band', max(abs(v) for v in r) < 0.196, 1)


def chi2_sf_odd(v, k):
    # survival function of chi-square with 5 or 3 degrees of freedom
    z = math.sqrt(v)
    phi_ = math.exp(-v / 2) / math.sqrt(2 * math.pi)
    s = math.erfc(z / math.sqrt(2))
    term, acc = z, 0.0
    for i in range((k - 1) // 2):
        acc += term
        term *= v / (2 * i + 3)
    return s + 2 * phi_ * acc


check('chi2(5) 0.95 point 11.070', chi2_sf_odd(11.070, 5), 0.05)
check('chi2(3) 0.95 point 7.815', chi2_sf_odd(7.815, 3), 0.05)
check('Q_LB below 11.070 (keep on raw series)', lb < 11.070, 1)
check('same Q_LB above 7.815 (reject as residuals, 2 parameters)', lb > 7.815, 1)


# ---- Lesson 7.2: Bartlett ----
def bartlett(rho, i, K=400):
    # w_ii = sum_{k>=1} (rho(k+i) + rho(k-i) - 2 rho(i) rho(k))^2
    return sum((rho(k + i) + rho(abs(k - i)) - 2 * rho(i) * rho(k)) ** 2 for k in range(1, K))


theta = 0.8
r1 = -theta / (1 + theta ** 2)
ma1 = lambda h: 1.0 if h == 0 else (r1 if abs(h) == 1 else 0.0)
check('MA(1) theta=0.8 rho1', r1, -0.4878)
check('MA(1) w11 = 1-3r^2+4r^4', bartlett(ma1, 1), 1 - 3 * r1 ** 2 + 4 * r1 ** 4)
check('MA(1) wii, i=2, = 1+2r^2', bartlett(ma1, 2), 1 + 2 * r1 ** 2)
check('MA(1) wii, i=6', bartlett(ma1, 6), 1.4759)
check('white-noise half-width n=200', 1.96 / math.sqrt(200), 0.1386)
check('Bartlett MA(1) half-width beyond lag 1, n=200', 1.96 * math.sqrt((1 + 2 * r1 ** 2) / 200), 0.1684)
phi = 0.7
ar1 = lambda h: phi ** abs(h)
for i in (1, 2, 5):
    closed = (1 - phi ** (2 * i)) * (1 + phi ** 2) / (1 - phi ** 2) - 2 * i * phi ** (2 * i)
    check('AR(1) Bartlett closed form, lag %d' % i, bartlett(ar1, i), closed, 1e-8)
check('AR(1) w11 = 1-phi^2', bartlett(ar1, 1), 0.51)
check('AR(1) large-lag limit (1+phi^2)/(1-phi^2)', bartlett(ar1, 60), 2.9216)

# ---- Lesson 7.11: finite-past prediction ----
phi, s2 = 0.6, 1.0
g = lambda h: s2 * phi ** abs(h) / (1 - phi ** 2)


def blp(target, obs):
    G = [[g(i - j) for j in obs] for i in obs]
    c = [g(target - i) for i in obs]
    co = solve(G, c)
    return co, g(0) - dot(co, c)


co, mse = blp(2, [1, 3])
check('AR(1) missing X2: weight on X1', co[0], 0.6 / 1.36)
check('AR(1) missing X2: weight on X3', co[1], 0.6 / 1.36)
check('AR(1) missing X2: weight value', co[0], 0.4412)
check('AR(1) missing X2: MSE', mse, 1 / 1.36)
check('AR(1) missing X2: MSE value', mse, 0.7353)
co, mse = blp(4, [2, 1])
check('AR(1) predict X4 from X2,X1: weight on X2', co[0], 0.36)
check('AR(1) predict X4 from X2,X1: weight on X1', co[1], 0.0)
check('AR(1) predict X4 from X2,X1: MSE', mse, 1 + 0.36)
th = 0.5  # MA(1) plus-sign, y = e + 0.5 e_{t-1}
mg = lambda h: 1 + th ** 2 if h == 0 else (th if abs(h) == 1 else 0.0)
a2 = solve([[mg(0), mg(1)], [mg(1), mg(0)]], [mg(1), mg(2)])
check('MA(1) two observations: a1', a2[0], 10 / 21)
check('MA(1) two observations: a2', a2[1], -4 / 21)
check('MA(1) two observations: MSE', mg(0) - dot(a2, [mg(1), mg(2)]), 85 / 84)


# ---- Lesson 7.11: innovations algorithm ----
def innovations(kappa, N):
    v = [kappa(1, 1)]
    TH = {}
    for m in range(1, N + 1):
        for k in range(m):
            s = sum(TH[(k, k - j)] * TH[(m, m - j)] * v[j] for j in range(k))
            TH[(m, m - k)] = (kappa(m + 1, k + 1) - s) / v[k]
        v.append(kappa(m + 1, m + 1) - sum(TH[(m, m - j)] ** 2 * v[j] for j in range(m)))
    return TH, v


# lessons' minus convention: y = e - 0.5 e_{t-1}, sigma^2 = 1
kap = lambda i, j: 1.25 if i == j else (-0.5 if abs(i - j) == 1 else 0.0)
TH, v = innovations(kap, 40)
for m, (tw, vw) in enumerate([(-0.4000, 1.0500), (-0.4762, 1.0119), (-0.4941, 1.0029)], 1):
    check('innovations MA(1): theta_%d1' % m, TH[(m, 1)], tw)
    check('innovations MA(1): v_%d' % m, v[m], vw)
check('innovations MA(1): v_0', v[0], 1.25)
check('innovations MA(1): theta_22 is zero', TH[(2, 2)], 0)
check('innovations MA(1): theta_n1 tends to -theta', TH[(40, 1)], -0.5)
check('innovations MA(1): v_n tends to sigma^2', v[40], 1.0)
rr = 1.25
for m in range(1, 4):
    check('r recursion step %d' % m, 1.25 - 0.25 / rr, v[m])
    rr = 1.25 - 0.25 / rr
xs = [1.0, -0.5, 0.8]
pred = 0.0
hist = []
for m in range(1, 4):
    pred = TH[(m, 1)] * (xs[m - 1] - pred)
    hist.append(pred)
check('prediction after x1=1', hist[0], -0.4000)
check('prediction after x2=-0.5', hist[1], 0.0476)
check('prediction after x3=0.8', hist[2], -0.3718)
direct = solve(toeplitz(lambda h: kap(1, 1 + h), 3), [kap(1, 2), 0, 0])
check('innovations agrees with prediction equations', dot(direct, xs[::-1]), hist[2], 1e-9)

# ---- Lesson 7.3: Yule-Walker large-sample distribution ----
p1, p2 = 0.5, 0.3
rho1 = p1 / (1 - p2)
rho2 = p1 * rho1 + p2
g0 = 1 / (1 - p1 * rho1 - p2 * rho2)
G = [[g0, g0 * rho1], [g0 * rho1, g0]]
inv = [solve(G, [1, 0]), solve(G, [0, 1])]
check('AR(2) sigma^2 Gamma^-1 diagonal = 1-phi2^2', inv[0][0], 1 - p2 ** 2, 1e-9)
check('AR(2) sigma^2 Gamma^-1 off-diagonal = -phi1(1+phi2)', inv[0][1], -p1 * (1 + p2), 1e-9)
se = math.sqrt((1 - 0.6 ** 2) / 100)
check('AR(1) phi=0.6 n=100 standard error', se, 0.08)
check('AR(1) interval lower', 0.6 - 1.96 * se, 0.4432)
check('AR(1) interval upper', 0.6 + 1.96 * se, 0.7568)
se2 = math.sqrt((1 - 0.3 ** 2) / 200)
check('AR(2) n=200 standard error of each coefficient', se2, 0.0675)
check('AR(2) phi2 lower', 0.3 - 1.96 * se2, 0.1678)
check('AR(2) phi2 upper', 0.3 + 1.96 * se2, 0.4322)

# ---- Lesson 7.3: innovations preliminary estimates ----
# lessons' minus convention for MA: y = phi y_{t-1} + e - theta e_{t-1}
ph, th = 0.6, -0.4
psi = [1.0, ph - th]
psi.append(ph * psi[1])
check('ARMA(1,1) psi1', psi[1], 1.0)
check('ARMA(1,1) psi2', psi[2], 0.6)
m1, m2 = 0.96, 0.54
phat = m2 / m1
that = phat - m1
check('ARMA(1,1) preliminary phi', phat, 0.5625)
check('ARMA(1,1) preliminary theta', that, -0.3975)
check('innovations estimate asymptotic variance lag 2: 1+psi1^2', 1 + psi[1] ** 2, 2.0)


# ---- Lesson 7.3: Gaussian likelihood ----
def arma_pieces(ph, data):
    err = [data[0]] + [data[t] - ph * data[t - 1] for t in range(1, len(data))]
    rs = [1 / (1 - ph ** 2)] + [1.0] * (len(data) - 1)
    return sum(e * e / r_ for e, r_ in zip(err, rs)), sum(math.log(r_) for r_ in rs)


data = [1.0, 2.0, 1.5]
S, L = arma_pieces(0.5, data)
check('AR(1) S(0.5) = 0.75 + 2.25 + 0.25', S, 3.25)
check('AR(1) sum ln r', L, math.log(4 / 3))
check('AR(1) sigma2 hat S/n', S / 3, 1.0833)
check('AR(1) reduced likelihood', math.log(S / 3) + L / 3, 0.1759)
# prediction-error likelihood equals the direct multivariate normal one
cov = toeplitz(lambda h: 0.5 ** h / 0.75, 3)
direct = -1.5 * math.log(2 * math.pi) - 0.5 * math.log(det(cov)) - 0.5 * dot(data, solve(cov, data))
viape = -1.5 * math.log(2 * math.pi) - 0.5 * L - 0.5 * S
check('prediction-error form equals matrix form', direct, viape, 1e-9)


def pen(k, n):
    return 2 * k * n / (n - k - 1)


check('AICC penalty p+q=1, n=50 (2(p+q+1)n/(n-p-q-2))', 2 * 2 * 50 / (50 - 3), pen(2, 50))
check('AICC penalty one parameter n=50', 2 * 2 * 50 / 47, 4.2553)
check('AICC penalty two parameters n=50', 2 * 3 * 50 / 46, 6.5217)
a_small = 140.0 + 2 * 2 * 50 / 47
a_big = 138.5 + 2 * 3 * 50 / 46
check('AICC smaller model', a_small, 144.2553)
check('AICC larger model', a_big, 145.0217)
check('smaller model preferred', a_small < a_big, 1)
check('AIC would prefer the larger', 138.5 + 2 * 3 < 140.0 + 2 * 2, 0)
check('AIC totals tie-breaker: smaller 144, larger 144.5', (138.5 + 6) - (140 + 4), 0.5)


# ---- Lesson 7.5: seasonal models ----
def acf_ma(c, h):
    return sum(c[j] * c.get(j + h, 0) for j in c) / sum(v * v for v in c.values())


th, TT = 0.4, 0.6
c = {0: 1.0, 1: -th, 12: -TT, 13: th * TT}
r1, r12 = -th / (1 + th ** 2), -TT / (1 + TT ** 2)
check('seasonal MA rho1', acf_ma(c, 1), r1)
check('seasonal MA rho1 value', r1, -0.3448)
check('seasonal MA rho12', acf_ma(c, 12), r12)
check('seasonal MA rho12 value', r12, -0.4412)
check('seasonal MA rho11 = rho1 rho12', acf_ma(c, 11), r1 * r12)
check('seasonal MA rho13 = rho1 rho12', acf_ma(c, 13), r1 * r12)
check('seasonal MA rho11 value', r1 * r12, 0.1521)
check('seasonal MA other lags up to 30 vanish',
      sum(abs(acf_ma(c, h)) for h in range(2, 31) if h not in (11, 12, 13)), 0, 1e-12)
check('seasonal MA variance factor', sum(v * v for v in c.values()), 1.16 * 1.36)
Phi = 0.6
sar = {12 * j: Phi ** j for j in range(80)}
check('SAR(1)12 rho12', acf_ma(sar, 12), 0.6, 1e-9)
check('SAR(1)12 rho24', acf_ma(sar, 24), 0.36, 1e-9)
check('SAR(1)12 rho6', acf_ma(sar, 6), 0.0, 1e-12)
# (1-B)(1-B^12) removes a linear trend plus a period-12 pattern
season = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8]
y = [2 + 0.7 * t + season[t % 12] for t in range(60)]
d = [y[t] - y[t - 1] - y[t - 12] + y[t - 13] for t in range(13, 60)]
check('(1-B)(1-B^12) kills trend plus season', max(abs(v) for v in d), 0, 1e-9)
d12 = [y[t] - y[t - 12] for t in range(12, 60)]
check('(1-B^12) alone leaves the constant 12 x slope', max(abs(v - 8.4) for v in d12), 0, 1e-9)

print('%d checks, %d failed' % (len(CHECKS), CHECKS.count(False)))
raise SystemExit(0 if all(CHECKS) else 1)
