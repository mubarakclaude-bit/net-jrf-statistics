"""Worked steps and charts for the statistical-inference and regression questions of the second June 2026 set
(identified by official question ID) and their variants:
  seed/inference_pyq_j26_rs.json, seed/inference_j26rs_pyq_variants.json,
  seed/regression_pyq_j26_rs.json, seed/regression_j26rs_pyq_variants.json.

Every question is parsed for its own numbers or statements and solved here: exact fractions for moments, SPRT
boundaries, OLS bias, adjusted R², residual moments and the Durbin–Watson statistic; the order condition for
identification; a statement-by-statement verdict, with its reason, for the conceptual items (unbiasedness, pivots,
Rao–Blackwell, UMVUE targets, whose probabilities are also checked numerically with scipy). The result must match
the answer key before anything is written. The steps (`work`) and the chart (`viz`, drawn by src/30-viz.js) are
generated from that computation. The variants keep their existing explanations, which already carry the summary
and the traps; the source questions lose only the "Working:" sentence, which the steps replace.

  python verify_ir_worked.py           check only (exit 1 on any mismatch)
  python verify_ir_worked.py --write   check, then write into the four seed files
"""
import json
import math
import re
import sys
from fractions import Fraction as F

from scipy import stats

MINUS = "−"
ok = 0
out = {}


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


def fmt(x):
    x = F(x)
    s = MINUS if x < 0 else ""
    x = abs(x)
    for k in range(7):
        if (x * 10 ** k).denominator == 1:
            n = str((x * 10 ** k).numerator)
            if k:
                n = n.rjust(k + 1, "0")
                n = n[:-k] + "." + n[-k:]
            return s + n
    return s + f"{x.numerator}/{x.denominator}"


def fr(x):
    """A fraction as the stems write it: 1/2, −3, 5/99."""
    x = F(x)
    return (MINUS if x < 0 else "") + (str(abs(x.numerator)) if x.denominator == 1 else f"{abs(x.numerator)}/{x.denominator}")


def ps(x, f=None):
    """A factor inside a product: negatives in brackets."""
    t = (f or fr)(x)
    return "(" + t + ")" if F(x) < 0 else t


def add(a, b, f=None):
    """a + b written with the sign of b: '1/2 − 1'."""
    f = f or fr
    return f"{f(a)} − {f(-F(b))}" if F(b) < 0 else f"{f(a)} + {f(b)}"


def lmul(c):
    """c times λ: 'λ', '2λ', '(2/3)λ', '0'."""
    c = F(c)
    return "0" if c == 0 else "λ" if c == 1 else (fr(c) + "λ" if c.denominator == 1 else "(" + fr(c) + ")λ")


def num(s):
    s = s.strip().replace(MINUS, "-").replace("(", "").replace(")", "")
    if s in ("", "+"):
        return F(1)
    if s == "-":
        return F(-1)
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return F(s)
    m = re.fullmatch(r"(-?\d+)/(\d+)", s)
    return F(int(m.group(1)), int(m.group(2))) if m else None


def keyed(q):
    return q["options"]["ABCD".index(q["answer"])]


def letters(opt):
    """'A, B only' -> {'A','B'}; 'A, B, C, D' -> all four; 'B only' -> {'B'}."""
    return set(re.findall(r"[ABCD]", opt.replace("only", "")))


def statements(stem):
    body = stem.split("Choose the correct answer")[0]
    parts = re.split(r"\s([ABCD])\.\s", " " + body.split("Consider", 1)[-1] if "Consider" in body else " " + body)
    return {parts[i]: parts[i + 1].strip().rstrip(".") for i in range(1, len(parts) - 1, 2)}


def verdict_work(verdicts):
    return [f"{L}: {why}; so {L} is {'true' if tv else 'false'}." for L, (tv, why) in sorted(verdicts.items())]


def check_set(q, verdicts):
    true = {L for L, (tv, _) in verdicts.items() if tv}
    check(q["id"] + " true statements match key", true == letters(keyed(q)))


def strip_working(e):
    return re.sub(r"\s*Working: .*?(?=Source note:|Official answer:)", " ", e, flags=re.S).strip()


# ===================== inference =====================

def lin(expr):
    """'3/10X̄ + 7/10S²' -> (u, v) with expr = uX̄ + vS²; None if it is not of that shape."""
    e = expr.replace(" ", "").replace(MINUS, "-")
    terms = re.findall(r"([+-]?[\d./]*)(X̄|S²)", e)
    if not terms or "".join(a + b for a, b in terms) != e:
        return None
    u = v = F(0)
    for c, t in terms:
        c = num(c.replace("+", "")) if c not in ("", "+", "-") else (F(-1) if c == "-" else F(1))
        if t == "X̄":
            u += c
        else:
            v += c
    return u, v


def poisson_unbiased(q):
    vs, steps = {}, []
    for L, s in statements(q["stem"]).items():
        m = re.fullmatch(r"(.+?) is unbiased for (λ²?)", s)
        expr, target = m.group(1), m.group(2)
        if expr == "X̄²":
            vs[L] = (False, "E(X̄²) = Var(X̄) + [E(X̄)]² = λ/n + λ², which exceeds λ²")
            continue
        u, v = lin(expr)
        f = fmt if "." in expr else fr
        if expr == "X̄":
            why = "E(X̄) = λ, the Poisson mean"
        elif expr == "S²":
            why = "E(S²) = σ², and the Poisson variance is λ"
        else:
            why = f"E({expr}) = ({add(u, v, f)})λ = {lmul(u + v)}" if u and v else f"E({expr}) = {lmul(u + v)}"
        vs[L] = (u + v == 1, why)
    check_set(q, vs)
    work = ["Identify: for a Poisson distribution the mean and the variance are both λ, so E(X̄) = λ and E(S²) = λ.",
            "Rule: E(uX̄ + vS²) = (u + v)λ, which is unbiased exactly when u + v = 1; negative weights are allowed."]
    return work + verdict_work(vs)


