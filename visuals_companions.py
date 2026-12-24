#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One picture for each text-heavy scene that had none, across 23 lessons, and the sentences those and seven other lessons said
twice (teach_repeats.txt). Every plotted value and every number in a caption is computed or asserted here. The lesson's main
visuals_<stem>.py keeps its own scenes; this script only names scenes it does not touch.

    python visuals_companions.py
"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
from fractions import Fraction as F
from statistics import NormalDist
from visuals_lib import chart, compare, frame, grid, plotgrid, r, rs, series, write
from teach_lib import apply_file, next_version, sync_visual_scripts

BASE = "7af3354"
NOTE = "pictures added to text-heavy scenes and repeated sentences removed (visuals_companions.py)."
ln, exp, sqrt, pi, cos = math.log, math.exp, math.sqrt, math.pi, math.cos
N = NormalDist()
V = {}


def near(a, b, d):
    assert abs(a - b) <= 0.5 * 10 ** -d + 1e-9, (a, b)


def put(stem, scene, *vis):
    V.setdefault(stem, {})[scene] = list(vis)


def flow(vid, title, alt, nodes, edges, at=None, caption=None):
    v = {"id": vid, "kind": "flow", "title": title, "alt": alt,
         "nodes": [dict(id=i, r=row, c=c, label=lab, kind=k) for i, row, c, lab, k in nodes],
         "edges": [dict([("from", a), ("to", b)] + ([("label", l)] if l else [])) for a, b, l in edges]}
    if at is not None: v["at"] = at
    if caption: v["caption"] = caption
    return v


# ---------- t10 s16: height, distance and slope on one log-likelihood ----------
n, k, p0 = 100, 60, .5
ph = k / n
ll = lambda p: k * ln(p) + (n - k) * ln(1 - p)
U = k / p0 - (n - k) / (1 - p0)
R, W, LR = U ** 2 / (n / (p0 * (1 - p0))), n * (ph - p0) ** 2 / (ph * (1 - ph)), 2 * (ll(ph) - ll(p0))
near(U, 40, 6); near(R, 4, 6); near(W, 4.17, 2); near(LR, 4.03, 2)
xs = grid(.44, .72, 56)
put("t10", "s16", chart(
    "three", "line", "Three ways to measure how far θ₀ is from the peak: 60 successes in 100 trials, H₀: p = 0.5",
    "Binomial log-likelihood relative to its peak, for 60 successes in 100 trials. It peaks at 0.6 and is 2.01 lower at 0.5, where its tangent has slope 40.",
    None, [series("log-likelihood minus its peak", rs([ll(p) - ll(ph) for p in xs], 4), x=xs),
           series("tangent at p₀ (slope 40)", rs([ll(p0) - ll(ph) + U * (p - p0) for p in (.46, .54)], 4), "aux", x=[.46, .54])],
    at=0, xlab="p", ylab="log-likelihood minus peak", ymin=-6, ymax=1,
    marks=[{"x": .5, "label": "p₀ = 0.5"}, {"x": .6, "label": "MLE 0.6", "style": "alt"}],
    caption="The drop in height is 2.01, and doubling it gives the likelihood ratio statistic 4.03. The gap of 0.1 along the axis gives Wald 4.17. The slope of 40 at p₀ gives the score statistic 4.00."))

# ---------- t11 s1: evidence walking between two boundaries ----------
up, step, lo = 2.3072, .44671, -1.7971
allbad = [i * (1 - step) for i in range(7)]
assert allbad[4] < up < allbad[5]
mix = [0]
for d in (1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0):
    mix.append(mix[-1] + d - step)
stop = next(i for i, m in enumerate(mix) if m <= lo); mix = mix[:stop + 1]
put("t11", "s1", chart(
    "walk", "line", "Evidence after each item, until it leaves the corridor",
    "Two paths of accumulated evidence between an upper limit of 2.31 and a lower limit of minus 1.80. All-defective items cross the upper limit at item 5; a mixed run crosses the lower limit at item %d." % stop,
    None, [series("every item defective", rs(allbad[:6], 4), x=list(range(6))),
           series("mostly good items", rs(mix, 4), "alt", x=list(range(stop + 1)))],
    at=2, xlab="items tested", ylab="evidence", ymin=-2.5, ymax=3.2,
    hline=[{"y": up, "label": "conclude H₁"}, {"y": lo, "label": "conclude H₀"}],
    caption="A defective item moves the path up and a good one moves it down. With this lesson's limits, five defectives in a row end the test at item 5, and the mostly good run ends it at item %d. The data choose the sample size." % stop))

