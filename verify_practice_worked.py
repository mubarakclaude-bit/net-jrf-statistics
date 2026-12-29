#!/usr/bin/env python3
"""Worked steps for the practice sets listed in SETS: inference, the JAM probability assignment and the quizzes.

Every number in a step is computed here and compared with the stored answer. A multi-statement item gets the shortest
elimination path that ends at its key; the true/false values are the item's own verdicts, or are stated here for the
items that carry none. A concept item gets the rule, its use, and why the nearest wrong option fails.

  python verify_practice_worked.py           check only (exit 1 on any mismatch)
  python verify_practice_worked.py --write   check, then write into the seed files
"""
import itertools
import json
import math
import re
import sys
from fractions import Fraction as F

sys.stdout.reconfigure(encoding="utf-8")
SETS = ["inference_concept_1", "inference_multi_1", "inference_numeric_1", "inference_t4_practice", "inference_pyq_j26", "maths_jam_practice",
        "probability_jam_practice", "probability_sl_quiz", "probability_topic_wise_test_series_1",
        "probability_day_6_quiz_solution", "probability_day_7_quiz_solution", "probability_probability_assignment_315"]
# previous-year variants: only the items other verifiers have not already covered
VARIANTS = ["inference_pyq_variants", "probability_pyq_variants", "maths_pyq_variants", "multivariate_pyq_variants", "nonparam_pyq_variants",
            "official_pyq_variants", "design_j26rs_pyq_variants", "sampling_j26rs_pyq_variants", "regression_j26fill_pyq_variants",
            "regression_pyq_variants", "pyq_j26_full", "stochastic_pyq_j26_rs", "timeseries_pyq_j26_rs", "probability_pyq_j26_rs",
            "rprog_pyq_variants", "sampling_pyq_variants", "timeseries_pyq_variants"]
DOCS = {f"seed/{s}.json": json.load(open(f"seed/{s}.json", encoding="utf-8")) for s in SETS + VARIANTS}
ITEM = {}
ITEM_FILE = {}
ok = 0
W = {}


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


KEY = {}
for path, d in DOCS.items():
    name = path[5:-5]
    for q in d["items"]:
        k = q["id"] if q["id"] not in ITEM else f"{name}:{q['id']}"
        check(k + " is a unique key", k not in ITEM)
        ITEM[k], ITEM_FILE[k], KEY[name, q["id"]] = q, name, k


def add(i, work, L=None):
    check(i + " registered once", i in ITEM and i not in W)
    if L:
        check(f"{i} key is {L}", ITEM[i]["answer"] == L)
    check(i + " has two or more non-empty steps", len(work) >= 2 and all(w.strip() for w in work))
    W[i] = work


def N(i, work, **vals):
    """numeric item: each value, rounded to the decimals the answer shows, must appear in the stored answer"""
    a = ITEM[i]["answer"]
    shown = [(float(x), len(x.split(".")[1]) if "." in x else 0) for x in re.findall(r"\d+(?:\.\d+)?", a)]
    for k, v in vals.items():
        check(f"{i} {k} = {float(v):.6g} is in the answer {a!r}", any(abs(float(v) - x) <= 0.5 * 10 ** -nd + 1e-9 for x, nd in shown))
    add(i, work)


def M(i, lead, path=None, tf=None, **why):
    """multi item: tf only for an item without verdicts; why overrides or supplies a statement's reason"""
    q = ITEM[i]
    v = q.get("verdicts") or {}
    T = tf or {k: x["tf"] for k, x in v.items()}
    sets = [set("ABCD") if "All four" in o else set(re.findall(r"\b[A-D]\b", o)) for o in q["options"]]
    key = "ABCD".index(q["answer"])
    if not path:
        check(i + " true statements match the key", {k for k in T if T[k]} == sets[key])
        for r in range(1, 5):
            for p in itertools.permutations("ABCD", r):
                left, fine = [0, 1, 2, 3], True
                for s in p:
                    fine = fine and len(left) > 1
                    left = [k for k in left if (s in sets[k]) == T[s]]
                if fine and left == [key]:
                    path = p
                    break
            if path:
                break
    left, work = list("ABCD"), [lead]
    for n, s in enumerate(path):
        left = [L for L in left if (s in sets["ABCD".index(L)]) == T[s]]
        w = why.get(s) or v.get(s, {}).get("why")
        check(f"{i} has a reason for {s} (path {''.join(path)})", w)
        work.append(("Settle " if n == 0 else "Then ") + f"statement {s} ({'true' if T[s] else 'false'}: {w}): "
                    + (f"only option {left[0]} is left." if len(left) == 1 else "options " + ", ".join(left) + " remain."))
    check(i + " elimination ends at the key", left == [q["answer"]])
    add(i, work)


def value(o):
    """the number an option states (3/4, 0.736, 12/52, -2), or None"""
    m = re.fullmatch(r"(-?\d+(?:\.\d+)?)(?:/(\d+))?", o.split(" = ")[-1].strip())
    return F(m[1]) / F(m[2] or 1) if m else None


def S(i, L, val, *steps):
    """single item: val is the computed number, which must be the keyed option's and no other's, or a computed
    True/False when the options are not numbers"""
    q = ITEM[i]
    if isinstance(val, bool):
        check(i + " computed condition holds", val)
    else:
        nums = [value(o) for o in q["options"]]
        nd = [len(o.split(".")[1]) if "." in o else None for o in q["options"]]
        hit = ["ABCD"[k] for k, x in enumerate(nums) if x is not None and abs(float(x) - float(val)) <= (0.5 * 10 ** -nd[k] if nd[k] else 0) + 1e-12]
        exact = ["ABCD"[k] for k, x in enumerate(nums) if x == val]
        hit = exact or hit
        check(f"{i} computes to {val}, options {hit}, key {q['answer']}", hit == [q["answer"]] or (not hit and L == "D" and "one of" in q["options"][3]))
    add(i, list(steps), L)


REPAIR = {}


def repair(i, why, fn):
    before = json.dumps(ITEM[i], ensure_ascii=False)
    fn(ITEM[i])
    if json.dumps(ITEM[i], ensure_ascii=False) != before:
        REPAIR[i] = why


# ===================== inference_numeric_1 =====================
N("w1n1", ["Log-likelihood: 3 log p + 7 log(1 − p).", "Score: 3/p − 7/(1 − p) = 0, so 3(1 − p) = 7p.", "p̂ = 3/10 = 0.3."], p=F(3, 10))
N("w1n2", ["T = ΣXᵢ is complete and sufficient for p.", "E(T/n) = p, so T/n is an unbiased function of T.", "Lehmann–Scheffé: UMVUE = 3/10 = 0.3."], p=F(3, 10))
n, t = 10, 3
for p in (F(1, 5), F(2, 3)):
    check("w1n3 T(T-1)/[n(n-1)] is unbiased for p^2",
          sum(math.comb(n, k) * p**k * (1 - p) ** (n - k) * F(k * (k - 1), n * (n - 1)) for k in range(n + 1)) == p**2)
N("w1n3", ["T = ΣXᵢ ~ Binomial(10, p), so E[T(T − 1)] = n(n − 1)p².", "Unbiased for p²: T(T − 1)/[n(n − 1)], a function of T, so it is the UMVUE.",
           "T = 3: (3 × 2)/(10 × 9) = 6/90 = 0.0667."], v=F(6, 90))
N("w1n4", ["MLE: λ̂ = x̄ = 12/5 = 2.4.", "One observation has I(λ) = 1/λ, so the total is n/λ = 5/2.4 = 2.083 at λ̂.", "CRLB = λ/n = 2.4/5 = 0.48 at λ̂."],
  a=2.4, b=5 / 2.4, c=2.4 / 5)
n = 5
for lam in (0.7, 2.4):
    check("w1n5 ((n-1)/n)^T is unbiased for exp(-lam)",
          abs(sum(math.exp(-n * lam) * (n * lam) ** k / math.factorial(k) * 0.8**k for k in range(120)) - math.exp(-lam)) < 1e-10)
N("w1n5", ["Start from I(X₁ = 0), which is unbiased for e^(−λ).", "Given T = ΣXᵢ, X₁ ~ Binomial(T, 1/5), so P(X₁ = 0 | T) = (4/5)ᵀ.",
           "UMVUE: (4/5)¹² = 0.0687.", "MLE by invariance: e^(−12/5) = e^(−2.4) = 0.0907."], a=0.8**12, b=math.exp(-2.4))
N("w1n6", ["MLE of a rate: n/Σxᵢ = 8/20 = 0.4.", "ΣXᵢ ~ Gamma(n, θ) gives E(1/ΣXᵢ) = θ/(n − 1), so the UMVUE is (n − 1)/Σxᵢ = 7/20 = 0.35.",
           "Bias of the MLE: nθ/(n − 1) − θ = θ/(n − 1) = θ/7."], a=0.4, b=0.35)
N("w1n7", ["Read: θ is the mean here, not the rate.", "Maximise −n log θ − Σxᵢ/θ: θ̂ = x̄ = 20/8 = 2.5.", "E(X̄) = θ and ΣXᵢ is complete sufficient, so X̄ = 2.5 is also the UMVUE."], a=2.5)
N("w1n8", ["L(θ) = θ⁻⁶ for θ ≥ x₍₆₎, which falls as θ grows, so the MLE is x₍₆₎ = 9.2.", "E(X₍ₙ₎) = nθ/(n + 1), so multiply by (n + 1)/n to remove the bias.",
           "UMVUE = (7/6) × 9.2 = 10.733."], a=9.2, b=F(7, 6) * F(92, 10))
n = 6
EX, EX2 = F(n, n + 1), F(n, n + 2)
check("w1n9 variance of the UMVUE", F(n + 1, n) ** 2 * (EX2 - EX**2) == F(1, 48))
N("w1n9", ["E(X₍ₙ₎) = nθ/(n + 1) and E(X₍ₙ₎²) = nθ²/(n + 2).", "Var(X₍ₙ₎) = nθ²/[(n + 1)²(n + 2)].", "Multiply by ((n + 1)/n)²: Var = θ²/[n(n + 2)].", "n = 6: θ²/(6 × 8) = θ²/48."], a=48)
N("w1n10", ["Read: μ is unknown, so the sum of squares is about x̄.", "MLE divides by n: 36/10 = 3.6.", "UMVUE divides by n − 1: 36/9 = 4."], a=3.6, b=4)
N("w1n11", ["For Bernoulli, I(p) = 1/[p(1 − p)].", "p(1 − p) = 0.25 × 0.75 = 0.1875.", "I(0.25) = 1/0.1875 = 5.333."], a=1 / 0.1875)
N("w1n12", ["CRLB = 1/[nI(p)] = p(1 − p)/n.", "= (0.25 × 0.75)/20 = 0.1875/20 = 0.009375."], a=0.1875 / 20)
N("w1n13", ["Read: 16 is the variance σ², not σ.", "I(μ) = 1/σ², so CRLB = σ²/n = 16/25 = 0.64.", "Var(X̄) = σ²/n = 0.64, the same, so X̄ attains the bound."], a=0.64)
n = 10
check("w1n14 variance of (n-1)/T", F((n - 1) ** 2, (n - 1) * (n - 2)) - 1 == F(1, 8))
N("w1n14", ["T = ΣXᵢ ~ Gamma(n, θ), so E(1/T²) = θ²/[(n − 1)(n − 2)].", "Var[(n − 1)/T] = (n − 1)θ²/(n − 2) − θ² = θ²/(n − 2) = θ²/8.",
            "CRLB = θ²/n = θ²/10.", "θ²/8 > θ²/10: the UMVUE does not attain the bound."], a=8, b=10)
N("w1n15", ["Counting trials, E(X) = 1/p.", "Score: n/p − (Σxᵢ − n)/(1 − p) = 0 gives p̂ = n/Σxᵢ = 1/x̄.", "p̂ = 12/40 = 0.3."], a=0.3)
N("w1n16", ["E(X) = θ/2, so set θ/2 = x̄.", "Estimate = 2 × 4.1 = 8.2.", "8.2 < 9.2 = x₍₁₀₎, but θ cannot be below an observed value, so this estimate is impossible."], a=8.2)
N("w1n17", ["Log-likelihood in β: nα log β − βΣxᵢ.", "Score: nα/β = Σxᵢ, so β̂ = nα/Σxᵢ.", "β̂ = (5 × 3)/30 = 0.5."], a=0.5)
N("w1n18", ["Read: μ = 5 is known, so no degree of freedom is spent on it.", "The MLE is Σ(xᵢ − 5)²/n, and its expectation is exactly σ².", "Both estimates are 40/8 = 5."], a=5)
n = 10
check("w1n19 MSEs", F(2 * (n - 1), n * n) + F(1, n * n) == F(19, 100))
N("w1n19", ["SS/σ² ~ χ²₉, so Var(SS) = 18σ⁴.", "MLE = SS/10: variance 18σ⁴/100 = 0.18σ⁴, bias −σ²/10, bias² = 0.01σ⁴.", "MSE(MLE) = 0.18σ⁴ + 0.01σ⁴ = 0.19σ⁴.",
            "S² = SS/9 is unbiased: MSE = 18σ⁴/81 = 2σ⁴/9 = 0.222σ⁴, the larger."], a=0.19, b=F(2, 9))
N("w1n20", ["Var(X̄) = p(1 − p)/n.", "CRLB = 1/[nI(p)] = p(1 − p)/n, the same.", "Efficiency = CRLB/Var = 1; the data Σxᵢ = 5 are not needed."], a=1)
N("w1n21", ["MLE of the rate: θ̂ = 6/15 = 0.4.", "P(X > 2) = e^(−2θ), a function of θ, so invariance applies.", "MLE = e^(−2 × 0.4) = e^(−0.8) = 0.449."], a=0.4, b=math.exp(-0.8))
N("w1n22", ["The UMVUE of e^(−λ) is ((n − 1)/n)^Σxᵢ.", "n = 4, Σxᵢ = 6: (3/4)⁶ = 729/4096 = 0.178."], a=F(729, 4096))
N("w1n23", ["MLE: the sample maximum, 10.", "UMVUE: ((n + 1)/n) × maximum = (5/4) × 10 = 12.5.", "Method of moments: 2x̄ = 2 × 5.5 = 11."], a=10, b=12.5, c=11)
N("w1n24", ["I(λ) = 1/λ for one observation, so nI(λ) = 20/4 = 5.", "CRLB = 1/5 = 0.2, which is λ/n = 4/20."], a=5, b=0.2)
add("w1n25", ["Each Xᵢ is Gamma(1) with rate 1/θ, so ΣXᵢ ~ Gamma(n, rate 1/θ).", "Each 2Xᵢ/θ is χ²₂, so 2ΣXᵢ/θ ~ χ² with 2n degrees of freedom.",
              "For Gamma(n, rate r), E(1/T) = r/(n − 1); with r = 1/θ this is 1/[θ(n − 1)]."])

# ===================== inference_t4_practice =====================
add("mle-p-01", ["Hold the data fixed and let θ vary: that is L(θ).", "It need not integrate to 1 over θ, so it is not a distribution for θ; B and C fail.", "D varies x, not θ. So A."], "A")
N("mle-p-02", ["p̂ = 7/10 = 0.7.", "The odds are a function of p, so invariance applies.", "Odds MLE = 0.7/0.3 = 7/3 ≈ 2.333."], a=0.7, b=F(7, 3))
add("mle-p-03", ["L(θ) = θ⁻ⁿ for θ ≥ x₍ₙ₎, and 0 below it.", "θ⁻ⁿ falls as θ grows, so take the smallest allowed θ.", "θ̂ = x₍ₙ₎: B. D is the unbiased version."], "B")
N("mle-p-04", ["MLE of the rate: λ̂ = 5/20 = 0.25.", "Mean lifetime = 1/λ, so by invariance its MLE is 1/0.25 = 4."], a=0.25, b=4)
M("mle-p-05", "Tool: μ̂ = x̄ and σ̂² = Σ(xᵢ − x̄)²/n, with E(σ̂²) = (n − 1)σ²/n.", tf=dict(A=True, B=False, C=True, D=False),
  A="x̄ solves the score equation for μ", B="the MLE divides by n, not n − 1", C="(n − 1)/n < 1", D="the bias −σ²/n tends to 0")
add("mle-p-06", ["dℓ/dθ = 0 finds an interior maximum.", "If the support moves with θ, the maximum can sit on the boundary, as for U(0, θ).", "So the condition that matters is D."], "D")
N("mle-p-07", ["λ̂ = 36/12 = 3.", "P(X = 0) = e^(−λ), so by invariance its MLE is e^(−3) ≈ 0.0498."], a=3, b=math.exp(-3))
M("mle-p-08", "Tool: invariance, factorisation and the asymptotic distribution of the MLE.", tf=dict(A=True, B=True, C=False, D=True),
  A="invariance holds for any function g", B="the likelihood depends on the data only through T", C="an MLE can be biased, such as σ̂² in the normal", D="this is asymptotic efficiency")
N("mle-p-09", ["At n = 4, E[λ̂] = 4λ/3 = 1.333λ.", "Excess = λ/3, that is 33.3%.", "The bias λ/(n − 1) tends to 0, so λ̂ is asymptotically unbiased (and consistent)."], a=F(100, 3))
add("mle-p-10", ["n/(n + 1) < 1, so E[x₍ₙ₎] < θ: it understates. A and D fail.", "The bias −θ/(n + 1) and the variance both tend to 0, so it is consistent: B.", "The UMVUE is ((n + 1)/n)x₍ₙ₎, so C fails."], "B")
q = ITEM["mle-p-11"]
maps = {L: dict(p.split("-") for p in o.split(", ")) for L, o in zip("ABCD", q["options"])}
check("mle-p-11 key", maps[q["answer"]] == dict(A="3", B="1", C="4", D="2"))
check("mle-p-11 B then C decide", [L for L in "ABCD" if maps[L]["B"] == "1"] == ["C", "D"] and [L for L in "CD" if maps[L]["A"] == "3"] == ["C"])
add("mle-p-11", ["Pair B with 1 (a Bernoulli proportion is x̄): options C, D remain.", "Then A with 3 (a rate is the reciprocal of the mean, n/Σxᵢ): only option C is left.", "Full match: A–3, B–1, C–4, D–2."])
q = ITEM["mle-p-12"]
check("mle-p-12 key", q["options"]["ABCD".index(q["answer"])] == "C, A, D, B" and [o[0] for o in q["options"]].count("C") == 2)
add("mle-p-12", ["First C (write the likelihood): options B, D remain.", "Then A (take logarithms before solving): only option D is left.", "Full order: C → A → D → B."])

# ===================== inference_pyq_j26 =====================
M("j26-q40", "Tool: ΣXᵢ ~ Gamma(n, θ). A is false as written (the MLE is n/Σxᵢ), so no option is perfect; settle the surest statements.", path="DB",
  tf=dict(A=False, B=True, C=True, D=False), D="the shape is n, not 1", B="E(1/ΣXᵢ) = θ/(n − 1)")
for n, r in ((5, 3), (7, 7)):
    e = [sum(F(1, n - j) for j in range(k + 1)) for k in range(r)]
    check("j26-q41 total time on test has mean r theta", sum(e) + (n - r) * e[-1] == r)
add("j26-q41", ["The sample is censored at the r-th failure: n − r units are still running at X₍ᵣ₎.", "Total time on test = ΣX₍ᵢ₎ + (n − r)X₍ᵣ₎, with mean rθ.",
                "Divide by r: T₁ + (n − r)T₂ has mean θ, option D.", "Check r = n: it becomes X̄."], "D")
M("j26-q57", "Tool: X = θ + E with E ~ Exponential(1), so E(X) = θ + 1 and V(X) = 1.", tf=dict(A=True, B=True, C=False, D=False),
  A="X̄ₙ tends to the mean θ + 1", B="the minimum of n exponentials has rate n", C="V(X̄ₙ) = 1/n", D="the limit is θ + 1, not θ")
M("j26-q61", "Tool: Rao–Blackwell needs sufficiency; uniqueness needs completeness too.", tf=dict(A=True, B=True, C=False, D=True),
  A="E[E(h|T)] = E(h) = θ", B="law of total variance", C="completeness is never assumed", D="T is sufficient, so the conditional law has no θ in it")
add("j26-q74", ["Rao–Blackwell keeps the target, so find the mean of T(X₁).", "E[T(X₁)] = P(X₁ > x₀) = e^(−x₀/θ) when θ is the mean.", "ΣXᵢ is complete sufficient, so it is the UMVUE of that: C."], "C")
M("j26-q78", "Tool: for Poisson, E(X̄) = E(S²) = λ.", tf=dict(A=True, B=True, C=False, D=True),
  A="E(X̄) = λ", B="the variance is also λ", C="its mean is 2λ", D="0.3 + 0.7 = 1, so the mean is λ")

# ===================== maths_jam_practice =====================
nz = sum(a * d != b * c for a, b, c, d in itertools.product((1, -1), repeat=4))
check("jamprob-q24 count", nz == 8)
add("jamprob-q24", ["The determinant is ad − bc, and ad and bc are each ±1.", "It is non-zero exactly when ad ≠ bc.", "ad and bc are independent and each is +1 or −1 with probability 1/2.", "P(ad ≠ bc) = 1/2: A (8 of the 16 matrices)."], "A")

# ===================== inference_multi_1 =====================
LEAD = {
    1: "Tool: factorise. L(p) = p^Σxᵢ (1 − p)^(n − Σxᵢ) depends on the data only through ΣXᵢ.",
    2: "Tool: f(x; θ) = g(T; θ)h(x), with no θ in h.",
    3: "Tool: L(θ) = θ⁻ⁿ·I(x₍ₙ₎ ≤ θ).",
    4: "Tool: minimal sufficient means the coarsest reduction that keeps all the information.",
    5: "Tool: the likelihood involves the data through Σxᵢ and Σxᵢ², for two unknown parameters.",
    6: "Tool: h(x)c(θ)exp[w(θ)T(x)], with a support free of θ.",
    7: "Tool: complete means E[g(T)] = 0 for all θ forces g = 0.",
    8: "Tool: ancillary means the distribution is free of θ.",
    9: "Tool: Basu, a complete sufficient statistic is independent of any ancillary one.",
    10: "Tool: X = θ + E with E ~ Exponential(1), and the support starts at θ.",
    11: "Tool: E(h | T) with T sufficient.",
    12: "Tool: Var(h) = E[Var(h | T)] + Var[E(h | T)].",
    13: "Tool: Rao–Blackwellise I(X₁ = 0) given ΣXᵢ.",
    14: "Tool: conditioning keeps the expectation, so find E[T(X₁)] first.",
    15: "Tool: Rao–Blackwell needs sufficiency; Lehmann–Scheffé adds completeness.",
    16: "Tool: an unbiased function of a complete sufficient statistic is the UMVUE.",
    17: "Tool: mean and variance both equal λ, and ΣXᵢ is complete sufficient.",
    18: "Tool: ΣXᵢ ~ Gamma(n, θ), so E(1/ΣXᵢ) = θ/(n − 1).",
    19: "Tool: the support depends on θ, so work with X₍ₙ₎ and not with derivatives.",
    20: "Tool: the bound is a floor for unbiased estimators; the UMVUE is the best one, which may sit above the floor.",
    21: "Tool: test each \"always\" with a counterexample.",
    22: "Tool: σ̂² = Σ(xᵢ − x̄)²/n and S² = Σ(xᵢ − x̄)²/(n − 1).",
    23: "Tool: L(θ) = θ⁻ⁿ for θ ≥ x₍ₙ₎, a decreasing function.",
    24: "Tool: the MLE of g(θ) is g(θ̂).",
    25: "Tool: √n(θ̂ − θ) → N(0, 1/I(θ)).",
    26: "Tool: moment estimators replace population moments by sample moments.",
    27: "Tool: E(X) = θ/2, so the estimator is 2X̄.",
    28: "Tool: the score ∂ log f/∂θ has mean 0 and variance I(θ).",
    29: "Tool: the bound needs regularity, chiefly a support free of θ.",
    30: "Tool: I(θ) = −E[∂² log f/∂θ²] for one observation.",
    31: "Tool: MSE = variance + bias².",
    32: "Tool: sufficiency is about information on a stated parameter.",
    33: "Tool: add n independent exponentials of rate θ.",
    34: "Tool: X₍ₙ₎/θ ~ Beta(n, 1).",
    35: "Tool: match each theorem to the one property it needs.",
}


def fix32(q):
    q["verdicts"]["D"]["why"] = "ΣXᵢ is sufficient for p in a Bernoulli sample but tends to infinity, not to p"


check("w1m32 D stays false", ITEM["w1m32"]["verdicts"]["D"]["tf"] is False)
repair("w1m32", "the counterexample offered, X₍ₙ₎ for U(0, θ), is biased but consistent; ΣXᵢ is sufficient and not consistent", fix32)
GAP = {
    3: dict(C="0 < x < θ"), 4: dict(C="Bahadur's theorem"), 5: dict(A="they appear in the exponent", D="two unknown parameters need two sums"),
    6: dict(A="λˣ = exp(x log λ)"), 7: dict(A="this is the definition"), 8: dict(D="that is the theorem"), 9: dict(A="normal family with one open parameter", C="Basu"),
    12: dict(A="sufficiency removes θ", D="total variance splits into the two parts"), 14: dict(C="ΣXᵢ is complete sufficient and the target is kept"),
    15: dict(B="Rao–Blackwell"), 16: dict(D="otherwise conditioning on it would do better"), 17: dict(A="unbiased and a function of ΣXᵢ"),
    18: dict(A="reciprocal of the mean", B="E(1/ΣXᵢ) = θ/(n − 1)"), 19: dict(B="E(X₍ₙ₎) = nθ/(n + 1)"), 21: dict(C="g(θ̂) is the MLE of g(θ)"),
    22: dict(A="that is what the score equation gives", C="unbiased and a function of (X̄, S²)", D="it solves the score equation"),
    24: dict(A="that is the property", C="√ is a function", D="e^(−λ) is a function of λ"), 25: dict(A="the standard limit", B="standard under regularity", D="the limiting variance is the bound"),
    26: dict(C="they can ignore the sufficient statistic", D="2X̄ can fall below x₍ₙ₎"), 29: dict(A="that is its setting", D="equality in Cauchy–Schwarz"),
    30: dict(A="second derivative of log f", C="log f = log θ − θx", D="log f is quadratic in μ"), 31: dict(A="expand (T − θ)²"), 32: dict(A="the definition names θ", C="nothing is lost by relabelling"),
    33: dict(A="n exponentials added"), 34: dict(A="mean of Beta(n, 1) is n/(n + 1)", B="Var(X₍ₙ₎) times ((n + 1)/n)²", D="it removes the factor n/(n + 1)"),
    35: dict(A="Lehmann–Scheffé", B="it removes θ from the conditional law", C="they are independent"),
}
for k, lead in LEAD.items():
    M(f"w1m{k}", lead, **GAP.get(k, {}))