def shifted_exp(q, lam=None):
    st = q["stem"]
    if lam is None:
        m = re.search(r"f\(x \| θ\) = (\(?[\d/]*\)?)e\^\(", st)
        lam = num(m.group(1)) if m.group(1) else F(1)
    r = 1 / lam
    vs = {}
    for L, s in statements(st).items():
        s = re.sub(r", where .*", "", s.replace("1 + θ", "θ + 1"))
        if m := re.fullmatch(r"X̄ₙ →[ᵖᴸ] θ(?: \+ (\S+))?", s):
            c = num(m.group(1)) if m.group(1) else F(0)
            vs[L] = (c == r, f"X̄ₙ → E(X) = θ + 1/λ = θ + {fr(r)} by the law of large numbers" + ("" if c == r else ", not " + s.split("→")[1][1:].strip()))
        elif m := re.fullmatch(r"V\(X̄ₙ\) = (.+)", s):
            t = m.group(1).replace(" ", "")
            if mm := re.fullmatch(r"(\d+)/\((\d*)n\)", t):
                val, pw = F(int(mm.group(1)), int(mm.group(2) or 1)), -1
            elif mm := re.fullmatch(r"(\d*)/n", t):
                val, pw = F(int(mm.group(1) or 1)), -1
            elif mm := re.fullmatch(r"\(?([\d/]*)\)?n", t):
                val, pw = num(mm.group(1)), 1
            else:
                raise SystemExit("V parse " + s)
            vs[L] = (pw == -1 and val == r * r, f"V(X̄ₙ) = Var(X)/n = (1/λ²)/n = {fr(r * r)}/n" + ("" if pw == -1 and val == r * r else ", which shrinks as n grows"))
        elif m := re.fullmatch(r"If Y = min\(X₁, …, Xₙ\), then f\(y\) = (\(?[\d/]*\)?)n e\^.*", s) or re.fullmatch(r"If Y = min\(X₁, X₂, …, Xₙ\) then f\(y\) = (\(?[\d/]*\)?)\s?n e\^.*", s):
            c = num(m.group(1)) if m.group(1) else F(1)
            vs[L] = (c == lam, f"P(Y > y) = P(all Xᵢ > y) = e^(−nλ(y − θ)), so Y − θ is exponential with rate nλ and f(y) = nλe^(−nλ(y − θ))")
        elif re.fullmatch(r"min\(X₁, …, Xₙ\) →ᵖ θ", s):
            vs[L] = (True, f"E(Y) − θ = 1/(nλ) → 0 and Var(Y) → 0, so the minimum → θ")
        elif m := re.fullmatch(r"E\[min\(X₁, …, Xₙ\)\] = θ(?: \+ (.+))?", s):
            t = (m.group(1) or "").replace(" ", "")
            if not t:
                val = F(0)
            elif mm := re.fullmatch(r"1/\((\d+)n\)", t):
                val = F(1, int(mm.group(1)))
            elif mm := re.fullmatch(r"(\d+)/n", t):
                val = F(int(mm.group(1)))
            vs[L] = (val == r, f"E(Y) = θ + 1/(nλ) = θ + {fr(r)}/n" + ("" if val == r else "; the minimum is biased upwards"))
        elif m := re.fullmatch(r"V\(X̄ₙ\) = n", s):
            pass
        else:
            raise SystemExit("unparsed 514 statement: " + s)
    check_set(q, vs)
    work = [f"Identify: X − θ is exponential with rate λ = {fr(lam)}, so E(X) = θ + 1/λ = θ + {fr(r)} and Var(X) = 1/λ² = {fr(r * r)}."]
    return work + verdict_work(vs), lam


SPRT_SRC = ["A: Wald's SPRT fixes both α and β in advance; fixing α and minimising β is the Neyman–Pearson fixed-sample idea; so A is false.",
            "B: both error probabilities are prefixed, through the boundaries A ≈ (1 − β)/α and B ≈ β/(1 − α); so B is true.",
            "C: sampling continues until the likelihood ratio leaves (B, A), so the sample size is a random variable; so C is true.",
            "D: under mild conditions the SPRT terminates with probability one; so D is true."]


