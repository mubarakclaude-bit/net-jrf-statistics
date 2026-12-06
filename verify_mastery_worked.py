"""Worked steps and charts for the unseen mastery tests (seed/*_mastery.json, 20 questions per lesson).

A multi-statement question already shows one verdict per statement, so its steps do not repeat them. They give the
tool that settles the question, then an elimination path: which statement to settle first, and how few verdicts it
takes to leave one option. The path is computed from the options and the verdicts, and must end at the key.
A single-answer question gets the calculation or the chain of reasoning, with every number computed here.
A numeric-answer question also has its computed value compared with the key, to the key's own decimals.
Explanations are left as they are.

  python verify_mastery_worked.py           check only (exit 1 on any mismatch)
  python verify_mastery_worked.py --write   check, then write into the seed files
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
for path in sorted(glob.glob("seed/*_mastery.json")):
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
    r = re.findall(r"\b(IV|III|II|I)\b", o)
    if r:
        return {"ABCD"[["I", "II", "III", "IV"].index(k)] for k in r}
    return set(re.findall(r"\b([A-D])\b", o))


def elim(i, order):
    """order: [(statement letter, short reason)], easiest first. Settles them in turn and drops the options that
    disagree; the last one must leave exactly the keyed option, and no earlier one may already do so."""
    q = ITEM[i][0]
    tf = {k: v["tf"] for k, v in q["verdicts"].items()}
    sets = {L: opt_set(o) for L, o in zip("ABCD", q["options"])}
    check(i + " verdicts match the keyed option", {k for k, t in tf.items() if t} == sets[q["answer"]])
    digits = bool(re.search(r"\b[1-4]\b", " ".join(q["options"])))
    roman = bool(re.search(r"\b(IV|III|II|I)\b", " ".join(q["options"])))
    name = lambda s: "statement " + (str("ABCD".index(s) + 1) if digits else ["I", "II", "III", "IV"]["ABCD".index(s)] if roman else s)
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



# ---------- key corrections: the verdicts and the explanation agree, the key did not ----------
FIX = {}


def fix_key(i, new, why):
    """correct a key; for a multi item the corrected option must assert exactly the true statements."""
    q = ITEM[i][0]
    check(i + " key differs before the fix", q["answer"] != new)
    if q["format"] == "multi":
        check(i + " verdicts match the corrected option", {k for k, v in q["verdicts"].items() if v["tf"]} == opt_set(q["options"]["ABCD".index(new)]))
    FIX[i] = (q["answer"], new, why)
    q["answer"] = new


STEM = {}


def fix_stem(i, stem):
    """restore a stem that was lost in authoring (the stem field held the difficulty label)"""
    q = ITEM[i][0]
    check(i + " stem is a bare difficulty label before the fix", q["stem"].strip().lower() in ("easy", "moderate", "hard"))
    STEM[i] = stem
    q["stem"] = stem


REPAIR = {}


def repair(i, why, **fields):
    """mend an item whose fields were crossed with a neighbour's in authoring; a multi item must then key the true set"""
    q = ITEM[i][0]
    for k, v in fields.items():
        q[k] = v
    REPAIR[i] = why
    if q["format"] == "multi":
        check(i + " repaired key asserts exactly the true statements",
              {k for k, v in q["verdicts"].items() if v["tf"]} == opt_set(q["options"]["ABCD".index(q["answer"])]))


def best_path(i):
    """the shortest elimination path (fewest statements) that ends at the key"""
    q = ITEM[i][0]
    tf = {k: v["tf"] for k, v in q["verdicts"].items()}
    sets = [opt_set(o) for o in q["options"]]
    for r in range(1, 5):
        for perm in itertools.permutations("ABCD", r):
            left = list(range(4))
            fine = True
            for s in perm:
                if len(left) <= 1:
                    fine = False
                    break
                left = [k for k in left if (s in sets[k]) == tf[s]]
            if fine and left == ["ABCD".index(q["answer"])]:
                return perm
    raise SystemExit("FAIL " + i + " has no elimination path")


def M(i, lead, reasons, tail=None, viz=None):
    """multi item: a lead line on the tool, then an elimination path. reasons is a dict (the shortest path is
    computed and must find a reason for each statement on it) or a list of (letter, reason) for a chosen path."""
    if isinstance(reasons, list):
        order = reasons
    else:
        p = best_path(i)
        for s in p:
            check(f"{i} has a reason for {s} (path {''.join(p)})", s in reasons)
        order = [(s, reasons[s]) for s in p]
    add(i, [lead] + elim(i, order) + ([tail] if tail else []), viz=viz)


def O(i, lead):
    """order item: settle the positions one at a time, dropping options, until one is left"""
    q = ITEM[i][0]
    txt = {t[0]: t[2:].strip(" .") for t in q["items"]}
    seqs = {L: [x.strip() for x in o.split(",")] for L, o in zip("ABCD", q["options"])}
    key = seqs[q["answer"]]
    check(i + " order key is a permutation of the steps", sorted(key) == sorted(txt))
    left = list("ABCD")
    work = [lead]
    for k, x in enumerate(key):
        if len(left) == 1:
            break
        left = [L for L in left if seqs[L][k] == x]
        t = txt[x][0].lower() + txt[x][1:]
        tail = f"only option {left[0]} is left." if len(left) == 1 else "options " + ", ".join(left) + " remain."
        work.append(("First" if k == 0 else "Then") + f" {x} ({t}): {tail}")
    check(i + " order elimination ends at the key", left == [q["answer"]])
    work.append("Full order: " + " → ".join(key) + ".")
    add(i, work)


def MT(i, lead, order):
    """match item: order is [(List I letter, reason)]; each pair settled drops the options that pair it differently"""
    q = ITEM[i][0]
    maps = {L: dict(p.strip().split("-") for p in o.split(",")) for L, o in zip("ABCD", q["options"])}
    key = maps[q["answer"]]
    right = {p[1].split(".")[0].strip(): p[1].split(".", 1)[1].strip() for p in q["pairs"]}
    left = list("ABCD")
    work = [lead]
    for n, (a, why) in enumerate(order):
        check(f"{i} {a} not already decided", len(left) > 1)
        left = [L for L in left if maps[L][a] == key[a]]
        tail = f"only option {left[0]} is left." if len(left) == 1 else "options " + ", ".join(left) + " remain."
        work.append(("Pair " if n == 0 else "Then ") + f"{a} with {key[a]} ({why}): {tail}")
    check(f"{i} matching ends at the key", left == [q["answer"]])
    work.append("Full match: " + ", ".join(f"{a}–{key[a]}" for a in "ABCD") + ".")
    add(i, work)


if "--paths" in sys.argv:
    for i, (q, path) in ITEM.items():
        if q["format"] == "multi" and re.search(sys.argv[-1], i):
            try:
                print(i, "".join(best_path(i)))
            except SystemExit as e:
                print(i, e)
    raise SystemExit

# ======================================================================================================
# Batch 1: inference topics 1-4 (sufficiency, completeness and Basu, Rao-Blackwell and Lehmann-Scheffe, MLE)
# ======================================================================================================

# ---- inference-t1: sufficiency ----
add("inf-t1-m-01", ["Factorise: L(β) = β^(nα)/Γ(α)ⁿ · (∏xᵢ)^(α−1) · e^(−βΣxᵢ).",
                    "Sort: (∏xᵢ)^(α−1) has no β (α is known), so it goes to h(x); β meets the data only in e^(−βΣxᵢ).",
                    "So T = Σxᵢ. Trap: ∏xᵢ joins the statistic only when α is unknown too."], key="Σxᵢ")

check("inf-t1-m-02", comb(12, 5) == 792)
add("inf-t1-m-02", ["Value: T = Σxᵢ = 5 successes.",
                    f"Count: the sequences with T = 5 are the ways to place 5 successes in 12 slots, C(12, 5) = {comb(12, 5)}.",
                    "Why it matters: given T = 5, each of the 792 is equally likely (p cancels), which is sufficiency made concrete. Trap: 2¹² = 4096 counts every sequence."], L="B")

M("inf-t1-m-03", "Tool: write the density as an indicator, 1{θ < x₍₁₎} · 1{x₍ₙ₎ < θ + 1}; θ sits in the support, so there is no exponential form.",
  {"A": "both indicators touch θ, so both extremes are needed", "C": "a support that moves with θ rules out exponential form"})

M("inf-t1-m-08", "Tool: minimal = a function of every sufficient statistic. Completeness and ancillarity are separate properties.",
  {"B": "N(θ, θ²) has a minimal sufficient statistic that is not complete"})

add("inf-t1-m-04", ["Unknowns: μ and σ² both, so the exponent needs t₁ = x and t₂ = x².",
                    "Value: T = (Σxᵢ, Σxᵢ²) = (50, 270), dimension 2, matching the 2-dimensional parameter (full rank).",
                    "Trap: (5, 27) divides both sums by n; that is a one-to-one function of T, but not the T the question defined."], L="D")

add("inf-t1-m-05", ["Rule: f(x; θ) = g(T(x); θ) · h(x). g carries θ and sees the data only through T; h is free of θ.",
                    "Screen: the theorem also covers supports that depend on θ (via indicators), so B is false; h may never contain θ, so C is false.",
                    "D is false: g sees the data only through T, not through every observation."], L="A")

xs6 = [2.1, 0.7, 3.6, 1.9]
check("inf-t1-m-06", max(xs6) == 3.6)
add("inf-t1-m-06", ["Statistic: for U(0, θ), L(θ) = θ⁻⁴ · 1{θ ≥ x₍₄₎}, so T = x₍₄₎ = max(2.1, 0.7, 3.6, 1.9) = 3.6.",
                    "Range: any θ < 3.6 would make the observation 3.6 impossible, so θ ≥ 3.6.",
                    f"Trap: the sum {dec(sum(xs6), 1)} belongs to a different family."], L="B")

add("inf-t1-m-07", ["Factorise: L(θ) = θ⁻⁶ exp(−Σxᵢ/θ), so θ meets the data only through Σxᵢ.",
                    "Value: Σxᵢ = 42.",
                    "Trap: 7 = x̄ is the estimate of θ, not the statistic's value; the product 10080 never meets θ."], L="C")

add("inf-t1-m-09", ["Factorise: L(θ) = θ²ⁿ · (∏xᵢ) · exp(−θΣxᵢ).",
                    "Sort: ∏xᵢ has no θ, so it goes to h; one exponential term with t(x) = x gives T = Σxᵢ.",
                    "One natural parameter, so the family is one-dimensional and full rank."], L="A")

O("inf-t1-m-10", "Rule: the support decides the method, so check it before any algebra; minimality is argued last.")

add("inf-t1-m-11", ["Definition: T is sufficient when the conditional law of the sample given T = t is free of θ.",
                    "Screen: unbiasedness and minimum variance are properties of estimators, not of sufficiency.",
                    "Trap: the MLE is usually a function of a sufficient statistic, but that is not the definition."], L="C")

add("inf-t1-m-12", ["Unknowns: only μ (σ² = 1 is given), so one coordinate.",
                    "Factorise: exp(μΣxᵢ − nμ²/2) · h(x), so T = ΣXᵢ = 18 (x̄ = 3).",
                    "Trap: Σxᵢ² is needed only when σ² is unknown too."], L="D")

xs13 = [1, 2, 4, 8]
check("inf-t1-m-13", sum(xs13) == 15 and abs(sum(log(x) for x in xs13) - 4.159) < 5e-4)
add("inf-t1-m-13", ["Unknowns: α and β, so the gamma is a 2-parameter exponential family in (log x, x).",
                    f"Value: Σxᵢ = 15 and Σ log xᵢ = log 64 = {dec(sum(log(x) for x in xs13), 3)}.",
                    "Tell-tale: a sum of logs, not of squares, marks the gamma rather than the normal."], L="A")

M("inf-t1-m-14", "Tool: a one-to-one function of a sufficient T stays sufficient; the whole sample is always sufficient.",
  {"C": "the sample itself is sufficient and has full dimension"})

xs15 = [2.3, 2.9, 2.5, 3.1]
add("inf-t1-m-15", ["Likelihood: 1 exactly when θ ≤ x₍₁₎ and x₍₄₎ ≤ θ + 1, and 0 otherwise.",
                    f"Value: (x₍₁₎, x₍₄₎) = ({min(xs15)}, {max(xs15)}).",
                    "Trap: both ends of the support move with θ, so the maximum alone is not enough (it would be for U(0, θ))."], L="C")

M("inf-t1-m-16", "Tool: minimal = a function of every sufficient statistic; the likelihood-ratio criterion characterises it.",
  {"B": "U(θ, θ + 1) is minimal sufficient but not complete"})

check("inf-t1-m-17 s2", F(90 - F(20 ** 2, 5), 4) == F(5, 2))
add("inf-t1-m-17", ["Unknowns: μ and σ², so T = (ΣXᵢ, ΣXᵢ²) = (20, 90).",
                    f"Check D: x̄ = 4 and s² = (90 − 20²/5)/4 = {fr(F(90 - F(20 ** 2, 5), 4))}, not 2.0 (2.0 divides by n).",
                    "Trap: C mixes x̄ with the value 20."], L="A")

add("inf-t1-m-18", ["Screen: the sample itself is sufficient (C true); order statistics are sufficient for iid data (D true).",
                    "U(θ, θ + 1) has a 2-dimensional minimal sufficient statistic for a 1-dimensional θ, so A is true.",
                    "B is the false claim: sufficiency says nothing about reducing to one number."], L="B")

add("inf-t1-m-19", ["Family: the Cauchy location model is not an exponential family.",
                    "Ratio: f(x; θ)/f(y; θ) is free of θ only when x and y are permutations of each other.",
                    "So the order statistics are minimal sufficient; no reduction to x̄ or the median is possible."], L="C")

O("inf-t1-m-20", "Rule: the density (with its indicators) comes first, the conclusion last; the split and the h-check go between.")

# ---- inference-t2: completeness and Basu ----
add("inf-t2-m-01", ["Definition: E_θ[g(T)] = 0 for every θ forces g(T) = 0 with probability 1.",
                    "Screen: 'for some θ' (B) is far too weak; D is the definition of ancillary.",
                    "Trap: C is about the variance and has nothing to do with completeness."], L="A")

check("inf-t2-m-02", F(6, 5) * F(7, 2) == F(21, 5))
add("inf-t2-m-02", ["Bias: E[X₍₅₎] = 5θ/6, so (6/5)X₍₅₎ is unbiased.",
                    "UMVUE: X₍₅₎ is complete sufficient, so Lehmann–Scheffé applies: (6/5)(3.5) = 4.2.",
                    "Sanity: the estimate must exceed the sample maximum; C scales the wrong way."], L="B")

M("inf-t2-m-03", "Tool: Basu needs T complete AND sufficient, and A ancillary; then T and A are independent for every θ.",
  {"B": "without completeness the conclusion fails"})

check("inf-t2-m-04", F(4 - 1, 4 + 1) == F(3, 5))
add("inf-t2-m-04", ["Write Xᵢ = θ + Uᵢ with Uᵢ ~ U(0, 1); the range R = U₍₄₎ − U₍₁₎ is free of θ.",
                    f"Mean: E[R] = (n − 1)/(n + 1) = {fr(F(3, 5))}.",
                    "So g(T) = R − 3/5 has mean 0 for every θ but is not 0: T is not complete (it is still sufficient)."], L="D")

add("inf-t2-m-05", ["Rule: a full-rank exponential family gives a complete statistic.",
                    "N(θ, θ²) is curved: a 2-dimensional (ΣX, ΣX²) for a 1-dimensional θ, so full rank fails.",
                    "Poisson, Bernoulli and exponential are full rank, so their statistics are complete."], L="A")

check("inf-t2-m-06", F(3 * 2, 4 * 3) == F(1, 2))
add("inf-t2-m-06", ["Value: T(T − 1)/(n(n − 1)) = 3·2/(4·3) = 0.5.",
                    "Reason: E[T(T − 1)] = n(n − 1)p², and T is complete sufficient, so Lehmann–Scheffé makes it the UMVUE.",
                    "Trap: D gives the right number with an over-claim; UMVUE is best among unbiased estimators only."], L="B")

M("inf-t2-m-07", "Tool: complete + sufficient gives minimal (Bahadur); one non-zero g with zero mean disproves completeness.",
  {"A": "sufficiency does not give completeness", "B": "Bahadur's theorem"})

add("inf-t2-m-08", ["Exponential form: θe^(−θx) = c(θ) exp(w(θ)t(x)) with w(θ) = −θ, t(x) = x.",
                    "One natural parameter, and −θ fills an open interval, so the family is full rank.",
                    "So T = Σxᵢ is complete sufficient, dimension 1."], L="D")

add("inf-t2-m-09", ["Write: Σ_t g(t) e^(−nλ)(nλ)^t/t! = 0 for all λ > 0; divide by e^(−nλ).",
                    "What remains is Σ_t [g(t)nᵗ/t!] λᵗ = 0, a power series vanishing on an interval, so every coefficient is 0.",
                    "So g(t) = 0 for all t. Trap: B is the binomial ending (finite sum, polynomial)."], L="A")

O("inf-t2-m-10", "Rule: completeness is a property of T's family, so its distribution must be written first; the uniqueness result closes.")

add("inf-t2-m-11", ["Definition: T is ancillary when its distribution does not depend on θ.",
                    "Screen: B is the condition inside completeness; A mixes two unrelated properties.",
                    "Trap: independence from a complete sufficient statistic is Basu's conclusion, not the definition."], L="C")

check("inf-t2-m-12", F(7, 6) * F(21, 5) == F(49, 10))
add("inf-t2-m-12", ["Bias: E[X₍₆₎] = 6θ/7, so (7/6)X₍₆₎ is unbiased.",
                    "Value: (7/6)(4.2) = 4.9.",
                    "Sanity: the estimate must exceed the maximum 4.2; C (3.6) scales the wrong way."], L="D")

M("inf-t2-m-13", "Tool: completeness is defined for the family of T's laws; a full-rank exponential family delivers it.",
  {"B": "it is a property of the family, not of one law"})

add("inf-t2-m-14", ["Expand: −(x − μ)²/(2σ²) = −x²/(2σ²) + (μ/σ²)x − μ²/(2σ²).",
                    "The term with both parameter and data is (μ/σ²)·x, so η = μ/σ² and T(x) = x.",
                    "The −x²/(2σ²) term has no μ and belongs to h(x)."], L="B")

add("inf-t2-m-15", ["Statement: a complete sufficient statistic is independent of every ancillary statistic.",
                    "Screen: D drops completeness, which is essential; A reverses the logic.",
                    "Trap: B is a paraphrase of ancillarity, not the theorem."], L="C")

add("inf-t2-m-16", ["Check 1: with σ² known, X̄ is complete sufficient for μ.",
                    "Check 2: S² is unchanged by a shift of all observations, so its law is free of μ (ancillary).",
                    "Basu: X̄ and S² are independent. Trap: with σ² unknown, S² is no longer ancillary."], L="D")

M("inf-t2-m-17", "Tool: complete sufficient T gives Lehmann–Scheffé (unique UMVUE) and Basu (independence from ancillaries).",
  {"A": "Lehmann–Scheffé", "C": "completeness forces uniqueness", "D": "attaining the bound needs the score to factorise"})

add("inf-t2-m-18", ["Unbiased: E[T/n] = nλ/n = λ.",
                    "UMVUE: an unbiased function of the complete sufficient T, so T/n = 10/5 = 2.",
                    "Trap: T estimates nλ; T/(n − 1) is biased upward."], L="B")

add("inf-t2-m-19", ["Rule: look for a full-rank exponential family.",
                    "Poisson: one natural parameter filling an interval, so ΣXᵢ is complete.",
                    "Screen: U(θ, θ + 1) has an ancillary range; N(θ, θ²) is curved; the Cauchy is not exponential."], L="C")

O("inf-t2-m-20", "Rule: everything is stated relative to the complete sufficient statistic, so identify it first; conclude last.")

# ---- inference-t3: Rao-Blackwell and Lehmann-Scheffe ----
add("inf-t3-m-01", ["Unbiased: E[E(δ | T)] = E(δ) by the tower property.",
                    "Variance: Var(δ) = E[Var(δ | T)] + Var(η), so Var(η) ≤ Var(δ).",
                    "Screen: T must be sufficient (else η depends on θ); the inequality need not be strict; UMVUE needs completeness."], L="A")

v2 = F(4, 5) ** 3
check("inf-t3-m-02", float(v2) == 0.512)
add("inf-t3-m-02", ["Plug in: ((n − 1)/n)^T = (4/5)³.",
                    f"Value: {dec(v2, 3)}.",
                    f"Trap: e^(−x̄) = e^(−0.6) = {dec(exp(-0.6), 3)} is the plug-in MLE, biased."], L="B")

M("inf-t3-m-03", "Tool: Lehmann–Scheffé needs completeness; the UMVUE is not invariant and can fall outside the target's range.",
  {"B": "uniqueness needs completeness"})

check("inf-t3-m-04", F(4 * 3, 6 * 5) == F(2, 5) and F(4, 6) ** 2 == F(4, 9))
add("inf-t3-m-04", ["UMVUE: 4·3/(6·5) = 12/30 = 0.400.",
                    f"Plug-in: p̂² = (4/6)² = {dec(F(4, 9), 3)}.",
                    "Compare: the UMVUE is smaller, because p̂² is biased upward for p²."], L="D")

add("inf-t3-m-05", ["Rule: Lehmann–Scheffé needs a complete sufficient statistic.",
                    "N(θ, θ²) is curved, so (ΣX, ΣX²) is minimal sufficient but not complete.",
                    "U(0, θ), Bernoulli and Poisson all have complete sufficient statistics."], L="A")

check("inf-t3-m-06", F(9, 8) * 6 == F(27, 4))
add("inf-t3-m-06", ["UMVUE: (n + 1)/n · x₍ₙ₎ = (9/8)(6) = 6.75.",
                    "MLE: x₍ₙ₎ = 6.",
                    "Sanity: the UMVUE must be above the maximum; C scales the wrong way."], L="B")

M("inf-t3-m-07", "Tool: Rao–Blackwell keeps unbiasedness (tower property) and needs sufficiency so that E[δ | T] is a statistic.",
  {"A": "equality when δ is already a function of T", "B": "the tower property"})

check("inf-t3-m-08", F(6, 24) == F(1, 4) and abs(5 / 24 - 0.2083) < 5e-5)
add("inf-t3-m-08", ["MLE: n/Σxᵢ = 6/24 = 0.250.",
                    f"UMVUE: E[1/ΣX] = λ/(n − 1), so (n − 1)/Σxᵢ = 5/24 = {dec(5 / 24, 4)}.",
                    "Sanity: the UMVUE shrinks the MLE by (n − 1)/n, so it is the smaller one."], L="D")

check("inf-t3-m-09", 16 - F(5, 10) == F(31, 2))
add("inf-t3-m-09", ["Bias: E[X̄²] = μ² + σ²/n, and σ²/n = 5/10 = 0.5.",
                    "UMVUE: x̄² − σ²/n = 16 − 0.5 = 15.5.",
                    "Trap: subtracting σ² = 5 gives 11.0."], L="A")

O("inf-t3-m-10", "Rule: the complete sufficient statistic decides what you condition on, so it comes first; Lehmann–Scheffé closes.")

add("inf-t3-m-11", ["Requirement: T sufficient, so E[δ(X) | T] is free of θ and is a statistic.",
                    "Screen: completeness is Lehmann–Scheffé's extra; the loss need only be convex; δ is any unbiased estimator.",
                    "So C."], L="C")

check("inf-t3-m-12", F(8 * 7, 16) == F(7, 2))
add("inf-t3-m-12", ["Plug in: T(T − 1)/n² = 8·7/16 = 3.5.",
                    "Compare: x̄² = 4 overstates λ², since E[X̄²] = λ² + λ/n.",
                    "Sanity: the UMVUE of λ² sits below x̄²."], L="D")

M("inf-t3-m-13", "Tool: Rao–Blackwell improves any unbiased δ under convex loss; uniqueness needs completeness.",
  {"B": "uniqueness needs Lehmann–Scheffé"})

c5 = sqrt(2 / 4) * Gamma(2.5) / Gamma(2)
check("inf-t3-m-14", abs(3 / c5 - 3.19) < 0.005)
add("inf-t3-m-14", [f"Constant: c₅ = √(2/4) · Γ(5/2)/Γ(2) = {dec(c5, 4)}.",
                    f"Unbiased: s/c₅ = 3/{dec(c5, 4)} = {dec(3 / c5, 2)}.",
                    "Sanity: s underestimates σ, so the answer must exceed 3."], L="B")

add("inf-t3-m-15", ["If δ = h(T), then E[δ | T] = δ.",
                    "Nothing changes: the equality case of the theorem.",
                    "It signals you already hold the UMVUE."], L="C")

add("inf-t3-m-16", ["Symmetry: given T = t, the t successes are equally likely in any of the n positions.",
                    "So P(X₁ = 1 | T = t) = t/n, and E[X₁ | T] = T/n = x̄.",
                    "Check: E[T/n] = p. Trap: B is the UMVUE of p²."], L="D")

M("inf-t3-m-17", "Tool: Lehmann–Scheffé: any unbiased function of a complete sufficient T is the unique UMVUE.",
  {"C": "the exponential rate's UMVUE sits above the bound"})

check("inf-t3-m-18", F(13, 12) * 9 == F(39, 4))
add("inf-t3-m-18", ["UMVUE: (n + 1)/n · x₍ₙ₎ = (13/12)(9) = 9.75.",
                    "Variance: θ²/(n(n + 2)), of order 1/n².",
                    "Trap: θ²/n is the regular rate; a boundary support beats it."], L="B")

add("inf-t3-m-19", ["Fact: the Cramér–Rao bound is attained only when the score factorises as A(θ)[T − g(θ)].",
                    "When it does not, no unbiased estimator reaches the bound, and the UMVUE is still the best.",
                    "Example: the exponential rate's UMVUE (n − 1)/ΣX has variance above the bound."], L="C")

O("inf-t3-m-20", "Rule: find the complete sufficient statistic and verify completeness before building on it.")

# ---- inference-t4: MLE ----
add("mle-m-01", ["Log-likelihood: ℓ(θ) = n log θ + (θ − 1)Σ log xᵢ.",
                 "Score: n/θ + Σ log xᵢ = 0, so θ̂ = −n/Σ log xᵢ.",
                 "Sign check: log xᵢ < 0 on (0, 1), so the minus sign keeps θ̂ positive."], L="A")

add("mle-m-02", ["Log-likelihood: n log p + (Σxᵢ − n) log(1 − p); solve to get p̂ = n/Σxᵢ = 6/24 = 0.25.",
                 "Invariance: E[X] = 1/p, so its MLE is 1/0.25 = 4 = x̄.",
                 "Trap: D swaps the two."], L="B")

M("mle-m-03", "Tool: the likelihood θ⁻ⁿ is decreasing on θ ≥ x₍ₙ₎, so the maximum sits on the boundary, not at a zero derivative.",
  {"C": "x₍ₙ₎ is itself the complete sufficient statistic"})

check("mle-m-04", F(60, 16) == F(15, 4) and F(60, 15) == 4)
add("mle-m-04", ["MLE: Σ(xᵢ − x̄)²/n = 60/16 = 3.75.",
                 "Unbiased: Σ(xᵢ − x̄)²/(n − 1) = 60/15 = 4.",
                 "So s² is larger (n − 1 < n)."], L="D")

add("mle-m-05", ["Invariance: the MLE of g(θ) is g(θ̂).",
                 "So ψ̂ = e^(−2θ̂).",
                 "Trap: B differentiates; C takes an expectation."], L="A")

M("mle-m-06", "Tool: L(θ) is the joint density at the fixed data, read as a function of θ; it is not a density in θ.",
  {"A": "it need not integrate to 1 over θ", "C": "log is increasing, so the maximiser is unchanged"})

check("mle-m-07", F(4, 10) / 5 == F(2, 25))
add("mle-m-07", ["Asymptotics: Var(λ̂) ≈ 1/(nI(λ)) = λ²/n.",
                 "SE: λ̂/√n = 0.4/5 = 0.08.",
                 "Trap: dividing by n gives 0.016."], L="C")

add("mle-m-08", ["Under regularity: consistency, asymptotic normality and invariance hold.",
                 "Unbiasedness fails at finite n: σ̂² is biased low, the exponential rate MLE biased high.",
                 "So D."], L="D")

check("mle-m-09", abs(3.8 ** 2 - 14.44) < 1e-9)
add("mle-m-09", ["MLE: θ̂ = x₍₃₎ = 3.8.",
                 f"Invariance: θ̂² = 3.8² = {dec(3.8 ** 2, 2)}.",
                 "Bias: E[X₍ₙ₎] = nθ/(n + 1) = 3θ/4."], L="A")

O("mle-m-10", "Rule: a support that depends on θ rules out differentiation, so check the support first.")

add("mle-m-11", ["Definition: θ̂ maximises L(θ) at the observed data.",
                 "Screen: A is the method of moments; B and D are other criteria.",
                 "So C."], L="C")

check("mle-m-12", abs(exp(-3) - 0.0498) < 5e-5)
add("mle-m-12", ["MLE: λ̂ = x̄ = 24/8 = 3.",
                 f"Invariance: P(X = 0) = e^(−λ), so its MLE is e^(−3) = {dec(exp(-3), 4)}.",
                 f"Trap: B is the UMVUE ((n − 1)/n)^T = (7/8)²⁴ = {dec((7 / 8) ** 24, 4)}."], L="D")

M("mle-m-13", "Tool: the MLE is invariant and, under regularity, consistent and asymptotically efficient; it is not unbiased in general.",
  {"B": "σ̂² for the normal is biased"})

check("mle-m-14", F(3, 10) / (1 - F(3, 10)) == F(3, 7))
add("mle-m-14", ["MLE: p̂ = 3/10 = 0.3.",
                 f"Invariance: odds = p̂/(1 − p̂) = 0.3/0.7 = {dec(3 / 7, 4)}.",
                 "Trap: D inverts the ratio; below p = 0.5 the odds are below 1."], L="B")

add("mle-m-15", ["Likelihood: L(θ) = θ⁻ⁿ · 1{θ ≥ x₍ₙ₎}, strictly decreasing where positive.",
                 "So the maximum is at the smallest admissible θ, x₍ₙ₎.",
                 "Trap: D sounds similar, but the reason is the boundary, and the derivative is −nθ⁻ⁿ⁻¹."], L="C")

check("mle-m-16", F(76, 20) == F(19, 5) and F(76, 19) == 4)
add("mle-m-16", ["MLE: 76/20 = 3.8.",
                 "Unbiased: 76/19 = 4.0.",
                 "So s² is larger."], L="D")

M("mle-m-17", "Tool: θ̂ = x̄; invariance gives the rate 1/x̄, but expectations do not pass through 1/x.",
  {"C": "E[1/X̄] = nλ/(n − 1)"})

xs18 = [2.4, 0.9, 3.7, 1.1, 3.2]
check("mle-m-18", max(xs18) == 3.7 and abs(sum(xs18) / 5 - 2.26) < 1e-9)
add("mle-m-18", ["MLE for U(0, θ): the sample maximum, 3.7.",
                 f"Screen: x̄ = {dec(sum(xs18) / 5, 2)} and 2x̄ = {dec(2 * sum(xs18) / 5, 2)} are moment answers.",
                 "Any value below 3.7 gives zero likelihood."], L="B")

add("mle-m-19", ["General properties: invariance (always), consistency and asymptotic normality (under regularity).",
                 "Unbiasedness is not general.",
                 "So C."], L="C")

O("mle-m-20", "Rule: write ℓ(θ), solve the score equation, confirm a maximum, and only then apply invariance.")


# ======================================================================================================
# Batch 2: inference topics 5-8 (moments and least squares, Cramer-Rao, Bayes, decision theory)
# ======================================================================================================

# ---- inference-t5: method of moments, minimum chi-square, least squares ----
add("inf-t5-m-01", ["Recipe: k parameters, so equate the first k sample moments to the population moments and solve.",
                    "Screen: B is least squares for a location; C is a constrained likelihood; D matches quantiles.",
                    "So A."], L="A")

check("inf-t5-m-02", F(5, 10) == F(1, 2) and F(10, 1) / F(1, 2) == 20)
add("inf-t5-m-02", ["Divide: αβ²/(αβ) = β, so β̃ = m₂/x̄ = 5/10 = 0.5.",
                    "Then α̃ = x̄/β̃ = 10/0.5 = 20.",
                    "Check: α̃β̃ = 10 = x̄ and α̃β̃² = 5 = m₂."], L="B")

M("inf-t5-m-03", "Tool: moment estimators are consistent (law of large numbers) but neither unbiased nor efficient in general.",
  {"B": "σ̃² divides by n and is biased", "C": "the MLE is asymptotically efficient, not the moment estimator"})

h4 = sqrt(12 * 12) / 2
check("inf-t5-m-04", (8 - h4, 8 + h4) == (2, 14))
add("inf-t5-m-04", ["Moments: (a + b)/2 = x̄ = 8 and (b − a)²/12 = m₂ = 12.",
                    "So b − a = √144 = 12, half-range 6.",
                    "Hence ã = 2, b̃ = 14; check (14 − 2)²/12 = 12."], L="D")

add("inf-t5-m-05", ["Need: the moments being matched must exist.",
                    "The Cauchy has no finite mean, so there is nothing for x̄ to equal.",
                    "The others are fine: U(0, θ) gives 2x̄; two parameters just need two equations."], L="A")

e6 = F(6 * 3, 5)
check("inf-t5-m-06", e6 == F(18, 5) and e6 - 3 == F(3, 5))
add("inf-t5-m-06", ["Mean: E[λ̃] = n · E[1/ΣX] = nλ/(n − 1) = 6·3/5 = 3.6.",
                    "Bias: 3.6 − 3 = 0.6 = λ/(n − 1).",
                    "Trap: E[1/X̄] ≠ 1/E[X̄]; 1/x is convex, so the bias is positive."], L="B")

M("inf-t5-m-07", "Tool: minimum chi-square divides by the expected count; the modified version divides by the observed count.",
  {"A": "that is the criterion", "B": "the modified version uses Oᵢ"})

check("inf-t5-m-08", F(290, 10) - 25 == 4)
add("inf-t5-m-08", ["Mean: μ̃ = x̄ = 50/10 = 5.",
                    "Variance: σ̃² = Σxᵢ²/n − x̄² = 29 − 25 = 4 (divisor n).",
                    f"Trap: 4.44 = 40/9 is the unbiased s², not the moment estimate."], L="D")

add("inf-t5-m-09", ["Moment equation: θ/2 = x̄, so θ̃ = 2x̄ = 6.",
                    "Check against the data: a 7 was observed, so any θ < 7 has zero likelihood.",
                    "So θ̃ = 6 is not usable; report x₍₆₎ = 7 (MLE) with the reason."], L="A")

O("inf-t5-m-10", "Rule: count the parameters first, so you write the right number of equations.")

