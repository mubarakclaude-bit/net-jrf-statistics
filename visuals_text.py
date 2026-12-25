#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A drawing for each Statistics scene that ran past 180 words with nothing drawn, and line breaks in passages that packed
four or more relations into one paragraph. Every number is computed here or asserted against the lesson's own text."""
import sys
from math import comb, cos, e, exp, factorial, log, pi, sqrt
sys.path.insert(0, "tools")
from visuals_lib import chart, compare, frame, series, states, steps
from teach_lib import lesson, next_version, sync_visual_scripts

BASE = "6dc359e"
V = {}
def near(a, b, d=2): assert abs(a - b) <= .5 * 10**-d + 1e-9, (a, b)
def put(stem, scene, v): V.setdefault(stem, []).append((scene, v))
T = {}
def table(stem, scene, first, caption, head, rows):
    """Worded cells go in the scene's own table; a grid visual is for short symbols (12 characters a cell)."""
    assert all(len(r) == len(head) + 1 for r in rows); T[stem] = (scene, {"caption": caption, "head": [first] + head, "rows": rows})

put("10a1", "s1", steps("look-1", "From a shop counter to the headline: who does what", "Six steps from choosing the basket to reviewing the method, with the body responsible for each.",
    [("Decide what a household buys", "The price statistics side of the NSO sets the basket and its weights.", None), ("Collect the prices", "The field arm visits named shops in named towns.", None),
     ("Check the returns", "Odd or missing prices are queried before they are used.", None), ("Compile the index", "The price statistics side of the NSO compares prices with the reference year.", None),
     ("Publish on the fixed date", "The NSO releases it. The ministry above it is MoSPI.", None), ("Review the method", "The National Statistical Commission advises on standards. It does not compile.", None)],
    at=2, caption="An exam question usually names one of these steps and asks for the body."))
put("10a2", "s1", compare("look-1", "One question, three answers", "Three columns: the answers of the 1930s, 1949 and 2001 to the question who guards official numbers.",
    [("1930s: Bowley and Robertson", None, ["One central agency", "Statisticians in the provinces"]), ("1949: National Income Committee", None, ["The national accounts", "Chaired by Mahalanobis"]), ("2001: Rangarajan Commission", "ok", ["A permanent commission", "Independence set in law"])],
    at=2, caption="The request moves from having statistics at all to keeping them independent."))
mu, be, ga, c = 10, (2, -2), (1, -1), 3
A = [[mu + b + g for g in ga] for b in be]; B = [[(mu + c) + (b - c) + g for g in ga] for b in be]; assert A == B == [[13, 11], [9, 7]] and sum(be) == sum(ga) == 0
put("design_t1", "s15", compare("look-1", "Two sets of effects, the same four means", "Two columns of parameter values. Both give the fitted means 13, 11, 9 and 7. Only the first has row effects that sum to zero.",
    [("Sum-to-zero", "ok", ["μ = 10", "β₁ = 2, β₂ = −2", "γ₁ = 1, γ₂ = −1", "Means: 13, 11 / 9, 7"]), ("Shifted by c = 3", "bad", ["μ = 13", "β₁ = −1, β₂ = −5", "γ₁ = 1, γ₂ = −1", "Means: 13, 11 / 9, 7"])],
    at=1, caption="The data cannot tell the two apart. The contrast β₁ − β₂ is 4 in both, and the constraint Σβᵢ = 0 picks the first."))
assert 2 - -2 == -1 - -5 == 4
table("ma1", "s10", "matrix", "In every row rank plus nullity is the number of columns: 4, 8, 8 and 2.",
    ["rank", "nullity", "what it tells you"],
    [["Intercept and 3 dummies", "3", "1", "One free constant: the four coefficients are not unique"], ["H, n = 8, k = 3", "3", "5", "Model degrees of freedom: 3"], ["I − H, same fit", "5", "3", "Residual degrees of freedom: 5"], ["2 × 2 Σ with ρ = 1", "1", "1", "All the data lie on one line"]])
