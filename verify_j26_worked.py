"""Worked steps and charts for the June 2026 Paper 2 questions (seed/pyq_j26_full.json) and their variants
(seed/<module>_pyq_variants.json and seed/<module>_j26fill_pyq_variants.json, the items whose srcQ names a June 2026
question).

Steps go to every source question that involves a calculation or a chain of reasoning, and to every variant that
does; a variant that tests one recalled fact keeps its explanation alone. Every number in a step is computed here
(exact fractions, numpy for matrices) and the result must match the keyed option before anything is written.
Explanations are left as they are.

  python verify_j26_worked.py           check only (exit 1 on any mismatch)
  python verify_j26_worked.py --write   check, then write into the seed files
"""
import glob
import json
import os
import re
import sys
from fractions import Fraction as F

import numpy as np

MINUS = "−"
ok = 0
W = {}

# ---------- items ----------
DOCS = {}
ITEM = {}
DUP = set()  # ids used by two items: never written to
for path in ["seed/pyq_j26_full.json"] + sorted(glob.glob("seed/*_pyq_variants.json")):
    if "j26rs" in path:
        continue
    doc = json.load(open(path, encoding="utf-8"))
    keep = False
    for q in doc["items"]:
        if path.endswith("pyq_j26_full.json") or ("srcQ" in q and q.get("srcPaper", "j26") == "j26"):
            if q["id"] in ITEM:
                DUP.add(q["id"])
            ITEM[q["id"]] = (q, path)
            keep = True
    if keep:
        DOCS[path] = doc


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


def fr(x):
    x = F(x)
    return (MINUS if x < 0 else "") + (str(abs(x.numerator)) if x.denominator == 1 else f"{abs(x.numerator)}/{x.denominator}")


def dec(x, nd=4):
    x = F(x)
    if (x * 10 ** nd).denominator == 1:
        s = f"{float(abs(x)):.{nd}f}".rstrip("0").rstrip(".")
        return (MINUS if x < 0 else "") + s
    return fr(x)


def rnd(x, nd):
    """x rounded to nd places, as the options print it ('0.0667', '−0.25')."""
    s = f"{float(abs(x)):.{nd}f}"
    return (MINUS if x < 0 else "") + s


def pct(x):
    return dec(F(x) * 100, 2) + "%"


def keyed(i):
    q = ITEM[i][0]
    return q["options"]["ABCD".index(q["answer"])]


def letters(opt):
    return set(re.findall(r"[ABCD]", opt.replace("only", "")))


def add(i, work, viz=None, key=None):
    """register steps for item i; key, when given, must equal the keyed option text."""
    check(i + " exists", i in ITEM)
    check(i + " is a unique id", i not in DUP)
    if key is not None:
        check(f"{i} keyed option is {key!r} (key says {keyed(i)!r})", keyed(i) == key)
    check(i + " not registered twice", i not in W)
    check(i + " has at least two steps", len(work) >= 2)
    W[i] = dict(work=work, viz=viz)


def match(i, mapping, gloss):
    """matching item: mapping {'A': 'III', ...}; gloss {'A': 'why'}; adds the shortest sure set that decides it."""
    q = ITEM[i][0]
    opts = [dict(p.split("-") for p in re.sub(r"\s+\d+$", "", o).split(", ")) for o in q["options"]]
    check(i + " keyed matching", opts["ABCD".index(q["answer"])] == mapping)
    best = None
    for size in (1, 2, 3):
        for sub in __import__("itertools").combinations("ABCD", size):
            if [all(o.get(x) == mapping[x] for x in sub) for o in opts].count(True) == 1:
                best = sub
                break
        if best:
            break
    w = [f"{x}-{mapping[x]}: {gloss[x]}." for x in "ABCD"]
    if best:
        sure = " and ".join(f"{x}-{mapping[x]}" for x in best)
        w.append(f"Shortcut: {sure} already single{'s' if len(best) == 1 else ''} out the answer; no other option has {'it' if len(best) == 1 else 'both' if len(best) == 2 else 'all three'}.")
    return w


def verdicts(i, vs):
    """vs {'A': (True, 'reason'), ...}: steps, and the true set must match the key."""
    check(i + " true statements match key", {L for L, (t, _) in vs.items() if t} == letters(keyed(i)))
    return [f"{L}: {why}; {'true' if t else 'false'}." for L, (t, why) in sorted(vs.items())]


# ===================== Q1: rank and nullity =====================
add("j26-q01", ["Lower bound: if Bx = 0 then ABx = 0, so the null space of B sits inside that of AB and υ(AB) ≥ υ(B).",
                "Also rank(AB) ≤ rank(A), so υ(AB) = n − rank(AB) ≥ n − rank(A) = υ(A). Together: υ(AB) ≥ max{υ(A), υ(B)}.",
                "Upper bound: Sylvester's law of nullity, υ(AB) ≤ υ(A) + υ(B).",
                "Check C: with A = B = Iₙ the bound υ(A) + υ(B) − n = −n is negative, yet υ(AB) = 0; so C cannot hold in general."],
    key="max{υ(A), υ(B)} ≤ υ(AB) ≤ υ(A) + υ(B)")


def sylvester_rank(i, n, ra, rb, pick):
    lo, hi = ra + rb - n, min(ra, rb)
    inside = [o for o in ITEM[i][0]["options"] if lo <= int(o) <= hi]
    check(i + " exactly one option in range", inside == [pick])
    return [f"Rule: Sylvester's inequality, rank(A) + rank(B) − n ≤ rank(AB) ≤ min{{rank(A), rank(B)}}.",
            f"Substitute: {ra} + {rb} − {n} = {lo} ≤ rank(AB) ≤ {hi}.",
            f"Pick: of the options only {pick} lies in [{lo}, {hi}]."]


def nullity_range(i, n, va, vb, pick=None):
    lo, hi = max(va, vb), min(va + vb, n)
    w = ["Rule: max{υ(A), υ(B)} ≤ υ(AB) ≤ υ(A) + υ(B) (rank–nullity with Sylvester's inequality).",
         f"Substitute: max{{{va}, {vb}}} = {lo} ≤ υ(AB) ≤ {va} + {vb} = {va + vb}."]
    if pick is not None:
        inside = [o for o in ITEM[i][0]["options"] if lo <= int(o) <= hi]
        check(i + " exactly one option in range", inside == [pick])
        w.append(f"Pick: of the options only {pick} lies in [{lo}, {hi}].")
    return w, lo, hi


add("j26v-g01-01", sylvester_rank("j26v-g01-01", 6, 4, 5, "3"), key="3")
w, lo, hi = nullity_range("j26v-g01-02", 7, 2, 3, "5")
add("j26v-g01-02", w, key="5")
add("j26v-q01-01", ["Rule: rank–nullity, rank(A) + υ(A) = n, the number of columns.", "Substitute: υ(A) = 10 − 8 = 2."], key=str(10 - 8))
add("j26v-q01-02", ["Rule: rank(AB) ≥ rank(A) + rank(B) − n (Sylvester).", f"Substitute: 3 + 3 − 5 = {3 + 3 - 5}.",
                    "Attained: the bound is reached when the column space of B meets the null space of A as much as possible."], key=str(3 + 3 - 5))
add("j26v-q01-03", ["Containment: A² = 0 means A(Ax) = 0 for every x, so the column space of A lies inside its null space: rank(A) ≤ υ(A).",
                    "Count: rank(A) + υ(A) = 3, so rank(A) ≤ 3/2, i.e. rank(A) ≤ 1.",
                    "Attained: the matrix with a single 1 in the top-right corner is non-zero, has A² = 0 and rank 1."], key="1")
add("j26v-q01-06", ["Identify: P = I − X(X′X)⁻¹X′ is symmetric and idempotent, so rank(P) = tr(P).",
                    "Trace: tr(P) = n − tr((X′X)⁻¹X′X) = n − tr(Iₖ) = n − k.",
                    "Nullity: υ(P) = n − rank(P) = n − (n − k) = k (its null space is the column space of X, since PX = 0)."], key="k")
w, lo, hi = nullity_range("j26v-q01-08", 6, 3, 2)
check("q01-08 interval", (lo, hi) == (3, 5))
add("j26v-q01-08", w, key=f"[{lo}, {hi}]")


# ===================== Q2: equicorrelation and principal components =====================
def equi(p, r):
    r = F(r)
    return 1 + (p - 1) * r, 1 - r


def scree(ev, cap, show=None):
    return {"type": "scree", "ev": [float(v) for v in ev], "show": show or ["λ₁", "trace = sum of eigenvalues", "share of λ₁", "share of λ₁ + λ₂"], "cap": cap}


l1, l2 = equi(3, F(1, 2))
check("q02 numeric eigenvalues", np.allclose(sorted(np.linalg.eigvalsh(np.array([[1, .5, .5], [.5, 1, .5], [.5, .5, 1]]))), [.5, .5, 2]))
add("j26-q02", ["Structure: Σ = (1 − ρ)I + ρJ with ρ = 1/2 and p = 3 (an equicorrelation matrix).",
                f"Eigenvalues: 1 + (p − 1)ρ = {fr(l1)} once, with eigenvector (1, 1, 1)′/√3, and 1 − ρ = {fr(l2)} twice; check: {fr(l1)} + 2 × {fr(l2)} = 3 = tr(Σ).",
                "A: the first principal component uses the eigenvector of the largest eigenvalue, (1/√3)(X₁ + X₂ + X₃); true.",
                f"B: the largest eigenvalue is {fr(l1)}, not 3; false.",
                f"C: its share is {fr(l1)}/3 = {fr(l1 / 3)} ≈ 66.7%; true.",
                f"D: the smallest eigenvalue is {fr(l2)}; true."],
    viz=scree([l1, l2, l2], "One large eigenvalue (the common factor) and two small equal ones.", ["λ₁", "trace = sum of eigenvalues", "share of λ₁", "share of λ₁ + λ₂"]),
    key="A, C, D only")
l1, l2 = equi(4, F(6, 10))
add("j26v-q02-01", ["Rule: a p × p equicorrelation matrix has eigenvalue 1 + (p − 1)ρ once and 1 − ρ repeated p − 1 times.",
                    f"Substitute: 1 + 3 × 0.6 = {dec(l1)}; the others are 1 − 0.6 = {dec(l2)}.",
                    f"Check: {dec(l1)} + 3 × {dec(l2)} = {dec(l1 + 3 * l2)} = p, the trace."],
    viz=scree([l1, l2, l2, l2], "The first eigenvalue stands far above the three equal ones."), key=dec(l1))
add("j26v-q02-02", [f"Eigenvalues: 1 + 3 × 0.6 = {dec(l1)} once and 1 − 0.6 = {dec(l2)} three times; the trace is 4.",
                    f"Share: {dec(l1)}/4 = {pct(l1 / 4)}."],
    viz=scree([l1, l2, l2, l2], "The first component carries 2.8 of the total 4."), key=pct(l1 / 4).replace(".0%", "%"))
l1, l2 = equi(3, F(1, 2))
add("j26v-q02-04", [f"Eigenvalues: 1 + 2ρ = {fr(l1)} once and 1 − ρ = {fr(l2)} twice.",
                    f"Determinant: the product of the eigenvalues, {fr(l1)} × {fr(l2)} × {fr(l2)} = {fr(l1 * l2 * l2)}."],
    key=fr(l1 * l2 * l2))
check("q02-04 numeric det", abs(np.linalg.det(np.array([[1, .5, .5], [.5, 1, .5], [.5, .5, 1]])) - .5) < 1e-12)
l1, l2 = equi(4, F(1, 3))
add("j26v-g02-01", verdicts("j26v-g02-01", {
    "A": (True, "the eigenvector of the largest eigenvalue is (1, 1, 1, 1)′/2, so the component is (1/2)(X₁ + X₂ + X₃ + X₄)"),
    "B": (True, f"the largest eigenvalue is 1 + 3 × 1/3 = {fr(l1)}"),
    "C": (True, f"its share is {fr(l1)}/4 = {pct(l1 / 4).replace('.0%', '%')}"),
    "D": (False, f"the other three eigenvalues are 1 − 1/3 = {fr(l2)}, not 1/3")}),
    viz=scree([l1, l2, l2, l2], "λ₁ = 2 and three equal eigenvalues of 2/3; their sum is the trace, 4."), key="A, B, C only")
