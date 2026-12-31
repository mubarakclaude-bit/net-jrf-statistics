#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 18 topics of the Kerala SET syllabus that no lesson taught, as 22 optional sections in 16 lessons. The words are in
teach_kerala_topics.txt, the pictures here; every number is asserted in verify_kerala_topics.py. Running it twice changes nothing."""
import io, json, math, sys
import numpy as np
from scipy import stats
sys.path.insert(0, "tools")
from teach_lib import next_version, sync_visual_scripts
from visuals_lib import anatomy, chart, compare, frame, plotgrid, series, states, steps
import verify_kerala_topics as K
BASE = "3ccacaf7"
KIND = {"def", "formula", "step", "trap", "assume"}
lin = lambda a, b, n: [float(x) for x in np.linspace(a, b, n)]
TH = lin(0, 2 * math.pi, 73); COS, SIN = [math.cos(t) for t in TH], [math.sin(t) for t in TH]

# ---- pictures ----
def staircase(n):      # floor(2^n x^2)/2^n on [0, 1]
    k, xs, ys = 2 ** n, [], []
    for j in range(k): xs += [math.sqrt(j / k), math.sqrt((j + 1) / k)]; ys += [j / k, j / k]
    return xs, ys
X = lin(0, 1, 41); stair = {n: staircase(n) for n in (1, 2, 3, 5)}; area = dict(zip((1, 2, 3, 5), K.S))
box = lambda n: ([0, 0, 1 / n, 1 / n, 1], [0, n, n, 0, 0])
GX = lin(-4, 4, 81); PX = lin(0, 24, 97); Wx = lin(.05, 3, 60)
haz = lambda x, k: k * x ** (k - 1)
LS = {t: [t ** x / x / -math.log(1 - t) for x in range(1, 9)] for t in (.3, .5, .8)}
RX = lin(.5, 10, 39); MM = list(range(2, 41)); prod = lambda f: [math.prod(1 - f(k) for k in range(2, m + 1)) for m in MM]
YU = {t: [math.exp(-.5 * t) * (1 - math.exp(-.5 * t)) ** (n - 1) for n in range(1, 11)] for t in (1, 2, 4)}
yes = lambda ok: {"t": "✓", "tone": "ok"} if ok else {"t": "✗", "tone": "bad"}
s3 = math.sqrt(3) / math.pi; b2 = 1 / math.sqrt(2)
VIS = {
"metric": [chart("balls", "line", "The points at distance 1 from the centre, in three metrics", "Three closed curves around (0, 0): a circle, a square standing on a corner, and a square with sides parallel to the axes. The curves are nested and meet at (1, 0), (0, 1), (−1, 0) and (0, −1).", None,
  [series("√(x² + y²) = 1", SIN, "main", COS), series("|x| + |y| = 1", [0, 1, 0, -1, 0], "alt", [1, 0, -1, 0, 1]), series("max(|x|, |y|) = 1", [-1, 1, 1, -1, -1], "aux", [1, 1, -1, -1, 1])], at=1, equal=True, xlab="x", ylab="y", caption="A ball is round only for the usual distance. All three metrics have the same open sets.")],
"heineborel": [compare("three-sets", "Which of the three is compact?", "Three columns. [0, 1] is closed and bounded, so compact. (0, 1] is bounded but not closed. [0, ∞) is closed but not bounded.", [("[0, 1]", "ok", ["closed", "bounded", "compact"]), ("(0, 1]", "bad", ["not closed: 0 is missing", "bounded", "not compact"]), ("[0, ∞)", "bad", ["closed", "not bounded", "not compact"])], at=3, caption="Compact needs both conditions.")],
"linmaps": [chart("unit-square", "line", "What the matrix with rows (2, 1) and (0, 1) does to a square", "The unit square with corners (0, 0), (1, 0), (1, 1), (0, 1) becomes the parallelogram with corners (0, 0), (2, 0), (3, 1), (1, 1). Its area is 2.", None,
  [series("the unit square", [0, 0, 1, 1, 0], "alt", [0, 1, 1, 0, 0], fill=True), series("its image", [0, 0, 1, 1, 0], "main", [0, 2, 3, 1, 0], fill=True)], at=1, equal=True, xlab="first coordinate", ylab="second coordinate", caption="The columns (2, 0) and (1, 1) are the images of (1, 0) and (0, 1). The area becomes 2, the determinant.")],
"norms": [chart("norm-map", "line", "The unit circle and its image under the matrix with rows (2, 1), (1, 2)", "A circle of radius 1 becomes an ellipse. Its longest half-axis has length 3 along the diagonal and its shortest has length 1.", None,
  [series("‖x‖ = 1", SIN, "alt", COS), series("Ax", [c + 2 * s for c, s in zip(COS, SIN)], "main", [2 * c + s for c, s in zip(COS, SIN)])], at=4, equal=True, xlab="first coordinate", ylab="second coordinate", caption="The farthest point of the ellipse is at distance 3 from the centre. That is the norm of the map.")],
"setlimits": [plotgrid("turns", "Which points come back for ever?", "Rows are the points 1/4, 3/4 and 3/2. Columns are A1 to A6. The point 1/4 is in the odd sets, 3/2 in the even sets, and 3/4 in all of them.",
  [[yes(p) for p in row] for row in ([1, 0] * 3, [1] * 6, [0, 1] * 3)], at=2, rowh=["1/4", "3/4", "3/2"], colh=["A₁", "A₂", "A₃", "A₄", "A₅", "A₆"], caption="All three points are in lim sup. Only 3/4 is in every set, so only 3/4 is in lim inf.")],
"measure": [chart("heights", "line", "Building the integral of x² by cutting the heights", "A staircase below the curve x² on [0, 1]. With 2, 4, 8 and 32 height levels the staircase comes closer to the curve, and its area rises to 1/3.", None,
  [series("f(x) = x²", [x * x for x in X], "alt", X), series("simple function", stair[1][1], "main", stair[1][0])], at=3, xlab="x", ylab="height", ymin=0, ymax=1, ms=1300,
  frames=[frame("%d height levels" % 2 ** n, [[x * x for x in X], stair[n][1]], "Area under the staircase: %.4f." % area[n], xs=[X, stair[n][0]]) for n in (1, 2, 3, 5)], caption="Each step is a set of x-values on which the simple function has one height. The areas grow towards 1/3.")],
"lebconv": [chart("tall-boxes", "line", "The area stays 1, but the function goes to 0", "Boxes of height n over the interval from 0 to 1/n, for n = 1, 2, 4, 8. Each has area 1, and the box gets narrower and taller.", None, [series("fₙ", box(1)[1], "main", box(1)[0], fill=True)], at=0, xlab="x", ylab="fₙ(x)", ymin=0, ymax=8, ms=1300,
  frames=[frame("n = %d" % n, [box(n)[1]], "Height %d, width 1/%d, area 1." % (n, n), xs=[box(n)[0]]) for n in (1, 2, 4, 8)], caption="Fix any x > 0. After some n the box no longer reaches x, so the limit at x is 0.")],
"radon": [chart("loaded", "bar", "The fair die P and the loaded die Q", "Bars for faces 1 to 6. P is 1/6 on each face. Q is 0.1 on the faces 1 to 5 and 0.5 on the face 6.", list(range(1, 7)), [series("P", [1 / 6] * 6, "alt"), series("Q", [float(K.Q[k]) for k in range(1, 7)], "main")], at=3, xlab="face", ylab="probability", ymin=0, caption="dQ/dP is the ratio of the two bars: 0.6 on the faces 1 to 5, and 3 on the face 6.")],
"lsmeasure": [chart("mixed-F", "line", "A distribution function with two jumps", "F is 0 below 0, jumps to 0.2 at x = 0, rises along a line to 0.7 at x = 1, and jumps to 1 there.", None, [series("F(x)", [0, 0, .2, .7, 1, 1], "main", [-.5, 0, 0, 1, 1, 1.5])], at=2, xlab="x", ylab="F(x)", ymin=0, ymax=1, caption="The upright parts are the jumps: 0.2 at x = 0 and 0.3 at x = 1. Between them F rises by 0.5.")],
"inversion": [chart("cut-off", "line", "Integrating φ(t) = e^(−|t|) only up to T", "Curves of the inversion integral cut at T = 1, 2, 4, with the Cauchy density. As T grows the curves approach the density.", GX, [series("the Cauchy density", [1 / (math.pi * (1 + x * x)) for x in GX], "alt"), series("integral from −T to T", [K.fTc(x, 1) for x in GX], "main")], at=3, xlab="x", ylab="density", ymin=-.05, ymax=.35, ms=1300,
  frames=[frame("T = %d" % T, [[1 / (math.pi * (1 + x * x)) for x in GX], [K.fTc(x, T) for x in GX]], "At x = 0 the integral gives %.3f; the density is 0.318." % K.fTc(0, T)) for T in (1, 2, 4)], caption="The larger T is, the closer the integral is to the density.")],
"liapunov": [chart("moment-roots", "line", "The r-th moment with its root, for X = 1 or 3", "A rising curve of the r-th root of the r-th moment, from r = 0.5 to 10. It passes 2 at r = 1, 2.236 at r = 2 and 2.410 at r = 3, and approaches 3.", RX, [series("(E Xʳ)^(1/r)", [K.lr(r) for r in RX], "main")], at=2, xlab="r", ylab="value", ymin=1.5, ymax=3.2, marks=[{"x": 1, "label": "mean 2", "style": "alt"}], hline=[{"y": 3, "label": "largest value 3"}], caption="The curve never falls. That is Liapunov's inequality.")],
"zeroone": [chart("none-yet", "line", "The chance that none of the events A₂, …, Aₘ has occurred", "Two falling curves against m. For P = 1/n the chance is 1/m and tends to 0. For P = 1/n² it tends to 1/2.", MM, [series("P(Aₙ) = 1/n", prod(lambda k: 1 / k), "main"), series("P(Aₙ) = 1/n²", prod(lambda k: 1 / k ** 2), "alt")], at=3, xlab="m", ylab="chance of none", ymin=0, ymax=1, hline=[{"y": .5, "label": "1/2"}], caption="With 1/n an event is certain to come. With 1/n² there is a chance of 1/2 that none ever comes.")],
"powerseries": [chart("log-series", "bar", "The logarithmic series distribution", "Bars for x = 1 to 8. With θ = 0.5 the first bar is 0.721. With θ = 0.8 the first bar is lower and the tail is longer.", list(range(1, 9)), [series("P(X = x)", LS[.5], "main")], at=4, xlab="x", ylab="probability", ymin=0, ymax=.9, ms=1300, frames=[frame("θ = %s" % t, [LS[t]], "P(X = 1) = %.3f and the mean is %.2f." % (LS[t][0], K.dm(t))) for t in (.3, .5, .8)], caption="A larger θ gives more weight to large values. The most likely value is always 1.")],
"logisticweibull": [chart("same-variance", "line", "Normal, logistic and Laplace densities with variance 1", "Three symmetric curves around 0 with the same variance. The Laplace has a sharp peak of 0.707, the logistic a peak of 0.453 and the normal a peak of 0.399.", GX, [series("Laplace", [stats.laplace.pdf(x, scale=b2) for x in GX], "main"), series("logistic", [stats.logistic.pdf(x, scale=s3) for x in GX], "alt"), series("normal", [stats.norm.pdf(x) for x in GX], "aux")], at=2, xlab="x", ylab="density", ymin=0, caption="A higher peak and heavier tails go together here, because all three variances are 1."),
  chart("failure-rate", "line", "Weibull failure rate for three shapes", "Failure rate against time with scale 1. For k = 0.5 it falls, for k = 1 it is constant at 1, for k = 2 it rises along a straight line.", Wx, [series("k = 0.5", [haz(x, .5) for x in Wx], "alt"), series("k = 1", [1.0] * len(Wx), "aux"), series("k = 2", [haz(x, 2) for x in Wx], "main")], at=5, xlab="time", ylab="failure rate", ymin=0, ymax=6, caption="The shape k decides whether the failure rate falls, stays the same or rises.")],
"noncentral": [chart("shifted", "line", "Chi-square with 5 df: central, and with non-centrality 4", "Two densities. The non-central one lies further to the right and is flatter. To the right of 11.07 the central curve has area 0.05 and the non-central curve 0.29.", PX, [series("λ = 0, H₀ true", [stats.chi2.pdf(x, 5) for x in PX], "alt"), series("λ = 4, H₀ false", [stats.ncx2.pdf(x, 5, 4) if x > 0 else 0.0 for x in PX], "main")], at=1, xlab="value of the statistic", ylab="density", ymin=0, shade={"from": 11.07, "to": 24, "series": 1, "label": "power %.2f" % K.NC_POWER}, marks=[{"x": 11.07, "label": "5% point 11.07", "style": "alt"}], caption="A test at the 5%% level rejects beyond 11.07. With λ = 4 this happens with probability %.2f." % K.NC_POWER)],
"mediantest": [plotgrid("above", "Counts above and not above the overall median 16.5", "A 2 by 2 table. Sample A has 6 above and 2 not above. Sample B has 2 above and 6 not above.", [["6", "2"], ["2", "6"]], at=1, rowh=["A", "B"], colh=["above", "not above"], tones={"6": "ac", "2": "och"}, caption="Under H₀ each cell should be near 4.")],
"graeco": [plotgrid("four", "A 4 × 4 Graeco-Latin square", "A 4 by 4 grid. Each cell has a Latin and a Greek letter. All 16 pairs occur exactly once.", K.GREEK, at=1, rowh=["Row 1", "Row 2", "Row 3", "Row 4"], colh=["Col 1", "Col 2", "Col 3", "Col 4"], caption="Each letter of either kind occurs once in every row and once in every column. Each of the 16 pairs occurs once.")],
"threelevels": [chart("three-means", "line", "The three means of factor A, with the straight line through the first and last", "Means 5, 7 and 8 at the levels 0, 1 and 2. The straight line from 5 to 8 passes 6.5 at level 1.", [0, 1, 2], [series("means 5, 7, 8", [5, 7, 8], "main"), series("straight line", [5, 6.5, 8], "alt")], at=3, xlab="level of A", ylab="mean", ymin=4, ymax=9, caption="The linear part is the rise from 5 to 8. The quadratic part is the small bend at level 1."),
  plotgrid("conf", "The nine combinations in three blocks", "Rows are the levels of A and columns the levels of B. The cells show the block: 0, 2, 1 in the first row, 1, 0, 2 in the second and 2, 1, 0 in the third.", [[str((a + 2 * b) % 3) for b in range(3)] for a in range(3)], at=5, rowh=["A = 0", "A = 1", "A = 2"], colh=["B = 0", "B = 1", "B = 2"], tones={"0": "ac", "1": "ok", "2": "och"}, check="latin", caption="The number is the block. Each block has every level of A once and every level of B once, so both main effects are free of block differences.")],
"kinds": [chart("path", "line", "One sample path of a Poisson process", "A staircase that starts at 0 and rises by 1 at the times 0.7, 1.9, 2.3 and 3.6. Between these times it is level.", None, [series("N(t)", [0, 0, 1, 1, 2, 2, 3, 3, 4, 4], "main", [0, .7, .7, 1.9, 1.9, 2.3, 2.3, 3.6, 3.6, 5])], at=4, xlab="time t", ylab="N(t)", ymin=0, ymax=5, caption="Continuous time, countable states: a call can come at any moment, but the count moves only by 1.")],
"purebirth": [chart("yule", "bar", "The size of a Yule population with λ = 0.5", "Bars for sizes 1 to 10. At t = 1 the bar for size 1 is 0.607. At t = 2 it is 0.368, and at t = 4 it is 0.135 with a long tail.", list(range(1, 11)), [series("P(size = n)", YU[2], "main")], at=3, xlab="size n", ylab="probability", ymin=0, ymax=.7, ms=1300, frames=[frame("t = %d hours" % t, [YU[t]], "P(still 1) = %.3f and the mean size is %.2f." % (YU[t][0], math.exp(.5 * t))) for t in (1, 2, 4)], caption="The most likely size is always 1, but the mean grows like e^(λt).")],
"mms": [states("two-servers", "The queue with two servers", "States 0, 1, 2, 3 in a row. Every arrival moves one step right at rate λ. Departures move left at rate μ from state 1, and at rate 2μ from the states 2 and 3.", [("0", "0", "dim"), ("1", "1", "ok"), ("2", "2", "ac"), ("3", "3", "ac")], [("0", "1", "λ"), ("1", "2", "λ"), ("2", "3", "λ"), ("1", "0", "μ"), ("2", "1", "2μ"), ("3", "2", "2μ")], at=2, layout="row", caption="From state 2 on both servers are busy, so the rate of departure stays at 2μ.")],
"idealindex": [plotgrid("which-pass", "Which index passes which test?", "Rows are five index numbers and columns four tests. Laspeyres and Paasche pass only the unit test. Marshall–Edgeworth passes unit and time reversal. Fisher passes all but the circular test. The geometric mean of relatives passes all but factor reversal.",
  [[yes(v) for v in K.TESTS[k]] for k in ("Laspeyres", "Paasche", "Marshall–Edgeworth", "Fisher", "Mean of relatives")], at=5, rowh=["Laspeyres", "Paasche", "Marshall–Edgeworth", "Fisher", "Geometric mean of relatives"], colh=["unit", "time", "factor", "circular"], caption="Marshall–Edgeworth uses the sum q₀ + q₁ as weights. The last row is the geometric mean of the price relatives, without weights.")],
}

SHEET = {
"ma5": "Metric spaces: closed means that all limit points are inside. In ℝⁿ, compact means closed and bounded (Heine–Borel).",
"ma13": "Linear map: the columns of its matrix are the images of the basis vectors; dim(kernel) + dim(image) = dim V. A norm satisfies ‖cx‖ = |c|‖x‖ and the triangle inequality.",
"pr12": "lim sup Aₙ: in infinitely many. lim inf Aₙ: in all but finitely many. Lebesgue integral: sum of value × size of the set. A limit may go inside for growing non-negative functions, or under one integrable bound.",
"pr3": "ν ≪ μ gives a density dν/dμ, and E_Q(X) = E_P(X · dQ/dP). P((a, b]) = F(b) − F(a) defines the measure of F.",
"pr10": "Logistic: variance π²s²/3. Laplace: variance 2b². Weibull: P(X > x) = e^(−(x/λ)ᵏ), and (X/λ)ᵏ is exponential.",
"pr11": "Inversion: f(x) = 1/(2π) ∫ e^(−itx) φ(t) dt when |φ| is integrable. So φ determines the distribution.",
"pr7": "Liapunov: (E|X|ʳ)^(1/r) never falls as r grows.",
"pr9": "Independent events: infinitely many occur with probability 1 if ΣP(Aₙ) is infinite, and with probability 0 if it is finite.",
"pr4": "Power series family: P(X = x) = aₓθˣ/f(θ), mean μ = θf′/f, variance θ dμ/dθ.",
"pr13": "Non-central χ² with n df: λ = Σμᵢ², mean n + λ, variance 2n + 4λ.",
"nonparam_t1": "Median test: count above the overall median in each sample, then chi-square with k − 1 df.",
"design_t5": "Graeco-Latin square: error df (n − 1)(n − 3); none for n = 2 or 6. 3ⁿ: a main effect has 2 df, a two-factor interaction 4.",
"stochastic_t1": "Kinds of process: discrete or continuous time, countable or interval states.",
"stochastic_t9": "Yule process from one individual: geometric with success probability e^(−λt), mean e^(λt).",
"stochastic_t7": "M/M/s: departure rate min(n, s)μ, C = Pₛ/(1 − ρ), L_q = Cρ/(1 − ρ).",
"10a4": "Fisher's ideal index √(LP) passes time and factor reversal, but not the circular test."}

def parse():
    for part in io.open("teach_kerala_topics.txt", encoding="utf-8").read().split("### ")[1:]:
        lines = part.rstrip().split("\n"); (stem, sid, after, mins), title = lines[0].split(" | ")[0].split(), lines[0].split(" | ", 1)[1]
        s = {"kind": "theory", "id": sid, "ext": True, "forExam": "Kerala SET", "mins": int(mins), "title": title, "objective": lines[1], "blocks": []}; ask = {}; rows = []
        for x in lines[2:]:
            if x.startswith("- "): t, h = x[2:].split(" | ", 1); assert t in KIND, x; s["blocks"].append({"t": t, "h": h, "body": []})
            elif x.startswith("? "): ask["q"] = x[2:]
            elif x.startswith("! "): ask["nudge"] = x[2:]
            elif x.startswith("| "): rows.append(x[2:].split(" | "))
            elif x.startswith("= "): s["table"] = {"caption": x[2:], "head": rows[0], "rows": rows[1:]}
            else: s["blocks"][-1]["body"].append(x)
        for b in s["blocks"]:
            b["body"] = "\n".join(b["body"]).strip("\n"); assert all(len(p.split()) <= 90 for p in b["body"].split("\n")), (sid, b["h"])
        s["ask"] = ask; s["visuals"] = VIS[sid]; assert all(v["at"] < len(s["blocks"]) for v in s["visuals"]) and set(ask) == {"q", "nudge"}
        yield stem, after, s

if __name__ == "__main__":
    todo = {}
    for stem, after, s in parse(): todo.setdefault(stem, []).append((after, s))
    assert set(todo) == set(SHEET)
    for stem, items in todo.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE); raw = io.open(seed, encoding="utf-8").read(); L = json.loads(raw); sc = L["scenes"]
        for after, s in items:
            sc[:] = [x for x in sc if x["id"] != s["id"]]; sc.insert([x["id"] for x in sc].index(after) + 1, s)
        sheet = L["revision"]["sheet"]
        if SHEET[stem] not in sheet: sheet.append(SHEET[stem])
        if L["version"] != ver:
            L["version"] = ver
            L["provenance"] = "v%s, December 2026: added the optional sections %s for the Kerala SET syllabus (teach_kerala_topics.py; numbers asserted in verify_kerala_topics.py). " % (ver, ", ".join("“%s”" % s["title"] for _, s in items)) + L["provenance"]
        ind = len(raw.split("\n")[1]) - len(raw.split("\n")[1].lstrip())
        with io.open(seed, "w", encoding="utf-8", newline="\n") as f: f.write(json.dumps(L, ensure_ascii=False, indent=ind or 1) + ("\n" if raw.endswith("\n") else ""))
        sync_visual_scripts(seed, ver); print(seed, "v" + ver, [s["id"] for _, s in items])
