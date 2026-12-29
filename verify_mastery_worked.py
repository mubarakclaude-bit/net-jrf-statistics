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

sys.stdout.reconfigure(encoding="utf-8")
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
ALREADY = {"ma-t6-m-15": "C", "ma-t10-m-18": "B"}  # key fixes already written to the seeds (d7cde12)


def fix_key(i, new, why):
    """correct a key; for a multi item the corrected option must assert exactly the true statements."""
    q = ITEM[i][0]
    # idempotent: once --write has stored the fix, the seed already carries the new key
    check(i + " key differs before the fix, or already carries it", q["answer"] != new or i in ALREADY)
    if q["format"] == "multi":
        check(i + " verdicts match the corrected option", {k for k, v in q["verdicts"].items() if v["tf"]} == opt_set(q["options"]["ABCD".index(new)]))
    FIX[i] = (q["answer"] if q["answer"] != new else ALREADY[i], new, why)
    q["answer"] = new


STEM = {}


def fix_stem(i, stem):
    """restore a stem that was lost in authoring (the stem field held the difficulty label)"""
    q = ITEM[i][0]
    check(i + " stem is a bare difficulty label before the fix, or already restored", q["stem"].strip().lower() in ("easy", "moderate", "hard") or q["stem"] == stem)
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
        before = left
        left = [L for L in left if seqs[L][k] == x]
        words = txt[x].split()
        # lower-case an instruction ("State the density"), never a name ("Alagh", "MoSPI", "Central Statistical …")
        plain = len(words) > 1 and words[0][1:].islower() and not any(w[:1].isupper() for w in words[1:])
        t = txt[x][0].lower() + txt[x][1:] if plain else txt[x]
        tail = (f"only option {left[0]} is left." if len(left) == 1 else
                "no option drops yet." if left == before else "options " + ", ".join(left) + " remain.")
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
                    "Basu: X̄ and S² are independent. Trap: with σ² unknown, first fix σ² at any value, then apply Basu for μ."], L="D")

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
check("inf-t9-m-04", abs(pw4 - 0.638) < 0.0005)
add("inf-t9-m-04", ["Power = P(X̄ > 12.47 | μ = 13).",
                    f"Standardise: z = (12.47 − 13)/1.5 = {dec((12.47 - 13) / 1.5, 3)}.",
                    f"P(Z > −0.353) = {dec(pw4, 3)}. Trap: 0.362 is β."], L="D")

M("inf-t9-m-05", "Tool: the cut-off for x̄ is fixed by the size under H₀; randomisation may be needed for exact size with discrete data.",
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
                     f"= {dec(p10, 4)}. Trap: 0.3612 is β."], L="A")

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

M("pr-t5-m-13", "Tool: variance/mean is q (binomial), 1/p (negative binomial, failures), q/p (geometric, trials), 1 (Poisson).",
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
                   "Trap: Φ(.5) divides by the variance."], L="B")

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
                    "P(|r| ≥ 0.97) = 2 × 0.03 × 1/2 = 0.03.",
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
    if q17["options"] != new17["options"]:  # not yet written back
        repair(f"ma-t{t}-m-18", "took the options, key and explanation authored on m-17",
               options=list(q17["options"]), answer=q17["answer"], explanation=q17["explanation"])
    else:
        repair(f"ma-t{t}-m-18", "took the options, key and explanation authored on m-17")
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



# batch 11: time series t1 to t4
def ar2_ok(p1, p2):
    return p1 + p2 < 1 and p2 - p1 < 1 and abs(p2) < 1


def ar2_rho(p1, p2, K=3):
    r = [1, p1 / (1 - p2)]
    while len(r) <= K:
        r.append(p1 * r[-1] + p2 * r[-2])
    return r


def ar2_var(p1, p2, s2=1):
    return s2 * (1 - p2) / ((1 + p2) * ((1 - p2) ** 2 - p1 ** 2))


# t1 stationarity and invertibility
add("ts-t1-m-01", ["Stationary ⇔ every root of φ(B) = 0 lies outside the unit circle.",
                   "|φᵢ| < 1 is not the test: (1.2, −0.4) is stationary.", "So C."], L="C")
add("ts-t1-m-02", ["Root of 1 − φB is B = 1/φ.", "|1/φ| > 1 ⇔ |φ| < 1 (strict).", "So B."], L="B")
check("ts-t1-m-03", ar2_ok(1.2, -0.4) and not ar2_ok(0.6, 0.4))
add("ts-t1-m-03", ["φ₁ + φ₂ < 1, φ₂ − φ₁ < 1, |φ₂| < 1.",
                   "Both |φᵢ| < 1 is not enough: (0.6, 0.4) has a unit root.", "So D."], L="D")
add("ts-t1-m-04", ["Finite MA: mean 0, variance σ²(1 + Σθᵢ²), always finite.",
                   "Always stationary; only invertibility can fail.", "So C."], L="C")
add("ts-t1-m-05", ["Invertibility: roots of θ(B) outside the unit circle.", "So B."], L="B")
add("ts-t1-m-06", ["Pure AR: θ(B) = 1 has no roots.", "Always invertible: D."], L="D")
check("ts-t1-m-07", ar2_ok(1.2, -0.4))
add("ts-t1-m-07", ["Sum 0.8 < 1; difference −1.6 < 1; |−0.4| < 1.", "All three hold.", "Stationary: C."], L="C")
check("ts-t1-m-08", not ar2_ok(1.2, -0.2) and abs(1 - 1.2 - (-0.2)) < 1e-12)
add("ts-t1-m-08", ["Sum 1.2 − 0.2 = 1.0, not < 1.", "1 − 1.2B + 0.2B² = (1 − B)(1 − 0.2B).", "A unit root: B."], L="B")
add("ts-t1-m-09", ["φ₁ + φ₂ = 1 meets φ₂ = −1 at (2, −1).", "φ₂ − φ₁ = 1 meets φ₂ = −1 at (−2, −1).",
                   "The slanted edges meet at (0, 1)."], L="D")
add("ts-t1-m-10", ["Every finite MA is stationary.", "θ₁ + θ₂ = 1.0: (1 − B)(1 + 0.4B), a root at 1.",
                   "Not invertible: C."], L="C")
check("ts-t1-m-11", abs(sum(0.5 ** (2 * j) for j in range(200)) - 1 / (1 - 0.25)) < 1e-12)
add("ts-t1-m-11", ["yₜ = Σφʲεₜ₋ⱼ.", "Var = σ²Σφ²ʲ.", "= σ²/(1 − φ²)."], L="B")
M("ts-t1-m-12", "Tool: stationarity concerns φ(B), invertibility θ(B) — separate questions.",
  {"B": "finite MA variance σ²(1 + Σθ²) is finite for any θ",
   "D": "stationarity and invertibility constrain different polynomials"})
check("ts-t1-m-13", abs(abs(np.roots([0.4, -1.2, 1])[0]) - 1 / sqrt(0.4)) < 1e-9)
add("ts-t1-m-13", ["Roots of 1 − φ₁B − φ₂B²: product −1/φ₂.",
                   "Conjugate pair: product = |B|².", "|B| = 1/√|φ₂|."], L="D")
check("ts-t1-m-14", abs(2 / (1 + 4) - 0.5 / (1 + 0.25)) < 1e-12)
add("ts-t1-m-14", ["ρ₁ = −θ/(1 + θ²).", "θ = 2: −2/5; θ = 0.5: −0.5/1.25. Both −0.4.",
                   "Identical ACFs: C."], L="C")
add("ts-t1-m-15", ["AR side |0.3| < 1: stationary.", "MA side |1.5| > 1: not invertible.", "So B."], L="B")
add("ts-t1-m-16", ["Invertible: εₜ = yₜ + θyₜ₋₁ + θ²yₜ₋₂ + …", "Shocks recoverable from data.",
                   "Forecasting needs that: D."], L="D")
M("ts-t1-m-17", "Tool: the triangle's sides are φ(1) > 0, φ(−1) > 0, |φ₂| < 1.",
  {"B": "complex roots have modulus 1/√|φ₂|", "D": "φ₁ + φ₂ = 1 is a single unit root edge"})
check("ts-t1-m-18", abs(1 / (1 - 0.95 ** 2) - 10.2564) < 1e-4)
add("ts-t1-m-18", ["Geometric sum 1/(1 − φ²).", "= 1/(1 − 0.9025) = 1/0.0975.", "≈ 10.26."], L="C")
add("ts-t1-m-19", ["θ = 1 is the invertibility edge; the likelihood is flat there.",
                   "Huge SE follows. Typical cause: over-differencing.", "So B."], L="B")
add("ts-t1-m-20", ["θ and 1/θ give the same ρ₁ and the same likelihood.",
                   "Report the invertible one, θ = 0.5.", "So D."], L="D")

# t2 ACF and PACF identification
add("ts-t2-m-01", ["AR(p): no direct effect beyond lag p.", "PACF cuts off after lag p: C."], L="C")
add("ts-t2-m-02", ["MA(q): yₜ and yₜ₋ₖ share no shock once k > q.", "ACF cuts off after lag q: B."], L="B")
add("ts-t2-m-03", ["AR: PACF cuts off. MA: ACF cuts off.", "Neither cuts off: both parts present.", "ARMA: D."], L="D")
check("ts-t2-m-04", 2 / sqrt(100) == 0.2)
add("ts-t2-m-04", ["SE of r_k ≈ 1/√n = 0.1.", "Bands ±2/√n.", "= ±0.20."], L="C")
add("ts-t2-m-05", ["γₖ = φγₖ₋₁.", "ρₖ = φᵏ."], L="B")
add("ts-t2-m-06", ["ACF cuts off for MA; PACF cuts off for AR.", "ACF reads q, PACF reads p: D."], L="D")
check("ts-t2-m-07", -0.5 / 1.25 == -0.4)
add("ts-t2-m-07", ["ρ₁ = −θ/(1 + θ²).", "= −0.5/1.25.", "= −0.40."], L="C")
check("ts-t2-m-08", max(t / (1 + t * t) for t in np.linspace(0, 5, 50001)) - 0.5 < 1e-9)
add("ts-t2-m-08", ["|ρ₁| = |θ|/(1 + θ²).", "Derivative zero at θ² = 1.", "Maximum 1/2."], L="B")
r09 = ar2_rho(0.5, 0.3)
check("ts-t2-m-09", abs(r09[1] - 0.7143) < 5e-5 and abs(r09[2] - 0.6571) < 5e-5)
add("ts-t2-m-09", ["Bands ±2/√400 = ±0.10.", "PACF: 0.71, 0.30 outside; then inside — cuts off at 2.",
                   "ACF tapers. AR(2)."], L="D")
check("ts-t2-m-10", all(abs(-t / (1 + t * t) + 0.4) < 1e-12 for t in (0.5, 2)))
add("ts-t2-m-10", ["−θ/(1 + θ²) = −0.4 ⇒ 0.4θ² − θ + 0.4 = 0.", "θ = 2 or 0.5 (reciprocals).",
                   "Invertible: 0.5."], L="C")
add("ts-t2-m-11", ["ρₖ = (−0.7)ᵏ alternates because φ < 0.", "The PACF still has one stem.", "So B."], L="B")
M("ts-t2-m-12", "Tool: MA ACF cuts off exactly; AR ACF decays forever.",
  {"B": "the last PACF stem of an AR(p) is φₚ", "D": "an AR has an MA(∞) form, so its ACF never hits zero"})
check("ts-t2-m-13", abs(0.5 / 0.7 - 0.7143) < 5e-5)
add("ts-t2-m-13", ["ρ₁ = φ₁/(1 − φ₂).", "= 0.5/0.7.", "≈ 0.7143."], L="D")
add("ts-t2-m-14", ["Bands are pointwise: ~5% per lag.", "One spike in 20 lags is expected noise.", "So C."], L="C")
add("ts-t2-m-15", ["AR(1) with φ = 0.9: 0.90, 0.81, 0.73, 0.66, …",
                   "Observed decays far slower, almost linearly.", "Suspect a unit root: B."], L="B")
add("ts-t2-m-16", ["φₖₖ = coefficient of yₜ₋ₖ in the regression on lags 1…k.", "So D."], L="D")
M("ts-t2-m-17", "Tool: after a good fit, residuals look like white noise.",
  {"B": "the MA(1) PACF formula is non-zero at every lag", "D": "residual ACF should show no structure"})
th18 = (1 - sqrt(1 - 4 * 0.49 ** 2)) / 0.98
th18b = (1 + sqrt(1 - 4 * 0.49 ** 2)) / 0.98
check("ts-t2-m-18", abs(th18 - 0.817) < 5e-4 and abs(th18b - 1.223) < 5e-4 and abs(th18 * th18b - 1) < 1e-12)
o18 = list(ITEM["ts-t2-m-18"][0]["options"])
o18[0], o18[2] = "θ ≈ 1.22, so the series is not invertible", "θ ≈ 0.82, close to the boundary — suspect over-differencing"
repair("ts-t2-m-18", "the roots of 0.49θ² − θ + 0.49 are 0.817 and 1.223, not 0.857 and 1.167", options=o18,
       explanation="Solving 0.49θ² − θ + 0.49 = 0 gives θ = (1 ± √(1 − 0.9604))/0.98 = (1 ± 0.199)/0.98, that is 0.817 "
                   "or 1.223 — reciprocals, as always. Invertibility selects 0.817, close to the boundary of 1. Since "
                   "differencing an already-stationary series produces θ = 1 with ρ₁ = −0.5, a value this close to "
                   "the bound is a warning sign of over-differencing.")
add("ts-t2-m-18", ["0.49θ² − θ + 0.49 = 0.", f"θ = (1 ± √0.0396)/0.98 = {dec(th18, 3)} or {dec(th18b, 3)}.",
                   "Invertible 0.82 is near 1: suspect over-differencing."], L="C")
add("ts-t2-m-19", ["The bigger model can never fit worse.", "Keep AR(1) unless AIC/BIC rewards the extra parameter.",
                   "So B."], L="B")
add("ts-t2-m-20", ["yₜ = Σφʲεₜ₋ⱼ: yₜ and yₜ₋ₖ share infinitely many shocks.", "So ρₖ ≠ 0 at every lag: D."], L="D")

# t3 Yule–Walker
def yw2(r1, r2):
    return r1 * (1 - r2) / (1 - r1 ** 2), (r2 - r1 ** 2) / (1 - r1 ** 2)


add("ts-t3-m-01", ["p = 1: ρ₁ = φ.", "φ̂ = r₁."], L="C")
add("ts-t3-m-02", ["γₖ = φγₖ₋₁.", "ρₖ = φᵏ."], L="D")
add("ts-t3-m-03", ["ρ₂ = φ².", "= (−0.5)².", "= 0.25."], L="B")
check("ts-t3-m-04", 4 / (1 - 0.36) == 6.25)
add("ts-t3-m-04", ["Var = σ²/(1 − φ²).", "= 4/0.64.", "= 6.25."], L="B")
add("ts-t3-m-05", ["Multiply yₜ = φ₁yₜ₋₁ + φ₂yₜ₋₂ + εₜ by yₜ₋₂.",
                   "Take expectations; E(εₜyₜ₋₂) = 0.", "Divide by γ₀: ρ₂ = φ₁ρ₁ + φ₂."], L="D")
add("ts-t3-m-06", ["MA(1) involves only εₜ and εₜ₋₁.", "Non-zero at lag 1 only: C."], L="C")
check("ts-t3-m-07", abs(yw2(0.8, 0.5)[1] + 7 / 18) < 1e-12)
add("ts-t3-m-07", ["φ̂₂ = (r₂ − r₁²)/(1 − r₁²).", "= (0.5 − 0.64)/0.36 = −0.14/0.36.", "= −7/18."], L="A")
check("ts-t3-m-08", abs(yw2(0.5, 0.3)[1] - 1 / 15) < 1e-12)
add("ts-t3-m-08", ["φ̂₂ = (0.3 − 0.25)/(1 − 0.25).", "= 0.05/0.75.", "= 1/15."], L="D")
check("ts-t3-m-09", np.allclose(yw2(0.6, 0.36), (0.6, 0)))
add("ts-t3-m-09", ["r₂ = 0.36 = r₁²: φ̂₂ = 0.", "φ̂₁ = 0.6(0.64)/0.64 = 0.6.", "An AR(1) in disguise."], L="C")
check("ts-t3-m-10", [ar2_ok(*p) for p in ((1.2, -0.2), (0.6, 0.4), (0.5, 0.6), (1.2, -0.4))] == [False, False, False, True])
add("ts-t3-m-10", ["Test sum < 1 first: (1.2, −0.2) and (0.6, 0.4) sum to 1; (0.5, 0.6) to 1.1.",
                   "(1.2, −0.4): sum 0.8, difference −1.6, |φ₂| 0.4.", "All hold: D."], L="D")
check("ts-t3-m-11", abs(yw2(0.7, 0.25)[0] - 1.029) < 5e-4)
add("ts-t3-m-11", ["φ̂₁ = r₁(1 − r₂)/(1 − r₁²).", "= 0.7 × 0.75/0.51.", f"≈ {dec(yw2(0.7, 0.25)[0], 3)}."], L="C")
M("ts-t3-m-12", "Tool: φ₂ has the sign of ρ₂ − ρ₁²; the AR(2) triangle lets φ₁ reach 2.",
  {"A": "φ₂ = (ρ₂ − ρ₁²)/(1 − ρ₁²), and the denominator is positive",
   "B": "ρ₁ = φ₁/(1 − φ₂), equal to φ₁ only if φ₂ = 0",
   "D": "(1.2, −0.4) is stationary with φ₁ > 1"})
add("ts-t3-m-13", ["AR(p) PACF cuts off at lag p.", "Non-zero at 1 and 2, zero after: A."], L="A")
add("ts-t3-m-14", ["z = 1: 1 − φ₁ − φ₂ = 0.", "A unit root, not stationary: B."], L="B")
add("ts-t3-m-15", ["Coefficients sum to 1: 1 − 0.6B − 0.4B² = (1 − B)(1 + 0.4B).",
                   "Δyₜ = −0.4Δyₜ₋₁ + εₜ.", "ACF (−0.4)ᵏ."], L="C")
add("ts-t3-m-16", ["Stationary ACFs decay geometrically.", "Still large at lag 20: unit root.", "Difference: B."], L="B")
M("ts-t3-m-17", "Tool: Yule–Walker is method of moments; its solution is always stationary.",
  {"C": "the YW solution always lies inside the stationary region"})
add("ts-t3-m-18", ["det[[1, ρ₁], [ρ₁, 1]] = 1 − ρ₁².", "It is the common denominator of φ̂₁, φ̂₂.", "So A."], L="A")
add("ts-t3-m-19", ["An AR(1) already gives ρ₂ = ρ₁².", "Compare r₂ with r₁², not with 0.", "So A."], L="A")
check("ts-t3-m-20", ar2_ok(1.11, -0.39))
add("ts-t3-m-20", ["Sum 0.72 < 1; difference −1.50 < 1; |φ₂| 0.39 < 1.", "All hold.", "Stationary: A."], L="A")

# t4 autocovariance of AR processes
add("ts-t4-m-01", ["γ₀ = φγ₁ + σ², γ₁ = φγ₀.", "γ₀ = φ²γ₀ + σ².", "γ₀ = σ²/(1 − φ²)."], L="C")
add("ts-t4-m-02", ["γₖ = φγₖ₋₁ ⇒ γₖ = φᵏγ₀.", "ρₖ = φᵏ."], L="B")
add("ts-t4-m-03", ["E(yₜ₋ₖεₜ) = 0 for k ≥ 1.", "Only E(yₜεₜ) = σ² survives.", "Only the k = 0 equation: D."], L="D")
check("ts-t4-m-04", abs(1 / 0.75 - 1.3333) < 5e-5)
add("ts-t4-m-04", ["γ₀ = 1/(1 − 0.25).", "= 1/0.75.", "≈ 1.3333."], L="C")
add("ts-t4-m-05", ["Scaling σ² scales every γₖ.", "Ratios ρₖ unchanged.", "Coefficients only: B."], L="B")
add("ts-t4-m-06", ["Multiply by yₜ₋ₖ (k ≥ 1), take expectations.", "γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂, no σ².", "So D."], L="D")
add("ts-t4-m-07", ["k = 1: ρ₁ = φ₁ + φ₂ρ₋₁, with ρ₋₁ = ρ₁.", "ρ₁(1 − φ₂) = φ₁.", "ρ₁ = φ₁/(1 − φ₂)."], L="C")
check("ts-t4-m-08", abs(ar2_var(0.5, 0.3) - 2.2436) < 5e-5)
add("ts-t4-m-08", ["γ₀ = σ²(1 − φ₂)/[(1 + φ₂)((1 − φ₂)² − φ₁²)].", "= 0.7/(1.3 × 0.24) = 0.7/0.312.", "≈ 2.2436."], L="B")
check("ts-t4-m-09", abs(ar2_rho(0.5, 0.3)[2] - 0.6571) < 5e-5)
add("ts-t4-m-09", ["ρ₁ = 0.5/0.7 = 0.7143.", "ρ₂ = 0.5(0.7143) + 0.3.", "≈ 0.6571."], L="D")
add("ts-t4-m-10", ["γ₀ = σ²/(1 − φ²) depends on φ² only.", "Same for ±0.7: C."], L="C")
M("ts-t4-m-11", "Tool: the k ≥ 1 recursion sets the shape; the k = 0 equation sets the scale.",
  {"B": "the recursion is homogeneous, so the scale is free", "D": "ρ₋₁ = ρ₁ is needed to solve the k = 1 equation"})
check("ts-t4-m-12", abs(1 / (1 - 0.64) - 2.7778) < 5e-5)
add("ts-t4-m-12", ["1 − φ² = 1/2.7778 = 0.36.", "φ² = 0.64.", "|φ| = 0.8."], L="B")
check("ts-t4-m-13", ar2_var(0.6, 0.5) < 0 and not ar2_ok(0.6, 0.5))
add("ts-t4-m-13", ["φ₁ + φ₂ = 1.1 > 1: not stationary.", "The denominator's factors are the three conditions.",
                   "No autocovariance function exists: D."], L="D")
r14 = ar2_rho(0.5, -0.2)
check("ts-t4-m-14", abs(r14[2] - 0.008) < 5e-4)
add("ts-t4-m-14", ["ρ₁ = 0.5/1.2 = 0.4167.", "ρ₂ = 0.5(0.4167) − 0.2.", f"≈ {dec(r14[2], 3)}."], L="C")
add("ts-t4-m-15", ["φ₁² + 4φ₂ < 0: complex roots.", "ACF = damped sine with rate √|φ₂|.", "So B."], L="B")
check("ts-t4-m-16", abs(1 / (1 - 0.9025) - 10.26) < 0.005)
add("ts-t4-m-16", ["γ₀ = 1/(1 − 0.95²).", "= 1/0.0975.", "≈ 10.26."], L="D")
check("ts-t4-m-17", abs(ar2_var(0.5, 0) - 1 / 0.75) < 1e-12 and abs(ar2_var(0, 0.5) - 1 / 0.75) < 1e-12)
M("ts-t4-m-17", "Tool: the variance formula's denominator holds the three stationarity factors.",
  {"B": "φ₂ = 0 gives σ²/(1 − φ₁²)", "D": "it gives γ₀ only; the recursion gives the rest"})
check("ts-t4-m-18", abs(1.2 / 1.4 - 0.8571) < 5e-5)
add("ts-t4-m-18", ["ρ₁ = φ₁/(1 − φ₂).", "= 1.2/1.4.", "≈ 0.8571."], L="C")
add("ts-t4-m-19", ["Any multiple of a solution still solves the recursion.", "So only the shape is fixed.",
                   "The k = 0 equation sets the scale: B."], L="B")
check("ts-t4-m-20", abs(200 * 0.05 / 1.95 - 5.1) < 0.1)
add("ts-t4-m-20", ["Effective n ≈ n(1 − φ)/(1 + φ) = 200 × 0.05/1.95 ≈ 5.",
                   "And centring on x̄ biases the variance down.", "So D."], L="D")



# batch 12: time series t5 to t8
def ar1_spec(phi, w, s2=1):
    return s2 / (2 * PI * (1 - 2 * phi * np.cos(w) + phi * phi))


# t5 unit roots and ARIMA
add("ts-t5-m-01", ["AR(1) with φ = 1.", "yₜ = Σεᵢ: variance tσ² grows.", "Random walk, non-stationary: C."], L="C")
add("ts-t5-m-02", ["Unroll: yₜ = μt + (ε₁ + … + εₜ).", "Mean μt.", "Variance tσ²."], L="C")
add("ts-t5-m-03", ["φ(1) = 1 − φ₁ − φ₂ = 0.", "z = 1 is a root.", "Unit root: B."], L="B")
add("ts-t5-m-04", ["ARIMA(p, d, q): the middle number d counts differencings.", "d = 1.", "One differencing."], L="B")
add("ts-t5-m-05", ["Root of 1 − θz is 1/θ.", "Outside the unit circle ⇔ |θ| < 1.", "So D."], L="D")
add("ts-t5-m-06", ["Dickey–Fuller: H₀ unit root vs stationarity.", "So D."], L="D")
check("ts-t5-m-07", abs(sqrt(100 / 120) - 0.913) < 5e-4)
add("ts-t5-m-07", ["Stationary ACFs are negligible by lag 20.", "A random walk: √(100/120) ≈ 0.913 at lag 20.",
                   "Unit root — difference: C."], L="C")
add("ts-t5-m-08", ["Sum 1.2 − 0.2 = 1: unit root.", "1 − 1.2B + 0.2B² = (1 − B)(1 − 0.2B).",
                   "Δyₜ = +0.2Δyₜ₋₁ + εₜ."], L="D")
check("ts-t5-m-09", abs(sqrt(100 / 110) - 0.953) < 5e-4)
add("ts-t5-m-09", ["Corr(yₜ, yₜ₊ₖ) = √(t/(t + k)).", "= √(100/110).", "≈ 0.953."], L="B")
check("ts-t5-m-10", ar2_ok(0.4, 0.3) and not ar2_ok(0.6, 0.4))
add("ts-t5-m-10", ["AR: 0.7 < 1, −0.1 < 1, 0.3 < 1 — stationary.", "MA: 0.6 + 0.4 = 1.0, not < 1.",
                   "Not invertible: B."], L="B")
add("ts-t5-m-11", ["Finite MA: finite variance, lag-only covariances.", "Always stationary: C."], L="C")
M("ts-t5-m-12", "Tool: a unit root is the boundary case — variance grows linearly, not geometrically.",
  {"C": "explosive needs a root inside the unit circle; a unit root is on it"})
add("ts-t5-m-13", ["yₜ − yₜ₋₁ = (φ − 1)yₜ₋₁ + εₜ, so δ = φ − 1.", "Unit root: δ = 0. Stationary: δ < 0.",
                   "H₀: δ = 0 vs H₁: δ < 0."], L="C")
add("ts-t5-m-14", ["H₀ is the unit root; p = 0.31 cannot reject it.", "Treat as non-stationary and difference.",
                   "So B."], L="B")
add("ts-t5-m-15", ["Differencing a stationary series multiplies by (1 − B).", "That puts a unit root in the MA part.",
                   "So A."], L="A")
add("ts-t5-m-16", ["AR coefficient 1: unit root, not stationary.", "MA |−0.4| < 1: invertible.",
                   "Δyₜ = εₜ − 0.4εₜ₋₁: ARIMA(0, 1, 1)."], L="B")
M("ts-t5-m-17", "Tool: DF critical values are more negative than t values, because the regressor is non-stationary.",
  {"C": "the t table rejects too easily, not too rarely"})
add("ts-t5-m-18", ["(1 − B)(1 + 0.4B) and (1 − B)(1 − 0.2B).", "Δyₜ = −0.4Δyₜ₋₁ + εₜ and Δyₜ = +0.2Δyₜ₋₁ + εₜ.",
                   "So A."], L="A")
add("ts-t5-m-19", ["Recovering εₜ from the data needs the MA inverted.",
                   "And θ, 1/θ give the same ACF: invertibility picks one.", "So D."], L="D")
add("ts-t5-m-20", ["A unit-root ACF is near 1 and decays almost linearly.", "It hides any AR/MA pattern.",
                   "Set d first: A."], L="A")

# t6 random walk
add("ts-t6-m-01", ["yₜ = tμ + Σεᵢ.", "Mean tμ.", "Variance tσ²."], L="D")
add("ts-t6-m-02", ["No drift: mean 0.", "Variance tσ².", "So B."], L="B")
add("ts-t6-m-03", ["Weak stationarity: γ depends on the lag only.", "So C."], L="C")
add("ts-t6-m-04", ["Δyₜ = μ + εₜ, white noise plus a constant.", "One differencing: D."], L="D")
add("ts-t6-m-05", ["Coefficient 1: a shock is carried forward undiminished.", "Permanent: B."], L="B")
add("ts-t6-m-06", ["p = 0, d = 1, q = 0.", "Δyₜ = εₜ.", "Random walk: C."], L="C")
add("ts-t6-m-07", ["Cov(yₜ, yₜ₊ₖ) = tσ².", "Divide by √(tσ² · (t + k)σ²).", "√(t/(t + k))."], L="D")
check("ts-t6-m-08", sqrt(25 / 100) == 0.5)
add("ts-t6-m-08", ["√(t/(t + k)) with t = 25, t + k = 100.", "√0.25.", "= 0.50."], L="B")
add("ts-t6-m-09", ["Mean 5 + 0.2t varies; variance and covariances do not.", "Remove the line: stationary.",
                   "Trend-stationary: C."], L="C")