# ---------- t13 s16: which interval ----------
put("t13", "s16", flow(
    "which", "Which interval for two means?",
    "Decision diagram: linked samples use the paired t interval; independent samples use z when the variances are known, pooled t when they are unknown but equal, and Welch t otherwise.",
    [("a", 0, 1, "Are the two samples linked?", "decision"), ("p", 1, 0, "Paired t on the differences, n − 1 df", "end"),
     ("b", 1, 2, "Are both variances known?", "decision"), ("z", 2, 1, "z interval", "end"),
     ("c", 2, 3, "Can equal variances be assumed?", "decision"), ("q", 3, 2, "Pooled t, nx + ny − 2 df", "end"),
     ("w", 3, 4, "Welch t, df from the formula", "end")],
    [("a", "p", "yes"), ("a", "b", "no"), ("b", "z", "yes"), ("b", "c", "no"), ("c", "q", "yes"), ("c", "w", "no")],
    at=0, caption="Ask about the design first and the variances second. The example below follows all four endings."))

# ---------- t5 s1: match the sample mean to the model's mean ----------
put("t5", "s1", chart(
    "match", "line", "Matching one moment for U(0, θ)",
    "The model mean θ/2 as a rising line. A sample mean of 3 meets it at θ = 6.",
    list(range(0, 11)), [series("mean the model predicts, θ/2", [t / 2 for t in range(11)])],
    at=0, xlab="θ", ylab="mean", ymin=0, ymax=5, hline=[{"y": 3, "label": "sample mean 3"}], marks=[{"x": 6, "label": "estimate 6", "style": "alt"}],
    caption="Take a sample from U(0, θ) with mean 3. The model's mean is θ/2. The two agree at θ = 6, and that is the moment estimate."))

# ---------- t7 s14: the prior still matters; the Bayes factor spreads its bets ----------
B = exp(1.2); near(B, 3.320, 3)
post = lambda p: B * p / (B * p + 1 - p)
near(post(.5), .769, 3); near(post(.2), .454, 3)
xs = grid(0, 1, 50)
m0 = [F(math.comb(10, i), 1024) for i in range(11)]
near(float(F(1, 11) / m0[7]), .776, 3); near(float(m0[7]), .117, 3); near(1 / 11, .091, 3)
put("t7", "s14", chart(
    "prior", "line", "The same data, B₁₀ = 3.32, read with every prior",
    "Posterior probability of H₁ against its prior probability when the Bayes factor is 3.32. A prior of 0.5 becomes 0.769 and a prior of 0.2 becomes 0.454.",
    xs, [series("posterior P(H₁ | x)", rs([post(p) for p in xs], 4)), series("no data: posterior = prior", xs, "aux")],
    at=2, xlab="prior P(H₁)", ylab="posterior P(H₁ | x)", ymin=0, ymax=1, hline=[{"y": .5, "label": "even odds"}],
    marks=[{"x": .2, "label": "0.2 to 0.454"}, {"x": .5, "label": "0.5 to 0.769", "style": "alt"}],
    caption="The data lift every prior above the dotted line. Only a starting value high enough ends above one half, so 0.5 and 0.2 lead to different decisions."),
    chart("spread", "bar", "What each hypothesis predicted for 10 trials",
          "Bar chart of the probability of 0 to 10 successes under p = 1/2 and under a uniform prior. At 7 successes the bars are 0.117 and 0.091.",
          list(range(11)), [series("H₀: p = ½", rs([float(m) for m in m0], 4)), series("H₁: uniform prior on p", [r(1 / 11, 4)] * 11, "alt")],
          at=4, xlab="successes", ylab="probability", ymin=0, marks=[{"x": 7, "label": "seen: 7"}],
          caption="H₁ gives every count 0.091. H₀ concentrates on the middle and gives 7 successes 0.117. The ratio at 7 is the Bayes factor, 0.776."))

