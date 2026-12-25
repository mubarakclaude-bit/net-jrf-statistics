#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Gaps found by checking all 130 Statistics lessons against the redesign brief:
  1. twenty explore scenes showed a slider from another subject (Spearman's rho in regression, a generic discrete law in sampling
     and Markov chains). The slider goes; the scene keeps or gets a playable drawing of its own topic;
  2. the ten comparisons the brief names, each with meaning, definition, main difference, example and exam trap;
  3. drawings the brief names that were missing, and drawings that break a run of more than three paragraphs.
Every plotted value is computed here, and numbers quoted in words are asserted. Ids start "play-" so that
tools/visuals_lib.write() keeps them when a lesson's own visuals script runs."""
import glob, io, re, sys
from fractions import Fraction as F
from math import erf, exp, sqrt
sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import anatomy, chart, compare, frame, series, states, steps
from teach_lib import lesson, next_version, sync_visual_scripts

BASE = "afcd919"
V, T, AT, DROP = {}, {}, {}, []
def near(a, b, d=2): assert abs(a - b) <= .5 * 10**-d + 1e-9, (a, b)
def g(v, d=2):
    t = "%.*f" % (d, v)
    if "." in t: t = t.rstrip("0").rstrip(".")
    return "0" if t == "-0" else t.replace("-", "−")
def put(stem, scene, v): V.setdefault(stem, []).append((scene, v))
def play(stem, scene, at, vid, typ, title, alt, x, labels, frames, caption, **kw):
    """labels: [(name, style, dots)]; frames: [(label, [ys], note, xs or None)]"""
    f0 = frames[0]; xs = f0[3] or [None] * len(labels)
    ser = [series(n, y, s, x=xv, dots=d) for (n, s, d), y, xv in zip(labels, f0[1], xs)]
    put(stem, scene, chart(vid, typ, title, alt, x, ser, at=at, caption=caption, frames=[frame(a, y, n, None, q) for a, y, n, q in frames], **kw))
ROWS = ["Meaning", "Mathematical definition", "Main difference", "Example", "Exam trap"]
def versus(stem, scene, caption, a, b, A, B):
    assert len(A) == len(B) == 5
    T[stem] = (scene, {"caption": caption, "head": ["", a, b], "rows": [[r, p, q] for r, p, q in zip(ROWS, A, B)]})

# ---------- 1. explore scenes ----------
DROP += [("rg1", "s2"), ("rg1", "s8"), ("rg2", "s2"), ("rg2", "s8"), ("rg3", "s2"), ("rg5", "s2"), ("rg5", "s8"), ("rg6", "s2"), ("rg7", "s2"),
         ("sampling_t2", "s2s3"), ("stochastic_t1", "s2"), ("stochastic_t2", "s2")] + [("sampling_t%d" % i, "s2") for i in (1, 3, 4, 5, 6, 7, 8, 9)]
xv = np.array([2., 1.]); H = np.outer(xv, xv) / (xv @ xv); assert np.allclose(H, [[.8, .4], [.4, .2]]) and np.allclose(H @ H, H)
def hat(y): return H @ np.array(y, float)
Y = [(1, 3), (0, 5), (3, 4), (5, 0), (4, 2)]
assert [tuple(np.round(hat(y), 9)) for y in Y] == [(2, 1), (2, 1), (4, 2), (4, 2), (4, 2)]
geo = [("column space of X", "aux", False), ("from y to ŷ", "alt", False), ("ŷ = Hy", "main", False)]
play("rg1", "s2", 2, "play-hat", "line", "Move y and see where H sends it",
     "A plane with equal axes for n = 2. The column space is the line through (2, 1). Five responses y are joined to their fitted vectors, which always lie on that line. The last response is already on the line and does not move.",
     None, geo, [("y = (%d, %d)" % y, [[-1, 3], [y[1], hat(y)[1]], [0, hat(y)[1]]], "Hy = (%s, %s)." % (g(hat(y)[0]), g(hat(y)[1])) + (" This y is already on the line, so H leaves it alone." if y == (4, 2) else ""), [[-2, 6], [y[0], hat(y)[0]], [0, hat(y)[0]]]) for y in Y],
     "Here n = 2 and X is the single column (2, 1)′, so H has rows (0.8, 0.4) and (0.4, 0.2). Wherever y starts, Hy lands on the line, straight across from y.",
     xmin=-2, xmax=6, ymin=-1, ymax=5, equal=True, xlab="first observation", ylab="second observation")
y0 = np.array([1., 3.]); TR = (0, .5, 1, 1.5, 2)
assert [float(xv @ (y0 - t * xv)) for t in TR] == [5, 2.5, 0, -2.5, -5] and [float(((y0 - t * xv)**2).sum()) for t in TR] == [10, 6.25, 5, 6.25, 10]
play("rg1", "s8", 1, "play-angle", "line", "Slide the coefficient until the residual stands at a right angle",
     "A plane with equal axes. The response (1, 3) is joined to a trial fitted vector t times (2, 1) on the column-space line. As t goes 0, 0.5, 1, 1.5, 2 the product x′e goes 5, 2.5, 0, −2.5, −5. At t = 1 the residual is perpendicular to the line.",
     None, [("column space of X", "aux", False), ("residual e", "alt", False), ("trial fit", "main", False)],
     [("t = " + g(t), [[-1, 2.5], [3, t], [0, t]], "x′e = %s. " % g(xv @ (y0 - t * xv)) + ("The residual is perpendicular: this is the OLS fit." if t == 1 else "Not zero, so this is not the OLS fit."), [[-2, 5], [1, 2 * t], [0, 2 * t]]) for t in TR],
     "X is the single column (2, 1)′ and y = (1, 3)′. The normal equation X′e = 0 picks out one point on the line: the one where the residual makes a right angle.",
     xmin=-2, xmax=5, ymin=-1, ymax=4, equal=True, xlab="first observation", ylab="second observation")
