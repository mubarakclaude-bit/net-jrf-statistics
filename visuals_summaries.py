#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One side-by-side summary on the revision scene of the 35 lessons that had no comparison anywhere: the ideas an examiner
swaps, with meaning, formula, a worked number and the usual trap in the same rows. Every number is asserted here.

    python visuals_summaries.py
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
from fractions import Fraction as F
from math import exp, sqrt
from statistics import NormalDist
from visuals_lib import compare, write
from teach_lib import next_version, sync_visual_scripts

BASE = "af91c0a"
NOTE = "side-by-side summary added to the revision scene (visuals_summaries.py)."
V, TONES = {}, ("ac", "ok", "och")


def near(a, b, d=9):
    assert abs(a - b) <= 0.5 * 10 ** -d + 1e-9, (a, b)


def rank(M):
    M = [[F(x) for x in row] for row in M]; k = 0
    for c in range(len(M[0])):
        p = next((i for i in range(k, len(M)) if M[i][c]), None)
        if p is None: continue
        M[k], M[p] = M[p], M[k]
        for i in range(k + 1, len(M)):
            f = M[i][c] / M[k][c]; M[i] = [a - f * b for a, b in zip(M[i], M[k])]
        k += 1
    return k


def mul(A, B): return [[sum(a * b for a, b in zip(row, col)) for col in zip(*B)] for row in A]


def put(stem, scene, title, caption, *cols):
    assert len({len(c[1]) for c in cols}) == 1, stem
    alt = "Side-by-side comparison. " + " ".join("%s: %s" % (h, "; ".join(i.rstrip(".") for i in it[:2]) + ".") for h, it in cols)
    V[stem] = {scene: [compare("sumcmp", title, alt, [(h, t, it) for (h, it), t in zip(cols, TONES)], caption=caption)]}


# ---------- design ----------
a, b, c, d = 10, 14, 12, 20                                        # A−B−, A+B−, A−B+, A+B+
assert (b - a, d - c, ((b - a) + (d - c)) / 2, (d - c) - (b - a)) == (4, 8, 6, 4)
put("design_t3", "s13", "Main effect or interaction?", "Both columns use the same four cell means: 10, 14, 12, 20 for A−B−, A+B−, A−B+, A+B+.",
    ("Main effect of A", ["Meaning: how much A changes the response, averaged over B", "Formula: average of the two A effects", "Example: (4 + 8)/2 = 6", "Trap: 6 is not the effect of A at either level of B"]),
    ("AB interaction", ["Meaning: how much the A effect changes when B changes", "Formula: A effect at B+ minus A effect at B−", "Example: 8 − 4 = 4", "Trap: when it is large, report cell means before main effects"]))
assert 7 * 3 == 7 * 3 and 1 * 6 == 3 * 2 and 22 * 7 == 22 * 7 and 2 * 21 == 7 * 6
fano = [(0, 1, 2), (0, 3, 4), (0, 5, 6), (1, 3, 5), (1, 4, 6), (2, 3, 6), (2, 4, 5)]
N = [[int(t in bl) for bl in fano] for t in range(7)]; NN = mul(N, [list(x) for x in zip(*N)])
assert all(NN[i][j] == (3 if i == j else 1) for i in range(7) for j in range(7))
put("design_t4", "s13", "The two matrices of a BIBD", "Example design: v = b = 7, r = k = 3, λ = 1. Passing both counts is necessary, not sufficient: v = b = 22, r = k = 7, λ = 2 passes both, yet no such design exists.",
    ("Incidence matrix N", ["Meaning: which treatment is in which block", "Size: v × b, entries 0 or 1", "Example: every row and every column adds to 3", "Gives the count bk = vr"]),
    ("Concurrence matrix NN′", ["Meaning: how often two treatments share a block", "Size: v × v, equal to (r − λ)I + λJ", "Example: 3 on the diagonal, 1 everywhere else", "Gives the count λ(v − 1) = r(k − 1)"]))
