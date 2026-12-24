#!/usr/bin/env python3
"""Checks the formulas printed on the concept cards (teach/cards-*.txt), exactly where possible and by enumeration otherwise.
Standard library only. Run: python verify_concept_cards.py"""
import itertools, math, random
from fractions import Fraction as F
bad = []
def ok(name, a, b=True, tol=1e-9):
    good = (a == b) if isinstance(b, bool) or isinstance(a, F) else abs(a - b) <= tol
    print(('PASS ' if good else 'FAIL ') + name)
    if not good: bad.append((name, a, b))
C = math.comb
mean = lambda v: sum(v) / F(len(v)) if all(isinstance(x, (int, F)) for x in v) else sum(v) / len(v)
def pv(v): m = mean(v); return mean([(x - m) ** 2 for x in v])
def mat(A, B): return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]
def det(A):
    if len(A) == 1: return A[0][0]
    return sum((-1) ** j * A[0][j] * det([r[:j] + r[j + 1:] for r in A[1:]]) for j in range(len(A)))
def integ(f, a, b, n=20000):
    h = (b - a) / n; return h / 3 * (f(a) + f(b) + sum(f(a + i * h) * (4 if i % 2 else 2) for i in range(1, n)))

# --- probability
p, n, lam = F(3, 10), 5, 2.0
B = {k: C(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)}
m = sum(k * v for k, v in B.items()); v = sum(k * k * x for k, x in B.items()) - m * m
ok('binomial mean np, variance npq', (m, v) == (n * p, n * p * (1 - p)))
ok('X(2) of 6 uniforms has mean 2/7', integ(lambda x: x * math.factorial(6) / (1 * math.factorial(4)) * x * (1 - x) ** 4, 0, 1), 2 / 7, 1e-8)
# random sum: N in {0,1,2} , X in {1,3}, enumerated
PN, X = {0: F(1, 4), 1: F(1, 4), 2: F(1, 2)}, [1, 3]
S = {}
for k, q in PN.items():
    for xs in itertools.product(X, repeat=k): S[sum(xs)] = S.get(sum(xs), 0) + q / 2 ** k
