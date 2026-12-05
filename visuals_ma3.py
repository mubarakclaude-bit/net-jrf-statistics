# -*- coding: utf-8 -*-
"""Visuals for maths-t3 (quadratic forms), seed/lesson_ma3.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
th = np.arange(0, 361, 5); u = np.radians(th); xs, ys = np.cos(u), np.sin(u)
q = lambda a, b, c: a * xs**2 + 2 * b * xs * ys + c * ys**2
pd, ind, sd = q(2, 1, 2), q(1, 0, -4), q(1, 1, 1)
assert pd.min() > 0 and ind.min() < 0 < ind.max() and sd.min() > -1e-9 and abs(sd[th == 135][0]) < 1e-9
VIS["s1"] = [chart("slices", "line", "Q on the unit circle: three shapes",
    "Three curves of the form value around the unit circle from 0 to 360 degrees. The positive definite one stays between 1 and 3; the indefinite x² − 4y² swings from 1 to -4 and crosses zero; the semidefinite (x+y)² touches zero at 135 and 315 degrees but never goes below.",
    th, [series("2x² + 2xy + 2y² (positive definite)", pd), series("x² − 4y² (indefinite)", ind, "alt"), series("(x + y)² (semidefinite)", sd, "aux")],
    at=1, xlab="direction (degrees)", ylab="Q(x, y)", hline=[{"y": 0}],
    caption="Positive definite never reaches zero. Indefinite crosses it. Semidefinite touches zero and turns back, at the flat direction (1, −1).")]
mats = [("diag(2,3)", np.diag([2, 3])), ("diag(−2,−3)", np.diag([-2, -3])), ("diag(2,−3)", np.diag([2, -3])), ("diag(2,0)", np.diag([2, 0])), ("[[2,1],[1,2]]", np.array([[2, 1], [1, 2]]))]
P, N, Z = [], [], []
for _, a in mats:
    e = np.linalg.eigvalsh(a); P.append(int((e > 1e-9).sum())); N.append(int((e < -1e-9).sum())); Z.append(int((abs(e) <= 1e-9).sum()))
assert (P, N, Z) == ([2, 0, 1, 1, 2], [0, 2, 1, 0, 0], [0, 0, 0, 1, 0])
VIS["s2"] = [chart("inertia-bars", "bar", "Inertia (p, n, z) of five matrices",
    "Grouped bars for five matrices showing how many positive, negative and zero eigenvalues each has: diag(2,3) is (2,0,0), diag(-2,-3) is (0,2,0), diag(2,-3) is (1,1,0), diag(2,0) is (1,0,1), and [[2,1],[1,2]] is (2,0,0).",
    [1, 2, 3, 4, 5], [series("positive", P), series("negative", N, "alt"), series("zero", Z, "aux")], at=2, xlabels=[m for m, _ in mats], ymin=0, ymax=2.5, ylab="count of eigenvalues",
    caption="Each bar triple is the inertia. The last matrix has the same triple as the first, although its eigenvalues are 1 and 3 and not 2 and 3.")]
A3 = np.array([[2, -1, 0], [-1, 2, -1], [0, -1, 2]]); D = [round(np.linalg.det(A3[:k, :k])) for k in (1, 2, 3)]; assert D == [2, 3, 4]
VIS["s3"] = [steps("sylvester-run", "Sylvester's criterion on a 3 × 3 matrix",
    "Three steps computing the leading minors 2, 3 and 4 of a tridiagonal matrix with 2 on the diagonal and -1 beside it, all positive, so it is positive definite.",
    [("Top-left 1 × 1", "Just the first entry.", "Δ₁ = %d" % D[0]), ("Top-left 2 × 2", None, "Δ₂ = %d" % D[1]), ("Whole matrix", None, "Δ₃ = %d" % D[2]),
     ("All positive: positive definite", "Check against the eigenvalues: %s." % np.round(np.linalg.eigvalsh(A3), 3).tolist(), None)], at=0,
    caption="Use the top-left minors in this order. The matrix is [[2,−1,0],[−1,2,−1],[0,−1,2]].")]
VIS["s5"] = [anatomy("spectral-q", "Q after the orthogonal change of axes",
    "Q of x equals y transpose Lambda y, which is lambda 1 y1 squared plus lambda 2 y2 squared; for [[2,1],[1,2]] the eigenvalues are 1 and 3.",
    [("xᵀAx", "the form in the original axes", "dim"), ("=", None, None), ("1·y₁² + 3·y₂²", "eigenvalues 1 and 3 as coefficients", "ac"), ("with", None, None), ("y = Qᵀx", "rotated axes, no stretching", "ok")], at=0,
    caption="The signs of the coefficients are the signs of the eigenvalues, which is the inertia. For this matrix: %s." % np.round(np.linalg.eigvalsh(np.array([[2, 1], [1, 2]])), 6).tolist())]
Bm = np.array([[0, 0], [0, -1]]); Am = np.array([[0, 1], [1, 0]])
assert np.linalg.det(Bm) == 0 and Bm[0, 0] == 0
VIS["s7"] = [compare("minor-trap", "Leading minors alone mislead for semidefinite",
    "Two matrices. [[0,1],[1,0]] has leading minors 0 and -1 and eigenvalues -1 and 1: indefinite. [[0,0],[0,-1]] has leading minors 0 and 0, both non-negative, yet eigenvalues -1 and 0: it is negative semidefinite, so non-negative leading minors do not mean positive semidefinite.",
    [("[[0,1],[1,0]]", "bad", ["Δ₁ = 0, Δ₂ = %d" % round(np.linalg.det(Am)), "Eigenvalues %s" % np.round(np.linalg.eigvalsh(Am)).astype(int).tolist(), "Indefinite"]),
     ("[[0,0],[0,−1]]", "och", ["Δ₁ = 0, Δ₂ = %d" % round(np.linalg.det(Bm)), "Leading minors are all ≥ 0", "Eigenvalues %s: negative semidefinite, not positive" % np.round(np.linalg.eigvalsh(Bm)).astype(int).tolist()])],
    at=2, caption="Non-negative leading minors do not prove positive semidefinite. Test every principal minor, or use the eigenvalues.")]
write("seed/lesson_ma3.json", VIS, "1.1", "visuals added: sign slices, inertia bars, Sylvester run, spectral anatomy, minor trap; computed with numpy.")
