# -*- coding: utf-8 -*-
"""Checks every new number in the Markov-chain additions to stochastic-t1, t2, t3, t4, t6 and t7.

Run from the repository root: python verify_markov_chains_2.py
Exact fractions are used wherever the quantity is rational; infinite-state results are checked on their defining
equations and against truncated sums or large finite barriers."""
import io
import json
import math
from fractions import Fraction as F
from itertools import product
from math import comb

OK = []


def check(label, cond):
    assert cond, label
    OK.append(label)


def mul(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def powers(P, top):
    R = [[F(int(i == j)) for j in range(len(P))] for i in range(len(P))]
    for n in range(top + 1):
        yield n, R
        R = mul(R, P)


def invariant(P, pi):
    return mul([pi], P)[0] == pi


# t1: two-state closed form
P = [[F(7, 10), F(3, 10)], [F(1, 5), F(4, 5)]]
for n, R in powers(P, 12):
    check('two-state closed form n=%d' % n, R[0][0] == F(2, 5) + F(3, 5) * F(1, 2) ** n)
    check('two-state off-diagonal n=%d' % n, R[1][0] == F(2, 5) - F(2, 5) * F(1, 2) ** n)
check('two-state p11(4)', F(2, 5) + F(3, 5) / 16 == F(7, 16))

# t1: complex eigenvalues -1/2 +- i/2
P = [[F(0), F(1), F(0)], [F(0), F(0), F(1)], [F(1, 2), F(1, 2), F(0)]]
for z in (1, complex(-0.5, 0.5), complex(-0.5, -0.5)):
    check('root of z^3 - z/2 - 1/2', abs(z ** 3 - z / 2 - 0.5) < 1e-12)
check('modulus and angle', abs(complex(-0.5, 0.5) - complex(math.cos(3 * math.pi / 4), math.sin(3 * math.pi / 4)) / math.sqrt(2)) < 1e-12)
for n, R in powers(P, 20):
    f = 0.2 + (1 / math.sqrt(2)) ** n * (0.8 * math.cos(3 * math.pi * n / 4) + 0.4 * math.sin(3 * math.pi * n / 4))
    check('complex closed form n=%d' % n, abs(float(R[0][0]) - f) < 1e-12)
    if n == 4:
        check('p11(4) = 0', R[0][0] == 0)
    if n == 3:
        check('p11(3) = 1/2', R[0][0] == F(1, 2))

# t1: symmetry on the complete graph with five vertices
P = [[F(0) if i == j else F(1, 4) for j in range(5)] for i in range(5)]
for n, R in powers(P, 10):
    check('K5 n=%d' % n, R[0][0] == F(1, 5) + F(4, 5) * F(-1, 4) ** n)

# t2: success-run chain with q_i = 1/(i+2)^2 has no invariant measure: the product of p_i tends to 1/2
r = F(1)
for i in range(400):
    r *= 1 - F(1, (i + 2) ** 2)
    check('telescoping product %d' % i, r == F(i + 3, 2 * (i + 2))) if i < 30 else None
check('product limit', abs(float(r) - 0.5) < 2e-3)

# t2: asymmetric walk on Z, two invariant measures (p = 2/3)
p, q = F(2, 3), F(1, 3)
for i in range(-6, 7):
    for lam in (lambda k: F(1), lambda k: (p / q) ** k):
        check('walk invariant measure', lam(i) == lam(i - 1) * p + lam(i + 1) * q)

# t2: detailed balance on a four-state birth-death walk
P = [[F(1, 2), F(1, 2), 0, 0], [F(1, 4), F(1, 4), F(1, 2), 0], [0, F(1, 4), F(1, 4), F(1, 2)], [0, 0, F(1, 4), F(3, 4)]]
pi = [F(1, 15), F(2, 15), F(4, 15), F(8, 15)]
check('birth-death rows', all(sum(row) == 1 for row in P))
check('birth-death detailed balance', all(pi[i] * P[i][j] == pi[j] * P[j][i] for i in range(4) for j in range(4)))
check('birth-death invariant', sum(pi) == 1 and invariant(P, pi))

# t2: doubly stochastic cycle: uniform invariant, not reversible, reversed chain is the transpose
C = [[0, F(2, 3), F(1, 3)], [F(1, 3), 0, F(2, 3)], [F(2, 3), F(1, 3), 0]]
u = [F(1, 3)] * 3
check('cycle invariant', invariant(C, u))
check('cycle not reversible', u[0] * C[0][1] != u[1] * C[1][0])
rev = [[u[j] * C[j][i] / u[i] for j in range(3)] for i in range(3)]
check('reversed cycle', rev == [list(c) for c in zip(*C)])

# t2: graph walk, triangle A B C with a pendant vertex D at C
edges = [(0, 1), (0, 2), (1, 2), (2, 3)]
deg = [sum(v in e for e in edges) for v in range(4)]
check('degrees', deg == [2, 2, 3, 1])
P = [[F(1, deg[i]) if ((i, j) in edges or (j, i) in edges) else F(0) for j in range(4)] for i in range(4)]
pi = [F(d, 8) for d in deg]
check('graph invariant', invariant(P, pi))
check('return times', [1 / x for x in pi] == [4, 4, F(8, 3), 8])

# t2: a king on a 3 x 3 board
sq = list(product(range(3), range(3)))
kdeg = {a: sum(a != b and max(abs(a[0] - b[0]), abs(a[1] - b[1])) == 1 for b in sq) for a in sq}
check('king degrees', sum(kdeg.values()) == 40 and kdeg[(0, 0)] == 3 and kdeg[(1, 1)] == 8)
check('king corner return', F(40, 3) == F(sum(kdeg.values()), kdeg[(0, 0)]))

# t2: Ehrenfest with four balls
N = 4
P = [[F(i, N) if j == i - 1 else F(N - i, N) if j == i + 1 else F(0) for j in range(N + 1)] for i in range(N + 1)]
pi = [F(comb(N, i), 2 ** N) for i in range(N + 1)]
check('Ehrenfest invariant', invariant(P, pi))
check('Ehrenfest return times', 1 / pi[0] == 16 and 1 / pi[2] == F(8, 3))
for n, R in powers(P, 9):
    if n % 2:
        check('Ehrenfest period two', R[0][0] == 0)

# t3: half-line walk with p = 3/5: h_i = (2/3)^i solves the equations, as does the constant 1
p, q = F(3, 5), F(2, 5)
for i in range(1, 12):
    for h in (lambda k: F(1), lambda k: (q / p) ** k, lambda k: F(1, 2) + F(1, 2) * (q / p) ** k):
        check('first-step solutions', h(i) == p * h(i + 1) + q * h(i - 1) and h(0) == 1)
check('minimal value from 2', (q / p) ** 2 == F(4, 9))

# t6: ruin against an infinitely rich opponent
check('ruin 3 steps', (q / p) ** 3 == F(8, 27))
N = 200
u3 = (1 - (q / p) ** 3) / (1 - (q / p) ** N)
check('finite-barrier limit favourable', abs(float(1 - u3) - 8 / 27) < 1e-12)
p, q = F(2, 5), F(3, 5)
u3 = (1 - (q / p) ** 3) / (1 - (q / p) ** N)
check('finite-barrier limit unfavourable', abs(float(1 - u3) - 1) < 1e-12)
check('mean ruin time', abs(float((3 - N * u3) / (q - p)) - 15) < 1e-9 and F(3) / (q - p) == 15)

# t6: return probabilities of the walk on Z, Z^2 and Z^3


def z1(n):
    return F(comb(2 * n, n), 4 ** n)


check('Z return in two steps', z1(1) == F(1, 2))
steps2 = [(1, 0), (-1, 0), (0, 1), (0, -1)]
for n in (1, 2, 3):
    hits = sum(1 for w in product(steps2, repeat=2 * n) if sum(a for a, b in w) == 0 and sum(b for a, b in w) == 0)
    check('Z^2 return 2n=%d' % (2 * n), F(hits, 4 ** (2 * n)) == z1(n) ** 2)
check('Z^2 two-step', z1(1) ** 2 == F(1, 4))
steps3 = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
hits = sum(1 for w in product(steps3, repeat=2) if all(sum(c) == 0 for c in zip(*w)))
check('Z^3 two-step', F(hits, 36) == F(1, 6))
# Polya's constant from G(0) = (3/pi^3) * integral of 1/(3 - cos a - cos b - cos c); Watson's closed form
G = math.sqrt(6) / (32 * math.pi ** 3) * math.gamma(1 / 24) * math.gamma(5 / 24) * math.gamma(7 / 24) * math.gamma(11 / 24)
check('Polya constant', abs((1 - 1 / G) - 0.3405373) < 1e-6)
check('Z^3 expected visits', round(G, 3) == 1.516)

# t4: expected visits when the return probability is 1/4
check('expected visits', 1 / (1 - F(1, 4)) == F(4, 3))
check('visits series', abs(sum(0.25 ** k for k in range(60)) - 4 / 3) < 1e-12)

# t4: transience test, reflecting walk with p = 2/3
p, q = F(2, 3), F(1, 3)


def y(j):
    return 1 - (q / p) ** j


for j in range(1, 15):
    rhs = p * y(j + 1) + (q * y(j - 1) if j - 1 != 0 else 0)
    check('transience equations j=%d' % j, y(j) == rhs and 0 < y(j) < 1)
check('y1 and y2', y(1) == F(1, 2) and y(2) == F(3, 4))

# t4: mean return times
P = [[F(0), F(1), F(0)], [F(1, 2), F(0), F(1, 2)], [F(1), F(0), F(0)]]
pi = [F(2, 5), F(2, 5), F(1, 5)]
check('return-time chain invariant', invariant(P, pi))
check('mean returns', [1 / x for x in pi] == [F(5, 2), F(5, 2), 5])
# first-step check for state 2: k0 = 1 + k1, k1 = 1 + k0/2, k2 = 0
k0 = F(4)
k1 = 1 + k0 / 2
check('direct first-step m2', k0 == 1 + k1 and 1 + k0 == 5)

# t7: extinction with gamma_i = 1/(i+1)^2
for i in range(1, 30):
    pi_, qi_ = F((i + 1) ** 2, i * i + (i + 1) ** 2), F(i * i, i * i + (i + 1) ** 2)
    g = F(1)
    for k in range(1, i + 1):
        g *= F(k * k, (k + 1) ** 2)
    check('gamma %d' % i, pi_ + qi_ == 1 and g == F(1, (i + 1) ** 2))
M = 200000
total = sum(1 / (j + 1) ** 2 for j in range(M)) + 1 / (M + 0.5)
check('gamma sum', abs(total - math.pi ** 2 / 6) < 1e-8)
h1 = 1 - 6 / math.pi ** 2
check('h1', round(h1, 3) == 0.392)
check('h2', round(1 - (1 + 0.25) * 6 / math.pi ** 2, 3) == 0.240)
g = [F(1, 2) ** j for j in range(80)]
check('constant case', abs(float(sum(g[3:]) / sum(g)) - 1 / 8) < 1e-12)

# t7: discrete-time queue and Burke's theorem
p, q = F(1, 4), F(3, 4)
rho = p / q
pin = [(1 - rho) * rho ** i for i in range(60)]
for i in range(50):
    check('queue detailed balance', pin[i] * p == pin[i + 1] * q)
check('down-step probability', rho * q == p)
check('Burke count', 3 * 2 == 6)
check('Burke silence', 3 * F(20, 60) == 1 and round(math.exp(-1), 3) == 0.368)
check('busy-rate contrast', round(math.exp(-5 / 3), 3) == 0.189)


# the lessons carry the checked values
def lesson(n):
    return io.open('seed/lesson_stochastic_t%d.json' % n, encoding='utf-8').read()


WANT = {1: ['7/16', 'cos(3πn/4)', '(−1/4)ⁿ'],
        2: ['(1,2,4,8)/15', '40/3', '8/3', '(i+3)/(2(i+2))'],
        3: ['4/9', 'minimal non-negative'],
        4: ['4/3', '1−(1/2)ʲ', 'm₂=5'],
        6: ['8/27', '15 steps', '0.34'],
        7: ['0.392', '0.240', '0.368']}
for n, values in WANT.items():
    text = lesson(n)
    json.loads(text)
    for v in values:
        check('lesson t%d carries %s' % (n, v), ''.join(v.split()) in ''.join(text.split()))   # spacing inside a formula does not matter

print('verify_markov_chains_2: %d checks passed' % len(OK))