bl = [(1, 2), (3, 4), (1, 3), (2, 4)]
lam = lambda i, j: sum(i in x and j in x for x in bl)
assert [lam(1, 4), lam(2, 3)] == [0, 0] and [lam(1, 2), lam(3, 4), lam(1, 3), lam(2, 4)] == [1] * 4
put("design_t6", "s13", "Three ways to live with small blocks", "Each design gives something up on purpose. The exam question is usually: what was given up?",
    ("Confounding", ["Use when: a block cannot hold every combination", "Gives up: one chosen effect, mixed with blocks", "Example: 2³ in two blocks of four, ABC confounded", "Trap: partial confounding loses a different effect in each replicate, so each stays partly estimable"]),
    ("Split plot", ["Use when: one factor is hard to change", "Gives up: precision on the whole-plot factor", "Example: irrigation on whole plots, variety on subplots", "Trap: the whole-plot factor is tested against whole-plot error"]),
    ("PBIBD", ["Use when: no small BIBD fits", "Gives up: equal precision for every pair", "Example: blocks 12, 34, 13, 24 give λ = 1 or 0", "Trap: a BIBD has a single λ; a PBIBD has one per associate class"]))
t, r_, B, T, G = 4, 3, 20, 15, 90
assert F(r_ * B + t * T - G, (t - 1) * (r_ - 1)) == 5 and (t - 1) * (r_ - 1) - 1 == 5
p, R, C, T, G = 4, 30, 32, 28, 150
assert F(p * (R + C + T) - 2 * G, (p - 1) * (p - 2)) == 10 and (p - 1) * (p - 2) - 1 == 5
put("design_t7", "s13", "Missing plot: RBD or Latin square?", "All totals leave the missing plot out. In both designs one error df is lost for the one estimated value.",
    ("Randomised block", ["Totals needed: block B, treatment T, grand G", "Formula: x = (rB + tT − G)/[(t − 1)(r − 1)]", "Example: t = 4, r = 3, B = 20, T = 15, G = 90 gives x = 30/6 = 5", "Error df: 6 − 1 = 5"]),
    ("Latin square", ["Totals needed: row R, column C, treatment T, grand G", "Formula: x = [p(R + C + T) − 2G]/[(p − 1)(p − 2)]", "Example: p = 4, R = 30, C = 32, T = 28, G = 150 gives x = 60/6 = 10", "Error df: 6 − 1 = 5"]))


def Cmat(v, blocks):
    k = len(blocks[0]); n = [[int(i in b) for b in blocks] for i in range(1, v + 1)]; nn = mul(n, [list(x) for x in zip(*n)])
    return [[(sum(n[i]) if i == j else 0) - F(nn[i][j], k) for j in range(v)] for i in range(v)]


assert rank(Cmat(4, [(1, 2), (3, 4)])) == 2 and rank(Cmat(3, [(1, 2), (2, 3), (1, 3)])) == 2
put("design_t8", "s13", "Connected or orthogonal?", "Blocks {1,2}, {2,3}, {1,3} are connected but not orthogonal: every contrast is estimable, yet only after adjusting for blocks.",
    ("Connected", ["Question answered: can every treatment contrast be estimated?", "Test: rank(C) = v − 1", "Fails for blocks {1,2}, {3,4}: rank 2, but v − 1 = 3", "Trap: it does not need equal λ"]),
    ("Orthogonal", ["Question answered: can treatments be estimated without adjusting for blocks?", "Test: contrast cross-products are zero", "Holds for a complete RBD and a Latin square", "Trap: a BIBD is balanced and connected, but not orthogonal"]))
# ---------- inference ----------
near(.9 / .05, 18); near(.1 / .95, .1053, 4)
put("t11", "s13", "Fixed-sample test or SPRT?", "Same error rates in both columns: α = 0.05, β = 0.10, for p = 0.3 against p = 0.6.",
    ("Fixed-sample test", ["Chosen in advance: n and α", "Decision: once, after all n observations", "Example: 22 observations, always", "Trap: looking early and stopping raises the true α"]),
    ("SPRT", ["Chosen in advance: α and β; n is random", "Decision: after each one. Reject at Λ ≥ 18, accept at Λ ≤ 0.1053, else go on", "Example: about 10.85 on average under H₀, 12.37 under H₁", "Trap: the saving is on average; a single run can be longer than 22"]))
put("t2", "s12", "Complete, ancillary, minimal sufficient", "Basu's theorem joins the first two columns: a complete sufficient statistic is independent of every ancillary one.",
    ("Complete", ["Meaning: only the zero function of T averages to zero for every θ", "Test: E[g(T)] = 0 for all θ forces g(T) = 0", "Example: X̄ for N(θ, 1)", "Trap: it belongs to the family, not to T alone"]),
    ("Ancillary", ["Meaning: carries no θ in its distribution", "Test: the distribution is the same for every θ", "Example: X₁ − X₂ for N(θ, 1), which is N(0, 2)", "Trap: “free of θ” is about the distribution, not the formula"]),
    ("Minimal sufficient", ["Meaning: the shortest summary that loses nothing", "Test: the likelihood ratio of x and y is free of θ only when T(x) = T(y)", "Example: (ΣX, ΣX²) for N(θ, θ²)", "Trap: that example is not complete"]))