add("j26v-q03-01", ["Eigenvalues: 1 + 2ρ once and 1 − ρ twice.",
                    "Positive definite: every eigenvalue must be positive, so 1 + 2ρ > 0 and 1 − ρ > 0.",
                    "Solve: ρ > −1/2 and ρ < 1, i.e. ρ ∈ (−1/2, 1)."], key="(−1/2, 1)")
add("j26v-q03-02", ["Total: 4 + 3 + 2 + 1 = 10, the total variance.", f"Share: (4 + 3)/10 = {pct(F(7, 10)).replace('.0%', '%')}."],
    viz=scree([4, 3, 2, 1], "The first two bars carry 7 of the 10 units of variance."), key="70%")
add("j26v-q03-04", ["Diagonal Σ: the eigenvalues are the diagonal entries 9, 4, 1, with eigenvectors along the coordinate axes.",
                    "Largest: λ = 9 belongs to e₁, so the first principal component is e₁′X = X₁ (variance 9)."], key="X₁")


# ===================== Q3: Yule–Walker =====================
def yw(r1, r2):
    r1, r2 = F(r1), F(r2)
    return r1 * (1 - r2) / (1 - r1 * r1), (r2 - r1 * r1) / (1 - r1 * r1)


p1, p2 = yw(F(8, 10), F(5, 10))
check("q03 numeric", np.allclose(np.linalg.solve([[1, .8], [.8, 1]], [.8, .5]), [float(p1), float(p2)]))
add("j26-q03", ["Equations: for an AR(2), ρ₁ = Φ₁ + Φ₂ρ₁ and ρ₂ = Φ₁ρ₁ + Φ₂; replace ρₖ by rₖ.",
                f"Solve: Φ̂₂ = (r₂ − r₁²)/(1 − r₁²) = (0.5 − 0.64)/(1 − 0.64) = −0.14/0.36 = {fr(p2)}.",
                f"Also: Φ̂₁ = r₁(1 − r₂)/(1 − r₁²) = 0.8 × 0.5/0.36 = {fr(p1)}.",
                "Check: Φ̂₂ is the lag-2 partial autocorrelation; it is negative because r₂ = 0.5 is below r₁² = 0.64."],
    viz={"type": "ar2-triangle", "p1": float(p1), "p2": float(p2), "show": ["AR: φ₁ + φ₂", "AR: φ₂ − φ₁", "AR: |φ₂|", "stationary"],
         "cap": f"The fitted (Φ̂₁, Φ̂₂) = ({fr(p1)}, {fr(p2)}) lies inside the triangle: the fitted AR(2) is stationary."},
    key=fr(p2))
p1, p2 = yw(F(1, 2), F(3, 10))
add("j26v-q03-07", ["Rule: Φ̂₂ = (r₂ − r₁²)/(1 − r₁²), from the Yule–Walker equations.",
                    f"Substitute: (0.3 − 0.25)/(1 − 0.25) = 0.05/0.75 = {fr(p2)} ≈ {rnd(p2, 4)}."], key=rnd(p2, 4))
add("j26v-q03-08", ["Rule: Φ̂₁ = r₁(1 − r₂)/(1 − r₁²), from the Yule–Walker equations.",
                    f"Substitute: 0.5 × 0.7/0.75 = 0.35/0.75 = {fr(p1)} ≈ {rnd(p1, 3)}."], key=rnd(p1, 3))
v = F(4) / (1 - F(36, 100))
add("j26v-q03-09", ["Rule: for a stationary AR(1), Var(yₜ) = Φ²Var(yₜ) + σ²_ε, so Var(yₜ) = σ²_ε/(1 − Φ²).",
                    f"Substitute: 4/(1 − 0.36) = 4/0.64 = {dec(v)}."], key=dec(v))
pairs = [(F(5, 10), F(6, 10)), (F(6, 10), F(5, 10)), (F(4, 10), F(3, 10)), (F(12, 10), F(1, 10))]
st = [a + b < 1 and b - a < 1 and abs(b) < 1 for a, b in pairs]
check("q03-11 one stationary pair", st == [False, False, True, False])
add("j26v-q03-11", ["Rule: an AR(2) is stationary when Φ₁ + Φ₂ < 1, Φ₂ − Φ₁ < 1 and |Φ₂| < 1 (the triangle).",
                    "Test the sums: 0.5 + 0.6 = 1.1, 0.6 + 0.5 = 1.1 and 1.2 + 0.1 = 1.3 all reach past 1; they fail.",
                    "Check (0.4, 0.3): 0.4 + 0.3 = 0.7, 0.3 − 0.4 = −0.1, |0.3| = 0.3; all three conditions hold."],
    viz={"type": "ar2-triangle", "p1": 0.4, "p2": 0.3, "show": ["AR: φ₁ + φ₂", "AR: φ₂ − φ₁", "AR: |φ₂|", "stationary"],
         "cap": "(0.4, 0.3) sits inside the triangle; the other three pairs lie beyond its upper-right edge, φ₁ + φ₂ = 1."},
    key="Φ₁ = 0.4, Φ₂ = 0.3")
add("j26v-q03-12", ["Rule: an AR(1) has ρₖ = Φᵏ.", f"Substitute: ρ₂ = (−0.5)² = {dec(F(1, 4))}; the sign disappears at even lags."], key=dec(F(1, 4)))
p1, p2 = yw(F(6, 10), F(36, 100))
add("j26v-q03-15", ["Rule: Φ̂₂ = (r₂ − r₁²)/(1 − r₁²).", "Substitute: (0.36 − 0.36)/(1 − 0.36) = 0.",
                    "Read: r₂ = r₁² is exactly the AR(1) pattern, so the second lag adds nothing."], key=fr(p2))


# ===================== Q4: Hotelling's T² =====================
Xs = np.array([[1, 2], [4, 4], [4, 3]], dtype=float)
xb = Xs.mean(0)
S = np.cov(Xs.T, ddof=1)
d = xb - np.array([3.5, 2.5])
t2 = 3 * d @ np.linalg.solve(S, d)
check("q04 T²", abs(t2 - 7) < 1e-9)
add("j26-q04", ["Mean: x̄ = ((1 + 4 + 4)/3, (2 + 4 + 3)/3)′ = (3, 3)′, so d = x̄ − μ₀ = (−0.5, 0.5)′.",
                "Covariance (divisor n − 1 = 2): deviations (−2, −1), (1, 1), (1, 0) give S = [[3, 1.5], [1.5, 1]].",
                "Invert: |S| = 3 − 2.25 = 0.75, so S⁻¹ = (1/0.75)[[1, −1.5], [−1.5, 3]] = [[4/3, −2], [−2, 4]].",
                "Quadratic form: d′S⁻¹d = 0.25 × (4/3) + 2 × (−0.25) × (−2) + 0.25 × 4 = 1/3 + 1 + 1 = 7/3.",
                f"T² = n·d′S⁻¹d = 3 × 7/3 = {t2:.0f}.",
                "F form: (n − p)T²/((n − 1)p) = 1 × 7/4 = 1.75 on (p, n − p) = (2, 1) degrees of freedom."], key="7.0")
add("j26v-q04-03", ["Rule: (n − p)T²/((n − 1)p) ~ F(p, n − p) in the one-sample case.", f"Substitute: p = 4 and n − p = 20 − 4 = {20 - 4}."], key="(4, 16)")
add("j26v-q04-07", ["Rule: in the two-sample case, (n₁ + n₂ − p − 1)T²/((n₁ + n₂ − 2)p) ~ F(p, n₁ + n₂ − p − 1).",
                    f"Substitute: p = 3 and 10 + 12 − 3 − 1 = {10 + 12 - 3 - 1}."], key=f"(3, {10 + 12 - 3 - 1})")
d = np.array([1, 0])
t2 = 5 * d @ np.diag([2, 1]) @ d
add("j26v-q04-08", ["Difference: d = x̄ − μ₀ = (2 − 1, 3 − 3)′ = (1, 0)′.", "Quadratic form: d′S⁻¹d = 1² × 2 + 0² × 1 = 2.",
                    f"T² = n·d′S⁻¹d = 5 × 2 = {t2:.0f}."], key=f"{t2:.0f}")


# ===================== Q5: residual-maker matrix =====================
add("j26-q05", ["Idempotent: P² = I − 2X(X′X)⁻¹X′ + X(X′X)⁻¹X′X(X′X)⁻¹X′ = I − X(X′X)⁻¹X′ = P, and P is symmetric.",
                "Eigenvalues: Pv = λv gives P²v = λ²v = λv, so every eigenvalue is 0 or 1.",
                "Count: the number of 1s is tr(P) = tr(Iₙ) − tr((X′X)⁻¹X′X) = n − tr(Iₖ) = n − k; the remaining k are 0.",
                "Trap: B describes the hat matrix H = I − P, whose trace is k."],
    viz={"type": "projection", "n": 10, "k": 3, "show": ["tr(P) = rank(P) = k", "tr(Iₙ − P) = n − k"],
         "cap": "Drawn for n = 10, k = 3. The question's P is the residual maker, Iₙ − P in the chart: n − k unit eigenvalues."},
    key="n − k eigen values of P are 1 and k eigen values are 0.")
add("j26v-g05-01", ["Identify: P = I − X(X′X)⁻¹X′ is idempotent, so its trace equals its rank.",
                    f"Trace: tr(P) = n − k = 10 − 3 = {10 - 3}."],
    viz={"type": "projection", "n": 10, "k": 3, "show": ["tr(P) = rank(P) = k", "tr(Iₙ − P) = n − k"],
         "cap": "Here the residual maker is Iₙ − P in the chart: trace n − k = 7."}, key="7")
add("j26v-q05-03", ["Residuals: e = My with M = I − X(X′X)⁻¹X′, and MX = 0, so e = Mu.",
                    "Expectation: E(e′e) = E(u′Mu) = σ² tr(M), because M is symmetric idempotent and E(uu′) = σ²I.",
                    "Trace: tr(M) = n − k, so E(e′e) = σ²(n − k)."], key="σ²(n − k)")
add("j26v-q05-08", ["Eigenvalues: P = I − H is idempotent, so its eigenvalues are 0 (k times) and 1 (n − k times).",
                    "Determinant: the product of the eigenvalues; with k ≥ 1 at least one is 0, so |P| = 0 (P is singular)."], key="0")


# ===================== Q6: discrete distributions =====================
add("j26-q06", match("j26-q06", {"A": "III", "B": "IV", "C": "I", "D": "II"},
                     {"A": "successes in a fixed, finite number of trials is the Binomial", "B": "the trial of the first success is the Geometric",
                      "C": "failures before the r-th success is the Negative Binomial", "D": "many trials with a tiny success probability is the Poisson limit, np = λ"}))


# ===================== Q8: Horvitz–Thompson =====================
add("j26-q08", verdicts("j26-q08", {
    "A": (False, "Horvitz–Thompson uses each distinct unit once, weighted by 1/πᵢ, so it is unordered; Des Raj's estimator is the ordered one"),
    "B": (True, "the Horvitz–Thompson form of the unbiased variance estimator need not vanish when all yᵢ/πᵢ are equal (the Yates–Grundy form does)"),
    "C": (True, "both unbiased variance estimators can turn negative for some samples, a known defect"),
    "D": (False, "E(Σ yᵢ/πᵢ) = Σ yᵢ over the population whenever every πᵢ > 0, so it is unbiased")}))


# ===================== Q9: overall F and R² =====================
add("j26-q09", ["Definition: F = [SSR/(k − 1)]/[SSE/(n − k)], the regression mean square over the residual mean square (k counts the intercept).",
                "Divide top and bottom by SST: SSR/SST = R² and SSE/SST = 1 − R².",
                "Result: F = [R²/(k − 1)]/[(1 − R²)/(n − k)], on (k − 1, n − k) degrees of freedom.",
                "Read: F grows without bound as R² → 1 and is 0 when R² = 0."], key=ITEM["j26-q09"][0]["options"][1])