import numpy as np
D = np.array([[1, 1, 0, 0], [1, 1, 0, 0], [1, 0, 1, 0], [1, 0, 1, 0], [1, 0, 0, 1], [1, 0, 0, 1]]); assert np.linalg.matrix_rank(D) == 3 and np.linalg.matrix_rank(np.ones((2, 2))) == 1
n = list(range(1, 21)); a = [sqrt(2)]
for _ in n[1:]: a.append(sqrt(2 + a[-1]))
osc = [(-1)**k * (1 + 1 / k) for k in n]; H = [sum(1 / j for j in range(1, k + 1)) for k in n]
near(a[3], 1.9904, 4); near(H[19], 3.598, 3); assert a == sorted(a) and max(a) < 2
put("ma4", "s16", chart("look-1", "line", "Three sequences, three kinds of behaviour", "Three dotted sequences for n up to 20. √(2 + √(2 + …)) rises to 2. (−1)ⁿ(1 + 1/n) jumps between values near 1 and −1. The harmonic sum climbs past 3.5 and does not level off.", n,
    [series("nested roots", a, "main", dots=True), series("(−1)ⁿ(1 + 1/n)", osc, "alt", dots=True), series("Hₙ", H, "aux", dots=True)], at=4, ymin=-2.2, ymax=4, xlab="n", ylab="term", hline=[{"y": 2, "label": "limit 2"}],
    caption="Increasing and bounded: converges. Bounded but jumping: two subsequence limits, 1 and −1. Increasing with shrinking gaps and no bound: Hₙ is 3.60 at n = 20 and still growing."))
near(-log(.7), .357, 3)
table("ma4", "s11", "where", "The question is the same in every row: does the series converge at the value you are using?",
    ["series", "holds when"],
    [["Geometric mgf", "Σ (qeᵗ)ᵏ", "t < −ln q, so t < 0.357 for q = 0.7"], ["Geometric total probability", "Σ qᵏ", "q < 1"], ["Poisson total probability", "Σ λᵏ/k!", "every λ"], ["Mean with tail 1/n", "Σ 1/n", "never: no mean"], ["Mean with tail 1/n²", "Σ 1/n²", "converges: the mean exists"]])
rho, u, v = .6, 1, .5; Q = u * u - 2 * rho * u * v + v * v; near(Q, .65); near((u - rho * v)**2, .49); near((1 - rho**2) * v * v, .16); near(Q / 1.28, .5078, 4); near(.49 / 1.28, .3828, 4); near(v * v / 2, .125, 3)
put("multivariate_t1", "s16", steps("look-1", "The square, completed with numbers", "Four steps for ρ = 0.6, u = 1, v = 0.5. The quadratic form is 0.65, it splits into 0.49 and 0.16, and the exponent splits into 0.3828 and 0.125.",
    [("The quadratic form", "Take ρ = 0.6, u = 1 and v = 0.5.", "1 − 2 × 0.6 × 1 × 0.5 + 0.25 = 0.65"), ("Split it", "The two parts add back to 0.65.", "(1 − 0.6 × 0.5)² + 0.64 × 0.25 = 0.49 + 0.16"),
     ("Divide by 2(1 − ρ²) = 1.28", "The second part loses ρ altogether.", "0.49/1.28 + 0.16/1.28 = 0.3828 + 0.125"), ("Read the two pieces", "0.125 is v²/2, the exponent of a standard normal in v. The first piece belongs to u given v, a normal with mean 0.3 and variance 0.64.", None)],
    at=1, caption="The density of the pair is the density of v times the density of u given v."))
put("np4", "s11", compare("look-1", "Pearson's r and a rank correlation, side by side", "Two columns comparing what each measures, how its null distribution is found, and what it costs.",
    [("Pearson's r", None, ["Measures a straight-line relation", "Exact null law needs bivariate normality", "Uses the size of every value", "More efficient when normality holds"]), ("Rank correlation", "ok", ["Measures any steady rise or fall", "Exact null law comes from counting orders", "Uses only the order", "An outlier counts as one rank"])],
    at=1, caption="The rank version gives up a little efficiency under normality and needs no assumption about shape."))
