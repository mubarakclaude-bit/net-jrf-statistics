# -*- coding: utf-8 -*-
"""Visuals for multivariate-t5 (Wishart), seed/lesson_multivariate_t5.json."""
from visuals_mv_common import *
from scipy.stats import chi2
SEED = "seed/lesson_multivariate_t5.json"
VIS = {}

# s1 body[2]: p = 1, W/n = chi-square(n)/n piles up at 1
ys = np.linspace(0.02, 3, 150)
dens = lambda n: n * chi2.pdf(n * ys, n)
ns = (2, 5, 10, 30, 100)
for n in ns: assert abs(chi2.var(n) / n ** 2 - 2 / n) < 1e-12
assert max(dens(n).max() for n in ns) < 3.2
fr = [frame("n = %d" % n, [dens(n)], note="n = %d: the spread of W/n is √(2/n) = %.2f." % (n, np.sqrt(2 / n))) for n in ns]
VIS["s1"] = [chart("mv-chi-over-n", "line", "W/n for p = 1 closes in on Σ as n grows",
    "Animated density curve of a chi-square variable divided by its degrees of freedom, for n = 2, 5, 10, 30 and 100. "
    "The curve is wide and skewed at n = 2 and becomes a narrow spike at 1 by n = 100.",
    ys, [series("density of W/n", dens(2))], at=2, xlab="W/n (with σ² = 1)", ylab="density", ymin=0, ymax=3.2,
    marks=[{"x": 1, "label": "σ² = 1"}], frames=fr, ms=1200,
    caption="Press play. For p = 1 the Wishart matrix is σ² times a chi-square, with mean nσ². Dividing by n, the average is always 1 and the spread shrinks like √(2/n).")]

# s2 blocks[3]: E(W) = n Sigma, drawn as the contour of W/n against that of Sigma
Sg = np.array([[2., 1.], [1., 1.5]]); rng = np.random.default_rng(7)
Zs = rng.multivariate_normal([0, 0], Sg, 3000)
sims = np.array([sum(np.outer(z, z) for z in rng.multivariate_normal([0, 0], Sg, 5)) for _ in range(4000)]).mean(0)
assert np.allclose(sims / 5, Sg, atol=0.08)                          # E(W) = n Sigma, checked by simulation
base = ellipse([0, 0], Sg, 1); frames = []
for n in (2, 4, 8, 25, 100, 1000):
    Wn = Zs[:n].T @ Zs[:n] / n
    el = ellipse([0, 0], Wn, 1); frames.append(frame("n = %d" % n, [base[1], el[1]], xs=[base[0], el[0]],
        note="n = %d: the dashed contour is W/n for the first %d draws; the solid contour is the true Σ." % (n, n)))
assert np.allclose(Zs[:1000].T @ Zs[:1000] / 1000, Sg, atol=0.2)
f0 = frames[0]["series"]
VIS["s2"] = [chart("mv-W-over-n", "line", "W/n estimates Σ: the Wishart mean is nΣ",
    "Animated plane picture with a fixed ellipse for the true covariance and a second ellipse for the sum of outer products W divided by n, "
    "for n from 2 to 1000. The second ellipse starts far from the first and settles onto it as n grows.",
    None, [series("contour of Σ", f0[0]["y"], x=f0[0]["x"]), series("contour of W/n", f0[1]["y"], "alt", x=f0[1]["x"])],
    at=3, equal=True, xmin=-4, xmax=4, ymin=-4, ymax=4, xlab="x₁", ylab="x₂", frames=frames, ms=1300,
    caption="Press play. Each ZZ′ is a rank-one matrix, a flat ellipse. Their sum W has mean nΣ, so W/n is centred on Σ and settles on it as n grows.")]
for f in frames: assert max(np.abs(f["series"][1]["x"]).max(), np.abs(f["series"][1]["y"]).max()) < 4

# s2 blocks[1]: parameter roles
VIS["s2"].append(anatomy("mv-W-anatomy", "Reading W ~ W_p(n, Σ)",
    "The notation W ~ Wp(n, Σ) broken into its parts: W, a random p by p matrix; p, the order; n, the degrees of freedom; Σ, the scale matrix.",
    [("W", "random p×p matrix, the sum of n outer products", "ac"), ("~ W", None, None), ("p", "order: W is p × p", "ok"),
     ("(n,", "degrees of freedom: how many vectors", "och"), ("Σ)", "scale: E(W) = nΣ", "bad")], at=1,
    caption="Only these three numbers set the distribution. Seven N₃(0, I₃) vectors give W₃(7, I₃), with mean 7·I₃."))
# s6 blocks[0]: addition
assert 4 + 6 == 10
VIS["s6"] = [anatomy("mv-W-add", "Adding independent Wisharts on a common scale",
    "Two independent Wishart matrices with the same scale Σ add up to a Wishart matrix with the degrees of freedom added: 4 plus 6 gives 10.",
    [("W₁ ~ W₃(4, 2I)", "n₁ = 4", "ac"), ("+", None, None), ("W₂ ~ W₃(6, 2I)", "n₂ = 6", "och"), ("=", None, None), ("W₁+W₂ ~ W₃(10, 2I)", "n = 10, mean 10·2I = 20I", "ok")],
    at=0, caption="The scale matrix must match; only the degrees of freedom add. This is the matrix form of χ²ₘ + χ²ₙ = χ²ₘ₊ₙ.")]
write(SEED, VIS, "1.10", "visuals added: chi-square over n, W/n ellipse, W notation anatomy, addition anatomy; every number computed in visuals_mv5.py")
