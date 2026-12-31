# -*- coding: utf-8 -*-
"""Visuals for maths-t15 (Gram-Schmidt, orthogonality), seed/lesson_ma15.json."""
import sys; sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import *
from visuals_ma_common import *
VIS = {}
v = np.array([3., 4.]); u = np.array([2., 1.]); cs = v @ u / (u @ u); c = np.round(np.linspace(0, 4, 81), 3)
dist = np.array([np.linalg.norm(v - k * u) for k in c]); i = int(np.argmin(dist)); res = v - cs * u
assert abs(res @ u) < 1e-12 and abs(c[i] - cs) < 0.03 and abs(dist.min() - np.linalg.norm(res)) < 0.01
VIS["s2"] = [chart("closest-point", "line", "How far is v = (3, 4) from the points c·u on the line through u = (2, 1)?",
    "Curve of the distance from v to c times u against c from 0 to 4. It is lowest at c = %.1f, the projection coefficient (v·u)/(u·u) = 10/5, where the distance is %.4f and the residual is perpendicular to u." % (cs, np.linalg.norm(res)),
    c, [series("‖v − c·u‖", dist)], at=1, xlab="c", ylab="distance", marks=[{"x": float(cs), "label": "c = (v·u)/(u·u) = %.1f" % cs}], ymin=0,
    caption="Projecting means picking the closest point of the line. The residual v − %.0fu = (%s) has dot product %.0f with u: it is perpendicular." % (cs, ", ".join("%.0f" % r for r in res).replace("-", "−"), res @ u))]
V = np.array([[1, 1, 0], [1, 0, 1], [0, 1, 1]], float); U = []
for k in range(3):
    w = V[k].copy()
    for q in U: w = w - (V[k] @ q) / (q @ q) * q
    U.append(w)
Q = np.array([w / np.linalg.norm(w) for w in U]); assert np.allclose(Q @ Q.T, np.eye(3)) and np.linalg.matrix_rank(np.vstack([V, Q])) == 3
fm = lambda w: "(" + ", ".join(fs(F(w_).limit_denominator(100)) for w_ in w) + ")"
from fractions import Fraction as F
VIS["s4"] = [steps("gs-run", "Gram–Schmidt on v₁ = (1,1,0), v₂ = (1,0,1), v₃ = (0,1,1)",
    "Three steps: u1 equals v1; u2 is v2 minus its projection on u1; u3 is v3 minus its projections on u1 and u2. Then divide each by its length to get orthonormal vectors.",
    [("u₁ = v₁", None, "u₁ = %s,  ‖u₁‖² = %s" % (fm(U[0]), fs(F(U[0] @ U[0]).limit_denominator(100)))),
     ("u₂ = v₂ − proj onto u₁", "Coefficient (v₂·u₁)/(u₁·u₁) = %s." % fs(F(V[1] @ U[0] / (U[0] @ U[0])).limit_denominator(100)), "u₂ = %s" % fm(U[1])),
     ("u₃ = v₃ − proj onto u₁ − proj onto u₂", "Subtract both; the result is perpendicular to u₁ and u₂. Here the coefficient along u1 is 1/2 and the coefficient along u2 is 1/3. Thus u3 = (0,1,1) − (1/2)(1,1,0) − (1/3)(1/2,−1/2,1) = (−2/3, 2/3, 2/3).", "u₃ = %s" % fm(U[2])),
     ("Normalise", "Divide each by its length.", "lengths: %s" % ", ".join("%.4f" % np.linalg.norm(w) for w in U)),
     ("Check", "Every pair of the q's has dot product 0 and every q has length 1.", "QQᵀ = I (every entry off by less than 10⁻¹²)" if np.abs(Q @ Q.T - np.eye(3)).max() < 1e-12 else None)], at=1)]
th = np.radians(np.arange(0, 361, 10)); Qr = np.array([[np.cos(np.radians(30)), -np.sin(np.radians(30))], [np.sin(np.radians(30)), np.cos(np.radians(30))]]); A = np.array([[2., 0], [0, 1]])
xv = np.array([np.cos(th), np.sin(th)]); nq = np.linalg.norm(Qr @ xv, axis=0); na = np.linalg.norm(A @ xv, axis=0)
assert np.allclose(nq, 1) and na.max() > 1.99 and na.min() < 1.01
VIS["s6"] = [chart("length-kept", "line", "Length of the image of a unit vector, as the vector turns",
    "Two curves for unit vectors at angles 0 to 360 degrees. After the rotation matrix Q the length stays 1 at every angle. After the matrix diag(2, 1) the length swings between 1 and 2.",
    np.degrees(th), [series("‖Qx‖, Q a 30° rotation", nq), series("‖Ax‖, A = diag(2, 1)", na, "alt")], at=1, xlab="direction of x (degrees)", ylab="length of the image", ymin=0, ymax=2.5,
    caption="An orthogonal matrix never changes a length, so the first curve is flat at 1. An ordinary matrix stretches some directions more than others.")]
Rf = np.array([[1., 0], [0, -1]]); assert abs(np.linalg.det(Qr) - 1) < 1e-12 and abs(np.linalg.det(Rf) + 1) < 1e-12 and np.allclose(Rf.T @ Rf, np.eye(2))
VIS["s6"].append(compare("rot-vs-ref", "The two kinds of orthogonal matrix in the plane",
    "Two columns: a rotation by 30 degrees has determinant +1 and keeps orientation; the reflection diag(1, -1) has determinant -1 and flips it. Both satisfy Q transpose Q = I.",
    [("Rotation by 30°", "ok", ["QᵀQ = I " + ("holds" if np.allclose(Qr.T @ Qr, np.eye(2)) else "fails"), "det Q = %.0f" % np.linalg.det(Qr), "Keeps orientation"]),
     ("Reflection diag(1, −1)", "och", ["QᵀQ = I " + ("holds" if np.allclose(Rf.T @ Rf, np.eye(2)) else "fails"), "det Q = %.0f" % np.linalg.det(Rf), "Flips orientation"])],
    at=2, caption="Both have det² = 1. The sign tells rotation from reflection."))
write("seed/lesson_ma15.json", VIS, "1.10", "visuals added: closest-point projection, Gram-Schmidt run, length preservation, rotation vs reflection; computed with numpy.")