xg = [i / 50 for i in range(51)]; os = lambda r, x: factorial(5) / (factorial(r - 1) * factorial(5 - r)) * x**(r - 1) * (1 - x)**(5 - r)
for r in range(1, 6): near((sum(x * os(r, x) for x in xg) - os(r, 1) / 2) / 50, r / 6, 2)
put("pr1", "s11", chart("look-1", "line", "Pick a position in the sorted sample of five", "Density of the rth smallest of five uniform values, for r from 1 to 5. The peak moves from 0 to 1 and the mean is r/6.", xg, [series("density of the chosen value", [os(1, x) for x in xg])],
    at=4, ymin=0, ymax=5.2, xlab="value", ylab="density", frames=[frame("r = %d" % r, [[os(r, x) for x in xg]], "%s Mean %d/6 = %s." % (("The minimum: a series system's lifetime.", "The second smallest.", "The median: used in distribution-free intervals.", "The second largest.", "The maximum: the MLE of θ for U(0, θ).")[r - 1], r, round(r / 6, 3))) for r in range(1, 6)],
    caption="Every application in this section picks one of these positions. The population here is U(0, 1)."))
xe = [i / 10 for i in range(41)]; inv = lambda u: -log(1 - u); near(inv(.5), .693, 3); near(inv(.9), 2.303, 3)
put("pr10", "s11", chart("look-1", "line", "Turning a uniform number into an exponential one", "The distribution function 1 − e⁻ˣ. A uniform value on the vertical axis is carried across to the curve and down to x. 0.5 gives 0.693 and 0.9 gives 2.303.", None,
    [series("F(x) = 1 − e⁻ˣ", [1 - exp(-x) for x in xe], "main", x=xe), series("from u to x", [.1, .1, 0], "alt", x=[0, inv(.1), inv(.1)])], at=3, xmin=0, xmax=4, ymin=0, ymax=1.02, xlab="x", ylab="u = F(x)",
    frames=[frame("u = %s" % q, [[1 - exp(-x) for x in xe], [q, q, 0]], "x = −ln(1 − %s) = %.3f." % (q, inv(q)), None, [None, [0, inv(q), inv(q)]]) for q in (.1, .3, .5, .7, .9)],
    caption="Equal steps in u give unequal steps in x, short where the density is high. Since 1 − U is also uniform, −ln(U)/λ works as well."))
table("pr13", "s11", "statistic", "Find the sums of squares first. The degrees of freedom are then a count, not something to remember.",
    ["built from", "degrees of freedom", "used for"],
    [["χ²", "One sum of squares", "k free squares", "A variance; observed against expected counts"], ["t", "Normal over the root of χ²/k", "k, from the variance estimate", "A mean or one coefficient"], ["F", "Two sums of squares, each over its df", "a and b", "ANOVA; nested models"], ["r, through t", "One slope on n pairs", "n − 2", "H₀: ρ = 0"]])
table("pr3", "s10", "setting", "The total variance is always the sum of the last two columns.",
    ["condition on", "explained part", "left-over part"],
    [["Rao–Blackwell", "Sufficient statistic S", "Var[E(T|S)], kept", "E[Var(T|S)], removed"], ["Posterior prediction", "The parameter", "Posterior variance of the mean", "Average sampling variance"], ["Random effects", "The group label", "Between groups", "Within groups"]])