def sprt(q):
    m = re.search(r"α = ([\d.]+) and type II error β = ([\d.]+)", q["stem"])
    a, b = F(m.group(1)), F(m.group(2))
    A, B = (1 - b) / a, b / (1 - a)
    upper = "upper boundary A" in q["stem"]
    ans = A if upper else B
    check(q["id"] + " SPRT boundary matches key", num(keyed(q)) == ans)
    w = [f"Identify: α = {fmt(a)}, β = {fmt(b)}; the test continues while B < L₁/L₀ < A.",
         "Rule (Wald): A ≈ (1 − β)/α and B ≈ β/(1 − α). Read A as power over size, B as missed detection over correct acceptance.",
         (f"Substitute: A ≈ (1 − {fmt(b)})/{fmt(a)} = {fmt(1 - b)}/{fmt(a)} = {fmt(A)}." if upper else
          f"Substitute: B ≈ {fmt(b)}/(1 − {fmt(a)}) = {fmt(b)}/{fmt(1 - a)} = {fmt(B)}."),
         f"Check: B = {fmt(B)} < 1 < A = {fmt(A)}, as the two boundaries must be."]
    return w, {"type": "sprt-bounds", "alpha": float(a), "beta": float(b),
               "cap": f"With α = {fmt(a)} and β = {fmt(b)}: accept H₁ once the likelihood ratio reaches A = {fmt(A)}, accept H₀ once it falls to B = {fmt(B)}, otherwise take another observation.",
               "show": ["A ≈ (1 − β)/α", "B ≈ β/(1 − α)"]}


RB = {
    "E(h | T) is unbiased for θ": lambda c: (True, "E[E(h | T)] = E(h) = θ by iterated expectations"),
    "Var{E(h | T)} ≤ Var(h)": lambda c: (True, "Var(h) = Var{E(h | T)} + E{Var(h | T)}, and the last term is ≥ 0"),
    "E(h | T) is the unique UMVUE of θ": lambda c: (c, "uniqueness needs T complete as well as sufficient (Lehmann–Scheffé)" + ("; T is complete here" if c else ", which is not given")),
    "E(h | T) does not depend on θ": lambda c: (True, "T is sufficient, so the conditional distribution of the data given T is free of θ"),
    "E(h | T) is independent of θ": lambda c: (True, "T is sufficient, so the conditional distribution of the data given T is free of θ"),
    "Var{E(h | T)} < Var(h) always": lambda c: (False, "equality holds when h is already a function of T"),
    "If h is already a function of T, then E(h | T) = h": lambda c: (True, "conditioning on T leaves any function of T unchanged"),
    "Rao–Blackwellisation reduces variance only when T is complete": lambda c: (False, "the variance reduction needs only sufficiency; completeness is for uniqueness"),
    "E(h | U) is an estimator for every statistic U": lambda c: (False, "unless U is sufficient, E(h | U) can depend on θ and is then not a statistic"),
    "MSE{E(h | T)} ≤ MSE(h)": lambda c: (True, "conditioning keeps the bias and does not raise the variance"),
    "E(h | T) has a smaller bias than h": lambda c: (False, "E[E(h | T)] = E(h), so the bias is exactly the same"),
}


def rao_blackwell(q):
    complete = "T is also complete" in q["stem"]
    vs = {}
    for L, s in statements(q["stem"]).items():
        s = re.sub(r"E\(h\|T\)", "E(h | T)", s).replace("Var{E(h|T)}", "Var{E(h | T)}")
        vs[L] = RB[s](complete)
    check_set(q, vs)
    work = ["Rule (Rao–Blackwell): for sufficient T, E(h | T) is a statistic, has the same expectation as h and no larger variance.",
            "Rule (Lehmann–Scheffé): if T is also complete, E(h | T) is the unique UMVUE." + (" Here T is complete." if complete else " Completeness is not given here.")]
    return work + verdict_work(vs)


# UMVUE targets: (event, distribution with the parameter at a test value, E(T) as the key prints it, that value as a function)
UM = {
    "01": ("X₁ > c", "exponential with mean θ", lambda: stats.expon(scale=2).sf(1.5), "e^(−c/θ)", lambda: math.exp(-1.5 / 2)),
    "02": ("X₁ ≤ c", "exponential with rate λ", lambda: stats.expon(scale=1 / 0.7).cdf(1.5), "1 − e^(−λc)", lambda: 1 - math.exp(-0.7 * 1.5)),
    "03": ("X₁ = 0", "Poisson(λ)", lambda: stats.poisson(1.3).pmf(0), "e^(−λ)", lambda: math.exp(-1.3)),
    "04": ("X₁ = 1", "Poisson(λ)", lambda: stats.poisson(1.3).pmf(1), "λe^(−λ)", lambda: 1.3 * math.exp(-1.3)),
    "05": ("X₁ = X₂ = 1", "Bernoulli(p)", lambda: stats.bernoulli(0.3).pmf(1) ** 2, "p²", lambda: 0.3 ** 2),
    "06": ("X₁ = 0", "Binomial(m, p)", lambda: stats.binom(4, 0.3).pmf(0), "(1 − p)^m", lambda: 0.7 ** 4),
    "07": ("X₁ ≤ c", "N(μ, 1)", lambda: stats.norm(0.4, 1).cdf(1.1), "Φ(c − μ)", lambda: stats.norm.cdf(1.1 - 0.4)),
    "08": ("X₁ ≤ c", "Uniform(0, θ)", lambda: stats.uniform(0, 3).cdf(1.2), "c/θ", lambda: 1.2 / 3),
    "09": ("X₁ = 0", "geometric with P(X = x) = p(1 − p)^x", lambda: stats.geom(0.35, loc=-1).pmf(0), "p", lambda: 0.35),
    "10": ("X₁ ≥ 1", "Poisson(λ)", lambda: stats.poisson(1.3).sf(0), "1 − e^(−λ)", lambda: 1 - math.exp(-1.3)),
}


