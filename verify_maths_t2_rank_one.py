"""Verification for the rank-one scenes (s15, s16) added to seed/lesson_ma2.json (maths-t2), v1.1.

Every number in the two scenes is recomputed here with exact fractions. Run: python verify_maths_t2_rank_one.py
"""
from fractions import Fraction as F

import numpy as np

ok = 0


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1
    print("PASS", name)


u = np.array([[1], [2], [1]], dtype=object)
v = np.array([[1], [1], [2]], dtype=object)
I = np.eye(3, dtype=int).astype(object)
uv = u @ v.T
c = (u.T @ v)[0, 0]

check("u'v = 1 + 2 + 2 = 5", c == 5)
check("uv' = [[1,1,2],[2,2,4],[1,1,2]]", uv.tolist() == [[1, 1, 2], [2, 2, 4], [1, 1, 2]])
check("trace(uv') = 5 = u'v", sum(uv[i, i] for i in range(3)) == 5)
check("rank(uv') = 1", np.linalg.matrix_rank(uv.astype(float)) == 1)
check("(uv')u = 5u", ((uv @ u) == 5 * u).all())
ev = sorted(np.round(np.linalg.eigvals(uv.astype(float)).real, 10))
check("eigenvalues 0, 0, 5", ev == [0, 0, 5])
check("(uv')^2 = 5 uv'", ((uv @ uv) == 5 * uv).all())
P = I - uv * F(1, 5)
check("P = I - uv'/5 is idempotent", ((P @ P) == P).all())
check("PQ = 0", ((P @ uv) == 0).all())
check("QP = 0", ((uv @ P) == 0).all())
check("trace P = 3 - 1 = 2", sum(P[i, i] for i in range(3)) == 2)
check("rank P = 2", np.linalg.matrix_rank(P.astype(float)) == 2)
check("P is not symmetric (oblique projection)", not (P == P.T).all())
check("Pu = 0", ((P @ u) == 0).all())

print(f"\nall {ok} checks passed")
