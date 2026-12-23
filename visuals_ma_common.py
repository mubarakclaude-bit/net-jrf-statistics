# -*- coding: utf-8 -*-
"""Shared helpers for the maths visuals: exact RREF with a log of row operations."""
from fractions import Fraction as F

def fs(x):
    x = F(x); return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)

def mat(M):
    return "[" + ", ".join("[" + ", ".join(fs(v) for v in row) + "]" for row in M) + "]"

def rref(M):
    """Returns (final matrix, [(operation text, matrix after)], pivot columns). Exact."""
    M = [[F(v) for v in row] for row in M]; log = []; piv = []; r = 0
    for c in range(len(M[0])):
        p = next((i for i in range(r, len(M)) if M[i][c] != 0), None)
        if p is None: continue
        if p != r:
            M[r], M[p] = M[p], M[r]; log.append(("swap R%d and R%d" % (r + 1, p + 1), [row[:] for row in M]))
        if M[r][c] != 1:
            d = M[r][c]; M[r] = [v / d for v in M[r]]; log.append(("R%d / %s" % (r + 1, fs(d)), [row[:] for row in M]))
        for i in range(len(M)):
            if i != r and M[i][c] != 0:
                k = M[i][c]; M[i] = [a - k * b for a, b in zip(M[i], M[r])]
                log.append(("R%d − (%s)·R%d" % (i + 1, fs(k), r + 1), [row[:] for row in M]))
        piv.append(c); r += 1
        if r == len(M): break
    return M, log, piv