# ===================== inference_concept_1 =====================
C = {
    1: ("A", "Sufficient: given T, nothing left in the sample depends on θ.", "B, C and D describe how good an estimator is, not how much information it keeps."),
    2: ("B", "Expand the exponent: Σ(xᵢ − μ)² = Σxᵢ² − 2μΣxᵢ + nμ².", "The data enter only through Σxᵢ and Σxᵢ².", "Two unknown parameters, two sums: B."),
    3: ("C", "L(θ) = θ⁻ⁿ if every xᵢ ≤ θ, and 0 otherwise.", "\"Every xᵢ ≤ θ\" is the same as x₍ₙ₎ ≤ θ.", "The data enter only through X₍ₙ₎: C."),
    4: ("D", "θ may touch the data only through T: g(T; θ).", "The other factor h(x) has no θ.", "That is D; A lets θ appear without T."),
    5: ("A", "L(θ) = 1 when x₍ₙ₎ − 1 ≤ θ ≤ x₍₁₎, and 0 otherwise.", "Both ends of that interval are needed.", "So the pair (X₍₁₎, X₍ₙ₎): A."),
    6: ("B", "Look for a counterexample: X₍ₙ₎ in U(0, θ).", "It is sufficient, but its mean is nθ/(n + 1), not θ.", "So unbiasedness is not guaranteed: B."),
    7: ("C", "L(θ) = ∏ 1/[1 + (xᵢ − θ)²], up to a constant.", "This product does not collapse to any shorter summary; only the order of the data is irrelevant.", "So the order statistics: C."),
    8: ("D", "Factorise: L(θ) = g(T; θ)h(x).", "h(x) does not affect where the maximum is.", "So θ̂ depends on the data only through T: D."),
    9: ("A", "First test: does the support depend on θ?", "U(0, θ) lives on (0, θ), so it fails.", "The other three have a fixed support and fit the form: A."),
    10: ("B", "pˣ(1 − p)¹⁻ˣ = (1 − p)·[p/(1 − p)]ˣ.", "= (1 − p)·exp{x log[p/(1 − p)]}.", "The coefficient of x is log[p/(1 − p)]: B."),
    11: ("C", "Complete: no non-zero function of T has mean 0 for every θ.", "In symbols, E[g(T)] = 0 for all θ implies g(T) = 0 a.s.: C."),
    12: ("D", "Look for a function of the sufficient statistic with a constant mean.", "In U(θ, θ + 1) the range has mean (n − 1)/(n + 1), free of θ.", "Range − (n − 1)/(n + 1) has mean 0 but is not 0, so completeness fails: D."),
    13: ("A", "Write Xᵢ = θ + Uᵢ with Uᵢ ~ U(0, 1).", "The range is U₍ₙ₎ − U₍₁₎: θ cancels.", "Its distribution is free of θ, so it is ancillary: A."),
    14: ("B", "Bahadur's theorem: complete and sufficient implies minimal sufficient.", "Unbiased fails (ΣXᵢ for a mean), so B."),
    15: ("C", "Basu links two statistics: one complete sufficient, one ancillary.", "It says they are independent: C."),
    16: ("D", "X̄ is complete sufficient for μ.", "S² does not change when μ shifts the data, so it is ancillary.", "Basu: X̄ and S² are independent, D."),
    17: ("A", "E(h | T) must not contain θ, or it is not a statistic.", "Sufficiency gives exactly that: A.", "Completeness is the extra condition in Lehmann–Scheffé."),
    18: ("B", "Var(h) = E[Var(h | T)] + Var[E(h | T)].", "The first term is at least 0.", "So Var[E(h | T)] ≤ Var(h): B."),
    19: ("C", "Sufficiency lets conditioning on T improve any unbiased estimator.", "Completeness leaves only one unbiased function of T.", "Both are needed: C."),
    20: ("D", "Suppose U and V are both UMVUEs with variance v.", "(U + V)/2 is unbiased, so its variance is at least v, which forces correlation 1.", "Then U = V almost surely: unique, D."),
    21: ("A", "ΣXᵢ is complete sufficient for λ.", "E(X̄) = λ and X̄ is a function of ΣXᵢ.", "Lehmann–Scheffé: X̄, option A. S² is unbiased but not a function of ΣXᵢ."),
    22: ("B", "X₍ₙ₎ is complete sufficient, with mean nθ/(n + 1).", "Multiply by (n + 1)/n to make it unbiased.", "UMVUE: ((n + 1)/n)X₍ₙ₎, option B."),
    23: ("C", "ΣXᵢ ~ Gamma(n, θ) is complete sufficient.", "E(1/ΣXᵢ) = θ/(n − 1), so multiply by n − 1.", "UMVUE: (n − 1)/ΣXᵢ, option C. D is the MLE."),
    24: ("B", "I(X₁ = 0) is unbiased for e^(−λ).", "Given ΣXᵢ = t, X₁ ~ Binomial(t, 1/n).", "P(X₁ = 0 | t) = ((n − 1)/n)ᵗ: B."),
    25: ("A", "No unbiased estimator has variance below the bound.", "One that reaches the bound has the least possible variance.", "That is the UMVUE: A."),
    26: ("B", "E[E(h | T)] = E(h) by the tower property.", "E(h) = τ(θ), so the target is unchanged: B."),
    27: ("C", "L(θ) = θ⁻ⁿ for θ ≥ x₍ₙ₎, and 0 below.", "It falls as θ grows, so take the smallest allowed value.", "θ̂ = X₍ₙ₎: C."),
    28: ("D", "The score for μ gives μ̂ = X̄.", "The score for σ² gives σ̂² = Σ(Xᵢ − X̄)²/n.", "Divisor n: D. C is the unbiased S²."),
    29: ("A", "The likelihood depends on the data only through a sufficient statistic, so the maximiser does too: A.", "B fails for σ̂², C for U(θ, θ + 1), D because efficiency is only asymptotic."),
    30: ("B", "Relabel the parameter as g(θ): the likelihood values do not change.", "So the maximum moves from θ̂ to g(θ̂): B."),
    31: ("C", "L(θ) = 1 on x₍ₙ₎ − 1 ≤ θ ≤ x₍₁₎.", "It is flat there, so every point is a maximiser.", "The MLE is not unique: C."),
    32: ("D", "The MLE is asymptotically efficient, so its variance is about 1/[nI(θ)].", "Multiply by √n: the variance becomes 1/I(θ).", "N(0, 1/I(θ)): D. A has it upside down."),
    33: ("A", "θ̂ = n/ΣXᵢ with ΣXᵢ ~ Gamma(n, θ).", "E(1/ΣXᵢ) = θ/(n − 1).", "E(θ̂) = nθ/(n − 1): A."),
    34: ("B", "MLE of the rate: θ̂ = 1/X̄.", "Invariance: the MLE of 1/θ is 1/θ̂ = X̄, option B."),
    35: ("C", "E(X) = θ/2.", "Set θ/2 = X̄, so θ̃ = 2X̄: C."),
    36: ("D", "Sample moments tend to population moments by the weak law.", "A continuous function of them tends to the right value: consistent, D.", "2X̄ for U(0, θ) shows A and C fail; 1/X̄ for a rate shows B fails."),
    37: ("A", "I(θ) = E[(∂ log f/∂θ)²], which is positive.", "Differentiating once more gives −E[∂² log f/∂θ²]: A.", "B has the wrong sign, and C is 0."),
    38: ("B", "Independent observations: log-likelihoods add.", "So the information adds: nI(θ), option B."),
    39: ("C", "log f = x log p + (1 − x) log(1 − p).", "−E of the second derivative: p/p² + (1 − p)/(1 − p)² = 1/p + 1/(1 − p).", "= 1/[p(1 − p)]: C."),
    40: ("D", "Under regularity, no unbiased estimator can beat the bound.", "One that does must come from a non-regular family, such as U(0, θ): D."),
}
for n in (2, 5, 9):  # w1c12: E(range) of n uniforms
    check("w1c12 mean range", F(n, n + 1) - F(1, n + 1) == F(n - 1, n + 1))
for k, (L, *w) in C.items():
    add(f"w1c{k}", w, L)

# ===================== probability_jam_practice =====================
D2 = list(itertools.product(range(1, 7), repeat=2))
P = lambda ev, sp: F(sum(1 for w in sp if ev(w)), len(sp))


def J(k, L, val, *steps):
    S(f"jamprob-q{k:02d}", L, val, *steps)


J(1, "B", (F(4, 10) - F(2, 10)) / (F(7, 10) + F(6, 10) - F(5, 10)), "P(A) = 0.7, so P(A ∩ B) = 0.7 − 0.5 = 0.2.", "B ∩ (A ∪ Bᶜ) = A ∩ B, with probability 0.2.",
  "P(A ∪ Bᶜ) = 1 − P(Aᶜ ∩ B) = 1 − (0.4 − 0.2) = 0.8.", "0.2/0.8 = 1/4: B.")
J(2, "C", True, "Split the union: exactly one (q) or both (p), so P(A ∪ B) = p + q.", "P(A ∩ B)/P(A ∪ B) = p/(p + q): C.",
  "Check A and B: P(A) + P(B) = q + 2p, so P(Aᶜ) + P(Bᶜ) = 2 − q − 2p, which matches neither.")
pb = F(1, 4) * F(1, 2) / F(1, 4)
J(3, "C", pb == F(1, 2) and pb * F(1, 4) == F(1, 8), "P(A ∩ B) = P(A)P(B|A) = 1/8.", "P(B) = (1/8)/(1/4) = 1/2, so P(A ∩ B) = P(A)P(B): independent, and not exclusive. A and B fail.",
  "P(Aᶜ|B) = 1 − 1/4 = 3/4: C.")
J(4, "B", all((1 - a) * b == F(2, 15) and a * (1 - b) == F(1, 6) for a, b in ((F(1, 5), F(1, 6)), (F(5, 6), F(4, 5)))), "Let a = P(A), b = P(B): b(1 − a) = 2/15 and a(1 − b) = 1/6.",
  "Subtract: a − b = 1/30, so a = b + 1/30.", "Substitute: (b + 1/30)(1 − b) = 1/6 gives 30b² − 29b + 4 = 0.", "b = (29 ± 19)/60 = 1/6 or 4/5: B (one of them, so \"or\").")
w = F(2, 3) * F(1, 6) + F(1, 3) * F(1, 2)
J(5, "C", w == F(5, 18), "P(B rides) = 2/3, and then A wins with 1/6.", "P(C rides) = 1/3, and then A wins with 3 × 1/6 = 1/2.", "P(win) = 2/18 + 3/18 = 5/18.", "Odds against = 13 : 5, option C.")
J(6, "B", all(F(m, m + n) * F(m + k, m + n + k) + F(n, m + n) * F(m, m + n + k) == F(m, m + n) for m in (2, 5) for n in (3, 4) for k in (1, 6)),
  "The options fit Pólya's urn: the ball goes back with k more of its colour.", "White then white: [m/(m + n)]·(m + k)/(m + n + k). Black then white: [n/(m + n)]·m/(m + n + k).",
  "Sum = m(m + k + n)/[(m + n)(m + n + k)] = m/(m + n): B, the same as for the first draw.")
J(7, "D", all(F(m, N) / 2 / (F(m, N) / 2 + F(N - m, N) * F(2, 3)) == F(3 * m, 4 * N - m) for N in (7, 10) for m in (2, 3)),
  "Prior: fair m/N, biased (N − m)/N.", "Bayes: P(fair | H) = (m/2)/[m/2 + 2(N − m)/3].", "Multiply top and bottom by 6: 3m/(3m + 4N − 4m) = 3m/(4N − m).", "Not listed, so D.")
J(9, "C", P(lambda w: sum(w) <= 3, D2), "Both coordinates are at least 1, so the condition is x + y ≤ 3.", "Points: (1, 1), (1, 2), (2, 1).", "3/36 = 1/12: C.")
J(11, "A", all(p * p + p * (1 - p) * p / 2 + (1 - p) * p / 2 * p == 2 * p**2 - p**3 for p in (F(1, 3), F(3, 4))), "Two passes settle it, so list the ways: PP, PFP, FPP.",
  "PP: p². PFP: p(1 − p)(p/2). FPP: (1 − p)(p/2)p.", "Sum = p² + p²(1 − p) = 2p² − p³: A.")
J(12, "D", all(sum(math.comb(2 * n + 1, k) for k in range(1, 2 * n + 2, 2)) * 2 == 2 ** (2 * n + 1) for n in (1, 2, 5)), "Each throw is even with probability 1/2.",
  "Flip the parity of the first throw: this pairs each \"odd count\" sequence with an \"even count\" one.", "So the probability is exactly 1/2.", "A is not 1/2, and B and C exclude it: D.")
J(13, "C", [r for r in range(3, 30) if math.comb(r, 2) == math.comb(r, 3)] == [5] and F(sum(math.comb(5, k) for k in (1, 3, 5)), 32) == F(1, 2),
  "Each roll is odd or even with probability 1/2, so the given condition is C(n, 2) = C(n, 3).",
  "C(n, a) = C(n, b) with a ≠ b needs a + b = n, so n = 2 + 3 = 5.",
  "Odd faces turn up 1, 3 or 5 times: [C(5, 1) + C(5, 3) + C(5, 5)]/32 = (5 + 10 + 1)/32 = 1/2.")


def fix13(q):
    q["explanation"] = "Let n be the number of rolls. Odd and even faces are equally likely, so the two given probabilities are C(n, 2)/2ⁿ and C(n, 3)/2ⁿ. They are equal when n = 5. An odd number of odd faces means 1, 3 or 5 of them, with probability (5 + 10 + 1)/32 = 1/2."


repair("jamprob-q13", "the last line of the source was garbled; it is reworded and the explanation follows it", fix13)
disc = lambda a: 64 * (a + 5) ** 2 + 64 * (7 * a + 5)
J(14, "A", F(13, 20) if all(disc(a) == 64 * (a + 15) * (a + 2) for a in range(-20, 1)) else 0, "Discriminant: 64(a + 5)² + 64(7a + 5) = 64(a² + 17a + 30).", "= 64(a + 15)(a + 2), negative for −15 < a < −2.",
  "Length 13 out of 20: 13/20, option A.")
J(15, "D", F(2, 9) * F(4, 10) + F(3, 9) * F(3, 10) + F(4, 9) * F(5, 10), "The chances of not adding the clause are 0.4, 0.3 and 0.5.", "Total: (2 × 0.4 + 3 × 0.3 + 4 × 0.5)/9 = 3.7/9.", "= 37/90, not listed: D.")
face = [1, -1, 0, -2, 2, 3]
J(16, "C", P(lambda w: sum(w) == 6, list(itertools.product(face, repeat=3))), "List the sets of three faces with sum 6: {3, 3, 0}, {3, 2, 1}, {2, 2, 2}.", "Orders: 3 + 6 + 1 = 10.", "10/216 = 5/108: C.")
J(17, "B", P(lambda x: 4 * x * (200 - x) >= 30000, range(201)), "The product x(200 − x) is greatest at x = 100: 10000.", "x(200 − x) ≥ 7500 means (x − 100)² ≤ 2500, so 50 ≤ x ≤ 150.", "101 of the 201 values 0, …, 200: B.")
J(19, "A", all(math.prod(F(j, j + 1) for j in range(1, n + 1)) == F(1, n + 1) for n in (1, 4, 9)), "P(Aⱼ fails) = 1 − 1/(1 + j) = j/(j + 1).", "Independent, so multiply: (1/2)(2/3)(3/4)…(n/(n + 1)).", "It telescopes to 1/(n + 1): A.")
cnt = [sum(b * b < 4 * c for c in range(1, 10)) for b in range(1, 10)]
check("jamprob-q20 counts", cnt == [9, 8, 7, 5, 3, 0, 0, 0, 0])
J(20, "C", F(sum(cnt), 81), "Positive for every real x needs b² < 4c.", "Count c for each b: b = 1: 9, b = 2: 8, b = 3: 7, b = 4: 5, b = 5: 3, b ≥ 6: 0.", "Total 32 of 81 pairs: C.")
J(21, "C", 5 if F(5 + 2, 2 * 5 + 2) == F(7, 12) else 0, "P(H) = [1 × 1 + n × 1/2]/(n + 1) = (n + 2)/[2(n + 1)].", "Set it to 7/12: 12(n + 2) = 14(n + 1).", "2n = 10, so n = 5: C.")
J(22, "D", [k for k in range(1, 11) if 4 * k % 10 == 0] == [5, 10], "Let B have k outcomes. Independence needs |A ∩ B|/10 = (4/10)(k/10).", "So |A ∩ B| = 2k/5, which must be a whole number.", "k is a multiple of 5: 5 or 10, option D.")
repair("jamprob-q22", "a drafting aside was left in the explanation", lambda q: q.__setitem__("explanation",
       "Let B have k outcomes. Independence requires |A ∩ B|/10 = (4/10)(k/10), so |A ∩ B| = 2k/5. This must be a whole number, so k is a multiple of 5; with B non-empty, k = 5 or 10, option D."))
