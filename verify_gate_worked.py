"""Worked steps and charts for the GATE Statistics previous-year questions (seed/*gate*.json).

A multi-statement question already shows one verdict per statement, so its steps do not repeat them. They give the
tool that settles the question, then an elimination path: which statement to settle first, and how few verdicts it
takes to leave one option. The path is computed from the options and the verdicts, and must end at the key.
A single-answer question gets the calculation or the chain of reasoning, with every number computed here.
Explanations are left as they are.

A numeric-answer question also has its computed value compared with the key, to the key's own decimals.

  python verify_gate_worked.py           check only (exit 1 on any mismatch)
  python verify_gate_worked.py --write   check, then write into the seed files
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
for path in sorted(glob.glob("seed/*gate*.json")):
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
from math import erf, exp, sqrt, log, pi as PI, gamma as Gamma


def Phi(z):
    return 0.5 * (1 + erf(z / sqrt(2)))


def integ(f, a, b, n=200000):
    """midpoint rule"""
    h = (b - a) / n
    x = a + h * (np.arange(n) + 0.5)
    return float(np.sum(f(x)) * h)


def num(i, val):
    """a numeric-answer item: the computed value must round to the key at the key's own decimals"""
    ans = ITEM[i][0]["answer"].strip()
    nd = len(ans.split(".")[1]) if "." in ans else 0
    check(f"{i} computes to {float(val):.6g}, key {ans}", abs(float(val) - float(ans)) <= 0.5 * 10 ** -nd + 1e-9)
    return dec(val, max(nd, 2) + 2)

# ======================================================================================================
# Batch 1: design and inference, 2019–2021 and 2025
# ======================================================================================================
G19, G20, G21, G22 = ("gate-statistics-paper-%d-with-an-" % y for y in (2019, 2020, 2021, 2022))

blk1 = ["(1)", "ab", "ac", "bc"]
sign = lambda t, eff: (-1) ** sum(1 for f in eff.lower() if f not in t)  # product of ±1 over the effect's letters
conf = [e for e in ("AB", "AC", "BC", "ABC") if len({sign(t, e) for t in blk1}) == 1]
check("g19-q014 ABC is the confounded contrast", conf == ["ABC"])
add(G19 + "q014", ["Rule: an effect is confounded when its sign is constant within each block.",
                   "Check ABC: (1), ab, ac, bc each share an even number of letters with abc, so all four take the same sign; a, b, c, abc take the other.",
                   "Screen: AB is + for (1) and ab but − for ac and bc, so it varies within block 1; AC and BC likewise. Only ABC is confounded."], L="D")

add(G19 + "q015", ["Count: abr observations; the interaction model has one mean per cell, ab of them.",
                   "Error df = abr − ab = ab(r − 1), zero exactly when r = 1.",
                   "Trap: a = 1 or b = 1 only removes a factor; replication is what estimates σ²."], L="C")

add(G19 + "q041", ["Fit: minimising ΣΣ(Yᵢⱼ − μ − τᵢ)² fits each group by its own mean, so the fitted value of group i is Ȳᵢ.",
                   "Target: E(Ȳᵢ.) = μ + τᵢ, the estimable cell mean.",
                   "Trap: μ and τᵢ are not separately estimable without a side condition."], L="C")

check("g20-q014", (5 - 1) * (4 - 1) == 12)
add(G20 + "q014", ["Read: '5 factors' means 5 row levels, so the table is 5 × 4 with one observation per cell.",
                   "Error df (no interaction) = (r − 1)(c − 1) = 4 × 3 = 12.",
                   "Trap: 20 − 1 = 19 is the total df; 11 subtracts the main effects from 20 but forgets the mean."], L="C")

sq = [r for r in itertools.permutations(range(4))]
std4 = 0
for r2 in sq:
    if r2[0] != 1:
        continue
    for r3 in sq:
        if r3[0] != 2:
            continue
        for r4 in sq:
            if r4[0] != 3:
                continue
            rows = [(0, 1, 2, 3), r2, r3, r4]
            if all(len({rows[k][j] for k in range(4)}) == 4 for j in range(4)):
                std4 += 1
add(G20 + "q021", ["Standard: first row and first column in natural order, so only the inner 3 × 3 block is free.",
                   f"Count: filling that block so that every row and column is a permutation gives {std4} squares (enumerated).",
                   f"Answer: {num(G20 + 'q021', std4)}. Bonus: total 4 × 4 squares = 4! × 3! × 4 = 576."], L=None)

add(G20 + "q039", ["Df: a = 3 treatments, N = 12, so treatment df = 2 and error df = 12 − 3 = 9.",
                   "Direction: large MST/MSE is evidence against H₀, so the p-value is an upper tail.",
                   "So p = P(F(2, 9) > 104.45). Trap: B and C use the wrong df and the wrong tail."], L="A")

add("gate25-q18", ["Facts: complete sufficient ⇒ minimal sufficient; minimal sufficient is a function of every sufficient statistic, so T = g(U).",
                   "T ≥ 0 makes T² one-to-one in T, so T² is complete and minimal sufficient too: A, B, C hold.",
                   "D fails: U may be the whole sample, which is not a function of T. Asked for the NOT-necessarily-correct one: D."], L="D")

pw19 = lambda th: 1 - Phi(1.96 - sqrt(2) * th) + Phi(-1.96 - sqrt(2) * th)
check("gate25-q19 unbiased", all(pw19(t) >= 0.05 - 1e-4 for t in np.linspace(-3, 3, 61)) and abs(pw19(0) - 0.05) < 1e-3)
add("gate25-q19", ["LRT: reject when √2|X̄| > 1.96; power(θ) = 1 − Φ(1.96 − √2θ) + Φ(−1.96 − √2θ).",
                   f"Unbiased: power is smallest at θ = 0 ({dec(pw19(0), 3)}) and rises on both sides (θ = ±1: {dec(pw19(1), 3)}), so B.",
                   "Screen: no UMP test exists for a two-sided alternative (A, C); under θ = 0 the symmetry (X₁, X₂) → (−X₁, −X₂) makes E(X₁φ) = 0 (D)."], L="B")

add("gate25-q20", ["Supports: f₀ on [0, 1], f₁ on [1, 2]; they meet only at x = 1.",
                   "Reject when X > 1: size 0, power 1. So every most powerful level-0.05 test must have power 1, option B.",
                   "Trap: an MP test need not use its full level, so A and C are not forced."], L="B")

add("gate25-q21", ["Level and power: E_f₀φ ≤ 0.05 by definition; beating the trivial test φ ≡ 0.05 gives power ≥ 0.05 (B, C).",
                   "Neyman–Pearson necessity: an MP test rejects a.s. wherever f₁ > cf₀, giving D.",
                   "Uniqueness fails: on {f₁ = cf₀} the test may randomise in many ways. NOT necessarily correct: A."], L="A")

add("gate25-q32", ["Unrestricted: L ∝ θ³(1 − θ)², maximised at x̄ = 3/5.",
                   f"Check the bound: 0.6 ≤ 0.7, so the restriction does not bind; MLE = {num('gate25-q32', F(3, 5))}.",
                   "Habit: compare x̄ with the boundary first; had x̄ > 0.7 the MLE would be 0.7."], L=None)

add("gate25-q33", ["Fisher information: I(θ) = 1/σ² = 1/6 per observation, so the CRLB is σ²/n = 6/5 for every θ.",
                   f"So 15 × 6/5 = {num('gate25-q33', 15 * F(6, 5))}.",
                   "Check: X̄ has variance 6/5 and attains the bound."], L=None)

add("gate25-q42", ["Expand: log f = −x²/(2θ) − x − θ/2 − ½ ln(2πθ); the −x term carries no θ.",
                   "So ΣXᵢ² is minimal sufficient (one-parameter exponential family), option B.",
                   "Screen: E(X̄ + S²) = −θ + θ = 0 kills completeness of (X̄, S²); −X̄ is unbiased but not a function of ΣXᵢ², so not UMVU."], L="B")

th43 = 1.7
p_phi = exp(-1 / th43)
p_phi1 = integ(lambda s: np.where(s > 1, (s - 1) / s, 0) * s * np.exp(-s / th43) / th43 ** 2, 0, 80, 400000)
check("gate25-q43 same power at θ = 1.7", abs(p_phi - p_phi1) < 1e-5)
add("gate25-q43", ["Rao–Blackwell: given S = X₁ + X₂ = s, X₁ ~ U(0, s), so E(φ | S = s) = P(X₁ > 1 | s) = (s − 1)/s for s > 1.",
                   f"Same power: a test and its conditional expectation have equal mean under every θ (at θ = 1.7 both give {dec(p_phi, 4)}).",
                   "Screen: B–D equal 1 − 1/(ks) with k > 1, which is larger, so their power differs."], L="A")

add("gate25-q52", ["Tool: |Xᵢ| ~ U(0, θ/2), so T = max|Xᵢ| is minimal sufficient and complete; the MLE is 2T and E(T) = nθ/[2(n + 1)]."]
    + elim("gate25-q52", [("A", "the MLE is 2 max|Xᵢ|, not 2 max Xᵢ"), ("B", "(min, max) determines max|Xᵢ|"), ("D", "2(n + 1)T/n is unbiased and a function of the complete T")]), L="D")

n61 = 7
add("gate25-q61", ["MLE: each Xᵢ ~ Gamma(3, λ); ℓ = 21 ln λ − λS, so λ̂ = 21/S with S ~ Gamma(21, λ).",
                   "Bias: E(1/S) = λ/20, so E(λ̂) = 21λ/20 and the bias is λ/20: α = 1/20.",
                   f"So 1/α = {num('gate25-q61', 20)}. Shortcut: E(1/S) = λ/(k − 1) for S ~ Gamma(k, λ)."], L=None)

c62 = log(0.3)
b62 = 0.09 / 0.36 ** 2
check("gate25-q62 size", abs(exp(2 * c62) - 0.09) < 1e-12)
add("gate25-q62", ["Statistic: M = max(X₁, X₂), P_θ(M ≤ c) = e^(2(c − θ)) for c ≤ θ; small M points to small θ.",
                   "Size at θ = 0: e^(2c) = 0.09, so c = ln 0.3.",
                   f"Power at θ = ln 0.36: 0.09/0.36² = {num('gate25-q62', b62)}."], L=None)

sz63 = max(t ** 3 + (1 - t) ** 3 for t in np.linspace(0.25, 0.75, 501))
add("gate25-q63", ["Rejection probability: θ³ + (1 − θ)³ = 1 − 3θ + 3θ², a parabola with its minimum at θ = 1/2.",
                   "Size = sup over [1/4, 3/4], attained at the endpoints: 1/64 + 27/64 = 28/64.",
                   f"So the size is {num('gate25-q63', sz63)}."], L=None)

add(G19 + "q007", ["Basu: X₍ₙ₎ is complete sufficient; X₍₁₎/X₍ₙ₎ is scale-free, so ancillary.",
                   "So they are independent and the covariance is 0.",
                   "Shortcut: a covariance with an ancillary ratio needs no integration."], L="A")

add(G19 + "q008", ["Log-likelihood: n ln θ + (θ − 1)Σ ln Xᵢ.",
                   "Solve n/θ + Σ ln Xᵢ = 0: θ̂ = −n/Σ ln Xᵢ (positive, since ln Xᵢ < 0).",
                   "Trap: B is its reciprocal, the MLE of 1/θ."], L="A")

n20 = math.ceil(1.96 ** 2)
add(G19 + "q020", ["Length of X̄ ± 1.96/√n is 3.92/√n.",
                   f"3.92/√n ≤ 2 ⇔ n ≥ 1.96² = {dec(1.96 ** 2, 4)}.",
                   f"Smallest integer: n = {num(G19 + 'q020', n20)}."], L=None)

add(G19 + "q021", ["Size = P(reject | θ = 1) = P(X > ln 20) = e^(−ln 20).",
                   f"= 1/20 = {num(G19 + 'q021', F(1, 20))}."], L=None)

add(G19 + "q024", ["df = classes − 1 − parameters estimated.",
                   f"= 10 − 1 − 2 = {num(G19 + 'q024', 7)} (μ and σ² estimated)."], L=None)

add(G19 + "q031", ["Moment: E(X) = ∫₀^θ 2x²/θ² dx = 2θ/3.",
                   "Equate to X̄: θ̂ = 3X̄/2 = 3ΣXᵢ/(2n).",
                   "Trap: B uses the second moment without matching E(X²) = θ²/2."], L="A")

add(G19 + "q032", ["Complete: N(θ, 1) with θ ranging over an interval is a full-rank exponential family, so X is complete sufficient.",
                   "Lehmann–Scheffé: X is unbiased, so it is the UMVUE, option C.",
                   "Screen: the MLE is X clipped to [1, 10] (B); X's law depends on θ, so it is not ancillary (D)."], L="C")

add(G19 + "q034", ["Laplace: maximising L ⇔ minimising Σ|xᵢ − θ|, solved by any median.",
                   "With n = 10 (even), every θ between X₍₅₎ and X₍₆₎ gives the same minimum.",
                   "So the MLE exists but is not unique, option B."], L="B")

xs46 = np.array([1, -2, 3, -2.0])
sxx46 = ((xs46 - xs46.mean()) ** 2).sum()
add(G19 + "q046", [f"Design: x̄ = {dec(xs46.mean())}, Sxx = 1 + 4 + 9 + 4 = {dec(sxx46)}; σ² = 1 is known.",
                   "Pivot: β̂ ~ N(β, 1/Sxx), so the shortest 95% interval is β̂ ± 1.96/√18.",
                   f"Length = 2 × 1.96/√18 = {num(G19 + 'q046', 2 * 1.96 / sqrt(sxx46))}. The Y values are not needed."], L=None)

a50, b50 = F(1, 2) / 2, F(11, 2) / 6
add(G19 + "q050", ["Size: under θ = 2, X ~ U(2, 4), so α = P(X > 3.5) = 0.5/2 = 1/4.",
                   "Power: under θ = 3, X ~ U(3, 9), so 1 − β = 5.5/6 = 11/12.",
                   f"Sum: 1/4 + 11/12 = {fr(a50 + b50)} = {num(G19 + 'q050', a50 + b50)}."], L=None)

add(G20 + "q006", ["df: 18 observations, 1 + 1 + 2 = 4 free mean parameters, so SSE/σ² ~ χ²₁₄.",
                   "One-sided upper bound: P(σ² < SSE/q) = P(SSE/σ² > q) = 0.95 needs the lower 5% point of χ²₁₄.",
                   "In this notation that is χ²₁₄,₀.₉₅, option D. Trap: 13 df forgets one constraint."], L="D")

add(G20 + "q008", ["Transform: X³ ~ Exp(rate θ), so 2θΣXᵢ³ ~ χ²₂₀.",
                   "Trap the pivot between its 5% and 95% points: χ²₂₀,₀.₉₅ < 2θΣXᵢ³ < χ²₂₀,₀.₀₅.",
                   "Divide by 2ΣXᵢ³: option A."], L="A")

add(G20 + "q009", ["Likelihood: (2θ)⁻ⁿ on max|Xᵢ| ≤ θ, zero otherwise.",
                   "It depends on the data only through max|Xᵢ|, and different values give non-proportional likelihoods: minimal sufficient.",
                   "Trap: (−min, max) is sufficient but not minimal."], L="C")

n10 = 5
check("g20-q010 E[(ΣX)²] = n(n + 2)θ² at θ = 1", n10 ** 2 + n10 * 2 == n10 * (n10 + 2))
add(G20 + "q010", ["Two unbiased estimators of θ²: E[(ΣX)²] = n²θ² + 2nθ² gives T₁ = (ΣX)²/[n(n + 2)]; E(S²) = 2θ² gives T₂ = S²/2.",
                   "Both are functions of the minimal sufficient (ΣX, ΣX²), so every aT₁ + (1 − a)T₂ is too: infinitely many, option C.",
                   "Screen: A loses uniqueness; E(ΣX²) = 3nθ² (B needs 1/(3n)); X̄ + S²/2 is unbiased for θ(θ + 1) (D)."], L="C")