X5 = np.arange(1, 6.); Y5 = np.array([2., 3, 5, 4, 6]); SL = (.3, .6, .9, 1.2, 1.5)
fit = lambda b: 4 + b * (X5 - 3); rss = lambda b: float(((Y5 - fit(b))**2).sum())
near(((X5 - 3) * (Y5 - 4)).sum() / ((X5 - 3)**2).sum(), .9); near(rss(.9), 1.9); near(rss(.6), 2.8); near(rss(1.2), 2.8); near(rss(.3), 5.5)
def comb(b):
    x, y = [], []
    for a, c, f in zip(X5, Y5, fit(b)): x += [a, a, a]; y += [f, c, f]
    return x, y
play("rg2", "s2", 1, "play-line", "line", "Turn the fitted line and watch the residual sum of squares",
     "Five data points and a line through their mean (3, 4), with a vertical stroke from the line to each point. As the slope goes 0.3, 0.6, 0.9, 1.2, 1.5 the residual sum of squares goes 5.5, 2.8, 1.9, 2.8, 5.5. The smallest is at slope 0.9.",
     None, [("line and residuals", "main", False), ("data", "alt", True)],
     [("slope " + g(b), [comb(b)[1], Y5], "RSS = %s and Σxᵢeᵢ = %s." % (g(rss(b)), g(X5 @ (Y5 - fit(b)))) + (" Both conditions meet here: smallest RSS, zero cross-product." if b == .9 else ""), [comb(b)[0], X5]) for b in SL],
     "The data are (1, 2), (2, 3), (3, 5), (4, 4), (5, 6). RSS is smallest at the slope where the residuals are orthogonal to x. That is what X′e = 0 says.",
     xmin=0, xmax=6, ymin=0, ymax=8, xlab="x", ylab="y")
near(X5 @ (Y5 - fit(.9)), 0)
R1 = np.array([1., 2.]); b1, b2 = np.array([5., 0.]), np.array([1., 2.]); assert R1 @ b1 == R1 @ b2 == 5
AS = [(1, 2), (1.5, 3), (1, 0), (0, 1), (2, 1)]
def est(a): return np.linalg.matrix_rank(np.array([R1, 2 * R1, a])) == 1
assert [est(a) for a in AS] == [True, True, False, False, False]
play("rg2", "s8", 2, "play-rowspace", "line", "Pick a combination a and test it against the row space",
     "A plane with the row space drawn as the line through (1, 2). Five choices of a are plotted. (1, 2) and (1.5, 3) are on the line and estimable. (1, 0), (0, 1) and (2, 1) are off it and not estimable.",
     None, [("row space of X", "aux", False), ("a", "main", True)],
     [("a = (%s, %s)" % (g(a[0]), g(a[1])), [[-1, 4], [a[1]]], "a′β is %s at β = (5, 0) and %s at β = (1, 2). %s" % (g(np.dot(a, b1)), g(np.dot(a, b2)), "Same value: estimable." if est(a) else "The data cannot tell these two β apart, so a′β is not estimable."), [[-.5, 2], [a[0]]]) for a in AS],
     "X has rows (1, 2) and (2, 4). The vectors β = (5, 0) and β = (1, 2) give the same mean Xβ = (5, 10). A combination that differs between them cannot be learned from the data.",
     xmin=-1, xmax=3, ymin=-1, ymax=4, xlab="a₁", ylab="a₂")
S3 = (.3, .5, .7, .9, 1.1); parts = lambda b: [10 * b * b, rss(b), 2 * float((Y5 - fit(b)) @ (fit(b) - 4))]
for b in S3: near(sum(parts(b)), 10)
near(parts(.9)[0], 8.1); near(parts(.9)[2], 0)
play("rg3", "s2", 2, "play-cross", "bar", "The cross-product goes to zero at the least-squares fit",
     "Three bars for a line through the mean with a changing slope: squared fitted deviations, squared residuals and twice the cross-product. They always add to 10. At the least-squares slope 0.9 they are 8.1, 1.9 and 0.",
     [1, 2, 3], [("sum of squares", "main", False)],
     [("slope " + g(b), [parts(b)], "%s + %s %s %s = 10." % (g(parts(b)[0]), g(parts(b)[1]), "−" if parts(b)[2] < -1e-9 else "+", g(abs(parts(b)[2])))
       + (" The cross-product is zero, so TSS = RegSS + RSS." if b == .9 else " The cross-product is still there."), None) for b in S3],
     "Data (1, 2), (2, 3), (3, 5), (4, 4), (5, 6), with TSS = 10. For other slopes the expansion needs the third bar. The two-term split belongs to the least-squares fit.",
     xlabels=["fitted", "residual", "2 × cross"], ylab="sum of squares", ymin=-6, ymax=13)
RJ = (0, .5, .75, .9, .95); vif = lambda r: 1 / (1 - r)
for r, v in zip(RJ, (1, 2, 4, 10, 20)): near(vif(r), v)
play("rg5", "s8", 2, "play-vif", "bar", "Raise the auxiliary R² and watch the standard error",
     "Two bars: the variance inflation factor and its square root, the factor on the standard error. As R² goes 0, 0.5, 0.75, 0.9, 0.95 the VIF goes 1, 2, 4, 10, 20 and the standard error factor 1, 1.41, 2, 3.16, 4.47.",
     [1, 2], [("factor", "main", False)], [("Rⱼ² = " + g(r), [[vif(r), sqrt(vif(r))]], "VIF = 1/(1 − %s) = %s. " % (g(r), g(vif(r))) + ("No overlap: nothing is inflated." if r == 0 else "The standard error is %s times as large as with no overlap." % g(sqrt(vif(r)))), None) for r in RJ],
     "The error variance and the spread of xⱼ are held fixed. A VIF of 4 doubles the standard error. It does not multiply it by 4.", xlabels=["variance (VIF)", "standard error"], ylab="times as large", ymin=0, ymax=21)
