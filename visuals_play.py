#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Something to change in every Statistics lesson: one playable chart or step-by-step trace for each lesson that had neither
a slider nor an animation. Every plotted value is computed here and the claims in notes and captions are asserted.

These visuals have ids starting "play-". tools/visuals_lib.write() keeps them when a lesson's own visuals_<stem>.py is run."""
import itertools, sys
from math import comb, cos, exp, factorial, pi, radians, sin, sqrt, erf, log, degrees, atan2
sys.path.insert(0, "tools")
import numpy as np
from visuals_lib import chart, frame, series, steps
from teach_lib import lesson, next_version, sync_visual_scripts

BASE = "6dc359e"
P = {}
def near(a, b, d=2): assert abs(a - b) <= .5 * 10**-d + 1e-9, (a, b)
def play(stem, scene, at, typ, title, alt, x, labels, frames, caption, **kw):
    """labels: [(name, style)]; frames: [(label, [ys], note)] or [(label, [ys], note, marks)] or [(..., marks, xs)]"""
    assert 4 <= len(frames) <= 8, stem
    first = frames[0]; xs = first[4] if len(first) > 4 else [None] * len(labels)
    ser = [series(n, y, s, x=xv) for (n, s), y, xv in zip(labels, first[1], xs)]
    fr = [frame(f[0], f[1], f[2], f[3] if len(f) > 3 else None, f[4] if len(f) > 4 else None) for f in frames]
    P[stem] = (scene, chart("play-1", typ, title, alt, x, ser, at=at, caption=caption, frames=fr, **kw))
def trace(stem, scene, at, title, alt, items, caption): P[stem] = (scene, steps("play-1", title, alt, items, at=at, caption=caption))
def m(x, label, style=None): return dict({"x": round(float(x), 4), "label": label}, **({"style": style} if style else {}))
def g(v, d=2):
    """A number as the lessons print it: at most d decimals, no trailing zeros, a real minus sign, never -0."""
    t = "%.*f" % (d, v)
    if "." in t: t = t.rstrip("0").rstrip(".")
    return "0" if t == "-0" else t.replace("-", "−")

# ---------- official statistics ----------
trace("10a1", "s3", 4, "Say the answer, then press Next step", "Eight steps: four questions on the dates of the statistical system, each followed by its answer: 1950, 1951, 1999 and 2019.",
    [("Which came first: the National Sample Survey or the CSO?", "Decide before you go on.", None), ("The survey, by one year", "First National Sample Survey 1950. CSO 1951.", None),
     ("Is the ministry older or younger than both?", "Decide before you go on.", None), ("Younger, by about half a century", "MoSPI dates from 1999.", None),
     ("Which two bodies were merged on 23 May 2019?", "Name both, and the new body.", None), ("The CSO and the NSSO", "Together they became the National Statistics Office, the NSO, under MoSPI.", None),
     ("A 2015 report is credited to the NSSO. Is that an error?", "Compare the date of the report with the date of the merger.", None), ("No", "The NSSO still existed in 2015. The merger came four years later.", None)],
    "If one of the four caught you out, go back to its card above. The order is the part questions test.")
assert 1951 - 1950 == 1 and 2019 - 2015 == 4 and 1999 - 1951 == 48
trace("10a2", "s3", 5, "Name the group from its change", "Ten steps: five clues about poverty-line groups, each followed by the name and year.",
    [("Clue: the line starts from 2,250 calories a day", "Which group?", None), ("Dandekar and Rath, 1971", "The calorie anchor begins here.", None),
     ("Clue: a Planning Commission task force fixes rural and urban lines", "Which group?", None), ("Alagh, 1979", "Nutritional requirements, and the spending that met them.", None),
     ("Clue: state-specific lines, calories kept", "Which group?", None), ("Lakdawala, 1993", "Prices updated with CPI for Industrial Workers and CPI for Agricultural Labourers.", None),
     ("Clue: calories dropped, one basket for rural and urban", "Which group?", None), ("Tendulkar, 2009", "Private spending on health and education is included.", None),
     ("Clue: a higher estimate, 29.5% for 2011-12", "Which group?", None), ("Rangarajan, 2014", "Appointed after the controversy over the Tendulkar line.", None)],
    "Cover the name, read the clue, answer, then step on. Lakdawala kept calories; Tendulkar dropped them.")
R5 = (-.6, -.3, 0, .3, .6, .9)
d2 = lambda a, b, r: (a * a + b * b - 2 * r * a * b) / (1 - r * r)
near(d2(1, 1, .6), 1.25); near(d2(1, -1, .6), 5); near(d2(1, 1, 0), 2); near(d2(1, -1, .9), 20)
play("10a3", "s2", 2, "bar", "Mahalanobis distance: the same two points as the correlation changes",
    "Two bars, the squared Mahalanobis distance from the centre for the points (1, 1) and (1, −1), with unit variances. They are equal, 2 and 2, at correlation 0. At correlation 0.6 they are 1.25 and 5.",
    [1, 2], [("squared distance", "main")], [("ρ = " + g(r, 1), [[d2(1, 1, r), d2(1, -1, r)]], "(1, 1) is at squared distance %s; (1, −1) is at %s." % (g(d2(1, 1, r)), g(d2(1, -1, r)))) for r in R5],
    "Both points are equally far from the centre with a ruler. When the variables rise together, (1, −1) goes against the pattern, so it counts as farther.",
    xlabels=["point (1, 1)", "point (1, −1)"], ylab="D²", ymin=0, ymax=21)
W = (.2, .3, .4, .5, .6)
idx = lambda w: w * 110 + (1 - w) * 104
near(idx(.5), 107); near(idx(.2), 105.2); near(idx(.6), 107.6)
play("10a4", "s1", 1, "bar", "The survey sets the weight, and the weight moves the index",
    "Three bars: a food price index of 110, a non-food index of 104 and the combined index. As the food weight goes from 0.2 to 0.6 the combined index goes from 105.2 to 107.6.",
    [1, 2, 3], [("index, base 100", "main")], [("food weight " + g(w, 1), [[110, 104, idx(w)]], "Combined index = %s × 110 + %s × 104 = %s." % (g(w, 1), g(1 - w, 1), g(idx(w), 1))) for w in W],
    "Invented prices. No price changed between the frames, only the share of spending on food that the survey found.", xlabels=["food", "non-food", "combined"], ylab="price index", ymin=100, ymax=112)
C2 = (.5, .6, .7, .8, .9)
for c in C2: near(.8 * c + .8 * (1 - c) + .2 * c + .2 * (1 - c), 1)
play("10a5", "s1", 3, "bar", "Two independent records of the same births: what each new record saves",
    "Three bars: the share of births in both records, in one record only and in neither. The first record catches 80%. As the second goes from 50% to 90%, the share missed by both falls from 10% to 2%.",
    [1, 2, 3], [("share of births, %", "main")], [("second record catches %d%%" % (100 * c), [[80 * c, 100 * (.8 * (1 - c) + .2 * c), 20 * (1 - c)]], "Missed by both: 0.2 × %s = %s%% of births." % (g(1 - c, 1), g(20 * (1 - c), 0))) for c in C2],
    "Invented capture rates, and independence is assumed. A second imperfect record leaves far fewer events uncounted than either record alone.", xlabels=["in both", "in one only", "in neither"], ylab="% of births", ymin=0, ymax=80)