ES = sum(s * q for s, q in S.items()); VS = sum(s * s * q for s, q in S.items()) - ES ** 2
EN = sum(k * q for k, q in PN.items()); VN = sum(k * k * q for k, q in PN.items()) - EN ** 2
ok('random sum: E = E(N)E(X), Var = E(N)Var(X) + Var(N)E(X)^2', (ES, VS) == (EN * mean(X), EN * pv(X) + VN * mean(X) ** 2))
q_, r_ = F(1, 6), F(5, 6)
ok('taking turns: first player p/(1 - r)', q_ / (1 - r_ * r_), F(6, 11))
A, D = {1, 2, 3}, {3, 4}
ok('exactly one = P(A)+P(B)-2P(AB)', len(A ^ D), len(A) + len(D) - 2 * len(A & D))
ok('two dice: a sum s <= 7 has s-1 ways', all(sum(a + b == s for a in range(1, 7) for b in range(1, 7)) == s - 1 for s in range(2, 8)))
ok('gamma integral', integ(lambda x: x ** 2 * math.exp(-1.5 * x), 0, 60), math.gamma(3) / 1.5 ** 3, 1e-7)
# --- inference
al, be = .05, .1
ok('SPRT bounds straddle 1', (1 - be) / al > 1 > be / (1 - al))
O, E_ = [18, 22, 20], [20, 20, 20]
ok('chi-square shortcut', sum((o - e) ** 2 / e for o, e in zip(O, E_)), sum(o * o / e for o, e in zip(O, E_)) - 60)
a, b, c, d = 10, 20, 30, 25; N = a + b + c + d
cells = [(a, a + b, a + c), (b, a + b, b + d), (c, c + d, a + c), (d, c + d, b + d)]
ok('2x2 shortcut', sum((o - F(r * k, N)) ** 2 / F(r * k, N) for o, r, k in cells), F(N * (a * d - b * c) ** 2, (a + b) * (c + d) * (a + c) * (b + d)))
# --- maths, multivariate
J = [[5, 2, 2], [2, 5, 2], [2, 2, 5]]
ok('aI + bJ determinant a^(n-1)(a+nb)', det(J), 3 ** 2 * (3 + 3 * 2))
def adj(A): k = len(A); return [[(-1) ** (i + j) * det([r[:i] + r[i + 1:] for q, r in enumerate(A) if q != j]) for j in range(k)] for i in range(k)]
ok('|adj A| = |A|^(n-1)', det(adj([[2, 1, 0], [1, 3, 1], [0, 1, 4]])), det([[2, 1, 0], [1, 3, 1], [0, 1, 4]]) ** 2)
r12, r13, r23 = .6, .5, .3
r2 = (r12 ** 2 + r13 ** 2 - 2 * r12 * r13 * r23) / (1 - r23 ** 2); pc = (r13 - r12 * r23) / math.sqrt((1 - r12 ** 2) * (1 - r23 ** 2))
ok('multiple correlation agrees with 1-(1-r12^2)(1-r13.2^2)', r2, 1 - (1 - r12 ** 2) * (1 - pc ** 2))
# --- regression
x, y = [1, 2, 3, 4, 6], [2, 3, 5, 4, 8]; mx, my = sum(x) / 5, sum(y) / 5
sxx = sum((u - mx) ** 2 for u in x); sxy = sum((u - mx) * (w - my) for u, w in zip(x, y)); syy = sum((w - my) ** 2 for w in y)
sse = syy - sxy ** 2 / sxx; R2 = 1 - sse / syy; t2 = (sxy / sxx) ** 2 / (sse / 3 / sxx)
ok('F = (R2/p)/((1-R2)/(n-p-1)) = t^2', R2 / ((1 - R2) / 3), t2)
ok('R2 = r^2', R2, sxy ** 2 / sxx / syy)
def adjr(sse, k): return 1 - (sse / (5 - k - 1)) / (syy / 4)
ok('adjusted R2 rises exactly when |t| > 1', all((adjr(sse / (1 + t * t / 2), 2) > adjr(sse, 1)) == (t > 1) for t in (.5, .9, 1.1, 2)))
# --- nonparametric, by complete enumeration
n1, n2 = 3, 4; U = [sum(s) - n1 * (n1 + 1) // 2 for s in itertools.combinations(range(1, 8), n1)]
ok('Mann-Whitney mean and variance', (mean(U), pv(U)) == (F(n1 * n2, 2), F(n1 * n2 * (n1 + n2 + 1), 12)))
W = [sum(i + 1 for i in range(5) if s >> i & 1) for s in range(32)]
ok('signed-rank mean and variance', (mean(W), pv(W)) == (F(5 * 6, 4), F(5 * 6 * 11, 24)))
seqs = set(itertools.permutations('AAABB')); ok('mean number of runs', mean([1 + sum(s[i] != s[i + 1] for i in range(4)) for s in seqs]), F(2 * 3 * 2, 5) + 1)
rk = [3, 1, 2, 5, 4]; ok('Spearman shortcut', 1 - F(6 * sum((i + 1 - z) ** 2 for i, z in enumerate(rk)), 5 * 24), sum((i + 1 - 3) * (z - 3) for i, z in enumerate(rk)) / F(10))
# --- design
blocks = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5)]
NN = [[sum(i in bl and j in bl for bl in blocks) for j in range(7)] for i in range(7)]
ok("|NN'| = rk(r-lambda)^(v-1) on the Fano plane", det(NN), 3 * 3 * 2 ** 6)
def rbd_sse(M):
    t, b = len(M), len(M[0]); g = F(sum(map(sum, M)), t * b); rm = [F(sum(r), b) for r in M]; cm = [F(sum(c), t) for c in zip(*M)]
    return sum((M[i][j] - rm[i] - cm[j] + g) ** 2 for i in range(t) for j in range(b))