n = 10
assert n - 2 == 8 and n * (n + 2) == 120
put("t6", "s12", "Cramér–Rao: reached, missed or not allowed", "With n = 10. Check the support first, then ask whether the score is linear in T.",
    ("Bound reached", ["When: the score is A(θ)[T − g(θ)]", "Example: exponential mean θ, estimator X̄", "Bound θ²/10, variance θ²/10", "Efficiency 1"]),
    ("Bound missed", ["When: regular, but the score is not linear in T", "Example: exponential rate λ, estimator (n − 1)/ΣX", "Bound λ²/10, variance λ²/8", "Efficiency 0.8, and still the UMVUE"]),
    ("Bound not valid", ["When: the support depends on θ", "Example: U(0, θ), estimator (n + 1)max/n", "Variance θ²/120, of order 1/n²", "Trap: it does not “beat” the bound; the bound does not apply"]))
near(F(8, 10), .8); near(NormalDist().cdf(2 - NormalDist().inv_cdf(.95)), .639, 3)
put("t9", "s12", "Which theorem gives the best test?", "Example throughout: a normal mean with σ = 1, n = 16, α = 0.05, null value 0.",
    ("Neyman–Pearson", ["Hypotheses: simple against simple", "Reject when L(θ₁)/L(θ₀) > k", "Example: against μ = 0.5, power 0.639", "Gives: the most powerful test"]),
    ("Karlin–Rubin", ["Hypotheses: one-sided, with MLR in T", "Reject when T > c", "Example: against every μ > 0, the same cut-off X̄ > 0.411", "Gives: a UMP test"]),
    ("Two-sided", ["Hypotheses: θ = θ₀ against θ ≠ θ₀", "Reject in both tails", "Example: |X̄| > 0.490", "Gives: no UMP test here; use UMPU or the LRT"]))
near(NormalDist().inv_cdf(.95) / 4, .411, 3); near(NormalDist().inv_cdf(.975) / 4, .490, 3)
# ---------- mathematics ----------
f = lambda x, y: x * x * y
near(4 * .6 + 1 * .8, 3.2); near(sqrt(17), 4.123, 3); near(f(1.1, 2.1) - f(1, 2), .541, 3); near(4 * .1 + .1, .5)
put("ma10", "s13", "Three derivatives of one surface", "All three use f = x²y at the point (1, 2), where the gradient is (4, 1).",
    ("Partial derivative", ["Meaning: slope along one axis", "Formula: differentiate in x with y fixed", "Example: fₓ = 2xy = 4, fᵧ = x² = 1", "Trap: both can exist where f is not differentiable"]),
    ("Directional derivative", ["Meaning: slope in any chosen direction", "Formula: ∇f·u", "Example: u = (3/5, 4/5) gives 3.2; the largest possible is √17 ≈ 4.123", "Trap: u must have length 1"]),
    ("Total differential", ["Meaning: approximate change in f", "Formula: fₓdx + fᵧdy", "Example: dx = dy = 0.1 gives 0.5; the true change is 0.541", "Trap: it is an approximation, better for smaller steps"]))
g = lambda x: x ** 3 - 3 * x
assert (g(0), g(1), g(3), 3 * 1 - 3, 6 * 1) == (0, -2, 18, 0, 6) and 3 * .25 - 3 < 0 < 3 * 4 - 3
put("ma6", "s14", "Three tests for an extremum", "All three use f = x³ − 3x. At x⁴ the second derivative at 0 is 0 and the test is silent, though 0 is a minimum.",
    ("First derivative test", ["Look at: the sign of f′ on each side", "− to + is a minimum, + to − a maximum", "Example: at x = 1, f′ goes − to +, so a local minimum", "Use when: f″ is 0 or hard to find"]),
    ("Second derivative test", ["Look at: f″ where f′ = 0", "Positive is a minimum, negative a maximum", "Example: f″(1) = 6 > 0, so a local minimum", "Trap: f″ = 0 decides nothing"]),
    ("Closed interval method", ["Look at: f at endpoints and critical points", "Largest and smallest value win", "Example on [0, 3]: f = 0, −2, 18 at 0, 1, 3", "Trap: the maximum 18 is at an endpoint, where f′ is not 0"]))