# ---------- t8 s1: crossing risks ----------
xs = grid(0, 1, 50)
risk = lambda p: .01 + .08 * p * (1 - p)
near(risk(.5), .03, 9); near(risk(0), .01, 9)
c = (1 - sqrt(.5)) / 2; near(risk(c), .02, 9); near(c, .15, 2)
put("t8", "s1", chart(
    "cross", "line", "The two rules in this example: which is better depends on θ",
    "Two risk curves over a parameter from 0 to 1: one flat at 0.02, one rising from 0.01 at the ends to 0.03 in the middle. They cross at 0.15 and 0.85.",
    xs, [series("rule A: 0.02 everywhere", [.02] * 51), series("rule B: 0.01 at the ends, 0.03 in the middle", rs([risk(p) for p in xs], 5), "alt")],
    at=1, xlab="θ", ylab="risk", ymin=0, ymax=.04, marks=[{"x": r(c, 4), "label": "cross"}, {"x": r(1 - c, 4), "label": "cross"}],
    caption="Rule B is better outside the two crossings and worse between them. Its worst case is 0.03 against 0.02, so the minimax choice of the two is rule A. Neither makes the other inadmissible."))

# ---------- t9 s1: the trade-off between the errors ----------
beta = lambda a, d: N.cdf(N.inv_cdf(1 - a) - d)
al = [.001, .0025, .005] + [r(i / 100, 2) for i in range(1, 31)]
near(beta(.05, 2.5), .196, 3); near(beta(.01, 2.5), .431, 3)
put("t9", "s1", chart(
    "trade", "line", "Lower one error and the other rises",
    "Type II error against type I error for a one-sided normal test with the alternative 2.5 standard errors away. At α = 0.05 it is 0.196 and at α = 0.01 it is 0.431.",
    al, [series("best test, one sample size", rs([beta(a, 2.5) for a in al], 4)), series("twice the sample size", rs([beta(a, 2.5 * sqrt(2)) for a in al], 4), "alt")],
    at=1, xlab="α", ylab="β", ymin=0, ymax=.8, marks=[{"x": .05, "label": "α = 0.05"}],
    caption="A one-sided normal test, with the alternative 2.5 standard errors from the null. Moving the cut-off slides along one curve: α from 0.05 to 0.01 takes β from 0.196 to 0.431. Only more data moves the curve itself down."))

# ---------- design_t2 s14: gaps against the CD ----------
sed = sqrt(2 * (5 / 36) / 4); cd = 2.447 * sed; near(sed, .2635, 4); near(cd, .645, 3)
put("design_t2", "s14", chart(
    "gaps", "bar", "Three gaps against one critical difference",
    "Bar chart of the gaps between treatment means: B minus A 2.5, C minus A 1.25, B minus C 1.25. A line marks the critical difference 0.645, below all three.",
    [1, 2, 3], [series("gap between means", [2.5, 1.25, 1.25])], xlabels=["B − A", "C − A", "B − C"], at=3, ylab="gap", ymin=0, ymax=3,
    hline=[{"y": .645, "label": "CD = 0.645"}],
    caption="A pair differs when its bar passes the line. All three do."))

# ---------- ma2 s15: a rank-one matrix ----------
u, v = (1, 2, 1), (1, 1, 2)
M = [[a * b for b in v] for a in u]
assert M == [[1, 1, 2], [2, 2, 4], [1, 1, 2]] and sum(M[i][i] for i in range(3)) == 5
assert [sum(M[i][j] * u[j] for j in range(3)) for i in range(3)] == [5 * a for a in u]
put("ma2", "s15", plotgrid(
    "outer", "uv′ is a multiplication table: u down the side, v along the top",
    "A 3 by 3 grid with rows 1 1 2, 2 2 4 and 1 1 2, each entry the product of its row label and column label. The diagonal 1, 2, 2 is highlighted.",
    [[{"t": str(M[i][j]), "tone": "ac"} if i == j else str(M[i][j]) for j in range(3)] for i in range(3)], at=0,
    rowh=["u₁ = 1", "u₂ = 2", "u₃ = 1"], colh=["v₁ = 1", "v₂ = 1", "v₃ = 2"],
    caption="Each column is u times its heading, so there is only one direction and the rank is 1. The highlighted diagonal adds to 5, which is the trace, u′v and the one non-zero eigenvalue."))

# ---------- pr13 s1 and s16 ----------
def fr(x, m):
    b = math.gamma(.5) * math.gamma((m - 2) / 2) / math.gamma((m - 1) / 2)
    return (1 - x * x) ** ((m - 4) / 2) / b