def umvue(q, k):
    ev, dist, p_true, key_txt, p_key = UM[k]
    check(q["id"] + " UMVUE target is the keyed option", keyed(q) == key_txt)
    check(q["id"] + " E(T) equals the keyed expression (numerically)", abs(p_true() - p_key()) < 1e-12)
    suff = "S = max(X₁, …, Xₙ)" if "Uniform" in dist else "S = ΣXᵢ"
    T = "T = X₁X₂" if k == "05" else f"T = 1 if {ev}"
    return [f"Identify: {T} is built from the first observation(s) only, and {suff} is complete and sufficient for the {dist} family.",
            f"Expectation: an indicator's mean is a probability, so E(T) = P({ev}) = {key_txt}." if k != "05" else
            "Expectation: X₁X₂ is 1 only when both are 1, so E(T) = P(X₁ = 1)P(X₂ = 1) = p².",
            f"Rule: Rao–Blackwell keeps that expectation; Lehmann–Scheffé makes E[T | S] the unique UMVUE of {key_txt}."]


PIV = {
    "01": ["Distribution: (X̄ − μ)/(S/√n) ~ t with n − 1 df, whatever μ and σ are.",
           "Unknowns: only μ; σ was replaced by S, so σ² need not be known.", "Conclude: a pivot for μ when σ² is unknown."],
    "02": ["Distribution: Σ(Xᵢ − μ)²/σ² ~ χ² with n df, free of the parameters.",
           "Unknowns: computing it needs μ, so it can only be inverted for σ² when μ is known.", "Conclude: a pivot for σ² when μ is known."],
    "03": ["Distribution: (n − 1)S²/σ² ~ χ² with n − 1 df, free of the parameters.",
           "Unknowns: only σ²; μ is replaced by X̄ inside S².", "Conclude: a pivot for σ² when μ is unknown."],
    "04": ["Distribution: X₍ₙ₎/θ is the maximum of n Uniform(0, 1) variables, with cdf tⁿ on (0, 1), free of θ.",
           "Unknowns: only θ.", "Conclude: a pivot for θ, at any n."],
    "05": ["Distribution: 2λXᵢ ~ χ² with 2 df, so 2λΣXᵢ ~ χ² with 2n df, free of λ.",
           "Unknowns: only λ.", "Conclude: a pivot for λ, at any n."],
    "06": ["Distribution: ΣXᵢ/θ ~ Gamma(n, 1), free of θ.", "Unknowns: only θ.", "Conclude: a pivot for θ, at any n."],
    "07": ["Distribution: X̄ − μ ~ N(0, σ²/n), which still involves σ.",
           "Unknowns: σ is unknown, so the distribution is not known and no interval can be read off.", "Conclude: not a pivot."],
    "08": ["Distribution: with the pooled Sₚ the quantity is t with m + n − 2 df, free of every parameter.",
           "Unknowns: only μ₁ − μ₂; the common σ cancels.", "Conclude: a pivot for μ₁ − μ₂."],
    "09": ["Distribution: (S₁²/σ₁²)/(S₂²/σ₂²) ~ F with (m − 1, n − 1) df.",
           "Unknowns: σ₁ and σ₂ enter only through σ₁²/σ₂².", "Conclude: a pivot for the ratio σ₁²/σ₂²."],
    "10": ["Distribution: X₍₁₎ − θ is the minimum of n Exp(1) variables, Exp with rate n, free of θ.",
           "Unknowns: only θ.", "Conclude: a pivot for θ, at any n."],
}
PIV_KEY = {"01": "μ when σ² is unknown", "02": "σ² when μ is known", "03": "σ² when μ is unknown", "04": "θ", "05": "λ", "06": "θ",
           "07": "no parameter: its distribution depends on the unknown σ", "08": "μ₁ − μ₂", "09": "σ₁²/σ₂²", "10": "θ"}


IV = "inference"
IVS = json.load(open(f"seed/{IV}_j26rs_pyq_variants.json", encoding="utf-8"))
for q in IVS["items"]:
    fam, k = q["id"].split("-")[1], q["id"].split("-")[2]
    if fam == "id114545":
        out[q["id"]] = dict(work=poisson_unbiased(q))
    elif fam == "id114514":
        w, lam = shifted_exp(q)
        out[q["id"]] = dict(work=w, viz={"type": "shift-exp", "lam": float(lam), "n": 5, "show": ["E(X)", "Var(X)", "Var(X̄ₙ)", "E(min)"],
                                         "cap": f"Drawn for λ = {fr(lam)} and n = 5. X̄ₙ settles at the solid curve's mean, θ + {fr(1 / lam)}; the minimum piles up against θ."})
    elif fam == "id114538":
        out[q["id"]] = dict(work=umvue(q, k))
    elif fam == "id114552":
        w, v = sprt(q)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114543":
        out[q["id"]] = dict(work=rao_blackwell(q))
    elif fam == "id114536":
        check(q["id"] + " pivot answer is the keyed option", keyed(q) == PIV_KEY[k])
        out[q["id"]] = dict(work=["Rule: a pivot is a function of the data and the parameter whose distribution is completely known, and which contains no other unknown."] + PIV[k])
check("all 60 inference variants worked", sum(1 for q in IVS["items"] if q["id"] in out) == 60)

