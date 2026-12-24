#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Puts teach_dense2.txt into its lessons: the remaining maths-dense passages, one relation to a line. Figures recomputed below.
Values marked "simulated" are quoted from the lessons' own verification, not run again here."""
import math, sys; sys.path.insert(0, "tools")
from fractions import Fraction as F
from teach_lib import apply_file

def near(a, b, d): assert abs(a - b) <= 0.5 * 10 ** -d + 1e-12, (a, b)
def det(m):
    m = [r[:] for r in m]; d = 1
    for i in range(len(m)):
        d *= m[i][i]
        for r in range(i + 1, len(m)):
            q = m[r][i] / m[i][i]; m[r] = [a - q * b for a, b in zip(m[r], m[i])]
    return d
near(9 / 11, .818, 3); near(19 / 21, .905, 3); assert F(4, 16 * 5) == F(1, 20)                                   # pr1
for n, v in ((2, 1.41), (5, .89), (10, .63), (30, .37)): near(2 / n ** .5, v, 2)                                 # pr10
near(1 / 4.5, .2222, 4)
a, b, n = 2, 3, 10; assert F(n * a, a + b) == 4 and F(n * a * b * (a + b + n), (a + b) ** 2 * (a + b + 1)) == 6    # pr3
near(math.exp(-5) * 5 ** 4 / 24, .1755, 4); near(.7 / .3, 2.333, 3); near(40 / 49, .816, 3); near((1e5 - 10) / (1e5 - 1), .99991, 5)   # pr5
assert F(1, 1) - F(1, 8) - (1 - F(8, 27)) == F(37, 216); near(1 - .8 ** 7, .7903, 4)                             # pr6, pr8
assert F(10) / F(1, 5) == 50 and 10 + 12 * F(4, 5) / F(3, 10) == 42                                              # sampling_t9
p = F(1)
for i in range(30): p *= 1 - F(1, (i + 2) ** 2); assert p == F(i + 3, 2 * (i + 2))                              # stochastic_t2
for i in range(1, 9): assert F(2, 3) ** i == F(3, 5) * F(2, 3) ** (i + 1) + F(2, 5) * F(2, 3) ** (i - 1)          # stochastic_t3
near(.48 * 1.44 * 3.64, 2.515968, 6)                                                                            # stochastic_t8
for s in (0, 1, 2, 3): assert (1 + F((1 + s) ** 2, 4)) ** 2 / 4 == F(25 + 20 * s + 14 * s ** 2 + 4 * s ** 3 + s ** 4, 64)
near(2.3072 / (1 - .44671), 4.17, 2); near(1.7971 / .44671, 4.02, 2); near(.05 / .9, .0556, 4); near(.1 / .95, .1053, 4)   # t11
near(243 / 1024 + .12 * 405 / 1024, .2848, 4); near(648 / 1024, .6328, 4)                                         # t12
near(1 - .015625 * 36, .4375, 4); near(.015625 / .01, 1.5625, 4); near(.05 * .95 / 9, .005278, 6)                 # t8
for f, v in ((.5, 1.3333), (.8, 2.7778), (.95, 10.2564)): near(1 / (1 - f * f), v, 4)                            # ts1
T = lambda k: [[1. if i == j else .6 if abs(i - j) == 1 else 0. for j in range(k)] for i in range(k)]
for k, v in ((2, .64), (3, .28), (4, .0496), (5, -.0512)): near(det(T(k)), v, 4)
near(12 - 7.2 * 3 ** .5, -.4708, 4)
near(.5 / .7, .7143, 4); near(.5 * .5 / .7 + .3, .6571, 4); near((.5 / .7) ** 2, .5102, 4); near(.7 / 1.49, .4698, 4)   # ts2, ts4
r = (.18, -.15, .14, .12, -.11); near(100 * sum(x * x for x in r), 10.10, 2); near(100 * 102 * sum(x * x / (100 - k) for k, x in enumerate(r, 1)), 10.57, 2)
near(1.96 * (1.4759 / 200) ** .5, .1684, 4); near(1.96 / 200 ** .5, .1386, 4)
near(.6 - 1.96 * .08, .4432, 4); near((1 - .36) ** .5 / 10, .08, 4); near((.91 / 200) ** .5, .0675, 4); near(.3 - 1.96 * (.91 / 200) ** .5, .1678, 4)   # ts3
near(.54 / .96, .5625, 4); near(math.log(3.25 / 3) + math.log(4 / 3) / 3, .1759, 4)
near(1 / .1325, 7.547, 3); near(1.35 ** 2 - 1.96, -.1375, 4); near((10 / 15) ** .5, .8165, 4); near((100 / 105) ** .5, .9759, 4)   # ts4, ts6

apply_file("teach_dense2.txt", "d75d317", "maths-dense passages set with one relation to a line, figures recomputed (teach_dense2.py).")
