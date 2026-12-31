# -*- coding: utf-8 -*-
"""Visuals for maths-t13 (vector spaces), seed/lesson_ma13.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
from visuals_ma_common import *
VIS = {}
rk = np.linalg.matrix_rank
sets = [("(1,0), (0,1)", np.array([[1, 0], [0, 1]]).T), ("(1,2), (2,4)", np.array([[1, 2], [2, 4]]).T), ("(1,0), (0,1), (1,1)", np.array([[1, 0], [0, 1], [1, 1]]).T)]
info = [(rk(m), m.shape[1]) for _, m in sets]; assert info == [(2, 2), (1, 2), (2, 3)]
VIS["s1"] = [compare("span-indep", "Spanning and independence are separate questions, in R²",
    "Three columns: (1,0),(0,1) spans R² and is independent so it is a basis; (1,2),(2,4) is dependent and spans only a line; (1,0),(0,1),(1,1) spans R² but is dependent.",
    [("(1,0), (0,1)", "ok", ["Rank 2 of 2 vectors: independent", "Rank 2 = dim R²: spans", "A basis"]),
     ("(1,2), (2,4)", "bad", ["Rank 1 of 2 vectors: dependent (second = 2 × first)", "Rank 1 < 2: spans only a line", "Not a basis"]),
     ("(1,0), (0,1), (1,1)", "och", ["Rank 2 of 3 vectors: dependent", "Rank 2 = dim R²: spans", "Not a basis: one vector too many"])],
    at=1, caption="Rank is the number of independent vectors. It must equal the number of vectors (independent) and the dimension of the space (spanning) for a basis.")]
x = np.linspace(-2, 2, 41); l0 = 2 * x; l1 = 2 * x + 1
VIS["s2"] = [chart("origin-test", "line", "A line through the origin and one that misses it",
    "Two parallel lines of slope 2 for x from -2 to 2. The line y = 2x passes through the origin, so it can be a subspace. The line y = 2x + 1 does not contain (0,0), so it cannot be.",
    x, [series("y = 2x (through the origin)", l0), series("y = 2x + 1 (misses the origin)", l1, "alt")], at=2, xlab="x", ylab="y", marks=[{"x": 0, "label": "origin"}],
    caption="Test the zero vector first. y = 2x passes, and closure then holds: (1,2) + (2,4) = (3,6) is on it. y = 2x + 1 fails at once: (0,1) + (1,3) = (1,4) is not on it, and 0 is not on it.")]
assert 2 * 1 + 1 == 3 and 2 * 3 + 1 == 7 and (0, 1) != (0, 0) and 4 != 2 * 1 + 1
names = ["R²", "R³", "P₂ (degree ≤ 2)", "P₃ (degree ≤ 3)", "2×2 matrices", "symmetric 2×2"]
sym = [np.array([[1, 0], [0, 0]]), np.array([[0, 1], [1, 0]]), np.array([[0, 0], [0, 1]])]
dims = [2, 3, 3, 4, rk(np.array([m.flatten() for m in [np.eye(2)[i:i + 1].T @ np.eye(2)[j:j + 1] for i in range(2) for j in range(2)]])), rk(np.array([m.flatten() for m in sym]))]
assert dims == [2, 3, 3, 4, 4, 3]
VIS["s6"] = [chart("dims", "bar", "Dimensions of six familiar spaces",
    "Bar chart: R² has dimension 2, R³ has 3, polynomials of degree at most 2 have 3, degree at most 3 have 4, all 2 by 2 matrices have 4, symmetric 2 by 2 matrices have 3.",
    [1, 2, 3, 4, 5, 6], [series("dimension", dims)], at=1, xlabels=names, ylab="dimension", ymin=0, ymax=5,
    caption="Count the free choices. P₂ has three (the coefficients of 1, x, x²). A symmetric 2×2 matrix has three (a, b, c in [[a,b],[b,c]]), not four, because the off-diagonal entries must match.")]
U = np.array([[1, 0, 0], [0, 1, 0]]); W = np.array([[0, 1, 0], [0, 0, 1]])
dU, dW, dS = rk(U), rk(W), rk(np.vstack([U, W])); dI = dU + dW - dS; assert (dU, dW, dS, dI) == (2, 2, 3, 1)
VIS["s10"] = [anatomy("grassmann", "Dimension of a sum: count the overlap once",
    "dim of U plus W equals dim U plus dim W minus dim of the intersection; for U = span of e1,e2 and W = span of e2,e3 in R³ this is 2 + 2 − 1 = 3.",
    [("dim(U + W)", "= %d here" % dS, "dim"), ("=", None, None), ("dim U", "= %d" % dU, "ac"), ("+", None, None), ("dim W", "= %d" % dW, "ac"), ("−", None, None), ("dim(U ∩ W)", "= %d: the shared direction e₂" % dI, "ok")], at=1,
    caption="Adding the dimensions counts the shared direction twice, so subtract it once. U = span{e₁, e₂} and W = span{e₂, e₃} share exactly the e₂ axis.")]
A = [[1, 2, 3], [2, 4, 6], [0, 1, 1]]; Cm = [[F(A[i][j]) for i in range(3)] for j in range(3)]    # vectors as columns of A^T... build columns explicitly
cols = [[1, 2, 0], [2, 4, 1], [3, 6, 1]]; Mc = [[cols[j][i] for j in range(3)] for i in range(3)]; R, log, piv = rref(Mc)
assert rk(np.array(Mc)) == len(piv) == 2 and piv == [0, 1]
VIS["s4"] = [steps("matrix-test", "The matrix test: are (1,2,0), (2,4,1), (3,6,1) independent?",
    "Place the vectors as columns, row-reduce, count the pivots: two pivots for three columns, so they are dependent and the third column is the sum of the first two.",
    [("Vectors as columns", None, "M = %s" % mat(Mc)), ("Row-reduce", "Row operations do not change the column relations.", "RREF = %s" % mat(R)),
     ("Count pivots", "Pivots sit in columns %s, so rank = %d, less than the 3 vectors." % ([p + 1 for p in piv], len(piv)), None),
     ("Read the dependence", "The third column of the RREF is %s times column 1 plus %s times column 2." % (fs(R[0][2]), fs(R[1][2])), "v₃ = v₁ + v₂ (check: %s)" % [a + b for a, b in zip(cols[0], cols[1])])], at=2)]
assert [a + b for a, b in zip(cols[0], cols[1])] == cols[2]
write("seed/lesson_ma13.json", VIS, "1.10", "visuals added: span vs independence, origin test, dimensions, Grassmann count, matrix test; computed with numpy and exact RREF.")