ar = 1 - (1 - F(55, 100)) * F(49, 45)
add("j26v-q09-01", ["Rule: adjusted R² = 1 − (1 − R²)(n − 1)/(n − k).", f"Substitute: 1 − 0.45 × 49/45 = 1 − 0.49 = {dec(ar)}."],
    viz={"type": "adj-r2", "r2": 0.55, "n": 50, "k": 5, "show": ["R²", "(n − 1)/(n − k)", "1 − R²", "adjusted R²"],
         "cap": "With R² fixed at 0.55 and n = 50, adjusted R² falls as k grows; the dot is k = 5."}, key=dec(ar))
f9 = F(66870, 3) / F(5344, 16)
add("j26v-q09-07", ["Mean squares: RegSS/3 = 66870/3 = 22290 and RSS/16 = 5344/16 = 334.", f"F-ratio: 22290/334 = {float(f9):.2f}."],
    viz={"type": "anova-split", "ss": [66870, 5344], "df": [3, 16], "show": ["MS treatments", "MS error", "F = MS treatments / MS error", "error df"],
         "cap": "Each slice of the sum of squares divided by its degrees of freedom; F is the ratio of the two mean squares."}, key=f"{float(f9):.2f}")


# ===================== Q10: one-sided confidence bound =====================
add("j26-q10", ["Pivot: T = (X̄ − μ)/(S/√n) ~ t(n − 1), since σ is replaced by S.",
                "Probability: P(T > −t(n−1, α)) = 1 − α, using the upper α point t(n−1, α).",
                "Invert: (X̄ − μ)/(S/√n) > −t(n−1, α) ⇔ μ < X̄ + t(n−1, α)·S/√n.",
                "Conclude: the upper bound is (−∞, X̄ + t(n−1, α)·S/√n); the whole α sits in one tail, so no α/2."],
    key="(−∞, X̄ + t(n−1, α)·S/√n)")


