# -*- coding: utf-8 -*-
"""Visuals for maths-t14 (linear systems, RREF), seed/lesson_ma14.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
from visuals_ma_common import *
VIS = {}
rk = np.linalg.matrix_rank
Aug = [[1, 1, 1, 6], [2, 1, -1, 1], [1, 2, 3, 14]]
R, log, piv = rref(Aug)
sol = np.linalg.solve(np.array(Aug)[:, :3].astype(float), np.array(Aug)[:, 3].astype(float)); assert [R[i][3] for i in range(3)] == [1, 2, 3] and np.allclose(sol, [1, 2, 3])
items = [("Augmented matrix [A | b]", None, mat(Aug))] + [(op, None, mat(M)) for op, M in log[:6]] + [("Read the answer", "Three pivots in the first three columns, no contradictory row. Unique solution.", "x = %s, y = %s, z = %s" % tuple(fs(R[i][3]) for i in range(3)))]
VIS["s2"] = [steps("rref-run", "Gauss–Jordan on a 3 × 3 system, one row operation per step",
    "Row operations take the augmented matrix [[1,1,1,6],[2,1,-1,1],[1,2,3,14]] to the identity with solution column 1, 2, 3, giving x = 1, y = 2, z = 3.",
    items, at=2, caption="Each step changes the matrix and not the solution set. The first %d of %d operations are shown; the rest finish the clean-up to the identity: final RREF %s." % (min(6, len(log)), len(log), mat(R)))]
sy = [("a unique solution", [[1, 1, 3], [1, -1, 1]]), ("infinitely many", [[1, 1, 3], [2, 2, 6]]), ("no solution", [[1, 1, 3], [1, 1, 5]])]
rr = [(rk(np.array(m)[:, :2]), rk(np.array(m))) for _, m in sy]; assert rr == [(2, 2), (1, 1), (1, 2)]
VIS["s4"] = [compare("three-outcomes", "The three outcomes of Ax = b, read from two ranks",
    "Three columns for 2 unknowns. x+y=3 with x-y=1: rank A = rank [A|b] = 2 = n, unique. x+y=3 with 2x+2y=6: ranks both 1, below n = 2, infinitely many. x+y=3 with x+y=5: rank A = 1 but rank [A|b] = 2, no solution.",
    [("Unique", "ok", ["x + y = 3, x − y = 1", "rank A = %d, rank [A|b] = %d, n = 2" % rr[0], "Equal, and equal to n: one solution (x, y) = (2, 1)"]),
     ("Infinitely many", "och", ["x + y = 3, 2x + 2y = 6", "rank A = %d, rank [A|b] = %d, n = 2" % rr[1], "Equal, but less than n: one free variable"]),
     ("None", "bad", ["x + y = 3, x + y = 5", "rank A = %d, rank [A|b] = %d, n = 2" % rr[2], "Rank jumps: the row reduces to 0 = 2"])],
    at=1, caption="Compare rank(A) with rank([A|b]) first, then rank(A) with n.")]
xs = np.linspace(0, 5, 51); cases = [("unique", (1, 1, 3), (1, -1, 1)), ("infinitely many", (1, 1, 3), (2, 2, 6)), ("none", (1, 1, 3), (1, 1, 5))]
ln = lambda c: (c[2] - c[0] * xs) / c[1]
pt = np.linalg.solve(np.array([[1, 1], [1, -1]], float), [3, 1]); assert np.allclose(pt, [2, 1])
fr = [frame("unique: lines cross", [ln(cases[0][1]), ln(cases[0][2])], "x + y = 3 and x − y = 1 cross at (%.0f, %.0f). Rank A = rank [A|b] = 2." % tuple(pt)),
      frame("infinitely many: same line", [ln(cases[1][1]), ln(cases[1][2])], "x + y = 3 and 2x + 2y = 6 are one line. Rank A = rank [A|b] = 1 < 2: every point on it solves both."),
      frame("none: parallel lines", [ln(cases[2][1]), ln(cases[2][2])], "x + y = 3 and x + y = 5 never meet. rank A = 1, rank [A|b] = 2.")]
VIS["s10"] = [chart("geometry", "line", "Two equations in two unknowns: crossing, coinciding, parallel",
    "Animated chart of two lines in the x-y plane over x from 0 to 5. First they cross at (2,1): one solution. Then they coincide: infinitely many. Then they are parallel: none.",
    xs, [series("first equation", fr[0]["series"][0]["y"]), series("second equation", fr[0]["series"][1]["y"], "alt")], at=0, xlab="x", ylab="y", ymin=-2, ymax=5, frames=fr, ms=2200,
    caption="Press play. A solution is a point on every line at once. One crossing point, a whole shared line, or no shared point at all.")]
n_ = 5; A5 = np.array([[1, 0, 2, 0, 1], [0, 1, 1, 0, 3], [1, 1, 3, 0, 4]]); rA = rk(A5); assert rA == 2
VIS["s6"] = [anatomy("nullity", "Free variables = unknowns − rank",
    "dim Null(A) equals n minus rank(A); for a 3 by 5 matrix of rank %d this is 5 − %d = %d free variables." % (rA, rA, n_ - rA),
    [("dim Null(A)", "free variables = %d here" % (n_ - rA), "ok"), ("=", None, None), ("n", "columns (unknowns) = %d" % n_, "ac"), ("−", None, None), ("rank(A)", "pivots = %d (row 3 is row 1 + row 2)" % rA, "ac")], at=1,
    caption="The 3 × 5 matrix [[1,0,2,0,1],[0,1,1,0,3],[1,1,3,0,4]] has rank %d, so Ax = 0 has a %d-dimensional set of solutions." % (rA, n_ - rA))]
write("seed/lesson_ma14.json", VIS, "1.1", "visuals added: Gauss-Jordan run, three outcomes, solution geometry, nullity anatomy; exact RREF.")