# ---------- design of experiments ----------
D = (0, .5, 1, 1.5, 2)
near(5 * 2 * 1**2 / 2, 5); 
play("design_t1", "s1", 1, "bar", "Pull the treatment means apart and watch F",
    "Two bars: the treatment mean square and the error mean square. Three treatments with five plots each have means 10 − d, 10 and 10 + d. The error mean square stays at 4 while the treatment mean square goes from 0 to 20.",
    [1, 2], [("mean square", "main")], [("d = " + g(d, 1), [[5 * d * d, 4]], "Means %s, 10, %s. F = %s/4 = %s." % (g(10 - d, 1), g(10 + d, 1), g(5 * d * d), g(5 * d * d / 4))) for d in D],
    "The spread inside treatments never changes. Only the signal grows, and F is the signal divided by that fixed background.", xlabels=["treatments", "error"], ylab="mean square", ymin=0, ymax=21)
play("design_t2", "s1", 1, "bar", "How much field variation is left in the error of each layout",
    "Three bars: the error variance of a plot in a CRD, an RBD and a Latin square. With no gradient all are 1. With row and column gradients of variance 4 each they are 9, 5 and 1.",
    [1, 2, 3], [("variance left in the error", "main")],
    [("no gradient", [[1, 1, 1]], "Uniform field: all three have the same error, and the CRD keeps the most error degrees of freedom."),
     ("rows differ", [[3, 1, 1]], "Row variance 2. Blocking the rows removes it."), ("rows differ more", [[5, 1, 1]], "Row variance 4. The RBD and the Latin square are still level."),
     ("rows and columns", [[7, 3, 1]], "Row variance 4 and column variance 2. One block factor is no longer enough."), ("both strong", [[9, 5, 1]], "Row and column variance 4 each. Only the Latin square removes both.")],
    "The best layout is the one that matches the field. Plot variance 1 is assumed, with row and column variances added to it.", xlabels=["CRD", "RBD", "Latin square"], ylab="error variance", ymin=0, ymax=10)
IN = (0, 2, 4, 6, 8)
play("design_t3", "s3", 1, "line", "Turn the interaction up: parallel, then converging, then crossing",
    "Two lines of mean yield against factor A. At low B the yield rises from 20 to 26. At high B it starts at 24 and its rise falls from 6 to −2 as the interaction grows.",
    [0, 1], [("B low", "main"), ("B high", "alt")], [("AB contrast = " + g(-k, 0), [[20, 26], [24, 30 - k]], "A effect: 6 at low B and %d at high B. Difference %d." % (6 - k, -k)) for k in IN],
    "Parallel lines mean no interaction. Here the lines cross once the difference passes −4, and by −8 factor A helps at low B and hurts at high B.", xlab="factor A (0 = low, 1 = high)", ylab="mean yield", ymin=18, ymax=32)
assert 30 - 4 == 26 and 6 - 8 < 0
B = [(7, 7, 3, 3, 1), (4, 6, 3, 2, 1), (6, 10, 5, 3, 2), (6, 8, 4, 3, 2), (13, 13, 4, 4, 1)]
OKB = [b * k == v * r and l * (v - 1) == r * (k - 1) for v, b, r, k, l in B]; assert OKB == [True, True, True, False, True]
play("design_t4", "s4", 2, "bar", "Test a set of parameters against both identities",
    "Four bars: bk, vr, λ(v − 1) and r(k − 1). In a possible design the first two are equal and the last two are equal. For v = 6, b = 8, r = 4, k = 3, λ = 2 the last pair is 10 against 8, so no such design exists.",
    [1, 2, 3, 4], [("value", "main")], [("v = %d, k = %d, λ = %d" % (v, k, l), [[b * k, v * r, l * (v - 1), r * (k - 1)]], "b = %d, r = %d. %s" % (b, r, "Both pairs agree." if o else "%d ≠ %d in the second pair: impossible." % (l * (v - 1), r * (k - 1)))) for (v, b, r, k, l), o in zip(B, OKB)],
    "Compare the bars in pairs. One set passes the first identity and fails the second, which is why both must be checked.", xlabels=["bk", "vr", "λ(v − 1)", "r(k − 1)"], ylab="value", ymin=0, ymax=54)
xx = np.linspace(-4, 6, 101); npdf = lambda x, mu, s: np.exp(-(x - mu)**2 / (2 * s * s)) / (s * sqrt(2 * pi))
near(2 * sqrt(2 / 2), 2); near(2 * sqrt(2 / 32), .5)
play("design_t5", "s9", 1, "line", "Replication narrows both curves; it does not move the biased one",
    "Two bell curves of the estimated difference: a randomised experiment centred on the truth, 1, and a biased one centred on 2.5. As r goes from 2 to 32 the standard error goes from 2 to 0.5 and both curves narrow around their own centres.",
    [round(float(v), 3) for v in xx], [("randomised", "main"), ("biased allocation", "alt")], [("r = %d" % r, [npdf(xx, 1, 2 * sqrt(2 / r)), npdf(xx, 2.5, 2 * sqrt(2 / r))], "Standard error 2√(2/%d) = %s." % (r, g(2 * sqrt(2 / r)))) for r in (2, 4, 8, 16, 32)],
    "With more units the biased experiment becomes very sure of the wrong answer. Plot sd 2, true difference 1 and bias 1.5 are assumed.", xlab="estimated treatment difference", ylab="density", ymin=0, ymax=.85)
SW = (0, .5, 1, 2, 4)
whole = lambda w: 2 * (1 + 3 * w) / (3 * 3); sub = 2 * 1 / 6
near(whole(0), .222, 3); near(whole(1), .889, 3); near(sub, .333, 3)
play("design_t6", "s5", 1, "bar", "Six whole plots, eighteen subplots: which comparison is precise?",
    "Two bars: the variance of a difference between two water levels and between two seeds. The seed comparison stays at 0.333. The water comparison goes from 0.222 to 2.889 as whole plots vary more.",
    [1, 2], [("variance of a difference of two means", "main")], [("whole-plot variance " + g(w, 1), [[whole(w), sub]], "Water: 2(1 + 3 × %s)/9 = %s. Seed: 2/6 = 0.333." % (g(w, 1), g(whole(w), 3))) for w in SW],
    "Two water levels on three whole plots each, three seeds in every whole plot, subplot variance 1. Seeds are compared inside the same whole plot, so whole-plot differences cancel.", xlabels=["water (whole plot)", "seed (subplot)"], ylab="variance", ymin=0, ymax=3)
Y = np.array([[10., 12, 11], [14, 15, 16], [np.nan, 13, 12]])   # 3 treatments (rows) by 3 blocks; treatment 3 in block 1 is missing
r_, t_ = 3, 3; Bk = 24.; Tr = 25.; Gt = np.nansum(Y); est = (r_ * Bk + t_ * Tr - Gt) / ((r_ - 1) * (t_ - 1)); near(Gt, 103); near(est, 11)
def sse(v):
    Z = Y.copy(); Z[2, 0] = v; return float(((Z - Z.mean(1, keepdims=True) - Z.mean(0, keepdims=True) + Z.mean())**2).sum())