ISRC = json.load(open(f"seed/{IV}_pyq_j26_rs.json", encoding="utf-8"))
isrc = {q["id"]: q for q in ISRC["items"]}
q = isrc["j26-id114514"]
w, _ = shifted_exp(q, F(1))
out[q["id"]] = dict(work=w, viz={"type": "shift-exp", "lam": 1.0, "n": 5, "show": ["E(X)", "Var(X)", "Var(X̄ₙ)", "E(min)"],
                                 "cap": "Drawn for n = 5. X̄ₙ settles at the solid curve's mean, θ + 1, not at θ; the minimum piles up against θ."})
q = isrc["j26-id114536"]
check("536 key", keyed(q) == "μ when σ² is known")
out[q["id"]] = dict(work=["Rule: a pivot is a function of the data and the parameter whose distribution is completely known, and which contains no other unknown.",
                          "Distribution: (X̄ − μ)/(σ/√n) ~ N(0, 1), whatever μ is.",
                          "Unknowns: it contains σ as well as μ, so it can be inverted for μ only when σ (and so σ²) is known.",
                          "Conclude: a pivot for μ when σ² is known; with σ unknown, replace σ by S and use the t pivot."])
q = isrc["j26-id114538"]
check("538 key", keyed(q) == "e^(−x₀/θ)" and abs(stats.expon(scale=2).sf(1.5) - math.exp(-1.5 / 2)) < 1e-12)
out[q["id"]] = dict(work=["Identify: T(X₁) = 1 if X₁ > x₀ uses one observation; T_S = ΣXᵢ is complete and sufficient for the exponential family with mean θ.",
                          "Expectation: an indicator's mean is a probability, so E[T(X₁)] = P(X₁ > x₀) = e^(−x₀/θ).",
                          "Rule: Rao–Blackwell keeps that expectation; Lehmann–Scheffé makes E[T(X₁) | T_S] the unique UMVUE of e^(−x₀/θ)."])
q = isrc["j26-id114543"]
out[q["id"]] = dict(work=rao_blackwell(q))
q = isrc["j26-id114545"]
q545 = dict(q, stem=q["stem"].replace("Consider the following statements:", "Consider the statements:").replace(" B S²", " B. S²"))
out[q["id"]] = dict(work=poisson_unbiased(q545))
q = isrc["j26-id114552"]
check("552 key", letters(keyed(q)) == {"B", "C", "D"})
out[q["id"]] = dict(work=["Rule: Wald's SPRT computes the likelihood ratio L₁/L₀ after each observation and stops the first time it leaves (B, A)."] + SPRT_SRC,
                    viz={"type": "sprt-bounds", "alpha": 0.05, "beta": 0.1, "show": ["A ≈ (1 − β)/α", "B ≈ β/(1 − α)"],
                         "cap": "Both boundaries come from the two prefixed error rates (drawn for α = 0.05, β = 0.1). The number of observations before the ratio leaves the band is random."})


# ===================== regression =====================

def m2(s):
    return [[num(x) for x in r.split(",")] for r in re.findall(r"\[([^\[\]]+)\]", s)]


def vec(s):
    return tuple(num(x) for x in s.strip("()′").split(","))


def inv2(M):
    (a, b), (c, d) = M
    det = a * d - b * c
    return [[d / det, -b / det], [-c / det, a / det]], det


def mv(M, v):
    return tuple(sum(M[i][j] * v[j] for j in range(2)) for i in range(2))


def vstr(v):
    return "(" + ", ".join(fr(x) for x in v) + ")′"


def ols_bias(q):
    st = q["stem"]
    if "X′X = " in st:
        M = m2(re.search(r"X′X = (\[\[.*?\]\])", st).group(1))
        d = vec(re.search(r"δ = (\([^)]*\)′)", st).group(1))
        Mi, det = inv2(M)
        ans = mv(Mi, d)
        check(q["id"] + " (X′X)⁻¹δ matches key", vec(keyed(q)) == ans)
        traps = [o for o in q["options"] if vec(o) in (d, mv(M, d))]
        return ["Rule: b − β = (X′X)⁻¹X′y − β = (X′X)⁻¹X′u, so with X fixed E(b − β) = (X′X)⁻¹E(X′u) = (X′X)⁻¹δ.",
                f"Invert: det(X′X) = {ps(M[0][0])}×{ps(M[1][1])} − {ps(M[0][1])}×{ps(M[1][0])} = {fr(det)}, so (X′X)⁻¹ = [[{fr(Mi[0][0])}, {fr(Mi[0][1])}], [{fr(Mi[1][0])}, {fr(Mi[1][1])}]].",
                f"Multiply: (X′X)⁻¹δ = ({ps(Mi[0][0])}×{ps(d[0])} + {ps(Mi[0][1])}×{ps(d[1])}, {ps(Mi[1][0])}×{ps(d[0])} + {ps(Mi[1][1])}×{ps(d[1])})′ = {vstr(ans)}.",
                f"Check: X′X times {vstr(ans)} gives back δ = {vstr(d)}."]
    m = re.search(r"β₁ = (\S+), β₂ = (\S+) and.*Σx₁² = (\S+), Σx₁x₂ = (\S+), Σx₂² = (\S+)\)", st)
    b1, b2, s11, s12 = num(m.group(1).rstrip(",")), num(m.group(2)), num(m.group(3).rstrip(",")), num(m.group(4).rstrip(","))
    ans = b1 + b2 * s12 / s11
    check(q["id"] + " omitted-variable expectation matches key", num(keyed(q)) == ans)
    return ["Substitute the true model: b₁ = Σx₁y/Σx₁² = β₁ + β₂Σx₁x₂/Σx₁² + Σx₁u/Σx₁².",
            "Expect: E(Σx₁u) = 0 with x fixed, so E(b₁) = β₁ + β₂ × Σx₁x₂/Σx₁².",
            f"Substitute: E(b₁) = {fr(b1)} + {ps(b2)} × {ps(s12)}/{fr(s11)} = {add(b1, b2 * s12 / s11)} = {fr(ans)}.",
            "Read: the bias β₂Σx₁x₂/Σx₁² vanishes only if β₂ = 0 or x₁ and x₂ are orthogonal."]