add("inf-t5-m-11", ["Need: the population moments must exist and be finite.",
                    "Screen: differentiability is an MLE concern; a moving support troubles Cramér–Rao, not this method.",
                    "So C."], L="C")

add("inf-t5-m-12", ["Equation: E[X] = θ, so θ̃ = x̄ = 60/12 = 5.",
                    "Bias: E[X̄] = θ exactly, so unbiased.",
                    "Trap: 0.2 is the rate 1/x̄, a different parameter."], L="D")

M("inf-t5-m-13", "Tool: moment estimators trade efficiency for closed forms; they often start an MLE search.",
  {"C": "the MLE is the efficient one"})

check("inf-t5-m-14", sqrt(3 * 12) == 6)
add("inf-t5-m-14", ["First moment: E[X] = 0 for every θ, so it carries no information.",
                    "Second: Var(X) = (2θ)²/12 = θ²/3 = m₂, so θ̃ = √(3 · 12) = 6.",
                    "Trap: 2x̄ = 0.4 is the U(0, θ) answer."], L="B")

add("inf-t5-m-15", ["Fact: 2x̄ < x₍ₙ₎ means a parameter value the data rule out.",
                    "Answer: say the estimate is inadmissible and give x₍ₙ₎ (or (n + 1)x₍ₙ₎/n) with the reason.",
                    "Trap: rounding up or dropping data hides the problem."], L="C")

check("inf-t5-m-16", F(16, 4) == 4 and F(16, 16) == 1)
add("inf-t5-m-16", ["Scale: β̃ = m₂/x̄ = 16/4 = 4.",
                    "Shape: α̃ = x̄²/m₂ = 16/16 = 1.",
                    "Read: shape 1 is the exponential (variance = mean²), mean 4."], L="D")

M("inf-t5-m-17", "Tool: least squares needs only the mean model; Gauss–Markov makes it BLUE; it equals the MLE only under normal errors.",
  {"C": "only under normal errors"})

check("inf-t5-m-18", F(30, 20) == F(3, 2) and 10 - F(3, 2) * 4 == 4)
add("inf-t5-m-18", ["Slope: β̂₁ = S_xy/S_xx = 30/20 = 1.5.",
                    "Intercept: β̂₀ = ȳ − β̂₁x̄ = 10 − 1.5 × 4 = 4.",
                    "Check: the line passes through (4, 10)."], L="B")

add("inf-t5-m-19", ["Change: the modified version puts Oᵢ in the denominator instead of npᵢ(θ).",
                    "Effect: θ appears only in the numerator, so minimising is easier.",
                    "Both are asymptotically equivalent to the MLE for multinomial data."], L="C")

O("inf-t5-m-20", "Rule: count the parameters, write the moments in terms of them, equate and solve, then check the answer lies in the parameter space.")

# ---- inference-t6: Cramer-Rao and Fisher information ----
add("inf-t6-m-01", ["Definition: I(θ) = −E[∂²ℓ/∂θ²] = E[(∂ℓ/∂θ)²] under regularity.",
                    "Screen: the score has mean 0 (B wrong); evaluating at θ̂ gives observed information (D).",
                    "So A."], L="A")

check("inf-t6-m-02", abs(0.4 * 0.6 / 25 - 0.0096) < 1e-12)
add("inf-t6-m-02", ["Information: I(p) = 1/(p(1 − p)), so the bound is p(1 − p)/n = 0.24/25 = 0.0096.",
                    "Var(x̄) = p(1 − p)/n, the same, so x̄ attains it.",
                    "Trap: 0.24 forgets to divide by n."], L="B")

M("inf-t6-m-03", "Tool: bound [g′(θ)]²/(nI(θ)), or (1 + b′)²/(nI) for a biased T; it needs a θ-free support.",
  {"C": "the exponential rate's UMVUE sits above it"})

check("inf-t6-m-04", F(16, 4) == 4)
add("inf-t6-m-04", ["One observation: I₁(λ) = 1/λ = 0.25.",
                    "Total: Iₙ = n/λ = 16/4 = 4, so the bound is 1/4 = 0.25.",
                    "Check: Var(x̄) = λ/n = 0.25, so x̄ attains it."], L="D")

add("inf-t6-m-05", ["Regularity: the support must not depend on θ.",
                    "U(0, θ) breaks it, so differentiation under the integral fails.",
                    "Discrete data and bounded parameters are no obstacle."], L="A")

check("inf-t6-m-06", F(36, 9) == 4)
add("inf-t6-m-06", ["One observation: I₁(μ) = 1/σ² = 1/9.",
                    "Total: Iₙ = 36/9 = 4, bound 1/4 = 0.25.",
                    "Check: Var(X̄) = 9/36 = 0.25. Trap: σ² = 9 is the variance, not σ."], L="B")

M("inf-t6-m-07", "Tool: Var(T) = bound proves UMVUE; the bound is attained iff the score is A(θ)[T − θ]; efficiency is at most 1.",
  {"A": "MLE efficiency is only asymptotic", "B": "the standard shortcut to a UMVUE"})

check("inf-t6-m-08", F(4, 10) / F(4, 8) == F(4, 5))
add("inf-t6-m-08", ["Bound: I(λ) = 1/λ², so λ²/n = 4/10 = 0.4.",
                    "Variance of the UMVUE: λ²/(n − 2) = 4/8 = 0.5.",
                    "Efficiency: 0.4/0.5 = 0.8. Trap: 1.25 is the ratio upside down."], L="D")

add("inf-t6-m-09", ["Bound: 1/(nI(θ)) = θ²/n.",
                    "Var(X̄) = θ²/n, the same, so x̄ attains it.",
                    "Trap: 1/(nθ²) inverts the reciprocal."], L="A")

O("inf-t6-m-10", "Rule: check regularity first; with a moving support there is no bound to compute.")

add("inf-t6-m-11", ["Statement: Var(T) ≥ 1/(nI(θ)) for unbiased T, under regularity.",
                    "Screen: a biased T has a different bound; the MLE is not singled out.",
                    "So C."], L="C")

check("inf-t6-m-12", 50 * 4 == 200)
add("inf-t6-m-12", ["One observation: I₁ = 1/(0.5 × 0.5) = 4.",
                    "Total: Iₙ = 50 × 4 = 200, bound 1/200 = 0.005.",
                    "Check: Var(x̄) = 0.25/50 = 0.005."], L="D")

M("inf-t6-m-13", "Tool: information adds over iid observations and is an expectation, a function of θ.",
  {"C": "that is observed information"})

check("inf-t6-m-14", F(36, 9) == 4 and F(4, 8) == F(1, 2))
add("inf-t6-m-14", ["Bound: σ²/n = 36/9 = 4.",
                    "Efficiency: bound/Var(T) = 4/8 = 0.5.",
                    "Trap: 2 is the ratio upside down; efficiency never exceeds 1."], L="B")

add("inf-t6-m-15", ["Theorem: where regularity holds, no unbiased T beats the bound.",
                    "So either a condition fails (often a moving support) or the arithmetic is wrong.",
                    "So C."], L="C")

b16 = (1 - 2 * 0.4) ** 2 * 0.4 * 0.6 / 25
check("inf-t6-m-16", abs(b16 - 0.000384) < 1e-12)
add("inf-t6-m-16", ["Numerator: g′(p) = 1 − 2p, squared (1 − 2p)².",
                    "Bound: (1 − 2p)² p(1 − p)/n.",
                    f"At p = 0.4, n = 25: 0.04 × 0.24/25 = {dec(b16, 6)}."], L="D")

M("inf-t6-m-17", "Tool: e(T) = bound/Var(T); attainment needs the score to factorise; the MLE is efficient only asymptotically.",
  {"B": "only asymptotically"})

check("inf-t6-m-18", F(25, 40) == F(5, 8))
add("inf-t6-m-18", ["Bound: θ²/n = 25/40 = 0.625.",
                    "Var(X̄) = θ²/n = 0.625, so the efficiency is 1.",
                    "Note: for the rate parameter no unbiased estimator attains the bound."], L="B")

add("inf-t6-m-19", ["The bound uses the expected information −E[∂²ℓ/∂θ²], a function of θ.",
                    "Screen: observed information is one dataset's number; the likelihood itself is not used.",
                    "So C."], L="C")

O("inf-t6-m-20", "Rule: check regularity, compute I(θ) and the bound, then Var(T), then take the ratio.")

# ---- inference-t7: Bayes and conjugate priors ----
add("inference-t7-m-01", ["Update: Beta(α + x, β + n − x).",
                          "Here Beta(2 + 5, 3 + 3) = Beta(7, 6).",
                          "Check: the parameters sum to α + β + n = 13. Trap: Beta(7, 11) adds n, not n − x."], L="A")

add("inference-t7-m-02", ["Squared error → posterior mean.",
                          "Absolute error → median; 0–1 → mode.",
                          "So D."], L="D")

add("inference-t7-m-03", ["The marginal ∫ f(x | θ)π(θ)dθ is free of θ.",
                          "So it rescales the posterior without changing its shape.",
                          "Screen: it is not 1, and it depends on the data."], L="D")

check("inference-t7-m-04", F(2 + 10, 1 + 5) == 2)
add("inference-t7-m-04", ["Update: Gamma(α + Σx, β + n) = Gamma(12, 6).",
                          "Mean: 12/6 = 2.00.",
                          "Check: prior mean 2 and MLE 2 agree, so the weighted average is 2."], L="C")

add("inference-t7-m-05", ["Binomial likelihood ∝ θˣ(1 − θ)ⁿ⁻ˣ.",
                          "The Beta kernel θ^(α−1)(1 − θ)^(β−1) has the same shape, so Beta is conjugate.",
                          "Gamma suits the Poisson; normal a normal mean."], L="D")

add("inference-t7-m-06", ["Credible interval: P(a < θ < b | data) = 0.95.",
                          "Screen: A is the confidence-interval reading.",
                          "So D."], L="D")

check("inference-t7-m-07", F(10, 12) == F(5, 6))
add("inference-t7-m-07", ["Prior: uniform = Beta(1, 1), so the posterior is Beta(10, 2).",
                          f"Mean: 10/12 = {dec(F(10, 12), 4)} (Laplace's (x + 1)/(n + 2)).",
                          "Trap: 0.9 is the MLE (posterior mode)."], L="B")

add("inference-t7-m-08", ["Exponential likelihood: λⁿ e^(−λΣx).",
                          "Times λ^(α−1)e^(−βλ) gives Gamma(α + n, β + Σx).",
                          "Trap: A is the Poisson update, with the roles reversed."], L="D")

M("inference-t7-m-09", "Tool: for normal–normal, precisions add, so the posterior variance is smaller than both inputs.",
  {"B": "precisions add, not variances"})

pv = 1 / (F(1, 4) + F(3, 9))
check("inference-t7-m-10", pv == F(12, 7))
add("inference-t7-m-10", ["Precisions: 1/4 + n/σ² = 1/4 + 3/9 = 7/12.",
                          f"Variance: 12/7 = {dec(pv, 4)}.",
                          "Check: below both 4 and σ²/n = 3. Trap: 0.5833 is the precision."], L="B")

add("inference-t7-m-11", ["Jeffreys: π(p) ∝ √I(p).",
                          "I(p) = 1/(p(1 − p)), so π ∝ p^(−½)(1 − p)^(−½), Beta(½, ½).",
                          "Trap: the uniform prior is a different choice."], L="A")

MT("inference-t7-m-12", "Tool: losses map to posterior summaries — squared to mean, absolute to median, 0–1 to mode.",
   [("A", "squared error"), ("B", "absolute error")])

check("inference-t7-m-13", F(10, 50) == F(1, 5))
add("inference-t7-m-13", ["Weight on the prior mean: (α + β)/(α + β + n).",
                          "Here 10/(10 + 40) = 0.2.",
                          "Read: the prior counts as 10 observations against 40 real ones."], L="B")

add("inference-t7-m-14", ["Flat prior: posterior ∝ likelihood.",
                          "So the posterior mode is the MLE.",
                          "The mean (x + 1)/(n + 2) differs."], L="A")

M("inference-t7-m-15", "Tool: HPD is the shortest interval with the required probability.",
  {"B": "a confidence statement is about the procedure", "D": "the prior's weight fades as n grows"})

add("inference-t7-m-16", ["Conjugate posterior mean = w · prior mean + (1 − w) · MLE, with 0 < w < 1.",
                          "So it lies between the two.",
                          "So A."], L="A")

check("inference-t7-m-17", F(12 - 1, 8) == F(11, 8))
add("inference-t7-m-17", ["Update: Gamma(α + n, β + Σx) = Gamma(12, 8).",
                          "0–1 loss → mode: (12 − 1)/8 = 1.375.",
                          "Order for a right-skewed gamma: mode < median < mean (1.5)."], L="B")

check("inference-t7-m-18", abs(11 / 12 - 0.9167) < 5e-5)
add("inference-t7-m-18", ["Posterior: Beta(1 + 10, 1 + 0) = Beta(11, 1).",
                          f"Mean: 11/12 = {dec(11 / 12, 4)}.",
                          "Trap: 1.0 (the MLE) claims failure is impossible."], L="C")

add("inference-t7-m-19", ["Premise: true, Bayes estimators are usually biased.",
                          "Inference: wrong; Bayes minimises posterior expected loss, and bias can buy lower MSE.",
                          "So C."], L="C")

check("inference-t7-m-20", abs(8 / 11 - 0.7273) < 5e-5 and abs(7 / 9 - 0.7778) < 5e-5)
add("inference-t7-m-20", [f"Mean: 8/11 = {dec(8 / 11, 4)}; mode: 7/9 = {dec(7 / 9, 4)}.",
                          "They differ, so C fails.",
                          "Convention with no loss named: the posterior mean."], L="B")

# ---- inference-t8: decision theory ----
add("inference-t8-m-01", ["R(θ, δ) = E_θ[L(θ, δ(X))], over the data with θ fixed.",
                          "So it is a function of θ.",
                          "Trap: C averages over a prior, which is the Bayes risk."], L="D")

add("inference-t8-m-02", ["Inadmissible = dominated: another rule has risk ≤ everywhere and < somewhere.",
                          "Screen: non-constant risk and a worse worst-case are irrelevant.",
                          "So A."], L="A")

add("inference-t8-m-03", ["Squared-error risk is the MSE.",
                          "MSE = variance + bias².",
                          "So C."], L="C")

add("inference-t8-m-04", ["Minimax minimises sup_θ R(θ, δ).",
                          "Screen: A is Bayes; B needs the unknown θ.",
                          "So D."], L="D")

add("inference-t8-m-05", ["Risk of p̂: p(1 − p)/n.",
                          "p(1 − p) peaks at 1/4 when p = 0.5.",
                          "So the worst case is 1/(4n)."], L="B")

add("inference-t8-m-06", ["Device: find a Bayes rule whose risk is constant.",
                          "It is then minimax (its worst case equals its Bayes risk).",
                          "Screen: admissible does not imply minimax."], L="A")

a7 = sqrt(16) / 2
check("inference-t8-m-07", a7 == 2 and F(1, 4 * 25) == F(1, 100))
add("inference-t8-m-07", ["Shift: a = √n/2 = 2, so (x + 2)/(16 + 4) = (x + 2)/20.",
                          "Risk: 1/(4(1 + √n)²) = 1/(4 × 25) = 0.01.",
                          "Trap: 0.0156 = 1/64 is the MLE's worst case."], L="A")

add("inference-t8-m-08", ["Risk of δ ≡ c: (θ − c)², zero at θ = c.",
                          "No rule can beat zero there, so nothing dominates it: admissible.",
                          "It is not minimax (risk unbounded)."], L="C")

M("inference-t8-m-09", "Tool: a unique Bayes rule is admissible; a Bayes rule with constant risk is minimax.",
  {"B": "a minimax rule need not be admissible"})

r10 = [(1 - sqrt(1 - 4 * 9 / 64)) / 2, (1 + sqrt(1 - 4 * 9 / 64)) / 2]
check("inference-t8-m-10", abs(r10[0] - 0.1693) < 5e-5 and abs(r10[1] - 0.8307) < 5e-5)
add("inference-t8-m-10", ["Minimax risk for n = 9: 1/(4(1 + 3)²) = 1/64.",
                          "Set p(1 − p)/9 = 1/64: p² − p + 9/64 = 0.",
                          f"Roots: p = {dec(r10[0], 4)} and {dec(r10[1], 4)}."], L="B")

add("inference-t8-m-11", ["Risk of x̄: σ²/n at every θ.",
                          "x̄ is a limit of Bayes rules with this constant risk, so it is minimax.",
                          "Shrinkage does not dominate it in one dimension."], L="D")

MT("inference-t8-m-12", "Tool: risk and Bayes risk are quantities; minimax and admissible are properties of a rule.",
   [("A", "expected loss for fixed θ"), ("B", "risk averaged over a prior")])

check("inference-t8-m-13", F(1, 4 * 9) == F(1, 36))
add("inference-t8-m-13", ["Minimax value: 1/(4(1 + √n)²).",
                          f"For n = 4: 1/(4 × 9) = {dec(F(1, 36), 4)}.",
                          "Trap: 0.0625 = 1/(4n) is the MLE's worst case."], L="B")

add("inference-t8-m-14", ["0–1 loss: expected loss = probability of the wrong action.",
                          "Under H₀ that is a type I error; under H₁ a type II error.",
                          "So C."], L="C")

M("inference-t8-m-15", "Tool: admissibility means not dominated; it neither needs data nor implies minimaxity.",
  {"B": "the normal mean vector MLE is inadmissible in 3+ dimensions"})

add("inference-t8-m-16", ["Least favourable prior: maximises the smallest achievable Bayes risk.",
                          "Its Bayes rule is minimax.",
                          "It is a device, generally not uniform."], L="A")

add("inference-t8-m-17", ["Weighted absolute loss: k₁ = 3 for under, k₂ = 1 for over.",
                          "Bayes rule: the k₁/(k₁ + k₂) = 3/4 quantile.",
                          "Check: under-estimation costs more, so the estimate moves above the median."], L="D")

add("inference-t8-m-18", ["The rule needs two conditions: Bayes AND constant risk.",
                          "Example: 'report x₁' has constant risk σ² but is dominated by x̄.",
                          "So B."], L="B")

check("inference-t8-m-19", F((1 + 5) ** 2, 25) == F(36, 25))
add("inference-t8-m-19", ["MLE worst case: 1/(4n) = 1/100.",
                          "Minimax: 1/(4(1 + 5)²) = 1/144.",
                          "Ratio: 144/100 = 1.44 = (1 + 1/√n)²."], L="B")

add("inference-t8-m-20", ["Domination needs ≤ everywhere and < somewhere.",
                          "Equal risk fails the strict part both ways, so neither dominates.",
                          "So D."], L="D")


# ======================================================================================================
# Batch 3: inference topics 9-12 (Neyman-Pearson and UMP, likelihood ratio, SPRT, size and power)
# ======================================================================================================


def zq(p):
    """upper-p point of N(0, 1), by bisection on Phi"""
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if 1 - Phi(mid) > p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def chi2_cdf_even(x, df):
    """P(chi-square_df <= x) for even df, by the Poisson identity"""
    k = df // 2
    return 1 - exp(-x / 2) * sum((x / 2) ** j / math.factorial(j) for j in range(k))


# ---- inference-t9: Neyman-Pearson, MLR, UMP ----
add("inf-t9-m-01", ["Scope: the lemma compares two completely specified hypotheses.",
                    "Composite one-sided alternatives need MLR and Karlin–Rubin.",
                    "So A."], L="A")

add("inf-t9-m-02", ["Size = P(reject H₀ | H₀ true), the type I error rate.",
                    "Screen: A is power; C and D are β.",
                    "So B."], L="B")

check("inf-t9-m-03", abs(10 + 1.645 * 1.5 - 12.4675) < 1e-9)
add("inf-t9-m-03", ["Standard error: σ/√n = 6/4 = 1.5.",
                    "Cut-off: μ₀ + 1.645 × 1.5 = 10 + 2.47 = 12.47.",
                    "Trap: the alternative 13 never enters the cut-off."], L="C")

pw4 = 1 - Phi((12.47 - 13) / 1.5)
check("inf-t9-m-04", abs(pw4 - 0.639) < 0.0015)
add("inf-t9-m-04", ["Power = P(X̄ > 12.47 | μ = 13).",
                    f"Standardise: z = (12.47 − 13)/1.5 = {dec((12.47 - 13) / 1.5, 3)}.",
                    f"P(Z > −0.353) = {dec(pw4, 3)}. Trap: 0.361 is β."], L="D")

M("inf-t9-m-05", "Tool: the constant is fixed by the size under H₀; randomisation may be needed for exact size with discrete data.",
  {"B": "the size condition fixes it under H₀"})

add("inf-t9-m-06", ["MLR: for every θ₂ > θ₁, f(x; θ₂)/f(x; θ₁) is non-decreasing in T(x).",
                    "It is a condition on the ratio of two densities, not on the likelihood alone.",
                    "It is the hypothesis of Karlin–Rubin."], L="B")

add("inf-t9-m-07", ["Two-sided alternatives: the best region against μ > μ₀ is the upper tail, against μ < μ₀ the lower tail.",
                    "The two regions are disjoint, so no single test is best against both.",
                    "So C."], L="C")

M("inf-t9-m-08", "Tool: Karlin–Rubin gives UMP one-sided tests under MLR; two-sided alternatives admit none.",
  {"C": "two-sided alternatives have no UMP test"})

add("inf-t9-m-09", ["MLR: the Bernoulli is an exponential family with natural parameter log(p/(1 − p)), increasing in p.",
                    "Karlin–Rubin: reject for large ΣXᵢ.",
                    "Size at the boundary p₀ (the worst case of the composite null)."], L="A")

s10 = 1 - Phi(1.6)
check("inf-t9-m-10", abs(s10 - 0.055) < 0.0005)
add("inf-t9-m-10", ["Standard error: 15/√36 = 2.5.",
                    "z = (104 − 100)/2.5 = 1.6.",
                    f"Size: P(Z > 1.6) = {dec(s10, 4)}."], L="B")

add("inf-t9-m-11", ["Power function: β(θ) = P(reject | θ).",
                    "At θ₀ it is the type I error rate, the size α.",
                    "Use this to check any power function you derive."], L="C")

add("inf-t9-m-12", ["Ratio: (θ₀/θ₁)ⁿ exp{Σxᵢ(1/θ₀ − 1/θ₁)}; with θ₁ > θ₀ it increases in Σxᵢ.",
                    "So reject for large Σxᵢ.",
                    "Constant under H₀: 2ΣXᵢ/θ₀ ~ χ²(2n), so 2c/θ₀ is the upper-α point."], L="D")

M("inf-t9-m-13", "Tool: at fixed n, α and β trade off; more data lowers β at fixed α.",
  {"B": "larger n lowers β"})

d14 = (1.645 + zq(0.4)) / 5
n14 = ((1.645 + zq(0.15)) / d14) ** 2
check("inf-t9-m-14", abs(n14 - 50) < 1)
add("inf-t9-m-14", [f"Effect size: power 0.60 at n = 25 gives δ = (1.645 + {dec(zq(0.4), 3)})/5 = {dec(d14, 4)}.",
                    f"Target 0.85: √n = (1.645 + {dec(zq(0.15), 3)})/{dec(d14, 4)}, so n ≈ {dec(n14, 1)}.",
                    "So about 50. Power grows with √n, not n."], L="B")

add("inf-t9-m-15", ["Discrete statistic: only finitely many sizes are attainable.",
                    "Rejecting with probability γ on the boundary hits α exactly.",
                    "It does not beat the Neyman–Pearson bound."], L="C")

O("inf-t9-m-16", "Rule: form the ratio and simplify it to a statistic first; the size condition then fixes the constant, and power comes last.")

check("inf-t9-m-17", abs(2 * (1 - Phi(1.96)) - 0.05) < 0.0005)
add("inf-t9-m-17", ["Standard error: σ/√n = 3/3 = 1, so X̄ ~ N(0, 1) under H₀.",
                    "Size: P(|Z| > 1.96) = 2 × 0.025 = 0.05.",
                    "Trap: 0.025 is one tail only."], L="A")

M("inf-t9-m-18", "Tool: with no UMP test, restrict the class: unbiased tests give the symmetric two-tailed test.",
  {"A": "the one-sided regions are disjoint", "B": "power below α on the far side"})

add("inf-t9-m-19", ["'Uniformly' quantifies over the alternative.",
                    "The test is most powerful against every alternative value at once.",
                    "So C."], L="C")

add("inf-t9-m-20", ["Composite null: size = sup of the rejection probability over H₀.",
                    "Under MLR the power is non-decreasing in θ, so the sup is at θ₀.",
                    "So D."], L="D")

# ---- inference-t10: likelihood ratio test and Wilks ----
add("inf-t10-m-01", ["λ = sup over Θ₀ / sup over Θ (the whole space).",
                     "The restricted maximum goes on top.",
                     "Trap: Θ₁ underneath gives a statistic not bounded by 1."], L="C")

add("inf-t10-m-02", ["Θ₀ ⊂ Θ, so the denominator is at least the numerator: λ ≤ 1.",
                     "Both maxima are positive: λ > 0.",
                     "So 0 < λ ≤ 1."], L="B")

add("inf-t10-m-03", ["Small λ: the restriction to Θ₀ cost a lot of likelihood.",
                     "That is evidence against H₀.",
                     "Equivalently, large −2 log λ."], L="D")

O("inf-t10-m-04", "Rule: everything depends on Θ and Θ₀, so write them first; turn 'λ small' into a usable region last.")

add("inf-t10-m-05", ["Wilks: −2 log λ → χ² with df = number of independent restrictions.",
                     "It cannot be normal: −2 log λ ≥ 0.",
                     "The df come from restrictions, not from n."], L="D")

add("inf-t10-m-06", ["df = dim Θ − dim Θ₀ = number of restrictions.",
                     "Here 3.",
                     "Trap: n plays no part."], L="C")

check("inf-t10-m-07", F(16 * 1, 16) == 1)
add("inf-t10-m-07", ["Formula: −2 log λ = n(x̄ − μ₀)²/σ².",
                     "Value: 16 × 1²/16 = 1.00.",
                     "Check: it equals z², and z = (11 − 10)/(4/4) = 1."], L="A")

add("inf-t10-m-08", ["Both maximisations give λ = (1 + t²/(n − 1))^(−n/2).",
                     "λ decreases in t², so small λ means large |t|.",
                     "σ² is estimated, so the reference law is t(n − 1)."], L="C")

add("inf-t10-m-09", ["With t = Σ(xᵢ − x̄)²/σ₀²: λ = (t/n)^(n/2) e^((n − t)/2).",
                     "λ peaks at t = n and falls on both sides.",
                     "So reject in both tails."], L="B")

add("inf-t10-m-10", ["Free parameters: 5 probabilities summing to 1 give 4.",
                     "H₀ fixes all of them: 0 free.",
                     "df = 4 − 0 = 4. Trap: 5 forgets the constraint."], L="B")

add("inf-t10-m-11", ["Θ = {θ₀, θ₁}: λ = L(θ₀)/max{L(θ₀), L(θ₁)}.",
                     "λ is a decreasing function of the Neyman–Pearson ratio, so the regions coincide.",
                     "So the LRT is most powerful here; no asymptotics needed."], L="D")

M("inf-t10-m-12", "Tool: λ = sup over Θ₀ / sup over Θ, so 0 < λ ≤ 1 and −2 log λ is asymptotically χ².",
  {"A": "the definition", "B": "λ ≤ 1"})

add("inf-t10-m-13", ["Critical value for 3 df: 7.815.",
                     "7.20 < 7.815, so do not reject.",
                     "Trap: C uses the 1-df value 3.841."], L="B")

add("inf-t10-m-14", ["A one-to-one reparameterisation relabels Θ and Θ₀.",
                     "Both suprema, hence λ, are unchanged.",
                     "So testing σ = σ₀ and σ² = σ₀² is the same test."], L="A")

v15 = 10 * log(10 / 20) + 20 - 10
check("inf-t10-m-15", abs(v15 - 3.07) < 0.005)
add("inf-t10-m-15", ["t = 20/1 = 20.",
                     f"−2 log λ = 10 log(10/20) + 20 − 10 = {dec(10 * log(0.5), 3)} + 10 = {dec(v15, 3)}.",
                     "Check: it is ≥ 0, and 0 only when t = n."], L="A")

add("inf-t10-m-16", ["λ = 1: the two maxima are equal.",
                     "So the unrestricted MLE already satisfies H₀.",
                     "That is no evidence against H₀, but not proof of it."], L="C")

M("inf-t10-m-17", "Tool: Wilks needs regularity: a fixed support, an interior true value and a fixed number of restrictions.",
  {"B": "r must stay fixed", "C": "an interior point is required"})

l18 = 1.5 ** -4.5
check("inf-t10-m-18", abs(l18 - 0.161) < 5e-4)
add("inf-t10-m-18", ["Plug in: λ = (1 + 4/8)^(−9/2) = 1.5^(−4.5).",
                     f"Value: exp(−4.5 × {dec(log(1.5), 4)}) = {dec(l18, 4)}.",
                     f"Trap: n inside the bracket gives {dec((1 + 4 / 9) ** -4.5, 3)}."], L="D")

add("inf-t10-m-19", ["−2 log is monotone decreasing, so 'λ small' becomes 'statistic large'.",
                     "It maps (0, 1] to [0, ∞) with a standard χ² limit.",
                     "So A."], L="A")

add("inf-t10-m-20", ["λ = (X₍ₙ₎/θ₀)ⁿ; with U = X₍ₙ₎/θ₀, P(U ≤ u) = uⁿ.",
                     "−n log U is exponential with mean 1.",
                     "So −2 log λ = 2(−n log U) ~ χ²(2), exactly."], L="C")

# ---- inference-t11: SPRT ----
add("inf-t11-m-01", ["SPRT: both α and β fixed in advance.",
                     "The sample size is left random.",
                     "So D."], L="D")

add("inf-t11-m-02", ["Sampling stops when Λₙ leaves (B, A).",
                     "So N is a random variable (finite with probability 1).",
                     "So B."], L="B")

add("inf-t11-m-03", ["Continue while B < Λₙ < A.",
                     "Reaching A rejects H₀; reaching B accepts it.",
                     "So C."], L="C")

check("inf-t11-m-04", F(90, 5) == 18 and abs(0.10 / 0.95 - 0.1053) < 5e-5)
add("inf-t11-m-04", ["A = (1 − β)/α = 0.90/0.05 = 18.",
                     f"B = β/(1 − α) = 0.10/0.95 = {dec(0.10 / 0.95, 4)}.",
                     "Check: A > 1 > B."], L="C")

add("inf-t11-m-05", ["The ratio needs both hypotheses fully specified.",
                     "So simple against simple, as in Neyman–Pearson.",
                     "So D."], L="D")

add("inf-t11-m-06", ["L(θ) = P(eventually accept H₀ | θ).",
                     "Fixed values: L(θ₀) = 1 − α, L(θ₁) = β.",
                     "Trap: B is the average sample number."], L="C")

check("inf-t11-m-07", abs(0.95 / 0.02 - 47.5) < 1e-9)
add("inf-t11-m-07", ["A = (1 − β)/α = 0.95/0.02.",
                     "= 47.5.",
                     "Trap: 1/α alone gives 50."], L="D")

s8 = log(0.7 / 0.4) / log(0.6 * 0.7 / (0.3 * 0.4))
check("inf-t11-m-08", abs(s8 - 0.447) < 5e-4)
add("inf-t11-m-08", ["Slope: s = log((1 − p₀)/(1 − p₁)) / log(p₁(1 − p₀)/(p₀(1 − p₁))).",
                     f"= log 1.75 / log 3.5 = {dec(log(1.75), 4)}/{dec(log(3.5), 4)} = {dec(s8, 5)}.",
                     "Check: it lies between p₀ = 0.3 and p₁ = 0.6."], L="C")

add("inf-t11-m-09", ["Intercepts: a = log A/k, b = −log B/k.",
                     "A and B come from α and β only.",
                     "So the error rates shift the lines; the hypotheses tilt them."], L="B")

n10r = 2.3072 / (1 - 0.44671)
n10a = 1.7971 / 0.44671
check("inf-t11-m-10", math.ceil(n10r) == 5 and math.ceil(n10a) == 5)
add("inf-t11-m-10", [f"Reject needs Sₙ = n ≥ 2.3072 + 0.44671n: n ≥ {dec(n10r, 2)}, so n = 5.",
                     f"Accept needs Sₙ = 0 ≤ −1.7971 + 0.44671n: n ≥ {dec(n10a, 2)}, so n = 5.",
                     "So no decision before n = 5."], L="A")

seq11 = [1, 1, 0, 1, 1, 1]
S11 = list(itertools.accumulate(seq11))
up = [2.3072 + 0.44671 * n for n in range(1, 7)]
lo = [-1.7971 + 0.44671 * n for n in range(1, 7)]
stop = next(n for n in range(6) if S11[n] >= up[n] or S11[n] <= lo[n])
check("inf-t11-m-11", stop == 5 and S11[stop] >= up[stop])
add("inf-t11-m-11", ["Running totals: 1, 2, 2, 3, 4, 5.",
                     f"n = 5: boundary {dec(up[4], 3)}, S₅ = 4, continue.",
                     f"n = 6: boundary {dec(up[5], 3)}, S₆ = 5 ≥ it, so reject H₀ at n = 6."], L="A")

M("inf-t11-m-12", "Tool: SPRT fixes α and β, ends with probability 1, and needs simple hypotheses.",
  {"B": "the ASN peaks between the hypotheses", "C": "Wald's termination theorem"})

e0 = 0.3 * log(2) + 0.7 * log(0.4 / 0.7)
check("inf-t11-m-13", abs(e0 + 0.1838) < 5e-5)
add("inf-t11-m-13", ["E₀[Z] = p₀ log(p₁/p₀) + (1 − p₀) log((1 − p₁)/(1 − p₀)).",
                     f"= 0.3 × {dec(log(2), 4)} + 0.7 × ({dec(log(0.4 / 0.7), 4)}) = {dec(e0, 4)}.",
                     "Check: negative under H₀, so the walk drifts down."], L="D")

asn0 = (0.05 * 2.8904 + 0.95 * -2.2513) / -0.18379
check("inf-t11-m-14", abs(asn0 - 10.85) < 0.005)
add("inf-t11-m-14", ["E(N | H₀) ≈ [α log A + (1 − α) log B]/E₀[Z].",
                     f"= [0.05 × 2.8904 + 0.95 × (−2.2513)]/(−0.18379) = {dec(asn0, 2)}.",
                     "Fixed-sample test: about 22."], L="C")

add("inf-t11-m-15", ["ASN about 11 to 12 against a fixed n of 22.",
                     "So roughly half the data for the same α and β.",
                     "Its error rates are only approximate."], L="B")

add("inf-t11-m-16", ["Truncation forces some decisions on weaker evidence.",
                     "So the realised α and β move from the nominal ones.",
                     "The ASN barely changes."], L="B")