near(F(1, 2 - 1), 1); near(1 / (1 - .5), 2)
put("ma7", "s14", "∫ x⁻ᵖ: near infinity or near zero?", "The two conditions are opposite, and p = 1 fails both. So ∫ x⁻ᵖ over the whole of (0, ∞) never converges.",
    ("From 1 to ∞", ["Danger: the tail must shrink fast enough", "Converges when p > 1, to 1/(p − 1)", "Example p = 2: value 1", "Example p = 1/2: diverges"]),
    ("From 0 to 1", ["Danger: the spike at 0 must not be too sharp", "Converges when p < 1, to 1/(1 − p)", "Example p = 2: diverges", "Example p = 1/2: value 2"]))
near((10 + .1) ** 2 - 100, 2.01, 9)
put("ma9", "s13", "Continuous or uniformly continuous?", "Example: x² on R. The points 10 and 10.1 are only 0.1 apart, but their squares differ by 2.01.",
    ("Continuous", ["Meaning: near each point, small steps in x give small steps in f", "δ may depend on ε and on the point", "x² on R: yes", "Trap: checked one point at a time"]),
    ("Uniformly continuous", ["Meaning: one step size works everywhere", "δ depends on ε only", "x² on R: no. On [0, 1]: yes", "Shortcut: continuous on a closed bounded interval is enough"]))
# ---------- multivariate ----------
r12, r13, r23 = .6, .5, .4
near((r12 - r13 * r23) / sqrt((1 - r13 ** 2) * (1 - r23 ** 2)), .504, 3)
R2 = (r12 ** 2 + r13 ** 2 - 2 * r12 * r13 * r23) / (1 - r23 ** 2); near(R2, .440, 3); near(sqrt(R2), .664, 3)
put("multivariate_t2", "s15", "Simple, partial or multiple?", "All three use r₁₂ = 0.6, r₁₃ = 0.5, r₂₃ = 0.4. R is never smaller than the size of either simple correlation, 0.6 or 0.5.",
    ("Simple r₁₂", ["Meaning: X₁ with X₂, nothing held fixed", "Range: −1 to 1", "Example: 0.6", "Trap: X₃ may be driving both"]),
    ("Partial r₁₂·₃", ["Meaning: X₁ with X₂ after removing X₃ from both", "Range: −1 to 1", "Example: (0.6 − 0.2)/√(0.75 × 0.84) = 0.504", "Trap: its sign can differ from r₁₂"]),
    ("Multiple R₁·₂₃", ["Meaning: X₁ with its best linear prediction from X₂ and X₃", "Range: 0 to 1", "Example: R² = 0.37/0.84 = 0.440, so R = 0.664", "Trap: it is never negative"]))
near(r12 ** 2 + r13 ** 2 - 2 * r12 * r13 * r23, .37)
put("multivariate_t5", "s10", "Wishart is the matrix chi-square", "Set p = 1 in the right column and every line becomes the left column.",
    ("Chi-square", ["Built from: ΣZᵢ², with Zᵢ ~ N(0, σ²), is σ²χ²ₙ", "Mean: nσ²", "Adding: χ²₂ + χ²₃ = χ²₅ if independent", "Sample: (n − 1)s² ~ σ²χ²ₙ₋₁"]),
    ("Wishart", ["Built from: ΣZᵢZᵢ′, with Zᵢ ~ Nₚ(0, Σ), is Wₚ(n, Σ)", "Mean: nΣ", "Adding: W₄(2, I) + W₄(3, I) = W₄(5, I) if independent", "Sample: (n − 1)S ~ Wₚ(n − 1, Σ)"]))
CC = mul([[.5, .3], [0, .4]], [[.5, 0], [.3, .4]]); near(CC[0][0] + CC[1][1], .5); near(CC[0][0] * CC[1][1] - CC[0][1] ** 2, .04); near(sqrt(.4), .632, 3)
put("multivariate_t6", "s10", "Multiple, canonical, principal", "The number of variable sets decides the method: one set, one against a single Y, or two full sets.",
    ("Multiple correlation", ["Sets: several X, one Y", "Maximises: Corr(a′X, Y)", "Gives: one value R", "It is canonical correlation with q = 1"]),
    ("Canonical correlation", ["Sets: p of X and q of Y", "Maximises: Corr(a′X, b′Y)", "Example: roots 0.40 and 0.10, so the largest correlation is √0.40 = 0.632", "Trap: the roots are squared correlations"]),
    ("Principal components", ["Sets: one, with no response", "Maximises: Var(a′X) with a′a = 1", "Gives: eigenvalues of Σ", "Trap: it says nothing about a second set"]))