M = [[None, 7, 9, 6], [5, 8, 6, 7], [6, 9, 9, 4]]; t, b = 3, 4
T, Bk = 7 + 9 + 6, 5 + 6; G = sum(z for r in M for z in r if z is not None); xh = F(t * T + b * Bk - G, (t - 1) * (b - 1))
f = lambda z: rbd_sse([[z] + M[0][1:]] + M[1:]); ok('missing-plot value minimises SSE', f(xh) < min(f(xh + F(1, 50)), f(xh - F(1, 50))))
# --- sampling, by complete enumeration
Y = [2, 5, 7, 12]; Nn, nn = 4, 2; Sq = pv(Y) * F(4, 3); ss = [F(sum(s), 2) for s in itertools.combinations(Y, 2)]
ok('SRSWOR variance', pv(ss), (1 - F(nn, Nn)) * Sq / nn)
wr = [F(sum(s), 2) for s in itertools.product(Y, repeat=2)]; ok('SRSWR variance (N-1)S^2/(Nn), ratio (N-n)/(N-1)', pv(wr) == (Nn - 1) * Sq / (Nn * nn) and pv(ss) / pv(wr) == F(2, 3))
pr = [F(1, 10), F(2, 10), F(3, 10), F(4, 10)]; tot = sum(Y)
HH = [((Y[i] / pr[i] + Y[j] / pr[j]) / 2, pr[i] * pr[j]) for i in range(4) for j in range(4)]
eh = sum(z * w for z, w in HH); ok('Hansen-Hurwitz mean and variance', eh == tot and sum((z - tot) ** 2 * w for z, w in HH) == sum(q * (u / q - tot) ** 2 for u, q in zip(Y, pr)) / 2)
line = list(range(1, 13)); sy = pv([mean(line[s::4]) for s in range(4)]); st = 0
for h in range(3): st += pv(line[4 * h:4 * h + 4]) / F(9)
ok('linear trend: stratified <= systematic <= SRS', st <= sy <= (1 - F(3, 12)) * pv(line) * F(12, 11) / 3)
# --- stochastic
def solve(A, bb):
    k = len(A); Q = [list(map(F, r)) + [F(z)] for r, z in zip(A, bb)]
    for i in range(k):
        s = next(r for r in range(i, k) if Q[r][i]); Q[i], Q[s] = Q[s], Q[i]; Q[i] = [z / Q[i][i] for z in Q[i]]
        for r in range(k):
            if r != i: Q[r] = [u - Q[r][i] * w for u, w in zip(Q[r], Q[i])]
    return [r[-1] for r in Q]
def ruin(pp, NN_): # P(reach N first)
    k = NN_ - 1; A = [[(1 if i == j else 0) - (pp if j == i + 1 else 0) - (1 - pp if j == i - 1 else 0) for j in range(k)] for i in range(k)]
    return solve(A, [pp if i == k - 1 else 0 for i in range(k)]), solve(A, [1] * k)
h, D_ = ruin(F(1, 2), 5); ok('fair game: i/N and duration i(N-i)', h == [F(i, 5) for i in range(1, 5)] and D_ == [i * (5 - i) for i in range(1, 5)])
rr = F(3, 2); ok('unfair game', ruin(F(2, 5), 5)[0] == [(1 - rr ** i) / (1 - rr ** 5) for i in range(1, 5)])
rho = .6; ok('M/M/1 L and L_q', abs(sum(k * (1 - rho) * rho ** k for k in range(400)) - rho / (1 - rho)) + abs(sum((k - 1) * (1 - rho) * rho ** k for k in range(1, 400)) - rho ** 2 / (1 - rho)), 0, 1e-9)
# --- time series
ph, th = .6, .4; psi = [1] + [ph ** (j - 1) * (ph + th) for j in range(1, 400)]; chk = [1]
for j in range(1, 400): chk.append(ph * chk[-1] + (th if j == 1 else 0))
ok('ARMA(1,1) psi weights', max(abs(u - w) for u, w in zip(psi, chk)), 0)
f1, f2 = .5, .3; r1 = f1 / (1 - f2); r2_ = f1 * r1 + f2
ok('AR(2) Yule-Walker inverse', abs(r1 * (1 - r2_) / (1 - r1 ** 2) - f1) + abs((r2_ - r1 ** 2) / (1 - r1 ** 2) - f2), 0)
sp = lambda w: 1 / (2 * math.pi) / (1 - 2 * ph * math.cos(w) + ph ** 2); ok('the AR(1) spectrum integrates to gamma0', integ(sp, -math.pi, math.pi), 1 / (1 - ph ** 2), 1e-7)
ok('MA(1): |rho1| <= 1/2', max(z / 100 / (1 + (z / 100) ** 2) for z in range(-500, 501)) <= .5)
print('\n%s' % ('ALL CARD FORMULAS PASS' if not bad else 'FAILED: %s' % bad)); raise SystemExit(bool(bad))