pr = [(10, 20), (10, 30), (20, 30)]; ht = [float(F(sum(p)) / F(2, 3)) for p in pr]; assert ht == [45, 60, 75] and sum(ht) / 3 == 60
play("sampling_t1", "s2", 1, "play-ht", "bar", "Draw every possible sample, one at a time",
     "Four bars: the HT total from the pairs 10 and 20, 10 and 30, 20 and 30, and the average of the estimates so far. The estimates are 45, 60 and 75. The average goes 45, 52.5, 60.",
     [1, 2, 3, 4], [("HT estimate of the total", "main", False)],
     [("%d of 3 samples" % k, [ht[:k] + [0] * (3 - k) + [sum(ht[:k]) / k]], "Sample {%d, %d}: (%d + %d) ÷ 2/3 = %s. Average so far %s." % (*pr[k - 1], *pr[k - 1], g(ht[k - 1]), g(sum(ht[:k]) / k)), None) for k in (1, 2, 3)],
     "Each pair has probability 1/3. Only one sample hits the true total of 60, but the average over all three does. That is design-unbiasedness.", xlabels=["{10, 20}", "{10, 30}", "{20, 30}", "average"], ylab="estimated total", ymin=0, ymax=80)
AL = [(10, 50), (20, 40), (30, 30), (40, 20), (50, 10)]; near((100 * 10 + 200 * 20) / 300, 16.67)
raw = lambda a: (10 * a[0] + 20 * a[1]) / 60; near(raw((20, 40)), 16.67); near(raw((50, 10)), 11.67)
play("sampling_t2", "s2s3", 2, "play-alloc", "bar", "Change the allocation and see which mean moves",
     "Two bars: the weighted mean with population shares and the plain mean of the 60 sampled values. The weighted mean stays at 16.67. The plain mean goes 18.33, 16.67, 15, 13.33, 11.67 as more of the sample is taken from stratum 1.",
     [1, 2], [("mean", "main", False)], [("n₁ = %d, n₂ = %d" % a, [[50 / 3, raw(a)]], "Weighted: (1/3) × 10 + (2/3) × 20 = 16.67. Plain mean of the sample: %s." % g(raw(a)) + (" They agree because this allocation is proportional." if a == (20, 40) else ""), None) for a in AL],
     "Stratum means 10 and 20, with N₁ = 100 and N₂ = 200. The population weights keep the answer right under every allocation.", xlabels=["weighted by W_h", "plain mean"], ylab="estimated mean", ymin=0, ymax=20)
SM = [(3, 12000), (3.5, 14200), (4, 15900), (4.5, 18300), (5, 19800)]; ra = lambda s: 4 * s[1] / s[0]
near(ra(SM[0]), 16000); assert max(map(ra, SM)) - min(map(ra, SM)) < 440 and SM[-1][1] - SM[0][1] == 7800
play("sampling_t3", "s2", 1, "play-ratio", "bar", "Five samples: the plain mean wanders, the ratio estimate holds",
     "Two bars, the sample mean and the ratio estimate, for five samples. The sample mean runs from 12,000 to 19,800. The ratio estimate stays between 15,840 and 16,267.",
     [1, 2], [("estimate of the mean", "main", False)], [("x̄ = %s, ȳ = %s" % (g(s[0]), format(s[1], ",")), [[s[1], ra(s)]], "Factor 4/%s = %s. Ratio estimate %s." % (g(s[0]), g(4 / s[0], 3), format(int(round(ra(s))), ",")), None) for s in SM],
     "Invented samples, with X̄ = 4 known. A sample short on x is short on y too. The factor X̄/x̄ puts most of that back.", xlabels=["sample mean ȳ", "ratio estimate"], ylab="estimate", ymin=0, ymax=21000)
near(ra(SM[1]), 16229, 0); near(ra(SM[4]), 15840); near(ra(SM[3]), 16267, 0)
CT = [20, 25, 30, 25]; tot = [20 * sum(CT[:k]) / k for k in (1, 2, 3, 4)]; assert tot == [400, 450, 500, 500]
play("sampling_t4", "s2", 1, "play-expand", "bar", "Add clusters one at a time and expand",
     "Three bars: the total of the clusters seen, the part filled in for the clusters not seen, and the estimated population total. With one to four clusters the estimate is 400, 450, 500 and 500.",
     [1, 2, 3], [("total", "main", False)], [("n = %d of 20 clusters" % k, [[sum(CT[:k]), tot[k - 1] - sum(CT[:k]), tot[k - 1]]], "Factor M/n = 20/%d = %s. Estimate %s × %d = %s." % (k, g(20 / k), g(20 / k), sum(CT[:k]), g(tot[k - 1])) if 20 % k == 0 else
       "Factor M/n = 20/3. Estimate (20/3) × %d = %s." % (sum(CT[:k]), g(tot[k - 1])), None) for k in (1, 2, 3, 4)],
     "Cluster totals 20, 25, 30 and 25. Most of the estimate stands for clusters nobody visited, which is why the factor M/n has to be right.", xlabels=["seen", "filled in", "estimate"], ylab="population total", ymin=0, ymax=520)