def adj_r2(q, n=None, k=None, r2=None):
    if n is None:
        m = re.search(r"y is (\d+)×1 and X is \d+×(\d+).*R² = ([\d.]+)", q["stem"])
        n, k, r2 = int(m.group(1)), int(m.group(2)), F(m.group(3))
    ans = 1 - (1 - r2) * F(n - 1, n - k)
    kv = num(keyed(q))
    check(q["id"] + " adjusted R² matches key", abs(kv - ans) <= F(1, 2000) and min(abs(num(o) - ans) for o in q["options"]) == abs(kv - ans))
    work = [f"Identify: n = {n} observations, k = {k} columns of X (intercept included), R² = {fmt(r2)}.",
            "Rule: adjusted R² = 1 − (1 − R²)(n − 1)/(n − k), where n − 1 and n − k are the total and residual degrees of freedom.",
            f"Substitute: 1 − {fmt(1 - r2)} × {n - 1}/{n - k} = 1 − {float((1 - r2) * F(n - 1, n - k)):.4f} = {float(ans):.4f}" + (f" ≈ {float(ans):.3f}." if (ans * 1000).denominator != 1 else ".")]
    wrong = 1 - (1 - r2) * F(n - 1, n - k - 1)
    for o in q["options"]:
        if o != keyed(q) and abs(num(o) - wrong) <= F(1, 2000):
            work.append(f"Check: {o} would come from n − k − 1 = {n - k - 1}, which counts the intercept twice.")
    viz = {"type": "adj-r2", "r2": float(r2), "n": n, "k": k, "show": ["(n − 1)/(n − k)", "adjusted R²"],
           "cap": f"With R² fixed at {fmt(r2)} and n = {n}, adjusted R² falls as k grows; the dot is k = {k}."}
    return work, viz


def resid(q):
    st = q["stem"]
    n, k = map(int, re.search(r"order (\d+) × (\d+)", st).groups())
    s2 = num(re.search(r"σ² = (\S+?)\. With", st).group(1))
    h = re.search(r"h(ᵢᵢ|ᵢⱼ) = (\S+)", st)
    hv = num(h.group(2)) if h else None
    w = [f"Identify: n = {n}, k = {k}, σ² = {fr(s2)}.",
         "Rule: (Iₙ − P)X = 0, so e = (Iₙ − P)y = (Iₙ − P)u and E(ee′) = σ²(Iₙ − P), with tr(Iₙ − P) = n − k."]
    if "Then E(e′e) is" in st:
        ans = s2 * (n - k)
        w.append(f"Take the trace: E(e′e) = σ² tr(Iₙ − P) = {fr(s2)} × {n - k} = {fr(ans)}.")
    elif "E(e′e/n)" in st:
        ans = s2 * (n - k) / n
        w.append(f"Take the trace: E(e′e) = σ²(n − k) = {fr(s2 * (n - k))}; dividing by n = {n} gives {fr(ans)}, smaller than σ² because n − k < n.")
    elif "E(s²)" in st:
        ans = s2
        w.append(f"Take the trace: E(e′e) = σ²(n − k), so s² = e′e/(n − k) has E(s²) = σ² = {fr(ans)}: it is unbiased.")
    elif "Var(eᵢ)" in st:
        ans = s2 * (1 - hv)
        w.append(f"Diagonal: Var(eᵢ) = σ²(1 − hᵢᵢ) = {fr(s2)} × (1 − {fr(hv)}) = {fr(ans)}.")
    elif "Cov(eᵢ, eⱼ)" in st:
        ans = -s2 * hv
        w.append(f"Off-diagonal: Cov(eᵢ, eⱼ) = −σ²hᵢⱼ = −{fr(s2)} × {fr(hv)} = {fr(ans)}; residuals are correlated even though the errors are not.")
    elif "Var(ŷᵢ)" in st:
        ans = s2 * hv
        w[1] = "Rule: ŷ = Py = Xβ + Pu, so Var(ŷ) = σ²P, with diagonal σ²hᵢᵢ."
        w.append(f"Diagonal: Var(ŷᵢ) = σ²hᵢᵢ = {fr(s2)} × {fr(hv)} = {fr(ans)}.")
    check(q["id"] + " residual moment matches key", num(keyed(q)) == ans)
    return w, n, k