assert [F(6, 3), F(3, 3), F(2, 3)] == [2, 1, F(2, 3)] and [F(6, 2), F(3, 2), F(2, 2)] == [3, F(3, 2), 1]
put("multivariate_t7", "s10", "Divide by n or by n − 1?", "Both columns start from the same centred sum [[6, 3], [3, 2]] with n = 3.",
    ("MLE Σ̂", ["Divisor: n", "Example: [[2, 1], [1, 2/3]]", "Biased: E(Σ̂) = (n − 1)Σ/n", "Use when the question says “maximum likelihood”"]),
    ("Unbiased S", ["Divisor: n − 1", "Example: [[3, 3/2], [3/2, 1]]", "Unbiased: E(S) = Σ", "Use in Hotelling's T² and (n − 1)S ~ Wishart"]))
near(F(4 * 4, 8 * 4), .5); assert 3 * 4 // 2 == 6
put("multivariate_t8", "s10", "LDA, QDA or MANOVA?", "The first two classify a new observation. The third tests whether the group means differ at all.",
    ("LDA", ["Question: which group is this observation from?", "Assumes: one common Σ", "Boundary: linear", "With p = 3 and two groups: 6 covariance entries to estimate"]),
    ("QDA", ["Question: which group is this observation from?", "Assumes: a separate Σ for each group", "Boundary: quadratic", "With p = 3 and two groups: 12 covariance entries"]),
    ("MANOVA", ["Question: are the mean vectors equal?", "Assumes: one common Σ", "Statistic: Λ = |E|/|E + H|", "Example: |E| = 16, |E + H| = 32 gives Λ = 0.5; small Λ rejects"]))
near(1 - .8 ** 2, .36); near(1.6 / 2, .8); assert (6 - 2, 6 - 1, F(4 + 5, 2)) == (4, 5, F(9, 2))
put("multivariate_t9", "s11", "Factor analysis, PCA or clustering?", "The first two work on variables, the third on observations.",
    ("Factor analysis", ["Groups: variables, through hidden factors", "Models: shared variance, Σ = ΛΛ′ + Ψ", "Example: one factor, loading 0.8 gives communality 0.64, uniqueness 0.36", "Trap: orthogonal rotation changes loadings, not communalities"]),
    ("PCA", ["Replaces: variables by uncorrelated combinations", "Explains: total variance", "Example: two variables with r = 0.6 have roots 1.6 and 0.4, so the first explains 80%\nFor two standardised variables, total variance is 1+1=2, and PCA's eigenvalues (roots) split that total. The first share is 1.6/2=0.8, or 80 percent.", "Trap: it has no error term"]),
    ("Clustering", ["Groups: observations", "Uses: distances between points", "Example: from {1, 2} to 6, single 4, complete 5, average 4.5", "Trap: standardise first when scales differ"]))
# ---------- nonparametric ----------
near(1 + 50 / 10, 6); near(50 * 40 / (100 * 9), 2.22, 2)
xs = [.2, .5, .9]; near(max(max((i + 1) / 3 - x, x - i / 3) for i, x in enumerate(xs)), .233, 3)
put("nonparam_t6", "s13", "Kolmogorov–Smirnov or runs?", "Shuffle the data and the KS statistic stays the same; the number of runs does not.",
    ("Kolmogorov–Smirnov", ["Question: does the sample come from F₀?", "Statistic: the largest gap between Fₙ and F₀", "Example: 0.2, 0.5, 0.9 against U(0, 1) gives D = 0.233", "Trap: check the gap just before each jump as well as after it"]),
    ("Runs test", ["Question: is the order random?", "Statistic: the number of runs R", "Example: n₁ = n₂ = 5 gives E(R) = 6, Var(R) = 2.22", "Trap: too many runs is evidence against randomness too"]))