add(G20 + "q012", ["Substitute zᵢ = xᵢ²: the model is simple linear regression of y on z.",
                   "Slope: (nΣzy − ΣzΣy)/(nΣz² − (Σz)²), and with z = x² this is option B.",
                   "Trap: A, C, D misplace the factor n."], L="B")

add(G20 + "q015", ["LR for simple vs simple: L(1)/L(2) = 2ⁿe^(−Σx/2), small exactly when Σx is large.",
                   "That is the Neyman–Pearson MP region, so the LRT and the MP test coincide: A.",
                   "Screen: B rejects for small Σx (wrong side); C and D fail since the LRT exists and equals the MP test."], L="A")

add(G20 + "q023", ["Basu: X₍₁₎ is complete sufficient and X₁ − X₂ is ancillary, so the condition can be dropped.",
                   "E(X₍₁₎) = 2θ + 1/n.",
                   f"So E[(1/θ)(X₍₁₎ − 1/n)] = (1/θ)(2θ) = {num(G20 + 'q023', 2)}."], L=None)

xb25 = F(0 + 1 + 2 + 3, 4)
add(G20 + "q025", [f"Unrestricted: the normal likelihood peaks at x̄ = {dec(xb25)}.",
                   "Restricted to θ ≥ 2: the likelihood decreases beyond 1.5, so the best allowed value is the boundary.",
                   f"MLE = {num(G20 + 'q025', max(xb25, 2))}."], L=None)

add(G20 + "q034", ["Likelihood: θ⁻ⁿ exp(n − Σxᵢ/θ) on θ < min xᵢ: it needs both the minimum and the sum.",
                   "So (min Xᵢ, X̄) is minimal sufficient, option D.",
                   "Not complete: E(min) = θ(1 + 1/n) and E(X̄) = 2θ, so a linear combination has mean 0 for every θ (C fails)."], L="D")

add(G20 + "q040", ["Alternative on both sides of [1, 2]: against θ > 2 the best test rejects for large Σx, against θ < 1 for small Σx.",
                   "No single test is best against both, so no UMP test exists, option C.",
                   "Trap: the two-tailed test in B is UMP only among unbiased tests."], L="C")

f0, f1 = [0.10, 0.10, 0.10, 0.10, 0.60], [0.05, 0.06, 0.08, 0.09, 0.72]
lr = [b / a for a, b in zip(f0, f1)]
gam = 0.1 / 0.6
check("g20-q047 x = 5 has the largest ratio", max(range(5), key=lambda k: lr[k]) == 4)
add(G20 + "q047", [f"Ratios f₁/f₀: {', '.join(dec(v, 2) for v in lr)}; x = 5 enters the rejection region first.",
                   "Its null mass 0.6 exceeds 0.1, so randomise: reject at x = 5 with probability 0.1/0.6 = 1/6.",
                   f"Power = 0.72 × 1/6 = {num(G20 + 'q047', 0.72 * gam)}."], L=None)

x50 = [-2, -1, 0, 1, 2]
y50 = [3, 5, 8, 9, 10]
b50s = F(sum(a * b for a, b in zip(x50, y50)), sum(a * a for a in x50))
add(G20 + "q050", [f"Centred x: x̄ = 0, ȳ = {fr(F(sum(y50), 5))}, Σxy = {sum(a * b for a, b in zip(x50, y50))}, Σx² = 10.",
                   f"Slope = {fr(b50s)} = {dec(b50s)}; intercept = ȳ = 7.",
                   f"Predict at x = 5: 7 + 1.8 × 5 = {num(G20 + 'q050', 7 + b50s * 5)}."], L=None)

add(G21 + "q003", ["Mean: X − θ ~ Exp(mean θ), so E(X) = 2θ.",
                   "Equate: X̄ = 2θ gives θ̂ = X̄/2 = (1/(2n))ΣXᵢ.",
                   "Trap: C ignores the shift."], L="A")

add(G21 + "q004", ["A 95% interval only needs coverage 0.95: any split of the 5% between the two tails works (0.01 + 0.04, say).",
                   "That holds for the z pivot (σ known) and the t pivot (σ unknown) alike.",
                   "So P is false and Q is true, option B."], L="B")

add(G21 + "q005", ["MLR: for σ₂ > σ₁ the ratio is (σ₁/σ₂)ⁿ exp{(T₁/2)(1/σ₁² − 1/σ₂²)}, increasing in T₁.",
                   "UMP: reject for large T₁; under H₀, T₁ ~ χ²ₙ, cut-off with upper tail α.",
                   "In this notation the upper-α point is χ²ₙ,α, option A. Trap: B uses the lower tail."], L="A")

obs6 = [10, 20, 20, 10]
chi6 = sum(F((o - 15) ** 2, 15) for o in obs6)
check("g21-q006 χ² = 20/3", chi6 == F(20, 3))
add(G21 + "q006", ["Expected: every margin is 30, so each expected count is 30 × 30/60 = 15.",
                   f"Statistic: 4 × 5²/15 = {fr(chi6)}.",
                   "df = (2 − 1)(2 − 1) = 1, option A."], L="A")

add(G21 + "q021", ["Pool: 0 + 2 = 2 successes in 4 trials, so the unrestricted MLE is p̂ = 1/2.",
                   "That is the null value, so sup L = L(1/2).",
                   f"λ = L(1/2)/sup L = {num(G21 + 'q021', 1)}."], L=None)

x25 = np.array([3.29, 21.53, 48.69])
y25 = np.array([8.62, 26.86, 54.02])
bb, aa = np.polyfit(x25, y25, 1)
add(G21 + "q025", ["Spot it: y − x = 5.33 for all three points, so they lie exactly on y = 5.33 + x.",
                   f"Least squares then fits that line: α̂ = {dec(aa, 2)}, β̂ = {dec(bb, 2)}.",
                   f"α̂ + β̂ = {num(G21 + 'q025', aa + bb)}. Shortcut: always look for an exact fit before computing sums."], L=None)

check("g21-q038 E X₍₂₎ = 2θ/6", F(2, 6) * 3 == 1)
add(G21 + "q038", ["P: E(X₍ₖ₎) = kθ/(n + 1) = 2θ/6 = θ/3, so 3X₍₂₎ is unbiased.",
                   "Q: Var(W) = Var(E[W | T]) + E[Var(W | T)] ≥ Var(E[W | T]) for any W, T.",
                   "Both hold, option C."], L="C")

add(G21 + "q039", ["Basu: T is complete sufficient; X₍₁₎/T is scale-free, so ancillary and independent of T.",
                   "So E(X₍₁₎ | T) = T · E(X₍₁₎/T) = T · E(X₍₁₎)/E(T) = T(θ/n)/(nθ).",
                   "= T/n², option A."], L="A")

add(G21 + "q040", ["P: E(X₍₁₎ + X₍ₙ₎) = 0 for every θ by symmetry, but the sum is not 0: not complete.",
                   "Q: E(range) = 2θ(n − 1)/(n + 1) depends on θ: not ancillary.",
                   "Neither, option D."], L="D")

x51 = [0.90, 0.50, 0.01, 0.95]
a51 = -4 / sum(math.log(v) for v in x51)
add(G21 + "q051", [f"Reparametrise a = θ/(1 − θ): density a x^(a − 1); θ ≥ 0.5 ⇔ a ≥ 1.",
                   f"Unrestricted: â = −4/Σ ln x = {dec(a51, 3)} < 1.",
                   f"Concave log-likelihood, so on a ≥ 1 the maximum is at a = 1, θ̂ = {num(G21 + 'q051', 0.5)}."], L=None)

z52 = (5.608 - 5.02) / (3 / 10)
add(G21 + "q052", [f"Z = (5.608 − 5.02)/(3/√100) = {dec(z52, 2)}.",
                   "UMPU two-sided test: p = 2[1 − Φ(|Z|)] = 2 × 0.025.",
                   f"p = {num(G21 + 'q052', 2 * (1 - 0.975))}."], L=None)

p1_, p0_ = [0.69, 0.10, 0.16, 0.05], [0.90, 0.05, 0.04, 0.01]
r53 = [b / a for a, b in zip(p0_, p1_)]
check("g21-q053 {9, 10} has the top ratios and size 0.05", sorted(range(4), key=lambda k: -r53[k])[:2] == [3, 2] and abs(p0_[2] + p0_[3] - 0.05) < 1e-12)
add(G21 + "q053", [f"Ratios p₁/p₀ at 7, 8, 9, 10: {', '.join(dec(v, 2) for v in r53)}.",
                   "Neyman–Pearson: take the largest first; {10, 9} has size 0.01 + 0.04 = 0.05 exactly, no randomising.",
                   f"Power = 0.05 + 0.16 = {num(G21 + 'q053', 0.21)}."], L=None)


# ======================================================================================================
# Batch 2: inference 2022; maths 2019–2021 and 2025
# ======================================================================================================
add(G22 + "q018", ["Transform: X² ~ Exp(mean θ), so 2ΣXᵢ²/θ ~ χ² with 2 × 18 = 36 df.",
                   "Trap the pivot: χ²(0.99, 36) < 2ΣXᵢ²/θ < χ²(0.01, 36), 1% in each tail for 98%.",
                   "Invert: θ ∈ (2Σxᵢ²/χ²(0.01, 36), 2Σxᵢ²/χ²(0.99, 36)), option A. Trap: 18 df forgets the factor 2."], L="A")

nn19 = 6
check("g22-q019 2T₁² − (n + 1)T₂ has mean 0", 2 * nn19 * (nn19 + 1) - (nn19 + 1) * 2 * nn19 == 0)
add(G22 + "q019", ["N(θ, θ²): E(T₁²) = nθ² + n²θ² = n(n + 1)θ² and E(T₂) = 2nθ², with T₁ = ΣXᵢ, T₂ = ΣXᵢ².",
                   "So 2T₁² − (n + 1)T₂ has mean 0 for every θ but is not 0: (T₁, T₂) is sufficient, not complete. B is the false one.",
                   "Others hold: Poisson sum is complete sufficient (A); θx^(θ−1) has MLR in ∏Xᵢ (C); the range of a location family is ancillary (D)."], L="B")

p20 = sum(F(comb(6, k), 64) for k in range(4, 7))
check("g22-q020", p20 == F(11, 32))
add(G22 + "q020", ["Null law: Y ~ Bin(6, 1/2); large Y favours θ > 1/2.",
                   f"p-value = P(Y ≥ 4) = (15 + 6 + 1)/64 = {fr(p20)}.",
                   "Trap: 7/64 is P(Y ≥ 5)."], L="C")

add(G22 + "q033", ["Moment: E(X) = ∫₀^θ x · 2(θ − x)/θ² dx = θ/3.",
                   "Sample mean: (6 + 5 + 3 + 6)/4 = 5.",
                   f"θ/3 = 5 gives θ̂ = {num(G22 + 'q033', 15)}."], L=None)

lo42, hi42 = 10 / sqrt(0.9), 10 / sqrt(0.1)
check("g22-q042", abs(lo42 - 10.541) < 5e-4 and abs(hi42 - 31.623) < 5e-4)
add(G22 + "q042", ["Pivot: U = X/θ has density 2u, CDF u².",
                   "80% with 10% per tail: √0.1 < U < √0.9.",
                   f"Invert at x = 10: θ ∈ (10/√0.9, 10/√0.1) = ({dec(lo42, 3)}, {dec(hi42, 3)}), option A."], L="A")

al55 = F(4, 5) ** 4 + 4 * F(1, 5) * F(4, 5) ** 3
add(G22 + "q055", ["Complete sufficient: T = ΣXᵢ = 4; Lehmann–Scheffé: α = P(X₁ ≤ 1 | T = 4).",
                   "Given T = 4, X₁ ~ Bin(4, 1/5): α = (4/5)⁴ + 4(1/5)(4/5)³.",
                   f"α = {fr(al55)}, so 5⁴α = {num(G22 + 'q055', 625 * al55)}. Trap: plugging x̄ into e^(−θ)(1 + θ) is not unbiased."], L=None)

add(G22 + "q058", ["MLE: L ∝ θ⁻¹⁵ on θ ≥ max xᵢ, decreasing, so θ̂ = 7.",
                   "Quantile: F(x) = (x/θ)³ = 1/8 gives x = θ/2.",
                   f"Invariance: the MLE of the 1/8 quantile is 7/2 = {num(G22 + 'q058', 3.5)}."], L=None)

b59 = 2
crlb59 = (2 * b59) ** 2 / (8 * 5 / b59 ** 2)
add(G22 + "q059", ["Fisher information: shape 5, scale β gives I(β) = 5/β² per observation, 40/β² for n = 8.",
                   "Bound for g(β) = β²: g′(β)²/I = (2β)²β²/40 = β⁴/10.",
                   f"At β = 2: 16/10 = {num(G22 + 'q059', crlb59)}."], L=None)

al60 = sum(F(comb(4, k)) * F(1, 4) ** k * F(3, 4) ** (4 - k) for k in (3, 4))
g60 = sum(F(comb(4, k), 16) for k in (3, 4))
add(G22 + "q060", [f"Size: P(S ≥ 3 | θ = 1/4) = 4(1/4)³(3/4) + (1/4)⁴ = {fr(al60)}.",
                   f"Power at 1/2: P(S ≥ 3) = (4 + 1)/16 = {fr(g60)}.",
                   f"16α + 7γ = 13/16 + 35/16 = {num(G22 + 'q060', 16 * al60 + 7 * g60)}."], L=None)

n61 = math.ceil(((1.645 + 2.33) * 2 / 2) ** 2)
add(G22 + "q061", ["Sample-size formula: n ≥ [(z_α + z_β)σ/δ]² with σ = 2, δ = 12 − 10 = 2.",
                   f"(1.645 + 2.33)² = {dec((1.645 + 2.33) ** 2, 3)}.",
                   f"Smallest integer: n = {num(G22 + 'q061', n61)}."], L=None)

f11 = lambda x: np.exp(x / 2) - 1
check("gate25-q11 f(2)² = ∫(f² + f)", abs(f11(2.0) ** 2 - integ(lambda t: f11(t) ** 2 + f11(t), 0, 2)) < 1e-8)
add("gate25-q11", ["Differentiate: 2ff′ = f² + f; divide by f > 0: f′ = (f + 1)/2.",
                   "Solve: ln(f + 1) = x/2 (f(0) = 0), so f(x) = e^(x/2) − 1.",
                   f"f(2) = e − 1 ≈ {dec(math.e - 1, 3)}, in (1, 2]: option B."], L="B")

add("gate25-q12", ["Digits from {1, 2}: an infinite digit string gives a distinct number, and there are 2^ℵ₀ such strings: uncountable (B).",
                   "Screen: A is a countable union of finite sets; disjoint open intervals each hold a different rational (C fails); rational end points give a countable set (D fails).",
                   "Shortcut: 'pick a rational in each' is the standard countability test."], L="B")

N13 = np.array([[1, 1, 1.0]])
check("gate25-q13 S spans a plane", np.linalg.matrix_rank(np.array([[1, -1, 0], [1, 0, -1.0]])) == 2)
add("gate25-q13", ["S is the plane x + y + z = 0 minus the origin; it still spans that 2-dimensional plane.",
                   "S⊥ is the orthogonal complement of that plane: its normal line, spanned by (1, 1, 1).",
                   "So S⊥ is a subspace of dimension 3 − 2 = 1, option C."], L="C")

gx = (np.arange(1500) + 0.5) / 1500
XX, YY = np.meshgrid(gx, gx)
I25 = PI ** 2 * float(np.mean(YY ** 2 * np.cos(PI * (1 + XX * YY))))
add("gate25-q25", ["cos(π + πxy) = −cos(πxy); integrating in x first gives sin(πy)/(πy).",
                   "So I = −π∫₀¹ y sin(πy) dy, and by parts ∫₀¹ y sin(πy) dy = 1/π.",
                   f"I = {num('gate25-q25', I25)} (numerically {dec(I25, 4)})."], L=None)