hyp = (1 - 15 / 50) * (50 - 20) / 49; near(hyp, .429, 3)
put("pr5", "s1", chart("look-1", "bar", "The variance-to-mean ratio points at the family", "Bars of variance over mean: hypergeometric 0.43, binomial 0.7, Poisson 1, negative binomial 2.5 and geometric 3.", [1, 2, 3, 4, 5], [series("variance ÷ mean", [hyp, .7, 1, 1 / .4, .75 / .25])],
    at=3, xlabels=["hypergeom.", "binomial", "Poisson", "neg. binom.", "geometric"], ymin=0, ymax=3.3, ylab="variance ÷ mean", hline=[{"y": 1, "label": "ratio 1"}],
    caption="Hypergeometric: 20 drawn from 50 with 15 marked. Binomial: p = 0.3. Negative binomial: failures, p = 0.4. Geometric: trials, p = 0.25."))
X = list(range(11)); bi = [comb(10, k) * .3**k * .7**(10 - k) for k in X]; hy = [comb(6, k) * comb(14, 10 - k) / comb(20, 10) if k <= 6 else 0 for k in X]; po = [exp(-3) * 3**k / factorial(k) for k in X]; nb = [comb(k + 2, 2) * .5**(k + 3) for k in X]
mv = lambda f: (sum(k * p for k, p in zip(X, f)), sum(k * k * p for k, p in zip(X, f)) - sum(k * p for k, p in zip(X, f))**2)
near(mv(bi)[0], 3); near(mv(bi)[1], 2.1); near(mv(hy)[0], 3); near(mv(hy)[1], 1.105, 3); near(2.1 * 10 / 19, 1.105, 3)
put("pr5", "s11", chart("look-1", "line", "Three families with the same mean, 3", "Three probability curves with mean 3. The hypergeometric is tallest and narrowest, then the Poisson, then the negative binomial, which has the longest tail.", X,
    [series("hypergeometric, var 1.11", hy, "aux", dots=True), series("Poisson, var 3", po, "alt"), series("negative binomial, var 6", nb, "main")], at=1, ymin=0, xlab="count", ylab="probability",
    caption="A binomial with mean 3 and n = 10 would sit between the first two, with variance 2.1. Drawing without replacement narrows it to 1.11. Letting a Poisson rate vary widens it into the negative binomial."))
ag = [2 + i / 5 for i in range(41)]; che = lambda x: 1 / (x - 1)**2; cher = lambda x: x * exp(1 - x); near(che(7), .0278, 4); near(cher(7), .0174, 4); near(exp(-7), .0009, 4); assert cher(6) > che(6) and cher(7) < che(7)
put("pr7", "s11", chart("look-1", "line", "Markov's inequality, applied to two cleverer functions", "Two bounds on P(X ≥ a) for an exponential variable with mean 1, and the true tail. Chebyshev is lower at first and Chernoff is lower once a is 7.", ag,
    [series("Markov on (X − 1)²: Chebyshev", [che(x) for x in ag], "alt"), series("Markov on eᵗˣ: Chernoff", [cher(x) for x in ag], "main"), series("true tail e⁻ᵃ", [exp(-x) for x in ag], "main", dots=True)], at=3, ymin=0, ymax=1.02, xlab="a", ylab="P(X ≥ a) or its bound",
    caption="At a = 7 Markov on X itself gives 1/7 = 0.143. On (X − 1)² it gives 0.028 and on eᵗˣ 0.017. The true value is 0.0009."))
near(1 / 7, .143, 3)
import itertools as I
assert [len(list(z)) for z in (I.product("ABC", repeat=2), I.permutations("ABC", 2), I.combinations_with_replacement("ABC", 2), I.combinations("ABC", 2))] == [9, 6, 6, 3]
table("pr8", "s16", "two items from A, B, C", "The six unordered selections with repeats are not equally likely in two random draws: AB can happen in two ways and AA in one. Count ordered pairs there.",
    ["repeats allowed", "no repeats"],
    [["Order matters", "3² = 9: AA, AB, AC, BA, BB, BC, CA, CB, CC", "3!/1! = 6: AB, AC, BA, BC, CA, CB"], ["Order ignored", "6: AA, AB, AC, BB, BC, CC", "C(3, 2) = 3: AB, AC, BC"]])