gx = np.linspace(5, 17, 49); sy = [sse(v) for v in gx]; assert abs(gx[int(np.argmin(sy))] - 11) < 1e-9
play("design_t7", "s6", 0, "line", "Try values in the empty cell: the formula picks the lowest point",
    "Curve of the error sum of squares against the value put in the missing cell. It is a parabola with its lowest point, %s, at 11, the value the formula gives." % g(sse(11)),
    [round(float(v), 3) for v in gx], [("error sum of squares", "main")], [("try %d" % v, [sy], "Error SS = %s.%s" % (g(sse(v)), " This is the smallest possible." if v == 11 else ""), [m(v, "x = %d" % v)]) for v in (6, 8, 10, 11, 13, 16)],
    "Harvested plots: 10, 12, 11 / 14, 15, 16 / –, 13, 12. The block total is 24, the treatment total 25, the grand total 103, so x = (3 × 24 + 3 × 25 − 103)/4 = 11.", xlab="value placed in the empty cell", ylab="error SS", ymin=0)
near((72 + 75 - 103) / 4, 11)
def ceig(blocks, v=4):
    C = np.zeros((v, v))
    for b in blocks:
        n = np.zeros(v); n[list(b)] = 1; C += np.diag(n) - np.outer(n, n) / len(b)
    return np.sort(np.linalg.eigvalsh(C))[::-1].clip(0)
BL = [[(0, 1)], [(0, 1), (2, 3)], [(0, 1), (2, 3), (1, 2)], [(0, 1), (2, 3), (1, 2), (0, 3)], list(itertools.combinations(range(4), 2))]
rk = [int((ceig(b) > 1e-9).sum()) for b in BL]; assert rk == [1, 2, 3, 3, 3]; assert np.allclose(ceig(BL[-1]), [2, 2, 2, 0])
play("design_t8", "s4", 2, "bar", "Add blocks one at a time and count the non-zero eigenvalues of C",
    "Four bars, the eigenvalues of the information matrix for four treatments. With blocks {1,2} and {3,4} only two are non-zero. Adding {2,3} makes three non-zero, which is v − 1, so the design is connected.",
    [1, 2, 3, 4], [("eigenvalue of C", "main")], [(l, [ceig(b)], "Rank %d of the 3 needed.%s" % (k, " Connected." if k == 3 else " Not connected.")) for l, b, k in zip(("{1,2}", "+ {3,4}", "+ {2,3}", "+ {1,4}", "all six pairs"), BL, rk)],
    "One eigenvalue is always 0. The design is connected when the other three are not. With all six pairs they are also equal, which is balance.", xlab="eigenvalue, largest first", ylab="size", ymin=0, ymax=2.2)

# ---------- mathematics ----------
sv = lambda c: np.linalg.svd(np.array([[1., 2], [2, c]]), compute_uv=False)
assert sv(4)[1] < 1e-9 and abs(np.linalg.det(np.array([[1, 2], [2, 3]])) + 1) < 1e-9
play("ma1", "s1", 2, "bar", "Slide one entry and lose a question",
    "Two bars, the two singular values of the matrix [[1, 2], [2, c]]. The smaller is 0.236 at c = 3, falls to 0 at c = 4 and rises again. At c = 4 the rank is 1.",
    [1, 2], [("strength of the direction", "main")], [("c = %d" % c, [sv(c)], "det = c − 4 = %d. Rank %d." % (c - 4, 1 if c == 4 else 2)) for c in (1, 2, 3, 4, 5, 6)],
    "The matrix is [[1, 2], [2, c]], and the bars are its singular values: how strongly it responds in each of two directions. At c = 4 row 2 is twice row 1, and one direction gives no answer at all.", xlabels=["strongest direction", "weakest direction"], ylab="singular value", ymin=0, ymax=7)
near(sv(3)[1], .236, 3)
th = np.linspace(0, 360, 121); du = lambda a: 2 * cos(radians(a)) + 4 * sin(radians(a)); best = degrees(atan2(4, 2)); near(best, 63.43); near(du(best), 4.472, 3); assert abs(du(best + 90)) < 1e-9
play("ma10", "s6", 1, "line", "Turn the direction at (1, 2) on f = x² + y²",
    "Curve of the directional derivative against the angle of the direction. It is largest, 4.472, at 63.4 degrees, zero at 153.4 and smallest, −4.472, at 243.4.",
    [round(float(v), 2) for v in th], [("Dᵤf at (1, 2)", "main")], [(l, [[du(a) for a in th]], "u = (%s, %s): Dᵤf = %s. %s" % (g(cos(radians(a))), g(sin(radians(a))), g(du(a)), n), [m(a, l)]) for l, a, n in
     (("0°", 0, "Along x this is fₓ = 2."), ("63.4°", best, "Along the gradient (2, 4) it is largest, √20."), ("90°", 90, "Along y this is fᵧ = 4."), ("153.4°", best + 90, "Across the gradient: no change."), ("243.4°", best + 180, "Against the gradient: steepest fall."))],
    "The gradient at (1, 2) is (2, 4). Every directional derivative is its projection on the direction you face.", xlab="direction, degrees from the x-axis", ylab="rate of change", ymin=-5, ymax=5)
L0 = [[0, 2], [0, 1]]
play("ma13", "s4", 1, "line", "Bring two vectors into line and lose a dimension",
    "Two arrows from the origin drawn as lines: v₁ = (2, 1) stays, v₂ = (1, t) turns towards it. The determinant 2t − 1 goes from 5 to 0 at t = 0.5, where both lie on one line.",
    None, [("v₁ = (2, 1)", "main"), ("v₂ = (1, t)", "alt")], [("t = " + g(t, 1), [[0, 1], [0, t]], "det = 2t − 1 = %s. %s" % (g(2 * t - 1, 1), "Dependent: v₂ = v₁/2, and the span is a line." if t == .5 else "Independent: together they span the plane."), None, [[0, 2], [0, 1]]) for t in (3, 2, 1.5, 1, .5)],
    "Independent vectors need not be at right angles. They only have to point along different lines.", xmin=0, xmax=3, ymin=0, ymax=3.2, xlab="x", ylab="y")
AN = (0, 30, degrees(atan2(4, 3)), 70, 90)
cc = lambda a: ((3 * cos(radians(a)) + 4 * sin(radians(a)))**2, (-3 * sin(radians(a)) + 4 * cos(radians(a)))**2)
for a in AN: near(sum(cc(a)), 25)
near(cc(AN[2])[1], 0)
play("ma15", "s1", 0, "bar", "Turn the axes: the parts change, the total does not",
    "Three bars for the vector (3, 4): the squared component along the first axis, along the second, and their sum. The sum is 25 at every angle. At 53.1 degrees the first axis takes all of it.",
    [1, 2, 3], [("squared length", "main")], [("%s°" % g(a, 1), [[cc(a)[0], cc(a)[1], 25]], "%s + %s = 25.%s" % (g(cc(a)[0]), g(cc(a)[1]), " The first axis points along the vector." if i == 2 else "")) for i, a in enumerate(AN)],
    "Perpendicular axes split a vector without overlap, so the squared parts always add to the whole. The same fact splits a sum of squares in ANOVA.", xlabels=["along axis 1", "along axis 2", "sum"], ylab="squared length", ymin=0, ymax=27)
def par(M): c = np.array(M, float) @ np.array([[0, 1, 1, 0, 0], [0, 0, 1, 1, 0]]); return list(c[0]), list(c[1])
MS = [("identity", [[1, 0], [0, 1]], "Area 1."), ("stretch", [[2, 0], [0, 1.5]], "Area 3."), ("then shear", [[2, 1], [0, 1.5]], "Adding a multiple of one column to the other slides the shape. Area still 3."),
      ("nearly flat", [[2, 1], [1, .75]], "Area 0.5: the columns are nearly parallel."), ("flat", [[2, 1], [1, .5]], "Column 1 is twice column 2. Area 0: singular."), ("columns swapped", [[1, 2], [1.5, 0]], "Same area as the shear, with the sign reversed.")]
