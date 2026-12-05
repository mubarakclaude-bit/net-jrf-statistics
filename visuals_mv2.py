# -*- coding: utf-8 -*-
"""Visuals for multivariate-t2, seed/lesson_multivariate_t2.json."""
from visuals_mv_common import *
SEED = "seed/lesson_multivariate_t2.json"
VIS = {}

# s3 blocks[2]: partial correlation = correlation of residuals. R from the worked example.
R = np.array([[1, .7, .5], [.7, 1, .4], [.5, .4, 1.]])
r12, r13, r23 = .7, .5, .4
pc = (r12 - r13 * r23) / np.sqrt((1 - r13 ** 2) * (1 - r23 ** 2))
Z = exact_sample([0, 0, 0], R, 70, seed=3)
x1, x2, x3 = Z.T
assert np.allclose(np.corrcoef(Z.T), R)
res = lambda y, x: y - np.polyval(np.polyfit(x, y, 1), x)
e1, e2 = res(x1, x3), res(x2, x3)
assert abs(np.corrcoef(e1, e2)[0, 1] - pc) < 1e-9 and abs(pc - 0.63) < 0.001
frames = []
for t in (0, .25, .5, .75, 1):
    px, py = (1 - t) * x1 + t * e1, (1 - t) * x2 + t * e2
    k, c0 = np.polyfit(px, py, 1); cr = np.corrcoef(px, py)[0, 1]
    lx = np.linspace(-3.5, 3.5, 150)     # scatter charts draw dots, so a line is a dense row of them
    lab = "raw data" if t == 0 else ("X₃ removed" if t == 1 else "removing X₃: %d%%" % round(100 * t))
    frames.append(frame(lab, [py, k * lx + c0], xs=[px, lx],
        note="%s: the correlation of the plotted points is %.2f." % (lab, cr)))
assert max(np.abs(np.r_[x1, x2, e1, e2]).max(), 0) < 3.5
f0 = frames[0]["series"]
VIS["s3"] = [chart("mv-residuals", "line", "Controlling X₃ means plotting residuals",
    "Animated plane picture of 70 points. At the start the plot is X₁ against X₂ with correlation 0.70. "
    "As the linear effect of X₃ is removed from both, the points move to the residual plot, where the correlation is 0.63.",
    None, [series("X₁ against X₂", f0[0]["y"], x=f0[0]["x"]), series("least-squares line", f0[1]["y"], "alt", x=f0[1]["x"])],
    at=2, xmin=-3.5, xmax=3.5, ymin=-3.5, ymax=3.5, xlab="X₁ (or its residual)", ylab="X₂ (or its residual)", frames=frames, ms=1100,
    caption="Press play. The raw correlation is 0.70 and falls to the partial correlation 0.63 once X₃ is regressed out of both variables.")]
VIS["s3"][0]["type"] = "scatter"

# s5 blocks[4]: equicorrelated predictors, R(p) -> sqrt(rho)
def Rp(rho, p): return rho * np.sqrt(p / (1 + (p - 1) * rho))
for rho, p in ((.3, 5), (.5, 4)):                                   # check against r' RXX^-1 r
    RXX = (1 - rho) * np.eye(p) + rho * np.ones((p, p)); r = rho * np.ones(p)
    assert abs(np.sqrt(r @ np.linalg.solve(RXX, r)) - Rp(rho, p)) < 1e-12
ps = list(range(1, 31))
for rho in (.3, .5): assert Rp(rho, 10 ** 6) - np.sqrt(rho) < 1e-3 and Rp(rho, 30) < np.sqrt(rho)
VIS["s5"] = [chart("mv-R-vs-p", "line", "More equally useful predictors: R climbs, then flattens below 1",
    "Two rising curves of multiple R against the number of predictors from 1 to 30, for rho 0.3 and 0.5. Each levels off at the "
    "square root of rho, about 0.55 and 0.71, and never reaches 1.",
    ps, [series("ρ = 0.3", [Rp(.3, p) for p in ps]), series("ρ = 0.5", [Rp(.5, p) for p in ps], "alt")],
    at=4, xlab="number of predictors p", ylab="multiple R", ymin=0, ymax=1, hline=[{"y": float(np.sqrt(.3)), "label": "√0.3"}, {"y": float(np.sqrt(.5)), "label": "√0.5"}],
    caption="Past a handful of predictors, adding more equally correlated ones barely helps: R approaches √ρ, not 1.")]

# s6 blocks[2]: R2 against r12 for rY1 = .6, rY2 = .5
a, b_ = .6, .5
R2 = lambda r12: (a * a + b_ * b_ - 2 * a * b_ * r12) / (1 - r12 ** 2)
w = np.sqrt((1 - a * a) * (1 - b_ * b_)); lo, hi = a * b_ - w, a * b_ + w   # r12 range that keeps R positive definite
rr = np.linspace(lo + .005, hi - .005, 91)
assert abs(R2(.2) - 0.5104) < 1e-4 and max(R2(v) for v in rr) <= 1 and min(rr) < 0
assert R2(-.2) > R2(0) > R2(.2)
assert abs(R2(b_ / a) - a * a) < 1e-12                               # Y2 adds nothing at r12 = rY2/rY1
assert R2(0) == a * a + b_ * b_ and all(R2(v) >= a * a - 1e-12 for v in rr)
VIS["s6"] = [chart("mv-R2-r12", "line", "R² depends on how the predictors correlate with each other",
    "Curve of R squared against the correlation between two predictors, with rY1 = 0.6 and rY2 = 0.5. R squared is "
    "%.2f at r12 = 0.2 and %.2f when the predictors are uncorrelated. It touches 0.36 at r12 = 0.83, and is higher when r12 is negative. Only r12 between -0.39 and 0.99 is possible for these two correlations."
    % (R2(.2), R2(0)),
    rr, [series("R² from both predictors", [R2(v) for v in rr]), series("R² from X₁ alone = 0.36", [a * a] * len(rr), "alt")],
    at=2, ymax=1, xlab="r₁₂, correlation between the predictors", ylab="R²", ymin=0,
    marks=[{"x": 0.2, "label": "r₁₂ = 0.2"}, {"x": float(b_ / a), "label": "r₁₂ = rY2/rY1", "style": "alt"}],
    caption="Overlapping predictors share information, so R² is smaller. At r₁₂ = rY2/rY1 the second predictor adds nothing, and the curve touches the "
            "R² of X₁ alone.")]
write(SEED, VIS, "1.1", "visuals added: residual-correlation animation, equicorrelated R curve, R² against r12; every number computed in visuals_mv2.py")