d1, d2 = [-10, -5, 0, 5, 10], [5, -10, 10, -5, 0]; x2 = lambda d: sum(z * z for z in d) / 50; assert x2(d1) == x2(d2) == 5 and sorted(d1) == sorted(d2)
put("t14", "s11", chart("look-1", "bar", "A steady drift and a jumble with the same χ²", "Observed minus expected for five ordered bands, each with 50 expected. One set climbs from −10 to 10. The other has the same five gaps in a mixed order. Both give a chi-square of 5.", [1, 2, 3, 4, 5],
    [series("drift", d1, "main"), series("same gaps, mixed", d2, "alt")], at=1, xlab="ordered band", ylab="observed − expected", ymin=-12, ymax=12,
    caption="Both give (100 + 25 + 0 + 25 + 100)/50 = 5. The drift is a clear trend, and the statistic cannot see it."))
put("t2", "s3", steps("look-1", "The route, run once: the largest of two U(0, θ) values", "Four steps showing that T, the maximum of two uniform values, is complete: write the integral, drop the constant, differentiate, conclude.",
    [("Write the expectation", "The density of T is 2t/θ² on (0, θ).", "E[g(T)] = ∫₀^θ g(t)·2t/θ² dt"), ("Drop what does not involve t", "The factor 2/θ² is never 0, so it can go.", "∫₀^θ g(t)·t dt = 0 for all θ > 0"),
     ("Differentiate in θ", "The integral is 0 for every upper limit, so its derivative is 0.", "g(θ)·θ = 0"), ("Conclude", "θ > 0, so g(θ) = 0 at every θ, except perhaps on a set of probability 0. T is complete.", None)],
    at=3, caption="Knowing the integral is 0 at one θ would allow no differentiation. The words 'for all θ' do the work in step 3."))
table("ts1", "s11", "result", "Stationarity is about the process. Invertibility is about recovering its shocks from what you observed.",
    ["stationarity", "invertibility"],
    [["ACF and PACF", "needed", "no"], ["Yule–Walker", "needed", "no"], ["Forecast from past data", "after differencing", "needed"], ["Wold form", "needed", "no"]])
fv = [sum(.64**j for j in range(h)) for h in range(1, 16)]; near(fv[0], 1); near(fv[1], 1.64); near(1 / .36, 2.778, 3)
put("ts10", "s11", chart("look-1", "bar", "The weights give the forecast error at every horizon", "Bars of the forecast error variance for an AR(1) with coefficient 0.8 and unit shocks. They start at 1 and 1.64 and level off at 2.778.", list(range(1, 16)), [series("error variance, σ² = 1", fv)], at=1, ymin=0, ymax=3.1, xlab="steps ahead", ylab="variance", hline=[{"y": 1 / .36, "label": "γ₀ = 2.778"}],
    caption="Here ψⱼ = 0.8ʲ, and each extra step ahead adds the next ψⱼ². The bars level off at the variance of the series itself."))
put("ts2", "s11", states("look-1", "The modelling cycle, with its way back", "A loop: difference until stationary, identify, estimate, check the residuals. If the check fails, go back to identify. If it passes, use the model.",
    [("1", "Settle d", None), ("2", "Identify", None), ("3", "Estimate", None), ("4", "Check", None), ("5", "Use", "ok")], [("1", "2", "d settled"), ("2", "3", "orders"), ("3", "4", "residuals"), ("4", "2", "fails"), ("4", "5", "passes")],
    at=4, caption="The ACF is read twice: at Identify, on the data, and at Check, on the residuals."))