dt = [round(float(np.linalg.det(np.array(M))), 6) for _, M, _ in MS]; assert dt == [1, 3, 3, .5, 0, -3]
P["ma16"] = ("s3", chart("play-1", "line", "The determinant is the area of the unit square after the matrix acts",
    "A filled parallelogram, the image of the unit square. Its area is 1 for the identity, 3 after a stretch, still 3 after a shear, 0.5 when nearly flat and 0 when the matrix is singular.",
    None, [series("image of the unit square", par(MS[0][1])[1], x=par(MS[0][1])[0], fill=True)], at=2, xmin=0, xmax=3.2, ymin=0, ymax=2, xlab="x", ylab="y",
    frames=[frame(l, [par(M)[1]], "det = %s. %s" % (g(d), n), None, [par(M)[0]]) for (l, M, n), d in zip(MS, dt)],
    caption="A shear changes the shape and not the area, which is why adding a multiple of one column to another leaves the determinant alone."))
near(.8**6, .262, 3); near(.5**6, .016, 3)
play("ma2", "s7", 0, "bar", "Raise A to a power and watch each eigenvalue",
    "Four bars, the eigenvalues 1.1, 1, 0.8 and −0.5 raised to the power k. By k = 6 they are 1.772, 1, 0.262 and 0.016.",
    [1, 2, 3, 4], [("λᵏ", "main")], [("k = %d" % k, [[1.1**k, 1, .8**k, (-.5)**k]], "1.1ᵏ = %s, 0.8ᵏ = %s, (−0.5)ᵏ = %s." % (g(1.1**k, 3), g(.8**k, 3), g((-.5)**k, 3).replace("-", "−"))) for k in (1, 2, 3, 4, 5, 6)],
    "Only the diagonal of D changes with k. Size above 1 grows, size below 1 dies away, and a negative eigenvalue flips sign at each step.", xlabels=["1.1", "1", "0.8", "−0.5"], ylab="λᵏ", ymin=-.6, ymax=1.9)
def level(c):
    q = np.linspace(-1 / sqrt(c), 1 / sqrt(c), 61) if c > 0 and 1 / sqrt(c) < 2 else np.linspace(-2, 2, 61)
    x = np.sqrt(np.clip(1 - c * q * q, 0, None)); return list(x), list(-x), list(q)
CS = [(4, "Signature (2, 0): an ellipse, closed."), (1, "Signature (2, 0): a circle."), (.2, "Signature (2, 0): a long ellipse, running off the picture."), (0, "Signature (1, 0): two straight lines. The y direction is flat."), (-.5, "Signature (1, 1): a hyperbola, open.")]
near(1 / sqrt(4), .5); assert 1 / sqrt(.2) > 2
play("ma3", "s11", 1, "line", "The curve x² + cy² = 1 as c passes through zero",
    "The level curve of a quadratic form. It is an ellipse for c = 4, a circle for c = 1, a long ellipse for c = 0.2, two vertical lines for c = 0 and a hyperbola for c = −0.5.",
    None, [("right half", "main"), ("left half", "alt")], [("c = " + g(c, 1).replace("-", "−"), [level(c)[2]] * 2, n, None, [level(c)[0], level(c)[1]]) for c, n in CS],
    "The size of c only stretches the curve. Its sign decides the kind of curve, and that sign count is the inertia.", xmin=-2, xmax=2, ymin=-2, ymax=2, equal=True, xlab="x", ylab="y")
xa = np.linspace(-1.5, 1.5, 61); sm = lambda e: np.sqrt(xa**2 + e * e)
slope = lambda e, h=.1: h / sqrt(h * h + e * e); near(slope(1), .1, 2); near(slope(.02), .98, 2)
play("ma5", "s1", 1, "line", "Sharpen a smooth curve into a corner",
    "The curve √(x² + e²) for e from 1 down to 0. It has slope 0 at x = 0 for every positive e. At e = 0 it is |x|, continuous but with a corner.",
    [round(float(v), 3) for v in xa], [("√(x² + e²)", "main")], [("e = " + g(e), [sm(e)], "Slope at x = 0.1 is %s. %s" % (g(slope(e)) if e else "1", "At x = 0 the slope is 0." if e else "On the left it is −1, so at 0 there is no single slope.")) for e in (1, .5, .2, .05, 0)],
    "The curve never breaks, so it is continuous all the way. The derivative at 0 exists for every e above 0 and is lost only at the corner.", xlab="x", ylab="value", ymin=0, ymax=1.9)
fx = lambda v: v**3 - 3 * v; dfx = lambda v: 3 * v * v - 3; xb = np.linspace(-2.2, 2.2, 67)
play("ma6", "s1", 0, "line", "Slide the tangent along x³ − 3x",
    "The curve x³ − 3x with its tangent line at a moving point. The slope is positive before x = −1, zero there, negative between, zero at x = 1 and positive after.",
    [round(float(v), 3) for v in xb], [("x³ − 3x", "main"), ("tangent", "alt")], [("x = " + g(a, 1).replace("-", "−"), [fx(xb), [fx(a) - .8 * dfx(a), fx(a) + .8 * dfx(a)]], "Slope %s. %s" % (g(dfx(a)).replace("-", "−"), n), [m(a, "x = " + g(a, 1).replace("-", "−"))], [None, [a - .8, a + .8]]) for a, n in
     ((-1.5, "Rising."), (-1, "Flat: a local maximum, because it falls afterwards."), (0, "Falling."), (1, "Flat: a local minimum, because it rises afterwards."), (1.5, "Rising."))],
    "A flat tangent alone settles nothing. What the curve does on the two sides decides between maximum, minimum and neither.", xlab="x", ylab="value", ymin=-5, ymax=5)
play("ma8", "s1", 1, "line", "Every point on the line solves x₁ + x₂ = 2: which one is the Moore–Penrose choice?",
    "The line x₁ + x₂ = 2 and a segment from the origin to a point on it. The squared length is 4 at (0, 2), 2.5 at (0.5, 1.5), 2 at (1, 1), 2.5 at (1.5, 0.5) and 4 at (2, 0).",
    None, [("all solutions", "aux"), ("chosen solution", "main")], [("(%s, %s)" % (g(a, 1), g(2 - a, 1)), [[2, 0], [0, 2 - a]], "Squared length %s.%s" % (g(a * a + (2 - a)**2, 1), " Shortest: the Moore–Penrose solution." if a == 1 else ""), None, [[0, 2], [0, a]]) for a in (0, .5, 1, 1.5, 2)],
    "The matrix [1 1] has no ordinary inverse, and many generalized inverses G. Each G picks a solution. The Moore–Penrose inverse picks the shortest.", xmin=-.2, xmax=2.2, ymin=0, ymax=2.2, equal=True, xlab="x₁", ylab="x₂")