def proj(q):
    st = q["stem"]
    n, k = map(int, re.search(r"X is (\d+) × (\d+)", st).groups())
    w = [f"Identify: n = {n}, k = {k}. P = X(X′X)⁻¹X′ is symmetric and idempotent (P² = P): the orthogonal projection onto the column space of X.",
         "Rule: an idempotent matrix has eigenvalues 0 or 1 only, so its trace equals its rank; rank(P) = k and rank(Iₙ − P) = n − k."]
    if "tr(P) is" in st:
        ans = F(k)
        w.append(f"Conclude: tr(P) = k = {k}.")
    elif "tr(Iₙ − P) is" in st or "rank of Iₙ − P" in st:
        ans = F(n - k)
        w.append(f"Conclude: {'tr' if 'tr(' in st else 'rank'}(Iₙ − P) = n − k = {n} − {k} = {n - k}.")
    elif "eigenvalues of P that equal 1" in st:
        ans = F(k)
        w.append(f"Count: rank(P) = k = {k} eigenvalues equal 1 and the other n − k = {n - k} equal 0.")
    else:
        s2 = num(re.search(r"σ² = (\S+?)( and| is)", st).group(1))
        w.append("Rule: for y with mean Xβ and covariance σ²Iₙ, E(y′Ay) = σ²tr(A) + β′X′AXβ.")
        if "E[y′(Iₙ − P)y]" in st:
            ans = s2 * (n - k)
            w.append(f"Apply with A = Iₙ − P: (Iₙ − P)X = 0 kills the second term, so E = σ²(n − k) = {fr(s2)} × {n - k} = {fr(ans)}.")
        elif "E(y′Py)" in st:
            bb = num(re.search(r"β′X′Xβ = (\d+)", st).group(1))
            ans = s2 * k + bb
            w.append(f"Apply with A = P: PX = X, so E = σ²k + β′X′Xβ = {fr(s2)} × {k} + {fr(bb)} = {fr(ans)}.")
        elif "E[(Py)′(Iₙ − P)y]" in st:
            ans = F(0)
            w.append("Apply with A = P(Iₙ − P) = P − P² = 0: both terms vanish, so the expectation is 0; fitted values and residuals are orthogonal.")
    check(q["id"] + " projection quantity matches key", num(keyed(q)) == ans)
    return w, n, k


IDENT = {(True, True): "Both (i) and (ii) are identified", (True, False): "(i) is identified but (ii) is not",
         (False, True): "(ii) is identified but (i) is not", (False, False): "Both (i) and (ii) are unidentified"}


def ident(q):
    st = q["stem"]
    e1 = re.search(r"\(i\) (.*?) and \(ii\)|\(i\) (.*?); \(ii\)", st)
    e1 = e1.group(1) or e1.group(2)
    e2 = re.search(r"\(ii\) (.*?)(,| where)", st).group(1)
    sub = lambda e: {str("₀₁₂₃₄₅₆₇₈₉".index(c)) for c in re.findall(r"x([₀-₉])", e)}
    x1, x2 = sub(e1), sub(e2)
    allx = x1 | x2
    ex1, ex2 = sorted(allx - x1), sorted(allx - x2)
    idf = (len(ex1) >= 1, len(ex2) >= 1)
    check(q["id"] + " identification matches key", keyed(q) == IDENT[idf])
    xs = lambda s: ", ".join("x" + "₀₁₂₃₄"[int(i)] for i in s) if s else "none"
    cnt = lambda s: "exactly " if len(s) == 1 else "over-"
    return ["Rule (order condition): an equation must leave out at least as many exogenous variables as it has endogenous variables on its right side. Here that is 1 for each equation.",
            f"List: the exogenous variables in the system are {xs(sorted(allx))}.",
            f"(i) excludes {xs(ex1)}: " + (f"{cnt(ex1)}identified." if ex1 else "not identified."),
            f"(ii) excludes {xs(ex2)}: " + (f"{cnt(ex2)}identified." if ex2 else "not identified."),
            "Check (rank condition): with two equations and non-zero coefficients, an excluded variable that appears in the other equation also satisfies the rank condition."]


def dw(q):
    m = re.search(r"Σeₜ² [≈≃] ([−\d.]+) and Σeₜeₜ₋₁ [≈≃] ([−\d.]+)", q["stem"])
    s0, s1 = num(m.group(1)), num(m.group(2))
    r = s1 / s0
    d = 2 * (1 - r)
    kv = tuple(num(x) for x in keyed(q).split(","))
    check(q["id"] + " ρ̂ and d match key", kv == (r, d))
    w = ["Rule: regress each residual on the previous one, ρ̂ = Σeₜeₜ₋₁/Σeₜ²; for large n, d = Σ(eₜ − eₜ₋₁)²/Σeₜ² ≈ 2(1 − ρ̂).",
         f"Estimate: ρ̂ = {fmt(s1)}/{fmt(s0)} = {fmt(r)}.",
         f"Durbin–Watson: d ≈ 2(1 − ρ̂) = 2 × {fmt(1 - r)} = {fmt(d)}.",
         "Read: " + ("d < 2, positive autocorrelation." if r > 0 else "d > 2, negative autocorrelation." if r < 0 else "d = 2, none.")]
    for o in q["options"]:
        v = tuple(num(x) for x in o.split(","))
        if o != keyed(q) and v == (r, 2 * (1 + r)):
            w.append(f"Check: {o} uses 2(1 + ρ̂), which puts d on the wrong side of 2: " + ("positive ρ̂ must pull d below 2." if r > 0 else "negative ρ̂ must push d above 2."))
    viz = {"type": "dw", "rho": float(r), "show": ["ρ̂", "d ≈ 2(1 − ρ̂)"],
           "cap": f"ρ̂ = {fmt(r)} puts d at {fmt(d)}: " + ("left of 2, the positive-autocorrelation side." if r > 0 else "right of 2, the negative-autocorrelation side.")}
    return w, viz


