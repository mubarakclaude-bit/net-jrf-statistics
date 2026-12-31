# -*- coding: utf-8 -*-
"""Visuals for maths-t16 (trace, determinant, inverse), seed/lesson_ma16.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
from visuals_ma_common import *
VIS = {}
A = np.array([[1, 2], [0, 1]]); B = np.array([[1, 0], [3, 1]]); AB, BA = A @ B, B @ A
assert np.trace(AB) == np.trace(BA) and not (AB == BA).all()
VIS["s13"] = [compare("trace-cyclic", "tr(AB) = tr(BA), while AB ≠ BA",
    "Two columns for A = [[1,2],[0,1]] and B = [[1,0],[3,1]]. AB = [[7,2],[3,1]] and BA = [[1,2],[3,7]] are different matrices but both have trace 8.",
    [("AB", "ac", [mat(AB), "trace = %d" % np.trace(AB), "diagonal: %s" % np.diag(AB).tolist()]), ("BA", "och", [mat(BA), "trace = %d" % np.trace(BA), "diagonal: %s" % np.diag(BA).tolist()])],
    at=1, caption="The traces agree because both are the sum of all aᵢⱼbⱼᵢ. The matrices differ, so trace equality never means matrix equality.")]
A3 = np.array([[2, 1, 0], [1, 3, 1], [0, 1, 4.]]); cc = np.linspace(-2, 2, 41); d2 = [np.linalg.det(c * A3[:2, :2]) for c in cc]; d3 = [np.linalg.det(c * A3) for c in cc]
assert np.allclose(d2, cc**2 * np.linalg.det(A3[:2, :2])) and np.allclose(d3, cc**3 * np.linalg.det(A3))
VIS["s3"] = [chart("det-scaling", "line", "det(cA) against c: c² for a 2 × 2 matrix, c³ for a 3 × 3",
    "Two curves for c from -2 to 2. For the 2 by 2 matrix [[2,1],[1,3]] with determinant 5 the determinant of cA is 5c squared, always at least zero. For the 3 by 3 matrix with determinant %.0f it is %.0f c cubed, which changes sign with c." % (np.linalg.det(A3), np.linalg.det(A3)),
    cc, [series("n = 2: det(cA) = c²·det A, det A = 5", d2), series("n = 3: det(cA) = c³·det A, det A = %.0f" % np.linalg.det(A3), d3, "alt")], at=1, xlab="c", ylab="det(cA)",
    caption="The exponent is the size n, not 1. Doubling a 3 × 3 matrix multiplies its determinant by 8: here %.0f becomes %.0f." % (np.linalg.det(A3), np.linalg.det(2 * A3)))]
A2 = np.array([[1, 2], [3, 5]]); B2 = np.array([[2, 1], [1, 1]]); Ai, Bi = np.linalg.inv(A2), np.linalg.inv(B2); good = np.linalg.inv(A2 @ B2)
assert np.allclose(good, Bi @ Ai) and not np.allclose(good, Ai @ Bi)
rd = lambda M: mat([[F(round(v)) for v in row] for row in np.round(M)])
from fractions import Fraction as F
VIS["s5"] = [compare("inverse-order", "(AB)⁻¹ = B⁻¹A⁻¹, not A⁻¹B⁻¹, for A = [[1,2],[3,5]], B = [[2,1],[1,1]]",
    "Two columns. B inverse times A inverse equals the true inverse of AB, [[-11, 8],[... ]] shown in full; A inverse times B inverse does not.",
    [("B⁻¹A⁻¹", "ok", ["= %s" % rd(Bi @ Ai), "(AB)⁻¹ = %s" % rd(good), "Equal: correct"]), ("A⁻¹B⁻¹", "bad", ["= %s" % rd(Ai @ Bi), "(AB)⁻¹ = %s" % rd(good), "Not equal: wrong order"])],
    at=2, caption="Undo the last step first: put on socks, then shoes; take off shoes, then socks.")]
VIS["s5"][0]["alt"] = "Two columns for A = [[1,2],[3,5]] and B = [[2,1],[1,1]]. B inverse times A inverse equals the inverse of AB; A inverse times B inverse is a different matrix."
E = np.array([[4, 1], [2, 3.]]); ev = np.linalg.eigvals(E); ev = sorted(ev.real, reverse=True); assert abs(sum(ev) - np.trace(E)) < 1e-9 and abs(ev[0] * ev[1] - np.linalg.det(E)) < 1e-9 and np.allclose(ev, [5, 2])
VIS["s8"] = [anatomy("eig-identities", "Trace and determinant from the eigenvalues, A = [[4,1],[2,3]]",
    "For A = [[4,1],[2,3]] the eigenvalues are 5 and 2: their sum 7 is the trace, and their product 10 is the determinant.",
    [("λ₁ + λ₂", "%.0f + %.0f = %.0f" % (ev[0], ev[1], sum(ev)), "ac"), ("=", None, None), ("tr(A)", "4 + 3 = %d" % np.trace(E), "ok"), ("   and   ", None, None),
     ("λ₁ · λ₂", "%.0f × %.0f = %.0f" % (ev[0], ev[1], ev[0] * ev[1]), "ac"), ("=", None, None), ("det(A)", "4·3 − 1·2 = %.0f" % np.linalg.det(E), "ok")], at=0,
    caption="Two numbers from the matrix are enough to find both eigenvalues of a 2 × 2: they are the roots of λ² − tr(A)λ + det(A).")]
M3 = np.array([[2, 0, 1], [1, 3, 2], [1, 1, 2]]); d = round(np.linalg.det(M3)); assert d == 6
Cf = np.zeros((3, 3), int)
for i in range(3):
    for j in range(3): Cf[i, j] = round((-1)**(i + j) * np.linalg.det(np.delete(np.delete(M3, i, 0), j, 1)))
adj = Cf.T; inv = adj / d; assert np.allclose(M3 @ inv, np.eye(3)) and np.allclose(inv, np.linalg.inv(M3))
VIS["s7"] = [steps("adjugate-run", "Inverse by adjugate: A = [[2,0,1],[1,3,2],[1,1,2]]",
    "Four steps: compute det(A), compute the nine cofactors with checkerboard signs, transpose to get the adjugate, divide by the determinant, and check A times the result is I.",
    [("Determinant first", "If it is zero, stop: no inverse.", "det(A) = %d" % d), ("Nine cofactors", "Each is a 2 × 2 minor with the sign (−1)^(i+j).", "C = %s" % mat(Cf)),
     ("Transpose to get the adjugate", None, "adj(A) = Cᵀ = %s" % mat(adj)), ("Divide by the determinant", None, "A⁻¹ = %s" % mat([[F(int(v), d) for v in row] for row in adj])),
     ("Check", "A·A⁻¹ should be the identity.", "A·A⁻¹ = %s" % mat(np.round(M3 @ inv).astype(int)))], at=0)]
write("seed/lesson_ma16.json", VIS, "1.10", "visuals added: trace cyclic, determinant scaling, inverse order, eigenvalue identities, adjugate run; computed with numpy.")