tt = list(range(0, 61, 2)); vt = lambda p: [t if p == 1 else (1 - p**(2 * t)) / (1 - p * p) for t in tt]; near(1 / (1 - .95**2), 10.256, 3); near(1 / (1 - .64), 2.778, 3)
put("ts6", "s11", chart("look-1", "line", "One coefficient, two different worlds", "Variance of the series t steps after starting at 0, with unit shocks. At φ = 0.8 it levels at 2.78, at 0.95 near 10.26, and at φ = 1 it rises along a straight line to 60.", tt,
    [series("φ = 1", vt(1), "main"), series("φ = 0.95", vt(.95), "alt"), series("φ = 0.8", vt(.8), "aux")], at=4, ymin=0, ymax=62, xlab="steps from the start", ylab="variance",
    caption="For the first few steps φ = 0.95 and φ = 1 look alike. That is why a short series cannot settle on which side of 1 the coefficient lies."))
wg = [i * pi / 60 for i in range(61)]; ar = lambda p, w: 1 / (2 * pi) / (1 - 2 * p * cos(w) + p * p); near(ar(.7, 0), 1.768, 3); near(1 / (2 * pi), .159, 3); near(ar(.7, 0) * 2 * pi, 11.11)
put("ts7", "s11", chart("look-1", "line", "Send white noise through a filter and look at the spectrum", "Spectral density of an AR(1) built from unit white noise. At φ = 0 it is flat at 0.159. At φ = 0.7 it peaks at frequency 0 at 1.768. At φ = −0.7 the peak is at π.", wg, [series("output spectrum", [ar(0, w) for w in wg]), series("flat input", [ar(0, w) for w in wg], "aux")],
    at=2, ymin=0, ymax=1.9, xlab="frequency ω", ylab="density", frames=[frame("φ = %s" % str(p).replace("-", "−"), [[ar(p, w) for w in wg], [ar(0, w) for w in wg]], t) for p, t in ((0, "No filter: every frequency has the same power."), (.3, "Slow movements are raised a little and fast ones lowered."), (.5, "At ω = 0 the input is multiplied by 1/(1 − 0.5)² = 4."), (.7, "At ω = 0 the input is multiplied by 1/(1 − 0.7)² = 11.1."), (-.7, "A negative coefficient raises the fast movements instead."))],
    caption="The input never changes. The shape is the filter's, |1/(1 − φe^(−iω))|². After a good fit the residuals should give back the flat line."))
table("ts8", "s11", "method", "The last column is what to check. The classical method fixes it in advance, and a unit-root test examines it.",
    ["modern description", "what it assumes"],
    [["Simple exponential smoothing", "ARIMA(0,1,1), θ = 1 − α", "One difference is right"], ["Holt's method", "ARIMA(0,2,2)", "Two differences are right"], ["Moving average", "An MA filter; low-pass", "The trend is slow"], ["Fitted trend line", "Trend-stationary model", "Shocks do not accumulate"]])
table("ts9", "s11", "topic", "Ergodicity is what lets the first column stand for the second. For the periodogram it is not enough: smoothing is needed as well.",
    ["from one series", "stands for"],
    [["Identification", "Sample ACF", "Theoretical ACF"], ["Yule–Walker", "Sample autocorrelations", "Autocorrelations ρₖ"], ["Autocovariance", "Averages over time", "γₖ over all realisations"], ["Spectrum", "Periodogram", "Spectral density"]])