xs = grid(-.98, .98, 98)
near(fr(.3, 4), .5, 9)
FR = {3: "Only three pairs: values near −1 and 1 are the most likely.", 4: "Four pairs: every value from −1 to 1 is equally likely.",
      6: "Six pairs: a low arch, still wide.", 10: "Ten pairs: the middle starts to dominate.", 30: "Thirty pairs: a bell around 0, and large values become rare."}
put("pr13", "s1", chart(
    "null", "line", "How r scatters when there is no association at all",
    "Density of the sample correlation when the true correlation is zero, for 3, 4, 6, 10 and 30 pairs: U-shaped, flat, then an increasingly narrow bell around zero.",
    xs, [series("density of r", rs([fr(x, 3) for x in xs], 4))], at=1, xlab="r", ylab="density", ymin=0, ymax=2.5,
    frames=[frame("n = %d" % m, [rs([fr(x, m) for x in xs], 4)], FR[m]) for m in FR],
    caption="Normal data with true correlation 0. The same r = 0.9 is ordinary at n = 3 and very rare at n = 30."))
ang = lambda q: math.degrees(math.atan((1 - q * q) / q * 6 / 13))
near(ang(.6), 26.2, 1)
xs, ys = grid(-2, 2, 12), grid(-3, 3, 12)
put("pr13", "s16", chart(
    "scissors", "line", "The two regression lines close like scissors as r grows",
    "Two regression lines through the point of means, with standard deviations 2 and 3. At r = 0.2 they are %.1f degrees apart, at 0.6 they are 26.2 degrees apart, and at r = 1 they coincide." % ang(.2),
    None, [series("y on x, slope 1.5r", rs([.3 * x for x in xs], 4), x=xs), series("x on y, slope 1.5/r", ys, "alt", x=rs([y * .2 / 1.5 for y in ys], 4))],
    at=3, xlab="x − mean", ylab="y − mean", xmin=-3, xmax=3, ymin=-3, ymax=3, equal=True,
    frames=[frame("r = %s" % q, [rs([1.5 * q * x for x in xs], 4), ys],
                  "The lines coincide." if q == 1 else "The angle between them is %.1f°." % ang(q), xs=[xs, rs([y * q / 1.5 for y in ys], 4)]) for q in (.2, .4, .6, .8, 1)],
    caption="σx = 2 and σy = 3, as in the example below. Weak correlation holds the lines wide apart. At r = 1 there is one line."))

# ---------- pr6 s15, pr8 s15 ----------
put("pr6", "s15", chart(
    "stairs", "line", "F for P(X = 0, 1, 2) = 0.2, 0.5, 0.3",
    "A step distribution function: 0 before 0, then 0.2, 0.7 and 1, jumping at 0, 1 and 2 by 0.2, 0.5 and 0.3. Points mark the upper value at each jump.",
    None, [series("F(x)", [0, 0, .2, .2, .7, .7, 1, 1], x=[-1, 0, 0, 1, 1, 2, 2, 3]), series("value taken at the jump", [.2, .7, 1], "alt", x=[0, 1, 2], dots=True)],
    at=4, xlab="x", ylab="F(x)", ymin=0, ymax=1.1,
    caption="Each rise is the probability of that point. F(2) − F(0) = 0.8 climbs the steps at 1 and 2 and leaves out the step at 0, which is why it equals P(0 < X ≤ 2)."))
ns = list(range(1, 13))
near(.7 ** 12, .014, 3)
put("pr8", "s15", chart(
    "limits", "line", "Two monotone sequences of events, for a coin with P(head) = 0.7",
    "Probability that the first n tosses are all heads, falling to 0.014 at n = 12, and that a head has appeared by toss n, rising to almost 1.",
    ns, [series("all heads so far, 0.7ⁿ", rs([.7 ** i for i in ns], 5)), series("a head by toss n, 1 − 0.3ⁿ", rs([1 - .3 ** i for i in ns], 5), "alt")],
    at=4, xlab="n", ylab="probability", ymin=0, ymax=1.05,
    caption="The falling curve goes to 0, the probability that every toss is a head. The rising curve goes to 1, the probability that a head ever appears."))