P26 = np.array([[1, 2], [-1, 4.0]])
Q26 = np.linalg.matrix_power(P26, 3) - 2 * P26 @ P26 - 4 * P26 + 13 * np.eye(2)
add("gate25-q26", ["Eigenvalues of P: trace 5, det 6, so λ = 2 and 3.",
                   "Q = q(P) with q(λ) = λ³ − 2λ² − 4λ + 13: q(2) = 5, q(3) = 10.",
                   f"det Q = 5 × 10 = {num('gate25-q26', np.linalg.det(Q26))}. Shortcut: never multiply the matrices out."], L=None)

T27 = np.array([[3, 5, 1], [0, 0, 1], [2, 0, 2.0]])
add("gate25-q27", ["Matrix rows: (3, 5, 1), (0, 0, 1), (2, 0, 2).",
                   f"Expand along row 2: det = −1 × (3·0 − 5·2) = {dec(np.linalg.det(T27))} ≠ 0.",
                   f"Full rank: {num('gate25-q27', np.linalg.matrix_rank(T27))}."], L=None)

add("gate25-q36", ["C: on each piece avoiding the two zeros of f′, the mean value theorem gives f(y) − f(x) > 0, so f is strictly increasing.",
                   "Screen: |f(x) − f(y)| ≤ |x − y|² forces f′ ≡ 0 (A); x³ at x₀ = 0 has no secant of slope 0 (B); Darboux: derivatives have the intermediate value property (D).",
                   "Answer C."], L="C")

uu = np.linspace(-3, 2, 500001)
m37 = float(np.min(uu ** 4 + (-1 - uu) ** 4))
check("gate25-q37", abs(m37 - 0.125) < 1e-9)
add("gate25-q37", ["Unconstrained minimum (1, 2) has x + y = 3 > 2, so the minimum is on x + y = 2.",
                   "With u = x − 1, v = y − 2: u + v = −1; minimise u⁴ + v⁴, smallest at u = v = −1/2 by symmetry and convexity.",
                   f"Value 2 × (1/2)⁴ = {dec(m37, 4)} = 1/8, option D."], L="D")

P38 = np.eye(10) - np.ones((10, 10)) / 10
check("gate25-q38", np.linalg.matrix_rank(P38) == 9)
add("gate25-q38", ["P = I − J/10, the centring matrix; J has eigenvalues 10 (once) and 0 (nine times).",
                   "So P has eigenvalues 0 (once) and 1 (nine times).",
                   "Symmetric, so rank = number of non-zero eigenvalues = 9, option B. Check: P1 = 0."], L="B")

nn = np.arange(1, 200001)
x47 = np.cumsum(1 / np.sqrt(nn)) - 2 * (np.sqrt(nn) - 1)
check("gate25-q47 decreasing and bounded below", (np.diff(x47) < 0).all() and x47[-1] > 0.5)
add("gate25-q47", [f"Tool: xₙ₊₁ − xₙ = 1/√(n + 1) − 2/(√(n + 1) + √n) < 0, and Σ1/√k ≥ 2√(n + 1) − 2 keeps xₙ > 0; the limit is ≈ {dec(x47[-1], 3)}."]
    + elim("gate25-q47", [("B", "each step adds less than it subtracts"), ("D", "decreasing and bounded below"), ("A", "it stays in (0, 1]")]), L="A")

add("gate25-q48", ["Tool: PᵀP = I preserves length, so real eigenvalues are ±1; the three multiply to det P = 1, forcing an eigenvalue 1 (the rotation axis)."]
    + elim("gate25-q48", [("A", "|λ| must be 1"), ("C", "the product is 1, so the lone real root is 1"), ("D", "a half-turn has eigenvalues 1, −1, −1")]), L="D")

xc = -1.0
yc = 2 / xc ** 2
hdet = (2 * yc ** 2) * (2 * xc ** 2) - (4 * xc * yc) ** 2
check("gate25-q55 critical point", abs(2 * xc * yc ** 2 + 8) < 1e-12 and abs(2 * xc ** 2 * yc - 4) < 1e-12 and hdet < 0)
add("gate25-q55", ["Critical points: f_y = 2x²y − 4 = 0 gives y = 2/x²; then f_x = 8/x³ + 8 = 0 gives x = −1, y = 2 — only one.",
                   f"Hessian there: f_xx = 8, f_yy = 2, f_xy = −8, determinant {dec(hdet)} < 0.",
                   f"So it is a saddle: {num('gate25-q55', 1)} saddle point."], L=None)

P56 = np.triu(np.ones((5, 5)), 1) - np.tril(np.ones((5, 5)), -1)
add("gate25-q56", ["Product of eigenvalues = det P.",
                   "P is skew-symmetric of odd order: det P = det(Pᵀ) = det(−P) = (−1)⁵ det P, so det P = 0.",
                   f"Answer: {num('gate25-q56', np.linalg.det(P56))}."], L=None)

P57, Q57 = np.array([[2, 1], [1, 2.0]]), np.array([[1, 1], [-2, 4.0]])
t57 = np.trace(np.linalg.matrix_power(P57, 5) + np.linalg.matrix_power(Q57, 4))
add("gate25-q57", ["trace(Aᵏ) = Σλᵢᵏ. P: eigenvalues 1, 3, so trace P⁵ = 1 + 243 = 244.",
                   "Q: trace 5, det 6, eigenvalues 2, 3, so trace Q⁴ = 16 + 81 = 97.",
                   f"Total {num('gate25-q57', t57)}."], L=None)

n1 = 100000
s1 = float(np.sum(n1 / (n1 ** 2 + np.arange(1, n1 + 1, dtype=float) ** 2)))
check("g19-q001", abs(s1 - PI / 4) < 1e-5)
add(G19 + "q001", ["Riemann sum: n/(n² + k²) = (1/n) · 1/(1 + (k/n)²).",
                   "Limit = ∫₀¹ dx/(1 + x²) = arctan 1 = π/4.",
                   f"Check: at n = 100000 the sum is {dec(s1, 6)}; π/4 = {dec(PI / 4, 6)}. Option D."], L="D")

def seg(p, q, m=20000):
    t = (np.arange(m) + 0.5) / m
    x, y = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
    return float(np.mean((x - y) * ((q[0] - p[0]) + (q[1] - p[1]))))
li2 = seg((0, 0), (5, 0)) + seg((5, 0), (5, 5)) + seg((5, 5), (0, 0))
check("g19-q002", abs(li2 - 25) < 1e-6)
add(G19 + "q002", ["In z = 0, P = Q = x − y; the path (0,0) → (5,0) → (5,5) is anticlockwise.",
                   "Green: ∮ = ∬(∂Q/∂x − ∂P/∂y) dA = ∬(1 + 1) dA = 2 × area 25/2.",
                   f"= {dec(li2)}, option B (checked segment by segment)."], L="B")

add(G19 + "q005", ["Symmetric 7 × 7: 7·8/2 = 28 free entries.",
                   "Two independent linear conditions: trace 0 (diagonal only), off-diagonal sum 0 (off-diagonal only).",
                   "Dimension 28 − 2 = 26, option D."], L="D")

add(G19 + "q006", ["A³ ≠ 0 = A⁴: nilpotent of index 4, so the largest Jordan block has size 4.",
                   "The remaining size 6 − 4 = 2 splits as 2 or 1 + 1.",
                   "So 2 or 3 blocks, option B."], L="B")

A12 = np.array([[1, 1, 2, 0], [0, 2, 1, 0], [0, 0, 1, 0], [0, 0, 0, 2.0]])
I4 = np.eye(4)
r1, r2 = np.linalg.matrix_rank(A12 - I4), np.linalg.matrix_rank(A12 - 2 * I4)
check("g19-q012", r1 == 3 and r2 == 2 and not np.allclose((A12 - I4) @ (A12 - 2 * I4), 0)
      and np.allclose((A12 - I4) @ (A12 - I4) @ (A12 - 2 * I4), 0))
add(G19 + "q012", ["Eigenvalues 1 and 2, each with algebraic multiplicity 2 (triangular).",
                   f"rank(A − I) = {r1}: one eigenvector, a 2-block for λ = 1; rank(A − 2I) = {r2}: two eigenvectors for λ = 2.",
                   "Minimal polynomial (x − 1)²(x − 2), option B (checked: (A − I)(A − 2I) ≠ 0, (A − I)²(A − 2I) = 0)."], L="B")

add(G19 + "q023", ["Substitute: f(sin x) cos x is the derivative of G(sin x), G an antiderivative of f.",
                   "So the integral is G(sin π) − G(sin 0) = G(0) − G(0).",
                   f"= {num(G19 + 'q023', 0)}. Positivity of f is a red herring."], L=None)

x26 = 0.3
b26 = np.cumsum([(-1) ** (k + 1) / math.factorial(k) for k in range(60)])
s26 = sum(b26[k] * x26 ** k for k in range(60))
check("g19-q026", abs(s26 - (-exp(-x26) / (1 - x26))) < 1e-12)
add(G19 + "q026", ["Partial sums: Σbₙxⁿ = A(x)/(1 − x), the Cauchy product with Σxⁿ.",
                   "A(x) = Σ(−1)ⁿ⁺¹xⁿ/n! = −e^(−x).",
                   f"So the sum is −e^(−x)/(1 − x), option C (at x = 0.3: {dec(s26, 5)})."], L="C")

diag29 = {}
for L, (x, y, z) in zip("ABCD", [(0, 0, 1), (1, 1, 0), (sqrt(2), sqrt(2), 2), (sqrt(2), sqrt(2), sqrt(2))]):
    M = np.array([[1, x, z], [0, 2, y], [0, 0, 1.0]])
    diag29[L] = np.linalg.matrix_rank(M - np.eye(3), tol=1e-9) == 1
check("g19-q029", [L for L in "ABCD" if diag29[L]] == ["C"])
add(G19 + "q029", ["λ = 1 has algebraic multiplicity 2, so diagonalisable ⇔ rank(A − I) = 1.",
                   "Rows of A − I: (0, x, z) and (0, 1, y); proportional ⇔ z = xy.",
                   "Only (√2, √2, 2) satisfies z = xy, option C."], L="C")

add(G19 + "q042", ["Rayleigh: for a unit x, λₙ ≤ xᵗAx ≤ λ₁, which is C and rules out A and B.",
                   "D fails: xᵗAx ≤ λ₁ ≤ trace A ≤ nα (eigenvalues ≥ 0).",
                   "Answer C."], L="C")

v44 = integ(lambda x: (8 - 2 * x ** 2) ** 2, -2, 2)
add(G19 + "q044", ["Base: y = x² and y = 8 − x² meet at x = ±2; square side 8 − 2x².",
                   "Volume = ∫₋₂² (8 − 2x²)² dx = 2048/15.",
                   f"= {num(G19 + 'q044', v44)}."], L=None)

h52 = 1e-3
fq = lambda x: (3 * x * x + 4) * math.cos(x)
add(G19 + "q052", ["Taylor: f(h) = (4 + 3h²)(1 − h²/2 + …) = 4 + h² + O(h⁴).",
                   "f is even, so f(h) + f(−h) − 8 = 2h² + O(h⁴).",
                   f"Limit = {num(G19 + 'q052', (fq(h52) + fq(-h52) - 8) / h52 ** 2)}."], L=None)

add(G19 + "q053", ["Geometry: squared distance from (1, 2) to a point of the disc of radius √45 = 3√5.",
                   "Farthest point is on the boundary, opposite (1, 2): distance 3√5 + √5 = 4√5.",
                   f"Maximum = (4√5)² = {num(G19 + 'q053', 80)}."], L=None)

v55 = np.array([1, 2, 3, 4.0])
add(G19 + "q055", ["vvᵗ has rank 1 with eigenvalue vᵗv = 30.",
                   "I + vvᵗ has eigenvalues 31, 1, 1, 1.",
                   f"det = {num(G19 + 'q055', np.linalg.det(np.eye(4) + np.outer(v55, v55)))}. (Matrix determinant lemma: 1 + vᵗv.)"], L=None)

M1 = np.diag([1.0, 0, 0])
check("g20-q001", not np.allclose(np.linalg.inv(np.eye(3) + M1), np.eye(3) - 2 * M1) and np.allclose(np.linalg.inv(np.eye(3) + M1), np.eye(3) - M1 / 2))
add(G20 + "q001", ["M² = M: eigenvalues are 0 or 1, rank = trace, (I − M)² = I − M.",
                   "Inverse: (I + M)(I − M/2) = I, so (I + M)⁻¹ = I − M/2; (I + M)(I − 2M) = I − 3M ≠ I.",
                   "So D is false (check with M = diag(1, 0, 0))."], L="D")

vecs = [(1, -1, 1), (1j, 1j, 1j)]
check("g20-q002", all(abs(a + np.conj(b)) < 1e-12 and abs(b + np.conj(c)) < 1e-12 for a, b, c in vecs))
add(G20 + "q002", ["Conditions: b = −ā and c = −b̄ = a, so V = {(a, −ā, a)}: real dimension 2.",
                   "a = 1 gives (1, −1, 1); a = i gives −ā = i, so (i, i, i).",
                   "Basis {(1, −1, 1), (i, i, i)}, option A."], L="A")

add(G20 + "q003", ["On S: y² = x² − 4 with |x| ≥ 2, so f = x² + 6x − 4 = (x + 3)² − 13.",
                   "x = −3 is allowed (|x| ≥ 2), so the minimum is −13.",
                   "f is unbounded above, so A and B fail; option D."], L="D")

uu4 = 1e-8
add(G20 + "q004", ["Put u = 4x² + 9y² and rationalise: u/(√(u + 64) − 8) = √(u + 64) + 8.",
                   f"As u → 0 this tends to 16 (at u = 10⁻⁸: {dec(uu4 / (sqrt(uu4 + 64) - 8), 4)}).",
                   "Continuous exactly when c = 16, option D."], L="D")

add(G20 + "q026", ["Critical: f_x = 4x³ − 6x²y and f_y = 16 − 2x³ both vanish at (2, 4/3).",
                   "Hessian: f_xx = 16, f_yy = 0, f_xy = −24; determinant −576 < 0.",
                   "Saddle point, option C; f(x, 0) = x⁴ + 17 shows f is unbounded."], L="C")

T27c = np.array([[1, 0, 0], [0, sqrt(3) / 2, -0.5], [0, 0.5, sqrt(3) / 2]])
ev27 = np.linalg.eigvals(T27c)
check("g20-q027 three distinct eigenvalues", len({round(complex(e).real, 9) + 1j * round(complex(e).imag, 9) for e in ev27}) == 3)
add(G20 + "q027", ["T fixes the x-axis and rotates (y, z) by 30°: eigenvalues 1, e^(±iπ/6).",
                   "Three distinct eigenvalues over ℂ: diagonalisable, option C.",
                   "Screen: −1 and other real λ are not eigenvalues; T² is a 60° rotation, not I."], L="C")

a28, b28, c28 = 0.7, -1.3, 0.4
M28 = np.array([[a28, a28 * c28, 0], [1, c28, 0], [b28, b28 * c28, 1]])
v0, v1 = np.array([-c28, 1, 0]), np.array([0, 0, 1.0])
check("g20-q028", np.allclose(M28 @ v0, 0) and np.allclose(M28 @ v1, v1) and abs(v0 @ v1) < 1e-12)
add(G20 + "q028", ["Column 2 = c × column 1, so (−c, 1, 0) is in the null space: eigenvalue 0.",
                   "(0, 0, 1) is an eigenvector for eigenvalue 1; the two are orthogonal for every a, b, c — option C.",
                   "Screen: rank ≤ 2 (A); a + c = 0 gives a defective repeated 0 (B); b = 0, a + c = 1 gives M² = M (D)."], L="C")

add(G20 + "q029", ["Degree-4 minimal polynomial = characteristic polynomial (x − 1)²(x − 3)².",
                   "So 1 and 3 each have algebraic multiplicity 2: B is false.",
                   "The rest hold: trace 1 + 1 + 3 + 3 = 8; repeated roots in the minimal polynomial forbid diagonalisation."], L="B")

add(G20 + "q030", ["Partials: f = 0 on both axis-parallel lines through (1, 2), so f_x = f_y = 0.",
                   "Differentiable: |f|/√(h² + k²) = |k|√|h|/√(h² + k²) ≤ √|h| → 0.",
                   "So f is differentiable with zero derivative (A); every directional derivative is 0, not 1 (D)."], L="A")

