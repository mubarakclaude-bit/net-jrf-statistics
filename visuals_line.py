#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A picture for each teaching section of the Statistics lessons that had none (found by the scene-by-scene check, December 2026).
Ids start with "line-"; tools/visuals_lib.write() keeps them when a lesson's own visuals_<stem>.py is run. Plotted values and
results are computed here."""
import sys, math, itertools
sys.path.insert(0, "tools")
import numpy as np
from scipy import stats as st
from visuals_lib import chart, series, steps, compare, states, matrix_edges, plotgrid, anatomy, tree, node, frame
from teach_lib import lesson, next_version, sync_visual_scripts
BASE = "6949d8d0"
NOTE = "a picture for each teaching section that had none (visuals_line.py)."
V = {}
def add(stem, sid, at, v):
    v["id"] = "line-1"; v["at"] = at; V.setdefault(stem, {})[sid] = v
def cmp(stem, sid, at, title, cols, cap=None):
    tones = ["ac", "ok", "och", "dim"]
    alt = title + ". " + " ".join("%s: %s." % (h, "; ".join(i)) for h, i in cols)
    add(stem, sid, at, compare("x", title, alt, [(h, tones[k], i) for k, (h, i) in enumerate(cols)], caption=cap))
def stp(stem, sid, at, title, items, cap=None):
    alt = title + ". " + " ".join("%s." % i[0] for i in items)
    add(stem, sid, at, steps("x", title, alt, [(i + (None, None))[:3] for i in items], caption=cap))
def cht(stem, sid, at, typ, title, alt, x, ser, cap=None, **kw):
    add(stem, sid, at, chart("x", typ, title, alt, x, ser, caption=cap, **kw))
def grd(stem, sid, at, title, alt, rows, cap=None, **kw):
    add(stem, sid, at, plotgrid("x", title, alt, rows, caption=cap, **kw))
def sts(stem, sid, at, title, alt, nodes, edges, cap=None, **kw):
    add(stem, sid, at, states("x", title, alt, nodes, edges, caption=cap, **kw))
X = lambda a, b, n=80: list(np.linspace(a, b, n + 1))
f4 = lambda v, k=3: ("%.*f" % (k, v)).rstrip("0").rstrip(".").replace("-", "−")

# ---------------------------------------------------------------- design
sv = [2.5, 18.3, 2.5]; sp = 4 * sum(sv) / 12; assert abs(sp - 7.767) < 1e-3
bB = (12 * math.log(sp) - sum(4 * math.log(z) for z in sv)) / (1 + (3 / 4 - 1 / 12) / 6); assert abs(bB - 5.08) < .006 and bB < st.chi2.ppf(.95, 2)
cht("design_t1", "s16", 2, "bar", "Three variances that look unequal", "Bars of the three sample variances 2.5, 18.3 and 2.5, with a dashed line at the pooled variance 7.77.", [1, 2, 3], [series("sample variance", sv, "main")],
    xlabels=["Group 1", "Group 2", "Group 3"], ylab="variance", hline=[{"y": round(sp, 3), "label": "pooled 7.77"}],
    cap="One variance is over seven times the others, yet B = %s is below the 5%% point %s. Five values in a group say little about a variance." % (f4(bB, 2), f4(st.chi2.ppf(.95, 2), 3)))
grd("design_t2", "s15", 1, "The 2×2 cross-over layout", "Two sequence groups by three stages. Group AB takes A, then washout, then B. Group BA takes B, then washout, then A.",
    [["A", "washout", "B"], ["B", "washout", "A"]], rowh=["Group AB", "Group BA"], colh=["Period 1", "Gap", "Period 2"], tones={"A": "ac", "B": "ok"},
    cap="Each subject meets both treatments, so A and B are compared inside the same person.")
grd("design_t2", "s17", 0, "What each cell mean contains", "The four group by period means. Group AB: period 1 has tau A, period 2 has pi plus tau B plus lambda A. Group BA: period 1 has tau B, period 2 has pi plus tau A plus lambda B.",
    [["μ+τ_A", "μ+π+τ_B+λ_A"], ["μ+τ_B", "μ+π+τ_A+λ_B"]], rowh=["Group AB", "Group BA"], colh=["Period 1", "Period 2"],
    cap="Four means can support only four parameters. Carry-over λ appears in period 2 only.")
sg = lambda c, f: 1 if f in c else -1
runs = ["a", "b", "c", "abc"]; rows = []
for c in runs:
    s = {F: sg(c, F.lower()) for F in "ABC"}; v = [s["A"], s["B"], s["C"], s["B"] * s["C"], s["A"] * s["B"] * s["C"]]
    assert v[4] == 1 and v[0] == v[3]; rows.append(["+" if q > 0 else "−" for q in v])
grd("design_t3", "s15", 2, "The signs in the half fraction a, b, c, abc", "Sign table of the four runs. The column for A and the column for BC are identical, and the column for ABC is all plus.", rows,
    rowh=runs, colh=["A", "B", "C", "BC", "ABC"], tones={"+": "ac"}, cap="The columns A and BC are the same, so one contrast estimates A + BC. ABC is always +, which is the defining relation.")
cmp("design_t3", "s16", 2, "What each resolution keeps apart", [("Resolution III", ["Shortest word: 3 letters", "I = ABC", "Main effects mixed with two-factor interactions"]),
    ("Resolution IV", ["Shortest word: 4 letters", "I = ABCD", "Main effects clear; AB mixed with CD"]), ("Resolution V", ["Shortest word: 5 letters", "I = ABCDE", "Main effects and two-factor interactions all clear"])],
    "Count the letters in the shortest word. That number is the resolution.")
stp("design_t4", "s15", 0, "From raw totals to the F test", [("Total for each treatment", None, "T_j"), ("Remove the average of each block it sat in", None, "Q_j = T_j − (1/k)·Σ B_i"),
    ("Turn Q into an estimate", None, "τ̂_j = kQ_j/(λv)"), ("Adjusted treatment sum of squares", "On v − 1 df.", "SS = Σ k·Q_j²/(λv)"), ("Compare with error", "On v − 1 and bk − b − v + 1 df.", "F = MS(treatments, adjusted)/MSE")],
    "Blocks first, then treatments adjusted for blocks. The order matters because the two are not orthogonal here.")
vs = list(range(3, 16)); E = lambda k: [None if v < k else (1 - 1 / k) / (1 - 1 / v) for v in vs]
ks = [3, 4, 5]; xs = list(range(5, 16))
cht("design_t4", "s17", 1, "line", "Efficiency falls as treatments outgrow the block", "Efficiency factor against the number of treatments v for block sizes 3, 4 and 5. Each curve falls slowly and larger blocks are higher.", xs,
    [series("k = %d" % k, [(1 - 1 / k) / (1 - 1 / v) for v in xs], s) for k, s in zip(ks, ["main", "alt", "aux"])], xlab="treatments v", ylab="efficiency E", marks=[{"x": 7, "label": "v = 7"}],
    cap="At v = 7 and k = 3, E = 7/9 ≈ %s. Larger blocks lose less. The curve shows the formula; a BIBD need not exist for every v." % f4((1 - 1 / 3) / (1 - 1 / 7)))
par = lambda t, w: len(set(t) & set(w)) % 2
blk = {}
for r in range(6):
    for t in itertools.combinations("abcde", r): blk.setdefault((par(t, "abc"), par(t, "cde")), []).append("".join(t) or "(1)")
assert set(blk[0, 0]) == set("(1) ab de acd ace bcd bce abde".split()) and set(blk[1, 0]) == set("a b ade bde cd ce abcd abce".split()) and all(len(z) == 8 for z in blk.values())
grd("design_t6", "s18", 1, "A 2⁵ in four blocks, sorted by two contrasts", "Four blocks of eight runs. Block 1 has an even overlap with ABC and with CDE; the others differ in one parity or both.",
    [blk[k] for k in ((0, 0), (1, 0), (0, 1), (1, 1))], rowh=["even, even", "odd, even", "even, odd", "odd, odd"],
    cap="Each row is one block. Its name says whether a run shares an even or odd number of letters with ABC, then with CDE. The first row is the principal block.")
cmp("design_t5", "s1", 0, "Three worries, three answers", [("Replication", ["Worry: is it luck?", "Repeat each treatment", "Gives a measure of error"]), ("Randomisation", ["Worry: was it biased?", "Let chance allocate", "Protects against the unknown"]),
    ("Local control", ["Worry: do plots differ?", "Group similar units", "Removes the known variation"])], "Each principle does a job the other two cannot do.")
grd("design_t5", "s5", 0, "Every treatment inside every block", "Three blocks as rows, from rich soil to poor soil, each holding treatments A, B, C and D once in a random order.", [["B", "D", "A", "C"], ["A", "C", "D", "B"], ["D", "A", "B", "C"]],
    rowh=["Rich soil", "Medium soil", "Poor soil"], tones={"A": "ac", "B": "ok", "C": "och", "D": "dim"}, cap="Compare A with B inside one row. The soil is the same for both, so it cannot explain the difference.")
b1 = [c for c in ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"] if np.prod([sg(c if c != "(1)" else "", f) for f in "abc"]) < 0]; b2 = [c for c in ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"] if c not in b1]
assert b1 == ["(1)", "ab", "ac", "bc"]
grd("design_t6", "s1", 1, "ABC confounded with two batches", "Batch 1 holds (1), ab, ac and bc. Batch 2 holds a, b, c and abc. The ABC contrast is batch 2 minus batch 1.", [b1, b2], rowh=["Batch 1 (ABC = −)", "Batch 2 (ABC = +)"],
    cap="The ABC contrast is batch 2 minus batch 1. So it carries any difference between the batches. A, B and C are balanced inside each batch.")
t, r_, s = 4, 3, 3; df = [t - 1, t * (r_ - 1), s - 1, (t - 1) * (s - 1), t * (s - 1) * (r_ - 1)]; assert sum(df) == t * r_ * s - 1
grd("design_t6", "s15", 1, "Each effect against its own error", "Two strata. Whole plots: treatments with 3 df and error (1) with 8 df. Split plots: split-plot treatments 2 df, interaction 6 df and error (2) 16 df.",
    [[str(df[0]), {"t": "error (1)", "tone": "och"}], [str(df[1]), "–"], [str(df[2]), {"t": "error (2)", "tone": "ac"}], [str(df[3]), {"t": "error (2)", "tone": "ac"}], [str(df[4]), "–"]],
    rowh=["Whole plots", "Error (1)", "Split plots", "Interaction", "Error (2)"], colh=["df", "Tested on"], cap="t = 4 whole-plot treatments, r = 3 replicates, s = 3 split-plot treatments. The df add to 35.")
grd("design_t6", "s16", 0, "One replicate of a strip-plot design", "A field with four horizontal strips for factor A and three vertical strips for factor B. Each small plot is one crossing.",
    [["A%d B%d" % (a, b) for b in (2, 1, 3)] for a in (3, 1, 4, 2)], rowh=["A3", "A1", "A4", "A2"], colh=["B2", "B1", "B3"], cap="A runs along the rows and B down the columns, each in its own random order. Only the crossings carry the A × B information.")
grd("design_t7", "s1", 0, "Which totals surround the missing plot?", "A randomised block layout with the plot for treatment C in block 2 missing. Its row and its column are highlighted.",
    [["y", "y", {"t": "y", "tone": "ok"}, "y"], [{"t": "y", "tone": "ac"}, {"t": "y", "tone": "ac"}, {"t": "?", "tone": "bad"}, {"t": "y", "tone": "ac"}], ["y", "y", {"t": "y", "tone": "ok"}, "y"]],
    rowh=["Block 1", "Block 2", "Block 3"], colh=["A", "B", "C", "D"], key=[("ac", "block total"), ("ok", "treatment total")], cap="In an RBD use the block total and the treatment total. A Latin square adds a third: the column total.")
stp("design_t7", "s9", 1, "Two missing plots: go round until nothing changes", [("Guess the second value", "Any sensible start, such as the mean of the rest."), ("Estimate the first", "Use the one-plot formula with the guess filled in."), ("Estimate the second again", "Use the new first value."),
    ("Repeat", "Stop when neither value changes."), ("Correct the df", "Take one error df off for each estimated plot.")])
sts("design_t8", "s1", 1, "Lines are comparisons inside a block", "Four treatments in blocks AB, BC and CD: a path from A to B to C to D.", [("A", None, "ac"), ("B", None, None), ("C", None, None), ("D", None, "ac")], [("A", "B", "block 1"), ("B", "C", "block 2"), ("C", "D", "block 3")],
    layout="row", undirected=True, cap="A and D never share a block. Yet A − D = (A − B) + (B − C) + (C − D), so they can still be compared.")

# ---------------------------------------------------------------- inference
cs = X(0, 4); n01 = st.norm
cht("t12", "s1", 1, "line", "Moving the cut-off trades one mistake for the other", "False alarm rate falls and miss rate rises as the cut-off moves from 0 to 4, for a null mean of 0 and a true mean of 2.", cs,
    [series("false alarm", [n01.sf(c) for c in cs], "main"), series("miss", [n01.cdf(c - 2) for c in cs], "alt", dots=False)], xlab="cut-off", ylab="probability", marks=[{"x": 1.645, "label": "5% test"}],
    cap="One N(μ, 1) reading: μ = 0 against μ = 2. At 1.645 false alarms are 5%% and misses %s%%." % f4(100 * n01.cdf(1.645 - 2), 0))
ns = [5, 10, 20, 40, 80, 160]; w = [2 * 1.959964 * 10 / math.sqrt(n) for n in ns]
cht("t13", "s1", 1, "bar", "Same estimate, very different knowledge", "Width of a 95% interval for a mean with sigma 10, for sample sizes 5 to 160. The width halves when n is four times as large.", list(range(len(ns))), [series("interval width", w)],
    xlabels=[str(n) for n in ns], xlab="sample size n", ylab="width", cap="σ = 10, 95%% interval. n = 5 gives a width of %s; n = 80 gives %s. The centre could be the same in both." % (f4(w[0], 1), f4(w[4], 1)))

# ---------------------------------------------------------------- maths
xx = X(-1, 3)
cht("ma10", "s2", 0, "line", "A partial derivative is an ordinary slope", "The slice of f(x, y) = x squared y plus y at y = 2, a parabola in x, with its tangent at x = 1.", xx, [series("slice y = 2", [2 * x * x + 2 for x in xx], "main"), series("tangent at x = 1", [4 * x for x in xx], "alt")],
    xlab="x", ylab="f(x, 2)", marks=[{"x": 1, "label": "x = 1"}], cap="f(x, y) = x²y + y. Hold y = 2 and the surface becomes a curve in x. Its slope at x = 1 is fₓ = 2xy = 4.")
cmp("ma11", "s4", 2, "What the Hessian says", [("Minimum", ["D > 0 and fₓₓ > 0", "x² + y²", "Up in every direction"]), ("Maximum", ["D > 0 and fₓₓ < 0", "−x² − y²", "Down in every direction"]), ("Neither, or unknown", ["D < 0: a saddle, as in x² − y²", "D = 0: no verdict; compare values"])],
    "D = fₓₓfᵧᵧ − fₓᵧ², at a point where both first derivatives are zero.")
th = X(0, 2 * math.pi, 100); lx = X(-0.5, 2.5, 30)
cht("ma11", "s10", 1, "line", "The best level line just touches the constraint", "The circle x squared plus y squared equals 2 with three parallel lines x plus y equals 1, 2 and 3. The line for 2 touches the circle at (1, 1).", None,
    [series("x² + y² = 2", [math.sqrt(2) * math.sin(a) for a in th], "main", x=[math.sqrt(2) * math.cos(a) for a in th]), series("x + y = 1", [1 - a for a in lx], "aux", x=lx), series("x + y = 2", [2 - a for a in lx], "alt", x=lx)],
    equal=True, xlab="x", ylab="y", cap="Largest x + y on the circle: 2, at (1, 1). There ∇f = (1, 1) and ∇g = (2, 2) point the same way, so λ = 1/2.")
from fractions import Fraction as Fr
stp("ma12", "s2", 1, "Both orders, one answer", [("The integral", "f(x, y) = x + 2y on 0 ≤ x ≤ 2, 0 ≤ y ≤ 1."), ("Inner y first", None, "∫₀¹ (x + 2y) dy = x + 1"), ("Then x", None, "∫₀² (x + 1) dx = 4"), ("Inner x first", None, "∫₀² (x + 2y) dx = 2 + 4y"), ("Then y", None, "∫₀¹ (2 + 4y) dy = 4")],
    "The inner integral leaves a function of the outer variable. The outer integral turns it into a number.")
cmp("ma12", "s10", 1, "Choose coordinates that fit the solid", [("Box", ["dV = dx dy dz", "All limits constant"]), ("Cylinder", ["dV = r dr dθ dz", "Factor r"]), ("Ball", ["dV = ρ² sin φ dρ dφ dθ", "Factor ρ² sin φ"])], "Integrand 1 gives volume. A density gives mass. Forgetting the factor is the usual error.")
cmp("ma14", "s1", 1, "Read the last row", [("Consistent", ["[1 2 | 3]", "[0 0 | 0]", "rank A = rank [A | b] = 1"]), ("Inconsistent", ["[1 2 | 3]", "[0 0 | 4]", "rank A = 1, rank [A | b] = 2"])], "The second system asks for 0 = 4. A pivot in the last column means no solution.")
a1, a2 = np.array([2., 1.]), np.array([1., 2.]); u2 = a2 - a2 @ a1 / (a1 @ a1) * a1; assert abs(u2 @ a1) < 1e-12
cht("ma15", "s10", 0, "line", "New vectors, same plane", "Vectors a1 = (2, 1) and a2 = (1, 2), and the orthogonal vector u2 = (−0.6, 1.2) obtained by subtracting the projection.", None,
    [series("a₁ = u₁", [0, a1[1]], "main", x=[0, a1[0]]), series("a₂", [0, a2[1]], "aux", x=[0, a2[0]]), series("u₂", [0, u2[1]], "alt", x=[0, u2[0]])], equal=True, xlab="x", ylab="y",
    cap="a₁ = (2, 1), a₂ = (1, 2). u₂ = a₂ − (4/5)a₁ = (−0.6, 1.2), at a right angle to a₁. Each pair spans the same plane.")
A = np.array([[1, 2], [3, 4]]); B = np.array([[0, 1], [5, 2]]); AB, BA = A @ B, B @ A; assert np.trace(AB) == np.trace(BA)
row = lambda M: ["[%d %d]" % tuple(q) for q in M]
cmp("ma16", "s1", 1, "Different products, equal traces", [("AB", row(AB) + ["trace %d" % np.trace(AB)]), ("BA", row(BA) + ["trace %d" % np.trace(BA)])], "A has rows [1 2], [3 4]; B has rows [0 1], [5 2]. The matrices differ but the diagonals add to the same number.")
S2 = np.array([[2., 1.], [1., 2.]]); assert np.allclose(np.linalg.eigvalsh(S2), [1, 3])
E1 = [(math.cos(a) * math.sqrt(1) , math.sin(a)) for a in th]
q = np.array([[1, 1], [1, -1]]) / math.sqrt(2); el = [q @ np.array([math.cos(a) / math.sqrt(3), math.sin(a)]) for a in th]
cht("ma2", "s4", 1, "line", "Eigenvectors of a symmetric matrix are at right angles", "The ellipse 2x squared plus 2xy plus 2y squared equals 1 with its two axes along (1, 1) and (1, −1).", None,
    [series("xᵀAx = 1", [p[1] for p in el], "main", x=[p[0] for p in el]), series("(1, 1): λ = 3", [-1 / math.sqrt(6), 1 / math.sqrt(6)], "alt", x=[-1 / math.sqrt(6), 1 / math.sqrt(6)]), series("(1, −1): λ = 1", [1 / math.sqrt(2), -1 / math.sqrt(2)], "aux", x=[-1 / math.sqrt(2), 1 / math.sqrt(2)])],
    equal=True, xlab="x", ylab="y", cap="A has rows [2 1], [1 2]. The axes of the ellipse are the eigenvectors, and they are perpendicular.")
hx = X(1, 20)
cht("ma7", "s1", 1, "line", "Both integrands fall to 0; only one area is finite", "Accumulated area from 1 to T of 1 over x squared, which levels off at 1, and of 1 over x, which keeps growing.", hx, [series("∫ 1/x²", [1 - 1 / T for T in hx], "main"), series("∫ 1/x", [math.log(T) for T in hx], "alt")],
    xlab="upper limit T", ylab="area from 1 to T", cap="The area under 1/x² approaches 1. The area under 1/x is log T, which has no limit.")
pn = [1, 2, 4, 8, 16, 32]; up = [sum(((i + 1) / n) ** 2 for i in range(n)) / n for n in pn]; lo = [sum((i / n) ** 2 for i in range(n)) / n for n in pn]
cht("ma7", "s2", 0, "line", "Upper and lower sums close in", "Upper and lower sums of x squared on 0 to 1 for 1, 2, 4, 8, 16 and 32 strips, meeting near one third.", pn, [series("upper sum", up, "main"), series("lower sum", lo, "alt")], xlab="number of strips", ylab="sum",
    hline=[{"y": 1 / 3, "label": "1/3"}], cap="f(x) = x² on [0, 1]. With 32 strips the sums are %s and %s, so the gap is 1/32." % (f4(lo[-1]), f4(up[-1])))
tx = X(-2, 2)
cht("ma9", "s1", 0, "line", "Good near the centre, poor far away", "The curve e to the x with its Taylor polynomial of degree 2 at 0. They agree near 0 and separate towards −2 and 2.", tx, [series("eˣ", [math.exp(x) for x in tx], "main"), series("1 + x + x²/2", [1 + x + x * x / 2 for x in tx], "alt")],
    xlab="x", ylab="value", marks=[{"x": 0, "label": "centre"}], cap="At x = 0.5 the error is %s. At x = 2 it is %s." % (f4(math.exp(.5) - 1.625), f4(math.exp(2) - 5)))

# ---------------------------------------------------------------- multivariate
ux = X(-4, 4)
cht("multivariate_t1", "s1", 2, "line", "Knowing one value narrows the other", "Standard normal density for X1 and the narrower conditional density given X2 = 1.5 with correlation 0.8, centred at 1.2.", ux, [series("marginal of X₁", [n01.pdf(x) for x in ux], "aux"), series("X₁ given X₂ = 1.5", [n01.pdf(x, 1.2, .6) for x in ux], "main")],
    xlab="x₁", ylab="density", cap="Standard normals with ρ = 0.8. The mean moves to 0.8 × 1.5 = 1.2 and the variance falls from 1 to 1 − 0.64 = 0.36.")
grd("multivariate_t1", "s4", 2, "To get a marginal, just keep its block", "A 3 by 3 covariance matrix with the entries of variables 1 and 3 highlighted.", [[{"t": "4", "tone": "ac"}, "1", {"t": "2", "tone": "ac"}], ["1", "9", "3"], [{"t": "2", "tone": "ac"}, "3", {"t": "5", "tone": "ac"}]],
    rowh=["X₁", "X₂", "X₃"], colh=["X₁", "X₂", "X₃"], cap="The covariance matrix of (X₁, X₃) is the highlighted part: 4, 2, 2, 5. Nothing is subtracted and nothing is inverted.")
dx = X(-7, 11)
cht("multivariate_t1", "s17", 2, "line", "X − Y in the third problem", "Normal density with mean 2 and variance 7, with the area above 0 shaded.", dx, [series("X − Y", [n01.pdf(x, 2, math.sqrt(7)) for x in dx], "main")], xlab="x − y", ylab="density", shade={"from": 0, "to": 11, "series": 0},
    marks=[{"x": 0, "label": "0"}, {"x": 2, "label": "mean 2"}], cap="The shaded area is P(X > Y) = Φ(2/√7) ≈ %s." % f4(n01.cdf(2 / math.sqrt(7))))
sts("multivariate_t2", "s1", 1, "Two routes from study time to score", "Preparation points to study time and to score. Study time points to score.", [("P", "prior", "och"), ("S", "study", "ac"), ("E", "score", "ac")], [("P", "S", ""), ("P", "E", ""), ("S", "E", "")],
    cap="Prior means earlier preparation. The raw correlation mixes the direct arrow with the route through preparation. Partial correlation removes the second.")
Sg = np.array([[1, .5, .25], [.5, 1, .5], [.25, .5, 1]]); K = np.linalg.inv(Sg); g = lambda M: [[f4(x if abs(x) > 1e-9 else 0, 2) for x in q] for q in M]
kk = g(K); kk[0][2] = {"t": kk[0][2], "tone": "ac"}; kk[2][0] = {"t": kk[2][0], "tone": "ac"}; assert abs(K[0, 2]) < 1e-9
grd("multivariate_t2", "s9", 2, "Precision matrix K for a chain of three variables", "Precision matrix of the covariance with rows 1, 0.5, 0.25; 0.5, 1, 0.5; 0.25, 0.5, 1. The entry for variables 1 and 3 is zero.", kk, rowh=["X₁", "X₂", "X₃"], colh=["X₁", "X₂", "X₃"],
    cap="Here Σ₁₃ = 0.25, so X₁ and X₃ are correlated. But K₁₃ = 0: once X₂ is known, no linear association is left.")
cmp("multivariate_t2", "s12", 1, "Two coefficients, two questions", [("Partial", ["Exercise and blood pressure", "Age held fixed", "Between −1 and 1"]), ("Multiple", ["Blood pressure and its fitted value", "From exercise, age and diet", "Between 0 and 1"])], "Partial is about one pair. Multiple is about one response and a whole set.")
sts("multivariate_t9", "s1", 1, "One hidden trait, four visible scores", "A hidden node for verbal ability with arrows to vocabulary, reading, grammar and reasoning.", [("F", "verbal", "och"), ("V", "words", None), ("R", "reading", None), ("G", "grammar", None), ("W", "reason", None)], [("F", z, "") for z in "VRGW"],
    cap="F is verbal ability, which nobody measured. V, R, G and W are scores for vocabulary, reading, grammar and reasoning. They correlate because they share F.")

# ---------------------------------------------------------------- nonparametric
cmp("nonparam_t1", "s11", 2, "What a rejection lets you say", [("Always", ["The two distributions differ"]), ("If shape and spread match", ["One group is shifted", "The medians differ"])], "The stronger statement needs the stronger condition. Write the condition down.")
cmp("nonparam_t3", "s11", 1, "Kruskal–Wallis or Friedman?", [("Kruskal–Wallis", ["Different people in each group", "Rank all values together", "Extends Mann–Whitney"]), ("Friedman", ["Same people or matched blocks", "Rank inside each block", "Extends the sign test"])], "First ask whether the same subject appears more than once.")
cmp("nonparam_t5", "s1", 1, "Read the design words first", [("Two samples", ["Independent: Mann–Whitney", "Pairs: Wilcoxon signed-rank or sign test"]), ("Three or more", ["Independent: Kruskal–Wallis", "Matched blocks: Friedman"]), ("Other targets", ["Monotone link: Spearman", "Fit: Kolmogorov–Smirnov", "Order: runs test"])])
cmp("nonparam_t6", "s11", 2, "Before you use the table", [("KS test", ["Continuous distribution", "Parameters fixed beforehand", "Estimated them? Use Lilliefors"]), ("Runs test", ["The order must mean something", "Two labels, counts given", "Tests order, not shape"])])
dat = [2, 3, 3, 5, 8]; px, py = [0], [0]; c = 0
for v in sorted(set(dat)):
    px += [v, v]; py += [c / 5, (c + dat.count(v)) / 5]; c += dat.count(v)
px.append(10); py.append(1)
cht("nonparam_t7", "s1", 1, "line", "The staircase for 2, 3, 3, 5, 8", "Empirical distribution function: 0 before 2, then 0.2, 0.6 at 3, 0.8 at 5 and 1 at 8.", None, [series("F₅(x)", py, "main", x=px)], xlab="x", ylab="share at or below x",
    cap="Each value adds a step of 1/5. The value 3 appears twice, so the step there is 2/5.")
cmp("nonparam_t8", "s11", 1, "Location or scale?", [("Location", ["Is one group larger?", "Wilcoxon–Mann–Whitney", "Ranks run from low to high"]), ("Scale", ["Is one group more spread?", "Ansari–Bradley, Mood", "Scores depend on distance from the centre"])], "Scale tests need a common centre. A shift can look like a change of spread.")

# ---------------------------------------------------------------- probability
cht("pr11", "s1", 1, "line", "The value e^{itX} never leaves the unit circle", "The unit circle in the complex plane.", None, [series("e^{iθ}", [math.sin(a) for a in th], "main", x=[math.cos(a) for a in th])], equal=True, xlab="real part", ylab="imaginary part",
    cap="Every value has size 1, so the average always exists and has size at most 1. The values of e^{tX} have no such limit.")
from math import factorial as fac
p3 = [.5, .3, .2]; x3 = (2, 1, 1); pm = fac(4) / (fac(2)) * .5 ** 2 * .3 * .2
an = "Multinomial probability for 4 draws"
add("pr5", "s16", 1, anatomy("x", an, "The multinomial probability with n = 4, counts 2, 1, 1 and probabilities 0.5, 0.3, 0.2.", [("P(2, 1, 1)", "chance of these counts", "ac"), ("=", None, None), ("4!/(2!·1!·1!)", "orders of the draws", "ok"), ("×", None, None), ("0.5² × 0.3 × 0.2", "chance of one order", "och")],
    caption="Three categories with probabilities 0.5, 0.3 and 0.2. There are 12 orders, so the result is 12 × 0.015 = %s." % f4(pm)))
tl = X(1, 12); cht("pr6", "s13", 3, "line", "The Pareto tail outlasts the lognormal", "Survival functions of a Pareto with minimum 1 and shape 1.5 and of a lognormal with parameters 0 and 1.", tl, [series("Pareto(1, 1.5)", [x ** -1.5 for x in tl], "main"), series("lognormal(0, 1)", [n01.sf(math.log(x)) for x in tl], "alt")],
    xlab="x", ylab="P(X > x)", cap="At x = 10: Pareto %s, lognormal %s. Far out, a power of x falls more slowly." % (f4(10 ** -1.5, 4), f4(n01.sf(math.log(10)), 4)))

# ---------------------------------------------------------------- regression
stp("rg10", "s13", 1, "2SLS as one projection", [("Project X on the instruments", "Keep only the part of X that Z explains.", "X̂ = P_Z X"), ("Regress Y on that part", None, "β̂ = (X̂′X̂)⁻¹X̂′Y"), ("Use that P_Z is symmetric and idempotent", None, "X̂′X̂ = X′P_Z X"), ("Collect", None, "β̂ = (X′P_Z X)⁻¹X′P_Z Y")])
grd("rg11", "s13", 0, "Quarterly indicators with one reference", "Rows Q1 to Q4 and three indicator columns D2, D3, D4. Q1 is all zeros.", [["0", "0", "0"], ["1", "0", "0"], ["0", "1", "0"], ["0", "0", "1"]], rowh=["Q1 (reference)", "Q2", "Q3", "Q4"], colh=["D₂", "D₃", "D₄"], tones={"1": "ac"},
    cap="Four quarters need three indicators. Q1 is the row of zeros, so each coefficient is a difference from Q1. Months work the same way with 11.")
rng = np.random.default_rng(2); n, k = 20, 4; Xm = np.column_stack([np.ones(n), rng.normal(size=(n, k - 1))]); yv = Xm @ np.array([1, .8, -.7, .6]) + rng.normal(size=n)
def rss(M): b = np.linalg.lstsq(M, yv, rcond=None)[0]; return float(((yv - M @ b) ** 2).sum()), b
Rf, bb = rss(Xm); s2 = Rf / (n - k); ci = np.linalg.inv(Xm.T @ Xm); Fs, t2 = [], []
for j in range(1, k):
    Fs.append((rss(np.delete(Xm, j, 1))[0] - Rf) / s2); t2.append(bb[j] ** 2 / (s2 * ci[j, j]))
assert np.allclose(Fs, t2)
cht("rg3", "s14", 1, "bar", "Partial F and t² agree for every coefficient", "Paired bars of partial F and squared t for three coefficients; the two bars in each pair are equal.", [0, 1, 2], [series("partial F", Fs, "main"), series("t²", t2, "alt")], xlabels=["x₂", "x₃", "x₄"], ylab="value",
    cap="One simulated data set, n = 20 and k = 4. Dropping a regressor and testing its coefficient are the same test.")
r5 = np.random.default_rng(5); a5 = np.sort(r5.uniform(50, 150, 25)); b5 = 10.764 * a5 + r5.normal(0, 12, 25)
cht("rg5", "s1", 0, "scatter", "Two columns, one piece of information", "Scatter of floor area in square feet against floor area in square metres; the points lie almost on a line.", a5.tolist(), [series("houses", b5.tolist(), "main")], xlab="area, m²", ylab="area, ft²",
    cap="Simulated: 25 houses with small measuring errors, correlation %s. The data cannot say which column deserves the credit." % f4(np.corrcoef(a5, b5)[0, 1], 4))
r7 = np.random.default_rng(7); a7 = np.sort(r7.uniform(10, 100, 60)); b7 = 5 + .6 * a7 + r7.normal(0, 1, 60) * .12 * a7
cht("rg7", "s1", 0, "line", "The line is right; the spread is not constant", "Scatter of expenditure against income with points fanning out as income rises, and the true mean line.", a7.tolist(), [series("households", b7.tolist(), "main", dots=True), series("mean line", (5 + .6 * a7).tolist(), "alt")],
    xlab="income", ylab="expenditure", cap="Simulated: 60 households, error standard deviation proportional to income.")
sts("rg8", "s1", 2, "Where the instrument gets in", "Instrument points to education. Education points to earnings. Hidden ability points to both education and earnings.", [("Z", "instr.", "ok"), ("X", "school", "ac"), ("Y", "wage", "ac"), ("U", "ability", "och")], [("Z", "X", ""), ("X", "Y", ""), ("U", "X", ""), ("U", "Y", "")],
    cap="Z is the instrument, X education, Y earnings and U hidden ability. Ability reaches earnings by a back route through education. The instrument moves education and has no arrow of its own to earnings or ability.")
cmp("rg8", "s13", 1, "Count the instruments", [("Too few", ["Fewer than the endogenous regressors", "β cannot be found"]), ("Exactly enough", ["Just identified", "One solution", "Validity cannot be tested"]), ("More", ["Overidentified", "2SLS combines them", "Sargan or Hansen J available"])])
cmp("rg9", "s13", 2, "Two columns, two verdicts (m = 2)", [("Condition holds", ["[1 2]", "[3 1]", "determinant −5, rank 2"]), ("Condition fails", ["[1 2]", "[2 4]", "determinant 0, rank 1"])], "Both cases exclude two variables, so the order condition holds in each. Only the rank tells them apart.")

# ---------------------------------------------------------------- sampling
cmp("sampling_t10", "s10s13", 2, "Which design fits?", [("Simple random", ["Units much alike", "Complete list"]), ("Stratified", ["Groups alike inside", "Sample every group", "For precision"]), ("Cluster", ["Groups mixed inside", "Take some groups whole", "For cost"])], "For a long ordered list, take every k-th unit. When sizes are very unequal, select with probability proportional to size.")
stp("sampling_t3", "s1", 1, "Scale the sample up to a known mean", [("What the sample says", "Mean household size 3; mean spending ȳ = 600."), ("What the census says", "The true mean size is 4, so the sample has small households."), ("Correct in proportion", None, "Ȳ_R = 600 × 4/3 = 800")], "The spending figure is invented for illustration. The size figures are the ones above.")
grd("sampling_t5", "s1", 1, "Start at 3, then every fifth household", "Households 1 to 20 in four rows of five. Numbers 3, 8, 13 and 18 are highlighted and form one column.", [[{"t": str(5 * i + j), "tone": "ac"} if j == 3 else str(5 * i + j) for j in range(1, 6)] for i in range(4)],
    cap="The five columns are the five possible samples. The random start picks a column. A pattern repeating every five would fill one column with similar homes.")
add("sampling_t7", "s1", 1, tree("x", "Multiply along the path", "Path tree: district chosen with probability 1/10, then school 1/5, then student 1/20.", [node("district", Fr(1, 10), [node("school", Fr(1, 5), [node("student", Fr(1, 20)), node("other students", Fr(19, 20))]), node("other schools", Fr(4, 5))]), node("other districts", Fr(9, 10))],
    caption="With chances 1/10, 1/5 and 1/20 at the three stages, the student's overall chance is 1/1000, so the design weight is 1000."))
stp("sampling_t8", "s1", 1, "Errors enter at every stage", [("Making the list", "New households missing: undercoverage."), ("Writing the question", "It measures the wrong idea: specification error."), ("Drawing the sample", "Only a part is seen: sampling error."), ("Getting an answer", "A household refuses: nonresponse."), ("Recording the answer", "Income misreported: measurement error."), ("Processing", "A wrong code typed in: processing error.")],
    "Only the third shrinks when the sample grows.")
stp("sampling_t9", "s1", 1, "One pair, worked out", [("Two sampled units", "π₁ = π₂ = 0.5 and π₁₂ = 0.2."), ("The weight", None, "Δ₁₂ = 0.5 × 0.5 − 0.2 = 0.05"), ("The expanded values", "y₁ = 10 and y₂ = 14.", "10/0.5 = 20 and 14/0.5 = 28"), ("The term", None, "(0.05/0.2)(20 − 28)² = 16")], "The square is never negative, so the sign of each term is the sign of Δ.")
assert abs(.05 / .2 * 64 - 16) < 1e-12

# ---------------------------------------------------------------- stochastic processes
P = [[.9, .1], [.6, .4]]
sts("stochastic_t1", "s1", 0, "Only the present state matters", "Two states. Working stays with probability 0.9 and fails with 0.1. Failed is repaired with probability 0.6 and stays failed with 0.4.", [("W", "working", "ok"), ("F", "failed", "bad")], matrix_edges(["W", "F"], P), stochastic=True,
    cap="Example chances for one hour. To predict the next hour you need the circle you are in, not how you got there.")
P = np.array([[.7, .3], [.2, .8]]); assert np.allclose(np.array([.4, .6]) @ P, [.4, .6])
sts("stochastic_t2", "s1", 1, "Flows that balance", "Provider A keeps 0.7 and loses 0.3 to B. Provider B keeps 0.8 and loses 0.2 to A.", [("A", "A: 40%", "ac"), ("B", "B: 60%", "ok")], matrix_edges(["A", "B"], P), stochastic=True, cap="Each week 0.4 × 0.3 = 0.12 of all customers move from A to B, and 0.6 × 0.2 = 0.12 move back. The split stays at 40 and 60.")
P = [[.5, .5, 0], [.25, .5, .25], [0, .5, .5]]; pi = np.array([1, 2, 1]) / 4; assert np.allclose(pi @ np.array(P), pi)
stp("stochastic_t2", "s7", 1, "Two equations and a total", [("The chain", "Rows of P: (1/2, 1/2, 0), (1/4, 1/2, 1/4), (0, 1/2, 1/2)."), ("First column", None, "x = x/2 + y/4, so y = 2x"), ("Third column", None, "z = y/4 + z/2, so y = 2z"), ("Total", None, "x + 2x + x = 1, so π = (1/4, 1/2, 1/4)"), ("Check the unused column", None, "x/2 + y/2 + z/2 = 1/2 = y")])
P = np.array([[.7, .3], [.2, .8]]); d1 = [1.]; d2 = [0.]
for i in range(12): d1.append(d1[-1] * .7 + (1 - d1[-1]) * .2); d2.append(d2[-1] * .7 + (1 - d2[-1]) * .2)
cht("stochastic_t2", "s16", 1, "line", "The start is forgotten", "Probability of state 1 over 12 steps from two opposite starts; both curves approach 0.4.", list(range(13)), [series("started in 1", d1, "main"), series("started in 2", d2, "alt")], xlab="step n", ylab="P(Xₙ = 1)", hline=[{"y": .4, "label": "π₁ = 0.4"}],
    cap="Rows of P: (0.7, 0.3) and (0.2, 0.8). The gap between the curves halves at every step, because 0.7 − 0.2 = 0.5.")
nd = ["0", "1", "2", "3"]; e = [(nd[i], nd[i + 1], "1/2") for i in range(3)] + [(nd[i + 1], nd[i], "1/4") for i in range(3)] + [("0", "0", "1/2"), ("1", "1", "1/4"), ("2", "2", "1/4"), ("3", "3", "3/4")]
pi = np.array([1, 2, 4, 8]) / 15; assert all(abs(pi[i] * .5 - pi[i + 1] * .25) < 1e-12 for i in range(3))
sts("stochastic_t2", "s13", 4, "Balance across each link", "A row of four states. Up moves have probability 1/2 and down moves 1/4.", [(nd[i], "%d: %d/15" % (i, 2 ** i), "ac") for i in range(4)], e, layout="row", stochastic=True, cap="Each circle shows a state and its π. Across the first link: (1/15)(1/2) = (2/15)(1/4). What goes up equals what comes down, at every link.")
ix = list(range(0, 11)); cht("stochastic_t3", "s11", 3, "line", "Many solutions; the smallest is the answer", "Three solutions of the hitting equations for c = 0, 0.5 and 1. The lowest is (2/3) to the power i.", ix, [series("c = 0", [1] * 11, "aux"), series("c = 1/2", [.5 + .5 * (2 / 3) ** i for i in ix], "alt"), series("c = 1 (smallest)", [(2 / 3) ** i for i in ix], "main")],
    xlab="starting state i", ylab="hᵢ", cap="All three satisfy the equations. The hitting probability is the lowest curve.")
cmp("stochastic_t3", "s12", 1, "Can you stop without seeing the future?", [("Stopping time", ["First visit to a state", "One step after it", "The past and present decide"]), ("Not a stopping time", ["One step before the first visit", "The last visit ever", "You would need the future"])], "Ask at each step: do I already know whether to stop now?")
sts("stochastic_t4", "s1", 1, "One closed class, one that leaks", "States 1 and 2 reach each other, and 2 also leads to 3. States 3 and 4 reach each other and never leave.", [("1", None, "och"), ("2", None, "och"), ("3", None, "ok"), ("4", None, "ok")], [("1", "2", ""), ("2", "1", ""), ("2", "3", ""), ("3", "4", ""), ("4", "3", "")],
    key=[("och", "class {1, 2}: not closed"), ("ok", "class {3, 4}: closed")], cap="You can go from 2 to 3 but never back, so 2 and 3 do not communicate.")
cht("stochastic_t4", "s12", 3, "line", "A bounded solution means the walk can escape", "y for the walk with upward probability 2/3 levels off at 1; for the symmetric walk it grows without limit.", ix, [series("up 2/3: 1 − (1/2)ʲ", [1 - .5 ** j for j in ix], "main"), series("up 1/2: j/4", [j / 4 for j in ix], "alt")], xlab="state j", ylab="yⱼ",
    cap="With upward probability 2/3 the solution stays below 1: transient. With 1/2 every non-zero solution is a straight line, so none is bounded: recurrent.")
P = np.array([[0, 1, 0], [.5, 0, .5], [1, 0, 0]]); pi = np.array([2, 2, 1]) / 5; assert np.allclose(pi @ P, pi)
sts("stochastic_t4", "s13", 3, "Rare states take longer to return to", "Three states with stationary probabilities 2/5, 2/5 and 1/5.", [("0", "0: 2/5", "ac"), ("1", "1: 2/5", "ac"), ("2", "2: 1/5", "och")], matrix_edges(["0", "1", "2"], P), stochastic=True, cap="Each circle shows a state and its π. Mean return times are the reciprocals: 5/2, 5/2 and 5.")
nn = ["0", "1", "2", "3", "4"]; sts("stochastic_t6", "s1", 1, "A walk with two ends", "A row of states 0 to 4. The middle states move one step up with probability p or down with probability q. States 0 and 4 keep the walk.", [(z, None, "bad" if z == "0" else "ok" if z == "4" else None) for z in nn],
    [("0", "0", "1"), ("4", "4", "1")] + [(str(i), str(i + 1), "p") for i in (1, 2, 3)] + [(str(i), str(i - 1), "q") for i in (1, 2, 3)], layout="row", key=[("bad", "ruin"), ("ok", "target N = 4")])
from math import comb
u1 = [comb(2 * n, n) / 4 ** n for n in range(1, 201)]; u2_ = [a * a for a in u1]
def u3(n): return comb(2 * n, n) / 6 ** (2 * n) * sum((fac(n) // (fac(j) * fac(k_) * fac(n - j - k_))) ** 2 for j in range(n + 1) for k_ in range(n - j + 1))
u3_ = [u3(n) for n in range(1, 61)]; assert abs(u3_[0] - 1 / 6) < 1e-12 and u2_[0] == .25
c1, c2, c3 = np.cumsum(u1)[:60], np.cumsum(u2_)[:60], np.cumsum(u3_)
cht("stochastic_t6", "s16", 3, "line", "Expected returns: growing, growing slowly, or stopping", "Expected number of returns by step 2n in one, two and three dimensions. One dimension grows fastest, two grows slowly and three levels off.", list(range(1, 61)), [series("one dimension", c1, "main"), series("two", c2, "alt"), series("three", c3, "aux")],
    xlab="n (after 2n steps)", ylab="expected returns so far", cap="By 120 steps: %s, %s and %s. The first two have no limit; the third stops near 0.52, so the walk may never come back." % (f4(c1[-1], 2), f4(c2[-1], 2), f4(c3[-1], 2)))
rh = X(0, .95); cht("stochastic_t7", "s8", 1, "line", "Waiting explodes near full load", "Mean time in system and in queue against utilisation, with service rate 1. Both rise steeply as utilisation nears 1.", rh, [series("in system W", [1 / (1 - a) for a in rh], "main"), series("in queue W_q", [a / (1 - a) for a in rh], "alt")], xlab="utilisation ρ = λ/μ", ylab="mean time (services)",
    cap="With μ = 1: at ρ = 0.5 the mean time in the system is 2; at ρ = 0.9 it is 10. The two curves differ by one service, 1/μ.")
cmp("stochastic_t7", "s16", 3, "Departures: rate λ, not μ", [("Leaves at rate λ = 3", ["Over the long run", "What comes in must go out", "6 in two hours"]), ("Works at rate μ = 5", ["Only while busy", "Busy 3/5 of the time", "5 × 3/5 = 3"])], "The idle time pulls the rate of 5 down to 3.")
add("stochastic_t8", "s1", 0, tree("x", "A family with Z₁ = 2 and Z₂ = 3", "A founder with two children. The first child has three children and the second has none.", [node("child 1", None, [node("grandchild"), node("grandchild"), node("grandchild")]), node("child 2: no children")], root="founder",
    caption="Each person draws a number of children by the same rule, independently. Z₂ = 3 + 0 = 3."))
del V["stochastic_t8"]["s1"]["leaf"]
anf = "One generation makes the next"
add("stochastic_t8", "s2", 1, anatomy("x", anf, "Z next equals K1 plus K2 up to K with index Z n.", [("Zₙ₊₁", "next generation", "ac"), ("=", None, None), ("K₁ + K₂ + …", "independent offspring counts", "ok"), ("+ K with index Zₙ", "one count for each parent", "och")], caption="If Zₙ = 3 and the three parents have 2, 0 and 1 children, then Zₙ₊₁ = 3. If Zₙ = 0 the sum is empty, so the family stays at 0."))
gx = list(range(0, 9)); cht("stochastic_t8", "s4", 2, "line", "Three fates for the mean", "Mean generation size for m = 0.8, 1 and 1.2 over eight generations.", gx, [series("m = 1.2", [1.2 ** i for i in gx], "main"), series("m = 1", [1] * 9, "aux"), series("m = 0.8", [.8 ** i for i in gx], "alt")], xlab="generation n", ylab="E[Zₙ]",
    cap="One founder. After 8 generations the means are %s, 1 and %s. At m = 1 the mean stays at 1, yet extinction is certain unless everyone has exactly one child." % (f4(1.2 ** 8, 2), f4(.8 ** 8, 2)))
sx = X(0, 1); G = lambda z: .1 + .6 * z * z + .3 * z ** 3
cht("stochastic_t8", "s14", 4, "line", "Read the graph of a PGF at its two ends", "G(s) = 0.1 + 0.6 s squared + 0.3 s cubed from 0 to 1, with its tangent at 1 of slope 2.1.", sx, [series("G(s)", [G(z) for z in sx], "main"), series("tangent at 1", [0, 1], "alt", x=[1 - 1 / 2.1, 1])],
    xlab="s", ylab="G(s)", cap="At s = 0 the height is P(X = 0) = 0.1. At s = 1 the height is 1 and the slope is E(X) = 2.1.")
gaps = [2, 1, 3, 1.5]; S = np.cumsum(gaps); rx, ry = [0], [0]
for i, z in enumerate(S): rx += [z, z]; ry += [i, i + 1]
rx.append(9); ry.append(4)
cht("stochastic_t9", "s2", 1, "line", "Gaps become a count", "Step function N(t) for gaps 2, 1, 3 and 1.5: it rises by one at times 2, 3, 6 and 7.5.", None, [series("N(t)", ry, "main", x=rx)], xlab="time t", ylab="renewals so far", cap="Gaps 2, 1, 3 and 1.5 give renewals at 2, 3, 6 and 7.5. So N(5) = 2, because S₂ = 3 ≤ 5 < S₃ = 6.")
stp("stochastic_t9", "s6", 1, "Where the two terms come from", [("Look at the first gap x", "If x > t, nothing has happened by time t."), ("If x ≤ t, count that renewal", "This has probability F(t).", "F(t)"), ("Then start again", "A fresh process runs for the time left.", "m(t − x)"), ("Average over x", None, "m(t) = F(t) + ∫₀ᵗ m(t − x) dF(x)")])

if __name__ == "__main__":
    n = 0
    for stem, D in V.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, NOTE) as L:
            ids = {s["id"]: s for s in L.L["scenes"]}
            for s in L.L["scenes"]:
                if s.get("visuals"): s["visuals"] = [v for v in s["visuals"] if v["id"] != "line-1"]
                if s.get("visuals") == []: del s["visuals"]
            for sid, v in D.items():
                s = ids[sid]; assert v["at"] < len(s.get("body") or s["blocks"]), (stem, sid)
                s["visuals"] = (s.get("visuals") or []) + [v]; n += 1
        sync_visual_scripts(seed, ver)
    print(n, "pictures in", len(V), "lessons")