# ---------- multivariate ----------
S = np.array([[5., 2], [2, 2]]); ew = np.linalg.eigvalsh(S); near(ew[0], 1); near(ew[1], 6); q = lambda a: 5 * cos(radians(a))**2 + 4 * sin(radians(a)) * cos(radians(a)) + 2 * sin(radians(a))**2
a1 = degrees(atan2(1, 2)); near(q(a1), 6); near(q(a1 + 90), 1); near(a1, 26.57); ta = np.linspace(0, 180, 91)
play("multivariate_t3", "s2", 1, "line", "Turn the direction a and read the variance of a′X",
    "Curve of a′Σa against the angle of a for Σ = [[5, 2], [2, 2]]. It is largest, 6, at 26.6 degrees and smallest, 1, at 116.6 degrees: the two eigenvalues.",
    [round(float(v), 2) for v in ta], [("variance a′Σa", "main")], [(l, [[q(v) for v in ta]], "Variance %s. %s" % (g(q(a)), n), [m(a, l)]) for l, a, n in (("0°", 0, "This is Var(X₁)."), ("26.6°", a1, "The largest, λ₁: the first component."), ("60°", 60, "Between the two."), ("90°", 90, "This is Var(X₂)."), ("116.6°", a1 + 90, "The smallest, λ₂, at right angles to the first."))],
    "Σ = [[5, 2], [2, 2]] has eigenvalues 6 and 1. The maximum and minimum over all directions are exactly these, and the two directions are perpendicular.", xlab="angle of a, degrees", ylab="variance", ymin=0, ymax=6.8)
t2 = lambda r: 10 * (5 + 4 * r) / (1 - r * r); near(t2(0), 50); near(t2(-.6), 40.625, 3); near(t2(.6), 115.625, 3)
near(t2(-.5), 40)
play("multivariate_t4", "s1", 2, "bar", "Same shift of (2, −1), different correlation",
    "Two bars: n times the squared straight-line distance, always 50, and Hotelling's T² for a mean shift of (2, −1) with n = 10 and unit variances. T² is 50 at correlation 0 and 115.6 at 0.6.",
    [1, 2], [("value", "main")], [("ρ = " + g(r, 1).replace("-", "−"), [[50, t2(r)]], "T² = 10(5 + 4ρ)/(1 − ρ²) = %s." % g(t2(r), 1)) for r in (-.6, -.3, 0, .3, .6)],
    "The shift goes up on one variable and down on the other. When the variables usually rise together that is a surprising shift, so T² grows.", xlabels=["ignoring ρ", "T²"], ylab="value", ymin=0, ymax=125)
obs = np.array([[1, 2], [4, 4], [4, 3]]); ss = lambda c: float(((obs - np.array([c, 3]))**2).sum()); assert ss(3) == 8 and ss(2) == 11 and ss(1) == 20
mg = np.linspace(0, 6, 61)
play("multivariate_t7", "s1", 1, "line", "Move the centre and watch the squared distances",
    "Curve of the total squared distance from (c, 3) to the points (1, 2), (4, 4) and (4, 3). It is lowest, 8, at c = 3, the sample mean.",
    [round(float(v), 2) for v in mg], [("total squared distance", "main")], [("c = %d" % c, [[ss(v) for v in mg]], "Total = 8 + 3(%d − 3)² = %d.%s" % (c, ss(c), " The sample mean: the best centre." if c == 3 else ""), [m(c, "c = %d" % c)]) for c in (1, 2, 3, 4, 5)],
    "With Σ = I the log-likelihood is a constant minus half this total, so the lowest point here is the highest likelihood. The mean is the best centre for any other Σ too.", xlab="first coordinate of the centre", ylab="total squared distance", ymin=0, ymax=36)

# ---------- nonparametric ----------
A_ = np.array([2, 5, 7, 11]); B_ = np.array([3, 4, 8, 10])
def U(s): return int((A_[:, None] + s > B_[None]).sum())
SH = (0, 1.5, 3.5, 6.5, 9.5); UU = [U(s) for s in SH]; assert UU == sorted(UU) and UU[-1] == 16
play("nonparam_t1", "s1", 0, "scatter", "Slide group A to the right and count the wins",
    "Two rows of dots, four values in each group. As group A moves right by 9.5 units, the number of pairs with A above B, out of 16, goes from %d to 16." % UU[0],
    None, [("group A", "main"), ("group B", "alt")], [("A + " + g(s, 1), [[2] * 4, [1] * 4], "A is larger in %d of the 16 pairs: U = %d." % (u, u), None, [list(A_ + s), list(B_)]) for s, u in zip(SH, UU)],
    "Only the order matters. Once every A is above every B, U is 16, and moving A further changes nothing.", xmin=0, xmax=22, ymin=.5, ymax=2.5, xlab="value (upper row A, lower row B)")
base = [3, 5, 7, 9, 11, 2]
def wm(x): return sum(1 for b in base if b < x) + 1
WM = [(x, wm(x)) for x in (1, 4, 6, 8, 12)]; assert [w for _, w in WM] == [1, 3, 4, 5, 7]
play("nonparam_t2", "s1", 1, "bar", "One person gets worse: a little, then a lot",
    "Seven bars of paired differences, six positive and one negative. As the negative one grows from −1 to −12, the count of plus signs stays 6 while the negative rank sum goes from 1 to 7.",
    list(range(1, 8)), [("difference", "main")], [("d₇ = −%d" % x, [base + [-x]], "Sign test: 6 plus, 1 minus. Signed ranks: W⁻ = %d, W⁺ = %d." % (w, 28 - w)) for x, w in WM],
    "The sign test gives the same answer in every frame. The signed-rank test notices how large the one bad change is.", xlab="person", ylab="after − before", ymin=-13, ymax=13)
GR = [("mixed", [(1, 5, 9), (2, 6, 7), (3, 4, 8)]), ("small shift", [(1, 4, 8), (2, 5, 7), (3, 6, 9)]), ("moderate", [(1, 3, 6), (2, 5, 8), (4, 7, 9)]), ("strong", [(1, 2, 4), (3, 5, 7), (6, 8, 9)]), ("separated", [(1, 2, 3), (4, 5, 6), (7, 8, 9)])]
H = lambda G: 12 / 90 * sum(sum(x)**2 / 3 for x in G) - 30
for _, G in GR: assert sorted(sum(G, ())) == list(range(1, 10))
HH = [H(G) for _, G in GR]; assert HH == sorted(HH); near(HH[0], 0); near(HH[-1], 7.2)
play("nonparam_t3", "s3", 1, "bar", "Sort the ranks into groups and watch H",
    "Three bars, the mean ranks of three groups of three. All are 5 when the ranks are mixed and H = 0. When the groups are fully separated they are 2, 5 and 8 and H = 7.2, the largest value possible.",
    [1, 2, 3], [("mean rank", "main")], [(l, [[sum(x) / 3 for x in G]], "Rank sums %d, %d, %d. H = %s." % (*[sum(x) for x in G], g(H(G)))) for l, G in GR],
    "H measures how far the mean ranks are from their common value, 5. With three groups of three it cannot exceed 7.2.", xlabels=["group 1", "group 2", "group 3"], ylab="mean rank", ymin=0, ymax=9, hline=[{"y": 5, "label": "5 = (N + 1)/2"}])
RH = (0, .3, .5, .7, .9); se = lambda r: sqrt(2 * (1 - r) / 10); near(se(0), .447, 3); near(se(.9), .141, 3)
play("nonparam_t5", "s3", 1, "bar", "Why the design comes first: ten pairs or two groups of ten",
    "Two bars: the standard error of a mean difference for two independent groups of ten, always 0.447, and for ten pairs. The paired one falls from 0.447 to 0.141 as the correlation within pairs goes from 0 to 0.9.",
    [1, 2], [("standard error", "main")], [("correlation " + g(r, 1), [[se(0), se(r)]], "Paired: √(2(1 − %s)/10) = %s." % (g(r, 1), g(se(r), 3))) for r in RH],
    "Unit variances. Choosing an independent-groups test for paired data throws this gain away, and its assumption of independence is false as well.", xlabels=["independent groups", "pairs"], ylab="standard error of the difference", ymin=0, ymax=.5)