add("ts-t6-m-10", ["Δεₜ = εₜ − εₜ₋₁: MA(1) with θ = 1.", "On the invertibility boundary.", "So D."], L="D")
add("ts-t6-m-11", ["A Gaussian process is fixed by its mean and covariances.", "Weak ⇒ strict stationarity: B."], L="B")
M("ts-t6-m-12", "Tool: random walk — mean 0, variance tσ², covariance tσ²; one difference gives white noise.",
  {"B": "Var(yₜ) = tσ² grows with t", "D": "one difference leaves white noise"})
check("ts-t6-m-13", abs(10 * 0.3 - 3) < 1e-12 and 10 * 4 == 40)
add("ts-t6-m-13", ["Mean tμ = 10 × 0.3 = 3.", "Variance tσ² = 10 × 4 = 40."], L="C")
check("ts-t6-m-14", abs(sqrt(100 / 101) - 0.995) < 5e-4 and abs(sqrt(100 / 120) - 0.913) < 5e-4)
add("ts-t6-m-14", ["Lag 1: √(100/101) ≈ 0.995.", "Lag 20: √(100/120) ≈ 0.913."], L="D")
add("ts-t6-m-15", ["Both means rise 0.2 per period.", "Trend-stationary → de-trend; random walk with drift → difference.",
                   "So B."], L="B")
check("ts-t6-m-16", abs(1 / (1 - 0.99 ** 2) - 50.25) < 0.01)
add("ts-t6-m-16", ["1/(1 − 0.99²) = 1/0.0199.", "≈ 50σ², finite.", "Random walk: tσ², unbounded."], L="C")
M("ts-t6-m-17", "Tool: spurious regression — non-stationary residuals wreck the standard errors.",
  {"B": "non-stationary residuals invalidate the usual SE", "D": "differencing answers a different question"})
add("ts-t6-m-18", ["Δεₜ = εₜ − εₜ₋₁: variance 2σ².", "Cov(Δεₜ, Δεₜ₋₁) = −σ².", "ρ₁ = −σ²/2σ² = −0.5."], L="D")
add("ts-t6-m-19", ["k-step error = sum of the next k shocks.", "Variance kσ², unbounded.", "So B."], L="B")
add("ts-t6-m-20", ["ρ₁ ≈ −0.5 and θ ≈ 1: the over-differencing fingerprint.", "Undo the differencing.", "So C."], L="C")

# t7 spectral density
add("ts-t7-m-01", ["The periodogram is the sample analogue of f(ω).", "So D."], L="D")
add("ts-t7-m-02", ["f(ω) = (1/2π)Σγₖe^(−iωk).", "Fourier transform of the autocovariances: D."], L="D")
check("ts-t7-m-03", abs(1 / (2 * PI) - 0.159155) < 1e-6)
add("ts-t7-m-03", ["Only γ₀ = σ² is non-zero.", "f(ω) = σ²/2π at every ω.", "Constant: C."], L="C")
add("ts-t7-m-04", ["Inversion at k = 0: γ₀ = ∫f(ω)dω.", "Area = variance: D."], L="D")
check("ts-t7-m-05", abs(ar1_spec(0.8, 0) / ar1_spec(0.8, PI) - 81) < 1e-9)
add("ts-t7-m-05", ["Denominator 1 − 1.6cos ω + 0.64.", "Smallest at ω = 0: (1 − 0.8)² = 0.04.",
                   "Peak at low frequencies: B."], L="B")
add("ts-t7-m-06", ["Bartlett, Tukey–Hanning, Parzen smooth the periodogram.", "Spectral windows: D."], L="D")
add("ts-t7-m-07", ["E I(ω) → f(ω): asymptotically unbiased.", "Var I(ω) → f(ω)², free of n.", "Inconsistent: B."], L="B")
add("ts-t7-m-08", ["Average m neighbouring ordinates.", "SD falls like 1/√m.", "Smooth with a window: C."], L="C")
add("ts-t7-m-09", ["|1 − θe^(−iω)|² = 1 + θ² − 2θcos ω.", "= 1.49 − 1.4cos ω.", "So C."], L="C")
add("ts-t7-m-10", ["PACF cuts off after lag p for AR(p).", "Identifies AR order: B."], L="B")
add("ts-t7-m-11", ["White noise: flat spectrum, linear cumulative periodogram.",
                   "Departure from the line tests whiteness.", "So D."], L="D")
check("ts-t7-m-12", abs(ar1_spec(0.5, 0) - 0.6366) < 5e-5 and abs(integ(lambda w: ar1_spec(0.5, w), -PI, PI) - 4 / 3) < 1e-6)
add("ts-t7-m-12", ["f(0) = 1/(2π × 0.25).", "≈ 0.6366.", "Area = γ₀ = 1/0.75 ≈ 1.3333."], L="B")
M("ts-t7-m-13", "Tool: I(ω) ≈ f(ω)χ²₂/2 — unbiased in the limit, variance stuck at f(ω)².",
  {"B": "E I(ω) → f(ω)", "D": "more data adds ordinates, not precision at one frequency"})
check("ts-t7-m-14", abs(2 * PI / 12 - 0.524) < 5e-4)
add("ts-t7-m-14", ["Period p ↔ ω = 2π/p.", "2π/12.", "≈ 0.524."], L="C")
add("ts-t7-m-15", ["φ = −0.6: denominator 1.36 + 1.2cos ω.", "Smallest at ω = π.", "High frequencies: D."], L="D")
add("ts-t7-m-16", ["SD ∝ 1/√m.", "Halve it: √m doubles.", "m × 4."], L="B")
M("ts-t7-m-17", "Tool: a wider window trades variance for bias.",
  {"B": "bias grows with width and curvature", "D": "choosing for smoothness picks the widest, most biased window"})
add("ts-t7-m-18", ["Each ordinate uses one sine and one cosine coefficient.", "Two degrees of freedom whatever n is.",
                   "So C."], L="C")
check("ts-t7-m-19", abs(integ(lambda w: (1.49 - 1.4 * np.cos(w)) / (2 * PI), -PI, PI) - 1.49) < 1e-6)
add("ts-t7-m-19", ["f(ω) = (1.49 − 1.4cos ω)/2π.", "∫cos ω over a period = 0.", "Area = 1.49 = 1 + θ²."], L="D")
add("ts-t7-m-20", ["A weekly cycle spreads over lags 7, 14, 21, …", "Each lag alone has little power.",
                   "The spectrum pools them at 2π/7: B."], L="B")

# t8 components and smoothing
add("ts-t8-m-01", ["Trend, seasonal, cyclical, irregular.", "So C."], L="C")
add("ts-t8-m-02", ["Swings proportional to the level.", "Multiplicative: B."], L="B")
check("ts-t8-m-03", abs(sum(0.3 * 0.7 ** j for j in range(500)) - 1) < 1e-9)
add("ts-t8-m-03", ["Ŝₜ = αyₜ + (1 − α)Ŝₜ₋₁, unrolled.", "Weight on yₜ₋ⱼ: α(1 − α)ʲ."], L="D")
add("ts-t8-m-04", ["Additive effects shift without changing the level.", "Sum to zero over a cycle: C."], L="C")
add("ts-t8-m-05", ["An even-order average sits between two times.", "Centring puts it on a time point: B."], L="B")
check("ts-t8-m-06", abs(sum(j * 0.3 * 0.7 ** j for j in range(2000)) - 0.7 / 0.3) < 1e-9)
add("ts-t8-m-06", ["Average age Σj·α(1 − α)ʲ.", "= (1 − α)/α."], L="D")
add("ts-t8-m-07", ["Consecutive 5-term averages share 4 terms.", "ρ₁ = (k − 1)/k.", "= 0.8."], L="C")
add("ts-t8-m-08", ["Average two adjacent 4-term averages: 5 terms.", "Ends 1/8, inner 1/4.", "Sum = 1."], L="B")
add("ts-t8-m-09", ["SES ≡ ARIMA(0, 1, 1).", "With θ = 1 − α.", "So D."], L="D")
check("ts-t8-m-10", abs(log(0.5) / log(0.7) - 1.94) < 5e-3)
add("ts-t8-m-10", ["Half-life = ln 0.5/ln(1 − α).", "= −0.6931/−0.3567.", "≈ 1.94."], L="C")
check("ts-t8-m-11", abs(2 / 24 + 11 / 12 - 1) < 1e-12)
add("ts-t8-m-11", ["Two 12-term averages overlap: 13 terms.", "Ends 1/24, eleven inner 1/12.", "Sum = 1."], L="B")
M("ts-t8-m-12", "Tool: SES ≡ ARIMA(0, 1, 1) with θ = 1 − α.",
  {"B": "Σα(1 − α)ʲ = 1", "D": "the MA coefficient is 1 − α, not α"})
s13 = [0.92, 1.05, 1.10, 0.95]
check("ts-t8-m-13", abs(1.10 / (sum(s13) / 4) - 1.0945) < 5e-5)
add("ts-t8-m-13", ["Mean of the four = 1.005.", "Divide each by it.", "Q3: 1.10/1.005 ≈ 1.0945."], L="D")
add("ts-t8-m-14", ["A 5-term filter gives white noise ρ₁ = 0.8 (Slutsky–Yule).",
                   "Filter simulated noise and compare; check the raw ACF.", "So C."], L="C")
add("ts-t8-m-15", ["Trend first, then detrend.", "Average by season, then normalise.", "So B."], L="B")
add("ts-t8-m-16", ["Holt adds a smoothed slope.", "Forecast = level + k × slope.", "So D."], L="D")
M("ts-t8-m-17", "Tool: a 2×k filter has k + 1 weights, ends half the inner weight.",
  {"B": "the filter sums each full season exactly", "D": "it spans k + 1 observations"})



# batch 13: time series t8 (18 to 20) to t11
def var_mean_exact(phi, n, s2=1):
    g0 = s2 / (1 - phi * phi)
    return g0 / n * (1 + 2 * sum((1 - k / n) * phi ** k for k in range(1, n)))


check("ts-t8-m-18", abs(11 / 12 - 0.9167) < 5e-5)
add("ts-t8-m-18", ["Average of 12 independent terms: σ²/12.", "Neighbours share 11 of 12 terms.", "ρ₁ = 11/12 ≈ 0.9167."], L="C")
add("ts-t8-m-19", ["Ŝₜ = Ŝₜ₋₁ + α(yₜ − Ŝₜ₋₁).", "Old estimate plus α × the latest error.", "So B."], L="B")
add("ts-t8-m-20", ["SES is the optimal ARIMA(0, 1, 1) forecast; Holt is ARIMA(0, 2, 2).",
                   "Optimal for a model, not ad hoc.", "So D."], L="D")

# t9 ergodicity
add("ts-t9-m-01", ["Ergodic for the mean: ȳₙ → μ in probability.", "So C."], L="C")
add("ts-t9-m-02", ["yₜ = Z + εₜ is stationary.", "But ȳₙ → Z, not 0.", "Separate properties: B."], L="B")
add("ts-t9-m-03", ["γₖ → 0: distant stretches nearly independent.", "Then Var(ȳₙ) → 0.", "So D."], L="D")
add("ts-t9-m-04", ["Var(ȳ) = (1/n²)ΣΣγ_{i−j}.", "Group by lag: n − k pairs at lag k.", "= (γ₀/n)[1 + 2Σ(1 − k/n)ρₖ]."], L="C")
check("ts-t9-m-05", abs((1 / (1 - 0.64)) * 1.8 / 0.2 - 1 / 0.04) < 1e-9)
add("ts-t9-m-05", ["Long-run variance = γ₀(1 + φ)/(1 − φ).", "γ₀ = σ²/((1 − φ)(1 + φ)).", "= σ²/(1 − φ)²."], L="B")
add("ts-t9-m-06", ["ȳₙ = Z + ε̄ₙ and ε̄ₙ → 0.", "ȳₙ → Z.", "So D."], L="D")
check("ts-t9-m-07", abs(1 / 0.04 / 200 - 0.125) < 1e-12 and abs(var_mean_exact(0.8, 200) - 0.1222) < 5e-5)
add("ts-t9-m-07", ["Long-run variance = 1/(1 − 0.8)² = 25.", "Var(ȳ) ≈ 25/n.", "= 25/200 = 0.125."], L="C")
add("ts-t9-m-08", ["Var(ȳ) ≈ (γ₀/n)(1 + φ)/(1 − φ).", "Equate to γ₀/n_eff.", "n_eff = n(1 − φ)/(1 + φ)."], L="B")
add("ts-t9-m-09", ["Cov(Z + εₜ, Z + εₜ₋ₖ) = Var(Z).", "= 1 for every k ≥ 1.", "So D."], L="D")
check("ts-t9-m-10", abs(0.2 / 1.8 - 1 / 9) < 1e-12)
add("ts-t9-m-10", ["Factor (1 + φ)/(1 − φ) = 0.2/1.8.", "= 1/9.", "Smaller; n_eff = 9n: C."], L="C")
M("ts-t9-m-11", "Tool: stationarity does not give ergodicity; positive correlation hurts precision, negative helps.",
  {"B": "a finite MA has γₖ = 0 beyond q", "D": "negative autocorrelation improves precision (n_eff = 9n at φ = −0.8)"})
check("ts-t9-m-12", abs(sqrt(1.95 / 0.05) - 6.245) < 5e-4)
add("ts-t9-m-12", ["Variance factor (1 + φ)/(1 − φ) = 1.95/0.05 = 39.", "SE factor = √39.", "≈ 6.24."], L="B")
add("ts-t9-m-13", ["Readings = μ + Z + εₜ, Z fixed for the instrument.", "Averaging cannot remove Z.",
                   "Use more instruments: D."], L="D")
add("ts-t9-m-14", ["Ergodicity is about n → ∞.", "φ = 0.99 data look flat like non-ergodic data.", "So C."], L="C")
check("ts-t9-m-15", abs(1.25 + 2 * (-0.5) - 0.25) < 1e-12)
add("ts-t9-m-15", ["γ₀ = 1.25σ², γ₁ = −0.5σ².", "Long-run variance = γ₀ + 2γ₁.", "= 0.25σ² = σ²(1 − θ)²."], L="B")
add("ts-t9-m-16", ["Ergodicity is defined for stationary processes.", "A random walk is not stationary.", "So D."], L="D")
M("ts-t9-m-17", "Tool: Var(ȳ) = (γ₀/n)[1 + 2Σ(1 − k/n)ρₖ].",
  {"B": "the (1 − k/n) weights discount long lags", "D": "second-moment ergodicity is a separate, stronger condition"})
check("ts-t9-m-18", abs(var_mean_exact(0.9, 50) - 1.623) < 5e-4 and abs(1 / 0.01 / 50 - 2) < 1e-12)
add("ts-t9-m-18", ["Exact uses (1 − k/50) weights.", "ρₖ = 0.9ᵏ puts much weight on long lags.",
                   "Those are discounted: C."], L="C")
add("ts-t9-m-19", ["A fixed effect makes ȳ inconsistent.", "Newey–West would still return a number.",
                   "Settle the individual effect first: B."], L="B")
add("ts-t9-m-20", ["ACF, Yule–Walker and periodogram all treat time averages as ensemble averages.",
                   "That is ergodicity.", "So D."], L="D")

# t10 general linear process and Wold
add("ts-t10-m-01", ["One-sided sum over present and past shocks, ψ₀ = 1.", "So C."], L="C")
add("ts-t10-m-02", ["γ₀ = σ²Σψⱼ² must be finite.", "Square-summable: B."], L="B")
check("ts-t10-m-03", abs(sum(0.49 ** j for j in range(400)) - 1 / 0.51) < 1e-12)
add("ts-t10-m-03", ["Substitute repeatedly: yₜ = Σφʲεₜ₋ⱼ.", "ψⱼ = φʲ."], L="D")
add("ts-t10-m-04", ["Cov(Σψⱼεₜ₋ⱼ, Σψᵢεₜ₋ₖ₋ᵢ) pairs shocks of the same date.", "γₖ = σ²Σψⱼψⱼ₊ₖ."], L="C")
add("ts-t10-m-05", ["Wold: deterministic part + one-sided MA(∞) in uncorrelated shocks.", "So B."], L="B")
add("ts-t10-m-06", ["A unit shock adds ψ₀, ψ₁, ψ₂, … to later values.", "Impulse response: D."], L="D")
check("ts-t10-m-07", abs(sum(0.49 ** j for j in range(400)) - 1.9608) < 5e-5)
add("ts-t10-m-07", ["Σψⱼ² = Σ0.49ʲ.", "= 1/0.51.", "≈ 1.9608."], L="C")
check("ts-t10-m-08", abs(sum(0.8 ** j for j in range(400)) - 5) < 1e-9)
add("ts-t10-m-08", ["Cumulative effect Σψⱼ = Σ0.8ʲ.", "= 1/(1 − 0.8).", "= 5."], L="B")
add("ts-t10-m-09", ["(1 − θB)(1 + φB + φ²B² + …).", "Coefficient of Bʲ: φʲ − θφ^(j−1).", "= φ^(j−1)(φ − θ), ψ₀ = 1."], L="D")
psi10 = [1, -0.5, 0.3, -0.1]
check("ts-t10-m-10", psi10[0] * psi10[3] == -0.1)
add("ts-t10-m-10", ["γ₃ = Σψⱼψⱼ₊₃.", "Only ψ₀ψ₃ survives.", "= −0.1."], L="C")
add("ts-t10-m-11", ["Wold needs uncorrelated, mean-zero, constant-variance shocks.", "Not independence: B."], L="B")
M("ts-t10-m-12", "Tool: Σψⱼ² is the variance factor; Σψⱼ is the long-run multiplier.",
  {"B": "shifting a q + 1 term sequence by more than q leaves no overlap", "D": "they differ: 2.78 against 5 at φ = 0.8"})
add("ts-t10-m-13", ["Random walk: ψⱼ = 1 for all j.", "Σψⱼ² = ∞.", "Not a general linear process: D."], L="D")
add("ts-t10-m-14", ["ψⱼ = φ^(j−1)(φ − θ) = 0 for j ≥ 1.", "(1 − 0.5B) cancels.", "White noise: C."], L="C")
add("ts-t10-m-15", ["γₖ = σ²Σψⱼψⱼ₊ₖ is unchanged by (cψ, σ/c).", "Fix ψ₀ = 1 to identify.", "So B."], L="B")
add("ts-t10-m-16", ["Flat residual ACF: linear structure is fine.", "Wold shocks need only be uncorrelated.",
                    "Missing: volatility clustering — D."], L="D")
M("ts-t10-m-17", "Tool: the ψ weights drive the long-run variance and the forecast error variance.",
  {"B": "the k-step error uses ψ₀ … ψₖ₋₁", "D": "the ARMA forecast function satisfies the same recursion as the ACF"})
check("ts-t10-m-18", abs(1 / (1 - 0.9025) - 10.2564) < 5e-5 and abs(1 / 0.05 - 20) < 1e-9)
add("ts-t10-m-18", ["Σψⱼ² = 1/(1 − 0.95²) ≈ 10.2564.", "Σψⱼ = 1/(1 − 0.95) = 20."], L="C")
add("ts-t10-m-19", ["One-step error uses ψ₀ only.", "Σψⱼ sums the whole tail, where data say least.", "So B."], L="B")
add("ts-t10-m-20", ["Wold guarantees the weights exist, not their values.",
                    "Finite ARMA models parameterise them compactly.", "So D."], L="D")

# t11 forecasting
add("ts-t11-m-01", ["E(Y − g(X))² is minimised by g = E(Y | X).", "So C."], L="C")
add("ts-t11-m-02", ["Set future shocks to 0.", "Each step multiplies by φ.", "ŷₜ(k) = φᵏyₜ."], L="B")
add("ts-t11-m-03", ["Error = shocks t+1 … t+k with weights ψ₀ … ψₖ₋₁.", "Variance σ²Σ_{j<k}ψⱼ²."], L="D")
add("ts-t11-m-04", ["Each horizon adds σ²ψₖ₋₁².", "Total → σ²Σψⱼ² = γ₀.", "So C."], L="C")
add("ts-t11-m-05", ["Beyond q steps only future shocks remain.", "Forecastable for exactly q steps: B."], L="B")
add("ts-t11-m-06", ["The forecast uses εₜ, never observed.", "εₜ = yₜ + θyₜ₋₁ + … needs |θ| < 1.", "So D."], L="D")
check("ts-t11-m-07", abs((1 - 0.7 ** 4) / (1 - 0.49) - 1.49) < 1e-9)
add("ts-t11-m-07", ["σ²(ψ₀² + ψ₁²) = 1 + 0.7².", "= 1.49."], L="C")
add("ts-t11-m-08", ["One-step error = ψ₀εₜ₊₁ = εₜ₊₁.", "Variance σ²."], L="B")
add("ts-t11-m-09", ["ŷ(1) = −θεₜ = −0.6 × 2 = −1.2.", "ŷ(2): only future shocks.", "= 0."], L="D")
check("ts-t11-m-10", 0.6 ** 12 < 0.0025)
add("ts-t11-m-10", ["0.6¹² ≈ 0.002: the 12-step forecast is the mean.", "Matching the mean is expected.", "So C."], L="C")
M("ts-t11-m-11", "Tool: error variance grows from σ² to γ₀; an MA(q) is forecastable q steps.",
  {"B": "the one-step error is εₜ₊₁ whatever the model", "D": "an MA(2) is forecastable two steps, not three"})
check("ts-t11-m-12", abs(1 / sqrt(0.51) - 1.400) < 5e-4)
add("ts-t11-m-12", ["Variance: σ² → σ²/(1 − φ²).", "Width scales as the SD.", "Factor 1/√(1 − φ²)."], L="B")
add("ts-t11-m-13", ["Widths should grow towards ±z√γ₀.", "Flat only for white noise (ψⱼ = 0, j ≥ 1).", "So D."], L="D")
check("ts-t11-m-14", abs(0.5 * 2 + 0.3 * 1 - 1.3) < 1e-12 and abs(0.5 * 1.3 + 0.3 * 2 - 1.25) < 1e-12)
add("ts-t11-m-14", ["ŷ(1) = 0.5(2) + 0.3(1) = 1.3.", "ŷ(2) = 0.5(1.3) + 0.3(2).", "= 1.25."], L="C")
add("ts-t11-m-15", ["New error eₜ(1) revises every forecast.", "By weight ψₖ₋₁.", "So B."], L="B")
add("ts-t11-m-16", ["Random walk forecast = current value: 7.", "Error variance kσ² = 4."], L="D")
M("ts-t11-m-17", "Tool: forecast functions follow the ACF's difference equation.",
  {"B": "complex roots make the forecast oscillate", "D": "they satisfy the same difference equation"})
check("ts-t11-m-18", math.ceil(log(0.1) / log(0.81)) == 11)
add("ts-t11-m-18", ["1 − φ^(2k) = 0.9 ⇒ 0.81ᵏ = 0.1.", "k = ln 0.1/ln 0.81 ≈ 10.9.", "k = 11."], L="C")
add("ts-t11-m-19", ["Parameters fitted on the forecast period know the future.", "Leakage flatters the model: B."], L="B")
add("ts-t11-m-20", ["E(Y − g)² = E(Y − m)² + E(m − g)² (cross term 0).", "Minimised at g = m.", "So D."], L="D")



# batch 14: sampling t1 to t6 (m19)
def SA(n):
    return f"sampling-{n}"


# t1 Horvitz–Thompson
add(SA("t1-m01"), ["πᵢ = P(unit i is in the final sample).", "So A."], L="A")
add(SA("t1-m02"), ["HT total = Σ_{i∈s} yᵢ/πᵢ.", "So A."], L="A")
add(SA("t1-m03"), ["Weight = 1/πᵢ.", "= 1/0.25.", "= 4."], L="C")
add(SA("t1-m04"), ["A unit with πᵢ = 0 can never be weighted in.", "Need πᵢ > 0: B."], L="B")
add(SA("t1-m05"), ["Ȳ = Y/N.", "Divide the HT total by N: A."], L="A")
add(SA("t1-m06"), ["Design-unbiased: Eₚ(estimator) = target.", "An average over samples: C."], L="C")
add(SA("t1-m07"), ["Ŷ = Σ Iᵢyᵢ/πᵢ over the population.", "E(Iᵢ) = πᵢ cancels the denominator.", "E Ŷ = Σyᵢ = Y: D."], L="D")
add(SA("t1-m08"), ["πᵢⱼ = P(i ∈ s and j ∈ s).", "So D."], L="D")
add(SA("t1-m09"), ["SRSWOR: πᵢ = n/N.", "= 2/5."], L="A")
check(SA("t1-m10"), F(2 * 1, 5 * 4) == F(1, 10))
add(SA("t1-m10"), ["πᵢⱼ = n(n − 1)/[N(N − 1)].", "= 2/20.", "= 1/10."], L="B")
add(SA("t1-m11"), ["The pairwise term divides by πᵢⱼ.", "So C."], L="C")
add(SA("t1-m12"), ["πᵢ > 0: the HT total is still unbiased.", "π₁₂ = 0: that pair's variance term cannot be formed.", "So D."], L="D")
add(SA("t1-m13"), ["Unbiased is about the average over samples.", "One estimate can miss.", "So B."], L="B")
add(SA("t1-m14"), ["True variance ≥ 0.", "An unbiased estimator is random and can go negative.", "So C."], L="C")
check(SA("t1-m15"), F(2, 6) == F(1, 3))
add(SA("t1-m15"), ["n(n − 1)/[N(N − 1)].", "= 2/6.", "= 1/3."], L="A")
check(SA("t1-m16"), abs(12 / 0.4 - 30) < 1e-12)
add(SA("t1-m16"), ["yᵢ/πᵢ.", "= 12/0.4.", "= 30."], L="D")
ht = {s: sum(F(v) / F(2, 3) for v in s) for s in ((10, 20), (10, 30), (20, 30))}
check(SA("t1-m17"), ht[(10, 30)] == 60)
add(SA("t1-m17"), ["πᵢ = 2/3 each.", "10/(2/3) + 30/(2/3) = 15 + 45.", "= 60."], L="B")
vals = sorted(ht.values())
check(SA("t1-m18"), vals == [45, 60, 75] and sum((v - 60) ** 2 for v in vals) / 3 == 150)
add(SA("t1-m18"), ["Mean of 45, 60, 75 = 60.", "Squared deviations 225, 0, 225.", "Average = 150."], L="B")
M(SA("t1-m19"), "Tool: πᵢ > 0 gives an unbiased total; the variance estimator also needs every πᵢⱼ > 0.",
  {"C": "first-order positivity says nothing about pairs"})
M(SA("t1-m20"), "Tool: πᵢ is one unit, πᵢⱼ a pair; summing πᵢ gives the expected sample size.",
  {"A": "that is the definition of πᵢ", "C": "the pair (i, i) is just unit i", "B": "that is the definition of πᵢⱼ",
   "D": "Σπᵢ = E(n) = n for a fixed-size design"})

# t2 stratified
add(SA("t2-m01"), ["Strata partition the population before sampling.", "Non-overlapping subgroups: D."], L="D")
add(SA("t2-m02"), ["ȳ_st = Σ W_hȳ_h with W_h = N_h/N.", "So D."], L="D")
add(SA("t2-m03"), ["W₂ = N₂/N.", "= 300/400.", "= 3/4."], L="D")
add(SA("t2-m04"), ["Proportional: n_h ∝ N_h.", "n_h = nN_h/N."], L="A")
add(SA("t2-m05"), ["Sampling fraction f_h = n_h/N_h.", "So B."], L="B")
add(SA("t2-m06"), ["Neyman (equal costs): n_h ∝ N_hS_h.", "So D."], L="D")
check(SA("t2-m07"), 40 * 80 / 200 == 16)
add(SA("t2-m07"), ["n₁ = n N₁/N.", "= 40 × 80/200.", "= 16."], L="C")
check(SA("t2-m08"), 24 * 300 / 1200 == 6)
add(SA("t2-m08"), ["n₁ = n N₁S₁/ΣN_hS_h.", "= 24 × 300/1200.", "= 6."], L="B")
add(SA("t2-m09"), ["n_h = nN_h/N ⇒ n_h/N_h = n/N.", "Equal sampling fractions: A."], L="A")
add(SA("t2-m10"), ["Independent strata: variances add.", "V = ΣW_h²(1 − f_h)S_h²/n_h."], L="D")
check(SA("t2-m11"), abs(0.25 * 4 / 10 + 0.25 * 16 / 10 - 0.5) < 1e-12)
add(SA("t2-m11"), ["W_h² S_h²/n_h each.", "0.25 × 4/10 + 0.25 × 16/10 = 0.1 + 0.4.", "= 0.5."], L="B")
M(SA("t2-m12"), "Tool: ȳ_st weights by population shares W_h, not sample shares.",
  {"C": "the weights are W_h = N_h/N, not n_h/n"})