# ---------- line breaks: (stem, the words that start a new line) ----------
BREAK = {
 "design_t2": ["The gaps B − A = 2.5"], "design_t4": ["Yet it is a proved theorem"], "ma1": ["Take A = B = I. Then", "(b) the hat matrix H", "(c) the residual maker", "and (d) the centring matrix"],
 "ma2": ["In the example the diagonal is 1, 2, 2"], "ma4": ["So Hₙ is not Cauchy, and"], "multivariate_t1": ["Then AΣAᵀ = [[2,1,3]"], "pr10": ["So the joint density transfers unchanged"],
 "pr13": ["(b) For n = 5 and ρ = 0", "(c) If b_yx = 0.8", "(d) A study reports r = 0.42"], "pr8": ["The jump of F at x is therefore"], "stochastic_t6": ["In the biased case the first-step equation"],
 "stochastic_t8": ["Let T be the first generation with no", "When m > 1 the probabilities P(T = n)"], "t11": ["The two lines are parallel — both", "for p₀ = 0.3, p₁ = 0.6, α = 0.05, β = 0.10."],
 "t12": ["For testing H₀: θ = 1 against H₁", "Then compare it with the power of the one-sided"], "t13": ["Then evaluate the upper bound for the sample"], "t5": ["Then, given that ΣXᵢ follows", "Evaluate both at n = 5"],
 "t7": ["Find the posterior distribution of μ, give"], "t9": ["You may use that for T ~ Binomial"], "ts1": ["The base φ₂ = −1 is where"], "ts10": ["(b) For an AR(1) with φ = 0.95, give", "(c) Verify that γₖ", "(d) Explain why ψ₀ = 1", "(b) Same: γ₀ and Σψⱼ.", "(c) MA(1), θ = 0.7", "(d) MA(3) with", "(e) The same MA(3)", "(f) ARMA(1,1), φ = 0.5"],
 "ts11": ["So the twelve-step interval should be"], "ts4": ["The transferable procedure is", "(b) AR(1), φ = 0.95: γ₀", "(c) AR(2), (0.4, 0.3)", "(d) AR(2), (0.5", "(e) AR(1) with γ₀", "(f) AR(2), (0.6"],
 "ts5": ["(b) yₜ = εₜ − 1.5", "(c) yₜ = 0.5yₜ₋₁", "(d) yₜ = yₜ₋₁ + εₜ − 0.4"], "ts9": ["(b) For yₜ = Z + εₜ", "(b) Same, n_eff", "(c) AR(1), φ = 0.95, n = 400", "(d) yₜ = Z + εₜ, Var(Z)", "(e) MA(1), θ = 0.5: long", "(f) Is a random walk"]}
WORDS = {"t2": ("T and R are clearly related, since", "T and R are related, since"), "ts11": ("beats the mean clearly at long", "beats the mean by a wide margin at long")}
def breaks(o, words, hit):
    if isinstance(o, dict): return {k: (v if k in ("visuals", "provenance", "table", "viz", "flow") else breaks(v, words, hit)) for k, v in o.items()}
    if isinstance(o, list): return [breaks(v, words, hit) for v in o]
    if isinstance(o, str):
        for w in words:
            if "\n" + w in o: hit.add(w)
            elif " " + w in o: o = o.replace(" " + w, "\n" + w); hit.add(w)
    return o

if __name__ == "__main__":
    assert sum(map(len, V.values())) + len(T) == 25
    for stem in sorted(set(V) | set(T) | set(BREAK)):
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE); did = []
        new = [s for s, _ in V.get(stem, [])]
        if new: did.append("a drawing for the text-only %s" % " and ".join(new))
        if stem in T: did.append("a summary table for the text-only %s" % T[stem][0])
        if stem in BREAK: did.append("passages with many relations set on separate lines")
        with lesson(seed, ver, "; ".join(did) + " (visuals_text.py).") as L:
            for scene, v in V.get(stem, []):
                s = L.sc[scene]; vis = [w for w in s.get("visuals") or [] if w["id"] != v["id"]]
                assert len(vis) < 3 and v["at"] < len(s.get("blocks") or s.get("body")), (stem, scene)
                s["visuals"] = vis + [v]
            if stem in T: L.sc[T[stem][0]]["table"] = T[stem][1]
            if stem in BREAK:
                hit = set()
                for s in L.sc.values():
                    new = breaks(s, BREAK[stem], hit); s.clear(); s.update(new)
                assert hit == set(BREAK[stem]), (stem, set(BREAK[stem]) - hit)
            if stem in WORDS:
                import json
                a, b = WORDS[stem]; found = 0
                for s in L.sc.values():
                    raw = json.dumps(s, ensure_ascii=False); found += raw.count(a) + raw.count(b)
                    new = json.loads(raw.replace(a, b)); s.clear(); s.update(new)
                assert found == 1, stem
        sync_visual_scripts(seed, ver)