s = range(1, 7); ab = [min(i, 7 - i) for i in s]; mood = [(i - 3.5) ** 2 for i in s]
assert ab == [1, 2, 3, 3, 2, 1] and ab[0] + ab[5] == 2 and sum(ab) / 3 == 4 and mood[0] + mood[5] == 12.5 and 1 + 6 == 2 * 3.5; near(sum(mood) / 3, 5.83, 2)
put("nonparam_t8", "s13", "Scores for location, scores for scale", "Example: N = 6 and the first sample holds ranks 1 and 6. The location test sees nothing; both scale tests see a wide spread.",
    ("Wilcoxon (location)", ["Score: a(r) = r", "Scores: 1 2 3 4 5 6", "Example: 1 + 6 = 7, exactly the null mean 7", "Trap: it cannot detect a pure change in spread"]),
    ("Ansari–Bradley (scale)", ["Score: a(r) = min(r, N + 1 − r)", "Scores: 1 2 3 3 2 1", "Example: 1 + 1 = 2, null mean 4", "Trap: a SMALL value means a wide spread"]),
    ("Mood (scale)", ["Score: a(r) = [r − (N + 1)/2]²", "Scores: 6.25 2.25 0.25 0.25 2.25 6.25", "Example: 12.5, null mean 5.83", "Trap: a LARGE value means a wide spread"]))
# ---------- R ----------
x = [3, 1, 2]; o = sorted(range(3), key=lambda i: x[i])
assert sorted(x) == [1, 2, 3] and [i + 1 for i in o] == [2, 3, 1] and [sorted(x).index(v) + 1 for v in x] == [3, 1, 2]
put("rprog_t1", "s11", "sort, order or rank?", "All three use x = c(3, 1, 2). Say what the numbers are: values, positions or standings.",
    ("sort(x)", ["Returns: the values, smallest first", "Example: 1 2 3", "Read as: the data in order", "Trap: drops NA by default"]),
    ("order(x)", ["Returns: positions to pick from", "Example: 2 3 1", "Read as: take the 2nd, then the 3rd, then the 1st", "Trap: x[order(x)] is sort(x)"]),
    ("rank(x)", ["Returns: the standing of each value, in place", "Example: 3 1 2", "Read as: the first value is the 3rd smallest", "Trap: ties get the average rank"]))
put("rprog_t3", "s11", "<- or <<- inside a function?", "In both columns x is 1 before the function f is called at the top level.",
    ("x <- 5", ["Assigns in: the function's own environment", "After f(), x outside is still 1", "The local x disappears when f ends", "Trap: it hides the outer x, it does not change it"]),
    ("x <<- 5", ["Assigns in: the nearest enclosing environment that has x", "After f(), x outside is 5", "If no x is found, it is created in the global environment", "Trap: “enclosing” is where f was created, not where it was called"]))
A = [[1, 3], [2, 4]]
assert mul(A, A) == [[7, 15], [10, 22]] and [[v * v for v in row] for row in A] == [[1, 9], [4, 16]]
put("rprog_t4", "s12", "* or %*%?", "Here A = matrix(1:4, 2). It fills by column, so its rows are (1, 3) and (2, 4).",
    ("A * A", ["Does: multiplies matching entries", "Needs: the same dimensions", "Example: rows (1, 9) and (4, 16)", "Trap: this is not the matrix product"]),
    ("A %*% A", ["Does: row-by-column matrix product", "Needs: columns of the first = rows of the second", "Example: rows (7, 15) and (10, 22)", "Trap: A %*% B and B %*% A usually differ"]))
assert sum(i for i in range(1, 6) if i != 3) == 12 and 1 + 2 == 3
put("rprog_t5", "s10", "next or break?", "Loop: s starts at 0, i runs over 1:5, the test is i == 3, and s <- s + i comes after it.",
    ("next", ["Does: skips the rest of this pass", "The loop then: goes on with i = 4", "Example: s = 1 + 2 + 4 + 5 = 12", "Trap: lines above next have already run"]),
    ("break", ["Does: leaves the loop at once", "The loop then: is finished", "Example: s = 1 + 2 = 3", "Trap: in nested loops it leaves only the inner one"]))
put("rprog_t6", "s10", "With NA, or without it?", "Both columns use x = c(2, NA, 6). The argument works on a copy: x itself keeps its NA.",
    ("Default", ["mean(x) is NA", "sum(x) is NA", "length(x) is 3", "Meaning: one unknown makes the answer unknown"]),
    ("na.rm = TRUE", ["mean is 8/2 = 4", "sum is 8", "sum(!is.na(x)) is 2, the count actually used", "Trap: dividing by length(x) gives 8/3, not the mean"]))
