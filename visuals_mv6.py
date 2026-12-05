# -*- coding: utf-8 -*-
"""Visuals for multivariate-t6 (canonical correlation), seed/lesson_multivariate_t6.json."""
from visuals_mv_common import *
SEED = "seed/lesson_multivariate_t6.json"
VIS = {}
B = np.array([[.5, 0], [.3, .4]])
U_, sv, Vt = np.linalg.svd(B)
assert np.allclose(sv ** 2, np.linalg.eigvalsh(B.T @ B)[::-1]) and abs(sv[0] - np.sqrt(.4)) < 1e-12 and abs(sv[1] - np.sqrt(.1)) < 1e-12

# s1 body[0]: the first and second pair of canonical variates, as scatter plots with unit variances
n = 60; rng = np.random.default_rng(11)
G = rng.standard_normal((n, 2)); G -= G.mean(0); G = G @ np.linalg.inv(np.linalg.cholesky(np.cov(G.T))).T
u, w = G[:, 0], G[:, 1]                                              # uncorrelated, unit variance
frames = []
for k, rho in enumerate(sv):
    v = rho * u + np.sqrt(1 - rho ** 2) * w
    assert abs(np.corrcoef(u, v)[0, 1] - rho) < 1e-9
    lx = np.linspace(-4, 4, 150)           # scatter charts draw dots, so a line is a dense row of them
    frames.append(frame("pair %d: ρ = %.3f" % (k + 1, rho), [v, rho * lx], xs=[u, lx],
        note="Canonical pair %d has correlation %.3f; its fitted line has slope %.3f." % (k + 1, rho, rho)))
assert max(np.abs(u).max(), np.abs(frames[0]["series"][0]["y"]).max(), np.abs(frames[1]["series"][0]["y"]).max()) < 4
f0 = frames[0]["series"]
VIS["s1"] = [chart("mv-canon-pairs", "line", "The first pair is the most correlated; later pairs are weaker",
    "Animated scatter of canonical scores V against U for two pairs. The first pair has correlation 0.632 and its points hug the line. "
    "The second pair has correlation 0.316 and is visibly looser.",
    None, [series("pairs of scores (U, V)", f0[0]["y"], x=f0[0]["x"]), series("line V = ρU", f0[1]["y"], "alt", x=f0[1]["x"])],
    at=0, xmin=-4, xmax=4, ymin=-4, ymax=4, xlab="U = a′X", ylab="V = b′Y", frames=frames, ms=1500,
    caption="Press play. Both pairs have unit-variance scores. The first pair is chosen to be as correlated as possible, so no later pair beats it.")]
VIS["s1"][0]["type"] = "scatter"

# s6 blocks[3]: with identity blocks C = B; canonical correlations = singular values = semi-axes of the image of the unit circle
t = np.linspace(0, 2 * np.pi, 121); circ = np.vstack([np.cos(t), np.sin(t)]); img = B @ circ
ax = cross([0, 0], U_[:, 0] * sv[0], U_[:, 1] * sv[1])
assert np.allclose(np.hypot(*img).max(), sv[0], atol=1e-3) and np.allclose(np.hypot(*img).min(), sv[1], atol=1e-3)
VIS["s6"] = [chart("mv-svd-ellipse", "line", "Singular values are the semi-axes of the image of a circle",
    "A unit circle and the ellipse it becomes under the cross block B = [[0.5, 0], [0.3, 0.4]], with the ellipse's two axes drawn. "
    "The long semi-axis is 0.632 and the short one 0.316: the two canonical correlations.",
    None, [series("unit circle", circ[1], x=circ[0]), series("image of the circle under B", img[1], "alt", x=img[0]), lines("semi-axes", ax, "aux")],
    at=3, equal=True, xmin=-1.2, xmax=1.2, ymin=-1.2, ymax=1.2,
    caption="With identity blocks, C = B. B stretches the circle into an ellipse, and the lengths of its semi-axes are the canonical correlations: "
            "%.3f and %.3f. No direction can be stretched by more than the largest." % (sv[0], sv[1]))]

# s2 blocks[1]: anatomy of C
VIS["s2"] = [anatomy("mv-C-anatomy", "The standardised cross-covariance",
    "The formula C = Σ11 to the power minus one half, times Σ12, times Σ22 to the power minus one half, with each factor labelled: whiten X, cross-covariance, whiten Y.",
    [("C", "its singular values are ρ₁ ≥ ρ₂ ≥ …", "ac"), ("=", None, None), ("Σ₁₁⁻¹ᐟ²", "puts X on unit scale", "och"), ("Σ₁₂", "raw link between X and Y", "ok"),
     ("Σ₂₂⁻¹ᐟ²", "puts Y on unit scale", "och")], at=1,
    caption="Whitening both sides removes units, so what is left is pure association. If both blocks are already I, C = Σ₁₂.")]
write(SEED, VIS, "1.1", "visuals added: canonical pair scatter, singular values as semi-axes, anatomy of C; every number computed in visuals_mv6.py")