add(G20 + "q031", ["f₃ is continuous (both pieces equal 1 at |x| = 1) and tends to 0 at ±∞.",
                   "Continuous with finite limits at ±∞ ⇒ uniformly continuous: option C.",
                   "Screen: e^(x²) has unbounded slope; 1/x blows up near 0; f₄ jumps at x = −1."], L="C")

I51 = 2 * F(math.factorial(1), math.factorial(4))  # ∫ x over the unit simplex = 1!/(1 + 3)!
add(G20 + "q051", ["Simplex volume 1/6; by symmetry ∫x = ∫y = ∫z = (centroid 1/4) × (1/6) = 1/24.",
                   f"I = 2/24 = {fr(I51)}.",
                   f"84I = {num(G20 + 'q051', 84 * I51)}."], L=None)

nL = 10 ** 6
lg10 = (nL * log(2) + log(1 + nL * math.sin(nL / 2) ** 2)) / (nL * (2 - math.cos(1 / nL)))
add(G21 + "q010", ["Factor: base = 2ⁿ(1 + n sin²(n/2)); exponent = 1/[n(2 − cos(1/n))] with 2 − cos(1/n) → 1.",
                   "(2ⁿ)^(1/n) → 2, and (1 + n sin²)^(1/n) is squeezed between 1 and (1 + n)^(1/n) → 1.",
                   f"Limit = {num(G21 + 'q010', exp(lg10))}."], L=None)

I11 = 4 * (log(1 + sqrt(2)) - PI / 4)
add(G21 + "q011", ["Polar: 0 ≤ θ ≤ π/4, 1 ≤ r ≤ sec θ, and the integrand × r = 1.",
                   "∫₀^(π/4)(sec θ − 1) dθ = ln(1 + √2) − π/4, so I = 4 ln(1 + √2) − π.",
                   f"e^(I + π) = (1 + √2)⁴ = 17 + 12√2 = {num(G21 + 'q011', exp(I11 + PI))}."], L=None)

A12c = np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0.0]])
M12 = 5 * A12c @ (np.eye(3) + A12c + A12c @ A12c)
add(G21 + "q012", ["A is a cyclic permutation, so I + A + A² = J (all ones), and AJ = J.",
                   "The matrix is 5J, rank 1.",
                   f"Nullity = 3 − 1 = {num(G21 + 'q012', 3 - np.linalg.matrix_rank(M12))}."], L=None)

v1_, v2_ = np.array([sqrt(3) / 2, 0.5]), np.array([-0.5, sqrt(3) / 2])
A13 = np.outer(v1_, v1_) - np.outer(v2_, v2_)
add(G21 + "q013", ["Orthonormal eigenvectors with λ = ±1: A is a reflection, A² = I, so A²⁰²¹ = A.",
                   "A = v₁v₁ᵀ − v₂v₂ᵀ = [[1/2, √3/2], [√3/2, −1/2]].",
                   f"Sum of entries = √3 = {num(G21 + 'q013', A13.sum())}."], L=None)

add(G21 + "q026", ["f(0) = 0, so study f(x)/x. Irrational x: x² sin x → 0.",
                   "x = p/q: |f(x)/x| = 1/(q²|p|) ≤ 1/q², and rationals near 0 need large q, so this → 0 too.",
                   "Differentiable at 0 with f′(0) = 0, option C."], L="C")

add(G21 + "q027", ["D: a finite limit makes far-out values within ε; on the remaining closed interval f is uniformly continuous.",
                   "Counterexamples: sin(x²) (A), sin x (B), x with x sin x (C).",
                   "Answer D."], L="D")


# ======================================================================================================
# Batch 3: maths 2021–2022; multivariate 2019–2022 and 2025
# ======================================================================================================
add(G21 + "q028", ["Integrating factor: g(x) = e^(2x)f(x) has g′ = e^(2x)(f′ + 2f) > 0.",
                   "So g is strictly increasing with g(0) = 0: g > 0 for x > 0, g < 0 for x < 0.",
                   "f has the sign of g, option A."], L="A")

add(G21 + "q029", ["Eigenvalues: λ⁴⁸(λ² − 1/4) = 0, and positive definite forces λ > 0, so every λ = 1/2.",
                   "Symmetric ⇒ diagonalisable, so A = Q(½I)Qᵀ = ½I.",
                   "Exactly one element, option B."], L="B")

Bs = np.array([[0, 1, -2], [-1, 0, 0.5], [2, -0.5, 0]])
I3 = np.eye(3)
A30 = np.linalg.solve(I3 + Bs, I3 - Bs)
check("g21-q030 skew B gives orthogonal A with det 1", np.allclose(A30.T @ A30, I3) and abs(np.linalg.det(A30) - 1) < 1e-9
      and np.allclose(np.linalg.solve(I3 + A30, I3 - A30), Bs))
add(G21 + "q030", ["Invert the Cayley map: I + B = 2(I + A)⁻¹, so A = (I + B)⁻¹(I − B).",
                   "B skew: Aᵀ = (I + B)(I − B)⁻¹, and these commute with A's factors, so AᵀA = I — option C; det A = det(I − B)/det(I + B) = 1, not −1 (D).",
                   "B orthogonal makes A skew-symmetric, singular in 3 × 3 (A fails) and possibly with complex eigenvalues (B fails). Checked on a random skew B."], L="C")

add(G21 + "q033", ["Σαₙ = 1 forces αₙ → 0 (A holds), but αₙ = 6/(π²n²) gives Σ√αₙ ∝ Σ1/n = ∞: B can fail.",
                   "Tail trick: pick N with P({N, N + 1, …}) < 0.001; singletons there give C, nested {N, …, N + i} give D.",
                   "NOT true: B."], L="B")

C35 = np.array([[2, 1, 1], [1, 2, 1], [1, 1, 2.0]])
V35 = C35 @ C35.T
check("g21-q035", np.trace(V35) == 18 and V35[0, 1] == V35[1, 2] == 5)
add(G21 + "q035", ["Cov(Y) = σ²CCᵀ with rows of C = (2, 1, 1), (1, 2, 1), (1, 1, 2).",
                   f"Diagonal 6σ² each, so trace = sum of eigenvalues = {int(np.trace(V35))}σ² (P).",
                   "Every covariance is 5σ², so every correlation is 5/6 (Q). Both, option C."], L="C")

yy = np.linspace(-1, 1, 2000001)
f45 = 8 * (1 - yy ** 2) - 2 * yy
add(G21 + "q045", ["On the circle x² = 1 − y²: f = 8 − 8y² − 2y, y ∈ [−1, 1].",
                   f"Max at y = −1/8: M = 8.125; ends: f(−1) = 2, f(1) = −2, so m = −2.",
                   f"M − m = 10.125 ≈ {num(G21 + 'q045', f45.max() - f45.min())}."], L=None)

add(G21 + "q046", ["Multilinearity: A + B = [a + b, 2u₁, 2u₂, 2u₃], det = 2³ × (6 + 2) = 64.",
                   "C = [u₂, u₃, u₁, a + b] is [a + b, u₁, u₂, u₃] (det 8) after a 4-cycle of columns: odd, so det C = −8.",
                   f"64 − (−8) = {num(G21 + 'q046', 64 + 8)}."], L=None)

M11 = np.diag([3.0, 0])
check("g22-q011", np.allclose((np.eye(2) + M11) @ (np.eye(2) - M11 / 4), np.eye(2)))
add(G22 + "q011", ["(I + M)(I − αM) = I gives αM² = (1 − α)M: every eigenvalue is 0 or (1 − α)/α.",
                   "Trace 3 with eigenvalues {0, 3}: (1 − α)/α = 3, so α = 1/4 (check with M = diag(3, 0)).",
                   "The other case M = 1.5I gives α = 2/5, not offered. Option D."], L="D")

add(G22 + "q014", ["Along y = x: f = x/2, unbounded.",
                   "∂f/∂x = 2xy³/(x² + y²)² = 2 cos θ sin³θ in polar form, bounded by 2 (and 0 at the origin).",
                   "So f is unbounded and ∂f/∂x bounded, option B."], L="B")

a21 = [3.0]
for _ in range(400):
    a21.append(8 / (7 / a21[-1] + a21[-1] ** 2 / 343))
check("g22-q021", all(b > a for a, b in zip(a21[:15], a21[1:16])) and all(b >= a for a, b in zip(a21, a21[1:])) and abs(a21[-1] - 7) < 1e-9)
add(G22 + "q021", ["Difference: 8/aₙ₊₁ − 8/aₙ = (aₙ³ − 343)/(343aₙ) < 0 when aₙ < 7, so aₙ₊₁ > aₙ: increasing.",
                   "Increasing and bounded by 7 from a₁ = 3, so it converges in [3, 7] (to 7: a fixed point solves a³ = 343).",
                   f"Both, option C (iterating: a₄₀₀ = {dec(a21[-1], 4)})."], L="C")

add(G22 + "q022", ["M² = 0 ⇒ column space ⊆ null space ⇒ rank ≤ nullity = 6.",
                   "n = rank + nullity ≤ 12, attained by six blocks [[0, 1], [0, 0]].",
                   f"Maximum n = {num(G22 + 'q022', 12)}."], L=None)

u23 = np.ones(4) / 2
v23 = np.array([1, -2, 1, 1.0])
add(G22 + "q023", ["S⊥ is spanned by (1, 1, 1, 1), so u = ±(1, 1, 1, 1)/2.",
                   "uᵀ(v − αu) = 0 gives α = uᵀv = ±(1 − 2 + 1 + 1)/2 = ±1/2.",
                   f"α² = {num(G22 + 'q023', (u23 @ v23) ** 2)}."], L=None)

Q36, _ = np.linalg.qr(np.array([[1, 2, 0], [0, 1, 1], [1, 0, 1.0]]))
u36, v36, w36 = Q36.T
M36 = -np.outer(u36, u36) + np.outer(v36, v36) + 2 * np.outer(w36, w36)
x36 = np.linalg.solve(M36, u36 + 2 * (v36 + w36))
y36 = np.linalg.solve(M36 @ M36, u36 - (v36 + 2 * w36))
nrm36 = float(np.sum((x36 + y36) ** 2))
check("g22-q036", abs(nrm36 - 1.25) < 1e-9)
add(G22 + "q036", ["Distinct eigenvalues ⇒ u, v, w orthonormal; divide each coefficient by λ (for x) or λ² (for y).",
                   "x = −u + 2v + w and y = u − v − w/2, so x + y = v + w/2.",
                   f"|x + y|² = 1 + 1/4 = {dec(nrm36, 4)}, option A."], L="A")

add(G22 + "q037", ["S₁: n/(n² + 4) decreases to 0 (n ≥ 2), so it converges; terms ~ 1/n, so not absolutely.",
                   "S₂: √(n² + 1) − n = 1/(√(n² + 1) + n) decreases to 0, ~ 1/(2n): again only conditional.",
                   "Both conditionally convergent, option C."], L="C")

al40 = 3 / sqrt(2)
left40 = integ(lambda y: y / al40, 0, 2)
total40 = integ(lambda y: np.sqrt(y), 0, 2)
check("g22-q040", abs(left40 - total40 / 2) < 1e-6)
add(G22 + "q040", ["Area of R: ∫₀² √y dy = 4√2/3.",
                   "For α ≥ √2, y/α ≤ √y on [0, 2], so the piece left of x = y/α has area ∫₀² y/α dy = 2/α.",
                   "2/α = 2√2/3 gives α = 3/√2, option A."], L="A")

add(G22 + "q047", ["Tool: Nx = λx with xᵀ(MN + NᵀM)x = 3xᵀx gives 2λ xᵀMx = 3xᵀx, and xᵀMx/xᵀx ∈ [1, 3], so λ ∈ [1/2, 3/2]; N = (3/2)M⁻¹ has eigenvalues 3/2, 3/4, 1/2."]
    + elim(G22 + "q047", [("B", "3/4 occurs for N = (3/2)M⁻¹"), ("A", "1/4 < 1/2"), ("D", "7/4 > 3/2")]), L="C")

U48, _ = np.linalg.qr(rng.normal(size=(3, 3)))
V48, _ = np.linalg.qr(rng.normal(size=(2, 2)))
S48 = np.array([[sqrt(3), 0], [0, 1], [0, 0]])
M48 = U48 @ S48 @ V48.T
pinv48 = np.linalg.solve(M48.T @ M48, M48.T)
check("g22-q048", np.linalg.matrix_rank(M48) == 2 and abs(np.trace(M48.T @ M48) - 4) < 1e-9 and abs(np.linalg.svd(pinv48)[1][0] - 1) < 1e-9)
add(G22 + "q048", ["Tool: singular values √3 and 1, so rank 2, nullity 0, trace(MᵀM) = 3 + 1; (MᵀM)⁻¹Mᵀ is the pseudo-inverse with singular values 1/√3 and 1."]
    + elim(G22 + "q048", [("A", "two non-zero singular values"), ("B", "3 + 1 = 4"), ("C", "max(1/√3, 1) = 1")]), L="D")

add(G22 + "q050", ["Tool: |f′| ≤ 1 makes sin²x and sin(sin x) Lipschitz; x sin x and sin(x sin x) jump by a fixed amount over steps → 0 near x = 2πk."]
    + elim(G22 + "q050", [("B", "at 2πk a step 1/k changes x sin x by ≈ 2π"), ("A", "(sin²x)′ = sin 2x is bounded"), ("C", "|cos(sin x) cos x| ≤ 1")]), L="B")

ss = np.linspace(-5, 5, 1000001)
d63 = 2 * ss ** 2 + 9
check("g22-q063 real x, y exist", np.all(ss ** 2 + 4 * ss + 16 >= 0))
add(G22 + "q063", ["Symmetric functions: s = x + y, q = xy; z = 1 − s = q + 5, so q = −4 − s.",
                   "Distance²: x² + y² + z² = s² − 2q + (1 − s)² = 2s² + 9; real x, y need s² + 4s + 16 ≥ 0, always true.",
                   f"Minimum 9 at s = 0, distance {num(G22 + 'q063', sqrt(d63.min()))}."], L=None)

add("gate25-q23", ["Regression: E(Y | X = x) = 4 + (50ρ/25)(x − 3).",
                   "At x = 5: 4 + 4ρ = 4.32.",
                   f"ρ = {dec(F(32, 100) / 4)}, option A."], L="A")

a45 = np.array([1, 2.0])
Xw = rng.normal(size=(200000, 5, 2))
Zw = (Xw @ a45) ** 2
check("gate25-q45 Var(aᵀWa) ≈ 250 by simulation", abs(Zw.sum(1).var() - 250) < 6)
add("gate25-q45", ["Quadratic form: Z = W₁₁ + 4W₁₂ + 4W₂₂ = aᵀWa with a = (1, 2), W ~ W₂(5, I).",
                   "aᵀWa ~ (aᵀa)χ²₅ = 5χ²₅.",
                   "Var(Z) = 25 × 2 × 5 = 250, option C."], L="C")

S53 = np.diag([4, 9, 4.0])
al53, be53 = np.array([2, 0, -1.0]), np.array([1, 1, 1.0])
check("gate25-q53", al53 @ S53 @ al53 == 20 and np.trace(S53) == 17 and al53 @ S53 @ be53 == 4)
add("gate25-q53", ["Tool: collapse each trace: trace(XXᵀααᵀ) = (αᵀX)², trace(Xαᵀ) = αᵀX, trace(XXᵀ) = XᵀX; then αᵀΣα = 16 + 4 = 20, tr Σ = 17, αᵀΣβ = 8 − 4 = 4."]
    + elim("gate25-q53", [("B", "Var(αᵀX) = αᵀΣα = 20"), ("A", "E(αᵀX)² = Var = 20 (mean 0)"), ("C", "E(XᵀX) = 4 + 9 + 4")]), L="A")