# ---------- stochastic ----------
vs = lambda m, s, j: s * m ** (j - 1) * sum(m ** i for i in range(j))
near(vs(1.2, .48, 3), 2.515968, 6); near(vs(1, .5, 10), 5, 9)
ns = list(range(1, 7))
put("stochastic_t8", "s16", chart(
    "spread", "line", "Var(Zₙ): a straight line when m = 1, a runaway curve when m > 1",
    "Variance of the generation size for six generations. With mean 1 it rises in a straight line to 3; with mean 1.2 it rises faster and faster to %.2f." % vs(1.2, .48, 6),
    ns, [series("critical, m = 1", rs([vs(1, .5, i) for i in ns], 5)), series("supercritical, m = 1.2", rs([vs(1.2, .48, i) for i in ns], 5), "alt")],
    at=5, xlab="generation n", ylab="Var(Zₙ)", ymin=0,
    caption="One founder, with the two offspring laws of the examples above. The first-generation variances are nearly equal, 0.5 and 0.48. By generation 6 they are 3 and %.2f." % vs(1.2, .48, 6)))
ns = list(range(1, 21)); P, prod = F(1), []
for i in range(20):
    P *= 1 - F(1, (i + 2) ** 2); assert P == F(i + 3, 2 * (i + 2)); prod.append(float(P))
put("stochastic_t2", "s17", chart(
    "survive", "line", "Chance that a run from 0 is still going after n steps",
    "The product of the first n success probabilities, falling from 0.75 towards its limit 0.5 without reaching it.",
    ns, [series("p₀p₁⋯pₙ₋₁", rs(prod, 5))], at=2, xlab="n", ylab="probability", ymin=0, ymax=1, hline=[{"y": .5, "label": "limit 1/2"}],
    caption="The curve levels off at 1/2, not at 0. Half of all runs never return to 0, so the chain is transient, and the mass that leaves state 0 does not all come back."))

# ---------- ts1 ----------
def det(k, rho):
    a, b = 1.0, 1.0                                  # D_k = D_{k-1} − ρ²D_{k-2}
    for _ in range(k - 1): a, b = b, b - rho * rho * a
    return b
ds = [det(k, .6) for k in range(1, 6)]
for g, t in zip(ds, (1, .64, .28, .0496, -.0512)): near(g, t, 4)
put("ts1", "s16", chart(
    "dets", "bar", "ρ₁ = 0.6 and nothing else: the determinant fails at order 5",
    "Bar chart of the determinants of orders 1 to 5: 1, 0.64, 0.28, 0.0496 and minus 0.0512. Only the last is below zero.",
    [1, 2, 3, 4, 5], [series("determinant", rs(ds, 4))], at=3, xlab="order of the matrix", ylab="determinant", ymin=-.2, ymax=1.05,
    caption="Orders 1 to 4 pass. Order 5 dips below zero, and one failure is enough to reject the sequence."))
put("ts1", "s17", compare(
    "roots", "yₜ = φyₜ₋₁ + εₜ: where the root 1/φ lies decides everything",
    "Three columns for an AR(1): root outside the circle, on it, and inside it, with whether a stationary solution exists and which shocks it uses.",
    [("Outside: φ = 0.5, root 2", "ok", ["A stationary solution exists", "It uses present and past shocks", "Causal"]),
     ("On the circle: φ = 1, root 1", "bad", ["No stationary solution", "The random walk", "No rewriting helps"]),
     ("Inside: φ = 2, root 0.5", "och", ["A stationary solution exists", "It uses future shocks", "Not causal"])],
    at=1, caption="The circle itself is the only place where stationarity is impossible. Inside it, what is lost is causality."))

# ---------- ts2 ----------
pac = [-.5 ** i * .75 / (1 - .5 ** (2 * (i + 1))) for i in range(1, 9)]
near(pac[0], -.4, 9); near(pac[1], -.1905, 4)
put("ts2", "s7", chart(
    "mapacf", "bar", "PACF of an MA(1) with θ = 0.5: it shrinks but never stops",
    "Bar chart of the partial autocorrelations of an MA(1) at lags 1 to 8, all negative, from minus 0.4 at lag 1 and minus 0.19 at lag 2 towards zero.",
    list(range(1, 9)), [series("PACF", rs(pac, 5))], at=2, xlab="lag", ylab="PACF", ymin=-.5, ymax=.1,
    caption="Each bar is about half the one before. None is zero, while the ACF of the same model is zero after lag 1."))
rh = [.18, -.15, .14, .12, -.11]
near(100 * sum(x * x for x in rh), 10.10, 2)
put("ts2", "s16", chart(
    "joint", "bar", "Five small autocorrelations: each inside the band, jointly too large",
    "Bar chart of sample autocorrelations 0.18, minus 0.15, 0.14, 0.12 and minus 0.11 at lags 1 to 5, all inside limits of plus and minus 0.196.",
    [1, 2, 3, 4, 5], [series("rₕ", rh)], at=5, xlab="lag", ylab="r", ymin=-.25, ymax=.25,
    hline=[{"y": .196, "label": "+1.96/√n"}, {"y": -.196, "label": "−1.96/√n"}],
    caption="No single bar leaves the band. Q adds up all five squares, so it can still notice that every one of them is fairly large."))