Z = (1, 2, 3, 5, 7)
play("sampling_t6", "s2", 1, "play-size", "bar", "Grow one unit and every probability moves",
     "Three bars, the PPS draw probabilities of units with sizes 1, 2 and z. As z goes 1, 2, 3, 5, 7 the third probability goes 0.25, 0.4, 0.5, 0.625, 0.7 and the other two shrink.",
     [1, 2, 3], [("draw probability", "main", False)], [("sizes 1, 2, %d" % z, [[1 / (3 + z), 2 / (3 + z), z / (3 + z)]], "Total %d. Probabilities 1/%d, 2/%d and %d/%d." % (3 + z, 3 + z, 3 + z, z, 3 + z), None) for z in Z],
     "The size sits in the total as well as on top, so the third probability grows more slowly than the size. The three bars always add to 1.", xlabels=["size 1", "size 2", "size z"], ylab="probability", ymin=0, ymax=.75)
PA = [(F(1, 3), F(1, 4)), (F(1, 3), F(1, 8)), (F(1, 6), F(1, 2)), (F(1, 6), F(1, 4)), (F(1, 2), F(1, 4))]
ov = [F(1, 2) * a * b for a, b in PA]; assert ov == [F(1, 24), F(1, 48), F(1, 24), F(1, 48), F(1, 16)]
play("sampling_t7", "s2", 1, "play-path", "bar", "Change one stage and follow the product",
     "Four bars: the district, village and household probabilities and their product. The products for five paths are 1/24, 1/48, 1/24, 1/48 and 1/16.",
     [1, 2, 3, 4], [("probability", "main", False)], [("village %s, household %s" % (a, b), [[.5, float(a), float(b), float(p)]], "1/2 × %s × %s = %s. Design weight %d." % (a, b, p, 1 / p), None) for (a, b), p in zip(PA, ov)],
     "The district stage stays at 1/2. Paths one and three differ at two stages and still give 1/24: only the product decides the weight.", xlabels=["district", "village", "household", "overall"], ylab="probability", ymin=0, ymax=.55)
put("sampling_t8", "s2", steps("play-classify", "Name the error, then press Next step", "Eight steps: four survey faults, each followed by its type: undercoverage, unit nonresponse, measurement error and processing error.",
    [("A new housing block is missing from the address list", "Which type is it?", None), ("Undercoverage", "Eligible households never had a chance of selection. The fault is in the frame.", None),
     ("A selected household is away on all three visits", "Which type is it?", None), ("Unit nonresponse", "It was on the frame and was selected, but gave no interview at all.", None),
     ("Asked about last year, a farmer gives the crop area from memory and is wrong", "Which type is it?", None), ("Measurement error", "There is an answer, but it differs from the true value because of recall.", None),
     ("The form says 35 and the data file says 53", "Which type is it?", None), ("Processing error", "The answer was right. It was damaged at data entry.", None)],
    at=2, caption="Ask where the fault entered: the frame, the contact, the answer or the office."))
PIJ = (.1, .15, .2, .25, .3); co = lambda p: (.2 - p) / p
for p, c in zip(PIJ, (1, 1 / 3, 0, -.2, -1 / 3)): near(co(p), c, 6)
play("sampling_t9", "s2", 1, "play-pair", "bar", "Raise the joint probability and watch the sign",
     "Three bars: the product 0.20, the joint inclusion probability and the SYG coefficient. As the joint probability goes 0.10, 0.15, 0.20, 0.25, 0.30 the coefficient goes 1, 0.333, 0, −0.2, −0.333.",
     [1, 2, 3], [("value", "main", False)], [("π_ij = " + "%.2f" % p, [[.2, p, co(p)]], "(0.20 − %.2f)/%.2f = %s. %s" % (p, p, g(co(p), 3), "Positive." if p < .2 else "Zero: the pair adds nothing." if p == .2 else "Negative."), None) for p in PIJ],
     "π_i = 0.4 and π_j = 0.5 stay fixed. The coefficient is positive only while the pair is selected together less often than the product.", xlabels=["π_iπ_j", "π_ij", "coefficient"], ylab="value", ymin=-.5, ymax=1.05)
A5 = (1, .75, .5, .25, 0); P2 = np.array([[.5, .5], [.25, .75]]); nx = lambda a: np.array([a, 1 - a]) @ P2
near(nx(1)[0], .5); near(nx(0)[0], .25); near(nx(.5)[0], .375, 3)
play("stochastic_t1", "s2", 1, "play-row", "bar", "Choose today's chances and read tomorrow's",
     "Two bars, the chances of Sunny and Rainy tomorrow. If today is surely Sunny they are 0.5 and 0.5, the first row. If today is surely Rainy they are 0.25 and 0.75, the second row. Mixed starts give values between.",
     [1, 2], [("chance tomorrow", "main", False)], [("P(Sunny today) = " + g(a), [list(nx(a))], ("Row Sunny of P." if a == 1 else "Row Rainy of P." if a == 0 else "%s × row Sunny + %s × row Rainy." % (g(a), g(1 - a))) + " Tomorrow: %s and %s." % (g(nx(a)[0], 4), g(nx(a)[1], 4)), None) for a in A5],
     "A row of P is tomorrow's distribution when today is certain. When today is uncertain, tomorrow is a mixture of the rows.", xlabels=["Sunny", "Rainy"], ylab="probability", ymin=0, ymax=.8)