add(SA("t2-m13"), ["Equal costs, fixed n: Neyman minimises V(ȳ_st).", "So C."], L="C")
add(SA("t2-m14"), ["Census: f_h = 1, so 1 − f_h = 0.", "Contribution zero: C."], L="C")
check(SA("t2-m15"), 32 * 1200 / 1600 == 24)
add(SA("t2-m15"), ["n₂ = n N₂S₂/ΣN_hS_h.", "= 32 × 1200/1600.", "= 24."], L="C")
M(SA("t2-m16"), "Tool: cost-adjusted Neyman, n_h ∝ N_hS_h/√c_h.",
  {"D": "the cost enters as √c_h, not c_h"})
check(SA("t2-m17"), 600 / sqrt(1) == 1200 / sqrt(4))
add(SA("t2-m17"), ["Weights N_hS_h/√c_h.", "600/1 = 600 and 1200/2 = 600.", "Ratio 1 : 1."], L="A")
add(SA("t2-m18"), ["Homogeneous strata: small S_h.", "Only within-stratum variation enters V.", "So C."], L="C")
add(SA("t2-m19"), ["Ŷ_h = N_hȳ_h.", "Ŷ = ΣN_hȳ_h."], L="B")
add(SA("t2-m20"), ["After rounding check Σn_h = n.", "And 0 ≤ n_h ≤ N_h.", "So B."], L="B")

# t3 ratio and regression
add(SA("t3-m01"), ["Ratio estimator: ȳ × X̄/x̄.", "So D."], L="D")
add(SA("t3-m02"), ["Regression estimator: ȳ + b(X̄ − x̄).", "So A."], L="A")
add(SA("t3-m03"), ["Ratio estimation assumes y ∝ x.", "A line through the origin: D."], L="D")
add(SA("t3-m04"), ["X̄ is the known population mean of x.", "So B."], L="B")
add(SA("t3-m05"), ["X̄/x̄ = 1.", "Estimate = ȳ."], L="C")
add(SA("t3-m06"), ["Regression adds b(X̄ − x̄) to ȳ.", "So B."], L="B")
check(SA("t3-m07"), 12 * 4 / 3 == 16)
add(SA("t3-m07"), ["ȳ X̄/x̄.", "= 12 × 4/3.", "= 16."], L="D")
check(SA("t3-m08"), 20 + 2 * (6 - 5) == 22)
add(SA("t3-m08"), ["ȳ + b(X̄ − x̄).", "= 20 + 2 × 1.", "= 22."], L="C")
add(SA("t3-m09"), ["A ratio of random means is generally biased.", "The bias is of order 1/n.", "So B."], L="B")
add(SA("t3-m10"), ["Approximate variance uses eᵢ = yᵢ − Rxᵢ.", "So C."], L="C")
check(SA("t3-m11"), 30 * 8 / 6 == 40)
add(SA("t3-m11"), ["ȳ X̄/x̄.", "= 30 × 8/6.", "= 40."], L="D")
M(SA("t3-m12"), "Tool: ratio scales by X̄/x̄, regression adds b(X̄ − x̄); both use x.",
  {"C": "a ratio estimator is generally biased"})
add(SA("t3-m13"), ["Ratio forces the line through the origin.", "Regression allows an intercept.", "So B."], L="B")
check(SA("t3-m14"), 50 + 1.5 * 2 == 53)
add(SA("t3-m14"), ["ȳ + b(X̄ − x̄).", "= 50 + 1.5 × 2.", "= 53."], L="C")
add(SA("t3-m15"), ["V(ȳ_R) ≈ (1 − f)S_e²/n.", "eᵢ = yᵢ − Rxᵢ.", "So A."], L="A")
M(SA("t3-m16"), "Tool: auxiliary information helps on average, not in every sample.",
  {"D": "no estimator guarantees a smaller error in every sample"})
check(SA("t3-m17"), 18 * 9 / 6 == 27)
add(SA("t3-m17"), ["ȳ X̄/x̄.", "= 18 × 1.5.", "= 27."], L="C")
add(SA("t3-m18"), ["X̄ < x̄ ⇒ X̄/x̄ < 1.", "ȳ is scaled down: A."], L="A")
add(SA("t3-m19"), ["b(X̄ − x̄) = 0.", "Estimate = ȳ."], L="B")
check(SA("t3-m20"), 10 / 8 == 1.25)
add(SA("t3-m20"), ["Factor X̄/x̄.", "= 10/8.", "= 1.25."], L="D")

# t4 cluster sampling
add(SA("t4-m01"), ["PSU = the cluster.", "So B."], L="B")
add(SA("t4-m02"), ["One-stage: every element in a selected cluster.", "So C."], L="C")
add(SA("t4-m03"), ["Mean cluster total t̄_s, expanded by M.", "Ŷ = M t̄_s."], L="D")
add(SA("t4-m04"), ["f_c = clusters sampled/clusters in population.", "= n/M."], L="A")
add(SA("t4-m05"), ["Equal sizes m, ICC ρ.", "DEFF ≈ 1 + (m − 1)ρ."], L="B")
add(SA("t4-m06"), ["ρ > 0 makes (m − 1)ρ > 0.", "DEFF > 1: D."], L="D")
add(SA("t4-m07"), ["M/n.", "= 20/4.", "= 5."], L="D")
check(SA("t4-m08"), 20 * (20 + 25 + 30 + 25) / 4 == 500)
add(SA("t4-m08"), ["Mean cluster total = 100/4 = 25.", "Ŷ = M × 25.", "= 500."], L="A")
add(SA("t4-m09"), ["M clusters × m elements.", "N = Mm."], L="A")
check(SA("t4-m10"), 1 + 7 * 0.25 == 2.75)
add(SA("t4-m10"), ["1 + (m − 1)ρ.", "= 1 + 7 × 0.25.", "= 2.75."], L="D")
add(SA("t4-m11"), ["Ŷ = M t̄_s, SRSWOR of cluster totals.", "V = M²(1 − f_c)S_t²/n."], L="A")
M(SA("t4-m12"), "Tool: one-stage = clusters selected, then fully enumerated.",
  {"C": "subsampling within clusters makes it two-stage"})
add(SA("t4-m13"), ["n_eff = n/DEFF.", "So A."], L="A")
add(SA("t4-m14"), ["n/DEFF.", "= 160/2.", "= 80."], L="D")
check(SA("t4-m15"), 12 * (15 + 18 + 21) / 3 == 216)
add(SA("t4-m15"), ["Mean cluster total 54/3 = 18.", "× M = 12.", "= 216."], L="C")
M(SA("t4-m16"), "Tool: DEFF = V_design/V_SRS; the 1 + (m − 1)ρ form assumes equal clusters.",
  {"D": "the simple formula is an approximation, not universal"})
check(SA("t4-m17"), abs(1 + 9 * 0.1 - 1.9) < 1e-12)
add(SA("t4-m17"), ["1 + (m − 1)ρ.", "= 1 + 9 × 0.1.", "= 1.9."], L="C")
add(SA("t4-m18"), ["Clusters gather the fieldwork in few places.", "Lower travel and listing cost: D."], L="D")
add(SA("t4-m19"), ["Unequal sizes: big clusters count for more elements.", "Unweighted mean of means can differ.", "So C."], L="C")
add(SA("t4-m20"), ["ρ = 0: 1 + (m − 1) × 0.", "DEFF = 1."], L="B")

# t5 systematic
add(SA("t5-m01"), ["k = N/n.", "So A."], L="A")
add(SA("t5-m02"), ["Random start among 1, …, k.", "So B."], L="B")
add(SA("t5-m03"), ["Each unit belongs to exactly one of the k samples.", "πᵢ = 1/k (= n/N)."], L="C")
add(SA("t5-m04"), ["A pattern repeating every k units.", "Every sample lands on the same phase: D."], L="D")
add(SA("t5-m05"), ["One sample per start.", "k possible samples."], L="D")
add(SA("t5-m06"), ["11, then 15 → 3, then 19 → 7 (wrap past 12).", "{11, 3, 7}."], L="B")
add(SA("t5-m07"), ["k = N/n.", "= 20/4.", "= 5."], L="B")
add(SA("t5-m08"), ["Start 3, step 5.", "3, 8, 13, 18."], L="A")
add(SA("t5-m09"), ["πᵢ = n/N.", "= 4/20.", "= 1/5."], L="B")
add(SA("t5-m10"), ["Different residue classes never share a start.", "πᵢⱼ = 0."], L="D")
add(SA("t5-m11"), ["k = 36/6 = 6.", "Six starts."], L="D")
M(SA("t5-m12"), "Tool: linear systematic sampling picks one of only k samples.",
  {"C": "only k of the C(N, n) subsets are possible"})
add(SA("t5-m13"), ["Equal weight 1/4 per start.", "(3 + 5 + 7 + 9)/4.", "= 6."], L="C")
check(SA("t5-m14"), sum((v - 6) ** 2 for v in (3, 5, 7, 9)) / 4 == 5)
add(SA("t5-m14"), ["Mean 6.", "Squared deviations 9, 1, 1, 9.", "Average = 5."], L="C")
M(SA("t5-m15"), "Tool: one start gives one sample, so variance needs a model or replication.",
  {"B": "one systematic sample has no unbiased variance estimator without assumptions"})
add(SA("t5-m16"), ["Same residue modulo k ⇒ selected together by one start.", "πᵢⱼ = 1/k."], L="A")
add(SA("t5-m17"), ["k = 8/2 = 4.", "Four samples."], L="C")
add(SA("t5-m18"), ["Each unit is picked by n of the N starts.", "πᵢ = n/N."], L="B")
add(SA("t5-m19"), ["Variance depends on πᵢⱼ and the sample space too.", "Neither follows: C."], L="C")
add(SA("t5-m20"), ["Pattern period 6 = interval 6.", "Every sample hits the same phase.", "Periodicity: B."], L="B")

# t6 PPS (m01–m19)
add(SA("t6-m01"), ["PPS: probability ∝ a size measure.", "So A."], L="A")
add(SA("t6-m02"), ["pᵢ = P(unit i on one draw).", "So B."], L="B")
add(SA("t6-m03"), ["PPS with replacement: Hansen–Hurwitz.", "So C."], L="C")
add(SA("t6-m04"), ["Final inclusion probabilities πᵢ: Horvitz–Thompson.", "So D."], L="D")
add(SA("t6-m05"), ["With replacement: a unit can recur.", "So A."], L="A")
add(SA("t6-m06"), ["Cumulative sizes give intervals ∝ size.", "Draw on that cumulative scale: B."], L="B")
check(SA("t6-m07"), F(3, 6) == F(1, 2))
add(SA("t6-m07"), ["p₃ = 3/(1 + 2 + 3).", "= 3/6.", "= 1/2."], L="C")
add(SA("t6-m08"), ["y/p.", "= 10 ÷ 1/6.", "= 60."], L="D")
add(SA("t6-m09"), ["HH = (1/n)Σ yᵢ/pᵢ over draws.", "One term per draw, repeats included: A."], L="A")
add(SA("t6-m10"), ["Average of n independent draws.", "200/4.", "= 50."], L="D")
add(SA("t6-m11"), ["HT uses final πᵢ.", "Σyᵢ/πᵢ: B."], L="B")
M(SA("t6-m12"), "Tool: pᵢ is per draw; πᵢ is the final inclusion probability — under PPSWOR they differ.",
  {"C": "PPSWOR πᵢ generally differ from the first-draw pᵢ"})
add(SA("t6-m13"), ["p₂ = 3/(2 + 3 + 5).", "= 3/10.", "= 0.3."], L="D")
add(SA("t6-m14"), ["Lahiri: pick a unit and an ordinate at random.", "Accept if ordinate ≤ that unit's size.", "So D."], L="D")
z15 = [F(10) / F(1, 6), F(30) / F(1, 3), F(30) / F(1, 2)]
p15 = [F(1, 6), F(1, 3), F(1, 2)]
check(SA("t6-m15"), sum(p * z for p, z in zip(p15, z15)) == 70)
add(SA("t6-m15"), ["yᵢ/pᵢ = 60, 90, 60.", "E = (1/6)60 + (1/3)90 + (1/2)60.", "= 10 + 30 + 30 = 70."], L="C")
M(SA("t6-m16"), "Tool: HT variance needs πᵢ and πᵢⱼ; πᵢⱼ is design-specific.",
  {"D": "πᵢⱼ is generally not πᵢπⱼ"})
check(SA("t6-m17"), sum(p * z * z for p, z in zip(p15, z15)) == 5100)
add(SA("t6-m17"), ["V(z) = E(z²) − (Ez)².", "= 5100 − 70².", "= 5100 − 4900 = 200."], L="C")
add(SA("t6-m18"), ["pᵢ: per draw. πᵢ: final inclusion.", "So B."], L="B")
add(SA("t6-m19"), ["Distinct units with known πᵢ.", "Use HT: C."], L="C")



# batch 15: sampling t6 (m20) to t10
add(SA("t6-m20"), ["PPS gains when size tracks y.", "Then y/p is nearly constant.", "So B."], L="B")

# t7 multistage and two-phase
add(SA("t7-m01"), ["PSU = unit chosen at the first stage.", "So B."], L="B")
add(SA("t7-m02"), ["SSUs are drawn inside a selected PSU.", "So C."], L="C")
add(SA("t7-m03"), ["Multistage: successive levels of units.", "So B."], L="B")
add(SA("t7-m04"), ["Double sampling = two phases of measurement.", "So C."], L="C")
add(SA("t7-m05"), ["Selected at every stage: chain rule.", "Multiply the conditional probabilities: D."], L="D")
add(SA("t7-m06"), ["Phase two subsamples the phase-one units.", "So B."], L="B")
check(SA("t7-m07"), F(1, 2) * F(1, 3) * F(1, 4) == F(1, 24))
add(SA("t7-m07"), ["Multiply stage probabilities.", "(1/2)(1/3)(1/4).", "= 1/24."], L="C")
add(SA("t7-m08"), ["π = n/M.", "= 2/10.", "= 1/5."], L="A")
add(SA("t7-m09"), ["Conditional fraction mᵢ/Nᵢ.", "= 5/20.", "= 1/4."], L="A")
check(SA("t7-m10"), F(1, 5) * F(1, 4) == F(1, 20))
add(SA("t7-m10"), ["(1/5) × (1/4).", "= 1/20."], L="A")
add(SA("t7-m11"), ["y/π.", "= 12 ÷ 1/20.", "= 240."], L="D")
M(SA("t7-m12"), "Tool: stages select units; phases collect information on subsamples.",
  {"C": "two-stage and two-phase are different ideas"})
check(SA("t7-m13"), F(200, 1000) * F(50, 200) == F(1, 20))
add(SA("t7-m13"), ["(200/1000)(50/200).", "= 0.2 × 0.25.", "= 0.05."], L="C")
add(SA("t7-m14"), ["Phase one: a cheap auxiliary on many units.", "So D."], L="D")
M(SA("t7-m15"), "Tool: overall π = product of conditional stage probabilities.",
  {"D": "they multiply; they do not add"})
add(SA("t7-m16"), ["Weight = 1/π.", "= 80."], L="B")
add(SA("t7-m17"), ["Districts → schools → students.", "Three levels: three-stage."], L="C")
add(SA("t7-m18"), ["Phase two is drawn from the phase-one sample.", "So D."], L="D")
add(SA("t7-m19"), ["Two-stage = two successive levels of units.", "So D."], L="D")
add(SA("t7-m20"), ["(n′/N)(n/n′).", "= n/N."], L="B")

# t8 non-sampling errors
add(SA("t8-m01"), ["Sampling error: only part of the population is observed.", "So D."], L="D")
add(SA("t8-m02"), ["Undercoverage: eligible units missing from the frame.", "So D."], L="D")
add(SA("t8-m03"), ["Unit nonresponse: the whole selected case gives nothing.", "So D."], L="D")
add(SA("t8-m04"), ["Item nonresponse: one question skipped.", "So D."], L="D")
add(SA("t8-m05"), ["A census has no sampling error.", "Non-sampling errors remain: C."], L="C")
add(SA("t8-m06"), ["Error introduced while coding data.", "Processing error: C."], L="C")
add(SA("t8-m07"), ["Missing = 1000 − 900 = 100.", "100/1000.", "= 10%."], L="B")
add(SA("t8-m08"), ["Recorded answer differs from the true value.", "Measurement error: D."], L="D")
add(SA("t8-m09"), ["12/100.", "= 12%."], L="C")
add(SA("t8-m10"), ["Bias depends on how response relates to y.", "The rate alone does not fix it: B."], L="B")
add(SA("t8-m11"), ["The question measures the wrong concept.", "Specification error: A."], L="A")
M(SA("t8-m12"), "Tool: a census removes sampling error, not non-sampling error.",
  {"C": "a census still has coverage, response and processing errors"})
add(SA("t8-m13"), ["4/200.", "= 2%."], L="B")
add(SA("t8-m14"), ["Undercoverage is a frame problem.", "Update and supplement the frame: B."], L="B")
M(SA("t8-m15"), "Tool: frame → coverage; refusal → nonresponse; wrong code → processing; wrong answer → measurement.",
  {"C": "a wrong code entered later is a processing error"})
add(SA("t8-m16"), ["30/150.", "= 20%."], L="C")
add(SA("t8-m17"), ["Wrong construct measured.", "Specification problem: A."], L="A")
add(SA("t8-m18"), ["Measurement error comes from wording and interviewing.", "Pretest and clarify: A."], L="A")
add(SA("t8-m19"), ["Total survey error: sampling + non-sampling together.", "So B."], L="B")
add(SA("t8-m20"), ["50/250.", "= 20%."], L="C")

# t9 nonnegative variance, ordered and unordered estimators
add(SA("t9-m01"), ["Unbiased: right on average.", "One realised value can be negative.", "So A."], L="A")
add(SA("t9-m02"), ["Variance = E(squared deviation) ≥ 0.", "So A."], L="A")
add(SA("t9-m03"), ["Δᵢⱼ = πᵢπⱼ − πᵢⱼ.", "So C."], L="C")
add(SA("t9-m04"), ["SYG = Σ Δᵢⱼ/πᵢⱼ (yᵢ/πᵢ − yⱼ/πⱼ)².", "Squared differences with pair weights: C."], L="C")
add(SA("t9-m05"), ["Each term: (πᵢπⱼ − πᵢⱼ)/πᵢⱼ × square.", "Non-negative when πᵢⱼ ≤ πᵢπⱼ, πᵢⱼ > 0.", "So D."], L="D")
add(SA("t9-m06"), ["Each Des Raj term uses the earlier draws.", "Order matters: D."], L="D")
check(SA("t9-m07"), abs((0.4 * 0.5 - 0.15) / 0.15 - 1 / 3) < 1e-12)
add(SA("t9-m07"), ["(πᵢπⱼ − πᵢⱼ)/πᵢⱼ.", "= (0.20 − 0.15)/0.15.", "= 1/3."], L="C")
add(SA("t9-m08"), ["The pair term divides by πᵢⱼ.", "πᵢⱼ = 0: the term cannot be formed.", "So D."], L="D")
check(SA("t9-m09"), abs(0.3 * 0.4 - 0.10 - 0.02) < 1e-12)
add(SA("t9-m09"), ["πᵢπⱼ − πᵢⱼ.", "= 0.12 − 0.10.", "= 0.02."], L="B")
add(SA("t9-m10"), ["The unbiased HT variance estimator can go negative.", "So D."], L="D")
t1_, t2_ = 10 / 0.2, 10 + 12 * (1 - 0.2) / 0.3
check(SA("t9-m11"), abs((t1_ + t2_) / 2 - 46) < 1e-9)
add(SA("t9-m11"), ["t₁ = y₁/p₁ = 50.", "t₂ = y₁ + y₂(1 − p₁)/p₂ = 10 + 32 = 42.", "Ŷ = (50 + 42)/2 = 46."], L="C")
M(SA("t9-m12"), "Tool: the true variance is ≥ 0; an unbiased estimate of it need not be.",
  {"C": "a negative estimate says nothing about the true variance's sign"})
check(SA("t9-m13"), abs(0.25 * 0.8 ** 2 * (50 - 40) ** 2 - 16) < 1e-9)
add(SA("t9-m13"), ["v = ¼(1 − p₁)²(y₁/p₁ − y₂/p₂)².", "= ¼ × 0.64 × (50 − 40)².", "= 16."], L="C")
add(SA("t9-m14"), ["Murthy averages the two ordered estimates.", "Weights by the order probabilities: D."], L="D")
M(SA("t9-m15"), "Tool: unordered = invariant to the order, still using the pᵢ.",
  {"D": "Murthy's estimator still uses the selection probabilities"})
check(SA("t9-m16"), abs((0.7 * 50 + 0.8 * 40) / 1.5 - 44.6667) < 5e-5)
add(SA("t9-m16"), ["[(1 − p₂)z₁ + (1 − p₁)z₂]/(2 − p₁ − p₂).", "= (35 + 32)/1.5.", "≈ 44.6667."], L="B")
add(SA("t9-m17"), ["Averaging over the order is Rao–Blackwellisation.", "Never less efficient: B."], L="B")
add(SA("t9-m18"), ["Each term = non-negative coefficient × square.", "Sum ≥ 0: A."], L="A")
add(SA("t9-m19"), ["¼(1 − p₁)²(z₁ − z₂)².", "A square: never negative.", "So B."], L="B")
v20 = 0.8 * 0.6 * 0.4 / (2 - 0.6) ** 2 * (50 - 40) ** 2
check(SA("t9-m20"), abs(v20 - 9.7959) < 5e-5)
add(SA("t9-m20"), ["(1 − p₁)(1 − p₂)(1 − p₁ − p₂)/(2 − p₁ − p₂)² × (z₁ − z₂)².",
                   "= 0.8 × 0.6 × 0.4/1.4² × 100 = 19.2/1.96.", "≈ 9.7959."], L="B")

# t10 SRSWR and SRSWOR
add(SA("t10-m01"), ["With replacement: the unit goes back.", "So B."], L="B")
add(SA("t10-m02"), ["Repeats possible only with replacement.", "SRSWR: C."], L="C")
add(SA("t10-m03"), ["SRSWR restores the population each draw.", "Independent draws: D."], L="D")
add(SA("t10-m04"), ["E(ȳ) = Ȳ under both designs.", "So D."], L="D")
add(SA("t10-m05"), ["Code yᵢ = 1 if the unit has the trait, else 0.", "p = mean of those indicators: A."], L="A")
add(SA("t10-m06"), ["n independent draws, each variance σ²_N.", "V(ȳ) = σ²_N/n."], L="A")
add(SA("t10-m07"), ["With S² (divisor N − 1): V(ȳ) = (1 − n/N)S²/n.", "So B."], L="B")
add(SA("t10-m08"), ["S² = Nσ²_N/(N − 1).", "(1 − n/N)S²/n = [(N − n)/(N − 1)]σ²_N/n.", "So C."], L="C")
add(SA("t10-m09"), ["FPC = (N − n)/(N − 1).", "= 8/9."], L="A")
check(SA("t10-m10"), abs(0.4 * 0.6 / 2 - 0.12) < 1e-12)
add(SA("t10-m10"), ["P(1 − P)/n.", "= 0.24/2.", "= 0.12."], L="B")
check(SA("t10-m11"), abs(0.12 * 3 / 4 - 0.09) < 1e-12)
add(SA("t10-m11"), ["WR variance × (N − n)/(N − 1).", "= 0.12 × 3/4.", "= 0.09."], L="C")
add(SA("t10-m12"), ["n = N: the sample is the population.", "ȳ = Ȳ exactly: variance 0."], L="C")
M(SA("t10-m13"), "Tool: ȳ is unbiased under both; SRSWOR gains the FPC.",
  {"A": "E(ȳ) = Ȳ under both designs", "C": "without replacement, each draw depends on the earlier ones"})
add(SA("t10-m14"), ["All C(N, n) unordered samples are equally likely.", "1/C(N, n)."], L="B")
add(SA("t10-m15"), ["σ²_N/n.", "= 25/5.", "= 5."], L="C")
check(SA("t10-m16"), F(15, 19) * 5 == F(75, 19))
add(SA("t10-m16"), ["[(N − n)/(N − 1)]σ²_N/n.", "= (15/19) × 5.", "= 75/19."], L="A")
add(SA("t10-m17"), ["A drawn unit is not returned.", "The pool changes for the next draw: B."], L="B")
M(SA("t10-m18"), "Tool: both proportions are unbiased; SRSWOR has the smaller variance.",
  {"C": "SRSWOR, not SRSWR, has the smaller variance", "D": "a census has zero sampling variance"})
add(SA("t10-m19"), ["1 < n < N ⇒ N − n < N − 1.", "Factor below one: D."], L="D")
add(SA("t10-m20"), ["(1 − n/N)S²/n goes with S² on divisor N − 1.", "So C."], L="C")



# batch 16: multivariate t1 to t9
def MV(n):
    return f"mv-{n}"


# data repairs: explanations and checks that kept authoring notes or gave the wrong reason
repair(MV("t1-m-12"), "the explanation gave the wrong reason for D being false",
       explanation="A, B and C are true. D is false: the conditional mean is μ₂ + Σ₂₁Σ₁₁⁻¹(x₁ − μ₁), which moves with x₁ unless Σ₂₁ = 0.")
repair(MV("t3-m-15"), "the explanation described statements the item does not make",
       explanation="A, B and D are true. C is false: zero covariance gives independence under joint normality, but not in general, so PC scores are uncorrelated and need not be independent.")
repair(MV("t4-m-07"), "the explanation kept an authoring note about the options",
       explanation="The multiplier is (n − p)/[p(n − 1)] = 8/18 = 4/9, so F = (4/9) × 8 = 32/9 ≈ 3.556.",
       check="F = (10 − 2) × 8/[2 × (10 − 1)] = 64/18 = 32/9 ≈ 3.556.")
repair(MV("t4-m-10"), "the arithmetic check kept an authoring note",
       check="S⁻¹ = diag(1, 1/4), so d′S⁻¹d = 1²/1 + 2²/4 = 1 + 1 = 2.")
repair(MV("t4-m-16"), "the arithmetic check kept an authoring query",
       check="Multiplier (6 − 2)/[2 × (6 − 1)] = 4/10 = 0.4; F = 0.4 × 10 = 4.")
repair(MV("t4-m-19"), "the explanation referred to a determinant check the item does not list",
       explanation="A, B and D are valid checks: S must be symmetric, invertible, and the statistic carries the factor n. C is wrong: the off-diagonal covariances are exactly what S⁻¹ adjusts for.")
repair(MV("t7-m-17"), "the explanation kept an authoring note about option order",
       explanation="The mean is (3, 3)′. The centred outer-product sum is [[6,3],[3,2]]; dividing by n = 3 gives [[2,1],[1,2/3]].")
repair(MV("t8-m-18"), "the explanation gave the wrong reason for C being false",
       explanation="A, B and D are true. C is false: with a common covariance the quadratic terms cancel, so LDA boundaries are linear.")

# t1 MVN conditionals
add(MV("t1-m-01"), ["Any subvector of an MVN vector is MVN.", "So A."], L="A")
add(MV("t1-m-02"), ["Marginal: just read off the block.", "Cov(X₂) = Σ₂₂: B.", "Trap: the Schur complement is the conditional, not the marginal."], L="B")
add(MV("t1-m-03"), ["Conditional covariance = Schur complement of Σ₁₁.", "Σ₂₂ − Σ₂₁Σ₁₁⁻¹Σ₁₂: C."], L="C")
add(MV("t1-m-04"), ["Jointly normal: zero covariance ⇔ independence.", "So D."], L="D")
add(MV("t1-m-05"), ["Σ₂₂ − Σ₂₁Σ₁₁⁻¹Σ₁₂ has no x₁ in it.", "Only the mean shifts: A."], L="A")
check(MV("t1-m-06"), F(9) - F(2) ** 2 / 4 == 8)
add(MV("t1-m-06"), ["Var(Y|X) = Var(Y) − Cov²/Var(X).", "= 9 − 4/4.", "= 8."], L="B")
check(MV("t1-m-07"), 20 + F(2, 4) * (12 - 10) == 21)
add(MV("t1-m-07"), ["E(Y|X = x) = μY + (Cov/Var X)(x − μX).", "= 20 + (2/4)(2).", "= 21."], L="C")
add(MV("t1-m-08"), ["Σ₂₁ = Cov(X₂, X₁): rows from X₂, columns from X₁.", "q × p: D."], L="D")
add(MV("t1-m-09"), ["Marginal keeps its own mean and block.", "Nₚ(μ₁, Σ₁₁): A."], L="A")
check(MV("t1-m-10"), abs(25 * (1 - 0.36) - 16) < 1e-12)
add(MV("t1-m-10"), ["σY²(1 − ρ²).", "= 25 × 0.64.", "= 16."], L="B")
add(MV("t1-m-11"), ["Regression of Y on X: slope = Cov(X,Y)/Var(X).", "So C."], L="C")
M(MV("t1-m-12"), "Tool: marginals are blocks; conditionals shift the mean with x₁ and shrink the covariance.",
  {"C": "Σ₂₂ − Σ₂₁Σ₁₁⁻¹Σ₁₂ contains no x₁", "D": "the conditional mean moves with x₁ unless Σ₂₁ = 0"})