rho1 = .8 / 1.64; near(1 + 2 * rho1 ** 2, 1.4759, 4)
half = lambda w: 1.96 * sqrt(w / 200)
near(half(1 + 2 * rho1 ** 2), .1684, 4); near(half(1), .1386, 4)
bw = [half(1 - 3 * rho1 ** 2 + 4 * rho1 ** 4)] + [half(1 + 2 * rho1 ** 2)] * 5
put("ts2", "s17", chart(
    "bands", "line", "95%% half-width for rᵢ when the series is this MA(1), n = 200" .replace("%%", "%"),
    "Half-width of the 95 percent band by lag. For the MA(1) it is %.3f at lag 1 and 0.168 from lag 2 on; for white noise it is 0.139 at every lag." % bw[0],
    [1, 2, 3, 4, 5, 6], [series("this MA(1)", rs(bw, 5)), series("white noise", [r(half(1), 5)] * 6, "aux")],
    at=3, xlab="lag", ylab="half-width", ymin=0, ymax=.22, hline=[{"y": .15, "label": "r₃ = 0.15"}],
    caption="At lag 3 the value 0.15 sits between the two lines: significant by the white-noise band, not significant by the correct one."))

# ---------- ts3 s18: why the ln r term is there ----------
S = lambda f: (1 - f * f) + (2 - f) ** 2 + (1.5 - 2 * f) ** 2
near(S(.5), 3.25, 9)
el = lambda f: ln(S(f) / 3) - ln(1 - f * f) / 3
near(el(.5), .1759, 4)
fs = [i / 10000 for i in range(9990)]
best = min(fs, key=el); assert all(S(a) > S(a + .01) for a in (.5, .7, .9, .98))
xs = grid(0, .96, 48)
put("ts3", "s18", chart(
    "criteria", "line", "Two criteria for φ on y = 1, 2, 1.5",
    "Two curves of φ from 0 to 0.96. The reduced likelihood has a lowest point at %.2f. The log of S over 3 keeps falling all the way." % best,
    xs, [series("reduced likelihood ℓ(φ)", rs([el(x) for x in xs], 5)), series("least squares part, ln(S/3)", rs([ln(S(x) / 3) for x in xs], 5), "alt")],
    at=2, xlab="φ", ylab="criterion", marks=[{"x": r(best, 3), "label": "smallest ℓ"}],
    caption="The likelihood criterion is smallest at φ = %.2f. Least squares keeps falling to the edge, φ = 1. The ln r term grows without bound near 1, which keeps the likelihood estimate inside the stationary region." % best))

# ---------- ts5 ----------
assert abs(.6 + .4 - 1) < 1e-12 and .4 + .3 < 1
put("ts5", "s6", chart(
    "triangle", "line", "One triangle, two conditions: the ARMA(2, 2) example",
    "The triangle with corners (−2, −1), (2, −1) and (0, 1). The AR pair (0.4, 0.3) is inside it; the MA pair (0.6, 0.4) is exactly on its right edge.",
    None, [series("allowed region", [-1, -1, 1, -1], "aux", x=[-2, 2, 0, -2], fill=True), series("AR pair (0.4, 0.3)", [.3], x=[.4], dots=True),
           series("MA pair (0.6, 0.4)", [.4], "alt", x=[.6], dots=True)],
    at=3, xlab="first coefficient", ylab="second coefficient", xmin=-2.2, xmax=2.2, ymin=-1.2, ymax=1.2,
    caption="Inside the triangle passes. The AR pair is inside, so the process is stationary. The MA pair is on the edge, so it is not invertible."))