r12, r13, r23 = 0.4, 0.0, 0.6
pc64 = (r12 - r13 * r23) / sqrt((1 - r13 ** 2) * (1 - r23 ** 2))
add("gate25-q64", ["Unit variances, so the covariances are correlations: ρ₁₂ = 0.4, ρ₁₃ = 0, ρ₂₃ = 0.6.",
                   "ρ₁₂.₃ = (ρ₁₂ − ρ₁₃ρ₂₃)/√[(1 − ρ₁₃²)(1 − ρ₂₃²)] = 0.4/0.8.",
                   f"= {num('gate25-q64', pc64)}."], L=None)

add("gate25-q65", ["ρ = 14/(4 × 5) = 0.7.",
                   "Orthant probability: P(X > μ_X, Y > μ_Y) = 1/4 + arcsin(ρ)/(2π) (Sheppard).",
                   f"So 2π(P − 1/4) = arcsin 0.7 = {num('gate25-q65', math.asin(0.7))}."], L=None)

S13 = np.array([[4, 0, 0], [0, 3, -3], [0, -3, 4.0]])
cv = lambda a, b: np.array(a) @ S13 @ np.array(b)
check("g19-q013", cv([0, 1, 0], [0, 0, 1]) != 0 and cv([1, 0, 1], [0, 1, 0]) != 0 and cv([1, 0, 0], [0, 1, 0]) == 0
      and cv([1, 0, 0], [0, 0, 1]) == 0 and cv([0, .5, .5], [1, 0, 0]) == 0)
add(G19 + "q013", ["Normal: independent ⇔ zero covariance.",
                   "Cov(X₂, X₃) = −3 and Cov(X₁ + X₃, X₂) = 0 + (−3): (i), (ii) false.",
                   "X₁ is uncorrelated with X₂ and X₃, so (iii) and (iv) hold: option D."], L="D")

add(G19 + "q019", ["X₁ + X₂ ~ N(0, 2 + 2ρ), non-degenerate since |ρ| < 1.",
                   "A centred normal is positive with probability 1/2.",
                   f"Answer {num(G19 + 'q019', 0.5)}."], L=None)

m1, m2 = np.array([2, 3.0]), np.array([1, 1.0])
w30 = m1 - m2
cut = w30 @ (m1 + m2) / 2
sc = {k: w30 @ z for k, z in (("z1", np.array([2.5, 2])), ("z2", np.array([2, 1.5])))}
check("g19-q030", sc["z1"] > cut > sc["z2"])
add(G19 + "q030", [f"Direction Σ⁻¹(μ₁ − μ₂) = (1, 2); cut-off at the midpoint (1.5, 2): {dec(cut)}.",
                   f"Scores: z₁ → {dec(sc['z1'])} > {dec(cut)} (P₁); z₂ → {dec(sc['z2'])} < {dec(cut)} (P₂).",
                   "Option A."], L="A")

D39 = {(1, 2): 1, (1, 3): 11, (1, 4): 5, (2, 3): 2, (2, 4): 3, (3, 4): 4}
cl = [{1}, {2}, {3}, {4}]
for _ in range(2):
    pairs = [(min(D39[tuple(sorted((a, b)))] for a in A for b in B), i, j) for i, A in enumerate(cl) for j, B in enumerate(cl) if i < j]
    _, i, j = min(pairs)
    cl = [c for k, c in enumerate(cl) if k not in (i, j)] + [cl[i] | cl[j]]
check("g19-q039", sorted(map(sorted, cl)) == [[1, 2, 3], [4]])
add(G19 + "q039", ["Merge 1: smallest distance d(1, 2) = 1.",
                   "Single linkage: d({1,2}, 3) = min(11, 2) = 2, d({1,2}, 4) = min(5, 3) = 3, d(3, 4) = 4; merge 2 adds 3.",
                   "Clusters {1, 2, 3} and {4}, option B."], L="B")

X40 = np.array([[1, 2], [4, 4], [4, 3.0]])
mu40 = X40.mean(0)
S40 = (X40 - mu40).T @ (X40 - mu40) / 3
check("g19-q040", np.allclose(mu40, [3, 3]) and np.allclose(S40, [[2, 1], [1, 2 / 3]]))
add(G19 + "q040", ["Mean (3, 3); deviations (−2, −1), (1, 1), (1, 0).",
                   "MLE divides by n = 3: variances 6/3 = 2 and 2/3, covariance 3/3 = 1.",
                   "Option A. Trap: dividing by n − 1 gives the unbiased S instead."], L="A")

add(G20 + "q013", ["Hotelling: under mean 0, (n − p)T²/[p(n − 1)] ~ F(p, n − p).",
                   "Rearrange: T² ~ [p(n − 1)/(n − p)]F(p, n − p), option C.",
                   "Trap: χ²_p needs Σ known."], L="C")

S17 = np.array([[1, .7, .6, .4], [.7, 1, .5, .8], [.6, .5, 1, .7], [.4, .8, .7, 1]])
check("g20-q017 positive definite", np.all(np.linalg.eigvalsh(S17) > 0) and abs(S17.sum() - 11.4) < 1e-12)
add(G20 + "q017", ["Σ is positive definite (all eigenvalues > 0), so the sum is N(0, 1ᵀΣ1) with 1ᵀΣ1 = 11.4 > 0.",
                   "A non-degenerate centred normal is positive half the time.",
                   f"Answer {num(G20 + 'q017', 0.5)}."], L=None)

S22 = 0.5 * np.eye(4) + 0.5 * np.ones((4, 4))
ev22 = np.sort(np.linalg.eigvalsh(S22))[::-1]
add(G20 + "q022", ["Equicorrelated: eigenvalues 1 + 3(0.5) = 2.5 and 1 − 0.5 = 0.5 (three times).",
                   "Total variance = trace = 4.",
                   f"First two: (2.5 + 0.5)/4 = {num(G20 + 'q022', (ev22[0] + ev22[1]) / 4)}."], L=None)

S33 = np.array([[1, .5], [.5, 1]])
w33 = np.linalg.solve(S33, np.array([1, 1.0]))
s1_, s2_ = w33 @ np.array([.75, .75]), w33 @ np.array([.25, .25])
cut33 = w33 @ np.array([.5, .5])
check("g20-q033", s1_ > cut33 > s2_)
add(G20 + "q033", ["Direction Σ⁻¹(μ₂ − μ₁) ∝ (1, 1); midpoint (0.5, 0.5): assign to P₂ when x₁ + x₂ > 1.",
                   "Z₁: sum 1.5 > 1 → P₂; Z₂: sum 0.5 < 1 → P₁.",
                   "Option B."], L="B")

rho35 = 0.3
z35 = rng.multivariate_normal([0, 0], [[1, rho35], [rho35, 1]], 2000000)
emax = float(np.maximum(z35[:, 0], z35[:, 1]).mean())
check("g20-q035", abs(emax - sqrt((1 - rho35) / PI)) < 3e-3)
add(G20 + "q035", ["Identity: max(X, Y) = (X + Y + |X − Y|)/2, and E(X + Y) = 0.",
                   "X − Y ~ N(0, 2(1 − ρ)), so E|X − Y| = √(2(1 − ρ)) √(2/π).",
                   f"E max = √((1 − ρ)/π), option B (simulated at ρ = 0.3: {dec(emax, 3)} against {dec(sqrt((1 - rho35) / PI), 3)})."], L="B")

add(G20 + "q037", ["Standardise: Zᵢ = Σ^(−1/2)Xᵢ ~ N₄(0, I₄), independent, i = 1, 2, 3.",
                   "Σ^(−1/2)XᵗXΣ^(−1/2) = ΣZᵢZᵢᵗ ~ W₄(3, I₄) (order 4, 3 df; singular), option A.",
                   "Screen: trace(XΣ⁻¹Xᵗ) = Σ|Zᵢ|² ~ χ²₁₂, not χ²₄; XᵗX is 4 × 4, not W₃."], L="A")

S38 = np.array([[1, .5, 0], [.5, 1, 0], [0, 0, 5.0]])
pairs38 = {"A": ([1, -1, 1], [1, 0, 0]), "B": ([1, 1, 0], [-1, 0, 1]), "C": ([1, -1, 1], [1, 1, 0]), "D": ([1, -2, 0], [2, 1, 0])}
cov38 = {k: np.array(a) @ S38 @ np.array(b) for k, (a, b) in pairs38.items()}
check("g20-q038", [k for k, v in cov38.items() if abs(v) < 1e-12] == ["C"])
add(G20 + "q038", ["Normal: aᵗX ⫫ bᵗX ⇔ aᵗΣb = 0.",
                   f"Covariances: A {dec(cov38['A'])}, B {dec(cov38['B'])}, C {dec(cov38['C'])}, D {dec(cov38['D'])}.",
                   "Only C is zero: Σa = (0.5, −0.5, 5) is orthogonal to (1, 1, 0)."], L="C")

r = F(1, 3)
pc48 = (r - r * r) / (1 - r * r)
add(G20 + "q048", ["ρ₂₃.₁ = (r₂₃ − r₂₁r₃₁)/√[(1 − r₂₁²)(1 − r₃₁²)] with every r = 1/3.",
                   "= (1/3 − 1/9)/(8/9) = (2/9)/(8/9).",
                   f"= {fr(pc48)} = {num(G20 + 'q048', pc48)}."], L=None)

add(G21 + "q009", ["Standardise: Σ₁^(−½)Xᵢ and Σ₂^(−½)Yⱼ are all independent N₄(0, I₄).",
                   "Z is the sum of 3 + 4 = 7 outer products of these 4-vectors.",
                   "Z ~ W₄(7, I₄), option A. Trap: the order is the vector length 4, the df is the count 7."], L="A")

s23 = np.array([0.5, -0.5])
V23 = np.array([[7, 1.5], [1.5, 2.0]])
R23 = sqrt(s23 @ np.linalg.solve(V23, s23) / 10)
add(G21 + "q023", ["R² = sᵀV⁻¹s/Var(Y), with s = Cov(X, Y) = (0.5, −0.5), V = Cov(X), Var(Y) = 10.",
                   "det V = 11.75; sᵀV⁻¹s = 0.25(2 + 7 + 3)/11.75 = 3/11.75.",
                   f"R² ≈ {dec(R23 ** 2, 5)}, R = {num(G21 + 'q023', R23)}."], L=None)

X24 = np.array([[1, 2], [4, -2], [-5, 0.0]])
check("g21-q024 mean 0, S non-singular", np.allclose(X24.mean(0), 0) and abs(np.linalg.det(np.cov(X24.T))) > 1e-9)
add(G21 + "q024", ["Sample mean (0, 0), and S is non-singular.",
                   "LRT ⇔ Hotelling T² = n x̄ᵀS⁻¹x̄ = 0, the smallest possible value.",
                   f"p-value P(T² ≥ 0) = {num(G21 + 'q024', 1)}."], L=None)

add(G21 + "q042", ["U = X₁ + X₂ − 1 and V = X₃ + X₄ − 1: independent, each N(0, 1 + 2 + 0.4 = 3.4).",
                   "D: the ratio is (U + V)/(U − V); U + V and U − V are independent with equal variance, so it is standard Cauchy: E|·| = ∞.",
                   "Screen: A uses X₁ + X₂ (mean 1, not centred); B's terms are correlated (0.4); C's E|U|^½ E|V|^(−½) is finite."], L="D")

Q44 = np.array([[25 / 16, -1.5], [-1.5, 4.0]])
C44 = np.linalg.inv(Q44)
check("g21-q044 det Q = 4 matches 1/π", abs(np.linalg.det(Q44) - 4) < 1e-12)
add(G21 + "q044", ["Exponent = −½zᵀQz with Q = [[25/16, −3/2], [−3/2, 4]]; det Q = 4 matches the constant 1/π = √det Q/(2π).",
                   "Cov = Q⁻¹: off-diagonal (3/2)/4 = 3/8; means 0.",
                   f"8E(XY) = 8 × 3/8 = {num(G21 + 'q044', 8 * C44[0, 1])}."], L=None)

add(G22 + "q017", ["(n − 1)S ~ W_p(n − 1, Σ): (I) holds with 19 df.",
                   "(X₃ − μ)ᵀΣ⁻¹(X₃ − μ) ~ χ²₆ needs the true Σ; S is random and built from X₃ itself.",
                   "Only (I), option A."], L="A")

X38 = np.array([[3, 6], [4, 4], [5, 7], [4, 7.0]])
mu38 = X38.mean(0)
S38m = (X38 - mu38).T @ (X38 - mu38) / 4
out38 = S38m @ mu38
check("g22-q038", np.allclose(out38, [3.5, 10]))
add(G22 + "q038", ["μ̂ = (4, 6).",
                   "Σ̂ divides the SSCP by n = 4: rows (0.5, 0.25), (0.25, 1.5).",
                   f"Σ̂μ̂ = (2 + 1.5, 1 + 9) = ({dec(out38[0])}, {dec(out38[1])}), option A."], L="A")


# ======================================================================================================
# Batch 4: multivariate 2022 (end); nonparametric; probability 2019–2021 and 2025
# ======================================================================================================
a39 = F(1)
pc39 = (a39 - F(-1) * 1 / 4) / (2 - F(1, 4))
check("g22-q039", pc39 == F(5, 7))
add(G22 + "q039", ["Condition on X₁: Cov(X₂, X₃ | X₁) = a − (−1)(1)/4 = a + 1/4; each conditional variance = 2 − 1/4 = 7/4.",
                   "Partial correlation = (a + 1/4)/(7/4) = 5/7.",
                   "So a + 1/4 = 5/4, a = 1: option A."], L="A")

add("gate25-q22", ["nFₙ(x) ~ Bin(n, F(x)): Fₙ(x) is a mean of i.i.d. indicators with mean F(x).",
                   "Strong law: Fₙ(x) → F(x) almost surely, option C.",
                   "Screen: the CLT scale is √n and the limit is N(0, F(1 − F)), not 0 (A, B); n Var(Fₙ) = F(1 − F) for every n (D)."], L="C")

add("gate25-q34", ["Ranks: x → 1, 2, 3 and y → 1, 2, 3 (the pairs rise together).",
                   "Every d = 0, so ρ = 1 − 6Σd²/[n(n² − 1)] = 1.",
                   f"Answer {num('gate25-q34', 1)}. Shortcut: monotone agreement gives ρ = 1 without arithmetic."], L=None)

pxy = F(2, 3)
er = 2 * (1 + pxy + F(1, 2))
check("gate25-q44", er == F(13, 3))
add("gate25-q44", ["Rank as a count: R₁ = 1 + 1{X < Y₁} + 1{Y₂ < Y₁}.",
                   "P(X < Y₁) = 2/(2 + 1) = 2/3 (exponential race), P(Y₂ < Y₁) = 1/2.",
                   f"E(R₁) = 13/6; by symmetry E(R₁ + R₂) = {fr(er)}, option A."], L="A")

cnt49 = sum(1 for k in range(5) for c in itertools.combinations(range(1, 5), k) if sum(c) <= 5)
add(G20 + "q049", ["Null: each of the 2⁴ = 16 subsets of ranks {1, 2, 3, 4} is equally likely to be the positive set.",
                   f"Subsets with sum ≤ 5: {cnt49} (sums 0, 1, 2, 3, 3, 4, 4, 5, 5).",
                   f"32 × {cnt49}/16 = {num(G20 + 'q049', 32 * F(cnt49, 16))}."], L=None)

sz55 = F(1 + 5 + 10, 32)
add(G20 + "q055", ["Under θ = 0 each Yᵢ ~ Bernoulli(1/2), so ΣYᵢ ~ Bin(5, 1/2).",
                   "Size = P(ΣYᵢ ≤ 2) = (1 + 5 + 10)/32.",
                   f"= {num(G20 + 'q055', sz55)}."], L=None)

rho7 = 0.35
phi_rr = 0.25 + math.asin(rho7) / (2 * PI)
check("g21-q007 4Φ − 1 = (2/π) arcsin ρ", abs(4 * phi_rr - 1 - 2 * math.asin(rho7) / PI) < 1e-12)
add(G21 + "q007", ["τ = 2P(concordant) − 1, and for normal pairs (X − X′, Y − Y′) is again bivariate normal with correlation ρ.",
                   "P(concordant) = P(both differences > 0) + P(both < 0) = 2Φ_ρ(0, 0).",
                   "So τ = 4Φ_ρ(0, 0) − 1 = (2/π) arcsin ρ, option A."], L="A")

