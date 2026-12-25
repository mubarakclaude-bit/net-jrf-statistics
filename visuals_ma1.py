# -*- coding: utf-8 -*-
"""Visuals for maths-t1 (rank, nullity), seed/lesson_ma1.json. Every number computed with numpy."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
rk = np.linalg.matrix_rank
VIS = {}
# s2 blocks[2]: rank + nullity = columns, for the matrices the lesson names
n = 8; X = np.random.default_rng(1).normal(size=(n, 3))
H = X @ np.linalg.inv(X.T @ X) @ X.T; M = np.eye(n) - H; C = np.eye(n) - np.ones((n, n)) / n
mats = [("ones 6x6", np.ones((6, 6))), ("[[1,2],[2,4]]", np.array([[1, 2], [2, 4]])), ("hat H 8x8", H), ("residual M 8x8", M), ("centring C 8x8", C)]
rr = [rk(a) for _, a in mats]; nn = [a.shape[1] - rk(a) for _, a in mats]
assert rr == [1, 1, 3, 5, 7] and nn == [5, 1, 5, 3, 1]
for (_, a), q in zip(mats[2:], rr[2:]): assert abs(np.trace(a) - q) < 1e-9      # idempotent: trace = rank
VIS["s2"] = [chart("rank-plus-nullity", "bar", "Rank and nullity of the matrices the lesson names",
    "Bar chart for five matrices: 6 by 6 ones has rank 1 and nullity 5; [[1,2],[2,4]] rank 1 nullity 1; hat matrix 8 by 8 rank 3 nullity 5; residual maker rank 5 nullity 3; centring matrix rank 7 nullity 1.",
    [1, 2, 3, 4, 5], [series("rank", rr), series("nullity", nn, "alt")], at=2, xlabels=[m for m, _ in mats], xlab="matrix", ylab="count", ymin=0, ymax=8,
    caption="For each matrix the two bars add to its number of columns (6, 2, 8, 8, 8). For H, M and C the rank equals the trace, which is how they are found.")]
A = np.array([[2, 6, 4, 2], [3, 7, 4, 2], [4, 8, 4, 2], [5, 9, 4, 2]])
d = A[1] - A[0]; assert all((A[i + 1] - A[i] == d).all() for i in range(3)) and rk(A) == 2
VIS["s2"].append(steps("spot-order", "Spot the dependence before you row-reduce",
    "Five checks in order, ending with rows in arithmetic progression, shown on the June 2026 matrix whose rank is 2.",
    [("Zero row or column?", "Remove it; it adds nothing.", None),
     ("Proportional rows or columns?", "The second row of [[1,2],[2,4]] is twice the first.", "rank [[1,2],[2,4]] = %d" % rk(np.array([[1, 2], [2, 4]]))),
     ("All rows equal?", "Then there is one independent row.", "rank (6 x 6 ones) = %d" % rk(np.ones((6, 6)))),
     ("A row that is a combination of others?", None, None),
     ("Rows in arithmetic progression?", "Each row is the one before plus the same step d = %s. Every row lies in span{R1, d}." % [int(t) for t in d], "rank = %d" % rk(A))],
    at=3, caption="The 4 x 4 matrix of the worked question steps by %s each row, so its rank is %d, not 4." % ([int(t) for t in d], rk(A))))
# s6 blocks[2]: Sylvester bounds, A 5x5 of rank 3, as rank(B) varies
rB = list(range(6)); lo = [max(0, 3 + b - 5) for b in rB]; hi = [min(3, b) for b in rB]
assert lo == [0, 0, 0, 1, 2, 3] and hi == [0, 1, 2, 3, 3, 3]
VIS["s6"] = [chart("sylvester-band", "line", "Sylvester's band for rank(AB), A of rank 3 (5 x 5)",
    "Two lines against rank of B from 0 to 5: the lower bound rank(A)+rank(B)-5 rises from 0 to 3 and the upper bound min(3, rank B) rises to 3. At rank(B)=3 the band runs from 1 to 3.",
    rB, [series("lower: rank(A) + rank(B) - 5, floored at 0", lo), series("upper: min{rank A, rank B}", hi, "alt")], at=2,
    xlab="rank(B)", ylab="rank(AB)", marks=[{"x": 3, "label": "rank B = 3: AB between 1 and 3"}], ymin=0, ymax=3.5,
    caption="Rank(AB) must sit between the two lines. At rank(B) = 3 the floor is 3 + 3 - 5 = 1 and the ceiling is 3, and both ends can be reached.")]
rng = np.random.default_rng(7); cnt = {}
for _ in range(3000):
    S = rng.integers(-5, 6, (5, 5)); S = S - S.T; k = int(rk(S)); cnt[k] = cnt.get(k, 0) + 1
assert all(k % 2 == 0 for k in cnt)
ks = [0, 1, 2, 3, 4, 5]
VIS["s6"].append(chart("skew-even", "bar", "Ranks of 3000 random 5 x 5 skew-symmetric matrices",
    "Bar chart of how often each rank from 0 to 5 occurs among 3000 random skew-symmetric 5 by 5 matrices: only ranks 0, 2 and 4 appear; ranks 1, 3 and 5 never do.",
    ks, [series("matrices", [cnt.get(k, 0) for k in ks])], at=5, xlab="rank", ylab="number of matrices",
    caption="Odd ranks have empty bars. Non-zero eigenvalues come in pairs, so a skew-symmetric matrix never has rank 1, 3 or 5."))
# s13 blocks[1]: A = C R on an example
A2 = np.array([[1, 2, 3], [2, 4, 6], [1, 0, 1]]); R = np.array([[1, 2, 3], [1, 0, 1]]); Cc = np.array([[1, 0], [2, 0], [0, 1]])
assert rk(A2) == 2 and (Cc @ R == A2).all()
VIS["s13"] = [steps("factorisation", "A = C R, shown on a 3 x 3 matrix of rank 2",
    "Four steps: choose a basis of the row space, write each row as a combination, collect into A = CR, then read by columns.",
    [("Take a basis of the row space", "Rows 1 and 3 are independent; row 2 is twice row 1. Row rank %d." % rk(A2), "R = %s" % R.tolist()),
     ("Write every row of A as a combination of them", "The coefficients form C.", "C = %s" % Cc.tolist()),
     ("Multiply", "C R rebuilds A exactly.", "C R = %s" % (Cc @ R).tolist()),
     ("Read A = CR by columns", "Every column of A is a combination of the %d columns of C, so column rank <= %d. Apply to the transpose for the reverse." % (Cc.shape[1], Cc.shape[1]), None)],
    at=1, caption="The same small matrix has column rank %d too." % rk(A2.T))]
write("seed/lesson_ma1.json", VIS, "1.10", "visuals added: rank-nullity bars, spotting order, Sylvester band, skew ranks, A=CR; computed with numpy.")
