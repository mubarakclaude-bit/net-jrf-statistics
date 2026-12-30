# -*- coding: utf-8 -*-
"""Visuals for multivariate-t8 (Mahalanobis, discriminant, MANOVA), seed/lesson_multivariate_t8.json."""
from visuals_mv_common import *
from scipy.stats import chi2
from scipy.optimize import brentq
SEED = "seed/lesson_multivariate_t8.json"
VIS = {}

# s1 body[0]: two points at the same Euclidean distance, one along and one across the cloud
S = np.array([[5., 3.], [3., 5.]]); w, V = np.linalg.eigh(S); assert np.allclose(w, [2, 8])
r = 4.; A = r * V[:, 1]; Bp = r * V[:, 0]
dA, dB = A @ np.linalg.solve(S, A), Bp @ np.linalg.solve(S, Bp); cut = chi2.ppf(.95, 2)
assert np.isclose(dA, 2) and np.isclose(dB, 8) and dA < cut < dB
if A[0] < 0: A = -A
ell, circ = ellipse([0, 0], S, np.sqrt(cut)), ellipse([0, 0], np.eye(2), r)
path = ([A[0], 0, Bp[0]], [A[1], 0, Bp[1]])
assert np.abs(ell[0]).max() < 7 and np.abs(ell[1]).max() < 7
VIS["s1"] = [chart("mv-along-across", "line", "Equal raw distance, unequal surprise",
    "Plane picture of a tilted 95 percent contour ellipse, a circle of radius 4, and two segments from the centre to the circle: one along the ellipse's long diagonal, "
    "one across it. The long-axis point is inside the ellipse with squared Mahalanobis distance 2. The cross-axis point is outside it with 8.",
    None, [lines("95%% contour: D² = %.2f" % cut, ell), lines("same Euclidean distance (4)", circ, "alt"), lines("along the long axis, then across", path, "aux")],
    at=1, equal=True, xmin=-7, xmax=7, ymin=-7, ymax=7,
    caption="Both points are 4 units from the centre. Along the cloud D² = %.0f, typical (below the cut-off %.2f). Across it D² = %.0f, an outlier." % (dA, cut, dB))]

# s2 blocks[2]: D2 ~ chi-square(p); the 95% cut-off grows with p
xg = np.linspace(0, 20, 201); ps = (2, 3, 4, 6, 8)
rng = np.random.default_rng(5); Sg = np.array([[2., .8], [.8, 1.]])
Xs = rng.multivariate_normal([1, 2], Sg, 200000); d = Xs - [1, 2]
assert abs((np.einsum("ij,ij->i", d @ np.linalg.inv(Sg), d) < chi2.ppf(.95, 2)).mean() - .95) < .003
assert max(chi2.pdf(xg, p).max() for p in ps) <= .5
fr = [frame("p = %d" % p, [chi2.pdf(xg, p)], marks=[{"x": float(chi2.ppf(.95, p)), "label": "95%%: %.2f" % chi2.ppf(.95, p)}],
            note="p = %d: 95 percent of D² values fall below %.2f." % (p, chi2.ppf(.95, p))) for p in ps]
VIS["s2"] = [chart("mv-D2-chi2", "line", "D² follows chi-square with p degrees of freedom",
    "Animated density curves of chi-square with 2, 3, 4, 6 and 8 degrees of freedom, each with its 95 percent point marked: "
    "5.99, 7.81, 9.49, 12.59 and 15.51.",
    xg, [series("density of D²", chi2.pdf(xg, ps[0]))], at=2, xlab="D²", ylab="density", ymin=0, ymax=.55, frames=fr, ms=1300,
    marks=fr[0]["marks"], caption="Press play. Each added variable shifts the whole curve right, so the cut-off for 'unusual' grows. A simulation of 200,000 draws puts 95 percent below 5.99 at p = 2.")]