J(23, "C", 2 * F(4, 52), "With replacement, each draw is an ace with probability 4/52 = 1/13.", "The mean adds over the draws: 2 × 1/13 = 2/13, option C.")
J(25, "B", sum((k // 10) * (k % 10) == 16 for k in range(100)) == 3, "Digits with product 16: 28, 44, 82. So p = 3/100.", "Exactly 3 of 5 draws: ⁵C₃p³(1 − p)².", "= ⁵C₃(3/100)³(97/100)²: B.")


def fix25(q):
    q["explanation"] = q["explanation"].replace("(28, 42, 84)", "(28, 44, 82)")


repair("jamprob-q25", "it listed 42 and 84, whose digit products are 8 and 32; the cards are 28, 44 and 82", fix25)
check("jamprob-q25 names the right cards", "(28, 44, 82)" in ITEM["jamprob-q25"]["explanation"])
J(26, "B", F(3, 4) + F(1, 2) + F(1, 10) == F(27, 20), "P(all three) = P(at least two) − P(exactly two) = 0.5 − 0.4 = 0.1.", "The expected number passed is P(≥1) + P(≥2) + P(≥3) = 0.75 + 0.5 + 0.1 = 1.35.",
  "It is also m + p + c, so p + m + c = 27/20: B.", "pmc = 0.1 only under independence, so C and D fail.")
J(27, "C", F(1, 2) / (1 - F(1, 4)) == F(2, 3), "A wins on toss 1, 3, 5, …: 1/2 + 1/8 + 1/32 + … = (1/2)/(1 − 1/4) = 2/3.", "A's expectation = 30 × 2/3 = Rs. 20: C.", "B's is Rs. 10, so B and D fail.")
J(28, "D", True, "A: P(A ∩ Bᶜ) = P(A) − P(A ∩ B), divided by P(Bᶜ). True.", "B: P(A) is a weighted average of P(A|B) and P(A|Bᶜ), so it lies between them. True.", "C: complements given the same event add to 1. True.", "All hold: D.")
J(29, "A", True, "P(A ∪ B) ≤ 1 gives P(A ∩ B) ≥ P(A) + P(B) − 1.", "Divide by P(B): A is true.", "B should have a minus sign. C should be 1 − P(Aᶜ)P(Bᶜ).")
e12 = F(1, 4) * F(1, 2)
J(30, "A", e12 / F(1, 4) == F(1, 2) and e12 == F(1, 4) * F(1, 2), "P(E₁ ∩ E₂) = (1/4)(1/2) = 1/8.", "P(E₂) = (1/8)/(1/4) = 1/2.", "P(E₁)P(E₂) = 1/8, the same: independent, A.",
  "The union is 5/8, not 1, so B fails; E₂ is the likelier, so C fails; 1/8, 1/4, 1/2 is a GP, not an AP.")
J(31, "C", True, "Split B̅ by whether A occurs: A ∩ B̅ and A̅ ∩ B̅.", "They are disjoint and cover B̅, so the probabilities add: C.", "A should equal 1; B needs P(A ∩ B) on top.")
J(32, "A", F(4, 52) * F(13, 52) == F(1, 52), "P(A) = 4/52, P(B) = 13/52, P(A ∩ B) = 1/52 (the ace of spades).", "(4/52)(13/52) = 1/52, so they are independent: A.")
J(33, "A", P(lambda x: x != 30 and (x - 10) * (x - 50) * (x - 30) > 0, range(1, 101)), "Sign changes at 10, 30 and 50.", "Positive on 10 < x < 30 and on x > 50.", "Count: 11–29 gives 19, 51–100 gives 50.", "69/100 = 0.69: A.")
J(34, "A", math.comb(12, 5) == math.comb(12, 7), "Fair coins: P(k heads) = C(12, k)/2¹².", "C(12, 5) = C(12, 12 − 5) = C(12, 7).", "7 heads: A.")
J(35, "B", F(1, 10) / F(3, 10), "Card 2 can come only from boxes A₂, A₃ and A₄.", "Each has chance (i/10)(1/i) = 1/10.", "Three equal parts, so P(A₃ | E₂) = 1/3: B.")
J(36, "B", 1 - F(math.comb(6, 5) + 1, 64), "Take the complement: 5 or 6 heads.", "P = (6 + 1)/64 = 7/64.", "1 − 7/64 = 57/64: B.")
J(37, "A", 15 * F(4, 1 + 2 + 3 + 4), "Equal priors, so the posterior is proportional to the chance of white: 1, 2, 3, 4 (quarters).", "P(all white | white) = 4/10 = 2/5 = 6/15.", "p = 6: A.")
J(40, "A", 3 if sum(math.comb(7, k) for k in range(4, 8)) * 2 == 2**7 else 0, "Odd and even are equally likely on each of 7 throws.", "\"At least 4 odd\" and \"at least 4 even\" are complements with equal probability.", "So 1/2, and a + b = 3: A.")
wa = sum(a * a * b * b for a in range(1, 7) for b in range(a + 1, 7))
check("jamprob-q42 numbers", 91 == sum(k * k for k in range(1, 7)) and F(wa, 91**2) == F(33, 91) and sum(k**4 for k in range(1, 7)) == 2275)
J(42, "A", math.floor(2 / F(wa, 91**2)), "Total weight: 1 + 4 + 9 + 16 + 25 + 36 = 91.", "P(a = b) = Σn⁴/91² = 2275/8281 = 25/91.", "By symmetry p = (1 − 25/91)/2 = 33/91.", "2/p = 182/33 = 5.5…, whose floor is 5: A.")
J(43, "B", 8 * F(6, 8), "P(A | B) = P(A ∩ B)/0.8, and P(A ∩ B) ≤ P(A) = 0.6.", "Greatest value p = 0.6/0.8 = 3/4, reached when A ⊂ B.", "8p = 6: B.")
J(44, "D", F(65, 100) + F(80, 100) - 1 == F(45, 100), "Lower limit: P(A) + P(B) − 1 = 0.45.", "Upper limit: the smaller of the two, 0.65.", "[0.45, 0.65]: D.")
J(45, "D", True, "P(A ∩ B) = (1/4)(1/2) = 1/8, so P(B) = (1/8)/(1/4) = 1/2.", "P(A)P(B) = 1/8: independent, so A holds.", "Independence carries to complements: P(A̅|B) = 3/4 and P(B̅|A̅) = 1/2.", "All hold: D.")
J(46, "A", F(1, 3) * F(1, 4) == F(1, 12) and F(2, 3) * F(3, 4) == F(1, 2), "xy = 1/12 and (1 − x)(1 − y) = 1/2.", "Expand: x + y = 1 + 1/12 − 1/2 = 7/12.", "Sum 7/12 and product 1/12: 1/3 and 1/4.", "The larger is P(E) = 1/3: A.")
J(47, "C", True, "P(Aᶜ | Bᶜ) = P(Aᶜ ∩ Bᶜ)/P(Bᶜ).", "De Morgan: Aᶜ ∩ Bᶜ = (A ∪ B)ᶜ, with probability 1 − P(A ∪ B).", "So [1 − P(A ∪ B)]/P(Bᶜ): C.")
J(48, "A", F(math.comb(4, 2), math.comb(5, 3)), "Given 3 successes in 5, all C(5, 3) = 10 arrangements are equally likely; p cancels.", "First trial a success: C(4, 2) = 6 arrangements.", "6/10 = 3/5: A.")
J(49, "D", P(lambda w: min(w) == 3 and max(w) == 7, list(itertools.product(range(1, 11), repeat=3))), "All three in 3–7: 5³ = 125.", "Remove those with no 3 (4³) and those with no 7 (4³), and add back those with neither (3³).",
  "125 − 64 − 64 + 27 = 24.", "24/1000 = 3/125, not listed: D.")
s6 = [w for w in D2 if sum(w) == 6]
J(50, "D", P(lambda w: 2 in w, s6), "Sum 6: (1, 5), (2, 4), (3, 3), (4, 2), (5, 1).", "A 2 appears in (2, 4) and (4, 2).", "2/5: D.")

# ===================== probability_sl_quiz =====================
def Q(k, L, val, *steps):
    S("slq-" + k, L, val, *steps)


Q("d1-01", "A", F(2, 10), "Independent means P(A | B) = P(A).", "So the answer is 0.2: A. The value 0.08 is P(A ∩ B).")
Q("d1-02", "D", True, "Tool: A ∩ B ⊂ A ⊂ A ∪ B, so P(A ∪ B) ≥ P(A) ≥ P(A ∩ B) always.", "Test part (i) of each option against this chain: A, B and C each reverse a link.", "Only D is left; (ii) puts P(A)P(B) and (iii) puts 0 for P(A ∩ B).")
Q("d1-03", "B", 2 * F(1, 2), "The number of tails is Binomial(2, 1/2).", "Mean np = 2 × 1/2 = 1: B.")
Q("d1-04", "A", 0.9**10 + 10 * 0.1 * 0.9**9, "Defectives ~ Binomial(10, 0.1); at most one means 0 or 1.", "0.9¹⁰ = 0.3487 and 10(0.1)(0.9)⁹ = 0.3874.", "Sum = 0.736: A.")
red = F(2, 6) * F(4, 12) + F(4, 6) * F(3, 8)
Q("d1-05", "D", F(1, 6) * F(4, 12) / red, "P(red) = (2/6)(4/12) + (4/6)(3/8) = 1/9 + 1/4 = 13/36.", "P(six and red) = (1/6)(4/12) = 1/18, for the one face 6.", "(1/18)/(13/36) = 2/13: D. (4/13 is for box A, a 1 or a 6.)")
Q("d1-06", "C", all(p / (p + (1 - p) / m) == m * p / (1 + p * (m - 1)) for p in (F(1, 3), F(3, 4)) for m in (2, 5)), "Knows (p): correct with probability 1. Guesses (1 − p): correct with 1/m.", "Bayes: p/[p + (1 − p)/m].", "Multiply by m: mp/[1 + p(m − 1)], option C.", "Check p = 1: it gives 1.")
Q("d1-07", "B", F(2**8, 2**10), "Each element is in or out with probability 1/2, independently.", "Both 3 and 7 in: 1/2 × 1/2 = 1/4, option B.")
Q("d1-08", "A", F(3 * 4, math.comb(10, 2)), "Pairs: C(10, 2) = 45.", "One red and one black: 3 × 4 = 12.", "12/45 = 4/15: A. (2/15 counts only one order.)")
Q("d1-09", "B", F(13, 52) - F(1, 52) == F(12, 52), "B splits into A ∩ B and Aᶜ ∩ B.", "P(Aᶜ ∩ B) = 13/52 − 1/52 = 12/52: B.")
M("slq-d1-10", "Tool: P(A) + P(B) − 1 ≤ P(A ∩ B) ≤ min(P(A), P(B)), so here 1/4 ≤ P(A ∩ B) ≤ 1/2.", A="the lower limit", B="it can be as large as 1/2", C="the upper limit is 1/2", D="1/2 is below 3/4")
Q("d23-01", "D", True, "P(A) = 1 makes everything inside Aᶜ have probability 0.", "So P(Aᶜ ∩ B) = 0, and joining any event with A changes nothing: A, B and C hold.", "In D the left side is 0, but P(Bᶜ) need not be: D.")
Q("d23-02", "D", True, "P(A) = 1 and P(Aᶜ) = 0.", "A union with A has probability 1; a union with Aᶜ changes nothing. So A, B and C hold.", "In D, P(A ∪ Bᶜ) = 1, which need not be P(Bᶜ): D.")
ab, b_, a_ = F(1, 8), F(1, 5), F(3, 4)
Q("d23-03", "B", (a_ - ab) / (1 - b_), "P(A | B) = (1/8)/(1/5) = 5/8, so A fails, and C fails since 1 − 5/8 = 3/8.", "P(A | Bᶜ) = (3/4 − 1/8)/(4/5) = (5/8)(5/4) = 25/32: B.", "D is 1 − 25/32 = 7/32.")
Q("d23-04", "D", True, "Aᶜ ∩ B is B with A ∩ B removed.", "P = β − γ: D.", "β(1 − α) would need independence.")
Q("d23-05", "C", F(5, 10) * F(6, 10) + F(6, 10) * F(4, 10), "P(F′) = 0.4.", "P(E) = 0.5 × 0.6 + 0.6 × 0.4 = 0.30 + 0.24.", "= 0.54: C.")
Q("d23-06", "B", True, "Equal priors cancel in Bayes' theorem.", "So each die's share is its own chance of a five: p out of p + q + r.", "p/(p + q + r): B.")
Q("d23-07", "D", (F(1, 3) + F(2, 5) + F(1, 5)) / 2, "Union + intersection = P(E) + P(F) = 11/15.", "Union − intersection = 1/5 = 3/15.", "Add: 2P(E ∪ F) = 14/15, so 7/15: D.")
Q("d23-08", "A", P(lambda w: not (sum(w) % 5 == 0 and sum(w) % 6 == 0), list(itertools.product(range(1, 7), repeat=3))), "De Morgan: Aᶜ ∪ Bᶜ = (A ∩ B)ᶜ.", "A ∩ B needs a multiple of 30, but three dice give at most 18.", "So P(A ∩ B) = 0 and the answer is 1: A.")
Q("d23-09", "A", True, "Take the complement: equal numbers means exactly n heads.", "P = C(2n, n)(1/2)²ⁿ = (2n)!/(n!)² · (1/2)²ⁿ.", "Answer: 1 minus that, option A.", "Check n = 1: 1 − 2/4 = 1/2.")
Q("d4-01", "B", True, "Boole, given G: P(E ∪ F | G) ≤ 0.05 + 0.05 = 0.10.", "Complement: P(Ē ∩ F̄ | G) ≥ 0.90, option B.", "A needs independence, C can reach 0.10, and D is about Ḡ, on which nothing is given.")
Q("d4-02", "D", True, "P(A ∩ B)/P(B) = P(A ∩ B)/P(A).", "P(A ∩ B) > 0, so cancel it: P(A) = P(B), option D.", "Equal probability does not make the events equal.")
A4, B5 = set(range(4, 25, 4)), set(range(5, 25, 5))
Q("d4-04", "D", F(len(A4 & B5), len(B5)) + F(len(A4 & B5), len(A4)), "A has 6 numbers, B has 4 and A ∩ B = {20}.", "P(A | B) = 1/4 and P(B | A) = 1/6.", "Sum = 5/12: D.")
Q("d4-05", "B", F(4 + 13 - 1, 52), "4 aces and 13 clubs, with the ace of clubs counted twice.", "4 + 13 − 1 = 16, so 16/52: B.")
Q("d4-06", "B", F(5, 6) ** 3 * F(1, 6) / (1 - F(5, 6) ** 4), "D wins in round one: (5/6)³(1/6) = 125/1296.", "A whole round with no six: (5/6)⁴ = 625/1296, and then it starts again.", "P = (125/1296)/(1 − 625/1296) = 125/671: B.")
Q("d4-07", "A", F(2, 10) / F(9, 10), "P(A ∩ B) = 0.5 − 0.3 = 0.2.", "B ∩ (A ∪ Bᶜ) = A ∩ B, so the top is 0.2.", "P(A ∪ Bᶜ) = 0.5 + 0.7 − 0.3 = 0.9.", "0.2/0.9 = 2/9: A.")
Q("d4-08", "A", F(4, 10), "Equal priors and equal urn sizes: compare the white balls.", "4 in urn A and 6 in urn B, so P(A | white) = 4/10 = 0.4: A.")
Q("d4-09", "A", F(4, 9) * F(1, 2) ** 2 + F(5, 9) * F(6, 10) ** 2, "Each box must get back the colour it gave, so all three moves carry one colour.", "All white: (4/9)(5/10)(5/10) = 1/9.", "All black: (5/9)(6/10)(6/10) = 1/5.", "1/9 + 1/5 = 14/45: A.")
Q("d4-10", "C", 1 - F(3, 4) + F(1, 4), "X ≤ 2 is the event {1, 2, 3}, so P({4}) = 1 − 3/4 = 1/4.", "P({1, 4}) = 1/4 + 1/4 = 0.50: C.")

# ===================== probability_topic_wise_test_series_1 =====================
def TW(k, L, val, *steps):
    S(f"topic-wise-test-series-1-q{k:03d}", L, val, *steps)


def integ(f, a, b, n=200000):
    h = (b - a) / n
    return h * sum(f(a + (k + 0.5) * h) for k in range(n))


near = lambda x, y, e=1e-6: abs(x - y) < e
TW(1, "A", near(integ(lambda y: y, 0, 2**0.5), 1), "Y = √X is increasing, with inverse x = y² and dx/dy = 2y.", "f_Y(y) = (1/2)(2y) = y.", "0 < x < 2 becomes 0 < y < √2: A.", "Check: ∫₀^√2 y dy = 1.")
TW(4, "D", [c for c in (10, 21, 12, 8) if F(4, c * c) > F(4, 100)] == [8], "Chebyshev: P(|X − 10| > c) ≤ 4/c².", "4/c² ≤ 0.04 needs c ≥ 10.", "Only 8 is below 10: D.")
TW(5, "C", F(9, 36), "Chebyshev: P(|X − μ| > c) ≤ σ²/c².", "U = 9/36 = 1/4: C.")
TW(6, "A", F(9, 15), "X ≥ 0, so Markov applies: P(X ≥ a) ≤ E(X)/a.", "9/15 = 3/5: A.", "The one-sided Chebyshev bound, 9/(9 + 36) = 1/5, is tighter but is not listed.")
TW(7, "D", 1 - F(9, 36), "14 to 26 is 20 ± 6, which is 2 standard deviations.", "Chebyshev: at least 1 − 1/2² = 3/4, option D.")
TW(8, "B", True, "E(X²) = 1/3 for U(0, 1), and 1/3 < 1/2: B is false.", "The others are Jensen at E(X) = 1/2: ln and √ are concave (≤), eˣ is convex (≥).")
TW(9, "B", True, "X is exponential with mean 10.", "g(x) = e^(1/(1 + x)) is convex for x ≥ 0.", "Jensen: E[g(X)] ≥ g(10) = e^(1/11), option B.")
TW(10, "B", near(1 / integ(lambda u: u, 0, 1), 2), "∫₀^∞ (1 + x)⁻³ dx = 1/2, so k = 2.", "x²f(x) behaves like 2/x for large x, and ∫ 2/x dx diverges.", "So E(X²) and the variance are infinite: B.")
TW(11, "D", F(3, 4) == 3 * F(1, 4) and F(3, 5) - F(9, 16) == F(3, 80), "|X| has density 3x² on (0, 1).", "E|X| = 3/4 and E|X|² = 3/5.", "Var = 3/5 − 9/16 = 3/80: D.")
TW(12, "C", True, "10^X > 1 exactly when X > 0.", "P(X > 0) = 1 − e^(−1) = (e − 1)/e: C.")
TW(13, "A", F(16, 100) * F(5, 4) + F(36, 100) * 5, "Var(X) = 5/4 and Var(Y) = 5.", "Var(Z) = 0.16 × 1.25 + 0.36 × 5 = 0.2 + 1.8 = 2: A.")
TW(14, "B", F(1, 2), "The density is symmetric about 1.5: a rise on 0–1, flat on 1–2, a fall on 2–3.", "So P(X > 1.5) = 1/2: B. The value of a is not needed.")
TW(15, "D", 1 - F(3, 5), "Include the jump at 2: P(2 ≤ X < 4) = F(4−) − F(2−).", "F(4−) = 1 and F(2−) = 3/5.", "1 − 3/5 = 2/5: D.")
TW(16, "B", F(3, 4) * 2 * (1 - F(1, 3)) == 1 and F(4, 3) * 2 * (1 + F(1, 3)) != 1, "All four are non-negative, so check the area.", "(a) 1/2. (b) (3/4)(2 − 2/3) = 1. (c) 64/3. (d) (4/3)(2 + 2/3) = 32/9.", "Only (b) is 1: B.")
TW(17, "D", near(1 - math.exp(-(4 * math.log(2) ** 0.5) ** 2 / 16), 0.5), "F(x) = 1 − e^(−x²/16).", "Set F(m) = 1/2: m²/16 = ln 2.", "m = 4√(ln 2): D.")
TW(18, "C", 6, "E(Xʳ) = ∫₂^∞ 896 x^(r − 8) dx.", "It converges only if r − 8 < −1, that is r < 7.", "Highest whole number: 6, option C.")
TW(19, "B", True, "X is uniform on (0, l). Given X < l/2 it is uniform on (0, l/2).", "E(e^X | X < l/2) = (2/l)∫₀^(l/2) eˣ dx.", "= (2/l)(e^(l/2) − 1): B.")
tri = integ(lambda x: x * math.exp(0.7 * x), 0, 1, 20000) + integ(lambda x: (2 - x) * math.exp(0.7 * x), 1, 2, 20000)
TW(23, "B", near(tri, ((math.exp(0.7) - 1) / 0.7) ** 2), "This triangle on (0, 2) is the density of U₁ + U₂, two independent U(0, 1).", "Each has MGF (eᵗ − 1)/t.", "Multiply: ((eᵗ − 1)/t)², option B.")
TW(24, "C", F(49, 16) + F(25, 16), "M(t) = (3/4 + eᵗ/4)², so X ~ Binomial(2, 1/4).", "E(2^X) = M(ln 2) = 25/16 and E(4^X) = M(ln 4) = 49/16.", "E[Y² + Y] = 74/16 = 37/8: C.")
TW(26, "B", True, "X is uniform on [2, 10].", "A linear map with a > 0 keeps it uniform and moves the ends to 2a + b and 10a + b: B.")
TW(27, "D", F(1, 6), "Given X > 6, X is uniform on (6, 12), of length 6.", "The event leaves (6, 7), of length 1.", "1/6: D.")
TW(28, "D", F(1, 3) if 6 * F(1, 2) == 3 else 0, "This is Beta(2, 2), so k = 6.", "E(1/X) = 6∫₀¹(1 − x) dx = 3.", "Harmonic mean = 1/E(1/X) = 1/3: D.")
lam = 3**0.5
pois = lambda k: math.exp(-lam) * lam**k / math.factorial(k)
TW(29, "A", near(pois(2), 2 * pois(4) + 20 * pois(6)), "Cancel e^(−λ)λ²: 1/2 = λ²/12 + λ⁴/36.", "With t = λ²: t² + 3t − 18 = 0, so t = 3 and λ = √3.", "Poisson skewness = 1/√λ = 1/√(√3): A.")
TW(30, "C", F(sum(x * (2 * x + 3) for x in (1, 2, 3)), 21), "The number of k ≤ 3 with X ≥ k is X itself, so Z = X.", "E(X) = (1 × 5 + 2 × 7 + 3 × 9)/21 = 46/21: C.")

# ===================== day 6 and day 7 quizzes =====================
A, B, C_ = (lambda w: w[0] >= 5), (lambda w: sum(w) == 7), (lambda w: sum(w) == 8)
ind = lambda e, f: P(lambda w: e(w) and f(w), D2) == P(e, D2) * P(f, D2)
S("day-6-quiz-solution-q001", "B", ind(A, B) and not ind(A, C_), "P(A) = 1/3, P(B) = 6/36, P(C) = 5/36.", "A ∩ B = {(5, 2), (6, 1)}: 2/36 = (1/3)(6/36), so independent.", "A ∩ C = {(5, 3), (6, 2)}: 2/36 against (1/3)(5/36), so not independent.", "B.")
done = lambda pos: next(k for k in range(8) if sum(p <= k for p in pos) == 3 or sum(p > k for p in pos) == 7 - k)
S("day-6-quiz-solution-q003", "B", P(lambda c: done(c) == 4, list(itertools.combinations(range(1, 8), 3))), "Equally likely positions for the 3 defectives: C(7, 3) = 35.", "Third defective at inspection 4: the other two are among the first 3, C(3, 2) = 3 ways.", "Or the first 4 are all good, so the last 3 must be defective: 1 way.", "4/35: B.")
S("day-6-quiz-solution-q004", "C", P(lambda w: w[1] % w[0] == 0, D2), "For first roll x, the multiples of x up to 6 number ⌊6/x⌋.", "6 + 3 + 2 + 1 + 1 + 1 = 14.", "14/36 = 7/18: C.")
S("day-7-quiz-solution-q001", "B", 4 * F(5, 6) * 36, "Throws until the 4th success: the sum of 4 independent geometric waits with p = 1/6.", "Each has variance (1 − p)/p² = (5/6) × 36 = 30.", "4 × 30 = 120: B.")
S("day-7-quiz-solution-q002", "B", F(1, 2), "Let the parts be n + d and n − d: the product is n² − d².", "n² − d² ≥ (3/4)n² means |d| ≤ n/2.", "d is uniform on (−n, n), so the probability is n/(2n) = 0.50: B.")
S("day-7-quiz-solution-q004", "B", 1 - (F(33, 100) + F(42, 100) - F(12, 100)), "P(either) = 0.33 + 0.42 − 0.12 = 0.63.", "Neither = 1 − 0.63 = 0.37: B.")
S("day-7-quiz-solution-q005", "C", F(3, 5) * 1 / (F(3, 5) * 1 + F(2, 5) * 4), "Women : men = 3 : 2, and tall rates 1% : 4%.", "Tall women : tall men = 3 × 1 : 2 × 4 = 3 : 8.", "P(woman | tall) = 3/11: C.")

# ===================== probability_probability_assignment_315 =====================
C = math.comb
fac = math.factorial
D3 = list(itertools.product(range(1, 7), repeat=3))
binp = lambda n, k, p: C(n, k) * p**k * (1 - p) ** (n - k)
atleast = lambda n, k, p: sum(binp(n, j, p) for j in range(k, n + 1))
any_of = lambda ps: 1 - math.prod(1 - p for p in ps)
one_of = lambda ps: sum(p * math.prod(1 - r for j, r in enumerate(ps) if j != i) for i, p in enumerate(ps))
h = F(1, 2)


def A(k, L, val, *steps):
    S(f"probability-assignment-315-q{k:03d}", L, val, *steps)


A(1, "D", h * h == F(1, 4), "P(A) = 1/2, P(B) = 1/2, and both happen only in HT: P(A ∩ B) = 1/4.", "1/4 = 1/2 × 1/2, so they are independent; HT is possible, so they are not exclusive.", "No option says independent alone: D.")
A(2, "A", F(13, 52) * F(4, 52) == F(1, 52), "P(A) = 13/52, P(B) = 4/52, P(A ∩ B) = 1/52.", "(13/52)(4/52) = 1/52, so they are independent: A.")
A(3, "B", F(2, 3) + F(1, 4) + F(1, 6) > 1, "Exclusive events: the probabilities add, and the total cannot pass 1.", "8/12 + 3/12 + 2/12 = 13/12 > 1, so the statement is false: B.")
A(4, "B", True, "Always: P(A₁ ∪ A₂) = 1 − P(A₁ᶜ ∩ A₂ᶜ).", "Compare: P(A₁ᶜ ∩ A₂ᶜ) = P(A₁ᶜ)P(A₂ᶜ).", "The complements are independent, so the events are too: B.")
A(5, "B", all(all(x >= 0 for x in ((1 - 3 * p) / 2, (1 + 4 * p) / 3, (1 + p) / 6)) == (-F(1, 4) <= p <= F(1, 3)) and (1 - 3 * p) / 2 + (1 + 4 * p) / 3 + (1 + p) / 6 == 1 for p in (F(j, 60) for j in range(-90, 90))),
  "The three add to 1 for every p, so only the signs matter.", "1 − 3p ≥ 0 gives p ≤ 1/3; 1 + 4p ≥ 0 gives p ≥ −1/4; 1 + p ≥ 0 gives p ≥ −1.", "Together: [−1/4, 1/3], option B.")
A(6, "C", [p for p in (F(j, 12) for j in range(13)) if p == p * p] == [0, 1], "A ∩ A = A, so independence says P(A) = P(A)².", "p(1 − p) = 0, so p = 0 or 1: C.")
A(7, "D", True, "P(C) = 0 makes every intersection with C have probability 0.", "The product with P(C) is also 0, so A, C and B, C are independent.", "A, B are given independent and the triple product is 0 = 0: D.")
A(8, "B", F(1, 7), "365 = 52 × 7 + 1: 52 Sundays for certain and one extra day.", "The extra day is a Sunday with probability 1/7: B.")
A(9, "D", F(1, fac(3)), "3! = 6 ways to fill the envelopes.", "Only one has every letter right: 1/6, option D.")
A(10, "B", F(2, 8), "Alternating sequences: HTH and THT.", "2 of 8: 1/4, option B.")
A(11, "A", F(C(88, 3), C(90, 5)), "Ticket 15 is among the 5 drawn: 5/90.", "Then 89 is among the other 4: 4/89.", "(5/90)(4/89) = 2/801: A.")
A(12, "D", 1 - F(C(3, 2), C(6, 2)), "Complement: the minimum is 4 or more, so both come from {4, 5, 6}.", "C(3, 2)/C(6, 2) = 3/15.", "1 − 1/5 = 4/5: D.")
A(13, "A", True, "Batsmen: C(8, 6) ways. Bowlers: C(7, 5) ways.", "The choices are made together, so multiply, and divide by C(15, 11): A.")
A(14, "B", P(lambda w: sum(w) == 8, D2), "Sum 8: (2, 6), (3, 5), (4, 4), (5, 3), (6, 2).", "5/36: B.")
A(15, "B", F(9, C(6, 2)), "Pairs: C(6, 2) = 15.", "One of each: 3 × 3 = 9.", "9/15 = 3/5: B.")
A(16, "C", F(sum(math.isqrt(k) ** 2 == k for k in range(1, 101)), 100), "Squares up to 100: 1², …, 10², ten of them.", "10/100 = 1/10: C.")
A(17, "D", F(C(5, 3), C(16, 3)), "White triples: C(5, 3) = 10.", "All triples: C(16, 3) = 560.", "10/560 = 1/56: D.")
A(18, "A", P(lambda w: 6 in w, D2), "No six: (5/6)² = 25/36.", "At least one: 1 − 25/36 = 11/36, option A.")
f5 = [w for w in D2 if 5 in w]
A(21, "C", P(lambda w: sum(w) >= 10, f5), "At least one 5: 11 outcomes.", "Of these, sum ≥ 10: (5, 5), (5, 6), (6, 5).", "3/11: C.")
A(22, "B", F(fac(4) * fac(3), fac(7)), "Four boys and three girls alternate only as B G B G B G B.", "Ways: 4! × 3! = 144, out of 7! = 5040.", "144/5040 = 1/35: B.")
repair("probability-assignment-315-q022", "7! counts queue orders of people, not gender orders", lambda q: q.__setitem__("explanation", q["explanation"].replace("equally likely gender orders", "equally likely queue orders")))
A(23, "C", P(lambda w: w[0] == 1, D2), "The second die does not matter.", "One face of six: 1/6, option C.")
A(24, "C", F(15 * 15, C(30, 2)), "15 even and 15 odd; an odd sum needs one of each.", "Fix the first number: 15 of the other 29 have the opposite parity.", "15/29: C.")
A(25, "C", 1 - F(C(10, 3), C(20, 3)), "The product is odd only if all three are odd.", "C(10, 3)/C(20, 3) = 120/1140 = 2/19.", "Even: 1 − 2/19 = 17/19, option C.")
A(26, "B", P(lambda w: sum(w) == 7, D2), "For each first die, one second die gives 7.", "6 outcomes: 6/36, option B.")
pr = [k for k in range(2, 21) if all(k % d for d in range(2, k))]
A(27, "A", F(C(len(pr), 2), C(20, 2)), "Primes up to 20: 2, 3, 5, 7, 11, 13, 17, 19, eight of them.", "(8/20)(7/19) = 56/380 = 14/95: A.")
A(28, "C", P(lambda w: sum(w) > 7, D2), "Sums 8 to 12 have 5 + 4 + 3 + 2 + 1 = 15 outcomes.", "15/36 = 5/12: C.")
A(29, "C", P(lambda w: sum(w) == 9, D2), "Sum 9: (3, 6), (4, 5), (5, 4), (6, 3).", "4/36 = 1/9: C.")
A(30, "C", F(1, 6), "Six equally likely faces, one of them a 5.", "1/6: C.")
A(31, "B", F(4, 6), "Greater than 2: 3, 4, 5, 6.", "4/6 = 2/3: B.")
A(32, "B", P(lambda w: sum(w) >= 9, D2), "Sums 9 to 12 have 4 + 3 + 2 + 1 = 10 outcomes.", "10/36 = 5/18: B.")
A(33, "D", F(C(26, 3), C(52, 3)), "Draw one by one: (26/52)(25/51)(24/50).", "= (1/2)(25/51)(12/25) = 6/51 = 2/17: D.")
A(34, "B", P(lambda w: sum(w) in (5, 6), D2), "Sum 5 has 4 outcomes and sum 6 has 5.", "9/36 = 1/4: B.")
A(35, "C", F(C(37, 2), C(38, 3)) == F(3, 38), "You are in, so choose the other 2 from 37: C(37, 2).", "Divide by C(38, 3): C.", "Check: it equals 3/38.")
A(36, "B", F(6, 36), "Whatever the first die shows, the second must match it.", "1/6: B.")
A(37, "B", F(5, 8), "5 black out of 8 balls.", "5/8: B.")
A(38, "C", P(lambda w: sum(w) % 4 == 0, D2), "Sums 4, 8 and 12 have 3, 5 and 1 outcomes.", "9/36 = 1/4: C.")
A(39, "B", True, "The impossible event contains no outcome.", "P(∅) = 1 − P(whole space) = 1 − 1 = 0: B.")
A(40, "B", True, "A and A̅ are disjoint and together make the whole space.", "So their probabilities add to 1: B.", "D fails when P(A) = 0, since then P(A̅) = 1.")
A(41, "A", F(3 * 4 * 5, C(12, 3)), "One of each colour: 3 × 4 × 5 = 60.", "All triples: C(12, 3) = 220.", "60/220 = 3/11: A.")
A(42, "D", F(sum((10 * a + b) % 4 == 0 for a in range(1, 6) for b in range(1, 6)), 25), "25 two-digit numbers.", "Divisible by 4: 12, 24, 32, 44, 52.", "5/25 = 1/5, not listed: D.")
A(43, "B", 2 - F(65, 100) - F(15, 100), "Complements: 0.35 and 0.85.", "Sum = 1.2: B.")
A(44, "A", F(C(4, 2) * C(5, 2), C(9, 4)), "2 of 4 children and 2 of the 5 adults: 6 × 10 = 60.", "All groups: C(9, 4) = 126.", "60/126 = 10/21: A.")
vow = lambda s: F(sum(c in "AEIOU" for c in s), len(s))
A(45, "C", vow("PROBABILITY"), "11 letters.", "Vowels: O, A, I, I.", "4/11: C.")
A(46, "B", F(1, 365) ** 2 == F(1, 133225), "The first person can have any day.", "Each of the other two matches it with probability 1/365.", "(1/365)²: B.")
A(47, "B", F(100, C(20, 2)), "An odd sum needs one odd and one even number.", "Fix the first: 10 of the other 19 have the opposite parity.", "10/19: B.")
A(48, "B", 1 - F(1, 25), "Whatever A picks, B matches with probability 1/25.", "No prize: 24/25, option B.")
E_, F_ = {1, 2}, {1, 3}
A(49, "D", len(E_) <= len(F_) and bool(E_ & F_) and not E_ <= F_ and not F_ <= E_ and not ({1, 2, 3, 4} - E_) <= ({1, 2, 3, 4} - F_), "An implication between events means one contains the other; probabilities alone cannot show that.",
  "Try four equally likely points with E = {1, 2} and F = {1, 3}.", "The conditions hold, but neither contains the other, and Eᶜ is not inside Fᶜ: D.")
A(50, "C", vow("KURUKSHETRAUNIVERSITY"), "11 + 10 = 21 letters.", "Vowels: U, U, E, A and U, I, E, I, eight in all.", "8/21: C.")
A(51, "B", F("POSSESSIVE".count("S"), 10), "10 letters, with S four times.", "4/10: B.")
A(52, "B", F(400, C(40, 2)), "An odd sum needs one odd and one even number.", "Fix the first: 20 of the other 39 have the opposite parity.", "20/39: B.")
A(53, "B", P(lambda w: sum(w) in (2, 3, 5, 7, 11), D2), "Prime totals 2, 3, 5, 7, 11 have 1, 2, 4, 6, 2 outcomes.", "15/36 = 5/12: B.")
A(54, "A", F(12, 20), "12 good pencils out of 12 + 6 + 2 = 20.", "12/20 = 3/5: A.")
A(55, "B", F(C(8, 3), C(10, 3)), "The 7 white balls leave 8 gaps, counting the ends.", "Put the 3 black balls in different gaps: C(8, 3) = 56.", "56/C(10, 3) = 56/120 = 7/15: B.")
A(56, "C", F(0), "No change wanted from the first nine means all nine paid with one-rupee coins.", "So the cashier has nine coins when the 10th child comes.", "Even a two-rupee coin can then be changed, so the probability is 0: C.")
A(57, "B", F(fac(3) * fac(4) * fac(3) * fac(2), fac(9)), "Tie each denomination into a block: 3! orders of the blocks.", "Inside the blocks: 4! × 3! × 2!.", "1728/9! = 1/210: B.")
A(58, "C", F(2 * 8 * 7, C(64, 2)), "Adjacent pairs: 8 × 7 across and 8 × 7 down, 112.", "All pairs: C(64, 2) = 2016.", "112/2016 = 1/18: C.")
A(59, "B", all(F(sum(abs(a - b) == 2 for a in range(n) for b in range(n)), n * (n - 1)) == F(2 * (n - 2), n * (n - 1)) for n in (3, 4, 9)), "A and B take places i and i + 2: n − 2 choices of i, and 2 orders.", "All ordered places: n(n − 1).", "2(n − 2)/[n(n − 1)]: B.", "Check n = 3: 2/6 = 1/3.")
A(60, "B", True, "First end ten-paise: n/(m + n).", "Other end too: (n − 1)/(m + n − 1).", "Multiply: B.")
A(61, "A", binp(12, 3, F(1, 3)) == F(110, 9) * F(2, 3) ** 10, "Each ball goes to box 1 with probability 1/3: Binomial(12, 1/3).", "P(3) = C(12, 3)(1/3)³(2/3)⁹ = (220/27)(2/3)⁹.", "= (110/9)(2/3)¹⁰: A.")
A(62, "A", F(2 * fac(6) ** 2, fac(12)), "Two patterns: a boy first or a girl first.", "Each has 6! × 6! seatings.", "2(6!)²/12! = 2/C(12, 6) = 2/924 = 1/462: A.")
A(63, "C", 1 - F(9, C(10, 2)), "The two I's take 2 of 10 places: C(10, 2) = 45 pairs.", "Adjacent pairs: 9, so P(together) = 1/5.", "Apart: 4/5, option C.")
A(64, "A", h, "The tosses are independent, so the first four tell nothing about the fifth.", "1/2: A.")
A(65, "A", P(lambda m: m[0] * m[3] - m[1] * m[2] > 0, list(itertools.product((0, 1), repeat=4))), "ad − bc > 0 needs ad = 1 and bc = 0.", "a = d = 1, and (b, c) is any pair except (1, 1): 3 cases.", "3/16: A.")
A(66, "A", 1 - F(C(8, 2), C(13, 2)), "Complement: both are men, C(8, 2)/C(13, 2) = 28/78.", "1 − 28/78 = 50/78 = 25/39: A.")
A(67, "A", 1 - F(C(67, 2), C(100, 2)), "33 multiples of 3 and 67 others.", "The product misses 3 only if both miss it: (67 × 66)/(100 × 99) = 0.4467.", "1 − 0.4467 = 0.55: A.")
A(68, "A", F(4, 7) * F(3, 6), "Digits 1, 2, 3, 4, 5, 6, 8 without repetition; the even ones are 2, 4, 6, 8.", "Only the two ends matter: (4/7)(3/6).", "= 2/7: A.")
A(69, "C", P(lambda w: sum(w) == 5, list(itertools.product(range(1, 5), repeat=3))), "4³ = 64 outcomes.", "Sum 5: orders of {1, 1, 3} give 3, and of {1, 2, 2} give 3.", "6/64 = 3/32: C.")
A(71, "B", F(6, 6 + 10), "Take 100 students: 60 girls and 40 boys.", "Mathematics: 6 girls and 10 boys.", "6/16 = 3/8: B.")
A(72, "B", all(1 - F(m - 1, C(m, 2)) == 1 - F(2, m) for m in (3, 5, 9)), "Adjacent pairs: m − 1 out of C(m, 2).", "P(together) = (m − 1)/[m(m − 1)/2] = 2/m.", "Not together: 1 − 2/m, option B.")
A(73, "A", F(sum((pow(7, m, 5) + pow(7, n, 5)) % 5 == 0 for m in range(1, 101) for n in range(1, 101)), 10**4), "Powers of 7 mod 5 repeat 2, 4, 3, 1, equally often.", "Whatever 7ᵐ leaves, exactly one of the four residues of 7ⁿ completes it to 5.", "1/4: A.")
A(74, "A", all(F((n - 1) * C(52 - n, 2), C(52, 4)) == F((n - 1) * (52 - n) * (51 - n), 50 * 49 * 17 * 13) for n in range(2, 51)), "Think of the 4 ace positions among 52: C(52, 4) sets.", "Second ace at n: one ace in the first n − 1 places and two in the last 52 − n.",
  "(n − 1)·C(52 − n, 2)/C(52, 4).", "C(52, 4) = 270725 = (50 × 49 × 17 × 13)/2, which gives A.")
A(75, "D", F(1, 1000), "If no code is repeated, the right one is equally likely to come at any of the 1000 trials.", "So P(success at trial k) = 1/1000 for every k.", "Not listed: D.")
A(76, "B", F(C(8, 3), C(10, 3)), "The 7 white balls leave 8 gaps.", "Black balls in 3 different gaps: C(8, 3) = 56.", "56/120 = 7/15: B.")
A(77, "D", F(2 * 3 * 4, C(9, 3)), "One from each: 2 × 3 × 4 = 24.", "All triples: C(9, 3) = 84.", "24/84 = 2/7: D.")
A(78, "A", F(sum(set(c) in ({0, 1}, {2, 3}) for c in itertools.combinations(range(4), 2)), C(4, 2)), "Two tests are enough when both results are the same.", "Both faulty: (2/4)(1/3) = 1/6.", "Both good: (2/4)(1/3) = 1/6. The two untested machines must then be the faulty ones.", "The cases cannot happen together, so add: 1/6 + 1/6 = 1/3.")
nd = [int("".join(p)) for p in itertools.permutations("12345")]
A(79, "C", P(lambda k: k % 4 == 0, nd), "Only the last two digits matter: 5 × 4 = 20 equally likely endings.", "Divisible by 4: 12, 24, 32, 52.", "4/20 = 1/5: C.")
A(80, "B", True, "They can leave at floors 1 to 7, so there are 7⁵ ways.", "All different: 7 × 6 × 5 × 4 × 3 = 7P5.", "7P5/7⁵: B.")
dets = [a * d - b * c for a, b, c, d in itertools.product((0, 1), repeat=4)]
A(81, "D", dets.count(1) == dets.count(-1) == 3, "Positive: a = d = 1 and bc = 0, which gives 3 cases.", "Negative: b = c = 1 and ad = 0, which gives 3 cases.", "P(A) = P(B) = 3/16; the other 10 determinants are 0.")
A(82, "B", True, "x₂₀ is chosen and is in the middle.", "Two come from the 19 below and two from the 30 above.", "C(19, 2)·C(30, 2)/C(50, 5): B.")
A(83, "C", F(fac(6), 8) * F(1, 4) ** 4 * F(1, 4) == F(90, 2**10), "Chances per draw: heart 1/4, diamond 1/4, black 1/2.", "Orders: 6!/(2! 2! 2!) = 90.", "90(1/4)²(1/4)²(1/2)² = 90/2¹⁰: C.")
A(84, "B", sum(C(26, j) ** 2 for j in range(1, 27)) == C(52, 26) - 1 and sum(C(52, j) for j in range(2, 53, 2)) == 2**51 - 1, "Even-sized, non-empty sets: 2⁵¹ − 1.", "Half red, half black: Σ C(26, j)² for j = 1, …, 26.", "Σ C(26, j)² from j = 0 is C(52, 26); drop j = 0 to get C(52, 26) − 1.", "The ratio is B.")
A(85, "C", all(F(C(n, 2) + C(2 * n, 2), C(3 * n, 2)) == F(5 * n - 3, 3 * (3 * n - 1)) for n in (1, 2, 5)), "A square leaves 0 mod 3 for a multiple of 3, and 1 otherwise.", "So both numbers are multiples (n of them) or both are not (2n of them).", "[C(n, 2) + C(2n, 2)]/C(3n, 2) = n(5n − 3)/[3n(3n − 1)].", "= (5n − 3)/[3(3n − 1)]: C.")
A(86, "D", F(C(12, 2) * (2**6 - 2), 12**6) == F(341, 12**5), "Choose the two months: C(12, 2) = 66.", "Spread 6 people over both, neither empty: 2⁶ − 2 = 62.", "66 × 62/12⁶ = 341/12⁵: D.")
A(87, "A", all(math.prod(F(n - k, 2 * (n - k) - 1) for k in range(n)) == F(2**n, C(2 * n, n)) for n in (1, 2, 5)), "Write the 2n draws in order: C(2n, n) equally likely colour patterns.", "Each pair must be WR or RW: 2ⁿ patterns.", "2ⁿ/C(2n, n): A.", "Check n = 1: 2/2 = 1.")
A(88, "B", 1 - F(C(9, 3), C(15, 3)), "Complement: all three are vitamins.", "C(9, 3)/C(15, 3) = 84/455 = 12/65.", "1 − 12/65 = 53/65: B.")
six = [w for w in itertools.product(range(3), repeat=6) if len(set(w)) == 3]
A(89, "B", P(lambda w: all(w.count(b) == 2 for b in range(3)), six), "No box empty: 3⁶ − 3 × 2⁶ + 3 = 540.", "Two in each: 6!/(2! 2! 2!) = 90.", "90/540 = 1/6: B.")
A(90, "A", F(3, 4) * F(2, 3), "Taking the selections as independent, multiply the failures.", "(3/4)(2/3) = 1/2: A.")
A(91, "B", P(lambda w: len(set(w)) == 2, D3), "Value of the pair: 6. Other value: 5. Which die is odd one out: 3.", "90/216 = 5/12: B.")
A(92, "D", F(C(7, 2) * (2**4 - 2), 7**4), "Pick 2 teachers: 21. Share 4 papers so that both get some: 2⁴ − 2 = 14.", "21 × 14/7⁴ = 294/2401 = 6/49.", "Not listed: D.")
A(98, "D", P(lambda w: w[0] <= w[1], D2), "Ties: 6. The other 30 split evenly, 15 each way.", "A ≤ B: (15 + 6)/36 = 7/12, option D.")
A(100, "B", F(2 + 1 + 1, 9), "Weights: odd faces 1 each, even faces 2 each, total 9.", "Primes 2, 3, 5: 2 + 1 + 1 = 4.", "4/9: B.")
A(101, "A", P(lambda w: sum(w) == 0, list(itertools.product((1, -1, 2, -2, 0, 3), repeat=3))), "Sets with sum 0: {0, 0, 0}, {0, 1, −1}, {0, 2, −2}, {1, 1, −2}, {−1, −1, 2}, {3, −1, −2}.", "Orders: 1 + 6 + 6 + 3 + 3 + 6 = 25.", "25/216: A.")
diag = 2 * (2 * sum(C(k, 4) for k in range(4, 8)) + C(8, 4))
check("q102 diagonal count", diag == 364)
A(102, "A", F(diag, C(64, 4)), "One direction has diagonals of length 4, 5, 6, 7 (two of each) and one of 8.", "Choices: 2(1 + 5 + 15 + 35) + 70 = 182.", "Two directions: 364.", "364/C(64, 4) = 364/635376 = 13/22692: A.")
A(103, "A", P(lambda w: w[0] == w[1], list(itertools.product("CHOICE", "CHANCE"))), "Common letters: C (2 and 2), H (1 and 1), E (1 and 1).", "Matching pairs: 4 + 1 + 1 = 6.", "6/36 = 1/6: A.")
A(104, "A", all(sum(C(n, k) ** 2 for k in range(n + 1)) == C(2 * n, n) and F(math.prod(range(1, 2 * n, 2)), 2**n * fac(n)) == F(C(2 * n, n), 4**n) for n in (1, 3, 6)), "Pairs of subsets: 2ⁿ × 2ⁿ = 2²ⁿ.", "Same size: Σ C(n, k)² = C(2n, n).", "C(2n, n)/2²ⁿ: A.", "C is the same number in another form; A is the keyed one.")
A(105, "B", F(1, 4), "Divisible by 5 means the last digit is 5.", "Each of the 4 digits is equally likely to be last: 1/4, option B.")
A(106, "B", True, "Each of m passengers picks one of n floors: nᵐ.", "All different: n(n − 1)… = nPm.", "nPm/nᵐ: B.")
A(107, "B", True, "Complement: every person gets exactly one object.", "10! ways out of 10¹⁰.", "1 − 10!/10¹⁰ = (10¹⁰ − 10!)/10¹⁰: B.")
A(108, "B", F(C(41, 3), C(52, 4)), "First ace at place 11, so the other 3 aces are in the last 41 places.", "C(41, 3)/C(52, 4) = 10660/270725.", "= 164/4165: B.")
A(109, "C", P(lambda w: all(a != i for i, a in enumerate(w)), list(itertools.permutations(range(5)))), "Derangements of 5: 5!(1/2! − 1/3! + 1/4! − 1/5!) = 60 − 20 + 5 − 1 = 44.", "44/120 = 11/30: C.")
A(110, "D", F(fac(3) * fac(4), fac(7)), "Round a table: 7! arrangements.", "Seat the men, 3! ways; the ladies fill the 4 gaps, 4! ways.", "144/5040 = 1/35: D.")
A(111, "A", F(sum(pow(33, n, 10) == 3 for n in range(1, 401)), 400), "Units digits of 33ⁿ repeat 3, 9, 7, 1.", "One in four is 3: 1/4, option A.")
A(112, "C", P(lambda s: 4 in s and all(b - a > 1 for a, b in zip(s, s[1:])), list(itertools.combinations(range(1, 8), 3))), "Seat 4 is taken, so 3 and 5 are empty.", "One person sits in {1, 2} and one in {6, 7}: 2 × 2 = 4.", "4/C(7, 3) = 4/35: C.")
A(114, "C", True, "April has 30 days: 30¹⁰ birthday lists.", "All different: 30P10.", "At least two the same: (30¹⁰ − 30P10)/30¹⁰, option C.")
A(115, "A", F(12, 51) * F(11, 50) * F(10, 49) == F(44, 85 * 49), "The first card can be anything.", "The other three match its suit: (12/51)(11/50)(10/49).", "= 44/4165 = 44/(85 × 49): A.")
A(116, "B", P(lambda s: s[0] * s[1] == s[2], list(itertools.combinations(range(1, 11), 3))), "Sets: {2, 3, 6}, {2, 4, 8}, {2, 5, 10}.", "A 1 would force two equal numbers.", "3/C(10, 3) = 3/120 = 1/40: B.")
A(117, "C", h**2, "Closer to the centre: r < R − r, so r < R/2.", "Area ratio (1/2)² = 1/4: C.")
A(118, "B", h * F(1, 3) == F(1, 6) and h * F(2, 3) == F(1, 3), "pq = 1/6 and (1 − p)(1 − q) = 1/3.", "Expand: p + q = 1 + 1/6 − 1/3 = 5/6.", "Sum 5/6 and product 1/6: 1/2 and 1/3, option B.")
A(119, "B", F(6, 11), "Odds against 6 : 5 means 6 parts fail and 5 parts happen.", "6/11: B.")
A(120, "C", F(4, 9), "Odds in favour 4 : 5 means 4 parts happen and 5 fail.", "4/9: C.")
A(121, "C", F(52 - 16, 16) == F(9, 4), "Winning cards: 13 + 4 − 1 = 16.", "Losing cards: 36.", "Odds against = 36 : 16 = 9 : 4, option C.")
A(122, "C", any_of([F(2, 7), F(6, 11)]), "First: 2/7. Second, odds against 5 : 6, so 6/11.", "Neither: (5/7)(5/11) = 25/77.", "At least one: 52/77, option C.")
A(123, "B", F(1, 3) + F(1, 4) + F(1, 5), "Odds in favour 1 : 2, 1 : 3, 1 : 4 give 1/3, 1/4, 1/5.", "Only one horse can win, so add.", "20/60 + 15/60 + 12/60 = 47/60: B.")
A(124, "B", one_of([F(5, 13), F(3, 7)]), "Survival: 5/13 and 3/7.", "Exactly one: (5/13)(4/7) + (8/13)(3/7) = 20/91 + 24/91.", "= 44/91: B.")
A(125, "D", F(3, 5) * F(2, 3) == F(2, 5), "Let the other have probability p. Then p + 2p/3 = 1, so p = 3/5.", "Odds in favour = 3 : 2, option D.")
A(126, "B", all((1 - F(2, n - 1)) / F(2, n - 1) == F(n - 3, 2) for n in (4, 7, 10)), "Fix one person. The other has n − 1 seats, 2 of them adjacent.", "P(together) = 2/(n − 1), and apart = (n − 3)/(n − 1).", "Odds against = (n − 3) : 2, option B.")
A(127, "C", one_of([F(1, 3), F(2, 7), F(3, 8)]), "Solving: 1/3, 2/7, 3/8. Failing: 2/3, 5/7, 5/8.", "Exactly one: (1 × 5 × 5 + 2 × 2 × 5 + 2 × 5 × 3)/168 = 75/168.", "= 25/56: C.")
A(128, "C", F(3, 4) - F(2, 3) == F(1, 12), "P(A) = 2/3 and P(A ∪ B) = 3/4.", "B must supply the part outside A: at least 3/4 − 2/3 = 1/12.", "B lies inside A ∪ B: at most 3/4.", "1/12 ≤ P(B) ≤ 3/4: C.")
q3 = F(1, 3)
A(129, "A", (1 - q3**2) / q3**2 == ((1 - q3) / q3) ** 3, "Let the second be q and the first q².", "(1 − q²)/q² = [(1 − q)/q]³ gives q(1 + q) = (1 − q)².", "q + q² = 1 − 2q + q², so q = 1/3.", "The chances are 1/9 and 1/3: A.")
A(130, "C", True, "P(A + B) = P(A) + P(B) − P(AB).", "Exclusive: P(AB) = 0, so P(A) + P(B): C.")
A(131, "A", 2 * F(7, 8) / 3, "P(A ∪ B) + P(A ∩ B) = P(A) + P(B) = 7/8.", "With P(A) = 2P(B): 3P(B) = 7/8, so P(B) = 7/24.", "P(A) = 7/12: A.")
A(132, "D", F(C(5, 2) + C(4, 2), C(9, 2)), "Same colour: C(5, 2) + C(4, 2) = 16.", "All pairs: C(9, 2) = 36.", "16/36 = 48/108: D.")
A(133, "B", F(sum(bool({d, (d + 1) % 7} & {4, 5}) for d in range(7)), 7), "366 = 52 × 7 + 2: two consecutive extra days.", "Pairs with a Friday or Saturday: Thu–Fri, Fri–Sat, Sat–Sun.", "3/7: B.")
A(134, "D", F(1), "Good and defective cover all 16 articles.", "10/16 + 6/16 = 1 = 64/64: D.")
A(135, "B", 1 - (F(21, 100) + F(49, 100) - F(16, 100)), "P(either) = 0.21 + 0.49 − 0.16 = 0.54.", "Neither: 0.46, option B.")
A(136, "B", F(sum(k % 5 == 0 or k % 7 == 0 for k in range(1, 31)), 30), "Multiples of 5: 6. Multiples of 7: 4. Both would need 35.", "10/30 = 1/3: B.")
A(137, "A", h, "P(A ∪ B) = 2x − 1/3, and it is also 1 − 1/3 = 2/3.", "2x = 1, so x = 1/2: A.")
A(139, "B", F(2, 52), "Two different cards qualify.", "2/52 = 1/26: B.")
A(140, "A", True, "P(A + B) = P(A) + P(B) − P(A ∩ B).", "Independent: P(A ∩ B) = P(A)P(B), which gives A.")
A(141, "B", F(1, 6) + F(2, 3) - F(5, 6) == 0, "P(A) = 1 − P(Aᶜ) = 1 − 5/6 = 1/6.", "By the addition rule P(A ∩ B) = P(A) + P(B) − P(A ∪ B) = 1/6 + 2/3 − 5/6 = 0.", "The two events cannot occur together: mutually exclusive.")
A(142, "C", 2 - (F(3, 5) + F(1, 5)), "P(A) + P(B) = P(A ∪ B) + P(A ∩ B) = 3/5 + 1/5 = 4/5.", "Complements: 2 − 4/5 = 6/5, option C.")
A(143, "B", True, "P(A ∪ B) = P(A) + P(B) − P(A ∩ B), and the last term is at least 0.", "So P(A ∪ B) ≤ P(A) + P(B): B.")
A(144, "C", F(2, 3) + h - F(5, 6) == F(2, 3) * h, "P(A ∩ B) = 2/3 + 1/2 − 5/6 = 1/3.", "P(A)P(B) = 1/3, so they are independent.", "The union is 5/6, not 1, so they are not exhaustive: C.")
A(145, "D", F(8, 12), "Black or red: 5 + 3 = 8 of 12.", "8/12 = 2/3: D.")
A(146, "C", F(4 + 13 - 1, 52), "4 queens and 13 hearts, with the queen of hearts counted twice.", "16/52 = 4/13: C.")
A(147, "D", F(3, 4) * F(4, 5) + F(1, 4) * h, "Wins the toss: (3/4)(4/5) = 3/5.", "Loses it: (1/4)(1/2) = 1/8.", "3/5 + 1/8 = 29/40: D.")
A(148, "C", True, "Aᶜ ∩ B is B with A ∩ B removed.", "y − z: C. (1 − x)y would need independence.")
A(149, "C", F(7, 10) - F(4, 10) + F(2, 10), "0.7 = 0.4 + P(B) − 0.2.", "P(B) = 0.5: C.")
A(150, "D", F(26 + 4 - 2, 52), "26 red cards and 4 queens, with 2 red queens counted twice.", "28/52 = 7/13: D.")
A(151, "A", F(7, 10) - F(4, 10), "Exclusive: 0.7 = 0.4 + x.", "x = 0.3 = 3/10: A.")
A(152, "C", F(4 + 13 - 1, 52), "4 kings and 13 spades, with the king of spades counted twice.", "16/52 = 4/13: C.")
A(153, "D", P(lambda w: sum(w) in (7, 12), D2), "Total 7: 6 outcomes. Total 12: 1.", "7/36: D.")
A(154, "B", F(2, 3) + F(1, 4) + F(1, 6) > 1, "Exclusive events: the probabilities add, and the total cannot pass 1.", "2/3 + 1/4 + 1/6 = 13/12 > 1.", "The statement is false: B.")
A(155, "C", True, "Adding the probabilities counts every overlap more than once.", "So the sum is at least P(union): C.", "Equality (A) needs the events to be disjoint.")
A(156, "A", F(40 + 25, 125), "Only Mathematics: 70 − 30 = 40. Only Statistics: 55 − 30 = 25.", "65/125 = 13/25: A.")
A(157, "B", F(6, 10) * F(7, 10) + F(4, 10) * F(3, 10), "Same statement: both true or both false.", "0.6 × 0.7 + 0.4 × 0.3 = 0.42 + 0.12 = 0.54: B.")
A(158, "C", P(lambda w: sum(w) in (3, 5, 11), D2), "Totals 3, 5, 11 have 2, 4, 2 outcomes.", "8/36 = 2/9: C.")
A(159, "C", F(C(3, 3) + C(4, 3), C(9, 3)), "All black: 1 way. All white: C(4, 3) = 4. All red: not possible.", "5/84: C.")
A(160, "A", F(2, 52), "The two of hearts and the two of diamonds: 2 cards.", "2/52 = 1/26: A.")
A(161, "C", F(C(7, 3) + C(7, 5), C(9, 5)), "Both in: C(7, 3) = 35. Neither in: C(7, 5) = 21.", "56/C(9, 5) = 56/126 = 4/9: C.")
A(162, "D", h / (1 - F(1, 4)), "A wins at once with probability 1/2, or the game restarts after two tails (1/4).", "p = 1/2 + p/4.", "p = 2/3: D.")
A(163, "D", True, "At most one is the opposite of both: 1 − P(A ∩ B), which is B.", "A lists its three disjoint parts.", "C: 2 − P(A) − P(B) + P(A ∪ B) − 1 = 1 − P(A ∩ B).", "All are equal: D.")
A(164, "A", F(2, 3) * F(3, 4) * F(4, 5), "Multiply the failures: (2/3)(3/4)(4/5).", "= 2/5: A.")
A(165, "A", one_of([h, F(1, 3), F(1, 4)]), "Only the first: (1/2)(2/3)(3/4) = 6/24.", "Only the second: (1/2)(1/3)(3/4) = 3/24. Only the third: (1/2)(2/3)(1/4) = 2/24.", "Sum = 11/24: A.")
A(166, "A", one_of([F(3, 4), F(4, 5)]), "They contradict when exactly one tells the truth.", "(3/4)(1/5) + (1/4)(4/5) = 3/20 + 4/20.", "= 7/20: A.")
A(167, "B", True, "Only one alive means exactly one dies.", "p(1 − q) + q(1 − p) = p + q − 2pq: B.")
wb = [F(3, 4), h, F(1, 4)]
A(168, "A", sum(math.prod(1 - r if j == i else r for j, r in enumerate(wb)) for i in range(3)), "White chances: 3/4, 1/2, 1/4. The black ball comes from one box.", "From box 1: (1/4)(1/2)(1/4) = 1/32. Box 2: (3/4)(1/2)(1/4) = 3/32. Box 3: (3/4)(1/2)(3/4) = 9/32.", "Sum = 13/32: A.")
M("probability-assignment-315-q169", "Tool: success = I and (II or III), so p[1 − (1 − q)/2] = p(1 + q)/2 = 1/2, that is p(1 + q) = 1.", tf=dict(A=False, B=False, C=True, D=True), A="1 × 2 = 2, not 1", B="(1/2)(3/2) = 3/4, not 1", C="1 × 1 = 1", D="any q in [0, 1] with p = 1/(1 + q)")
A(170, "D", F(2, 8), "Every ball is equally likely to be the third one drawn.", "2 of the 8 are red: 1/4, option D.")
A(171, "B", one_of([F(1, 3), F(2, 7), F(3, 8)]), "Solving: 1/3, 2/7, 3/8. Failing: 2/3, 5/7, 5/8.", "Exactly one: (25 + 20 + 30)/168 = 75/168.", "= 25/56: B.")
A(172, "A", 1 - (F(25, 100) + h - F(14, 100)), "P(either) = 0.25 + 0.50 − 0.14 = 0.61.", "Neither: 0.39, option A.")
A(173, "D", F(5 * 4 + 7 * 8, 144), "Both apples: (5/12)(4/12) = 20/144.", "Both oranges: (7/12)(8/12) = 56/144.", "Sum = 76/144: D.")
A(174, "C", True, "A ∩ (B ∪ C) = (A ∩ B) ∪ (A ∩ C).", "Add the two and subtract their overlap, A ∩ B ∩ C: C.")
A(175, "B", True, "Exactly one = P(A ∪ B) − P(A ∩ B).", "= P(A) + P(B) − 2P(A ∩ B): B.")
A(176, "D", True, "B splits into the part inside A and the part outside.", "Outside part: P(B) − P(A ∩ B), option D.")
M("probability-assignment-315-q177", "Tool: P(A ∪ B) = P(A) + P(B) − P(A ∩ B), with P(A ∪ B) ≤ 1.", tf=dict(A=True, B=True, C=True, D=False), A="P(A ∪ B) ≤ 1", B="P(A ∩ B) ≤ P(A)", C="the addition rule rearranged", D="the sign of P(A ∪ B) is wrong")
A(178, "C", F(4, 7), "Every ball is equally likely to be the second one drawn.", "4 of the 7 are white: 4/7, option C.")
A(179, "D", F(25, 100) - F(14, 100), "A outside B: 0.25 − 0.14 = 0.11.", "Not listed: D.")
A(180, "D", h, "A + B means A ∪ B; C is not needed.", "1/4 + 1/4 − 0 = 0.5: D.")
A(181, "A", True, "E₁ᶜ ∩ E₂ᶜ is the complement of E₁ ∪ E₂.", "The two cannot happen together, so the probability is 0.", "0 ≤ 1/4: A.")
A(182, "B", F(2, 52), "Every card is equally likely to be the ace of hearts.", "Two cards are drawn: 2/52 = 1/26, option B.")
A(183, "D", 2 - F(8, 10) - F(3, 10), "P(A) + P(B) = 0.8 + 0.3 = 1.1.", "Complements: 2 − 1.1 = 0.9, option D.")
A(185, "D", F(6, 10) * h, "Independent, so multiply the failures: 0.6 × 0.5.", "= 0.3: D.")
A(186, "C", 2 * h**3, "The second win at test 3 means exactly one win in tests 1 and 2, then a win.", "2 × (1/2)(1/2) × (1/2) = 1/4: C.")
A(187, "B", F(2, 5), "Every ball is equally likely to be the second one drawn.", "2 of the 5 are red: 2/5, option B.")
A(188, "A", any_of([h, F(1, 4), F(1, 6)]), "All fail: (1/2)(3/4)(5/6) = 15/48.", "Solved: 1 − 15/48 = 33/48, option A.")
A(189, "C", one_of([F(3, 4), h, F(1, 4)]), "Girl chances: 3/4, 1/2, 1/4. The one girl comes from one group.", "Group 1: (3/4)(1/2)(3/4) = 9/32. Group 2: (1/4)(1/2)(3/4) = 3/32. Group 3: (1/4)(1/2)(1/4) = 1/32.", "Sum = 13/32: C.")


def fix189(q):
    q["explanation"] = "The one girl can come from any of the three groups. The probabilities are (3/4)(1/2)(3/4)=9/32 for girl-boy-boy, (1/4)(1/2)(3/4)=3/32 for boy-girl-boy and (1/4)(1/2)(1/4)=1/32 for boy-boy-girl, totaling 13/32, option C."


repair("probability-assignment-315-q189", "it listed girl-boy-boy twice and left out boy-boy-girl; those numbers add to 21/32", fix189)
A(190, "A", F(6, 10) + F(4, 10) + h - F(2, 10) - F(3, 10) + F(2, 10) == F(12, 10), "P(A ∩ B) = 0.6 + 0.4 − 0.8 = 0.2. Let x = P(B ∩ C).", "P(A ∪ B ∪ C) = 1.5 − (0.2 + 0.3 + x) + 0.2 = 1.2 − x.", "1.2 − x ≥ 0.85 gives x ≤ 0.35.", "B ∩ C contains A ∩ B ∩ C, so x ≥ 0.2: A.")
fx = [sum(a == i for i, a in enumerate(w)) for w in itertools.permutations(range(3))]
check("q191 fixed points", [fx.count(k) for k in range(4)] == [2, 3, 0, 1])
M("probability-assignment-315-q191", "Tool: list the 3! = 6 matchings: P(E₀) = 1/3, P(E₁) = 1/2, P(E₂) = 0, P(E₃) = 1/6.", tf=dict(A=True, B=True, C=True, D=True), A="1/3 + 1/6 = 1/2", B="(1/3)(1/2) = 1/6", C="both are 0", D="1/3 + 1/2 + 1/6 = 1")
A(192, "A", 3 * F(1, 5) - F(1, 10), "A ∩ B is empty, so the triple intersection has probability 0.", "3/5 − 1/10 = 1/2: A.")
A(193, "B", F(12, 21), "Weights 1 to 6 add to 21.", "Even faces: 2 + 4 + 6 = 12.", "12/21 = 4/7: B.")
A(194, "B", F(2, 9) / (1 - F(4, 9)), "Success (5 or 6) has probability 1/3.", "Success on toss 2: (2/3)(1/3) = 2/9; each further pair of failures multiplies by 4/9.", "(2/9)/(1 − 4/9) = 2/5: B.")
A(195, "A", True, "Exactly one of A, B: P(A) + P(B) − 2P(A ∩ B) = p; likewise for the other two pairs.", "Add the three: 2[ΣP(A) − ΣP(A ∩ B)] = 3p, so the bracket is 3p/2.", "P(A ∪ B ∪ C) = 3p/2 + p² = (3p + 2p²)/2: A.")
A(196, "A", h / (1 - h * F(2, 3)), "Head at once: 1/2.", "Tail, then no 5 or 6: (1/2)(2/3) = 1/3, and it starts again.", "x = 1/2 + x/3, so x = 3/4: A.")
A(197, "A", F(1, 13) ** 2, "With replacement: (4/52)(4/52) = (1/13)².", "= 1/169: A.")
A(198, "A", 1 - F(C(12, 2), C(16, 2)), "The pack here has 16 cards, 12 of them not aces.", "No ace: (12/16)(11/15) = 11/20.", "At least one: 9/20, option A.")
A(199, "C", F(4, 52) * F(4, 51), "King first: 4/52. Then queen: 4/51.", "16/2652 = 4/663: C.")
A(201, "A", any_of([h, F(1, 3), F(1, 4)]), "All fail: (1/2)(2/3)(3/4) = 1/4.", "Solved: 3/4, option A.")
A(202, "B", h * F(1, 6), "Independent, so multiply: (1/2)(1/6).", "= 1/12: B.")
A(203, "C", h**2, "The first two are given as tails.", "Toss 5 happens only if tosses 3 and 4 are tails too: (1/2)² = 1/4, option C.")
A(204, "A", F(C(5, 4), C(20, 4)), "4 white from 5: C(5, 4) = 5.", "All: C(20, 4) = 4845.", "5/4845 = 1/969: A.")
A(205, "D", F(9 * 8, 19 * 18), "Even numbers from 1 to 19: nine.", "(9/19)(8/18) = 4/19: D.")
A(207, "C", F(1, 4) / h, "P(B | A) = P(A ∩ B)/P(A).", "(1/4)/(1/2) = 1/2: C.")
A(208, "C", F(1, 4) * F(1, 13), "With replacement: (13/52)(4/52) = (1/4)(1/13).", "= 1/52: C.")
A(209, "D", 1 - F(4, 5) ** 2, "No test on either day: (4/5)² = 16/25.", "At least one: 9/25, option D.")
A(210, "D", True, "Independence survives taking complements: A and B hold.", "Given F, E and its complement add to 1: C holds.", "All of these: D.")
A(211, "A", 1 - h**4, "No tail means four heads: 1/16.", "At least one tail: 15/16, option A.")
A(213, "A", F(4, 6) * F(3, 8), "(4/6)(3/8) = 12/48.", "= 0.25: A.")
A(214, "D", True, "The number is right only if all 16 bits are right: (1 − p)¹⁶.", "Wrong: 1 − (1 − p)¹⁶, option D.")
A(215, "C", 1 - F(1, 5) - F(1, 4), "One race has one winner, so the two wins are mutually exclusive.", "P(A or B wins) = 1/5 + 1/4 = 9/20.", "P(neither wins) = 1 − 9/20 = 11/20.")
c7 = list(itertools.product(range(1, 8), repeat=3))
A(216, "D", P(lambda w: min(w) == 5, c7), "Minimum 5: all are at least 5, but not all at least 6.", "(3/7)³ − (2/7)³ = (27 − 8)/343 = 19/343.", "Not listed: D. (C is \"minimum at least 5\".)")
A(217, "C", F(5, C(10, 2)), "Given: both tickets are from 1 to 10, C(10, 2) = 45 pairs.", "Minimum 5: the other is 6 to 10, 5 pairs.", "5/45 = 1/9: C.")
A(218, "B", F(10, 20) * F(9, 19) * F(10, 18), "In order I, I, T: (10/20)(9/19)(10/18).", "= 900/6840 = 5/38: B.")
A(219, "D", F(sum(k > 10 for k in pr), len(pr)), "Primes: 2, 3, 5, 7, 11, 13, 17, 19.", "Above 10: four of the eight.", "1/2: D.")
A(220, "D", sum((k // 10) * (k % 10) == 12 for k in range(10, 100)) == 4, "Product 12: 26, 34, 43, 62, 4 of the 90 numbers.", "No laugh in one try: 86/90 = 43/45.", "At least one in three: 1 − (43/45)³, option D.")
A(221, "A", F(7, 10) * h / F(4, 10), "Both watch: 0.7 × 0.5 = 0.35.", "P(wife | husband) = 0.35/0.4 = 7/8: A.")
A(222, "B", F(4, 10), "Other sums only delay the decision, so compare 5 with 7.", "Sum 5: 4 outcomes. Sum 7: 6 outcomes.", "4/(4 + 6) = 2/5: B.")
A(223, "B", F(3 * 4 + 5 * 6, 80), "Red then black: (3/8)(4/10) = 12/80.", "Black then red: (5/8)(6/10) = 30/80.", "42/80 = 21/40: B.")
A(224, "B", F(8, 9) * F(1, 9) / (1 - F(8, 9) ** 2), "Total 9 has probability 4/36 = 1/9.", "The first player wins with p = 1/9 + (8/9)²p, so p = 9/17.", "B wins with 8/17: B.")
A(225, "D", any_of([F(4, 10), F(3, 10), F(2, 10), F(1, 10)]), "All miss: 0.6 × 0.7 × 0.8 × 0.9 = 0.3024.", "At least one hit: 0.6976, option D.")
A(226, "C", F(95, 100) if F(5, 100) * F(95, 100) == F(95, 100) * F(5, 100) else 0, "P(A ∩ B) = 0.05p and P(A ∩ B′) = 0.95(1 − p).", "P(B | A) = 0.5 means the two are equal: 0.05p = 0.95(1 − p).", "p = 0.95: C.")
E1 = [w for w in D3 if w[0] < w[1] < w[2]]
E2 = [w for w in E1 if w[1] - w[0] == w[2] - w[1]]
check("q228 counts", (len(E1), len(E2)) == (20, 6))
M("probability-assignment-315-q228", "Tool: count. E₁: C(6, 3) = 20 increasing triples. E₂: 123, 234, 345, 456, 135, 246, so 6, all inside E₁.", tf=dict(A=True, B=True, C=True, D=True), A="6 ≤ 20", B="6/216 = 1/36", C="6/20 = 3/10", D="20/6 = 10/3")
dist = [F(1)]
for k in range(2, 10):
    p = F(k, 10)
    dist = [(dist[j] * (1 - p) if j < len(dist) else 0) + (dist[j - 1] * p if j else 0) for j in range(len(dist) + 1)]
odd = [F(10 - k, k) for k in range(2, 10)]
allp = dist[8]
e1, e2 = sum(odd), (sum(odd) ** 2 - sum(x * x for x in odd)) / 2
check("q229 parts", abs(float(allp) - 0.0036288 * 1) < 1e-9 and allp * (1 + e1 + e2) == sum(dist[6:]))
A(229, "B", sum(dist[6:]), f"All 8 stay: 0.2 × 0.3 × … × 0.9 = {float(dist[8]):.4f}.", f"Exactly 7 stay: replace one factor at a time by its complement and add: {float(dist[7]):.4f}.", f"Exactly 6 stay, two at a time: {float(dist[6]):.4f}.", f"Sum = {float(sum(dist[6:])):.4f}, about 0.19: B.")
A(230, "A", F(10, 42), "Keep only faces 1 and 2: 0.10 + 0.32 = 0.42.", "0.10/0.42 = 5/21: A.")
A(231, "D", F(42, 56), "Even faces: 0.24 + 0.18 + 0.14 = 0.56.", "Face 2 or 4: 0.42.", "0.42/0.56 = 0.75, not listed: D.")
A(232, "C", h * F(2, 5) + h * F(4, 6), "Average the two bags: (1/2)(2/5 + 2/3).", "= (1/2)(16/15) = 8/15: C.")
A(233, "A", F(3, 4) ** 2, "Not a spade: 3/4 each time, independently.", "Twice: 9/16, option A.")
A(234, "A", True, "P(A ∩ B) ≥ P(A) + P(B) − 1; divide by P(B): A is true.", "B denies an identity that always holds.", "C is the formula for independent events, not disjoint ones.")
A(235, "D", F(35 + 18 + 10, 100), "Total probability: 0.5 × 0.7 + 0.3 × 0.6 + 0.2 × 0.5.", "= 0.35 + 0.18 + 0.10 = 0.63: D.")
M("probability-assignment-315-q236", "Tool: two conditional probabilities add to 1 when they are for E and E̅ under the same condition.", tf=dict(A=True, B=False, C=False, D=True), A="same condition F", B="the conditions differ", C="the conditions differ", D="same condition F̅")
A(237, "A", True, "S₂: P(A ∩ B ∩ C) = P(A)·P(B)P(C) = P(A)P(B ∩ C). True.", "S₁: P(A ∩ (B ∪ C)) = P(A)[P(B) + P(C) − P(B)P(C)] = P(A)P(B ∪ C). True.", "Both: A.")
A(238, "B", F(15, 40), "Keep only the 40% with brown hair.", "15% have both: 15/40 = 3/8, option B.")
M("probability-assignment-315-q239", "Tool: P(A ∩ B) = P(A)P(B) means A and B are independent, and so are their complements.", tf=dict(A=False, B=False, C=True, D=True), A="it equals P(B)", B="the left side is 1 − P(A)P(B), and the right is larger", C="De Morgan and independence", D="B tells nothing about A")
A(240, "B", h * F(1, 3) * h + F(1, 3) * h * F(1, 3), "A wins 1/2, B wins 1/3, and a draw is 1/6.", "ABA: (1/2)(1/3)(1/2) = 1/12. BAB: (1/3)(1/2)(1/3) = 1/18.", "Sum = 5/36: B.")
A(241, "D", P(lambda w: w[0] < w[1], D2), "Ties: 6. The other 30 split evenly.", "15/36 = 5/12: D.")
A(242, "D", 3 if [n for n in range(3, 30) if F(C(n, 3), C(2 * n, 3)) == F(1, 20)] == [3] else 0, "n daughters each: C(n, 3)/C(2n, 3) = 1/20.", "Simplify: (n − 2)/[4(2n − 1)] = 1/20, so 5(n − 2) = 2n − 1.", "n = 3: D. Check: 1/C(6, 3) = 1/20.")
A(243, "A", 10 if (10 + F(11, 2)) / 21 == F(31, 42) else 0, "P(H) = [n + (n + 1)/2]/(2n + 1) = (3n + 1)/[2(2n + 1)].", "Set it to 31/42: 21(3n + 1) = 31(2n + 1).", "63n + 21 = 62n + 31, so n = 10: A.")
both = F(4 * fac(9), fac(11))
check("q244", both == F(2, 55) and F(10, 55) * 2 - both == F(18, 55) and both / F(10, 55) == F(1, 5))
M("probability-assignment-315-q244", "Tool: tie each pair into a block. P(E₁) = 2 × 10!/11! = 2/11, and P(E₁ ∩ E₂) = 4 × 9!/11! = 2/55.", tf=dict(A=True, B=True, C=True, D=True), A="both are 2/11", B="4/110", C="2/11 + 2/11 − 2/55", D="(2/55)/(2/11)")
A(245, "B", F(1, 40) / (F(9, 10) + F(1, 40)), "Knows and is correct: 0.9 = 36/40.", "Guesses and is correct: 0.1 × 1/4 = 1/40.", "1/(36 + 1) = 1/37: B.")
A(246, "C", F(6, 15), "Equal priors and 10 balls in each urn: compare the red balls, 6, 4 and 5.", "6/15 = 2/5: C.")
A(247, "B", 3 * F(5, 8) / (3 * F(5, 8) + 2 * F(2, 6)), "Weights: 3 × 5/8 = 15/8 for the first group, 2 × 2/6 = 2/3 for the second.", "Multiply by 24: 45 and 16.", "45/61: B.")
A(248, "C", F(12 - 1, 50), "The missing card and the two drawn are three cards from a full pack; the order does not matter.", "Two are hearts, so 11 hearts remain among 50 cards.", "P(missing is a heart) = 11/50: C.")
A(249, "B", F(4, 7) * F(5, 9) + F(3, 7) * F(6, 9), "White moved (4/7): 5 of 9 are black.", "Black moved (3/7): 6 of 9 are black.", "(20 + 18)/63 = 38/63: B.")
A(250, "C", F(2, 5) + F(3, 5) * F(3, 8), "Unlocked: 2/5.", "Locked (3/5), and the right key is among his 3 of 8: 3/8.", "2/5 + 9/40 = 25/40 = 5/8: C.")
A(251, "C", sum(binp(3, k, h) ** 2 for k in range(4)), "Heads in 3 tosses: 1/8, 3/8, 3/8, 1/8.", "Same number: (1 + 9 + 9 + 1)/64 = 20/64.", "= 5/16: C.")
A(252, "B", h * F(3, 5) + h * F(2, 6), "Average the two bags: (1/2)(3/5 + 1/3).", "= (1/2)(14/15) = 7/15: B.")
A(254, "A", all(sum(binp(n, k, h) for k in range(1, n + 1, 2)) == h for n in (1, 2, 7)), "Change the first toss: this pairs each sequence with an odd number of heads with one that has an even number.", "So the two are equally likely: 1/2, option A.")


def fix254(q):
    q["explanation"] = "For n at least 1 fair coin tosses, pair each sequence with the one obtained by switching the first toss only. That changes the number of heads by one, so one sequence in each pair has an odd number of heads and the probability is 1/2, option A."


repair("probability-assignment-315-q254", "switching every toss keeps the parity when n is even (HH and TT); switching one toss works for every n", fix254)
A(255, "A", F(35 * 4, 25 * 5 + 35 * 4 + 40 * 2), "Defective weights: 25 × 5 = 125, 35 × 4 = 140, 40 × 2 = 80.", "140/345 = 28/69: A.")
A(256, "A", F(2, 2 + 12 + 90), "Expected accidents: 2000 × 0.01 = 20, 4000 × 0.03 = 120, 6000 × 0.15 = 900.", "20/1040 = 1/52: A.")
A(257, "D", F(C(5, 1) * 3, sum(k * C(3, k) * C(5, 4 - k) for k in range(4))), "k white among the 4 moved: C(3, k)·C(5, 4 − k) ways, and white is drawn with k/4.", "Weights k × ways: 1 × 30, 2 × 30, 3 × 5, total 105.", "15/105 = 1/7: D.")
A(258, "B", h / (h + F(1, 12) + F(1, 48)), "Knows 1/2, guesses 1/3, copies 1/6.", "Correct: 1/2 = 24/48, (1/3)(1/4) = 4/48, (1/6)(1/8) = 1/48.", "24/29: B.")
A(259, "B", F(20 * 35, 80 * 15 + 20 * 35), "Below standard: A gives 80 × 15 = 1200, B gives 20 × 35 = 700.", "700/1900 = 7/19: B.")
A(260, "C", atleast(3, 2, h), "At least two heads, or at least two tails: exactly one of these happens.", "By symmetry each has probability 1/2: C.")
A(261, "A", 1 - h**3, "No head: 1/8.", "At least one: 7/8, option A.")
A(262, "B", 14 if C(14, 6) == C(14, 8) else 0, "Fair coin: C(n, 6) = C(n, 8).", "So n = 6 + 8 = 14: B.")
A(263, "B", 16 * F(1, 4) == 4 and 16 * F(1, 4) * F(3, 4) == 3, "q = variance/mean = 3/4, so p = 1/4 and n = 16.", "P(6) = C(16, 6)(1/4)⁶(3/4)¹⁰: B.")
A(265, "D", F(1, 3) if 4 * binp(6, 4, F(1, 3)) == binp(6, 2, F(1, 3)) else 0, "C(6, 4) = C(6, 2), so 4p⁴q² = p²q⁴.", "4p² = q², so 2p = q = 1 − p.", "p = 1/3: D.")
A(266, "A", 6 / (1 - F(4, 6)), "q = 4/6 = 2/3, so p = 1/3.", "n = 6/(1/3) = 18: A.")
A(267, "A", True, "C(n, r) = C(n, n − r), so the ratio is (p/q)^(2r − n).", "This is free of n and r only if p/q = 1.", "p = 1/2: A.")
A(268, "A", F(1, 6) ** 4, "All four throws are sixes: (1/6)⁴.", "= 1/1296: A.")
A(269, "A", F(5, 100) ** 4, "P(happens) = 0.05.", "0.05⁴ = 625 × 10⁻⁸ = 0.00000625: A.")
A(270, "B", atleast(3, 2, F(1, 3)), "Success: 2/6 = 1/3.", "3(1/3)²(2/3) + (1/3)³ = 6/27 + 1/27.", "= 7/27: B.")
A(271, "C", True, "One order with r successes: pʳqⁿ⁻ʳ.", "Number of orders: C(n, r).", "Multiply: C.")
A(272, "B", binp(10, 5, h), "C(10, 5) = 252 out of 2¹⁰ = 1024.", "252/1024 = 63/256: B.")
A(273, "C", F(2, 4), "Whatever the first child is, the second is different with probability 1/2: C.", "The orders are BG and GB, 2 of 4.")
A(275, "D", 1 - h**3, "No head: 1/8.", "At least one: 7/8, option D.")
A(277, "D", 5 * h * h, "Binomial with n = 5 and p = 1/2.", "Variance npq = 5/4: D.")
A(279, "C", atleast(4, 3, F(2, 3)), "p = 2q, so p = 2/3.", "4(2/3)³(1/3) + (2/3)⁴ = 32/81 + 16/81.", "= 48/81 = 16/27: C.")
A(280, "A", binp(6, 3, F(1, 10)) == F(1458, 10**5), "Binomial with n = 6 and p = 0.1.", "C(6, 3)(0.1)³(0.9)³ = 20 × 0.001 × 0.729.", "= 0.01458 = 1458 × 10⁻⁵: A.")
A(281, "B", 1 - h**4, "All boys: 1/16.", "At least one girl: 15/16, option B.")
A(282, "B", 1 - F(C(6, 5), C(10, 5)), "All men: C(6, 5)/C(10, 5) = 6/252 = 1/42.", "At least one woman: 41/42, option B.")
A(283, "A", 3 * F(1, 3) == 1 and 3 * F(1, 3) * F(2, 3) == F(2, 3), "n = 3 and p = 2/6 = 1/3.", "μ = np = 1 and σ² = npq = 2/3: A.")
A(284, "D", 1 - h**4, "All tails: 1/16.", "At least one head: 15/16, option D.")
A(285, "A", 1 - F(5, 6) ** 2, "No 4: (5/6)² = 25/36.", "At least one: 11/36, option A.")
A(286, "C", 9 / F(3, 4), "Variance = 3² = 9 = npq.", "np = 9/q = 9/(3/4) = 12: C.")
A(287, "A", binp(10, 5, h), "Two coins five times is ten fair tosses.", "C(10, 5)/2¹⁰ = 252/1024 = 63/256: A.")
A(288, "A", atleast(6, 3, F(2, 3)) == F(41 * 2**4, 3**6), "p = 4/6 = 2/3 for \"at least 3\".", "Fewer than three such dice: (1 + 12 + 60)/729 = 73/729.", "1 − 73/729 = 656/729 = 41 × 2⁴/3⁶: A.")
A(289, "B", C(7, 2) * F(1, 6) ** 2 * F(5, 6) ** 5 * F(1, 6) == F(C(7, 2) * 5**5, 6**8), "Two sixes in the first seven throws, then a six.", "C(7, 2)(1/6)²(5/6)⁵ × (1/6).", "= C(7, 2) × 5⁵/6⁸: B.")
A(290, "C", binp(16, 2, h) == F(15, 2**13), "C(n, 7) = C(n, 9), so n = 16.", "P(2) = 120/2¹⁶ = 15/2¹³: C.")
A(291, "C", C(7, 2) == 21, "Binomial with n = 7 and p = 0.1.", "C(7, 2) = 21, so 21(0.1)²(0.9)⁵: C.")
A(292, "D", atleast(5, 3, F(3, 4)), "p = 3/4 and n = 5; put everything over 4⁵ = 1024.", "3 hits: 270. 4 hits: 405. 5 hits: 243.", "918/1024 = 459/512: D.")
A(293, "A", sum(binp(100, k, h) for k in range(1, 100, 2)), "Change the first toss: odd and even tail counts swap.", "So each has probability 1/2: A.")
A(294, "C", atleast(7, 4, h), "Winning more often means 4 or more heads in 7.", "7 is odd, so there are no ties, and symmetry gives 1/2: C.")
A(295, "A", F(3, 4) ** 2 * F(1, 4), "No heart twice, then a heart: (3/4)²(1/4).", "= 9/64: A.")
A(296, "D", not [n for n in range(6, 400) if F(2, C(n, 5)) == F(1, C(n, 4)) + F(1, C(n, 6))], "H.P. means 2/P(5) = 1/P(4) + 1/P(6), so 2 = C(n, 5)/C(n, 4) + C(n, 5)/C(n, 6).", "2 = (n − 4)/5 + 6/(n − 5), which gives n² − 19n + 100 = 0.", "The discriminant is 361 − 400 < 0, so no n works: D.")
A(297, "D", binp(5, 2, h), "All 2s give 10, and each 3 adds 1, so exactly two 3s are needed.", "C(5, 2)/32 = 10/32 = 5/16: D.")
A(298, "C", True, "Equal numbers means n heads: C(2n, n)/2²ⁿ = C(2n, n)/4ⁿ.", "Not equal: 1 − C(2n, n)/4ⁿ, option C.")
A(299, "B", next(n for n in range(1, 9) if 1 - h**n > F(8, 10)), "1 − 1/2ⁿ > 0.8 means 2ⁿ > 5.", "Least n = 3: B.")
A(300, "C", F(C(6, 3), 2**7), "Exactly 3 white in the first 6 draws, then white.", "C(6, 3)/2⁶ × 1/2 = 20/128.", "= 5/32: C.")
A(301, "B", 2 * F(1, 3) * F(2, 3), "Success: 5 or 6, p = 1/3, and n = 2.", "npq = 2(1/3)(2/3) = 4/9: B.")
A(302, "B", next(n for n in range(1, 9) if 1 - h**n >= F(9, 10)), "1 − 1/2ⁿ ≥ 0.9 means 2ⁿ ≥ 10.", "Least n = 4: B.")
A(304, "B", F(8, 10) ** 2, "Replaced, so each draw is good with 8/10.", "(4/5)² = 16/25: B.")
A(306, "B", 3 * F(1, 6) == h and 3 * F(1, 6) * F(5, 6) == F(5, 12), "n = 3 and p = 1/6.", "Mean 1/2; variance 3(1/6)(5/6) = 5/12: B.")
A(307, "A", F(3, 5) * F(2, 7) / (1 - F(2, 5) * F(2, 7)), "Take a round as one shot each. A finishes first when A hits and B misses: (3/5)(2/7) = 6/35.", "Both miss, and it starts again: (2/5)(2/7) = 4/35.", "(6/35)/(31/35) = 6/31: A.")
A(309, "B", next(n for n in range(2, 30) if F(n + 1, 2**n) <= F(1, 100)), "Not destroyed: 0 or 1 hit, (n + 1)/2ⁿ. This must be ≤ 0.01.", "n = 10: 11/1024 = 0.0107, too big. n = 11: 12/2048 = 0.0059.", "Least n = 11: B.")
A(310, "A", True, "Variance = 25q with 0 ≤ q < 1, so it is below 25 and the SD is below 5.", "SD can be 0 only when p = 1 (n = 25).", "[0, 5] covers every case: A.")
A(311, "A", F(4, 10) == F(2, 5), "The product ends in 1, 3, 7 or 9 only if every factor does.", "Each does with probability 4/10 = 2/5.", "(2/5)ⁿ = 2ⁿ/5ⁿ: A.")
A(314, "B", next(n for n in range(2, 30) if 1 - F(n + 1, 2**n) > F(9, 10)), "Not destroyed: (n + 1)/2ⁿ, which must be below 0.1.", "n = 6: 7/64 = 0.109, too big. n = 7: 8/128 = 0.0625.", "Least n = 7: B.")
A(315, "A", F(1, 13), "The ace is equally likely to be at any of the 13 places.", "So the 4th draw has probability 1/13: A.")

# ===================== previous-year variants =====================
# j26v ids repeat across two files (sampling and official statistics), so an item here is keyed by file.
def use(name):
    global CUR
    CUR = name


def V(i, L, *steps):
    k = i if ITEM_FILE.get(i) == CUR else f"{CUR}:{i}"
    add(k, list(steps), L)


def T(i, order=None):
    """statement item whose explanation settles each statement as 'A is true: reason.'"""
    q = ITEM[i]
    tf, why = {}, {}
    for s, t, w in re.findall(r"\b([A-D]) is (true|false): (.*?)(?=\. (?:[A-D] is (?:true|false)|So the answer)|$)", q["explanation"]):
        tf[s], why[s] = t == "true", w
    check(i + " has four settled statements", sorted(tf) == list("ABCD"))
    M(i, TOOL[CUR], tf=tf, **why)


TOOL = {"design_j26rs_pyq_variants": "Tool: randomization makes the error estimate valid, replication provides it, local control reduces it.",
        "sampling_j26rs_pyq_variants": "Tool: read the direction of each comparison first; most false statements here reverse a true one."}

use("inference_pyq_variants")
V("j26v-q04-01", "A", "Cov(x̄) = Σ/n, estimated by S/n.", "(S/n)⁻¹ = nS⁻¹, so T² = n(x̄ − μ₀)′S⁻¹(x̄ − μ₀): the multiplier is n.")
V("j26v-q04-02", "B", "For p = 1, S⁻¹ = 1/s².", "T² = n(x̄ − μ₀)²/s² = [(x̄ − μ₀)/(s/√n)]² = t²: B.")
V("j26v-q04-04", "D", "Test each factor at p = 1, where T² = t² must already be F(1, n − 1): the factor must be 1.", "A gives n − 1, B gives 1/(n − 1), C gives 1 but has no p in it.", "The exact factor is (n − p)/[(n − 1)p]: D.")
V("j26v-q04-05", "A", "S has rank at most n − 1, because the deviations add to zero.", "A p × p inverse needs n − 1 ≥ p, that is n > p: A.")
V("j26v-q04-06", "B", "Let y = Ax: d becomes Ad and S becomes ASA′.", "d′A′(A′)⁻¹S⁻¹A⁻¹Ad = d′S⁻¹d.", "Only A⁻¹ was needed, so any non-singular A works: B.")
V("j26v-q04-09", "A", "Under H₀ and overall, the maximised likelihoods give Λ = |Σ̂|/|Σ̂₀| = 1/[1 + T²/(n − 1)].", "Λ falls as T² grows, so \"small Λ\" is \"large T²\": the likelihood ratio test, A.")
V("j26v-q04-10", "B", "T² = 0 when x̄ = μ₀, and it grows with the distance.", "Large T² contradicts H₀: reject, B.")
V("j26v-q08-01", "C", "A unit chosen with probability πᵢ stands for 1/πᵢ units.", "Add yᵢ/πᵢ over the sample: C.", "A is Hansen–Hurwitz, with draw probabilities pᵢ and an average over n.")
V("j26v-q08-02", "D", "Ŷ = Σ yᵢIᵢ/πᵢ over all N units, with E(Iᵢ) = πᵢ.", "E(Ŷ) = Σ yᵢ = Y for any design with πᵢ > 0: D.")
V("j26v-q08-03", "A", "Fixed n gives Σⱼ≠ᵢ(πᵢπⱼ − πᵢⱼ) = πᵢ(1 − πᵢ).", "That identity turns the HT variance into squared differences of pairs: it needs a fixed sample size, A.")
V("j26v-q08-04", "B", "t₁ = y₁/p₁, then t₂ = y₁ + (y₂/p₂)(1 − p₁), and so on: the order of the draws matters.", "So it is an ordered estimator: B. Murthy averages over the orders.")
V("j26v-q08-05", "C", "Σπᵢ = ΣE(Iᵢ) = E(number of units selected).", "That number is always n: C.", "Check with SRSWOR: N × n/N = n.")
V("j26v-q08-06", "D", "If yᵢ = cπᵢ, every ratio yᵢ/πᵢ is c.", "Ŷ = nc for every sample, so the variance is 0: D.")
V("j26v-q08-07", "A", "The estimators are weighted by πᵢπⱼ − πᵢⱼ, whose sign is not fixed.", "So some samples give a negative \"variance\": A.")
V("j26v-q08-08", "B", "(1/n)Σyᵢ/pᵢ is an average of n independent draws.", "Independent draws with probabilities pᵢ means PPS with replacement: B.")
V("j26v-q08-09", "B", "Pick a unit i at random, and a number R from 1 to M (M ≥ the largest size).", "Keep i if R ≤ its size Xᵢ, so P(keep) = Xᵢ/M, proportional to size.", "It selects a unit; it estimates nothing: B.")
V("j26v-q08-10", "D", "Des Raj depends on the order of the draws.", "Averaging it over all orders of the same sample removes the order: Murthy, D.")
V("j26v-q10-01", "A", "σ unknown: use t with n − 1 df, so C and D fail.", "Two-sided: α/2 in each tail, so B fails. A.")
V("j26v-q10-02", "B", "A lower bound: X̄ minus something, up to ∞. C and D fail.", "σ unknown: t, not z, so A fails. B.")
V("j26v-q10-03", "C", "A pivot contains σ² and has a known distribution.", "(n − 1)S²/σ² ~ χ² with n − 1 df: C.")
V("j26v-q10-04", "D", "One-sided uses t_α, two-sided t_{α/2}.", "z: 1.645 against 1.96 at 95%, so it is smaller: D.")
V("j26v-q10-05", "A", "n deviations from X̄ with one constraint, Σ(Xᵢ − X̄) = 0.", "n − 1 are free: A.")
V("j26v-q10-06", "B", "Width ∝ 1/√n.", "Half the width needs √n doubled, so n × 4: B.")
V("j26v-q10-07", "C", "Example: (X̄ − μ)/(S/√n) contains μ, yet its distribution is t(n − 1).", "No unknown is left in the distribution: C.")
V("j26v-q10-08", "D", "An upper bound: from −∞ to X̄ plus something. B and C fail.", "One-sided uses z_α, not z_{α/2}: D.")
V("j26v-q10-09", "A", "μ is fixed; the interval is what changes from sample to sample.", "So 95% is the share of intervals that catch μ: A.")
V("j26v-q10-10", "B", "z rises from 1.645 to 2.576.", "The margin z·σ/√n rises by a factor of 1.57: wider, B.")
check("z ratio", abs(2.5758 / 1.6449 - 1.57) < 0.005)
V("j26v-q12-01", "C", "E(β̂) = β + (X′X)⁻¹X′E(u) = β: V plays no part, so it is unbiased.", "Gauss–Markov needs V = I, so it is not BLUE: C.")
V("j26v-q12-02", "D", "e = Mu with M of rank n − k, so E(e′e) = σ²(n − k).", "Divide by n − k: D.")
V("j26v-q12-04", "C", "Read BLUE backwards: among estimators that are unbiased and linear, the best one.", "Best = least variance: C.")
V("j26v-q12-06", "D", "R is the correlation of X₁ with its own fitted value.", "R² = explained share, from 0 to 1, and R is the positive root: D.")
V("j26v-q12-07", "A", "r₁₂.₃ = (r₁₂ − r₁₃r₂₃)/√[(1 − r₁₃²)(1 − r₂₃²)].", "The top is r₁₃r₂₃ − r₁₃r₂₃ = 0: A.")
V("j26v-q12-08", "B", "1 − R² = (1 − r₁₂²)(1 − r₁₃.₂²) ≤ 1 − r₁₂².", "So R² ≥ r₁₂²: B.")
pc = lambda a, b, c: (a - b * c) / math.sqrt((1 - b * b) * (1 - c * c))
check("sign change example", pc(0.3, 0.7, 0.7) < 0 and abs(pc(0.3, 0.7, 0.7) + 0.3725) < 1e-3)
V("j26v-q12-10", "D", "Try r₁₂ = 0.3, r₁₃ = r₂₃ = 0.7.", "r₁₂.₃ = (0.3 − 0.49)/(1 − 0.49) = −0.37, negative although r₁₂ is positive: D.")
V("j26v-q12-11", "A", "r₁₂ is a simple correlation, r₁₃.₂ a partial one, and the left side holds the multiple one.", "So it builds the multiple correlation from the other two: A.")
V("j26v-q12-13", "C", "R₁.₂₃ ≥ |r₁₂| and R₁.₂₃ ≥ |r₁₃|.", "If R = 0, both are 0: C. Nothing is said about r₂₃.")
V("j26v-q12-14", "D", "Choose the one variable held fixed: 3 ways.", "The other two form the pair: 3, option D.")
V("j26v-q14-01", "A", "Against θ > θ₀ the best test uses the upper tail; against θ < θ₀, the lower tail.", "One test cannot be best on both sides, so no UMP test exists: A.")
V("j26v-q14-02", "B", "The rule f₁/f₀ > k needs one f₀ and one f₁.", "So both hypotheses are simple: B.")
V("j26v-q14-04", "D", "Both suprema are ≥ 0, and Θ₀ is part of Θ.", "Top ≤ bottom, so 0 ≤ λ ≤ 1: D.")
V("j26v-q14-05", "A", "Wilks: −2 log λ → χ².", "df = dim Θ − dim Θ₀ = the number of restrictions: A.")
V("j26v-q14-06", "B", "Two-sided alternative: no UMP test, so C fails.", "Among unbiased tests |Z| > z_{α/2} is the best at every μ: UMPU, B.")
V("j26v-q30-01", "C", "λ = restricted maximum ÷ overall maximum.", "Both are non-negative and the top is the smaller: 0 ≤ λ ≤ 1, C.")
V("j26v-q30-02", "D", "λ near 1: H₀ fits almost as well as anything. λ near 0: H₀ fits badly.", "So reject for small λ: D.")
V("j26v-q30-03", "A", "L(θ) = g(T, θ)h(x), and h(x) cancels in the ratio.", "Only T is left: A.")
V("j26v-q30-04", "B", "λ = [1 + t²/(n − 1)]^(−n/2).", "Small λ is the same as large |t|: the t test, B.")
V("j26v-q30-05", "C", "df = number of independent restrictions.", "3 restrictions, 3 df: C. n plays no part.")
V("j26v-q30-06", "D", "λ = f₀/max(f₀, f₁) is small exactly when f₁/f₀ is large.", "That is the Neyman–Pearson region: D.")
V("j26v-q30-07", "A", "λ = 1 means the two maxima are equal.", "The best θ is already in Θ₀, so there is no evidence against H₀: A.")
V("j26v-q30-08", "B", "Write φ = h(θ), one-to-one: the same likelihood values with new labels.", "The maxima, and so λ, do not change: B.")
V("j26v-q30-09", "C", "With μ̂ = x̄, λ = (W/n)^(n/2) e^(−(W − n)/2), where W = Σ(xᵢ − x̄)²/σ₀².", "λ depends on the data only through W: C.")
V("j26v-q30-10", "D", "Test with g(x) = x²: E(X²) − (EX)² = Var(X) ≥ 0.", "So E[g(X)] ≥ g(EX) for convex g: D.")
check("Jensen 1/x", F(1, 2) * (1 + F(1, 3)) == F(2, 3))
V("j26v-q30-11", "A", "1/x is convex for x > 0, so E(1/X) ≥ 1/E(X).", "Check X = 1 or 3: E(1/X) = 2/3 against 1/2. A.")
V("j26v-q30-12", "B", "Test with Exp(1): E(X) = 1.", "∫(1 − F)dx = ∫e^(−x)dx = 1: B.", "∫F dx is infinite, so D fails.")
V("j26v-q30-13", "C", "Test with Exp(1): E(X²) = 2.", "∫2x e^(−x)dx = 2: C. A gives only 1.")
V("j26v-q30-14", "D", "When X ≥ a, X is at least a: a·I(X ≥ a) ≤ X.", "Take expectations and divide by a: P(X ≥ a) ≤ E(X)/a, D.")
V("j26v-q30-16", "B", "Second derivative of log x: −1/x² < 0, so it is concave.", "Concave reverses Jensen: E(log X) ≤ log E(X). B.")
V("j26v-q30-17", "C", "Var(X) = E(X²) − (EX)².", "That is E[g(X)] − g(EX) with g(x) = x²: C.")
V("j26v-q30-18", "D", "If X = 3, then X > 0, 1, 2: three terms, which count to X.", "Take expectations: E(X) = Σ_{k≥0} P(X > k), D.")
V("j26v-q30-19", "A", "Cov² ≤ Var(X)Var(Y).", "Divide: ρ² ≤ 1, so |ρ| ≤ 1: A.")
V("j26v-q37-01", "B", "MLE divides by n; the unbiased S divides by n − 1.", "B. The same as σ̂² for p = 1.")
V("j26v-q37-02", "C", "E(SSCP) = (n − 1)Σ.", "E(Σ̂) = (n − 1)Σ/n, too small by Σ/n: C.")
V("j26v-q37-03", "D", "μ is unknown, so use x̄: A and B fail.", "The MLE divides by n, not n − 1: D.")
V("j26v-q37-04", "A", "Averaging n independent vectors keeps the mean μ and divides the covariance by n.", "N_p(μ, Σ/n): A.")
V("j26v-q37-05", "B", "Cov(x̄, xᵢ − x̄) = Σ/n − Σ/n = 0, and they are jointly normal.", "So x̄ is independent of every deviation, and of S: B.")
V("j26v-q37-06", "C", "Relabelling θ as g(θ) does not move the peak of the likelihood.", "The MLE is g(θ̂): C.")
V("j26v-q37-07", "D", "Counterexamples: σ̂² is biased (A); U(θ, θ + 1) has many MLEs (B); C holds only for large n.", "Factorisation makes D true.")
V("j26v-q37-09", "B", "E(Σ̂) = (1 − 1/n)Σ → Σ.", "The bias goes to 0: asymptotically unbiased, B.")
V("j26v-q37-10", "C", "Need an unbiased function of the complete sufficient (x̄, S).", "S with n − 1 is one, so it is the UMVUE: C. The MLE is biased.")
V("j26v-q39-01", "D", "No overlap: R_j² = 0 and VIF must be 1. Full overlap: VIF must be ∞.", "Only 1/(1 − R_j²) does both: D.")
V("j26v-q39-02", "A", "VIF = 10 means 1 − R_j² = 0.1, so R_j² = 0.9.", "That is the usual warning line: A.")
V("j26v-q39-03", "B", "Joint fit is good: R² is high.", "Each SE carries √VIF, so each t is small: B.")
V("j26v-q39-04", "C", "E(β̂_R) = (X′X + kI)⁻¹X′Xβ ≠ β: biased.", "Adding k to each eigenvalue shrinks the variance: C.")
V("j26v-q39-05", "D", "β = P(accept H₀ | H₁ true).", "Power is the complement: 1 − β, D.")
V("j26v-q39-06", "A", "Type I: a true H₀ is rejected (a false alarm).", "Type II: a false H₀ is kept (a miss). A.")
V("j26v-q39-09", "D", "Smaller α means a smaller rejection region.", "Rejection is rarer under H₁ as well, so β increases: D.")
V("j26v-q39-10", "A", "Unbiased: rejecting is never less likely when H₀ is false than when it is true.", "Power ≥ α on all of H₁: A.")
V("j26v-q39-11", "B", "Consistent: with enough data a false H₀ is always caught.", "Power → 1: B.")
V("j26v-q39-14", "A", "Power depends on √n·|μ₁ − μ₀|/σ and on α.", "It rises with n: A. The other three lower it.")
V("j26v-q40-01", "B", "Exponential(θ) = Gamma(1, θ).", "Same rate: add the shapes. Gamma(n, θ), option B.")
V("j26v-q40-02", "C", "E(1/ΣXᵢ) = θ/(n − 1).", "Multiply by n − 1 to be unbiased: (n − 1)/Σxᵢ, option C. B is the MLE.")
V("j26v-q40-03", "D", "L(θ) = θ⁻ⁿ when x₍ₙ₎ ≤ θ, and 0 otherwise.", "Only the maximum enters: D.")
V("j26v-q40-04", "A", "Sufficient: conditioning improves the estimator. Complete: only one unbiased function of T.", "Uniqueness is what completeness adds: A.")
V("j26v-q40-05", "B", "Var(U) = E[Var(U | T)] + Var[E(U | T)].", "The first term is ≥ 0, so Var[E(U | T)] ≤ Var(U): B.")
V("j26v-q40-06", "C", "Exponent: (μ/σ²)Σxᵢ − (1/2σ²)Σxᵢ².", "Two parameters, two sums: C.")
V("j26v-q40-08", "A", "σ̂² with divisor n is biased, so B and D fail.", "x̄ for a normal mean is unbiased, so C fails. A.")
V("j26v-q40-09", "B", "2θXᵢ is exponential with mean 2, which is χ²₂.", "n of them: df add to 2n. B.")
V("j26v-q40-10", "C", "ℓ = n ln θ − θΣxᵢ, so n/θ = Σxᵢ.", "θ̂ = n/Σxᵢ = 1/x̄: C.")
V("j26v-q40-11", "D", "Type II: stop at the r-th failure.", "So the number of failures is fixed and the time is random: D.")
V("j26v-q40-12", "A", "r failed units: ΣX₍ᵢ₎ hours.", "n − r units still running at X₍ᵣ₎: (n − r)X₍ᵣ₎ hours.", "Total: A.")
V("j26v-q40-13", "B", "T is a sum of r independent exponentials with mean θ (the scaled gaps between failures).", "Each gives 2/θ × gap ~ χ²₂, so the total has 2r df: B.")
V("j26v-q40-14", "C", "h = f/(1 − F) = (1/θ)e^(−x/θ)/e^(−x/θ).", "= 1/θ, with no x in it: constant, C.")
V("j26v-q40-15", "D", "Type I: stop at a fixed time.", "So the time is fixed and the number of failures is random: D.")
V("j26v-q40-16", "A", "r = n makes (n − r)X₍ᵣ₎ = 0.", "θ̂ = ΣXᵢ/n = X̄: A.")
V("j26v-q40-17", "B", "Ŝ(t) = Π(1 − dⱼ/nⱼ) over failure times up to t.", "A product of survival chances: the survival function, B.")
V("j26v-q43-01", "C", "The statistic, the tables and the tails all depend on what is being tested.", "So H₀ and H₁ come first: C.")
V("j26v-q43-02", "D", "To find the null distribution you need a definite value, such as μ = μ₀.", "So H₀ holds the equality: D.")
V("j26v-q43-03", "A", "Write the p-value as P(data this extreme | H₀).", "B and C put the hypothesis on the left of the bar; D is fixed in advance. A.")
V("j26v-q43-04", "B", "Small p means the data are rare under H₀.", "Rarer than α: reject, B.")
V("j26v-q43-05", "C", "α is the error rate you agree to accept.", "Setting it after a look at the p-value removes that guarantee: fix it before, C.")
V("j26v-q43-06", "D", "A small sample often fails to reject even a false H₀.", "So not rejecting is only a lack of evidence: D.")
V("j26v-q43-07", "A", "z = difference/(σ/√n).", "With n = 1,000,000 even a difference of 0.003σ gives z = 3: A.")
check("ten tests", abs(1 - 0.95**10 - 0.401) < 0.001)
V("j26v-q43-08", "B", "P(no false rejection in 10 tests) = 0.95¹⁰ = 0.60.", "P(at least one) = 0.40, not 0.05: B.")
V("j26v-q43-09", "C", "The region must have probability α when H₀ is true.", "So it needs α and the null distribution, and no data: C.")
V("j26v-q43-10", "D", "Picking the tail after seeing the data makes the real error rate 2α.", "So H₁ must be stated in advance: D.")
V("j26v-q49-01", "A", "NA means \"unknown\", so 1 + NA + 3 is unknown.", "sum() returns NA: A. With na.rm = TRUE it gives 4.")
V("j26v-q49-02", "B", "table() groups equal values and counts them.", "Output: a 2, b 1. So B.")
V("j26v-q49-03", "C", "The comparison gives FALSE FALSE TRUE.", "At least one TRUE, so any() is TRUE: C.")
V("j26v-q49-04", "D", "Power is a correct rejection: reject, given that H₁ is true.", "D. A is α and B is β.")
V("j26v-q49-07", "C", "Power + β = 1.", "β = 1 − 0.72 = 0.28: C.")
V("j26v-q49-08", "D", "n = 5 fair tosses: P(5 heads) = 1/32 = 0.031 and P(≥ 4) = 6/32 = 0.188.", "0.05 falls between two attainable sizes, so it needs randomisation: D.")
V("j26v-q49-09", "A", "On the boundary value, reject with probability γ.", "Choose γ so that the total is exactly α: A.")
check("binomial row", [C(5, k) for k in range(6)] == [1, 5, 10, 10, 5, 1])
V("j26v-q49-12", "D", "n = 5 has 6 coefficients that add to 2⁵ = 32.", "1 + 5 + 10 + 10 + 5 + 1 = 32: D.")
V("j26v-q49-13", "A", "It rejects half the time whether H₀ is true or false.", "The data make no difference: useless, A.")

use("probability_pyq_variants")
V("j26v-q06-01", "A", "Geometric: P(X > n) = qⁿ.", "P(X > m + n | X > m) = qᵐ⁺ⁿ/qᵐ = qⁿ: memoryless, A.")
V("j26v-q06-02", "B", "Poisson(λ): mean λ and variance λ.", "Equal: B.")
V("j26v-q06-03", "C", "Variance npq = mean × q, with q < 1.", "Less than the mean: C.")
V("j26v-q06-04", "D", "r = 1: wait for the first success.", "That is the geometric: D.")
V("j26v-q06-05", "A", "Many trials, small p, np fixed at λ.", "The law of rare events: Poisson(λ), A.")
V("j26v-q06-06", "B", "Condition on the first trial: E = 1 + qE.", "E = 1/p: B. Check with a die: 6 rolls for a six.")
V("j26v-q06-07", "C", "Means add: 2 + 3 = 5.", "Independent Poissons stay Poisson, so Poisson(5): C.")
V("j26v-q06-08", "D", "Without replacement the chance changes at each draw, so it is not binomial.", "Count with combinations: hypergeometric, D.")
V("j26v-q06-09", "A", "One trial: q + peᵗ.", "n independent trials: (q + peᵗ)ⁿ, option A.", "Check t = 0: it gives 1.")
V("j26v-q06-10", "B", "Variance/mean = (rq/p²)/(rq/p) = 1/p.", "1/p > 1, so the variance is larger: B.")
V("j26v-q13-02", "D", "The density has x^(r − 1) for the values below and (1 − x)^(n − r) for those above.", "That is Beta(r, n − r + 1): D.", "Check n = 1, r = 1: Beta(1, 1) = U(0, 1).")
V("j26v-q13-04", "B", "Maximum ≤ x means all n are ≤ x.", "[F(x)]ⁿ: B.")
V("j26v-q13-05", "C", "X₍₇₎ of 7 is the maximum, so use [F(x)]⁷.", "F(x) = 1 − e^(−x): C.")
V("j26v-q13-06", "D", "P(min > x) = (e^(−x/θ))ⁿ = e^(−nx/θ).", "Exponential with mean θ/n: D.")
V("j26v-q13-07", "A", "Reflect the sample about μ: the median reflects too, with the same distribution.", "So its centre is μ: A.")
V("j26v-q13-09", "C", "n! different samples give the same ordered values.", "So n!∏f(xᵢ) on x₁ < … < xₙ: C.")
V("j26v-q15-01", "A", "MLR makes the best region T > c the same for every θ > θ₀.", "That needs a one-sided alternative: A.")
V("j26v-q15-02", "B", "Mean of X is 1/θ, so the mean of 2θX is 2.", "Exponential with mean 2 is χ²₂: B.")
V("j26v-q15-03", "C", "L = θⁿe^(−θΣxᵢ).", "The data enter only through ΣXᵢ: C.")
V("j26v-q15-04", "D", "The larger model can copy the smaller one by setting the new coefficient to 0.", "RSS cannot rise, so R² cannot fall: D.")
V("j26v-q15-05", "A", "R̄² = 1 − [RSS/(n − k)]/[TSS/(n − 1)].", "Each new parameter lowers n − k: a penalty, A.")
V("j26v-q15-06", "B", "The submodel is the big model with some coefficients set to 0.", "Free minimum ≤ restricted minimum: never larger, B.")
V("j26v-q15-07", "C", "R̄² falls when RSS/(n − k) rises.", "RSS never rises, so the cause is the lost degree of freedom: C.")
V("j26v-q15-08", "D", "F(1, ν) is the square of t(ν).", "One restriction: F = t², option D.")
V("j26v-q15-09", "A", "n coefficients and n points: the curve passes through all of them.", "Every residual is 0, so RSS = 0: A.")
check("BIC beats 2 from n = 8", math.log(7) < 2 < math.log(8))
V("j26v-q15-10", "B", "Penalty per parameter: AIC 2, BIC ln n.", "ln n > 2 once n ≥ 8: BIC, B.")
V("j26v-q15-12", "D", "Cₚ = RSSₚ/σ̂² − n + 2p.", "It compares subsets of regressors: look for Cₚ close to p. Variable selection, D.")
V("j26v-q17-01", "A", "p = dimension of each Zᵢ, m = number of terms.", "W_p(m, Σ): A.")
V("j26v-q17-02", "B", "The mean is estimated, so one df is lost: n − 1.", "The scale stays Σ: W_p(n − 1, Σ), option B.")
V("j26v-q17-03", "C", "p = 1: ΣZᵢ² with Zᵢ ~ N(0, σ²).", "= σ²χ²_m, a scaled chi-square: C.")
V("j26v-q17-05", "A", "Each E(ZᵢZᵢ′) = Σ.", "m terms: mΣ, option A.")
V("j26v-q17-06", "B", "CZᵢ ~ N_q(0, CΣC′).", "Still m terms, now of dimension q: W_q(m, CΣC′), option B.")
V("j26v-q17-07", "C", "Rank of W ≤ m, and it must be p.", "So m ≥ p: C.")
V("j26v-q17-08", "D", "Put C = Σ^(−1/2) in CWC′ ~ W(m, CΣC′).", "CΣC′ = I_p: D.")
V("j26v-q17-09", "A", "x̄ is uncorrelated with every deviation xᵢ − x̄, and all are jointly normal.", "So x̄ and S are independent: A.")
V("j26v-q17-10", "B", "Λ = |E|/|E + H|.", "Two independent Wishart matrices, through determinants: B.")
V("j26v-q19-01", "C", "With Σ₁₂ = 0 the exponent splits into an x part and a y part.", "The joint density is a product: independent, C.")
V("j26v-q19-02", "D", "AX has q components, so A fails.", "Mean Aμ and covariance AΣA′: D.")
V("j26v-q19-03", "A", "Cov(a′X, b′X) = a′Σb.", "Jointly normal: zero covariance is independence. A.")
V("j26v-q19-05", "C", "Test ρ = 0: the variance must stay σ₂². Test ρ = 1: it must be 0.", "Only σ₂²(1 − ρ²) does both: C.")
V("j26v-q19-06", "D", "Σ^(−1/2)(X − μ) = Z ~ N_p(0, I).", "The form is Z′Z, p squares: χ²_p, option D.")
V("j26v-q19-07", "A", "A marginal is AX, with A picking out components.", "A linear map of a normal is normal: A.")
V("j26v-q19-08", "B", "X ~ N(0, 1), Y = SX with a random sign S: uncorrelated and both normal, but |Y| = |X|.", "So joint normality is needed: B.")
V("j26v-q19-09", "C", "Diagonal Σ: every covariance is 0.", "Jointly normal, so mutually independent: C. The variances may differ.")
V("j26v-q19-10", "D", "At x₁ = μ₁ the conditional mean must be μ₂.", "Only D gives that.")
V("j26v-q25-01", "A", "X and Y are Gamma(1, λ), so X/(X + Y) ~ Beta(1, 1).", "Beta(1, 1) is U(0, 1): A.")
V("j26v-q25-02", "B", "MGF: [λ/(λ − t)]ⁿ.", "That is Gamma(n, λ): B.")
V("j26v-q25-03", "C", "P(min > x) = (e^(−λx))ⁿ = e^(−nλx).", "Rate nλ: C.")
V("j26v-q25-05", "A", "Memoryless means G(s + t) = G(s)G(t).", "Only G(t) = e^(−λt) does this: exponential, A.")
V("j26v-q25-06", "B", "E(2λX) = 2, and it is still exponential.", "Exponential with mean 2 is χ²₂: B.")
check("hypergeometric", all(abs(binp(4, x, p) * binp(5, 3 - x, p) / binp(9, 3, p) - C(4, x) * C(5, 3 - x) / C(9, 3)) < 1e-12 for x in range(4) for p in (0.2, 0.7)))
V("j26v-q25-08", "D", "P(x | k) = C(m, x)pˣq^(m − x) · C(n, k − x)p^(k − x)q^(n − k + x) ÷ C(m + n, k)pᵏq^(m + n − k).", "p and q cancel: C(m, x)C(n, k − x)/C(m + n, k), hypergeometric, D.")
V("j26v-q32-01", "A", "Maximum ≤ x means all n are ≤ x.", "[F(x)]ⁿ: A.")
V("j26v-q32-02", "B", "Minimum > x means all n are > x: [1 − F(x)]ⁿ.", "The CDF is the complement: B.")
V("j26v-q32-03", "C", "P(min > x) = (e^(−λx))ⁿ = e^(−nλx).", "Rate nλ: C.")
V("j26v-q32-04", "D", "Differentiate [F(x)]ⁿ.", "n[F(x)]^(n − 1)f(x): D.")
V("j26v-q32-05", "A", "L(θ) = θ⁻ⁿ for θ ≥ x₍ₙ₎.", "It falls with θ, so take the smallest: X₍ₙ₎, option A.")
V("j26v-q32-06", "B", "E(X₍ₙ₎) = nθ/(n + 1).", "Multiply by (n + 1)/n: B.")
V("j26v-q32-07", "C", "Wait for the first failure: θ/n; for the next: θ/(n − 1); …; for the last: θ.", "Add: θ(1 + 1/2 + … + 1/n), option C.")
V("j26v-q32-08", "D", "As x → −∞ the probability below x falls to 0.", "F → 0 on the left: D.")
V("j26v-q32-10", "B", "Choose which observation is the minimum (n) and which is the maximum (n − 1).", "n(n − 1): B.")
V("j26v-q34-02", "D", "None occurs: (1 − p)ⁿ.", "At least one: 1 − (1 − p)ⁿ, option D.")
V("j26v-q34-03", "B", "Write the sum forwards and backwards: n pairs of n + 1 make twice the sum.", "n(n + 1)/2: B. Check n = 4: 10.")
V("j26v-q34-04", "B", "P(A ∩ Bᶜ) = P(A) − P(A)P(B).", "= P(A)P(Bᶜ): independent, B.")
V("j26v-q34-06", "D", "Adding the P(Aᵢ) counts overlaps more than once.", "So P(∪Aᵢ) ≤ ΣP(Aᵢ): D.")
V("j26v-q35-01", "A", "P(Aᵢ fails) = 1 − 1/2ⁱ.", "Independent, so multiply: A. B is P(all occur).")
V("j26v-q35-02", "B", "Two coins: A = first H, B = second H, C = they match. Each pair has probability 1/4 = 1/2 × 1/2.", "All three: 1/4, not 1/8. So not necessarily: B.")
V("j26v-q35-03", "B", "P(A ∩ B) = 0, but P(A)P(B) > 0.", "Not equal: dependent, B.")
V("j26v-q44-01", "A", "Units: the slope of Y on X is in Y-units per X-unit, so σ_Y is on top.", "ρσ_Y/σ_X: A.")
V("j26v-q44-02", "B", "Joint density ÷ marginal density leaves a quadratic in x₂ in the exponent.", "So it is normal: B.")
V("j26v-q44-03", "C", "Look for x₁ in the formula: there is none.", "It is the same for every x₁: C.")
V("j26v-q44-04", "D", "μ₂ + Σ₂₁Σ₁₁⁻¹(x₁ − μ₁).", "x₁ appears to the first power only: linear, D.")
V("j26v-q44-05", "A", "Put Σ₂₁ = 0: the mean is μ₂ and the covariance Σ₂₂.", "That is the marginal of X⁽²⁾: A.")
V("j26v-q44-06", "B", "The amount taken away, Σ₂₁Σ₁₁⁻¹Σ₁₂, is non-negative definite.", "So the variance falls or stays: B. For p = 2 it is σ₂²(1 − ρ²).")
V("j26v-q44-08", "D", "It is what is left of Σ₂₂ after removing X⁽¹⁾.", "The partial covariance matrix: D.")
V("j26v-q46-01", "B", "Within-group variance plus variance of the group means.", "E[Var(Y|X)] + Var[E(Y|X)]: B.")
V("j26v-q46-02", "C", "E(Y | X) = X for a Poisson with mean X.", "E(Y) = E(X): C.")
V("j26v-q46-03", "D", "∫ e^(−λ)λʸ/y! · λ^(a − 1)e^(−bλ) dλ gives Γ(y + a)/(1 + b)^(y + a).", "That is the negative binomial form: D.")
V("j26v-q46-04", "A", "E(X²) = 2/λ² and (EX)² = 1/λ².", "Variance 1/λ²: A.")
V("j26v-q46-05", "B", "Var(Y) = E(λ) + Var(λ), and the mean is E(λ).", "The extra Var(λ) > 0: greater than the mean, B.")
V("j26v-q46-06", "C", "For each x, E(Y | X = x) = g(x).", "Put X in: g(X) is random. C.")
V("j26v-q46-07", "D", "Independent: knowing X does not change the distribution of Y.", "So E(Y | X) = E(Y): D.")
V("j26v-q46-08", "A", "A binomial whose p is drawn from a beta.", "The name says it: beta-binomial, A.")
V("j26v-q46-09", "B", "Write Y = X + e with e ~ N(0, 1) independent of X.", "Var(Y) = σ² + 1: B.")
V("j26v-q46-10", "C", "It is the slope's t test: t = b/SE(b).", "In terms of r: r√(n − 2)/√(1 − r²) with n − 2 df, C.")
V("j26v-q46-11", "D", "f(r) ∝ (1 − r²)^((n − 4)/2).", "n = 4: exponent 0, a flat density. Uniform on (−1, 1), D.")
V("j26v-q46-12", "A", "f(r) ∝ (1 − r²)^((n − 4)/2) with n = 3: exponent −1/2.", "1/√(1 − r²) rises at both ends: arcsine, A.")
V("j26v-q46-13", "B", "z must go to ±∞ as r → ±1, and be 0 at r = 0.", "½ log[(1 + r)/(1 − r)] does both: B.")
V("j26v-q46-14", "C", "The point of z is a variance with no ρ in it, so B fails.", "The value is 1/(n − 3): C.")
V("j26v-q46-15", "D", "r cannot pass 1, but can fall well below.", "So the left tail is long: more skewed, D.")
V("j26v-q46-16", "A", "ρ = 1: Y = a + bX exactly, with b > 0.", "Every sample gives r = 1: A.")
check("r = 0 for y = x^2", sum(x * x * x for x in (-2, -1, 0, 1, 2)) == 0)
V("j26v-q46-17", "B", "Try x = −2, −1, 0, 1, 2 with y = x²: Σxy = 0 and x̄ = 0, so r = 0.", "y is fixed by x, so only a linear link is ruled out: B.")
V("j26v-q46-18", "C", "b_yx = r s_y/s_x and b_xy = r s_x/s_y.", "Multiply: the s's cancel and leave r². C.")
V("j26v-q46-19", "D", "The t test for r works only when ρ = 0.", "For ρ₀ = 0.6 use z, which is about normal for any ρ: D.")

use("maths_pyq_variants")
V("j26v-q01-04", "D", "Eigenvalues of A satisfy λ² = λ, so they are 0 or 1.", "Trace = number of 1s = rank: D.")
V("j26v-q01-05", "A", "If A′Ax = 0, then x′A′Ax = |Ax|² = 0, so Ax = 0.", "Same null space and the same n columns, so the same rank: A.")
V("j26v-q01-07", "C", "Nullity 0 means rank n.", "Full rank: non-singular, C.")
V("j26v-q02-03", "C", "Eigenvalues: 1 + (p − 1)ρ once, and 1 − ρ for the rest.", "The rest number p − 1: C.", "Check the trace: 1 + (p − 1)ρ + (p − 1)(1 − ρ) = p.")
V("j26v-q05-01", "A", "tr(AB) = tr(BA).", "tr[X(X′X)⁻¹X′] = tr[(X′X)⁻¹X′X] = tr(Iₖ) = k: A.")
V("j26v-q05-02", "B", "e = (I − H)u.", "E(ee′) = σ²(I − H)(I − H)′ = σ²(I − H): B.")
V("j26v-q05-04", "D", "e′e = u′(I − H)u, with I − H idempotent.", "df = rank = trace = n − k: D.")
V("j26v-q05-05", "A", "H² = H.", "H(I − H) = H − H² = 0: A.")
V("j26v-q05-06", "B", "HX = X(X′X)⁻¹X′X = X.", "MX = X − HX = 0: B.")
V("j26v-q05-07", "C", "Leverages are the diagonal of H.", "Their sum is tr(H) = k: C.")
V("j26v-q05-09", "A", "Projection: rank = trace.", "tr(H) = k: A.")
V("j26v-q26-03", "D", "All rows are the same.", "Only one is independent: rank 1, D.")
V("j26v-q26-04", "A", "Rank 5 of 5: the columns are independent.", "The determinant is not 0; its value is not fixed: A.")
V("j26v-q26-05", "B", "Row i = r₁ + (i − 1)d.", "Every row comes from the two vectors r₁ and d: rank ≤ 2, B.", "Example: 1 2 3 / 4 5 6 / 7 8 9 has rank 2.")
V("j26v-q26-06", "C", "A row operation is multiplication by an invertible matrix.", "That keeps the rank: never, C.")
V("j26v-q26-07", "D", "Non-zero eigenvalues are ±iλ, in pairs.", "So the rank is even: D. A 3 × 3 one has rank 2, not 3.")
V("j26v-q26-08", "A", "Rank ≤ number of rows and ≤ number of columns.", "min(3, 5) = 3: A.")
V("j26v-q26-09", "B", "Rank + nullity = n.", "n − (n − 1) = 1: B.")
V("j26v-q26-10", "C", "Idempotent, so rank = trace.", "n − n(1/n) = n − 1: C.")
V("j26v-q27-02", "B", "In R the percent signs mark a matrix operator.", "* is element by element; %*% is matrix multiplication: B.")
V("j26v-q27-03", "B", "One number k asks for an identity matrix of order k.", "diag(3) is I₃: B.")
V("j26v-q27-04", "B", "solve(A, b) solves Ax = b. With no b, R uses b = I.", "So it solves AX = I: the inverse, B.")
V("j26v-q27-05", "A", "* works element by element, and x is recycled down each column.", "The shape of A is kept: 3 × 3, A.")
V("j26v-q27-06", "B", "A result cannot be printed before it is computed.", "So the output comes last: B.")
V("j26v-q27-07", "C", "MARGIN = 1 means rows; 2 means columns.", "One sum for each row: C.")
V("j26v-q27-08", "D", "matrix(data, nrow, ncol): 3 rows and 4 columns.", "dim gives rows first: 3 4, D.")
V("j26v-q28-01", "B", "Ratio of terms: |x|/(n + 1) → 0 for every x.", "It always converges: R = ∞, option B.")
V("j26v-q28-02", "C", "Ratio of terms: (n + 1)|x| → ∞ unless x = 0.", "R = 0: C.")
V("j26v-q28-03", "D", "p = 1 is the harmonic series, which diverges: so p ≥ 1 is wrong.", "∫₁^∞ x^(−p)dx is finite only for p > 1: D.")
V("j26v-q29-01", "C", "1/3 + 1/4 > 1/2, 1/5 + … + 1/8 > 1/2, and so on.", "Infinitely many halves: it diverges, C.")
V("j26v-q29-02", "D", "1/[n(n + 1)] = 1/n − 1/(n + 1).", "The sum telescopes to 1 − 1/(N + 1) → 1: D.")
V("j26v-q29-03", "A", "Σ(3x)ⁿ is geometric.", "It converges for |3x| < 1, so |x| < 1/3: A.")
V("j26v-q29-04", "B", "0 ≤ aₙ + |aₙ| ≤ 2|aₙ|, so Σ(aₙ + |aₙ|) converges.", "Subtract Σ|aₙ|: Σaₙ converges, B.")
V("j26v-q29-05", "C", "Signs alternate and 1/n falls to 0: it converges (to ln 2).", "Σ1/n diverges, so not absolutely: conditional, C.")
V("j26v-q29-08", "B", "The χ² curve replaces discrete counts, which works only if no expected count is small.", "Rule of thumb: at least 5, option B.")
V("j26v-q29-09", "C", "χ² = Σ(O − E)²/E is 0 for a perfect fit.", "Every misfit makes it larger: right-tailed, C.")
V("j26v-q29-10", "D", "The correction |O − E| − ½ matters when df = 1.", "(2 − 1)(2 − 1) = 1: a 2 × 2 table, D.")
V("j26v-q29-12", "B", "Double every count and χ² doubles, but the percentages stay the same.", "So percentages lose the sample size: use frequencies, B.")
V("j26v-q29-13", "C", "ΣO = N and ΣE = N.", "The difference is 0: C.")
V("j26v-q29-14", "D", "k samples, success or failure: a 2 × k table.", "χ² with k − 1 df: D. The z test compares only two.")
V("j26v-q35-04", "D", "Test perfect agreement: every d = 0 must give 1. C gives 0.", "Σd is always 0, so A is always 1. The formula uses 6Σd²/[n(n² − 1)]: D.")
sp = lambda a, b: 1 - F(6 * sum((x - y) ** 2 for x, y in zip(a, b)), len(a) * (len(a) ** 2 - 1))
check("spearman reversed", all(sp(range(1, n + 1), range(n, 0, -1)) == -1 for n in (3, 4, 7)))
V("j26v-q35-06", "B", "Check with n = 3: ranks 1 2 3 and 3 2 1, Σd² = 4 + 0 + 4 = 8.", "ρ = 1 − 48/24 = −1: B.")
V("j26v-q35-07", "C", "Both rank lists are 1, …, n with the same total.", "Σd = 0: C.")
V("j26v-q35-08", "D", "Tied values deserve equal ranks, and the total must stay n(n + 1)/2.", "The average rank does both: D.")
V("j26v-q35-09", "A", "Replace the values by ranks and use Pearson's formula.", "With no ties it simplifies to 1 − 6Σd²/[n(n² − 1)]: A.")
V("j26v-q35-10", "B", "Take every pair of observations: same order or opposite order?", "τ = (C − D)/C(n, 2): B.")
V("j26v-q35-12", "D", "y = eˣ is rising but curved: the ranks agree perfectly, so ρ = 1, while r < 1.", "So use ranks for monotone, non-linear data: D.")

use("multivariate_pyq_variants")
V("j26v-q20-01", "A", "Each pair uses one direction from each set.", "The smaller set has 3: min(3, 5) = 3, option A.")
V("j26v-q20-02", "B", "Take one variable in each set: the matrix becomes σ₁₂²/(σ₁₁σ₂₂) = ρ².", "The correlation is its square root: B.")
V("j26v-q20-03", "B", "One variable y against the best combination of the other set.", "That is the correlation of y with its regression: multiple R, B.")
V("j26v-q20-04", "D", "Each new pair is the best one uncorrelated with the earlier pairs.", "D. The same idea as principal components.")
V("j26v-q20-05", "A", "One variable from each set is a special pair of linear combinations.", "The maximum over all pairs is at least that: A.")
V("j26v-q20-06", "B", "Variance within one set: principal components.", "Correlation between two sets: canonical. So B.")
V("j26v-q20-07", "C", "Σ₁₂ = 0 makes the whole matrix 0.", "All eigenvalues are 0, and so are the correlations: C.")
V("j26v-q20-08", "D", "It is a positive square root, so not negative: C is too wide.", "It is a correlation, so at most 1: D.")
V("j26v-q20-09", "A", "AX⁽¹⁾ gives the same set of linear combinations when A is non-singular.", "Same choices, same maximum: A.")
V("j26v-q24-01", "B", "Regress both on X₁ and take what is left.", "σ₂₃ − σ₂₁σ₁₃/σ₁₁: B.", "Check: if X₁ is unrelated to X₂, it stays σ₂₃.")
V("j26v-q24-03", "D", "Order = the number of variables after the dot.", "r₁₂.₃₄ has two: D.")
V("j26v-q24-04", "A", "Given X₃, (X₁, X₂) is bivariate normal with correlation r₁₂.₃.", "Correlation 0 in a normal means independent, here given X₃: A.")
V("j26v-q24-05", "B", "A simple correlation has n − 2 df.", "One variable held fixed costs one more: n − 3, option B.")
V("j26v-q24-06", "C", "r₂₃.₁ = (r₂₃ − r₁₂r₁₃)/√[(1 − r₁₂²)(1 − r₁₃²)].", "Put r₁₂ = r₁₃ = 0: r₂₃, option C.")
V("j26v-q24-07", "D", "Start from Σ₂₂ and take away the part X⁽¹⁾ explains.", "Σ₂₂ − Σ₂₁Σ₁₁⁻¹Σ₁₂: D.")
V("j26v-q24-09", "B", "It is the correlation of two sets of residuals.", "So it lies in [−1, 1]: B. The multiple correlation is the one in [0, 1].")
V("j26v-q03-03", "C", "Cov(eᵢ′X, eⱼ′X) = eᵢ′Σeⱼ = λⱼeᵢ′eⱼ = 0.", "Uncorrelated always; independent only under normality: C.")
V("j26v-q03-05", "A", "Sum of eigenvalues = trace.", "p ones on the diagonal: p, option A.")

use("nonparam_pyq_variants")
V("j26v-q33-01", "A", "Two variances: compare them as a ratio, s₁²/s₂².", "Ratio of two scaled χ²'s: F, option A.")
V("j26v-q33-02", "B", "One variance: (n − 1)s²/σ₀².", "χ² with n − 1 df: B.")
check("pairs and error rate", C(5, 2) == 10)
V("j26v-q33-03", "C", "Five groups make C(5, 2) = 10 pairs, so separate t tests raise the error rate.", "One F test covers all five: C.")
V("j26v-q33-04", "D", "Each sample loses one df for its mean.", "(n₁ − 1) + (n₂ − 1) = n₁ + n₂ − 2: D.")
V("j26v-q33-05", "A", "t² = Z²/(χ²ₙ/n).", "Top: 1 df. Bottom: n df. F(1, n), option A.")
V("j26v-q33-06", "B", "df = (rows − 1)(columns − 1).", "2 × 3 = 6: B.")
V("j26v-q33-07", "C", "Two independent samples, ranks: Mann–Whitney.", "Signed-rank is for pairs; Kruskal–Wallis and Friedman are for three or more groups. C.")
V("j26v-q33-08", "D", "k independent groups, ranks.", "Kruskal–Wallis: D. The other three handle one or two samples.")
V("j26v-q33-09", "A", "Pairs are dependent, so a two-sample t is not valid.", "Take differences and test their mean: paired t, A.")
V("j26v-q33-10", "B", "t = Z/√(χ²ₙ/n), and χ²ₙ/n → 1.", "So t → Z: standard normal, B.")
V("j26v-q42-01", "C", "P(min > x) = e^(−nx/θ).", "Exponential with mean θ/n: C.")
V("j26v-q42-02", "D", "T is a sum of r independent exponentials with mean θ: Var(T) = rθ².", "Var(T/r) = rθ²/r² = θ²/r: D.")
V("j26v-q42-03", "A", "Each of the 10 × 10 cross-pairs is counted in U₁ or in U₂.", "Total 100: A.")
V("j26v-q42-04", "B", "Under H₀ each cross-pair goes either way with probability 1/2.", "n₁n₂/2: B.")
us = [sum(r) - 6 for r in itertools.combinations(range(1, 8), 3)]  # n1 = 3, n2 = 4
check("U variance", F(sum(u * u for u in us), len(us)) - F(sum(us), len(us)) ** 2 == F(3 * 4 * 8, 12) and F(sum(us), len(us)) == 6)
V("j26v-q42-05", "C", "Check with n₁ = 3, n₂ = 4: the 35 equally likely rank sets give Var(U) = 8.", "n₁n₂(n₁ + n₂ + 1)/12 = 96/12 = 8: C.")
V("j26v-q42-06", "D", "Tied values should get equal ranks, with the total unchanged.", "Use the average rank: D.")
V("j26v-q42-07", "A", "The ranks are 1, 2, …, N.", "Their sum is N(N + 1)/2: A. Check N = 30: 465.")
V("j26v-q42-08", "B", "Paired data: work with the differences.", "Rank them and keep their signs: Wilcoxon signed-rank, B.")
V("j26v-q42-09", "C", "It is one-way ANOVA done on ranks.", "Several independent samples: C.")
V("j26v-q42-11", "A", "The test uses only the order of the values.", "So order is all the data need: ordinal, A.")

use("official_pyq_variants")
V("j26v-q36-01", "A", "B and C are not probability sampling, and D needs a list of every household.", "NSSO: strata, then villages or blocks, then households. A.")
V("j26v-q36-02", "B", "Match the names: Kelkar–tax, Kothari–education, Mahalanobis–national income.", "Rangarajan–statistics (2001): B.")
V("j26v-q36-03", "C", "2019: the accounts office and the survey office became one.", "CSO + NSSO = NSO: C. MoSPI is the ministry and the NSC an advisory body.")
V("j26v-q36-04", "D", "V(ȳ_st) contains only the within-stratum variances Sₕ².", "Make them small: homogeneous strata, D.")
V("j26v-q36-05", "A", "Every unit in a chosen cluster is observed, so alike units repeat the same information.", "Make each cluster a small population: heterogeneous, A. The reverse of strata.")
V("j26v-q36-06", "B", "Listing every household in India is not possible; listing them in chosen villages is.", "No complete frame: B. It is usually less precise than SRS, so D fails.")
V("j26v-q36-07", "C", "D² = (x − y)′Σ⁻¹(x − y) carries his name.", "A distance measure: C. PBIBD goes with Bose and Nair, ordered estimates with Des Raj.")
V("j26v-q36-08", "D", "First stage: the units drawn first, from an existing list.", "The census gives a list of villages: D. Households are the last stage.")
V("j26v-q36-09", "A", "Ratio and regression estimators need the population mean of x.", "If it is unknown, a large cheap first sample estimates it: A.")
V("j26v-q36-10", "B", "Line up the dates: CSO 1951, NSSO 1970, MoSPI 1999, NSO 2019.", "B.")
V("j26v-q47-01", "C", "2001 is the report; the Commission came later.", "Constituted in 2005: C.")
V("j26v-q47-02", "D", "Kothari Commission, 1964–66: the Education Commission.", "D.")
V("j26v-q47-03", "A", "ISI, Calcutta, 1931.", "Founder: P. C. Mahalanobis, A.")
V("j26v-q47-04", "B", "Line up the dates: CSO 1951, NSSO 1970, MoSPI 1999, NSO 2019.", "B.")
V("j26v-q47-05", "C", "NSO = the survey office + the accounts office.", "NSSO and CSO: C.")
V("j26v-q47-06", "D", "The Census is under the Ministry of Home Affairs, so A, B and C, all on the MoSPI side, fail.", "The Registrar General of India: D.")
V("j26v-q47-07", "A", "Kelkar: task forces on direct and indirect taxes, 2002–03.", "A.")
V("j26v-q47-08", "B", "NFHS is a Health Ministry survey, not a MoSPI one.", "Its nodal agency is IIPS, Mumbai: B.")
V("j26v-q47-09", "C", "IIP is an economic index: the CSO's work, now in the NSO.", "C. The Labour Bureau does CPI for industrial workers.")
V("j26v-q47-10", "D", "The NSC has its own chairperson, so C fails.", "The Chief Statistician is its secretary: D.")

use("design_j26rs_pyq_variants")
for k in range(1, 11):
    T(f"j26v-id114534-{k:02d}")
use("sampling_j26rs_pyq_variants")
for k in range(1, 11):
    T(f"j26v-id114533-{k:02d}")

use("regression_j26fill_pyq_variants")
V("j26v-g38-01", "B", "Unbiasedness uses only E(u) = 0; the variances play no part.", "So bias in β̂ does not follow: B.", "A, C and D all come from V(u) ≠ σ²I.")
V("j26v-g38-02", "C", "E(β̂) = β + (X′X)⁻¹X′E(u) = β for fixed X.", "So bias does not follow: C.", "D–W ≈ 2(1 − ρ) < 2 when ρ > 0, so D does follow.")
V("j26v-g38-03", "D", "Several β̂ fit equally well, so single coefficients are not unique: A and B follow.", "All of them give the same projection ŷ, so ŷ can be computed: D.")
V("j26v-g38-04", "A", "The left-out x₂ goes into the error, which is then correlated with x₁.", "So b₁ is biased and inconsistent: B and C follow.", "\"Remain unbiased\" is the one that does not: A.")
V("j26v-g38-05", "B", "The true coefficient of the extra variable is 0, so the model is still correct.", "OLS stays unbiased; it only loses precision: B does not follow.")
V("j26v-g38-06", "C", "plim b = β × Var(x*)/[Var(x*) + Var(noise)].", "The factor is below 1 for any n: biased towards 0 and inconsistent.", "\"Unbiased\" does not follow: C.")

use("regression_pyq_variants")
V("j26v-q09-02", "B", "k parameters include the intercept, so there are k − 1 slopes.", "Residual df: n − k. F(k − 1, n − k), option B.")
V("j26v-q09-03", "C", "One slope: F has (1, n − 2) df.", "F(1, ν) = t²(ν): C.")
V("j26v-q09-04", "D", "F = [R²/(k − 1)]/[(1 − R²)/(n − k)].", "R² → 1 sends the bottom to 0: F → ∞, option D.")
V("j26v-q09-05", "A", "Set the new coefficient to 0 and the old fit is back.", "So RSS cannot rise and R² cannot fall: A.")
ar = 1 - 0.95 * 19 / 15
check("adjusted R2 example", abs(ar + 0.2033) < 1e-3)
V("j26v-q09-06", "B", "R̄² = 1 − (1 − R²)(n − 1)/(n − k).", "R² = 0.05, n = 20, k = 5: 1 − 0.95 × 19/15 = −0.20. Negative: B.")
V("j26v-q09-08", "D", "Share explained = explained ÷ total.", "RegSS/TSS: D. C is the unexplained share.")
V("j26v-q09-09", "A", "High R²: the regressors work as a group.", "Small t's: no single one can be separated from the rest. Multicollinearity, A.")
V("j26v-q09-10", "B", "E(RSS) = σ²(n − k).", "Divide by n − k: B.")
V("j26v-q11-01", "C", "The proof uses only E(u) = 0 and V(u) = σ²I.", "Those are the first two moments: C. Normality is for t and F tests.")
V("j26v-q11-02", "D", "β̂ = β + (X′X)⁻¹X′u.", "V = (X′X)⁻¹X′(σ²I)X(X′X)⁻¹ = σ²(X′X)⁻¹: D.")
V("j26v-q11-05", "C", "V(β̂) = σ²(X′X)⁻¹, and the inverse of a diagonal matrix is diagonal.", "Covariances 0: uncorrelated, C.")
V("j26v-q11-06", "D", "Need E(a′y) = a′Xβ = ℓ′β for every β.", "So ℓ′ = a′X, a combination of the rows of X: D.")
V("j26v-q38-01", "A", "Bias needs E(u | X) ≠ 0.", "A left-out variable that moves with x₁ does this: E(b₁) = β₁ + β₂δ. A.")
V("j26v-q38-02", "B", "E(u | X) = 0 gives unbiased.", "Unequal variances break Gauss–Markov, so not BLUE: B.")
V("j26v-q38-03", "C", "Principal components are orthogonal, so there is no collinearity between them.", "Regress y on the first few: C.")
V("j26v-q38-04", "D", "Var(β̂ⱼ) is multiplied by the VIF.", "So single coefficients suffer; the joint fit does not: D.")

use("pyq_j26_full")
V("j26-q07", "D", "The spectrum lives in the frequency domain; A, B and C are time-domain tools.", "Its direct sample version is the periodogram: D. Smooth it to make it consistent.")
V("j26-q36", "D", "A, B and C in one stage would need a full household list or cover only part of the design.", "NSSO: strata, then villages or urban blocks, then households. D.")
V("j26-q47", "C", "Match the names: Kelkar–tax, Kothari–education, Mahalanobis–national income.", "Rangarajan–statistical system (2001): C.")

use("stochastic_pyq_j26_rs")
for p in (F(1, 2), F(1, 3)):
    qq, r = 1 - p, p / (1 - p)
    pi = [x / (1 + r + r * r) for x in (F(1), r, r * r)]
    PM = [[qq, p, 0], [qq, 0, p], [0, qq, p]]
    check("114598 stationary", [sum(pi[i] * PM[i][j] for i in range(3)) for j in range(3)] == pi and (pi == [F(1, 3)] * 3) == (p == F(1, 2)))
V("j26-id114598", "D", "Balance between neighbours: pπ₁ = qπ₂ and pπ₂ = qπ₃.",
  "So π₂ = (p/q)π₁ and π₃ = (p/q)²π₁: π ∝ (1, p/q, p²/q²).",
  "Multiply by q²: π ∝ (q², pq, p²).",
  "The values must add to 1, so divide by s = q² + pq + p².",
  "Check at p = q = 1/2: each value is (1/4)/(3/4) = 1/3.")

use("timeseries_pyq_j26_rs")
for w in (0.1, 0.37):
    z = complex(math.cos(2 * math.pi * w), -math.sin(2 * math.pi * w))
    check("114604 spectrum", abs(abs(1 + 0.7 * z) ** 2 - (1.49 + 1.4 * math.cos(2 * math.pi * w))) < 1e-12 and abs(abs(1 - 0.7 * z) ** 2 - (1.49 - 1.4 * math.cos(2 * math.pi * w))) < 1e-12)
V("j26-id114604", "B", "Put in the values: yₜ = εₜ − 0.7εₜ₋₁, an MA(1) with noise variance 1.",
  "The spectrum is |1 − 0.7e^(−2πiω)|², because a moving average multiplies the flat noise spectrum by this factor.",
  "Expand: 1 + 0.7² − 2(0.7)cos(2πω).",
  "= 1.49 − 1.4cos(2πω).",
  "Check at ω = 0: (1 − 0.7)² = 0.09, and 1.49 − 1.4 = 0.09.")

use("probability_pyq_j26_rs")
V("j26-id114512", "B", "f(x) = ∫(1/4)(1 + xy)dy over (−1, 1) = 1/2, because the xy term integrates to 0. B is true.",
  "In the same way f(y) = 1/2. The product 1/4 is not f(x, y), so X and Y are dependent. A is false.",
  "Add the density at (±x, ±y): the xy terms cancel, so (|X|, |Y|) is uniform on the unit square. X² and Y² are independent. C is true.",
  "By that independence E(X²Y²) = E(X²)E(Y²) = (1/3)(1/3) = 1/9. D is true.")

use("rprog_pyq_variants")
V("j26v-q16-01", "A", "sort() goes from small to large by default.", "1 2 3: A.")
V("j26v-q16-04", "D", "range() gives two numbers: the minimum, then the maximum.", "−154 and 6: D. 160 is diff(range(x)).")
V("j26v-q16-06", "B", "x goes 1, 2, 6, 24, 120.", "That is 5! = 120: B.")
V("j26v-q16-07", "C", "Default byrow = FALSE.", "Down the columns: (1, 2), (3, 4), (5, 6). C.")
V("j26v-q16-08", "D", "Plain * is element by element in R.", "Matrix multiplication needs %*%: D.")
V("j26v-q16-10", "B", "Read c(4, 2, 9) from right to left.", "9 2 4: B. A is the sorted order.")
V("j26v-q21-01", "C", "Column j of uv′ is vⱼu.", "Every column is a multiple of u: rank 1, C.")
V("j26v-q21-02", "D", "Diagonal entries of uv′: uᵢvᵢ.", "Their sum is u′v: D.")
V("j26v-q21-03", "A", "(uv′)u = u(v′u) = (u′v)u.", "Eigenvalue u′v: A. Rank 1, so the trace agrees.")
V("j26v-q21-06", "D", "C subtracts the mean from each entry.", "The entries of 1 all equal their mean: 0, option D.")
V("j26v-q21-07", "A", "J has rank 1, so n − 1 eigenvalues are 0.", "The trace is n, so the other one is n: A.")
V("j26v-q21-08", "B", "(1 × n)(n × n)(n × 1) = 1 × 1.", "A scalar: B.")
V("j26v-q21-10", "D", "The formula has A⁻¹ and one correction built from u and v.", "It updates the inverse after adding uv′: D.", "Check 1 × 1: A = 2, u = v = 1 gives 1/2 − (1/4)/(1 + 1/2) = 1/3 = (2 + 1)⁻¹.")
check("Sherman-Morrison 1x1", F(1, 2) - F(1, 4) / (1 + F(1, 2)) == F(1, 3))
V("j26v-q21-13", "C", "No return() is needed in function(x) x + 1, and it still gives a value.", "The last expression is returned: C.")
V("j26v-q21-16", "B", "Inside f, x is 5; the outer x = 3 is not used.", "5 + 4 = 9: B.")
V("j26v-q21-20", "B", "n! = n(n − 1)!, so 1! = 1 × 0!.", "0! = 1: B.")
V("j26v-q48-02", "D", "range(x) gives min and max; the statistical range is one number.", "Take the difference: diff(range(x)), option D.")
V("j26v-q48-06", "D", "Try var(c(1, 3)): Σ(x − 2)² = 2 and R gives 2.", "2/(n − 1) = 2, while 2/n = 1: the divisor is n − 1, D.")
V("j26v-q48-07", "A", "Five-number summary plus the mean.", "Six values: A.")
V("j26v-q50-02", "C", "%*% on two plain vectors gives row × column.", "(1 × n)(n × 1) = a 1 × 1 matrix: C.")
V("j26v-q50-04", "A", "Printing uses objects made earlier.", "So the output is last: A.")
V("j26v-q50-05", "B", "y <- x copies the values.", "Later changes to x do not reach y: B.")
V("j26v-q50-06", "C", "^ works on each element.", "Four in, four out: C.")
V("j26v-q50-07", "D", "sqrt() works on each element.", "1 2 3: D. 3.74 is √14, the root of the sum.")
V("j26v-q50-08", "A", "Outer product: entry (i, j) = xᵢxⱼ.", "3 × 3 matrix: A.")
V("j26v-q50-09", "B", "x <- 5 and x = 5 both assign at the prompt.", "Inside a call, = names an argument. So largely interchangeable at the top level: B.")

use("sampling_pyq_variants")
V("j26v-q8-01", "A", "A unit with inclusion probability πᵢ stands for 1/πᵢ units.", "Σ yᵢ/πᵢ over the sample: A.", "Check SRS: πᵢ = n/N gives Nȳ.")
V("j26v-q8-02", "B", "Ŷ = Σ yᵢ(Iᵢ/πᵢ) over the whole population.", "E(Iᵢ/πᵢ) = πᵢ/πᵢ = 1, so E(Ŷ) = Y: B.")
V("j26v-q8-03", "C", "Two subscripts, two units, both in the sample.", "C. Under SRSWOR it is n(n − 1)/[N(N − 1)].")
V("j26v-q8-04", "D", "yᵢ/πᵢ with πᵢ = 1.", "yᵢ: D.")
V("j26v-q8-05", "A", "Unbiased is about the average over all samples, not about each one.", "Some weights are negative, so some samples give a negative value: A.")
V("j26v-q8-06", "B", "The estimator is a sum over the units in the sample.", "Sums do not depend on order: B.")
V("j26v-q8-07", "C", "With yᵢ = c, the terms c/πᵢ still differ when the πᵢ differ.", "So the estimate need not be 0: C.")
V("j26v-q8-08", "D", "πᵢ = 0 means the unit can never be seen.", "So every πᵢ must be positive: D.")
V("j26v-q8-09", "A", "The term has πᵢⱼ in the denominator.", "Division by 0 is undefined: A. Systematic sampling has this problem.")
V("j26v-q8-10", "B", "E(Ŷ) = Σ(yᵢ/πᵢ)πᵢ.", "Each πᵢ cancels only if it is not 0: B.")
V("j26v-q36-01", "D", "\"Only\" in A, B and C describes a one-stage design.", "NSSO: strata, then villages or blocks, then households. D.")
V("j26v-q36-02", "A", "The village is drawn first, the households later.", "Drawn first = primary sampling unit: A.")
V("j26v-q36-03", "B", "Strata do not overlap, together cover everyone, and are fixed before sampling.", "B.")
V("j26v-q36-04", "C", "Stage 1: villages. Stage 2: units inside them.", "Households within the chosen villages: C.")
V("j26v-q36-05", "A", "Stages are nested: units, then units inside those units.", "A. Equal probabilities are not needed.")
V("j26v-q36-06", "B", "Every stratum is sampled, so no group is missed.", "Differences between strata leave the error, so precision improves: B.")
V("j26v-q36-07", "C", "P(both) = P(village) × P(household | village).", "Example: 1/10 × 1/5 = 1/50. C.")
V("j26v-q36-08", "D", "Stratified: separate groups. Multi-stage: nested selection.", "D has both.")
V("j26v-q36-09", "A", "One stage: no further sampling inside the cluster.", "So everyone in it is observed: A.")
V("j26v-q36-10", "B", "Three parts in order: stratify, select primary units, sample households.", "B.")

use("timeseries_pyq_variants")
V("j26v-q03-06", "B", "AR(1): ρ₁ = Φ.", "Replace ρ₁ by r₁: Φ̂ = r₁, option B.")
V("j26v-q03-10", "B", "The PACF of an AR(p) stops after lag p.", "p = 2: zero from lag 3 on, B.")
V("j26v-q03-13", "A", "yₜ uses εₜ and εₜ₋₁; yₜ₋₂ uses εₜ₋₂ and εₜ₋₃: nothing in common.", "Only lag 1 shares a term: A.")
V("j26v-q03-14", "B", "ρ₂ comes from E(yₜyₜ₋₂), so multiply by yₜ₋₂.", "γ₂ = Φ₁γ₁ + Φ₂γ₀; divide by γ₀. B.")
V("j26v-q07-01", "D", "f(ω) = (1/2π)Σγₖe^(−iωk).", "γₖ is the autocovariance: D.")
V("j26v-q07-02", "A", "The mean of I(ω) tends to f(ω), so there is no bias in the limit.", "Its variance stays near f(ω)² for any n, so it is not consistent: A.")
V("j26v-q07-03", "B", "A longer series alone does not cut the variance, so C fails.", "Averaging over neighbouring frequencies does: smooth with a window, B.")
V("j26v-q07-04", "C", "Only γ₀ is non-zero.", "f(ω) = σ²/(2π), with no ω in it: constant, C.")
V("j26v-q07-05", "D", "γₖ = ∫f(ω)e^(iωk)dω; put k = 0.", "∫f(ω)dω = γ₀: D.")
sar = lambda w, ph: 1 / (1 - 2 * ph * math.cos(w) + ph * ph)
check("AR(1) spectrum", abs(sar(0, 0.8) - 25) < 1e-9 and abs(sar(math.pi, 0.8) - 1 / 3.24) < 1e-9)
V("j26v-q07-06", "A", "f(ω) ∝ 1/(1.64 − 1.6 cos ω).", "At ω = 0: 1/0.04 = 25. At ω = π: 1/3.24 = 0.31.", "Largest at low frequencies: A.")
V("j26v-q07-07", "B", "AR(p): PACF cuts off after lag p. MA(q): ACF cuts off after lag q.", "So the PACF gives the AR order: B.")
V("j26v-q07-08", "C", "MA(1): no reciprocal, so A fails.", "|1 − 0.7e^(−iω)|² = 1 + 0.49 − 1.4 cos ω: C.")
V("j26v-q07-09", "D", "All three are weights applied to the autocovariances before the Fourier transform.", "Spectral windows: D.")
V("j26v-q07-10", "A", "White noise has a flat spectrum, so its running total is a straight line.", "Departure from the line means not white noise: A.")
V("j26v-q18-01", "B", "The coefficient of yₜ₋₁ is 1: a unit root.", "Var(yₜ) = tσ² grows: a random walk, B.")
V("j26v-q18-02", "C", "From y₀ = 0: yₜ = tμ + ε₁ + … + εₜ.", "Mean tμ and variance tσ²: C.")
V("j26v-q18-03", "D", "Φ(B) = 1 − Φ₁B − Φ₂B². Put B = 1: 1 − (Φ₁ + Φ₂) = 0.", "B = 1 is a root: unit root, D.")
V("j26v-q18-05", "B", "ARIMA(p, d, q): the middle number counts the differences.", "d = 1: once, B.")
V("j26v-q18-06", "C", "ρₖ = Φᵏ = (−0.5)ᵏ.", "−0.5, 0.25, −0.125, …: alternating, C.")
V("j26v-q18-07", "D", "εₜ = yₜ + θyₜ₋₁ + θ²yₜ₋₂ + …", "The weights die out only if |θ| < 1: D.")
V("j26v-q18-08", "A", "Subtract yₜ₋₁: Δyₜ = (Φ − 1)yₜ₋₁ + εₜ.", "H₀: Φ − 1 = 0, a unit root: A.")
V("j26v-q18-09", "B", "Stationary AR: the ACF falls geometrically. MA: it cuts off.", "A slow, straight decline means a unit root: difference it, B.")
V("j26v-q23-01", "D", "A Gaussian process is fixed by its means and covariances.", "If they do not move with t, nothing does: strictly stationary, D.")
V("j26v-q23-02", "A", "No drift: yₜ = ε₁ + … + εₜ.", "Mean 0 and variance tσ²: A.")
V("j26v-q23-03", "B", "Constant mean, constant variance, and Cov(yₜ, yₜ₊ₖ) = γₖ.", "Only the lag k enters: B.")
V("j26v-q23-04", "C", "yₜ − yₜ₋₁ = εₜ.", "White noise after one difference: C.")
V("j26v-q23-05", "D", "yₜ₊ₖ still contains εₜ with weight 1 for every k.", "The effect never fades: permanent, D.")
V("j26v-q23-06", "A", "Take away 5 + 0.2t and white noise is left.", "Stationary around a trend: A.")
V("j26v-q23-07", "B", "Difference white noise: Δεₜ = εₜ − εₜ₋₁, an MA(1) with θ = 1.", "Invertible needs |θ| < 1: non-invertible, B.")
V("j26v-q23-08", "C", "Cov = Var(yₜ) = tσ², because the later shocks are independent of yₜ.", "tσ²/√[tσ² · (t + k)σ²] = √[t/(t + k)]: C.")
V("j26v-q23-09", "D", "One difference, no AR and no MA: Δyₜ = εₜ.", "yₜ = yₜ₋₁ + εₜ: a random walk, D.")

missing = [k for k, q in ITEM.items() if k not in W and (ITEM_FILE[k] in SETS or not q.get("work"))]
check(f"every item has steps, missing {missing}", not missing)
print(f"all {ok} checks passed ({len(W)} questions)")
for i, why in REPAIR.items():
    print(f"  repaired: {i} ({why})")

if "--write" in sys.argv:
    for path, d in DOCS.items():
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        orig = json.loads(raw)
        tail = nl if raw.endswith("\n") else ""
        ind = next(k for k in (None, 1, 2, 4) if json.dumps(orig, ensure_ascii=False, indent=k).replace("\n", nl) + tail == raw)
        for q in d["items"]:
            k = KEY[path[5:-5], q["id"]]
            if k in W:
                q["work"] = W[k]
        open(path, "w", encoding="utf-8", newline="").write(json.dumps(d, ensure_ascii=False, indent=ind).replace("\n", nl) + tail)
        print("wrote", path)