M("inf-t11-m-17", "Tool: Wald's constants come from inequalities; equating them ignores overshoot.",
  {"C": "α′ + β′ ≤ α + β"})

asn1 = (0.90 * 2.8904 + 0.10 * -2.2513) / 0.19204
check("inf-t11-m-18", abs(asn1 - 12.37) < 0.005)
add("inf-t11-m-18", ["E(N | H₁) ≈ [(1 − β) log A + β log B]/E₁[Z].",
                     f"= [0.90 × 2.8904 + 0.10 × (−2.2513)]/0.19204 = {dec(asn1, 2)}.",
                     "Trap: 10.85 is the ASN under H₀."], L="B")

add("inf-t11-m-19", ["Wald–Wolfowitz: the SPRT minimises E(N) under both H₀ and H₁.",
                     "Nothing is claimed between the hypotheses or for the maximum N.",
                     "So A."], L="A")

add("inf-t11-m-20", ["The SPRT decides after each observation.",
                     "If responses arrive slower than items, that is impossible.",
                     "So B."], L="B")

# ---- inference-t12: size and power ----
add("inf-t12-m-01", ["Size = P(reject H₀ | H₀ true).",
                     "Screen: B is power; C is β; D is 1 − α.",
                     "So A."], L="A")

add("inf-t12-m-02", ["Power = P(reject H₀ | H₁ true).",
                     "= 1 − P(type II error) = 1 − β.",
                     "Read the stem for the convention in use."], L="B")

add("inf-t12-m-03", ["π(θ₀) = P(reject | θ₀).",
                     "That is the size.",
                     "So C."], L="C")

O("inf-t12-m-04", "Rule: write the region as a set first; size under θ₀, power under θ₁, then check power > size.")

add("inf-t12-m-05", ["Raising α or widening the region raises power and size together.",
                     "Only a larger n raises power at fixed size.",
                     "So D."], L="D")

add("inf-t12-m-06", ["Size = the exact null rejection probability: 0.031.",
                     "Level = any upper bound on it, so 0.05 is valid.",
                     "So B."], L="B")

s7 = F(comb(5, 4) + comb(5, 5), 32)
check("inf-t12-m-07", s7 == F(3, 16))
add("inf-t12-m-07", ["'More than 3' = X ∈ {4, 5}.",
                     "Under p = 1/2: (C(5, 4) + C(5, 5))/32 = 6/32.",
                     f"= {dec(s7, 4)}. Trap: 0.5 is P(X ≥ 3)."], L="A")

p8 = comb(5, 4) * F(3, 4) ** 4 * F(1, 4) + F(3, 4) ** 5
check("inf-t12-m-08", p8 == F(648, 1024))
add("inf-t12-m-08", ["Power = P(X ≥ 4 | p = 3/4).",
                     "= 5(3/4)⁴(1/4) + (3/4)⁵ = 405/1024 + 243/1024 = 648/1024.",
                     f"= {dec(p8, 4)}; it exceeds the size 0.1875."], L="C")

add("inf-t12-m-09", ["Under θ = 2 the density is 1/2 on [0, 2].",
                     "P(X ≥ 0.5) = 1.5 × 1/2 = 0.75.",
                     "Trap: 0.5 is the size (θ = 1)."], L="B")

p10 = 1 - Phi(1.645 - 2)
check("inf-t12-m-10", abs(p10 - 0.6387) < 5e-4)
add("inf-t12-m-10", ["Standard error: 10/5 = 2; region x̄ > 50 + 1.645 × 2 = 53.29.",
                     "At μ = 54: P(Z > (53.29 − 54)/2) = P(Z > −0.355).",
                     f"= {dec(p10, 4)}. Trap: 0.3612 is β."], L="D")

add("inf-t12-m-11", ["Composite null: size = sup of the power over H₀.",
                     "The power rises with μ, so the sup is at μ = 100.",
                     "So C."], L="C")

M("inf-t12-m-12", "Tool: size is fixed in advance under H₀; power is computed under H₁ and equals the size at θ₀.",
  {"D": "correct size says nothing about power"})

n13 = ((1.645 + 1.282) * 5 / 2) ** 2
check("inf-t12-m-13", math.ceil(n13) == 54)
add("inf-t12-m-13", ["Need: √n ≥ (z_α + z_β)σ/δ = (1.645 + 1.282)(5)/2.",
                     f"= {dec((1.645 + 1.282) * 2.5, 4)}, so n ≥ {dec(n13, 2)}.",
                     "Round up: 54. Trap: 53 rounds to nearest."], L="D")

add("inf-t12-m-14", ["Two-sided: α/2 = 0.025 per tail, multiplier 1.96.",
                     "Region: |x̄ − μ₀| > 1.96σ/√n.",
                     "Trap: 1.645 on both sides gives size 0.10."], L="B")

add("inf-t12-m-15", ["One-sided cut-off: 1.645 SE; two-sided: 1.96 SE.",
                     "Against μ₁ > μ₀ the one-sided test rejects more readily.",
                     "So it has greater power there."], L="C")

add("inf-t12-m-16", ["Power = P(Z > z_α − (μ − μ₀)√n/σ).",
                     "n enters through √n.",
                     "So D."], L="D")

M("inf-t12-m-17", "Tool: with 5 tosses the attainable sizes are 1/32, 6/32, …; randomisation fills the gap.",
  {"A": "0.05 is not an attainable tail", "B": "γ = (0.05 − 1/32)/(5/32) = 0.12"})

p18 = (1 - Phi((11.96 - 12) / 1)) + Phi((8.04 - 12) / 1)
check("inf-t12-m-18", abs(p18 - 0.5160) < 5e-5)
add("inf-t12-m-18", ["Standard error: 4/4 = 1; region x̄ > 11.96 or x̄ < 8.04.",
                     "At μ = 12: P(Z > −0.04) + P(Z < −3.96).",
                     f"= {dec(1 - Phi(-0.04), 4)} + {dec(Phi(-3.96), 5)} = {dec(p18, 4)}."], L="A")

add("inf-t12-m-19", ["Unbiased test: π(θ) ≥ α at every alternative.",
                     "Unrelated to unbiased estimation.",
                     "So D."], L="D")

add("inf-t12-m-20", ["Power rising on both sides: a two-sided region.",
                     "Minimum at θ₀ = size = 0.05.",
                     "So B; it is unbiased, not biased."], L="B")


# ======================================================================================================
# Batch 4: inference topics 13-17 (intervals, goodness of fit, choosing a test, contingency tables, UMPU)
# ======================================================================================================


def chisq(obs, exp_):
    return sum((o - e) ** 2 / e for o, e in zip(obs, exp_))


# ---- inference-t13: confidence intervals and pivots ----
add("inf-t13-m-01", ["Upper bound: an interval (−∞, U) with U above x̄, so the sign is +.",
                     "σ unknown: t with n − 1 df.",
                     "So (−∞, X̄ + t(n−1, α)S/√n)."], L="A")

add("inf-t13-m-02", ["Pivot: a function of data and parameter whose distribution is free of every unknown.",
                     "Its value must involve the parameter, or it could not be inverted.",
                     "So C."], L="C")

add("inf-t13-m-03", ["One df is spent estimating μ by x̄.",
                     "So the t pivot has n − 1 df.",
                     "So B."], L="B")

O("inf-t13-m-04", "Rule: find the pivot, decide two-sided or one-sided (that picks the percentile), then trap and rearrange.")

add("inf-t13-m-05", ["Two-sided: α/2 in each tail.",
                     "One-sided: all of α in one tail, so the α point.",
                     "So D."], L="D")

add("inf-t13-m-06", ["More confidence needs a percentile further out (t₁₅: 1.753 → 2.947).",
                     "So the interval widens.",
                     "So B."], L="B")

hw7 = 2.131 * 6 / 4
check("inf-t13-m-07", abs(52.4 - hw7 - 49.20) < 0.005 and abs(52.4 + hw7 - 55.60) < 0.005)
add("inf-t13-m-07", ["Standard error: s/√n = 6/4 = 1.5.",
                     f"Half-width: 2.131 × 1.5 = {dec(hw7, 3)}.",
                     f"Interval: 52.4 ± {dec(hw7, 2)} = ({dec(52.4 - hw7, 2)}, {dec(52.4 + hw7, 2)})."], L="C")

u8 = 52.4 + 1.753 * 1.5
check("inf-t13-m-08", abs(u8 - 55.03) < 0.005)
add("inf-t13-m-08", ["Upper bound: x̄ + t(0.05, 15) · s/√n.",
                     f"= 52.4 + 1.753 × 1.5 = {dec(u8, 2)}.",
                     "Trap: 55.60 uses the two-sided 2.131; 49.77 has the wrong sign."], L="A")

add("inf-t13-m-09", ["Pivot for σ²: (n − 1)s²/σ² = Σ(xᵢ − x̄)²/σ².",
                     "Its law is χ²(n − 1), free of unknowns.",
                     "So D."], L="D")

lo10, hi10 = 36 / 19.023, 36 / 2.7004
check("inf-t13-m-10", abs(lo10 - 1.892) < 5e-4 and abs(hi10 - 13.331) < 5e-4)
add("inf-t13-m-10", ["Pivot: 36/σ² ~ χ²(9); trap it between 2.700 and 19.023.",
                     f"Invert: σ² from 36/19.023 = {dec(lo10, 3)} to 36/2.700 ≈ {dec(hi10, 3)}.",
                     "The larger χ² point gives the lower limit; the interval straddles s² = 4."], L="A")

add("inf-t13-m-11", ["Width ∝ 1/√n.",
                     "Halving it doubles √n, so n × 4.",
                     "In general, k times narrower costs k² times the data."], L="D")

M("inf-t13-m-12", "Tool: the 95% is a property of the procedure under repeated sampling, not of one interval.",
  {"B": "μ is fixed; no probability attaches to it", "C": "the procedure carries the 95%"})

add("inf-t13-m-13", ["σ known: the pivot is standard normal.",
                     "One-sided: z_α; standard error σ/√n; upper bound uses +.",
                     "So C."], L="C")

add("inf-t13-m-14", ["Each 2Xᵢ/θ is exponential with mean 2 = χ²(2).",
                     "Independent χ²s add: 2ΣXᵢ/θ ~ χ²(2n).",
                     "So B."], L="B")

w15 = 6.39 * 2.947 / 2.131
check("inf-t13-m-15", abs(w15 - 8.84) < 0.005)
add("inf-t13-m-15", ["Same s and n, so the width scales with the percentile.",
                     f"Ratio: 2.947/2.131 = {dec(2.947 / 2.131, 3)}.",
                     f"Width: 6.39 × {dec(2.947 / 2.131, 3)} = {dec(w15, 2)}."], L="A")

check("inf-t13-m-16", abs(sqrt(1.892) - 1.375) < 5e-4 and abs(sqrt(13.331) - 3.651) < 5e-4)
add("inf-t13-m-16", ["√ is increasing, so it preserves the inequalities.",
                     f"√1.892 = {dec(sqrt(1.892), 3)} and √13.331 = {dec(sqrt(13.331), 3)}.",
                     "So (1.375, 3.651)."], L="B")

M("inf-t13-m-17", "Tool: inverting the χ² pivot reverses the inequalities and gives an asymmetric interval.",
  {"A": "reciprocals reverse inequalities", "D": "a monotone function carries the interval over"})

ps = np.arange(31)
pmf = np.array([comb(30, int(k)) * 0.05 ** k * 0.95 ** (30 - k) for k in ps])
ph = ps / 30
hw = 1.96 * np.sqrt(ph * (1 - ph) / 30)
cov18 = float(pmf[(ph - hw <= 0.05) & (0.05 <= ph + hw)].sum())
check("inf-t13-m-18", abs(cov18 - 0.78) < 0.01)
add("inf-t13-m-18", ["Coverage = Σ P(X = x) over the x whose Wald interval contains p = 0.05.",
                     f"Summing the Bin(30, 0.05) probabilities gives {dec(cov18, 3)}.",
                     "Reason: np = 1.5 is far too small for the normal approximation."], L="C")

add("inf-t13-m-19", ["x̄ − μ ~ N(0, σ²/n), which depends on the unknown σ.",
                     "So it is not a pivot.",
                     "The t and χ² forms are pivots."], L="B")

add("inf-t13-m-20", ["P(X₍ₙ₎/θ > α^(1/n)) = 1 − α.",
                     "Rearrange: θ < X₍ₙ₎/α^(1/n); and θ ≥ X₍ₙ₎ always.",
                     "So (X₍ₙ₎, X₍ₙ₎/α^(1/n))."], L="D")

# ---- inference-t14: chi-square goodness of fit ----
add("inf-t14-m-01", ["Statistic: Σ(Oᵢ − Eᵢ)²/Eᵢ with counts.",
                     "Proportions divide out n, which decides how large a gap matters.",
                     "So C."], L="C")

add("inf-t14-m-02", ["ΣOᵢ = ΣEᵢ = n.",
                     "So Σ(Oᵢ − Eᵢ) = 0.",
                     "Use it to check the expected counts."], L="D")

add("inf-t14-m-03", ["Large statistic = poor fit.",
                     "A small one is agreement, so no lower critical value.",
                     "So one-tailed, upper."], L="B")

add("inf-t14-m-04", ["Rule of thumb: expected count at least 5 per cell.",
                     "It concerns expected, not observed, counts.",
                     "So D."], L="D")

check("inference-t14-m-05", 80 * F(comb(3, 2), 8) == 30)
add("inf-t14-m-05", ["Heads ~ Bin(3, 1/2): P(2) = 3/8.",
                     "Expected: 80 × 3/8 = 30.",
                     "Check: 10 + 30 + 30 + 10 = 80."], L="C")

add("inf-t14-m-06", ["Yates replaces (O − E)² by (|O − E| − 0.5)².",
                     "It is for 2 × 2 tables only.",
                     "So D."], L="D")

o7 = [17, 52, 54, 31, 6]
e7 = [160 * comb(4, k) / 16 for k in range(5)]
c7 = chisq(o7, e7)
check("inf-t14-m-07", abs(c7 - 12.725) < 5e-4)
add("inf-t14-m-07", ["Expected: 160 × (1, 4, 6, 4, 1)/16 = 10, 40, 60, 40, 10.",
                     "Terms: " + ", ".join(dec((o - e) ** 2 / e, 3) for o, e in zip(o7, e7)) + ".",
                     f"Sum: {dec(c7, 3)}."], L="C")

add("inf-t14-m-08", ["df = k − 1 − m.",
                     "= 7 − 1 − 1 = 5.",
                     "Trap: 6 forgets the estimated λ."], L="C")

add("inf-t14-m-09", ["Contingency table: (r − 1)(c − 1).",
                     "= 3 × 2 = 6.",
                     "Trap: 12 counts cells; 11 is the goodness-of-fit rule."], L="C")

add("inf-t14-m-10", ["Normal fit: μ and σ² estimated, m = 2.",
                     "df = 8 − 1 − 2 = 5.",
                     "Trap: 6 counts only one parameter."], L="C")

add("inf-t14-m-11", ["Several proportions form a 2 × c table.",
                     "Test with χ² on c − 1 df.",
                     "So A."], L="A")

M("inf-t14-m-12", "Tool: E counts total n; the 5-rule is for expected counts; pooling reduces k.",
  {"D": "Yates is for 2 × 2 tables only"})

add("inf-t14-m-13", ["Pool first: 8 classes become 7.",
                     "df = 7 − 1 − 1 = 5.",
                     "Trap: 6 uses the classes before pooling."], L="B")

o14 = [100, 18, 24, 18]
e14 = [90, 30, 30, 10]
c14 = chisq(o14, e14)
check("inf-t14-m-14", abs(c14 - 13.511) < 5e-4)
add("inf-t14-m-14", ["Expected: 160 × (9, 3, 3, 1)/16 = 90, 30, 30, 10.",
                     "Terms: " + ", ".join(dec((o - e) ** 2 / e, 3) for o, e in zip(o14, e14)) + ".",
                     f"Sum: {dec(c14, 3)} > 7.815 on 3 df."], L="B")

add("inf-t14-m-15", ["The statistic is a sum over cells, unchanged by shuffling them.",
                     "So it cannot tell a steady trend from scattered gaps.",
                     "So A."], L="A")

add("inf-t14-m-16", ["Near-zero: every O is close to E.",
                     "Upper-tail test, so no rejection.",
                     "So D."], L="D")

M("inf-t14-m-17", "Tool: each count is roughly normal; the total constraint costs one df; the terms are dependent.",
  {"C": "the terms are not independent"})

o18 = [42, 33, 17, 6, 2]
lam = sum(k * o for k, o in enumerate(o18)) / 100
pk = [exp(-lam) * lam ** k / math.factorial(k) for k in range(3)]
e18 = [100 * p for p in pk] + [100 * (1 - sum(pk))]
c18 = chisq([42, 33, 17, 8], e18)
check("inf-t14-m-18", abs(c18 - 0.752) < 5e-4 and len(e18) - 1 - 1 == 2)
add("inf-t14-m-18", [f"λ̂ = 93/100 = {lam}; expected 0, 1, 2: " + ", ".join(dec(e, 3) for e in e18[:3]) + ".",
                     f"Pool 3+: observed 8, expected {dec(e18[3], 3)}; four classes.",
                     f"χ² = {dec(c18, 3)} on 4 − 1 − 1 = 2 df."], L="C")

add("inf-t14-m-19", ["Each term needs its count to be roughly normal.",
                     "A count with mean 1 is 0 about 37% of the time and heavily skewed.",
                     "So A."], L="A")

add("inf-t14-m-20", ["The test is omnibus; the terms show where the misfit lies.",
                     "Report the rejection and the cell that drives it.",
                     "Dropping a cell changes the hypothesis."], L="B")

# ---- inference-t15: choosing the right test ----
O("inf-t15-m-01", "Rule: the hypothesis comes first, since it decides which test and which assumptions apply.")

add("inf-t15-m-02", ["The hypothesis selects the test.",
                     "The test selects the assumptions to check.",
                     "So formulate H₀ and H₁ first."], L="C")

add("inf-t15-m-03", ["H₀ is θ = θ₀, θ ≤ θ₀ or θ ≥ θ₀.",
                     "It always contains the boundary value, so a null distribution exists.",
                     "So D."], L="D")

add("inf-t15-m-04", ["p-value = P(result at least as extreme | H₀).",
                     "It is about the data given H₀, not about H₀.",
                     "So A."], L="A")

add("inf-t15-m-05", ["α encodes how often a false alarm is acceptable.",
                     "Fix it before looking at the data, or the size claim is false.",
                     "So D."], L="D")

add("inf-t15-m-06", ["A test controls false alarms; it does not prove H₀.",
                     "Not rejecting = insufficient evidence against H₀.",
                     "So C."], L="C")

f7 = 1 - 0.95 ** 5
check("inf-t15-m-07", abs(f7 - 0.226) < 5e-4)
add("inf-t15-m-07", ["P(no rejection) = 0.95⁵.",
                     f"= {dec(0.95 ** 5, 3)}, so at least one: {dec(f7, 3)}.",
                     "Trap: 5 × 0.05 = 0.25 skips the complement."], L="B")

f8 = 1 - 0.95 ** 20
check("inf-t15-m-08", abs(f8 - 0.64) < 0.005)
add("inf-t15-m-08", ["P(at least one) = 1 − 0.95²⁰.",
                     f"= {dec(f8, 3)}.",
                     "More likely than not, in pure noise."], L="C")

add("inf-t15-m-09", ["Each test keeps size 0.05.",
                     "The family-wise rate grows: 0.226 at 5 tests, 0.642 at 20.",
                     "So D."], L="D")

f10 = 1 - (1 - 0.0025) ** 20
check("inf-t15-m-10", 0.05 / 20 == 0.0025 and f10 <= 0.05)
add("inf-t15-m-10", ["Bonferroni: α/m = 0.05/20.",
                     "= 0.0025.",
                     f"Check: 1 − 0.9975²⁰ = {dec(f10, 4)} ≤ 0.05."], L="C")

add("inf-t15-m-11", ["Critical region: from the null distribution, α and the direction of H₁.",
                     "All fixed before the data.",
                     "So A."], L="A")

M("inf-t15-m-12", "Tool: significance measures consistency with H₀, not size of effect; an interval shows the size.",
  {"A": "p = 0.001 is below every usual α", "B": "0.02 SD is negligible"})

add("inf-t15-m-13", ["SE ∝ 1/√n, so a tiny real effect gives a large z when n is huge.",
                     "Significant, yet practically trivial.",
                     "So C."], L="C")

add("inf-t15-m-14", ["One tail is justified only by reasoning fixed before the data.",
                     "Choosing after seeing the data doubles the real size.",
                     "So B."], L="B")

add("inf-t15-m-15", ["Before and after on the same subjects: dependent pairs.",
                     "Take differences and test their mean.",
                     "So the paired t test."], L="D")

add("inf-t15-m-16", ["Reject when p ≤ α.",
                     "Same as the statistic falling in the critical region.",
                     "So A."], L="A")

M("inf-t15-m-17", "Tool: mean tests are robust by the CLT; variance tests are not; independence failures distort size.",
  {"A": "the CLT protects x̄", "C": "dependence changes the real size badly"})

p18 = 2 * (1 - Phi(2))
check("inf-t15-m-18", abs(p18 - 0.0455) < 5e-5)
add("inf-t15-m-18", ["SE: 1/√10000 = 0.01, so z = 0.02/0.01 = 2.",
                     f"Two-sided p = 2P(Z > 2) = {dec(p18, 4)}.",
                     "Trap: 0.0228 is one tail."], L="A")

add("inf-t15-m-19", ["The procedure was 'report the smallest of five p-values'.",
                     "Choosing what to report used the data, which no later correction can describe.",
                     "So B."], L="B")

add("inf-t15-m-20", ["n = 8 and skewed: the CLT cannot protect the t test.",
                     "Use a distribution-free test (sign or Wilcoxon).",
                     "So C."], L="C")

# ---- inference-t16: contingency tables ----
add("inf-t16-m-01", ["Under independence: Eᵢⱼ = Rᵢ × Cⱼ/n.",
                     "Row i spreads over columns in the overall column shares.",
                     "So C."], L="C")

add("inf-t16-m-02", ["df = (r − 1)(c − 1).",
                     "= 3 × 2 = 6.",
                     "Trap: 12 cells, 11 = cells − 1."], L="C")

add("inf-t16-m-03", ["df = (3 − 1)(4 − 1) = 6.",
                     "Same for the transpose.",
                     "Homogeneity uses the same df as independence."], L="C")

add("inf-t16-m-04", ["H₀: pᵢⱼ = pᵢ. × p.ⱼ for every cell.",
                     "Nothing about equal counts or margins.",
                     "So D."], L="D")

add("inf-t16-m-05", ["Yates is for the smallest table only.",
                     "(r − 1)(c − 1) = 1 forces 2 × 2.",
                     "So B."], L="B")

add("inf-t16-m-06", ["Large statistic: far from independence.",
                     "Small: close to it, no rejection.",
                     "So upper tail only."], L="D")

check("inf-t16-m-07", abs(100 * 80 / 300 - 26.667) < 5e-4)
add("inf-t16-m-07", ["Eᵢⱼ = RᵢCⱼ/n.",
                     "= 100 × 80/300 = 26.667.",
                     "Check: 25 + 25 + 26.667 + 23.333 = 100."], L="D")

o8 = [45, 33, 22, 15, 27, 38]
e8 = [100 / 3] * 3 + [80 / 3] * 3
c8 = chisq(o8, e8)
check("inf-t16-m-08", abs(c8 - 17.865) < 5e-4)
add("inf-t16-m-08", ["Totals: 100 improved, 80 not; expected 33.333 and 26.667 per centre.",
                     "Terms: " + ", ".join(dec((o - e) ** 2 / e, 4) for o, e in zip(o8, e8)) + ".",
                     f"Sum: {dec(c8, 3)} > 5.991 on 2 df."], L="C")

add("inf-t16-m-09", ["One margin (150 men, 150 women) was fixed by design.",
                     "That is the homogeneity design.",
                     "So D."], L="D")

o10 = [12, 18, 22, 8]
e10 = [17, 13, 17, 13]
c10 = chisq(o10, e10)
check("inf-t16-m-10", abs(c10 - 6.787) < 5e-4)
add("inf-t16-m-10", ["Expected per row: 30 × 34/60 = 17 pass, 30 × 26/60 = 13 fail.",
                     "Every |O − E| = 5: 25/17 + 25/13, twice.",
                     f"Sum: {dec(c10, 3)}."], L="A")

c11 = sum((abs(o - e) - 0.5) ** 2 / e for o, e in zip(o10, e10))
check("inf-t16-m-11", abs(c11 - 5.498) < 5e-4)
add("inf-t16-m-11", ["Yates: (|O − E| − 0.5)² = 4.5² = 20.25.",
                     f"Sum: 20.25/17 + 20.25/13, twice = {dec(c11, 3)}.",
                     "Check: smaller than 6.787, as Yates always is."], L="B")

M("inf-t16-m-12", "Tool: df (r − 1)(c − 1) with expected counts from the margins; association is not causation.",
  {"A": "the rule", "B": "the designs and hypotheses differ"})

add("inf-t16-m-13", ["Success/failure × 5 populations: a 2 × 5 table.",
                     "df = (2 − 1)(5 − 1) = 4.",
                     "So A."], L="A")

o14 = [30, 25, 25, 20, 20, 30, 25, 25, 25, 20, 30, 25]
e14 = [25, 25, 80 / 3, 70 / 3] * 3
c14b = chisq(o14, e14)
check("inf-t16-m-14", abs(c14b - 5.339) < 5e-4)
add("inf-t16-m-14", ["Column totals 75, 75, 80, 70: expected 25, 25, 26.667, 23.333 in each row.",
                     f"Twelve terms sum to {dec(c14b, 3)} on (3 − 1)(4 − 1) = 6 df.",
                     "5% point 12.592: no evidence against homogeneity."], L="A")

check("inf-t16-m-15", abs(1.96 ** 2 - 3.8416) < 1e-9)
add("inf-t16-m-15", ["For a 2 × 2 table the tests are algebraically the same.",
                     "z² = uncorrected χ²; 1.96² = 3.8416.",
                     "So A."], L="A")

add("inf-t16-m-16", ["A 2 × 2 table cannot be pooled; Yates does not fix a small expectation.",
                     "Fisher's exact test conditions on the margins and needs no approximation.",
                     "So B."], L="B")

M("inf-t16-m-17", "Tool: df = (free parameters unrestricted) − (free parameters under H₀).",
  {"C": "rc − 1 − (r − 1) − (c − 1) = (r − 1)(c − 1)"})

phi18 = sqrt(2 * 6.787 / 120)
check("inf-t16-m-18", abs(2 * 6.787 - 13.575) < 0.002 and abs(phi18 - 0.336) < 5e-4)
add("inf-t16-m-18", ["Doubling counts: each (O − E)² × 4, each E × 2, so χ² doubles to 13.575.",
                     f"φ = √(χ²/n) = √(13.575/120) = {dec(phi18, 3)}, unchanged.",
                     "χ² scales with n; φ does not."], L="C")

check("inf-t16-m-19", abs(sqrt(40 / 2000) - 0.141) < 5e-4)
add("inf-t16-m-19", [f"φ = √(40/2000) = {dec(sqrt(40 / 2000), 3)}: weak.",
                     "40 ≫ 3.841: highly significant.",
                     "Large n makes a weak association detectable."], L="D")

add("inf-t16-m-20", ["χ² is a sum over cells, blind to their order.",
                     "So it cannot show a monotone trend.",
                     "So B."], L="B")

# ---- inference-t17: UMPU and UMPI ----
add("inf-t17-m-01", ["Best region against θ > θ₀ and against θ < θ₀ are opposite tails.",
                     "No single region wins against both.",
                     "So no UMP test exists."], L="C")

add("inf-t17-m-02", ["The lemma needs both hypotheses fully specified.",
                     "So simple against simple.",
                     "So D."], L="D")

add("inf-t17-m-03", ["Unbiased test: power ≥ size at every alternative.",
                     "Unrelated to unbiased estimation.",
                     "So C."], L="C")

add("inf-t17-m-04", ["θ is a rate: larger θ, smaller observations.",
                     "The ratio for θ₂ > θ₁ decreases in Σxᵢ.",
                     "So reject for small Σxᵢ."], L="D")

O("inf-t17-m-05", "Rule: the sidedness of the alternative decides whether a UMP test can exist, so check it first.")

add("inf-t17-m-06", ["Each 2θXᵢ ~ exponential with mean 2 = χ²(2).",
                     "Sum of 8: χ²(16).",
                     "So 2n = 16."], L="C")

add("inf-t17-m-07", ["Two-sided alternative.",
                     "The best regions against the two sides are disjoint.",
                     "So no UMP test exists. Trap: A is the one-sided region."], L="D")

check("inf-t17-m-08", abs(3.9403 / 2 - 1.9701) < 1e-4)
add("inf-t17-m-08", ["θ > 1 (rate): reject for small Σxᵢ.",
                     "Lower 5% point of χ²(10) = upper 95% point = 3.9403.",
                     "Divide by 2θ₀ = 2: Σxᵢ ≤ 1.9701."], L="B")

add("inf-t17-m-09", ["The region sits where θ < θ₀ makes data less likely than under H₀.",
                     "So power falls below α.",
                     "That is a biased test."], L="C")

add("inf-t17-m-10", ["No UMP test exists two-sided.",
                     "The z test's power has its minimum at μ₀, so it is unbiased.",
                     "Among unbiased tests it is most powerful: UMPU."], L="D")

M("inf-t17-m-11", "Tool: two-sided problems have no UMP test, but a UMPU test exists.",
  {"D": "a UMPU test exists"})

add("inf-t17-m-12", ["Two cut-offs need two equations.",
                     "Size, plus the unbiasedness condition E[φ(T)T | θ₀] = αE[T | θ₀].",
                     "So B."], L="B")

add("inf-t17-m-13", ["Equal tails always give the right size.",
                     "They meet the unbiasedness condition only under symmetry.",
                     "So C."], L="C")

add("inf-t17-m-14", ["xᵢ → cxᵢ sends μ to cμ, so μ = 0 is preserved.",
                     "The t statistic is the maximal invariant.",
                     "So scale changes."], L="A")

check("inf-t17-m-15", abs(18.3070 / 2 - 9.1535) < 1e-9)
add("inf-t17-m-15", ["θ < 1: larger observations, so the upper tail.",
                     "2Σxᵢ ≥ 18.3070.",
                     "Σxᵢ ≥ 9.1535."], L="B")

add("inf-t17-m-16", ["UMP: best against every alternative among all size-α tests.",
                     "UMPU: the same, only among unbiased tests.",
                     "So C."], L="C")

M("inf-t17-m-17", "Tool: equal tails give exact size, but unbiasedness needs a second condition that equal tails can fail.",
  {"B": "the condition gives 0.0649, not 0.05", "C": "it is valid and standard"})

p18x = chi2_cdf_even(1.9701, 10)
check("inf-t17-m-18", abs(p18x - 0.003) < 5e-4)
add("inf-t17-m-18", ["At θ = 0.5: 2(0.5)Σxᵢ = Σxᵢ ~ χ²(10).",
                     f"Power = P(χ²₁₀ ≤ 1.9701) = {dec(p18x, 4)}.",
                     "Below 0.05: the test is biased on that side."], L="B")

add("inf-t17-m-19", ["UMPU is best only among unbiased tests.",
                     "A biased test can beat it at some alternative.",
                     "So D."], L="D")

add("inf-t17-m-20", ["Invariance and unbiasedness are different principles.",
                     "For the normal problem they select the same test.",
                     "So B."], L="B")


# ======================================================================================================
# Batch 5: probability topics 1-6 (order statistics, conditional laws, total variance, MGFs, discrete and
# continuous families)
# ======================================================================================================

# ---- probability-t1: order statistics ----
check("pr-t1-m-01", F(3, 6) == F(1, 2))
add("pr-t1-m-01", ["Median of 5 = X₍₃₎ ~ Beta(3, 3).",
                   "E(X₍ᵣ₎) = r/(n + 1) = 3/6 = 1/2.",
                   "Shortcut: U(0, 1) is symmetric about 1/2, so the median's mean is 1/2 for every n."], L="A")

add("pr-t1-m-02", ["Put F(x) = x, f(x) = 1 into the order-statistic density.",
                   "Get x^(r−1)(1 − x)^(n−r) × constant: Beta(r, n − r + 1).",
                   "Check: the parameters sum to n + 1, giving mean r/(n + 1)."], L="C")

add("pr-t1-m-03", ["X₍ₙ₎ ≤ x exactly when all n observations are ≤ x.",
                   "Independence: [F(x)]ⁿ.",
                   "Trap: B is the minimum's cdf; A is the maximum's density."], L="D")

add("pr-t1-m-04", ["E(X₍ᵣ₎) = r/(n + 1).",
                   "= 2/5.",
                   "Trap: 2/4 uses n, not n + 1."], L="B")

check("pr-t1-m-05", F(5, 6) == integ(lambda x: 5 * x ** 5, 0, 1) or abs(integ(lambda x: 5 * x ** 5, 0, 1) - 5 / 6) < 1e-9)
add("pr-t1-m-05", ["The maximum is r = n = 5.",
                   "E = 5/6.",
                   "Check: ∫5x⁵dx over (0, 1) = 5/6."], L="C")

add("pr-t1-m-06", ["Population cdf: F(x) = 1 − e^(−x).",
                   "Maximum of 7: [F(x)]⁷ = (1 − e^(−x))⁷.",
                   "Trap: 1 − e^(−7x) is the minimum."], L="D")

add("pr-t1-m-07", ["P(X₍₁₎ > x) = (e^(−x/θ))ⁿ = e^(−nx/θ).",
                   "So X₍₁₎ is exponential with mean θ/n.",
                   "So A."], L="A")

add("pr-t1-m-08", ["Symmetry pairs X₍ᵣ₎ with X₍ₙ₋ᵣ₊₁₎ about μ.",
                   "The median is its own mirror (odd n) or a mirror average (even n).",
                   "So E(median) = μ for every n."], L="B")

add("pr-t1-m-09", ["E(R) = E(X₍ₙ₎) − E(X₍₁₎) = n/(n + 1) − 1/(n + 1).",
                   "= (n − 1)/(n + 1).",
                   "Linearity needs no independence."], L="C")

add("pr-t1-m-10", ["n! orderings of the labelled sample sort to the same vector.",
                   "Support: x₁ < ⋯ < xₙ only.",
                   "So D."], L="D")

v11 = F(2 * 2, 16 * 5)
check("pr-t1-m-11", v11 == F(1, 20))
add("pr-t1-m-11", ["Median of 3 = X₍₂₎ ~ Beta(2, 2).",
                   "Var = ab/((a + b)²(a + b + 1)) = 4/(16 × 5).",
                   "= 1/20."], L="B")

