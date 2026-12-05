# -*- coding: utf-8 -*-
"""Visuals for multivariate-t3 (PCA), seed/lesson_multivariate_t3.json."""
from visuals_mv_common import *
SEED = "seed/lesson_multivariate_t3.json"
VIS = {}

# s1 body[1]: PC axes over a scatter, Sigma = [[4,2],[2,4]]
S = np.array([[4., 2.], [2., 4.]])
w, V = np.linalg.eigh(S); w, V = w[::-1], V[:, ::-1]
assert np.allclose(w, [6, 2]) and np.allclose(abs(V[:, 0]), np.sqrt(.5)) and abs(V[:, 0] @ V[:, 1]) < 1e-12
X = exact_sample([0, 0], S, 80, seed=5)
Z = X @ V
assert np.allclose(Z.var(0, ddof=1), w) and abs(np.corrcoef(Z.T)[0, 1]) < 1e-9     # scores: variances = eigenvalues, uncorrelated
a1, a2 = V[:, 0] * 2 * np.sqrt(w[0]), V[:, 1] * 2 * np.sqrt(w[1])
assert np.abs(X).max() < 6.5 and np.abs(np.r_[a1, a2]).max() < 6.5
s_ = np.linspace(-1, 1, 160)                                          # scatter charts draw dots: a line is a dense row of them
VIS["s1"] = [chart("mv-pca-axes", "line", "PCA turns the cloud's axes into new coordinates",
    "Plane picture of 80 points forming a tilted ellipse around the origin, with two perpendicular lines through it. The longer "
    "line runs along the 45 degree diagonal and is the first principal axis, with variance 6. The shorter one is perpendicular, with variance 2.",
    None, [series("observations", X[:, 1], "main", x=X[:, 0]), series("PC1: variance 6", s_ * a1[1], "alt", x=s_ * a1[0]),
           series("PC2: variance 2", s_ * a2[1], "aux", x=s_ * a2[0])],
    at=1, equal=True, xmin=-6.5, xmax=6.5, ymin=-6.5, ymax=6.5, xlab="x₁", ylab="x₂"),]
VIS["s1"][0]["type"] = "scatter"
VIS["s1"][0]["caption"] = ("The first axis points where the cloud is longest. The second is perpendicular and takes what is left. "
    "Projecting each point on to the two axes gives scores with variances 6 and 2 and zero correlation.")

# s6 blocks[3]: explained variance for the guided eigenvalues
lam = np.array([2.5, 1.2, .7, .4, .2]); assert abs(lam.sum() - 5) < 1e-12
pr = lam / lam.sum(); cu = np.cumsum(pr)
assert np.allclose(pr, [.5, .24, .14, .08, .04]) and abs(cu[1] - .74) < 1e-12
VIS["s6"] = [chart("mv-explained", "bar", "Proportion and cumulative proportion of variance",
    "Bars for five components. Individual shares are 50, 24, 14, 8 and 4 percent. The running total is 50, 74, 88, 96 and 100 percent.",
    [1, 2, 3, 4, 5], [series("proportion λⱼ/Σλ", pr), series("cumulative", cu, "alt")],
    at=3, xlabels=["PC1", "PC2", "PC3", "PC4", "PC5"], ymin=0, ymax=1, ylab="share of total variance",
    caption="Eigenvalues 2.5, 1.2, 0.7, 0.4 and 0.2 sum to 5, the number of standardised variables. Two components keep 74 percent.")]

# s6 blocks[1]: covariance PCA vs correlation PCA (income variance 400, satisfaction variance 4, corr .6)
C = np.array([[400, .6 * 20 * 2], [.6 * 20 * 2, 4.]]); Rr = np.array([[1, .6], [.6, 1.]])
wc, Vc = np.linalg.eigh(C); wr, Vr = np.linalg.eigh(Rr)
assert np.allclose(wr, [.4, 1.6]) and abs(Vc[0, 1]) > .99 and np.allclose(abs(Vr[:, 1]), np.sqrt(.5))
VIS["s6"].append(compare("mv-cov-vs-corr", "Same data, two matrices, different first component",
    "Two columns. Covariance PCA on income and satisfaction has eigenvalues %.1f and %.1f and a first loading of about %.3f on income. "
    "Correlation PCA has eigenvalues 1.6 and 0.4 and equal loadings of 0.707." % (wc[1], wc[0], abs(Vc[0, 1])),
    [("Covariance matrix", "ac", ["Eigenvalues %.1f and %.1f." % (wc[1], wc[0]), "PC1 loadings (%.3f, %.3f): almost all income." % (abs(Vc[0, 1]), abs(Vc[1, 1])),
        "PC1 explains %.1f%% of variance, mostly because income has the larger scale." % (100 * wc[1] / wc.sum())]),
     ("Correlation matrix", "ok", ["Eigenvalues 1.6 and 0.4, which sum to p = 2.", "PC1 loadings (0.707, 0.707): both variables count equally.",
        "PC1 explains 80% of variance, because the correlation is 0.6."])],
    at=1, caption="The units decide what covariance PCA finds. Standardising first removes that, leaving only the correlation."))
assert abs(wr[1] / 2 - .8) < 1e-12

# s10 blocks[2]: repeated eigenvalues, any orthonormal pair is a valid basis
th = np.deg2rad(30); c1 = ellipse([0, 0], np.eye(2), 1)
bA = cross([0, 0], [1, 0], [0, 1]); bB = cross([0, 0], [np.cos(th), np.sin(th)], [-np.sin(th), np.cos(th)])
assert abs(np.cos(th) * -np.sin(th) + np.sin(th) * np.cos(th)) < 1e-12
VIS["s10"] = [chart("mv-repeated", "line", "A circle has no preferred axes",
    "A unit circle with two pairs of perpendicular axes drawn through it, one aligned with the page and one turned by 30 degrees. "
    "Both pairs are equally good principal axes because the two eigenvalues are equal.",
    None, [lines("contour of Σ = I", c1), lines("axes, one choice", bA, "alt"), lines("axes turned by 30°", bB, "aux")],
    at=2, equal=True, xmin=-1.5, xmax=1.5, ymin=-1.5, ymax=1.5,
    caption="When the eigenvalues repeat, the eigenspace is fixed but its basis is not: both pairs of axes give the same variances.")]
write(SEED, VIS, "1.1", "visuals added: PCA axes on a scatter, explained variance bars, covariance vs correlation PCA, repeated eigenvalues; every number computed in visuals_mv3.py")
