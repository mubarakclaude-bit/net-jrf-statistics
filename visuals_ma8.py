# -*- coding: utf-8 -*-
"""Visuals for maths-t8 (g-inverses), seed/lesson_ma8.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
VIS = {}
A = np.array([[1, 0], [0, 0]])
def checks(G):
    return (np.array_equal(A @ G @ A, A), np.array_equal(G @ A @ G, G), np.array_equal((A @ G).T, A @ G), np.array_equal((G @ A).T, G @ A))
Gs = [np.array([[1, 0], [0, 0]]), np.array([[1, 5], [0, 0]]), np.array([[1, 0], [0, 7]])]
ck = [checks(G) for G in Gs]; assert ck == [(1, 1, 1, 1), (1, 1, 0, 1), (1, 0, 1, 1)] or [tuple(map(bool, c)) for c in ck] == [(True,) * 4, (True, True, False, True), (True, False, True, True)]
assert np.allclose(np.linalg.pinv(A), Gs[0])
yn = lambda b: "yes" if b else "no"
def col(G, c, tone, name):
    return ("G = %s%s" % (G.tolist(), name), tone, ["AGA = A: %s" % yn(c[0]), "GAG = G: %s" % yn(c[1]), "AG symmetric: %s" % yn(c[2]), "GA symmetric: %s" % yn(c[3])])
VIS["s2"] = [compare("g-inverse-ladder", "Three inverses of A = [[1,0],[0,0]], and how many conditions each meets",
    "Three columns for candidate matrices G. [[1,0],[0,0]] meets all four Penrose conditions and is the Moore-Penrose inverse. [[1,5],[0,0]] meets the first two but AG is not symmetric: reflexive only. [[1,0],[0,7]] meets only AGA = A: a plain generalised inverse.",
    [col(Gs[0], ck[0], "ok", " (Moore–Penrose)"), col(Gs[1], ck[1], "ac", " (reflexive)"), col(Gs[2], ck[2], "och", " (g-inverse)")],
    at=2, caption="All three satisfy AGA = A, so all are generalised inverses. Each extra condition removes freedom, and with all four, one matrix is left.")]
VIS["s4"] = [anatomy("penrose", "The four Penrose equations, grouped by what they say",
    "Four conditions: AGA = A and GAG = G say G behaves like an inverse; AG and GA symmetric say the two products are orthogonal projections.",
    [("AGA = A", "(1) G undoes A on A's own outputs", "ac"), (" ", None, None), ("GAG = G", "(2) A undoes G on G's outputs", "ac"), (" ", None, None),
     ("(AG)ᵀ = AG", "(3) AG projects orthogonally onto Col(A)", "ok"), (" ", None, None), ("(GA)ᵀ = GA", "(4) GA projects orthogonally onto Row(A)", "ok")], at=0,
    caption="The first pair gives inverse-like behaviour. The second pair is what makes G unique: it forces the projections to be orthogonal.")]
rng = np.random.default_rng(3); xv = np.arange(1, 7); X = np.column_stack([np.ones(6), xv]); y = np.array([1.2, 1.9, 3.4, 3.8, 5.3, 5.6])
bh = np.linalg.pinv(X) @ y; fit = X @ bh; res = y - fit; assert np.allclose(X.T @ res, 0, atol=1e-9)
VIS["s10"] = [chart("ls-fit", "scatter", "Least squares as a projection",
    "Six points with the fitted line y = %.3f + %.3f x from the Moore-Penrose solution. The residuals are orthogonal to the columns of X: their sum is %.1e and their sum weighted by x is %.1e." % (bh[0], bh[1], abs(res.sum()), abs(res @ xv)),
    xv, [series("data y", y), series("fit XX⁺y", fit, "alt")], at=1, xlab="x", ylab="y",
    caption="XX⁺y is the point of the column space closest to y. The leftover y − XX⁺y is orthogonal to both columns of X: sum of residuals = %.0e, sum of x·residual = %.0e." % (round(res.sum(), 12), round(res @ xv, 12)))]
P = X @ np.linalg.pinv(X); ev = np.sort(np.linalg.eigvalsh((P + P.T) / 2)); assert np.allclose(P @ P, P) and np.allclose(ev, [0] * 4 + [1] * 2)
VIS["s6"] = [chart("projector-eigs", "bar", "Eigenvalues of XX⁺ for a 6 × 2 matrix X",
    "Bar chart of the six eigenvalues of the projection XX⁺: four equal 0 and two equal 1, so it is idempotent with rank 2.",
    [1, 2, 3, 4, 5, 6], [series("eigenvalue", ev)], at=1, xlab="eigenvalue number", ylab="value", ymin=0, ymax=1.2,
    caption="A symmetric idempotent matrix has only 0 and 1 as eigenvalues. The number of 1s is the rank, here 2 (the trace %.0f)." % np.trace(P))]
B = np.array([[1, 2], [2, 4]]); assert round(np.linalg.det(B.T @ B)) == 0
Af = np.array([[1, 0], [1, 1], [0, 1]]); Ar = Af.T
assert np.allclose(np.linalg.pinv(Af), np.linalg.inv(Af.T @ Af) @ Af.T) and np.allclose(Ar @ np.linalg.pinv(Ar), np.eye(2))
VIS["s6"].append(compare("which-formula", "Which formula for A⁺, by rank",
    "Three columns: full column rank uses the inverse of A transpose A times A transpose; full row rank uses A transpose times the inverse of A A transpose; rank deficient needs the Penrose equations or SVD, because for [[1,2],[2,4]] the determinant of A transpose A is 0.",
    [("Full column rank", "ac", ["A⁺ = (AᵀA)⁻¹Aᵀ", "A⁺A = I", "Example: 3 × 2 [[1,0],[1,1],[0,1]]"]),
     ("Full row rank", "ok", ["A⁺ = Aᵀ(AAᵀ)⁻¹", "AA⁺ = I", "Example: its 2 × 3 transpose"]),
     ("Rank deficient", "bad", ["Neither formula works", "[[1,2],[2,4]]: det(AᵀA) = %d" % round(np.linalg.det(B.T @ B)), "Use the four equations or the SVD"])],
    at=2, caption="Check the rank before you pick the formula. (AᵀA)⁻¹Aᵀ on a rank-deficient matrix asks for an inverse that does not exist."))
write("seed/lesson_ma8.json", VIS, "1.1", "visuals added: g-inverse ladder, Penrose anatomy, least squares fit, projector eigenvalues, formula by rank; computed with numpy.")