# ---------- 2. the ten named comparisons ----------
Phi = lambda z: .5 * (1 + erf(z / sqrt(2)))
versus("t1", "s1b", "Statistic and estimator, for ten tosses with seven heads.", "Statistic", "Estimator",
    ["Any quantity computed from the data alone", "T(X₁,…,Xₙ), with no unknown parameter in it", "Needs no target", "Number of heads: ΣXᵢ = 7", "ΣXᵢ − 10p is not a statistic: it contains p"],
    ["A statistic chosen to guess a stated parameter", "θ̂ = T(X₁,…,Xₙ), used for θ", "Has a target, so it has a bias and a mean squared error", "Proportion of heads: 7/10 = 0.7, as a guess of p", "Every estimator is a statistic. It need not be a good one"])
near(np.mean([2, 0, 3, 1, 4]), 2)
versus("t5", "s3", "Parameter and estimate, for a Poisson sample.", "Parameter", "Estimate",
    ["A fixed number that describes the population", "θ in f(x; θ)", "The same whichever sample you draw", "The Poisson mean λ, unknown", "After the interval is computed, λ is not random: it is inside or it is not"],
    ["The number one sample gives for it", "θ̂(x₁,…,xₙ), at the observed values", "Changes from sample to sample", "Counts 2, 0, 3, 1, 4 give λ̂ = x̄ = 2", "Bias and variance belong to the estimator, not to the single number"])
near(2 * 4 / 25, .32); near(-1 / 5, -.2); near(.32 + .04, .36); near(2 / 4, .5)
versus("t6", "s7", "Bias and variance, for the normal variance with σ² = 1, n = 5 and divisor n.", "Bias", "Variance",
    ["How far the average estimate is from the target", "E[θ̂] − θ", "Compares the average with θ", "Divisor 5: bias −0.2", "Zero bias does not mean small error: divisor 4 has MSE 0.5, divisor 5 has 0.36"],
    ["How much the estimate scatters about its own average", "E[(θ̂ − E[θ̂])²]", "Never looks at θ, only at the spread", "Divisor 5: variance 0.32, so MSE = 0.32 + 0.04 = 0.36", "The bound 1/I(θ) is for unbiased estimators. A biased one can go below it"])
near(6 / 5 * 4, 4.8)
versus("t3", "s7", "MLE and UMVUE, for U(0, θ) with n = 5 and largest value 4.", "MLE", "UMVUE",
    ["The parameter value that makes the data most likely", "θ̂ maximises L(θ)", "Bias is allowed. The MLE of g(θ) is g(θ̂)", "x₍ₙ₎ = 4", "An MLE can be biased, and it need not be unique"],
    ["The unbiased estimator with the smallest variance at every θ", "E[U] = θ, and Var(U) ≤ Var(W) for every unbiased W and every θ", "Must be unbiased. Each g(θ) needs its own search", "(n + 1)x₍ₙ₎/n = (6/5) × 4 = 4.8", "It may not exist, and a biased estimator can have smaller MSE"])
versus("t2", "s3", "Sufficient and complete, for a sample from N(θ, 1).", "Sufficient", "Complete",
    ["T keeps everything the sample says about θ", "f(x; θ) = g(T(x), θ) h(x)", "A statement about the data once T is known", "The pair (X₁, X₂) is sufficient when n = 2", "Sufficient need not be complete: E[X₁ − X₂] = 0 for every θ, yet X₁ − X₂ is not 0"],
    ["No function of T averages to zero at every θ, except zero itself", "E[g(T)] = 0 for all θ gives P(g(T) = 0) = 1 for all θ", "A statement about the family of distributions of T", "ΣXᵢ is complete, and sufficient too", "Complete need not be sufficient: X₁ alone is complete, but it ignores X₂"])
versus("mle", "s7", "Consistent and unbiased: one is about growing n, the other about the n you have.", "Consistent", "Unbiased",
    ["The estimator closes in on θ as the sample grows", "P(|θ̂ₙ − θ| > ε) → 0 for every ε > 0", "Says what happens as n → ∞", "X₍ₙ₎ for U(0, θ): consistent, although its mean is nθ/(n + 1)", "Consistent need not be unbiased at any n"],
    ["The estimator is right on average", "E[θ̂] = θ for every θ", "Says what happens at a fixed n", "X₁ alone for a mean: unbiased at every n, never consistent if the data vary", "Unbiased need not be consistent. It is enough to add: variance → 0"])
c0 = 1.6449 / 3; near(c0, .548, 3); near(1 - Phi(3 * c0), .05, 3); near(Phi(3 * (c0 - 1)), .088, 3)
versus("t12", "s3", "Type I and Type II errors, for H₀: μ = 0 with σ = 1 and n = 9, rejecting when x̄ > 0.548.", "Type I error", "Type II error",
    ["Rejecting H₀ when it is true", "P(reject H₀), computed at a θ in H₀", "Fixed by the cut-off. Its largest value over H₀ is the size", "At μ = 0: P(x̄ > 0.548) = 0.05", "It is not the chance that H₀ is true after you reject it"],
    ["Not rejecting H₀ when it is false", "P(do not reject H₀) = 1 − power, computed at a θ in H₁", "Depends on the true value and on n as well as the cut-off", "At μ = 1: P(x̄ ≤ 0.548) = 0.088, so the power is 0.912", "Some books write β for this error and some for the power. Read the definition given"])
near(10 / sqrt(25), 2)
versus("pr9", "s6", "Population and sampling distributions, for exponential waiting times with mean 10 and samples of 25.", "Population distribution", "Sampling distribution of the mean",
    ["How single values vary", "X has mean μ and variance σ²", "Does not change with n", "Strongly skewed, with standard deviation 10", "A larger sample does not make the data normal"],
    ["How the sample mean varies over repeated samples", "x̄ has mean μ and variance σ²/n", "Narrows as n grows and gets closer to normal", "Close to normal, with standard deviation 10/√25 = 2", "Use σ/√n for a mean. Using σ is the usual slip"])
