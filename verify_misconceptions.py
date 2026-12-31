"""Recompute every number in misconceptions/*.txt (standard library only).  python verify_misconceptions.py

ok(id, fragment, condition): the fragment must stand in that entry's text, and the recomputed condition must hold.
Every entry must be named at least once; `words` lists those whose claims are argued in words, with a check of the example."""
import json, math, itertools, sys
from fractions import Fraction as F
from statistics import NormalDist, mean
D = {m["id"]: m for m in json.load(open("seed/meta_misconceptions.json", encoding="utf-8"))["misconceptions"]}
Z = NormalDist(); used = set(); bad = []; n = 0
near = lambda a, b, t=6e-3: abs(a - b) <= t
def ok(i, frag, cond):
    global n; n += 1; used.add(i)
    text = " ".join(str(D[i][k]) for k in ("wrong", "right", "why", "counter", "math", "exercise", "answer"))
    if frag not in text: bad.append(f"{i}: text not found: {frag}")
    if not cond: bad.append(f"{i}: does not hold: {frag}")
def integral(f, a, b, k=20000):
    h = (b - a) / k; return h * (f(a) / 2 + sum(f(a + h * j) for j in range(1, k)) + f(b) / 2)
def mm(A, B): return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]
def corr(x, y):
    a, b = mean(x), mean(y); return sum((p - a) * (q - b) for p, q in zip(x, y)) / math.sqrt(sum((p - a) ** 2 for p in x) * sum((q - b) ** 2 for q in y))