cnt54 = sum(1 for k in range(11) for c in itertools.combinations(range(1, 11), k) if sum(c) <= 5)
eta54 = 1 - F(cnt54, 1024)
add(G21 + "q054", ["Symmetry: T⁺ ranges 0–55 and is symmetric about 27.5, so P(T⁺ ≥ 50) = P(T⁺ ≤ 5).",
                   f"Rank subsets of {{1, …, 10}} with sum ≤ 5: {cnt54}, out of 2¹⁰ = 1024.",
                   f"η = 1 − {cnt54}/1024 = {fr(eta54)}; 32η = {num(G21 + 'q054', 32 * eta54)}."], L=None)

add(G22 + "q015", ["(I): for continuous F, F(Xᵢ) ~ U(0, 1), so Dₙ has the same law for every continuous F (distribution-free).",
                   "(II): Glivenko–Cantelli gives Dₙ → 0 almost surely.",
                   "Both, option C."], L="C")

F2 = F(4, 16)
v35 = F2 * (1 - F2) / 8
add(G22 + "q035", ["8F₈(2) ~ Bin(8, F(2)) with F(x) = x²/16, so F(2) = 1/4.",
                   f"Var(F₈(2)) = (1/4)(3/4)/8 = {fr(v35)}.",
                   f"128α = {num(G22 + 'q035', 128 * v35)}."], L=None)

p1 = [18, 20, 16, 20, 17, 18, 14]
p2 = [17, 18, 14, 20, 14, 13, 16]
U1 = sum(F(1) if a < b else F(1, 2) if a == b else 0 for b in p2 for a in p1)
add(G22 + "q051", ["Count, for each Population 2 value, the Population 1 values below it (ties count 1/2).",
                   f"Counts 2.5, 4, 0.5, 6, 0.5, 0, 1.5: total {dec(U1)}; the other count is 49 − {dec(U1)} = {dec(49 - U1)}.",
                   f"Two-sided test uses the smaller: U = {num(G22 + 'q051', min(U1, 49 - U1))}."], L=None)

add("gate25-q14", ["MGF at t = ln 3: E(e^(tX)) = exp(λ(eᵗ − 1)) for Poisson(λ).",
                   "λ = ln 2, eᵗ = 3: exp(2 ln 2) = 2².",
                   "= 4, option D."], L="D")

add("gate25-q15", ["Given X₃ = 40, the other 60 trials split between categories 1 and 2 in the ratio 3 : 1.",
                   "X₂ | X₃ = 40 ~ Bin(60, 1/4).",
                   "Mean 15, option B."], L="B")

add("gate25-q16", ["Probability integral transform: Yₙ = F(Xₙ) for the Cauchy CDF, so Yₙ ~ U(0, 1), mean 1/2.",
                   "WLLN: (1/n)ΣYᵢ → 1/2, option A.",
                   "Trap: (1/n)ΣXᵢ is again standard Cauchy for every n, so it converges to no constant (C, D)."], L="A")

add("gate25-q28", ["A jump of F is a point mass: P(X = 3) = F(3) − F(3⁻) = 3/4 − 1/4 = 1/2.",
                   f"16 × 1/2 = {num('gate25-q28', 8)}."], L=None)

ex2 = 2 * F(1, 3) * F(2, 3) + F(2, 3) ** 2
add("gate25-q29", ["E(X²) = Var + mean² = 2(1/3)(2/3) + (2/3)².",
                   f"= 4/9 + 4/9 = {fr(ex2)}.",
                   f"18 × 8/9 = {num('gate25-q29', 18 * ex2)}."], L=None)

add("gate25-q30", ["W = XᵀX ~ χ²₁₀ and Y = ½ ln W, so e^(2Y) = W.",
                   f"M_Y(2) = E(W) = {num('gate25-q30', 10)}."], L=None)

add("gate25-q39", ["Median: F(m) = 1/2 at m = 1/√2: α(1 + 2 · 1/2) = 2α.",
                   "2α = 1/2 gives α = 1/4, option C.",
                   "Check: F jumps by 1/4 at 0, reaches 3/4 just below 1, jumps to 1 at 1 — a valid CDF."], L="C")

add("gate25-q40", ["Lognormal moments: E(Xᵏ) = e^(kμ + k²σ²/2).",
                   "E(X²)/(E X)² = e^(2μ + 2σ²)/e^(2μ + σ²) = e^(σ²), so ln of the ratio = σ² = 4.",
                   "Var(ln X) = σ² = 4, option B."], L="B")

add("gate25-q41", ["Factor the pmf: [e^(−λ)λⁿ/n!] × [C(n, m)(1/2)ⁿ]: Y ~ Poisson(λ), X | Y = n ~ Bin(n, 1/2).",
                   "So X | Y = 3 ~ Bin(3, 1/2), option C.",
                   "Thinning: X ~ Poisson(λ/2) and Y − X ⫫ X, so E(Y | X = 2) = 2 + λ/2 (D fails); Y is Poisson(λ), not 2λ (B)."], L="C")

Cy = np.array([[1, -1, 0], [1, 1, -2], [1, 1, 1.0]])
Vy = Cy @ Cy.T
check("gate25-q49 Y's uncorrelated", np.allclose(Vy, np.diag([2, 6, 3])))
add("gate25-q49", ["Tool: Cov(Y) = diag(2, 6, 3), so Y₁/√2, Y₂/√6, Y₃/√3 are independent N(0, 1); rewrite each ratio in these units."]
    + elim("gate25-q49", [("B", "ΣYᵢ² weights the squares by 2, 6, 3, not 1"), ("A", "jointly normal and uncorrelated"),
                          ("C", "(Y₃/√3)/√[(Y₁²/2 + Y₂²/6)/2] = 2Y₃/√(3Y₁² + Y₂²)")]), L="C")

add("gate25-q50", ["Tool: continuous maps keep a.s. limits; independence + a.s. convergence ⇒ ΣP(|Xₙ| ≥ ε) < ∞ (second Borel–Cantelli); moments need uniform integrability."]
    + elim("gate25-q50", [("B", "a.s. ⇒ in probability, and x⁷ is continuous"), ("C", "otherwise |Xₙ| ≥ ε infinitely often"), ("D", "x² + x + 5 is continuous")]), L="A")

pX = [F(4, 9), F(4, 9), F(1, 9)]
pS = lambda k: exp(-3) * 3 ** k / math.factorial(k)
pr58 = float(pX[1]) * pS(0) + float(pX[2]) * (pS(0) + pS(1))
add("gate25-q58", ["Read the MGFs: X ~ Bin(2, 1/3), Y ~ Poisson(1), Z ~ Poisson(2), so S = Y + Z ~ Poisson(3).",
                   "X > S: (X = 1, S = 0) or (X = 2, S ≤ 1): (4/9)e⁻³ + (1/9)(1 + 3)e⁻³ = (8/9)e⁻³.",
                   f"10 × {dec(pr58, 5)} = {num('gate25-q58', 10 * pr58)}."], L=None)

g59 = lambda l: (2 + l) / 2 * exp(-l)
check("gate25-q59 unique root", abs(g59(2) - 2 * exp(-2)) < 1e-12 and g59(1.9) > g59(2) > g59(2.1))
add("gate25-q59", ["Total probability: P(T > 1) = ½e^(−λ) + ½(1 + λ)e^(−λ) = [(2 + λ)/2]e^(−λ).",
                   "λ = 2 gives 2e⁻²; the left side decreases in λ, so it is the only root.",
                   f"λ = {num('gate25-q59', 2)}."], L=None)

add("gate25-q60", ["Write Xₙ = (2Bₙ − 1)/2ⁿ with fair bits Bₙ: ΣXₙ = 2V − 1, V = ΣBₙ/2ⁿ ~ U(0, 1).",
                   "So U ~ U(−1, 1) and P(U ≤ 2/3) = (2/3 + 1)/2 = 5/6.",
                   f"6 × 5/6 = {num('gate25-q60', 5)}."], L=None)

P = lambda s: F(len(s), 4)
A1, A2, A3, A4 = {1, 2}, {2, 3}, {3, 4}, {1, 2, 3}
ind = lambda a, b: P(a & b) == P(a) * P(b)
check("g19-q003", ind(A1, A2) and not ind(A3, A4) and not ind(A1, A4) and not ind(A2, A4))
add(G19 + "q003", ["Product test: P(A ∩ B) = P(A)P(B)?",
                   "A₁, A₄: P({1, 2}) = 1/2 against (1/2)(3/4) = 3/8 — not independent, option C.",
                   "Others: A₁, A₂ give 1/4 = 1/4 (independent, so A fails); A₃, A₄ give 1/4 ≠ 3/8; A₂, A₄ give 1/2 ≠ 3/8."], L="C")

add(G19 + "q004", ["Independence: the second roll still has mean 3.5.",
                   "E(sum | first = 1) = 1 + 3.5 = 4.5, option B."], L="B")

add(G19 + "q016", ["X_k ~ Exp(mean k), so E(kX_k) = k².",
                   f"Σk² for k = 1…10 = 10·11·21/6 = {num(G19 + 'q016', sum(k * k for k in range(1, 11)))}."], L=None)

add(G19 + "q017", ["Region 0 < x < y < 1 is a triangle of area 1/2.",
                   f"c × 1/2 = 1, so c = {num(G19 + 'q017', 2)}."], L=None)

add(G19 + "q018", ["X̄ ~ N(4, 1/n), so P(X̄ > 4.0006) = P(Z > 0.0006√n).",
                   f"0.0006√n → ∞, so the limit is {num(G19 + 'q018', 0)}. (The WLLN in one line.)"], L=None)

add(G19 + "q027", ["Xₖ ∈ {0, 1}, so Xₖᵏ = Xₖ.",
                   "The average is the plain sample mean: → p almost surely (SLLN), option A."], L="A")

add(G19 + "q028", ["Additivity: for m > n, X =d W + V with W ~ χ²ₙ, V ~ χ²ₘ₋ₙ ≥ 0 independent.",
                   "So X is stochastically larger: P(X > a) ≥ P(Y > a) for all a, option B.",
                   "Trap: A reverses the inequality."], L="B")

th33 = 2.5
check("g19-q033", abs(th33 / (th33 + th33 ** 2) - 1 / (1 + th33)) < 1e-12)
add(G19 + "q033", ["LLN: ΣXᵢ/n → θ and ΣXᵢ²/n → θ + θ².",
                   "Ratio → θ/(θ + θ²) = 1/(1 + θ), option A."], L="A")

add(G19 + "q036", ["Marginal of X: ∫ₓ^∞ e^(−y) dy = e^(−x).",
                   "Given X = x: e^(−(y − x)) on y > x, so Y − x ~ Exp(1).",
                   "E(Y | X) = X + 1, option A."], L="A")

add(G19 + "q043", ["X + 1 ~ U(0, 2), so P(Y ≤ y) = P(X + 1 ≤ √y) = √y/2 on (0, 4).",
                   "Differentiate: f(y) = 1/(4√y), option B.",
                   "Check: ∫₀⁴ 1/(4√y) dy = 1."], L="B")

add(G19 + "q045", ["Given X = 3, the other 4 trials go to Y with probability 0.2/(0.2 + 0.2) = 1/2.",
                   f"Y | X = 3 ~ Bin(4, 1/2), mean {num(G19 + 'q045', 2)}."], L=None)

add(G19 + "q049", ["Real part: E[1 − cos 2πX] = 1 − Re φ(2π) = 0, with a non-negative integrand.",
                   f"So cos 2πX = 1 a.s., i.e. X ∈ ℤ a.s.: probability {num(G19 + 'q049', 1)}."], L=None)

add(G19 + "q054", ["Symmetry: the ten ratios Xᵢ²/ΣXⱼ² are identically distributed and sum to 1.",
                   f"Each has mean 1/10 = {num(G19 + 'q054', 0.1)}. The variance 2 is irrelevant."], L=None)

add(G20 + "q005", ["The coefficient of e^(kt) is P(X = k): masses 1/6, 1/3, 1/3, 1/6 at 0, 1, 2, 3.",
                   "P(X ≤ 2) = 1/6 + 1/3 + 1/3 = 5/6, option D."], L="D")

add(G20 + "q007", ["Laplace(2, 3): |X − 2| ~ Exp(mean 3), so (2/3)|Xᵢ − 2| ~ Exp(mean 2) = χ²₂.",
                   "Sum of 20 independent χ²₂ is χ²₄₀, option D."], L="D")

add(G20 + "q016", ["sin t cos t/t = sin 2t/(2t), the characteristic function of U(−2, 2).",
                   f"P(|X| ≤ 3/2) = 3/4 = {num(G20 + 'q016', 0.75)}."], L=None)

pe, pf, pg = F(1, 2), F(1, 3), F(1, 4)
p19 = sum((pe if a else 1 - pe) * (pf if b else 1 - pf) * (pg if c else 1 - pg)
          for a in (0, 1) for b in (0, 1) for c in (0, 1) if a + b + c >= 2)
add(G20 + "q019", ["Exactly two: EF only 3/24, EG only 2/24, FG only 1/24; all three 1/24.",
                   f"p = {fr(p19)}.",
                   f"12p = {num(G20 + 'q019', 12 * p19)}."], L=None)

add(G20 + "q020", ["Merge cells: Y + Z ~ Bin(10, 0.3 + 0.4).",
                   f"Var = 10 × 0.7 × 0.3 = {num(G20 + 'q020', 10 * 0.7 * 0.3)}. Shortcut: no covariance needed."], L=None)

add(G20 + "q032", ["∫₀^(2π) sin = 0, so every pair (and each variable) is uniform: pairwise independent, option B.",
                   "The joint density is not the product of marginals, so not mutually independent (A, C).",
                   "Var(X₁ + X₂) = 2 × (2π)²/12 = 2π²/3, not π² (D)."], L="B")

add(G20 + "q043", ["Joint: y e^(−yx) × y e^(−y) = y²e^(−y(1 + x)).",
                   "At x = 1: Y | X = 1 ∝ y²e^(−2y), Gamma(shape 3, rate 2).",
                   f"Mean 3/2 = {num(G20 + 'q043', 1.5)}."], L=None)

p44 = Phi(-0.5)
add(G20 + "q044", ["MGF e^(2s²)·e^t: X ~ N(0, 4), Y ≡ 1 (and independent).",
                   "X + 2Y ~ N(2, 4), so p = Φ((1 − 2)/2) = Φ(−0.5) = 0.3085.",
                   f"2p + 1 = {num(G20 + 'q044', 2 * p44 + 1)}."], L=None)

vy46 = F(2, 4) + F(2, 4)
add(G20 + "q046", ["Sum over y: P(X = x) = 2ˣ(1/4)ˣ = (1/2)ˣ, geometric with mean 2, variance 2; Y | X ~ Bin(X, 1/2).",
                   "Var(Y) = E[X/4] + Var(X/2) = 1/2 + 1/2.",
                   f"= {num(G20 + 'q046', vy46)}."], L=None)

add(G20 + "q052", ["F factorises: (1 − e^(−x)) × G(y), so X ~ Exp(1) independent of Y, with P(Y = 0) = 1/4, P(Y = 1) = 3/4.",
                   "Var(X) = 1, Var(Y) = (1/4)(3/4) = 3/16.",
                   f"16 + 32 × 3/16 = {num(G20 + 'q052', 16 + 32 * F(3, 16))}."], L=None)

add(G20 + "q053", ["Yₙ → 1, and √n(Yₙ − 1) → N(0, Var X² = 3 − 1 = 2).",
                   "Slutsky: Yₙ + √n(Yₙ − 1)/√3 → 1 + Z with Z ~ N(0, 2/3); P(1 + Z ≤ 2) = Φ(1/√(2/3)) = Φ(√1.5).",
                   f"c² = {num(G20 + 'q053', 1.5)}."], L=None)

