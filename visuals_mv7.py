# -*- coding: utf-8 -*-
"""Visuals for multivariate-t7 (MLE of mean and covariance), seed/lesson_multivariate_t7.json."""
from visuals_mv_common import *
SEED = "seed/lesson_multivariate_t7.json"
VIS = {}

# s1 body[1]: the worked sample
X = np.array([[1, 2], [4, 4], [4, 3.]]); n = 3
xb = X.mean(0); M = (X - xb).T @ (X - xb); Sh = M / n; Su = M / (n - 1)
assert np.allclose(xb, [3, 3]) and np.allclose(M, [[6, 3], [3, 2]]) and np.allclose(Sh, Su * 2 / 3)
e1, e2 = ellipse(xb, Sh, 1), ellipse(xb, Su, 1)
k = (e2[0].max() - xb[0]) / (e1[0].max() - xb[0]); assert abs(k - np.sqrt(n / (n - 1))) < 1e-9   # axes grow by sqrt(1.5), not 1.5
assert e2[0].min() > 0 and e2[0].max() < 7 and e2[1].min() > 0 and e2[1].max() < 7 and e1[0].min() > 0
VIS["s1"] = [chart("mv-mle-ellipse", "line", "The mean locates the cloud, Σ̂ shapes the ellipse",
    "Plane picture of the three points (1, 2), (4, 4) and (4, 3), and two ellipses centred on their mean (3, 3). "
    "The dashed ellipse uses the MLE covariance, dividing by n = 3. The dotted one uses the unbiased covariance, dividing by 2; it is 1.22 times as wide in every direction.",
    None, [series("the three observations", X[:, 1], x=X[:, 0], dots=True), lines("contour of Σ̂ (divide by n)", e1, "alt"), lines("contour of S (divide by n − 1)", e2, "aux")],
    at=1, equal=True, xmin=0, xmax=7, ymin=0, ymax=7, xlab="x₁", ylab="x₂",
    caption="Both ellipses are centred on x̄ = (3, 3) and have the same shape and tilt. S is n/(n − 1) = 1.5 times Σ̂, so its ellipse is √1.5 = %.3f times as wide in every direction." % np.sqrt(1.5))]
VIS["s1"][0]["type"] = "line"
VIS["s1"][0]["series"][0]["style"] = "main"

# s2 blocks[3]: profile log-likelihood of one variance, with the centred sum of squares fixed at 6, n = 3
Sxx = 6.; s2 = np.linspace(0.8, 8, 145)
ll = lambda v: -(n / 2) * np.log(v) - Sxx / (2 * v)
assert abs(s2[np.argmax(ll(s2))] - Sxx / n) < 0.06 and ll(Sxx / n) > ll(Sxx / (n - 1)) and ll(Sxx / n) > ll(s2).max() - 1e-3
l0 = ll(Sxx / n)
VIS["s2"] = [chart("mv-profile-var", "line", "The likelihood in one variance peaks at the sum divided by n",
    "Curve of the log-likelihood of a variance, relative to its maximum, for a centred sum of squares of 6 from n = 3 values. "
    "The peak is at 2 = 6/3, and the unbiased value 3 = 6/2 sits slightly to the right where the curve is lower.",
    s2, [series("log-likelihood minus its maximum", ll(s2) - l0)], at=3, xlab="σ²", ylab="log-likelihood − maximum", ymax=0.05,
    marks=[{"x": Sxx / n, "label": "MLE 6/3 = 2"}, {"x": Sxx / (n - 1), "label": "unbiased 6/2 = 3", "style": "alt"}],
    caption="Maximising over Σ gives the sum of outer products divided by n. Dividing by n − 1 corrects the bias but is not where the likelihood peaks.")]

# s6 blocks[0]: bias factor (n-1)/n, checked by simulation (p = 2)
rng = np.random.default_rng(3); ns = list(range(2, 31)); Sg = np.array([[2., 1.], [1., 1.5]])
for nn in (3, 10):
    sm = np.mean([np.cov(rng.multivariate_normal([0, 0], Sg, nn).T, bias=True)[0, 0] for _ in range(20000)])
    assert abs(sm / Sg[0, 0] - (nn - 1) / nn) < 0.02
VIS["s6"] = [chart("mv-bias-factor", "line", "How much the MLE undershoots, by sample size",
    "Curve of the average MLE variance as a fraction of the true value, (n − 1)/n, against n from 2 to 30. It starts at 0.5 for n = 2, "
    "is 0.67 at n = 3, and climbs towards 1.",
    ns, [series("E(Σ̂)/Σ = (n − 1)/n", [(k - 1) / k for k in ns])], at=0, xlab="n", ylab="fraction of the true value", ymin=0.4, ymax=1,
    marks=[{"x": 3, "label": "n = 3: 2/3"}],
    caption="The shortfall is Σ/n: 33 percent for n = 3, 10 percent for n = 10. Simulation of 20,000 samples agrees with (n − 1)/n at n = 3 and n = 10.")]
write(SEED, VIS, "1.11", "visuals added: MLE vs unbiased ellipse, variance profile likelihood, bias factor; every number computed in visuals_mv7.py")