versus("ts9", "s7", "Stationary and ergodic, for the mean of a series.", "Stationary", "Ergodic for the mean",
    ["The mean and covariances are the same at every time", "E[yₜ] = μ and Cov(yₜ, yₜ₋ₖ) = γₖ for every t", "Compares many realisations at different times", "yₜ = Z + εₜ with one random Z: stationary, not ergodic", "Stationary does not imply ergodic"],
    ["One long realisation is enough to find the mean", "ȳ over T values → μ in mean square as T → ∞", "Follows a single realisation through time", "AR(1) with |φ| < 1: stationary and ergodic", "γₖ → 0 is enough for this, but it is not necessary"])
for k, v in zip((1, 2, 3), (.6, .36, .216)): near(.6**k, v, 6)
versus("ts2", "s7", "Autocorrelation and partial autocorrelation, for an AR(1) with φ = 0.6.", "Autocorrelation (ACF)", "Partial autocorrelation (PACF)",
    ["How strongly values k apart move together", "ρₖ = γₖ/γ₀", "Includes what is passed on through the values between", "0.6, 0.36, 0.216, … and never stops", "The ACF stops after lag q for an MA(q), not for an AR"],
    ["What lag k adds once lags 1 to k − 1 are known", "φₖₖ, the last coefficient when yₜ is regressed on yₜ₋₁,…,yₜ₋ₖ", "Removes what is passed on through the values between", "0.6, then 0, 0, …", "The PACF stops after lag p for an AR(p), not for an MA"])

# ---------- 3a. drawings the brief names ----------
LAM, n5 = 1.0, (2, 3, 5, 10, 20); vd = exp(-LAM) * (1 - exp(-LAM)); vr = lambda n: exp(-2 * LAM) * (exp(LAM / n) - 1)
near(vd, .2325, 4); near(vr(2), .0878, 4); near(vr(20), .0069, 4)
tt = np.arange(0, 60); pois = lambda m: np.exp(-m + tt * np.log(m) - np.array([sum(np.log(np.arange(1, k + 1))) for k in tt])); w = pois(5.); est5 = .8**tt
near((w * est5).sum(), exp(-1), 6); near((w * est5**2).sum() - (w * est5).sum()**2, vr(5), 6)
play("t3", "s3", 7, "play-rb", "bar", "What conditioning on the total does to the variance",
     "Two bars: the variance of the first guess, which uses only X₁, and the variance after conditioning on the total. The first stays at 0.2325. The second goes 0.0878, 0.0535, 0.03, 0.0142, 0.0069 for n = 2, 3, 5, 10, 20.",
     [1, 2], [("variance", "main", False)], [("n = %d" % n, [[vd, vr(n)]], "Before %s, after %s. Both average exp(−1) = 0.3679." % (g(vd, 4), g(vr(n), 4)), None) for n in n5],
     "Poisson data with λ = 1. The first guess of exp(−λ) is 1 if X₁ = 0 and 0 otherwise. Its Rao–Blackwell version is ((n − 1)/n) to the power ΣXᵢ. The average is unchanged and the variance falls.",
     xlabels=["first guess", "after Rao–Blackwell"], ylab="variance", ymin=0, ymax=.25)
near(vr(3), .0535, 4); near(vr(5), .03, 4); near(vr(10), .0142, 4)
near(1 / 3 * 1 + 2 / 3, 1)
put("stochastic_t3", "s2", states("play-absorb", "An absorbing chain, drawn", "State diagram. State 1 goes to state 2 with probability 1/3 and to state 3 with probability 2/3. State 2 goes to state 3 with probability 1. State 3 is absorbing.",
    [("1", None, None), ("2", None, None), ("3", None, "ok")], [("1", "2", "1/3"), ("1", "3", "2/3"), ("2", "3", "1"), ("3", "3", "1")], at=0, stochastic=True, caption="Every path ends at state 3, and nothing leaves it. State 3 is absorbing. The hitting time is the number of arrows followed on the way there."))
gx = np.linspace(-4, 12, 81); ND = [("X, N(5, 4)", 5, 2, 8), ("X − 2.5", 2.5, 2, 5.5), ("X − 5, centred", 0, 2, 3), ("(X − 5)/1.5", 0, 4 / 3, 2), ("Z = (X − 5)/2, N(0, 1)", 0, 1, 1.5)]
for _, m0, s0, c1 in ND: near(1 - Phi((c1 - m0) / s0), .0668, 4)
play("pr9", "s6", 0, "play-standard", "line", "Standardise in two moves: shift, then scale",
     "A normal curve with mean 5 and standard deviation 2 is moved left until it is centred at 0, then narrowed until its standard deviation is 1. The area to the right of the marked value stays 0.0668.",
     None, [("density", "main", False), ("area to the right, 0.0668", "alt", False)],
     [(lab, [np.exp(-.5 * ((gx - m0) / s0)**2) / s0 / sqrt(2 * np.pi), [0, exp(-.5 * ((c1 - m0) / s0)**2) / s0 / sqrt(2 * np.pi)]], "Mean %s, standard deviation %s. The value 8 has become %s." % (g(m0), g(s0), g(c1)) if c1 != 8 else "Mean 5, standard deviation 2. Watch the value 8.", [gx, [c1, c1]]) for lab, m0, s0, c1 in ND],
     "Subtracting the mean moves the curve and dividing by the standard deviation narrows it. The probability beyond the marked value never changes, so one table of N(0, 1) serves every normal law.", xmin=-4, xmax=12, ymin=0, ymax=.42, xlab="value", ylab="density")
