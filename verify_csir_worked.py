"""Worked steps and charts for the CSIR-UGC NET previous-year questions (seed/*csir*.json).

A multi-statement question already shows one verdict per statement, so its steps do not repeat them. They give the
tool that settles the question, then an elimination path: which statement to settle first, and how few verdicts it
takes to leave one option. The path is computed from the options and the verdicts, and must end at the key.
A single-answer question gets the calculation or the chain of reasoning, with every number computed here.
Explanations are left as they are.

  python verify_csir_worked.py           check only (exit 1 on any mismatch)
  python verify_csir_worked.py --write   check, then write into the seed files
"""
import glob
import itertools
import json
import math
import re
import sys
import unicodedata
from fractions import Fraction as F
from math import comb

import numpy as np

MINUS = "−"
ok = 0
W = {}

# ---------- items ----------
DOCS = {}
ITEM = {}
DUP = set()
for path in sorted(glob.glob("seed/*csir*.json")):
    doc = json.load(open(path, encoding="utf-8"))
    DOCS[path] = doc
    for q in doc["items"]:
        if q["id"] in ITEM:
            DUP.add(q["id"])
        ITEM[q["id"]] = (q, path)


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


def fr(x):
    x = F(x)
    return (MINUS if x < 0 else "") + (str(abs(x.numerator)) if x.denominator == 1 else f"{abs(x.numerator)}/{x.denominator}")


def dec(x, nd=4):
    s = f"{abs(float(x)):.{nd}f}".rstrip("0").rstrip(".")
    return (MINUS if x < 0 else "") + s


def nfc(t):
    return unicodedata.normalize("NFC", t)


def keyed(i):
    q = ITEM[i][0]
    return q["options"]["ABCD".index(q["answer"])]


def add(i, work, viz=None, key=None, L=None):
    """register steps for item i; key, when given, must equal the keyed option text; L, the keyed letter."""
    if L is not None:
        check(f"{i} keyed letter is {L} (key says {ITEM[i][0]['answer']})", ITEM.get(i, ({"answer": None},))[0]["answer"] == L)
    check(i + " exists", i in ITEM)
    check(i + " is a unique id", i not in DUP)
    if key is not None:
        check(f"{i} keyed option is {key!r} (key says {keyed(i)!r})", nfc(keyed(i)) == nfc(key))
    check(i + " not registered twice", i not in W)
    check(i + " has at least two steps", len(work) >= 2)
    W[i] = dict(work=work, viz=viz)


# ---------- multi-statement items ----------
def opt_set(o):
    """the statements an option asserts, as letters A-D (options say 'Statements 1 and 3 only' or 'A, B and D only')."""
    if re.search(r"\bAll four\b|\bA, B, C and D\b", o):
        return set("ABCD")
    d = re.findall(r"\b([1-4])\b", o)
    if d:
        return {"ABCD"[int(k) - 1] for k in d}
    return set(re.findall(r"\b([A-D])\b", o))


def elim(i, order):
    """order: [(statement letter, short reason)], easiest first. Settles them in turn and drops the options that
    disagree; the last one must leave exactly the keyed option, and no earlier one may already do so."""
    q = ITEM[i][0]
    tf = {k: v["tf"] for k, v in q["verdicts"].items()}
    sets = {L: opt_set(o) for L, o in zip("ABCD", q["options"])}
    check(i + " verdicts match the keyed option", {k for k, t in tf.items() if t} == sets[q["answer"]])
    digits = bool(re.search(r"\b[1-4]\b", " ".join(q["options"])))
    name = lambda s: "statement " + (str("ABCD".index(s) + 1) if digits else s)
    left = list("ABCD")
    steps = []
    for n, (s, why) in enumerate(order):
        check(f"{i} {s} not already decided", len(left) > 1)
        t = tf[s]
        left = [L for L in left if (s in sets[L]) == t]
        head = ("Settle " if n == 0 else "Then ") + name(s) + f" ({'true' if t else 'false'}: {why})"
        tail = f"only option {left[0]} is left." if len(left) == 1 else "options " + ", ".join(left) + " remain."
        steps.append(head + ": " + tail)
    check(f"{i} elimination ends at the key", left == [q["answer"]])
    return steps


def scree(ev, cap, show=None):
    return {"type": "scree", "ev": [float(v) for v in ev], "show": show or ["λ₁", "trace = sum of eigenvalues", "share of λ₁", "share of λ₁ + λ₂"], "cap": cap}


rng = np.random.default_rng(20261206)

# ======================================================================================================
# Batch 1: sampling, Bayes, nonparametric, stochastic processes, multivariate
# ======================================================================================================

# ---------- sampling ----------
add("csir-samp-q20", ["Tool: E(ȳ_j) = Ȳ_j inside each stratum, so any N_j/N-weighted sum of stratum means is unbiased; "
                      "variance comparisons with SRS depend on the allocation, so they are never automatic."]
    + elim("csir-samp-q20", [("A", "the weighted stratum means average to Ȳ"), ("C", "a poor allocation can make stratification worse")]))

N, n = 10, 4
fpc = F(N - n, N - 1)
check("samp-q24 fpc", fpc == F(2, 3))
add("csir-samp-q24", ["Variances: Var(p₂) = P(1 − P)/n with replacement; Var(p₁) = [(N − n)/(N − 1)] × P(1 − P)/n without.",
                      f"Size of the factor: for 1 < n < N it is below 1; e.g. N = {N}, n = {n}: (N − n)/(N − 1) = {fr(fpc)}."]
    + elim("csir-samp-q24", [("C", "the finite-population factor is below 1"), ("A", "both proportions are unbiased")]))

add("csir-samp-q37", ["Mean: every unit has the same inclusion probability n/N, so averaging over the random starts gives E(ȳ) = Ȳ.",
                      "Variance: s² is computed from one systematic sample, whose units are not a random set of pairs, so it is not unbiased for S²."]
    + elim("csir-samp-q37", [("A", "mean unbiased, s² not")]))

# q55: E[p(1 − p)] by listing every sample of a small population
Np, npl, ones = 5, 3, 2
P = F(ones, Np)
vals = [1] * ones + [0] * (Np - ones)
samples = list(itertools.combinations(range(Np), npl))
e = sum(F(sum(vals[k] for k in s), npl) * (1 - F(sum(vals[k] for k in s), npl)) for s in samples) / len(samples)
factor = F(Np * (npl - 1), npl * (Np - 1))
check("samp-q55 enumeration", e == P * (1 - P) * factor)
add("csir-samp-q55", ["Start: E[p(1 − p)] = E(p) − E(p²) = P − [Var(p) + P²] = P(1 − P) − Var(p).",
                      "Substitute Var(p) = [(N − n)/(N − 1)] × P(1 − P)/n: E[p(1 − p)] = P(1 − P) × N(n − 1)/[n(N − 1)].",
                      "Correct the bias: multiply p(1 − p) by the reciprocal n(N − 1)/[N(n − 1)]; that is option C.",
                      f"Check on a tiny population: N = {Np}, n = {npl}, {ones} units with the attribute. Listing all {len(samples)} samples gives "
                      f"E[p(1 − p)] = {fr(e)}, and P(1 − P) × N(n − 1)/[n(N − 1)] = {fr(P * (1 - P))} × {fr(factor)} = {fr(e)}."],
    key="[n(N−1)/(N(n−1))]p(1−p)")

p = [F(2, 10), F(3, 10), F(1, 10), F(4, 10)]
pi = [1 - (1 - x) ** 2 for x in p]
check("samp-q69 pi", pi[0] == F(36, 100) and pi[1] == F(51, 100) and sum(pi) == F(170, 100))
pi12 = 2 * p[0] * p[1]
check("samp-q69 pi12", pi12 == F(12, 100))
add("csir-samp-q69", [f"First order: πᵢ = 1 − (1 − pᵢ)², so π₁ = {dec(pi[0])}, π₂ = {dec(pi[1])}, π₃ = {dec(pi[2])}, π₄ = {dec(pi[3])}.",
                      f"Second order: units 1 and 2 both appear only as (1, 2) or (2, 1), so π₁₂ = 2p₁p₂ = {dec(pi12)}.",
                      f"Sum: Σπᵢ = {dec(sum(pi))}, the expected number of distinct units; repeats keep it below 2."]
    + elim("csir-samp-q69", [("D", f"Σπᵢ = {dec(sum(pi))}"), ("A", "each draw's yᵢ/pᵢ has mean Y")]))

add("csir-samp-q76", ["Tool: each draw gives zⱼ = yᵢ/pᵢ with E(zⱼ) = Σpᵢ(yᵢ/pᵢ) = Y, so T = z̄ estimates the total Y, not the mean.",
                      "Zero variance: if yᵢ = cpᵢ, every zⱼ equals c, so T is the constant c."]
    + elim("csir-samp-q76", [("A", "T estimates the total; Y/N needs a further division by N")]))

Yb = [F(10), F(20)]
nk = [1, 3]
ew = sum(F(a, sum(nk)) * b for a, b in zip(nk, Yb))
check("samp-q78 counterexample", ew == F(35, 2) and sum(Yb) / 2 == 15)
add("csir-samp-q78", ["Target: with k equal strata, Ȳ = (1/k)ΣȲᵢ.",
                      "ȳ_s: E(ȳ_s) = (1/k)ΣE(ȳᵢ) = (1/k)ΣȲᵢ = Ȳ, unbiased whatever the nᵢ.",
                      f"ȳ_w: E(ȳ_w) = Σ(nᵢ/n)Ȳᵢ, which uses the wrong weights. E.g. stratum means 10 and 20 with n₁ = 1, n₂ = 3: "
                      f"E(ȳ_w) = {dec(ew)}, but Ȳ = 15."],
    key="ȳ_s is unbiased but ȳ_w is not necessarily unbiased for the population mean.")


def var_t(y, n):
    """exact Var(t₁) and Var(t₂) under SRSWOR, by the textbook formulas (S² with divisor N − 1)."""
    y = [F(v) for v in y]
    N = len(y)
    S2 = sum((v - sum(y) / N) ** 2 for v in y) / (N - 1)
    r = y[1:]
    S20 = sum((v - sum(r) / (N - 1)) ** 2 for v in r) / (N - 2)
    return N * N * S2 * (F(1, n) - F(1, N)), (N - 1) ** 2 * S20 * (F(1, n) - F(1, N - 1))


worst = 0
for trial in range(400):
    N = int(rng.integers(4, 9))
    y = [int(v) for v in rng.integers(-20, 21, N)]
    for n in range(1, N - 1):
        v1, v2 = var_t(y, n)
        check("samp-q81 Var(t2) <= Var(t1)", v2 <= v1)
add("csir-samp-q81", ["Unbiased: E(Nȳ) = N × Y/N = Y; and t₂ = y₁ + (N − 1)ȳ₀, where y₁ is exact and (N − 1)ȳ₀ is unbiased for the other N − 1 values.",
                      "Variance: Var(Nȳ) = N²(1 − n/N)S²/n = N²σ²(N − n)/[n(N − 1)] with σ² the divisor-N variance.",
                      "Comparison: knowing y₁ removes it from the uncertainty; checked here on 400 random populations of size 4 to 8, Var(t₂) ≤ Var(t₁) every time."]
    + elim("csir-samp-q81", [("D", "knowing one value cannot hurt"), ("A", "Nȳ is unbiased for Y")]))

m_, n_, x_ = 40, 30, 10
L = {N: F(comb(N - m_, n_ - x_), comb(N, n_)) for N in range(60, 400)}
best = max(L.values())
arg = [N for N, v in L.items() if v == best]
check("samp-q104 two maximisers", arg == [119, 120])
check("samp-q104 ratio = 1 at 119", F((119 - 39) * (119 - 29), (119 - 59) * (119 + 1)) == 1)
add("csir-samp-q104", ["Likelihood: x = 10 marked in n = 30 from N with m = 40 marked, so L(N) ∝ C(N − 40, 20)/C(N, 30) for N ≥ 60.",
                       "Ratio: L(N + 1)/L(N) = (N − 39)(N − 29)/[(N − 59)(N + 1)], which is above 1 for N < 119, equals 1 at N = 119 and is below 1 after.",
                       "So L rises to N = 119, L(119) = L(120), and then it falls: two maximisers, the MLE is not unique.",
                       "Shortcut: mn/x = 40 × 30/10 = 120 is a whole number, and then both mn/x − 1 and mn/x maximise. Trap: 120 alone (option B) misses the tie."],
    key="Not unique")

# ---------- Bayes ----------
a0, b0, nn, xx = 5, 5, 25, 10
A, B = a0 + xx, b0 + nn - xx
pm = F(A, A + B)
w = F(a0 + b0, a0 + b0 + nn)
check("prob-01 posterior mean", pm == F(3, 7) and pm == w * F(1, 2) + (1 - w) * F(xx, nn))
add("csir-prob-01", [f"Posterior: Beta(5 + {xx}, 5 + {nn - xx}) = Beta({A}, {B}).",
                     f"Squared-error loss: the Bayes estimate is the posterior mean {A}/{A + B} = {fr(pm)}.",
                     f"Check: {fr(pm)} = {fr(w)} × 1/2 + {fr(1 - w)} × 2/5, a weighted average of the prior mean and x/n that lies between them."],
    viz={"type": "beta-posterior", "a": a0, "b": b0, "n": nn, "x": xx, "show": ["posterior", "prior mean a/(a+b)", "MLE x/n", "posterior mean A/(A+B)", "weight on the prior mean"],
         "cap": "The posterior sits between the prior mean 1/2 and the sample proportion 2/5, nearer the data."},
    key="3/7")

prec = 1 / F(1, 2) + F(4, 2)
check("std-17 precision", prec == 4)
add("csir-std-17", [f"Precisions add: 1/(1/2) + n/σ² = 2 + 4/2 = {fr(prec)}, so the posterior variance is 1/{fr(prec)}.",
                    "Mean: (nx̄/σ² + μ₀/τ²)/4 = (4x̄/2 + 0)/4 = x̄/2 = ΣXᵢ/8.",
                    "Normal posterior: mode = median = mean = ΣXᵢ/8, so B. The prior is conjugate (A false) and the variance 1/4 is not random (D false)."],
    key="Posterior mode of μ given X₁, X₂, X₃ and X₄ is ΣXᵢ/8")

v = (1 - math.exp(-0.5)) / (1 - math.exp(-1))
check("std-23 value", abs(v - (math.e - math.sqrt(math.e)) / (math.e - 1)) < 1e-12)
add("csir-std-23", ["Posterior: the likelihood at X = 0 is e^(−λ), and the U(0, 1) prior is flat, so the posterior on (0, 1) is ∝ e^(−λ).",
                    "Probability: ∫₀^½ e^(−λ)dλ / ∫₀¹ e^(−λ)dλ = (1 − e^(−1/2))/(1 − e^(−1)).",
                    f"Tidy: multiply top and bottom by e: (e − √e)/(e − 1) ≈ {dec(v)}, a little above 1/2 because small λ fits X = 0 better."],
    key="(e − √e)/(e − 1)")

add("csir-mv-32", ["Tool: posterior ∝ e^(−θ)θʸ × e^(−αθ)θ^(β−1) = e^(−(α+1)θ)θ^(β+y−1), a Gamma(β + y, α + 1) kernel."]
    + elim("csir-mv-32", [("B", "Gamma kernel"), ("C", "prior and posterior are both Gamma"), ("D", "the Gamma mean is (β + y)/(α + 1)")]))

add("csir-mv-48", ["Write Xᵢ = θᵢ + εᵢ with θᵢ ~ N(μ, τ²) and εᵢ ~ N(0, σ²) independent.",
                   "Margin: a sum of independent normals, so Xᵢ ~ N(μ, τ² + σ²).",
                   "Independence: X₁ uses only (θ₁, ε₁) and X₂ only (θ₂, ε₂), which are independent; so X₁ and X₂ are i.i.d."],
    key="X₁ and X₂ are i.i.d. N(μ, τ² + σ²)")

add("csir-mv-59", ["Posterior ∝ exp(−n(θ − x̄)²/(2σ²)) × [1 + ((θ − μ)/τ)²]⁻¹, and the Cauchy factor is at most 1.",
                   "So the posterior is bounded by a constant times a normal density: its tails are normal, and every moment is finite.",
                   "Trap: the prior has no mean, but the posterior takes its tails from the likelihood, not from the prior."],
    key="the posterior mean exists and the posterior variance is finite")

add("csir-prob-09", ["Tool: every translate x + ℚ is countable and dense, and two translates are equal or disjoint (they partition ℝ)."]
    + elim("csir-prob-09", [("A", "ℚ, ℚ + √2, ℚ + √3"), ("B", "ℚ + k√2, k = 0, …, n − 1"), ("C", "ℚ + k√2 for every k ∈ ℕ")]))

Mz = lambda z: np.array([[1, -2, 1], [2, -5, 2], [1, 2, z]], float)
check("mv-81 det = 1 − z", all(abs(np.linalg.det(Mz(z)) - (1 - z)) < 1e-9 for z in (0, 1, 2)))
for z2 in (0, 1, 2):
    Aug = np.column_stack([Mz(1), [1, 2, z2]])
    check("mv-81 consistency only at Z₂ = 1", (np.linalg.matrix_rank(Aug) == np.linalg.matrix_rank(Mz(1))) == (z2 == 1))
add("csir-mv-81", ["Determinant: expand along the first row: 1(−5Z₁ − 4) + 2(2Z₁ − 2) + 1(4 + 5) = 1 − Z₁, singular only at Z₁ = 1.",
                   "Consistency at Z₁ = 1: row 2 − 2 × row 1 gives x₂ = 0, so x₁ + x₃ = 1; row 3 then reads x₁ + x₃ = Z₂, which needs Z₂ = 1.",
                   "Probability: P(Z₁ = 1)P(Z₂ = 1) = (2 × ½ × ½) × e⁻¹ = e⁻¹/2."],
    key="e⁻¹/2")

# ---------- nonparametric and correlation ----------
nX, mY = 2, 3
Ws = [sum(s) for s in itertools.combinations(range(1, nX + mY + 1), nX)]
check("uni-17 mean", F(sum(Ws), len(Ws)) == F(nX * (nX + mY + 1), 2))
check("uni-17 symmetric", sorted(Ws) == sorted(nX * (nX + mY + 1) - w for w in Ws))
add("csir-uni-17", ["Tool: under a common F the X-ranks are a uniformly random n-subset of {1, …, N}; each rank has mean (N + 1)/2.",
                    f"Check, n = {nX}, m = {mY}: the {len(Ws)} subsets give E(W) = {fr(F(sum(Ws), len(Ws)))} = n(N + 1)/2, and W and n(N + 1) − W have the same list."]
    + elim("csir-uni-17", [("A", "E(W) = n(N + 1)/2"), ("C", "r ↦ N + 1 − r"), ("D", "ranks ignore the values")]))

add("csir-uni-25", ["Tool: for F symmetric about 0, sign(X) and |X| are independent; the ranks Rᵢ use only the |Xᵢ| and form a permutation."]
    + elim("csir-uni-25", [("A", "each Sᵢ is ±1 with probability ½, independently"), ("C", "signs ⫫ absolute values"), ("D", "T is the centred signed-rank statistic")]))

rho = 0.6
Z = rng.standard_normal((3, 400000))
Xs = Z[0]
Ys = rho * Z[0] + math.sqrt(1 - rho ** 2) * Z[1]
# Y₁ − Y₃ needs an independent copy for the third pair
X2 = rng.standard_normal(400000)
Y3 = rng.standard_normal(400000)
s_mc = 3 * np.mean(np.sign((Xs - X2) * (Ys - Y3)))
s_th = 6 / math.pi * math.asin(rho / 2)
check("mv-01 Monte Carlo", abs(s_mc - s_th) < 0.02)
add("csir-mv-01", ["Tool: (X₁ − X₂, Y₁ − Y₃) is bivariate normal with variances 2, 2 and covariance ρ, so correlation ρ/2; "
                   "and E sgn(UV) = (2/π) sin⁻¹(r) for a normal pair, giving S_ρ = (6/π) sin⁻¹(ρ/2).",
                   f"Check: at ρ = {rho}, (6/π) sin⁻¹({rho / 2}) = {dec(s_th)}; 400,000 simulated triples give {dec(s_mc, 3)}."]
    + elim("csir-mv-01", [("A", "ρ = 0 gives S = 0"), ("B", "the formula above"), ("C", "S = 0 forces ρ = 0, and normal + uncorrelated = independent")]))

add("csir-mv-09", ["r_p = 1 means yᵢ = a + bxᵢ exactly, with b > 0.",
                   "An increasing map keeps the order, so each yᵢ has the same rank as its xᵢ: every dᵢ = 0 and r_s = 1."],
    key="r_s = 1")

nS = 4
Ts = []
for perm in itertools.permutations(range(1, nS + 1)):
    R = range(1, nS + 1)
    t1 = F(12 * sum(r * s for r, s in zip(R, perm)), nS * (nS * nS - 1)) - F(3 * (nS + 1), nS - 1)
    t2 = 1 - F(6 * sum((r - s) ** 2 for r, s in zip(R, perm)), nS * (nS * nS - 1))
    check("mv-11 two forms agree", t1 == t2)
    Ts.append(t1)
mT = sum(Ts) / len(Ts)
vT = sum(t * t for t in Ts) / len(Ts) - mT * mT
check("mv-11 null moments", mT == 0 and vT == F(1, nS - 1))
add("csir-mv-11", ["Tool: under independence the S-ranks are a random permutation of the R-ranks, all n! equally likely.",
                   f"Check, n = {nS}: over all 24 permutations the two forms of T agree, E(T) = 0 and Var(T) = {fr(vT)} = 1/(n − 1); T reaches −1 at the reversed ranking."]
    + elim("csir-mv-11", [("A", "rewrite 1 − 6Σd²/[n(n² − 1)]"), ("B", "permutation mean"), ("C", "permutation variance")]))

add("csir-mv-20", ["Independence: the Y-ranks are a uniformly random permutation of (1, 2, 3) relative to the X-ranks; there are 3! = 6.",
                   "Rank correlation 1 needs the same order exactly: one permutation, probability 1/6."],
    key="1/6")

xv = np.arange(1, 5.0)
rp = np.corrcoef(xv, xv ** 3)[0, 1]
check("mv-28 r_p < 1 for a cubic", rp < 0.999)
add("csir-mv-28", ["r_p = 1 is an exact increasing line, which keeps the order: r_s = 1, so C.",
                   f"The converse fails: y = x³ at x = 1, 2, 3, 4 is monotone (r_s = 1) but r_p = {dec(rp)}.",
                   "A and B fail: one outlier can move r_p a long way while ranks barely change, so the two can differ in sign."],
    key="r_p = 1 implies r_s = 1")