th, Th = .4, .6
r1, r12 = -th / (1 + th * th), -Th / (1 + Th * Th); near(r1, -.3448, 4); near(r12, -.4412, 4); near(r1 * r12, .1521, 4)
ac = {1: r1, 11: r1 * r12, 12: r12, 13: r1 * r12}
put("ts5", "s15", chart(
    "airline", "bar", "ACF of the differenced series, θ = 0.4 and Θ = 0.6",
    "Bar chart of autocorrelations at lags 1 to 14. Only four are non-zero: minus 0.345 at lag 1, 0.152 at lags 11 and 13, and minus 0.441 at lag 12.",
    list(range(1, 15)), [series("ρ", [r(ac.get(i, 0), 4) for i in range(1, 15)])], at=4, xlab="lag", ylab="ρ", ymin=-.5, ymax=.3,
    caption="One bar at lag 1, one at the season, and a small matching pair on either side of the season. That pair is the signature of the product."))
sg = {1: 1.5, 2: 1.2, 3: 1.19}
fit = {p: 100 * ln(s) for p, s in sg.items()}; aic = {p: fit[p] + 2 * p for p in sg}
for p, t in ((1, 42.55), (2, 22.23), (3, 23.40)): near(aic[p], t, 2)
put("ts5", "s16", chart(
    "aic", "line", "Fit alone against fit plus penalty, T = 100",
    "For AR orders 1, 2 and 3 the fit term is 40.55, 18.23 and 17.40, always falling. AIC is 42.55, 22.23 and 23.40, lowest at order 2.",
    [1, 2, 3], [series("AIC", rs(aic.values(), 2)), series("fit term alone", rs(fit.values(), 2), "aux")], at=3, xlab="AR order p", ylab="value", ymin=0,
    marks=[{"x": 2, "label": "AIC chooses 2"}], caption="The fit term never rises when a parameter is added. The penalty turns the curve up again after p = 2."))

# ---------- ts7 ----------
w0 = pi / 3
put("ts7", "s16", chart(
    "jumps", "line", "F for a pure sinusoid of frequency ω₀: flat, with two jumps",
    "The spectral distribution function of a random-phase cosine drawn with frequency π/3. It is 0, jumps to 0.25 at minus 1.047, and jumps to 0.5 at 1.047.",
    None, [series("F(ω)", [0, 0, .25, .25, .5, .5], x=rs([-pi, -w0, -w0, w0, w0, pi], 5))], at=2, xlab="ω", ylab="F", ymin=0, ymax=.6,
    marks=[{"x": r(-w0, 4), "label": "−ω₀"}, {"x": r(w0, 4), "label": "ω₀"}],
    caption="Drawn for ω₀ = π/3. All the variance sits on two frequencies, a quarter on each. The total rise is ½ = γ₀. A series with a spectral density has a smooth climb instead."))
gain = lambda w: (1 + 2 * cos(w)) ** 2 / 9
near(gain(0), 1, 9); near(gain(2 * pi / 3), 0, 9); near(gain(pi), 1 / 9, 9)
xs = rs([pi * i / 60 for i in range(61)], 5)
put("ts7", "s17", chart(
    "gain", "line", "What a three-term average does to each frequency",
    "Squared gain of the three-term moving average from frequency 0 to π: 1 at frequency 0, 0 at 2π/3, and 0.111 at π.",
    xs, [series("squared gain", rs([gain(x) for x in xs], 5))], at=1, xlab="ω", ylab="squared gain", ymin=0, ymax=1.05, marks=[{"x": r(2 * pi / 3, 4), "label": "period 3 removed"}],
    caption="Slow movements pass, a cycle of period 3 is wiped out, and the fastest ones partly come back. A cleaner filter would stay at zero after the dip."))

# ---------- ts8 ----------
mu, sd = 200 / 3, sqrt((16 * 102 - 29) / 90); near(sd, 4.220, 3)
near(mu - 1.96 * sd, 58.39, 2); near(mu + 1.96 * sd, 74.94, 2); near((52 - mu) / sd, -3.48, 2)
xs = grid(48, 85, 74)
put("ts8", "s16", chart(
    "tp", "line", "Turning points expected in 102 random values",
    "Normal curve centred at 66.7 with standard deviation 4.22. The acceptance range runs from 58.39 to 74.94, and the observed count 52 lies far to the left.",
    xs, [series("approximate distribution of P", rs([NormalDist(mu, sd).pdf(x) for x in xs], 5))], at=2, xlab="number of turning points", ylab="density", ymin=0,
    shade={"from": 58.39, "to": 74.94, "series": 0, "label": "accept"}, marks=[{"x": 52, "label": "seen: 52", "style": "alt"}],
    caption="A count of 52 is 3.48 standard deviations below the mean. The series turns too rarely, so it moves in runs."))