check(MV("t1-m-13"), F(3, 9) == F(1, 3))
add(MV("t1-m-13"), ["Cov/Var(X).", "= 3/9.", "= 1/3."], L="A")
add(MV("t1-m-14"), ["Σ₂₂ − Σ₂₁Σ₁₁⁻¹Σ₁₂ is the Schur complement.", "So B."], L="B")
add(MV("t1-m-15"), ["Conditional independence ↔ zero in the precision matrix Σ⁻¹.", "Trap: a zero in Σ is marginal independence.", "So C."], L="C")
s21 = np.array([[2.0], [4.0]])
cc = np.array([[5.0, 1], [1, 12]]) - s21 @ s21.T / 2
check(MV("t1-m-16"), np.allclose(cc, [[3, -3], [-3, 4]]))
add(MV("t1-m-16"), ["Adjustment Σ₂₁Σ₁₁⁻¹Σ₁₂ = [[2],[4]](1/2)[2, 4] = [[2,4],[4,8]].",
                    "[[5,1],[1,12]] − [[2,4],[4,8]].", "= [[3,−3],[−3,4]]."], L="D")
add(MV("t1-m-17"), ["Σ₁₂ = 0: mean adjustment 0, covariance adjustment 0.", "Mean μ₂, covariance Σ₂₂: A."], L="A")
check(MV("t1-m-18"), F(9) - F(36, 16) == F(27, 4))
add(MV("t1-m-18"), ["9 − (−6)²/16.", "= 9 − 9/4.", "= 27/4.", "Trap: the sign of Cov does not matter; it is squared."], L="B")
M(MV("t1-m-19"), "Tool: marginal covariance Σ₂₂; conditional covariance Σ₂₂ minus the adjustment.",
  {"B": "conditioning subtracts Σ₂₁Σ₁₁⁻¹Σ₁₂ from Σ₂₂", "D": "the conditional covariance differs from Σ₂₂ unless Σ₁₂ = 0"})
M(MV("t1-m-20"), "Tool: check invertibility, shapes (q×p) and symmetry.",
  {"D": "Σ₂₁Σ₁₁⁻¹Σ₁₂ is (q×p)(p×p)(p×q) = q×q"})

# t2 partial and multiple correlation
add(MV("t2-m-01"), ["No variable held fixed.", "Simple correlation: A."], L="A")
add(MV("t2-m-02"), ["The subscript after the dot is controlled.", "r₁₂·₃ controls X₃: C."], L="C")
add(MV("t2-m-03"), ["r₁₂·₃ = (r₁₂ − r₁₃r₂₃)/√[(1 − r₁₃²)(1 − r₂₃²)].", "Numerator r₁₂ − r₁₃r₂₃: B."], L="B")
add(MV("t2-m-04"), ["Regress X₁ and X₂ on X₃.", "Correlate the residuals: D."], L="D")
add(MV("t2-m-05"), ["R = √R² ≥ 0.", "So A."], L="A")
add(MV("t2-m-06"), ["One predictor: R² = r².", "So C."], L="C")
check(MV("t2-m-07"), abs(0.70 - 0.50 * 0.40 - 0.50) < 1e-12)
add(MV("t2-m-07"), ["r₁₂ − r₁₃r₂₃.", "= 0.70 − 0.20.", "= 0.50."], L="D")
check(MV("t2-m-08"), abs(1 - 0.36 - 0.64) < 1e-12)
add(MV("t2-m-08"), ["1 − 0.60².", "= 1 − 0.36.", "= 0.64."], L="A")
add(MV("t2-m-09"), ["R² = r′R_XX⁻¹r.", "So A."], L="A")
add(MV("t2-m-10"), ["R² = (r_Y1² + r_Y2² − 2r_Y1r_Y2r₁₂)/(1 − r₁₂²).", "Denominator 1 − r₁₂²: C."], L="C")
check(MV("t2-m-11"), abs(0.36 + 0.25 - 2 * 0.6 * 0.5 * 0.2 - 0.49) < 1e-12)
add(MV("t2-m-11"), ["r_Y1² + r_Y2² − 2r_Y1r_Y2r₁₂.", "= 0.36 + 0.25 − 0.12.", "= 0.49."], L="C")
add(MV("t2-m-12"), ["r₁₂ = 0: cross-term 0, denominator 1.", "R² = r_Y1² + r_Y2²: D."], L="D")
M(MV("t2-m-13"), "Tool: partial r = correlation of residuals after linear control.",
  {"C": "residuals can be negatively correlated", "D": "zero partial correlation means no linear conditional association, not independence in general"})
add(MV("t2-m-14"), ["Precision = inverse covariance.", "Σ⁻¹: C."], L="C")
check(MV("t2-m-15"), abs(1 - 0.3 ** 2 - 0.91) < 1e-12)
add(MV("t2-m-15"), ["det = 1 − r₁₂².", "= 1 − 0.09.", "= 0.91."], L="D")
add(MV("t2-m-16"), ["|r₁₂| = 1 ⇒ det = 1 − 1 = 0.", "Singular: A."], L="A")
add(MV("t2-m-17"), ["ρᵢⱼ·rest = −Kᵢⱼ/√(KᵢᵢKⱼⱼ).", "Trap: the minus sign.", "So B."], L="B")
add(MV("t2-m-18"), ["R = +√R².", "= √0.49 = 0.70."], L="B")
M(MV("t2-m-19"), "Tool: R² is the coefficient of determination; R is its non-negative root.",
  {"C": "one predictor: R² = r²", "D": "R is the non-negative root, never negative"})
M(MV("t2-m-20"), "Tool: partial r controls variables; multiple R links Y to a predictor set.",
  {"B": "multiple R correlates Y with its best linear predictor from the set", "D": "they answer different questions"})

# t3 PCA
add(MV("t3-m-01"), ["Var(PC1) = largest eigenvalue.", "= 5."], L="D")
add(MV("t3-m-02"), ["Σλ = trace.", "Correlation matrix: diagonal all 1.", "Trace = 3."], L="D")
add(MV("t3-m-03"), ["Orthogonal eigenvectors ⇒ zero covariance between scores.", "Uncorrelated, not necessarily independent: B."], L="B")
add(MV("t3-m-04"), ["PC1 maximises variance.", "Largest eigenvalue: B."], L="B")
add(MV("t3-m-05"), ["Different units: standardise first.", "Use the correlation matrix: A."], L="A")
add(MV("t3-m-06"), ["Total variance = Σλ.", "= 1.6 + 0.4 = 2.", "Equals p for a correlation matrix."], L="D")
ev = np.linalg.eigvalsh(np.array([[4.0, 2], [2, 4]]))
check(MV("t3-m-07"), np.allclose(sorted(ev), [2, 6]))
add(MV("t3-m-07"), ["Shortcut for [[a,b],[b,a]]: λ = a ± b.", "4 ± 2 = 6, 2.", "Largest = 6."], L="C")
add(MV("t3-m-08"), ["λ₁/Σλ.", "= 6/8.", "= 75%."], L="C")
add(MV("t3-m-09"), ["Diagonal Σ: the eigenvectors are the axes.", "Largest variance 9 is X₁: C."], L="C")
add(MV("t3-m-10"), ["Var(aᵀX) = aᵀΣa.", "So A."], L="A")
check(MV("t3-m-11"), abs((2.5 + 1.2) / 5.0 - 0.74) < 1e-12)
add(MV("t3-m-11"), ["(2.5 + 1.2)/(2.5 + 1.2 + 0.8 + 0.5).", "= 3.7/5.", "= 74%."], L="C")
add(MV("t3-m-12"), ["Distinct PC scores have zero covariance.", "Uncorrelated: B.", "Trap: independence needs normality."], L="B")
add(MV("t3-m-13"), ["λ = aᵀΣa for a unit eigenvector a: a variance.", "Variance ≥ 0 ⇒ PSD: B."], L="B")
add(MV("t3-m-14"), ["(4 + 3)/10.", "= 70%."], L="D")
M(MV("t3-m-15"), "Tool: λ = variance of its score; orthonormal eigenbasis; Σλ = trace.",
  {"C": "zero covariance implies independence only under joint normality"})
add(MV("t3-m-16"), ["Σλ = trace = p.", "Average = p/p = 1."], L="B")
check(MV("t3-m-17"), np.allclose(sorted(np.linalg.eigvalsh(np.array([[5.0, 1], [1, 5]]))), [4, 6]))
add(MV("t3-m-17"), ["λ = a ± b = 5 ± 1 = 6, 4.", "6/10.", "= 60%."], L="C")
M(MV("t3-m-18"), "Tool: a repeated eigenvalue fixes a subspace, not a unique basis.",
  {"B": "any orthonormal basis of the eigenspace is valid, so no particular basis is unique"})
check(MV("t3-m-19"), F(3 + 1, 3 + 1 + 0) == 1)
add(MV("t3-m-19"), ["(3 + 1)/(3 + 1 + 0).", "= 4/4.", "= 100%: a zero eigenvalue adds no variance."], L="D")
M(MV("t3-m-20"), "Tool: a repeated top eigenvalue gives a whole maximising subspace.",
  {"B": "the basis of a repeated eigenspace is not unique"})

# t4 Hotelling T²
add(MV("t4-m-01"), ["T² tests H₀: μ = μ₀ for a vector mean.", "So A."], L="A")
add(MV("t4-m-02"), ["T² = n(x̄ − μ₀)′S⁻¹(x̄ − μ₀).", "Factor n: B."], L="B")
add(MV("t4-m-03"), ["Unbiased S divides by n − 1.", "So C."], L="C")
add(MV("t4-m-04"), ["F = (n − p)T²/[p(n − 1)] ~ F(p, n − p).", "Numerator df p: D."], L="D")
add(MV("t4-m-05"), ["Denominator df n − p.", "= 9 − 2 = 7."], L="A")
add(MV("t4-m-06"), ["Pairs → differences dᵢ = xᵢ − yᵢ.", "One-sample T² on the d's: B."], L="B")
check(MV("t4-m-07"), F(10 - 2, 2 * (10 - 1)) * 8 == F(32, 9))
add(MV("t4-m-07"), ["F = (n − p)T²/[p(n − 1)].", "= 8 × 8/18 = 64/18.", "= 32/9 ≈ 3.556."], L="C")
add(MV("t4-m-08"), ["Diagonal inverse: reciprocal entries.", "diag(1/4, 1): D."], L="D")
add(MV("t4-m-09"), ["T² needs S⁻¹.", "S must be nonsingular: A."], L="A")
check(MV("t4-m-10"), F(1, 1) + F(4, 4) == 2)
add(MV("t4-m-10"), ["S⁻¹ = diag(1, 1/4).", "1²/1 + 2²/4.", "= 2."], L="B")
add(MV("t4-m-11"), ["(n − p)T²/[p(n − 1)] ~ F(p, n − p).", "So C."], L="C")
M(MV("t4-m-12"), "Tool: T² = n d′S⁻¹d, S on divisor n − 1, F on (p, n − p).",
  {"B": "the statistic carries the factor n"})
check(MV("t4-m-13"), F(12 - 3, 3 * (12 - 1)) * 9 == F(27, 11))
add(MV("t4-m-13"), ["(n − p)T²/[p(n − 1)].", "= 9 × 9/33 = 81/33.", "= 27/11 ≈ 2.455."], L="A")
add(MV("t4-m-14"), ["Paired: H₀ says the mean difference vector is 0.", "So B."], L="B")
add(MV("t4-m-15"), ["S⁻¹ rescales each variable and removes correlation.", "So C."], L="C")
check(MV("t4-m-16"), F(6 - 2, 2 * (6 - 1)) * 10 == 4)
add(MV("t4-m-16"), ["(n − p)/[p(n − 1)] = 4/10.", "0.4 × 10.", "= 4."], L="D")
M(MV("t4-m-17"), "Tool: one-sample uses S; two-sample pools S with its own scaling and df (p, N − p − 1).",
  {"B": "the pooled two-sample statistic has its own scaling, n₁n₂/(n₁ + n₂)"})
add(MV("t4-m-18"), ["S PD ⇒ S⁻¹ PD.", "d ≠ 0 ⇒ d′S⁻¹d > 0: B."], L="B")
M(MV("t4-m-19"), "Tool: S symmetric, invertible, and the factor n present.",
  {"C": "the off-diagonal covariances are what S⁻¹ adjusts for"})
add(MV("t4-m-20"), ["n − p.", "= 7 − 3 = 4."], L="D")

# t5 Wishart
add(MV("t5-m-01"), ["(p×1)(1×p).", "= p×p: A."], L="A")
add(MV("t5-m-02"), ["Wₚ(n, Σ): p = matrix order.", "So B."], L="B")
add(MV("t5-m-03"), ["W = Σ₁ⁿ ZᵢZᵢ′.", "df = n terms: C."], L="C")
add(MV("t5-m-04"), ["Each ZZ′ is symmetric.", "A sum of symmetric matrices is symmetric: D."], L="D")
add(MV("t5-m-05"), ["df = number of vectors.", "= 5. (3 is the dimension.)"], L="A")
add(MV("t5-m-06"), ["E(ZZ′) = Σ for each term.", "n terms: nΣ."], L="B")
add(MV("t5-m-07"), ["Independent, same Σ: df add.", "3 + 4 = 7."], L="C")
add(MV("t5-m-08"), ["Cov = Σ⁻¹ᐟ²ΣΣ⁻¹ᐟ².", "= Iₚ: D."], L="D")
add(MV("t5-m-09"), ["One df spent on x̄.", "(n − 1)S ~ Wₚ(n − 1, Σ): A."], L="A")
add(MV("t5-m-10"), ["Read the notation Wₚ(n, Σ): p = 4, n = 6, Σ = 2I₄.", "W₄(6, 2I₄): B."], L="B")
add(MV("t5-m-11"), ["AWA′ ~ Wₚ(n, AΣA′).", "So C."], L="C")
M(MV("t5-m-12"), "Tool: Wₚ(n, Σ) — p the order, n the count, Σ the scale.",
  {"D": "the order is p; n counts vectors, and they need not match"})
add(MV("t5-m-13"), ["Sum ~ W₃(2 + 5, Σ).", "E = 7Σ."], L="A")
add(MV("t5-m-14"), ["x̄ ⫫ S under iid MVN sampling.", "So B."], L="B")
add(MV("t5-m-15"), ["n ≥ p vectors span ℝᵖ with probability 1.", "So C."], L="C")
add(MV("t5-m-16"), ["W₄(2, I₄) + W₄(3, I₄).", "= W₄(5, I₄)."], L="D")
M(MV("t5-m-17"), "Tool: independent, same scale, same order ⇒ the df add.",
  {"C": "the df need not be equal; they are added", "D": "the matrices must have the same order to be added"})
add(MV("t5-m-18"), ["Whitening: Σ → I₄.", "Order 4 and df 9 unchanged: W₄(9, I₄)."], L="A")
add(MV("t5-m-19"), ["n − 1 = 8.", "n = 9."], L="C")
M(MV("t5-m-20"), "Tool: (n − 1)S ~ Wₚ(n − 1, Σ) and x̄ ⫫ S under normality.",
  {"C": "with the mean estimated, the df is n − 1, not n", "D": "x̄ and S are independent under normal sampling"})

# t6 canonical correlation
add(MV("t6-m-01"), ["C is p×q: rank ≤ min(p, q).", "So A."], L="A")
add(MV("t6-m-02"), ["Max corr(a′X, b′Y) over a and b.", "So B."], L="B")
add(MV("t6-m-03"), ["Σ₁₂ = Cov(X, Y).", "Cross-covariances: C."], L="C")
add(MV("t6-m-04"), ["Singular values of Σ₁₁⁻¹ᐟ²Σ₁₂Σ₂₂⁻¹ᐟ².", "= canonical correlations: D."], L="D")
add(MV("t6-m-05"), ["Eigenvalue of C′C = ρ².", "ρ = √0.81 = 0.90."], L="A")
add(MV("t6-m-06"), ["Σ₁₁⁻¹ᐟ² = Σ₂₂⁻¹ᐟ² = I.", "C = Σ₁₂: B."], L="B")
add(MV("t6-m-07"), ["min(3, 2).", "= 2."], L="C")
add(MV("t6-m-08"), ["ρ₁² = 0.49.", "ρ₁ = 0.70."], L="D")
add(MV("t6-m-09"), ["(p×p)(p×q)(q×q).", "= p×q: A."], L="A")
add(MV("t6-m-10"), ["Each new pair is uncorrelated with the earlier variates.", "So B."], L="B")
Cm = np.diag([1 / 2, 1]) @ np.eye(2) @ np.diag([1, 1 / 3])
check(MV("t6-m-11"), abs(np.linalg.svd(Cm, compute_uv=False).max() - 0.5) < 1e-12)
add(MV("t6-m-11"), ["C = diag(1/2, 1) · I · diag(1, 1/3).", "= diag(1/2, 1/3).", "Largest singular value 1/2."], L="C")
M(MV("t6-m-12"), "Tool: canonical ρ maximises correlation over composites; 0 ≤ ρ ≤ 1; at most min(p, q).",
  {"D": "an optimised composite correlation need not equal any raw pairwise correlation"})
add(MV("t6-m-13"), ["√0.36 = 0.6.", "√0.04 = 0.2."], L="A")
add(MV("t6-m-14"), ["Σ symmetric ⇒ Σ₂₁ = Σ₁₂′.", "So B."], L="B")
add(MV("t6-m-15"), ["Singular values = |diagonal| = 0.6, 0.2.", "Largest 0.60."], L="C")
add(MV("t6-m-16"), ["Eigenvalues of C′C are ρ².", "Asked for ρ²: report the eigenvalue itself: D."], L="D")
check(MV("t6-m-17"), abs(sqrt(0.40) - 0.632) < 5e-4)
add(MV("t6-m-17"), ["ρ² = 0.40.", "ρ = √0.40 ≈ 0.632."], L="A")
M(MV("t6-m-18"), "Tool: eigenvalues of C′C are squared canonical correlations.",
  {"C": "the eigenvalues are ρ², not ρ"})
r19 = np.roots([1, -0.5, 0.04])
check(MV("t6-m-19"), np.allclose(sorted(r19), [0.1, 0.4]) and abs(sqrt(0.4) - 0.632) < 5e-4)
add(MV("t6-m-19"), ["λ² − 0.50λ + 0.04 = 0 ⇒ λ = 0.40, 0.10.", "ρ₁ = √0.40.", "≈ 0.632."], L="C")
B20 = np.array([[0.5, 0], [0.3, 0.4]])
BB = B20.T @ B20
check(MV("t6-m-20"), abs(np.trace(BB) - 0.5) < 1e-12 and abs(np.linalg.det(BB) - 0.04) < 1e-12
      and np.allclose(sorted(np.linalg.eigvalsh(BB)), [0.1, 0.4]))
M(MV("t6-m-20"), "Tool: B′B = [[0.34, 0.12],[0.12, 0.16]]; λ² − 0.5λ + 0.04 = 0 gives 0.40 and 0.10.",
  {"C": "0.40 is ρ²; the correlation is √0.40 ≈ 0.632", "D": "the second root 0.10 gives ρ₂ = √0.10"})

# t7 MLE
add(MV("t7-m-01"), ["μ̂ = x̄.", "So B."], L="B")
add(MV("t7-m-02"), ["Σ̂ = (1/n)Σ(xᵢ − x̄)(xᵢ − x̄)′.", "Divisor n: C."], L="C")
add(MV("t7-m-03"), ["(p×1)(1×p).", "= p×p."], L="D")
add(MV("t7-m-04"), ["Unbiased S: divisor n − 1.", "So A."], L="A")
add(MV("t7-m-05"), ["Σ̂ = [(n − 1)/n]S.", "= 4/5."], L="B")
add(MV("t7-m-06"), ["Nonsingular MVN covariance.", "Symmetric positive definite: C."], L="C")
check(MV("t7-m-07"), np.allclose(np.mean([[1, 2], [3, 4], [5, 6]], axis=0), [3, 4]))
add(MV("t7-m-07"), ["(1 + 3 + 5)/3 = 3.", "(2 + 4 + 6)/3 = 4.", "x̄ = (3, 4)′."], L="D")
add(MV("t7-m-08"), ["Divide by n.", "8/4 = 2."], L="A")
add(MV("t7-m-09"), ["Centred outer products over n.", "So B."], L="B")
add(MV("t7-m-10"), ["(n − 1)/n.", "= 9/10."], L="C")
add(MV("t7-m-11"), ["(2, 2) entry 2.", "2/3."], L="D")
M(MV("t7-m-12"), "Tool: μ̂ = x̄, Σ̂ on divisor n, S on divisor n − 1.",
  {"D": "E(Σ̂) = [(n − 1)/n]Σ, so the MLE is biased downward"})
add(MV("t7-m-13"), ["Each dd′ is symmetric.", "So is their average: B."], L="B")
add(MV("t7-m-14"), ["Centred deviations sum to 0: span ≤ n − 1.", "Also ≤ p.", "Rank ≤ min(p, n − 1): C."], L="C")
check(MV("t7-m-15"), F(3) * F(5, 6) == F(5, 2))
add(MV("t7-m-15"), ["Σ̂ = [(n − 1)/n]S.", "3 × 5/6.", "= 2.5."], L="D")
add(MV("t7-m-16"), ["μ unknown ⇒ centre at μ̂ = x̄.", "So A."], L="A")
X17 = np.array([[1, 2], [4, 4], [4, 3]], dtype=float)
D17 = X17 - X17.mean(axis=0)
check(MV("t7-m-17"), np.allclose(X17.mean(axis=0), [3, 3]) and np.allclose(D17.T @ D17, [[6, 3], [3, 2]])
      and np.allclose(D17.T @ D17 / 3, [[2, 1], [1, 2 / 3]]))
add(MV("t7-m-17"), ["x̄ = (3, 3)′; deviations (−2,−1), (1,1), (1,0).",
                    "Centred sum = [[4+1+1, 2+1+0],[·, 1+1+0]] = [[6,3],[3,2]].",
                    "Divide by n = 3: [[2,1],[1,2/3]]."], L="B")
M(MV("t7-m-18"), "Tool: Σ̂ is symmetric PSD with rank ≤ min(p, n − 1).",
  {"C": "when n − 1 < p the rank is below p, so Σ̂ is singular"})
add(MV("t7-m-19"), ["(n − 1)/n.", "= 7/8."], L="D")
M(MV("t7-m-20"), "Tool: centred sum [[6,3],[3,2]], n = 3; MLE ÷ 3, unbiased ÷ 2.",
  {"A": "x̄ = (9/3, 9/3) = (3, 3)′", "D": "the MLE divides by n = 3, not n − 1"})

# t8 Mahalanobis, LDA/QDA, MANOVA
add(MV("t8-m-01"), ["D² = (x − μ)′Σ⁻¹(x − μ).", "So A."], L="A")
add(MV("t8-m-02"), ["Σ⁻¹ rescales and decorrelates.", "Scale and correlation: B."], L="B")
add(MV("t8-m-03"), ["Whitened Z ~ Nₚ(0, I).", "D² = Z′Z ~ χ²ₚ."], L="C")
add(MV("t8-m-04"), ["LDA: one pooled Σ for all groups.", "So D."], L="D")
add(MV("t8-m-05"), ["QDA: a Σₖ for each group.", "So A."], L="A")
add(MV("t8-m-06"), ["MANOVA = ANOVA for a response vector.", "So B."], L="B")
add(MV("t8-m-07"), ["Diagonal Σ: Σ (deviation²/variance).", "2²/4 + 1²/1.", "= 2."], L="C")
add(MV("t8-m-08"), ["Common Σ: the x′Σ⁻¹x terms cancel.", "Linear boundary: D."], L="D")
add(MV("t8-m-09"), ["Wilks, Pillai, Roy are MANOVA criteria.", "Durbin–Watson is a regression test: A."], L="A")
add(MV("t8-m-10"), ["Λ = |W|/|B + W|.", "Small Λ: between-group variation dominates: B."], L="B")
add(MV("t8-m-11"), ["Σ⁻¹ = diag(1/σᵢ²).", "Σ (dᵢ²/σᵢ²): C."], L="C")
add(MV("t8-m-12"), ["Joint test of mean vectors across groups.", "So D."], L="D")
add(MV("t8-m-13"), ["d = (2, 2).", "2²/1 + 2²/4.", "= 5."], L="A")
add(MV("t8-m-14"), ["df = p.", "= 3."], L="B")
add(MV("t8-m-15"), ["3²/9 + 2²/4.", "= 1 + 1.", "= 2."], L="C")
add(MV("t8-m-16"), ["D = √D².", "= √9 = 3."], L="D")
M(MV("t8-m-17"), "Tool: LDA common Σ, QDA separate Σₖ, MANOVA joint mean vectors.",
  {"D": "QDA allows group-specific covariances; it does not require equal ones"})
M(MV("t8-m-18"), "Tool: common Σ ⇒ linear boundary; separate Σₖ ⇒ quadratic.",
  {"C": "LDA boundaries are linear", "D": "group-specific Σₖ leave quadratic terms in the boundary"})
M(MV("t8-m-19"), "Tool: MANOVA tests equal mean vectors with Wilks, Pillai, Hotelling–Lawley or Roy.", {"A": "it analyses the response vector jointly", "D": "Pillai's trace is one of the four standard criteria"})
add(MV("t8-m-20"), ["4²/4 + 3²/9.", "= 4 + 1.", "= 5."], L="D")

# t9 factor and cluster analysis
add(MV("t9-m-01"), ["Factors explain shared covariance.", "So B."], L="B")
add(MV("t9-m-02"), ["Λ = loadings.", "So A."], L="A")
add(MV("t9-m-03"), ["ε = specific + error part.", "So C."], L="C")
add(MV("t9-m-04"), ["Var = hᵢ² + ψᵢ.", "Standardised: = 1."], L="D")
add(MV("t9-m-05"), ["Varimax keeps factors orthogonal.", "So A."], L="A")
add(MV("t9-m-06"), ["Clustering groups cases.", "So B."], L="B")
check(MV("t9-m-07"), abs(0.36 + 0.25 - 0.61) < 1e-12)
add(MV("t9-m-07"), ["h² = Σ loading².", "0.36 + 0.25.", "= 0.61."], L="C")
add(MV("t9-m-08"), ["PCA: total variance.", "FA: shared variance plus uniqueness: D."], L="D")
add(MV("t9-m-09"), ["Single linkage uses the minimum distance.", "Near neighbours chain: A."], L="A")
add(MV("t9-m-10"), ["Complete linkage: farthest pair.", "Maximum: B."], L="B")
add(MV("t9-m-11"), ["Ward: smallest rise in within-cluster SS.", "So C."], L="C")
add(MV("t9-m-12"), ["k is fixed in advance.", "So D."], L="D")
check(MV("t9-m-13"), abs(0.64 + 0.09 - 0.73) < 1e-12)
add(MV("t9-m-13"), ["0.8² + 0.3².", "= 0.64 + 0.09.", "= 0.73."], L="A")
add(MV("t9-m-14"), ["ψ = 1 − h².", "= 1 − 0.72 = 0.28."], L="B")
add(MV("t9-m-15"), ["Single = min.", "min(3, 9, 4, 2) = 2."], L="C")
add(MV("t9-m-16"), ["Complete = max.", "max(3, 9, 4, 2) = 9."], L="D")
M(MV("t9-m-17"), "Tool: loadings link to factors; h² = Σ loading²; ψ = 1 − h².",
  {"D": "uniqueness is 1 − communality, the part factors do not explain"})
M(MV("t9-m-18"), "Tool: single = min, complete = max, Ward = within-SS increase.",
  {"B": "single linkage uses the minimum distance"})
M(MV("t9-m-19"), "Tool: k-means minimises within SS from chosen starts with a fixed k.",
  {"C": "Euclidean distance is dominated by large-scale variables", "D": "k must be supplied in advance"})
check(MV("t9-m-20"), abs(0.25 + 0.16 + 0.09 - 0.50) < 1e-12)
add(MV("t9-m-20"), ["0.5² + 0.4² + 0.3².", "= 0.25 + 0.16 + 0.09.", "= 0.50."], L="C")



# batch 17: rprog t1 to t9 (every R snippet also run in R 4.5.1 by verify_rprog_mastery.R)
def RP(n):
    return f"rprog-{n}"


repair(RP("t4-m-02"), "the explanation quoted a 3×2 matrix for a 3×4 stem",
       explanation="dim reports rows first, then columns. A matrix with 3 rows and 4 columns has dim(A) = c(3,4).")