v54 = integ(lambda x: 1.5 * x ** 4, -1, 1)
add(G20 + "q054", ["The density is 3! × ∏(3xᵢ²/2) on the ordered region: order statistics of three i.i.d. draws from 3x²/2 on [−1, 1].",
                   f"Sum of order statistics = sum of the draws; each has mean 0, variance ∫(3/2)x⁴ = {dec(v54, 4)}.",
                   f"Var = 3 × 3/5 = {num(G20 + 'q054', 3 * v54)}."], L=None)

add(G21 + "q001", ["Jensen: 1/(x + 1) is strictly convex and X is not constant, so E[1/(X + 1)] > 1/(9 + 1) = 0.1.",
                   "Markov: P(X ≥ 10) ≤ E(X)/10 = 0.9.",
                   "Option A."], L="A")

U2 = rng.normal(size=1000000)
V2 = rng.normal(size=1000000)
var2 = float(np.var(U2 * (U2 + V2)))
check("g21-q002", abs(var2 - 3) < 0.05)
add(G21 + "q002", ["Independent increments: W(1) = U, W(2) = U + V with U, V i.i.d. N(0, 1).",
                   "W(1)W(2) = U² + UV: Var(U²) = 2, Var(UV) = 1, Cov(U², UV) = E(U³)E(V) = 0.",
                   f"Variance 3, option C (simulated: {dec(var2, 2)})."], L="C")

pa14 = (F(1, 2) - F(1, 4)) / F(3, 4)
add(G21 + "q014", ["Disjoint split: A ∪ Bᶜ = Bᶜ ∪ (A ∩ B), so 1/2 = 1/4 + P(A)(3/4).",
                   f"P(A) = {fr(pa14)} = {num(G21 + 'q014', pa14)}."], L=None)

out15 = [(x, y) for x in range(1, 7) for y in range(1, 7) if (x - y) ** 2 == 1]
e15 = F(sum(x + y for x, y in out15), len(out15))
add(G21 + "q015", [f"|X − Y| = 1: {len(out15)} equally likely outcomes, sums 3, 5, 7, 9, 11 (twice each).",
                   f"Average = {num(G21 + 'q015', e15)}. Shortcut: the sums are symmetric about 7."], L=None)

c16 = 5
m16 = [F(1, 2), F(c16, 6) - F(1, 2), 1 - F(c16, 6)]
check("g21-q016", 1 * m16[0] + 2 * m16[1] + 3 * m16[2] == F(5, 3))
add(G21 + "q016", ["a/2 = 1/2 gives a = 1; masses at 1, 2, 3 are 1/2, c/6 − 1/2, 1 − c/6; E(X) = 5/2 − c/6 = 5/3 gives c = 5.",
                   "A = ⋃[1 + 1/n, 3 − 1/n] = (1, 3), which holds only the mass at 2.",
                   f"P(X ∈ A) = 5/6 − 1/2 = {fr(m16[1])} = {num(G21 + 'q016', m16[1])}."], L=None)

add(G21 + "q017", ["For U(0, 2), n = 8: f₍ₖ₎(x) ∝ x^(k − 1)(2 − x)^(8 − k).",
                   f"Match x⁶(2 − x)¹: k − 1 = 6, so k = {num(G21 + 'q017', 7)}."], L=None)

add(G21 + "q018", ["0/1 variables: Xₙ → 0 a.s. ⇔ only finitely many equal 1.",
                   "Borel–Cantelli (both halves, by independence): ⇔ Σn^(−2α) < ∞ ⇔ α > 1/2.",
                   f"Infimum = {num(G21 + 'q018', 0.5)}."], L=None)

z19 = 1 - log(2)
check("g21-q019 E(−ln U) = 1 − ln 2", abs(-integ(lambda u: np.log(u) / 2, 0, 2) - z19) < 1e-5)
add(G21 + "q019", ["Zₙ = mean of −ln(2 − Xᵢ), and 2 − Xᵢ ~ U(0, 2).",
                   "E[ln U] = ½∫₀² ln u du = ln 2 − 1.",
                   f"SLLN: Zₙ → 1 − ln 2 = {num(G21 + 'q019', z19)}."], L=None)


# ======================================================================================================
# Batch 5: probability 2021–2022 (end); regression; stochastic processes
# ======================================================================================================
e22 = F(3, 13) * sum(F(c, k + 1) for k, c in enumerate([0, 243, -405, 186, -25, 1]))
add(G21 + "q022", ["Expand: (x³ − 15x² + 27x)(x² − 10x + 9) = x⁵ − 25x⁴ + 186x³ − 405x² + 243x.",
                   f"∫₀¹ = 169/6, times 3/13: E = {fr(e22)}.",
                   f"(4/3)(13/2) = 26/3 = {num(G21 + 'q022', F(4, 3) * e22)}."], L=None)

lam31 = 10
pev = sum(exp(-lam31) * lam31 ** k / math.factorial(k) for k in range(0, 80, 2))
check("g21-q031", lam31 + lam31 ** 2 == 110 and abs(pev - (1 + exp(-20)) / 2) < 1e-12)
add(G21 + "q031", ["λ + λ² = 110 gives λ = 10.",
                   "P(X even) = (1 + e^(−2λ))/2 = (1 + e⁻²⁰)/2, not a quarter of it: B is false.",
                   "The rest hold: E(Xⁿ) = λE[(X + 1)ⁿ⁻¹]; the ratio P(k + 1)/P(k) = 10/(k + 1) exceeds 1 for k ≤ 8 and is below 1 for k ≥ 10."], L="B")

add(G21 + "q032", ["U = 1/2 + X/π ~ U(0, 1), so −ln U ~ Exp(1) with MGF 1/(1 − t) (C holds).",
                   "−2 ln U ~ Exp(mean 2) = χ²₂, not χ²₁: D is false.",
                   "tan X and cot X = tan(π/2 − X) are both standard Cauchy (A, B hold)."], L="D")

pz = integ(lambda z: 4 * (z - 2) / z ** 3, 4, 4000, 2000000) + 4 * (1 / 4000 - 1 / 4000 ** 2)  # tail beyond 4000 in closed form
check("g21-q034", abs(pz - 0.75) < 1e-6)
add(G21 + "q034", ["Z = X + Y: f(z) = ∫₁^(z−1) 4/z³ dx = 4(z − 2)/z³ on z > 2 (A); P(Z > 4) = 4(1/4 − 1/16) = 3/4 (B).",
                   "E(Z) = ∫ 4(1/z − 2/z²) dz diverges like 4 ln z, so it is not 4 ln 2: C is false.",
                   "f_X(2) = 2/9 and E(Y | X = 2) = 4 (D holds)."], L="C")

add(G21 + "q047", ["Factor: (eᵗ − 1)/t is the MGF of U(0, 1), 1/(1 − t) that of Exp(1); X = U + E, independent.",
                   "P(X > 1) = ∫₀¹ P(E > 1 − u) du = ∫₀¹ e^(−(1 − u)) du = 1 − e⁻¹.",
                   f"= {num(G21 + 'q047', 1 - exp(-1))}."], L=None)

p48 = sum((1 / 3) ** k / ((math.e - 1) * math.factorial(k)) for k in range(1, 40))
add(G21 + "q048", ["Given Y = k: P(max ≤ 1) = (1/3)ᵏ.",
                   "Average over Y: Σ(1/3)ᵏ/[(e − 1)k!] = (e^(1/3) − 1)/(e − 1).",
                   f"= {num(G21 + 'q048', p48)}."], L=None)

add(G21 + "q049", ["P(X₍ₙ₎ − ln n ≤ z) = (1 − e^(−z)/n)ⁿ → exp(−e^(−z)), the Gumbel law.",
                   "Median: exp(−e^(−z)) = 1/2 ⇒ z = −ln(ln 2).",
                   f"= {num(G21 + 'q049', -log(log(2)))}."], L=None)

add(G22 + "q025", ["E(X²) = 2/λ²: X has rate 2, Y rate 3, so 2Y ~ Exp(rate 3/2).",
                   "Race: P(X < 2Y) = 2/(2 + 3/2) = 4/7.",
                   f"= {num(G22 + 'q025', F(4, 7))}."], L=None)

s26 = sum(F(3, 4) ** n * (1 - F(27, 64)) for n in range(400))
add(G22 + "q026", ["P(X > k) = (3/4)ᵏ, so P(n < X ≤ n + 3) = (3/4)ⁿ(1 − 27/64).",
                   "Σ(3/4)ⁿ = 4, so the sum is 4 × 37/64 = 37/16.",
                   f"= {num(G22 + 'q026', 4 * (1 - F(27, 64)))}. Shortcut: Σₙ P(n < X ≤ n + 3) = E[min(X, 3)] = 1 + 3/4 + 9/16."], L=None)
check("g22-q026 series", abs(float(s26) - 37 / 16) < 1e-12)

add(G22 + "q027", ["E(X²) = μ² + σ² = 5; for normal X, Var(X²) = 2σ⁴ + 4μ²σ² = 32 + 16 = 48.",
                   "Var(Sₙ)/n = 48 and E(Sₙ)/n = 5 for every n.",
                   f"48 − 25 = {num(G22 + 'q027', 48 - 25)}."], L=None)

add(G22 + "q028", ["2-minute count ~ Poisson(2): P(≤ 1) = e⁻²(1 + 2) = 3e⁻².",
                   "Five disjoint intervals are independent: p = (3e⁻²)⁵ = 243e⁻¹⁰.",
                   f"e¹⁰p = {num(G22 + 'q028', 3 ** 5)}."], L=None)

c29 = F(2, 3)
p29 = c29 * (F(3, 8) + F(1, 2))
add(G22 + "q029", ["The fractional part integrates to 1/2 on each unit interval: 3c/2 = 1, c = 2/3.",
                   "On [1/2, 1]: ∫(x) dx = 3/8; on [1, 2]: 1/2.",
                   f"P = (2/3)(7/8) = {fr(p29)} = {num(G22 + 'q029', p29)}."], L=None)

vW = 4 * F(3, 4) * F(1, 4)
add(G22 + "q030", ["H = M_W · M with M_W(t) = (3/4)e^(2t) + 1/4: Y = X + W, W ∈ {0, 2} independent of X.",
                   f"Var(W) = 4(3/4)(1/4) = {fr(vW)}.",
                   f"Var(Y) = 1/4 + 3/4 = {num(G22 + 'q030', F(1, 4) + vW)}."], L=None)

m31, v31 = F(1, 6) * 8, F(1, 6) * 64
g31 = 3 - 2 * m31
add(G22 + "q031", [f"Gamma(shape 1/6, scale 8): mean {fr(m31)}, variance {fr(v31)}.",
                   f"Delta method with g(m) = m(3 − m): g(4/3) = 20/9, g′(4/3) = 3 − 8/3 = {fr(g31)}.",
                   f"σ² = g′² × variance = {fr(g31 ** 2 * v31)} = {num(G22 + 'q031', g31 ** 2 * v31)}."], L=None)

cc = F(4, 3)
ex41 = (F(2, 3) + cc / 2) / (1 + cc)
check("g22-q041", ex41 == F(4, 7))
add(G22 + "q041", ["Regression surface: x = E(X | y, z) with density ∝ 2x + c in x, c = 3y + z.",
                   "E(X | y, z) = ∫x(2x + c)/∫(2x + c) = (2/3 + c/2)/(1 + c).",
                   f"At y = z = 1/3: c = 4/3 and E = {fr(ex41)}, so (4/7, 1/3, 1/3) is on it — option A."], L="A")

ek2 = F(1 * 2, 1) / (F(7, 2) * F(9, 2))
check("g22-q043", ek2 == F(8, 63))
add(G22 + "q043", ["(I) Basu: ΣXᵢ² is complete sufficient for θ and K is scale-free, so they are independent.",
                   "(II) An F ratio needs independent pieces: [(X₁² + X₂²)/2]/[(X₃² + ⋯ + X₇²)/5] ~ F(2, 5); 7K/2 is not F(2, 7).",
                   f"(III) K ~ Beta(1, 5/2): E(K²) = (1·2)/[(7/2)(9/2)] = {fr(ek2)}. So (I) and (III), option B."], L="B")

add(G22 + "q044", ["(I) The difference of two independent Exp(1) is Laplace: true.",
                   "(II) X₁ − X₂ (i.i.d.) has characteristic function |φ(t)|² ≥ 0, but U(−2, 2) has sin(2t)/(2t), which goes negative: false.",
                   "Only (I), option A."], L="A")

add(G22 + "q045", ["Tool: rate 2 gives P(Xₙ > (ε/2) ln n) = n^(−ε); independent events, so Borel–Cantelli: i.o. ⇔ Σn^(−ε) = ∞ ⇔ ε ≤ 1; the reverse events have probabilities → 1."]
    + elim(G22 + "q045", [("A", "Σn^(−ε) = ∞ for ε ≤ 1"), ("B", "1 − n^(−ε) → 1, so the sum diverges"), ("D", "same, for every ε")]), L="A")

add(G22 + "q046", ["Tool: P(Xₙ ≠ 0) = 1/(n + 1) → 0 gives convergence in probability (hence in distribution, and a.s. along a subsequence); E(Xₙ) = n/(n + 1) → 1 ≠ 0."]
    + elim(G22 + "q046", [("A", "implied by convergence in probability"), ("B", "P(Xₙ ≠ 0) → 0"), ("D", "Riesz: some subsequence converges a.s.")]), L="B")

add(G22 + "q049", ["Tool: X lives on the lattice {2πk/a}, so e^(iaX) = 1: φ(a) = 1 and φ(t + a) = φ(t); |φ(0)| = 1 too, and the inversion integral runs over one period a with factor a."]
    + elim(G22 + "q049", [("A", "e^(iaX) = e^(2πik) = 1"), ("B", "e^(i(t + a)X) = e^(itX)"), ("C", "|φ(0)| = 1 with 0 ≠ a")]), L="A")

m53 = integ(lambda m: 54 * m ** 5, 0, 0.5) + integ(lambda m: 6 * m * (1 - m ** 2) ** 2, 0.5, 1)
add(G22 + "q053", ["Complement: max < 2 × min. With min = m, the other two lie in (m, min(2m, 1)); F(x) = x².",
                   "P(complement) = ∫6m[F(min(2m, 1)) − m²]² dm = 9/64 + 27/64 = 36/64.",
                   f"p = 1 − 9/16 = 7/16 = {num(G22 + 'q053', 1 - m53)}."], L=None)

n62 = next(n for n in range(1, 50) if 1 - 2 * F(1, 2) ** n >= F(99, 100))
add(G22 + "q062", ["Symmetry: each observation is below μ with probability 1/2.",
                   "Failure = all on one side: P(Y₁ < μ < Yₙ) = 1 − 2(1/2)ⁿ ≥ 0.99 ⇔ 2ⁿ⁻¹ ≥ 100.",
                   f"Smallest n = {num(G22 + 'q062', n62)} (2⁷ = 128)."], L=None)

ey2 = F(4 ** 4, 5) / 48
add(G22 + "q064", ["For U(0, a): E(U²) = a²/3, so E(Y² | X) = (X²/4)²/3 = X⁴/48.",
                   "X ~ U(0, 4): E(X⁴) = 4⁴/5 = 256/5.",
                   f"E(Y²) = 256/240 = {fr(ey2)} = {num(G22 + 'q064', ey2)}."], L=None)

add("gate25-q24", ["Through the origin: β̂ = Σxy/Σx² = 10.",
                   "γ̂ = Σuv/Σu² = Σ2x(y − x)/Σ4x² = (β̂ − 1)/2.",
                   f"= {dec(F(10 - 1, 2))}, option A."], L="A")

r35 = F(5, 6)
add("gate25-q35", ["R²adj = 1 − (1 − R²)(n − 1)/(n − p − 1), n = 25, p = 4.",
                   "= 1 − (1/6)(24/20).",
                   f"= {num('gate25-q35', 1 - (1 - r35) * F(24, 20))}."], L=None)

ssr46 = 15.48 ** 2 / 22.82
F46 = ssr46 / ((43.62 - ssr46) / 22)
check("gate25-q46", abs(F46 - 6.98) < 0.005)
add("gate25-q46", [f"SSR = Sxy²/Sxx = 15.48²/22.82 = {dec(ssr46, 3)}.",
                   f"SSE = 43.62 − SSR = {dec(43.62 - ssr46, 3)} on 22 df, MSE = {dec((43.62 - ssr46) / 22, 4)}.",
                   f"F = SSR/MSE = {dec(F46, 2)}, option D."], L="D")