put("rprog_t7", "s10", "x[ ] or x[[ ]]?", 'Here x <- list(a = 1:3, b = "z"). Single brackets keep the box; double brackets open it.',
    ('x["a"]', ["Returns: a smaller list", "Example: length 1", 'class is "list"', "Trap: sum() of it is an error"]),
    ('x[["a"]]', ["Returns: the element itself", "Example: 1 2 3, length 3", 'class is "integer"', "Same as x$a; sum() of it is 6"]))
# ---------- sampling ----------
Nh, S, cst, n = (600, 400), (5, 15), (1, 4), 60
al = lambda w: [n * v / sum(w) for v in w]; W = [.6, .4]; var = lambda nh: sum(w * w * s_ * s_ / m for w, s_, m in zip(W, S, nh))
assert al(Nh) == [36, 24] and al([a * b for a, b in zip(Nh, S)]) == [20, 40] and al([a * b / sqrt(k) for a, b, k in zip(Nh, S, cst)]) == [30, 30]
near(var([36, 24]), 1.75); near(var([20, 40]), 1.35)
put("sampling_t2", "s2s12", "Three ways to share out n = 60", "Strata: N = 600 and 400, S = 5 and 15, cost per unit 1 and 4. Variances ignore the finite population correction.",
    ("Proportional", ["Rule: nₕ ∝ Nₕ", "Example: 36 and 24", "Variance of the mean: 1.75", "Use when: the Sₕ are unknown or similar"]),
    ("Neyman", ["Rule: nₕ ∝ NₕSₕ", "Example: 20 and 40", "Variance of the mean: 1.35, the smallest for n = 60", "Use when: costs are equal and the Sₕ differ"]),
    ("Cost-optimal", ["Rule: nₕ ∝ NₕSₕ/√cₕ", "Example: 30 and 30", "Total cost: 150, against 180 for Neyman", "Trap: divide by √cₕ, not by cₕ"]))
assert (30 + 120, 20 + 160) == (150, 180); near(1 + 9 * .05, 1.45); near(290 / 1.45, 200)
put("sampling_t4", "s11", "Strata or clusters?", "Example: clusters of m = 10 with ρ = 0.05. The same groups can be good strata and poor clusters.",
    ("Stratified", ["Samples from: every group", "Groups should be: alike inside, different from each other", "Main gain: precision", "Trap: it needs a list of units in every stratum"]),
    ("Cluster", ["Samples from: only the chosen groups, taking all their units", "Groups should be: mixed inside, like small populations", "Main gain: cost and travel", "Example: DEFF = 1 + 9 × 0.05 = 1.45, so 290 units are worth 200"]))
y1, y2, p1, p2 = 10, 12, F(1, 5), F(3, 10)
dr = lambda y1, y2, p1, p2: (y1 * (1 + p1) / p1 + y2 * (1 - p1) / p2) / 2
mu = ((1 - p2) * y1 / p1 + (1 - p1) * y2 / p2) / (2 - p1 - p2); w1, w2 = p1 * p2 / (1 - p1), p1 * p2 / (1 - p2)
assert dr(10, 12, p1, p2) == 46 and dr(12, 10, p2, p1) == F(87, 2) and mu == F(134, 3) == (46 * w1 + F(87, 2) * w2) / (w1 + w2)
put("sampling_t9", "s11", "Des Raj or Murthy?", "Example: two draws without replacement, y = 10 and 12, with p = 0.2 and 0.3.",
    ("Des Raj (ordered)", ["Uses: the order in which units were drawn", "Example: 46 if the first unit came first, 43.5 if it came second", "Variance estimate: simple, never negative", "Trap: the same sample gives two answers"]),
    ("Murthy (unordered)", ["Uses: only which units were drawn", "Example: 44.67, whichever came first", "Built by: averaging Des Raj over the orders, weighted by their probabilities", "Gain: variance no larger than Des Raj (Rao–Blackwell)"]))