# t1 sort, order, rank, range, which
add(RP("t1-m-01"), ["sort() returns the values, ascending.", "c(1,2,3)."], L="A")
add(RP("t1-m-02"), ["order() returns positions: where is the smallest, next, …?", "1 is at 2, 2 at 3, 3 at 1.", "c(2,3,1)."], L="B")
add(RP("t1-m-03"), ["rank() gives each element its rank, in original order.", "3 → 3, 1 → 1, 2 → 2.", "c(3,1,2)."], L="C")
add(RP("t1-m-04"), ["range() returns c(min, max).", "c(−154, 6).", "Trap: 160 is diff(range(x))."], L="D")
add(RP("t1-m-05"), ["which() returns positions of TRUE.", "Negatives sit at 3 and 4.", "c(3,4)."], L="A")
add(RP("t1-m-06"), ["which.max() returns a position.", "Max 8 is at position 2."], L="B")
add(RP("t1-m-07"), ["Sorted: 1, 3, 6, 8.", "Their positions: 4, 2, 3, 1."], L="C")
add(RP("t1-m-08"), ["x > 0 → TRUE, FALSE, TRUE, FALSE.", "Logical indexing keeps values: c(2,4)."], L="D")
add(RP("t1-m-09"), ["Ties share the average rank.", "The 5s hold ranks 1, 2 → 1.5 each; 8 → 3."], L="A")
add(RP("t1-m-10"), ["range(x) = c(min, max).", "diff() gives max − min: B."], L="B")
add(RP("t1-m-11"), ["Sorted: 7, 7, 12, 20.", "7s → (1 + 2)/2 = 1.5; 12 → 3; 20 → 4.", "c(3,1.5,1.5,4)."], L="C")
add(RP("t1-m-12"), ["order() returns indices that would sort x.", "A permutation of positions: D."], L="D")
add(RP("t1-m-13"), ["order(x) = c(4,2,3,1).", "Second element = 2."], L="A")
add(RP("t1-m-14"), ["max − min.", "= 6 − (−154).", "= 160."], L="B")
add(RP("t1-m-15"), ["Negatives: −1 and −6.", "Positions 2 and 4: two."], L="C")
add(RP("t1-m-16"), ["x[order(x)] = sorted x = c(1,2,3).", "Third element 3."], L="D")
M(RP("t1-m-17"), "Tool: sort → values; order → positions; rank → ranks in place.",
  {"D": "rank(c(3,1,2)) is c(3,1,2)"})
M(RP("t1-m-18"), "Tool: which → positions of TRUE; x[cond] → values.",
  {"B": "x[x>0] returns values, not positions"})
add(RP("t1-m-19"), ["The 4s share ranks 1 and 2.", "(1 + 2)/2 = 1.5."], L="C")
M(RP("t1-m-20"), "Tool: order → positions; x[order(x)] → sorted; range → endpoints; diff(range) → spread.",
  {"B": "indexing by the sorting positions yields the sorted values", "D": "diff(c(min, max)) = max − min"})

# t2 loops, functions, return values
add(RP("t2-m-01"), ["1:3 is c(1,2,3).", "i takes 1, 2, 3."], L="A")
add(RP("t2-m-02"), ["next skips to the next iteration.", "So B."], L="B")
add(RP("t2-m-03"), ["break exits the nearest loop.", "So C."], L="C")
add(RP("t2-m-04"), ["No return(): the last evaluated value is returned.", "So D."], L="D")
add(RP("t2-m-05"), ["seq_len(0) = integer(0).", "Empty: A.", "Trap: 1:0 is c(1,0)."], L="A")
add(RP("t2-m-06"), ["while tests, then runs the body.", "Before each pass: B."], L="B")
check(RP("t2-m-07"), math.factorial(5) == 120)
add(RP("t2-m-07"), ["x: 1 → 1 → 2 → 6 → 24 → 120.", "Last expression x: 120."], L="C")
add(RP("t2-m-08"), ["x + 1 is computed and discarded.", "Last expression x*2 = 6."], L="D")
check(RP("t2-m-09"), sum(i for i in range(1, 5) if i != 2) == 8)
add(RP("t2-m-09"), ["i = 2 skipped.", "1 + 3 + 4.", "= 8."], L="A")
add(RP("t2-m-10"), ["repeat has no condition.", "Exit with break: B."], L="B")
add(RP("t2-m-11"), ["return(9) leaves the function now.", "Value 9: C."], L="C")
add(RP("t2-m-12"), ["1:0 = c(1,0): the loop runs twice.", "Use seq_len(n): D."], L="D")
add(RP("t2-m-13"), ["x: 1 → 1 → 2 → 6 → 24.", "= 24."], L="A")
add(RP("t2-m-14"), ["i = 1: total 1.", "i = 2: next. i = 3: total 4.", "i = 4: break. Total = 4."], L="B")
add(RP("t2-m-15"), ["s: 1 (≤ 3), 3 (≤ 3), 6 (> 3).", "return(6)."], L="C")
add(RP("t2-m-16"), ["seq_len(0) is empty: loop never runs.", "s stays 0."], L="D")
M(RP("t2-m-17"), "Tool: next skips, break leaves the loop, return leaves the function.",
  {"A": "for walks the sequence values in order", "D": "return exits the whole function"})
M(RP("t2-m-18"), "Tool: the value of the last evaluated expression is returned unless return() runs first.",
  {"C": "earlier expressions are evaluated and discarded"})
M(RP("t2-m-19"), "Tool: trace x: 1 → 1 → 2 → 6 → 24, then x is the last expression.",
  {"B": "x = 1 before the loop", "D": "the last expression x returns 24"})
check(RP("t2-m-20"), sum(i for i in range(1, 7) if i % 2) == 9)
add(RP("t2-m-20"), ["Even i skipped.", "1 + 3 + 5.", "= 9."], L="D")

# t3 scoping
add(RP("t3-m-01"), ["Lookup starts in the current environment.", "Then parent links: A."], L="A")
add(RP("t3-m-02"), ["Lexical scoping: the creation environment.", "So B."], L="B")
add(RP("t3-m-03"), ["Lookup stops at the first match.", "A nearer binding hides the outer one: C."], L="C")
add(RP("t3-m-04"), ["<- binds in the current environment.", "So D."], L="D")
add(RP("t3-m-05"), ["<<- searches the enclosing environments.", "So A."], L="A")
add(RP("t3-m-06"), ["Closure = function + enclosing environment.", "So B."], L="B")
add(RP("t3-m-07"), ["g was created globally: parent = global.", "x found = 10.", "Trap: f's x = 20 is in the caller, not g's parent."], L="C")
add(RP("t3-m-08"), ["Local rate masks the global one.", "Returns 0.12."], L="D")
add(RP("t3-m-09"), ["<<- finds no binding on the chain.", "It assigns in .GlobalEnv: A."], L="A")
add(RP("t3-m-10"), ["The closure keeps its enclosing environment alive.", "So B."], L="B")
add(RP("t3-m-11"), ["<<- starts one level up.", "The parent of inner's evaluation environment: C."], L="C")
add(RP("t3-m-12"), ["Local is found first.", "Local value: D."], L="D")
add(RP("t3-m-13"), ["Local score = 25.", "25 + 5 = 30."], L="A")
add(RP("t3-m-14"), ["inner's parent: outer's environment, level = 2.", "<<- sets that to 9.", "outer returns 9; global level stays 1."], L="B")
add(RP("t3-m-15"), ["n survives between calls.", "1, 2, 3, 4.", "Fourth: 4."], L="C")
add(RP("t3-m-16"), ["Enclosing chain reaches global x.", "<<- sets it to 4."], L="D")
M(RP("t3-m-17"), "Tool: lookup follows where the function was created, not where it was called.",
  {"A": "a function keeps its creation environment", "D": "free variables are looked up through the enclosing chain first"})
M(RP("t3-m-18"), "Tool: <<- walks outward, updates the first match, else assigns in .GlobalEnv.",
  {"C": "<<- skips the local environment and searches outward"})
M(RP("t3-m-19"), "Tool: a closure carries its environment after the outer call ends.",
  {"A": "function + enclosing environment", "D": "the environment outlives the outer call"})
add(RP("t3-m-20"), ["g is created inside f: parent = f's environment.", "x = 3 found first.", "Returns 3."], L="D")

# t4 matrices
add(RP("t4-m-01"), ["matrix() fills by column: cols (1,2), (3,4), (5,6).", "Row 1 = 1, 3, 5."], L="A")
add(RP("t4-m-02"), ["dim = c(rows, cols).", "c(3,4)."], L="B")
add(RP("t4-m-03"), ["%*% = matrix product.", "* is element-wise."], L="C")
add(RP("t4-m-04"), ["t() swaps rows and columns.", "Transpose: D."], L="D")
add(RP("t4-m-05"), ["2×2 determinant.", "ad − bc."], L="A")
add(RP("t4-m-06"), ["A[row, col].", "Row 2, column 3: B."], L="B")
add(RP("t4-m-07"), ["(2×3)(3×5): inner 3s match.", "Outer: 2×5."], L="C")
add(RP("t4-m-08"), ["Rows (1,2) and (3,4).", "Sums 3 and 7."], L="D")
add(RP("t4-m-09"), ["Columns (1,3) and (2,4).", "Sums 4 and 6."], L="A")
add(RP("t4-m-10"), ["Column fill: [[1,2],[3,4]].", "Diagonal 1, 4."], L="B")
add(RP("t4-m-11"), ["det = 0 ⇒ no inverse.", "Singular: C."], L="C")
add(RP("t4-m-12"), ["Transpose swaps dims.", "c(2,4)."], L="D")
check(RP("t4-m-13"), 2 * 2 - 1 * 3 == 1)
add(RP("t4-m-13"), ["ad − bc.", "= 4 − 3.", "= 1."], L="A")
add(RP("t4-m-14"), ["(3×2)(2×4) = 3×4.", "3 × 4 = 12 entries."], L="B")
add(RP("t4-m-15"), ["Row 2: 3 + 4.", "= 7."], L="C")
add(RP("t4-m-16"), ["Column 1: 1 + 3.", "= 4."], L="D")
M(RP("t4-m-17"), "Tool: column fill; %*% matrix product; * element-wise.",
  {"A": "matrix() fills by column unless byrow = TRUE", "D": "* multiplies matching entries"})
M(RP("t4-m-18"), "Tool: (a×b)(b×c) = a×c; inner dimensions must match.",
  {"C": "t() of 2×3 is 3×2", "D": "inner dimensions 3 and 2 differ: non-conformable"})
check(RP("t4-m-19"), 2 * 2 - 1 * 3 == 1)
add(RP("t4-m-19"), ["ad − bc.", "= 4 − 3.", "= 1."], L="C")
add(RP("t4-m-20"), ["solve(A, b) solves Ax = b.", "So D."], L="D")

# t5 tracing
add(RP("t5-m-01"), ["x = 2 → 5.", "x*2 = 10."], L="A")
add(RP("t5-m-02"), ["break leaves the nearest loop.", "So B."], L="B")
add(RP("t5-m-03"), ["TRUE → the if branch.", "So C."], L="C")
add(RP("t5-m-04"), ["Assignment returns invisibly.", "No print: D."], L="D")
add(RP("t5-m-05"), ["next skips the rest of this pass.", "So A."], L="A")
add(RP("t5-m-06"), ["Record each variable after each update.", "So B."], L="B")
add(RP("t5-m-07"), ["1 > 0 is TRUE.", "x = 1 + 4 = 5."], L="C")
add(RP("t5-m-08"), ["x: 1 → 1 → 2 → 6.", "= 6."], L="D")
add(RP("t5-m-09"), ["print shows x.", "Nothing reassigned: A."], L="A")
add(RP("t5-m-10"), ["y copied the value 4.", "Changing x later leaves y = 4."], L="B")
add(RP("t5-m-11"), ["while tests first.", "Before each pass: C."], L="C")
add(RP("t5-m-12"), ["Last expression = returned value.", "So D."], L="D")
add(RP("t5-m-13"), ["3 → 6 → 5.", "= 5."], L="A")
add(RP("t5-m-14"), ["0 + 1 + 2 + 3 + 4.", "= 10."], L="B")
add(RP("t5-m-15"), ["x == 2: x = 8.", "x + 1 = 9."], L="C")
add(RP("t5-m-16"), ["i = 1: 2. i = 2: 4.", "i = 3: break.", "x = 4."], L="D")
M(RP("t5-m-17"), "Tool: statements run in order; assignment is silent.",
  {"A": "R evaluates top to bottom", "D": "assignment does not print"})
M(RP("t5-m-18"), "Tool: next skips one pass; break leaves the loop.",
  {"B": "next skips only the current iteration"})
check(RP("t5-m-19"), 1 + sum(i for i in range(1, 5) if i != 3) == 8)
add(RP("t5-m-19"), ["i = 1, 2, 4 added (3 skipped).", "1 + 1 + 2 + 4.", "= 8."], L="C")
add(RP("t5-m-20"), ["Trace every executed line with current values.", "So D."], L="D")

# t6 summaries and NA
add(RP("t6-m-01"), ["(2 + 4 + 6)/3.", "= 4."], L="A")
add(RP("t6-m-02"), ["Sorted 1, 3, 100.", "Middle = 3."], L="B")
add(RP("t6-m-03"), ["length counts NA positions too.", "= 3."], L="C")
add(RP("t6-m-04"), ["is.na flags the NA.", "FALSE, TRUE, FALSE."], L="D")
add(RP("t6-m-05"), ["range = c(min, max).", "c(2,9)."], L="A")
add(RP("t6-m-06"), ["is.na(x) is logical; TRUE counts 1.", "sum(is.na(x)): B."], L="B")
add(RP("t6-m-07"), ["NA propagates by default.", "NA."], L="C")
add(RP("t6-m-08"), ["Drop NA: (2 + 6)/2.", "= 4."], L="D")
add(RP("t6-m-09"), ["Observed: 4, 8, 10.", "= 3."], L="A")
add(RP("t6-m-10"), ["na.rm drops NA for this call only.", "x unchanged: B."], L="B")
add(RP("t6-m-11"), ["is.na() flags NaN too.", "TRUE."], L="C")
add(RP("t6-m-12"), ["range() returns min and max.", "So D."], L="D")
add(RP("t6-m-13"), ["NAs at positions 2 and 4.", "= 2."], L="A")
check(RP("t6-m-14"), F(2 + 6 + 10, 3) == 6)
add(RP("t6-m-14"), ["(2 + 6 + 10)/3.", "= 6."], L="B")
add(RP("t6-m-15"), ["9 − 1.", "= 8."], L="C")
add(RP("t6-m-16"), ["Every position counts.", "= 5."], L="D")
M(RP("t6-m-17"), "Tool: na.rm acts per call; is.na catches NA and NaN; length counts all.",
  {"A": "na.rm = TRUE leaves x itself unchanged", "D": "length includes NA positions"})
M(RP("t6-m-18"), "Tool: na.rm drops NA and NaN, never Inf.",
  {"C": "na.rm = TRUE omits missing values in summaries", "D": "Inf is a value, not missing: mean(c(1, Inf), na.rm = TRUE) is Inf"})
check(RP("t6-m-19"), F(1 + 3 + 9, 3) == F(13, 3))
add(RP("t6-m-19"), ["(1 + 3 + 9)/3.", "= 13/3."], L="C")
add(RP("t6-m-20"), ["Median uses only the middle value.", "Robust: D."], L="D")

# t7 lists, factors, format
add(RP("t7-m-01"), ["list() builds a list.", "So A."], L="A")
add(RP("t7-m-02"), ["[ ] keeps the container.", "One-element list: B."], L="B")
add(RP("t7-m-03"), ["[[ ]] extracts the element.", "So C."], L="C")
add(RP("t7-m-04"), ["levels(f) = the labels.", "So D."], L="D")
add(RP("t7-m-05"), ["str() shows structure.", "So A."], L="A")
add(RP("t7-m-06"), ["format() returns text for display.", "Character: B."], L="B")
add(RP("t7-m-07"), ["[[1]] extracts the value.", "12."], L="C")
add(RP("t7-m-08"), ["Levels low, medium, high (medium unused).", "nlevels = 3."], L="D")
add(RP("t7-m-09"), ["Codes follow the levels order.", "low = 1, high = 3: c(1,3)."], L="A")
add(RP("t7-m-10"), ["as.character(f) gives each observation's label.", "So B."], L="B")
add(RP("t7-m-11"), ["factor(..., ordered = TRUE).", "So C."], L="C")
add(RP("t7-m-12"), ["class() names the class.", "So D."], L="D")
add(RP("t7-m-13"), ["Three top-level elements.", "= 3."], L="A")
add(RP("t7-m-14"), ["Levels: low = 1, medium = 2, high = 3.", "= 3."], L="B")
add(RP("t7-m-15"), ["A = 1, B = 2, C = 3.", "= 2."], L="C")
add(RP("t7-m-16"), ["Distinct values a, b.", "= 2."], L="D")
M(RP("t7-m-17"), "Tool: [ ] keeps a list; [[ ]] and $ extract one element.",
  {"A": "single brackets return a sublist", "D": "[[ ]] extracts the element itself"})
M(RP("t7-m-18"), "Tool: as.numeric(f) gives level codes, not the labels.",
  {"C": "levels can list unused categories", "D": "as.numeric(factor(c(10, 20))) is c(1, 2)"})
add(RP("t7-m-19"), ["x[[1]] = list(b = 7).", "[[1]] again → 7."], L="C")
add(RP("t7-m-20"), ["format() returns character; x unchanged.", "So D."], L="D")

# t8 data frames, I/O, graphics
add(RP("t8-m-01"), ["data.frame() builds one.", "So A."], L="A")
add(RP("t8-m-02"), ["df[rows, cols].", "i = rows: B."], L="B")
add(RP("t8-m-03"), ["read.csv() imports CSV.", "So C."], L="C")
add(RP("t8-m-04"), ["write.csv() exports.", "So D."], L="D")
add(RP("t8-m-05"), ["hist() for one numeric variable.", "So A."], L="A")
add(RP("t8-m-06"), ["ylab labels the y-axis.", "So B."], L="B")
add(RP("t8-m-07"), ["3 rows, 2 columns.", "c(3,2)."], L="C")
add(RP("t8-m-08"), ["Condition in the row slot, blank column slot.", "df[df$score>50, ]: D."], L="D")
add(RP("t8-m-09"), ["row.names = FALSE drops the row-name column.", "So A."], L="A")
add(RP("t8-m-10"), ["Paired numeric → scatter plot.", "plot(x, y): B."], L="B")
add(RP("t8-m-11"), ["str() lists dims, names and types.", "So C."], L="C")
add(RP("t8-m-12"), ["type = 'l' → lines.", "So D."], L="D")
add(RP("t8-m-13"), ["Equal-length columns of 5.", "5 rows."], L="A")
add(RP("t8-m-14"), ["4 × 3.", "= 12."], L="B")
add(RP("t8-m-15"), ["60 and 80 exceed 50.", "= 2."], L="C")
add(RP("t8-m-16"), ["Columns x and y.", "= 2."], L="D")
M(RP("t8-m-17"), "Tool: equal-length columns; df[i, j]; write.csv exports, read.csv imports.",
  {"A": "every column has one entry per row", "D": "read.csv imports"})
M(RP("t8-m-18"), "Tool: hist univariate, boxplot quartiles, plot(x, y) scatter.",
  {"A": "hist(x) bins one variable", "D": "hist is univariate; the scatter is plot(x, y)"})
add(RP("t8-m-19"), ["6 × 4.", "= 24."], L="C")
add(RP("t8-m-20"), ["write.csv(df, 'out.csv', row.names = FALSE).", "So D."], L="D")

# t9 LaTeX and word processing
add(RP("t9-m-01"), [".tex is the source.", "So A."], L="A")
add(RP("t9-m-02"), ["\\documentclass{} picks the class.", "So B."], L="B")
add(RP("t9-m-03"), ["\\section{} makes a heading.", "So C."], L="C")
add(RP("t9-m-04"), ["Inline math: \\( … \\) (or $ … $).", "So D."], L="D")
add(RP("t9-m-05"), ["\\frac{num}{den}.", "So A."], L="A")
add(RP("t9-m-06"), ["Track Changes records edits.", "So B."], L="B")
add(RP("t9-m-07"), ["\\usepackage goes in the preamble.", "Before \\begin{document}: C."], L="C")
add(RP("t9-m-08"), ["\\begin{env} … \\end{env}.", "So D."], L="D")
add(RP("t9-m-09"), ["Compiling gives PDF.", "So A."], L="A")
add(RP("t9-m-10"), ["Automatic contents read heading styles.", "So B."], L="B")
add(RP("t9-m-11"), ["Standalone equation: display math \\[ … \\].", "So C."], L="C")
add(RP("t9-m-12"), ["Citation managers store and format references.", "So D."], L="D")
add(RP("t9-m-13"), ["{a} and {b}.", "= 2."], L="A")
add(RP("t9-m-14"), ["5 × 3.", "= 15."], L="B")
add(RP("t9-m-15"), ["Pages 1 to 12.", "Last = 12."], L="C")
add(RP("t9-m-16"), ["\\begin{document} and \\end{document}.", "= 2."], L="D")
M(RP("t9-m-17"), "Tool: .tex is source; PDF is output.",
  {"A": "LaTeX is a markup language", "D": "the PDF is compiled output; .tex is the source"})
M(RP("t9-m-18"), "Tool: styles structure the document; Track Changes records edits.",
  {"C": "comments carry review notes", "D": "Track Changes records edits, not charts"})
add(RP("t9-m-19"), ["4 × 2.", "= 8."], L="C")
add(RP("t9-m-20"), ["Keep the .tex source and recompile.", "So D."], L="D")



# batch 18: stochastic t1 to t9
def ST(n):
    return f"stochastic-{n}"


repair(ST("t3-m-19"), "the explanation gave the wrong reason for D being false",
       explanation="A, B and C are true. D is false: an expected hitting time is an average and need not be an integer (for example 5/2).")

Pm = np.array([[0.5, 0.5], [0.25, 0.75]])
P2, P3 = Pm @ Pm, Pm @ Pm @ Pm


def stat2(a, b):
    """stationary π₁ of [[a,1−a],[b,1−b]]"""
    return b / (b + 1 - a)


# t1 n-step probabilities
add(ST("t1-m-01"), ["Given the present, the past adds nothing.", "Independent of the past states: D."], L="D")
add(ST("t1-m-02"), ["Row = now, column = next.", "pᵢⱼ = P(Xₙ₊₁ = j | Xₙ = i): D."], L="D")
add(ST("t1-m-03"), ["Each row sums to 1.", "x = 1 − 0.3 − 0.2.", "= 0.5."], L="C")
add(ST("t1-m-04"), ["Entries are probabilities: pᵢⱼ ≥ 0.", "Rows (not columns) sum to 1: D."], L="D")
add(ST("t1-m-05"), ["Pⁿ holds n-step probabilities.", "(P²)ᵢⱼ = P(i → j in 2 steps): D."], L="D")
M(ST("t1-m-06"), "Tool: row-stochastic = non-negative entries, rows sum to 1.",
  {"C": "columns need not sum to 1, e.g. [[1/2,1/2],[1/4,3/4]] has column sums 3/4 and 5/4"})
check(ST("t1-m-07"), abs(P2[0, 0] - 3 / 8) < 1e-12)
add(ST("t1-m-07"), ["Row 1 · column 1.", "(1/2)(1/2) + (1/2)(1/4).", "= 1/4 + 1/8 = 3/8."], L="C")
check(ST("t1-m-08"), abs(P2[0, 1] - 5 / 8) < 1e-12)
add(ST("t1-m-08"), ["Row 1 · column 2.", "(1/2)(1/2) + (1/2)(3/4).", "= 1/4 + 3/8 = 5/8.", "Check: row 1 of P² = 3/8 + 5/8 = 1."], L="C")
add(ST("t1-m-09"), ["Condition on the state at time m.", "P⁽ᵐ⁺ⁿ⁾ = P⁽ᵐ⁾P⁽ⁿ⁾: D."], L="D")
M(ST("t1-m-10"), "Tool: time-homogeneous ⇒ P fixed, P⁽ⁿ⁾ = Pⁿ.",
  {"D": "successive states are dependent through P"})
check(ST("t1-m-11"), abs(P2[1, 1] - 11 / 16) < 1e-12)
add(ST("t1-m-11"), ["Row 2 · column 2.", "(1/4)(1/2) + (3/4)(3/4).", "= 2/16 + 9/16 = 11/16."], L="C")
add(ST("t1-m-12"), ["Row vector × P each step.", "α₃ = α₀P³: B."], L="B")
add(ST("t1-m-13"), ["One step leaves it unchanged.", "πP = π, Σπ = 1: A."], L="A")
check(ST("t1-m-14"), abs(stat2(0.6, 0.2) - 1 / 3) < 1e-12)
add(ST("t1-m-14"), ["Shortcut: π₁ = b/(b + 1 − a), with a = p₁₁, b = p₂₁.", "= 0.2/(0.2 + 0.4).", "= 1/3."], L="B")
add(ST("t1-m-15"), ["πP = π: unchanged by one step.", "So B."], L="B")
check(ST("t1-m-16"), abs(P3[0, 1] - 21 / 32) < 1e-12)
add(ST("t1-m-16"), ["P³ = P²P; row 1 of P² = (3/8, 5/8).", "(3/8)(1/2) + (5/8)(3/4).", "= 6/32 + 15/32 = 21/32."], L="B")
check(ST("t1-m-17"), abs(stat2(0.75, 0.25) - 0.5) < 1e-12)
add(ST("t1-m-17"), ["π₁ = b/(b + 1 − a).", "= (1/4)/(1/4 + 1/4).", "= 1/2."], L="C")
add(ST("t1-m-18"), ["p₁₁ = 1: state 1 never leaves.", "Absorbing: A."], L="A")
add(ST("t1-m-19"), ["Condition on X at time m.", "Markov + homogeneous ⇒ product: B."], L="B")
check(ST("t1-m-20"), np.allclose(np.array([0.5, 0.5]) @ np.array([[0, 1], [1, 0]]), [0.5, 0.5]))
add(ST("t1-m-20"), ["(1/2, 1/2)P = (1/2, 1/2): stationary.", "From state 1: (1,0), (0,1), (1,0), …", "Never converges: A."], L="A")

# t2 stationary distributions
add(ST("t2-m-01"), ["πP = π.", "So A."], L="A")
add(ST("t2-m-02"), ["π must be a probability vector.", "πᵢ ≥ 0, Σπᵢ = 1: B."], L="B")
check(ST("t2-m-03"), abs(stat2(0.8, 0.4) - 2 / 3) < 1e-12)
add(ST("t2-m-03"), ["π₁ = b/(b + 1 − a).", "= 0.4/(0.4 + 0.2).", "= 2/3."], L="C")
add(ST("t2-m-04"), ["Row vector on the left.", "αP: D."], L="D")
M(ST("t2-m-05"), "Tool: stationary = probability vector with πP = π.",
  {"C": "π = (2/3, 1/3) for [[0.8,0.2],[0.4,0.6]] is stationary and not uniform"})
add(ST("t2-m-06"), ["A finite stochastic matrix always has eigenvalue 1 with a probability eigenvector.", "At least one: B."], L="B")
check(ST("t2-m-07"), abs(stat2(0.7, 0.2) - 2 / 5) < 1e-12)
add(ST("t2-m-07"), ["π₁ = b/(b + 1 − a).", "= 0.2/(0.2 + 0.3).", "= 2/5."], L="C")
add(ST("t2-m-08"), ["Flow balance: π₁(1 − a) = π₂b.", "π₁ = b/(b + 1 − a): D."], L="D")
check(ST("t2-m-09"), abs(stat2(0.6, 0.3) - 3 / 7) < 1e-12)
add(ST("t2-m-09"), ["π₁ = b/(b + 1 − a).", "= 0.3/(0.3 + 0.4).", "= 3/7."], L="A")
M(ST("t2-m-10"), "Tool: finite + irreducible ⇒ unique π; add aperiodic ⇒ convergence.",
  {"D": "[[0,1],[1,0]] is finite and irreducible but has period 2"})
P11 = np.array([[0.5, 0.5, 0], [0, 0.5, 0.5], [0.5, 0, 0.5]])
check(ST("t2-m-11"), np.allclose(np.full(3, 1 / 3) @ P11, np.full(3, 1 / 3)))
add(ST("t2-m-11"), ["Shortcut: every column sums to 1 (doubly stochastic).", "Then π is uniform.", "π₁ = 1/3."], L="C")
add(ST("t2-m-12"), ["Irreducible finite ⇒ unique π.", "Periodic ⇒ may oscillate: D."], L="D")
add(ST("t2-m-13"), ["πI = π for every π.", "All (t, 1 − t): A."], L="A")
add(ST("t2-m-14"), ["Probabilities sum to 1.", "x + y + z = 1: B."], L="B")
add(ST("t2-m-15"), ["πP = π ⇒ πP² = πP = π.", "By induction πPⁿ = π: C."], L="C")
P16 = np.array([[0.5, 0.5, 0], [0.25, 0.5, 0.25], [0, 1 / 3, 2 / 3]])
pi16 = np.array([2 / 9, 4 / 9, 1 / 3])
check(ST("t2-m-16"), np.allclose(pi16 @ P16, pi16) and abs(pi16.sum() - 1) < 1e-12)
add(ST("t2-m-16"), ["Birth–death chain: detailed balance on each edge.", "π₁(1/2) = π₂(1/4) ⇒ π₂ = 2π₁; π₂(1/4) = π₃(1/3) ⇒ π₃ = (3/2)π₁.",
                    "π₁(1 + 2 + 3/2) = 1 ⇒ π₁ = 2/9."], L="D")