RG = "regression"
RVS = json.load(open(f"seed/{RG}_j26rs_pyq_variants.json", encoding="utf-8"))
for q in RVS["items"]:
    fam = q["id"].split("-")[1]
    if fam == "id114556":
        out[q["id"]] = dict(work=ols_bias(q))
    elif fam == "id114558":
        w, v = adj_r2(q)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam in ("id114559", "id114561"):
        w, n, k = resid(q) if fam == "id114559" else proj(q)
        out[q["id"]] = dict(work=w, viz={"type": "projection", "n": n, "k": k, "show": ["tr(P) = rank(P) = k", "tr(Iₙ − P) = n − k"],
                                         "cap": f"P projects y onto the k = {k}-dimensional column space of X; the residual e is the perpendicular part, in the remaining n − k = {n - k} dimensions."})
    elif fam == "id114562":
        out[q["id"]] = dict(work=ident(q))
    elif fam == "id114563":
        w, v = dw(q)
        out[q["id"]] = dict(work=w, viz=v)
check("all 60 regression variants worked", sum(1 for q in RVS["items"] if q["id"] in out) == 60)

RSRC = json.load(open(f"seed/{RG}_pyq_j26_rs.json", encoding="utf-8"))
rsrc = {q["id"]: q for q in RSRC["items"]}
q = rsrc["j26-id114556"]
check("556 key", keyed(q) == "(X′X)⁻¹δ")
out[q["id"]] = dict(work=["Rule: b = (X′X)⁻¹X′y and y = Xβ + u, so b = β + (X′X)⁻¹X′u.",
                          "Error: b − β = (X′X)⁻¹X′u.",
                          "Expect: with X fixed, E(b − β) = (X′X)⁻¹E(X′u) = (X′X)⁻¹δ.",
                          "Read: OLS is unbiased only when δ = 0, that is, when the regressors are uncorrelated with the error."])
q = rsrc["j26-id114558"]
w, v = adj_r2(q, 50, 5, F("0.55"))
out[q["id"]] = dict(work=w, viz=v)
q = rsrc["j26-id114559"]
check("559 key", keyed(q) == "σ²(Iₙ − P)")
out[q["id"]] = dict(work=["Rule: Iₙ − P is the residual maker; (Iₙ − P)X = X − X(X′X)⁻¹X′X = 0.",
                          "So e = (Iₙ − P)(Xβ + u) = (Iₙ − P)u: Xβ drops out.",
                          "Expect: E(ee′) = (Iₙ − P)E(uu′)(Iₙ − P)′ = σ²(Iₙ − P)(Iₙ − P)′.",
                          "Simplify: Iₙ − P is symmetric and idempotent, so (Iₙ − P)(Iₙ − P)′ = Iₙ − P and E(ee′) = σ²(Iₙ − P)."],
                    viz={"type": "projection", "n": 20, "k": 3, "show": ["tr(Iₙ − P) = n − k"],
                         "cap": "The residual e is the part of y perpendicular to the column space of X; Iₙ − P removes Xβ entirely (drawn for n = 20, k = 3)."})
q = rsrc["j26-id114561"]
check("561 key", keyed(q) == "0")
out[q["id"]] = dict(work=["Identify: Cy = ŷ (fitted values) and (Iₙ − C)y = e (residuals), with E(yy′) = σ²Iₙ + Xββ′X′.",
                          "Expand: E[Cy y′(Iₙ − C)′] = C(σ²Iₙ + Xββ′X′)(Iₙ − C) = σ²C(Iₙ − C) + CXββ′X′(Iₙ − C).",
                          "First term: C is idempotent, so C(Iₙ − C) = C − C² = 0.",
                          "Second term: X′(Iₙ − C) = 0, so it vanishes too: the expectation is 0."],
                    viz={"type": "projection", "n": 20, "k": 3, "show": ["tr(P) = rank(P) = k", "tr(Iₙ − P) = n − k"],
                         "cap": "Fitted values lie in the column space of X and residuals are perpendicular to it, so their cross-moment is zero (drawn for n = 20, k = 3)."})
q = rsrc["j26-id114562"]
out[q["id"]] = dict(work=ident(q))
q = rsrc["j26-id114563"]
w, v = dw(q)
out[q["id"]] = dict(work=w, viz=v)

print(f"all {ok} checks passed ({len(out)} questions)")

if "--write" in sys.argv:
    for path, doc, variant in [(f"seed/{IV}_j26rs_pyq_variants.json", IVS, True), (f"seed/{IV}_pyq_j26_rs.json", ISRC, False),
                               (f"seed/{RG}_j26rs_pyq_variants.json", RVS, True), (f"seed/{RG}_pyq_j26_rs.json", RSRC, False)]:
        n = 0
        for q in doc["items"]:
            o = out.get(q["id"])
            if not o:
                continue
            w = o["work"]
            if variant and "Trap:" in q.get("explanation", ""):
                # a Check that names a wrong option repeats the variant's own Trap sentence
                w = [x for x in w if not any(x.startswith("Check: " + opt + " ") for opt in q["options"])]
            q["work"] = w
            if o.get("viz"):
                q["viz"] = o["viz"]
            if not variant:
                q["explanation"] = strip_working(q["explanation"])
            n += 1
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        txt = json.dumps(doc, ensure_ascii=False, indent=1)
        open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + (nl if raw.endswith("\n") else ""))
        print("wrote", path, n)