M("pr-t1-m-12", "Tool: max ≤ x needs all ≤ x; min ≤ x is the complement of all > x.",
  {"B": "sorting makes them dependent", "D": "the minimum's cdf is 1 − [1 − F(x)]ⁿ"})

add("pr-t1-m-13", ["First failure = minimum of 10 exponentials.",
                   "Mean θ/n = 500/10 = 50 hours.",
                   "Trap: 1464 is the last failure, θH₁₀."], L="C")

vv = [F(r * (6 - r), 36 * 7) for r in range(1, 6)]
check("pr-t1-m-14", max(vv) == vv[2])
add("pr-t1-m-14", ["Var(X₍ᵣ₎) = r(n − r + 1)/((n + 1)²(n + 2)) = r(6 − r)/252.",
                   f"r = 1: {dec(vv[0], 4)}; r = 3: {dec(vv[2], 4)}.",
                   "The middle one is largest."], L="D")

add("pr-t1-m-15", ["Multinomial count: r − 1 below x, one at x, n − r above.",
                   "C = n!/((r − 1)! 1! (n − r)!).",
                   "So B."], L="B")

add("pr-t1-m-16", ["Scale: X₍ₙ₎ = θU₍ₙ₎ with E(U₍ₙ₎) = n/(n + 1).",
                   "So E(X₍ₙ₎) = nθ/(n + 1).",
                   "Below θ: the MLE is biased down."], L="C")

M("pr-t1-m-17", "Tool: F(X) ~ U(0, 1), and F preserves order, so F(X₍ᵣ₎) ~ Beta(r, n − r + 1).",
  {"B": "F preserves order", "D": "expectation does not pass through F⁻¹"})

p18 = (1 - exp(-2)) ** 7
check("pr-t1-m-18", abs(p18 - 0.361) < 5e-4)
add("pr-t1-m-18", ["P(X₍₇₎ ≤ 2) = [F(2)]⁷.",
                   f"F(2) = 1 − e^(−2) = {dec(1 - exp(-2), 5)}.",
                   f"Raised to the 7th: {dec(p18, 4)}."], L="A")

add("pr-t1-m-19", ["On the uniform scale the middle order statistics vary most.",
                   "Back on X, distances stretch by 1/f(x), huge in a normal's tails.",
                   "So D."], L="D")

add("pr-t1-m-20", ["81 iid years: every ordering is equally likely.",
                   "The new year is the largest with probability 1/81.",
                   "No distribution needed: exchangeability alone."], L="B")

# ---- probability-t2: conditional distributions ----
add("pr-t2-m-01", ["f_X(x) = ∫ f(x, y) dy over 0 < y < x.",
                   "= ∫₀ˣ 2 dy = 2x on (0, 1).",
                   "Check: ∫₀¹ 2x dx = 1."], L="A")

add("pr-t2-m-02", ["f_Y(y) = ∫ 2 dx over y < x < 1.",
                   "= 2(1 − y) on (0, 1).",
                   "Check: ∫₀¹ 2(1 − y) dy = 1."], L="B")

add("pr-t2-m-03", ["f(y | x) = f(x, y)/f_X(x) = 2/(2x) = 1/x.",
                   "Support: 0 < y < x.",
                   "So Uniform(0, x)."], L="C")

add("pr-t2-m-04", ["Uniform(0, x): mean is the midpoint.",
                   "= x/2.",
                   "So D."], L="D")

add("pr-t2-m-05", ["f(x | y) = 2/(2(1 − y)) = 1/(1 − y).",
                   "Support at fixed y: y < x < 1.",
                   "So Uniform(y, 1)."], L="A")

add("pr-t2-m-06", ["Uniform(y, 1): mean = midpoint.",
                   "= (1 + y)/2.",
                   "So B."], L="B")

add("pr-t2-m-07", ["f(x | y) = f_X(x) for all y means f(x, y) = f_X(x)f_Y(y).",
                   "That is independence.",
                   "Trap: uncorrelated is weaker."], L="C")

add("pr-t2-m-08", ["Bivariate normal: Var(X | Y = y) = σ_X²(1 − ρ²).",
                   "It does not depend on y.",
                   "So D."], L="D")

add("pr-t2-m-09", ["Joint normality: ρ = 0 makes the density factorise.",
                   "So X and Y are independent.",
                   "(Only for jointly normal pairs.)"], L="A")

add("pr-t2-m-10", ["Conditional pmf: joint over the marginal of the conditioning variable.",
                   "p(x | y) = p(x, y)/p_Y(y).",
                   "So B."], L="B")

add("pr-t2-m-11", ["A conditional law is a probability law.",
                   "It integrates to 1.",
                   "So C."], L="C")

add("pr-t2-m-12", ["Uniform on an interval of length L: variance L²/12.",
                   "L = x, so x²/12.",
                   "So D."], L="D")

m13 = 10 + 0.6 * (4 / 5) * (25 - 20)
check("pr-t2-m-13", abs(m13 - 12.4) < 1e-9)
add("pr-t2-m-13", ["E(X | Y = y) = μ_X + ρ(σ_X/σ_Y)(y − μ_Y).",
                   "= 10 + 0.6 × (4/5) × 5.",
                   f"= {dec(m13, 1)}."], L="A")

v14 = 16 * (1 - 0.36)
check("pr-t2-m-14", abs(v14 - 10.24) < 1e-9)
add("pr-t2-m-14", ["Var(X | Y) = σ_X²(1 − ρ²).",
                   "= 16 × (1 − 0.36).",
                   f"= {dec(v14, 2)}."], L="B")

add("pr-t2-m-15", ["Uniform(y, 1) at y = 0.4: Uniform(0.4, 1).",
                   "Mean = (0.4 + 1)/2.",
                   "= 0.7."], L="C")

check("pr-t2-m-16", 1 / (1 - F(1, 4)) == F(4, 3))
add("pr-t2-m-16", ["f(x | y) = 1/(1 − y) on (y, 1).",
                   "At y = 0.25: 1/0.75 = 4/3 on (0.25, 1).",
                   "Check: 4/3 × 0.75 = 1."], L="D")

check("pr-t2-m-17", abs(4 * sqrt(1 - 0.36) - 3.2) < 1e-9)
add("pr-t2-m-17", ["Conditional SD = σ_X√(1 − ρ²).",
                   "= 4 × √0.64 = 4 × 0.8.",
                   "= 3.2."], L="A")

add("pr-t2-m-18", ["∫ from y to 1 of 1/(1 − y) dx.",
                   "= (1 − y) × 1/(1 − y) = 1.",
                   "As every conditional density must."], L="B")

M("pr-t2-m-19", "Tool: fix one variable and read the slice of the triangle 0 < y < x < 1.",
  {"C": "at fixed y, x runs from y to 1"})

M("pr-t2-m-20", "Tool: bivariate normal conditionals are normal, with linear mean and constant variance σ_X²(1 − ρ²).",
  {"C": "σ_X²(1 − ρ²) is free of y"})

# ---- probability-t3: conditional expectation, total variance, mixtures ----
add("pr-t3-m-01", ["E(Y | X = x) is a number for each x.",
                   "E(Y | X) plugs in the random X, so it is a random variable.",
                   "So C."], L="C")

add("pr-t3-m-02", ["Var(Y) = E[Var(Y | X)] + Var[E(Y | X)].",
                   "Within plus between.",
                   "So D."], L="D")

add("pr-t3-m-03", ["E(Y | X) = X for a Poisson(X).",
                   "Tower: E(Y) = E[E(Y | X)] = E(X).",
                   "Trap: B is a random variable, not a number."], L="C")

add("pr-t3-m-04", ["Exponential: SD = mean.",
                   "So Var = (1/λ)² = 1/λ².",
                   "So D."], L="D")

add("pr-t3-m-05", ["Independence: X tells nothing about Y.",
                   "So E(Y | X) = E(Y), a constant.",
                   "So C."], L="C")

add("pr-t3-m-06", ["Poisson(λ) with λ ~ Gamma.",
                   "Integrating out λ gives the negative binomial.",
                   "So B."], L="B")

lam = 2
v7 = F(1, lam) + F(1, lam ** 2)
check("pr-t3-m-07", v7 == F(lam + 1, lam ** 2))
add("pr-t3-m-07", ["E(Y | X) = Var(Y | X) = X.",
                   "Var(Y) = E(X) + Var(X) = 1/λ + 1/λ².",
                   f"= (λ + 1)/λ². Check λ = 2: {fr(v7)}."], L="D")

add("pr-t3-m-08", ["Var(Y) = E(X) + Var(X) = E(Y) + Var(X).",
                   "So variance > mean unless X is constant.",
                   "So D."], L="D")

w9 = 0.6 * 2 + 0.4 * 5
b9 = 0.6 * 4 + 0.4 * 25 - w9 ** 2
check("pr-t3-m-09", abs(w9 + b9 - 5.36) < 1e-9)
add("pr-t3-m-09", [f"Within: 0.6 × 2 + 0.4 × 5 = {dec(w9, 2)}.",
                   f"Between: 0.6 × 4 + 0.4 × 25 − 3.2² = {dec(b9, 2)}.",
                   f"Total: {dec(w9 + b9, 2)}."], L="B")

add("pr-t3-m-10", ["Within: E[Var(Y | X)] = 1.",
                   "Between: Var[E(Y | X)] = Var(X) = σ².",
                   "Total: 1 + σ²."], L="C")

add("pr-t3-m-11", ["Binomial(n, X) with X ~ Beta(a, b).",
                   "Mixing gives the beta-binomial.",
                   "So A."], L="A")

M("pr-t3-m-12", "Tool: E(Y) = E[E(Y | X)] needs one term; Var(Y) needs within plus between.",
  {"A": "the tower property", "B": "the between term is missing"})

add("pr-t3-m-13", ["E(Y) = E(X) = 3.",
                   "Var(Y) = E(X) + Var(X) = 3 + 6.",
                   "= 9."], L="A")

add("pr-t3-m-14", ["E(Y | group) is the group's mean level.",
                   "Its variance across groups is the between-group component.",
                   "So B."], L="B")

ex2 = F(1 + 9, 2)
check("pr-t3-m-15", ex2 + 1 == 6)
add("pr-t3-m-15", ["E(X) = 2, E(X²) = (1 + 9)/2 = 5, Var(X) = 1.",
                   "Within: E[Var(Y | X)] = E(X²) = 5; between: Var(X) = 1.",
                   "Total: 6. Trap: 4 + 1 uses [E(X)]²."], L="B")

add("pr-t3-m-16", ["Expectation is linear, so averaging averages is exact.",
                   "Variance involves a square, which does not commute with averaging.",
                   "So D."], L="D")

M("pr-t3-m-17", "Tool: total variance reappears as Rao–Blackwell, predictive variance and variance components.",
  {"B": "a predictive law is a mixture", "D": "least squares gives the best linear predictor only"})

check("pr-t3-m-18", abs(sqrt(5) - 2.236) < 5e-4)
add("pr-t3-m-18", ["Correct SD: √(1 + 4) = √5.",
                   f"= {dec(sqrt(5), 3)} against the assumed 1.",
                   "Widths scale with SD: about 2.24 times too narrow."], L="B")

add("pr-t3-m-19", ["E(Y | X) minimises E[(Y − g(X))²] over all functions g.",
                   "Restricting to linear g gives regression; absolute loss gives the median.",
                   "So A."], L="A")

add("pr-t3-m-20", ["Mean: E(Y) = E(X), right whatever the heterogeneity.",
                   "Variance: one Poisson rate drops Var[E(Y | X)].",
                   "So D."], L="D")

# ---- probability-t4: MGFs and cumulants ----
add("pr-t4-m-01", ["M(t) = E(e^(tX)), so M′(t) = E(Xe^(tX)).",
                   "At t = 0: E(X).",
                   "So A."], L="A")

add("pr-t4-m-02", ["M″(t) = E(X²e^(tX)).",
                   "At t = 0: E(X²), the raw second moment.",
                   "Trap: the variance is M″(0) − M′(0)²."], L="B")

add("pr-t4-m-03", ["Poisson MGF: exp(λ(eᵗ − 1)).",
                   "Take the log: K(t) = λ(eᵗ − 1).",
                   "So C."], L="C")

add("pr-t4-m-04", ["K(t) = λ(eᵗ − 1): every derivative at 0 is λ.",
                   "So κ₃ = λ = 3.",
                   "So D."], L="D")

add("pr-t4-m-05", ["M_{X+Y}(t) = E(e^(tX)e^(tY)).",
                   "Independence factors it: M_X(t)M_Y(t).",
                   "So A."], L="A")

add("pr-t4-m-06", ["Binomial mean = np.",
                   "= 5 × 0.2 = 1.",
                   "So B."], L="B")

check("pr-t4-m-07", abs(5 * 0.2 * 0.8 - 0.8) < 1e-12)
add("pr-t4-m-07", ["Binomial variance = np(1 − p).",
                   "= 5 × 0.2 × 0.8 = 0.8.",
                   "So C."], L="C")

add("pr-t4-m-08", ["M(t) = ∫₀^∞ 2e^(−2x)e^(tx) dx = 2∫e^(−(2−t)x)dx.",
                   "= 2/(2 − t), needing t < 2.",
                   "So D."], L="D")

add("pr-t4-m-09", ["Exponential mean = 1/rate.",
                   "= 1/2 = 0.5.",
                   "So A."], L="A")

add("pr-t4-m-10", ["Exponential variance = 1/rate².",
                   "= 1/4 = 0.25.",
                   "So B."], L="B")

add("pr-t4-m-11", ["κ₁ = mean, κ₂ = variance.",
                   "So κ₂ = σ².",
                   "So C."], L="C")

k12 = 5 * 0.2 * 0.8 * (1 - 2 * 0.2)
check("pr-t4-m-12", abs(k12 - 0.48) < 1e-12)
add("pr-t4-m-12", ["Binomial κ₃ = npq(1 − 2p).",
                   "= 5 × 0.2 × 0.8 × 0.6.",
                   f"= {dec(k12, 2)}."], L="D")

add("pr-t4-m-13", ["Poisson MGFs multiply: e^(2(eᵗ−1)) × e^(3(eᵗ−1)).",
                   "= e^(5(eᵗ−1)): Poisson(5).",
                   "So A."], L="A")

add("pr-t4-m-14", ["Complete the square in the normal integral.",
                   "M(t) = exp(μt + σ²t²/2).",
                   "Trap: A has the wrong sign."], L="B")

add("pr-t4-m-15", ["κ₄ = μ₄ − 3σ⁴.",
                   "It is 0 for the normal (μ₄ = 3σ⁴).",
                   "So C."], L="C")

add("pr-t4-m-16", ["Shifting by b moves only κ₁.",
                   "Scaling by a multiplies κᵣ by aʳ.",
                   "So κ₃(aX + b) = a³κ₃(X)."], L="D")

add("pr-t4-m-17", ["E(e^(tX)) with X = e^Z: e^(te^Z) grows faster than the normal tail falls.",
                   "So the MGF is infinite for every t > 0.",
                   "Moments exist, but the MGF does not."], L="A")

add("pr-t4-m-18", ["Normal: K(t) = μt + σ²t²/2, a quadratic.",
                   "Derivatives of order 3 and above vanish.",
                   "So κ₃ = κ₄ = 0."], L="B")

M("pr-t4-m-19", "Tool: K(t) = λ(eᵗ − 1), so every cumulant is λ; but κ₄ = μ₄ − 3σ⁴.",
  {"C": "κ₄ = μ₄ − 3σ⁴ ≠ μ₄"})

M("pr-t4-m-20", "Tool: independence multiplies MGFs and adds cumulant generating functions.",
  {"C": "a shift changes κ₁ only"})

# ---- probability-t5: standard discrete distributions ----
MT("pr-t5-m-01", "Tool: ask what is fixed and what is counted.",
   [("A", "fixed trials, count successes"), ("B", "wait for the first success")])

add("pr-t5-m-02", ["Memoryless: G(m + n) = G(m)G(n) for G(n) = P(X > n).",
                   "That forces G(n) = qⁿ: the geometric.",
                   "So B."], L="B")

add("pr-t5-m-03", ["Poisson: mean = variance = λ.",
                   "Equal.",
                   "So C."], L="C")

add("pr-t5-m-04", ["Variance/mean = npq/np = q < 1.",
                   "So the variance is below the mean.",
                   "So D."], L="D")

add("pr-t5-m-05", ["Wait for the rth success with r = 1.",
                   "That is the first success: geometric.",
                   "So B."], L="B")

add("pr-t5-m-06", ["n → ∞, p → 0, np = λ fixed.",
                   "Law of rare events: Poisson(λ).",
                   "So C."], L="C")

add("pr-t5-m-07", ["Counting trials: support 1, 2, 3, …",
                   "Mean = 1/p (variance q/p²).",
                   "Trap: q/p counts failures."], L="D")

add("pr-t5-m-08", ["Independent Poissons add.",
                   "Poisson(2 + 3) = Poisson(5).",
                   "So B."], L="B")

add("pr-t5-m-09", ["Without replacement: dependent draws.",
                   "Count of successes: hypergeometric.",
                   "So C."], L="C")

add("pr-t5-m-10", ["E(e^(tX)) = Σ C(n, x)(peᵗ)ˣqⁿ⁻ˣ.",
                   "Binomial theorem: (q + peᵗ)ⁿ.",
                   "Check: 1 at t = 0."], L="D")

add("pr-t5-m-11", ["Ratio = (rq/p²)/(rq/p) = 1/p > 1.",
                   "So the variance is larger than the mean.",
                   "So B."], L="B")

check("pr-t5-m-12", F(15, 6) == F(5, 2) and 1 / F(5, 2) == F(2, 5))
add("pr-t5-m-12", ["Ratio: 15/6 = 2.5 > 1, so overdispersed: negative binomial.",
                   "1/p = 2.5 gives p = 0.4.",
                   "Then rq/p = 1.5r = 6, so r = 4."], L="C")

M("pr-t5-m-13", "Tool: variance/mean is q (binomial), 1/p (negative binomial), q/p (geometric), 1 (Poisson).",
  {"B": "1/p > 1 for every p", "D": "a geometric with p = 0.5 also has ratio 1"})

v14 = 10 * 0.4 * 0.6 * F(40, 49)
check("pr-t5-m-14", abs(float(v14) - 1.96) < 0.005)
add("pr-t5-m-14", ["Hypergeometric: npq(N − n)/(N − 1).",
                   "= 10 × 0.4 × 0.6 × 40/49.",
                   f"= {dec(v14, 3)}. Trap: 2.40 drops the correction."], L="D")

add("pr-t5-m-15", ["Independent attempts.",
                   "The tenth succeeds with probability 0.1 regardless.",
                   f"Trap: 0.349 = 0.9¹⁰ = {dec(0.9 ** 10, 3)} is P(X > 10)."], L="B")

check("pr-t5-m-16", F(3 * 1, 1) == 3 and F(3 * F(1, 2), F(1, 4)) == 6)
add("pr-t5-m-16", ["Failures before the 3rd success: negative binomial, r = 3, p = 0.5.",
                   "Mean rq/p = 3; variance rq/p² = 6.",
                   "Check: ratio 2 = 1/p."], L="C")

M("pr-t5-m-17", "Tool: geometric = NB with r = 1; Poisson = binomial limit; binomials add only with equal p.",
  {"B": "the law of rare events", "D": "the p's must be equal"})

add("pr-t5-m-18", ["Ratio: (q/p²)/(1/p) = q/p.",
                   "q/p > 1 ⇔ 1 − p > p ⇔ p < 0.5.",
                   "So B."], L="B")

add("pr-t5-m-19", ["m = n = 1: G(2) = G(1)².",
                   "Induction: G(n) = G(1)ⁿ = qⁿ.",
                   "So X is geometric."], L="D")

add("pr-t5-m-20", ["Both models give mean nK/N.",
                   "They differ only in the variance, by (N − n)/(N − 1).",
                   "A check on means cannot see it."], L="C")

# ---- probability-t6: standard continuous distributions ----
add("pr-t6-m-01", ["Uniform(a, b) is symmetric about the midpoint.",
                   "E(X) = (a + b)/2.",
                   "So A."], L="A")

add("pr-t6-m-02", ["Var = (b − a)²/12.",
                   "= 16/12 = 4/3.",
                   "So B."], L="B")

add("pr-t6-m-03", ["Mean = 1/rate.",
                   "= 1/4 = 0.25.",
                   "So C."], L="C")

add("pr-t6-m-04", ["Survival: P(X > x) = e^(−λx).",
                   "= e^(−2 × 1) = e^(−2).",
                   "So D."], L="D")

add("pr-t6-m-05", ["Gamma(shape α, rate λ): mean α/λ.",
                   "= 3/2 = 1.5.",
                   "So A."], L="A")

add("pr-t6-m-06", ["Variance α/λ².",
                   "= 3/4 = 0.75.",
                   "So B."], L="B")

add("pr-t6-m-07", ["Beta mean α/(α + β).",
                   "= 2/5 = 0.4.",
                   "So C."], L="C")

check("pr-t6-m-08", F(2 * 3, 25 * 6) == F(1, 25))
add("pr-t6-m-08", ["Beta variance αβ/((α + β)²(α + β + 1)).",
                   "= 6/(25 × 6).",
                   "= 0.04."], L="D")

add("pr-t6-m-09", ["N(μ, σ²): the second parameter is the variance.",
                   "σ = √4 = 2.",
                   "So A."], L="A")

add("pr-t6-m-10", ["Standardise: (12 − 10)/2 = 1.",
                   "P(X ≤ 12) = Φ(1).",
                   "Trap: Φ(2) divides by the variance."], L="B")

add("pr-t6-m-11", ["χ²_ν has mean ν.",
                   "= 6.",
                   "So C."], L="C")

add("pr-t6-m-12", ["χ²_ν has variance 2ν.",
                   "= 12.",
                   "So D."], L="D")

add("pr-t6-m-13", ["Mean α/λ.",
                   "= 4/2 = 2.",
                   "So A."], L="A")

add("pr-t6-m-14", ["P(X > x) = e^(−λx).",
                   "λx = 4 × 0.5 = 2: e^(−2).",
                   "So B."], L="B")

add("pr-t6-m-15", ["Beta(1, 1) density: x⁰(1 − x)⁰/B(1, 1) = 1 on (0, 1).",
                   "That is Uniform(0, 1).",
                   "So C."], L="C")

add("pr-t6-m-16", ["F_{m,n}: m numerator df, n denominator df.",
                   "So 5.",
                   "So D."], L="D")

add("pr-t6-m-17", ["t_ν = Z/√(U/ν), with Z ~ N(0, 1) and U ~ χ²_ν independent.",
                   "So A.",
                   "Trap: B drops the square root."], L="A")

add("pr-t6-m-18", ["Scale θ = 1/rate.",
                   "= 1/2 = 0.5.",
                   "So B."], L="B")

M("pr-t6-m-19", "Tool: in the rate form the mean is a reciprocal; Gamma(shape α, rate λ) has mean α/λ.",
  {"C": "the mean is α/λ"})

M("pr-t6-m-20", "Tool: a density is probability per unit length; it integrates to 1 and may exceed 1.",
  {"B": "a density can exceed 1 (e.g. U(0, 0.5))", "C": "total probability is 1"})


# ======================================================================================================
# Batch 6: probability topics 7-13 (inequalities, independence, limit theorems, transformations,
# characteristic functions, Bayes, correlation)
# ======================================================================================================

# ---- probability-t7: Jensen, Markov, Chebyshev, Cauchy-Schwarz ----
add("pr-t7-m-01", ["Convex g lies above its tangent at E(X): g(x) ≥ g(EX) + g′(EX)(x − EX).",
                   "Take expectations: E g(X) ≥ g(E X).",
                   "Concave g reverses it."], L="C")

add("pr-t7-m-02", ["1/x has second derivative 2/x³ > 0: convex.",
                   "Jensen: E(1/X) ≥ 1/E(X).",
                   "Example: X = 1 or 3 gives 2/3 against 1/2."], L="B")

check("pr-t7-m-03", abs(integ(lambda x: np.exp(-x), 0, 40) - 1) < 1e-6)
add("pr-t7-m-03", ["Swap the order of integration in E(X) = ∫₀^∞ x f(x) dx.",
                   "Get ∫₀^∞ P(X > x) dx = E(X).",
                   "Check: Exponential(1) gives 1."], L="D")

check("pr-t7-m-04", abs(integ(lambda x: 2 * x * np.exp(-x), 0, 50) - 2) < 1e-6)
add("pr-t7-m-04", ["General: E(Xⁿ) = ∫₀^∞ n x^(n−1)[1 − F(x)] dx.",
                   "n = 2 gives the 2x factor: E(X²).",
                   "Check: Exponential(1) gives 2."], L="C")

add("pr-t7-m-05", ["X ≥ a · 1{X ≥ a} for X ≥ 0.",
                   "Take expectations: E(X) ≥ a P(X ≥ a).",
                   "So P(X ≥ a) ≤ E(X)/a."], L="B")

add("pr-t7-m-06", ["Chebyshev: P(|X − μ| ≥ kσ) ≤ 1/k².",
                   "k = 2: 1/4.",
                   f"Normal truth: {dec(2 * (1 - Phi(2)), 4)}."], L="D")

add("pr-t7-m-07", ["log x has second derivative −1/x² < 0: concave.",
                   "Jensen reverses: E(log X) ≤ log E(X).",
                   "So C."], L="C")

add("pr-t7-m-08", ["g(x) = x² is convex.",
                   "Jensen: E(X²) ≥ (E X)², i.e. Var(X) ≥ 0.",
                   "So B."], L="B")

add("pr-t7-m-09", ["Cauchy–Schwarz on centred variables: Cov² ≤ Var(X)Var(Y).",
                   "Divide: ρ² ≤ 1.",
                   "So |ρ| ≤ 1."], L="D")

g10 = sum(0.75 ** (k - 1) for k in range(1, 400))
check("pr-t7-m-10", abs(g10 - 4) < 1e-9)
add("pr-t7-m-10", ["Discrete tail sum: E(X) = Σ_{k≥1} P(X ≥ k).",
                   "Check: Geometric(0.25): Σ 0.75^(k−1) = 4 = 1/p.",
                   "Trap: starting at k = 0 adds 1."], L="C")

add("pr-t7-m-11", ["Markov: E(X)/a.",
                   "= 6/30 = 0.2.",
                   f"Exponential truth: e^(−5) = {dec(exp(-5), 4)}."], L="B")

M("pr-t7-m-12", "Tool: Chebyshev is Markov on (X − μ)²; Markov needs X ≥ 0.",
  {"B": "Markov applied to (X − μ)²", "D": "Markov needs non-negativity"})

add("pr-t7-m-13", ["k = 25/10 = 2.5 standard deviations.",
                   "Bound: 1/k² = 1/6.25 = 0.16.",
                   "Trap: 0.25 uses k = 2."], L="D")

add("pr-t7-m-14", ["Mass 1/(2k²) at μ ± kσ, the rest at μ.",
                   "Variance: 2 × 1/(2k²) × k²σ² = σ².",
                   "P(|X − μ| ≥ kσ) = 1/k² exactly."], L="C")

add("pr-t7-m-15", ["Chebyshev must hold for every finite-variance law, including the one that attains it.",
                   "So its value is set by the worst case, not by the normal.",
                   "So B."], L="B")

add("pr-t7-m-16", ["Cov² ≤ Var(X)Var(Y) = 9 × 16 = 144.",
                   "|Cov| ≤ 12.",
                   "Trap: 144 bounds the square."], L="D")

M("pr-t7-m-17", "Tool: Markov's weakness is the function chosen; Chebyshev at k = 1 gives the vacuous bound 1.",
  {"B": "Cantelli: 1/(1 + k²)", "D": "1/k² = 1 at k = 1"})

check("pr-t7-m-18", abs(integ(lambda x: 1 / x, 1, 3) / 2 - 0.549306) < 1e-5)
add("pr-t7-m-18", ["A and B: the tail identities, both true.",
                   "D: log is concave, so E(log X) ≤ log E(X), true.",
                   f"C: 1/x is convex, so E(1/X) ≥ 1/E(X); on U(1, 3): {dec(log(3) / 2, 4)} > 0.5. So C is false."], L="C")

check("pr-t7-m-19", abs(1 / 3 / exp(-3) - 6.7) < 0.05)
add("pr-t7-m-19", ["Bound: E(X)/a = 1/3.",
                   f"Truth: e^(−3) = {dec(exp(-3), 4)}.",
                   f"Ratio: {dec(1 / 3 / exp(-3), 1)}; the bound is always the larger."], L="B")

add("pr-t7-m-20", ["Chebyshev on X̄ₙ: P(|X̄ₙ − μ| ≥ ε) ≤ σ²/(nε²).",
                   "Any constant times 1/n → 0.",
                   "Only the limit matters."], L="D")

# ---- probability-t8: independence and inclusion-exclusion ----
add("pr-t8-m-01", ["Pair the terms: (1 + n) + (2 + n − 1) + ⋯, n/2 pairs.",
                   "Sum = n(n + 1)/2.",
                   "Check: n = 3 gives 6."], L="B")

check("pr-t8-m-02", abs(0.3 + 0.4 - 0.12 - 0.58) < 1e-12)
add("pr-t8-m-02", ["P(A ∪ B) = P(A) + P(B) − P(A)P(B).",
                   "= 0.3 + 0.4 − 0.12.",
                   "= 0.58."], L="C")

add("pr-t8-m-03", ["'At least one' fails only if all fail.",
                   "P(none) = (1 − p)ⁿ.",
                   "So 1 − (1 − p)ⁿ."], L="D")

add("pr-t8-m-04", ["P(A ∩ Bᶜ) = P(A) − P(A)P(B).",
                   "= P(A)(1 − P(B)) = P(A)P(Bᶜ).",
                   "So independent."], L="B")

add("pr-t8-m-05", ["Exclusive: P(A ∩ B) = 0.",
                   "Independent would need P(A)P(B) > 0.",
                   "So dependent."], L="C")

add("pr-t8-m-06", ["Inclusion–exclusion cut after the first sum.",
                   "P(∪Aᵢ) ≤ ΣP(Aᵢ), with no assumption.",
                   "So D."], L="D")

add("pr-t8-m-07", ["P(Aᵢᶜ) = 1/2ⁱ.",
                   "P(none) = 1/2^(1 + 2 + ⋯ + n) = 1/2^(n(n+1)/2).",
                   "So P(at least one) = 1 − 1/2^(n(n+1)/2)."], L="C")

p8 = 1 - F(1, 2) * F(1, 4) * F(1, 8)
check("pr-t8-m-08", p8 == F(63, 64))
add("pr-t8-m-08", ["Complements: 1/2, 1/4, 1/8.",
                   "P(none) = 1/64.",
                   "P(at least one) = 63/64."], L="D")

add("pr-t8-m-09", ["P(Aᵢᶜ) = 1 − 1/2ⁱ.",
                   "P(none) = ∏(1 − 1/2ⁱ), which does not simplify.",
                   "Trap: A answers the version with P(Aᵢ) = 1 − 1/2ⁱ."], L="B")

add("pr-t8-m-10", ["Two fair coins: A = first H, B = second H, C = coins agree.",
                   "Each pair is independent, but P(A ∩ B ∩ C) = 1/4 ≠ 1/8.",
                   "So not necessarily."], L="C")

p11 = 1 - 0.8 ** 7
check("pr-t8-m-11", abs(p11 - 0.7903) < 5e-5)
add("pr-t8-m-11", ["P(none fails) = 0.8⁷.",
                   f"= {dec(0.8 ** 7, 4)}.",
                   f"At least one: {dec(p11, 4)}. Trap: 1.4 is the expected count."], L="D")

M("pr-t8-m-12", "Tool: independence is P(A ∩ B) = P(A)P(B); a null event is independent of everything.",
  {"B": "complements of independent events stay independent", "D": "a null event is independent of everything"})