add(ST("t2-m-17"), ["States 1 and 2 absorbing; 3 leaks out.", "π₃ = 0; π₁, π₂ any split: A."], L="A")
add(ST("t2-m-18"), ["(1/2, 1/2) is the only stationary vector.", "From state 1 it alternates: B."], L="B")
M(ST("t2-m-19"), "Tool: existence (finite), uniqueness (+ irreducible), convergence (+ aperiodic).",
  {"D": "the flip chain [[0,1],[1,0]] has a unique π but does not converge"})
check(ST("t2-m-20"), abs(stat2(0.9, 0.5) - 5 / 6) < 1e-12)
add(ST("t2-m-20"), ["π₁ = b/(b + 1 − a).", "= 0.5/(0.5 + 0.1).", "= 5/6."], L="D")

# t3 first passage
add(ST("t3-m-01"), ["Already at j: no steps left.", "h_j = 0."], L="A")
add(ST("t3-m-02"), ["Already at j: hit for sure.", "g_j = 1."], L="B")
add(ST("t3-m-03"), ["h₁ = 1 + (1/2)h₁.", "h₁ = 2.", "Shortcut: geometric mean 1/p = 2."], L="C")
add(ST("t3-m-04"), ["A return needs at least one step.", "n ≥ 1: D."], L="D")
add(ST("t3-m-05"), ["The 1 counts the step just taken.", "So A."], L="A")
add(ST("t3-m-06"), ["A probability.", "In [0, 1]: B."], L="B")
check(ST("t3-m-07"), F(1) + F(3, 4) * 2 == F(5, 2))
add(ST("t3-m-07"), ["Start at the end: h₂ = 1 + (1/2)h₂ ⇒ h₂ = 2.", "h₁ = 1 + (3/4)h₂ = 1 + 3/2.", "= 5/2."], L="C")
add(ST("t3-m-08"), ["Condition on the next state; no step count.", "gᵢ = Σ pᵢₖgₖ: D."], L="D")
check(ST("t3-m-09"), F(1) + F(1, 3) * 1 == F(4, 3))
add(ST("t3-m-09"), ["h₂ = 1.", "h₁ = 1 + (1/3)h₂.", "= 4/3."], L="A")
add(ST("t3-m-10"), ["Positive chance of never arriving.", "Then E(time) = ∞: B."], L="B")
M(ST("t3-m-11"), "Tool: first passage = first arrival; first return = first n ≥ 1 back at the start.",
  {"C": "a first return is the hitting time of i from i, counted from n ≥ 1",
   "D": "n ≥ 1, so a first-return time is at least 1"})
add(ST("t3-m-12"), ["Count one step, then average the rest.", "hᵢ = 1 + Σ pᵢₖhₖ: D."], L="D")
add(ST("t3-m-13"), ["h₁ = 1 + (2/3)h₁ ⇒ (1/3)h₁ = 1.", "h₁ = 3."], L="A")
add(ST("t3-m-14"), ["A time is never negative.", "hᵢ ≥ 0: B."], L="B")
add(ST("t3-m-15"), ["Exclude time 0.", "inf{n ≥ 1 : Xₙ = 1}: C."], L="C")
h1 = F(1 + F(1, 2), 1 - F(1, 8))
check(ST("t3-m-16"), h1 == F(12, 7) and 1 + h1 / 4 == F(10, 7))
add(ST("t3-m-16"), ["h₁ = 1 + h₂/2, h₂ = 1 + h₁/4.", "h₁ = 1 + 1/2 + h₁/8 ⇒ (7/8)h₁ = 3/2.", "h₁ = 12/7."], L="D")
add(ST("t3-m-17"), ["A closed class without j traps the chain.", "Hit probability < 1: A."], L="A")
add(ST("t3-m-18"), ["A self-loop still uses a step.", "Keep pᵢᵢhᵢ: B."], L="B")
M(ST("t3-m-19"), "Tool: h_target = 0; hᵢ = 1 + Σ pᵢₖhₖ.",
  {"B": "staying put still costs one step", "D": "averages need not be integers, e.g. 5/2"})
add(ST("t3-m-20"), ["Time: steps, can be ∞.", "Probability: in [0, 1]: D."], L="D")

# t4 classification
add(ST("t4-m-01"), ["i → j and j → i.", "So A."], L="A")
add(ST("t4-m-02"), ["No exit from C.", "So B."], L="B")
add(ST("t4-m-03"), ["Finite + closed ⇒ recurrent.", "So C."], L="C")
add(ST("t4-m-04"), ["d(i) = gcd{n ≥ 1 : pᵢᵢ⁽ⁿ⁾ > 0}.", "So D."], L="D")
add(ST("t4-m-05"), ["Returns at 1, 2, 3, …", "gcd = 1."], L="A")
check(ST("t4-m-06"), math.gcd(4, 6, 10) == 2)
add(ST("t4-m-06"), ["gcd(4, 6, 10).", "= 2."], L="B")
add(ST("t4-m-07"), ["1 ↔ 2, but 2 → 3 and 3 stays.", "Closed class {3}: C."], L="C")
add(ST("t4-m-08"), ["{1, 2} can leak to 3 and never return.", "Transient: 1 and 2."], L="D")
add(ST("t4-m-09"), ["All multiples of 3.", "gcd = 3."], L="A")
add(ST("t4-m-10"), ["Returns at 2, 4, 6, …", "Period 2."], L="B")
M(ST("t4-m-11"), "Tool: communicate = reach both ways; classes partition; closed = no exit.",
  {"C": "closed means no transition leaves the class", "D": "a one-way path is reachability, not communication"})
add(ST("t4-m-12"), ["Each finite closed class is recurrent.", "At least two: D."], L="D")
check(ST("t4-m-13"), math.gcd(8, 12, 20) == 4)
add(ST("t4-m-13"), ["gcd(8, 12, 20).", "= 4."], L="A")
add(ST("t4-m-14"), ["Period is a class property.", "So B."], L="B")
add(ST("t4-m-15"), ["Finite: outside closed classes ⇒ transient.", "So C."], L="C")
check(ST("t4-m-16"), math.gcd(6, 10, 14, 18) == 2)
add(ST("t4-m-16"), ["gcd(6, 10) = 2.", "Every later time is even: period 2."], L="D")
add(ST("t4-m-17"), ["Finite closed class.", "Recurrent: A."], L="A")
add(ST("t4-m-18"), ["gcd(3, 5) = 1.", "Period 1 (aperiodic)."], L="B")
M(ST("t4-m-19"), "Tool: finite closed ⇒ recurrent; recurrence says nothing about period.",
  {"A": "a finite closed communicating class is recurrent", "D": "the flip chain is recurrent with period 2"})
check(ST("t4-m-20"), math.gcd(12, 18, 30) == 6)
add(ST("t4-m-20"), ["gcd(12, 18) = 6.", "gcd(6, 30) = 6."], L="D")

# t5 Poisson process
add(ST("t5-m-01"), ["N(t) ~ Poisson(λt).", "So A."], L="A")
add(ST("t5-m-02"), ["Exp(λ) has mean 1/λ.", "So A."], L="A")
add(ST("t5-m-03"), ["P(N(t) = 0) = e^(−λt).", "So A."], L="A")
add(ST("t5-m-04"), ["Independent increments.", "So A."], L="A")
add(ST("t5-m-05"), ["Gaps are iid Exp(λ).", "So A."], L="A")
add(ST("t5-m-06"), ["Units first: 30 min = 0.5 h.", "λt = 4 × 0.5 = 2."], L="B")
add(ST("t5-m-07"), ["λt = 3 × 2 = 6.", "P(0) = e^(−6)."], L="B")
add(ST("t5-m-08"), ["30 s = 0.5 min.", "P(T₁ > t) = e^(−λt) = e^(−2 × 0.5).", "= e^(−1)."], L="B")
add(ST("t5-m-09"), ["Poisson: variance = mean.", "= λt."], L="B")
add(ST("t5-m-10"), ["T₃ = sum of 3 iid Exp(λ).", "Gamma(3, λ) (Erlang-3): B."], L="B")
M(ST("t5-m-11"), "Tool: N(t) mean = variance = λt; Tₖ ~ Gamma(k, λ); E(T₁) = 1/λ.",
  {"C": "E(T₁) = 1/λ, not λ", "D": "T₂ is a sum of two exponential gaps: Gamma(2, λ)"})
check(ST("t5-m-12"), abs(5 * 12 / 60 - 1) < 1e-12)
add(ST("t5-m-12"), ["12 min = 0.2 h; λt = 1.", "P(≥ 1) = 1 − P(0).", "= 1 − e^(−1)."], L="C")
add(ST("t5-m-13"), ["Stationary increments: depends on t − s.", "Poisson(λ(t − s)): C."], L="C")
M(ST("t5-m-14"), "Tool: gaps iid Exp(λ): mean 1/λ, variance 1/λ².",
  {"C": "the mean gap is 1/λ", "D": "Exp(λ) variance is 1/λ²"})
add(ST("t5-m-15"), ["Tₖ > t ⇔ fewer than k arrivals by t.", "P(N(t) ≤ k − 1): C."], L="C")
check(ST("t5-m-16"), abs(exp(-2) * (1 + 2) - 3 * exp(-2)) < 1e-15)
add(ST("t5-m-16"), ["T₂ > 1 ⇔ N(1) ≤ 1; λt = 2.", "e^(−2) + 2e^(−2).", "= 3e^(−2)."], L="D")
add(ST("t5-m-17"), ["T₃ ~ Gamma(3, 4).", "Mean 3/4, variance 3/16."], L="D")
M(ST("t5-m-18"), "Tool: stationary and independent increments for disjoint intervals only.",
  {"D": "overlapping intervals share arrivals, so their counts are dependent"})
check(ST("t5-m-19"), abs(6 * 5 / 60 - 0.5) < 1e-12)
add(ST("t5-m-19"), ["5 min = 1/12 h; λt = 1/2.", "P(T₁ ≤ t) = 1 − e^(−λt).", "= 1 − e^(−1/2)."], L="D")
add(ST("t5-m-20"), ["P(X > s + t)/P(X > s) = e^(−λ(s+t))/e^(−λs).", "= e^(−λt) = P(X > t): D."], L="D")

# t6 random walk and gambler's ruin
add(ST("t6-m-01"), ["E(step) = (+1)p + (−1)q.", "= p − q."], L="A")
add(ST("t6-m-02"), ["X ups, n − X downs.", "X − (n − X) = 2X − n."], L="B")
add(ST("t6-m-03"), ["At 0 the game stops.", "Absorbing: C."], L="C")
add(ST("t6-m-04"), ["Starting at N: already there.", "u_N = 1."], L="D")
add(ST("t6-m-05"), ["Fair: u is linear between u₀ = 0 and u_N = 1.", "u_i = i/N."], L="A")
add(ST("t6-m-06"), ["i/N.", "= 4/10 = 0.4."], L="B")
check(ST("t6-m-07"), F(comb(4, 2), 16) == F(3, 8))
add(ST("t6-m-07"), ["Need 2 up, 2 down.", "C(4,2)/2⁴ = 6/16.", "= 3/8."], L="C")
add(ST("t6-m-08"), ["Ruin = 1 − i/N.", "= 1 − 2/8.", "= 0.75."], L="D")
add(ST("t6-m-09"), ["Up with p to i + 1, down with q to i − 1.", "u_i = pu_{i+1} + qu_{i−1}: A."], L="A")
add(ST("t6-m-10"), ["(1/3)/(2/3).", "= 1/2."], L="B")
M(ST("t6-m-11"), "Tool: fair walk: drift 0, ups ~ Bin(n, 1/2), Var(Sₙ) = n.",
  {"D": "after two steps it can be at +2 or −2"})
add(ST("t6-m-12"), ["Fair walk: E(time) = i(N − i).", "= 3 × 4 = 12."], L="D")
add(ST("t6-m-13"), ["Biased: u_i = [1 − (q/p)ⁱ]/[1 − (q/p)ᴺ].", "So A."], L="A")
M(ST("t6-m-14"), "Tool: boundaries u₀ = 0, u_N = 1, first-step recurrence; i/N only if p = q.",
  {"D": "i/N holds only for the fair walk"})
add(ST("t6-m-15"), ["i(N − i).", "= 6 × 6 = 36."], L="C")
r16 = F(1, 2)
check(ST("t6-m-16"), (1 - r16) / (1 - r16 ** 3) == F(4, 7))
add(ST("t6-m-16"), ["r = q/p = 1/2.", "(1 − r)/(1 − r³) = (1/2)/(7/8).", "= 4/7."], L="D")
add(ST("t6-m-17"), ["i(N − i) peaks at i = N/2.", "So A."], L="A")
M(ST("t6-m-18"), "Tool: fair → linear in i; biased → powers of q/p; both ends absorbing.",
  {"C": "one is a probability, the other an expected number of steps"})
check(ST("t6-m-19"), 1 - F(4, 9) == F(5, 9))
add(ST("t6-m-19"), ["Ruin = 1 − i/N.", "= 1 − 4/9.", "= 5/9."], L="C")
add(ST("t6-m-20"), ["mᵢ = [i − N uᵢ]/(q − p).", "So D."], L="D")

# t7 birth–death, M/M/1
add(ST("t7-m-01"), ["A birth adds one.", "n → n + 1."], L="A")
add(ST("t7-m-02"), ["Service completion removes one.", "A death: A."], L="A")
add(ST("t7-m-03"), ["ρ = λ/μ.", "So A."], L="A")
add(ST("t7-m-04"), ["Need ρ < 1.", "λ < μ: A."], L="A")
add(ST("t7-m-05"), ["πₙ = (1 − ρ)ρⁿ; n = 0.", "P₀ = 1 − ρ."], L="A")
add(ST("t7-m-06"), ["λ/μ.", "= 3/6 = 0.5."], L="B")
add(ST("t7-m-07"), ["Flow up = flow down across each cut.", "πₙλₙ = πₙ₊₁μₙ₊₁: B."], L="B")
add(ST("t7-m-08"), ["πₙ = (1 − ρ)ρⁿ.", "n = 2: (1 − ρ)ρ²."], L="B")
add(ST("t7-m-09"), ["Geometric mean count.", "L = ρ/(1 − ρ): B."], L="B")
add(ST("t7-m-10"), ["q = queue only.", "Lq: B."], L="B")
M(ST("t7-m-11"), "Tool: M/M/1 = Poisson arrivals / exponential service / one server, stable when λ < μ.",
  {"C": "the 1 in M/M/1 is one server", "D": "stability needs λ < μ"})
add(ST("t7-m-12"), ["ρ = 4/8 = 1/2.", "P₀ = 1 − ρ = 0.5."], L="C")
add(ST("t7-m-13"), ["W = 1/(μ − λ).", "So C."], L="C")
check(ST("t7-m-14"), F(1, 9) / F(2, 3) == F(1, 6))
add(ST("t7-m-14"), ["ρ = 2/6 = 1/3.", "Lq = ρ²/(1 − ρ) = (1/9)/(2/3).", "= 1/6."], L="C")
M(ST("t7-m-15"), "Tool: q-subscripts exclude service; L and W include it.",
  {"C": "W is total time, waiting plus service", "D": "Wq stops when service begins"})
add(ST("t7-m-16"), ["W = 1/(6 − 4) = 1/2 h.", "= 30 min."], L="D")
check(ST("t7-m-17"), abs(F(1, 3) * F(2, 3) ** 3 - F(8, 81)) == 0 and abs(8 / 81 - 0.0988) < 5e-5)
add(ST("t7-m-17"), ["ρ = 6/9 = 2/3.", "P₃ = (1/3)(2/3)³ = 8/81.", "≈ 0.0988."], L="D")
add(ST("t7-m-18"), ["Local balance: πₙ/πₙ₋₁ = λₙ₋₁/μₙ.", "= λ/(nμ)."], L="D")
M(ST("t7-m-19"), "Tool: Little's law L = λW, Lq = λWq; L − Lq = ρ; W − Wq = 1/μ.",
  {"C": "L − Lq = ρ/(1 − ρ) − ρ²/(1 − ρ) = ρ", "D": "W − Wq is the mean service time 1/μ"})
check(ST("t7-m-20"), abs(0.6 / 2 * 60 - 18) < 1e-12)
add(ST("t7-m-20"), ["ρ = 3/5 = 0.6.", "Wq = ρ/(μ − λ) = 0.6/2 = 0.3 h.", "= 18 min."], L="D")

# t8 branching
add(ST("t8-m-01"), ["Zₙ = generation-n size.", "So A."], L="A")
add(ST("t8-m-02"), ["f(s) = E[sᴷ].", "So A."], L="A")
add(ST("t8-m-03"), ["f(1) = Σpₖ.", "= 1."], L="A")
add(ST("t8-m-04"), ["m = f′(1).", "So A."], L="A")
add(ST("t8-m-05"), ["Extinct by n ⇔ Zₙ = 0.", "So A."], L="A")
add(ST("t8-m-06"), ["np.", "= 2 × 0.4 = 0.8."], L="B")
add(ST("t8-m-07"), ["qₙ = P(Zₙ = 0); Z₀ = 1 ⇒ q₀ = 0.", "qₙ₊₁ = f(qₙ): B."], L="B")
add(ST("t8-m-08"), ["Smallest root of f(s) = s in [0, 1].", "So B."], L="B")
add(ST("t8-m-09"), ["Bin(n, p) PGF = (1 − p + ps)ⁿ.", "n = 2: B."], L="B")
add(ST("t8-m-10"), ["m < 1: subcritical.", "Extinction certain: B."], L="B")
M(ST("t8-m-11"), "Tool: iid offspring counts; generation n + 1 is the children only.",
  {"C": "p₀ > 0 is allowed", "D": "parents are not carried into the next generation"})
check(ST("t8-m-12"), abs(0.5 + 2 * 0.3 - 1.1) < 1e-12)
add(ST("t8-m-12"), ["f′(s) = 0.5 + 0.6s.", "m = f′(1) = 1.1."], L="C")
add(ST("t8-m-13"), ["Each generation × m.", "E[Zₙ] = z mⁿ."], L="C")
add(ST("t8-m-14"), ["q₀ = 0.", "q₁ = f(0) = 1/2."], L="C")
M(ST("t8-m-15"), "Tool: m = f′(1); q₀ = 0; q is the smallest root of q = f(q).",
  {"C": "conditioning on the first generation gives q = f(q)", "D": "s = 1 is always a root; take the smallest"})
add(ST("t8-m-16"), ["m = 2p.", "= 1.4."], L="D")
r17 = sorted(np.roots([0.36, 0.48 - 1, 0.16]).real)
check(ST("t8-m-17"), np.allclose(r17, [4 / 9, 1]))
add(ST("t8-m-17"), ["f(s) = (0.4 + 0.6s)² = s.", "0.36s² − 0.52s + 0.16 = 0: roots 4/9 and 1.", "Smallest: 4/9.",
                    "Shortcut: q = ((1 − p)/p)² for Bin(2, p), p > 1/2."], L="D")
add(ST("t8-m-18"), ["Z stays at 1 forever.", "q = 0."], L="D")
M(ST("t8-m-19"), "Tool: m > 1 ⇒ q < 1; p₀ > 0 ⇒ q > 0.",
  {"C": "1 − q > 0 when q < 1", "D": "with p₀ > 0 the first individual can have no children"})
r20 = sorted(np.roots([0.7, 0.2 - 1, 0.1]).real)
check(ST("t8-m-20"), np.allclose(r20, [1 / 7, 1]))
add(ST("t8-m-20"), ["0.7q² + 0.2q + 0.1 = q ⇒ 0.7q² − 0.8q + 0.1 = 0.", "(q − 1)(0.7q − 0.1) = 0.", "Smallest root: 1/7."], L="D")

# t9 renewal
add(ST("t9-m-01"), ["Sₙ = X₁ + … + Xₙ.", "So A."], L="A")
add(ST("t9-m-02"), ["Cycle lengths iid, positive.", "So A."], L="A")
add(ST("t9-m-03"), ["N(t) = max{n : Sₙ ≤ t}.", "Renewals so far: A."], L="A")
add(ST("t9-m-04"), ["m(t) = E[N(t)].", "So A."], L="A")
add(ST("t9-m-05"), ["Epochs 3, 6, 9 ≤ 10; 12 > 10.", "N(10) = 3."], L="A")
add(ST("t9-m-06"), ["Rate = 1/μ.", "= 1/4 per hour."], L="B")
add(ST("t9-m-07"), ["At least n renewals ⇔ nth epoch by t.", "Sₙ ≤ t: B."], L="B")
add(ST("t9-m-08"), ["iid exponential gaps.", "Poisson process: B."], L="B")
add(ST("t9-m-09"), ["m(t)/t → 1/μ.", "So B."], L="B")
add(ST("t9-m-10"), ["Reward per cycle ÷ cycle length.", "E[R]/E[X]: B."], L="B")
M(ST("t9-m-11"), "Tool: Sₙ cumulative; N(t) random; m(t) = E N(t); rate = 1/μ.",
  {"C": "the renewal function is defined as E[N(t)]", "D": "the long-run rate is 1/μ, not μ"})
check(ST("t9-m-12"), F(1, 4) + 3 * F(3, 4) == F(5, 2))
add(ST("t9-m-12"), ["1(1/4) + 3(3/4).", "= 1/4 + 9/4.", "= 2.5."], L="C")
add(ST("t9-m-13"), ["1/μ.", "= 1/2.5 = 0.4."], L="C")
M(ST("t9-m-14"), "Tool: Poisson = renewal with iid Exp(λ) gaps.",
  {"C": "N(t) ~ Poisson(λt), so E N(t) = λt", "D": "other gap laws give non-Poisson renewal processes"})
add(ST("t9-m-15"), ["E[R]/E[X].", "= 60/4 = 15 per hour."], L="C")
add(ST("t9-m-16"), ["Exactly n by t: nth in, (n + 1)th not.", "Sₙ ≤ t < Sₙ₊₁: D."], L="D")
add(ST("t9-m-17"), ["Epochs 2.5, 5, 7.5 ≤ 9; 10 > 9.", "N(9) = 3."], L="D")
add(ST("t9-m-18"), ["Long run depends on the mean only.", "Finite t depends on the whole law: D."], L="D")
M(ST("t9-m-19"), "Tool: long-run reward rate = E[R]/E[X].",
  {"C": "the theorem is a long-run average", "D": "it is E[R]/E[X], reward over length"})
check(ST("t9-m-20"), F(60, 8) == F(15, 2))
add(ST("t9-m-20"), ["8 min = 8/60 h.", "Rate = 60/8.", "= 7.5 per hour."], L="D")



# batch 19: design t1 to t8
def DE(n):
    return f"design-{n}"


repair(DE("t1-m-18"), "the explanation stopped mid-sentence",
       explanation="A, B and D are true. The additive model contains treatment and block effects; standard ANOVA assumes independent errors with common variance; blocks do not replace randomisation. C is false: with one observation per cell, interaction cannot be separated from residual error.")
repair(DE("t7-m-15"), "the explanation did not say why D is false",
       explanation="A, B and C are correct. D is false: that is the Latin-square formula; the RBD estimator is x̂ = (tB + rT − G)/[(t − 1)(r − 1)].")


def crd_F(sst, sse, a, N):
    return F(sst, a - 1) / F(sse, N - a)


def rbd_F(sst, sse, a, b):
    return F(sst) / (a - 1) / (F(sse) / ((a - 1) * (b - 1)))


# t1 ANOVA tables and df
add(DE("t1-m-01"), ["a means, one grand-mean constraint.", "df = a − 1."], L="A")
add(DE("t1-m-02"), ["CF = G²/N.", "Subtract it from raw sums of squares: B."], L="B")
add(DE("t1-m-03"), ["Error df = N − a.", "= 25 − 5 = 20.", "Check: 4 + 20 = 24 = N − 1."], L="C")
add(DE("t1-m-04"), ["F = MS_treatment / MS_error.", "So D.", "Trap: SS ratios ignore df."], L="D")
add(DE("t1-m-05"), ["H₀: all means equal.", "Reject ⇒ at least one differs: A."], L="A")
add(DE("t1-m-06"), ["b block effects, one constraint.", "b − 1."], L="B")
add(DE("t1-m-07"), ["Total df = N − 1.", "= 19.", "Check: 3 + 16 = 19."], L="C")
add(DE("t1-m-08"), ["RBD error df = (a − 1)(b − 1).", "= 4 × 3 = 12."], L="D")
check(DE("t1-m-09"), crd_F(60, 40, 4, 20) == 8)
add(DE("t1-m-09"), ["df: 3 and 16.", "MS_T = 60/3 = 20; MS_E = 40/16 = 2.5.", "F = 20/2.5 = 8."], L="A")
check(DE("t1-m-10"), rbd_F(80, 20, 5, 4) == 12)
add(DE("t1-m-10"), ["df: 4 and 12.", "MS_T = 80/4 = 20; MS_E = 20/12 = 5/3.", "F = 20 ÷ 5/3 = 12."], L="B")
M(DE("t1-m-11"), "Tool: CRD df: a − 1 + N − a = N − 1; F = MS_T/MS_E.",
  {"C": "total df = N − 1", "D": "F divides mean squares, not sums of squares"})
add(DE("t1-m-12"), ["Blocks absorb a known nuisance source.", "Residual error shrinks: D."], L="D")
add(DE("t1-m-13"), ["N = 4 × 3 = 12.", "Total df = 11.", "Check: 3 + 2 + 6 = 11."], L="A")
M(DE("t1-m-14"), "Tool: RBD df: a − 1, b − 1, (a − 1)(b − 1).",
  {"C": "error df = (a − 1)(b − 1)", "D": "one observation per cell leaves interaction inside the error"})
ss15 = F(30 ** 2 + 42 ** 2 + 26 ** 2, 4) - F(98 ** 2, 12)
check(DE("t1-m-15"), abs(float(ss15) - 34.6667) < 5e-5)
add(DE("t1-m-15"), ["ΣT²/n = (900 + 1764 + 676)/4 = 835.", "CF = 98²/12 = 800.3333.", "SS_T = 835 − 800.3333 ≈ 34.6667."], L="C")
add(DE("t1-m-16"), ["Omnibus F says some mean differs.", "Locate with contrasts or post-hoc: D."], L="D")
check(DE("t1-m-17"), rbd_F(125, 25, 6, 5) == 20)
add(DE("t1-m-17"), ["df: 5 and 20.", "MS_T = 25; MS_E = 1.25.", "F = 20."], L="A")
M(DE("t1-m-18"), "Tool: additive RBD: treatment + block + error; one per cell.",
  {"C": "one observation per cell leaves interaction inside the error", "D": "randomisation still happens within each block"})
check(DE("t1-m-19"), crd_F(72, 18, 3, 15) == 24)
add(DE("t1-m-19"), ["df: 2 and 12.", "MS_T = 36; MS_E = 1.5.", "F = 24."], L="C")
add(DE("t1-m-20"), ["Real block effect moves out of SS_E.", "Smaller MS_E ⇒ larger F: D."], L="D")

# t2 CRD, RBD, Latin square
add(DE("t2-m-01"), ["No blocks, unrestricted random allocation.", "CRD: A."], L="A")
add(DE("t2-m-02"), ["Complete block: every treatment once.", "So B."], L="B")
add(DE("t2-m-03"), ["p × p grid, p treatments.", "So C."], L="C")
add(DE("t2-m-04"), ["Two blocking directions.", "Rows and columns: D."], L="D")
add(DE("t2-m-05"), ["One nuisance grouping.", "RBD: A."], L="A")
add(DE("t2-m-06"), ["Randomise without breaking the Latin property.", "So B."], L="B")
add(DE("t2-m-07"), ["(a − 1)(b − 1).", "= 3 × 4 = 12."], L="C")
add(DE("t2-m-08"), ["N = 25.", "Total df = 24."], L="D")
add(DE("t2-m-09"), ["LS error df = (p − 1)(p − 2).", "= 3 × 2 = 6."], L="A")
add(DE("t2-m-10"), ["N = 12.", "Total df = 11."], L="B")
M(DE("t2-m-11"), "Tool: complete RBD: one block factor, every treatment once per block, ab units.",
  {"C": "an RBD has one blocking factor; two is a Latin square", "D": "b blocks of a treatments give ab units"})
add(DE("t2-m-12"), ["Each treatment appears p times.", "SS_T = ΣTₖ²/p − CF: D."], L="D")
add(DE("t2-m-13"), ["(p − 1)(p − 2).", "= 5 × 4 = 20."], L="A")
M(DE("t2-m-14"), "Tool: Latin square: each treatment once per row and per column; no interactions.",
  {"C": "each treatment occurs once in every column", "D": "one observation per cell leaves no room for interactions"})