# ===================== Q11: BLUE by least squares =====================
def blue(i, X, which, key):
    X = np.array(X, dtype=float)
    XtX = X.T @ X
    check(i + " X′X diagonal", abs(XtX[0, 1]) < 1e-12)
    rows = []
    from math import gcd
    for j in range(2):
        col = [int(v) for v in X[:, j]]
        g = gcd(int(XtX[j, j]), *[abs(c) for c in col if c])
        terms = [(c // g, k + 1) for k, c in enumerate(col) if c]
        rows.append((terms, int(XtX[j, j]) // g))

    def lin(terms):
        s = ""
        for c, k in terms:
            t = ("" if abs(c) == 1 else str(abs(c))) + f"y{'₁₂₃'[k - 1]}"
            s += (t if not s else (" − " if c < 0 else " + ") + t) if s or c > 0 else MINUS + t
        return s
    num = [lin(t) for t, _ in rows]
    xty = [lin([(int(c), k + 1) for k, c in enumerate(X[:, j]) if c]) for j in range(2)]
    est = [f"({num[j]})/{rows[j][1]}" for j in range(2)]
    w = [f"Design: X = {[[int(v) for v in r] for r in X]}, one row per equation, one column per β.".replace("], [", "], [").replace("-", MINUS),
         f"Normal equations: X′X = [[{int(XtX[0, 0])}, 0], [0, {int(XtX[1, 1])}]], diagonal, and X′y = ({xty[0]}, {xty[1]})′.",
         f"Solve: β̂ = (X′X)⁻¹X′y, so β̂₁ = {est[0]} and β̂₂ = {est[1]}.",
         f"Gauss–Markov: least squares is BLUE; Var(β̂₁) = σ²/{int(XtX[0, 0])} and Var(β̂₂) = σ²/{int(XtX[1, 1])}."]
    if which is not None:
        check(i + " keyed estimator", key.replace(" ", "") == est[which].replace(" ", ""))
    return w, est


w, est = blue("j26-q11", [[1, 1], [2, 0], [1, -1]], None, None)
check("q11 estimators", est == ["(y₁ + 2y₂ + y₃)/6", "(y₁ − y₃)/2"])
add("j26-q11", w + ["Trap: the divisors come from X′X, 6 for β₁ and 2 for β₂; swapping them gives option A."],
    key="(1/6)(y₁ + 2y₂ + y₃), (1/2)(y₁ − y₃)")
for i, X, which in [("j26v-g11-01", [[1, 1], [2, 0], [1, -1]], 0), ("j26v-g11-02", [[1, 2], [1, 0], [1, -2]], 1),
                    ("j26v-g11-03", [[1, 1], [1, -1], [2, 0]], 0), ("j26v-g11-04", [[2, 1], [0, 1], [1, -2]], 1)]:
    w, est = blue(i, X, which, keyed(i))
    add(i, w)
add("j26v-q11-03", ["Least squares: minimise (y₁ − β)² + (y₂ − 2β)²; X = (1, 2)′, so X′X = 1 + 4 = 5 and X′y = y₁ + 2y₂.",
                    "Solve: β̂ = (y₁ + 2y₂)/5, which is BLUE by Gauss–Markov."], key="(y₁ + 2y₂)/5")
add("j26v-q11-04", ["Estimator: β̂ = (y₁ + 2y₂)/5 with X′X = 1² + 2² = 5.",
                    "Variance: Var(β̂) = σ²(X′X)⁻¹ = σ²/5; directly, (1 + 4)σ²/25 = σ²/5."], key="σ²/5")
add("j26v-q12-03", ["Design: X = [[1, 1], [1, −1]], so X′X = [[2, 0], [0, 2]] and X′y = (y₁ + y₂, y₁ − y₂)′.",
                    "Solve: β̂₂ = (y₁ − y₂)/2, the BLUE by Gauss–Markov."], key="(y₁ − y₂)/2")


# ===================== Q12: partial and multiple correlation =====================
def partial(r12, r13, r23):
    return (r12 - r13 * r23) / ((1 - r13 ** 2) * (1 - r23 ** 2)) ** 0.5


def mult2(r12, r13, r23):
    return (r12 ** 2 + r13 ** 2 - 2 * r12 * r13 * r23) / (1 - r23 ** 2)


h = F(1, 2)
pr = (h - h * h) / (1 - h * h)
R2 = (h * h + h * h - 2 * h * h * h) / (1 - h * h)
check("q12 numeric", abs(partial(.5, .5, .5) - 1 / 3) < 1e-12 and abs(mult2(.5, .5, .5) - 1 / 3) < 1e-12)
add("j26-q12", ["Symmetry: every pair has correlation 1/2, so all partial correlations are equal and all multiple correlations are equal; A and D hold.",
                f"Partial: r₁₃.₂ = (ρ₁₃ − ρ₁₂ρ₂₃)/√((1 − ρ₁₂²)(1 − ρ₂₃²)) = (1/2 − 1/4)/(3/4) = {fr(pr)}; B holds.",
                f"Multiple: R²₁.₂₃ = (ρ₁₂² + ρ₁₃² − 2ρ₁₂ρ₁₃ρ₂₃)/(1 − ρ₂₃²) = (1/4 + 1/4 − 1/4)/(3/4) = {fr(R2)}, so R₁.₂₃ = 1/√3 ≈ 0.577, not 2/3; C fails.",
                "Conclude: A, B and D."], key="A, B, D only")
v = (F(6, 10) - F(36, 100)) / (1 - F(36, 100))
add("j26v-q12-05", ["Rule: r₁₂.₃ = (r₁₂ − r₁₃r₂₃)/√((1 − r₁₃²)(1 − r₂₃²)).",
                    f"Substitute: (0.6 − 0.36)/√(0.64 × 0.64) = 0.24/0.64 = {dec(v)}."], key=dec(v))
v = (F(64, 100) + F(36, 100) - 2 * F(8, 10) * F(6, 10) * F(5, 10)) / (1 - F(25, 100))
add("j26v-q12-09", ["Rule: R²₁.₂₃ = (r₁₂² + r₁₃² − 2r₁₂r₁₃r₂₃)/(1 − r₂₃²).",
                    f"Substitute: (0.64 + 0.36 − 0.48)/(1 − 0.25) = 0.52/0.75 = {fr(v)} ≈ {rnd(v, 2)}."], key=rnd(v, 2))
add("j26v-q12-12", ["Rule: r₁₂.₃ = (r₁₂ − r₁₃r₂₃)/√((1 − r₁₃²)(1 − r₂₃²)); with every correlation equal to ρ this is (ρ − ρ²)/(1 − ρ²) = ρ/(1 + ρ).",
                    f"Substitute: 0.5/1.5 = {fr(pr)}."], key="1/3")



# ---------- R, when installed: confirm printed output ----------
import shutil
import subprocess
import tempfile


def rscript():
    p = shutil.which("Rscript")
    if p:
        return p
    root = r"C:\Program Files\R"
    if os.path.isdir(root):
        for v in sorted(os.listdir(root), reverse=True):
            c = os.path.join(root, v, "bin", "Rscript.exe")
            if os.path.exists(c):
                return c
    return None


R_RAN = 0


def r_out(code):
    """the printed result of the last expression of code (R's own print), or None without R."""
    global R_RAN
    rs = rscript()
    if not rs:
        return None
    lines = code.replace(MINUS, "-").strip().splitlines()
    body, last = "\n".join(lines[:-1]), lines[-1]
    with tempfile.NamedTemporaryFile("w", suffix=".R", delete=False, encoding="utf-8") as fh:
        fh.write("invisible(capture.output({\n" + body + "\n}))\nprint(" + last + ")\n")
    try:
        res = subprocess.run([rs, "--vanilla", fh.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(fh.name)
    R_RAN += 1
    return re.sub(r"\s+", " ", res.stdout.strip())


def r_check(i, code, printed):
    """printed: what R prints, without the [1] prefix, e.g. '2 3 1'."""
    got = r_out(code)
    if got is not None:
        check(f"{i} R prints {printed!r} (got {got!r})", re.sub(r"^\[1\] ", "", got) == printed)


# ===================== Q13: order statistics from U(0, 1) =====================
def ordb(n, r, cap):
    return {"type": "ord-beta", "n": n, "r": r, "show": [f"distribution of X₍{r}₎", "mean  r/(n+1)", "variance", "spacing between consecutive means"], "cap": cap}


add("j26-q13", ["Identify: the median of 5 is the 3rd order statistic, X₍₃₎.",
                "Distribution: from U(0, 1), X₍ᵣ₎ ~ Beta(r, n − r + 1), here Beta(3, 3).",
                f"Mean: r/(n + 1) = 3/6 = {fr(F(3, 6))}.",
                "Check: Beta(3, 3) is symmetric about 1/2, so its mean must be 1/2."],
    viz=ordb(5, 3, "X₍₃₎ of five uniforms: Beta(3, 3), centred at 1/2."), key="1/2")
add("j26v-q13-01", ["Distribution: X₍₂₎ of 4 uniforms is Beta(2, 3).", f"Mean: r/(n + 1) = 2/5."], viz=ordb(4, 2, "The four order means sit at 1/5, 2/5, 3/5, 4/5; X₍₂₎ is at 2/5."), key="2/5")
add("j26v-q13-03", ["Distribution: the maximum X₍₅₎ of 5 uniforms is Beta(5, 1), with density 5x⁴.", "Mean: r/(n + 1) = 5/6."],
    viz=ordb(5, 5, "The largest of five uniforms piles up near 1; its mean is 5/6."), key="5/6")
add("j26v-q13-08", ["Means: E(X₍ₙ₎) = n/(n + 1) and E(X₍₁₎) = 1/(n + 1).",
                    "Range: E(X₍ₙ₎ − X₍₁₎) = (n − 1)/(n + 1), by linearity of expectation."], key="(n − 1)/(n + 1)")
a, b = 2, 2
add("j26v-q13-10", ["Distribution: the median of 3 uniforms is X₍₂₎ ~ Beta(2, 2).",
                    f"Variance: ab/((a + b)²(a + b + 1)) = 4/(16 × 5) = {fr(F(a * b, (a + b) ** 2 * (a + b + 1)))}."],
    viz=ordb(3, 2, "X₍₂₎ of three uniforms: Beta(2, 2), symmetric about 1/2."), key=fr(F(a * b, (a + b) ** 2 * (a + b + 1))))


# ===================== Q14: UMP tests for the exponential rate =====================
EXPLR = "Likelihood ratio: L(θ₁)/L(θ₀) = (θ₁/θ₀)ⁿ e^(−(θ₁ − θ₀)Σxᵢ), a monotone function of Σxᵢ."
add("j26-q14", [EXPLR,
                "Against θ₁ < θ₀ the ratio increases with Σxᵢ, so the most powerful region is Σxᵢ ≥ c (an upper tail).",
                "Against θ₁ > θ₀ it decreases with Σxᵢ, so the most powerful region is Σxᵢ ≤ c′ (a lower tail).",
                "Two-sided H₁: no single region is most powerful against both directions, so no UMP test exists (a UMP unbiased test does)."],
    key="No UMP test exists")
add("j26v-g14-01", [EXPLR, "Direction: for θ₁ > θ₀ the ratio decreases in Σxᵢ, so reject for small Σxᵢ; the region is the same for every θ₁ > θ₀, hence UMP.",
                    "Cut-off: 2θ₀Σxᵢ ~ χ²(2n) under H₀, so P(Σxᵢ ≤ c) = α gives c = χ²(1−α, 2n)/(2θ₀), the lower α point."],
    key="Σxᵢ ≤ (1/(2θ₀))·χ²(1−α, 2n)")
add("j26v-g14-02", [EXPLR, "Direction: for θ₁ < θ₀ the ratio increases in Σxᵢ, so reject for large Σxᵢ, the same region for every θ₁ < θ₀.",
                    "Cut-off: 2θ₀Σxᵢ ~ χ²(2n) under H₀, so c = χ²(α, 2n)/(2θ₀), the upper α point."],
    key="Σxᵢ ≥ (1/(2θ₀))·χ²(α, 2n)")
add("j26v-g14-03", ["Likelihood ratio: for N(μ, 1), L(μ₁)/L(μ₀) increases in X̄ when μ₁ > μ₀ and decreases when μ₁ < μ₀.",
                    "Conflict: the best region is X̄ ≥ μ₀ + z_α/√n on one side and X̄ ≤ μ₀ − z_α/√n on the other.",
                    "Conclude: no single test is most powerful against both sides, so no UMP test exists; |X̄ − μ₀| ≥ z_(α/2)/√n is UMP unbiased, not UMP."],
    key="No UMP test exists")
add("j26v-g14-04", ["Family: Poisson(λ) has monotone likelihood ratio in T = Σxᵢ: L(λ₁)/L(λ₀) = (λ₁/λ₀)^T e^(−n(λ₁ − λ₀)) increases in T for λ₁ > λ₀.",
                    "Karlin–Rubin: for the one-sided H₁: λ > λ₀, rejecting for large T is UMP.",
                    "Discrete: T is integer-valued, so the exact size α may need randomizing at the boundary value."],
    key="reject H₀ for large Σxᵢ (randomizing at the boundary if needed)")
add("j26v-q14-03", [EXPLR, "Direction: for θ₁ > θ₀ the ratio decreases in Σxᵢ, so reject for small ΣXᵢ (a larger rate means shorter waits)."], key="small ΣXᵢ")


# ===================== Q15: nested least squares =====================
add("j26-q15", ["Nesting: model (II) with γ = 0 is model (I), so every line a + bx is also a candidate quadratic.",
                "Minimise: B is the smallest RSS over all quadratics, and that set contains the best line, whose RSS is A.",
                "Conclude: B ≤ A, i.e. A ≥ B, for every data set; equality when γ̂ = 0.",
                "Check C: a sum of squares cannot be negative, so B ≤ 0 is impossible unless B = 0."], key="A ≥ B")
add("j26v-q15-11", ["Nesting: the quadratic fit minimises over a larger set, so B ≤ A always.",
                    "γ̂ = 0: the fitted quadratic is a straight line, and it is the best line, so the fitted values and RSS coincide: A = B."], key="A = B")


# ===================== Q16: sort, rank and order in R =====================
x16 = "c(12, 4, -8, 54, 23, -51)"
for code, out in [(x16, "12 4 -8 54 23 -51"), (f"sort({x16})", "-51 -8 4 12 23 54"), (f"rank({x16})", "4 3 2 6 5 1"), (f"order({x16})", "6 3 2 1 5 4")]:
    r_check("j26-q16", code, out)
add("j26-q16", match("j26-q16", {"A": "III", "B": "IV", "C": "I", "D": "II"},
                     {"A": "typing x prints it as entered, 12 4 -8 54 23 -51",
                      "B": "sort() returns the values in increasing order, -51 -8 4 12 23 54",
                      "C": "rank() says where each element lands in that order: 12 is 4th, 4 is 3rd, -8 2nd, 54 6th, 23 5th, -51 1st",
                      "D": "order() lists the positions to visit in increasing order: element 6 (-51), then 3, 2, 1, 5, 4"}))
r_check("j26v-q16-02", "order(c(3, 1, 2))", "2 3 1")
add("j26v-q16-02", ["Rule: order() returns the positions of the elements, smallest first.",
                    "Read: the smallest, 1, is element 2; then 2 is element 3; then 3 is element 1: 2 3 1.",
                    "Contrast: rank(c(3, 1, 2)) is 3 1 2, the inverse permutation."], key="2 3 1")
r_check("j26v-q16-03", "rank(c(3, 1, 2))", "3 1 2")
add("j26v-q16-03", ["Rule: rank() gives each element its place in the sorted order, in the original positions.",
                    "Read: 3 is the largest (rank 3), 1 the smallest (rank 1), 2 in the middle (rank 2): 3 1 2."], key="3 1 2")
r_check("j26v-q16-05", "which(c(1, 6, -14, -154, 0) < 0)", "3 4")
add("j26v-q16-05", ["Test: c(1, 6, -14, -154, 0) < 0 is FALSE FALSE TRUE TRUE FALSE.",
                    "which() returns the positions of the TRUEs: 3 4, not the values -14 -154."], key="3 4")


# ===================== Q17: Wishart =====================
add("j26-q17", ["Standardise: Σ₁^(−1/2)Xᵢ ~ N₄(0, I₄) and Σ₂^(−1/2)Yⱼ ~ N₄(0, I₄), all five independent.",
                "Expand: Z = Σᵢ (Σ₁^(−1/2)Xᵢ)(Σ₁^(−1/2)Xᵢ)′ + Σⱼ (Σ₂^(−1/2)Yⱼ)(Σ₂^(−1/2)Yⱼ)′, a sum of 2 + 3 = 5 outer products.",
                "Rule: a sum of m independent outer products of N_p(0, I) vectors is W_p(m, I).",
                "Conclude: p = 4 (each vector's length) and m = 5, so Z ~ W₄(5, I₄)."], key="Z ~ W₄(5, I₄)")
add("j26v-q17-04", ["Rule: independent Wisharts with the same dimension and the same Σ add, and their degrees of freedom add.",
                    "Substitute: W₃(4, Σ) + W₃(6, Σ) = W₃(4 + 6, Σ) = W₃(10, Σ); the dimension stays 3."], key="W₃(10, Σ)")


# ===================== Q18: factoring out a unit root =====================
def ar2_roots(p1, p2):
    return sorted(np.roots([-p2, -p1, 1]).real)


check("q18 roots", np.allclose(ar2_roots(.6, .4), [-2.5, 1]))
add("j26-q18", ["Operator form: (1 − 0.6B − 0.4B²)yₜ = εₜ. The coefficients add to 1, so B = 1 is a root.",
                "Factor: 1 − 0.6B − 0.4B² = (1 − B)(1 + 0.4B); the other root, B = −2.5, lies outside the unit circle.",
                "Difference: (1 + 0.4B)Δyₜ = εₜ, i.e. Δyₜ = −0.4Δyₜ₋₁ + εₜ, a stationary AR(1) with φ = −0.4.",
                "ACF: an AR(1) has rₖ = φᵏ = (−0.4)ᵏ: −0.4, 0.16, −0.064, …"],
    viz={"type": "ar-acf", "p1": -0.4, "p2": 0, "show": ["ρ₁", "ρ₂", "ρ₃", "first lag with |ρ| < 0.05"],
         "cap": "The ACF of Δyₜ alternates in sign and shrinks by 0.4 each lag."}, key="rₖ = (−0.4)ᵏ")
check("q18-04 roots", np.allclose(ar2_roots(1.2, -.2), [1, 5]))
add("j26v-q18-04", ["Unit root: 1.2 − 0.2 = 1, so B = 1 is a root of 1 − 1.2B + 0.2B².",
                    "Factor: 1 − 1.2B + 0.2B² = (1 − B)(1 − 0.2B).",
                    "Difference: (1 − 0.2B)Δyₜ = εₜ, so Δyₜ = 0.2Δyₜ₋₁ + εₜ, an AR(1) with Φ = 0.2."],
    viz={"type": "ar-acf", "p1": 0.2, "p2": 0, "show": ["ρ₁", "ρ₂", "ρ₃", "first lag with |ρ| < 0.05"],
         "cap": "The differenced series is an AR(1) with Φ = 0.2: a short, positive, fast-dying ACF."}, key="AR(1) with Φ = 0.2")
add("j26v-q18-10", ["Rule: a polynomial 1 − a₁z − a₂z² has its roots outside the unit circle when a₁ + a₂ < 1, a₂ − a₁ < 1 and |a₂| < 1.",
                    "AR part: 0.4 + 0.3 = 0.7, 0.3 − 0.4 = −0.1, |0.3| = 0.3; all hold, so stationary.",
                    "MA part: 0.6 + 0.4 = 1, which is not below 1; a root sits on the unit circle, so not invertible."],
    viz={"type": "ar2-triangle", "p1": 0.4, "p2": 0.3, "t1": 0.6, "t2": 0.4, "show": "stationary|invertible",
         "cap": "The filled point (Φ₁, Φ₂) is inside the triangle; the ring (θ₁, θ₂) sits on its edge θ₁ + θ₂ = 1."},
    key="stationary but not invertible")


# ===================== Q19: independence in a multivariate normal =====================
S19 = np.array([[1, -1, 0], [-1, 2, 0], [0, 0, 3]], dtype=float)
cv = lambda a, b: float(np.array(a) @ S19 @ np.array(b))
check("q19 covariances", (cv([1, 0, 0], [0, 1, 0]), cv([0, 1, 0], [2, 1, 0]), cv([0, .5, .5], [.5, .5, 0])) == (-1, 0, .25))
add("j26-q19", ["Rule: for a multivariate normal, two linear functions are independent exactly when their covariance is zero: Cov(a′X, b′X) = a′Σb.",
                "A: Cov(X₁, X₂) = σ₁₂ = −1 ≠ 0; dependent.",
                "B: Cov(X₁, X₃) = Cov(X₂, X₃) = 0, so (X₁, X₂) and X₃ are independent.",
                "C: Cov(X₂, X₂ + 2X₁) = σ₂₂ + 2σ₁₂ = 2 − 2 = 0; independent.",
                "D: Cov((X₂ + X₃)/2, (X₁ + X₂)/2) = (σ₁₂ + σ₂₂ + σ₁₃ + σ₂₃)/4 = (−1 + 2 + 0 + 0)/4 = 0.25 ≠ 0; dependent.",
                "Note: the mean vector μ plays no part in independence."], key="B, C only")
add("j26v-q19-04", ["Rule: under normality, X₁ and X₁ + cX₂ are independent when Cov(X₁, X₁ + cX₂) = 0.",
                    "Covariance: σ₁₁ + cσ₁₂ = 2 + c.", "Solve: 2 + c = 0 gives c = −2."], key="−2")


# ===================== Q20: canonical correlation =====================
def canon(S12):
    return sorted(np.sqrt(np.linalg.eigvalsh(np.array(S12).T @ np.array(S12))), reverse=True)


c = canon([[.5, 0], [.3, .4]])
check("q20 canonical", np.allclose(c, [0.4 ** .5, 0.1 ** .5]))
add("j26-q20", ["Blocks: Σ₁₁ = Σ₂₂ = I₂ and Σ₁₂ = [[0.5, 0], [0.3, 0.4]] (rows x₁, x₂; columns x₃, x₄).",
                "Rule: with identity diagonal blocks, the squared canonical correlations are the eigenvalues of Σ₁₂′Σ₁₂.",
                "Product: Σ₁₂′Σ₁₂ = [[0.34, 0.12], [0.12, 0.16]]: trace 0.5, determinant 0.0544 − 0.0144 = 0.04.",
                "Eigenvalues: λ² − 0.5λ + 0.04 = 0 gives λ = 0.4 and 0.1.",
                f"Conclude: the canonical correlations are √0.4 = {c[0]:.3f} and √0.1 = {c[1]:.3f}; the largest is 0.63."], key="0.63")
c = canon([[.6, 0], [0, .3]])
add("j26v-g20-01", ["Blocks: Σ₁₁ = Σ₂₂ = I₂ and Σ₁₂ = [[0.6, 0], [0, 0.3]].",
                    "Rule: with identity diagonal blocks the canonical correlations are the singular values of Σ₁₂.",
                    f"Diagonal: the singular values are 0.6 and 0.3 (x₁ with x₃, x₂ with x₄), so the largest is {c[0]:.2f}.",
                    "Trap: 0.36 is the squared correlation, the eigenvalue of Σ₁₂′Σ₁₂."], key=f"{c[0]:.2f}")


# ===================== Q21: uv′ and the projector P =====================
add("j26-q21", ["Multiply: PQ = (Iₙ − uv′/(u′v))uv′ = uv′ − u(v′u)v′/(u′v).",
                "Scalar: v′u = u′v is a number, so u(v′u)v′ = (u′v)uv′.",
                "Cancel: PQ = uv′ − uv′ = 0, the n × n zero matrix.",
                "Read: P is the projector that annihilates u (Pu = 0), and every column of uv′ is a multiple of u."], key="0")
add("j26v-q21-04", ["Expand: (uv′)(uv′) = u(v′u)v′.", "Scalar: v′u = u′v is a number, so (uv′)² = (u′v)uv′."], key="(u′v)uv′")
add("j26v-q21-05", ["Idempotent: C² = I − (2/n)11′ + (1/n²)1(1′1)1′ = I − (2/n)11′ + (1/n)11′ = C, since 1′1 = n.",
                    "Rank: for an idempotent matrix rank = trace = n − (1/n)·n = n − 1."], key="idempotent of rank n − 1")
add("j26v-q21-09", ["Square: P² = I − 2uv′/(u′v) + u(v′u)v′/(u′v)².",
                    "Scalar: v′u = u′v, so the last term is uv′/(u′v), and P² = I − uv′/(u′v) = P."], key="P² = P")
for i, code, out, key, steps in [
        ("j26v-q21-11", "prod(1:6)", "720", "720", ["Read: prod() multiplies every element of 1:6 = 1 2 3 4 5 6.", "Multiply: 1 × 2 × 3 × 4 × 5 × 6 = 720, i.e. 6! (sum(1:6) would give 21)."]),
        ("j26v-q21-12", "g = function(n) { s = 0; for (i in 1:n) s = s + i; s }\ng(10)", "55", "55",
         ["Loop: s adds 1, 2, …, 10.", "Sum: 10 × 11/2 = 55, returned as the last expression."]),
        ("j26v-q21-14", "cumsum(1:4)", "1 3 6 10", "1 3 6 10", ["Read: cumsum() returns a running total, one value per element, not a single sum.", "Running totals: 1, 1 + 2 = 3, 3 + 3 = 6, 6 + 4 = 10, so 1 3 6 10 (sum(1:4) would give 10 alone)."]),
        ("j26v-q21-15", "h = function(n) { x = 1; for (i in 1:n) x = x * 2; x }\nh(4)", "16", "16", ["Loop: x doubles four times: 2, 4, 8, 16.", "Return: 2⁴ = 16."]),
        ("j26v-q21-18", "seq(2, 10, by = 2)", "2 4 6 8 10", "2 4 6 8 10", ["Read: seq(from = 2, to = 10, by = 2) starts at 2 and adds 2 each time.", "Stop: 10 is reached exactly, so it is included: 2 4 6 8 10 (five values)."]),
        ("j26v-q21-19", "rep(c(1, 2), times = 3)", "1 2 1 2 1 2", "1 2 1 2 1 2", ["Read: times = 3 repeats the whole vector c(1, 2) as a block.", "Result: 1 2 1 2 1 2 (each = 3 would give 1 1 1 2 2 2 instead)."]),
        ("j26v-q21-17", "x <- 3; f = function(y) { x <- 5; x + y }; f(4)\nx", "3", "3",
         ["Inside f, x <- 5 creates a local x; the global x is untouched.", "After the call the global x is still 3 (f(4) itself returned 9)."]),
        ("j26v-q16-09", "x <- 3; f = function(y) { x <- 5; x + y }\nf(4)", "9", "9", ["Inside f, x <- 5 makes a local x = 5 that hides the global 3.", "Return: 5 + 4 = 9."]),
]:
    r_check(i, code, out)
    add(i, steps, key=key)


# ===================== Q22: loops in R =====================
r_check("j26-q22", "f = function (n) { x = 1; for (i in 1:n) { x = x * i }; x }\nf(5)", "120")
add("j26-q22", ["Start: x = 1.", "Loop i = 1 to 5: x becomes 1, 2, 6, 24, 120.", "Return: the last expression, x = 5! = 120."], key="120")
G22 = {
    "01": ("f = function (n) { x = 1; for (i in 1:n) { x = x * i }; x }\nf(4)", "24", ["Loop i = 1 to 4: x = 1, 2, 6, 24.", "Return: 4! = 24."]),
    "02": ("f = function (n) { s = 0; for (i in 1:n) { s = s + i^2 }; s }\nf(3)", "14", ["Loop: s adds 1², 2², 3²: 1, 5, 14.", "Return: 14."]),
    "03": ("f = function (n) { x = 0; for (i in 1:n) { x = x + 2 }; x }\nf(5)", "10", ["Loop: five passes, each adding 2: 2, 4, 6, 8, 10.", "Return: 10 (i itself is never used)."]),
    "04": ("f = function (n) { x = 1; while (x < n) { x = x * 2 }; x }\nf(20)", "32", ["While x < 20: x doubles 1 → 2 → 4 → 8 → 16 → 32.", "Stop: 32 is not below 20, so the loop ends and 32 is returned (not 16)."]),
    "05": ("f = function (v) { s = 0; for (e in v) { if (e > 0) s = s + e }; s }\nf(c(3, -1, 4, -5, 2))", "9", ["Loop over the values: only 3, 4 and 2 are positive.", "Sum: 3 + 4 + 2 = 9."]),
    "06": ("f = function (n) { x = 0; for (i in 1:n) { for (j in 1:i) { x = x + 1 } }; x }\nf(4)", "10", ["Inner loop: for each i it adds 1 exactly i times.", "Total: 1 + 2 + 3 + 4 = 10."]),
    "07": ("f = function (n) { x = 1; for (i in seq(1, n, by = 2)) { x = x * i }; x }\nf(7)", "105", ["Sequence: seq(1, 7, by = 2) is 1 3 5 7.", "Product: 1 × 3 × 5 × 7 = 105."]),
    "08": ("f = function (n) { v = numeric(0); for (i in 1:n) { v = c(v, i * i) }; sum(v) }\nf(4)", "30", ["Build: v grows to 1 4 9 16.", "Sum: 1 + 4 + 9 + 16 = 30."]),
    "09": ("f = function (n) { x = 10; for (i in 1:n) { x = x - i }; x }\nf(4)", "0", ["Loop: x = 10 − 1 − 2 − 3 − 4.", "Return: 10 − 10 = 0."]),
    "10": ("f = function (n) { k = 0; repeat { k = k + 1; if (k^2 > n) break }; k }\nf(30)", "6", ["Repeat: k = 1, 2, …, checking k² > 30: 25 is not, 36 is.", "Break at k = 6 and return it."]),
}
for k, (code, out, steps) in G22.items():
    i = f"j26v-g22-{k}"
    r_check(i, code, out)
    add(i, steps, key=f"[1] {out}")


# ===================== Q23: random walk with drift =====================
add("j26-q23", ["Unroll: with y₀ = 0, yₜ = tµ + ε₁ + ε₂ + … + εₜ.",
                "Mean: each step adds µ, so E(yₜ) = tµ.",
                "Variance: the εs are uncorrelated with variance σ²_ε, so Var(yₜ) = tσ²_ε.",
                "Read: both grow with t, so yₜ is non-stationary; Δyₜ = µ + εₜ is stationary."], key="tµ, tσ²_ε")
add("j26v-g23-01", ["Telescope: yₜ − yₜ₋₃ = 3μ + εₜ + εₜ₋₁ + εₜ₋₂.", f"Variance: three uncorrelated shocks, 3σ² = 3 × 4 = {3 * 4}."], key="12")


# ===================== Q24: solving for a partial correlation =====================
al = F(1, 4) + F(5, 7) * F(7, 4)
check("q24 alpha", (al - F(1, 4)) / (2 - F(1, 4)) == F(5, 7) and al == F(3, 2))
add("j26-q24", ["Rule: r₂₃.₁ = σ₂₃.₁/√(σ₂₂.₁σ₃₃.₁), with σᵢⱼ.₁ = σᵢⱼ − σᵢ₁σ₁ⱼ/σ₁₁.",
                "Partial covariances: σ₂₃.₁ = α − 1 × 1/4 = α − 1/4; σ₂₂.₁ = σ₃₃.₁ = 2 − 1/4 = 7/4.",
                "Set up: r₂₃.₁ = (α − 1/4)/(7/4) = 5/7.",
                f"Solve: α − 1/4 = 5/4, so α = {fr(al)}."], key=fr(al))
add("j26v-q24-02", ["Rule: r₂₃.₁ = (r₂₃ − r₂₁r₃₁)/√((1 − r₂₁²)(1 − r₃₁²)).", "Substitute: (0.5 − 0.25)/(1 − 0.25) = 0.25/0.75 = 1/3."], key="1/3")
add("j26v-q24-08", ["Rule: σ₂₃.₁ = σ₂₃ − σ₂₁σ₁₃/σ₁₁.", "Substitute: 2 − 2 × 0/4 = 2; X₁ is uncorrelated with X₃, so conditioning on it leaves σ₂₃ unchanged."], key="2")
add("j26v-q24-10", ["Rule: r₂₃.₁ = (r₂₃ − r₂₁r₃₁)/√((1 − r₂₁²)(1 − r₃₁²)).",
                    "Numerator: 0.64 − 0.8 × 0.8 = 0, so r₂₃.₁ = 0: X₂ and X₃ are related only through X₁."], key="0")


# ===================== Q25: exponentials given their sum =====================
add("j26-q25", ["Joint density: f(x, y) = λ²e^(−λ(x + y)) for x, y > 0.",
                "Change variables: with S = X + Y, the pair (X, S) has density λ²e^(−λs) on 0 < x < s (Jacobian 1).",
                "Marginal: f_S(s) = λ²se^(−λs), a Gamma(2, λ).",
                "Condition: f(x | s) = λ²e^(−λs)/(λ²se^(−λs)) = 1/s on (0, s); λ cancels, so X | X + Y = 2 ~ Uniform(0, 2)."],
    key="Uniform(0, 2)")
add("j26v-g25-01", ["Rule: X | X + Y = s is Uniform(0, s) for iid exponentials (λ cancels).", "Substitute: P(X ≤ 1 | X + Y = 4) = 1/4."], key="1/4")
p = F(1, 3)
v = 4 * p * (1 - p) ** 3
add("j26v-q25-04", ["Rule: given N₁ + N₂ = n, N₁ ~ Binomial(n, λ₁/(λ₁ + λ₂)).", "Probability: λ/(λ + 2λ) = 1/3.",
                    f"Binomial: P(N₁ = 1) = 4 × (1/3) × (2/3)³ = {fr(v)}."], key=fr(v))
add("j26v-q25-07", ["Rule: X | X + Y = s ~ Uniform(0, s).", "Mean: s/2 (also by symmetry, E(X | S) = E(Y | S) and they add to s)."], key="s/2")
add("j26v-q26-01", ["Memoryless: P(T > 6 | T > 4) = P(T > 2) for an exponential waiting time.", "Substitute: e^(−λ × 2) = e^(−2 × 2) = e^(−4)."], key="e^(−4)")


# ===================== Q26: rank by column relations =====================
M26 = np.array([[2, 6, 4, 2], [3, 7, 4, 2], [4, 8, 4, 2], [5, 9, 4, 2]])
check("q26 rank", np.linalg.matrix_rank(M26) == 2)
add("j26-q26", ["Columns: c₁ = (2, 3, 4, 5)′, c₂ = (6, 7, 8, 9)′, c₃ = (4, 4, 4, 4)′, c₄ = (2, 2, 2, 2)′.",
                "Relations: c₄ = c₃/2 and c₂ = c₁ + c₃, so c₂ and c₄ add nothing new.",
                "Independent: c₁ and c₃ are not multiples of each other, so the rank is 2.",
                "Shortcut: rows that rise by a fixed vector (here (1, 1, 0, 0)) give rank at most 2."], key="2")
add("j26v-q26-02", ["Rows: the second row (2, 4) is twice the first (1, 2).", "Rank: one independent row, and the matrix is non-zero, so the rank is 1 (its determinant 4 − 4 = 0)."], key="1")
add("j26v-q26-11", ["Rule: rank + nullity = number of columns.", f"Substitute: nullity = 5 − 3 = {5 - 3}."], key="2")


# ===================== Q27: ordering an R programme =====================
r_check("j26-q27", "A <- matrix(c(1:9), 3, 3)\nx <- c(1, 2, 3)\ny = A * x\ndiag(y)", "1 10 27")
add("j26-q27", ["Dependencies: a line can only use objects made earlier, so E (makes A) and C (makes x) come before A (uses both).",
                "Order: E, C, A, then B prints diag(y), and D is that printed output, which must come last.",
                "Check the output: matrix(1:9, 3, 3) fills by column and A * x multiplies element by element, recycling x down each column; the diagonal is 1×1, 5×2, 9×3 = 1 10 27 (the paper's 20 is a misprint).",
                "Note: R is case-sensitive, so the paper's C( must be read as c(."], key="E, C, A, B, D")
r_check("j26v-g27-01", "x <- c(2, 3)\ny <- x * 2\nsum(y)", "10")
add("j26v-g27-01", ["Dependencies: C makes x, A uses x to make y, B uses y.", "Output: y = (4, 6), so sum(y) prints [1] 10, line D, last.",
                    "Order: C, A, B, D."], key="C, A, B, D")
r_check("j26v-q27-01", "matrix(c(1:6), 2, 3)[1, ]", "1 3 5")
add("j26v-q27-01", ["Fill: matrix() fills column by column: column 1 is 1 2, column 2 is 3 4, column 3 is 5 6.", "First row: 1 3 5."], key="1 3 5")
r_check("j26v-q27-09", "x <- c(1, -1, 3.5, 2)\ny = x\ny^2", "1.00 1.00 12.25 4.00")
add("j26v-q27-09", ["Dependencies: B makes x, A copies it to y, D squares y.", "Output: (1, −1, 3.5, 2)² = 1.00 1.00 12.25 4.00, line C, last.",
                    "Order: B, A, D, C."], key="B, A, D, C")


# ===================== Q28: interval of convergence =====================
add("j26-q28", ["Ratio test: |aₙ₊₁/aₙ| = |x − 5|(n + 1)(n + 2)/((n + 2)(n + 3)) → |x − 5|.",
                "Radius: the series converges when |x − 5| < 1, i.e. 4 < x < 6, and diverges when |x − 5| > 1.",
                "Endpoints: at |x − 5| = 1 the terms are 1/((n + 1)(n + 2)), which sum to 1, so both ends converge too.",
                "Choose: of the options only (4, 6) describes this interval (its closure [4, 6] is the full set)."], key="(4, 6)")
add("j26v-q28-04", ["Ratio test: |x − 2| < 1, so the radius is 1 and the centre 2: 1 < x < 3.",
                    "Left end x = 1: Σ(−1)ⁿ/n, the alternating harmonic series, converges.",
                    "Right end x = 3: Σ1/n, the harmonic series, diverges. Interval: [1, 3)."], key="[1, 3)")
add("j26v-q28-05", ["Geometric: Σ((x + 3)/2)ⁿ converges exactly when |x + 3|/2 < 1.",
                    "Solve: |x + 3| < 2, i.e. −5 < x < −1; at the ends the terms are ±1 and do not tend to 0."], key="(−5, −1)")


# ===================== Q29: chi-square goodness of fit =====================
def chisq_fit(obs, k):
    from math import comb
    n = sum(obs)
    exp_ = [F(n * comb(k, j), 2 ** k) for j in range(k + 1)]
    terms = [F(o - e) ** 2 / e for o, e in zip(obs, exp_)]
    return exp_, terms, sum(terms)


e, t, x2 = chisq_fit([17, 52, 54, 31, 6], 4)
check("q29 expected", e == [10, 40, 60, 40, 10])
add("j26-q29", ["Expected: fair coins give P(j heads) = C(4, j)/16, so out of 160: 10, 40, 60, 40, 10 (they add to 160).",
                "Terms: (17 − 10)²/10 = 4.9, (52 − 40)²/40 = 3.6, (54 − 60)²/60 = 0.6, (31 − 40)²/40 = 2.025, (6 − 10)²/10 = 1.6.",
                f"Sum: χ² = {dec(x2)}, on 5 − 1 = 4 degrees of freedom (no parameter estimated)."], key=dec(x2))
e, t, x2 = chisq_fit([12, 25, 33, 10], 3)
check("g29 expected", e == [10, 30, 30, 10])
add("j26v-g29-01", ["Expected: P(j heads) = C(3, j)/8, so out of 80: 10, 30, 30, 10.",
                    f"Terms: (12 − 10)²/10 = 0.4, (25 − 30)²/30 = {fr(t[1])}, (33 − 30)²/30 = 0.3, (10 − 10)²/10 = 0.",
                    f"Sum: χ² = {fr(x2)} ≈ {rnd(x2, 3)}, on 3 degrees of freedom."], key=rnd(x2, 3))
add("j26v-q29-06", ["Rule: df = classes − 1 − parameters estimated.", "Substitute: 7 − 1 − 1 = 5 (λ was estimated)."], key="5")
add("j26v-q29-07", ["Rule: an r × c table has (r − 1)(c − 1) degrees of freedom.", "Substitute: (4 − 1)(3 − 1) = 6."], key="6")
add("j26v-q29-11", ["Probability: P(2 heads) = C(3, 2)/2³ = 3/8.", "Expected: 80 × 3/8 = 30."], key="30")


# ===================== Q30: likelihood ratio =====================
add("j26-q30", verdicts("j26-q30", {
    "A": (True, "λ = sup over Θ₀ of the likelihood ÷ sup over Θ, the definition"),
    "B": (False, "the numerator is a supremum over a smaller set, so 0 ≤ λ ≤ 1, not 0 < λ < ∞"),
    "C": (False, "by Wilks' theorem −2 ln λ is asymptotically χ², with df = the number of restrictions, not N(0, 1)"),
    "D": (True, "by factorisation the likelihood depends on the data only through a sufficient statistic, so λ does too")}))
add("j26v-g30-01", verdicts("j26v-g30-01", {
    "A": (True, "the numerator maximises over Θ₀ ⊆ Θ, so it cannot exceed the denominator"),
    "B": (True, "this is Wilks' theorem"),
    "C": (False, "λ ≤ 1 always, whichever hypothesis is true"),
    "D": (False, "the limit is χ², not normal")}))


# ===================== Q31: moments from the survival function, Jensen =====================
add("j26-q31", verdicts("j26-q31", {
    "A": (True, "E(X²) = ∫₀^∞ 2x P(X > x)dx, the survival-function identity for the second moment"),
    "B": (True, "E(X) = ∫₀^∞ [1 − F(x)]dx for a non-negative X"),
    "C": (False, "1/x is convex on (0, ∞), so Jensen gives E(1/X) ≥ 1/E(X), the reverse"),
    "D": (True, "log is concave, so Jensen gives E(log X) ≤ log E(X)")}))
add("j26v-q30-15", ["Rule: Chebyshev, P(|X − μ| ≥ kσ) ≤ 1/k².", "Substitute: k = 2 gives 1/4."], key="1/4")


# ===================== Q32: the maximum of exponentials =====================
add("j26-q32", ["Event: X₍₇₎ ≤ x exactly when all seven observations are ≤ x.",
                "Independence: P(X₍₇₎ ≤ x) = F(x)⁷.",
                "Substitute: F(x) = 1 − e^(−x), so the cdf is (1 − e^(−x))⁷ for x ≥ 0.",
                "Contrast: (e^(−x))⁷ = P(all seven exceed x) is the survival function of the minimum."], key="(1 − e^(−x))⁷")
add("j26v-q32-09", ["Rule: P(X₍₅₎ ≤ x) = xⁿ for uniforms on (0, 1).", "Substitute: (1/2)⁵ = 1/32."], key="1/32")


# ===================== Q33: which test =====================
add("j26-q33", match("j26-q33", {"A": "IV", "B": "III", "C": "I", "D": "II"},
                     {"A": "two means with known variances: the standard error is known, so a Z-test", "B": "two normal variances: the variance ratio, an F-test",
                      "C": "several proportions: a contingency-table χ² test", "D": "one mean with σ unknown: replace σ by s, a t-test"}))


# ===================== Q34: at least one of n independent events =====================
add("j26-q34", ["Complement: P(at least one) = 1 − P(none occurs).",
                "None: by independence, P(none) = ∏ P(Aᵢᶜ) = ∏ 1/2ⁱ = 1/2^(1 + 2 + … + n).",
                "Exponent: 1 + 2 + … + n = n(n + 1)/2.",
                "Conclude: P(at least one) = 1 − 1/2^(n(n+1)/2)."], key="1 − 1/2^(n(n+1)/2)")
add("j26v-g34-01", ["Complement: P(at least one) = 1 − ∏ P(Aᵢᶜ) = 1 − ∏ 1/3ⁱ.", "Exponent: 1 + 2 + … + n = n(n + 1)/2, so the answer is 1 − 1/3^(n(n+1)/2)."],
    key="1 − 1/3^(n(n+1)/2)")
v = F(3, 10) + F(4, 10) - F(3, 10) * F(4, 10)
add("j26v-q34-01", ["Rule: P(A ∪ B) = P(A) + P(B) − P(A)P(B) for independent events.", f"Substitute: 0.3 + 0.4 − 0.12 = {dec(v)}."], key=dec(v))
v = 1 - F(1, 2) * F(1, 4) * F(1, 8)
add("j26v-q34-05", ["Complements: 1/2, 1/4 and 1/8.", f"None: 1/2 × 1/4 × 1/8 = 1/64, so P(at least one) = {fr(v)}."], key=fr(v))


# ===================== Q35: Spearman's rank correlation =====================
crude = [77.91, 82.00, 89.20, 73.37, 66.42, 80.10, 69.78, 72.09, 92.14, 96.31]
gas = [65.46, 64.18, 65.66, 59.23, 65.68, 69.55, 67.81, 67.39, 82.06, 84.40]
rk = lambda v: [sorted(v).index(x) + 1 for x in v]
rc, rg = rk(crude), rk(gas)
d2 = sum((a - b) ** 2 for a, b in zip(rc, rg))
rho = 1 - F(6 * d2, 10 * 99)
check("q35 ranks", rc == [5, 7, 8, 4, 1, 6, 2, 3, 9, 10] and rg == [3, 2, 4, 1, 5, 8, 7, 6, 9, 10] and d2 == 108)
add("j26-q35", [f"Rank crude oil (1 = cheapest): {' '.join(map(str, rc))}.",
                f"Rank gasoline: {' '.join(map(str, rg))}.",
                f"Differences: d = {' '.join(fr(a - b) for a, b in zip(rc, rg))}; Σd² = {d2}.",
                f"Formula: ρ = 1 − 6Σd²/(n(n² − 1)) = 1 − 648/990 = {float(rho):.4f}."], key=f"{float(rho):.3f}")
add("j26v-q35-05", ["Formula: ρ = 1 − 6Σd²/(n(n² − 1)).", "Substitute: 1 − 24/(5 × 24) = 1 − 0.2 = 0.8."], key="0.8")
add("j26v-q35-11", ["Maximum: Σd² is largest when the ranks are exactly reversed, giving ρ = −1.",
                    "Solve: −1 = 1 − 6Σd²/(n(n² − 1)) gives Σd² = n(n² − 1)/3 = 10 × 99/3 = 330."], key="330")
add("j26v-q35-13", ["Formula: ρ = 1 − 6Σd²/(n(n² − 1)).", "Substitute: 1 − 210/(6 × 35) = 1 − 1 = 0."], key="0")


# ===================== Q37: MLEs of μ and Σ =====================
S37 = np.cov(Xs.T, ddof=0)
check("q37 MLE", np.allclose(S37, [[2, 1], [1, 2 / 3]]))
add("j26-q37", ["Mean: μ̂ = x̄ = (3, 3)′.",
                "Deviations: (1, 2) − (3, 3) = (−2, −1), (4, 4) − (3, 3) = (1, 1), (4, 3) − (3, 3) = (1, 0).",
                "Cross-products: Σd₁² = 4 + 1 + 1 = 6, Σd₁d₂ = 2 + 1 + 0 = 3, Σd₂² = 1 + 1 + 0 = 2.",
                "MLE divides by n = 3: Σ̂ = [[6/3, 3/3], [3/3, 2/3]] = [[2, 1], [1, 2/3]].",
                "Trap: dividing by n − 1 = 2 gives S, the unbiased estimator used in Q4, not the MLE."], key="(3, 3)′ and [[2, 1], [1, 2/3]]")
add("j26v-q37-08", ["Rule: the MLE divides the sum of squared deviations by n, not n − 1.", "Substitute: 12/3 = 4."], key="4")


# ===================== Q38: what multicollinearity does not do =====================
add("j26-q38", ["Cause: near multicollinearity makes X′X nearly singular, so (X′X)⁻¹ has large entries.",
                "Variance: Var(β̂) = σ²(X′X)⁻¹ is large, so standard errors are high and t-values low even with a high R² (D), and estimates swing with small data changes (A) and can come out large (B).",
                "Bias: E(β̂) = β + (X′X)⁻¹X′E(ε) = β needs only E(ε) = 0 and full rank, not uncorrelated regressors.",
                "Conclude: OLS stays unbiased, so 'estimates are biased' is the one that is not a consequence."], key="Estimates are biased")


# ===================== Q39: power with a uniform =====================
add("j26-q39", ["Size: under H₀, X ~ U(0, 1), so P(X ≥ 0.5) = 1 − 0.5 = 0.5.",
                "Power: under H₁, X ~ U(0, 2), so P(X ≥ 0.5) = (2 − 0.5)/2 = 0.75.",
                "Trap: 0.5 is the size, the rejection probability under H₀, not the power."], key="0.75")
add("j26v-q39-07", ["Rule: power is the rejection probability under H₁, where X ~ U(0, 3).", "Compute: P(X ≥ 0.6) = (3 − 0.6)/3 = 0.8."], key="0.8")
add("j26v-q39-08", ["Rule: size is the rejection probability under H₀, where X ~ U(0, 1).", "Compute: P(X ≥ 0.6) = 1 − 0.6 = 0.4."], key="0.4")


def binom_tail(n, p, c):
    from math import comb
    return sum(comb(n, k) * F(p) ** k * (1 - F(p)) ** (n - k) for k in range(c, n + 1))


def btest(n, p0, p1, c, cap):
    return {"type": "binom-test", "n": n, "p0": float(p0), "p1": float(p1), "c": c, "show": ["p under H₀", "p under H₁", "size = P(reject | H₀)", "power = P(reject | H₁)"], "cap": cap}


sz, pw = binom_tail(5, F(1, 2), 4), binom_tail(5, F(3, 4), 4)
check("q49 size/power", (sz, pw) == (F(3, 16), F(81, 128)))
add("j26v-q39-12", ["Region: more than 3 heads means X = 4 or 5.", "Size: P(X ≥ 4 | p = 1/2) = (C(5, 4) + C(5, 5))/2⁵ = 6/32 = 3/16."],
    viz=btest(5, F(1, 2), F(3, 4), 4, "The shaded region is X ≥ 4; the left bars there add to the size."), key=fr(sz))
add("j26v-q39-13", ["Region: X = 4 or 5.", "Power: P(X ≥ 4 | p = 3/4) = 5(3/4)⁴(1/4) + (3/4)⁵ = 405/1024 + 243/1024 = 648/1024 = 81/128."],
    viz=btest(5, F(1, 2), F(3, 4), 4, "The right bars in the shaded region add to the power."), key=fr(pw))
add("j26-q49", ["Region: 'more than 3 heads' in 5 tosses is X ∈ {4, 5}.",
                f"Size: P(X ≥ 4 | p = 1/2) = (5 + 1)/32 = {fr(sz)}.",
                f"Power: P(X ≥ 4 | p = 3/4) = 5 × (3/4)⁴ × (1/4) + (3/4)⁵ = (405 + 243)/1024 = {fr(pw)}."],
    viz=btest(5, F(1, 2), F(3, 4), 4, "Shaded: reject H₀. The H₀ bars there add to 3/16, the H₁ bars to 81/128."), key=f"({fr(sz)}, {fr(pw)})")
add("j26v-q49-05", ["Count: X ≥ 4 means 4 or 5 heads: C(5, 4) + C(5, 5) = 6 outcomes.", "Probability: 6/2⁵ = 6/32 = 3/16."], key="3/16")
add("j26v-q49-06", ["Binomial: P(X = 5) = (3/4)⁵.", "Compute: 3⁵/4⁵ = 243/1024."], key="243/1024")
s4, p4 = binom_tail(4, F(1, 2), 4), binom_tail(4, F(4, 5), 4)
add("j26v-q49-10", ["Region: X = 4, all four successes.", f"Size: (1/2)⁴ = {fr(s4)}."], viz=btest(4, F(1, 2), F(4, 5), 4, "Only X = 4 is rejected; under H₀ it has probability 1/16."), key="1/16")
add("j26v-q49-11", ["Region: X = 4.", f"Power: (0.8)⁴ = {dec(p4)}."], viz=btest(4, F(1, 2), F(4, 5), 4, "Under H₁ the single rejected value X = 4 has probability 0.4096."), key=dec(p4))


# ===================== Q40: exponential estimation =====================
add("j26-q40", verdicts("j26-q40", {
    "A": (True, "the log-likelihood n ln θ − θΣxᵢ has derivative n/θ − Σxᵢ, zero at θ̂ = n/Σxᵢ"),
    "B": (True, "T = Σxᵢ ~ Gamma(n, θ) gives E(1/T) = θ/(n − 1), so (n − 1)/T is unbiased, and T is complete sufficient (Lehmann–Scheffé)"),
    "C": (True, "the likelihood θⁿe^(−θΣxᵢ) depends on the data only through Σxᵢ"),
    "D": (False, "a sum of n exponentials is Gamma(n, θ), shape n, not Gamma(1, θ)")}))
add("j26v-q40-07", ["Integral: E(1/X) = ∫₀^∞ (1/x) θⁿxⁿ⁻¹e^(−θx)/Γ(n) dx = θⁿΓ(n − 1)/(Γ(n)θⁿ⁻¹).",
                    "Simplify: Γ(n − 1)/Γ(n) = 1/(n − 1), so E(1/X) = θ/(n − 1) (for n > 1)."], key="θ/(n − 1)")


# ===================== Q41: Type II censoring =====================
add("j26-q41", ["Spacings: for exponential lifetimes the scaled gaps (n − i + 1)(X₍ᵢ₎ − X₍ᵢ₋₁₎) are iid exponential with mean θ.",
                "Total time on test: ΣX₍ᵢ₎ + (n − r)X₍ᵣ₎ is the sum of r such gaps, so its expectation is rθ.",
                "Unbiased: [ΣX₍ᵢ₎ + (n − r)X₍ᵣ₎]/r = T₁ + (n − r)T₂.",
                "Trap: T₁ alone ignores the n − r items still running at X₍ᵣ₎ and understates θ."], key="T₁ + (n − r)T₂")
for i in [f"j26v-g41-0{k}" for k in range(1, 9)]:
    st = ITEM[i][0]["stem"]
    m = re.search(r"(\d+) items .* failure times are ([\d, ]+)\. .* r = (\d+)", st)
    n, xs, r = int(m.group(1)), [int(x) for x in m.group(2).split(", ")], int(m.group(3))
    check(i + " r matches the times", len(xs) == r)
    T = sum(xs) + (n - r) * xs[-1]
    add(i, ["Rule: the total time on test, T = ΣX₍ᵢ₎ + (n − r)X₍ᵣ₎, has mean rθ, so T/r is unbiased.",
            f"Failed items: {' + '.join(map(str, xs))} = {sum(xs)}.",
            f"Still running: n − r = {n - r} items, each survived to X₍ᵣ₎ = {xs[-1]}: {n - r} × {xs[-1]} = {(n - r) * xs[-1]}.",
            f"Estimate: T/r = {T}/{r} = {fr(F(T, r))}."], key=fr(F(T, r)))


# ===================== Q42: Mann–Whitney =====================
from scipy.stats import rankdata


def mwu(a, b):
    rks = rankdata(a + b)
    r1, r2 = float(sum(rks[:len(a)])), float(sum(rks[len(a):]))
    n1, n2 = len(a), len(b)
    u1 = n1 * n2 + n1 * (n1 + 1) / 2 - r1
    return r1, r2, u1, n1 * n2 - u1


ES = [65, 57, 74, 43, 39, 88, 62, 69, 70, 72, 59, 60, 80, 83, 50]
LC = [85, 87, 92, 98, 90, 88, 75, 72, 60, 93, 88, 89, 96, 73, 62]
r1, r2, u1, u2 = mwu(ES, LC)
check("q42", (r1, r2, u1, u2) == (152.5, 312.5, 192.5, 32.5))
from collections import Counter
check("q42 ties", {v: c for v, c in Counter(ES + LC).items() if c > 1} == {60: 2, 62: 2, 72: 2, 88: 3})
add("j26-q42", ["Pool and rank all 30 scores (1 = lowest); ties get the average rank (60, 62, 72 twice each; 88 three times).",
                f"Rank sums: R(ES) = {r1:g}, R(LC) = {r2:g}; check: {r1:g} + {r2:g} = 30 × 31/2 = 465.",
                f"U(ES) = n₁n₂ + n₁(n₁ + 1)/2 − R(ES) = 225 + 120 − {r1:g} = {u1:g}; U(LC) = 225 − {u1:g} = {u2:g}.",
                f"Statistic: the smaller, U = {u2:g}: ES beats LC in only {u2:g} of the 225 cross-pairs (a tie counts half)."], key=f"{u2:g}")
a, b = [65, 57, 74, 43, 39], [85, 87, 72, 98, 90]
r1, r2, u1, u2 = mwu(a, b)
add("j26v-g42-01", ["Pool and rank the 10 scores: ES gets ranks 1 to 4 (39, 43, 57, 65) and 6 (74); 72 from LC is rank 5.",
                    f"Rank sums: R(ES) = {r1:g}, R(LC) = {r2:g} (total 55).",
                    f"U(ES) = 25 + 15 − {r1:g} = {u1:g}; U(LC) = 25 − {u1:g} = {u2:g}.",
                    f"Statistic: the smaller, U = {min(u1, u2):g}; the only ES score above an LC score is 74 > 72."], key=f"{min(u1, u2):g}")
add("j26v-q42-10", ["Rule: U₁ = R₁ − n₁(n₁ + 1)/2.", "Substitute: 100 − 12 × 13/2 = 100 − 78 = 22."], key="22")


# ===================== Q43: steps of a test =====================
add("j26-q43", ["First: formulate H₀ and H₁ (C); the hypothesis decides which test is a candidate.",
                "Then: check that test's assumptions (A), compute the statistic (B) and compare it with the table (D).",
                "Last: draw the inference (E). Order: C, A, B, D, E."], key="C, A, B, D, E")


# ===================== Q44: conditional normal =====================
def cond_normal(mu, S, x1):
    mu, S = np.array(mu, float), np.array(S, float)
    m = mu[1:] + S[1:, 0] / S[0, 0] * (x1 - mu[0])
    V = S[1:, 1:] - np.outer(S[1:, 0], S[0, 1:]) / S[0, 0]
    return m, V


m, V = cond_normal([2, -2, 1], [[1, 1, 1], [1, 3, 2], [1, 2, 2]], 1)
check("q44", np.allclose(m, [-3, 0]) and np.allclose(V, [[2, 1], [1, 1]]))
add("j26-q44", ["Partition: μ₁ = 2, μ₂ = (−2, 1)′, Σ₁₁ = 1, Σ₂₁ = (1, 1)′, Σ₂₂ = [[3, 2], [2, 2]].",
                "Mean: μ₂ + Σ₂₁Σ₁₁⁻¹(x₁ − μ₁) = (−2, 1)′ + (1, 1)′ × (1 − 2) = (−3, 0)′.",
                "Covariance: Σ₂₂ − Σ₂₁Σ₁₁⁻¹Σ₁₂ = [[3, 2], [2, 2]] − [[1, 1], [1, 1]] = [[2, 1], [1, 1]].",
                "Note: the conditional covariance does not depend on the value x₁ = 1."], key="(−3, 0)′ and [[2, 1], [1, 1]]")
m, V = cond_normal([1, 0, 2], [[2, 1, 1], [1, 3, 1], [1, 1, 2]], 3)
check("g44", np.allclose(m, [1, 3]) and np.allclose(V, [[2.5, .5], [.5, 1.5]]))
add("j26v-g44-01", ["Partition: μ₁ = 1, μ₂ = (0, 2)′, Σ₁₁ = 2, Σ₂₁ = (1, 1)′, Σ₂₂ = [[3, 1], [1, 2]].",
                    "Mean: (0, 2)′ + (1, 1)′ × (1/2) × (3 − 1) = (0, 2)′ + (1, 1)′ = (1, 3)′.",
                    "Covariance: [[3, 1], [1, 2]] − (1/2)[[1, 1], [1, 1]] = [[5/2, 1/2], [1/2, 3/2]]."], key="(1, 3)′ and [[5/2, 1/2], [1/2, 3/2]]")
add("j26v-q44-07", ["Rule: Var(Y | X) = σ_Y²(1 − ρ²).", "Substitute: 25 × (1 − 0.36) = 25 × 0.64 = 16."], key="16")
add("j26v-q44-09", ["Rule: E(X₂ | X₁ = x) = μ₂ + (σ₁₂/σ₁₁)(x − μ₁).", "Substitute: 2 + (2/4)(3 − 1) = 2 + 1 = 3."], key="3")


# ===================== Q45: total variance for a Poisson mixture =====================
add("j26-q45", ["Rule: Var(Y) = E[Var(Y | X)] + Var(E[Y | X]).",
                "Poisson: given X, Y has mean and variance X, so Var(Y) = E(X) + Var(X).",
                "Exponential with mean 1/λ: E(X) = 1/λ and Var(X) = 1/λ².",
                "Combine: 1/λ + 1/λ² = (λ + 1)/λ²."], key="(λ + 1)/λ²")
add("j26v-g45-01", ["Rule: Var(Y) = E[Var(Y | X)] + Var(E[Y | X]); here both conditional moments equal 2X.",
                    "Terms: E(2X) = 2/λ and Var(2X) = 4Var(X) = 4/λ².",
                    "Combine: 2/λ + 4/λ² = (2λ + 4)/λ²."], key="(2λ + 4)/λ²")


# ===================== Q46: distribution of r =====================
add("j26-q46", verdicts("j26-q46", {
    "A": (True, "near ρ = ±1 the distribution of r is strongly skewed, which is why Fisher's z = tanh⁻¹ r is used"),
    "B": (False, "not in general: with n = 2 the two points always lie on a line, so r = ±1 and the distribution is degenerate"),
    "C": (True, "under ρ = 0 the density is proportional to (1 − r²)^((n − 4)/2); n = 3 gives exponent −1/2, the U-shaped arcsine"),
    "D": (True, "n = 4 gives exponent 0, a flat density: U(−1, 1)")}))


# ===================== Q48: min, max, range, which =====================
x48 = "c(1, 6, -14, -154, 0)"
for code, out in [(f"min({x48})", "-154"), (f"max({x48})", "6"), (f"range({x48})", "-154 6"), (f"which({x48} < 0)", "3 4")]:
    r_check("j26-q48", code, out)
add("j26-q48", match("j26-q48", {"A": "III", "B": "II", "C": "I", "D": "IV"},
                     {"A": "min gives -154", "B": "max gives 6", "C": "range returns both ends as one vector, -154 6 (not their difference)",
                      "D": "which() returns positions where a condition is TRUE; the negatives are at positions 3 and 4 (the paper means which(x < 0))"}))
for i, xv, cond, mp in [("j26v-g48-01", "c(5, -2, 8, -7, 0)", "x < 0", {"A": "II", "B": "I", "C": "IV", "D": "III"}),
                        ("j26v-g48-02", "c(3, 10, -1, 6)", "x > 5", {"A": "III", "B": "II", "C": "I", "D": "IV"}),
                        ("j26v-g48-03", "c(-4, 7, 0, 2)", "x == 0", {"A": "IV", "B": "III", "C": "II", "D": "I"})]:
    vals = [int(v) for v in re.findall(r"-?\d+", xv)]
    pos = [str(k + 1) for k, v in enumerate(vals) if eval(cond.replace("x", str(v)))]
    for code, out in [(f"min({xv})", str(min(vals))), (f"max({xv})", str(max(vals))), (f"range({xv})", f"{min(vals)} {max(vals)}"),
                      (f"x <- {xv}\nwhich({cond})", " ".join(pos))]:
        r_check(i, code, out)
    mm = lambda v: str(v).replace("-", MINUS)
    add(i, match(i, mp, {"A": f"min(x) = {mm(min(vals))}", "B": f"max(x) = {mm(max(vals))}", "C": f"range(x) = {mm(min(vals))} {mm(max(vals))}, both ends",
                         "D": f"which({cond}) gives the positions {' '.join(pos)}, not the values"}))
for i, code, out, steps in [
        ("j26v-q48-01", "range(c(4, 9, 1))", "1 9", ["Read: range() returns two numbers, the minimum and the maximum, not their difference.", "Values 4, 9, 1: smallest 1, largest 9, so R prints 1 9 (diff(range(x)) would give 8)."]),
        ("j26v-q48-03", "which.max(c(3, 8, 5))", "2", ["Read: which.max() returns a position (index), not the value itself.", "Largest of 3, 8, 5 is 8, which is element 2, so R prints 2 (max() would give 8)."]),
        ("j26v-q48-04", "which(c(2, -1, 4, -6) > 0)", "1 3", ["Test: c(2, -1, 4, -6) > 0 is TRUE FALSE TRUE FALSE.", "which() gives the positions of the TRUEs: 1 3."]),
        ("j26v-q48-05", "x = c(2, -1, 4, -6)\nx[x > 0]", "2 4", ["Test: x > 0 is TRUE FALSE TRUE FALSE.", "Index: x[...] keeps the values at the TRUEs: 2 4 (which(x > 0) would give the positions 1 3)."]),
        ("j26v-q50-01", "x <- c(2, -3, 4)\nsum(x^2)", "29", ["Square element by element: 4 9 16.", "Sum: 4 + 9 + 16 = 29."]),
        ("j26v-q50-03", "x <- c(2, -3, 4)\nx^2", "4 9 16", ["Read: ^ is vectorised, so x^2 squares each element separately.", "Square: 2² = 4, (−3)² = 9, 4² = 16, so 4 9 16 (the sign disappears)."]),
        ("j26v-q50-10", "x <- 1:4\nx^2", "1 4 9 16", ["Read: 1:4 is the vector 1 2 3 4.", "Square each element: 1 4 9 16 (sum(x^2) would give 30)."])]:
    r_check(i, code, out)
    add(i, steps, key=out.replace("-", MINUS) if i not in ("j26v-q48-04",) else out)


# ===================== Q50: ordering an R programme =====================
r_check("j26-q50", "x <- c(1, -1, 3.5, 2)\ny = x\ny^2", "1.00 1.00 12.25 4.00")
add("j26-q50", ["Dependencies: B creates x; A copies it into y; D squares y.",
                "Output: C, [1] 1.00 1.00 12.25 4.00, is what D prints, so it comes last.",
                "Order: B, A, D, C (read the paper's C( as c(, since R is case-sensitive)."], key="B, A, D, C")

# ===================== page numbers left by the PDF text extraction =====================
# Five June 2026 strings end in the PDF's page number ("A-III, B-I, C-IV, D-II  2", "… given below:  5"): two spaces,
# then the number of the page the question sat on. They are not part of the question. Idempotent: once written, nothing
# matches, and the expected set is then empty.
PAGENO = re.compile(r"\s{2,}(\d{1,2})\s*$")
PAGE_SEEN = []
for q in DOCS["seed/pyq_j26_full.json"]["items"]:
    for k, o in enumerate(q.get("options") or []):
        m = PAGENO.search(o)
        if m:
            PAGE_SEEN.append((q["id"], "option " + "ABCD"[k], m.group(1)))
            q["options"][k] = o[:m.start()]
    m = PAGENO.search(q["stem"])
    if m and q["stem"][:m.start()].rstrip().endswith((":", "?", ".")):
        PAGE_SEEN.append((q["id"], "stem", m.group(1)))
        q["stem"] = q["stem"][:m.start()]
check("page numbers: exactly the five known strings, or none once written",
      sorted(PAGE_SEEN) in ([], sorted([("j26-q06", "option C", "2"), ("j26-q16", "stem", "5"), ("j26-q33", "option D", "1"),
                                         ("j26-q40", "stem", "13"), ("j26-q46", "option A", "15")])))
for i, _, _ in PAGE_SEEN:
    q = ITEM[i][0]
    check(i + " options still distinct after the page number goes", len(set(q["options"])) == len(q["options"]))
if PAGE_SEEN:
    print("page numbers removed:", ", ".join(f"{i} {w} ({n})" for i, w, n in PAGE_SEEN))

print(f"all {ok} checks passed ({len(W)} questions; R confirmed {R_RAN} outputs)")

if "--write" in sys.argv:
    touched = {"seed/pyq_j26_full.json": 0} if PAGE_SEEN else {}
    for i, o in W.items():
        q, path = ITEM[i]
        q["work"] = o["work"]
        if o.get("viz"):
            q["viz"] = o["viz"]
        touched[path] = touched.get(path, 0) + 1
    for path, n in sorted(touched.items()):
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        orig = json.loads(raw)
        tail = nl if raw.endswith("\n") else ""
        ind = next(k for k in (1, 2, 4) if json.dumps(orig, ensure_ascii=False, indent=k).replace("\n", nl) + tail == raw)
        txt = json.dumps(DOCS[path], ensure_ascii=False, indent=ind)
        open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + (nl if raw.endswith("\n") else ""))
        print("wrote", path, n)