ob = [2, 3, 5, 5, 8]
def ecdf(k):
    xs, ys = [0], [0]
    for v in sorted(set(ob[:k])): xs += [v, v]; ys += [ys[-1], sum(o <= v for o in ob) / 5]
    return xs + [ob[k - 1] if k < 5 else 10], ys + [ys[-1]]
assert ecdf(4)[1][-1] == .8
KF = [(1, "x = 2", "One of five values so far: the curve jumps to 0.2."), (2, "x = 3", "Two of five: 0.4."), (4, "x = 5", "5 occurs twice, so the jump is 2/5, up to 0.8."), (5, "x = 8", "All five values are in: the curve reaches 1 and stays there.")]
play("nonparam_t6", "s2", 1, "line", "Build Fₙ from the sample 2, 3, 5, 5, 8",
    "A step curve drawn from left to right. It jumps by 0.2 at 2 and at 3, by 0.4 at the tied value 5 and by 0.2 at 8, where it reaches 1.",
    None, [("Fₙ(x)", "main")], [(l, [ecdf(k)[1]], n, None, [ecdf(k)[0]]) for k, l, n in KF],
    "The curve is flat between observations and jumps at each one. The height of a jump is the share of the sample at that value.", xmin=0, xmax=10, ymin=0, ymax=1.05, xlab="x", ylab="Fₙ(x)")

# ---------- probability ----------
pv = np.linspace(0, .3, 61); ppv = lambda p, sp: .9 * p / (.9 * p + (1 - sp) * (1 - p)); near(ppv(.01, .95), .154, 3); near(ppv(.01, .999), .901, 3)
play("pr12", "s6", 0, "line", "Improve the specificity and see what a positive result is worth",
    "Curve of P(disease | positive) against prevalence for sensitivity 0.9. At prevalence 1%% it is %s for specificity 0.90, 0.154 for 0.95, 0.476 for 0.99 and 0.901 for 0.999." % g(ppv(.01, .9), 3),
    [round(float(v), 4) for v in pv], [("P(disease | positive)", "main")], [("specificity %s" % s, [[ppv(p, s) for p in pv]], "LR+ = 0.9/%s = %s. At prevalence 1%%: %s." % (g(1 - s, 3), g(.9 / (1 - s), 0), g(ppv(.01, s), 3)), [m(.01, "1%", "aux")]) for s in (.9, .95, .99, .999)],
    "For a rare disease the false positives come from the large healthy group. That is why specificity matters more here than sensitivity.", xlab="prevalence", ylab="probability", ymin=0, ymax=1.02)
near(ppv(.01, .99), .476, 3)
play("pr4", "s6", 1, "bar", "Average n exponentials and watch the higher cumulants fade",
    "Two bars, the skewness and the excess kurtosis of the mean of n exponential variables. They are 2 and 6 for n = 1, 1 and 1.5 for n = 4 and 0.25 and 0.09 for n = 64.",
    [1, 2], [("value", "main")], [("n = %d" % n, [[2 / sqrt(n), 6 / n]], "Skewness 2/√%d = %s. Excess kurtosis 6/%d = %s." % (n, g(2 / sqrt(n)), n, g(6 / n))) for n in (1, 2, 4, 16, 64)],
    "Cumulants of a sum of independent terms add. After standardising, κ₃ shrinks like 1/√n and κ₄ like 1/n, and only the normal's zeros are left.", xlabels=["skewness", "excess kurtosis"], ylab="value", ymin=0, ymax=6.4)
nn = list(range(0, 51)); near(1 - .9**10, .651, 3); near(1 - .99**50, .395, 3); near(1 - .7**10, .972, 3)
def need(p): return next(n for n in range(1, 1000) if 1 - (1 - p)**n >= .5)
NN = {.01: 69, .05: 14, .1: 7, .2: 4, .3: 2}; assert all(need(p) == v for p, v in NN.items())
play("pr8", "s2", 2, "line", "Change p: how fast does 'at least one' become likely?",
    "Curve of 1 − (1 − p)ⁿ against n up to 50. For p = 0.01 it reaches 0.395 at n = 50. For p = 0.3 it passes 0.97 by n = 10.",
    nn, [("P(at least one)", "main")], [("p = " + g(p), [[1 - (1 - p)**n for n in nn]], "At n = 10: %s. An even chance needs n = %d." % (g(1 - (1 - p)**10, 3), NN[p])) for p in (.01, .05, .1, .2, .3)],
    "Rare events become likely when there are enough chances. The events must be independent for this formula.", xlab="number of independent events n", ylab="probability", ymin=0, ymax=1.02, hline=[{"y": .5, "label": "even chance"}])

# ---------- regression ----------
PI = (.3, .5, 1, 2, 3); ols = lambda p: 1 + .6 / (p * p + 1); near(ols(1), 1.3); near(ols(3), 1.06)
play("rg10", "s1", 1, "bar", "Let the instrument move X more and compare the two estimators",
    "Three bars: the true slope 1, the large-sample value of OLS and that of 2SLS. OLS goes from 1.55 to 1.06 as the first-stage slope goes from 0.3 to 3. 2SLS stays at 1.",
    [1, 2, 3], [("large-sample value", "main")], [("first-stage slope " + g(p, 1), [[1, ols(p), 1]], "The instrument explains %d%% of the variance of X. OLS tends to 1 + 0.6/%s = %s." % (round(100 * p * p / (p * p + 1)), g(p * p + 1), g(ols(p)))) for p in PI],
    "Unit variances, and a covariance of 0.6 between X and the error. More data does not remove the OLS bias. 2SLS is centred on the truth in large samples, but with a weak instrument it is very variable and biased in small ones.", xlabels=["true slope", "OLS", "2SLS"], ylab="slope", ymin=0, ymax=1.7)
near(ols(.3), 1.55)
cg = np.linspace(-1, 5, 61); rs_ = lambda c: 40 + 10 * (c - 2)**2; Fc = lambda c: 10 * (c - 2)**2 / (40 / 20); near(Fc(3), 5); near(Fc(4), 20)
play("rg13", "s1", 2, "line", "Move the restriction away from the estimate",
    "Curve of the restricted residual sum of squares against the value c imposed on a slope whose estimate is 2. It is 40 at c = 2, 50 at 1 and 3, and 80 at 0 and 4.",
    [round(float(v), 2) for v in cg], [("restricted RSS", "main")], [("slope = " + g(c, 1), [[rs_(v) for v in cg]], "RSS %s. F = (%s − 40)/(40/20) = %s." % (g(rs_(c), 1), g(rs_(c), 1), g(Fc(c), 2)), [m(c, "c = " + g(c, 1))]) for c in (2, 2.5, 3, 3.5, 4)],
    "An invented fit with unrestricted RSS 40 on 20 degrees of freedom. The cost grows with the square of the distance from the estimate, and F compares that cost with the noise.", xlab="value c imposed on the slope", ylab="RSS", ymin=0, ymax=135)