ss15b = F(29 ** 2 + 34 ** 2 + 33 ** 2, 3) - F(96 ** 2, 9)
check(DE("t2-m-15"), ss15b == F(14, 3))
add(DE("t2-m-15"), ["CF = 96²/9 = 1024.", "(841 + 1156 + 1089)/3 = 3086/3.", "SS_T = 3086/3 − 1024 = 14/3."], L="C")
add(DE("t2-m-16"), ["Two crossed nuisance directions, 4 levels each, 4 treatments.", "4 × 4 Latin square: D."], L="D")
check(DE("t2-m-17"), F(20) - F(8, 3) - 8 - F(14, 3) == F(14, 3))
add(DE("t2-m-17"), ["SS_E = total − rows − columns − treatments.", "= 20 − 8/3 − 8 − 14/3.", "= 14/3."], L="A")
M(DE("t2-m-18"), "Tool: Latin square: equal p, additive, error df (p − 1)(p − 2).",
  {"C": "one observation per cell leaves no room for interactions", "D": "error df = (p² − 1) − 3(p − 1) = (p − 1)(p − 2)"})
check(DE("t2-m-19"), rbd_F(F(25, 2), F(5, 6), 3, 4) == 45)
add(DE("t2-m-19"), ["df: 2 and 6.", "MS_T = 25/4; MS_E = 5/36.", "F = (25/4)(36/5) = 45."], L="C")
add(DE("t2-m-20"), ["Equal levels, additivity, few error df.", "So D."], L="D")

# t3 factorials
add(DE("t3-m-01"), ["2 × 2.", "= 4."], L="A")
add(DE("t3-m-02"), ["Average over B.", "ȳ(A+) − ȳ(A−): B."], L="B")
add(DE("t3-m-03"), ["2³.", "= 8."], L="C")
add(DE("t3-m-04"), ["A's effect changes with B.", "So D."], L="D")
add(DE("t3-m-05"), ["2³ − 1 = 7.", "3 main + 3 two-factor + 1 three-factor."], L="A")
add(DE("t3-m-06"), ["Independent units, same combination.", "So B."], L="B")
check(DE("t3-m-07"), F(13 + 19, 2) - F(9 + 11, 2) == 6)
add(DE("t3-m-07"), ["Ā+ = (13 + 19)/2 = 16.", "Ā− = (9 + 11)/2 = 10.", "A = 6."], L="C")
check(DE("t3-m-08"), F(11 + 19, 2) - F(9 + 13, 2) == 4)
add(DE("t3-m-08"), ["B̄+ = (11 + 19)/2 = 15.", "B̄− = (9 + 13)/2 = 11.", "B = 4."], L="D")
check(DE("t3-m-09"), (19 - 11) - (13 - 9) == 4)
add(DE("t3-m-09"), ["A at B+: 19 − 11 = 8.", "A at B−: 13 − 9 = 4.", "AB = 8 − 4 = 4."], L="A")
add(DE("t3-m-10"), ["4 cells × (r − 1).", "= 4 × 4 = 16."], L="D")
add(DE("t3-m-11"), ["8 × 3.", "= 24."], L="C")
add(DE("t3-m-12"), ["Each cell: (−1)² + 1² = 2.", "4 cells × 2 = 8."], L="B")
add(DE("t3-m-13"), ["MS_A = 72/1 = 72.", "MS_E = 8/4 = 2.", "F = 36."], L="A")
add(DE("t3-m-14"), ["8 × (4 − 1).", "= 24."], L="B")
M(DE("t3-m-15"), "Tool: all combinations; marginal main effects; pure error needs replicates.",
  {"D": "with one observation per cell there is no within-cell variation"})
M(DE("t3-m-16"), "Tool: interaction = effect of A depends on B; read the cell means.",
  {"C": "simple effects show A at each level of B", "D": "interaction is a property of the response, not of randomisation"})
M(DE("t3-m-17"), "Tool: 2² with r replicates: 1 + 1 + 1 treatment df, 4(r − 1) error, 4r − 1 total.",
  {"D": "total df = 4r − 1"})
add(DE("t3-m-18"), ["AB = 5 − 5.", "= 0."], L="B")
add(DE("t3-m-19"), ["N = 8 × 5 = 40.", "Total df = 39."], L="C")
add(DE("t3-m-20"), ["Sign of A's effect flips with B.", "Interaction: report conditional effects: D."], L="D")

# t4 BIBD
add(DE("t4-m-01"), ["v = treatments.", "So A."], L="A")
add(DE("t4-m-02"), ["k = block size.", "So B."], L="B")
add(DE("t4-m-03"), ["λ = blocks holding a given pair.", "So C."], L="C")
add(DE("t4-m-04"), ["Incomplete: k < v.", "So D."], L="D")
add(DE("t4-m-05"), ["Rows = treatments, columns = blocks.", "v × b."], L="A")
add(DE("t4-m-06"), ["Row = one treatment's blocks.", "Sum = r."], L="B")


def bibd(v, b, r, k, lam):
    return b * k == v * r and lam * (v - 1) == r * (k - 1)


check(DE("t4-m-07"), bibd(4, 8, 6, 3, 4))
add(DE("t4-m-07"), ["bk = vr.", "8 × 3 = 4r.", "r = 6."], L="C")
check(DE("t4-m-08"), bibd(7, 7, 3, 3, 1))
add(DE("t4-m-08"), ["λ(v − 1) = r(k − 1).", "6λ = 3 × 2.", "λ = 1."], L="D")
check(DE("t4-m-09"), bibd(6, 10, 5, 3, 2))
add(DE("t4-m-09"), ["bk = vr.", "3b = 30.", "b = 10."], L="A")
check(DE("t4-m-10"), bibd(4, 6, 3, 2, 1))
add(DE("t4-m-10"), ["λ(v − 1) = r(k − 1).", "3λ = 3.", "λ = 1."], L="B")
check(DE("t4-m-11"), bibd(5, 10, 4, 2, 1))
add(DE("t4-m-11"), ["λ(v − 1) = r(k − 1).", "4λ = 4.", "λ = 1."], L="C")
add(DE("t4-m-12"), ["Ones = bk = vr.", "6 × 2 = 12."], L="D")
check(DE("t4-m-13"), bibd(9, 12, 4, 3, 1))
add(DE("t4-m-13"), ["λ(v − 1) = r(k − 1).", "8λ = 8.", "λ = 1."], L="A")
check(DE("t4-m-14"), bibd(8, 14, 7, 4, 3))
add(DE("t4-m-14"), ["bk = vr.", "4b = 56.", "b = 14."], L="B")
M(DE("t4-m-15"), "Tool: bk = vr (placements), λ(v − 1) = r(k − 1) (pairs with a fixed treatment).",
  {"D": "λ counts blocks containing a pair; r counts blocks containing one treatment"})
M(DE("t4-m-16"), "Tool: N is v × b; rows sum to r, columns to k.",
  {"D": "rows sum to r, not k"})
M(DE("t4-m-17"), "Tool: NN′ = (r − λ)I + λJ.",
  {"D": "off-diagonal entries are λ"})
add(DE("t4-m-18"), ["Count placements by blocks (bk) and by treatments (vr).", "So B."], L="B")
add(DE("t4-m-19"), ["Fix one treatment; count its partners.", "So C."], L="C")
add(DE("t4-m-20"), ["The identities are necessary only.", "So D."], L="D")

# t5 principles
add(DE("t5-m-01"), ["Fisher's three.", "Replication, randomisation, local control: A."], L="A")
add(DE("t5-m-02"), ["Independent units, same treatment.", "So B."], L="B")
add(DE("t5-m-03"), ["Chance allocation.", "So C."], L="C")
add(DE("t5-m-04"), ["Local control = blocking.", "So D."], L="D")
add(DE("t5-m-05"), ["Smallest independently treated unit.", "So A."], L="A")
add(DE("t5-m-06"), ["CRD has no block factor.", "So B."], L="B")
add(DE("t5-m-07"), ["5 × 4.", "= 20."], L="C")
add(DE("t5-m-08"), ["6 × 3.", "= 18."], L="D")
add(DE("t5-m-09"), ["5 × 4.", "= 20."], L="A")
add(DE("t5-m-10"), ["Randomise inside each block.", "So B."], L="B")
add(DE("t5-m-11"), ["RBD: one blocking factor.", "So C."], L="C")
add(DE("t5-m-12"), ["Rows and columns.", "Two directions: D."], L="D")
add(DE("t5-m-13"), ["p².", "= 36."], L="A")
add(DE("t5-m-14"), ["4 × 7.", "= 28."], L="B")
M(DE("t5-m-15"), "Tool: replication = independent units per treatment.",
  {"D": "repeated readings on one unit are pseudo-replicates"})
M(DE("t5-m-16"), "Tool: randomisation removes systematic bias, not chance imbalance.",
  {"C": "realised group means still vary by chance"})
M(DE("t5-m-17"), "Tool: blocking reduces error; randomisation is still needed.",
  {"C": "treatments are still randomised within blocks"})
add(DE("t5-m-18"), ["8 × 3.", "= 24."], L="B")
add(DE("t5-m-19"), ["6 × 5.", "= 30."], L="C")
add(DE("t5-m-20"), ["7².", "= 49."], L="D")

# t6 confounding, split-plot, PBIBD
add(DE("t6-m-01"), ["The effect equals a block contrast.", "Aliased: A."], L="A")
add(DE("t6-m-02"), ["2³.", "= 8."], L="B")
add(DE("t6-m-03"), ["Blocks by the ABC sign.", "ABC is confounded: C."], L="C")
add(DE("t6-m-04"), ["Partial: confounded effect rotates over replicates.", "So D."], L="D")
add(DE("t6-m-05"), ["Hard-to-change → whole plots.", "So A."], L="A")
add(DE("t6-m-06"), ["Pairs are grouped into associate classes.", "So B."], L="B")
add(DE("t6-m-07"), ["8/2.", "= 4."], L="C")
add(DE("t6-m-08"), ["b − 1.", "= 3."], L="D")
add(DE("t6-m-09"), ["First associates meet λ₁ times.", "= 2."], L="A")
add(DE("t6-m-10"), ["Whole-plot factor → whole-plot error.", "So B."], L="B")
add(DE("t6-m-11"), ["Subplot factor and AB → subplot error.", "So C."], L="C")
add(DE("t6-m-12"), ["Same effect lost in every replicate.", "So D."], L="D")
add(DE("t6-m-13"), ["16/4.", "= 4."], L="A")
add(DE("t6-m-14"), ["4 × 5.", "= 20."], L="B")
M(DE("t6-m-15"), "Tool: confounding = an effect aliased with blocks; partial confounding rotates it.",
  {"D": "confounding is a systematic aliasing, not random error"})
M(DE("t6-m-16"), "Tool: split-plot = two randomisation stages, two error strata.",
  {"C": "subplots within a whole plot share it, so they are not whole-plot replicates"})
M(DE("t6-m-17"), "Tool: PBIBD: λ depends on the associate class; BIBD: one λ.",
  {"D": "PBIBD allows different λ for different classes"})
add(DE("t6-m-18"), ["3 × 6.", "= 18."], L="B")
add(DE("t6-m-19"), ["b − 1.", "= 4."], L="C")
add(DE("t6-m-20"), ["16/8.", "= 2."], L="D")

# t7 missing plot
add(DE("t7-m-01"), ["RBD: x̂ = (tB + rT − G)/[(t − 1)(r − 1)].", "Uses t and r: A."], L="A")
add(DE("t7-m-02"), ["B = affected block total without the gap.", "So B."], L="B")
add(DE("t7-m-03"), ["R = affected row total without the gap.", "So C."], L="C")
add(DE("t7-m-04"), ["Each estimate costs one error df.", "So D."], L="D")
add(DE("t7-m-05"), ["LS: x̂ = [p(R + C + T) − 2G]/[(p − 1)(p − 2)].", "Row, column, treatment totals: A."], L="A")
add(DE("t7-m-06"), ["A fitted value, not data.", "So B."], L="B")
check(DE("t7-m-07"), 3 * 20 + 3 * 18 - 48 == 66)
add(DE("t7-m-07"), ["tB + rT − G.", "= 60 + 54 − 48.", "= 66."], L="C")
add(DE("t7-m-08"), ["12 − 1.", "= 11."], L="D")
check(DE("t7-m-09"), 3 * (14 + 12 + 13) - 2 * 30 == 57)
add(DE("t7-m-09"), ["p(R + C + T) − 2G.", "= 3 × 39 − 60.", "= 57."], L="A")
add(DE("t7-m-10"), ["(t − 1)(r − 1).", "= 3 × 2 = 6."], L="B")
add(DE("t7-m-11"), ["17 − 1.", "= 16."], L="C")
add(DE("t7-m-12"), ["(p − 1)(p − 2).", "= 3 × 2 = 6."], L="D")
check(DE("t7-m-13"), F(66, 4) == F(33, 2))
add(DE("t7-m-13"), ["Numerator 66.", "Denominator (2)(2) = 4.", "x̂ = 16.5."], L="A")
check(DE("t7-m-14"), F(57, 2) == F(57, 2) and 57 / 2 == 28.5)
add(DE("t7-m-14"), ["Numerator 57.", "Denominator (2)(1) = 2.", "x̂ = 28.5."], L="B")
M(DE("t7-m-15"), "Tool: RBD: x̂ = (tB + rT − G)/[(t − 1)(r − 1)], totals without the gap.",
  {"D": "that is the Latin-square formula"})
M(DE("t7-m-16"), "Tool: LS: x̂ = [p(R + C + T) − 2G]/[(p − 1)(p − 2)].",
  {"D": "a Latin square needs its own estimator with row, column and treatment totals"})
M(DE("t7-m-17"), "Tool: insert x̂, recompute SS, cut error df by one.",
  {"D": "the error df falls by one"})
add(DE("t7-m-18"), ["Several gaps share totals.", "Estimate simultaneously or iterate: B."], L="B")
add(DE("t7-m-19"), ["The formula is derived with the cell removed.", "So C."], L="C")
add(DE("t7-m-20"), ["Informative missingness biases the analysis.", "So D."], L="D")

# t8 connectedness and orthogonality
add(DE("t8-m-01"), ["Connected ⇔ all treatment contrasts estimable.", "So A."], L="A")
add(DE("t8-m-02"), ["Vertices = treatments; edge = share a block.", "So B."], L="B")
add(DE("t8-m-03"), ["rank(C) = v − 1.", "So C."], L="C")
add(DE("t8-m-04"), ["A path reaches every vertex.", "Connected: D."], L="D")
add(DE("t8-m-05"), ["Orthogonal ⇔ zero cross-products.", "So A."], L="A")
add(DE("t8-m-06"), ["Each treatment once in each block.", "Orthogonal to blocks: B."], L="B")
add(DE("t8-m-07"), ["v − 1 = 4 = rank(C).", "Connected: 1."], L="C")
add(DE("t8-m-08"), ["v − 1.", "= 7."], L="D")
add(DE("t8-m-09"), ["c = v − rank(C).", "= 6 − 4 = 2."], L="A")
add(DE("t8-m-10"), ["Paths are enough.", "Equal concurrence is not needed: B."], L="B")
add(DE("t8-m-11"), ["Each treatment once per row and column.", "Orthogonal to both: C."], L="C")
add(DE("t8-m-12"), ["K = diag(block sizes).", "Equal sizes: kI."], L="D")
add(DE("t8-m-13"), ["rank(C) = v − c.", "= 10 − 3 = 7."], L="A")
check(DE("t8-m-14"), comb(7, 2) == 21)
add(DE("t8-m-14"), ["λ = 1 > 0: every pair joined.", "C(7, 2) = 21 edges."], L="B")
M(DE("t8-m-15"), "Tool: connected ⇔ one component ⇔ rank(C) = v − 1; paths suffice.",
  {"D": "a path through other treatments is enough"})
M(DE("t8-m-16"), "Tool: orthogonality = zero centred cross-products; connectedness = estimability.",
  {"D": "a connected design need not be orthogonal (any BIBD)"})
M(DE("t8-m-17"), "Tool: C = R − NK⁻¹N′ is v × v; connected ⇔ rank v − 1.",
  {"D": "rank(C) is at most v − 1 because C's rows sum to 0"})
check(DE("t8-m-18"), comb(5, 2) == 10)
add(DE("t8-m-18"), ["v(v − 1)/2.", "= 5 × 4/2 = 10."], L="B")
add(DE("t8-m-19"), ["v − 1.", "= 8."], L="C")
add(DE("t8-m-20"), ["c = v − rank(C).", "= 8 − 5 = 3."], L="D")



# batch 20: nonparam t1 to t8, plus three explanations that named a candidate's marked answer
import itertools


def NP(n):
    return f"np-{n}"


repair("inf-t14-m-07", "the explanation named the option a candidate marked",
       explanation="The expected frequencies are 160 × (1, 4, 6, 4, 1)/16 = 10, 40, 60, 40, 10. The five terms are 4.900, 3.600, 0.600, 2.025 and 1.600, summing to 12.725. Option B, 10.275, falls short by 2.45, close to the size of the fourth term: check that every term is included.")
repair(NP("t4-m-09"), "the explanation named the option a candidate marked",
       explanation="ρ = 1 − 6(108)/[10(100 − 1)] = 1 − 648/990 = 0.345455. Worth knowing: Pearson's r on the same RAW prices is 0.716682 — more than double, and not among the options — because two extreme years dominate a distance-based measure.")
repair("pr-t10-m-01", "the explanation named the option a candidate marked",
       explanation="f(x | X+Y = s) = λ²e^(−λs)/(λ²s e^(−λs)) = 1/s on 0 < x < s, which is the Uniform(0, s) density; at s = 2 that is Uniform(0, 2). Option A is the distribution of the SUM, a tempting trap; option B has unbounded support and so cannot describe a variable confined to (0, 2).")
repair(NP("t4-m-10"), "Σd² is always even (Σd = 0), so Σd² = 35 cannot occur; the item now uses n = 5, Σd² = 20, where ρ = 0 is attainable",
       stem="For n = 5 with Σd² = 20, Spearman's ρ equals:",
       explanation="ρ = 1 − 6(20)/[5(25 − 1)] = 1 − 120/120 = 0. This is not a coincidence: max Σd² = 5(24)/3 = 40, and 20 is exactly half of it. Since ρ = 1 − 2(Σd²/max), any Σd² at half its maximum gives exactly zero.",
       check="Σd² = 20 is half the maximum 40, the centre of the null distribution of Σd², which is symmetric about n(n² − 1)/6.")


def perm_tail(n, s):
    """exact P(Σd² ≤ s) under independence"""
    tot = hit = 0
    for p in itertools.permutations(range(n)):
        tot += 1
        hit += sum((i - j) ** 2 for i, j in zip(range(n), p)) <= s
    return F(hit, tot)


check(NP("t4 Σd² is always even"), all(sum((i - j) ** 2 for i, j in zip(range(6), p)) % 2 == 0
                                       for p in itertools.permutations(range(6))))
check(NP("t4-m-07 exact p"), perm_tail(5, 4) == F(8, 120))
check(NP("t4-m-16 exact p"), abs(float(perm_tail(7, 20)) - 0.069444) < 5e-7)
check(NP("t4-m-12 population values"), abs(2 / PI * math.asin(0.5) - 1 / 3) < 1e-12 and abs(6 / PI * math.asin(0.25) - 0.482584) < 5e-7)


def rho(n, s):
    return 1 - F(6 * s, n * (n * n - 1))


# t1 Mann–Whitney
add(NP("t1-m-01"), ["Two independent groups.", "So A."], L="A")
add(NP("t1-m-02"), ["Ranks need order.", "Ordinal at least: B."], L="B")
add(NP("t1-m-03"), ["Ties share the average of the ranks they occupy.", "So C."], L="C")
add(NP("t1-m-04"), ["U₁ + U₂ = n₁n₂.", "= 4 × 5 = 20."], L="D")
add(NP("t1-m-05"), ["Null: groups exchangeable.", "E(U) = n₁n₂/2."], L="A")
add(NP("t1-m-06"), ["Two independent samples, ranks.", "Mann–Whitney U: B."], L="B")
add(NP("t1-m-07"), ["U₁ = R₁ − n₁(n₁ + 1)/2.", "= 30 − 21.", "= 9."], L="C")
add(NP("t1-m-08"), ["U₂ = n₁n₂ − U₁.", "= 56 − 42.", "= 14."], L="B")
add(NP("t1-m-09"), ["n₁n₂/2.", "= 30/2 = 15."], L="B")
check(NP("t1-m-10"), F(5 * 6 * 12, 12) == 30)
add(NP("t1-m-10"), ["Var(U) = n₁n₂(N + 1)/12.", "= 5 × 6 × 12/12.", "= 30."], L="C")
add(NP("t1-m-11"), ["(7 + 8 + 9)/3.", "= 8."], L="B")
M(NP("t1-m-12"), "Tool: U₁ + U₂ = n₁n₂; each U counts pairwise wins, so U ≥ 0.",
  {"D": "U₁ = U₂ only when U₁ = n₁n₂/2"})
add(NP("t1-m-13"), ["No ties.", "Var(U) = n₁n₂(N + 1)/12: A."], L="A")
add(NP("t1-m-14"), ["Same people twice: paired.", "Signed-rank or sign test: C."], L="C")
add(NP("t1-m-15"), ["100 − 12 × 13/2.", "= 100 − 78.", "= 22."], L="A")
add(NP("t1-m-16"), ["Multiply by 1 − Σ(t³ − t)/(N³ − N).", "So B."], L="B")
M(NP("t1-m-17"), "Tool: H₀ is equal distributions; a median reading needs equal shapes.",
  {"B": "rejection can come from spread or shape, not only medians"})
check(NP("t1-m-18"), F(10 * 12 * 23, 12) == 230)
add(NP("t1-m-18"), ["n₁n₂(N + 1)/12.", "= 10 × 12 × 23/12.", "= 230."], L="C")
add(NP("t1-m-19"), ["It compares whole distributions.", "Shape and spread count too: C."], L="C")
add(NP("t1-m-20"), ["Pool all 30, rank together.", "Average tied ranks: D."], L="D")

# t2 sign and signed-rank
add(NP("t2-m-01"), ["Both use within-pair differences.", "Paired: A."], L="A")
add(NP("t2-m-02"), ["After − before = −4.", "A decrease of 4: B."], L="B")
add(NP("t2-m-03"), ["Sign test: + or − only.", "So C."], L="C")
add(NP("t2-m-04"), ["Drop zeros.", "m = 10 − 2 = 8."], L="D")
add(NP("t2-m-05"), ["No shift: + and − equally likely.", "1/2."], L="A")
add(NP("t2-m-06"), ["Signed-rank uses magnitudes.", "Needs symmetric differences: B."], L="B")
add(NP("t2-m-07"), ["X ~ Bin(m, 1/2).", "E(X) = 8/2 = 4."], L="C")
add(NP("t2-m-08"), ["mpq.", "= 12 × 1/4 = 3."], L="D")
add(NP("t2-m-09"), ["W⁺ = sum of positive ranks.", "2 + 4 + 6 = 12."], L="A")
add(NP("t2-m-10"), ["W⁺ + W⁻ = m(m + 1)/2.", "= 21."], L="B")
add(NP("t2-m-11"), ["Rank |dᵢ| (non-zero), then reattach signs.", "So C."], L="C")
M(NP("t2-m-12"), "Tool: sign test: drop zeros, X ~ Bin(m, 1/2), signs only.",
  {"C": "only the signed-rank location reading needs symmetry"})
check(NP("t2-m-13"), F(6 * 7, 4) == F(21, 2))
add(NP("t2-m-13"), ["m(m + 1)/4.", "= 42/4.", "= 10.5."], L="A")
check(NP("t2-m-14"), F(6 * 7 * 13, 24) == F(91, 4))
add(NP("t2-m-14"), ["m(m + 1)(2m + 1)/24.", "= 6 × 7 × 13/24.", "= 22.75."], L="B")
add(NP("t2-m-15"), ["Tied |d| get the average rank.", "So C."], L="C")
M(NP("t2-m-16"), "Tool: signed-rank: paired, ranks |d|, symmetry for a location reading.",
  {"D": "counting positive signs only is the sign test"})
add(NP("t2-m-17"), ["Skewed differences break signed-rank's symmetry.", "Sign test: A."], L="A")
add(NP("t2-m-18"), ["Non-zero: 2, −1, 3, 4, −2, 1.", "4 positive of 6.", "= 2/3."], L="B")
add(NP("t2-m-19"), ["Sign test throws away magnitudes.", "So C."], L="C")
add(NP("t2-m-20"), ["Var(W⁺) = m(m + 1)(2m + 1)/24.", "So D."], L="D")

# t3 Kruskal–Wallis and Friedman
add(NP("t3-m-01"), ["Several independent groups.", "So A."], L="A")
add(NP("t3-m-02"), ["Same units, several treatments.", "So B."], L="B")
add(NP("t3-m-03"), ["Pool, then rank together.", "So C."], L="C")
add(NP("t3-m-04"), ["χ² df = k − 1.", "So D."], L="D")
add(NP("t3-m-05"), ["Rank 1 … k within each block.", "So A."], L="A")
add(NP("t3-m-06"), ["Omnibus: some distribution differs.", "So B."], L="B")
H7 = F(12, 12 * 13) * (F(10 ** 2, 4) + F(26 ** 2, 4) + F(42 ** 2, 4)) - 3 * 13
check(NP("t3-m-07"), abs(float(H7) - 9.8462) < 5e-5)
add(NP("t3-m-07"), ["H = 12/[N(N + 1)] Σ Rⱼ²/nⱼ − 3(N + 1).", "= (12/156)(25 + 169 + 441) − 39.", "= 635/13 − 39 ≈ 9.85."], L="C")
add(NP("t3-m-08"), ["k − 1.", "= 4."], L="D")
add(NP("t3-m-09"), ["N(N + 1)/2.", "= 78."], L="A")
add(NP("t3-m-10"), ["Each block: 1 + 2 + 3 = 6.", "4 × 6 = 24."], L="B")
Q11 = F(12, 4 * 3 * 4) * (11 ** 2 + 7 ** 2 + 6 ** 2) - 3 * 4 * 4
check(NP("t3-m-11"), Q11 == F(7, 2))
add(NP("t3-m-11"), ["Q = 12/[bk(k + 1)] ΣRⱼ² − 3b(k + 1).", "= (12/48)(206) − 48.", "= 3.5."], L="C")
M(NP("t3-m-12"), "Tool: KW: independent groups, pooled ranks, χ²(k − 1), omnibus.",
  {"D": "an omnibus test needs post-hoc comparisons to locate pairs"})
add(NP("t3-m-13"), ["C = 1 − Σ(t³ − t)/(N³ − N).", "So A."], L="A")
add(NP("t3-m-14"), ["Ranks within blocks.", "So B."], L="B")
check(NP("t3-m-15"), 1 - F(2 ** 3 - 2, 6 ** 3 - 6) == F(34, 35))
add(NP("t3-m-15"), ["1 − (2³ − 2)/(6³ − 6).", "= 1 − 6/210.", "= 34/35."], L="C")
add(NP("t3-m-16"), ["Follow up with multiplicity control.", "So D."], L="D")
M(NP("t3-m-17"), "Tool: Friedman: blocks, within-block ranks 1 … k, χ²(k − 1).",
  {"D": "Friedman ranks within each block"})
check(NP("t3-m-18"), Q11 == F(7, 2) and 11 + 7 + 6 == 24)
add(NP("t3-m-18"), ["Check: 11 + 7 + 6 = 24 = b·k(k + 1)/2.", "Q = (12/48)(121 + 49 + 36) − 48.", "= 3.5."], L="B")
add(NP("t3-m-19"), ["Median reading needs similar shapes.", "So C."], L="C")
add(NP("t3-m-20"), ["Same 12 people rate all three.", "Blocked: Friedman: D."], L="D")

# t4 Spearman and Kendall
add(NP("t4-m-01"), ["ρ = 1 − 6Σd²/[n(n² − 1)].", "So C.", "Trap: Σd is always 0."], L="C")
add(NP("t4-m-02"), ["Both rank columns sum to n(n + 1)/2.", "Σd = 0."], L="B")
add(NP("t4-m-03"), ["Reversed ranks: Σd² = n(n² − 1)/3.", "ρ = 1 − 2 = −1."], L="D")
add(NP("t4-m-04"), ["Midranks, then Pearson r on the ranks.", "So C."], L="C")
add(NP("t4-m-05"), ["ρ = Pearson r on ranks.", "So B."], L="B")
add(NP("t4-m-06"), ["τ = (C − D)/[n(n − 1)/2].", "Concordant and discordant pairs: D."], L="D")
check(NP("t4-m-07"), rho(5, 4) == F(4, 5))
add(NP("t4-m-07"), ["1 − 6 × 4/[5 × 24].", "= 1 − 24/120.", "= 0.80."], L="C")
add(NP("t4-m-08"), ["Max Σd² = n(n² − 1)/3.", "= 10 × 99/3 = 330."], L="B")
check(NP("t4-m-09"), abs(float(rho(10, 108)) - 0.345455) < 5e-7)
add(NP("t4-m-09"), ["1 − 6 × 108/990.", "= 1 − 648/990.", "≈ 0.345."], L="D")
check(NP("t4-m-10"), rho(5, 20) == 0)
add(NP("t4-m-10"), ["1 − 6 × 20/[5 × 24].", "= 1 − 120/120.", "= 0 (Σd² is half its maximum 40)."], L="C")
check(NP("t4-m-11"), abs(F(26 - 10, comb(9, 2)) - F(4, 9)) == 0)
add(NP("t4-m-11"), ["Pairs = C(9, 2) = 36 = 26 + 10.", "τ = (26 − 10)/36.", "= 0.444."], L="B")
M(NP("t4-m-12"), "Tool: ρ = Pearson on ranks; Σd ≡ 0; |τ| is usually below |ρ|.",
  {"B": "both rank columns sum to n(n + 1)/2", "D": "|τ| is usually smaller, e.g. 1/3 vs 0.483 at r = 0.5 under normality"})