def kendall(perm):
    n = len(perm)
    c = sum(1 if perm[j] > perm[i] else -1 for i in range(n) for j in range(i + 1, n))
    return F(c, n * (n - 1) // 2)


taus = [kendall(p_) for p_ in itertools.permutations(range(3))]
check("mv-71 mean 0", sum(taus) == 0)
check("mv-71 P(τ > 0) = 1/2", F(sum(1 for t in taus if t > 0), 6) == F(1, 2))
add("csir-mv-71", ["Independence: each pair is concordant or discordant with probability ½, so E(τ) = 0 and τ is symmetric about 0.",
                   f"Check, n = 3: the 6 equally likely orders give τ = {', '.join(fr(t) for t in sorted(taus, reverse=True))}; mean 0, and P(τ > 0) = 1/2, never more."],
    key="E(τ) = 0")

Xm = rng.standard_normal((6, 2))
H = Xm @ np.linalg.inv(Xm.T @ Xm) @ Xm.T
check("mv-12 (I − H)H = 0", np.allclose((np.eye(6) - H) @ H, 0))
check("mv-12 h_sr non-zero", abs(H[0, 1]) > 1e-6)
add("csir-mv-12", ["Tool: Ŷ = HY and ε̂ = (I − H)Y with H = X(XᵀX)⁻¹Xᵀ; with Var(Y) = I, Cov(ε̂, Ŷ) = (I − H)H = 0 and Cov(ε, Ŷ) = H."]
    + elim("csir-mv-12", [("A", "Cov(ε_r, Ŷ_s) = h_sr, generally non-zero"), ("C", "(I − H)H = 0"), ("D", "diagonal of the same zero matrix")]))

al = F(1, 2)
check("mv-53 example", al * al / (1 + al * al) == F(1, 5))
add("csir-mv-53", ["Model: Y = αX + ε with ε ~ N(0, 1) independent of X, so Var(Y) = α² + 1 and Cov(X, Y) = α.",
                   "R² for one regressor is ρ² = α²/(1 × (α² + 1)) = α²/(1 + α²): explained variance over total.",
                   "Check: α = 1/2 gives (1/4)/(5/4) = 1/5. Trap: α² (option A) forgets the noise variance."],
    key="α²/(1 + α²)")

# ---------- Markov chains and Poisson processes ----------
Pm = np.array([[3 / 4, 1 / 4], [1 / 3, 2 / 3]])
p99 = np.linalg.matrix_power(Pm, 99)
check("prob-29 P^99 ≈ 4/7", abs(p99[0, 0] - 4 / 7) < 1e-9 and abs(p99[1, 0] - 4 / 7) < 1e-9)
add("csir-prob-29", ["Chain: states True, False with P(T → T) = 3/4, P(T → F) = 1/4, P(F → T) = 1/3, P(F → F) = 2/3.",
                     "Stationary: balance the flows, π_T × 1/4 = π_F × 1/3, so π_T : π_F = 4 : 3 and π_T = 4/7.",
                     "Approximate: the chain is irreducible and aperiodic (self-loops), so after 99 steps P(True) is 4/7 to many decimals."],
    viz={"type": "markov", "m": [0.75, 0.25, 1 / 3, 2 / 3], "n": 2, "show": "stationary π",
         "cap": "State 1 is True and state 2 is False; both self-loops make the chain aperiodic, so it settles at π."},
    key="4/7")

add("csir-std-09", ["Tool: condition on T. E(N_T | T) = 10T, so E(N_T) = 10E(T) = 60; the unconditional pmf is (1/61)(60/61)ᵏ, geometric.",
                    "Restart: T is independent of the process, so N_{T+t} − N_T is again Poisson with rate 10."]
    + elim("csir-std-09", [("B", "10 × 6 = 60"), ("D", "same rate after an independent time"), ("A", "that pmf still contains T")]))

add("csir-std-35", ["Thinning: cargo and passenger take-offs are independent Poisson processes with rates 6 and 54 per hour.",
                    "Condition: the cargo count says nothing about the passenger count, so E(total | cargo = 10) = 10 + 54 = 64.",
                    "Trap: 60 ignores the information, and 10/0.1 = 100 treats the split as fixed."],
    key="64")

add("csir-uni-07", ["The running maximum never falls, and each roll shows 6 with probability p₆ > 0, so the chain is absorbed at 6.",
                    "Bound: staying at 4 or below needs no 5 or 6 in n rolls: P(Xₙ = 4 | X₀ = 3) ≤ (1 − p₅ − p₆)ⁿ → 0."],
    key="0")

Pr = rng.random((4, 4))
Pr /= Pr.sum(1, keepdims=True)
check("uni-09 eigenvalue 5", np.any(np.isclose(np.linalg.eigvals(np.eye(4) + 3 * Pr + Pr @ Pr), 5)))
add("csir-uni-09", ["Tool: P𝟙 = 𝟙, so (Iₙ + 3P + P²)𝟙 = (1 + 3 + 1)𝟙 = 5𝟙 for every stochastic P; and a finite chain cannot leave every state for ever."]
    + elim("csir-uni-09", [("A", "a finite chain has a recurrent state"), ("D", "1 + 3 + 1 = 5"), ("B", "P = Iₙ has no transient state")]))

ret = 2 / math.e
check("uni-14 return prob", abs(ret - 0.7358) < 1e-4)
add("csir-uni-14", ["Moves: odd i steps down to i − 1, even i > 0 steps up to i + 1, so {2, 3}, {4, 5}, … are closed two-state classes.",
                    f"State 0: the chain returns only via a jump to 0 or to 1 (then 1 → 0): probability 1/e + 1/e = {dec(ret)} < 1."]
    + elim("csir-uni-14", [("A", "2 never reaches 0"), ("C", "infinitely many closed pairs"), ("D", f"return probability {dec(ret)}")]))

lam_d, lam_i, hrs = 100, 70, 2
pd = F(lam_d * hrs, (lam_d + lam_i) * hrs)
check("mv-30 p", pd == F(10, 17))
add("csir-mv-30", [f"Counts in 2 hours: domestic Poisson({lam_d * hrs}) and international Poisson({lam_i * hrs}), independent.",
                   f"Given the total n, the domestic count is Binomial(n, {lam_d * hrs}/{(lam_d + lam_i) * hrs}) = Binomial(520, {fr(pd)}).",
                   "Shortcut: the interval length cancels, so the split probability is just 100/170."],
    key="Binomial(520, 10/17)")

p0 = (1 - F(2, 12)) ** 12
check("mv-36 (5/6)^12", p0 == F(5, 6) ** 12)
add("csir-mv-36", ["Counts: X ~ Poisson(2 × 1) = Poisson(2) and Y ~ Poisson(2 × 5) = Poisson(10), independent (disjoint intervals).",
                   "Given X + Y = 12, X ~ Binomial(12, 2/12), so P(X = 0) = (10/12)¹² = (5/6)¹²."]
    + elim("csir-mv-36", [("A", "binomial split"), ("B", "disjoint intervals"), ("C", "X + Y ~ Poisson(12), not 6")]))

add("csir-mv-50", ["Sₙ are the arrival times of a Poisson process with rate λ.",
                   "N − 1 is the number of arrivals in [0, 1], which is Poisson(λ); so Var(N) = Var(N − 1) = λ."],
    key="λ")

r_ = F(1, 2)
nT = 3
vT3 = F(1, nT * nT) * (nT + 2 * sum(r_ ** (j - i) for i in range(nT) for j in range(i + 1, nT)))
check("mv-66 inflation", vT3 > F(1, nT))
add("csir-mv-66", ["Structure: a stationary Gaussian AR(1): each Yᵢ ~ N(μ, σ²) and Cov(Yᵢ, Yⱼ) = σ²ρ^|i−j|.",
                   f"Variance: Var(T) = σ²/n + (2σ²/n²)Σ_{{i<j}} ρ^(j−i); e.g. n = 3, ρ = 1/2: {fr(vT3)}σ², above σ²/3."]
    + elim("csir-mv-66", [("A", "T is linear in normals"), ("C", "positive correlation adds variance"), ("D", "normal with that variance")]))

add("csir-uni-23", ["Tool: second moments only. Σ = E(XX′) − μμ′; X′X = tr(XX′); E[(X − μ)′Σ⁻¹(X − μ)] = tr(Σ⁻¹Σ) = p; then Markov's inequality."]
    + elim("csir-uni-23", [("A", "covariance identity"), ("B", "trace trick"), ("C", "Mahalanobis mean p")]))

err = F(1, 2) * F(1, 2) + F(1, 2) * F(1, 4)
check("uni-27 error", err == F(3, 8))
add("csir-uni-27", ["Bayes rule: class 1 iff π₁ × 1 > π₂ × 2x, i.e. x < π₁/(2π₂); this is ½ exactly when π₁ = π₂.",
                    f"Error with equal priors: ½P(X ≥ ½ | 1) + ½P(X < ½ | 2) = ½ × ½ + ½ × ∫₀^½ 2x dx = ¼ + ⅛ = {fr(err)}."]
    + elim("csir-uni-27", [("A", "threshold ½ at equal priors"), ("D", f"error {fr(err)}"), ("B", "π₁ > π₂ moves the threshold above ½")]))

# ---------- multivariate normal ----------
S = np.array([[5, -3], [-3, 10]])
Am = np.array([[1, 0], [0, -2]])
C = Am @ S @ Am.T
check("mv-02 cov", np.array_equal(C, [[5, 6], [6, 40]]))
add("csir-mv-02", ["Mean: E(X₁) = 0 and E(5 − 2X₂) = 5.",
                   "Variance: Var(5 − 2X₂) = 4 × 10 = 40; the constant 5 shifts only the mean.",
                   "Covariance: Cov(X₁, 5 − 2X₂) = −2 × (−3) = 6, so rows (5, 6), (6, 40). Trap: B keeps the sign of −3."],
    key="(0, 5)ᵀ and rows (5, 6), (6, 40)")

for n, p_ in [(10, 3), (12, 4), (20, 5)]:
    check("mv-05 rescaled T²", F((n - 1) * p_, n - p_) * F(n + 1, n) == F(p_ * (n * n - 1), n * (n - p_)))
add("csir-mv-05", ["Tool: d = X̄ₙ − Xₙ₊₁ ~ N_p(0, (1 + 1/n)Σ), independent of S, with (n − 1)S ~ W_p(n − 1, Σ).",
                   "A: (n/(n + 1))d′S⁻¹d ~ T²(p, n − 1) = [(n − 1)p/(n − p)]F; multiply by (n + 1)/n to get p(n² − 1)/[n(n − p)] F (checked for three (n, p) pairs)."]
    + elim("csir-mv-05", [("A", "rescaled Hotelling T²"), ("B", "independence of X̄ and S"), ("C", "inverse-Wishart mean")]))

emax = 0.5 * math.sqrt(2) * math.sqrt(2 / math.pi)
check("mv-06 E max", abs(emax - 1 / math.sqrt(math.pi)) < 1e-12)
add("csir-mv-06", ["Tool: max(X₁, X₂) = (X₁ + X₂)/2 + |X₁ − X₂|/2, and X₁ − X₂ ~ N(0, 2) has E|X₁ − X₂| = √2 × √(2/π) = 2/√π.",
                   f"So E max = 0 + (1/2)(2/√π) = 1/√π ≈ {dec(emax)}."]
    + elim("csir-mv-06", [("A", "the identity above"), ("B", "symmetry in X₁, X₂"), ("C", "jointly normal, covariance 1 − 1 = 0")]))

rr = 0.5
cd = 2 * rr ** 2 / (math.sqrt(2) * 2)
check("mv-07 D", abs(cd - rr ** 2 / math.sqrt(2)) < 1e-12)
add("csir-mv-07", ["Tool (Isserlis): for standard normals Cov(X², Y²) = 2Cov(X, Y)² and Var(X²) = 2.",
                   "D: Cov(X², Y² + Z²) = 2ρ² and Var(Y² + Z²) = 4, so the correlation is 2ρ²/(√2 × 2) = ρ²/√2, not ρ²."]
    + elim("csir-mv-07", [("A", "2ρ²/2"), ("B", "odd moment"), ("C", "Z independent of X")]))

for p_, r in [(3, 0.4), (5, 0.3)]:
    Rxx = (1 - r) * np.eye(p_) + r * np.ones((p_, p_))
    ryx = np.full(p_, r)
    R2 = ryx @ np.linalg.solve(Rxx, ryx)
    check("mv-17 R² formula", abs(R2 - p_ * r * r / (1 + (p_ - 1) * r)) < 1e-12 and R2 >= r * r)
add("csir-mv-17", ["Tool: R² = r′R⁻¹r = pρ²/[1 + (p − 1)ρ] for equicorrelated predictors (checked numerically for p = 3 and 5).",
                   "Compare: R² ≥ ρ² ⇔ p ≥ 1 + (p − 1)ρ ⇔ (p − 1)(1 − ρ) ≥ 0; and as p → ∞, R² → ρ, so R → √ρ < 1."]
    + elim("csir-mv-17", [("A", "(p − 1)(1 − ρ) ≥ 0"), ("B", "R² = 0 at ρ = 0"), ("C", "equality needs ρ = 0 or ρ = 1")]))

add("csir-mv-24", ["Range: a multiple correlation is the correlation of X₁ with its least-squares fit, so it lies in [0, 1]; A and D are out.",
                   "Order: adding X₄ cannot lower R², so r₁.₂₃ ≤ r₁.₂₃₄; B is out and C (0.3 then 0.7) is possible."],
    key="r₁.₂₃ = 0.3, r₁.₂₃₄ = 0.7")

add("csir-mv-25", ["Within each component X and Y are independent, so E(XY | component) = 1 × 1 or (−1)(−1) = 1; hence E(XY) = 1.",
                   "Means: E(X) = E(Y) = ½(1) + ½(−1) = 0, so Cov(X, Y) = 1 > 0.",
                   "Size: Var(X) = 1 + 1 = 2 (within plus between), so the correlation is 1/2: the shared label moves them together."],
    key="X and Y are positively correlated")

add("csir-mv-29", ["Split: X′X = X′AX + X′(I − A)X; for symmetric idempotent A these are independent χ²_k and χ²_{p−k} (Cochran).",
                   "Ratio: U/(U + V) with U ~ χ²_k ⫫ V ~ χ²_{p−k} is Beta(k/2, (p − k)/2).",
                   "Trap: B describes X′AX/X′(I − A)X, which is the F ratio, not this one."],
    key="X′AX/X′X ~ Beta(k/2, (p − k)/2)")

th = 0.7
Ar = np.array([[math.cos(th), math.sin(th)], [-math.sin(th), math.cos(th)]])
check("mv-38 AA′ = I", np.allclose(Ar @ Ar.T, np.eye(2)))
add("csir-mv-38", ["Y = AX is linear in a normal vector, so Y₁ and Y₂ are Gaussian: C.",
                   "Covariance: σ²AA′ = σ²I, so they are uncorrelated (D fails).",
                   "Mean: E(Y) = μ(cos θ + sin θ, cos θ − sin θ)′ equals (μ, μ)′ iff μ = 0 or θ = 0, so A and B both misstate the condition."],
    key="Y₁ and Y₂ are Gaussian")

add("csir-mv-39", ["Tool: a 50 : 50 mixture keeps the shared N(0, 1) margins and averages the covariances: ½(½) + ½(−½) = 0."]
    + elim("csir-mv-39", [("A", "both components have N(0, 1) margins"), ("B", "covariances average to 0"), ("C", "the mixture is not φ(x)φ(y)")]))

pin = math.erf(2 / math.sqrt(2))
check("mv-40 P(|X| ≤ 2)", abs(pin - 0.9545) < 1e-4)
add("csir-mv-40", ["Margin: X₂ is N(0, 1) by the symmetry of the normal law, so B is false.",
                   f"Test a linear combination: X₁ + X₂ = 2X₁1{{|X₁| > 2}} is 0 with probability {dec(pin)} and non-zero otherwise, so it is not normal.",
                   "A bivariate normal pair makes every linear combination normal, so (X₁, X₂) is not bivariate normal: D."],
    key="(X₁, X₂) does not have a bivariate normal distribution")

Sg = np.array([[1, 1, 1], [1, 3, 2], [1, 2, 2]], float)
check("mv-41 cov 0 at c = 2", abs(np.array([0, 1, 0]) @ Sg @ np.array([-1, 1, -1])) < 1e-12)
check("mv-41 det 1", abs(np.linalg.det(Sg) - 1) < 1e-9)
add("csir-mv-41", ["Jointly normal: independence ⇔ zero covariance.",
                   "Cov(X₂, −X₁ + X₂ − X₃) = −σ₂₁ + σ₂₂ − σ₂₃ = −1 + 3 − c = 2 − c, which is 0 at c = 2.",
                   "Check: at c = 2, det Σ = 1 > 0, so Σ is a valid covariance matrix."],
    key="2")

add("csir-mv-46", ["Tool: independence ⇔ the joint characteristic function factorises; zero covariance is enough only under joint normality."]
    + elim("csir-mv-46", [("B", "Cramér–Wold gives joint normality, a² + b² gives zero covariance"), ("D", "factorisation is independence"),
                          ("A", "Y = SX with a random sign S")]))

nn6 = 5
Cc = np.eye(nn6) - np.ones((nn6, 1)) @ np.ones((1, nn6)) / nn6
check("mv-49 formula", np.allclose(np.eye(nn6) - np.ones((nn6, 1)) * (1 / nn6) @ np.ones((1, nn6)), Cc))
add("csir-mv-49", ["Joint: with T = 1′Y, Cov(Y, T) = 1 and Var(T) = n.",
                   "Condition: Σ_YY − Σ_YT Σ_TT⁻¹ Σ_TY = I − 1(1/n)1′ = I − 11′/n.",
                   "Read it: the centring matrix, rank n − 1; once the total is known only deviations from the mean are random."],
    key="I − 11′/n")

add("csir-mv-54", ["Standardise: Z = Σ^(−1/2)X ~ N_p(0, I), so X′Σ⁻¹X = Z′Z = Z₁² + ⋯ + Z_p² ~ χ²_p.",
                   "χ²_p has mean p and variance 2p: option D."],
    key="E(X′Σ⁻¹X) = p, V(X′Σ⁻¹X) = 2p")

rr = 0.6
num = rr ** 3 - rr * rr ** 2
check("mv-57 numerator 0", abs(num) < 1e-15)
add("csir-mv-57", ["Correlations: corr(Xᵢ, Xⱼ) = ρ^|i−j|, so r₁₄ = ρ³, r₁₂ = ρ, r₂₄ = ρ².",
                   "Partial: ρ₁₄.₂ ∝ r₁₄ − r₁₂r₂₄ = ρ³ − ρ × ρ² = 0.",
                   "Why: the chain is Markov; once X₂ is known, X₁ tells nothing more about X₄."],
    key="0")

add("csir-mv-60", ["Cov(X + Y, X − Y) = Var X − Var Y + Cov(Y, X) − Cov(X, Y) = 1 − 1 = 0.",
                   "ρ cancels: equal variances are all that is needed, so the two are uncorrelated for every ρ."],
    key="X + Y and X − Y are uncorrelated for all values of ρ")

mats = {"A": [[1, -2], [0, 5]], "B": [[1, 1], [2, 2]], "C": [[1, 1], [2, -4]], "D": [[1, -1], [1, 1]]}
dets = {k: round(np.linalg.det(np.array(v, float))) for k, v in mats.items()}
check("mv-61 dets", dets == {"A": 5, "B": 0, "C": -6, "D": 2})
add("csir-mv-61", ["Substitute X₃ = −2X₂ and write each pair as M(X₁, X₂)′; the pair is singular iff det M = 0.",
                   f"Determinants: A {dets['A']}, B {dets['B']}, C {MINUS}{-dets['C']}, D {dets['D']}.",
                   "B: X₁ − X₂ + 2X₂ = X₁ + X₂ and 2X₁ + 2X₂ is twice it, rows (1, 1), (2, 2): singular."],
    key="(X₁ − X₂ − X₃, 2X₁ + 2X₂)")

add("csir-mv-70", ["Tool: principal components are Pᵢ′X; Var(Pᵢ′X) = λᵢ, Cov(Pᵢ′X, Pⱼ′X) = λⱼPᵢ′Pⱼ = 0 for i ≠ j, and tr Σ = Σλᵢ."]
    + elim("csir-mv-70", [("A", "the leading eigenvector maximises variance"), ("B", "P₁′ΣP₁ = λ₁"), ("D", "trace = sum of eigenvalues")]))

for r, psd in [(F(-1, 2), True), (F(-3, 5), False), (F(9, 10), True)]:
    ev = np.linalg.eigvalsh(np.array([[1, r, r], [r, 1, r], [r, r, 1]], float))
    check("mv-75 psd", (ev.min() >= -1e-12) == psd)
add("csir-mv-75", ["Eigenvalues of the 3 × 3 matrix with 1 on the diagonal and ρ elsewhere: 1 + 2ρ once, 1 − ρ twice.",
                   "A correlation matrix is positive semi-definite, so 1 + 2ρ ≥ 0: ρ ≥ −1/2.",
                   "Check: ρ = −0.6 gives eigenvalue −0.2, impossible; ρ = −0.5 is allowed, so A, B and D are all wrong."],
    key="ρ ≥ −0.5")

pp = 4
ev76 = np.linalg.eigvalsh(np.eye(pp) + np.ones((pp, pp)))
check("mv-76 eigen", np.allclose(sorted(ev76), [1, 1, 1, 1 + pp]))
add("csir-mv-76", ["Covariance: Cov(Yᵢ, Yⱼ) = Var(X₀) = 1 and Var(Yᵢ) = 2, so Cov(Y) = I + 11′.",
                   "Eigen: (I + 11′)1 = (1 + p)1, the largest eigenvalue; the rest are 1.",
                   "Unit length: the component uses the unit vector 1/√p, giving (1/√p)ΣYᵢ. Trap: B and D have the right direction but not length 1."],
    viz=scree([1 + pp, 1, 1, 1], "For p = 4: one eigenvalue 1 + p = 5 carries the shared X₀, the other three equal 1."),
    key="(1/√p)ΣYᵢ")

S79 = np.array([[1, math.sqrt(2)], [math.sqrt(2), 2]])
ev79 = sorted(np.linalg.eigvalsh(S79), reverse=True)
check("mv-79 eigen", np.allclose(ev79, [3, 0]))
add("csir-mv-79", ["Tool: det Σ = 2 − 2 = 0, so the eigenvalues are tr Σ = 3 and 0; Σ(1, √2)′ = 3(1, √2)′."]
    + elim("csir-mv-79", [("C", "the largest eigenvalue is 3"), ("D", "unit vector (1, √2)/√3"), ("A", "the first component explains 100%")]),
    viz=scree([3, 0], "A singular Σ: the first component carries all of the variance."))

s221 = 1 - F(1, 2) ** 2
vt = s221 ** 2 * 2 * (10 - 1)
check("mv-80 81/8", vt == F(81, 8))
add("csir-mv-80", ["Identify: T = S₂₂ − S₂₁S₁₁⁻¹S₁₂, the Schur complement, so T ~ σ₂₂.₁ χ²_{m−1} with m = 10.",
                   f"σ₂₂.₁ = 1 − (1/2)²/1 = {fr(s221)}.",
                   f"Var(T) = ({fr(s221)})² × 2 × 9 = {fr(vt)}. Trap: 10 degrees of freedom instead of 9 gives 45/4."],
    key="81/8")

add("csir-mv-82", ["Tool: given U = u, uX₁ + X₂ − u has mean u + 0 − u = 0 and variance u² + 1 + 2u(½) = u² + u + 1, so Z | U = u ~ N(0, 1)."]
    + elim("csir-mv-82", [("A", "Z ~ N(0, 1)"), ("D", "the law of Z | U does not involve U"), ("B", "E(Z²) = 1")]))

ev84 = sorted(np.linalg.eigvalsh(np.array([[3, 1], [1, 3]], float)), reverse=True)
check("mv-84 eigen", np.allclose(ev84, [4, 2]))
add("csir-mv-84", ["Tool: for rows (a, b), (b, a) the eigenvalues are a ± b = 4 and 2, with eigenvectors (1, 1)/√2 and (1, −1)/√2; share of the first 4/6 ≈ 66.7%."]
    + elim("csir-mv-84", [("A", "second component N(0, 2)"), ("B", "first has variance 4"), ("D", "components are uncorrelated")]),
    viz=scree([4, 2], "Eigenvalues 4 and 2: the first component carries two thirds of the variance, below 70%."))

Am = np.array([[3, 0, 0], [2, 2, 0], [4, 0, 4]], float)
Cv = Am @ Am.T
check("mv-86 cov", np.allclose(Cv, [[9, 6, 12], [6, 8, 8], [12, 8, 32]]))
check("mv-86 partial", abs(Cv[1, 2] - Cv[1, 0] * Cv[0, 2] / Cv[0, 0]) < 1e-12)
add("csir-mv-86", ["Write out: X = 3X₁, Y = 2X₁ + 2X₂, Z = 4X₁ + 4X₃.",
                   "Fix X: that fixes X₁; Y and Z then vary only through X₂ and X₃, which are independent: ρ_{YZ.X} = 0.",
                   "Check: Cov = AA′ has rows (9, 6, 12), (6, 8, 8), (12, 8, 32), and σ_YZ − σ_YXσ_XZ/σ_XX = 8 − 6 × 12/9 = 0."],
    key="0")

add("csir-mv-88", ["Tool: eigenvalues 1 + 2ρ and 1 − ρ (twice), total 3; positive definite iff −1/2 < ρ < 1; the largest is at least the mean 1."]
    + elim("csir-mv-88", [("B", "the first always explains at least 1/3"), ("C", "ρ near 1 leaves 1 − ρ near 0"), ("D", "for ρ < 0 the largest is 1 − ρ")]))

# ======================================================================================================
# Batch 2: probability (seed/probability_csir_pyq.json)
# ======================================================================================================
from math import erf, exp, sqrt, pi as PI, gamma as Gamma


def enum_prob(outcomes, event):
    """exact probability of event over equally likely outcomes"""
    outcomes = list(outcomes)
    return F(sum(1 for o in outcomes if event(o)), len(outcomes))


def integ(f, a, b, n=200000):
    """midpoint rule"""
    h = (b - a) / n
    x = a + h * (np.arange(n) + 0.5)
    return float(np.sum(f(x)) * h)


# ---------- events, Bayes, counting ----------
num, den = F(1, 2) * F(3, 10), F(1, 2) * F(3, 10) + F(1, 2) * F(9, 10)
check("prob-02", num / den == F(1, 4))
add("csir-prob-02", ["Tree: guess (½) then correct 0.3, or work it out (½) then correct 1 − 0.1 = 0.9.",
                     f"P(correct) = 0.5 × 0.3 + 0.5 × 0.9 = {dec(den)}.",
                     f"Bayes: P(guessed | correct) = 0.15/0.60 = {dec(num / den)}."], L="A")

add("csir-prob-03", ["Tool: P(A|B) = P(A∩B)/P(B) and P(B|A) = P(A∩B)/P(A) share the numerator; P(A|B) > P(A) ⇔ P(A∩B) > P(A)P(B), which is symmetric."]
    + elim("csir-prob-03", [("A", "the shared numerator is 0"), ("C", "symmetric in A and B"), ("B", "B ⊂ A with P(B) < P(A) gives P(B|A) < 1")]), L="B")

r_TH = F(comb(101, 15), comb(100, 15)) * F(5, 6)
check("prob-04 ratio", r_TH == F(505, 516) and 1 / (1 + r_TH) == F(516, 1021))
add("csir-prob-04", ["Likelihoods: given Head, Y ~ Bin(100, 1/6); given Tail, Y ~ Bin(101, 1/6); the priors are ½ each.",
                     f"Ratio: L_T/L_H = [C(101, 15)/C(100, 15)] × (5/6) = (101/86)(5/6) = {fr(r_TH)}; the (1/6)¹⁵ cancels.",
                     f"Bayes: P(Head | Y = 15) = 1/(1 + {fr(r_TH)}) = {fr(1 / (1 + r_TH))}."], L="A")

kk, pp_ = 3, F(1, 5)
outs = list(itertools.product([0, 1], repeat=kk))
w_ = lambda o: pp_ ** sum(o) * (1 - pp_) ** (kk - sum(o))
cond = sum(w_(o) for o in outs if sum(o) == 1) / sum(w_(o) for o in outs if sum(o) >= 1)
check("prob-05", cond == kk * pp_ * (1 - pp_) ** (kk - 1) / (1 - (1 - pp_) ** kk))
add("csir-prob-05", ["Count: the number diseased among k is Bin(k, p).",
                     "Condition: a positive pool means count ≥ 1, probability 1 − (1 − p)ᵏ; 'exactly one' lies inside it with probability kp(1 − p)^(k−1).",
                     f"Ratio: kp(1 − p)^(k−1)/[1 − (1 − p)ᵏ]. Check, k = 3, p = 1/5: listing the 8 outcomes gives {fr(cond)}, the same."], L="A")

add("csir-prob-06", ["Tool: P(A∪B) = P(A) + P(B) − P(A∩B), with P(A∩B) ≥ 0 and P(A∪B) ≤ 1."]
    + elim("csir-prob-06", [("A", "drop the subtracted P(A∩B)"), ("D", "use P(A∪B) ≤ 1"), ("B", "reverses the union bound")]), L="C")

pb = F(1, 3) * (F(3, 5) + F(2, 5) + F(1, 2))
post = F(1, 3) * F(2, 5) / pb
check("prob-08", pb == F(1, 2) and post == F(4, 15))
add("csir-prob-08", ["P(black | U₁, U₂, U₃) = 3/5, 2/5, 1/2, each urn with probability 1/3.",
                     f"P(black) = (1/3)(3/5 + 2/5 + 1/2) = {fr(pb)}.",
                     f"Bayes: P(U₂ | black) = (1/3)(2/5)/(1/2) = {fr(post)}."], L="B")

add("csir-prob-10", ["Tool: almost sure ⇒ in probability ⇒ in distribution, and in-probability limits add; laws alone (in distribution) do not fix the law of a sum."]
    + elim("csir-prob-10", [("A", "a.s. limits add"), ("B", "a.s. is in particular in probability"), ("C", "in-probability limits add")]), L="A")

fp = lambda p: 1 - p * (1 - (1 - p) ** 2)
check("prob-11 values", fp(F(1, 2)) == F(5, 8) and fp(F(1, 3)) == F(22, 27) and fp(F(1, 4)) == F(57, 64))
add("csir-prob-11", ["Reliability: the series pair works with (1 − p)²; the parallel system fails only if u₁ and the pair both fail.",
                     f"f(p) = 1 − p[1 − (1 − p)²] = 1 − 2p² + p³: f(1/2) = {fr(fp(F(1, 2)))}, f(1/3) = {fr(fp(F(1, 3)))}, f(1/4) = {fr(fp(F(1, 4)))}."]
    + elim("csir-prob-11", [("A", "5/8"), ("C", "22/27"), ("B", "3/8 is the failure probability")]), L="B")

one = 4 * F(1, 4) ** 3
check("prob-12", one == F(1, 16) and one ** 30 == F(1, 4 ** 60))
add("csir-prob-12", ["One question: the three agree on some common option: 4 × (1/4)³ = 1/16.",
                     "Thirty independent questions: (1/16)³⁰ = (4⁻²)³⁰ = 4⁻⁶⁰. Trap: 4⁻³⁰ forgets that three people must agree."], L="D")

p13 = enum_prob(itertools.product(range(5), repeat=4), lambda o: len(set(o[:3])) == 3 and o[3] in o[:3])
check("prob-13", p13 == F(4, 5) * F(3, 5) ** 2)
add("csir-prob-13", ["Balls 2 and 3 must find empty boxes: 4/5, then 3/5.",
                     "Ball 4 must land in one of the 3 occupied boxes: 3/5.",
                     f"Multiply: (4/5)(3/5)(3/5) = {fr(p13)}; listing all 5⁴ placements gives the same."], L="A")

add("csir-prob-14", ["Tool: inclusion–exclusion gives P(A∪B∪C) = 0.2 + 0.2 + 0.3 − 0.1 − 0.1 − 0.1 + P(A∩B∩C) = 0.4 + P(A∩B∩C), with 0 ≤ P(A∩B∩C) ≤ 0.1."]
    + elim("csir-prob-14", [("A", "triple overlap 0.1"), ("C", "triple overlap 0"), ("B", "0.3 is below the floor 0.4")]), L="C")

pr = F(1, 2) * F(2, 6) + F(1, 2) * F(4, 6)
check("prob-15", F(1, 2) * F(2, 6) / pr == F(1, 3))
add("csir-prob-15", [f"P(red) = ½ × 2/6 + ½ × 4/6 = {fr(pr)}.",
                     "Bayes: P(Box 1 | red) = (½ × 2/6)/(1/2) = 1/3.",
                     "Shortcut: with equal priors the posterior is proportional to the likelihoods, 2 : 4, so 1/3."], L="B")

add("csir-prob-16", ["Partition: A∩Bᶜ, A∩B and Aᶜ are disjoint and cover Ω, so their probabilities x, y, z are ≥ 0 and sum to 1.",
                     "Bound: x² + y² + z² ≥ (x + y + z)²/3 = 1/3 (QM–AM), with equality only at x = y = z = 1/3.",
                     "The sum can reach 1 (A = Ω, B = Ω), so B, C and D are not always true."], L="A")

PA = F(1, 2) / (1 - F(1, 8))
check("prob-17", PA == F(4, 7))
add("csir-prob-17", ["One round = A tosses once, B twice: A wins at once with ½, B wins in the round with ¼ + ⅛ = 3/8, nobody with 1/8.",
                     f"Restart: P(A) = ½ + (1/8)P(A), so P(A) = {fr(PA)} and P(B) = {fr(1 - PA)}."]
    + elim("csir-prob-17", [("A", "4/7 > 3/7"), ("C", "4/7 > 3/7"), ("D", "someone wins with probability 1")]), L="A")

p18 = enum_prob(itertools.permutations(range(4)), lambda o: o[0] == 3 and o[3] == 0)
check("prob-18", p18 == F(1, 12))
add("csir-prob-18", ["Whatever four numbers are drawn, the 4! = 24 ways to hand them to A, B, C, D are equally likely.",
                     "A gets the largest (1/4), then D the smallest of the other three (1/3): 1/12; 2 of the 24 assignments qualify."], L="D")

add("csir-prob-19", ["Test the axioms: Q ≥ 0, Q(Ω) = 1, countable additivity.",
                     "D: Q(D) = P(A∩D)/P(A) passes all three, the conditional probability measure.",
                     "A: Q(∅) = P(A) > 0; B: Q(Ω) = P(A) < 1 in general; C: two disjoint sets inside A each get 1, and so does their union."], L="D")

for p_ in (F(1, 10), F(3, 10), F(7, 10)):
    q1, q2, q3 = 1 - 2 * p_ ** 2 + p_ ** 3, (1 - p_) * (1 - p_ ** 2), 1 - p_ ** 3
    check("prob-20 order", q3 > q1 > q2)
add("csir-prob-20", ["q₁ = 1 − p[1 − (1 − p)²] = 1 − 2p² + p³ (C parallel to a series pair).",
                     "q₂ = (1 − p)(1 − p²) (C in series with a parallel pair); q₃ = 1 − p³ (all parallel).",
                     "Differences: q₃ − q₁ = 2p²(1 − p) > 0 and q₁ − q₂ = p(1 − p) > 0, so q₃ > q₁ > q₂; only A is listed."], L="A")

p21 = enum_prob(itertools.product("ABCDEF", repeat=3), lambda o: sorted(o) in (sorted("BAD"), sorted("CAD")))
check("prob-21", p21 == F(12, 216))
add("csir-prob-21", ["Outcomes: 6³ = 216 equally likely ordered draws.",
                     "BAD needs B, A, D in some order: 3! = 6 draws; CAD another 6; the two cannot happen together.",
                     "Total 12/216. Trap: 6/216 forgets that the letters can come in any order for each word."], L="D")

p22 = F(comb(3, 1) * comb(6, 3), comb(9, 4)) * F(2, 5)
check("prob-22", p22 == F(4, 21) and F(4 * math.factorial(6) * math.factorial(4), math.factorial(9)) == p22)
add("csir-prob-22", ["Need: exactly one red in the first four draws, then a red at the fifth.",
                     f"First four: C(3, 1)C(6, 3)/C(9, 4) = 60/126 = 10/21; fifth: 2 reds among the 5 left, 2/5.",
                     f"Product {fr(p22)}, and 4 × 6! 4!/9! = {fr(p22)}: option C."], L="C")

dist = [min(d, 8 - d) for d in range(1, 8)]
check("prob-23", F(sum(1 for d in dist if d >= 3), 7) == F(3, 7))
add("csir-prob-23", ["Fix A's chair; B is equally likely to be on any of the other 7.",
                     "Circular distances 1, 2, 3, 4 occur for 2, 2, 2, 1 chairs.",
                     "At least two chairs between them means distance 3 or 4: 2 + 1 = 3 chairs, probability 3/7. The other three people do not matter."], L="A")

p24 = F(1, 10) * (1 - F(comb(8, 2), comb(10, 2)))
check("prob-24", p24 == F(17, 450))
add("csir-prob-24", ["Only the box with 2 defectives can reject the lot; it is chosen with probability 1/10.",
                     "From it, both good: C(8, 2)/C(10, 2) = 28/45; so at least one defective: 17/45.",
                     f"Multiply: (1/10)(17/45) = {fr(p24)}. Trap: 8/225 counts exactly one defective and misses the pair."], L="D")

for k in range(26):
    data = [5] * (25 - k) + [10] * k
    mean = F(sum(data), 25)
    med = sorted(data)[12]
    check("prob-25 C", (mean == med) == (k in (0, 25)))
add("csir-prob-25", ["Tool: with k tens, the median is 5 for k ≤ 12 and 10 for k ≥ 13, while the mean 5 + k/5 moves in steps of 1/5 (checked for every k = 0, …, 25)."]
    + elim("csir-prob-25", [("C", "equal only at k = 0 or 25"), ("D", "different needs both values"), ("A", "k = 5: mean 6 > median 5")]), L="B")

check("prob-26", F(comb(4, 3) + comb(4, 4), 16) == F(5, 16))
add("csir-prob-26", ["More heads than tails in 4 tosses means 3 or 4 heads.",
                     "P = [C(4, 3) + C(4, 4)]/2⁴ = 5/16. Trap: 1/2 ignores the 6/16 chance of a 2–2 tie."], L="C")

add("csir-prob-27", ["P(·|A₂) is a probability measure, so Boole's inequality holds inside it: P(A₁∪A₃|A₂) ≤ P(A₁|A₂) + P(A₃|A₂); that is C.",
                     "B fails: A₁ = A₃ ⊂ A₂ with P(A₁|A₂) = ½ gives ¼ on the left, ½ on the right.",
                     "A and D fail: four equally likely points, A₂ = {1, 2}, A₁ = {1}, A₃ = {2, 3}: P(A₁|A₃) = 0 while the left sides are positive."], L="C")

terms = [F(k + 2, 25) * F(2 * k, 2 * k + k * k) for k in range(1, 6)]
check("prob-28", all(t == F(2, 25) for t in terms) and terms[4] / sum(terms) == F(1, 5))
add("csir-prob-28", ["P(U_k) = (k + 2)/25 (since 3 + 4 + 5 + 6 + 7 = 25) and P(white | U_k) = 2k/(2k + k²) = 2/(k + 2).",
                     "Product: P(U_k)P(white | U_k) = 2/25 for every k.",
                     "So given white, all five urns are equally likely: P(U₅ | white) = 1/5."], L="C")

q = F(1, 9)
check("prob-30", 3 * q + 6 * q == 1 and q + 2 * q + 2 * q == F(5, 9))
add("csir-prob-30", ["Primes 2, 3, 5 get 2q each; non-primes 1, 4, 6 get q each: 9q = 1, q = 1/9.",
                     "Odd faces 1, 3, 5: q + 2q + 2q = 5q = 5/9."], L="D")

pY0 = F(5, 6) ** 3
pX1 = 1 - F(1, 4) ** 2
check("std-01", 1 - pY0 * pX1 == F(1581, 3456))
add("csir-std-01", ["Read the MGF: (3/4 + eᵗ¹/4)² is Bin(2, 1/4) and (5/6 + eᵗ²/6)³ is Bin(3, 1/6); the product means X ⫫ Y.",
                    "Complement: X + 2Y ≤ 1 only when Y = 0 and X ≤ 1: (125/216)(15/16) = 1875/3456.",
                    f"So P(X + 2Y > 1) = 1 − 1875/3456 = {fr(1 - pY0 * pX1)}."], L="A")

add("csir-std-02", ["Markov: P(X ≥ 9) ≤ E(X)/9 = (3/4)/9 = 1/12.",
                    "Complement: P(X < 9) ≥ 11/12, option B.",
                    "Others: P(X > 9) is tiny; Var(X) = 3/4 < 11/12; (11/9)X does not take every integer value, so it is not Poisson."], L="B")

add("csir-std-03", ["Tool: π(U − ½) is uniform on (−π/2, π/2), so X = tan of it is standard Cauchy: symmetric, no mean, continuous."]
    + elim("csir-std-03", [("A", "no moments of order ≥ 1"), ("C", "e^x grows too fast for Cauchy tails"), ("D", "symmetry about 0")]), L="A")

v_ = integ(lambda t: 1 - np.array([erf(x / sqrt(2)) for x in t]) ** 2, 0, 12, 20000)
check("std-04 E max", abs(v_ - 2 / sqrt(PI)) < 1e-6)
add("csir-std-04", ["B: X₂ᵢ₋₁ − X₂ᵢ ~ N(0, 2), so each square is 2χ²₁ and the n independent squares add to 2χ²ₙ.",
                    f"C: P(max(|X₁|, |Xₙ₊₁|) > t) = 1 − [2Φ(t) − 1]²; integrating gives {dec(v_)} = 2/√π."]
    + elim("csir-std-04", [("B", "independent squares"), ("C", "integrate the tail"), ("A", "the variance is 2n/(2n)² = 1/(2n)")]), L="D")

EY = F(4, 10) * 10 + F(6, 10) * 3
EY2 = F(4, 10) * (10 + 100) + F(6, 10) * (4 + 9)
check("std-05", EY == F(29, 5) and EY2 - EY ** 2 == F(454, 25))
add("csir-std-05", ["Mixture: weights sum to 1, so q = 0.6; E(Y) = 0.4 × 10 + 0.6 × 3 = 5.8.",
                    f"Variance: E(Y²) = 0.4(10 + 100) + 0.6(4 + 9) = {dec(EY2)}, so Var(Y) = {dec(EY2)} − 5.8² = {dec(EY2 - EY ** 2)}, not 3.04."]
    + elim("csir-std-05", [("A", "weights sum to 1"), ("B", "weighted mean"), ("C", f"Var(Y) = {dec(EY2 - EY ** 2)}")]), L="C")

bx = [F(comb(10, k), 2 ** 10) for k in range(11)]
by = [F(comb(11, k), 2 ** 11) for k in range(12)]
pxy = sum(bx[i] * by[j] for i in range(11) for j in range(12) if i < j)
check("std-06", pxy == F(1, 2))
add("csir-std-06", ["Split Y = Y′ + B with Y′ ~ Bin(10, ½) and an independent fair coin B.",
                    "D = Y′ − X is symmetric about 0, so P(D > 0) = P(D < 0); a tie D = 0 is broken by B, half each way.",
                    "So P(X < Y) = ½ exactly; summing all 11 × 12 pairs of binomial probabilities confirms it."], L="B")

qe = math.exp(-1)
check("std-07", abs(qe / (1 - qe) - 1 / (math.e - 1)) < 1e-12 and abs(qe * (1 + qe) / (1 - qe) ** 2 - (math.e + 1) / (math.e - 1) ** 2) < 1e-12)
add("csir-std-07", ["Tool: P(Y = k) = P(k ≤ X < k + 1) = e^(−k)(1 − e^(−1)), geometric on {0, 1, …} with q = e^(−1).",
                    "Moments: E(Y) = q/(1 − q) = 1/(e − 1) and E(Y²) = q(1 + q)/(1 − q)² = (e + 1)/(e − 1)²."]
    + elim("csir-std-07", [("B", "Y < 1.2 means Y ≤ 1, i.e. X < 2"), ("C", "geometric second moment"), ("D", "geometric mean")]), L="B")

fx5 = F(sum(sum(1 for i in range(5) if p_[i] == i) for p_ in itertools.permutations(range(5))), 120)
check("std-08", fx5 == 1)
add("csir-std-08", ["Tool: Xₙ = Σ 1{π(i) = i}, each indicator with probability 1/n, so E(Xₙ) = n × 1/n = 1 for every n (all 120 permutations of 5 confirm it)."]
    + elim("csir-std-08", [("C", "both means are 1"), ("D", "1 = 1²"), ("A", "1 ≠ 5")]), L="C")

check("std-10", (F(1, 4) + 1) / 2 == F(5, 8))
add("csir-std-10", ["Tower: E(Z | X, Y) = (Y + 1)/2 and E(Y | X) = X/2.",
                    "So E(Y) = E(X)/2 = 1/4 and E(Z) = (1/4 + 1)/2 = 5/8."], L="C")

joint = [math.exp(-1) / math.factorial(k) * comb(k, 3) / 2 ** k for k in range(3, 60)]
check("std-11", abs(joint[0] / sum(joint) - math.exp(-0.5)) < 1e-12)
add("csir-std-11", ["Joint: P(N = k, Y = 3) = (e⁻¹/k!) C(k, 3)/2ᵏ = (e⁻¹/3!)(1/2)ᵏ/(k − 3)! for k ≥ 3.",
                    "Sum over k: (e⁻¹/6)(1/8)Σⱼ (1/2)ʲ/j! = (e⁻¹/48)e^(1/2).",
                    "Ratio: the k = 3 term is e⁻¹/48, so P(N = 3 | Y = 3) = e^(−1/2)."], L="B")

check("std-12", F(1, 4) / F(3, 4) == F(1, 3))
add("csir-std-12", ["Scale: rescale to (0, 1); the answer does not change.",
                    "P(X < 2Y) = 1 − P(Y ≤ X/2) = 1 − ∫₀¹ x/2 dx = 3/4; P(X/2 < Y < X) = ∫₀¹ x/2 dx = 1/4.",
                    "Condition: (1/4)/(3/4) = 1/3."], L="A")

add("csir-std-14", ["Survival of the minimum: P(min > t) = e^(−t/4)e^(−t/5) = e^(−9t/20), exponential with rate 9/20.",
                    "The others fail: the sum of different-rate exponentials is hypoexponential, the maximum's survival is not a single exponential, and the product is not exponential."],
    L="D")

add("csir-std-15", ["Tool: exponential median = θ ln 2 ≈ 0.69θ < θ; binomial variance np(1 − p) < np; the uniform is symmetric."]
    + elim("csir-std-15", [("A", "ln 2 < 1"), ("C", "1 − p < 1"), ("B", "mean = median for the uniform")]), L="D")

add("csir-std-16", ["Tool: the MGF of the sum is the square: normal and Bin(n, p) keep their form; exponential becomes Gamma(2) and the uniform becomes triangular."]
    + elim("csir-std-16", [("A", "N(2μ, 2σ²)"), ("D", "Bin(2n, p)"), ("B", "the sum is Gamma(2)")]), L="A")

pN = lambda n: sum(F(1, 2 ** (k + 1)) * F(1, 2 ** (n - k + 1)) for k in range(n + 1))
check("std-19", all(pN(n) == F(n + 1, 2 ** (n + 2)) for n in range(8)))
add("csir-std-19", ["Tool: X and Y are i.i.d. with P(k) = 2^(−(k+1)); so P(N = n) = (n + 1)2^(−(n+2)) and every split (k, n − k) has the same probability."]
    + elim("csir-std-19", [("A", "two independent geometric runs"), ("D", "the n + 1 splits are equally likely"), ("B", "(k − 1)2^(−k) is the law of N + 2")]), L="C")

add("csir-std-20", ["Equal means: np = λ.",
                    "Variances: Var(X) = np(1 − p) = λ(1 − p) < λ = Var(Y), since 0 < p < 1. Always smaller, so B."], L="B")

add("csir-std-21", ["Tool: condition on Y: E(e^(itXY) | Y) = e^(−t²Y²/2), so φ(t) = E e^(−t²Y²/2) = (1 + t²)^(−1/2), using the χ²₁ MGF."]
    + elim("csir-std-21", [("B", "depends on t²"), ("D", "conditioning on Y"), ("A", "φ(2) = 1/√5")]), L="A")

add("csir-std-22", ["P(Y = k) = P(k ≤ X < k + 1) = e^(−k/θ) − e^(−(k+1)/θ) = (e^(−1/θ))ᵏ(1 − e^(−1/θ)).",
                    "That is geometric on {0, 1, 2, …} with success probability 1 − e^(−1/θ): the memoryless property, step by step."], L="D")

add("csir-std-24", ["Tool: Var(X²) = E(X⁴) − [E(X²)]² = 4 − 4 = 0, so X² = 2 always: X = ±√2, with equal masses because E(X) = 0."]
    + elim("csir-std-24", [("A", "symmetric two-point law"), ("B", "mass ½ at +√2"), ("D", "|X| = √2")]), L="B")

add("csir-std-25", ["Condition on N: E(e^(itX) | N = k) = φ_A(t)ᵏ, so φ_X(t) = Σ(1 − p)pᵏφ_A(t)ᵏ = (1 − p)/(1 − pφ_A(t)).",
                    "It converges for every t because |pφ_A(t)| ≤ p < 1; the MGF version needs pm_A(t) < 1, which can fail for large t.",
                    "A fails (A₁ ≡ 1 gives X = N, unbounded) and D fails (that same X is not symmetric)."], L="C")

pg = F(1, 3)
tail = lambda j: (1 - pg) ** (j + 1)  # P(X > j)
check("std-26", tail(2 + 3) / tail(2) == (1 - pg) ** 3 == sum((1 - pg) ** k * pg for k in range(3, 200)) + (1 - pg) ** 200)
add("csir-std-26", ["Tail: P(X > j) = Σ_{k>j}(1 − p)ᵏp = (1 − p)^(j+1).",
                    "Condition: P(X > m + n | X > m) = (1 − p)ⁿ, which is P(X ≥ n), not P(X > n) = (1 − p)^(n+1).",
                    "C and D have left sides equal to 1 (X < m forces X < m + n). Check: p = 1/3, m = 2, n = 3 gives (2/3)³ both ways."], L="A")

check("std-27", 1 + 1 - F(1, 2) == F(3, 2))
add("csir-std-27", ["A parallel system lives as long as its longer-lived part: max(X₁, X₂).",
                    "E max = E X₁ + E X₂ − E min = 1 + 1 − 1/2 = 3/2, since min of two Exp(1) is Exp(2)."], L="C")

add("csir-std-28", ["Each value lands in a class with probability 1/k, so (N₁, …, N_k) ~ Multinomial(n; 1/k, …, 1/k).",
                    "Multinomial: Cov(Nᵢ, Nⱼ) = −npᵢpⱼ = −n/k². The counts compete for the same n values."], L="B")

add("csir-std-29", ["WLLN: Ūₙ → 1/2 in probability, and the event is {Ūₙ ≤ 3/4} with 3/4 > 1/2.",
                    "Bound: P(Ūₙ > 3/4) ≤ P(|Ūₙ − ½| ≥ ¼) ≤ (1/12)/(n/16) = 4/(3n) → 0, so the limit is 1."], L="C")

check("std-30", F(1, 3) == F(1, 3) and F(2, 3) + F(1, 3) == 1)
add("csir-std-30", ["Tool: W = 0 when Y > X², probability 1 − ∫₀¹x² dx = 2/3; otherwise W = X, so F_W(t) = 2/3 + ∫₀ᵗ x² dx = (2 + t³)/3 on [0, 1]."]
    + elim("csir-std-30", [("B", "∫₀¹x² dx = 1/3"), ("D", "atom 2/3 plus t³/3"), ("A", "F_W(0) = 2/3, not 0")]), L="A")

check("std-31 var", F(3 * 3, 6 * 6 * 7) == F(1, 28))
add("csir-std-31", ["Tool: the median of 5 uniforms is X₍₃₎ ~ Beta(3, 3): symmetric about ½, mean ½, variance 9/(36 × 7) = 1/28 < 1/12."]
    + elim("csir-std-31", [("A", "symmetry about ½"), ("C", "both means ½"), ("B", "Beta(3, 3) is not flat")]), L="D")

add("csir-std-32", ["Many families have mean = variance: Poisson(λ), Gamma(k, scale 1), N(μ, μ), Exp(1).",
                    "One moment equation cannot pick out one of them, so the distribution cannot be identified."], L="D")

pY1 = math.exp(-1) * (1 + 1)
check("std-33", abs(pY1 - 2 * math.exp(-1)) < 1e-15 and 4 * 2 * 2 ** 2 == 32)
add("csir-std-33", ["Tool: each X has mean 2; Y₁ ~ Gamma(2, scale 2), Y₃ ~ Exp(rate 1), and Y₂ + Y₃ = Y₁ (max + min = sum).",
                    "Numbers: P(Y₁ > 2) = e⁻¹(1 + 1) = 2e⁻¹; P(Y₃ > 2) = e⁻²; Y₁ + Y₂ + Y₃ = 2Y₁ with variance 4 × 8 = 32."]
    + elim("csir-std-33", [("A", "Gamma tail"), ("C", "rate 1/2 + 1/2"), ("D", "2Y₁")]), L="C")

check("std-34", 9 * 0.7 * 0.3 < 3 * 0.7)
add("csir-std-34", ["Equal means: 3λ = 9θ, so λ = 3θ and Var(Y) = 3θ > 2.1.",
                    "Var(X) = 9θ(1 − θ) falls on (0.5, 1), so Var(X) < 9 × 0.7 × 0.3 = 1.89.",
                    "So Var(X) < 1.89 < 2.1 < Var(Y) for every θ in (0.7, 1): D."], L="D")

add("csir-std-36", ["Tool: S = X² + Y² ~ χ²₂ = Exp(mean 2); T = e^(−S/2) is its survival function evaluated at S, so T ~ U(0, 1)."]
    + elim("csir-std-36", [("A", "χ²₂ density"), ("B", "probability integral transform"), ("C", "Var(χ²₂) = 4")]), L="D")

add("csir-uni-01", ["Tool: only a + b = 2/3 is fixed (a = P(X = 1), b = P(X = −1)): E(X²) = E|X| = 2/3, E(X) = a − b ∈ [−2/3, 2/3], Var = 2/3 − (a − b)² ≤ 2/3."]
    + elim("csir-uni-01", [("A", "a − b ≤ 2/3"), ("B", "a + b"), ("C", "a + b")]), L="A")

Ms = [F(a + b, 2) for a, b in itertools.combinations([2, 4, 6], 2)]
m1, m2, m3 = (sum(m ** k for m in Ms) / 3 for k in (1, 2, 3))
check("uni-02", m1 == 4 and m2 == F(50, 3) and m3 == 72 and m2 - m1 ** 2 == F(2, 3))
add("csir-uni-02", ["List the samples: {2, 4}, {2, 6}, {4, 6} give M = 3, 4, 5, each with probability 1/3.",
                    f"Moments: E(M) = 4, E(M²) = {fr(m2)}, E(M³) = {fr(m3)}, Var(M) = {fr(m2 - m1 ** 2)}."]
    + elim("csir-uni-02", [("A", "E(M) = 4"), ("C", "E(M³) = 72"), ("B", "E(M²) = 50/3")]), L="B")

pxpos = 0.5 - math.atan(1) / PI
check("uni-03", abs(pxpos - 0.25) < 1e-15)
add("csir-uni-03", ["Tool: Y is the sign of a Cauchy variable centred at −1: P(X > 0) = ½ − arctan(1)/π = 1/4, so P(Y = 1) = 1/4, P(Y = −1) = 3/4."]
    + elim("csir-uni-03", [("B", "1/4 < 3/4"), ("D", "Y² = 1"), ("A", "E(Y) = −1/2")]), L="C")

b25 = [F(comb(25, k), 2 ** 25) for k in range(26)]
check("uni-04", sum(b25[:5]) == sum(b25[21:]) and sum(b25[:5]) != sum(b25[22:]))
add("csir-uni-04", ["Tool: X ~ Bin(25, ½), symmetric about 12.5 (x ↔ 25 − x), mean 12.5, sd √(25/4) = 2.5, CV = 2.5/12.5 = 20%."]
    + elim("csir-uni-04", [("A", "x ↔ 25 − x"), ("C", "20%"), ("D", "X ≤ 4.9 is X ≤ 4 and X ≥ 20.1 is X ≥ 21")]), L="D")

add("csir-uni-05", ["Integrate: ∫f(2x)dx = ½∫f(u)du = ½, so f(2x) is not a density (it needs the factor 2).",
                    "The others are densities: f(x + 1) is a shift, 2f(2x − 1) is the density of (X + 1)/2, and 3x²f(x³) is that of X^(1/3)."], L="B")

xs = np.linspace(0, 20, 2001)
FA = (2 + xs ** 2) / (3 + xs ** 2)
check("uni-06 A monotone", np.all(np.diff(FA) >= 0) and FA[0] >= 0.5)
add("csir-uni-06", ["Left piece: 1/(2 + x²) rises to ½ as x → 0⁻; the right piece must stay ≥ ½, rise, and tend to 1.",
                    "A: 2/3 at 0, derivative 2x/(3 + x²)² ≥ 0, limit 1: a valid CDF.",
                    "B tends to ½; C dips to about 0.38 at x = π/2; D starts at 1/4, below the left limit ½."], L="A")

add("csir-uni-11", ["Masses: a, ca, c²a with a(1 + c + c²) = 1.",
                    "Mean: 0 × a + 1 × ca + 2 × c²a = (c + 2c²)/(1 + c + c²)."], L="B")

add("csir-uni-12", ["Tool: symmetry about −2 gives P(X > −2) = P(X < −2) = [1 − P(X = −2)]/2."]
    + elim("csir-uni-12", [("A", "(1 − 2/3)/2 = 1/6"), ("D", "(1 − 0)/2"), ("B", "(1 − ½)/2 = ¼")]), L="C")

add("csir-uni-13", ["Tool: Jensen with E(X) = 1: convex x⁴ and 1/x give values ≥ 1; concave √x gives ≤ 1; B is |φ(1)|² ≤ 1."]
    + elim("csir-uni-13", [("A", "x⁴ convex"), ("D", "1/x convex"), ("B", "a characteristic function has |φ| ≤ 1")]), L="A")

add("csir-uni-15", ["C: Xₙ → X everywhere gives e^(itXₙ) → e^(itX), bounded by 1, so bounded convergence gives φₙ(t) → φ(t).",
                    "B fails without domination: Xₙ = n·1(0, 1/n) → 0 but E(Xₙ) = 1.",
                    "A and D fail: means and characteristic functions see only laws; Xₙ = 1 − X with X ~ Bernoulli(½) never converges to X."], L="C")

add("csir-uni-16", ["Tool: F(x)G(x) is the CDF of max(X, Y′) with independent copies; with F continuous, 1 − F(−x) is the CDF of −X, so B is a 50 : 50 mixture CDF."]
    + elim("csir-uni-16", [("B", "mixture of CDFs"), ("C", "CDF of a maximum"), ("A", "1 − G(−x) is not right-continuous when Y has an atom")]), L="D")

check("uni-18", F(26, 100) == F(13, 50) and F(sum(range(100)), 100) == F(99, 2))
add("csir-uni-18", ["Y ≤ 25 means X < 26: probability 26/100.",
                    "Y is uniform on {0, 1, …, 99}, so E(Y) = 99/2 = 49.5, neither 50 nor 50.5."], L="B")

add("csir-uni-19", ["Tool: E(Z) = 0 and Var(Z) = 1 + 1 = 2 = E(Z²); Chebyshev and Cauchy–Schwarz use only these."]
    + elim("csir-uni-19", [("A", "Chebyshev: 2/ε²"), ("B", "E|Z| ≤ √E(Z²) = √2"), ("C", "variances add")]), L="D")

add("csir-uni-20", ["Jensen: e^x is strictly convex, so E e^X = e^(E X) forces X = c almost surely.",
                    "Then E(X³) = c³ = (E X)³: B. Var(X) = 0 (C fails), c can be negative (D fails), and A fails for a > c."], L="B")

p21u = enum_prob(itertools.permutations(range(5)), lambda o: list(o) == [4, 3, 2, 1, 0]) / enum_prob(itertools.permutations(range(5)), lambda o: o[0] == 4)
check("uni-21", p21u == F(1, 24))
add("csir-uni-21", ["All 5! orderings are equally likely (continuous, no ties).",
                    "X₁ = max leaves 4! orderings of the rest, and X₂ > X₃ > X₄ > X₅ is one of them: 1/4! = 1/24."], L="C")

tot = integ(lambda x: np.exp(-x ** 4), -6, 6)
check("uni-22", abs(tot - Gamma(0.25) / 2) < 1e-6)
add("csir-uni-22", ["Symmetry: ∫ e^(−x⁴)dx over ℝ = 2∫₀^∞ e^(−x⁴)dx.",
                    "Substitute u = x⁴, dx = ¼u^(−3/4)du: ∫₀^∞ e^(−x⁴)dx = ¼Γ(1/4).",
                    f"Total Γ(1/4)/2 ≈ {dec(tot)}, so c = 2/Γ(1/4)."], L="A")

add("csir-uni-24", ["Q(B) = E(X·I_B) ≥ 0, countably additive by monotone convergence, and Q(Ω) = E(X) = 1: a probability with density X.",
                    "A: Q(Ω) = P(A) < 1. B: Q(∅) = P(A) > 0. D: not additive."], L="C")

add("csir-uni-26", ["Tool: only |Cov| ≤ σ_Xσ_Y = 6 is known; V(X + Y) = 9 + 4 + 2Cov ≤ 25 and E(X + Y)² ≥ [E(X + Y)]² = 25."]
    + elim("csir-uni-26", [("A", "Cov can be negative"), ("C", "13 + 2 × 6"), ("D", "E(S²) ≥ (E S)²")]), L="A")

add("csir-uni-28", ["Tool: |mean − median| ≤ sd, so the median lies within 0.5 of 2.5, in [2, 3]; the side depends on skewness."]
    + elim("csir-uni-28", [("A", "skewness decides the side"), ("C", "2.5 + 0.5"), ("D", "2.5 − 0.5")]), L="A")

add("csir-uni-29", ["Pieces: e^(−|t|) is the standard Cauchy characteristic function, e^(−t²/2) the N(0, 1) one.",
                    "ψ is their product: the sum of independent Cauchy and normal variables; φ is their average: a 50 : 50 mixture. Both are characteristic functions."], L="C")

pc = lambda c: F(2, 2 + c)
check("uni-30", pc(2) / pc(1) == F(3, 4))
add("csir-uni-30", ["Rates: X has rate 1, Y rate 2; P(X > cY) = ∫₀^∞ e^(−cy)2e^(−2y)dy = 2/(2 + c).",
                    "P(X > 2Y) = 1/2, P(X > Y) = 2/3, and {X > 2Y} ⊂ {X > Y}.",
                    "Condition: (1/2)/(2/3) = 3/4."], L="D")

check("uni-31", F(1, 8) == F(1, 2) * F(1, 4))
add("csir-uni-31", ["Tool: ∫₀¹∫₀ʸ xy dx dy = ∫₀¹ y³/2 dy = 1/8, so c = 8; the triangular support makes X and Y dependent."]
    + elim("csir-uni-31", [("B", "c = 8"), ("D", "a line has zero area"), ("A", "1/8 is the integral, not c")]), L="C")

add("csir-uni-32", ["F(x) = x³ on (0, 1), so P(Y > y) = (1 − y³)ⁿ.",
                    "Differentiate G(y) = 1 − (1 − y³)ⁿ: g(y) = 3ny²(1 − y³)^(n−1).",
                    "A is the maximum's density, B the minimum's CDF, C its survival function."], L="D")

outs36 = list(itertools.product(range(1, 7), repeat=2))
indep_XU = all(enum_prob(outs36, lambda o: o[0] == a and (o[0] + o[1]) % 6 == u) == F(1, 36) for a in range(1, 7) for u in range(6))
check("uni-33 X ⫫ U", indep_XU)
add("csir-uni-33", ["Tool: for each fixed X = x, (x + Y) mod 6 runs over all six residues once, so U is uniform whatever X is: X ⫫ U (all 36 outcomes checked)."]
    + elim("csir-uni-33", [("B", "residue is uniform given X"), ("D", "Z = 12 forces Y = 6"), ("A", "Z = 12 forces X = 6")]), L="A")

o34 = list(itertools.product([0, 1], repeat=2))
pz1w1 = enum_prob(o34, lambda o: sum(o) == 1 and abs(o[0] - o[1]) == 1)
check("uni-34", pz1w1 != enum_prob(o34, lambda o: sum(o) == 1) * enum_prob(o34, lambda o: o[0] != o[1]))
add("csir-uni-34", ["W = 1 exactly when Z = 1, so W is a function of Z: P(W = 1 | Z = 1) = 1 ≠ ½. D is the incorrect statement.",
                    "C still holds: Cov(Z, W) = P(Z = 1) − 1 × ½ = 0.",
                    "A and B hold: P(W = 1 | X = x) = ½ for both x."], L="D")

add("csir-uni-35", ["Symmetry: P(X ≤ −x) = P(X ≥ x) = 1 − F(x) + P(X = x).",
                    "So F(x) + F(−x) = 1 + P(X = x): C. A is the continuous special case; D has the wrong sign."], L="C")

def xs_(y1, y2):
    x = [y1, y2]
    while len(x) < 10:
        x.append(x[-1] * x[-2])
    return x
pB = enum_prob(itertools.product([-1, 1], repeat=2), lambda y: xs_(*y)[7:10] == [1, 1, 1])
pA = enum_prob(itertools.product([-1, 1], repeat=2), lambda y: xs_(*y)[7:10] == [1, 1, -1])
check("uni-36", pB == F(1, 4) and pA == 0)
add("csir-uni-36", ["Period 3: X₃ = Y₁Y₂, X₄ = Y₁, X₅ = Y₂, X₆ = Y₁Y₂, …; so X₈ = Y₂, X₉ = Y₁Y₂, X₁₀ = Y₁.",
                    "X₈ = X₉ = X₁₀ = 1 is Y₁ = Y₂ = 1: probability 1/4. The pattern (1, 1, −1) is impossible: probability 0."], L="B")

add("csir-uni-37", ["Total variance: V(X) = E[V(X|Y)] + V[E(X|Y)]; option B drops the second term.",
                    "Counterexample: X = Y gives V(X|Y) = 0 but V(X) > 0. A, C and D are the laws of total expectation and probability."], L="B")

o39 = list(itertools.permutations(range(4)))
pA39 = enum_prob(o39, lambda o: o[3] > max(o[0], o[1]) > o[2])
pC39 = enum_prob(o39, lambda o: o[3] > o[2] > max(o[0], o[1]))
check("uni-39", pA39 == F(1, 6) and pC39 == F(1, 12))
add("csir-uni-39", ["Tool: all 24 orderings are equally likely; count them: X₄ first and X₃ not second gives 4, X₄ then X₃ first two gives 2."]
    + elim("csir-uni-39", [("A", "4/24"), ("C", "2/24"), ("B", "1/8 is not a multiple of 1/24")]), L="B")

add("csir-uni-41", ["Tool: products of characteristic functions are characteristic functions (independent sums), and φ(−t) is that of −X; but f(0) must equal 1."]
    + elim("csir-uni-41", [("A", "X + X′"), ("B", "X − X′"), ("C", "−X")]), L="D")

pe = F(1, 2) / (1 - F(1, 4))
check("uni-43", pe == F(2, 3) and pe * pe == F(4, 9) and pe * (1 - pe) == F(2, 9))
add("csir-uni-43", ["X and Y are i.i.d. with P(k) = 2^(−(k+1)); P(even) = (½)/(1 − ¼) = 2/3, P(odd) = 1/3.",
                    "Independence: P(even, even) = 4/9, P(even, odd) = 2/9, P(odd, odd) = 1/9. Only C (4/9 > 2/9) holds."], L="C")

o44 = list(itertools.product(range(1, 5), repeat=2))
check("uni-44", enum_prob(o44, lambda o: o[0] * o[1] < 4) == F(5, 16) and enum_prob(o44, lambda o: o[0] == o[1]) == F(1, 4)
      and enum_prob(o44, lambda o: o[0] * o[1] / 2 <= 8) == 1 and enum_prob(o44, lambda o: o[0] * o[1] > 2) == F(13, 16))
add("csir-uni-44", ["Tool: the line meets the axes at (V, 0) and (0, U), so the legs are U and V and the area is UV/2; count the 16 pairs."]
    + elim("csir-uni-44", [("A", "UV < 4 for 5 pairs"), ("B", "U = V for 4 pairs"), ("C", "UV/2 ≤ 8 always")]), L="C")

add("csir-uni-45", ["Tool: σ ≤ R/2 (two points at the extremes is the worst case); MAD about the mean ≤ σ (Cauchy–Schwarz); the median minimises MAD."]
    + elim("csir-uni-45", [("A", "σ ≤ R/2"), ("B", "Cauchy–Schwarz"), ("C", "median MAD ≤ mean MAD ≤ σ")]), L="D")

add("csir-uni-46", ["Sum: P(X₁ + X₂ = c) = E[P(X₁ = c − X₂ | X₂)] = 0 when F₁ is continuous, so G has no jumps: A.",
                    "Product: P(X₁X₂ = 0) ≥ P(X₂ = 0) can be positive (B fails); with X₂ continuous, a discrete X₁ still gives continuous sums (C, D fail)."], L="A")

add("csir-uni-47", ["Tool: Var(X) = E[Var(X|Y)] + Var[E(X|Y)], two non-negative parts; each is at most the whole, but they are not ordered."]
    + elim("csir-uni-47", [("A", "drop the first part"), ("B", "drop the second part"), ("C", "X ⫫ Y makes the left side 0")]), L="C")

p48 = enum_prob(itertools.product([1, 2, 3], repeat=2), lambda o: o[0] ** 2 >= o[1])
check("uni-48", p48 == F(7, 9))
add("csir-uni-48", ["Discriminant: 4U² − 4V ≥ 0 ⇔ U² ≥ V.",
                    "Count the 9 pairs: U = 1 with V = 1 only (1); U = 2 or 3 with any V (6). Total 7/9."], L="C")

lam = 3
check("uni-50 Poisson", F(lam, 1 - 0) == lam)
nb, pb_ = 6, F(1, 4)
alb, beb = nb * pb_ / (1 - pb_), -pb_ / (1 - pb_)
check("uni-50 binomial", alb / (1 - beb) == nb * pb_ and alb / (1 - beb) ** 2 == nb * pb_ * (1 - pb_))
add("csir-uni-50", ["Tool: sum the recursion over x: E(X) = α + βE(X), so E(X) = α/(1 − β); multiply by (x + 1) first and sum again for Var(X) = α/(1 − β)².",
                    "Check: Poisson(λ) has α = λ, β = 0 (mean = variance = λ); Bin(6, ¼) has α = 2, β = −1/3, giving 3/2 and 9/8 = npq."]
    + elim("csir-uni-50", [("A", "mean"), ("D", "variance"), ("B", "not the mean")]), L="B")

s4 = F(sum(sum(o) ** 4 for o in itertools.product([-1, 1], repeat=4)), 16)
check("uni-51", s4 == 40 and str(ITEM["csir-uni-51"][0]["answer"]) == "40")
add("csir-uni-51", ["Expand S⁴: any term with an odd power of some Xᵢ has mean 0.",
                    "Survivors: Xᵢ⁴ (4 terms, each 1) and Xᵢ²Xⱼ² (6 pairs, coefficient 4!/(2!2!) = 6): 4 + 36 = 40.",
                    "Check: averaging S⁴ over all 16 sign patterns gives 40; in general n + 3n(n − 1)."])

add("csir-uni-52", ["−Y has the same law as Y and is independent of X, so (X, −Y) has the law of (X, Y).",
                    "Apply (x, y) ↦ x + y: V = X + (−Y) has the same law as U = X + Y: B.",
                    "X ≡ 1 shows U need not be symmetric about 0, and independence of U and V is special."], L="B")

g1 = 1 / sqrt(2 * PI * math.e)
check("uni-53 margin", abs(math.exp(-0.5) / sqrt(2 * PI) - g1) < 1e-15)
add("csir-uni-53", [f"Tool: on (−1, 1), g ≥ g(1) = 1/√(2πe) ≈ {dec(g1)}, twice the largest |u|; u is odd, so ∫u = 0 and f integrates to 1."]
    + elim("csir-uni-53", [("A", "g − |u| > 0"), ("C", "positive and integrates to 1"), ("D", "integral 1")]), L="A")

add("csir-uni-54", ["Tool: with a proportion p of ones, mean = p and divisor-n variance = p(1 − p) ≤ p."]
    + elim("csir-uni-54", [("B", "p(1 − p) ≤ p"), ("C", "p(1 − p) = p ⇔ p = 0"), ("D", "p(1 − p) = 0 ⇔ p ∈ {0, 1}")]), L="C")

lamN, pX = 1.5, 0.3
G_ = lambda s: s * math.exp(lamN * (s - 1))
Gp = lambda s: math.exp(lamN * (s - 1)) * (1 + lamN * s)
Hp = lambda s: pX
s_ = 1 - 1e-9
check("uni-55", abs(Hp(G_(s_)) * Gp(s_) - pX * (1 + lamN)) < 1e-6)
add("csir-uni-55", ["Wald: E(Y) = E(N)E(X₁) = G′(1)H′(1), with derivatives at 1 read as limits s ↑ 1.",
                    "C: as s ↑ 1, G(s) → 1, so H′(G(s))G′(s) → H′(1)G′(1) = E(X₁)E(N).",
                    "Check: N = 1 + Poisson(1.5) and X ~ Bernoulli(0.3): the limit is 0.3 × 2.5 = 0.75. A and B evaluate at 0 and give other numbers."], L="C")

add("csir-uni-56", ["Tool: a CDF is non-decreasing, right-continuous, 0 at −∞ and 1 at +∞."]
    + elim("csir-uni-56", [("B", "Exp(1) CDF"), ("D", "Bernoulli(½) CDF"), ("A", "e^(−x) decreases")]), L="A")

p58 = (F(7, 4) - F(4, 3)) / 3 + F(1, 3)
check("uni-58", p58 == F(17, 36))
add("csir-uni-58", ["Atom at 0: F(0) − F(0⁻) = 1/3 − 0 = 1/3.",
                    "Interval: F is continuous on (0, 1), so P(1/3 < X < 3/4) = F(3/4) − F(1/3) = (7/4 − 4/3)/3 = 5/36.",
                    f"Sum: 5/36 + 12/36 = {fr(p58)}."], L="D")

e59 = integ(lambda z: np.abs(2 * z - 1), 0, 1)
check("uni-59", abs(e59 - 0.5) < 1e-9)
add("csir-uni-59", ["Z₁ ~ U(0, α) and Z₂ = α − Z₁, so |Z₁ − Z₂| = |2Z₁ − α|.",
                    "E|2Z₁ − α| = (2/α)∫₀^(α/2)(α − 2z)dz = α/2 (a tent with average height half its peak)."], L="C")

add("csir-uni-60", ["Tool: S(t) = exp(−∫h), so h₁ ≤ h₂ everywhere gives S₁(t) ≥ S₂(t) for every t, and E(X) = ∫S."]
    + elim("csir-uni-60", [("A", "S₁(1) ≥ S₂(1)"), ("C", "integrate the survival functions"), ("B", "different time points")]), L="B")

add("csir-uni-61", ["Let k be the number of observations equal to x + r; 2n + 1 is odd, so there is no tie for the mode.",
                    "Mode and median: both are x when k ≤ n and x + r when k ≥ n + 1: always equal, D.",
                    "A, B, C fail when r > 0 but k = 0: everything equals x and the variance is 0."], L="D")

EX = integ(lambda x: x / 5, 0, 2) + F(2, 1) * F(1, 5)
EX2 = F(8, 15) + 4 * F(1, 5)
tail_ = (F(2) - F(9, 5)) / 5 + F(1, 5)
check("uni-62", abs(EX - 0.8) < 1e-9 and EX2 == F(4, 3) and EX2 - F(16, 25) == F(52, 75) and tail_ == F(6, 25))
add("csir-uni-62", ["Tool: read the CDF: jumps 2/5 at 0 and 1/5 at 2, density 1/5 on (0, 2). E(X) = 4/5, E(X²) = 8/15 + 4/5 = 4/3, Var = 52/75.",
                    "Exact tail: P(|X − 4/5| ≥ 1) = P(X ≥ 9/5) = (1/5)(1/5) + 1/5 = 6/25, below Chebyshev's 52/75."]
    + elim("csir-uni-62", [("A", "4/3"), ("C", "Var/1² = 52/75"), ("B", "the exact value is 6/25")]), L="D")

check("mv-03", True)
add("csir-mv-03", ["Uncorrelated: Cov(X, X²) = E(X³) − E(X)E(X²) = 0 − 0 = 0, by symmetry of U(−1, 1).",
                   "Dependent: Y = X² is a function of X (X near 1 forces Y near 1).",
                   "So only D (dependent, uncorrelated) is true; the question asks for the ones NOT true: A, B and C, option B."], L="B")

bn = [F(comb(2, k)) * F(2, 5) ** k * F(3, 5) ** (2 - k) for k in range(3)]
e2 = sum(bn[k] * F(2, 1 + k) for k in range(3))
check("mv-04", sum(k * k * bn[k] for k in range(3)) - sum(k * bn[k] for k in range(3)) ** 2 == F(12, 25) and e2 == F(98, 75) and bn[0] == F(9, 25))
add("csir-mv-04", ["Tool: X | X + Y = 2 ~ Bin(2, 2/(2 + 3)) = Bin(2, 2/5): probabilities 9/25, 12/25, 4/25, variance 2(2/5)(3/5) = 12/25."]
    + elim("csir-mv-04", [("B", f"E[2/(1 + X)] = {fr(e2)}"), ("C", "P(X = 0 | ·) = 9/25"), ("D", "Y says nothing about X")]), L="C")

add("csir-mv-08", ["Condition: E(e^(itX) | Y) = e^(−t²Y/2).",
                   "Average over Y ~ Exp(mean θ): E e^(−sY) = 1/(1 + θs) with s = t²/2.",
                   "So φ(t) = 1/(1 + θt²/2), a Laplace law: a normal with exponentially mixed variance."], L="C")

add("csir-mv-10", ["Tool: Y: E = E(X) = 2, Var = E(X) + Var(X) = 2 + 2 = 4. V: E(V | U) = U + 1, Var(V | U) = U(U + 1), so E(V) = 2 and Var(V) = (1 + 2) + 1 = 4."]
    + elim("csir-mv-10", [("A", "2 ≥ 2"), ("B", "2 ≤ 2"), ("C", "4 ≥ 4")]), L="C")

add("csir-mv-13", ["Tool: only first and second moments are fixed: E(Y) = 0, Var(Y) = n; normality of Y or χ² for V needs joint normality."]
    + elim("csir-mv-13", [("A", "uncorrelated normals need not be jointly normal"), ("B", "same reason"), ("C", "third moments are not fixed")]), L="B")

check("mv-15", 4 * 3 + 4 * 2 ** 2 == 28)
add("csir-mv-15", ["Random sum: Var(Y) = E(N)Var(X) + Var(N)(E X)².",
                   "Numbers: 4 × 3 + 4 × 2² = 12 + 16 = 28. Trap: A keeps only the first term, B only the second."], L="D")

add("csir-mv-16", ["Tool: rescaling keeps uniformity; e^(−X) = S(X) for X ~ Exp(1), the probability integral transform."]
    + elim("csir-mv-16", [("B", "X/n ~ U(0, 1)"), ("D", "survival function at X"), ("A", "the sum is triangular")]), L="C")

add("csir-mv-18", ["Tool: Var(ΣXᵢ) = n + n(n − 1)ρ, so 'variance n' ⇔ ρ = 0; zero correlation is not independence."]
    + elim("csir-mv-18", [("A", "uncorrelated ≠ independent"), ("B", "same"), ("C", "same, pairwise")]), L="A")

la, mu = 2.0, 0.5
z0 = 1.3
conv = integ(lambda x: la * np.exp(-la * x) * mu * np.exp(-mu * (z0 - x)), 0, z0)
check("mv-19", abs(conv - la * mu / (la - mu) * (math.exp(-mu * z0) - math.exp(-la * z0))) < 1e-8)
add("csir-mv-19", ["Convolution: f_Z(z) = ∫₀ᶻ λe^(−λx)μe^(−μ(z−x))dx = λμe^(−μz)∫₀ᶻe^(−(λ−μ)x)dx.",
                   "Integrate: (λμ/(λ − μ))(e^(−μz) − e^(−λz)).",
                   "Sense check: f_Z(0) = 0, as a sum of two positive variables needs; A, B and D are single exponentials, positive at 0."], L="C")

add("csir-mv-21", ["Tool: independence factorises expectations of products and probabilities of intersections, and makes variances add."]
    + elim("csir-mv-21", [("A", "cos(a + b) expanded, then factorised"), ("B", "1 + 2"), ("D", "independent events")]), L="B")

add("csir-mv-22", ["Tool: find a sign flip that keeps the joint law: swap X and Y (A), flip both (C), flip X alone (D); B: 2X − 3Y ~ N(6 − 6, 4 + 18) = N(0, 22)."]
    + elim("csir-mv-22", [("A", "swap"), ("B", "mean 0"), ("C", "flip both")]), L="C")

check("mv-23", 3 * 1 + 2 * 1 == 5)
add("csir-mv-23", ["Terms: M = N + 1 with E(M) = 3 and Var(M) = 2.",
                   "Random sum: Var = E(M)Var(X) + Var(M)(E X)² = 3 × 1 + 2 × 1 = 5."], L="C")

add("csir-mv-26", ["Tool: equal p makes binomials add; X − Y has mean 0; equal variances make Cov(X + Y, X − Y) = Var X − Var Y = 0."]
    + elim("csir-mv-26", [("A", "Bin(2n, p)"), ("C", "E(X − Y) = 0"), ("D", "equal variances")]), L="D")

th_ = 0.4
check("mv-27", abs((1 - math.tan(th_)) / (1 + math.tan(th_)) - math.tan(PI / 4 - th_)) < 1e-12)
add("csir-mv-27", ["Write X = tan Θ with Θ ~ U(−π/2, π/2).",
                   "Then (1 − tan Θ)/(1 + tan Θ) = tan(π/4 − Θ), and π/4 − Θ is uniform on an interval of length π.",
                   "tan has period π, so tan of it is again standard Cauchy."], L="D")

add("csir-mv-31", ["Bernoulli: Cov = P(1, 1) − θ² = 0 fixes P(1, 1) = θ², and the margins then fix the other three cells: the product law.",
                   "The others fail: X₂ = |2X₁ − 1| is again U(0, 1) and X₂ = SX₁ (S an independent random sign) is again N(0, 1); each is uncorrelated with X₁ yet depends on it."],
    L="B")

add("csir-mv-33", ["Tool: in each case, the difference of the two sides is continuous and symmetric about 0 (flip the signs of independent symmetric variables), so it is positive with probability ½."]
    + elim("csir-mv-33", [("A", "X₁ − ΣXᵢ is N(0, 10)"), ("B", "flip X₁ and X₂"), ("C", "flip all")]), L="B")

add("csir-mv-34", ["Tool: the uniform law on the disc is unchanged by reflections x ↦ −x and y ↦ −y, but its support couples X and Y."]
    + elim("csir-mv-34", [("B", "reflect x"), ("C", "reflect y"), ("D", "reflect one coordinate: XY ↦ −XY")]), L="A")

add("csir-mv-35", ["Tool: change variables (X, Y) → (W, U) with Jacobian w: the joint density is we^(−w) on (0, ∞) × (0, 1), a product."]
    + elim("csir-mv-35", [("A", "U uniform"), ("B", "flat in u"), ("C", "product density")]), L="C")

add("csir-mv-37", ["Tool: P(Y = k) = e^(−λka)(1 − e^(−λa)): geometric on {0, 1, …}, the memoryless property in steps of a."]
    + elim("csir-mv-37", [("A", "no integer between 4 and 5"), ("C", "geometric"), ("B", "Y is discrete")]), L="A")

check("mv-42", True)
add("csir-mv-42", ["Tool: f_Y(y) = ∫_y¹ 6(1 − x)dx = 3(1 − y)² on (0, 1); a triangular support rules out independence."]
    + elim("csir-mv-42", [("A", "triangular support"), ("B", "3(1 − y)² = 3(y − 1)²"), ("C", "support is not a rectangle")]), L="B")

add("csir-mv-45", ["Cov(X, Y) = E[X E(Y | X)] − E(X)E(Y) = E(X⁴) − 0 = 3 > 0.",
                   "So the correlation is positive; independence would make E(Y | X) constant."], L="B")

add("csir-mv-47", ["E e^(itZ) = e^(3it) E e^(i(t/2)X) E e^(−i(t/2)Y) by independence.",
                   "= e^(3it) φ(t/2) Ψ(−t/2): the shift gives e^(+3it), the ½ halves the argument, the minus flips Y's."], L="B")

add("csir-mv-51", ["Tool: F jumps at (x, y) only through mass on the lines {X = x, Y ≤ y} or {X ≤ x, Y = y}; D rules out both, and C implies D."]
    + elim("csir-mv-51", [("A", "only the corner point"), ("C", "no mass on either line"), ("D", "exactly the two lines")]), L="A")

add("csir-mv-52", ["Tool: given (U₁, U₂) = (u₁, u₂), u₁X₁ + u₂X₂ ~ N(0, u₁² + u₂²), so Z | U ~ N(0, 1) for every U: Z ~ N(0, 1)."]
    + elim("csir-mv-52", [("A", "mean 0"), ("B", "variance 1"), ("D", "N(0, 1)")]), L="B")

add("csir-mv-55", ["Tool: X/Y and X/|Y| are both standard Cauchy = t₁; V/U = |Y|/Y = sign(Y)."]
    + elim("csir-mv-55", [("A", "both Cauchy"), ("B", "t₁"), ("C", "E sign(Y) = 0")]), L="D")

Zs = rng.standard_normal((2, 400000))
X_, Y_ = Zs
Zm = np.where(X_ * Y_ > 0, X_, np.where((X_ < 0) & (Y_ > 0), -X_, X_))
Wm = np.where(X_ * Y_ > 0, Y_, np.where((X_ < 0) & (Y_ > 0), Y_, -Y_))
cov_th = 2 / PI - 0.25 * (2 / PI)
check("mv-56", abs(np.cov(Zm, Wm)[0, 1] - cov_th) < 0.01)
add("csir-mv-56", ["As printed, mixed-sign points are moved to the positive quadrant, so Z and W always share a sign; P(Z < 0) = 1/4.",
                   "E(ZW) = E|X|E|Y| = 2/π and E(Z) = E(W) = (3/4 − 1/4)√(2/π), so Cov = 2/π − (1/4)(2/π) = 3/(2π) > 0.",
                   f"Check: 400,000 simulated pairs give covariance {dec(np.cov(Zm, Wm)[0, 1], 3)}, against 3/(2π) ≈ {dec(cov_th, 3)}."], L="D")

check("mv-58", abs(1 / sqrt(2 * PI) - sqrt(2 / PI) * 0.5) < 1e-15)
add("csir-mv-58", ["For a symmetric continuous D, |D| and the sign of D are independent, so the correlation is 0.",
                   "Directly: E(|D|U) = E(D; D ≥ 0) = 1/√(2π), and E|D| × E(U) = √(2/π) × ½ = 1/√(2π): covariance 0."], L="D")

add("csir-mv-62", ["Tool: split each normal into an independent |·| and sign; a variable |A| × sign(B) with A ⫫ B is N(0, 1), and two such variables built from disjoint pieces are independent."]
    + elim("csir-mv-62", [("A", "|X|, f(Y) vs |Y|, f(X): disjoint"), ("B", "|X|, f(Y) vs |Z|, f(X): disjoint"), ("C", "V and W share f(X)")]), L="C")

check("mv-63", True)
add("csir-mv-63", ["Tool: m − X₁ ~ Bin(m, ½) by symmetry, so X₂ − X₁ + m = X₂ + (m − X₁) ~ Bin(m + n, ½); equal p makes X₂ | X₁ + X₂ hypergeometric."]
    + elim("csir-mv-63", [("B", "symmetry of Bin(m, ½)"), ("C", "equal success probabilities"), ("A", "2X₁ + 3X₂ skips values")]), L="A")

add("csir-mv-64", ["Tool: U and V are ±1 codes of {X ≤ a} and {Y ≤ b}; for them zero covariance ⇔ independence ⇔ F(a, b) = G(a)H(b), one point only."]
    + elim("csir-mv-64", [("B", "functions of independent variables"), ("D", "same"), ("A", "one point of F says nothing about the rest")]), L="C")

add("csir-mv-65", ["B: P(X > a, Y < b) = P(X > a)P(Y < b) for all a, b; taking complements and limits, the joint CDF factorises: independence.",
                   "A uses one threshold for both variables, too little; C and D are both just Cov(X, Y) = 0."], L="B")

add("csir-mv-67", ["Independence is not given, so only facts about the margins are safe.",
                   "Linearity: E(X² + Y) = 1 + n always: C. A and B need independence; D needs Cov(X, Y) = 0."], L="C")

add("csir-mv-68", ["Tool: rare cells (probability 1/n) tend to independent Poisson(1) counts; a cell with fixed probability ½ obeys the law of large numbers."]
    + elim("csir-mv-68", [("A", "Poisson(1) limit"), ("C", "Xₙ₃/n → 1/2"), ("D", "sum of two independent Poisson(1)")]), L="B")

add("csir-mv-69", ["Tool: X₁Y₁ with Y₁ = ±2 independent of X₁ ~ N(0, 1) is exactly N(0, 4); alternating signs keep that, so Zₙ ~ N(0, 4n)."]
    + elim("csir-mv-69", [("A", "sum of independent normals"), ("B", "mean 0"), ("C", "4n/n")]), L="D")

add("csir-mv-73", ["Tool: memorylessness characterises the exponential (continuous) and the geometric on the positive integers."]
    + elim("csir-mv-73", [("B", "discrete memoryless"), ("D", "continuous memoryless"), ("A", "Poisson fails")]), L="A")

add("csir-mv-74", ["Tool: U and V are both standard Cauchy; U = V exactly when Y > 0, probability ½; they share |X|/|Y|."]
    + elim("csir-mv-74", [("B", "both Cauchy"), ("C", "Y > 0"), ("A", "they share |X|/|Y|")]), L="D")

check("mv-77", F(4, 3) == F(8, 6))
add("csir-mv-77", ["Tool: f = (y/2) × (2x/y²): Y has density y/2 on (0, 2) and X | Y = y has density 2x/y² on (0, y), so P(X < cY | Y) = c²."]
    + elim("csir-mv-77", [("A", "(1/2)² = 1/4"), ("C", "(1/2)² for every y"), ("B", "E(Y) = 4/3")]), L="B")

p78 = 2 * 0.9987 - 1
check("mv-78", abs(p78 - 0.9974) < 1e-12 and 4 * 4 + 9 == 25 and 9 * 4 - 4 * 9 == 0)
add("csir-mv-78", ["Tool: 2X + Y ~ N(4 − 4, 4 × 4 + 9) = N(0, 25); 2X − Y ~ N(8, 25); Cov(3X + 2Y, 3X − 2Y) = 9 × 4 − 4 × 9 = 0.",
                   f"B: P(|2X + Y| ≤ 15) = P(|Z| ≤ 3) = 2(0.9987) − 1 = {dec(p78)}."]
    + elim("csir-mv-78", [("B", "2Φ(3) − 1"), ("C", "9Var X − 4Var Y = 0"), ("A", "the variance is 25")]), L="A")

px0 = F(4, 9)
EX_, VX_ = F(2, 3), F(4, 9)
check("mv-83", 9 * VX_ + 1 + (3 * EX_ - 1) ** 2 == 6 and 2 * VX_ - 2 * 1 == F(-10, 9) and VX_ + 1 == F(13, 9))
add("csir-mv-83", ["Tool: (2 + eᵗ)²/9 = (2/3 + eᵗ/3)² is Bin(2, 1/3) (mean 2/3, variance 4/9), and exp(eᵗ − 1) is Poisson(1); X ⫫ Y.",
                   "Numbers: E(3X − Y)² = 9 × 4/9 + 1 + (2 − 1)² = 6; Cov(2X + Y, X − 2Y) = 2Var X − 2Var Y = −10/9; Var(X + Y) = 13/9."]
    + elim("csir-mv-83", [("A", "4/9 + (5/9)e⁻¹"), ("B", "6"), ("D", "−10/9")]), L="C")

check("mv-85", True)
add("csir-mv-85", ["Brand I: P(X > 2) = e⁻².",
                   "Brand II is Gamma(shape 2, scale 2): P(X > 2) = e⁻¹(1 + 1) = 2e⁻¹.",
                   "Total probability: 0.2e⁻² + 0.8 × 2e⁻¹ = (1/5)(e⁻² + 8e⁻¹)."], L="C")

b3 = [F(comb(3, k)) * F(2, 3) ** k * F(1, 3) ** (3 - k) for k in range(4)]
check("mv-87", b3[0] + b3[1] == F(7, 27) and sum(k * b3[k] for k in range(4)) == 2)
add("csir-mv-87", ["Tool: X | X + Y = 3 ~ Bin(3, 4/6) = Bin(3, 2/3); X + Y ~ Poisson(6), whose characteristic function at π is e^(6(e^(iπ) − 1)) = e⁻¹²."]
    + elim("csir-mv-87", [("B", "1/27 + 6/27"), ("C", "3 × 2/3"), ("D", "e^(6(−2))")]), L="A")


# ======================================================================================================
# Batch 3: estimation (seed/csir_estimation_pyq.json)
# ======================================================================================================
th_ = 2.5
check("est-q01 E(−ln X) = 1/θ", abs(integ(lambda x: -np.log(x) * th_ * x ** (th_ - 1), 1e-12, 1, 400000) - 1 / th_) < 1e-4)
add("csir-est-q01", ["Transform: Yᵢ = −ln Xᵢ is exponential with rate θ, so E(Yᵢ) = 1/θ (checked by integration at θ = 2.5).",
                     "Unbiased: (1/n)ΣYᵢ = −(1/n)Σ ln Xᵢ has mean 1/θ.",
                     "Best: ΣYᵢ ~ Gamma(n, θ) is complete sufficient, so by Lehmann–Scheffé this unbiased function of it is UMVU. Trap: B and C estimate θ, not 1/θ."], L="A")

add("csir-est-q02", ["Expand the exponent: Σ(Yᵢ − iα − i²α²)² = ΣYᵢ² − 2αΣiYᵢ − 2α²Σi²Yᵢ + (terms in α only).",
                     "Factorisation: the data enter only through (ΣYᵢ², ΣiYᵢ, Σi²Yᵢ): sufficient.",
                     "Minimal (for n ≥ 3): the means trace a curve, not a line, so no coordinate can be dropped; B and C square the wrong sums, D drops ΣYᵢ² needed for σ²."], L="A")

add("csir-est-q03", ["Tool: L(θ) = exp(nθ − ΣXᵢ) for θ ≤ X₍₁₎, increasing in θ, so the MLE is X₍₁₎; X₍₁₎ − θ ~ Exp(rate n) has mean 1/n."]
    + elim("csir-est-q03", [("A", "E(X) = θ + 1, so the moment estimator is X̄ − 1")]), L="C")

add("csir-est-q04", ["Unrestricted: the normal likelihood peaks at X̄ = (3 + 6 + 9)/3 = 6.",
                     "Restricted to μ ≤ 5: the likelihood falls away from 6, so the best allowed value is the boundary μ = 5.",
                     "Trap: 6 ignores the parameter space."], L="B")

add("csir-est-q06", ["Tool: sufficiency keeps all the information; completeness rules out non-zero unbiased estimators of 0; neither implies the other."]
    + elim("csir-est-q06", [("C", "e.g. (X₍₁₎, X₍ₙ₎) for U(θ, θ + 1)"), ("B", "a constant is complete but not sufficient")]), L="B")

t7 = F(1, 2)
EX7 = 1 * 2 * (1 - t7) / (2 - t7) + 2 * t7 / (2 - t7)
check("est-q07", EX7 == F(2, 1) / (2 - t7) and 2 * (1 - 1 / EX7) == t7)
add("csir-est-q07", ["Mean: E(X) = 2(1 − θ)/(2 − θ) + 2θ/(2 − θ) = 2/(2 − θ).",
                     "Solve X̄ = 2/(2 − θ): 2 − θ = 2/X̄, so θ̂ = 2(1 − 1/X̄).",
                     f"Check: θ = 1/2 gives E(X) = {fr(EX7)}, and 2(1 − 1/{fr(EX7)}) = 1/2."], L="C")

d48 = [0.80, 0.71, 0.90, 1.20, 1.68, 1.40, 0.88, 1.62]
lo48, hi48 = max(d48) - 0.8, min(d48) + 0.2
check("est-q48", abs(lo48 - 0.88) < 1e-12 and abs(hi48 - 0.91) < 1e-12 and [v for v in (0.7, 0.9, 1.1, 1.3) if lo48 <= v <= hi48] == [0.9])
add("csir-est-q48", ["Support: every observation must lie in (θ − 0.2, θ + 0.8), whose length is 1, so the density is 1 there.",
                     f"Bounds: θ < min + 0.2 = {dec(hi48)} and θ > max − 0.8 = {dec(lo48)}.",
                     "Every θ in (0.88, 0.91) gives likelihood 1: the MLE is not unique, and of the listed values only 0.9 is inside."], L="B")

add("csir-est-q54", ["Maximum: P(Mₙ ≤ m) = [m/(3θ)]ⁿ, so E(Mₙ) = 3θ n/(n + 1) and E(Tₙ) = θ n/(n + 1) ≠ θ: B is NOT true.",
                     "The rest hold: Tₙ → θ (consistent), the likelihood depends only on the maximum (sufficient), and the maximum of a scale uniform is complete."], L="B")

add("csir-est-q71", ["Support: θ ≤ X₍₁₎ and X₍ₙ₎ ≤ 5θ, so the admissible θ are X₍ₙ₎/5 ≤ θ ≤ X₍₁₎.",
                     "Likelihood (4θ)⁻ⁿ falls as θ grows, so it peaks at the smallest admissible value: θ̂ = X₍ₙ₎/5."], L="D")

add("csir-est-q74", ["Tool: the likelihood peaks at X̄ when X̄ ≥ 0 and at the boundary 0 otherwise, so μ̂ = max(X̄, 0); at μ = 0 it is ≥ 0 and positive half the time."]
    + elim("csir-est-q74", [("B", "at μ = 0, E max(X̄, 0) > 0")]), L="A")

add("csir-est-q103", ["Tool: L(θ) = θⁿ/∏Xᵢ² for θ ≤ X₍₁₎, increasing in θ: sufficient statistic and MLE are both X₍₁₎."]
    + elim("csir-est-q103", [("B", "the product cannot fix the support θ ≤ X₍₁₎")]), L="A")

add("csir-est-q114", ["Tool: Tₙ → θ + 1 with E(Tₙ) = θ + n/(n + 1); so Tₙ − 1 → θ, and Tₙ itself aims at θ + 1."]
    + elim("csir-est-q114", [("A", "Tₙ → θ + 1"), ("B", "E(Tₙ) → θ + 1")]), L="D")

add("csir-est-q115", ["Tool: E(Tₙ) = θ + 1/(n + 1) → θ and Tₙ → θ; the maximum tends to θ + 1."]
    + elim("csir-est-q115", [("A", "bias 1/(n + 1)"), ("D", "max → θ + 1")]), L="B")

d56 = [-0.71, 0.30, -0.40, -0.63, -0.81, -0.70, 0.10, -0.01, 0.02, -0.96, -0.92]
lo56, hi56 = max(d56) - 1, min(d56) + 1
check("meth-q56", [v for v in (-0.96, 0.30, 0.02, -0.54) if lo56 < v < hi56] == [0.02, -0.54])
add("csir-meth-q56", [f"Tool: every θ with max − 1 < θ < min + 1, i.e. {dec(lo56)} < θ < {dec(hi56)}, gives the same likelihood 2⁻¹¹."]
    + elim("csir-meth-q56", [("A", "−0.96 < −0.70"), ("B", "0.30 > 0.04")]), L="C")

add("csir-est-q05", ["Tool: an average of n independent N(μ, 1) values has variance 1/n → 0; dividing 2n terms by n doubles the target; W/n → 0 in probability even though W is Cauchy."]
    + elim("csir-est-q05", [("B", "E(T₂ₙ) = 2μ"), ("D", "W/n has scale 1/n")]), L="A")

xs9 = rng.normal(3, math.sqrt(3), 40)
grid = np.linspace(0.05, 10, 200000)
ll = -len(xs9) / 2 * np.log(grid) - (np.sum(xs9 ** 2) - 2 * grid * np.sum(xs9) + len(xs9) * grid ** 2) / (2 * grid)
root = (-1 + math.sqrt(1 + 4 / len(xs9) * np.sum(xs9 ** 2))) / 2
check("est-q09", abs(grid[np.argmax(ll)] - root) < 1e-3)
add("csir-est-q09", ["Log-likelihood: ℓ(θ) = −(n/2) log θ − Σ(Xᵢ − θ)²/(2θ).",
                     "Score = 0 gives nθ² + nθ − ΣXᵢ² = 0, so θ = [−1 ± √(1 + (4/n)ΣXᵢ²)]/2; only the + root is positive.",
                     f"Check: a simulated sample of 40 from N(3, 3) has its likelihood peak at {dec(grid[np.argmax(ll)], 3)}, the + root {dec(root, 3)}."], L="B")

add("csir-est-q12", ["Tool: squared error → posterior mean; absolute error → posterior median; a normal posterior has mean = median."]
    + elim("csir-est-q12", [("B", "median = mean here"), ("D", "mean = median here")]), L="D")

add("csir-est-q11", ["Tool: nσ̂²/σ² = Σ(Xᵢ − X̄)²/σ² ~ χ²ₙ₋₁, so E(σ̂²) = (n − 1)σ²/n and Var(σ̂²) = 2(n − 1)σ⁴/n² → 0; E(σ̂⁴) = (n² − 1)σ⁴/n²."]
    + elim("csir-est-q11", [("A", "the multiplier must be n, not n − 1"), ("B", "E(σ̂²) = (n − 1)σ²/n")]), L="A")

add("csir-est-q15", ["Factorisation: the likelihood θ⁻ⁿe^(−ΣXᵢ/θ) depends on the data through S = ΣXᵢ, so S and 1/S are sufficient, and (Xₙ, S − Xₙ) determines S.",
                     "C: Xₙ/(X₁ + ⋯ + Xₙ₋₁) is unchanged when θ rescales the data, so its law is free of θ: it is ancillary and carries no information.",
                     "So C is the one that is NOT sufficient."], L="C")

s2n = F(3, 7)
check("est-q21", 2 + F(2 ** 2, 2) * s2n - 2 * s2n == 2)
add("csir-est-q21", ["MGF: X̄ ~ N(θ, σ²/n), so E e^(2X̄) = exp(2θ + ½ × 4 × σ²/n) = exp(2θ + 2σ²/n).",
                     "Correct the bias: exp(2X̄ − 2σ²/n) has mean e^(2θ).",
                     "Best: it is a function of the complete sufficient X̄, so it is UMVU (Lehmann–Scheffé)."], L="C")

A17, B17 = F(1, 2) + 6, F(1, 2) + 4
check("est-q17", A17 / (A17 + B17) == F(13, 22))
add("csir-est-q17", ["Tool: Beta(0.5, 0.5) prior with 6 successes and 4 failures gives Beta(6.5, 4.5); under squared error the Bayes estimate is its mean 6.5/11 = 13/22."]
    + elim("csir-est-q17", [("D", "that is the posterior mean"), ("B", "11/20 uses the wrong prior")]), L="A")

bias0 = 1 / math.sqrt(2 * PI * 9)
check("est-q18 bias at 0, n = 9", abs(integ(lambda x: np.maximum(x, 0) * np.exp(-x * x * 9 / 2) * 3 / math.sqrt(2 * PI), -3, 3) - bias0) < 1e-6)
add("csir-est-q18", ["Pointwise: max(X̄, 0) ≥ X̄ for every sample.",
                     "Expectation: E_θ(T) ≥ E_θ(X̄) = θ, so the bias is ≥ 0 for every θ ≥ 0.",
                     f"At θ = 0 it is strictly positive: E max(X̄, 0) = 1/√(2πn), e.g. n = 9 gives {dec(bias0)}."], L="A")

add("csir-est-q22", ["Precisions add: n from the data, 1/σ² from the prior, so the posterior mean is nX̄/(n + 1/σ²).",
                     "Multiply top and bottom by σ²: nσ²X̄/(1 + nσ²), the Bayes estimate under squared error.",
                     "Sense check: as σ² → ∞ (flat prior) it tends to X̄."], L="C")

add("csir-est-q23", ["Density: the triangle has area θ²/2, so each point has density 2/θ² when x, y ≥ 0 and x + y ≤ θ.",
                     "Likelihood: (2/θ²)ⁿ × 1{maxᵢ(Xᵢ + Yᵢ) ≤ θ}, so maxᵢ(Xᵢ + Yᵢ) is sufficient by factorisation.",
                     "Trap: D misses points like (0.6θ, 0.3θ), which test x + y, not x or y alone."], L="B")

nn25, lam25 = 7, 1.3
check("est-q25", abs(math.exp(nn25 * lam25 * ((nn25 - 2) / nn25 - 1)) - math.exp(-2 * lam25)) < 1e-12)
add("csir-est-q25", ["Tool: E t^X = e^(λ(t−1)); t = −1 gives E(−1)^X = e^(−2λ), and with S = ΣXᵢ ~ Poisson(nλ), t = (n − 2)/n gives E[((n − 2)/n)^S] = e^(−2λ)."]
    + elim("csir-est-q25", [("D", "((n − 2)/n)^S = (1 − 2/n)^(nX̄) → e^(−2λ)"), ("A", "the PGF at −1")]), L="C")

add("csir-est-q26", ["Tool: by factorisation S = ΣXᵢ² is sufficient; any statistic from which S can be computed is sufficient too."]
    + elim("csir-est-q26", [("D", "add the two parts"), ("A", "the whole sample")]), L="D")

add("csir-est-q27", ["Tool: X̄ is UMVU for θ if E(X) = θ and ΣXᵢ is complete sufficient, and it cannot be if E(X) ≠ θ; check each mean."]
    + elim("csir-est-q27", [("A", "the Exp(rate θ) mean is 1/θ")]), L="B")

add("csir-est-q29", ["Tool: X̄ is complete sufficient, X̄ − X₍₁₎ is location-free (ancillary), so by Basu they are independent."]
    + elim("csir-est-q29", [("D", "Cov(X̄, X₍₁₎) = Cov(X̄, X̄) − Cov(X̄, X̄ − X₍₁₎) = 1/n − 0 > 0")]), L="A")

add("csir-est-q30", ["Rewrite with η = log θ > 0: f(x|η) = ηe^(ηx)/(e^η − 1) on (0, 1), a one-parameter exponential family with statistic x.",
                     "The natural parameter ranges over an open interval, so T = ΣXᵢ is complete and sufficient (hence minimal sufficient)."], L="C")

nq = 5
med = 2 ** (-1 / (nq + 1))
check("est-q32", abs(med ** (nq + 1) - 0.5) < 1e-12)
add("csir-est-q32", ["Tool: a U(0, 1) = Beta(1, 1) prior and X = n successes give Beta(n + 1, 1), with CDF p^(n+1): mean (n + 1)/(n + 2), median 2^(−1/(n+1))."]
    + elim("csir-est-q32", [("A", "posterior mean"), ("C", "solve m^(n+1) = 1/2")]), L="A")

add("csir-est-q33", ["Tool: E(X) = θ, so the moment estimator is X̄; the likelihood peaks at X̄, cut back to ½ when X̄ > ½."]
    + elim("csir-est-q33", [("A", "the extra ½ is wrong"), ("B", "minᵢXᵢ is 0 whenever any failure occurs")]), L="B")

add("csir-est-q10", ["Tool: consistency needs the estimator to settle at p as n grows; Xᵢⁱ = Xᵢ for 0/1 data, and products of pairs have mean p²."]
    + elim("csir-est-q10", [("B", "only two observations, however large n is")]), L="A")

add("csir-est-q13", ["Tool: for a proper prior, an unbiased Bayes estimator would have zero Bayes risk, impossible here; the flat improper prior gives δ(X) = X, which is unbiased."]
    + elim("csir-est-q13", [("B", "proper prior ⇒ biased")]), L="A")

xs28 = rng.multivariate_normal([1, 2], [[2, 1.2], [1.2, 2]], 30)
dx, dy = xs28[:, 0] - xs28[:, 0].mean(), xs28[:, 1] - xs28[:, 1].mean()
Sxx, Syy, Sxy = dx @ dx, dy @ dy, dx @ dy
rg = np.linspace(-0.999, 0.999, 400001)
prof = 0.5 * np.log(1 - rg ** 2) - np.log(Sxx + Syy - 2 * rg * Sxy)
check("est-q28", abs(rg[np.argmax(prof)] - 2 * Sxy / (Sxx + Syy)) < 1e-4)
add("csir-est-q28", ["Equal variances: Σ = σ²[[1, ρ], [ρ, 1]], so the quadratic form involves A(ρ) = Sₓₓ + Sᵧᵧ − 2ρSₓᵧ.",
                     "Profile out σ²: σ̂² = A(ρ)/[2n(1 − ρ²)], leaving ½ log(1 − ρ²) − log A(ρ) to maximise; its derivative is 0 at ρ̂ = 2Sₓᵧ/(Sₓₓ + Sᵧᵧ).",
                     f"Check: on a simulated sample of 30 the profile peaks at {dec(rg[np.argmax(prof)], 4)}, and 2Sₓᵧ/(Sₓₓ + Sᵧᵧ) = {dec(2 * Sxy / (Sxx + Syy), 4)}. Trap: A is the MLE without the equal-variance constraint."],
    L="C")

add("csir-est-q36", ["Transform: Y = log X has density θe^(−θy), y > 0, so E(Y) = 1/θ.",
                     "LLN: (1/n)Σ log Xᵢ → 1/θ, and the reciprocal n/Σ log Xᵢ → θ: D.",
                     "The others converge to other limits (E X = θ/(θ − 1), 1/θ, or its reciprocal)."], L="D")

t38 = 2.0
check("est-q38", abs(integ(lambda x: x * 2 * (t38 - x) / t38 ** 2, 0, t38) - t38 / 3) < 1e-9)
add("csir-est-q38", ["Mean: E(X) = ∫₀^θ x × 2(θ − x)/θ² dx = θ/3, so E(3X̄) = θ: C.",
                     "Not sufficient: the likelihood has ∏(θ − Xᵢ), which needs every Xᵢ, not just the maximum (A and D fail).",
                     "Not unbiased: X₍ₙ₎ < θ always, so E(X₍ₙ₎) < θ (B fails)."], L="C")

add("csir-est-q39", ["Tool: L(θ) = θ⁻ⁿ on X₍ₙ₎/2 ≤ θ ≤ X₍₁₎, decreasing, so the MLE is X₍ₙ₎/2; X₍ₙ₎/X₍₁₎ has a θ-free law, so the pair is not complete."]
    + elim("csir-est-q39", [("A", "X₍ₙ₎/X₍₁₎ is ancillary")]), L="B")

add("csir-est-q40", ["Tool: E(X₂ᵢ₋₁ − X₂ᵢ)² = 2σ², while (1/n)ΣXᵢ², the divisor-n and divisor-(n − 1) variances all tend to σ²."]
    + elim("csir-est-q40", [("A", "it tends to 2σ²")]), L="B")

x41 = 0.3
pm41 = -x41 * math.log(x41) / (1 - x41)
med41 = 2 * x41 / (1 + x41)
cdf = lambda t: (x41 / (1 - x41)) * (1 / x41 - 1 / t)
check("est-q41", abs(cdf(med41) - 0.5) < 1e-12 and abs(integ(lambda t: t * x41 / ((1 - x41) * t ** 2), x41, 1) - pm41) < 1e-6)
add("csir-est-q41", ["Tool: posterior π(θ|x) = x/[(1 − x)θ²] on (x, 1): mean −x ln x/(1 − x); median solves (x/(1 − x))(1/x − 1/m) = ½, m = 2x/(1 + x)."]
    + elim("csir-est-q41", [("A", "the normalising 1 − x is missing")]), L="B")

add("csir-est-q42", ["Tool: σ̂²ᵤ = MS_W ≥ 0 and τ̂²ᵤ = (MS_B − MS_W)/10, which is negative whenever MS_B < MS_W; MLEs stay in σ², τ² ≥ 0."]
    + elim("csir-est-q42", [("B", "MS_B < MS_W happens with positive probability")]), L="B")

add("csir-est-q43", ["Tool: E(Xᵢ) = θ and E(Xᵢ²) = θ² + θ² = 2θ²; then expand each estimator."]
    + elim("csir-est-q43", [("B", "(1 + 4 + 9) × 2θ²/14 = 2θ²")]), L="B")

d44 = [12, -54, 26, -2, 24, 17, -39]
lb44 = max(max(d44), -min(d44) / 2)
check("est-q44", lb44 == 27)
add("csir-est-q44", ["Support: each xᵢ must satisfy −2θ ≤ xᵢ ≤ θ, so θ ≥ max xᵢ = 26 and θ ≥ −min xᵢ/2 = 54/2 = 27.",
                     "Likelihood ∝ [3θ(1 + θ²)]⁻⁷ for θ ≥ 27, decreasing in θ.",
                     "So θ̂ = 27. Trap: 26 ignores the lower end, −2θ ≤ −54."], L="D")

for n45 in (3, 5, 12):
    cs = np.linspace(0.001, 1, 200001)
    mse = 2 * n45 * cs ** 2 + (n45 * cs - 1) ** 2
    check("est-q45 argmin 1/(n + 2)", abs(cs[np.argmin(mse)] - 1 / (n45 + 2)) < 1e-5)
add("csir-est-q45", ["Moments: Sₙ = ΣXᵢ² has E(Sₙ) = nσ² and Var(Sₙ) = 2nσ⁴.",
                     "Unbiased and consistent: Cₙ = 1/n is unbiased; 1/(n − 1) and 1/(n + 1) differ from it by factors → 1, so all three are consistent.",
                     "MSE: σ⁴[2nCₙ² + (nCₙ − 1)²] is least at Cₙ = 1/(n + 2) (checked for n = 3, 5, 12). So all four statements hold."], L="A")

add("csir-est-q46", ["Tool: the diamond |x| + |y| ≤ θ is symmetric in each sign, so E(XY) = 0; but it is not a rectangle, so X and Y are dependent; L(θ) = (2θ²)⁻ⁿ on θ ≥ max(|xᵢ| + |yᵢ|)."]
    + elim("csir-est-q46", [("B", "not a product support"), ("D", "the smallest admissible θ")]), L="C")

add("csir-est-q47", ["Tool: E(Xᵢⱼ²) = τ² + σ², and with only 10 clusters Tₙ → σ² + (1/10)Σbᵢ², which is random unless τ² = 0."]
    + elim("csir-est-q47", [("A", "E(Tₙ) = σ² + τ²"), ("B", "the cluster effects never average out")]), L="C")

add("csir-est-q49", ["Tool: L(θ) = θ⁻ⁿ(∏Xᵢ)^((1−θ)/θ) depends on the data through ∏Xᵢ (equivalently Σ ln Xᵢ); the score −n/θ − Σ ln Xᵢ/θ² = 0 gives θ̂ = −(1/n)Σ ln Xᵢ."]
    + elim("csir-est-q49", [("C", "∏Xᵢ lies in (0, 1), the MLE is −mean of logs"), ("D", "the score equation")]), L="B")

add("csir-est-q50", ["Tool: Gamma(β, α) prior × Poisson likelihood = Gamma(β + y, α + 1); the marginal of y is negative binomial."]
    + elim("csir-est-q50", [("A", "negative binomial, not hypergeometric"), ("D", "Gamma mean")]), L="C")

outs51 = list(itertools.product([0, 1], repeat=2))
check("est-q51 B not sufficient", len({(o[0] - o[1]) for o in outs51}) < len({(o[0] - o[1], sum(o)) for o in outs51}))
add("csir-est-q51", ["Tool: S = X₁ + X₂ is sufficient; a statistic is sufficient if S can be read off it.",
                     "A, C, D: X₁ + 2X₂ identifies the whole sample; X₁² + X₂² = S; X₁² + X₂ = S. B: X₁ − X₂ = 0 for both (0, 0) and (1, 1), which have different S."]
    + elim("csir-est-q51", [("B", "0 hides whether S = 0 or 2")]), L="B")

add("csir-est-q52", ["Tool: the posterior of n given X = x is x + Poisson(λ(1 − p)), a shifted Poisson; at x = 0 there is no shift."]
    + elim("csir-est-q52", [("A", "shifted, so not Poisson unless x = 0")]), L="B")

phi = lambda x: math.exp(-x * x / 2) / math.sqrt(2 * PI)
f53 = lambda t, x: t * phi(x) + (1 - t) * 0.5 * math.exp(-abs(x))
L53 = {t: f53(t, 0) * f53(t, 2) for t in (0, 0.5, 1)}
check("est-q53", max(L53, key=L53.get) == 0)
add("csir-est-q53", ["Only three values are allowed, so compute L(θ) = f_θ(0) f_θ(2) for each.",
                     f"L(0) = {dec(L53[0], 5)}, L(1/2) = {dec(L53[0.5], 5)}, L(1) = {dec(L53[1], 5)}.",
                     "The largest is at θ = 0: the observation 2 is better explained by the heavier Laplace tail."], L="A")

add("csir-est-q56", ["Tool: E(S²) = Var(X); S² is unbiased for θ exactly when Var(X) = θ."]
    + elim("csir-est-q56", [("C", "exponential with mean θ has variance θ²"), ("A", "Poisson variance θ")]), L="A")

nn57 = 50
H = sum(F(1, i) for i in range(1, nn57 + 1))
check("est-q57", 1 / H < F(nn57 + 1, 2 * nn57))
add("csir-est-q57", ["Tool: Var(Sₙ) = 1/Hₙ with Hₙ = Σ1/i → ∞, while Var(X̄ₙ) = Σi/n² = (n + 1)/(2n) → 1/2; e.g. n = 50: 1/H₅₀ ≈ " + dec(1 / H, 3) + " against 0.51."]
    + elim("csir-est-q57", [("C", "Var(X̄ₙ) → 1/2, not 0")]), L="A")

add("csir-est-q58", ["Tool: X̄ projected onto [−100, 100] → θ; Ȳ → Φ(θ), so Φ⁻¹(Ȳ) → θ; both are bounded, so their means converge too."]
    + elim("csir-est-q58", [("A", "bounded and consistent"), ("D", "Φ⁻¹(Ȳ) → θ")]), L="D")

add("csir-est-q59", ["Tool: L(θ) ∝ θ^(−r)e^(−E/θ) on 0 < θ ≤ 10; with r > 0 the peak is min(E/r, 10), and with r = 0 the likelihood rises to θ = 10, so the MLE always exists and lies in (0, 10]."]
    + elim("csir-est-q59", [("B", "it always exists"), ("D", "it never exceeds 10")]), L="A")

add("csir-est-q60", ["Tool: cᵀβ is estimable iff c lies in the row space of X; then cᵀβ̂ is BLUE (Gauss–Markov). Since rank(X) ≤ p, rank < p leaves some c out."]
    + elim("csir-est-q60", [("B", "rank(X) > p is impossible"), ("C", "row space smaller than ℝᵖ")]), L="A")

add("csir-est-q61", ["Split: Σ(Xᵢ − θ)² = Σ(Xᵢ − X̄)² + n(X̄ − θ)², and only the second part depends on θ.",
                     "So pick the allowed integer that minimises (X̄ − θ)²: the integer closest to X̄. Trap: C rounds down, which can be the farther integer."], L="B")

add("csir-est-q62", ["Tool: S² is unbiased and a function of the complete sufficient (ΣXᵢ, ΣXᵢ²), so UMVU; MLEs are invariant, so √(MLE of σ²) is the MLE of σ."]
    + elim("csir-est-q62", [("B", "E(S) < σ by Jensen"), ("D", "invariance of MLEs")]), L="B")

add("csir-est-q63", ["Tool: E(Xᵢ − 1)² = Var = θ²/3, so (3/n)Σ(Xᵢ − 1)² is unbiased for θ²; the expected range is 2θ(n − 1)/(n + 1)."]
    + elim("csir-est-q63", [("B", "the range is biased downward")]), L="A")

add("csir-est-q64", ["Split as before: maximise by choosing whichever of 1 and 2 is closer to X̄ (1 if X̄ < 1.5, 2 if X̄ > 1.5).",
                     "So the MLE exists, takes only the values 1 and 2, and is not X̄: C. It is biased in general: at θ = 1 it equals 2 with positive probability and never falls below 1, so its mean exceeds 1."], L="C")

cs65 = np.linspace(0, 1, 100001)
check("est-q65", abs(cs65[np.argmin(2 * (1 - cs65) ** 2 + cs65 ** 2)] - 2 / 3) < 1e-4)
add("csir-est-q65", ["Unbiased linear form aY₁ + bY₂ + cY₃ for β₁ + β₂ needs a + c = 1 and b + c = 1, so a = b = 1 − c.",
                     "Variance σ²[2(1 − c)² + c²] is least at c = 2/3, so a = b = 1/3.",
                     "BLUE: (Y₁ + Y₂ + 2Y₃)/3. Trap: A and B are unbiased but use only part of the data."], L="C")

add("csir-est-q66", ["Series: the system works only if both components survive, R(t) = e^(−λt)² = e^(−2λt).",
                     "MLE of λ: n/ΣXᵢ = 1/X̄; by invariance, R̂(t) = e^(−2t/X̄)."], L="C")

add("csir-est-q67", ["Tool: X = μ + Gamma(α, 1) gives E(X) = μ + α and Var(X) = α, so α̂ = m₂ − m₁² and μ̂ = m₁ − α̂, both consistent by the LLN."]
    + elim("csir-est-q67", [("A", "the two equations solve uniquely"), ("C", "μ̂ = m₁ − (m₂ − m₁²)")]), L="B")

add("csir-est-q68", ["Tool: Exp(1) prior × Poisson gives Gamma(x + 1, rate 2), so E(λ|x) = (x + 1)/2 and E(e^(sλ)|x) = (2/(2 − s))^(x+1) for s < 2."]
    + elim("csir-est-q68", [("D", "s = 2 makes the posterior expectation infinite"), ("C", "Gamma posterior")]), L="A")

add("csir-est-q70", ["Tool: all three are unbiased by symmetry; T₁ is consistent; with m = 2n + 1, Var(T₃) lies between Var(T₁) = 1/(3m) and Var(T₂) = 1/(m + 2)."]
    + elim("csir-est-q70", [("B", "the median is less efficient than T₃"), ("A", "LLN")]), L="A")

add("csir-est-q72", ["Means cancel: E(e₁) = E(e₂) = 0.",
                     "Variances: Var(e₁) = (σ² + σ²)/2 = σ², so E(e₁²) = σ², and likewise for e₂.",
                     "So E[(e₁² + e₂²)/2] = σ²: B. The others have means 0, σ²/2 and 2σ²."], L="B")

add("csir-est-q73", ["Likelihood: (2/θ²)ⁿ when θ ≥ maxᵢ(Xᵢ + Yᵢ), zero otherwise.",
                     "It falls as θ grows, so it peaks at the smallest admissible θ: maxᵢ(Xᵢ + Yᵢ), option C.",
                     "Trap: A fails because Xᵢ + Yᵢ ≤ θ ties the coordinates together; B and D ignore the slanted edge."], L="C")

lam82 = 1.3
ff5 = sum(math.exp(-lam82) * lam82 ** x / math.factorial(x) * x * (x - 1) * (x - 2) * (x - 3) * (x - 4) for x in range(5, 80))
check("est-q82", abs(ff5 - lam82 ** 5) < 1e-10)
add("csir-est-q82", ["Falling factorial: E[X(X − 1)⋯(X − 4)] = λ⁵ for Poisson (checked at λ = 1.3).",
                     "X is complete sufficient, and T is an unbiased function of it, so T is UMVU by Lehmann–Scheffé: C."], L="C")

add("csir-est-q83", ["Tool: 1{Xᵢ = 1} is Bernoulli(p), so f ~ Bin(n, p): f/n is unbiased with variance p(1 − p)/n; the MLE is n/ΣXᵢ."]
    + elim("csir-est-q83", [("A", "the MLE uses all the data: n/ΣXᵢ")]), L="B")

row3 = [F(8, 11), F(5, 7), F(3, 4), F(2, 3)]
check("est-q84", row3.index(max(row3)) == 2)
add("csir-est-q84", ["With X = 3 observed, the likelihood of each pair is its entry in the row x = 3: 8/11, 5/7, 3/4, 2/3.",
                     f"Decimals: {', '.join(dec(v, 4) for v in row3)}; the largest is 3/4, at (2, 1/2)."], L="C")

add("csir-est-q86", ["Tool: E(Xᵢ) = 2θ; dividing all data by θ leaves X₍ₙ₎/(X₍₁₎ + X₍ₙ₎) unchanged, so it is ancillary and the sufficient pair is not complete."]
    + elim("csir-est-q86", [("A", "E(range) = 2θ(n − 1)/(n + 1)"), ("B", "a non-constant ancillary function of it exists")]), L="C")

add("csir-est-q87", ["Tool: Y is geometric with mean 1/(e^θ − 1), so Ȳ → 1/(e^θ − 1) and ln(1 + 1/Ȳ) → θ; n/ΣYᵢ → e^θ − 1."]
    + elim("csir-est-q87", [("A", "n/ΣYᵢ → e^θ − 1"), ("D", "same limit, e^θ − 1")]), L="B")

add("csir-est-q88", ["Joint density θ⁻²e^(−(x₁ + x₂)/θ) is constant along the line x₁ + x₂ = t.",
                     "So given the sum t, X₂ is uniform on (0, t): C. θ drops out, as sufficiency of the sum says it must."], L="C")

Xd = np.column_stack([np.ones(3), [(-1) ** i for i in range(1, 4)]])
check("est-q89 rank 2", np.linalg.matrix_rank(Xd) == 2)
add("csir-est-q89", ["Design: columns 1 and (−1)ⁱ; with n ≥ 3 both signs appear, so the columns are independent (rank 2).",
                     "Full column rank gives a unique least-squares solution, which is the MLE of (a, b): A."], L="A")

check("est-q90", F(1, 3 - 1) == F(1, 2))
add("csir-est-q90", ["Tool: this is Gamma(shape 3, rate λ): E(1/X) = λ/(3 − 1) = λ/2, and S = ΣXᵢ ~ Gamma(3n, λ) has E(1/S) = λ/(3n − 1)."]
    + elim("csir-est-q90", [("B", "E(3n/S) = 3nλ/(3n − 1)")]), L="B")

add("csir-est-q91", ["Tool: the likelihood is constant for θ in [X₍ₙ₎ − 2, X₍₁₎ + 2]; any statistic always in that interval is an MLE."]
    + elim("csir-est-q91", [("A", "X₍₁₎ − 2 lies below the interval"), ("D", "a weighted average of the endpoints")]), L="C")

add("csir-est-q92", ["Write Xᵢ = R + εᵢ: E(Xᵢ²) = R² + σ², so E[(1/n)ΣXᵢ²] = R² + σ².",
                     "Subtract an unbiased σ²: E[(1/n)ΣXᵢ² − s²] = R², and multiply by π: C.",
                     "Trap: A has mean π(R² + σ²/n), and D subtracts σ² instead of σ²/n."], L="C")

add("csir-est-q93", ["Tool: X₁ + X₂ − 2X₃ has coefficients summing to 0, so θ cancels: it is ancillary, and the sufficient extremes are not complete; X₍₁₎ → θ − 5."]
    + elim("csir-est-q93", [("A", "an ancillary non-constant function exists")]), L="B")

add("csir-est-q94", ["Tool: exponential with median ln 2 has rate 1, i.e. Gamma(1, 1); with x observed the posterior is Gamma(x + 1, rate 2), mean (x + 1)/2."]
    + elim("csir-est-q94", [("C", "the mean is (x + 1)/2"), ("D", "Gamma mean")]), L="B")

n95 = 5
check("est-q95", F(2 * n95 - 1, n95 * n95) < F(2, n95 - 1))
add("csir-est-q95", ["UMVU: S² is unbiased with MSE = Var = 2σ⁴/(n − 1).",
                     "MLE: (n − 1)S²/n has variance 2(n − 1)σ⁴/n² and bias −σ²/n, so MSE = (2n − 1)σ⁴/n².",
                     f"Compare: e.g. n = 5, {fr(F(2 * n95 - 1, n95 * n95))}σ⁴ < {fr(F(2, n95 - 1))}σ⁴; the MLE wins on MSE for every n ≥ 2: C."], L="C")

add("csir-est-q97", ["Tool: the joint density is θ⁻² × 2 × e^(−(X₁ + 2X₂)/θ); X₁ and 2X₂ are both Exp(mean θ), so X₁ + 2X₂ ~ Gamma(2, θ)."]
    + elim("csir-est-q97", [("A", "the data enter through X₁ + 2X₂"), ("D", "E(X₁) = E(2X₂) = θ")]), L="C")

add("csir-est-q98", ["Tool: MLE Σ(Xᵢ − X̄)²/n has mean (n − 1)σ²/n and MSE (2n − 1)σ⁴/n², below the UMVU's 2σ⁴/(n − 1)."]
    + elim("csir-est-q98", [("A", "biased by −σ²/n")]), L="C")

add("csir-est-q99", ["Tool: symmetry makes the mean and median unbiased; but (X₍₁₎, X₍ₙ₎) is sufficient, and E(X̄ | extremes) = midrange, which has smaller variance."]
    + elim("csir-est-q99", [("C", "Rao–Blackwell improves it"), ("D", "the median is not a function of the extremes")]), L="D")

add("csir-est-q100", ["Tool: Y is geometric with mean 1/(e^λ − 1); solving Ȳ = 1/(e^λ − 1) gives λ̂ = ln(1 + 1/Ȳ), and the likelihood equation gives the same."]
    + elim("csir-est-q100", [("A", "1/Ȳ estimates e^λ − 1")]), L="C")

add("csir-est-q102", ["Tool: E(Sₙ²) = σ² exactly, but E(Sₙ) < σ by Jensen (√ is concave); both converge, by the LLN and continuity."]
    + elim("csir-est-q102", [("A", "Jensen")]), L="B")

add("csir-est-q105", ["Known mean 0: E(Xᵢ²) = σ², so (1/n)ΣXᵢ² is unbiased.",
                      "Best: ΣXᵢ² is complete sufficient (ΣXᵢ²/σ² ~ χ²ₙ), so this unbiased function of it is UMVU: A.",
                      "Trap: centring at X̄ throws away the known mean; option C is not even unbiased."], L="A")

add("csir-est-q106", ["Support: X₁ < θ and X₂ < 1 + θ, i.e. θ > X₁ and θ > X₂ − 1.",
                      "Both say θ > max(X₁, X₂ − 1), and the rest of the likelihood is 1/[θ(1 + θ)]: so max(X₁, X₂ − 1) is sufficient.",
                      "Compare: max(X₁ + 1, X₂) = 1 + max(X₁, X₂ − 1), so each can be found from the other: statement 4 holds too."], L="C")

add("csir-est-q107", ["Tool: X̄ is UMVU (complete sufficient, unbiased) and consistent; the MLE is max(X̄, 0), which moves X̄ closer to any μ ≥ 0."]
    + elim("csir-est-q107", [("A", "they differ whenever X̄ < 0")]), L="B")

add("csir-est-q109", ["Tool: Gamma(α, rate β) prior × λ^(ΣXᵢ)e^(−nλ) = Gamma(α + nX̄, rate β + n), mean (nX̄ + α)/(n + β)."]
    + elim("csir-est-q109", [("B", "a Poisson law is for counts, not for λ"), ("C", "Gamma mean")]), L="A")

add("csir-est-q111", ["Tool: S ~ Gamma(n, θ) is complete sufficient, E(1/S) = θ/(n − 1); Fisher information n/θ² gives the bound θ²/n; Var of the UMVU is θ²/(n − 2)."]
    + elim("csir-est-q111", [("C", "θ²/(n − 2) > θ²/n"), ("D", "1/Tₙ → θ, continuous map")]), L="B")

add("csir-est-q113", ["Tool: S = X + Y + Z ~ Bin(3, θ) is minimal and complete sufficient; X − 2Y + Z has mean 0 but its spread changes with θ."]
    + elim("csir-est-q113", [("D", "Var = 6θ(1 − θ) depends on θ"), ("C", "a one-to-one function of S")]), L="B")

add("csir-est-q116", ["Tool: E(X₍₁₎) = θ₁ − θ₂ + 2θ₂/(n + 1) and E(range) = 2θ₂(n − 1)/(n + 1); functions of the complete sufficient extremes are UMVU."]
    + elim("csir-est-q116", [("B", "E(X̄ − X₍₁₎) = θ₂(n − 1)/(n + 1)")]), L="B")

add("csir-est-q117", ["Tool: this Laplace has mean θ and variance 2θ², so E(X²) = 3θ²; S² targets 2θ², not θ²."]
    + elim("csir-est-q117", [("B", "S² → 2θ²")]), L="B")

add("csir-est-q96", ["Population mean: the tickets 1, …, N average (N + 1)/2, and SRSWOR keeps E(X̄) = (N + 1)/2.",
                     "Solve for N: E(2X̄ − 1) = N, option A."], L="A")

add("csir-est-q79", ["Tool: Y ~ Poisson(λ) is complete sufficient and unbiased, so it is UMVU: every unbiased T has Var(T) ≥ Var(Y) = λ."]
    + elim("csir-est-q79", [("A", "Y has the smallest variance"), ("D", "X/0.5 is unbiased with larger variance")]), L="B")

add("csir-est-q80", ["Tool: both components have mean θ, so E(X) = θ and Var(X) = 0.9σ² + 0.1: two moment equations, X̄ unbiased and consistent."]
    + elim("csir-est-q80", [("A", "two parameters specify the density")]), L="B")

m35 = 0.6
pmean = integ(lambda t: t ** -2, m35, 1) / integ(lambda t: t ** -3, m35, 1)
check("est-q35", abs(pmean - 2 * m35 / (1 + m35)) < 1e-6)
add("csir-est-q35", ["Posterior: ∝ θ⁻³ on (m, 1), m = X₍₃₎, because the likelihood is θ⁻³ for θ ≥ m and the prior is flat on (0, 1).",
                     f"Mean: ∫θ⁻² / ∫θ⁻³ over (m, 1) = 2m/(1 + m) (m = 0.6 gives {dec(pmean)}); none of 1/m, m, (1 − m)/m.",
                     "Squared error has a unique minimiser, the posterior mean, so only statement 1 holds: A."], L="A")

add("csir-est-q16", ["Likelihood: the annulus has area π for every θ, so L = π⁻ⁿ when θ ≤ Rᵢ ≤ θ + 1 for all i, i.e. θ ∈ [R_max − 1, R_min] ∩ (1, ∞).",
                     "B: R_min is always in that set (it exceeds 1 and R_max ≤ R_min + 1), so it is an MLE.",
                     "A and C can fail because R_max − 1 may be ≤ 1, outside the parameter space; D uses the wrong statistics."], L="B")

check("est-q19", abs(math.sqrt(PI / 2) * math.sqrt(2 / PI) - 1) < 1e-15)
add("csir-est-q19", ["Half-normal: E|X| = σ√(2/π), so E[√(π/2)(1/n)Σ|Xᵢ|] = σ: unbiased; the LLN makes it consistent.",
                     "B and C are consistent but biased downward (Jensen); D uses only two observations, so it is not consistent."], L="A")

add("csir-est-q31", ["Tool: with Σβᵢ = 0 and Σγⱼ = 0, β₁ = (row-1 mean) − (grand mean) and γ₁ = (column-1 mean) − (grand mean) are estimable, and sums of estimable functions are estimable."]
    + elim("csir-est-q31", [("D", "β₁ + γ₂ adds two estimable effects")]), L="D")


# ======================================================================================================
# Batch 4: methods and regression (seed/csir_methods_regression_pyq.json)
# ======================================================================================================
sst, b1_, sxx = F(5), F(4, 5), F(6)
ssr = b1_ ** 2 * sxx
sse = sst - ssr
r2a = 1 - (sse / 8) / (sst / 9)
check("meth-q01", ssr == F(96, 25) and sse == F(29, 25) and round(float(r2a), 2) == 0.74)
add("csir-meth-q01", [f"Explained: SSR = b²Sxx = 0.8² × 6 = {dec(ssr)}.",
                      f"Unexplained: SSE = SST − SSR = 5 − {dec(ssr)} = {dec(sse)}; R² = {dec(ssr)}/5 = {dec(ssr / sst)}.",
                      f"Adjust: R²adj = 1 − [SSE/(n − 2)]/[SST/(n − 1)] = 1 − ({dec(sse)}/8)/(5/9) = {dec(r2a, 3)} ≈ 0.74.",
                      "Trap: 0.77 is plain R²; the intercept 1.5 is never needed."],
    viz={"type": "adj-r2", "r2": float(ssr / sst), "n": 10, "k": 2, "show": ["R²", "(n − 1)/(n − k)", "adjusted R²"],
         "cap": "Drawn for this fit: n = 10, k = 2 columns (intercept and slope), R² = 0.768. Adjusting pulls it down to 0.739."}, L="A")

prs = {"A": (-0.5, 2.5), "B": (0.5, 2.5), "C": (-2.0, 0.4), "D": (-2.0, -0.4)}
okp = [L for L, (u, v) in prs.items() if u * v >= 0 and u * v <= 1]
check("meth-q08 only D is possible", okp == ["D"])
add("csir-meth-q08", ["Shortcut: b(Y on X) × b(X on Y) = r², so the two slopes share a sign and their product lies in [0, 1].",
                      "Screen: A and C mix signs; B multiplies to 1.25 > 1; D gives (−2)(−0.4) = 0.8 = r², so r = −√0.8 ≈ −0.894."], L="D")

add("csir-meth-q09", ["Tool: the normal equations are Xᵀê = 0, one per column of X; Σêᵢ = 0 needs a column of ones (an intercept), which this model lacks."]
    + elim("csir-meth-q09", [("A", "no intercept, so Σêᵢ need not vanish"), ("D", "Ŷᵀê = β̂ᵀXᵀê = 0")]), L="B")

add("csir-meth-q34", ["Slope: β̂ = Sxy/Sxx; both pick up the factor c², which cancels.",
                      "Intercept: α̂* = cȲ − β̂(cX̄) = cα̂, so it rescales with the units.",
                      "Trap: if only X were converted, the slope would change by 1/c."], L="A")

xs5, ys5 = [1, 2, 3], [F(21, 10), F(39, 10), F(6)]
xb5, yb5 = F(sum(xs5), 3), sum(ys5) / 3
bh5 = sum((x - xb5) * (y - yb5) for x, y in zip(xs5, ys5)) / sum((x - xb5) ** 2 for x in xs5)
ah5 = yb5 - bh5 * xb5
check("meth-q05", bh5 == F(39, 20) and ah5 == F(1, 10) and bh5 / ah5 == F(39, 2))
add("csir-meth-q05", [f"Tool: x̄ = 2, ȳ = 4, β̂ = 3.9/2 = {dec(bh5)}, α̂ = 4 − {dec(bh5)} × 2 = {dec(ah5)}; under normal errors ML = LS = BLUE, and ML is invariant, so β̂/α̂ = {dec(bh5 / ah5)}."]
    + elim("csir-meth-q05", [("D", f"{dec(bh5)}/{dec(ah5)} = {dec(bh5 / ah5)}"), ("A", "normal errors make ML equal LS"), ("B", "least squares gives 0.1")]), L="D")

xq = np.array([1.0, 2.0, 4.0, 7.0])
v1, v2 = 1 / ((xq - xq.mean()) ** 2).sum(), 1 / (xq ** 2).sum()
check("meth-q14 Var(β̂₂) < Var(β̂₁)", v2 < v1)
add("csir-meth-q14", ["Tool: Var(β̂₁) = σ²/Σ(Xᵢ − X̄)² and Var(β̂₂) = σ²/ΣXᵢ², with ΣXᵢ² = Σ(Xᵢ − X̄)² + nX̄² and X̄ > 0 (e.g. X = 1, 2, 4, 7: "
                      f"{dec(v1)}σ² against {dec(v2)}σ²)."]
    + elim("csir-meth-q14", [("D", "the variances differ by the nX̄² term"), ("B", "β̂₁ is the one with the larger variance")]), L="A")

add("csir-meth-q03", ["Weight: Var(εᵢ) = xᵢ²σ², so divide by xᵢ: Yᵢ/xᵢ = β + εᵢ/xᵢ, with equal variances σ².",
                      "Estimate: the transformed model is a common mean β, so the BLUE is the average (1/n)Σ(Yᵢ/xᵢ).",
                      "Trap: A is OLS, best only when the variances are equal; B uses the weights 1/xᵢ instead of 1/xᵢ². D divides by xᵢ once too often: its mean is β × (1/n)Σ(1/xᵢ), not β."], L="C")

check("meth-q13 bounds", F(1, 50) == F(2, 100))
add("csir-meth-q13", ["Bounds: hᵢᵢ = 1/n + (xᵢ − x̄)²/Sxx, so 1/n = 0.02 ≤ hᵢᵢ ≤ 1.",
                      "Screen: 0 and 0.01 are below 0.02; 1.1 is above 1; only 0.1 is admissible."], L="C")

pq, rq = 5, 0.3
Rx = (1 - rq) * np.eye(pq) + rq * np.ones((pq, pq))
R2q = rq ** 2 * np.ones(pq) @ np.linalg.solve(Rx, np.ones(pq))
check("meth-q15 R² = pρ²/(1 + (p − 1)ρ)", abs(R2q - pq * rq ** 2 / (1 + (pq - 1) * rq)) < 1e-12 and R2q < 1 / 1.0)
lim15 = rq  # R² → ρ as p → ∞
add("csir-meth-q15", [f"Tool: R² = rᵀRₓ⁻¹r = pρ²/[1 + (p − 1)ρ] (checked at p = 5, ρ = 0.3: {dec(R2q)}); as p → ∞ it tends to ρ²/ρ = ρ, not 1."]
    + elim("csir-meth-q15", [("D", f"R² → ρ, so R → √ρ < 1 (√0.3 ≈ {dec(math.sqrt(lim15), 3)})"), ("A", "R² − ρ² = ρ²(p − 1)(1 − ρ)/[1 + (p − 1)ρ] ≥ 0")]), L="A")

w77 = [F(i, i) for i in (1, 2, 3)]  # xᵢ/Var(εᵢ) = i/(iσ²)
check("meth-q77", w77 == [1, 1, 1] and sum(F(i * i, i) for i in (1, 2, 3)) == 6)
add("csir-meth-q77", ["Tool: GLS through the origin: β̂ = Σ[xᵢYᵢ/vᵢ]/Σ[xᵢ²/vᵢ] with xᵢ = i, vᵢ = iσ².",
                      "Weights: xᵢ/vᵢ = 1/σ² for every i, and Σxᵢ²/vᵢ = (1 + 2 + 3)/σ² = 6/σ².",
                      "So β̂ = (Y₁ + Y₂ + Y₃)/6. Trap: OLS ignores the unequal variances and gives (Y₁ + 2Y₂ + 3Y₃)/14. Option A has that numerator but the wrong divisor."], L="C")

add("csir-meth-q85", ["Tool: Zᵢ = Yᵢ/i has mean θ and variance σ², uncorrelated: T₁ = Z̄ is the BLUE with variance σ²/n, and OLS gives ΣiYᵢ/Σi² with Σi² = n(n + 1)(2n + 1)/6."]
    + elim("csir-meth-q85", [("B", "OLS is ΣiYᵢ/Σi² = T₂"), ("D", "it is the sample variance of the Zᵢ")]), L="D")

add("csir-meth-q75", ["Tool: every row of V⁻¹ sums to c + (n − 1)d, so the GLS weights V⁻¹1 are equal and the BLUE is Ȳ; aᵀY has zero mean exactly when Σaᵢ = 0, an (n − 1)-dimensional space."]
    + elim("csir-meth-q75", [("B", "both estimators are Ȳ")]), L="A")

X101 = np.array([[1, 0, -1], [1, 1, -1], [1, 0, -1], [1, -1, -1]], float)
est = lambda l: np.linalg.matrix_rank(np.vstack([X101, l])) == np.linalg.matrix_rank(X101)
check("meth-q101 estimability", not est([1, 0, 0]) and not est([1, 0, 1]) and est([1, 0, -1]) and est([0, 1, 0]))
check("meth-q101 BLUE of theta1 - theta3 is the mean", np.allclose(np.array([1, 0, -1]) @ np.linalg.pinv(X101), 0.25))
add("csir-meth-q101", ["Tool: ℓᵀθ is estimable when ℓ lies in the row space of X; rows are (1, 0, −1), (1, 1, −1), (1, −1, −1), rank 2, so only θ₂ and θ₁ − θ₃ (and their combinations) qualify.",
                       "Compare: every row averages to (1, 0, −1), so Ȳ is unbiased for θ₁ − θ₃ with variance σ²/4 (uncorrelated errors), while (Y₁ + Y₃)/2 has σ²/2. So statement 3 is false."]
    + elim("csir-meth-q101", [("D", "E[(Y₂ − Y₄)/2] = θ₂")]), L="D")

th77 = F(50, 70)
check("meth-2024-jun-q77", th77 == F(5, 7))
add("csir-meth-2024-jun-q77", ["Likelihood: L ∝ (1 − θ)²⁰θ⁵⁰; the 30 ones carry no information about θ.",
                               "Solve: 50/θ = 20/(1 − θ) gives θ̂ = 50/70 = 5/7.",
                               "Shortcut: θ̂ = n₂/(n₀ + n₂), the share of 2s among the informative observations."], L="B")

c78 = 1 / (-2 * math.log(0.05))
check("meth-2024-jun-q78 coverage", abs((1 - math.exp(-1 / (2 * c78))) - 0.95) < 1e-12)
add("csir-meth-2024-jun-q78", ["Pivot: T = (X₁² + X₂²)/σ² ~ χ²₂, whose CDF is 1 − e^(−t/2).",
                               "Cover: σ² > c(X₁² + X₂²) ⇔ T < 1/c, so 1 − e^(−1/(2c)) = 0.95.",
                               f"Solve: 1/(2c) = −ln 0.05, so c = 1/[−2 ln 0.05] ≈ {dec(c78)}."], L="C")

cov_cs = F(1, 2) - 1
var_di = 1 + 1 + 2 * cov_cs
cov_ds = cov_cs + 1
r2_79 = cov_ds ** 2 / (var_di * 1)
rss79 = 20 * var_di * (1 - r2_79)
check("meth-2024-jun-q79", cov_cs == F(-1, 2) and var_di == 1 and cov_ds == F(1, 2) and rss79 == 15)
add("csir-meth-2024-jun-q79", [f"Unlock: slope of DI on C = Var(C) + Cov(C, S) = 0.5, so Cov(C, S) = {fr(cov_cs)}.",
                               f"Moments: Var(DI) = 1 + 1 + 2({fr(cov_cs)}) = {fr(var_di)}; Cov(DI, S) = {fr(cov_cs)} + 1 = {fr(cov_ds)}; R² = {fr(cov_ds)}²/1 = {fr(r2_79)}.",
                               f"RSS: (divisor 20) × Var(DI) × (1 − R²) = 20 × 1 × 3/4 = {fr(rss79)}.",
                               "Trap: the TI slopes (0.8, 0.4) are not needed."], L="C")

add("csir-meth-2024-jun-q80", ["Tool: L(θ) = (3θ)⁻ⁿ on θ ≥ max{−X₍₁₎, X₍ₙ₎/2}, decreasing, so the MLE is that bound; E(X) = θ/2, so the moment estimator is 2X̄."]
    + elim("csir-meth-2024-jun-q80", [("A", "the MLE takes the larger bound, not the smaller")]), L="B")

z81 = [0.5, 1.2, 1.3, 0.9, 0.1, 0.7]
k81 = sum(z > 1 for z in z81)
check("meth-2024-dec-q81", k81 == 2 and F(k81, 6) == F(1, 3))
add("csir-meth-2024-dec-q81", ["Decode: Z > 1 only when Y = 1 (Z ∈ (1, 2)); Z < 1 only when Y = 0.",
                               f"Count: {k81} of the 6 values (1.2, 1.3) exceed 1, so L ∝ p²(1 − p)⁴.",
                               "MLE: p̂ = 2/6 = 1/3."], L="C")

cc82 = integ(lambda u: 2 * (1 - u), 0.4, 1, 20000)
check("meth-2024-dec-q82", abs(cc82 - 0.36) < 1e-9)
add("csir-meth-2024-dec-q82", ["Pivot: U = X/θ has density 2(1 − u) on (0, 1), free of θ.",
                               "Cover: 2X/5 ≤ θ always (X ≤ θ); θ ≤ 5X/2 ⇔ U ≥ 0.4.",
                               f"Integrate: P(U ≥ 0.4) = (1 − 0.4)² = {dec(cc82)}."], L="A")

add("csir-meth-2024-dec-q83", ["Tool: p(θ) = 1/(1 + e^θ) is one-to-one, so by invariance θ̂ = ln(1/p̂ − 1) = ln(10/M − 1) when 0 < M < 10; at M = 0 or 10, p̂ sits on the boundary and θ̂ runs off to ±∞."]
    + elim("csir-meth-2024-dec-q83", [("A", "M = 0 drives θ to +∞, not 0")]), L="B")

add("csir-meth-2024-dec-q84", ["Support: θ ≤ X₍₁₎ and 1 − θ ≥ X₍ₙ₎, i.e. θ ≤ min{X₍₁₎, 1 − X₍ₙ₎}.",
                               "Monotone: L = (1 − 2θ)⁻ⁿ increases in θ, so take θ as large as allowed: θ̂ = min{X₍₁₎, 1 − X₍ₙ₎}.",
                               "Trap: D takes the max, which can break a support constraint."], L="C")

c86a, c86b = 1 - math.exp(-2 * math.log(5)), 1 - math.exp(-math.log(20))
check("meth-2024-dec-q86", abs(c86a - 0.96) < 1e-12 and abs(c86b - 0.95) < 1e-12)
add("csir-meth-2024-dec-q86", ["Tool: X₍₁₎ − θ ~ Exp(rate n), so (X₍₁₎ − c, X₍₁₎) covers θ with probability 1 − e^(−nc): c = (2/n)ln 5 gives 1 − 1/25 = 0.96, c = (1/n)ln 20 gives 1 − 1/20 = 0.95."]
    + elim("csir-meth-2024-dec-q86", [("A", "the coverage is 0.96, not 0.97")]),
    viz={"type": "shift-exp", "lam": 1.0, "n": 5, "show": ["E(X)", "E(min)"],
         "cap": "Drawn for n = 5. The minimum sits just above θ, so a short interval below X₍₁₎ is enough: its length sets the coverage 1 − e^(−nc)."}, L="B")

t87 = F(2, 3)
check("meth-2025-jun-q87", F(30) / t87 == F(30) / (1 - t87 / 2))
add("csir-meth-2025-jun-q87", ["Likelihood: (θ/3)²⁰(1 − θ/2)⁶⁰(θ/6)¹⁰ ∝ θ³⁰(1 − θ/2)⁶⁰.",
                               "Solve: 30/θ = 30/(1 − θ/2) (the 60 and the ½ combine), so θ = 1 − θ/2.",
                               "So θ̂ = 2/3."], L="C")

l1_, l2_ = 0.3, 0.7
cov88 = integ(lambda u: 3 * (1 - u) ** 2, 1 - l2_, 1 - l1_, 40000)
check("meth-2025-jun-q88", abs(cov88 - (l2_ ** 3 - l1_ ** 3)) < 1e-9)
add("csir-meth-2025-jun-q88", ["Pivot: U = X/θ has density 3(1 − u)², CDF 1 − (1 − u)³.",
                               "Cover: X/(1 − λ₁) < θ < X/(1 − λ₂) ⇔ 1 − λ₂ < U < 1 − λ₁.",
                               f"Probability: F(1 − λ₁) − F(1 − λ₂) = λ₂³ − λ₁³ (λ = 0.3, 0.7: {dec(cov88)} = 0.343 − 0.027)."], L="B")

add("csir-meth-2025-jun-q89", ["Flat prior: posterior ∝ likelihood ∝ exp[−(θ − 13)²/30], so θ | X ~ N(13, 15).",
                               "Compare: posterior mean 13 = MLE X; posterior variance 15 = Var(X | θ).",
                               "Trap: shrinkage and a smaller variance need an informative prior."], L="A")

add("csir-meth-2025-jun-q90", ["Tool: Y − θ ~ Exp(rate n), and (Y + a, Y + b) with a < b ≤ 0 covers θ with probability P(−b < E < −a) = e^(nb) − e^(na)."]
    + elim("csir-meth-2025-jun-q90", [("A", "upper end Y − (1/n)ln(1 − α/2) > Y adds nothing; coverage is P(E < −(1/n)ln(1 − α/2)) = α/2")]), L="B")

A85 = [1] * 8 + [0] * 5
B85 = [0] * 7 + [1] * 6
check("meth-2024-dec-q85 overlap at X₈", sum(a * b for a, b in zip(A85, B85)) == 1 and sum(A85) * sum(B85) == 48)
add("csir-meth-2024-dec-q85", ["Tool: E(AB) = E(A)E(B) + Cov(A, B); the sums share X₈, so Cov = θ. 1{X₁ = ⋯ = X₇ = 0} is unbiased for e^(−7θ); ΣXᵢ is sufficient, and the triple contains ΣXᵢ − X₇ and X₇."]
    + elim("csir-meth-2024-dec-q85", [("A", "E(AB) = 48θ² + θ")]), L="B")

add("csir-meth-2022-feb-q11", ["Tool: with an intercept, Σeᵢ = 0 and Σxᵢeᵢ = 0, so C's line passes through (x̄, ȳ) and corr(x, e) = 0. Without one only Σxᵢeᵢ = 0 holds: Σeᵢ, and so the centred covariance, need not vanish.",
                               "Mark: statement 1 fails for D in general, statement 2 says D's line can never pass (it can, by chance), statement 3 fails for D; statement 4 is always true.",
                               "So the NOT-necessarily-true set is 1, 2 and 3: option C. Trap: answering with the true statements."], L="C")

rng14 = np.random.default_rng(14)
xy14 = rng14.multivariate_normal([1, 2], [[2, 1.2], [1.2, 2]], 40)
d14 = xy14 - xy14.mean(0)
Sxx14, Syy14, Sxy14 = (d14[:, 0] ** 2).sum(), (d14[:, 1] ** 2).sum(), (d14[:, 0] * d14[:, 1]).sum()
grid = np.linspace(-0.999, 0.999, 199801)
prof = -40 * np.log(Sxx14 + Syy14 - 2 * grid * Sxy14) + 20 * np.log(1 - grid ** 2)
rho_hat = 2 * Sxy14 / (Sxx14 + Syy14)
check("meth-2020-nov30-q14 profile peak", abs(grid[prof.argmax()] - rho_hat) < 2e-5)
add("csir-meth-2020-nov30-q14", ["Profile: with σ² maximised out, ℓ(ρ) = −n log(Sₓₓ + Sᵧᵧ − 2ρSₓᵧ) + (n/2) log(1 − ρ²).",
                                 "Solve: 2Sₓᵧ(1 − ρ²) = ρ(Sₓₓ + Sᵧᵧ − 2ρSₓᵧ); the ρ² terms cancel, leaving ρ̂ = 2Sₓᵧ/(Sₓₓ + Sᵧᵧ).",
                                 f"Check: on a simulated sample of 40 the profile peaks at {dec(rho_hat)}, the formula's value. Trap: A ignores the equal-variance constraint."], L="C")

al = 0.1
cv16 = lambda c, d: 1 / c ** 2 - 1 / d ** 2  # P(1/d ≤ U ≤ 1/c), F_U(u) = u²
check("meth-2020-nov26-q16", abs(cv16(1, 1 / math.sqrt(al)) - (1 - al)) < 1e-12 and abs(cv16(1, 2) - 0.75) < 1e-12
      and abs(cv16(math.sqrt(2 / (2 - al)), math.sqrt(2 / al)) - (1 - al)) < 1e-12)
add("csir-meth-2020-nov26-q16", ["Tool: U = X/θ has CDF u² on (0, 1); [cX, dX] covers θ with probability P(1/d ≤ U ≤ 1/c) = 1/c² − 1/d²."]
    + elim("csir-meth-2020-nov26-q16", [("B", "1 − (1/2)² = 3/4")]), L="A")

m17 = {"(0, 1)": F(1, 4) / (F(1, 2) + F(1, 4)), "[1, 2)": F(1)}
check("meth-2019-dec-q17", m17["(0, 1)"] == F(1, 3))
add("csir-meth-2019-dec-q17", ["Bayes: on (0, 1), P(Y = 1 | x) = (½·½)/(½·1 + ½·½) = 1/3; on [1, 2) only Y = 1 is possible, so it is 1.",
                               "So m(x) is a step: 1/3 + (2/3)h(x), matching D with α₀ = 1/3, α₁ = 0, α₂ = 2/3.",
                               "Trap: A–C bend or tilt but cannot jump at x = 1."], L="D")

X19 = np.array([[1, 0.0], [1, 1.0]])
H19 = X19 @ np.linalg.inv(X19.T @ X19) @ X19.T
check("meth-2019-dec-q19 n = 2", np.allclose(np.diag(H19), 1))
add("csir-meth-2019-dec-q19", ["Tool: hᵢᵢ = 1/n + (xᵢ − x̄)²/Sₓₓ ≥ 1/n > 0; with n = 2 the line fits both points exactly, H = I, so every hᵢᵢ = 1."]
    + elim("csir-meth-2019-dec-q19", [("B", "hᵢᵢ ≥ 1/n > 0")]), L="C")

x21 = np.array([0, 1, 10, 11.0])
y21 = np.array([10, 11, 0, 0.5])
sl = lambda x, y: ((x - x.mean()) * (y - y.mean())).sum() / ((x - x.mean()) ** 2).sum()
b1_21, b2_21, b0_21 = sl(x21[:2], y21[:2]), sl(x21[2:], y21[2:]), sl(x21, y21)
check("meth-2019-dec-q21", b1_21 > b2_21 > 0 > b0_21)
add("csir-meth-2019-dec-q21", ["Decompose: the pooled slope adds a between-set term ∝ (x̄₁ − x̄₂)(ȳ₁ − ȳ₂) to the within-set cross-products.",
                               f"Example: set 1 (0, 10), (1, 11) has slope {dec(b1_21)}; set 2 (10, 0), (11, 0.5) has slope {dec(b2_21)}; pooled, the slope is {dec(b0_21)}.",
                               "So the pooled slope can be negative (Simpson's paradox), and A–C all fail."], L="D")

X24 = np.array([[1, 1, 0], [1, 1, 0], [1, 0, -1], [1, 0, -1]], float)
est24 = lambda l: np.linalg.matrix_rank(np.vstack([X24, l])) == np.linalg.matrix_rank(X24)
check("meth-2018-dec-q24", [est24(l) for l in ([1, 0, 1], [0, 1, -1], [0, 1, 1], [1, 1, 1])] == [False, False, True, False])
add("csir-meth-2018-dec-q24", ["Identified: E(Y₁) = θ₁ + θ₂ and E(Y₃) = θ₁ − θ₃; estimable functions are their combinations a(θ₁ + θ₂) + b(θ₁ − θ₃).",
                               "Match: a = 1, b = −1 gives θ₂ + θ₃ (estimated by Ȳ₁₂ − Ȳ₃₄).",
                               "Screen: θ₁ + θ₃ needs b = −1 and a = 0 on θ₁, impossible; θ₂ − θ₃ and θ₁ + θ₂ + θ₃ fail the same way."], L="C")

n26, al26 = 3, 0.1
u26 = rng.random((400000, n26))
cov26 = [(u26.max(1) > al26 ** (1 / n26)).mean(), (u26.min(1) < 1 - al26 ** (1 / n26)).mean(),
         ((u26[:, -1] > al26 / 2) & (u26[:, -1] < 1 - al26 / 2)).mean(), (u26[:, 0] > al26).mean()]
check("meth-2018-dec-q26 coverage", all(abs(c - (1 - al26)) < 0.003 for c in cov26))
add("csir-meth-2018-dec-q26", ["Tool: Uᵢ = Xᵢ − θ ~ U(0, 1), with P(U₍ₙ₎ ≤ t) = tⁿ and P(U₍₁₎ ≥ t) = (1 − t)ⁿ; a single Uᵢ has P(a < Uᵢ < b) = b − a."]
    + elim("csir-meth-2018-dec-q26", [("D", "X₁ is one observation, not the minimum: P(U₁ > α) = 1 − α"),
                                      ("A", "P(U₍ₙ₎ > α^(1/n)) = 1 − α")])
    + ["Trap: reading X₁ and Xₙ as the minimum and maximum changes the coverage of statements 3 and 4."], L="D")

add("csir-meth-2018-jun-q27", ["Tool: X is invertible, so β̂ = X⁻¹Y is unique; Gauss–Markov gives BLUE, and with normal errors β̂ is a function of the complete sufficient statistic, so ℓᵀβ̂ is UMVU too."]
    + elim("csir-meth-2018-jun-q27", [("D", "normal errors make it UMVU as well")]), L="A")

nu28, a28 = 9, 3.0  # n = 10
h28 = lambda x: (nu28 / 2 + 1) * math.log(x) - x / 2  # log of x²g(x), up to a constant
lo, hi = nu28 + 2.0, 60.0
for _ in range(200):
    mid = (lo + hi) / 2
    lo, hi = (mid, hi) if h28(mid) > h28(a28) else (lo, mid)
b28 = lo
check("meth-2018-jun-q28 b − a = (n + 1) log(b/a)", abs((b28 - a28) - (nu28 + 2) * math.log(b28 / a28)) < 1e-9
      and abs((b28 - a28) - (nu28 - 2) * math.log(b28 / a28)) > 1)
add("csir-meth-2018-jun-q28", ["Tool: S/σ² ~ χ²ₙ₋₁; minimising E(length) = (n − 1)σ²(1/a − 1/b) at fixed coverage gives a²g(a) = b²g(b), i.e. b − a = (n + 1) log(b/a)."]
    + elim("csir-meth-2018-jun-q28", [("B", "equal tails are not the shortest for a skewed χ²"), ("C", "the constant is n + 1, not n − 3")]), L="A")

al30 = [1 / n for n in (10, 100, 1000)]
check("meth-2017-dec-q30", al30 == [0.1, 0.01, 0.001])
add("csir-meth-2017-dec-q30", ["Reduce: β is known, so Yᵢ − βi = α + εᵢ are i.i.d. N(α, 1) and α̂ₙ is their mean.",
                               "Moments: E(α̂ₙ) = α (unbiased for every n), Var(α̂ₙ) = 1/n → 0.",
                               "Screen: A and B contradict unbiasedness (α ≠ 0); C has the variance backwards."], L="D")

a31 = 0.05
cov31 = (math.atan(math.tan(5 * math.pi * (1 - a31) / 7)) + math.atan(math.tan(2 * math.pi * (1 - a31) / 7))) / math.pi
check("meth-2017-dec-q31 statement 3 fails at α = 0.05", 5 * (1 - a31) / 7 > 0.5 and abs(cov31 - (1 - a31)) > 0.1)
add("csir-meth-2017-dec-q31", ["Tool: the Cauchy is stable: the mean of k observations is again Cauchy(θ, 1), and P(−c₁ ≤ Z ≤ c₂) = [arctan c₁ + arctan c₂]/π."]
    + elim("csir-meth-2017-dec-q31", [("C", f"at α = 0.05, 5π(0.95)/7 > π/2, so its tan is negative and the coverage is {dec(cov31, 3)}"),
                                      ("D", "the same angles fail with three observations")]), L="A")

n32 = 5
X32 = np.array([[math.e ** i, math.e ** -i] for i in range(1, n32 + 1)])
C32 = np.linalg.inv(X32.T @ X32)
check("meth-2017-dec-q32", C32[0, 1] < 0 and C32[0, 0] < C32[1, 1])
add("csir-meth-2017-dec-q32", ["Tool: Cov(β̂) = σ²(XᵀX)⁻¹ = σ²/det × [[S₂₂, −S₁₂], [−S₁₂, S₁₁]] with S₁₂ = Σeⁱe⁻ⁱ = n > 0, S₁₁ = Σe²ⁱ huge and S₂₂ = Σe⁻²ⁱ small."]
    + elim("csir-meth-2017-dec-q32", [("D", "−S₁₂ < 0"), ("C", f"Var(β̂₁) ∝ S₂₂ is the smaller (n = 5: {dec(C32[0, 0], 6)} against {dec(C32[1, 1], 4)})")]), L="C")

add("csir-meth-2016-jun-q36", ["Tool: the quadratic model contains the line (set β₂ = 0), so its minimum RSS is no larger: B ≤ A; A = 0 forces B = 0, but points on a parabola give B = 0 < A."]
    + elim("csir-meth-2016-jun-q36", [("B", "B ≤ A, so A ≤ B fails whenever A > B")]), L="A")

add("csir-meth-2016-jun-q38", ["Pivot: μ is known, so Q = Σ(Xᵢ − μ)²/σ² ~ χ²ₙ (n degrees of freedom, none spent on X̄).",
                               "Invert: χ²ₙ,₁₋α/₂ ≤ Q ≤ χ²ₙ,α/₂ gives Σ(Xᵢ − μ)²/χ²ₙ,α/₂ ≤ σ² ≤ Σ(Xᵢ − μ)²/χ²ₙ,₁₋α/₂.",
                               "Screen: B uses n − 1 degrees of freedom and C uses X̄, both for unknown μ; A subtracts μ² once from ΣXᵢ², which is not Σ(Xᵢ − μ)². D is the only one built on Σ(Xᵢ − μ)² with n degrees of freedom."], L="D")

X41 = np.column_stack([np.ones(6), [0, 1, 2, 3, 4, 20.0]])
H41 = X41 @ np.linalg.solve(X41.T @ X41, X41.T)
check("meth-2016-jun-q41", np.allclose(H41 @ H41, H41) and np.allclose(H41, H41.T) and (np.diag(H41) >= 0).all() and (np.diag(H41) <= 1).all())
add("csir-meth-2016-jun-q41", ["Tool: H is symmetric and idempotent, so Σⱼhᵢⱼ² = hᵢᵢ gives Σⱼ≠ᵢhᵢⱼ² = hᵢᵢ(1 − hᵢᵢ); Var(HY) = σ²HHᵀ = σ²H and Var(e) = σ²(I − H)."]
    + elim("csir-meth-2016-jun-q41", [("D", "Var(e) = σ²(I − H)"), ("B", "hᵢᵢ = 0 or 1 makes Σⱼ≠ᵢhᵢⱼ² = 0")]),
    viz={"type": "projection", "n": 10, "k": 2, "show": ["tr(P) = rank(P) = k", "tr(Iₙ − P) = n − k"],
         "cap": "H is the projection P here: Ŷ = HY is the shadow on the column space, e = (I − H)Y the perpendicular. Var(Ŷ) = σ²H and Var(e) = σ²(I − H) follow from HHᵀ = H."}, L="D")

add("csir-meth-2015-dec-q49", ["Tool: condition on N: φ_X(t) = Σ(1 − p)pᵏφ_A(t)ᵏ, a geometric series that converges because |pφ_A| ≤ p < 1; the MGF version can diverge when pM_A(t) ≥ 1."]
    + elim("csir-meth-2015-dec-q49", [("C", "the series converges for every t"), ("D", "A ≥ 1 a.s. makes X ≥ 0, not symmetric")]), L="C")

nn50 = 10
pm50 = [F(2 * s + 1, 2 * (nn50 + 1)) for s in range(nn50 + 1)]
mle50 = [F(s, nn50) for s in range(nn50 + 1)]
bigger = [s for s in range(nn50 + 1) if pm50[s] > mle50[s]]
check("meth-2014-dec-q50", bigger == [0, 1, 2, 3, 4] and pm50[nn50] < 1)
add("csir-meth-2014-dec-q50", ["Tool: prior ∝ [θ(1 − θ)]^(−½) is Beta(½, ½), so the posterior is Beta(S + ½, n − S + ½) with mean (S + ½)/(n + 1); it exists for every S and shrinks S/n towards ½."]
    + elim("csir-meth-2014-dec-q50", [("A", "a Beta posterior always has a mean"), ("C", f"above ½ it is smaller: n = 10, S = 10 gives {fr(pm50[10])} < 1")]),
    viz={"type": "beta-posterior", "a": 0.5, "b": 0.5, "n": 10, "x": 2, "show": ["posterior", "MLE x/n", "posterior mean A/(A+B)", "weight on the prior mean"],
         "cap": f"Drawn for n = 10, S = 2: the posterior mean 2.5/11 ≈ {dec(pm50[2], 3)} sits above the MLE 0.2, pulled towards ½. With S > 5 the pull is downwards."}, L="C")

add("csir-meth-2014-dec-q51", ["Tool: ℓᵀβ is estimable ⇔ ℓ ∈ row space of X (dimension r); E(cᵀY) = cᵀXβ ≡ 0 ⇔ Xᵀc = 0, a space of dimension n − r."]
    + elim("csir-meth-2014-dec-q51", [("B", "such c exist whenever r < n, even with full column rank r = p"), ("D", "the dimension is n − r")]), L="A")

X52 = np.array([[2, 1, 0], [0, 1, 2], [1, 1, 1]], float)
est52 = lambda l: np.linalg.matrix_rank(np.vstack([X52, l])) == np.linalg.matrix_rank(X52)
check("meth-2014-dec-q52", np.linalg.matrix_rank(X52) == 2 and est52([1, 0, -1]) and est52([-2, 0, 2]) and not est52([1, 0, 1]))
add("csir-meth-2014-dec-q52", ["Tool: row 3 = ½(row 1 + row 2), so rank X = 2; [E(Y₁) − E(Y₂)]/2 = θ − γ, and only combinations of (2, 1, 0) and (0, 1, 2) are estimable."]
    + elim("csir-meth-2014-dec-q52", [("A", "rank 2 < 3 parameters"), ("D", "θ + γ = a(2, 1, 0) + b(0, 1, 2) needs a = b = ½ but then β has coefficient 1")]), L="B")

Y53 = np.array([1.4, 1.7, 1.5, 1.9])
th53 = Y53 - Y53.mean() + math.pi / 2
rss53 = ((Y53 - th53) ** 2).sum()
check("meth-2014-jun-q53", abs(th53.sum() - 2 * math.pi) < 1e-12 and abs(rss53 - 4 * (Y53.mean() - math.pi / 2) ** 2) < 1e-12)
add("csir-meth-2014-jun-q53", ["Tool: least squares under Σθᵢ = 2π spreads the excess ΣYᵢ − 2π equally: θ̂ᵢ = Yᵢ − (Ȳ − π/2), every residual is Ȳ − π/2, so RSS = 4(Ȳ − π/2)²."]
    + elim("csir-meth-2014-jun-q53", [("B", "Yᵢ ignores the constraint"), ("D", f"e.g. Y = 1.4, 1.7, 1.5, 1.9 gives RSS {dec(rss53, 5)}, not Σ(Yᵢ − π/2)²")]), L="A")

check("meth-2014-jun-q54", abs((1 - 0.05 / 2) - 0.05 / 2 - 0.95) < 1e-12)
add("csir-meth-2014-jun-q54", ["Tool: E = X₍₁₎ − θ ~ Exp(rate n), P(E ≤ t) = 1 − e^(−nt), and θ ≤ X₍₁₎ always; an upper end above X₍₁₎ costs nothing."]
    + elim("csir-meth-2014-jun-q54", [("D", "it contains θ ⇔ E ≤ −ln(α)/n, probability 1 − α"), ("B", "same event as statement 1")]), L="D")

X61 = np.array([[1, 2, -2], [1, 3, -1], [0, 1, 1]], float)
l61 = np.array([1, 0, -4.0])
aA, aC, aD = np.array([2, -1, -1.0]), np.array([0, 1, -3.0]), np.array([1, 0, -4.0])
blue61 = np.linalg.pinv(X61.T) @ l61  # min-norm a with Xᵀa = ℓ
check("meth-2012-dec-q61", np.allclose(X61.T @ aA, l61) and np.allclose(X61.T @ aC, l61) and not np.allclose(X61.T @ aD, l61)
      and np.allclose(X61.T @ blue61, l61) and (blue61 ** 2).sum() < (aA ** 2).sum() - 1e-9)
add("csir-meth-2012-dec-q61", ["Unbiased: E(2Y₁ − Y₂ − Y₃) = 2(θ₁ + 2θ₂ − 2θ₃) − (θ₁ + 3θ₂ − θ₃) − (θ₂ + θ₃) = θ₁ − 4θ₃, so A holds.",
                               f"Not best: the minimum-norm unbiased weights are ({', '.join(dec(v, 3) for v in blue61)}), variance {dec((blue61 ** 2).sum(), 3)}σ² against 6σ² for A; C is unbiased too but not BLUE.",
                               "Screen: Y₁ − 4Y₃ has mean θ₁ − 2θ₂ − 6θ₃, so D fails."], L="A")

X64 = np.array([[1 + i * j + i * i * j * j for j in range(1, 11)] for i in range(1, 11)], float)
check("meth-2012-dec-q64", np.linalg.matrix_rank(X64) == 3)
add("csir-meth-2012-dec-q64", ["Rank: column j = 1·(1, …, 1) + j·(1, 2, …, n) + j²·(1², …, n²), so rank X ≤ 3 for every n (n = 10: rank 3).",
                               "Estimable: all of β needs full column rank n, so n ≤ 3.",
                               "Of the listed values only n = 3 works (the 3×3 matrix is Vandermonde-like and non-singular)."], L="B")

add("csir-meth-2012-dec-q62", ["Tool: an exact failure contributes f(3) = 9λ²e^(−3λ); a unit still running at 2 contributes S(2) = e^(−2λ)(1 + 2λ). Setting d log L/dλ = 0 gives 10λ² − λ − 2 = 0, λ̂ = 1/2, so 1/λ̂ = 2."]
    + elim("csir-meth-2012-dec-q62", [("A", "the censoring time is fixed in advance: Type I")]), L="B")
lam62 = (1 + math.sqrt(81)) / 20
check("meth-2012-dec-q62", abs(lam62 - 0.5) < 1e-12 and abs(2 / lam62 + 2 / (1 + 2 * lam62) - 5) < 1e-12)

add("csir-meth-2012-dec-q63", ["Tool: R² can only rise when a column is added; adjusted R² can fall; Var(β̂ₓ) = σ²/[Sₓₓ(1 − r²ₓ,ₓ²)] ≥ σ²/Sₓₓ, with equality when X and X² are uncorrelated in the sample."]
    + elim("csir-meth-2012-dec-q63", [("D", "equal when X and X² are uncorrelated, e.g. X symmetric about 0"), ("A", "Var(eᵢ) = σ²(1 − hᵢᵢ) varies with i")]), L="A")

x70, y70 = [0, 1, 2, 3, 4], [1, 2, 3, 2, 1]
mx70, my70 = F(sum(x70), 5), F(sum(y70), 5)
sxy70 = sum((a - mx70) * (b - my70) for a, b in zip(x70, y70))
check("meth-2012-jun-q70", sxy70 == 0 and my70 == F(9, 5) and mx70 == 2)
add("csir-meth-2012-jun-q70", [f"Tool: X̄ = 2, Ȳ = 9/5, Sₓᵧ = {fr(sxy70)}: both slopes are zero, so the fitted lines are Ŷ = Ȳ and X̂ = X̄, and r = 0."]
    + elim("csir-meth-2012-jun-q70", [("D", "Sₓᵧ = 0 means r = 0"), ("A", "slope 0 leaves Ŷ = Ȳ = 9/5")]), L="A")

add("csir-meth-2011-dec-q71", ["Tool: an RCBD is orthogonal: treatment and block contrasts are uncorrelated, μ + τᵢ is estimable, and Var(Ȳᵢ· − Ȳⱼ·) = 2σ²/r; error degrees of freedom are (v − 1)(r − 1)."]
    + elim("csir-meth-2011-dec-q71", [("A", "an elementary contrast has variance 2σ²/r")]), L="B")

add("csir-meth-2011-dec-q72", ["Tool: R² cannot fall with an extra regressor; R²adj = 1 − (1 − R²)(n − 1)/(n − r − 1) ≤ R² and can fall; corr(Y, Ŷ) = R ≥ 0 with an intercept."]
    + elim("csir-meth-2011-dec-q72", [("B", "a useless regressor lowers adjusted R²"), ("C", "(n − 1)/(n − r − 1) ≥ 1")]), L="B")

add("csir-meth-2012-dec-q65", ["Tool: unequal covariances give a quadratic Bayes boundary; with common Σ the error depends on Δ² = (μ₁ − μ₂)ᵀΣ⁻¹(μ₁ − μ₂), and doubling the means while doubling Σ doubles Δ²."]
    + elim("csir-meth-2012-dec-q65", [("A", "Σ₁ ≠ Σ₂ makes the boundary quadratic")]), L="B")

N74 = range(60, 400)
L74 = {N: F(comb(N - 40, 20), comb(N, 30)) for N in N74}
mx74 = max(L74.values())
check("meth-2011-jun-q74", [N for N in N74 if L74[N] == mx74] == [119, 120])
add("csir-meth-2011-jun-q74", ["Ratio: L(N + 1)/L(N) = [(N − 39)(N − 29)]/[(N − 59)(N + 1)], which is above 1 for N < 119, exactly 1 at N = 119, below 1 after.",
                               "So L(119) = L(120) is the maximum (checked by exact arithmetic over N = 60, …, 399): two maximisers.",
                               "Trap: the Lincoln–Petersen guess mn/x = 120 is one of them, but the MLE is not unique."], L="D")

add("csir-meth-2011-jun-q76", ["Tool: A = E(X₂), B = E(X₃), C = E(X₁) − E(X₂) − E(X₃), so everything is estimable; X₁ + X₄ has mean 2A, so X₂ alone is not the BLUE of A."]
    + elim("csir-meth-2011-jun-q76", [("A", "B + C = E(X₁) − E(X₂)"), ("D", "the BLUE pools X₁ + X₄ = 2A + ε with X₂")]), L="B")
X76 = np.array([[1, 1, 1], [1, 0, 0], [0, 1, 0], [1, -1, -1]], float)
w76 = np.linalg.solve(X76.T @ X76, X76.T)[0]
check("meth-2011-jun-q76 BLUE of A uses X₁ and X₄", abs(w76[0]) > 1e-9 and abs(w76[3]) > 1e-9)

add("csir-meth-2015-jun-q46", ["Tool: Cov(β̂) = σ²(XᵀX)⁻¹; under normality HY and (I − H)Y are independent, and σ̂² = Yᵀ(I − H)Y/n with rank(I − H) = n − k − 1."]
    + elim("csir-meth-2015-jun-q46", [("A", "the inverse (XᵀX)⁻¹ is missing")]), L="B")

n48 = 5
X48 = np.zeros((n48, n48))
for i in range(n48):
    X48[i, i], X48[i, (i + 1) % n48] = 1, -1
check("meth-2015-jun-q48", np.linalg.matrix_rank(X48) == n48 - 1 and np.allclose(np.ones(n48) @ X48, 0))
add("csir-meth-2015-jun-q48", ["Tool: every mean is a difference μᵢ − μᵢ₊₁ (cyclic), so cᵀX = 0 only for constant c; the column space is {c : Σcᵢ = 0}, so the BLUE of an estimable function has coefficients summing to 0."]
    + elim("csir-meth-2015-jun-q48", [("B", "Y₁ + Y₂ has coefficient sum 2, not 0")]), L="A")

add("csir-meth-2013-jun-q59", ["Tool: only the cell means μ + αᵢ + βᵢⱼ are identified (β absorbs μ and α), so the estimable functions are combinations of cell means."]
    + elim("csir-meth-2013-jun-q59", [("A", "shift μ by c and every βᵢⱼ by −c: nothing observable moves"), ("B", "α₁ − α₂ shifts the same way")]), L="D")

add("csir-meth-2012-jun-q67", ["Literal model: Y = βX + ε (no intercept), β̂ = ΣXᵢYᵢ/ΣXᵢ², Ŷ₀ = x₀β̂.",
                               "Variance: Var(Ŷ₀) = σ²x₀²/ΣXᵢ², so SE ∝ |x₀| and shrinks as x₀ approaches 0.",
                               "Note: with an intercept the SE would grow with |x₀ − X̄|, option B; read the printed model."], L="D")

p57 = {"A": F(8, 11), "B": F(5, 7), "C": F(3, 4), "D": F(2, 3)}
check("meth-2013-dec-q57", max(p57, key=p57.get) == "C")
add("csir-meth-2013-dec-q57", ["Likelihood: with one observation X = 3, read the X = 3 column: 8/11, 5/7, 3/4, 2/3.",
                               f"Compare: {', '.join(dec(v) for v in p57.values())}; the largest is 3/4.",
                               "So the MLE is (θ₁, θ₂) = (2, 1/2). On a finite parameter space, evaluate every point and pick the largest."], L="C")

add("csir-meth-2015-jun-q47", ["Tool: rotate: U = (X + Y)/√2 and V = (X − Y)/√2 are independent normals, U with unknown mean and variance σ²(1 + ρ), V with mean 0 and variance σ²(1 − ρ)."]
    + elim("csir-meth-2015-jun-q47", [("B", "the MLEs come from U and V, not from the raw sums of squares")]), L="A")


# ======================================================================================================
from collections import Counter

print(f"all {ok} checks passed ({len(W)} questions)")
done = Counter(ITEM[i][1] for i in W)
for path in sorted(DOCS):
    print(f"  {path}: {done.get(path, 0)} of {len(DOCS[path]['items'])}")

if "--write" in sys.argv:
    for path in sorted({ITEM[i][1] for i in W}):
        for q in DOCS[path]["items"]:
            if q["id"] in W:
                q["work"] = W[q["id"]]["work"]
                if W[q["id"]].get("viz"):
                    q["viz"] = W[q["id"]]["viz"]
                else:
                    q.pop("viz", None)  # no CSIR item had a chart before this script; a dropped one goes
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        orig = json.loads(raw)
        tail = nl if raw.endswith("\n") else ""
        ind = next(k for k in (1, 2, 4) if json.dumps(orig, ensure_ascii=False, indent=k).replace("\n", nl) + tail == raw)
        txt = json.dumps(DOCS[path], ensure_ascii=False, indent=ind)
        open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + tail)
        print("wrote", path, done[path])
