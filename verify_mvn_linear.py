#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Checks the figures of scene s18 (linear transformation of a multivariate normal) in multivariate t1."""
import json
from pathlib import Path
from fractions import Fraction as F

R = Path(__file__).resolve().parent


def mm(a, b):
    return [[sum(F(a[i][k]) * F(b[k][j]) for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def tr(a):
    return [list(r) for r in zip(*a)]


mu = [[4], [-2], [6]]
S = [[6, 1, 2], [1, 8, 4], [2, 4, 9]]
A = [[-1, 1, 1], [1, 5, 1]]
assert mm(A, mu) == [[0], [0]]
AS = mm(A, S)
assert AS == [[-3, 11, 11], [13, 45, 31]]
V = mm(AS, tr(A))
assert V == [[25, 63], [63, 269]]
det = V[0][0] * V[1][1] - V[0][1] ** 2
assert det == 25 * 269 - 63 ** 2 == 2756
B = [[1, 0, 0], [0, 0, 1]]
assert mm(B, mu) == [[4], [6]]
assert mm(mm(B, S), tr(B)) == [[6, 2], [2, 9]]
# q > p: a 3x2 map of a bivariate normal gives a singular 3x3 covariance
S2 = [[2, 1], [1, 3]]
C = [[1, 0], [0, 1], [1, 1]]
W = mm(mm(C, S2), tr(C))
d3 = (W[0][0] * (W[1][1] * W[2][2] - W[1][2] * W[2][1])
      - W[0][1] * (W[1][0] * W[2][2] - W[1][2] * W[2][0])
      + W[0][2] * (W[1][0] * W[2][1] - W[1][1] * W[2][0]))
assert W == [[2, 1, 3], [1, 3, 4], [3, 4, 7]] and d3 == 0
# exponent identity: (A'eta)' S (A'eta) = eta' (A S A') eta for a sample eta
eta = [[2], [-1]]
t = mm(tr(A), eta)
assert mm(mm(tr(t), S), t) == mm(mm(tr(eta), V), eta) == [[F(25 * 4 - 2 * 63 * 2 + 269)]]
# Var(Y1 + Y2) from the matrix = 25 + 269 + 2*63
assert 6+200+9+2*5*1+2*1*2+2*5*4 == 269
assert 25 + 269 + 2 * 63 == 420
L = json.loads((R / "seed/lesson_multivariate_t1.json").read_text(encoding="utf-8"))
assert any(b["h"].startswith("Proof that AX") for s_ in L["scenes"] for b in s_.get("blocks", []))
print("PASS: A mu = (0,0), A S A' = [[25,63],[63,269]], det 2756; subvector (X1,X3) ~ N((4,6),[[6,2],[2,9]]); q>p singular.")