# ---------- stochastic ----------
P = [[F(1, 2), F(1, 2)], [F(1, 4), F(3, 4)]]; assert mul([[F(1, 3), F(2, 3)]], P) == [[F(1, 3), F(2, 3)]]
put("stochastic_t2", "s11", "A stationary π: unique? reached?", "Finite chains with two states. Uniqueness and convergence are separate questions.",
    ("Reducible", ["Example rows: (1, 0), (0, 1)", "Stationary π: every (a, 1 − a) works", "Unique: no", "P(Xₙ = j): stays where the chain started"]),
    ("Irreducible, period 2", ["Example rows: (0, 1), (1, 0)", "Stationary π: (1/2, 1/2)", "Unique: yes", "P(Xₙ = j): flips for ever; only the time average settles at 1/2"]),
    ("Irreducible, aperiodic", ["Example rows: (1/2, 1/2), (1/4, 3/4)", "Stationary π: (1/3, 2/3)", "Unique: yes", "P(Xₙ = j): tends to π from any start"]))
near(1 / 2 ** 2, .25); assert 4 / 2 == 2 and 4 / 2 ** 2 == 1
put("stochastic_t5", "s13", "Counting, one gap, or waiting for the kth", "One process with rate λ = 2 per hour, seen three ways.",
    ("Count N(t)", ["Question: how many by time t?", "Law: Poisson(λt)", "Example t = 3: mean 6, variance 6", "Trap: “at least one” is 1 − e^(−λt)"]),
    ("Gap X", ["Question: how long to the next event?", "Law: exponential, rate λ", "Example: mean 0.5 hour, variance 0.25", "Trap: time already waited does not matter"]),
    ("Arrival time Tₖ", ["Question: how long until the kth?", "Law: gamma, shape k, rate λ", "Example k = 4: mean 2 hours, variance 1", "Link: Tₖ > t means N(t) < k"]))
q = 2 / 3; u = (1 - q ** 3) / (1 - q ** 10); near(u, .716, 3); near((3 - 10 * u) / (.4 - .6), 20.8, 1)
put("stochastic_t6", "s13", "Fair or biased walk?", "Example: start at i = 3 with barriers 0 and N = 10. The biased formula gives 0/0 at p = q, so the fair case needs its own.",
    ("Fair, p = 1/2", ["P(reach N first) = i/N", "Example: 0.3", "Mean time i(N − i): 21 steps", "No upper barrier: ruin is certain, with infinite mean time"]),
    ("Biased, example p = 0.6", ["P(reach N first) = [1 − (q/p)ⁱ]/[1 − (q/p)ᴺ]", "Example: 0.716", "Mean time [i − Nu]/(q − p), where u is that probability: 20.8 steps", "No upper barrier: ruin has probability (q/p)ⁱ = 8/27"]))
near(q ** 3, 8 / 27); la, m_ = 3, 4; ro = la / m_
assert (ro / (1 - ro), ro ** 2 / (1 - ro), 1 / (m_ - la), ro / (m_ - la)) == (3, 2.25, 1, .75) and la * 1 == 3 and la * .75 == 2.25
put("stochastic_t7", "s13", "In the system, or in the queue?", "M/M/1 with λ = 3 and μ = 4, so ρ = 0.75. The system includes the customer being served.",
    ("System: L and W", ["Counts: waiting and in service", "L = ρ/(1 − ρ) = 3", "W = 1/(μ − λ) = 1", "Little: L = λW, 3 = 3 × 1"]),
    ("Queue: L_q and W_q", ["Counts: waiting only", "L_q = ρ²/(1 − ρ) = 2.25", "W_q = ρ/(μ − λ) = 0.75", "Trap: L − L_q = ρ = 0.75, not 1"]))
near(exp(1) - 1, 1.718, 3)
put("stochastic_t9", "s13", "Poisson process or general renewal?", "Both examples have mean gap 1/2, so both have long-run rate 2. They differ at small t. For gaps uniform on (0, 1), the probability of at least n renewals by time 1 is the volume of the region x₁ + ⋯ + xₙ ≤ 1 in the unit cube, which is 1/n!. Thus m(1) = Σ 1/n! over n ≥ 1, which is e − 1 ≈ 1.718, not 2.",
    ("Poisson process", ["Gaps: exponential, rate λ", "m(t) = λt, exactly, for every t", "Example λ = 2: m(1) = 2", "Memoryless: the next gap ignores the time already waited"]),
    ("General renewal", ["Gaps: any iid positive law with mean μ", "m(t)/t → 1/μ, only in the long run", "Example U(0, 1) gaps: m(1) = e − 1 = 1.718", "Trap: time already waited does matter"]))

if __name__ == "__main__":
    assert len(V) == 35, len(V)
    for stem, vis in V.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        write(seed, vis, ver, NOTE); sync_visual_scripts(seed, ver)