kg = np.linspace(0, 1, 41); kc = lambda k, d: 1 + (d + .6 * (1 - k)) / (2 - k); near(kc(0, 0), 1.3); near(kc(1, 0), 1); near(kc(1, .3), 1.3); near(kc(1, .6), 1.6)
play("rg15", "s7", 0, "line", "Spoil the instrument: no value of κ repairs it",
    "Curve of the large-sample estimate against κ. With a valid instrument it goes from 1.3 at κ = 0 down to the true 1 at κ = 1. As the instrument is correlated with the error by 0.1 to 0.6, the value at κ = 1 rises to 1.6.",
    [round(float(v), 3) for v in kg], [("large-sample estimate", "main")], [("cov(Z, u) = " + g(d, 1), [[kc(k, d) for k in kg]], "OLS (κ = 0): %s. 2SLS (κ = 1): %s." % (g(kc(0, d)), g(kc(1, d)))) for d in (0, .1, .2, .3, .6)],
    "True slope 1, first-stage slope 1, covariance of 0.6 between the first-stage error and u. With cov(Z, u) = 0.6 both ends sit at 1.6, so 2SLS gains nothing over OLS. Choosing κ is not a substitute for a valid instrument.", xlab="κ", ylab="estimate", ymin=.9, ymax=1.75, hline=[{"y": 1, "label": "true slope"}])
near(kc(0, .6), 1.6)
kk = list(range(0, 9)); 
play("rg4", "s12", 1, "line", "R² from predictors that have nothing to do with y",
    "Line of the expected R² against the number of useless predictors, k/(n − 1). With n = 10 eight of them give 0.889. With n = 200 they give 0.04.",
    kk, [("expected R²", "main"), ("adjusted R² at that value", "alt")], [("n = %d" % n, [[k / (n - 1) for k in kk], [0] * 9], "Eight useless predictors: expected R² = 8/%d = %s." % (n - 1, g(8 / (n - 1), 3))) for n in (10, 15, 25, 50, 200)],
    "Normal errors and predictors unrelated to y. A high R² from a small sample with many predictors can be pure chance. Adjusted R² corrects for exactly this.", xlab="number of useless predictors k", ylab="R²", ymin=0, ymax=1)
for n in (10, 25): near(1 - (1 - 8 / (n - 1)) * (n - 1) / (n - 9), 0)

# ---------- R ----------
xv = [2, -1, 4, -6]
KEEP = [(t, [v if v > t else 0 for v in xv], [i + 1 for i, v in enumerate(xv) if v > t]) for t in (-7, -2, 0, 2, 4)]; assert KEEP[2][2] == [1, 3] and KEEP[4][2] == []
fmtc = lambda L: "integer(0)" if not L else str(L[0]).replace("-", "−") if len(L) == 1 else "c(%s)" % ", ".join(str(i).replace("-", "−") for i in L)
play("rprog_t1", "s7", 1, "bar", "Raise the limit t in which(x > t)",
    "Bars of x = c(2, −1, 4, −6), and beside them the values that pass x > t. All four pass at t = −7, positions 1 and 3 at t = 0, and none at t = 4.",
    [1, 2, 3, 4], [("x", "aux"), ("passes x > t", "main")], [("t = %s" % str(t).replace("-", "−"), [xv, y], "which(x > t) is %s. x[x > t] is %s." % (fmtc(w), "numeric(0)" if not w else fmtc([xv[i - 1] for i in w]))) for t, y, w in KEEP],
    "which() reports places along the horizontal axis. x[x > t] reports heights. At t = 4 nothing passes, because 4 > 4 is FALSE.", xlab="position", ylab="value", ymin=-7, ymax=5)
play("rprog_t2", "s1", 2, "bar", "Run f(5) one pass at a time",
    "Five bars, the value of x after each pass of the loop. They appear in turn: 1, 2, 6, 24 and 120.",
    [1, 2, 3, 4, 5], [("x after the pass", "main")], [("i = %d" % i, [[factorial(j) if j <= i else 0 for j in range(1, 6)]], "x <- %d * %d gives %d.%s" % (factorial(i - 1), i, factorial(i), " The loop ends, and f returns x." if i == 5 else "")) for i in range(1, 6)],
    "Before you press Next, say what x will be. The value carried in from the pass before is the only memory the loop has.", xlab="pass i", ylab="x", ymin=0, ymax=125)
trace("rprog_t3", "s5", 1, "Two boxes: trace x through a call", "Five steps through x <- 1; f <- function() { x <- 5; x }; f(); x. The global x stays 1 while the local x is 5.",
    [("x <- 1", "Global box: x = 1.", None), ("f <- function() { x <- 5; x }", "Nothing runs yet. Global box: x = 1, and f is stored.", None),
     ("f() starts", "A new empty box opens for this call. Then x <- 5 writes in it. Call box: x = 5. Global box: x = 1.", None),
     ("f() returns x", "R looks in the call box first and finds 5. The call prints 5, and its box is dropped.", None), ("x", "Back outside, x is read from the global box. It prints 1.", None)],
    "Draw the two boxes on paper as you step. The arrow <- never reached the global box.")
Ai = np.linalg.inv(np.array([[2., 1], [1, 1]])); assert np.allclose(Ai, [[1, -1], [-1, 2]])
trace("rprog_t4", "s7", 2, "Invert a 2 × 2 matrix the way solve(A) must", "Four steps for A = [[2, 1], [1, 1]]: determinant 1, swap and change signs, divide, and check that the product is the identity.",
    [("det(A)", "Take A = [[2,1],[1,1]].", "2 × 1 − 1 × 1 = 1"), ("Swap the diagonal, change the other two signs", "This is the adjugate.", "[[1,−1],[−1,2]]"),
     ("Divide by the determinant", "Here it is 1, so nothing changes. If it were 0, solve(A) would stop with an error.", "A⁻¹ = [[1,−1],[−1,2]]"), ("Check with A %*% solve(A)", "First row times first column, then the rest.", "2 × 1 + 1 × (−1) = 1, 2 × (−1) + 1 × 2 = 0")],
    "Use %*% for the check. A * solve(A) multiplies entry by entry and does not give the identity.")
s_ = 0; RUN = []
for i in range(1, 6):
    if i % 2: s_ += i
    RUN.append(s_)
assert RUN == [1, 1, 4, 4, 9]
play("rprog_t5", "s5", 2, "bar", "Trace s when next skips the even passes",
    "Five bars, the value of s after each pass of for (i in 1:5) { if (i %% 2 == 0) next; s <- s + i }. They are 1, 1, 4, 4 and 9.",
    [1, 2, 3, 4, 5], [("s after the pass", "main")], [("i = %d" % i, [[RUN[j] if j < i else 0 for j in range(5)]], ("i is even, so next skips the update. s stays %d." % RUN[i - 1]) if i % 2 == 0 else "i is odd. s becomes %d + %d = %d." % (RUN[i - 1] - i, i, RUN[i - 1])) for i in range(1, 6)],
    "The code is s <- 0; for (i in 1:5) { if (i %% 2 == 0) next; s <- s + i }. With break in place of next, the loop would stop at i = 2 with s = 1.", xlab="pass i", ylab="s", ymin=0, ymax=10)
trace("rprog_t7", "s1", 1, "Build a list and take it apart", "Five steps: an empty list, two components added, one read with double brackets, one removed.",
    [("x <- list()", "length(x) is 0.", None), ("x$a <- 1:3", "One component, named a. It holds three numbers, and length(x) is 1.", None), ("x$b <- \"hot\"", "A second component of a different type. length(x) is 2.", None),
     ("x[[\"a\"]][2]", "Open the component a, then take its second element. This prints 2.", None), ("x$a <- NULL", "Assigning NULL removes the component. length(x) is 1 again, and only b is left.", None)],
    "The length of a list counts its components, not the numbers inside them.")
