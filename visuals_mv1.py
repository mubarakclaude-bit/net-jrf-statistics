# -*- coding: utf-8 -*-
"""Visuals for multivariate-t1, seed/lesson_multivariate_t1.json. Method: docs/VISUALS.md."""
from visuals_mv_common import *
from scipy.stats import norm
SEED = "seed/lesson_multivariate_t1.json"
VIS = {}

# s2 blocks[4]: contours of a bivariate normal as the correlation changes
frames = []
for rho in (-0.8, -0.4, 0.0, 0.4, 0.8):
    S = np.array([[1, rho], [rho, 1]])
    w, V = np.linalg.eigh(S)
    assert np.allclose(w, [1 - abs(rho), 1 + abs(rho)])             # eigenvalues 1 -/+ |rho|
    a = V[:, 1] * np.sqrt(w[1]) * 2                                  # half-length of the 2-contour's long axis
    if rho > 0: assert a[0] * a[1] > 0
    if rho < 0: assert a[0] * a[1] < 0                               # tilt up for rho>0, down for rho<0
    e1, e2, ax = ellipse([0, 0], S, 1), ellipse([0, 0], S, 2), cross([0, 0], a, a * 0)
    frames.append(frame("ρ = %g" % rho, [e1[1], e2[1], ax[1]], xs=[e1[0], e2[0], ax[0]],
        note="ρ = %g: eigenvalues %.1f and %.1f; the long axis points %s." % (rho, w[0], w[1],
             "along the x or y axis" if rho == 0 else ("up to the right" if rho > 0 else "down to the right"))))
f0 = frames[0]["series"]
VIS["s2"] = [chart("mv-contours", "line", "Equal-density contours as the correlation moves",
    "Animated plane picture: two nested ellipses around the origin and a line along the long axis, for correlation "
    "minus 0.8, minus 0.4, 0, 0.4 and 0.8. At zero the contours are circles; positive correlation tilts them up, "
    "negative correlation tilts them down.",
    None, [series("contour at distance 1", f0[0]["y"], x=f0[0]["x"]), series("contour at distance 2", f0[1]["y"], "alt", x=f0[1]["x"]),
           series("long principal axis", f0[2]["y"], "aux", x=f0[2]["x"])],
    at=4, equal=True, xmin=-3.2, xmax=3.2, ymin=-3.2, ymax=3.2, xlab="x₁", ylab="x₂", frames=frames, ms=1300,
    caption="Press play. With unit variances the ellipses stretch along the diagonal as ρ grows, and the axis follows. At ρ = 0 the "
            "contours are circles, so no direction is special.")]

# s5: conditional law of Y given X = 12, mean (10,20), Sigma = [[4,2],[2,9]]
mu, S = np.array([10., 20.]), np.array([[4., 2.], [2., 9.]])
b = S[0, 1] / S[0, 0]; cv = S[1, 1] - S[0, 1] ** 2 / S[0, 0]
assert b == 0.5 and 20 + b * (12 - 10) == 21 and cv == 8                # E(Y|X=12)=21, Var=8 < 9
sd = np.sqrt(cv)
xs_ = np.array([6, 14.]); el = ellipse(mu, S, 1.5)
frames = []
for x1 in (6, 8, 10, 12, 14):
    m = 20 + b * (x1 - 10)
    frames.append(frame("X = %d" % x1, [el[1], [20 + b * (6 - 10), 20 + b * (14 - 10)], [m - 2 * sd, m + 2 * sd]],
        xs=[el[0], xs_, [x1, x1]], note="X = %d: conditional mean %.1f; the spread stays ±2·√8 = ±%.2f whatever X is." % (x1, m, 2 * sd)))
assert inside([el[0], el[1]], 0, 30) and min(el[0]) > 4.9 and max(el[0]) < 16
f0 = frames[0]["series"]
VIS["s5"] = [chart("mv-cond-line", "line", "Conditioning slices the ellipse along a line",
    "Plane picture of a bivariate normal with mean (10, 20): an elliptical contour, the regression line through it "
    "with slope 0.5, and a short vertical segment at the observed X. The segment's centre slides along the line as "
    "X changes; its length does not change.",
    None, [series("contour of (X, Y)", f0[0]["y"], x=f0[0]["x"]), series("E(Y | X) = 20 + 0.5(X − 10)", f0[1]["y"], "alt", x=f0[1]["x"]),
           series("conditional mean ± 2 sd at the chosen X", f0[2]["y"], "aux", x=f0[2]["x"])],
    at=3, xmin=4, xmax=16, ymin=6, ymax=34, xlab="X", ylab="Y", frames=frames, ms=1300,
    caption="Press play. The conditional mean moves along the line, shifted by the deviation X − 10. The segment never changes length: "
            "the covariance reduction does not depend on the observed value.")]
y = np.linspace(8, 33, 126)
VIS["s5"].append(chart("mv-marg-vs-cond", "line", "Y alone, and Y given X = 12",
    "Two bell curves for Y. The marginal curve is centred at 20 with variance 9. The conditional curve given X = 12 is centred at 21 "
    "with variance 8, so it is slightly taller and narrower.",
    y, [series("marginal: N(20, 9)", norm.pdf(y, 20, 3)), series("given X = 12: N(21, 8)", norm.pdf(y, 21, sd), "alt")],
    at=3, xlab="Y", ylab="density", marks=[{"x": 20, "label": "20"}, {"x": 21, "label": "21", "style": "alt"}], ymin=0, ymax=0.16,
    caption="Conditioning on X moves the centre from 20 to 21 and cuts the variance from 9 to 8. Knowing X never makes Y more uncertain."))
assert norm.pdf(21, 21, sd) < 0.16 and norm.pdf(21, 21, sd) > norm.pdf(20, 20, 3)

# s8 blocks[3]: a zero in Sigma versus a zero in the precision matrix
K = np.array([[2, -1, 0], [-1, 2, -1], [0, -1, 2.]]); Sg = np.linalg.inv(K)
assert abs(K[0, 2]) < 1e-12 and abs(Sg[0, 2]) > 0.1                    # K13 = 0 but Sigma13 != 0
pc = -K[0, 2] / np.sqrt(K[0, 0] * K[2, 2]); assert pc == 0
VIS["s8"] = [compare("mv-zero-where", "A zero in Σ is not a zero in Σ⁻¹",
    "Two columns comparing a zero covariance entry with a zero precision entry, using a three-variable example in which "
    "the precision entry for X1 and X3 is zero while their covariance is %.2f." % Sg[0, 2],
    [("Zero in Σ", "ac", ["Marginal: X₁ and X₃ are uncorrelated, ignoring X₂.", "For a joint normal, a whole zero block means independence of the blocks.",
        "In the example below Σ₁₃ = %.2f, so Σ has no zero there." % Sg[0, 2]]),
     ("Zero in Σ⁻¹", "ok", ["Conditional: X₁ and X₃ are independent given X₂.", "Example K = [[2,−1,0],[−1,2,−1],[0,−1,2]] has K₁₃ = 0.",
        "Its inverse Σ has Σ₁₃ = %.2f, so X₁ and X₃ are correlated marginally." % Sg[0, 2]])],
    at=3, caption="X₁ and X₃ talk only through X₂. Hold X₂ fixed and the link is gone, but ignore X₂ and the correlation shows.")]
write(SEED, VIS, "1.10", "visuals added: contour animation, conditional line, marginal vs conditional density, Σ vs Σ⁻¹ comparison; every number computed in visuals_mv1.py")