check("pr-t8-m-13", 4 * 5 // 2 == 10)
add("pr-t8-m-13", ["n(n + 1)/2 = 4 × 5/2 = 10.",
                   "P(none) = 1/2¹⁰ = 1/1024.",
                   "Check: 2 × 4 × 8 × 16 = 1024."], L="B")

p14 = 1 - 0.95 ** 20
check("pr-t8-m-14", abs(p14 - 0.6415) < 5e-5)
add("pr-t8-m-14", ["P(no false positive) = 0.95²⁰.",
                   f"= {dec(0.95 ** 20, 4)}.",
                   f"At least one: {dec(p14, 4)}."], L="C")

check("pr-t8-m-15", 2 ** 7 - 1 == 127)
add("pr-t8-m-15", ["Both routes are exact.",
                   "Inclusion–exclusion: 2ⁿ − 1 terms (127 for n = 7); complement: n factors.",
                   "So D."], L="D")

check("pr-t8-m-16", abs(1 - 0.999 ** 12 - 0.011934) < 5e-7)
add("pr-t8-m-16", ["Dependence unknown: only Bonferroni is safe.",
                   "P(∪) ≤ 12 × 0.001 = 0.012.",
                   "Trap: 0.011934 assumes independence."], L="B")

M("pr-t8-m-17", "Tool: Bonferroni needs no independence and may exceed 1; the product route needs independence.",
  {"B": "the product needs independence", "D": "positive dependence breaks it"})

add("pr-t8-m-18", ["Outcomes HH, HT, TH, TT, equally likely.",
                   "A ∩ B ∩ C = {HH}: probability 1/4.",
                   "Product: (1/2)³ = 1/8."], L="C")

check("pr-t8-m-19", all(sum((-1) ** (j + 1) * comb(k, j) for j in range(1, k + 1)) == 1 for k in range(1, 10)))
add("pr-t8-m-19", ["An outcome in exactly k events is counted C(k, 1) − C(k, 2) + ⋯ times.",
                   "That sum is 1 − (1 − 1)ᵏ = 1.",
                   "So each outcome in the union is counted once."], L="D")

add("pr-t8-m-20", ["7 × 0.2 is the expected number of failures.",
                   "It is also the Bonferroni bound: true but vacuous above 1.",
                   f"The probability is 1 − 0.8⁷ = {dec(1 - 0.8 ** 7, 4)}."], L="B")

# ---- probability-t9: convergence and limit theorems ----
add("pr-t9-m-01", ["Ladder: almost sure ⇒ in probability ⇒ in distribution.",
                   "Mean square is a separate route to probability.",
                   "So A."], L="A")

add("pr-t9-m-02", ["Xₙ → X in probability: P(|Xₙ − X| > ε) → 0 for every ε > 0.",
                   "So B.",
                   "Trap: A is convergence in distribution."], L="B")

add("pr-t9-m-03", ["Fₙ(x) → F(x) is required only where F is continuous.",
                   "Jumps of the limit are excluded.",
                   "So C."], L="C")

add("pr-t9-m-04", ["Var(ΣXᵢ) = nσ² by independence.",
                   "Var(X̄) = nσ²/n² = σ²/n.",
                   "So D."], L="D")

add("pr-t9-m-05", ["Weak law: X̄ₙ → μ in probability.",
                   "Strong law: almost surely.",
                   "So A."], L="A")

add("pr-t9-m-06", ["Strong law: P(X̄ₙ → μ) = 1.",
                   "That is almost-sure convergence.",
                   "So B."], L="B")

add("pr-t9-m-07", ["CLT: √n(X̄ − μ)/σ → N(0, 1).",
                   "Scale by σ, not σ².",
                   "So C."], L="C")

add("pr-t9-m-08", ["SE = σ/√n.",
                   "= 10/10 = 1.",
                   "So D."], L="D")

p9 = Phi(1) - Phi(-1)
check("pr-t9-m-09", abs(p9 - 0.6827) < 5e-5)
add("pr-t9-m-09", ["SE = 10/√100 = 1.",
                   "Bounds 49 and 51 are ±1 SE.",
                   f"P(|Z| < 1) = {dec(p9, 4)}."], L="A")

add("pr-t9-m-10", ["Chebyshev on X̄ with Var(X̄) = σ²/n.",
                   "P(|X̄ − μ| ≥ ε) ≤ σ²/(nε²).",
                   "So B."], L="B")

add("pr-t9-m-11", ["σ = 6, √n = 12.",
                   "SE = 6/12 = 0.5.",
                   "So C."], L="C")

add("pr-t9-m-12", ["SE = 0.5, so 0.5 is one SE.",
                   "P(|Z| < 1) = 0.6827.",
                   "So D."], L="D")

check("pr-t9-m-13", F(25, 100) / 1 == F(1, 4))
add("pr-t9-m-13", ["Var(X̄) = 25/100 = 0.25.",
                   "Bound: Var(X̄)/ε² = 0.25/1.",
                   "= 0.25."], L="A")

add("pr-t9-m-14", ["The CLT concerns √n(X̄ − μ)/σ, the scaled mean.",
                   "The parent law stays as it is.",
                   "So B."], L="B")

add("pr-t9-m-15", ["Each Xₙ is N(0, 1): convergence in distribution holds.",
                   "For odd n, |Xₙ − X| = 2|X|, which does not shrink: not in probability.",
                   "So C."], L="C")

add("pr-t9-m-16", ["WLLN: X̄ₙ concentrates around μ.",
                   "Formally X̄ₙ → μ in probability.",
                   "So D."], L="D")

add("pr-t9-m-17", ["Almost sure ⇒ probability ⇒ distribution.",
                   "The reverse steps fail in general.",
                   "So A."], L="A")

add("pr-t9-m-18", ["The CLT is a limit statement.",
                   "At n = 10 it is an approximation.",
                   "So B."], L="B")

M("pr-t9-m-19", "Tool: the ladder runs almost sure ⇒ probability ⇒ distribution, one way only.",
  {"C": "the reverse fails in general"})

M("pr-t9-m-20", "Tool: the CLT is about the scaled mean, asymptotically.",
  {"C": "it is about the mean, not each observation"})

# ---- probability-t10: transformations and Jacobians ----
add("pr-t10-m-01", ["f(x | X + Y = s) = λ²e^(−λs)/(λ²s e^(−λs)) = 1/s on (0, s).",
                    "At s = 2: Uniform(0, 2).",
                    "Trap: Gamma(2, λ) is the law of the sum."], L="C")

add("pr-t10-m-02", ["Given X + Y = s, X ~ Uniform(0, s), so X/s ~ Uniform(0, 1).",
                    "That holds for every s.",
                    "So unconditionally Uniform(0, 1)."], L="B")

add("pr-t10-m-03", ["MGFs multiply: (λ/(λ − t))ⁿ.",
                    "That is Gamma(n, λ).",
                    "Trap: exponential(nλ) is the minimum."], L="D")

add("pr-t10-m-04", ["P(min > t) = (e^(−λt))ⁿ = e^(−nλt).",
                    "Exponential with rate nλ.",
                    "So C."], L="C")

add("pr-t10-m-05", ["P(T > s + t | T > s) = P(T > t) forces e^(−λt).",
                    "Only the exponential.",
                    "So B."], L="B")

add("pr-t10-m-06", ["λX ~ exponential(1).",
                    "2λX ~ Gamma(1, scale 2) = χ²₂.",
                    "So D."], L="D")

add("pr-t10-m-07", ["X | X + Y = s ~ Uniform(0, s).",
                    "Mean s/2.",
                    "Check: E(E(X | S)) = E(S)/2 = 1/λ."], L="C")

p8b = comb(4, 1) * F(1, 3) * F(2, 3) ** 3
check("pr-t10-m-08", p8b == F(32, 81))
add("pr-t10-m-08", ["Given the total, N₁ ~ Binomial(4, λ/(λ + 2λ)) = Binomial(4, 1/3).",
                    "P(N₁ = 1) = 4 × (1/3)(2/3)³.",
                    "= 32/81."], L="B")

add("pr-t10-m-09", ["P(X = j | X + Y = k) = C(m, j)C(n, k − j)/C(m + n, k).",
                    "p cancels: hypergeometric.",
                    "So D."], L="D")

add("pr-t10-m-10", ["Memoryless: P(T > 6 | T > 4) = P(T > 2).",
                    "= e^(−2 × 2) = e^(−4).",
                    "So C."], L="C")

check("pr-t10-m-11", np.linalg.det(np.array([[1, 0], [-1, 1]])) == 1)
add("pr-t10-m-11", ["Inverse: x = u, y = v − u.",
                    "Matrix [[1, 0], [−1, 1]], determinant 1.",
                    "A shear preserves area."], L="B")

M("pr-t10-m-12", "Tool: the joint density λ²e^(−λ(x+y)) depends only on x + y, so the split is uniform.",
  {"B": "the lesson's main result", "D": "the sum is Gamma(2, λ)"})

add("pr-t10-m-13", ["Minimum of 5 exponential(2): rate 10.",
                    "Mean 1/10 = 0.1.",
                    "Trap: 0.5 is one component; 2.5 the sum."], L="D")

add("pr-t10-m-14", ["One event in an interval: the wait to it and from it are exponential pieces.",
                    "Conditioning on the total makes the split uniform.",
                    "So C."], L="C")

add("pr-t10-m-15", ["Sum of n exponentials: Gamma(n, λ).",
                    "Gamma skewness 2/√n.",
                    "Check: n = 1 gives 2."], L="B")

add("pr-t10-m-16", ["The total is sufficient for the rate.",
                    "Conditioning on it leaves nothing for the rate to govern.",
                    "So D."], L="D")

M("pr-t10-m-17", "Tool: u = rs, v = s(1 − r) with Jacobian s splits the joint density into Beta × Gamma.",
  {"B": "R and S separate in the density", "D": "the Jacobian is s"})

add("pr-t10-m-18", ["The theorem needs a one-to-one map.",
                    "x = ±√y: add both branches.",
                    "So C."], L="C")

add("pr-t10-m-19", ["Conditional on the total, λ cancels: Uniform(0, s).",
                    "The sum, the minimum and E(X) all carry λ.",
                    "So B."], L="B")

add("pr-t10-m-20", ["Condition on 4 calls: N_A ~ Binomial(4, 1/3).",
                    "P(N_A = 1) = 32/81.",
                    "The unknown rate and the period cancel."], L="D")

# ---- probability-t11: characteristic functions ----
add("pr-t11-m-01", ["φ(t) = E(e^(itX)).",
                    "The Fourier transform of the law.",
                    "Trap: B is the MGF."], L="A")

add("pr-t11-m-02", ["φ(0) = E(e⁰).",
                    "= 1.",
                    "So B."], L="B")

add("pr-t11-m-03", ["|e^(itx)| = 1 for real t.",
                    "So |φ(t)| ≤ E|e^(itX)| = 1.",
                    "So C."], L="C")

add("pr-t11-m-04", ["Support 0 and 1: φ = 0.7e⁰ + 0.3e^(it).",
                    "= 0.7 + 0.3e^(it).",
                    "So D."], L="D")

add("pr-t11-m-05", ["Σ e^(itk)e^(−λ)λᵏ/k! = e^(−λ)e^(λe^(it)).",
                    "= exp{λ(e^(it) − 1)}.",
                    "So A."], L="A")

add("pr-t11-m-06", ["Normal CF: exp(iμt − σ²t²/2).",
                    "The quadratic term is negative.",
                    "So B."], L="B")

add("pr-t11-m-07", ["E(e^(it(X+Y))) = E(e^(itX))E(e^(itY)).",
                    "= φ_Xφ_Y.",
                    "So C."], L="C")

add("pr-t11-m-08", ["E(e^(it(aX+b))) = e^(itb)E(e^(i(at)X)).",
                    "= e^(itb)φ_X(at).",
                    "So D."], L="D")

add("pr-t11-m-09", ["φ′(t) = E(iXe^(itX)).",
                    "At 0: iE(X).",
                    "So A."], L="A")

add("pr-t11-m-10", ["φ″(0) = i²E(X²) = −E(X²).",
                    "So −φ″(0) = E(X²).",
                    "So B."], L="B")

add("pr-t11-m-11", ["CFs multiply: exp{2(e^(it) − 1)} × exp{3(e^(it) − 1)}.",
                    "= exp{5(e^(it) − 1)}: Poisson(5).",
                    "So C."], L="C")

add("pr-t11-m-12", ["φ(t) = (1/2π)∫ from −π to π of e^(itx) dx.",
                    "= sin(πt)/(πt).",
                    "So D."], L="D")

add("pr-t11-m-13", ["X = c always.",
                    "φ(t) = e^(itc).",
                    "So A."], L="A")

add("pr-t11-m-14", ["Uniqueness theorem: the CF determines the law.",
                    "Moments alone need not.",
                    "So B."], L="B")

add("pr-t11-m-15", ["φ(−t) = E(e^(−itX)) = conjugate of E(e^(itX)).",
                    "So the conjugate of φ(t).",
                    "So C."], L="C")

add("pr-t11-m-16", ["Bernoulli mean = p.",
                    "= 0.3.",
                    "So D."], L="D")

add("pr-t11-m-17", ["Bernoulli variance = p(1 − p).",
                    "= 0.3 × 0.7 = 0.21.",
                    "So A."], L="A")

add("pr-t11-m-18", ["|e^(itX)| = 1, so the expectation is always finite.",
                    "No moment condition is needed.",
                    "So B."], L="B")

M("pr-t11-m-19", "Tool: φ(0) = 1, |φ| ≤ 1, φ(−t) = conj φ(t); a shifted law has a complex CF.",
  {"D": "a shifted law has a complex CF"})

M("pr-t11-m-20", "Tool: CFs factor over independent sums and determine the law uniquely.",
  {"D": "equal CFs mean equal laws"})

# ---- probability-t12: Bayes theorem ----
add("pr-t12-m-01", ["P(A | B) = P(A ∩ B)/P(B).",
                    "Divide by the event that occurred.",
                    "So A."], L="A")

add("pr-t12-m-02", ["From the definition: P(A ∩ B) = P(A | B)P(B).",
                    "P(A)P(B) needs independence.",
                    "So B."], L="B")

add("pr-t12-m-03", ["Partition: B = ∪(B ∩ Aᵢ), disjoint.",
                    "P(B) = ΣP(B | Aᵢ)P(Aᵢ).",
                    "So C."], L="C")

p4 = 0.95 * 0.01 + 0.10 * 0.99
check("pr-t12-m-04", abs(p4 - 0.1085) < 1e-12)
add("pr-t12-m-04", ["True positives: 0.95 × 0.01 = 0.0095.",
                    "False positives: 0.10 × 0.99 = 0.099.",
                    f"P(+) = {dec(p4, 4)}."], L="D")

check("pr-t12-m-05", abs(0.0095 / 0.1085 - 0.0876) < 5e-5)
add("pr-t12-m-05", ["P(D | +) = P(+ | D)P(D)/P(+).",
                    f"= 0.0095/0.1085 = {dec(0.0095 / 0.1085, 4)}.",
                    "Low prevalence keeps it small."], L="A")

add("pr-t12-m-06", ["Specificity: true negatives among the healthy.",
                    "P(− | Dᶜ).",
                    "So B."], L="B")

add("pr-t12-m-07", ["False positive: + among the healthy.",
                    "P(+ | Dᶜ) = 1 − specificity.",
                    "So C."], L="C")

p8c = 0.6 * 0.02 + 0.4 * 0.05
check("pr-t12-m-08", abs(p8c - 0.032) < 1e-12)
add("pr-t12-m-08", ["Total probability: 0.6 × 0.02 + 0.4 × 0.05.",
                    "= 0.012 + 0.020.",
                    "= 0.032."], L="D")

check("pr-t12-m-09", abs(0.02 / 0.032 - 0.625) < 1e-12)
add("pr-t12-m-09", ["P(M₂ | D) = 0.4 × 0.05/0.032.",
                    "= 0.020/0.032.",
                    "= 0.625."], L="A")

add("pr-t12-m-10", ["Exclusive: P(A ∩ B) = 0 ≠ P(A)P(B) > 0.",
                    "So dependent.",
                    "So B."], L="B")

add("pr-t12-m-11", ["Independent: P(A ∩ B) = P(A)P(B).",
                    "P(A | B) = P(A)P(B)/P(B) = P(A).",
                    "So C."], L="C")

p12 = 0.9 * 0.02 + 0.05 * 0.98
check("pr-t12-m-12", abs(p12 - 0.067) < 1e-12)
add("pr-t12-m-12", ["True positives: 0.9 × 0.02 = 0.018.",
                    "False positives: 0.05 × 0.98 = 0.049.",
                    "P(+) = 0.067."], L="D")

check("pr-t12-m-13", abs(0.018 / 0.067 - 0.2687) < 5e-5)
add("pr-t12-m-13", ["PPV = P(D | +) = 0.018/0.067.",
                    f"= {dec(0.018 / 0.067, 4)}.",
                    "So A."], L="A")

npv = 0.95 * 0.98 / (1 - 0.067)
check("pr-t12-m-14", abs(npv - 0.9979) < 5e-5)
add("pr-t12-m-14", ["True negatives: 0.95 × 0.98 = 0.931.",
                    "P(−) = 1 − 0.067 = 0.933.",
                    f"NPV = 0.931/0.933 = {dec(npv, 4)}."], L="B")

add("pr-t12-m-15", ["Bayes turns P(evidence | cause) into P(cause | evidence).",
                    "It reverses the conditioning.",
                    "So C."], L="C")

add("pr-t12-m-16", ["Odds form: P(D | +)/P(Dᶜ | +) = [P(D)/P(Dᶜ)] × [P(+ | D)/P(+ | Dᶜ)].",
                    "The second factor is the likelihood ratio.",
                    "So D."], L="D")

add("pr-t12-m-17", ["P(A ∩ B) = P(B | A)P(A).",
                    "= 0.5 × 0.4 = 0.2.",
                    "So A."], L="A")

add("pr-t12-m-18", ["P(A | B) = P(A ∩ B)/P(B).",
                    "= 0.15/0.5 = 0.3.",
                    "So B."], L="B")

M("pr-t12-m-19", "Tool: sensitivity and specificity condition on disease status; PPV conditions on the result.",
  {"C": "PPV = P(D | +)"})

M("pr-t12-m-20", "Tool: a partition is disjoint and exhaustive; it gives total probability and Bayes.",
  {"A": "a partition is disjoint", "D": "Bayes reverses the conditioning"})

# ---- probability-t13: sampling distribution of r ----
add("pr-t13-m-01", ["Under ρ = 0 (bivariate normal): t = r√(n − 2)/√(1 − r²).",
                    "Exact t with n − 2 df (two means fitted).",
                    "So C."], L="C")

add("pr-t13-m-02", ["Null density ∝ (1 − r²)^((n−4)/2).",
                    "n = 4: exponent 0, constant density.",
                    "So Uniform(−1, 1)."], L="D")

add("pr-t13-m-03", ["n = 3: exponent −1/2.",
                    "Density 1/(π√(1 − r²)), U-shaped.",
                    "So B."], L="B")

add("pr-t13-m-04", ["z = ½ ln((1 + r)/(1 − r)) = arctanh r.",
                    "Trap: B drops the ½; A has the sign flipped.",
                    "So C."], L="C")

add("pr-t13-m-05", ["Var(z) ≈ 1/(n − 3).",
                    "Free of ρ: that is the point.",
                    "So D."], L="D")

add("pr-t13-m-06", ["ρ = 1: every sample lies on a line.",
                    "r = 1 with probability 1: degenerate.",
                    "So B."], L="B")

M("pr-t13-m-07", "Tool: null density ∝ (1 − r²)^((n−4)/2); at ρ = ±1 the law is a point mass.",
  {"B": "degenerate at ρ = ±1"})

t8 = 0.6 * sqrt(10) / 0.8
check("pr-t13-m-08", abs(t8 - 2.3717) < 5e-5)
add("pr-t13-m-08", ["t = r√(n − 2)/√(1 − r²) = 0.6√10/√0.64.",
                    f"= 0.6 × {dec(sqrt(10), 4)}/0.8 = {dec(t8, 4)}.",
                    "On n − 2 = 10 df."], L="A")

add("pr-t13-m-09", ["n = 4: r ~ Uniform(−1, 1).",
                    "P(|r| > c) = 1 − c = 0.05.",
                    "c = 0.95."], L="A")

add("pr-t13-m-10", ["The boundary at 1 leaves no room above.",
                    "So r piles up near 1 and trails down: skewed.",
                    "So D."], L="D")

check("pr-t13-m-11", abs(sqrt(0.8 * 0.45) - 0.6) < 1e-12)
add("pr-t13-m-11", ["b_yx b_xy = s_xy²/(s_x²s_y²) = r².",
                    "Both slopes share the sign of s_xy.",
                    "Example: 0.8 × 0.45 = 0.36, r = +0.6."], L="C")

add("pr-t13-m-12", ["The t test needs a symmetric, parameter-free null: only ρ = 0.",
                    "For ρ₀ ≠ 0, or an interval, use z (variance 1/(n − 3)).",
                    "So B."], L="B")

z13 = math.atanh(0.6)
lo13, hi13 = math.tanh(z13 - 1.96 / 3), math.tanh(z13 + 1.96 / 3)
check("pr-t13-m-13", abs(lo13 - 0.040) < 5e-4 and abs(hi13 - 0.873) < 5e-4)
add("pr-t13-m-13", [f"z = arctanh 0.6 = {dec(z13, 4)}; se = 1/√9 = 1/3.",
                    f"z-interval: {dec(z13, 4)} ± {dec(1.96 / 3, 4)} = ({dec(z13 - 1.96 / 3, 4)}, {dec(z13 + 1.96 / 3, 4)}).",
                    f"Back-transform with tanh: ({dec(lo13, 3)}, {dec(hi13, 3)})."], L="A")

add("pr-t13-m-14", ["r = 0 rules out a linear association only.",
                    "Y = X² can give r ≈ 0 with full dependence.",
                    "So D."], L="D")

check("pr-t13-m-15", F(4, 12) == F(1, 3))
add("pr-t13-m-15", ["Var(r) under ρ = 0 is 1/(n − 1).",
                    "Check n = 4: Uniform(−1, 1) has variance 4/12 = 1/3.",
                    "So C."], L="C")

add("pr-t13-m-16", ["u = (1 + r)/2 turns (1 − r²)^((n−4)/2) into [u(1 − u)]^((n−4)/2).",
                    "That is Beta((n − 2)/2, (n − 2)/2).",
                    "n = 3: Beta(½, ½); n = 4: Beta(1, 1)."], L="B")

M("pr-t13-m-17", "Tool: r = cos θ between centred vectors; the geometry gives the density and the skew.",
  {"B": "Archimedes' theorem on the sphere", "D": "the interval for ρ is asymmetric"})

add("pr-t13-m-18", ["Ordinary r: n − 2 df.",
                    "Each controlled variable costs one more: n − k − 2.",
                    "= 20 − 2 − 2 = 16."], L="C")

add("pr-t13-m-19", ["n = 4 under ρ = 0: r ~ Uniform(−1, 1).",
                    "P(|r| ≥ 0.97) = 2(1 − 0.97) = 0.06.",
                    "So weak evidence."], L="D")

add("pr-t13-m-20", ["At ρ = 0 the null law is symmetric and depends only on n.",
                    "At ρ = 0.5 it is skewed and depends on ρ: no exact pivot.",
                    "So B."], L="B")


# ======================================================================================================
# Batch 7: regression topics 1-5 (hat matrix, Gauss-Markov, ANOVA and F, R^2 and model choice,
# multicollinearity)
# ======================================================================================================


def hat(X):
    X = np.asarray(X, float)
    return X @ np.linalg.inv(X.T @ X) @ X.T


# ---- regression-t1: hat matrix and quadratic forms ----
add("regression-t1-m-01", ["ŷ = Xβ̂ = X(X′X)⁻¹X′y.",
                           "So the map is H = X(X′X)⁻¹X′.",
                           "Trap: (X′X)⁻¹X′ gives β̂; I − H gives residuals."], L="C")

add("regression-t1-m-02", ["e = y − ŷ = y − Hy.",
                           "= (I − H)y = My.",
                           "So B."], L="B")

add("regression-t1-m-03", ["tr(H) = number of columns of X.",
                           "= 1 + 3 = 4.",
                           "Check: tr(M) = 20 − 4 = 16."], L="D")

add("regression-t1-m-04", ["MX = X − X(X′X)⁻¹X′X.",
                           "= X − X = 0.",
                           "M annihilates the columns of X."], L="A")

add("regression-t1-m-05", ["E(e′e) = σ² tr(M).",
                           "= 3 × (20 − 4) = 48.",
                           "Trap: 60 = σ²n."], L="C")

add("regression-t1-m-06", ["H² = H, so λ² = λ.",
                           "λ = 0 or 1 (1 with multiplicity k).",
                           "So B."], L="B")

H7 = hat(np.column_stack([np.ones(5), np.arange(1, 6)]))
check("regression-t1-m-07", abs(H7[0, 0] - 0.6) < 1e-12)
add("regression-t1-m-07", ["hᵢᵢ = 1/n + (xᵢ − x̄)²/Sxx.",
                           "= 1/5 + (1 − 3)²/10 = 0.2 + 0.4.",
                           "= 0.6. Check: leverages sum to k = 2."], L="A")

add("regression-t1-m-08", ["e = Mu.",
                           "Var(e) = Mσ²IM′ = σ²M (M symmetric idempotent).",
                           "So D."], L="D")

M("regression-t1-m-09", "Tool: H projects onto the column space: HX = X, H symmetric and idempotent, tr(H) = k.",
  {"C": "tr(H) = k", "D": "HM = H − H² = 0"})

add("regression-t1-m-10", ["Cov(Hy, My) = Hσ²IM′.",
                           "= σ²HM = σ²(H − H²) = 0.",
                           "So B."], L="B")

check("regression-t1-m-11", F(24, 10) / 3 == F(4, 5))
add("regression-t1-m-11", ["s² = e′e/(n − k).",
                           "= 2.4/3 = 0.8.",
                           "Trap: 0.48 divides by n."], L="A")

add("regression-t1-m-12", ["e′e = u′Mu, with M symmetric idempotent of rank n − k.",
                           "So e′e/σ² ~ χ²(n − k).",
                           "So D."], L="D")

Bm = np.array([[1, 1], [0, 0]])
check("regression-t1-m-13", (Bm @ Bm == Bm).all() and not (Bm == Bm.T).all())
add("regression-t1-m-13", ["A hat matrix must be idempotent and symmetric.",
                           "[[1, 1], [0, 0]] squares to itself but is not symmetric.",
                           "So it is an oblique projection, not a hat matrix."], L="B")

H14 = hat(np.column_stack([np.ones(3), [0, 1, 2]]))
check("regression-t1-m-14", abs((H14 @ np.array([1, 3, 2]))[1] - 2) < 1e-12)
add("regression-t1-m-14", ["ŷ₂ = (1/3, 1/3, 1/3) · (1, 3, 2).",
                           "= 6/3 = 2.",
                           "Residual: 3 − 2 = 1."], L="C")

add("regression-t1-m-15", ["Σhᵢᵢ = tr(H).",
                           "= k.",
                           "So A."], L="A")

M("regression-t1-m-16", "Tool: e = My with Var(e) = σ²M; the intercept makes Σeᵢ = 0.",
  {"C": "E(e) = M E(y) = MXβ = 0", "D": "Var(e) = σ²M"})

check("regression-t1-m-17", abs(H14[2, 2] - 5 / 6) < 1e-12)
add("regression-t1-m-17", ["h₃₃ = 1/3 + (2 − 1)²/2.",
                           "= 1/3 + 1/2 = 5/6.",
                           "Check: 5/6 + 1/3 + 5/6 = 2 = k."], L="B")

add("regression-t1-m-18", ["Var(e₁) = σ²(1 − h₁₁).",
                           "Estimate: 0.8 × 0.4 = 0.32.",
                           "Trap: 0.48 = s²h₁₁."], L="D")

add("regression-t1-m-19", ["Residual df = n − rank(X).",
                           "= 4 − 2 = 2.",
                           "Rank, not the column count."], L="C")

X20 = np.column_stack([np.ones(5), np.arange(5), [1, 0, 0, 0, 0]])
check("regression-t1-m-20", abs(hat(X20)[0, 0] - 1) < 1e-12)
add("regression-t1-m-20", ["The indicator column lets the fit pass through y₁ exactly.",
                           "So ŷ₁ = y₁ for every y: h₁₁ = 1 and e₁ = 0.",
                           "So A."], L="A")

# ---- regression-t2: Gauss-Markov, BLUE, estimability ----
add("regression-t2-m-01", ["Gauss–Markov uses E(u) = 0 and V(u) = σ²I, with X fixed.",
                           "No distribution is needed.",
                           "Normality is for exact t and F tests."], L="B")

add("regression-t2-m-02", ["β̂ = (X′X)⁻¹X′y.",
                           "Var = (X′X)⁻¹X′σ²IX(X′X)⁻¹ = σ²(X′X)⁻¹.",
                           "So B."], L="B")

X3 = np.array([[1.0], [2.0]])
check("regression-t2-m-03", abs(10 * np.linalg.inv(X3.T @ X3)[0, 0] - 2) < 1e-12)
add("regression-t2-m-03", ["X = (1, 2)′, so X′X = 5.",
                           "BLUE: (y₁ + 2y₂)/5 with variance σ²/5.",
                           "= 10/5 = 2."], L="A")

add("regression-t2-m-04", ["Cov(β̂) = σ²(X′X)⁻¹.",
                           "Diagonal X′X has a diagonal inverse.",
                           "So the estimators are uncorrelated."], L="C")

add("regression-t2-m-05", ["Estimable: some c′y has E(c′y) = ℓ′β for all β.",
                           "That needs c′X = ℓ′: ℓ′ in the row space of X.",
                           "So B."], L="B")

add("regression-t2-m-06", ["Near multicollinearity breaks no Gauss–Markov assumption.",
                           "OLS stays unbiased; only variances inflate.",
                           "So D."], L="D")

X7 = np.array([[1, 1], [2, 0], [1, -1]], float)
b7 = np.linalg.solve(X7.T @ X7, X7.T @ np.array([7, 4, 3]))
check("regression-t2-m-07", abs(b7[0] - 3) < 1e-12)
add("regression-t2-m-07", ["X′X = diag(6, 2), so β̂₁ = (y₁ + 2y₂ + y₃)/6.",
                           "= (7 + 8 + 3)/6.",
                           "= 3."], L="D")

add("regression-t2-m-08", ["Unbiasedness needs only E(u) = 0: kept.",
                           "Var(u) ≠ σ²I breaks 'best': GLS does better.",
                           "So unbiased but not BLUE."], L="C")

add("regression-t2-m-09", ["Omitting a relevant correlated x₂ puts β₂x₂ in the error.",
                           "Then E(u | x₁) ≠ 0: bias β₂δ.",
                           "So D."], L="D")

add("regression-t2-m-10", ["Omitted-variable bias = β₂δ.",
                           "= 2 × 0.6 = 1.2.",
                           "Trap: 2.6 adds them."], L="A")

M("regression-t2-m-11", "Tool: near collinearity inflates variances but leaves OLS unbiased.",
  {"C": "high R² with small t's is the classic symptom", "D": "unbiasedness survives"})

add("regression-t2-m-12", ["Row types: (1, 1, 0) and (1, 0, 1).",
                           "Their difference is (0, 1, −1): τ₁ − τ₂.",
                           "So A."], L="A")

check("regression-t2-m-13", 12 * np.linalg.inv(X7.T @ X7)[0, 0] == 2)
add("regression-t2-m-13", ["Var(β̂₁) = σ² × [(X′X)⁻¹]₁₁ = σ²/6.",
                           "= 12/6.",
                           "= 2."], L="B")

check("regression-t2-m-14", F(2, 9) > F(1, 5))
add("regression-t2-m-14", ["E[(y₁ + y₂)/3] = (β + 2β)/3 = β: unbiased.",
                           "Var = 2σ²/9 ≈ 0.222σ² > σ²/5.",
                           "So C."], L="C")

M("regression-t2-m-15", "Tool: estimable = a combination of the row types (1, 1, 0) and (1, 0, 1).",
  {"C": "(0, 1, 0) is not a combination of the rows"})

check("regression-t2-m-16", np.linalg.inv(X7.T @ X7)[0, 1] == 0)
add("regression-t2-m-16", ["X′X = diag(6, 2).",
                           "(X′X)⁻¹ = diag(1/6, 1/2): off-diagonal 0.",
                           "So the covariance is zero."], L="D")

vif17 = 1 / (1 - 0.99 ** 2)
check("regression-t2-m-17", abs(vif17 - 50.25) < 0.005)
add("regression-t2-m-17", ["1 − r² = 1 − 0.9801 = 0.0199.",
                           f"VIF = 1/0.0199 = {dec(vif17, 2)}.",
                           "Trap: 7.09 is its square root."], L="A")

add("regression-t2-m-18", ["Estimate of τ₁ − τ₂ = ȳ₁ − ȳ₂.",
                           "= 4 − 9.",
                           "= −5."], L="C")

add("regression-t2-m-19", ["Both unbiased: d′X = 0.",
                           "Then a′d = ℓ′(X′X)⁻¹X′d = 0: the cross term drops.",
                           "Var(c′y) = σ²(a′a + d′d)."], L="A")

add("regression-t2-m-20", ["Normal errors: β̂ is an unbiased function of a complete sufficient statistic.",
                           "Lehmann–Scheffé: best among all unbiased estimators.",
                           "So B."], L="B")

# ---- regression-t3: ANOVA and F from R^2 ----
add("regression-t3-m-01", ["R² = RegSS/TSS = 1 − RSS/TSS.",
                           "So C.",
                           "Trap: RSS/TSS is the unexplained share."], L="C")

add("regression-t3-m-02", ["E(RSS) = σ²(n − k).",
                           "So RSS/(n − k) is unbiased.",
                           "So A."], L="A")

add("regression-t3-m-03", ["Numerator: k − 1 slopes.",
                           "Denominator: n − k residual df.",
                           "So (k − 1, n − k)."], L="B")

check("regression-t3-m-04", abs(2.1213 ** 2 - 4.5) < 0.001)
add("regression-t3-m-04", ["One regressor: F has 1 numerator df.",
                           "F(1, m) = t(m)².",
                           "Example: 2.1213² = 4.5."], L="A")

add("regression-t3-m-05", ["F = [R²/(k − 1)]/[(1 − R²)/(n − k)].",
                           "As R² → 1 the denominator → 0.",
                           "So F → ∞."], L="B")

f6 = (66870 / 3) / (5344 / 16)
check("regression-t3-m-06", abs(f6 - 66.74) < 0.005)
add("regression-t3-m-06", ["MSR = 66870/3 = 22290.",
                           "MSE = 5344/16 = 334.",
                           f"F = 22290/334 = {dec(f6, 2)}."], L="C")

add("regression-t3-m-07", ["RegSS = R²·TSS on k − 1 df; RSS = (1 − R²)·TSS on n − k df.",
                           "TSS cancels.",
                           "F = [R²/(k − 1)]/[(1 − R²)/(n − k)]."], L="A")

f8 = (0.6 / 1) / (0.4 / 3)
check("regression-t3-m-08", abs(f8 - 4.5) < 1e-9)
add("regression-t3-m-08", ["k − 1 = 1, n − k = 3.",
                           "F = 0.6/(0.4/3).",
                           "= 4.5."], L="B")

f9 = (0.9 / 3) / (0.1 / 16)
check("regression-t3-m-09", abs(f9 - 48) < 1e-9)
add("regression-t3-m-09", ["k − 1 = 3, n − k = 16.",
                           "F = (0.9/3)/(0.1/16) = 0.3/0.00625.",
                           "= 48."], L="A")

add("regression-t3-m-10", ["TSS = RegSS + RSS needs Σeᵢ(ŷᵢ − ȳ) = 0.",
                           "That uses the column of ones.",
                           "So it needs an intercept."], L="C")

M("regression-t3-m-11", "Tool: E(MSE) = σ²; E(MSR) = σ² + (signal), equal to σ² only under H₀.",
  {"C": "MSR estimates σ² only under H₀"})

add("regression-t3-m-12", ["Check each: A, B and C are the same statistic.",
                           "D swaps the degrees of freedom.",
                           "So D is not correct."], L="D")

add("regression-t3-m-13", ["One regressor: F = t².",
                           "= 2.1213² = 4.5.",
                           "So C."], L="C")

add("regression-t3-m-14", ["Cov(y, ŷ) = Var(ŷ).",
                           "So corr(y, ŷ)² = RegSS/TSS = R².",
                           "So D."], L="D")

add("regression-t3-m-15", ["Compare F = 4.5 with F(1, 3) 5% point 10.128.",
                           "4.5 < 10.128.",
                           "Not significant."], L="D")

M("regression-t3-m-16", "Tool: the overall F tests that all slopes are jointly zero.",
  {"C": "rejection says at least one slope is non-zero", "D": "R² = 0 gives F = 0"})

f17 = 0.01 * 998 / 0.99
check("regression-t3-m-17", abs(f17 - 10.08) < 0.005)
add("regression-t3-m-17", ["F = (0.01/1)/(0.99/998).",
                           f"= {dec(f17, 2)}.",
                           "Above F(1, 998) 5% point ≈ 3.85."], L="B")

e18 = 4 + 0.25 * 10 / 4
check("regression-t3-m-18", abs(e18 - 4.625) < 1e-12)
add("regression-t3-m-18", ["E(TSS) = (n − 1)σ² + β²Sxx.",
                           "Divide by 4: 4 + 0.25 × 10/4.",
                           "= 4.625."], L="A")

add("regression-t3-m-19", ["One restriction: F = t².",
                           "= (−2.5)² = 6.25.",
                           "F is never negative."], L="D")

r20 = 66.7365 * 3 / 16
check("regression-t3-m-20", abs(r20 / (1 + r20) - 0.926) < 5e-4)
add("regression-t3-m-20", ["R²/(1 − R²) = F(k − 1)/(n − k).",
                           f"= 66.7365 × 3/16 = {dec(r20, 3)}.",
                           f"R² = {dec(r20, 3)}/{dec(1 + r20, 3)} = {dec(r20 / (1 + r20), 3)}."], L="D")

# ---- regression-t4: R^2, adjusted R^2, model comparison ----
adj = lambda r2, n, k: 1 - (1 - r2) * (n - 1) / (n - k)
check("regression-t4-m-01", abs(adj(0.55, 50, 5) - 0.51) < 1e-9)
add("regression-t4-m-01", ["R̄² = 1 − (1 − R²)(n − 1)/(n − k).",
                           "= 1 − 0.45 × 49/45 = 1 − 0.49.",
                           "= 0.51."], L="B")

add("regression-t4-m-02", ["OLS can set the new coefficient to 0, so RSS cannot rise.",
                           "So R² stays or rises.",
                           "Adjusted R² can fall."], L="D")

add("regression-t4-m-03", ["R̄² < 0 when R² < (k − 1)/(n − 1).",
                           "So it can be negative.",
                           "It can never exceed 1."], L="B")

add("regression-t4-m-04", ["High R²: the regressors jointly explain y.",
                           "Small t's: each standard error is inflated.",
                           "That is multicollinearity."], L="C")

add("regression-t4-m-05", ["R² = 1 − RSS/TSS with 0 ≤ RSS ≤ TSS (intercept present).",
                           "So 0 ≤ R² ≤ 1.",
                           "So B."], L="B")

check("regression-t4-m-06", abs(adj(0.6, 5, 2) - 0.4667) < 5e-5)
add("regression-t4-m-06", ["R̄² = 1 − 0.4 × 4/3.",
                           "= 1 − 0.5333.",
                           "= 0.47."], L="C")

add("regression-t4-m-07", ["R̄² = 1 − s²/s_y², so it rises exactly when s² falls.",
                           "Adding one regressor lowers s² exactly when t² > 1.",
                           "So |t| > 1."], L="D")

check("regression-t4-m-08", abs(adj(0.10, 20, 6) + 0.2214) < 5e-5)
add("regression-t4-m-08", ["R̄² = 1 − 0.9 × 19/14.",
                           "= 1 − 1.2214.",
                           "= −0.22 (R² is below (k − 1)/(n − 1) = 0.263)."], L="A")

f9b = ((9000 - 5344) / 2) / (5344 / 16)
check("regression-t4-m-09", abs(f9b - 5.47) < 0.005)
add("regression-t4-m-09", ["F = [(RSS_R − RSS_F)/q]/[RSS_F/(n − k)].",
                           "= (3656/2)/(5344/16) = 1828/334.",
                           f"= {dec(f9b, 2)}."], L="B")

check("regression-t4-m-10", log(8) > 2 > log(7))
add("regression-t4-m-10", ["AIC: 2 per parameter; BIC: ln n per parameter.",
                           f"ln 7 = {dec(log(7), 3)} < 2 < ln 8 = {dec(log(8), 3)}.",
                           "So BIC's penalty is larger once n ≥ 8."], L="C")

M("regression-t4-m-11", "Tool: R² never falls with more regressors; R̄² ≤ R² and can be negative; R² compares only the same y.",
  {"C": "different dependent variables"})

add("regression-t4-m-12", ["No intercept: software uses Σy² as the total.",
                           "With an intercept: Σ(y − ȳ)².",
                           "Different denominators: not comparable."], L="D")

r13 = 1 - (5344 / 16) / (72214 / 19)
check("regression-t4-m-13", abs(r13 - 0.9121) < 5e-5)
add("regression-t4-m-13", ["R̄² = 1 − (RSS/(n − k))/(TSS/(n − 1)).",
                           f"= 1 − 334/{dec(72214 / 19, 1)}.",
                           f"= {dec(r13, 2)}."], L="D")

add("regression-t4-m-14", ["Cp estimates the standardised total error of a subset.",
                           "With little bias, E(Cp) ≈ p.",
                           "So A."], L="A")

add("regression-t4-m-15", ["Smaller AIC is better.",
                           "119.76 < 126.19.",
                           "AIC works for non-nested models with the same y."], L="C")

M("regression-t4-m-16", "Tool: nested F needs nesting; AIC and BIC compare any models with the same y.",
  {"C": "R² always prefers the bigger model", "D": "ln n > 2 penalises more"})

cp17 = 9000 / 334 - (20 - 4)
check("regression-t4-m-17", abs(cp17 - 10.95) < 0.005)
add("regression-t4-m-17", ["Cp = RSS_p/σ̂² − (n − 2p).",
                           f"= 9000/334 − 16 = {dec(9000 / 334, 2)} − 16.",
                           f"= {dec(cp17, 2)}, far above p = 2: bias."], L="A")

check("regression-t4-m-18", abs(adj(0.01, 1000, 2) - 0.0090) < 5e-5)
add("regression-t4-m-18", ["R̄² = 1 − 0.99 × 999/998.",
                           "= 1 − 0.99099.",
                           "= 0.0090."], L="B")

add("regression-t4-m-19", ["Difference = 126.19 − 119.76.",
                           "= 6.43.",
                           "Above about 6: strong support for the lower AIC."], L="A")

y20 = np.array([10, 12, 13, 15, 16.0])
x20 = np.arange(1, 6.0)
b20 = (x20 @ y20) / (x20 @ x20)
r20b = 1 - ((y20 - b20 * x20) ** 2).sum() / ((y20 - y20.mean()) ** 2).sum()
check("regression-t4-m-20", abs(b20 - 3.8727) < 5e-5 and abs(r20b + 2.03) < 0.005)
add("regression-t4-m-20", [f"Through the origin: RSS = {dec(((y20 - b20 * x20) ** 2).sum(), 2)}.",
                           f"About the mean: TSS = {dec(((y20 - y20.mean()) ** 2).sum(), 1)}.",
                           f"R² = 1 − RSS/TSS = {dec(r20b, 2)}: worse than a flat line."], L="D")

# ---- regression-t5: multicollinearity ----
add("regression-t5-m-01", ["No Gauss–Markov assumption is broken.",
                           "So OLS stays unbiased.",
                           "The other three are variance symptoms."], L="D")

add("regression-t5-m-02", ["The data fix the combined effect, not the split.",
                           "So individual coefficients are imprecise.",
                           "R², F and in-pattern prediction are fine."], L="A")

add("regression-t5-m-03", ["Rotate to the eigenvectors of X′X: uncorrelated components.",
                           "Drop or shrink the small-eigenvalue ones.",
                           "So B."], L="B")

add("regression-t5-m-04", ["VIF = 1/(1 − R_j²).",
                           "= 1/0.25 = 4.",
                           "So C."], L="C")

add("regression-t5-m-05", ["R_j² from regressing x_j on the others.",
                           "VIF_j = 1/(1 − R_j²).",
                           "So D."], L="D")

add("regression-t5-m-06", ["Exact dependence: X is rank-deficient.",
                           "X′X is singular: infinitely many solutions.",
                           "So A."], L="A")

check("regression-t5-m-07", abs(1 / (1 - 0.81) - 5.26) < 0.005)
add("regression-t5-m-07", ["Two regressors: R_j² = r² = 0.81.",
                           "VIF = 1/0.19.",
                           f"= {dec(1 / 0.19, 2)}."], L="D")

check("regression-t5-m-08", abs(sqrt(20) - 4.47) < 0.005)
add("regression-t5-m-08", ["Variance × VIF; standard error × √VIF.",
                           f"√20 = {dec(sqrt(20), 2)}.",
                           "So B."], L="B")

add("regression-t5-m-09", ["High R² and F, but every t small.",
                           "That is the collinearity pattern.",
                           "So D."], L="D")

M("regression-t5-m-10", "Tool: collinearity inflates variances but keeps OLS unbiased; in-pattern prediction stays precise.",
  {"C": "prediction along the pattern is well determined", "D": "unbiasedness survives"})

add("regression-t5-m-11", ["VIF uses the regression on all the others together.",
                           "x₃ = x₁ + x₂ + 0.1ε: max pairwise r 0.705, VIF 201.",
                           "So B."], L="B")

check("regression-t5-m-12", abs(1.9 / 0.1 - 19) < 1e-9)
add("regression-t5-m-12", ["Var ratio = (1 + r)/(1 − r) for (1, −1) against (1, 1).",
                           "= 1.9/0.1.",
                           "= 19."], L="C")

add("regression-t5-m-13", ["Omitted correlated variable: bias β₂δ.",
                           "The others leave OLS unbiased.",
                           "So C."], L="C")

check("regression-t5-m-14", sqrt(100 / 0.04) == 50)
add("regression-t5-m-14", ["Condition index = √(λ_max/λ_min).",
                           "= √(100/0.04) = √2500.",
                           "= 50, above the warning level 30."], L="A")

add("regression-t5-m-15", ["Ridge adds λ to the diagonal of X′X.",
                           "It shrinks the coefficients: some bias, much less variance.",
                           "So A."], L="A")

M("regression-t5-m-16", "Tool: PCR uses orthogonal components; ridge is biased; keeping every component gives OLS back.",
  {"C": "all components reproduce OLS", "D": "dropping components can bias it"})

check("regression-t5-m-17", abs(2 + 2.0101 - 4.0101) < 1e-12)
add("regression-t5-m-17", ["E|b|² = |β|² + σ² tr[(X′X)⁻¹].",
                           "= 2 + 2.0101.",
                           "= 4.01."], L="A")

r2_18 = 2 / 2.01
check("regression-t5-m-18", abs(1 / (1 - r2_18) - 201) < 1e-6)
add("regression-t5-m-18", ["Var(x₃) = 1 + 1 + 0.01 = 2.01; explained by x₁, x₂: 2.",
                           f"R² = 2/2.01 = {dec(r2_18, 4)}.",
                           "VIF = 1/(1 − R²) = 201."], L="B")

check("regression-t5-m-19", abs(2 * 0.005 ** 2 + 0.5100 - 0.51) < 0.001)
add("regression-t5-m-19", ["MSE = bias² + variance.",
                           "= 2 × 0.005² + 0.5100 = 0.00005 + 0.51.",
                           "≈ 0.51, down from 2.01."], L="B")

add("regression-t5-m-20", ["Rows (1, x, 2x): the model sees (β₁ + 2β₂)x only.",
                           "So β₁ + 2β₂ is in the row space.",
                           "Neither coefficient alone is."], L="C")


# ---- regression t6–t15 (mastery) ----
# batch 8: regression t6 to t15

def dw(e):
    return sum((e[k] - e[k - 1]) ** 2 for k in range(1, len(e))) / sum(x * x for x in e)


# t6 autocorrelation
add("regression-t6-m-01", ["Autocorrelation = covariance between errors at different times.",
                           "Non-constant variance is heteroscedasticity, a different problem.",
                           "So A."], L="A")
add("regression-t6-m-02", ["AR(1) errors: today's error = ρ × yesterday's error + fresh shock.",
                           "uₜ = ρuₜ₋₁ + εₜ.",
                           "So A."], L="A")
add("regression-t6-m-03", ["ρ > 0: an error tends to keep its sign next period.",
                           "That gives runs of residuals with the same sign.",
                           "So A."], L="A")
add("regression-t6-m-04", ["DW ≈ 2(1 − r̂₁) and −1 ≤ r̂₁ ≤ 1.",
                           "So DW runs from 0 (r̂₁ = 1) to 4 (r̂₁ = −1).",
                           "So A."], L="A")
check("regression-t6-m-05", 1 - 2 / 2 == 0)
add("regression-t6-m-05", ["r̂₁ ≈ 1 − DW/2.", "= 1 − 2/2.", "= 0."], L="A")
add("regression-t6-m-06", ["DW ≈ 2(1 − r̂₁); DW near 0 means r̂₁ near 1.",
                           "That is positive first-order autocorrelation.",
                           "So B."], L="B")
add("regression-t6-m-07", ["DW = Σ(eₜ − eₜ₋₁)² ÷ Σeₜ².",
                           "Numerator: squared adjacent differences, from t = 2.",
                           "So B."], L="B")
add("regression-t6-m-08", ["Expand Σ(eₜ − eₜ₋₁)² ≈ 2Σeₜ² − 2Σeₜeₜ₋₁.",
                           "Divide by Σeₜ²: DW ≈ 2(1 − r̂₁).",
                           "So B."], L="B")
check("regression-t6-m-09", abs(1 - 1.4 / 2 - 0.3) < 1e-12)
add("regression-t6-m-09", ["r̂₁ ≈ 1 − DW/2.", "= 1 − 0.7.", "= 0.3, positive autocorrelation."], L="B")
M("regression-t6-m-10", "Tool: DW ≈ 2(1 − r̂₁), between 0 and 4; it targets serial correlation only.",
  {"D": "DW tests serial correlation, not heteroscedasticity"})
add("regression-t6-m-11", ["d < dL: inside the lower rejection region.",
                           "Reject H₀ in favour of positive autocorrelation.",
                           "So C."], L="C")
check("regression-t6-m-12", 1.10 < 1.25 < 1.40)
add("regression-t6-m-12", ["Rule: d < dL reject; d > dU do not reject; between: inconclusive.",
                           "1.10 < 1.25 < 1.40.",
                           "Inconclusive."], L="C")
add("regression-t6-m-13", ["A lagged dependent variable biases DW towards 2.",
                           "Use Durbin's h or Breusch–Godfrey instead.",
                           "So C."], L="C")
M("regression-t6-m-14", "Tool: autocorrelation is across time, heteroscedasticity is across variance; both spoil the usual OLS standard errors.",
  {"C": "they are different assumptions"})
add("regression-t6-m-15", ["White, Breusch–Pagan and Levene are variance tests.",
                           "Breusch–Godfrey LM tests serial correlation up to order p.",
                           "So C."], L="C")
check("regression-t6-m-16", dw([1, 2, 1, 0]) == 0.5)
add("regression-t6-m-16", ["Differences: 1, −1, −1; squares sum to 3.",
                           "Σe² = 1 + 4 + 1 + 0 = 6.",
                           "DW = 3/6 = 0.5."], L="D")
check("regression-t6-m-17", abs(1 - 3.2 / 2 + 0.6) < 1e-12)
add("regression-t6-m-17", ["r̂₁ ≈ 1 − DW/2.", "= 1 − 1.6.", "= −0.6, negative autocorrelation."], L="D")
check("regression-t6-m-18", abs(2 * (1 - 0.65) - 0.7) < 1e-12)
add("regression-t6-m-18", ["DW ≈ 2(1 − r̂₁).", "= 2 × 0.35.", "= 0.70."], L="D")
check("regression-t6-m-19", dw([1, 2, 1, 0]) == 0.5)
add("regression-t6-m-19", ["Adjacent differences 1, −1, −1: numerator 3.",
                           "Σe² = 6.",
                           "DW = 3/6 = 0.50."], L="D")
add("regression-t6-m-20", ["Lagged y and order 2: plain DW fails on both counts.",
                           "Breusch–Godfrey handles both.",
                           "So D."], L="D")

# t7 heteroscedasticity and GLS
add("regression-t7-m-01", ["Heteroscedasticity: Var(uᵢ|X) changes across observations.",
                           "So A."], L="A")
add("regression-t7-m-02", ["Homoscedastic: Var(uᵢ|X) = σ² for every i.",
                           "So B."], L="B")
add("regression-t7-m-03", ["Unbiasedness needs E(u|X) = 0, not constant variance.",
                           "So OLS stays unbiased and consistent; only its standard errors suffer.",
                           "So C."], L="C")
add("regression-t7-m-04", ["Var(β̂|X) = (X′X)⁻¹X′(σ²I)X(X′X)⁻¹.",
                           "= σ²(X′X)⁻¹.",
                           "So B."], L="B")
check("regression-t7-m-05", 1 / 4 == 0.25)
add("regression-t7-m-05", ["WLS weight ∝ 1/variance multiplier.", "= 1/4.", "= 0.25."], L="C")
add("regression-t7-m-06", ["Non-constant variance breaks homoscedasticity.",
                           "So A."], L="A")
add("regression-t7-m-07", ["The bias of the usual SE depends on how the variance moves with X.",
                           "It can be too large or too small.",
                           "So D."], L="D")
add("regression-t7-m-08", ["Robust (White) SE: same β̂, new sandwich covariance.",
                           "So D."], L="D")
check("regression-t7-m-09", abs(80 * 0.12 - 9.6) < 1e-12)
add("regression-t7-m-09", ["LM = nR² of the auxiliary regression.", "= 80 × 0.12.", "= 9.6."], L="B")
M("regression-t7-m-10", "Tool: heteroscedasticity leaves β̂ unbiased; it breaks the usual SE; robust SE change only the SE.",
  {"B": "exogeneity still holds, so OLS stays unbiased", "D": "robust SE leave β̂ unchanged"})
add("regression-t7-m-11", ["GLS: β̂ = (X′Ω⁻¹X)⁻¹X′Ω⁻¹y.",
                           "It weights by the inverse covariance Ω⁻¹.",
                           "So D."], L="D")
check("regression-t7-m-12", abs(1 / sqrt(9) - 0.3333) < 1e-4)
add("regression-t7-m-12", ["Divide row i by √hᵢ.", "√9 = 3.", "Multiplier = 1/3."], L="C")
add("regression-t7-m-13", ["WLS minimises Σ eᵢ²/σᵢ².",
                           "Weights ∝ 1/σᵢ².",
                           "So D."], L="D")
M("regression-t7-m-14", "Tool: plots suggest, BP and White test; no plot proves the exact variance function.",
  {"D": "a plot cannot prove the exact function"})
add("regression-t7-m-15", ["GLS needs Ω known.",
                           "FGLS first estimates Ω, then weights.",
                           "So D."], L="D")
b16 = (2 / 1 + 4 / 4) / (1 / 1 + 1 / 4)
check("regression-t7-m-16", abs(b16 - 2.4) < 1e-12)
add("regression-t7-m-16", ["Common β with weights 1/σᵢ² = 1 and 1/4.",
                           "β̂ = (2 + 4/4)/(1 + 1/4) = 3/1.25.",
                           "= 2.4."], L="A")
add("regression-t7-m-17", ["Var(u) = σ²H: σ² cancels in (X′Ω⁻¹X)⁻¹X′Ω⁻¹y.",
                           "β̂ = (X′H⁻¹X)⁻¹X′H⁻¹y.",
                           "So B."], L="B")
check("regression-t7-m-18", abs(60 * 0.15 - 9) < 1e-12)
add("regression-t7-m-18", ["LM = nR².", "= 60 × 0.15 = 9.", "Compare with χ² on 3 df."], L="B")
check("regression-t7-m-19", abs(b16 - 2.4) < 1e-12)
add("regression-t7-m-19", ["X′Ω⁻¹y = 2 + 4/4 = 3.",
                           "X′Ω⁻¹X = 1 + 1/4 = 5/4.",
                           "β̂ = 3 ÷ 5/4 = 2.4."], L="C")
add("regression-t7-m-20", ["FGLS weights are estimated, so they can be wrong.",
                           "Check the variance model and how sensitive the results are.",
                           "So C."], L="C")

# t8 endogeneity and IV
add("regression-t8-m-01", ["Endogenous: Cov(X, u) ≠ 0.", "So A."], L="A")
add("regression-t8-m-02", ["Exogeneity: E(u|X) = 0.", "So B."], L="B")
add("regression-t8-m-03", ["Relevance: Z must move X (nonzero first stage).", "So C."], L="C")
check("regression-t8-m-04", 3 / 1.5 == 2)
add("regression-t8-m-04", ["β̂_IV = Cov(Z, Y)/Cov(Z, X).", "= 3/1.5.", "= 2."], L="D")
add("regression-t8-m-05", ["Exclusion: Z reaches Y only through X, and Cov(Z, u) = 0.", "So A."], L="A")
add("regression-t8-m-06", ["The first stage shows Z predicts X: relevance.",
                           "It says nothing about exclusion.", "So B."], L="B")
add("regression-t8-m-07", ["Cov(X, Y)/Var(X) with Y = βX + u.",
                           "= β + Cov(X, u)/Var(X).", "So C."], L="C")
check("regression-t8-m-08", 2 + 0.8 / 2 == 2.4)
add("regression-t8-m-08", ["plim b = β + Cov(X, u)/Var(X).", "= 2 + 0.8/2.", "= 2.4."], L="D")
add("regression-t8-m-09", ["Strong first stage: relevant.",
                           "Direct effect on Y: breaks exclusion.", "So A."], L="A")
add("regression-t8-m-10", ["Wald = (ȳ₁ − ȳ₀)/(x̄₁ − x̄₀).",
                           "Outcome difference over treatment-rate difference.", "So B."], L="B")
check("regression-t8-m-11", abs(0.9 / 0.3 - 3) < 1e-12)
add("regression-t8-m-11", ["Wald = ΔY/ΔX.", "= 0.9/0.3.", "= 3."], L="C")
add("regression-t8-m-12", ["Weak: Z predicts X only a little.",
                           "IV estimates become unstable; inference unreliable.", "So D."], L="D")
add("regression-t8-m-13", ["Overidentified: more excluded instruments than endogenous regressors.",
                           "Then a J (Sargan) test is possible.", "So A."], L="A")
M("regression-t8-m-14", "Tool: relevance (Z predicts X) and exclusion (no direct Z → Y path) are separate conditions.",
  {"B": "relevance cannot prove exclusion"})
add("regression-t8-m-15", ["Bias = Cov(X, u)/Var(X), and Var(X) > 0.",
                           "Negative covariance pushes plim below β.", "So C."], L="C")
check("regression-t8-m-16", abs(1.2 / 0.4 - 3) < 1e-12)
add("regression-t8-m-16", ["IV = reduced form ÷ first stage.", "= 1.2/0.4.", "= 3."], L="D")
check("regression-t8-m-17", abs(0.48 / 0.08 - 6) < 1e-12)
add("regression-t8-m-17", ["IV = Cov(Z, Y)/Cov(Z, X).", "= 0.48/0.08.", "= 6."], L="A")
M("regression-t8-m-18", "Tool: the F statistic speaks to relevance; exclusion is an assumption no test proves.",
  {"B": "first-stage F says nothing about exclusion"})
add("regression-t8-m-19", ["Heterogeneous effects: Wald gives the LATE for compliers.",
                           "Needs independence, exclusion, relevance and monotonicity.", "So C."], L="C")
check("regression-t8-m-20", abs(0.72 / 0.24 - 3) < 1e-12)
add("regression-t8-m-20", ["IV = reduced form ÷ first stage.", "= 0.72/0.24.", "= 3."], L="D")

# t9 identification
add("regression-t9-m-01", ["Structural equation: a behavioural relation (demand, supply).", "So A."], L="A")
add("regression-t9-m-02", ["Reduced form: each endogenous variable on all exogenous variables.", "So B."], L="B")
add("regression-t9-m-03", ["Price is set jointly by demand and supply.", "So it is endogenous: C."], L="C")
add("regression-t9-m-04", ["Order rule: excluded exogenous k vs endogenous RHS m.",
                           "k = 2 > m = 1.", "Overidentified."], L="D")
add("regression-t9-m-05", ["Order condition: count excluded exogenous variables against endogenous RHS variables.",
                           "So A."], L="A")
add("regression-t9-m-06", ["Order is a count: necessary, not sufficient.",
                           "Rank decides.", "So B."], L="B")
add("regression-t9-m-07", ["k < m: too few excluded exogenous variables.", "Underidentified: C."], L="C")
add("regression-t9-m-08", ["k = m = 2.", "Exactly identified by order; rank still to check.", "So D."], L="D")
add("regression-t9-m-09", ["Rank: the relevant coefficient columns must be linearly independent.", "So A."], L="A")
add("regression-t9-m-10", ["Proportional columns point the same way.", "Rank 1.", "So B."], L="B")
check("regression-t9-m-11", 2 * 2 - 4 * 1 == 0)
add("regression-t9-m-11", ["det = 2·2 − 4·1 = 0, so rank < 2.",
                           "Column 2 = 2 × column 1, nonzero.", "Rank 1."], L="C")
add("regression-t9-m-12", ["k > m and rank holds.", "Overidentified: D."], L="D")
add("regression-t9-m-13", ["W must be excluded from demand but shift supply.",
                           "That moves price along the demand curve.", "So A."], L="A")
M("regression-t9-m-14", "Tool: order (count) is necessary only; rank decides.",
  {"B": "order is necessary, not sufficient"})
add("regression-t9-m-15", ["k = m and full rank.", "Exactly identified: C."], L="C")
check("regression-t9-m-16", 2 + 1 == 3)
add("regression-t9-m-16", ["10 − 2P + 3Y + u_d = 2 + P + 4W + u_s.",
                           "Move P: 3P = 8 + 3Y − 4W + u_d − u_s.", "Denominator 3."], L="D")
add("regression-t9-m-17", ["3P = 8 + 3Y − 4W + u_d − u_s.",
                           "Divide by 3.", "Coefficient on W: −4/3."], L="A")
M("regression-t9-m-18", "Tool: the order count is necessary; proportional columns have rank one, not two.",
  {"B": "proportional columns have rank one"})
add("regression-t9-m-19", ["Rank fails: not enough independent variation.", "Underidentified: C."], L="C")
add("regression-t9-m-20", ["3P = 8 + 3Y − 4W + …", "Divide by 3.", "Coefficient on Y: 1."], L="D")

# t10 2SLS
add("regression-t10-m-01", ["Stage 1: each endogenous regressor on all of Z.", "So A."], L="A")
add("regression-t10-m-02", ["Z = included exogenous controls + excluded instruments.", "So B."], L="B")
add("regression-t10-m-03", ["Stage 2: Y on the controls and the fitted endogenous regressors.", "So C."], L="C")
check("regression-t10-m-04", 3 / 1.5 == 2)
add("regression-t10-m-04", ["Just identified: 2SLS = reduced form ÷ first stage.", "= 3/1.5.", "= 2."], L="D")
add("regression-t10-m-05", ["Projection onto col(Z): P_Z = Z(Z′Z)⁻¹Z′.", "So A."], L="A")
add("regression-t10-m-06", ["One instrument, one endogenous regressor.", "2SLS = the IV/Wald ratio.", "So B."], L="B")
add("regression-t10-m-07", ["Replace X by P_ZX in OLS.", "β̂ = (X′P_ZX)⁻¹X′P_ZY.", "So C."], L="C")
Z, X, Y = [-1, 0, 1], [1, 2, 4], [2, 5, 8]
def sxy(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    return sum((p - ma) * (q - mb) for p, q in zip(a, b))
check("regression-t10-m-08", abs(sxy(Z, X) / sxy(Z, Z) - 1.5) < 1e-12)
add("regression-t10-m-08", [f"S_ZX = {fr(sxy(Z, X))}; S_ZZ = {fr(sxy(Z, Z))}.",
                            "Slope = 3/2.", "= 1.5."], L="D")
add("regression-t10-m-09", ["Included controls instrument themselves.", "Keep W in Z.", "So A."], L="A")
add("regression-t10-m-10", ["X̂ keeps only the part of X driven by Z.",
                            "That part is clean of u.", "So B."], L="B")
check("regression-t10-m-11", abs(sxy(Z, Y) / sxy(Z, Z) - 3) < 1e-12)
add("regression-t10-m-11", [f"S_ZY = {fr(sxy(Z, Y))}; S_ZZ = 2.", "Slope = 6/2.", "= 3."], L="C")
add("regression-t10-m-12", ["Stage-2 residuals use X̂, not X.",
                            "So the naive SE are wrong; use the 2SLS formula.", "So D."], L="D")
add("regression-t10-m-13", ["Every endogenous regressor uses the same full Z.", "So A."], L="A")
M("regression-t10-m-14", "Tool: Z holds controls plus excluded instruments; stage 2 uses fitted values.",
  {"B": "included controls also belong in Z"})
add("regression-t10-m-15", ["Weak instruments: 2SLS imprecise and biased towards OLS.", "So C."], L="C")
check("regression-t10-m-16", 3 / 1.5 == 2)
add("regression-t10-m-16", ["2SLS = 3 ÷ 1.5.", "= 2.", "Check: 2 × 1.5 = 3."], L="D")
check("regression-t10-m-17", abs(0.84 / 0.28 - 3) < 1e-12)
add("regression-t10-m-17", ["2SLS = reduced form ÷ first stage.", "= 0.84/0.28.", "= 3."], L="A")
M("regression-t10-m-18", "Tool: P_Z is symmetric and idempotent; it projects onto col(Z).",
  {"B": "P_Z P_Z = P_Z, so it is idempotent"})
add("regression-t10-m-19", ["Homoscedastic 2SLS covariance: σ²(X′P_ZX)⁻¹.", "So C."], L="C")
check("regression-t10-m-20", abs(3 / 1.5 - 2) < 1e-12)
add("regression-t10-m-20", ["3 ÷ 3/2 = 3 × 2/3.", "= 2."], L="D")

# t11 dummies
add("regression-t11-m-01", ["Indicator: 1 in the category, 0 outside.", "So A."], L="A")
add("regression-t11-m-02", ["k categories with an intercept: k − 1 dummies.", "So B."], L="B")
add("regression-t11-m-03", ["The omitted category is the reference group.", "So C."], L="C")
add("regression-t11-m-04", ["k − 1 rule.", "5 − 1.", "= 4."], L="D")
add("regression-t11-m-05", ["All k dummies sum to the intercept column.",
                            "Exact multicollinearity: the dummy trap.", "So A."], L="A")
add("regression-t11-m-06", ["No interaction: the dummy shifts the intercept.", "So B."], L="B")
add("regression-t11-m-07", ["D = 1: y = (β₀ + δ) + (β₁ + γ)x.", "Slope β₁ + γ.", "So C."], L="C")
add("regression-t11-m-08", ["12 months, intercept: 12 − 1.", "= 11."], L="D")
add("regression-t11-m-09", ["Group 1 minus group 0 at x:", "(β₀ + δ + (β₁ + γ)x) − (β₀ + β₁x).", "= δ + γx."], L="A")
add("regression-t11-m-10", ["Reference category: every included dummy = 0.", "So B."], L="B")
check("regression-t11-m-11", 10 + 3 == 13)
add("regression-t11-m-11", ["Group intercept = baseline + dummy coefficient.", "= 10 + 3.", "= 13."], L="C")
add("regression-t11-m-12", ["Recoding the reference only reparameterises.",
                            "Coefficients change; fitted values do not.", "So D."], L="D")
check("regression-t11-m-13", 2 - 0.5 == 1.5)
add("regression-t11-m-13", ["D = 1 slope = 2 + (−0.5).", "= 1.5."], L="A")
M("regression-t11-m-14", "Tool: k − 1 dummies; the reference group lives in the intercept.",
  {"B": "the reference group is carried by the intercept"})
add("regression-t11-m-15", ["γ is the slope difference between the groups.", "So C."], L="C")
check("regression-t11-m-16", abs(100 * (exp(0.2) - 1) - 22.14) < 0.005)
add("regression-t11-m-16", ["Exact effect = 100(e^β − 1)%.",
                            f"e^0.2 = {dec(exp(0.2), 4)}.", "≈ 22.14%."], L="D")
check("regression-t11-m-17", 5 + 3 + (2 - 0.5) * 4 == 14)
add("regression-t11-m-17", ["D = 1: y = (5 + 3) + (2 − 0.5)x = 8 + 1.5x.", "At x = 4: 8 + 6.", "= 14."], L="A")
M("regression-t11-m-18", "Tool: with an interaction, the group gap δ + γx depends on x; δ is the gap at x = 0.",
  {"B": "δ is the gap only at x = 0"})
add("regression-t11-m-19", ["log y shifts by β: y multiplies by e^β.",
                            "Exact % difference = 100(e^β − 1).", "So C."], L="C")
add("regression-t11-m-20", ["Gap = 14 − 13.", "= 1 (= δ + γ·4 = 3 − 2)."], L="D")

# t12 logistic
def logistic(e):
    return 1 / (1 + exp(-e))
add("regression-t12-m-01", ["log[p/(1 − p)] = η = Xβ.", "Linear in the log-odds.", "So A."], L="A")
add("regression-t12-m-02", ["p = 1/(1 + e^(−η)).", "So B."], L="B")
check("regression-t12-m-03", abs(0.75 / 0.25 - 3) < 1e-12)
add("regression-t12-m-03", ["Odds = p/(1 − p).", "= 0.75/0.25.", "= 3."], L="C")
check("regression-t12-m-04", abs(0.8 / 0.2 - 4) < 1e-12)
add("regression-t12-m-04", ["Odds = p/(1 − p).", "= 0.8/0.2.", "= 4."], L="D")
add("regression-t12-m-05", ["Log-odds rise by β per unit x.", "Odds multiply by e^β.", "So A."], L="A")
add("regression-t12-m-06", ["Bernoulli likelihood, maximised.", "So B: maximum likelihood."], L="B")
check("regression-t12-m-07", logistic(0) == 0.5)
add("regression-t12-m-07", ["p = 1/(1 + e⁰).", "= 1/2."], L="C")
add("regression-t12-m-08", ["Odds ratio = e^β.", "e^(ln 2) = 2."], L="D")
add("regression-t12-m-09", ["dp/dη = p(1 − p); dη/dx = β.", "Marginal effect = βp(1 − p).", "So A."], L="A")
add("regression-t12-m-10", ["Odds ratio multiplies the odds, not the probability.", "So B."], L="B")
check("regression-t12-m-11", abs(logistic(1) - 0.7311) < 5e-5)
add("regression-t12-m-11", ["p = 1/(1 + e^(−1)).", f"= 1/{dec(1 + exp(-1), 4)}.", "≈ 0.7311."], L="C")
add("regression-t12-m-12", ["Perfect separation: likelihood keeps rising as |β| → ∞.",
                            "The MLE diverges.", "So D."], L="D")
check("regression-t12-m-13", 2 * 0.5 * 0.5 == 0.5)
add("regression-t12-m-13", ["βp(1 − p).", "= 2 × 0.5 × 0.5.", "= 0.5."], L="A")
M("regression-t12-m-14", "Tool: logit is linear in log-odds; the inverse logit keeps p in (0, 1); fit by ML.",
  {"B": "the inverse logit keeps p inside (0, 1)"})
add("regression-t12-m-15", ["Deviance = −2(ℓ_fitted − ℓ_saturated).", "So C."], L="C")
o16 = 2 * 0.1 / 0.9
check("regression-t12-m-16", abs(o16 / (1 + o16) - 2 / 11) < 1e-12)
add("regression-t12-m-16", ["Odds 0.1/0.9 = 1/9; doubled: 2/9.",
                            "p = o/(1 + o) = (2/9)/(11/9).", "= 2/11 ≈ 0.1818, not 0.20."], L="D")
check("regression-t12-m-17", abs(logistic(-1) - 0.2689) < 5e-5)
add("regression-t12-m-17", ["p = 1/(1 + e¹).", f"= 1/{dec(1 + exp(1), 4)}.", "≈ 0.2689."], L="A")
M("regression-t12-m-18", "Tool: odds = p/(1 − p) range over (0, ∞); an odds ratio multiplies odds, not p.",
  {"B": "odds can exceed one"})
add("regression-t12-m-19", ["LR = 2(ℓ_full − ℓ_restricted) ≥ 0.", "So C."], L="C")
check("regression-t12-m-20", abs(1 * 0.2 * 0.8 - 0.16) < 1e-12)
add("regression-t12-m-20", ["βp(1 − p).", "= 1 × 0.2 × 0.8.", "= 0.16."], L="D")

# t13 restricted regression
add("regression-t13-m-01", ["Linear restrictions: Rβ = r.", "So A."], L="A")
add("regression-t13-m-02", ["Redundant rows add nothing.", "q = rank(R).", "So B."], L="B")
add("regression-t13-m-03", ["Restricted LS: minimise RSS subject to Rβ = r.", "So C."], L="C")
check("regression-t13-m-04", 2 - 0.5 + 3 - 0.5 == 4)
add("regression-t13-m-04", ["Unrestricted sum 2 + 3 = 5; need 4: one too many.",
                            "With X′X = I, split the excess equally: subtract 0.5 each.",
                            "(1.5, 2.5)."], L="D")
add("regression-t13-m-05", ["Restrictions shrink the feasible set.", "Minimum RSS cannot fall.", "So A."], L="A")
add("regression-t13-m-06", ["Numerator df = q.", "So B."], L="B")
add("regression-t13-m-07", ["F = [(RSS_R − RSS_U)/q] ÷ [RSS_U/(n − k)].", "So C."], L="C")
check("regression-t13-m-08", ((24 - 20) / 1) / (20 / 10) == 2)
add("regression-t13-m-08", ["Numerator (24 − 20)/1 = 4.", "Denominator 20/10 = 2.", "F = 2."], L="D")
add("regression-t13-m-09", ["One restriction: F(1, n − k) = t².", "So A."], L="A")
add("regression-t13-m-10", ["Proportional rows: one independent restriction.", "So B."], L="B")
check("regression-t13-m-11", 12 / 2 == 6)
add("regression-t13-m-11", ["(RSS_R − RSS_U)/q.", "= 12/2.", "= 6."], L="C")
add("regression-t13-m-12", ["Stochastic: r = Rβ + v with Var(v) given.", "So D."], L="D")
check("regression-t13-m-13", 100 / 20 == 5)
add("regression-t13-m-13", ["RSS_U/(n − k).", "= 100/20.", "= 5."], L="A")
M("regression-t13-m-14", "Tool: RSS_R ≥ RSS_U; q = rank(R); one restriction gives F = t².",
  {"B": "only independent rows count: q = rank(R)"})
add("regression-t13-m-15", ["Denominator: unrestricted residual mean square.", "df = n − k.", "So C."], L="C")
check("regression-t13-m-16", ((112 - 100) / 2) / (100 / 20) == 1.2)
add("regression-t13-m-16", ["Numerator 12/2 = 6.", "Denominator 100/20 = 5.", "F = 1.2."], L="D")
add("regression-t13-m-17", ["Restricted pair (1.5, 2.5).", "β₁,R = 1.5."], L="A")
M("regression-t13-m-18", "Tool: exact restrictions fix Rβ = r; stochastic ones allow a random deviation with known covariance.",
  {"B": "stochastic restrictions carry an error term"})
add("regression-t13-m-19", ["Large F: RSS rises a lot when the restrictions are imposed.",
                            "The restricted model loses fit.", "So C."], L="C")
check("regression-t13-m-20", 2.5 ** 2 == 6.25)
add("regression-t13-m-20", ["F = t².", "= 2.5².", "= 6.25."], L="D")

# t14 errors in variables
add("regression-t14-m-01", ["Classical: observed = true + noise.", "W = X + v.", "So A."], L="A")
add("regression-t14-m-02", ["λ = signal/total.", "= Var(X)/[Var(X) + Var(v)].", "So B."], L="B")
add("regression-t14-m-03", ["plim b = λβ with 0 < λ < 1.", "Attenuated towards zero.", "So C."], L="C")
check("regression-t14-m-04", 9 / 12 == 0.75)
add("regression-t14-m-04", ["λ = 9/(9 + 3).", "= 9/12.", "= 0.75."], L="D")
add("regression-t14-m-05", ["Error in Y joins the disturbance.",
                            "Cov(X, Y) unchanged: no bias, only more noise.", "So A."], L="A")
add("regression-t14-m-06", ["Berkson: true = assigned + deviation.", "X = W + v.", "So B."], L="B")
add("regression-t14-m-07", ["plim b = λβ.", "So C."], L="C")
check("regression-t14-m-08", 4 / 5 == 0.8)
add("regression-t14-m-08", ["λ = 4/(4 + 1).", "= 0.8."], L="D")
check("regression-t14-m-09", abs(0.8 * 3 - 2.4) < 1e-12)
add("regression-t14-m-09", ["λβ.", "= 0.8 × 3.", "= 2.4."], L="A")
add("regression-t14-m-10", ["Var(v) = 0: λ = Var(X)/Var(X).", "= 1."], L="B")
check("regression-t14-m-11", 0.5 * 2 == 1)
add("regression-t14-m-11", ["λβ.", "= 0.5 × 2.", "= 1."], L="C")
add("regression-t14-m-12", ["Z must track true X.",
                            "And be uncorrelated with v and u.", "So D."], L="D")
check("regression-t14-m-13", 16 / 20 == 0.8)
add("regression-t14-m-13", ["λ = 16/(16 + 4).", "= 16/20.", "= 0.8."], L="A")
M("regression-t14-m-14", "Tool: error in X attenuates; independent error in Y only adds noise.",
  {"B": "independent error in Y leaves the slope unbiased"})
add("regression-t14-m-15", ["Correlated regressors spread the bias.",
                            "Several coefficients can be biased.", "So C."], L="C")
add("regression-t14-m-16", ["Cov(X, Y + e) = Cov(X, Y).", "Slope unchanged.", "= 2."], L="D")
check("regression-t14-m-17", 5 / 20 * -4 == -1)
add("regression-t14-m-17", ["λ = 5/(5 + 15) = 0.25.", "λβ = 0.25 × (−4).", "= −1."], L="A")
M("regression-t14-m-18", "Tool: classical W = X + v; Berkson X = W + v; their bias formulas differ.",
  {"B": "Berkson is X = W + v"})
add("regression-t14-m-19", ["The instrument must avoid both u and v.", "So C."], L="C")
check("regression-t14-m-20", 1.5 / 0.75 == 2)
add("regression-t14-m-20", ["β = b_naive/λ.", "= 1.5/0.75.", "= 2."], L="D")

# t15 k-class
def kc(k, xy=20, xmy=5, xx=10, xmx=4):
    return (xy - k * xmy) / (xx - k * xmx)
add("regression-t15-m-01", ["M_Z removes the projection onto Z.", "M_Z = I − P_Z.", "So A."], L="A")
add("regression-t15-m-02", ["β̂(κ) = [X′(I − κM_Z)X]⁻¹X′(I − κM_Z)Y.",
                            "κ = 0: (X′X)⁻¹X′Y, OLS.", "So B."], L="B")
add("regression-t15-m-03", ["κ = 1: I − M_Z = P_Z.", "That is 2SLS.", "So C."], L="C")
check("regression-t15-m-04", kc(0) == 2)
add("regression-t15-m-04", ["κ = 0: X′Y/X′X.", "= 20/10.", "= 2."], L="D")
add("regression-t15-m-05", ["κ picks a member of the estimator family.", "It is not a count.", "So A."], L="A")
add("regression-t15-m-06", ["LIML is k-class with κ from the smallest eigenvalue (likelihood).", "So B."], L="B")
add("regression-t15-m-07", ["M_Z = I − P_Z.", "So I − M_Z = P_Z.", "So C."], L="C")
check("regression-t15-m-08", kc(1) == 2.5)
add("regression-t15-m-08", ["κ = 1: numerator 20 − 5 = 15.", "Denominator 10 − 4 = 6.", "15/6 = 2.5."], L="D")
add("regression-t15-m-09", ["κ = 1: I − M_Z = P_Z appears.", "So A."], L="A")
add("regression-t15-m-10", ["Fuller: LIML with a finite-sample correction to κ.", "So B."], L="B")
check("regression-t15-m-11", 20 - 0.5 * 5 == 17.5)
add("regression-t15-m-11", ["X′Y − κX′M_ZY.", "= 20 − 0.5 × 5.", "= 17.5."], L="C")
add("regression-t15-m-12", ["κ = 0 drops the M_Z term.", "OLS: D."], L="D")
check("regression-t15-m-13", 10 - 0.5 * 4 == 8)
add("regression-t15-m-13", ["X′X − κX′M_ZX.", "= 10 − 0.5 × 4.", "= 8."], L="A")
M("regression-t15-m-14", "Tool: κ = 0 gives OLS, κ = 1 gives 2SLS; κ is an estimator parameter.",
  {"B": "κ indexes the estimator, not the regressor count"})
add("regression-t15-m-15", ["M_Z = I − P_Z.", "So C."], L="C")
check("regression-t15-m-16", kc(0.5) == 2.1875)
add("regression-t15-m-16", ["Numerator 17.5; denominator 8.", "17.5/8.", "= 2.1875."], L="D")
check("regression-t15-m-17", abs(kc(1, 18, 4, 8, 2) - 7 / 3) < 1e-12)
add("regression-t15-m-17", ["κ = 1: (18 − 4)/(8 − 2).", "= 14/6.", "= 7/3 ≈ 2.3333."], L="A")
M("regression-t15-m-18", "Tool: LIML picks κ from the likelihood; Fuller tweaks it for small samples; neither fixes invalid instruments.",
  {"B": "no estimator turns an invalid instrument into a valid one"})
add("regression-t15-m-19", ["Estimator choice cannot fix relevance or exclusion.",
                            "LIML and Fuller still need valid instruments.", "So C."], L="C")
check("regression-t15-m-20", kc(0) == 2)
add("regression-t15-m-20", ["κ = 0: X′Y/X′X.", "= 20/10.", "= 2."], L="D")



# batch 9: maths t1 to t8
def rk(A):
    return int(np.linalg.matrix_rank(np.array(A, dtype=float)))


# t1 rank and nullity
A26 = [[2, 6, 4, 2], [3, 7, 4, 2], [4, 8, 4, 2], [5, 9, 4, 2]]
check("ma-t1-m-01", rk(A26) == 2)
add("ma-t1-m-01", ["Subtract each row from the next: every difference is (1, 1, 0, 0).",
                   "So row k = R1 + (k − 1)(1, 1, 0, 0): every row lies in a 2-dimensional span.",
                   "R1 and (1, 1, 0, 0) are independent, so rank = 2."], L="B")
check("ma-t1-m-02", rk([[1, 2], [2, 4]]) == 1)
add("ma-t1-m-02", ["Row 2 = 2 × row 1.", "det = 4 − 4 = 0, and the matrix is not zero.", "Rank 1."], L="C")
check("ma-t1-m-03", all(rk(np.ones((n, n))) == 1 for n in (3, 5, 8)))
add("ma-t1-m-03", ["Every row is (1, 1, …, 1).", "One independent row.", "Rank 1 (nullity n − 1)."], L="D")
add("ma-t1-m-04", ["Square and full rank means non-singular.", "So det ≠ 0.", "So B."], L="B")
add("ma-t1-m-05", ["Row operations keep the row space.", "So they keep the rank.", "So C."], L="C")
add("ma-t1-m-06", ["rank ≤ min(rows, columns).", "= min(3, 5).", "= 3."], L="D")
add("ma-t1-m-07", ["Sylvester: r(A) + r(B) − n ≤ r(AB) ≤ min{r(A), r(B)}.",
                   "Put r = n − υ: the min becomes max{υ(A), υ(B)} as a lower bound.",
                   "The left end becomes υ(A) + υ(B) as an upper bound. So D."], L="D")
check("ma-t1-m-08", 4 - rk(A26) == 2)
add("ma-t1-m-08", ["Rank 2 (rows in arithmetic progression).", "Nullity = columns − rank = 4 − 2.", "= 2."], L="A")
rng = np.random.default_rng(9)
check("ma-t1-m-09", all(rk([r1 + k * d for k in range(n)]) == 2 for n in (4, 5, 6)
                        for r1, d in [(rng.integers(-5, 6, n), rng.integers(-5, 6, n))]))
add("ma-t1-m-09", ["Row k = R1 + (k − 1)d.", "Every row lies in span{R1, d}.", "So rank ≤ 2, whatever the size."], L="B")
S3 = [[0, 1, 2], [-1, 0, 3], [-2, -3, 0]]
check("ma-t1-m-10", rk(S3) == 2)
add("ma-t1-m-10", ["Skew-symmetric: non-zero eigenvalues come in pairs ±iλ.",
                   "So the rank is even (a 3 × 3 example has rank 2).", "So C."], L="C")
add("ma-t1-m-11", ["Nullity = n − rank.", "= n − (n − 1).", "= 1."], L="D")
C5 = np.eye(5) - np.ones((5, 5)) / 5
check("ma-t1-m-12", rk(C5) == 4 and abs(np.trace(C5) - 4) < 1e-12)
add("ma-t1-m-12", ["The centring matrix is idempotent, so rank = trace.", "trace = n − n·(1/n).", "= n − 1."], L="B")
M("ma-t1-m-13", "Tool: for an idempotent matrix, rank = trace.",
  {"B": "the centring matrix is idempotent with trace n − 1, nullity 1",
   "D": "the residual maker has rank n − k; its nullity is k"})
add("ma-t1-m-14", ["AᵀAx = 0 ⇒ xᵀAᵀAx = ‖Ax‖² = 0 ⇒ Ax = 0.",
                   "Same null space, so same rank.", "rank(AᵀA) = rank(A): C."], L="C")
X83 = rng.normal(size=(8, 3))
P83 = np.eye(8) - X83 @ np.linalg.inv(X83.T @ X83) @ X83.T
check("ma-t1-m-15", rk(P83) == 5)
add("ma-t1-m-15", ["P is idempotent with trace n − k, so rank n − k.",
                   "Nullity = n − (n − k).", "= k (it kills the column space of X)."], L="D")
add("ma-t1-m-16", ["υ = 0: only x = 0 solves Ax = 0.", "Full rank, so non-singular.", "So B."], L="B")
M("ma-t1-m-17", "Tool: Sylvester's rank inequality, and its nullity form via υ = n − rank.",
  {"B": "put υ = n − rank into Sylvester", "D": "the upper bound is υ(A) + υ(B); A = B = I breaks the −n version"})
Ad = np.diag([1, 1, 1, 0, 0])
Bd = np.zeros((5, 5))
Bd[0, 0] = Bd[3, 1] = Bd[4, 2] = 1
check("ma-t1-m-18", rk(Ad) == 3 and rk(Bd) == 3 and rk(Ad @ Bd) == 1)
add("ma-t1-m-18", ["Sylvester: rank(AB) ≥ 3 + 3 − 5 = 1.",
                   "Attained: A = diag(1,1,1,0,0); B maps onto span{e₁, e₄, e₅}.",
                   "A kills e₄, e₅, leaving rank 1."], L="C")
N3 = np.zeros((3, 3))
N3[0, 2] = 1
check("ma-t1-m-19", rk(N3) == 1 and not (N3 @ N3).any())
add("ma-t1-m-19", ["A² = 0: the columns of A lie in its null space.",
                   "rank ≤ nullity = 3 − rank, so 2·rank ≤ 3.", "rank ≤ 1, and A ≠ 0 gives 1."], L="D")
add("ma-t1-m-20", ["The 4 indicators sum to the intercept column.",
                   "Rank 4 of 5 columns: nullity 1.",
                   "One-parameter family of coefficients, same fit: A."], L="A")

# t2 eigenvalues
add("ma-t2-m-01", ["Diagonal matrix: eigenvalues are the diagonal entries.", "2 and 5."], L="A")
check("ma-t2-m-02", sorted(np.roots([1, -7, 12]).real.round(9)) == [3, 4])
add("ma-t2-m-02", ["λ² − (trace)λ + det = λ² − 7λ + 12.", "= (λ − 3)(λ − 4).", "3 and 4."], L="B")
add("ma-t2-m-03", ["Av = λv with v = 0 holds for every λ.", "So eigenvectors must be non-zero.", "So C."], L="C")
add("ma-t2-m-04", ["det = product of eigenvalues.", "= 2 × (−3).", "= −6."], L="D")
add("ma-t2-m-05", ["Spectral theorem: real symmetric ⇒ real eigenvalues.", "So A."], L="A")
add("ma-t2-m-06", ["Cayley–Hamilton: p_A(A) = 0.", "So B."], L="B")
check("ma-t2-m-07", sorted(np.linalg.eigvalsh([[2, 1], [1, 2]]).round(9)) == [1, 3])
add("ma-t2-m-07", ["Trace 4, det 3.", "λ² − 4λ + 3 = (λ − 1)(λ − 3).", "1 and 3."], L="C")
add("ma-t2-m-08", ["Distinct eigenvalues give independent eigenvectors.", "Three of them form a basis.", "Diagonalisable: D."], L="D")
add("ma-t2-m-09", ["GM(λ) = dim null(A − λI), the eigenspace dimension.", "So A."], L="A")
add("ma-t2-m-10", ["Diagonalisable needs GM = AM for every eigenvalue.",
                   "GM(2) = 1 < AM(2) = 2.", "Only 2 eigenvectors: not diagonalisable."], L="B")
add("ma-t2-m-11", ["Replace λ by A; the constant 3 becomes 3I.", "A² − 4A + 3I = 0.", "So C."], L="C")
add("ma-t2-m-12", ["A^k = PDP⁻¹·PDP⁻¹·…", "Inner P⁻¹P cancel.", "= PD^kP⁻¹."], L="D")
add("ma-t2-m-13", ["Symmetric: eigenvectors for distinct eigenvalues are orthogonal.", "So A."], L="A")
add("ma-t2-m-14", ["A² − 5A = −6I, so A(A − 5I) = −6I.",
                   "A(5I − A)/6 = I.", "A⁻¹ = (5I − A)/6."], L="B")
M("ma-t2-m-15", "Tool: spectral theorem — real eigenvalues, orthogonal diagonalisation; positivity is not given.",
  {"B": "symmetric matrices are orthogonally diagonalisable", "C": "eigenvalues can be negative or zero"})
check("ma-t2-m-16", sorted(np.roots([1, -6, 8]).real.round(9)) == [2, 4])
add("ma-t2-m-16", ["λ² − 6λ + 8 = (λ − 2)(λ − 4).", "2 and 4."], L="D")
M("ma-t2-m-17", "Tool: det = product, trace = sum of eigenvalues; repeated eigenvalues can still diagonalise.",
  {"B": "det is the product of eigenvalues with multiplicity"})
check("ma-t2-m-18", (np.array([[2, 1], [1, 2]]) @ [1, -1] == [1, -1]).all())
add("ma-t2-m-18", ["(A − I)v = 0: [[1,1],[1,1]]v = 0.", "x + y = 0.", "v = (1, −1)."], L="B")
add("ma-t2-m-19", ["GM = AM = 2: two independent eigenvectors.", "They form a basis.", "Diagonalisable: C."], L="C")
add("ma-t2-m-20", ["p(λ) = λ² − 5λ + 6.", "Cayley–Hamilton: A² − 5A + 6I = 0.", "So D."], L="D")

# t3 quadratic forms
add("ma-t3-m-01", ["ax² + 2bxy + cy² ↔ [[a, b], [b, c]].", "2b = 2, so b = 1.", "[[2, 1], [1, 2]]."], L="A")
add("ma-t3-m-02", ["Diagonal: eigenvalues are the diagonal entries.", "3, 0, 2."], L="B")
add("ma-t3-m-03", ["Symmetric A is positive definite iff every eigenvalue > 0.", "So C."], L="C")
add("ma-t3-m-04", ["Signs: 2 > 0, −1 < 0, 0.", "Inertia (pos, neg, zero) = (1, 1, 1)."], L="D")
add("ma-t3-m-05", ["Δ₁ = 2.", "Δ₂ = det = 2·3 = 6."], L="A")
add("ma-t3-m-06", ["Indefinite: Q takes both signs.", "So B."], L="B")
check("ma-t3-m-07", round(np.linalg.det([[4, 2], [2, 2]])) == 4)
add("ma-t3-m-07", ["Matrix [[4, 2], [2, 2]] (half of 4xy each side).", "Δ₁ = 4.", "Δ₂ = 8 − 4 = 4."], L="C")
add("ma-t3-m-08", ["Sylvester: positive definite iff every leading principal minor > 0.", "So D."], L="D")
add("ma-t3-m-09", ["Diagonal coefficients 1 and −4.", "One positive, one negative.", "Inertia (1, 1, 0)."], L="A")
add("ma-t3-m-10", ["All eigenvalues ≥ 0, one is 0.", "Positive semidefinite: B."], L="B")
add("ma-t3-m-11", ["Δ₁ = −1.", "Δ₂ = (−1)(−2) = 2.", "(−, +): negative definite."], L="C")
add("ma-t3-m-12", ["Negative definite: sign of Δ_k is (−1)^k.", "−, +, −, +, …", "So D."], L="D")
add("ma-t3-m-13", ["Sylvester's law of inertia: congruence keeps the sign counts.", "So A."], L="A")
add("ma-t3-m-14", ["Coefficients 3, −2, 5.", "Two positive, one negative.", "(2, 1, 0)."], L="B")
M("ma-t3-m-15", "Tool: symmetry gives real eigenvalues and orthogonal diagonalisation, nothing about signs.",
  {"B": "the spectral theorem gives orthogonal diagonalisation", "C": "eigenvalues can be negative"})
check("ma-t3-m-16", round(np.linalg.det([[3, 1], [1, 1]])) == 2)
add("ma-t3-m-16", ["Δ₁ = 3.", "Δ₂ = 3 − 1 = 2.", "Both positive: positive definite."], L="D")
add("ma-t3-m-17", ["Pattern (−, +, −).", "Matches (−1)^k.", "Negative definite: A."], L="A")
M("ma-t3-m-18", "Tool: semidefinite needs every principal minor ≥ 0, not just the leading ones.",
  {"A": "PSD ⇔ eigenvalues ≥ 0", "C": "diag(0, −1) has leading minors 0, 0 but is not PSD",
   "D": "positive definite needs every eigenvalue > 0"})
add("ma-t3-m-19", ["Coefficients −2, −3, −4: all negative.", "3 negative directions."], L="C")
check("ma-t3-m-20", sorted(np.roots([1, 4, 3]).real.round(9)) == [-3, -1])
add("ma-t3-m-20", ["λ² + 4λ + 3 = 0.", "λ = −1, −3: both negative.", "Negative definite."], L="D")

# t4 series
check("ma-t4-m-01", abs((10**6 + 3) / (10**6 + 1) - 1) < 1e-5)
add("ma-t4-m-01", ["|aₙ/aₙ₊₁| = (n + 3)/(n + 1) → 1.", "Radius 1 about 5.", "4 < x < 6: (4, 6)."], L="C")
add("ma-t4-m-02", ["|aₙ/aₙ₊₁| = (n + 1)!/n! = n + 1 → ∞.", "Radius ∞ (it is eˣ)."], L="B")
add("ma-t4-m-03", ["|aₙ/aₙ₊₁| = n!/(n + 1)! = 1/(n + 1) → 0.", "Radius 0."], L="C")
add("ma-t4-m-04", ["p-series: converges iff p > 1.", "p = 1 is the harmonic series (diverges).", "So D."], L="D")
add("ma-t4-m-05", ["Σ1/n: grouping terms gives ≥ 1/2 per block forever.", "Diverges: C."], L="C")
add("ma-t4-m-06", ["Σ|aₙ| converges ⇒ Σaₙ converges.", "So B."], L="B")
add("ma-t4-m-07", ["Radius 1 about 2: (1, 3).", "x = 1: Σ(−1)ⁿ/n converges; x = 3: Σ1/n diverges.", "[1, 3)."], L="D")
add("ma-t4-m-08", ["Geometric in (x + 3)/2: need |x + 3| < 2.", "−5 < x < −1; endpoints give ±1 terms (diverge).",
                   "(−5, −1)."], L="C")
check("ma-t4-m-09", abs(sum(1 / (n * (n + 1)) for n in range(1, 200001)) - 1) < 1e-5)
add("ma-t4-m-09", ["1/(n(n + 1)) = 1/n − 1/(n + 1).", "Partial sum = 1 − 1/(N + 1).", "→ 1."], L="B")
add("ma-t4-m-10", ["|aₙ/aₙ₊₁| = 3ⁿ/3ⁿ⁺¹.", "= 1/3.", "R = 1/3."], L="D")
add("ma-t4-m-11", ["Alternating series test: converges (to ln 2).", "Σ|·| = Σ1/n diverges.", "Conditionally convergent."], L="C")
M("ma-t4-m-12", "Tool: aₙ → 0 is necessary, never sufficient.",
  {"B": "Σ(−1)ⁿ⁺¹/n converges but not absolutely", "D": "the harmonic series has aₙ → 0 yet diverges"})
add("ma-t4-m-13", ["Shifting n → n + 1 keeps the degree.", "Equal-degree ratio → 1.", "So B."], L="B")
check("ma-t4-m-14", abs(sum(1 / ((n + 1) * (n + 2)) for n in range(200000)) - 1) < 1e-5)
add("ma-t4-m-14", ["1/((n + 1)(n + 2)) = 1/(n + 1) − 1/(n + 2).", "Telescopes from n = 0.", "Sum = 1."], L="D")
add("ma-t4-m-15", ["Factorial in the numerator: ratio 1/(n + 1) → 0.", "Σn!xⁿ: radius 0.", "So C."], L="C")
add("ma-t4-m-16", ["Radius 2 about 1 fixes (−1, 3).", "Endpoints need separate checks.", "So B."], L="B")
M("ma-t4-m-17", "Tool: the radius gives the open interval; each endpoint is tested on its own.",
  {"B": "Σ1/((n + 1)(n + 2)) = 1 converges", "D": "the first series converges at both ends: closed [4, 6]"})
add("ma-t4-m-18", ["Inside R: absolute convergence, signs irrelevant.",
                   "At |x − c| = R the signs decide, and they differ at the two ends.", "So D."], L="D")
check("ma-t4-m-19", abs(sum((-1) ** (n + 1) / n for n in range(1, 200001)) - log(2)) < 1e-5)
add("ma-t4-m-19", ["ln(1 + x) = Σ(−1)ⁿ⁺¹xⁿ/n.", "At x = 1 (Abel).", "= ln 2 ≈ 0.6931."], L="C")
add("ma-t4-m-20", ["1 + x + x² + … = 1/(1 − x) only for |x| < 1.",
                   "At 1.5 the partial sums 1, 2.5, 4.75, … blow up.", "So B."], L="B")

# t5 continuity and MVT: stems were lost in authoring (the stem field held the difficulty label)
T5 = {
    "01": "For f(x)=x², f′(2) is:",
    "02": "If f is differentiable at a point a, then f has:",
    "03": "At x=0, the function f(x)=|x| is:",
    "04": "Besides continuity on [a,b] and differentiability on (a,b), Rolle's theorem requires:",
    "05": "For f(x)=x²−1 on [−1,1], the point c given by Rolle's theorem is:",
    "06": "In the mean value theorems, the point c lies in:",
    "07": "For f(x)=x² on [1,3], the point c given by Lagrange's mean value theorem is:",
    "08": "A function f is continuous at x=a when:",
    "09": "For f(x)=3x², f′(2) is:",
    "10": "Which function is continuous at 0 but not differentiable there?",
    "11": "For f(x)=x² on [0,2], the point c given by Lagrange's mean value theorem is:",
    "12": "If f is continuous on [a,b] and differentiable on (a,b), then:",
    "13": "If f is continuous on [a,b], differentiable on (a,b) and f(a)=f(b), then:",
    "15": "Which statements about continuity and differentiability are correct?",
    "16": "For f(x)=x²+1 on [0,2], the point c given by Lagrange's mean value theorem is:",
    "17": "If f is continuous on [a,b] but not differentiable at some point of (a,b), then:",
    "18": "Which of the following are hypotheses of Rolle's theorem for f on [a,b]?",
    "19": "For f(x)=x² on [−2,2], the point c given by Lagrange's mean value theorem is:",
    "20": "If f is continuous on [a,b] and differentiable on (a,b) but f(a)≠f(b), then:",
}
for k, s in T5.items():
    fix_stem("ma-t5-m-" + k, s)


def mvt_c(f, a, b):
    slope = (f(b) - f(a)) / (b - a)
    return slope / 2  # every f here is x² + const, so f′(c) = 2c


add("ma-t5-m-01", ["f′(x) = 2x.", "f′(2) = 4."], L="A")
add("ma-t5-m-02", ["f(a + h) − f(a) = h·[f(a + h) − f(a)]/h → 0 · f′(a) = 0.",
                   "So f is continuous at a.", "So B."], L="B")
add("ma-t5-m-03", ["|x| has no jump at 0: continuous.", "Left slope −1, right slope +1.",
                   "Not differentiable: C."], L="C")
add("ma-t5-m-04", ["Rolle needs: continuous on [a, b], differentiable on (a, b), f(a) = f(b).",
                   "The missing one is equal endpoint values.", "So D."], L="D")
check("ma-t5-m-05", (-1) ** 2 - 1 == 1 ** 2 - 1 == 0)
add("ma-t5-m-05", ["f(−1) = f(1) = 0.", "f′(c) = 2c = 0.", "c = 0, inside (−1, 1)."], L="A")
add("ma-t5-m-06", ["c is strictly between the endpoints.", "c ∈ (a, b): B."], L="B")
check("ma-t5-m-07", mvt_c(lambda x: x * x, 1, 3) == 2)
add("ma-t5-m-07", ["Average slope = (9 − 1)/(3 − 1) = 4.", "f′(c) = 2c = 4.", "c = 2."], L="C")
add("ma-t5-m-08", ["Continuity at a: lim_{x→a} f(x) exists and equals f(a).", "So D."], L="D")
add("ma-t5-m-09", ["f′(x) = 6x.", "f′(2) = 12."], L="A")
add("ma-t5-m-10", ["x², x³, sin x are differentiable at 0.", "|x| has a corner at 0.", "So B."], L="B")
check("ma-t5-m-11", mvt_c(lambda x: x * x, 0, 2) == 1)
add("ma-t5-m-11", ["Average slope = (4 − 0)/2 = 2.", "2c = 2.", "c = 1."], L="C")
add("ma-t5-m-12", ["Those are exactly Lagrange's hypotheses.", "Rolle would also need f(a) = f(b).", "So D."], L="D")
add("ma-t5-m-13", ["All three Rolle hypotheses hold.", "So f′(c) = 0 for some c in (a, b).", "So A."], L="A")
add("ma-t5-m-14", ["f(−2) = f(2) = 0.", "f′(c) = 2c = 0.", "c = 0."], L="A")
M("ma-t5-m-15", "Tool: differentiable ⇒ continuous, never the reverse (|x| at 0).",
  {"B": "the derivative is a two-sided finite limit", "C": "|x| is continuous but not differentiable at 0"})
check("ma-t5-m-16", mvt_c(lambda x: x * x + 1, 0, 2) == 1)
add("ma-t5-m-16", ["Average slope = (5 − 1)/2 = 2.", "2c = 2.", "c = 1."], L="D")
add("ma-t5-m-17", ["A hypothesis fails, so the theorem cannot be invoked.",
                   "The conclusion may still happen to hold.", "So A."], L="A")
M("ma-t5-m-18", "Tool: Rolle = continuity on [a, b] + differentiability on (a, b) + f(a) = f(b).",
  {"C": "equal endpoint values is the third hypothesis", "D": "nothing is assumed about f′ at the endpoints"})
check("ma-t5-m-19", mvt_c(lambda x: x * x, -2, 2) == 0)
add("ma-t5-m-19", ["Average slope = (4 − 4)/4 = 0.", "2c = 0.", "c = 0."], L="C")
add("ma-t5-m-20", ["Rolle fails (f(a) ≠ f(b)).", "Lagrange needs only the two regularity hypotheses.", "So D."], L="D")

# t6 extrema
fix_key("ma-t6-m-15", "A", "statements A, B and D are true, which is option A; C was keyed")
f6 = lambda x: x ** 3 - 3 * x
add("ma-t6-m-01", ["f′(x) = 2x.", "f′(2) = 4."], L="A")
add("ma-t6-m-02", ["Fermat: interior differentiable extremum ⇒ f′(c) = 0.", "So B."], L="B")
add("ma-t6-m-03", ["f′(0) = 0, f″ = −2 < 0.", "Concave down.", "Strict local maximum: C."], L="C")
add("ma-t6-m-04", ["f′(0) = 0, but f′ = 3x² > 0 on both sides.", "f keeps rising.", "Stationary, not an extremum."], L="D")
add("ma-t6-m-05", ["f′ = 3x² − 3 = 0.", "x² = 1.", "x = −1, 1."], L="A")
add("ma-t6-m-06", ["Decreasing then increasing: a trough.", "Local minimum: B."], L="B")
add("ma-t6-m-07", ["f′ = 2x − 4 = 0.", "x = 2."], L="C")
add("ma-t6-m-08", ["f′(c) = 0 and f″(c) > 0.", "Strict local minimum: D."], L="D")
add("ma-t6-m-09", ["x⁴ (minimum), −x⁴ (maximum), x³ (neither) all have f″(0) = 0.",
                   "So the test is inconclusive: A."], L="A")
cand = [f6(x) for x in (-2, -1, 1, 2)]
check("ma-t6-m-10", max(cand) == 2)
add("ma-t6-m-10", ["Candidates: endpoints ±2 and stationary ±1.",
                   "f(−2) = −2, f(−1) = 2, f(1) = −2, f(2) = 2.", "Maximum value 2."], L="B")
check("ma-t6-m-11", min(cand) == -2)
add("ma-t6-m-11", ["Same candidates: −2, 2, −2, 2.", "Minimum value −2."], L="C")
add("ma-t6-m-12", ["Extreme Value Theorem: continuous on a closed bounded interval.", "So D."], L="D")
add("ma-t6-m-13", ["Critical number: f′ = 0 or f′ undefined, with f defined there.",
                   "Corners like |x| at 0 count.", "So A."], L="A")
add("ma-t6-m-14", ["f″(x) = 12x².", "f″(0) = 0."], L="B")
M("ma-t6-m-15", "Tool: Fermat gives f′ = 0 at differentiable extrema; the reverse fails (x³).",
  {"B": "f′ may fail to exist at a critical point (|x| at 0)",
   "C": "x³ is stationary at 0 but no extremum",
   "D": "local means within some neighbourhood"})
add("ma-t6-m-16", ["Stationary at ±1.", "f′ goes + to − at x = −1.", "Local maximum at x = −1."], L="D")
add("ma-t6-m-17", ["Second derivative test is silent (f″ = 0).", "First derivative: − to +.", "Local minimum: A."], L="A")
add("ma-t6-m-18", ["Absolute extrema on [a, b] sit at stationary points, points where f′ fails, or endpoints.",
                   "So A, B and C are all needed; 'only f″ = 0' is not.", "That is option B."], L="B")
add("ma-t6-m-19", ["x⁴ ≥ 0 = f(0), with equality only at 0.", "Strict local (and absolute) minimum: C."], L="C")
add("ma-t6-m-20", ["EVT needs a closed bounded interval.",
                   "On (0, 1), f(x) = x has no maximum.", "So D."], L="D")

# t7 integrals
add("ma-t7-m-01", ["Antiderivative x³.", "1³ − 0³.", "= 1."], L="A")
add("ma-t7-m-02", ["Continuous on [a, b] ⇒ Riemann integrable.", "So B."], L="B")
add("ma-t7-m-03", ["∫₁^R x⁻ᵖdx = (R¹⁻ᵖ − 1)/(1 − p) for p ≠ 1.", "Finite limit only when p > 1.", "So C."], L="C")
add("ma-t7-m-04", ["∫_ε¹ x⁻ᵖdx = (1 − ε¹⁻ᵖ)/(1 − p).", "Finite as ε → 0 only when p < 1.", "So D."], L="D")
check("ma-t7-m-05", abs(integ(lambda x: x ** -2, 1, 100) - 0.99) < 1e-6)
add("ma-t7-m-05", ["Antiderivative −1/x.", "From 1 to R: 1 − 1/R.", "→ 1."], L="A")
add("ma-t7-m-06", ["Bounded with finitely many discontinuities ⇒ Riemann integrable.", "So B."], L="B")
add("ma-t7-m-07", ["Antiderivative 2√x.", "2√1 − lim 2√ε.", "= 2."], L="C")
add("ma-t7-m-08", ["∫_a^∞ f = lim_{R→∞} ∫_a^R f.", "So D."], L="D")
add("ma-t7-m-09", ["Antiderivative −1/x.", "From ε to 1: 1/ε − 1.", "→ ∞: diverges."], L="A")
add("ma-t7-m-10", ["0 ≤ f ≤ g and ∫g finite.", "Comparison: ∫f converges.", "So B."], L="B")
check("ma-t7-m-11", 2 ** 2 + 2 == 6)
add("ma-t7-m-11", ["Antiderivative x² + x.", "At 2: 4 + 2 = 6; at 0: 0.", "= 6."], L="C")
add("ma-t7-m-12", ["Split at c into two improper integrals.", "Both one-sided limits must converge.", "So D."], L="D")
add("ma-t7-m-13", ["∫₁^R dx/x = ln R.", "→ ∞.", "Diverges: A."], L="A")
add("ma-t7-m-14", ["Antiderivative −1/(2x²).", "0 − (−1/2).", "= 1/2."], L="B")
M("ma-t7-m-15", "Tool: every improper integral is a limit; an interior singularity is split into two.",
  {"B": "an unbounded endpoint needs a one-sided limit", "C": "the limit can still be infinite",
   "D": "each side must converge on its own"})
add("ma-t7-m-16", ["p-integral at ∞ converges iff p > 1.", "So D."], L="D")
add("ma-t7-m-17", ["1/x → 0 but ∫₁^∞ dx/x diverges.", "So it may still diverge: A."], L="A")
M("ma-t7-m-18", "Tool: at ∞ need p > 1; at 0 need p < 1; p = 1 fails at both.",
  {"C": "p = 2 > 1 converges at ∞ (to 1)", "D": "p = 1/2 < 1 converges at 0 (to 2)"})
add("ma-t7-m-19", ["Antiderivative −1/(2x²).", "Limit at ∞ is 0; at 1 it is −1/2.", "= 1/2."], L="C")
add("ma-t7-m-20", ["f ≥ g ≥ 0 and ∫g = ∞.", "∫f ≥ ∫g = ∞.", "Diverges: D."], L="D")

# t8 generalised inverses
pd = lambda d: np.linalg.pinv(np.diag(d))
check("ma-t8-m-01", np.allclose(pd([1, 0]), np.diag([1, 0])))
add("ma-t8-m-01", ["Reciprocate non-zero diagonal entries, keep zeros.", "diag(1, 0)⁺ = diag(1, 0)."], L="A")
add("ma-t8-m-02", ["g-inverse: AGA = A.", "So B."], L="B")
add("ma-t8-m-03", ["Reflexive adds GAG = G.", "So C."], L="C")
add("ma-t8-m-04", ["The four Penrose equations fix one matrix.", "Unique for every real A.", "So D."], L="D")
add("ma-t8-m-05", ["Full column rank: AᵀA invertible.", "A⁺ = (AᵀA)⁻¹Aᵀ (a left inverse).", "So A."], L="A")
add("ma-t8-m-06", ["Full row rank: AAᵀ invertible.", "A⁺ = Aᵀ(AAᵀ)⁻¹ (a right inverse).", "So B."], L="B")
check("ma-t8-m-07", np.allclose(pd([2, 0]), np.diag([0.5, 0])))
add("ma-t8-m-07", ["Reciprocate 2, keep 0.", "diag(1/2, 0)."], L="C")
add("ma-t8-m-08", ["AA⁺ is symmetric, idempotent, with range Col(A).", "Projection onto Col(A): D."], L="D")
add("ma-t8-m-09", ["A⁺A is symmetric, idempotent, with range Row(A).", "Projection onto Row(A): A."], L="A")
add("ma-t8-m-10", ["cᵀβ estimable ⇔ cᵀ = aᵀX for some a.", "⇔ c ∈ Row(X).", "So B."], L="B")
add("ma-t8-m-11", ["Row(X) = Null(X)^⊥.", "So c ⊥ Null(X).", "So C."], L="C")
add("ma-t8-m-12", ["X⁺ = (XᵀX)⁻¹Xᵀ.", "X⁺X = (XᵀX)⁻¹XᵀX.", "= I."], L="D")
add("ma-t8-m-13", ["Ŷ = projection of y onto Col(X).", "A projection is unique.", "So A."], L="A")
add("ma-t8-m-14", ["A⁻¹ satisfies all four Penrose equations.", "By uniqueness A⁺ = A⁻¹.", "So B."], L="B")
M("ma-t8-m-15", "Tool: the four Penrose equations — AGA = A, GAG = G, AG and GA symmetric.",
  {"B": "GAG = G is the second Penrose equation", "D": "(GA)ᵀ = GA is the fourth"})
check("ma-t8-m-16", np.dot([1, 1], [1, -1]) == 0)
add("ma-t8-m-16", ["Estimable ⇔ c ⊥ Null(X).", "(1, 1)·(1, −1) = 0.", "Yes."], L="D")
check("ma-t8-m-17", np.dot([1, 0], [1, -1]) == 1)
add("ma-t8-m-17", ["(1, 0)·(1, −1) = 1 ≠ 0.", "Not orthogonal to Null(X).", "No."], L="A")
M("ma-t8-m-18", "Tool: XX⁺ projects onto Col(X); the fit is unique even when β̂ is not.",
  {"C": "the residual y − XX⁺y is orthogonal to Col(X)", "D": "with rank deficiency β̂ + Null(X) all fit"})
check("ma-t8-m-19", np.allclose(pd([4, 0]), np.diag([0.25, 0])))
add("ma-t8-m-19", ["Reciprocate 4, keep 0.", "diag(1/4, 0)."], L="C")
add("ma-t8-m-20", ["Full column rank: Row(X) = ℝᵏ.", "Every c lies in it.", "Every cᵀβ estimable: D."], L="D")



# batch 10: maths t9 to t16
# ma-t9-m-17/18 and ma-t12-m-17/18 were crossed in authoring: each m-17 carried the options and explanation of m-18
for t, new17 in (
        ("9", dict(options=["It fails: no single δ works near 0", "It holds, because f is continuous on (0,1)",
                            "It holds, because (0,1) is bounded", "It cannot be decided"],
                   answer="A",
                   explanation="Near 0 the graph of 1/x gets steeper without bound. The points 1/n and 1/(n+1) are only "
                               "1/(n(n+1)) apart, yet the values differ by 1, so no single δ works for ε=1/2. Heine–Cantor "
                               "does not apply, because (0,1) is not closed.")),
        ("12", dict(options=["2", "1", "1/2", "4"],
                    answer="A",
                    explanation="∂(x,y)/∂(u,v)=det[[1,1],[1,−1]]=−1−1=−2. Area scales by the absolute value, so "
                                "dx dy=2 du dv."))):
    q17 = ITEM[f"ma-t{t}-m-17"][0]
    repair(f"ma-t{t}-m-18", "took the options, key and explanation authored on m-17",
           options=list(q17["options"]), answer=q17["answer"], explanation=q17["explanation"])
    repair(f"ma-t{t}-m-17", "new options and explanation that answer its own stem", **new17)
fix_key("ma-t10-m-18", "A", "only statement A is true, which is option A; B was keyed")

# t9 Taylor, L'Hôpital, uniform continuity
add("ma-t9-m-01", ["eˣ: every derivative at 0 is 1.", "Coefficients 1, 1, 1/2!.", "1 + x + x²/2."], L="A")
add("ma-t9-m-02", ["k-th coefficient = f⁽ᵏ⁾(a)/k!.", "Derivatives at the centre: B."], L="B")
add("ma-t9-m-03", ["L'Hôpital applies directly to 0/0 and ∞/∞ only.", "So C."], L="C")
add("ma-t9-m-04", ["0/0 form.", "Differentiate: cos x / 1.", "→ 1."], L="D")
add("ma-t9-m-05", ["Maclaurin = Taylor about a = 0.", "So A."], L="A")
add("ma-t9-m-06", ["Heine–Cantor: continuous on a closed bounded interval ⇒ uniformly continuous.", "So B."], L="B")
add("ma-t9-m-07", ["cos 0 = 1, cos′(0) = 0, cos″(0) = −1.", "1 − x²/2."], L="C")
add("ma-t9-m-08", ["0·∞ must first be rewritten as a quotient.", "So D."], L="D")
add("ma-t9-m-09", ["0/0 form.", "Differentiate: [1/(1 + x)]/1.", "→ 1."], L="A")
add("ma-t9-m-10", ["Uniform: one δ for all points.", "So B."], L="B")
add("ma-t9-m-11", ["x²: (x + δ)² − x² = 2xδ + δ² grows with x.", "No single δ works on ℝ.", "So C."], L="C")
c12 = 1 + 0.1 + 0.1 ** 2 / 2 + 0.1 ** 3 / 6
check("ma-t9-m-12", abs(c12 - 1.10517) < 5e-6)
add("ma-t9-m-12", ["1 + x + x²/2 + x³/6 at x = 0.1.", "1 + 0.1 + 0.005 + 0.000167.", f"≈ {dec(c12, 5)}."], L="D")
add("ma-t9-m-13", ["Lagrange remainder f⁽ⁿ⁺¹⁾(ξ)(x − a)ⁿ⁺¹/(n + 1)!.", "Bound f⁽ⁿ⁺¹⁾ by M.", "So A."], L="A")
add("ma-t9-m-14", ["∞ − ∞ is not a quotient.", "Rewrite it first.", "So B."], L="B")
M("ma-t9-m-15", "Tool: Taylor coefficients come from derivatives at the centre; the remainder bounds the error.",
  {"C": "the remainder term bounds the error", "D": "the polynomial matches only near the centre in general"})
add("ma-t9-m-16", ["sin 0 = 0, sin′(0) = 1, sin″(0) = 0.", "No x² term.", "Degree-two polynomial: x."], L="D")
add("ma-t9-m-17", ["Points 1/n and 1/(n + 1) are 1/(n(n + 1)) apart.",
                   "Their values differ by 1, however close they are.",
                   "No single δ works: uniform continuity fails."], L="A")
M("ma-t9-m-18", "Tool: uniform continuity = one δ for the whole domain; Heine–Cantor needs a compact interval.",
  {"B": "Heine–Cantor: continuous on [a, b] ⇒ uniformly continuous",
   "C": "x² on ℝ is continuous but not uniformly continuous",
   "D": "uniform continuity implies continuity"})
add("ma-t9-m-19", ["0/0 form.", "Differentiate: eˣ/1.", "→ 1."], L="C")
add("ma-t9-m-20", ["MVT: |f(x) − f(y)| ≤ M|x − y|.", "Take δ = ε/M.", "Uniformly continuous: D."], L="D")

# t10 partial derivatives
add("ma-t10-m-01", ["Hold y fixed.", "∂(x²y)/∂x = 2xy; ∂(3xy²)/∂x = 3y².", "fₓ = 2xy + 3y²."], L="A")
add("ma-t10-m-02", ["Hold x fixed.", "∂(x²y)/∂y = x²; ∂(3xy²)/∂y = 6xy.", "fᵧ = x² + 6xy."], L="B")
add("ma-t10-m-03", ["∇f = (fₓ, fᵧ).", "So C."], L="C")
add("ma-t10-m-04", ["dz = fₓdx + fᵧdy.", "So D."], L="D")
add("ma-t10-m-05", ["z = t² + 4t² = 5t².", "dz/dt = 10t."], L="A")
add("ma-t10-m-06", ["Dᵤf = ∇f · u.", "So B."], L="B")
add("ma-t10-m-07", ["∇f = (2x, 2y).", "At (1, 2): (2, 4)."], L="C")
check("ma-t10-m-08", abs(sqrt(2 ** 2 + 4 ** 2) - 2 * sqrt(5)) < 1e-12)
add("ma-t10-m-08", ["‖(2, 4)‖ = √(4 + 16).", "= √20.", "= 2√5."], L="D")
add("ma-t10-m-09", ["Clairaut: continuous second partials ⇒ fₓᵧ = fᵧₓ.", "So A."], L="A")
add("ma-t10-m-10", ["fₓ: differentiate in x, hold y fixed.", "So B."], L="B")
add("ma-t10-m-11", ["fₓ = 2xy + 3y².", "∂/∂y: 2x + 6y."], L="C")
add("ma-t10-m-12", ["∇f·u ≤ ‖∇f‖ for unit u.", "Equality along ∇f.", "Maximum ‖∇f‖: D."], L="D")
add("ma-t10-m-13", ["Dᵤf needs a unit u.", "Normalise first.", "So A."], L="A")
check("ma-t10-m-14", abs(2 * 3 / 5 + 4 * 4 / 5 - 22 / 5) < 1e-12)
add("ma-t10-m-14", ["∇f(1, 2) = (2, 4).", "(2, 4)·(3/5, 4/5) = 6/5 + 16/5.", "= 22/5."], L="B")
M("ma-t10-m-15", "Tool: partials freeze the other inputs; directional derivatives need a unit vector.",
  {"C": "the direction must be scaled to unit length", "D": "the gradient points uphill fastest"})
add("ma-t10-m-16", ["Along a level curve f does not change.", "∇f · tangent = 0.", "Perpendicular to a level curve: D."], L="D")
add("ma-t10-m-17", ["fₓ = 2xy.", "fₓₓ = 2y."], L="A")
M("ma-t10-m-18", "Tool: Clairaut — continuous second partials near the point give fₓᵧ = fᵧₓ.",
  {"B": "first partials alone are not enough"})
add("ma-t10-m-19", ["dz/dt = 10t.", "At t = 1: 10."], L="C")
add("ma-t10-m-20", ["Chain rule.", "dz/dt = fₓx′ + fᵧy′.", "So D."], L="D")

# t11 saddles and multipliers
add("ma-t11-m-01", ["fₓₓ = 2, fᵧᵧ = −2, fₓᵧ = 0.", "D = 2(−2) − 0².", "= −4."], L="A")
add("ma-t11-m-02", ["D < 0: curvatures of opposite sign.", "Saddle: B."], L="B")
add("ma-t11-m-03", ["D > 0, fₓₓ > 0: Hessian positive definite.", "Local minimum: C."], L="C")
add("ma-t11-m-04", ["D > 0, fₓₓ < 0: Hessian negative definite.", "Local maximum: D."], L="D")
add("ma-t11-m-05", ["D = 0: the test says nothing.", "Inconclusive: A."], L="A")
add("ma-t11-m-06", ["fₓₓ = 2, fᵧᵧ = 4, fₓᵧ = 0.", "D = 2 × 4.", "= 8."], L="B")
add("ma-t11-m-07", ["Stationary: fₓ = 0 and fᵧ = 0.", "So C."], L="C")
add("ma-t11-m-08", ["∇f = λ∇g, together with g = 0.", "So D."], L="D")
add("ma-t11-m-09", ["(2x, 2y) = λ(1, 1) ⇒ x = y.", "x + y = 1 ⇒ x = y = 1/2.", "Minimum 1/4 + 1/4 = 1/2."], L="A")
add("ma-t11-m-10", ["D = −4 < 0.", "Saddle: B."], L="B")
add("ma-t11-m-11", ["Both gradients are normal to the constraint curve.", "So parallel: C."], L="C")
check("ma-t11-m-12", abs(2 / sqrt(2) - sqrt(2)) < 1e-12)
add("ma-t11-m-12", ["(1, 1) = λ(2x, 2y) ⇒ x = y.", "x² + y² = 1 ⇒ x = y = 1/√2.", "x + y = 2/√2 = √2."], L="D")
add("ma-t11-m-13", ["Regularity: ∇g ≠ 0 on the constraint.", "So A."], L="A")
add("ma-t11-m-14", ["The equations give candidates.", "Evaluate f at each and compare.", "So B."], L="B")
M("ma-t11-m-15", "Tool: D < 0 saddle; D > 0 with fₓₓ sign gives min or max; D = 0 inconclusive.",
  {"C": "D > 0 and fₓₓ < 0 is a local maximum", "D": "D = 0 is inconclusive"})
add("ma-t11-m-16", ["x² + 2y² ≥ 0.", "Equal to 0 at the origin.", "Minimum 0."], L="D")
add("ma-t11-m-17", ["Same candidates ±(1/√2, 1/√2).", "At −(1/√2, 1/√2): −2/√2.", "= −√2."], L="A")
M("ma-t11-m-18", "Tool: Lagrange gives candidates on the constraint; compare their values.",
  {"C": "a candidate can be a minimum or neither", "D": "the extremes are found by comparing all candidates"})
add("ma-t11-m-19", ["2x = λ, 2y = λ ⇒ x = y.", "x + y = 1.", "(1/2, 1/2)."], L="C")
add("ma-t11-m-20", ["D < 0: up one way, down another.", "Mixed curvature: D."], L="D")

# t12 multiple integrals
add("ma-t12-m-01", ["∬1 dA = area.", "Unit square: 1."], L="A")
add("ma-t12-m-02", ["Fubini: double integral = iterated integral.", "So B."], L="B")
add("ma-t12-m-03", ["|∂(x, y)/∂(r, θ)| = r(cos²θ + sin²θ).", "= r."], L="C")
add("ma-t12-m-04", ["dA = |J| dr dθ.", "= r dr dθ."], L="D")
check("ma-t12-m-05", abs(2 * PI * 0.5 - PI) < 1e-12)
add("ma-t12-m-05", ["∫₀^{2π}∫₀¹ r dr dθ.", "Inner: 1/2.", "× 2π = π."], L="A")
add("ma-t12-m-06", ["∬1 dA accumulates area.", "So B."], L="B")
add("ma-t12-m-07", ["Inner ∫₀¹(x + y)dy = x + 1/2.", "∫₀¹(x + 1/2)dx = 1/2 + 1/2.", "= 1."], L="C")
add("ma-t12-m-08", ["Type I: vertical slices, y from g₁(x) to g₂(x).", "So D."], L="D")
add("ma-t12-m-09", ["Inner ∫₀ˣ x dy = x².", "∫₀¹ x² dx.", "= 1/3."], L="A")
add("ma-t12-m-10", ["Area scales by |det J|.", "So B."], L="B")
add("ma-t12-m-11", ["det[[cos θ, −r sin θ], [sin θ, r cos θ]].", "= r.", "So C."], L="C")
add("ma-t12-m-12", ["Area = πr².", "= π × 4.", "= 4π."], L="D")
add("ma-t12-m-13", ["∭1 dV = volume.", "So A."], L="A")
add("ma-t12-m-14", ["Each of x, y, z averages 1/2 over [0, 1].", "1/2 + 1/2 + 1/2.", "= 3/2."], L="B")
M("ma-t12-m-15", "Tool: ∬1 = area, ∭1 = volume; changes of variable bring a Jacobian.",
  {"C": "a triple integral of 1 is a volume", "D": "the region is rewritten in the new variables"})
add("ma-t12-m-16", ["Polar: ∫₀^{2π}∫₀¹ r dr dθ.", "= π."], L="D")
check("ma-t12-m-17", abs(np.linalg.det([[1, 1], [1, -1]]) + 2) < 1e-12)
add("ma-t12-m-17", ["J = det[[∂x/∂u, ∂x/∂v], [∂y/∂u, ∂y/∂v]] = det[[1, 1], [1, −1]].",
                    "= −1 − 1 = −2.", "|J| = 2."], L="A")
M("ma-t12-m-18", "Tool: a change of variables rewrites the integrand, the region and the area element.",
  {"A": "the integrand is rewritten in u, v", "C": "dA becomes |J| du dv",
   "D": "the old area element must be replaced by |J| du dv"})
add("ma-t12-m-19", ["∬x dA = 1/2 and ∬y dA = 1/2.", "Sum = 1."], L="C")
add("ma-t12-m-20", ["Polar in xy keeps the factor r; z unchanged.", "dV = r dr dθ dz."], L="D")

# t13 vector spaces
add("ma-t13-m-01", ["0·v = 0 must stay inside.", "Every subspace contains 0.", "So A."], L="A")
add("ma-t13-m-02", ["Span = all linear combinations.", "So B."], L="B")
add("ma-t13-m-03", ["Basis = independent + spanning.", "So C."], L="C")
add("ma-t13-m-04", ["Standard basis e₁, e₂, e₃.", "Dimension 3."], L="D")
add("ma-t13-m-05", ["Basis 1, x, x².", "Dimension 3."], L="A")
add("ma-t13-m-06", ["(0, 0): 0 + 0 ≠ 1.", "Zero vector missing.", "Not a subspace: B."], L="B")
add("ma-t13-m-07", ["Line y = 2x passes through the origin.", "Closed under + and scaling.", "Subspace: C."], L="C")
check("ma-t13-m-08", rk([[1, 0], [2, 0]]) == 1)
add("ma-t13-m-08", ["(2, 0) = 2(1, 0).", "One direction.", "Dimension 1."], L="D")
add("ma-t13-m-09", ["Independent: Σcᵢvᵢ = 0 only when every cᵢ = 0.", "So A."], L="A")
add("ma-t13-m-10", ["The intersection keeps 0 and both closures.", "Always a subspace: B."], L="B")
add("ma-t13-m-11", ["x-axis ∪ y-axis: (1, 0) + (0, 1) = (1, 1) is outside.", "Not necessarily a subspace: C."], L="C")
add("ma-t13-m-12", ["dim ℝ² = 2.", "Every basis has 2 vectors."], L="D")
add("ma-t13-m-13", ["Read the coefficients in the order 1, x, x².", "(2, −3, 4)."], L="A")
check("ma-t13-m-14", 3 + 2 - 1 == 4)
add("ma-t13-m-14", ["dim(U + W) = dim U + dim W − dim(U ∩ W).", "= 3 + 2 − 1.", "= 4."], L="B")
M("ma-t13-m-15", "Tool: a subspace holds 0 and is closed under + and scaling.",
  {"C": "a span is closed under linear combinations", "D": "the union of two axes is not closed under +"})
add("ma-t13-m-16", ["dim ℝ² = 2.", "Three vectors exceed it.", "Linearly dependent: D."], L="D")
add("ma-t13-m-17", ["Basis 1, x, x², x³.", "Dimension 4."], L="A")
M("ma-t13-m-18", "Tool: a basis spans and is independent; all bases have the same size.",
  {"A": "a basis spans the space", "C": "a redundant vector breaks independence", "D": "dimension is well defined"})
add("ma-t13-m-19", ["Not proportional ⇒ independent.", "Two independent vectors in ℝ².", "A basis: C."], L="C")
check("ma-t13-m-20", rk([[1, 0, 0], [0, 1, 0], [1, 1, 0]]) == 2)
add("ma-t13-m-20", ["(1, 1, 0) = (1, 0, 0) + (0, 1, 0).", "Two independent vectors.", "Dimension 2."], L="D")

# t14 linear systems
add("ma-t14-m-01", ["Echelon: each pivot is right of the one above.", "Staircase: A."], L="A")
add("ma-t14-m-02", ["Add the equations: 2x = 4.", "x = 2."], L="B")
add("ma-t14-m-03", ["Rouché–Capelli: consistent ⇔ rank(A) = rank([A|b]).", "So C."], L="C")
add("ma-t14-m-04", ["Consistent, rank n: no free variables.", "Unique solution: D."], L="D")
add("ma-t14-m-05", ["Consistent, rank < n: at least one free variable.", "Infinitely many: A."], L="A")
add("ma-t14-m-06", ["Row [0 0 0 | 5] says 0 = 5.", "Inconsistent: B."], L="B")
add("ma-t14-m-07", ["Free variables = n − rank.", "= 5 − 3.", "= 2."], L="C")
add("ma-t14-m-08", ["Each non-zero echelon row has one pivot.", "Rank = number of non-zero rows: D."], L="D")
add("ma-t14-m-09", ["x = 0 always solves Ax = 0.", "Always consistent: A."], L="A")
add("ma-t14-m-10", ["Nullity = columns − rank.", "= 4 − 2.", "= 2."], L="B")
add("ma-t14-m-11", ["rank([A|b]) > rank(A).", "A pivot in the b column: 0 = non-zero.", "Inconsistent: C."], L="C")
add("ma-t14-m-12", ["Rank 3 = number of unknowns.", "No free variables.", "Unique."], L="D")
add("ma-t14-m-13", ["Row operations give an equivalent system.", "Same solution set: A."], L="A")
add("ma-t14-m-14", ["Non-trivial solution ⇔ a free variable.", "⇔ rank(A) < n.", "So B."], L="B")
M("ma-t14-m-15", "Tool: consistent ⇔ equal ranks; then rank < n gives infinitely many solutions.",
  {"C": "an augmented-only pivot is the row 0 = c", "D": "rank < n leaves free variables, so infinitely many"})
add("ma-t14-m-16", ["Free variables = 6 − 4 = 2.", "Consistent with free variables.", "Infinitely many: D."], L="D")
add("ma-t14-m-17", ["RREF pivot: a leading 1, zeros above and below.", "So A."], L="A")
M("ma-t14-m-18", "Tool: Ax = 0 is always consistent; its solutions form Null(A).",
  {"C": "the solution set of Ax = 0 is Null(A)", "D": "rank < n gives infinitely many"})
check("ma-t14-m-19", rk([[1, 1], [1, -1]]) == 2)
add("ma-t14-m-19", ["det = −1 − 1 = −2 ≠ 0.", "Rows independent.", "Rank 2."], L="C")
add("ma-t14-m-20", ["Consistent (equal ranks).", "n − r > 0 free variables.", "Infinitely many: D."], L="D")

# t15 orthogonality
check("ma-t15-m-01", np.dot([3, 1], [1, 1]) / np.dot([1, 1], [1, 1]) == 2)
add("ma-t15-m-01", ["Coefficient = (v·u)/(u·u).", "= 4/2.", "= 2."], L="A")
add("ma-t15-m-02", ["Orthogonal ⇔ dot product 0.", "So B."], L="B")
add("ma-t15-m-03", ["Orthonormal: pairwise orthogonal, each of length 1.", "So C."], L="C")
add("ma-t15-m-04", ["QᵀQ = I.", "Q⁻¹ = Qᵀ: D."], L="D")
add("ma-t15-m-05", ["Coefficient 2.", "2u = (2, 2)."], L="A")
add("ma-t15-m-06", ["Gram–Schmidt subtracts projections onto earlier vectors.",
                    "Span unchanged, vectors now orthogonal.", "So B."], L="B")
add("ma-t15-m-07", ["v − proj = (3, 1) − (2, 2).", "= (1, −1)."], L="C")
add("ma-t15-m-08", ["Orthogonal: QᵀQ = I.", "So D."], L="D")
add("ma-t15-m-09", ["det(QᵀQ) = det(Q)² = 1.", "det Q = ±1."], L="A")
add("ma-t15-m-10", ["√(9 + 16).", "= √25 = 5."], L="B")
add("ma-t15-m-11", ["proj = (v·u)/(u·u) u.", "u·u = 1.", "= (v·u)u."], L="C")
add("ma-t15-m-12", ["(1·1 + 1·(−1))/2.", "= 0."], L="D")
add("ma-t15-m-13", ["(Qx)·(Qy) = xᵀQᵀQy = x·y.", "Lengths and inner products kept: A."], L="A")
check("ma-t15-m-14", abs(np.linalg.det(np.array([[1, -1], [1, 1]]) / sqrt(2)) - 1) < 1e-12)
add("ma-t15-m-14", ["det[[1, −1], [1, 1]] = 1 + 1 = 2.", "Scale (1/√2)² = 1/2.", "det Q = 1."], L="B")
M("ma-t15-m-15", "Tool: Gram–Schmidt keeps the span and orthogonalises; normalising gives orthonormal.",
  {"C": "dividing each vector by its length gives an orthonormal basis", "D": "the span, so the dimension, is kept"})
add("ma-t15-m-16", ["‖Qx‖² = xᵀQᵀQx = ‖x‖².", "‖Qx‖ = ‖x‖: D."], L="D")
add("ma-t15-m-17", ["proj of (1, 0) on (1, 1) = (1/2)(1, 1).", "(1, 0) − (1/2, 1/2).", "= (1/2, −1/2)."], L="A")
M("ma-t15-m-18", "Tool: QᵀQ = I gives Q⁻¹ = Qᵀ, length preservation, det ±1.",
  {"C": "det(Q)² = 1", "D": "a rotation by 90° is orthogonal but not symmetric"})
add("ma-t15-m-19", ["√(1 + 1).", "= √2."], L="C")
add("ma-t15-m-20", ["v = Σ(v·qᵢ)qᵢ for an orthonormal basis.", "Coordinate v·q: D."], L="D")

# t16 trace, determinant, inverse
add("ma-t16-m-01", ["Trace = sum of the diagonal.", "1 + 4.", "= 5."], L="A")
add("ma-t16-m-02", ["Invertible ⇔ det ≠ 0.", "So B."], L="B")
add("ma-t16-m-03", ["det(AB) = det A · det B.", "= (−2)(3).", "= −6."], L="C")
add("ma-t16-m-04", ["tr(AB) = tr(BA) always.", "AB = BA is not needed.", "So D."], L="D")
add("ma-t16-m-05", ["det(A⁻¹) = 1/det A.", "= 1/4."], L="A")
add("ma-t16-m-06", ["(B⁻¹A⁻¹)(AB) = B⁻¹(A⁻¹A)B = I.", "(AB)⁻¹ = B⁻¹A⁻¹: B."], L="B")
check("ma-t16-m-07", 3 ** 3 * 2 == 54)
add("ma-t16-m-07", ["det(cA) = cⁿ det A.", "= 3³ × 2.", "= 54."], L="C")
add("ma-t16-m-08", ["ad − bc.", "= 2·1 − 1·1.", "= 1."], L="D")
check("ma-t16-m-09", np.allclose(np.linalg.inv([[2, 1], [1, 1]]), [[1, -1], [-1, 2]]))
add("ma-t16-m-09", ["A⁻¹ = adj(A)/det A, det A = 1.", "adj = [[d, −b], [−c, a]] = [[1, −1], [−1, 2]].",
                    "A⁻¹ = [[1, −1], [−1, 2]]."], L="A")
add("ma-t16-m-10", ["Each of the n rows gains a factor c.", "det(cA) = cⁿ det A: B."], L="B")
add("ma-t16-m-11", ["Similar matrices share the characteristic polynomial.", "Same trace and determinant: C."], L="C")
add("ma-t16-m-12", ["Trace = sum of eigenvalues.", "2 − 1 + 4.", "= 5."], L="D")
add("ma-t16-m-13", ["adj(A) = (cofactor matrix)ᵀ.", "So A."], L="A")
add("ma-t16-m-14", ["det(Aᵀ) = det(A).", "So B."], L="B")
M("ma-t16-m-15", "Tool: invertible ⇔ det ≠ 0 ⇔ rank n.",
  {"C": "invertible means rank n", "D": "invertible means det ≠ 0"})
check("ma-t16-m-16", np.trace(np.linalg.matrix_power(np.array([[1, 2], [3, 4]]), 2)) == 29)
add("ma-t16-m-16", ["A² = [[7, 10], [15, 22]].", "Trace 7 + 22.", "= 29."], L="D")
add("ma-t16-m-17", ["Trace survives cyclic shifts: tr(ABC) = tr(BCA).",
                    "Swapping B and C is not cyclic.", "So A is not generally valid."], L="A")
add("ma-t16-m-18", ["det(−A) = (−1)³ det A.", "= −(−2).", "= 2."], L="B")
M("ma-t16-m-19", "Tool: inverses reverse products; transpose and inverse commute.",
  {"C": "(A⁻¹)⁻¹ = A", "D": "the order reverses: (AB)⁻¹ = B⁻¹A⁻¹"})
add("ma-t16-m-20", ["det(A⁻¹) = 1/det A.", "= 1/5."], L="D")


# @@BATCHES@@

# ======================================================================================================
from collections import Counter

print(f"all {ok} checks passed ({len(W)} questions)")
for i, (a, b, why) in FIX.items():
    print(f"  key fixed: {i} {a} -> {b} ({why})")
for i, why in REPAIR.items():
    print(f"  repaired: {i} ({why})")
if STEM:
    print(f"  stems restored: {len(STEM)} ({', '.join(sorted(STEM))})")
done = Counter(ITEM[i][1] for i in W)
for path in sorted(DOCS):
    print(f"  {path}: {done.get(path, 0)} of {len(DOCS[path]['items'])}")

if "--write" in sys.argv:
    for path in sorted({ITEM[i][1] for i in W}):
        for q in DOCS[path]["items"]:
            if q["id"] in W:
                q["work"] = W[q["id"]]["work"]
                if q["id"] in FIX:
                    q["answer"] = FIX[q["id"]][1]
                if W[q["id"]].get("viz"):
                    q["viz"] = W[q["id"]]["viz"]
                else:
                    q.pop("viz", None)  # no mastery item had a chart before this script; a dropped one goes
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        orig = json.loads(raw)
        tail = nl if raw.endswith("\n") else ""
        ind = next(k for k in (1, 2, 4) if json.dumps(orig, ensure_ascii=False, indent=k).replace("\n", nl) + tail == raw)
        txt = json.dumps(DOCS[path], ensure_ascii=False, indent=ind)
        open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + tail)
        print("wrote", path, done[path])
