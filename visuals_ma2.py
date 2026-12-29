# -*- coding: utf-8 -*-
"""Visuals for maths-t2 (eigenvalues), seed/lesson_ma2.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
A = np.array([[2, 1], [1, 2]]); w = np.linalg.eigvalsh(A); assert list(np.round(w)) == [1, 3]
th = np.arange(0, 181, 5); turn = []
for t in th:
    v = np.array([np.cos(np.radians(t)), np.sin(np.radians(t))]); u = A @ v
    d = np.degrees(np.arctan2(u[1], u[0])) - t; turn.append((d + 180) % 360 - 180)
turn = np.array(turn); assert abs(turn[list(th).index(45)]) < 1e-9 and abs(turn[list(th).index(135)]) < 1e-9
VIS["s0"] = [chart("turning-angle", "line", "How far A turns each direction, A = [[2,1],[1,2]]",
    "Line chart of the angle by which A turns a unit vector against the vector's own angle from 0 to 180 degrees. The turn is zero at 45 degrees and 135 degrees, the two eigenvector directions, and peaks near %.1f degrees in between." % np.abs(turn).max(),
    th, [series("angle turned by A (degrees)", turn)], at=0, xlab="direction of v (degrees)", ylab="turn (degrees)",
    marks=[{"x": 45, "label": "eigenvector, λ = 3"}, {"x": 135, "label": "eigenvector, λ = 1"}], hline=[{"y": 0, "label": "no turn"}],
    caption="An eigenvector is a direction where the curve touches zero: A scales it and does not turn it. Every other direction is rotated.")]
lam = np.linspace(-0.5, 4.5, 51); pl = lam**2 - 4 * lam + 3
assert np.trace(A) == 4 and round(np.linalg.det(A)) == 3
VIS["s1"] = [chart("char-poly", "line", "p(λ) = λ² − 4λ + 3 for A = [[2,1],[1,2]]",
    "Parabola of the characteristic polynomial crossing zero at lambda 1 and lambda 3, with minimum value -1 at lambda 2.",
    lam, [series("p(λ)", pl)], at=1, xlab="λ", ylab="p(λ)", marks=[{"x": 1, "label": "λ = 1"}, {"x": 3, "label": "λ = 3"}], hline=[{"y": 0}],
    caption="The roots are the eigenvalues. They sum to the trace 4 and multiply to the determinant 3.")]
B = np.array([[1, 1], [0, 1]]); gm = lambda M_, l: 2 - np.linalg.matrix_rank(M_ - l * np.eye(2))
assert gm(B, 1) == 1 and gm(A, 1) == 1 and gm(A, 3) == 1
VIS["s3"] = [compare("diag-or-not", "Two matrices, same size: one diagonalises, one does not",
    "Two columns. A = [[2,1],[1,2]] has distinct eigenvalues 1 and 3, each with one eigenvector, so it is diagonalisable. B = [[1,1],[0,1]] has eigenvalue 1 twice but only one independent eigenvector, so it is not.",
    [("A = [[2,1],[1,2]]", "ok", ["Eigenvalues 1 and 3: two distinct roots", "AM = GM = 1 for each", "2 independent eigenvectors: diagonalisable"]),
     ("B = [[1,1],[0,1]]", "bad", ["Eigenvalue 1 repeated: AM = 2", "GM = nullity of B − I = %d" % gm(B, 1), "Only 1 independent eigenvector: not diagonalisable"])],
    at=1, caption="Repeated roots are where you must count the eigenspace. Distinct roots never need the check.")]
A2 = A @ A; assert (A2 == [[5, 4], [4, 5]]).all() and not (A2 - 4 * A + 3 * np.eye(2)).any()
VIS["s5"] = [steps("ch-check", "Cayley–Hamilton checked on A = [[2,1],[1,2]]",
    "Four steps: write the characteristic polynomial, compute A squared, compute 4A and 3I, and combine them to get the zero matrix.",
    [("Characteristic polynomial", None, "p(λ) = λ² − 4λ + 3"), ("Square the matrix", None, "A² = %s" % A2.tolist()),
     ("The other two terms", None, "4A = %s,  3I = %s" % ((4 * A).tolist(), (3 * np.eye(2, dtype=int)).tolist())),
     ("Combine", "Every entry cancels.", "A² − 4A + 3I = %s" % (A2 - 4 * A + 3 * np.eye(2, dtype=int)).tolist())], at=1)]
inv = (np.trace(A) * np.eye(2) - A) / np.linalg.det(A); assert np.allclose(inv, np.linalg.inv(A))
VIS["s7"] = [anatomy("inv-anatomy", "The 2 × 2 inverse from Cayley–Hamilton",
    "A inverse equals trace(A) times I minus A, all divided by det(A); for A = [[2,1],[1,2]] this gives [[2,-1],[-1,2]] divided by 3.",
    [("A⁻¹", "the inverse", "dim"), ("=", None, None), ("(tr(A)·I − A)", "for this A: [[2,−1],[−1,2]]", "ac"), ("/", None, None), ("det(A)", "must be non-zero: 3 here", "ok")], at=2,
    caption="Rearranging A² − tr(A)A + det(A)I = 0 gives this. Check: it equals %s." % np.round(inv, 4).tolist())]
t = np.arange(0, 11); s1 = 0.5**t; s2 = 1.2**t; s3 = (-0.8)**t
VIS["s11"] = [chart("lambda-powers", "line", "What repeated updates do to one eigen-direction",
    "Three curves over 10 updates: lambda 0.5 shrinks towards zero, lambda 1.2 grows to about 6.2, and lambda -0.8 shrinks while alternating sign.",
    t, [series("λ = 0.5", s1), series("λ = 1.2", s2, "alt"), series("λ = −0.8", s3, "aux")], at=1, xlab="update number t", ylab="λᵗ",
    caption="Size below 1 shrinks, size above 1 grows, a negative sign alternates. After 10 updates: 0.5 gives %.4f, 1.2 gives %.2f, −0.8 gives %.3f." % (s1[-1], s2[-1], s3[-1]))]
write("seed/lesson_ma2.json", VIS, "1.10", "visuals added: turning-angle chart, char poly, multiplicity compare, CH check, inverse anatomy, eigen powers; computed with numpy.")