TM = np.array([51, 53, 56, 58, 61, 62, 63, 64, 65, 66, 67, 68, 69, 71, 72, 74, 76, 79, 83, 88])
def outline(w):
    e = np.arange(50, 90 + w, w); c = np.array([((TM > a) & (TM <= a + w)).sum() for a in e[:-1]]); assert c.sum() == 20
    return list(np.repeat(e, 2)), [0] + list(np.repeat(c, 2)) + [0], c
play("rprog_t8", "s7", 0, "line", "Same 20 numbers, different bin widths",
    "Outline of a histogram of 20 test marks for bin widths 2, 4, 5, 10 and 20. Narrow bins give a ragged outline, wide bins hide the shape.",
    None, [("count in the bin", "main")], [("width %d" % w, [outline(w)[1]], "%d bins, tallest %d. %s" % (len(outline(w)[2]), outline(w)[2].max(), n), None, [outline(w)[0]]) for w, n in ((2, "Mostly gaps and spikes."), (4, "A shape begins to show."), (5, "One peak in the sixties."), (10, "The peak is plain and the tail to the right is still visible."), (20, "Two blocks: the shape is lost."))],
    "In R the choice is made with the breaks argument, as in hist(x, breaks = 8). R treats a single number as a suggestion, so check the bins it drew.", xmin=48, xmax=92, ymin=0, xlab="mark", ylab="count")
assert [len(outline(w)[2]) for w in (2, 4, 5, 10, 20)] == [20, 10, 8, 4, 2]
trace("rprog_t9", "s5", 2, "Write the sample mean in LaTeX, one piece at a time", "Five steps from the symbol for the mean to the full displayed formula.",
    [("Start with the symbol", "\\bar{x} prints x with a bar over it.", None), ("Add a fraction", "\\bar{x} = \\frac{1}{n} prints one over n after the equals sign.", None),
     ("Add the sum", "\\sum_{i=1}^{n} puts the limits under and over the sum sign. The braces hold i=1 together.", None), ("Add the term", "Type x, an underscore and i. It prints x with the subscript i.", None),
     ("Display it", "\\[ \\bar{x} = \\frac{1}{n} \\sum_{i=1}^{n} x_i \\] sets the formula on its own line.", None)],
    "Leave out the braces, as in \\sum_i=1, and only the i becomes a subscript.")

# ---------- sampling and stochastic processes ----------
pop = [2, 4, 6, 8, 10]
def both(n):
    a = [np.mean(c) for c in itertools.product(pop, repeat=n)]; b = [np.mean(c) for c in itertools.combinations(pop, n)]; return np.mean(a), np.mean(b), np.std(a), np.std(b)
BB = {n: both(n) for n in range(1, 6)}
for n, v in BB.items(): near(v[0], 6); near(v[1], 6); near(v[2]**2, 8 / n, 6); near(v[3]**2, 8 / n * (5 - n) / 4, 6)
play("sampling_t10", "s10s4", 2, "bar", "Take bigger samples from {2, 4, 6, 8, 10}: the centre stays, the spread falls",
    "Four bars. The average of all possible sample means is 6 for both methods at every n. The spread of those means falls from 2.83 to 1.26 with replacement and to 0 without replacement at n = 5.",
    [1, 2], [("with replacement", "main"), ("without replacement", "alt")], [("n = %d" % n, [[v[0], v[2]], [v[1], v[3]]], "Average of all sample means: 6 and 6. Spread: %s and %s." % (g(v[2]), g(v[3]))) for n, v in BB.items()],
    "Computed by listing every possible sample. Unbiased means the average is right for every n. It says nothing about the spread, and there drawing without replacement wins.", xlabels=["average of the sample means", "spread (sd) of the sample means"], ylab="value", ymin=0, ymax=6.6)
near(BB[5][2], 1.26); near(BB[1][2], 2.83)
n8 = list(range(1, 13))
play("stochastic_t3", "s1", 1, "bar", "Make state 1 stickier and the first arrival later",
    "Bars of the probability that the first arrival in state 2 happens at step n. With stay-probability a the bars are a to the power n − 1, times 1 − a. The mean time is 1.25 for a = 0.2 and 10 for a = 0.9.",
    n8, [("P(first arrival at step n)", "main")], [("stay with chance " + g(a, 1), [[a**(n - 1) * (1 - a) for n in n8]], "Mean first-passage time 1/(1 − %s) = %s steps." % (g(a, 1), g(1 / (1 - a)))) for a in (.2, .4, .6, .8, .9)],
    "From state 1 the chain stays with probability a or moves to state 2. The most likely arrival is always at step 1, even when the average wait is long.", xlab="step n", ylab="probability", ymin=0, ymax=.85)
mm = list(range(1, 13)); near(1 / (1 - .5), 2); near(1 / (1 - .95), 20)
play("stochastic_t4", "s11", 3, "bar", "Raise the return probability to 1",
    "Bars of the probability of at least m visits, counting the start: f to the power m − 1. For f = 0.5 they halve each time. For f = 0.95 they fall slowly. At f = 1 every bar is 1.",
    mm, [("P(at least m visits)", "main")], [("f = " + g(f), [[f**(k - 1) for k in mm]], "Transient: expected number of visits 1/(1 − %s) = %s." % (g(f), g(1 / (1 - f))) if f < 1 else "Recurrent: every return is certain, so there are infinitely many visits.") for f in (.5, .8, .9, .95, 1)],
    "Anything below 1, however close, gives a finite number of visits in the end. Only f = 1 keeps the bars level for ever.", xlab="m", ylab="probability", ymin=0, ymax=1.05)
gaps = [2, 1, 4, 1, 2, 3, 1, 2]; T = np.cumsum(gaps); assert list(T) == [2, 3, 7, 8, 10, 13, 14, 16] and np.mean(gaps) == 2
def stair(k):
    xs, ys = [0], [0]
    for j in range(k): xs += [T[j], T[j]]; ys += [j, j + 1]
    return xs, ys
play("stochastic_t9", "s1", 0, "line", "Watch the renewals arrive",
    "A staircase N(t) that rises by one at times 2, 3, 7, 8, 10, 13, 14 and 16, beside the straight line t/2. The mean gap is 2.",
    None, [("N(t), renewals so far", "main"), ("t/2", "aux")], [("t = %d" % T[k - 1], [stair(k)[1], [0, 8]], "%d renewals by time %d. Last gap: %d. N(t)/t = %s." % (k, T[k - 1], gaps[k - 1], g(k / T[k - 1])), None, [stair(k)[0], [0, 16]]) for k in (1, 2, 3, 5, 6, 8)],
    "Invented gaps 2, 1, 4, 1, 2, 3, 1, 2, with mean 2. The staircase leaves the line and comes back, and N(t)/t settles near 1/2.", xmin=0, xmax=16, ymin=0, ymax=9, xlab="time t", ylab="count")

if __name__ == "__main__":
    assert len(P) == 50, len(P)
    for stem, (scene, v) in P.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, "a playable visual added to %s, where the learner changes one thing and watches the result (visuals_play.py)." % scene) as L:
            s = L.sc[scene]; vis = [w for w in s.get("visuals") or [] if w["id"] != v["id"]]
            assert len(vis) < 3 and (v.get("at") is None or v["at"] < len(s.get("body") or s.get("blocks"))), (stem, scene)
            s["visuals"] = vis + [v]
        sync_visual_scripts(seed, ver)