# s6: LDA (common Sigma) and QDA (different Sigma) boundaries
m1, m2 = np.array([-1.5, -.5]), np.array([1.5, .5]); S1 = np.array([[1.5, .8], [.8, 1.]])
wv = np.linalg.solve(S1, m1 - m2); thr = wv @ (m1 + m2) / 2
mid = (m1 + m2) / 2; dr = np.array([-wv[1], wv[0]]) / np.linalg.norm(wv)
xl = np.array([mid[0] - 4 * dr[0], mid[0] + 4 * dr[0]]); yb = np.array([mid[1] - 4 * dr[1], mid[1] + 4 * dr[1]])
assert all(abs(wv @ (np.array([a, b]) - mid)) < 1e-9 for a, b in zip(xl, yb))      # both ends lie on w'(x - mid) = 0
assert (wv @ m1 - thr) > 0 > (wv @ m2 - thr)                                          # group 1 on the positive side
c1, c2 = ellipse(m1, S1, 1.5), ellipse(m2, S1, 1.5)
assert max(np.abs(np.r_[c1[0], c2[0]]).max(), np.abs(np.r_[c1[1], c2[1]]).max()) < 5 and np.abs(yb).max() < 5 and np.abs(xl).max() < 5
VIS["s6"] = [chart("mv-lda", "line", "LDA: equal covariances give a straight boundary",
    "Plane picture of two ellipses of the same shape and tilt, centred at (−1.5, −0.5) and (1.5, 0.5), separated by a straight line through the midpoint "
    "that is tilted relative to the line joining the centres.",
    None, [lines("group 1", c1), lines("group 2", c2, "alt"), series("LDA boundary", yb, "aux", x=xl)],
    at=1, equal=True, xmin=-5, xmax=5, ymin=-5, ymax=5, xlab="x₁", ylab="x₂",
    caption="The boundary passes through the midpoint of the two means. It is perpendicular to Σ⁻¹(μ₁ − μ₂), not to the line between the means, because the groups are correlated.")]
# QDA: group 2 has a covariance four times larger, same shape; boundary is a closed curve
S2 = 4 * np.array([[1, 0], [0, 1.]]); S1q = np.eye(2); n1, n2 = np.array([-.5, 0.]), np.array([1., 0.5])
def disc(x): # log density of group 1 minus group 2
    q = lambda m, S: -.5 * (x - m) @ np.linalg.solve(S, x - m) - .5 * np.log(np.linalg.det(S))
    return q(n1, S1q) - q(n2, S2)
th = np.linspace(0, 2 * np.pi, 181); bx, by = [], []
for t in th:
    u = np.array([np.cos(t), np.sin(t)]); g = lambda s: disc(n1 + s * u)
    assert g(0) > 0 > g(12)
    s = brentq(g, 0, 12); bx.append(n1[0] + s * u[0]); by.append(n1[1] + s * u[1])
e1, e2 = ellipse(n1, S1q, 1.5), ellipse(n2, S2, 1.5)
assert max(np.abs(bx).max(), np.abs(by).max(), np.abs(e2[0]).max(), np.abs(e2[1]).max()) < 7
VIS["s6"].append(chart("mv-qda", "line", "QDA: unequal covariances bend the boundary",
    "Plane picture of a small circle of group 1 and a larger circle of group 2 that overlaps it, with a closed boundary curve that encloses group 1: "
    "points inside the curve go to group 1 and points outside to group 2.",
    None, [lines("group 1 (small spread)", e1), lines("group 2 (large spread)", e2, "alt"), series("QDA boundary", by, "aux", x=bx)],
    at=2, equal=True, xmin=-7, xmax=7, ymin=-7, ymax=7, xlab="x₁", ylab="x₂",
    caption="Group 2 has four times the variance, so far-out points are more likely to come from it. The boundary closes around the tighter group instead of cutting straight across."))
write(SEED, VIS, "1.10", "visuals added: along vs across a cloud, D² chi-square animation, LDA and QDA boundaries; every number computed in visuals_mv8.py")