add("gate25-q54", ["Tool: ridge: A = (XᵀX + λI)⁻¹ exists since XᵀX + λI is positive definite; β̂ = AXᵀY is linear in normal Y, with E(β̂) = AXᵀXβ ≠ β and Var = AXᵀXA."]
    + elim("gate25-q54", [("A", "E(β̂) = AXᵀXβ ≠ β"), ("B", "vᵀ(XᵀX + λI)v = |Xv|² + λ|v|² > 0"), ("C", "a linear map of a normal vector")]), L="C")

add(G19 + "q009", ["Unbiased LS for three coefficients ⇒ full column rank 3.",
                   "E(RSS) = (n − p)σ² = (10 − 3)σ².",
                   "RSS/7 is unbiased, option B."], L="B")

x10, y10 = np.array([1, 1, -2.0]), np.array([0.5, 2.5, 0.5])
b10, a10 = np.polyfit(x10, y10, 1)
check("g19-q010", abs(a10 + b10 - 1.5) < 1e-12)
add(G19 + "q010", ["Gauss–Markov: the BLUE is least squares.",
                   f"x̄ = 0, Sxx = 6, Σxy = 2: β̂ = 1/3, α̂ = ȳ = 7/6.",
                   f"α̂ + β̂ = {dec(a10 + b10)}, option A."], L="A")

x25b = np.array([3, 2, -4, -1.0])
add(G19 + "q025", [f"x̄ = 0, Sxx = 9 + 4 + 16 + 1 = {dec(((x25b - x25b.mean()) ** 2).sum())}.",
                   f"Var(β̂) = σ²/Sxx = 3/30 = {num(G19 + 'q025', 3 / ((x25b - x25b.mean()) ** 2).sum())}. The Y values are not needed."], L=None)

add(G19 + "q035", ["Weighted LS: minimise Σ(Yᵢ − β)²/σᵢ².",
                   "β̂ = Σ(Yᵢ/σᵢ²)/Σ(1/σᵢ²): inverse-variance weights, option A.",
                   "Trap: D weights by 1/σᵢ, not 1/σᵢ²."], L="A")

add(G19 + "q051", ["Cov(β̂₀, β̂₁) = −σ²x̄/Sxx.",
                   f"Σxᵢ = 0 ⇒ x̄ = 0 ⇒ correlation {num(G19 + 'q051', 0)}."], L=None)

add(G20 + "q024", ["Cov(α̂, β̂) = −σ²x̄/Sxx, and Σxᵢ = 0 gives x̄ = 0.",
                   f"Correlation = {num(G20 + 'q024', 0)}. The y sums are distractors."], L=None)

C36 = np.eye(3) - np.ones((3, 3)) / 3
check("g20-q036", np.allclose(C36 @ C36, C36) and abs(np.trace(C36) - 2) < 1e-12)
add(G20 + "q036", ["I₃ − J₃/3 is symmetric idempotent with trace 2, so each XᵢᵗCXᵢ ~ χ²₂.",
                   "Ten independent copies add: χ²₂₀, option C."], L="C")

add(G21 + "q008", ["Adding a constant does not change variance: Var(β̂₀ + c) = Var(β̂₀).",
                   "β̂₀ = Ȳ − β̂₁x̄ with Ȳ ⫫ β̂₁ (uncorrelated): σ²/n + x̄²σ²/S₁.",
                   "Option B. Trap: S₂ involves y and is not a design quantity."], L="B")

add(G21 + "q043", ["For Y ~ N(0, I) and symmetric A: YᵀAY ~ χ² ⇔ A idempotent, df = rank (P).",
                   "Craig: two such forms are independent ⇔ Σ₁Σ₂ = 0 (Q).",
                   "Both, option C."], L="C")

sse55 = 522.30 - 338.92
ra55 = 1 - (sse55 / 100) / (522.30 / 122)
add(G21 + "q055", [f"SSE = 522.30 − 338.92 = {dec(sse55, 2)} on 123 − 23 = 100 df; SST on 122 df.",
                   f"R²adj = 1 − ({dec(sse55, 2)}/100)/(522.30/122) = {dec(ra55, 5)}.",
                   f"100R²adj = {num(G21 + 'q055', 100 * ra55)}."], L=None)

F52 = (18.6 / 3) / ((79.23 - 18.6) / 48)
add(G22 + "q052", ["SSE = 79.23 − 18.6 = 60.63 on 52 − 4 = 48 df; SSR on 3 df.",
                   f"F = (18.6/3)/(60.63/48) = 6.2/{dec(60.63 / 48, 6)}.",
                   f"= {num(G22 + 'q052', F52)}."], L=None)

c54 = F(1, 5) + F((6 - 2) ** 2, 10)
add(G22 + "q054", ["Var(Ŷ₀) = σ²[1/n + (x₀ − x̄)²/Sxx], n = 5, x̄ = 2, Sxx = 10.",
                   f"c = 1/5 + 16/10 = {num(G22 + 'q054', c54)}.",
                   "Trap: this is the mean response; a new observation would add 1."], L=None)

add("gate25-q17", ["Counts on an interval of length L are Poisson(2L), independent on disjoint intervals.",
                   "X = Z + Y + W with Y on (3, 5]: Cov(X, Y) = Var(Y) = 2 × 2 = 4, option D.",
                   "Screen: W, Z disjoint ⇒ Cov 0; Y + Z = N(5) − N(1) ~ Poisson(8); Y, Z independent, not equal."], L="D")

add("gate25-q31", ["E[W(s)W(t)] = min(s, t).",
                   "E(W(2) + W(3))² = 2 + 2 × 2 + 3.",
                   f"= {num('gate25-q31', 9)}."], L=None)

P51 = np.array([[0, .5, .5], [1 / 3, 0, 2 / 3], [.4, .6, 0]])
pi51 = np.array([18, 24, 25]) / 67
check("gate25-q51", np.allclose(pi51 @ P51, pi51) and abs((P51 @ P51)[0, 0] - 11 / 30) < 1e-12)
add("gate25-q51", ["Tool: πP = π checks stationarity, i.e. Pᵀπᵀ = πᵀ; (P²)₁₁ = (1/2)(1/3) + (1/2)(2/5) = 11/30; the chain is finite and irreducible."]
    + elim("gate25-q51", [("A", "πP = π, checked column by column"), ("B", "πP = π is Pᵀπᵀ = πᵀ"), ("C", "(P²)₁₁ = 1/6 + 1/5 = 11/30")]),
    viz={"type": "markov", "m": [0, .5, .5, 1 / 3, 0, 2 / 3, .4, .6, 0], "n": 3, "show": "stationary π",
         "cap": "Every state reaches every other, so the chain is irreducible and none is transient. The stationary law is (18, 24, 25)/67."}, L="D")

add(G19 + "q011", ["State 3 is absorbing: recurrent.",
                   "1 → 2 → 3 and no way back: from 1 and 2 there is a positive chance of never returning, so they are transient.",
                   "Option B."], L="B")

p1_22 = 0.5 * 0.3 + 0.2 * 0.2 + 0.3 * 0.4
add(G19 + "q022", [f"P(X₁ = 2) = 0.5(0.3) + 0.2(0.2) + 0.3(0.4) = {dec(p1_22, 2)}.",
                   "Markov: × p₂₃ × p₃₁ = × 0.3 × 0.2.",
                   f"= {dec(p1_22 * 0.06, 4)} ≈ {num(G19 + 'q022', p1_22 * 0.3 * 0.2)}."], L=None)

P37 = np.array([[.2, .8], [.3, .7]])
check("g19-q037", np.allclose(np.linalg.matrix_power(P37, 60), [[3 / 11, 8 / 11]] * 2))
add(G19 + "q037", ["Irreducible and aperiodic: every row of Pⁿ → π.",
                   "Balance: 0.8π₁ = 0.3π₂ gives π = (3/11, 8/11).",
                   "Option A."], L="A")

P47 = np.array([[0, .2, .8], [.5, 0, .5], [.6, .4, 0]])
ret = [k for k in range(1, 7) if np.linalg.matrix_power(P47, k)[0, 0] > 0]
add(G19 + "q047", [f"Return times to state 1 with positive probability: {ret[:3]} …",
                   "gcd(2, 3) = 1, and the chain is irreducible.",
                   f"Period = {num(G19 + 'q047', math.gcd(*ret))}."], L=None)

add(G19 + "q048", ["18 minutes = 0.3 hour: count ~ Poisson(5 × 0.3 = 1.5).",
                   f"P(none) = e^(−1.5) = {num(G19 + 'q048', exp(-1.5))}."], L=None)

add(G20 + "q011", ["Given N(3) = 1, the single arrival time is uniform on (0, 3), whatever the rate.",
                   "Expected time 3/2, option B."], L="B")

d18 = np.array([F(1, 3), F(2, 3)])
P18 = [[F(1, 2), F(1, 2)], [F(1, 3), F(2, 3)]]
for _ in range(2):
    d18 = np.array([d18[0] * P18[0][j] + d18[1] * P18[1][j] for j in range(2)])
add(G20 + "q018", ["Initial law (1/3, 2/3); one step: (7/18, 11/18).",
                   f"Two steps: ({fr(d18[0])}, {fr(d18[1])}), so E(X₂) = P(X₂ = 1) = {fr(d18[1])}.",
                   f"27 × 65/108 = {num(G20 + 'q018', 27 * d18[1])}."], L=None)

v41 = sum(F(1, 4 ** k) for k in range(5))
add(G20 + "q041", ["T = sum of independent exponential holding times with rates 1, 2, 4, 8, 16.",
                   f"Var(T) = Σ1/λ² = 1 + 1/4 + 1/16 + 1/64 + 1/256 = {fr(v41)}.",
                   f"256 Var(T) = {num(G20 + 'q041', 256 * v41)}."], L=None)

P42 = np.array([[0, 1, 0], [.3, 0, .7], [0, 1, 0]])
add(G20 + "q042", ["Period 2: from 2 the chain goes to 1, then to 2 (0.7) or 0 (0.3); state 0 behaves the same.",
                   "So every even step n ≥ 1 has P(X₂ₙ = 2) = 0.7.",
                   f"Limit = {num(G20 + 'q042', np.linalg.matrix_power(P42, 100)[2, 2])}."], L=None)

p45 = F(1, 2) / (1 - F(1, 4))
add(G20 + "q045", ["From 2 the chain only stays or moves to 3: 0 is never reached from 2.",
                   "First step from 1: p = 1/2 + (1/4)p + (1/4)·0.",
                   f"p = {fr(p45)}, 6p = {num(G20 + 'q045', 6 * p45)}."], L=None)

add(G21 + "q020", ["Doubly stochastic: the uniform start is stationary, so every Xₙ is 0 or 1 with probability 1/2.",
                   "A 0–1 variable to a positive power is itself: each term E(X₂ₖ) = 1/2.",
                   f"100 × 1/2 = {num(G21 + 'q020', 50)}."], L=None)

add(G21 + "q036", ["B: a point mass on an absorbing state is unchanged by one step, so it is stationary.",
                   "Counterexamples: a walk that always moves right (A); the identity on two states (C); the swap chain, whose return probabilities alternate 0, 1 (D).",
                   "Option B."], L="B")

add(G21 + "q037", ["Thinning: males and females are independent Poisson(5) processes.",
                   "Given M(1) = 1, that arrival is U(0, 1): P(M(1/3) = 0 | M(1) = 1) = 2/3, not 1/3 — B is NOT true.",
                   "Others hold: S₂ ~ Gamma(2, 5) (A); E N² = 100t² + 10t (C); E[N(t)N(2t)] = E N(t)² + 100t² (D)."], L="B")

p50 = F(1, 11) * F(1, 12) * F(12, 13)
add(G21 + "q050", ["With n visitors: arrivals at rate 1, departures at rate n; memorylessness makes each next event a fresh race.",
                   "Arrival at n = 10 (1/11), arrival at n = 11 (1/12), then a departure at n = 12 (12/13).",
                   f"p = {fr(p50)}, so 1/p = {num(G21 + 'q050', 1 / p50)}."], L=None)

add(G22 + "q012", ["Flow: state i is entered from i + 1 at rate 5(i + 1) and left at rate 5i: pᵢ′ = 5(i + 1)pᵢ₊₁ − 5i pᵢ.",
                   "Top state N can only be left: p_N′ = −5N p_N; a death process starts at N: p_N(0) = 1.",
                   "Option B."], L="B")

P16a = np.array([[1, 0, 0], [1 / 3, 1 / 2, 1 / 6], [0, 0, 1]])
P16b = np.array([[1 / 6, 1 / 3, 1 / 2], [1 / 4, 0, 3 / 4], [0, 1, 0]])
k1 = 3 - np.linalg.matrix_rank(P16a.T - np.eye(3))
k2 = 3 - np.linalg.matrix_rank(P16b.T - np.eye(3))
check("g22-q016", k1 == 2 and k2 == 1)
add(G22 + "q016", ["P₁: states 1 and 3 are absorbing, so every (a, 0, 1 − a) is stationary — infinitely many.",
                   "P₂: 1 → 2, 1 → 3, 2 → 1, 3 → 2 connect everything: finite irreducible, exactly one stationary law.",
                   f"Option C (eigenspace of λ = 1: dimension {k1} for P₁, {k2} for P₂)."], L="C")

v24 = 2 + 4 * 3 + 4 * 2
add(G22 + "q024", ["B(2) + 2B(3) ~ N(0, Var), Cov(B(s), B(t)) = min(s, t).",
                   "Var = 2 + 4 × 3 + 2 × 2 × 2 = 22.",
                   f"P(· > 1) = 1 − Φ(1/√22), so α = {num(G22 + 'q024', v24)}."], L=None)

add(G22 + "q032", ["Independent increments: Cov(X(s), X(t)) = Var X(min(s, t)) = λ min(s, t).",
                   f"λ = 4: C(5, 3) = 4 × 3 = {num(G22 + 'q032', 12)}."], L=None)

add(G22 + "q034", ["Two states: paid → not paid 0.3, not paid → paid 0.5.",
                   f"Long-run share not paid = 0.3/(0.3 + 0.5) = {num(G22 + 'q034', 0.3 / 0.8)}."], L=None)

d57 = 0.4
for _ in range(2):
    d57 = d57 * 0.7 + (1 - d57) * 0.5
add(G22 + "q057", ["Chain: P(A → A) = 0.7, P(B → A) = 0.5; start 0.4 in experiment 1.",
                   "Experiment 2: 0.4(0.7) + 0.6(0.5) = 0.58; experiment 3: 0.58(0.7) + 0.42(0.5).",
                   f"= {dec(d57, 3)}, i.e. {num(G22 + 'q057', 100 * d57)}%."], L=None)


# ======================================================================================================
# Batch 6: the one left over
# ======================================================================================================
n13 = 5
es13 = sqrt(2 / (n13 - 1)) * Gamma(n13 / 2) / Gamma((n13 - 1) / 2)  # E(S)/σ for a normal sample of size n
check("g22-q013 E(S) < σ", es13 < 1)
add(G22 + "q013", ["(I): E(S²) = σ², but √ is strictly concave and S is not constant, so E(S) < σ (Jensen): false.",
                   f"(II): the MLE of σ² is Σ(Xᵢ − X̄)²/n = ((n − 1)/n)S², and by invariance its square root is the MLE of σ: true.",
                   f"Only (II), option B (n = 5: E(S) = {dec(es13, 4)}σ)."], L="B")


# @@BATCHES@@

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
                    q.pop("viz", None)  # no GATE item had a chart before this script; a dropped one goes
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        orig = json.loads(raw)
        tail = nl if raw.endswith("\n") else ""
        ind = next(k for k in (1, 2, 4) if json.dumps(orig, ensure_ascii=False, indent=k).replace("\n", nl) + tail == raw)
        txt = json.dumps(DOCS[path], ensure_ascii=False, indent=ind)
        open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + tail)
        print("wrote", path, done[path])