tm = np.arange(1, 17); tr = 20 + tm; se = np.tile([4., -1, -5, 2], 4); ir = np.array([.6, -.4, .3, -.8, .5, .2, -.6, .4, -.3, .7, -.2, -.5, .4, -.1, .3, -.5]); ys = tr + se + ir
assert se[:4].sum() == 0 and abs(ir.sum()) < 1e-9
play("ts8", "s0", 1, "play-parts", "line", "Take a series apart, then put it back",
     "Sixteen quarters of an invented series as dots, with one part drawn at a time: the rising trend, the repeating seasonal part, the small irregular part, trend plus seasonal, and all three together, which passes through every dot.",
     tm, [("part shown", "main", False), ("observed series", "aux", True)],
     [(a, [v, ys], n, None) for a, v, n in [("trend", tr, "Rises by 1 each quarter, from 21 to 36."), ("seasonal", se, "Repeats 4, −1, −5, 2 every four quarters and adds to 0 over a year."), ("irregular", ir, "What is left over. It has no pattern to use."),
       ("trend + seasonal", tr + se, "Already close to the dots. The gaps are the irregular part."), ("all three", ys, "Trend + seasonal + irregular gives back every observation.")]],
     "Invented quarterly data built from an additive model. Decomposition runs this backwards: it starts from the dots and estimates the parts.", ymin=-8, ymax=42, xlab="quarter", ylab="value")

# ---------- 3b. drawings that break a long run of paragraphs ----------
put("10a5", "s1", compare("play-three", "The three systems at a glance", "Three columns: the census counts everyone at one date, civil registration records every event, and the sample registration system measures events in sample areas.",
    [("Census", None, ["Counts people at one date", "Everyone", "Gives the population"]), ("Civil registration (CRS)", None, ["Records births and deaths as they happen", "Everyone, in principle", "Gives legal records"]),
     ("Sample registration (SRS)", None, ["Records births and deaths as they happen", "A sample of areas", "Gives the vital rates"])], at=0, caption="Two questions separate them: people or events, and everyone or a sample?"))
lk = lambda l: l * l * exp(-12 * l); LL = (.02, .5, 2); near(lk(.02) * 1e4, 3.15); near(lk(.5) * 1e4, 6.2, 1); assert lk(2) < 1e-9
put("mle", "s1", chart("play-tries", "bar", "Three trial rates for failures at 3 and 9 hours", "Three bars of the joint density of failures at 3 and 9 hours, times 10,000. It is 3.15 at rate 0.02, 6.2 at rate 0.5 and practically 0 at rate 2.",
    [1, 2, 3], [series("joint density × 10⁴", [1e4 * lk(l) for l in LL])], at=2, xlabels=["λ = 0.02", "λ = 0.5", "λ = 2"], xlab="trial rate", ylab="density × 10⁴", ymin=0, ymax=7, caption="The two extreme rates explain the data worse than the one between them. The best rate is somewhere in the middle."))
put("pr5", "s1", compare("play-fixed", "What was fixed in advance?", "Three columns. Fixed trials gives the binomial, or the hypergeometric without replacement. Fixed successes gives the geometric or negative binomial. A fixed period gives the Poisson.",
    [("The number of trials", None, ["Binomial", "Hypergeometric, if drawn without replacement"]), ("The number of successes", None, ["Geometric: the first success", "Negative binomial: the rᵗʰ success"]), ("A period, with a rate", None, ["Poisson"])], at=2, caption="Find the fixed quantity first. The random one is what the question asks about."))
put("t1", "s1", compare("play-order", "Same count, different order", "Two sequences of ten tosses, each with seven heads and three tails, have the same probability: p to the 7 times (1 − p) to the 3.",
    [("Your tosses", None, ["H T H H T H T H H H", "7 heads, 3 tails", "Probability p⁷(1 − p)³"]), ("Another order", None, ["H H H H H H H T T T", "7 heads, 3 tails", "Probability p⁷(1 − p)³"])], at=3, caption="Whatever p is, the two orders are equally likely."))
assert "HTHHTHTHHH".count("H") == 7 == "HHHHHHHTTT".count("H")
put("t1", "s1", anatomy("play-factors", "Where p⁷(1 − p)³ comes from", "The probability of one sequence split into two factors: p to the 7 for the seven heads and (1 − p) to the 3 for the three tails.",
    [("p⁷", "one p for each of the 7 heads", "ac"), (" × ", None, None), ("(1 − p)³", "one 1 − p for each of the 3 tails", "och")], at=5))
put("t15", "s1", compare("play-level", "The same rule, fixed before or after", "Two columns. With α = 0.05 fixed first, a true null hypothesis is rejected 5% of the time. If α is raised to 0.10 whenever p lies between 0.05 and 0.10, it is rejected 10% of the time.",
    [("α = 0.05 fixed first", "ok", ["Reject when p ≤ 0.05", "False alarms when H₀ is true: 5%", "The report says 5%"]), ("α chosen after seeing p", "bad", ["p = 0.08, so use 0.10 instead", "False alarms when H₀ is true: 10%", "No fixed level describes this rule"])], at=2,
    caption="For an exact test with a continuous statistic, p is uniform when H₀ is true. Moving the level up to 0.10 whenever that helps doubles the false alarms."))
put("t16", "s1", compare("play-designs", "Two ways to collect the same table", "Two columns. One sample of 300 classified twice tests independence. Three samples of 100 classified once test homogeneity.",
    [("One sample, classified twice", None, ["300 people: record city and brand", "Only the grand total is fixed", "Asks: are city and brand independent?"]), ("Several samples, classified once", None, ["100 people from each of 3 cities: record brand", "Row totals are fixed", "Asks: is the brand profile the same in every city?"])],
    at=2, caption="Look for which totals the investigator fixed. That names the hypothesis."))