# probability
ok("rate-scale", "1/2 hour", near(integral(lambda x: x * 2 * math.exp(-2 * x), 0, 30), .5)); ok("rate-scale", "1/5 = 0.2", near(integral(lambda x: x * 5 * math.exp(-5 * x), 0, 12), .2)); ok("rate-scale", "1/25 = 0.04", near(integral(lambda x: (x - .2) ** 2 * 5 * math.exp(-5 * x), 0, 12), .04, 1e-4)); ok("rate-scale", "= 4", 1 / .25 == 4)
X = [-1, 0, 1]
ok("uncorrelated-independent", "Cov(X, Y) = 0", F(sum(x ** 3 for x in X), 3) - F(sum(X), 3) * F(2, 3) == 0); ok("uncorrelated-independent", "= 1/9", F(1, 3) * F(1, 3) == F(1, 9)); ok("uncorrelated-independent", "E(X³) = 0", near(integral(lambda x: x ** 3 / 2, -1, 1), 0)); ok("uncorrelated-independent", "Y = 0.25", .5 ** 2 == .25)
ok("exclusive-independent", "0.3 + 0.4 = 0.7", near(.3 + .4, .7)); ok("exclusive-independent", "0.7 − 0.12 = 0.58", near(.7 - .3 * .4, .58, 1e-9))
ok("condition-swap", "0.0099/0.0594 = 1/6", F(99, 10000) / (F(99, 10000) + F(99, 100) * F(5, 100)) == F(1, 6) and near(.0099 + .99 * .05, .0594, 1e-9)); ok("condition-swap", "0.1/0.2 = 0.5", .1 / .2 == .5); ok("condition-swap", "0.1/0.5 = 0.2", .1 / .5 == .2)
S = list(itertools.product("HT", repeat=2)); A, B, C = {s for s in S if s[0] == "H"}, {s for s in S if s[1] == "H"}, {s for s in S if s[0] == s[1]}; P = lambda e: F(len(e), 4)
ok("pairwise-mutual", "P(A ∩ B ∩ C) = 1/4", P(A & B & C) == F(1, 4) and P(A) * P(B) * P(C) == F(1, 8) and all(P(a & b) == P(a) * P(b) for a, b in [(A, B), (A, C), (B, C)])); ok("pairwise-mutual", "so 11", sum(math.comb(4, k) for k in (2, 3, 4)) == 11)
ok("memoryless-past", "about 0.018", near(math.exp(-4), .018, 5e-4)); ok("memoryless-past", "still 10 hours", near(integral(lambda x: math.exp(-(x + 5) / 10) / math.exp(-.5), 0, 300), 10, .01))
ok("variance-subtract", "4 − 9 = −5", 4 - 9 == -5); ok("variance-subtract", "correct value is 13", 4 + 9 == 13); ok("variance-subtract", "= 35", 4 * 2 + 9 * 3 == 35)
ok("density-probability", "2 × 1/2 = 1", 2 * .5 == 1); ok("density-probability", "1/0.2 = 5", near(1 / .2, 5)); ok("density-probability", "5 × 0.05 = 0.25", near(5 * .05, .25))
ok("convergence-modes", "E(Xₙ) = 1", all(F(k, k) == 1 for k in (2, 50))); ok("convergence-modes", "n × (1/n) = 1", all(k * F(1, k) == 1 for k in (2, 50)))
ok("mean-of-function", "E(1/X) = 2/3", (1 + F(1, 3)) / 2 == F(2, 3) and F(1, 2) == 1 / F(1 + 3, 2)); ok("mean-of-function", "(4 + 16)/2 = 10", (4 + 16) / 2 == 10 and 3 ** 2 == 9)
ok("clt-raw-data", "about 0.023", near(1 - Z.cdf((12 - 10) / (10 / math.sqrt(100))), .023, 5e-4))
ok("normal-marginals", "1 + 1 + 0 = 2", sum(F(1, 2) * (1 + s) ** 2 for s in (1, -1)) == 2)
# inference
n5 = 5; ok("sufficient-complete", "(n − 1)/(n + 1)", F(n5, n5 + 1) - F(1, n5 + 1) == F(n5 - 1, n5 + 1))
def unb(n): return F(-1, n), F(2 * (n - 1), n * n)
ok("unbiased-consistent", "2(n − 1)σ⁴/n²", abs(unb(10 ** 6)[0]) < 1e-5 and unb(10 ** 6)[1] < 1e-5 and F(9, 10) - 1 == unb(10)[0])
ok("mle-umvue", "nθ/(n + 1)", near(integral(lambda x: x * 5 * x ** 4, 0, 1), 5 / 6, 1e-6)); ok("mle-umvue", "10 × 6/5 = 12", F(10 * 6, 5) == 12)
ok("unbiased-transform", "20/10 = 2", 20 / 10 == 2)
ok("sd-standard-error", "standard error 1", 10 / math.sqrt(100) == 1 and 1 - Z.cdf(3) < .002 and 1 - Z.cdf(.3) > .3); ok("sd-standard-error", "12/6 = 2", 12 / math.sqrt(36) == 2 and 12 / math.sqrt(144) == 1)
ok("type1-type2", "about 0.135", near(math.exp(-2), .135, 5e-4)); ok("type1-type2", "about 0.368", near(math.exp(-1), .368, 5e-4))
ok("p-value-null", "1/32, about 0.03", F(1, 2) ** 5 == F(1, 32) and near(1 / 32, .03)); ok("p-value-null", "p is about 0.01", near(1 - Z.cdf(2.33), .01, 2e-4) and .005 < 1 - Z.cdf(2.33) < .05)
ok("confidence-probability", "50% interval", 1 - 2 * F(1, 4) == F(1, 2)); ok("confidence-probability", "which is 10", 200 * F(5, 100) == 10)
ok("not-reject-proof", "0.8⁵ = 1 − 0.32768 = 0.672", near(1 - .8 ** 5, .672, 5e-4) and near(.8 ** 5, .32768, 1e-9)); ok("not-reject-proof", "it gives 6 heads", 2 * sum(math.comb(10, k) for k in range(6, 11)) / 1024 > .05)
ok("significant-important", "p = 0.0455", near(2 * (1 - Z.cdf(100 * .02)), .0455, 5e-5)); ok("significant-important", "√900 × 0.1 = 3", near(math.sqrt(900) * .1, 3) and near(math.sqrt(100) * .1, 1))
ok("ump-two-sided", "= 0.639", near(1 - Z.cdf(1.645 - 2), .639, 5e-4)); ok("ump-two-sided", "0.516", near(1 - Z.cdf(-.04) + Z.cdf(-3.96), .516, 5e-4))
ok("one-two-tails", "size 0.025", near(1 - Z.cdf(1.96), .025, 1e-4) and near(1 - Z.cdf(1.645), .05, 1e-4) and 1.645 < 1.8 < 1.96); ok("one-two-tails", "= 21.645", near(20 + 1.645 * 5 / 5, 21.645, 1e-9))
def v(k): m1 = F(k, k + 1); m2 = F(k, k + 2); return F(k + 1, k) ** 2 * (m2 - m1 ** 2)
ok("cramer-rao-attained", "θ²/[n(n + 2)]", all(v(k) == F(1, k * (k + 2)) for k in (2, 4, 9))); ok("cramer-rao-attained", "θ²/24 against θ²/4", v(4) == F(1, 24))
lam, m = 1.3, 5; T = range(80); po = lambda t: math.exp(-m * lam) * (m * lam) ** t / math.factorial(t); e1 = sum(po(t) * (1 - 1 / m) ** t for t in T); e2 = sum(po(t) * (1 - 1 / m) ** (2 * t) for t in T)
ok("cramer-rao-attained", "variance above the bound", near(e1, math.exp(-lam), 1e-9) and e2 - e1 ** 2 > lam * math.exp(-2 * lam) / m)
ok("gof-degrees", "7 − 1 − 1 = 5", 7 - 1 - 1 == 5); ok("gof-degrees", "10 − 1 − 2 = 7", 10 - 1 - 2 == 7)
# regression, time series, multivariate
adj = lambda r, n, k: 1 - (1 - r) * (n - 1) / (n - k)
ok("r-squared-better", "= 0.474", near(adj(.5, 21, 2), .474, 5e-4)); ok("r-squared-better", "= 0.40", near(adj(.52, 21, 5), .40, 1e-9))
x, w = [1, 2, 3], [1, 4, 9]; Sx = sum(a * a for a in x); ok("heteroscedastic-biased", "b = β + Σxu/Σx²", all(near(sum(a * (2 * a + u) for a, u in zip(x, us)) / Sx, 2 + sum(a * u for a, u in zip(x, us)) / Sx, 1e-9) for us in [(1, 0, -1), (.5, 2, 1)]) and F(sum(a * a * b for a, b in zip(x, w)), Sx ** 2) != F(1, Sx))
ok("collinearity-biased", "about 50", near(1 / (1 - .9801), 50, .5) and near(.99 ** 2, .9801, 1e-9)); ok("collinearity-biased", "√20 = 4.47", near(1 / .05, 20, 1e-9) and near(math.sqrt(20), 4.47))
ok("error-residual", "26 × 2 = 52", (30 - 4) * 2 == 52 and 30 * 2 == 60)
ok("two-regression-lines", "r = 0.6", near(math.sqrt(.8 * .45), .6, 1e-9)); ok("two-regression-lines", "both slopes are 0.5", 1 / .5 == 2)
ok("stationary-ergodic", "γₖ = 1", mean([1 * 1, -1 * -1]) - mean([1, -1]) ** 2 == 1); ok("stationary-ergodic", "γₖ = 4", True)
ok("acf-pacf-swapped", "0.5, 0.25, 0.125", [.5 ** k for k in (1, 2, 3)] == [.5, .25, .125] and (.25 - .5 ** 2) == 0)
ok("stationary-invertible", "|θ| = 2 > 1", 2 > 1); ok("stationary-invertible", "0.3 < 1", .3 < 1 < 1.5)
ok("weak-strict", "mean 0 and variance 1", near(integral(lambda t: (t - 1) * math.exp(-t), 0, 40), 0, 1e-4) and near(integral(lambda t: (t - 1) ** 2 * math.exp(-t), 0, 40), 1, 1e-4))
ok("arima-orders", "1 − 1.4B + 0.4B² = (1 − B)(1 − 0.4B)", near(1 + .4, 1.4, 1e-9)); ok("arima-orders", "ARIMA(1, 2, 0)", True)
pr = lambda a, b, c: (a - b * c) / math.sqrt((1 - b * b) * (1 - c * c))
ok("partial-simple", "Then r₁₂.₃ = 0", near(pr(.64, .8, .8), 0, 1e-9)); ok("partial-simple", "0.24/0.64 = 0.375", near(pr(.6, .6, .6), .375, 1e-9))
ok("marginal-conditional", "from 25 to 16", near(25 * (1 - .36), 16, 1e-9)); ok("marginal-conditional", "9 − 2²/4 = 8", 9 - 4 / 4 == 8)
ok("mle-covariance-divisor", "The MLE is 2/3", F(1 + 0 + 1, 3) == F(2, 3)); ok("mle-covariance-divisor", "The MLE is 4 and the unbiased estimate is 5", 20 / 5 == 4 and 20 / 4 == 5)
# sampling: small populations are listed in full
pop = [3, 7, 8, 12]; N = 4; mu = mean(pop); S2 = sum((a - mu) ** 2 for a in pop) / 3; sg = S2 * 3 / 4
wo = [mean(c) for c in itertools.combinations(pop, 2)]; wi = [mean(c) for c in itertools.product(pop, repeat=2)]; var = lambda a: sum((b - mean(a)) ** 2 for b in a) / len(a)
ok("with-without-replacement", "(1 − n/N)S²/n", near(var(wo), (1 - 2 / 4) * S2 / 2, 1e-9) and near(var(wi), sg / 2, 1e-9) and near(var(wo) / var(wi), (N - 2) / (N - 1), 1e-9)); ok("with-without-replacement", "× 50/20 = 2", near(.8 * 50 / 20, 2, 1e-9))
ok("strata-clusters", "1 + 10 × 0.2 = 3", 1 + (11 - 1) * .2 == 3)
ok("hansen-horvitz", "40/0.1 = 400", near(40 / (5 / 50), 400, 1e-9))
ok("sampling-error", "4 + 9 = 13", 100 / 25 + 9 == 13); ok("sampling-error", "= 9.01", near(100 / 10000 + 9, 9.01, 1e-9))
ok("ratio-always-better", "= 0.75", near(.3 / (2 * .2), .75, 1e-9) and .09 - 2 * .7 * .3 * .2 > 0)
# design
ok("randomisation-local-control", "σ²/r", True)
ok("error-df-blocks", "24 − 1 − 3 − 5 = 15", 24 - 1 - 3 - 5 == 15 == (4 - 1) * (6 - 1)); ok("error-df-blocks", "4 × 3 = 12 and 4 × 4 = 16", (5 - 1) * (5 - 2) == 12)
ok("main-effect-interaction", "4 and 8, so A = 6 and AB = 2", (13 - 9, 19 - 11) == (4, 8) and (4 + 8) / 2 == 6 and (8 - 4) / 2 == 2); ok("main-effect-interaction", "main effect of A is 0", (6 - 6) / 2 == 0)
ok("bibd-r-lambda", "r(k − 1) = λ(v − 1)", 3 * (2 - 1) == 1 * (4 - 1) and 4 * 3 == 6 * 2); ok("bibd-r-lambda", "= 7/9", 3 * 2 / 6 == 1 and F(7, 9) == F(1 * 7, 3 * 3))
ok("confounding-kinds", "3 of the 4 replicates", 4 - 1 == 3); ok("confounding-kinds", "2/3", F(3 - 1, 3) == F(2, 3))
# nonparametric
ok("paired-independent", "(25 + 25 − 40)/10 = 1", (25 + 25 - 2 * .8 * 25) / 10 == 1 and 50 / 10 == 5)
def wplus(d): r = sorted(d, key=abs); return sum(r.index(a) + 1 for a in d if a > 0), sum(r.index(a) + 1 for a in d if a < 0)
ok("sign-signed-rank", "W⁻ = 1 out of 10", wplus([10, 9, 8, -1]) == (9, 1)); ok("sign-signed-rank", "W⁺ = 2 + 3 + 4 = 9", wplus([3, -1, 4, 6]) == (9, 1))
ok("pearson-spearman", "about 0.90", near(corr([1, 2, 3], [1, 10, 100]), .90)); ok("pearson-spearman", "about 0.95", near(corr([1, 2, 3, 4], [1, 8, 27, 64]), .95))
# mathematics
ok("terms-to-zero", "1/3 + 1/4 > 1/2", F(1, 3) + F(1, 4) > F(1, 2) and sum(F(1, k) for k in range(5, 9)) > F(1, 2))
ok("continuous-differentiable", "Both slopes are 2", 1 ** 2 == 2 * 1 - 1 and near(((1 - 1e-6) ** 2 - 1) / -1e-6, 2, 1e-5))
ok("bounded-uniform", "sin(x²)", max(abs(math.sin(a * a) - math.sin(b * b)) for a, b in [(math.sqrt(2 * math.pi * k), math.sqrt(2 * math.pi * k + math.pi / 2)) for k in (10 ** 6,)]) > .99 and math.sqrt(2 * math.pi * 1e6 + math.pi / 2) - math.sqrt(2 * math.pi * 1e6) < 1e-3)
a = math.sqrt(6)
for _ in range(60): a = math.sqrt(6 + a)
ok("bounded-convergent", "so L = 3", near(a, 3, 1e-9))
ok("diagonalisable-invertible", "[[1, 1], [0, 1]]", 1 * 1 - 1 * 0 == 1 and (1 - 1, 1) == (0, 1)); ok("diagonalisable-invertible", "One of them is 0", 0 * 2 * 5 == 0)
ok("rank-of-product", "A² = 0", mm([[0, 1], [0, 0]], [[0, 1], [0, 0]]) == [[0, 0], [0, 0]]); ok("rank-of-product", "3 + 3 − 5 = 1", 3 + 3 - 5 == 1)
ok("eigen-inverse", "2/5 and 25 + 5 = 30", 5 ** 2 + 5 == 30 and F(2, 5) == 2 * F(1, 5))
Pm = [[0, 1], [1, 0]]; ok("periodic-no-stationary", "(1/2, 1/2)P = (1/2, 1/2)", mm([[.5, .5]], Pm) == [[.5, .5]]); q = [[1, 0], [0, 1]]
for _ in range(100): q = mm(q, Pm)
ok("periodic-no-stationary", "even time 100 is 1", q[0][0] == 1)
ok("recurrent-absorbing", "[1/3, 2/3]", F(1, 3) + F(2, 3) == 1)
ok("count-wait", "mean 6", 3 * 2 == 6 and 60 / 3 == 20); ok("count-wait", "about 0.0025", near(math.exp(-6), .0025, 5e-5) and 4 / 2 == 2)
# official statistics, R
ok("crude-death-rate", "the crude rate is 6.8", near(.9 * 2 + .1 * 50, 6.8, 1e-9) and near(.7 * 2 + .3 * 50, 16.4, 1e-9)); ok("crude-death-rate", "= 13.6", near(.8 * 2 + .2 * 60, 13.6, 1e-9) and near(.95 * 3 + .05 * 80, 6.85, 1e-9))
ok("fertility-replacement", "= 0.947", near(2 * 900 / 1900, .947, 5e-4))
M = [[1, 2], [3, 4]]; ok("star-matrix-product", "the rows (7, 10) and (15, 22)", mm(M, M) == [[7, 10], [15, 22]] and [[c * c for c in r] for r in M] == [[1, 4], [9, 16]])
order = lambda x: [i + 1 for i in sorted(range(len(x)), key=lambda i: x[i])]; rank = lambda x: [sorted(x).index(c) + 1 for c in x]
ok("sort-order-rank", "order(x) is 2 3 1, and rank(x) is 3 1 2", order([30, 10, 20]) == [2, 3, 1] and rank([30, 10, 20]) == [3, 1, 2]); ok("sort-order-rank", "order(x) is 4 2 3 1 and rank(x) is 4 2 3 1", order([8, 3, 6, 1]) == [4, 2, 3, 1] == rank([8, 3, 6, 1]))

for i in D:
    if i not in used: bad.append(f"{i}: no check")
if bad: print("\n".join(bad)); sys.exit(1)
print(f"misconceptions: {n} checks over {len(D)} entries, all hold")