q5 = [F(x, 35) for x in (-3, 12, 17, 12, -3)]
assert sum(q5) == 1 and all(sum(w * j ** d for w, j in zip(q5, range(-2, 3))) == 0 for d in (1, 2, 3))
put("ts8", "s17", chart(
    "weights", "bar", "Five-point weights: simple average against the quadratic filter",
    "Bar chart of weights at positions −2 to 2. The simple average gives 0.2 to each. The quadratic filter gives −0.086, 0.343, 0.486, 0.343 and −0.086.",
    [-2, -1, 0, 1, 2], [series("simple average", [.2] * 5), series("quadratic fit", rs([float(x) for x in q5], 4), "alt")],
    at=1, xlab="position around t", ylab="weight", ymin=-.15, ymax=.55,
    caption="The quadratic filter leans on the centre and gives the two ends a small negative weight. That cancels the pull of the curvature, which the simple average cannot do."))

# ---------- ts9, ts11 ----------
rat = lambda f: sqrt((1 + f) / (1 - f)); near(rat(.8), 3, 9)
xs = grid(-.8, .9, 34)
put("ts9", "s7", chart(
    "se", "line", "How many times too small the usual standard error is",
    "Ratio of the true standard error of an AR(1) sample mean to the usual one, against φ. It is 1 at φ = 0, 3 at 0.8, and below 1 for negative φ.",
    xs, [series("true standard error ÷ usual one", rs([rat(x) for x in xs], 4))], at=0, xlab="φ", ylab="ratio", ymin=0, ymax=4.6,
    hline=[{"y": 1, "label": "correct"}], marks=[{"x": .8, "label": "φ = 0.8: 3"}],
    caption="For an AR(1) and large n. Positive autocorrelation makes the usual interval too short. Negative autocorrelation makes it too long."))
near(1 / 1.36, .7353, 4)
put("ts11", "s16", chart(
    "mse", "bar", "AR(1) with φ = 0.6: error of three predictions",
    "Bar chart of mean squared errors: filling a gap from both neighbours 0.735, one step ahead 1, two steps ahead 1.36. The process variance is 1.5625.",
    [1, 2, 3], [series("mean squared error", [.7353, 1, 1.36])], xlabels=["gap filled", "1 step", "2 steps"], at=5, ylab="MSE", ymin=0, ymax=1.8,
    hline=[{"y": 1.5625, "label": "no data: 1.5625"}],
    caption="A neighbour on each side beats any forecast. Looking further ahead costs more, up to the process variance, which is the error with no data at all."))
near(1 / (1 - .36), 1.5625, 9)
rr = [1.25]
for _ in range(5): rr.append(1.25 - .25 / rr[-1])
for g, t in zip(rr, (1.25, 1.05, 1.0119, 1.0029)): near(g, t, 4)
put("ts11", "s17", chart(
    "vn", "line", "MA(1) with coefficient of size 0.5: the prediction error settles at σ²",
    "One-step mean squared error after 0 to 5 observations: 1.25, 1.05, 1.0119, 1.0029, then closer still to 1.",
    list(range(6)), [series("vₙ", rs(rr, 5))], at=3, xlab="observations used", ylab="vₙ", ymin=.9, ymax=1.3, hline=[{"y": 1, "label": "σ² = 1"}],
    caption="The first observation removes most of what can be removed. After three, the predictor is within 0.3% of the best possible."))

# ---------- t14 s7 ----------
put("t14", "s7", flow(
    "repair", "An expected count is below 5: what now?",
    "Decision diagram: with all expected counts at least 5 use the chi-square test; otherwise merge adjacent categories if that keeps the question intact, and use an exact test if not.",
    [("a", 0, 1, "Is every EXPECTED count at least 5?", "decision"), ("ok", 1, 0, "Chi-square test as planned", "end"),
     ("b", 1, 2, "Can neighbouring categories merge sensibly?", "decision"), ("m", 2, 1, "Merge, then recount k and the df", "step"),
     ("x", 2, 3, "Use an exact test", "end")],
    [("a", "ok", "yes"), ("a", "b", "no"), ("b", "m", "yes"), ("b", "x", "no")],
    at=2, caption="Look at expected counts, never observed ones. After a merge, check the new expected counts against 5 again."))

if __name__ == "__main__":
    apply_file("teach_repeats.txt", BASE, NOTE)
    for stem, vis in V.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        write(seed, vis, ver, NOTE); sync_visual_scripts(seed, ver)
