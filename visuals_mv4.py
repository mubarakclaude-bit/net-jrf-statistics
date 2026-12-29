# -*- coding: utf-8 -*-
"""Visuals for multivariate-t4 (Hotelling T2), seed/lesson_multivariate_t4.json."""
from visuals_mv_common import *
from scipy.stats import f as fdist, t as tdist
SEED = "seed/lesson_multivariate_t4.json"
VIS = {}

# s0 body[1]: separate t intervals (a box) versus the Hotelling ellipse, correlated variables
n, p = 25, 2
S = 4 * np.array([[1, .8], [.8, 1.]]); xb = np.zeros(2)
tc = tdist.ppf(.975, n - 1); hw = tc * np.sqrt(np.diag(S) / n)
c2 = p * (n - 1) / (n - p) * fdist.ppf(.95, p, n - p)                # T2 critical value
el = ellipse(xb, S / n, np.sqrt(c2))
box = ([-hw[0], hw[0], hw[0], -hw[0], -hw[0]], [-hw[1], -hw[1], hw[1], hw[1], -hw[1]])
m0 = np.array([.6, -.6]); T2 = n * m0 @ np.linalg.solve(S, m0)
assert np.all(abs(m0) < hw) and T2 > c2                              # inside the box, outside the ellipse
assert np.isclose(T2, 22.5) and c2 < 8
pt = cross(m0, [.06, 0], [0, .06])
assert el[0].min() > -1.6 and el[0].max() < 1.6 and el[1].max() < 1.6
VIS["s0"] = [chart("mv-box-vs-ellipse", "line", "Two separate tests are not one joint test",
    "Plane picture around a sample mean at the origin for n = 25 and correlation 0.8: a tilted ellipse (the joint T² region) crossing "
    "a square (two separate 95 percent t intervals), longer than it along the diagonal and much narrower across, and a small cross at (0.6, −0.6). The cross lies inside the square but outside the ellipse.",
    None, [lines("joint T² region", el), lines("separate t intervals", box, "alt"), lines("hypothesised mean (0.6, −0.6)", pt, "aux")],
    at=1, equal=True, xmin=-1.6, xmax=1.6, ymin=-1.6, ymax=1.6, xlab="variable 1", ylab="variable 2",
    caption="Each coordinate of the cross is acceptable on its own, yet the pair is far from the sample mean in the direction where the variables rarely differ. "
            "Here T² = %.1f exceeds the critical value %.2f, so H₀ is rejected." % (T2, c2))]

# s1 body[1]: Euclidean circle versus Mahalanobis ellipse through the same displacement
S = np.array([[1, .8], [.8, 1.]]); d = np.array([2., -1.])
D2 = d @ np.linalg.solve(S, d); eu = np.linalg.norm(d)
circ = ellipse([0, 0], np.eye(2), eu); mah = ellipse([0, 0], S, np.sqrt(D2))
q = eu * np.array([1, 1]) / np.sqrt(2); assert q @ np.linalg.solve(S, q) < D2
assert abs(D2 - 8.2 / .36) < 1e-9
assert max(abs(mah[0]).max(), abs(mah[1]).max()) < 5
VIS["s1"] = [chart("mv-euclid-mahal", "line", "Same Euclidean distance, very different Mahalanobis distance",
    "Plane picture with a circle of radius %.2f and a tilted ellipse through the same displacement (2, −1) from the origin, for correlation 0.8. "
    "The ellipse is long along the diagonal and narrow across it, so the displacement (2, −1) lies far out on it." % eu,
    None, [lines("equal Euclidean distance", circ), lines("equal Mahalanobis distance", mah, "alt"), series("displacement (2, −1)", [0, d[1]], "aux", x=[0, d[0]])],
    at=1, equal=True, xmin=-5, xmax=5, ymin=-5, ymax=5,
    caption="The circle treats every direction alike. The ellipse follows the correlation: straight along the diagonal a distance of %.2f is only D² = %.1f, but the displacement (2, −1), which has the same length, is D² = %.1f."
            % (eu, q @ np.linalg.solve(S, q), D2))]

# s2 blocks[2]: T2 -> F, n = 8, p = 2, T2 = 12 (the completion's numbers)
n, p, T = 8, 2, 12.
Fobs = (n - p) / (p * (n - 1)) * T; df1, df2 = p, n - p
crit = fdist.ppf(.95, df1, df2)
assert abs(Fobs - 36 / 7) < 1e-12 and abs(fdist.sf(Fobs, df1, df2) - 0.05) < 2e-3 and abs(crit - Fobs) < 1e-2
xg = np.linspace(0, 10, 201)
VIS["s2"] = [chart("mv-F-tail", "area", "Where T² lands on its F curve",
    "Density of the F distribution with 2 and 6 degrees of freedom on 0 to 10, with the right tail beyond %.2f shaded. "
    "The converted statistic from T² = 12 with n = 8 is %.2f, which sits at the edge of that tail." % (crit, Fobs),
    xg, [series("F(2, 6) density", fdist.pdf(xg, df1, df2))],
    at=2, xlab="F", ylab="density", ymin=0, ymax=1.05, shade={"from": float(crit), "to": 10, "series": 0, "label": "5% rejection region"},
    marks=[{"x": float(Fobs), "label": "observed F = %.2f" % Fobs}],
    caption="T² = 12 becomes F = (n − p)/(p(n − 1)) · T² = 6/14 · 12 = %.2f on (2, 6) degrees of freedom. The upper 5%% point of that F is %.2f, so this value sits on the boundary (p ≈ %.3f)."
            % (Fobs, crit, fdist.sf(Fobs, df1, df2)))]
assert fdist.pdf(xg[1:], df1, df2).max() <= 1.05

# s6 blocks[2]: which formula for which design, with the numbers for p = 2
n1, n2, p = 10, 10, 2; N = n1 + n2; n = 8
VIS["s6"] = [compare("mv-design", "Three designs, three versions of T²",
    "Three columns: one sample or paired, two independent samples, and what not to mix. For p = 2, the one-sample F has 2 and n − 2 degrees of freedom; "
    "the two-sample F has 2 and N − 3.",
    [("One sample or paired", "ac", ["Paired data: form dᵢ = Xᵢ − Yᵢ first.", "T² = n(d̄ − 0)′S⁻¹(d̄ − 0), S from the dᵢ.",
        "F factor (n − p)/(p(n − 1)); for p = 2, n = 8: %d/%d on (%d, %d) df." % (n - p, p * (n - 1), p, n - p)]),
     ("Two independent samples", "ok", ["Pooled S_p, common covariance assumed.", "T² = [n₁n₂/N](x̄₁ − x̄₂)′S_p⁻¹(x̄₁ − x̄₂).",
        "F factor (N − p − 1)/(p(N − 2)); for n₁ = n₂ = 10: %d/%d on (%d, %d) df." % (N - p - 1, p * (N - 2), p, N - p - 1)]),
     ("The trap", "bad", ["Not the one-sample formula with n replaced by N.", "Different scaling and different degrees of freedom.",
        "Check the design first, then pick the formula."])],
    at=2, caption="Read the design first. It fixes the covariance estimate, the multiplier and the F degrees of freedom together.")]
write(SEED, VIS, "1.10", "visuals added: box vs T² ellipse, Euclidean vs Mahalanobis, F tail, design comparison; every number computed in visuals_mv4.py")