add(NP("t4-m-13"), ["Monotone but curved, or leverage points.", "Ranks fix both: D."], L="D")
add(NP("t4-m-14"), ["Var(ρ) under H₀ = 1/(n − 1).", "So C. (A is Kendall's.)"], L="C")
add(NP("t4-m-15"), ["Smallest tail = 1/3! = 1/6 ≈ 0.167.", "Never below 5% at n = 3: B."], L="B")
check(NP("t4-m-16"), abs(float(rho(7, 20)) - 0.642857) < 5e-7)
add(NP("t4-m-16"), ["n(n² − 1) = 336.", "1 − 120/336.", "≈ 0.643."], L="D")
M(NP("t4-m-17"), "Tool: the 6 comes from Var(rank) = (n² − 1)/12; midranks shrink that variance.",
  {"B": "the shortcut assumes the ranks are exactly 1 … n", "D": "ρ_S and τ are different functions of r, so they cannot both be unbiased for r"})
add(NP("t4-m-18"), ["r ≫ ρ: a few extreme points dominate r.", "So C."], L="C")
add(NP("t4-m-19"), ["p ≈ 0.165: not significant.", "Compute, but no relationship shown: B."], L="B")
add(NP("t4-m-20"), ["τ = P(concordant) − P(discordant).", "So D."], L="D")

# t5 matching tests to design
add(NP("t5-m-01"), ["Two independent groups, ordinal.", "Mann–Whitney: A."], L="A")
add(NP("t5-m-02"), ["Same people twice.", "Paired: B."], L="B")
add(NP("t5-m-03"), ["Three independent groups.", "Kruskal–Wallis: C."], L="C")
add(NP("t5-m-04"), ["Same subjects, four treatments.", "Friedman: D."], L="D")
add(NP("t5-m-05"), ["Monotone association.", "Spearman or Kendall: A."], L="A")
add(NP("t5-m-06"), ["Order of a binary sequence.", "Runs test: B."], L="B")
add(NP("t5-m-07"), ["Drop zeros.", "12 − 3 = 9."], L="C")
check(NP("t5-m-08"), 1 + F(2 * 6 * 4, 10) == F(29, 5))
add(NP("t5-m-08"), ["1 + 2 × 6 × 4/10.", "= 1 + 4.8.", "= 5.8."], L="D")
add(NP("t5-m-09"), ["n₁n₂.", "= 35."], L="A")
add(NP("t5-m-10"), ["D = max |gap|.", "= 0.12."], L="B")
add(NP("t5-m-11"), ["Skewed differences.", "Sign test: C."], L="C")
add(NP("t5-m-12"), ["Sample vs a given continuous CDF.", "One-sample KS: D."], L="D")
M(NP("t5-m-13"), "Tool: match the test to the design: groups, pairs, blocks, sequence, CDF.",
  {"D": "KS compares CDFs; association is Spearman or Kendall"})
add(NP("t5-m-14"), ["Signed-rank location reading.", "Needs symmetric differences: B."], L="B")
add(NP("t5-m-15"), ["Omnibus.", "Some distribution differs: C."], L="C")
add(NP("t5-m-16"), ["4 × (1 + 2 + 3).", "= 24."], L="D")
M(NP("t5-m-17"), "Tool: paired → paired test; KW pools; Friedman ranks in blocks.",
  {"D": "an omnibus test does not locate the pairs"})
add(NP("t5-m-18"), ["Signed-rank needs pairs.", "Independent groups → Mann–Whitney: B."], L="B")
add(NP("t5-m-19"), ["Order of labels given the counts.", "Runs test: C."], L="C")
add(NP("t5-m-20"), ["Omnibus, and medians need equal shapes.", "So D."], L="D")

# t6 KS and runs
add(NP("t6-m-01"), ["Fₙ(x) = share of observations ≤ x.", "So A."], L="A")
add(NP("t6-m-02"), ["D = sup |Fₙ − F₀|.", "So B."], L="B")
add(NP("t6-m-03"), ["Two independent EDFs.", "So C."], L="C")
add(NP("t6-m-04"), ["Maximal block of one label.", "So D."], L="D")
add(NP("t6-m-05"), ["Few runs = long blocks.", "Clustering: A."], L="A")
add(NP("t6-m-06"), ["Randomness of order.", "So B."], L="B")
add(NP("t6-m-07"), ["4 of 5 at or below.", "= 0.8."], L="C")
F0 = [0.10, 0.35, 0.55, 0.75, 0.95]
gaps = [abs((i + 1) / 5 - f) for i, f in enumerate(F0)] + [abs(i / 5 - f) for i, f in enumerate(F0)]
check(NP("t6-m-08"), abs(max(gaps) - 0.15) < 1e-12)
add(NP("t6-m-08"), ["Check both sides of each jump.", "After: |0.2 − 0.10| … ≤ 0.10. Before: |0.2 − 0.35| = 0.15.", "D = 0.15.",
                    "Trap: checking only after the jump gives 0.10."], L="D")
add(NP("t6-m-09"), ["1 + 2n₁n₂/N.", "= 1 + 48/10 = 5.8."], L="A")
add(NP("t6-m-10"), ["6 + 4.", "= 10."], L="B")
add(NP("t6-m-11"), ["1 + 2 × 25/10.", "= 6."], L="C")
M(NP("t6-m-12"), "Tool: one-sample KS: EDF vs a fully specified continuous F₀, max gap.",
  {"D": "KS uses the maximum gap"})
add(NP("t6-m-13"), ["Estimated parameters change the null.", "Adjust (Lilliefors or simulation): A."], L="A")
check(NP("t6-m-14"), abs(2 * 6 * 4 * (48 - 10) / (100 * 9) - 2.0267) < 5e-5)
add(NP("t6-m-14"), ["Var(R) = 2n₁n₂(2n₁n₂ − N)/[N²(N − 1)].", "= 48 × 38/900.", "≈ 2.03."], L="B")
add(NP("t6-m-15"), ["Max |gap|.", "= 0.15."], L="C")
add(NP("t6-m-16"), ["Two independent samples, same distribution?", "So D."], L="D")
M(NP("t6-m-17"), "Tool: runs test conditions on the counts; few runs = clustering, many = alternation.",
  {"D": "comparing CDFs is the KS test"})
add(NP("t6-m-18"), ["Ties/discrete data break the continuous calibration.", "So B."], L="B")
add(NP("t6-m-19"), ["Many runs = frequent switching.", "Alternation: C."], L="C")
add(NP("t6-m-20"), ["KS: CDF gap. Runs: order.", "So D."], L="D")

# t7 EDF
add(NP("t7-m-01"), ["Fₙ(x) = (1/n)ΣI(Xᵢ ≤ x).", "So A."], L="A")
add(NP("t7-m-02"), ["Counts only grow with x.", "Nondecreasing: B."], L="B")
add(NP("t7-m-03"), ["m values at once.", "Jump m/n."], L="C")
add(NP("t7-m-04"), ["All n counted.", "= 1."], L="D")
add(NP("t7-m-05"), ["Mean of Bernoulli(F(x)).", "E = F(x)."], L="A")
add(NP("t7-m-06"), ["sup |Fₙ − F| → 0 a.s.", "So B."], L="B")
add(NP("t7-m-07"), ["2, 3, 3 ≤ 3.", "3/5 = 0.6."], L="C")
add(NP("t7-m-08"), ["3/10.", "= 0.3."], L="D")
check(NP("t7-m-09"), abs(0.4 * 0.6 / 10 - 0.024) < 1e-12)
add(NP("t7-m-09"), ["F(1 − F)/n.", "= 0.24/10.", "= 0.024."], L="A")
add(NP("t7-m-10"), ["⌈np⌉ = ⌈9⌉.", "= 9."], L="B")
add(NP("t7-m-11"), ["Jump = ties at x / n.", "= 2/8 = 0.25."], L="C")
M(NP("t7-m-12"), "Tool: Fₙ is a right-continuous non-decreasing step function from 0 to 1.",
  {"D": "a tie makes a bigger upward jump"})
add(NP("t7-m-13"), ["Binomial proportion.", "F(1 − F)/n: A."], L="A")
add(NP("t7-m-14"), ["First order statistic where Fₙ ≥ p.", "X_(⌈np⌉): B."], L="B")
add(NP("t7-m-15"), ["0.5 × 0.5/20.", "= 0.0125."], L="C")
add(NP("t7-m-16"), ["KS = max |Fₙ − F₀|.", "So D."], L="D")
M(NP("t7-m-17"), "Tool: Glivenko–Cantelli: iid, sup gap → 0 almost surely.",
  {"C": "it is a limit result, not exact for finite n"})
check(NP("t7-m-18"), abs(0.3 * (1 - 0.6) / 10 - 0.012) < 1e-12)
add(NP("t7-m-18"), ["Cov = F(x)[1 − F(y)]/n.", "= 0.3 × 0.4/10.", "= 0.012."], L="B")
add(NP("t7-m-19"), ["Inverse-CDF takes X_(n/2).", "Usual median averages the middle pair: C."], L="C")
add(NP("t7-m-20"), ["Uses Xᵢ ≤ x.", "Jump included at x: D."], L="D")

# t8 linear rank tests
add(NP("t8-m-01"), ["Σ a(Rᵢ) over one sample.", "So A."], L="A")
add(NP("t8-m-02"), ["Wilcoxon: a(r) = r.", "So B."], L="B")
add(NP("t8-m-03"), ["U₁ = R₁ − n₁(n₁ + 1)/2.", "So C."], L="C")
add(NP("t8-m-04"), ["min(r, N + 1 − r) peaks in the middle.", "So D."], L="D")
add(NP("t8-m-05"), ["Mood: (r − (N + 1)/2)².", "So A."], L="A")
add(NP("t8-m-06"), ["Spread → scale test.", "So B."], L="B")
add(NP("t8-m-07"), ["28 − 15.", "= 13."], L="C")
add(NP("t8-m-08"), ["Scores at 1, 2, 7, 8: 1, 2, 2, 1.", "Sum 6."], L="D")
check(NP("t8-m-09"), sum((r - 4.5) ** 2 for r in (1, 2, 7, 8)) == 37)
add(NP("t8-m-09"), ["(1 − 4.5)², (2 − 4.5)², (7 − 4.5)², (8 − 4.5)².", "12.25 + 6.25 + 6.25 + 12.25.", "= 37."], L="A")
add(NP("t8-m-10"), ["Location: increasing scores.", "So B."], L="B")
add(NP("t8-m-11"), ["min(r, N + 1 − r).", "Ansari–Bradley: C."], L="C")
M(NP("t8-m-12"), "Tool: Wilcoxon a(r) = r; AB centre-high; Mood tail-high.",
  {"D": "Mood scores are largest at the extremes"})
add(NP("t8-m-13"), ["Ranks from both ends inward.", "Scale: A."], L="A")
add(NP("t8-m-14"), ["22 − 10.", "= 12."], L="B")
add(NP("t8-m-15"), ["Ranks |x − group median|.", "So C."], L="C")
add(NP("t8-m-16"), ["(4 − 4.5)².", "= 0.25."], L="D")
M(NP("t8-m-17"), "Tool: scale tests target spread; Mood tail-high, AB centre-high.",
  {"D": "scale tests assume a common centre to read spread"})
add(NP("t8-m-18"), ["Same centre, different spread.", "Scale scores: B."], L="B")
add(NP("t8-m-19"), ["Compares distributions.", "Median reading needs similar shapes: C."], L="C")
add(NP("t8-m-20"), ["AB scores are high in the middle.", "Larger sum ⇒ more concentrated: D."], L="D")



# batch 21: official t1 to t5 (steps restate the items' own facts; nothing new is asserted)
def OF(n):
    return f"official-{n}"


repair(OF("t1-m-13"), "the match item carried the explanation written for the NSC-functions item before it",
       explanation="CPI (Rural/Urban/Combined) is compiled by the National Statistics Office; CPI-IW by the Labour Bureau; the WPI by the Office of the Economic Adviser; the Population Census by the Registrar General of India. So A-III, B-I, C-IV, D-II.")

# t1 MoSPI, NSO, NSC
add(OF("t1-m-01"), ["MoSPI formed 15 October 1999.", "Distractors: 2005 NSC resolution, 2019 CSO–NSSO merger."], L="B")
add(OF("t1-m-02"), ["NSO = CSO (national accounts) + NSSO (surveys).", "So A."], L="A")
add(OF("t1-m-03"), ["Created by Government resolution, 1 June 2005.", "Non-statutory: C."], L="C")
add(OF("t1-m-04"), ["CSO + NSSO → NSO.", "23 May 2019."], L="C")
add(OF("t1-m-05"), ["Census: Registrar General and Census Commissioner (Home Affairs).", "Not MoSPI: D."], L="D")
add(OF("t1-m-06"), ["Statistics wing (the NSO) + Programme Implementation wing.", "So D."], L="D")
M(OF("t1-m-07"), "Tool: the NSC is advisory and resolution-based; CSI is its Secretary.",
  {"A": "the 2001 Rangarajan review recommended a permanent commission", "D": "the CEO of NITI Aayog is the ex-officio member"})
add(OF("t1-m-08"), ["Part-time chair + four part-time members.", "Plus one ex-officio; CSI is Secretary, not a member.", "Four."], L="B")
add(OF("t1-m-09"), ["CPI-IW: Labour Bureau (Ministry of Labour).", "So B."], L="B")
add(OF("t1-m-10"), ["Central projects ≥ ₹150 crore.", "Trap: ₹5 crore is MPLADS."], L="C")
add(OF("t1-m-11"), ["₹5 crore per MP per year.", "So C."], L="C")
add(OF("t1-m-12"), ["The NSC advises and sets standards.", "Compiling statistics is the NSO's job: D."], L="D")
MT(OF("t1-m-13"), "Rule: anchor on the producers outside MoSPI first.",
   [("B", "the Labour Bureau compiles CPI-IW"), ("C", "the Office of the Economic Adviser compiles the WPI")])
add(OF("t1-m-14"), ["NSS 1950, CSO 1951.", "Survey machinery came first: A."], L="A")
add(OF("t1-m-15"), ["CPI moved to base 2024.", "So D. (2022-23 is GDP and IIP.)"], L="D")
M(OF("t1-m-16"), "Tool: 2019: CSO + NSSO → NSO, a wing of MoSPI; the NSC continues.",
  {"B": "the NSO sits inside MoSPI", "D": "survey design and publication now sit in one office"})
add(OF("t1-m-17"), ["Reference periods, not release dates.", "2022 − 2011 = 11."], L="C")
O(OF("t1-m-18"), "Rule: NSS 1950, CSO 1951, MoSPI 1999, NSC resolution 2005.")
add(OF("t1-m-19"), ["The NSC advises and recommends.", "It cannot compel a state: B."], L="B")
add(OF("t1-m-20"), ["GDP: base 2022-23, 27 February 2026.", "So A."], L="A")

# t2 commissions and committees
add(OF("t2-m-01"), ["Constituted 1949.", "1951 first report; 1954 final report."], L="B")
add(OF("t2-m-02"), ["Chair: P. C. Mahalanobis.", "Members Gadgil and V. K. R. V. Rao: D."], L="D")
add(OF("t2-m-03"), ["Collection of Statistics Act, 2008.", "2017 is an amendment: C."], L="C")
add(OF("t2-m-04"), ["2,250 calories a day.", "Dandekar and Rath: A."], L="A")
add(OF("t2-m-05"), ["First NSC (2006) chair: Suresh Tendulkar.", "Rangarajan recommended it: D."], L="D")
add(OF("t2-m-06"), ["Constituted 2000, reported August 2001.", "2001."], L="C")
M(OF("t2-m-07"), "Tool: all four were Rangarajan recommendations; implementation came later and partly.",
  {"A": "a statutory apex body was recommended", "D": "reform of the Collection of Statistics Act was recommended"})
add(OF("t2-m-08"), ["The NSC came by resolution, not statute.", "The statutory body was never implemented: A."], L="A")
add(OF("t2-m-09"), ["Reported 1993; adopted 1997.", "1997."], L="C")
MT(OF("t2-m-10"), "Rule: one pair that only one option gets right settles it.",
   [("B", "Lakdawala brought state-specific lines updated by CPI-IW and CPI-AL")])
add(OF("t2-m-11"), ["Tendulkar dropped the calorie anchor.", "Added private health and education spending: C."], L="C")
add(OF("t2-m-12"), ["Order dated 14 June 2024.", "2024."], L="C")
add(OF("t2-m-13"), ["14 June 2024; 17 members; NSC Chairperson; two-year tenure.", "So A."], L="A")
M(OF("t2-m-14"), "Tool: the 2017 amendment: jurisdiction, nodal officers, use of information.",
  {"A": "jurisdiction extended, with a J&K proviso", "B": "new section 3A: nodal officers"})
O(OF("t2-m-15"), "Rule: Dandekar–Rath 1971, Alagh 1979, Lakdawala 1993, Tendulkar 2009.")
add(OF("t2-m-16"), ["Members: D. R. Gadgil and V. K. R. V. Rao.", "So A."], L="A")
add(OF("t2-m-17"), ["2001: commission on the statistical system.", "2014: expert group on poverty: B."], L="B")
add(OF("t2-m-18"), ["Rangarajan 2014, for 2011-12.", "29.5% (above Tendulkar's figure)."], L="A")
add(OF("t2-m-19"), ["Remit: NSS design, questionnaires, sampling, methods, concepts.", "So C."], L="C")
add(OF("t2-m-20"), ["Statutory backing was promised.", "Parliament never enacted it: B."], L="B")

# t3 statisticians
add(OF("t3-m-01"), ["Mahalanobis's birthday.", "29 June."], L="A")
add(OF("t3-m-02"), ["ISI, Calcutta, 1931.", "Founded by Mahalanobis: B."], L="B")
add(OF("t3-m-03"), ["Condition an unbiased estimator on a sufficient statistic.", "Variance cannot rise: C."], L="C")
add(OF("t3-m-04"), ["Sankhyā, 1933.", "So D."], L="D")
add(OF("t3-m-05"), ["ICAR, FAO: agricultural and survey sampling.", "So C."], L="C")
add(OF("t3-m-06"), ["Likelihood ratio, Wald, score.", "So B."], L="B")
add(OF("t3-m-07"), ["Act of Parliament, 1959.", "1959."], L="C")
add(OF("t3-m-08"), ["Bose, Shrikhande and Parker.", "So A."], L="A")
add(OF("t3-m-09"), ["Union–intersection: S. N. Roy.", "So D."], L="D")
add(OF("t3-m-10"), ["Complete sufficient ⫫ ancillary.", "So D."], L="D")
add(OF("t3-m-11"), ["FAO Statistics Division.", "So D."], L="D")
M(OF("t3-m-12"), "Tool: Rao: CR bound, orthogonal arrays, Rao distance; Bose–Mesner is Bose's.",
  {"C": "the Bose–Mesner algebra is R. C. Bose with D. M. Mesner", "D": "the Rao distance is C. R. Rao's"})
add(OF("t3-m-13"), ["Published 1954.", "So C."], L="C")
MT(OF("t3-m-14"), "Rule: fix the two anchors first.",
   [("A", "Bose gave PBIBDs"), ("B", "Roy gave the largest root test")])
add(OF("t3-m-15"), ["International Prize in Statistics: 2023.", "2002 was the National Medal of Science."], L="C")
add(OF("t3-m-16"), ["Uses Σ⁻¹.", "Accounts for covariance: D."], L="D")
add(OF("t3-m-17"), ["1945: CR bound, Rao–Blackwell, information geometry.", "So B."], L="B")
add(OF("t3-m-18"), ["Cramér and Blackwell worked independently.", "Co-discovery, not collaboration: A."], L="A")
M(OF("t3-m-19"), "Tool: Mahalanobis: National Income Committee, NSS, two-sector model.",
  {"C": "his two-sector model underlay the Second Plan", "D": "he did not head the CSO"})
add(OF("t3-m-20"), ["Intakes adapt within a person.", "A fixed norm misclassifies: B."], L="B")

# t4 surveys and indices
add(OF("t4-m-01"), ["New CPI: base 2024 (a calendar year).", "So A."], L="A")
add(OF("t4-m-02"), ["Basket and weights from HCES 2023-24.", "So B."], L="B")
add(OF("t4-m-03"), ["WPI: goods only.", "So B."], L="B")
add(OF("t4-m-04"), ["WPI: Office of the Economic Adviser, DPIIT.", "So D."], L="D")
add(OF("t4-m-05"), ["PLFS launched 2017.", "So C."], L="C")
add(OF("t4-m-06"), ["CWS: preceding 7 days.", "So A."], L="A")
add(OF("t4-m-07"), ["IIP base 2022-23.", "So B."], L="B")
add(OF("t4-m-08"), ["From January 2025: monthly CWS estimates.", "So C."], L="C")
add(OF("t4-m-09"), ["ASI frame: registered factories and the listed groups.", "So D."], L="D")
M(OF("t4-m-10"), "Tool: CPI 2024: COICOP 2018, rural rent, e-collection, modified Laspeyres.",
  {"A": "COICOP 2018: twelve divisions", "D": "it remains a modified Laspeyres index"})
add(OF("t4-m-11"), ["2017-18 results withheld.", "Last published: 2011-12."], L="A")
MT(OF("t4-m-12"), "Rule: fix the producing body first.",
   [("A", "CPI: base 2024, NSO"), ("B", "WPI: base 2022-23, OEA")])
add(OF("t4-m-13"), ["FSUs ≈ 22,692.", "Trap: 2,72,304 is households."], L="C")
add(OF("t4-m-14"), ["NFHS nodal agency: IIPS Mumbai.", "So D."], L="D")
add(OF("t4-m-15"), ["New sector: water supply, sewerage and waste.", "Gas is a component inside Electricity: A."], L="A")
M(OF("t4-m-16"), "Tool: WPI 2022-23, 957 items; Output PPI alongside; both continue.",
  {"C": "Output PPI was launched alongside the revised WPI", "D": "the WPI continues to be published"})
check(OF("t4-m-17"), abs(180.0 * 0.5267 - 94.81) < 5e-3 and abs(180.0 / 0.5267 - 341.75) < 5e-3)
add(OF("t4-m-17"), ["Linking factor converts old → new by multiplying.", "180.0 × 0.5267.", "≈ 94.81.", "Trap: dividing gives 341.75."], L="C")
add(OF("t4-m-18"), ["Gap = (urban − rural)/rural.", "83.9% → 69.7%: rural grew faster: C."], L="C")
add(OF("t4-m-19"), ["WPI continues alongside Output PPI.", "So B."], L="B")
add(OF("t4-m-20"), ["Weight = budget share.", "Smaller share: D."], L="D")

# t5 census and vital statistics
add(OF("t5-m-01"), ["First synchronous census: 1881.", "1872 was the first, not synchronous."], L="B")
add(OF("t5-m-02"), ["Registrar General of India, Home Affairs.", "So C."], L="C")
add(OF("t5-m-03"), ["IMR per 1,000 live births.", "So D."], L="D")
add(OF("t5-m-04"), ["RBD Act, 1969.", "So A."], L="A")
add(OF("t5-m-05"), ["Two independent records, matched.", "Dual record system: A."], L="A")
add(OF("t5-m-06"), ["Report within 21 days.", "30 days is the appeal window."], L="C")
add(OF("t5-m-07"), ["Poll-bound areas: self-enumeration 16-30 November 2026.", "So B."], L="B")
add(OF("t5-m-08"), ["Four areas have a separate schedule.", "So B."], L="B")
M(OF("t5-m-09"), "Tool: 2023: national database; 2026: delayed-registration magistrate change.",
  {"B": "the magistrate change came in 2026, not 2023"})
add(OF("t5-m-10"), ["Pilot 1964-65; full scale 1969-70.", "So A."], L="A")
check(OF("t5-m-11"), F(5 * 340, 1000) == F(17, 10))
add(OF("t5-m-11"), ["TFR = 5 × ΣASFR per woman.", "5 × 340/1000.", "= 1.70."], L="B")
MT(OF("t5-m-12"), "Rule: anchor on the census and the NRR.",
   [("A", "the census is the decennial complete count"), ("B", "CRS is continuous legal registration")])
add(OF("t5-m-13"), ["India: females per 1,000 males.", "So D."], L="D")
check(OF("t5-m-14"), abs(18.3 - 6.4 - 11.9) < 1e-9)
add(OF("t5-m-14"), ["CBR − CDR.", "18.3 − 6.4.", "= 11.9 per 1,000."], L="A")
add(OF("t5-m-15"), ["2024 birth registration: 99.1%.", "99.4% is deaths."], L="C")
M(OF("t5-m-16"), "Tool: SRS: ORGI, no statute of its own, dual record, precision targets.",
  {"A": "the Office of the Registrar General runs the SRS", "D": "the 2020 report sets an IMR RSE target of at most 15%"})
grr = F(2) * F(900, 1900)
check(OF("t5-m-17"), abs(float(grr * F(9, 10)) - 0.853) < 5e-4)
add(OF("t5-m-17"), ["Female share of births = 900/1900 = 0.4737.", "GRR = 2.00 × 0.4737 = 0.947.", "NRR ≈ 0.947 × 0.90 ≈ 0.85."], L="C")
add(OF("t5-m-18"), ["Young age structure keeps births above deaths.", "Momentum: B."], L="B")
add(OF("t5-m-19"), ["Registered births: CRS.", "Population: projected from the census, the weaker part: B."], L="B")
add(OF("t5-m-20"), ["Serious signal, still uncertain.", "So D."], L="D")


# @@BATCHES@@

# ---------- generic closing sentences ----------
# 99 design, sampling and stochastic explanations ended in one or two sentences shared word for word across their topic
# ("The calculation follows the stated sampling formula; …"). They say nothing about the question, and every one of
# these items now has its own worked steps, so the shared sentences go and the item's own reasoning stays. Idempotent:
# once written, nothing matches.
BOILER = [
    "This is a direct application of the design definition and its degrees-of-freedom identity.",
    "First distinguish a marginal main effect from a simple effect at one level of the other factor.",
    "Then use the relevant cell means and check interaction as a difference of simple effects.",
    "Count treatment placements by blocks and by treatments, or pair occurrences by treatment pairs.",
    "The same set of placements must satisfy the relevant BIBD identity.",
    "Identify the experimental unit and the source of nuisance variation before choosing a design.",
    "Replication, randomisation and local control address different parts of experimental validity.",
    "Follow the randomisation hierarchy: identify the whole-plot assignment and its error stratum before testing.",
    "Confounding and PBIBD are separate block-design structures.",
    "Use the estimator for the stated layout and calculate every marginal total without the missing observation.",
    "Then apply the one-degree-of-freedom adjustment.",
    "Separate estimability from equal pair concurrence.",
    "Use graph paths or rank for connectedness, and zero centred cross-products for orthogonality.",
    "The calculation follows the stated sampling formula; identify the relevant population and sample quantities before interpreting the result.",
    "This follows by applying the offspring PGF definition and the stated generation rule.",
]
TRIM = {}
for path in sorted(DOCS):
    for q in DOCS[path]["items"]:
        e = q.get("explanation", "")
        r = e
        for b in BOILER:
            r = r.replace(b, "")
        r = re.sub(r"\s{2,}", " ", r).strip()
        if r != e.strip():
            check(q["id"] + " keeps its own reasoning after the shared sentences go", len(r) >= 5 and q["id"] in W and W[q["id"]]["work"])
            check(q["id"] + " no shared sentence is left", not any(b[:30] in r for b in BOILER))
            TRIM[q["id"]] = e
            q["explanation"] = r
check("every shared closing sentence is gone from the mastery sets, or none was left to remove", len(TRIM) in (0, 99))


# ---------- items without their topic ----------
# Every mastery item names its lesson in "topic" (= the set's topicId), which is what links a missed question back to
# the lesson. The 20 sampling-t1 items were written without it. Idempotent: once written, none is missing.
TOPICFIX = []
for path in sorted(DOCS):
    for q in DOCS[path]["items"]:
        if not q.get("topic"):
            TOPICFIX.append(q["id"])
            q["topic"] = DOCS[path]["topicId"]
        check(q["id"] + " names its set's lesson", q["topic"] == DOCS[path]["topicId"])
check("items given their topic: the 20 sampling-t1 items, or none once written",
      TOPICFIX in ([], [f"sampling-t1-m{k:02d}" for k in range(1, 21)]))

# ======================================================================================================
from collections import Counter

print(f"all {ok} checks passed ({len(W)} questions)")
for i, (a, b, why) in FIX.items():
    print(f"  key fixed: {i} {a} -> {b} ({why})")
for i, why in REPAIR.items():
    print(f"  repaired: {i} ({why})")
if TOPICFIX:
    print(f"  topic added: {len(TOPICFIX)} items")
if TRIM:
    print(f"  generic closing sentences removed: {len(TRIM)} explanations")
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