put("t17", "s1", compare("play-rules", "Each rule is best for one direction only", "Two columns. Rejecting for small readings is best against a faster machine and almost blind to a slower one. Rejecting for large readings is the reverse.",
    [("Reject when readings are small", None, ["Best against 'faster'", "Almost blind to 'slower'"]), ("Reject when readings are large", None, ["Best against 'slower'", "Almost blind to 'faster'"])], at=1, caption="A test that is best in both directions would have to be both rules at once."))
pg = np.linspace(0, 1, 41); Eg = (1 - pg)**2 - 2 * pg * (1 - pg) + pg**2; assert np.allclose(Eg, (1 - 2 * pg)**2)
put("t2", "s1", chart("play-zero-once", "line", "Zero at one value of p is easy. Zero at every p is not", "A curve of E[g(T)] against p for two coin tosses with g(0) = 1, g(1) = −1, g(2) = 1. It equals (1 − 2p) squared: it touches 0 at p = 0.5 and is positive everywhere else.",
    pg, [series("E[g(T)] = (1 − 2p)²", Eg)], at=2, xlab="p", ylab="E[g(T)]", ymin=0, ymax=1, marks=[{"x": .5, "label": "0 only here"}], caption="T is the number of heads in two tosses, with g(0) = 1, g(1) = −1 and g(2) = 1. This g fools you at p = 0.5 and at no other p."))
put("ts3", "s1", compare("play-two", "The mechanism and the appearance", "Two columns: the coefficients φ generate the series and are used to simulate and forecast; the autocorrelations ρ are measured from the data.",
    [("Coefficients φ₁, φ₂", None, ["How today is built from the last two values", "Needed to simulate or forecast", "Not visible directly in the data"]), ("Autocorrelations ρ₁, ρ₂", None, ["How values 1 and 2 apart move together", "Estimated straight from the data", "Do not say how the series is built"])], at=2, caption="The Yule–Walker equations turn the right-hand column into the left."))
# a drawing moved up to where its idea is first explained
AT = {("10a4", "s1", "play-1"): 1, ("t1", "s6", "three-models"): 2, ("t3", "s1", "rb-poisson"): 2, ("t5", "s1", "match"): 1, ("t7", "s1", "prior-weight"): 2, ("ts11", "s1", "decay-and-rise"): 2, ("ts2", "s1", "ma-windows"): 1}
MOVE = {("stochastic_t3", "g-vs-h"): ("s5", "s2", 2)}   # from a scene that never showed it
SCRIPT = {"10a4": "visuals_play.py", "t5": "visuals_companions.py"}

def move_in_script(stem, vid, at):
    """The script that draws it keeps the same place."""
    f = SCRIPT.get(stem, "visuals_%s.py" % stem); s = io.open(f, encoding="utf-8", newline="").read()
    if stem == "10a4": new = re.sub(r'(play\("10a4", "s1", )\d', r'\g<1>%d' % at, s); i = 0
    else:
        i = s.index('"%s"' % vid); new = s[:i] + re.sub(r"\bat=\d+", "at=%d" % at, s[i:], count=1)
    if new != s: io.open(f, "w", encoding="utf-8", newline="").write(new)

if __name__ == "__main__":
    stems = sorted(set(V) | set(T) | {k[0] for k in AT} | {k[0] for k in DROP})
    for stem in stems:
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE); did = []
        with lesson(seed, ver, "checked against the redesign brief: " + "; ".join(filter(None, [
                any(k[0] == stem for k in DROP) and "a slider from another subject removed and this topic drawn instead",
                stem in T and "a five-part comparison table added", stem in V and "drawings added", any(k[0] == stem for k in AT) and "a drawing moved beside its paragraph"])) + " (visuals_prompt.py).") as L:
            for (k, vid), (old, new, at) in MOVE.items():
                hit = [v for v in L.sc[old].get("visuals") or [] if v["id"] == vid] if k == stem else []
                if hit:
                    hit[0]["at"] = at; L.sc[new]["visuals"] = [v for v in L.sc[new]["visuals"] if v["id"] != vid] + hit
                    L.sc[old]["visuals"] = [v for v in L.sc[old]["visuals"] if v["id"] != vid]
            for sid, s in L.sc.items():
                mine = {v["id"]: k for k, v in V.get(stem, [])}
                if s.get("visuals") is not None:
                    s["visuals"] = [v for v in s["visuals"] if mine.get(v["id"], sid) == sid]
                    if not s["visuals"]: del s["visuals"]
                if (stem, sid) in DROP: s.pop("viz", None)
                for v in s.get("visuals") or []:
                    if (stem, sid, v["id"]) in AT: v["at"] = AT[stem, sid, v["id"]]; move_in_script(stem, v["id"], v["at"])
                add = [v for k, v in V.get(stem, []) if k == sid]
                if add: s["visuals"] = [w for w in s.get("visuals") or [] if w["id"] not in {v["id"] for v in add}] + add; assert len(s["visuals"]) <= 3, (stem, sid)
                if (stem, sid) == ("stochastic_t3", "s2"):
                    s["blocks"][1]["body"] = "At the target, hⱼ = 0. From any other state i,\n    hᵢ = 1 + Σₖ pᵢₖ hₖ\nwhen the expectation is finite. The 1 counts the step just taken."
                if stem in T and T[stem][0] == sid: s["table"] = T[stem][1]
        sync_visual_scripts(seed, ver)
    print(len(stems), "lessons;", sum(map(len, V.values())), "drawings;", len(T), "comparisons;", len(DROP), "sliders removed")
