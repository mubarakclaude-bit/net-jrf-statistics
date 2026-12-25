"""Worked steps and charts for the remaining modules of the second June 2026 set (identified by official question ID):
maths, design, sampling, official statistics, nonparametric methods and R programming, sources and variants:
  seed/<module>_pyq_j26_rs.json and seed/<module>_j26rs_pyq_variants.json for those six modules.

Every computed question is parsed for its own numbers and solved here with exact fractions: extreme values of
B^(quadratic), cubic critical points and their second derivatives, Rolle's c, a piecewise function at its join,
functions of an eigenvalue; ANOVA mean squares and F, RBD error mean square, |NN′| of a BIBD, factorial error df;
Neyman allocation and Lahiri's selection probability. Matching and ordering questions are solved from the pairs and
years their own explanations state, and the shortest set of sure facts that singles out the keyed option is found.
The R outputs are confirmed by running each snippet with Rscript when it is installed. Every result must match the
answer key before anything is written. The steps (`work`) and the chart (`viz`, drawn by src/30-viz.js) are
generated from that computation. Variants keep their explanations (a few typographic slips are mended); the source
questions lose only the "Working:" sentence, which the steps replace. Statement variants whose explanations already
give a reason for every statement are left as they are.

  python verify_rest_worked.py           check only (exit 1 on any mismatch)
  python verify_rest_worked.py --write   check, then write into the twelve seed files
"""
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction as F

MINUS = "−"
SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
ok = 0
out = {}
fixes = {}


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


def fr(x):
    x = F(x)
    return (MINUS if x < 0 else "") + (str(abs(x.numerator)) if x.denominator == 1 else f"{abs(x.numerator)}/{x.denominator}")


def dec(x, nd=4):
    """A terminating value as a decimal (0.4, 43.75), otherwise a fraction."""
    x = F(x)
    if (x * 10 ** nd).denominator == 1:
        s = f"{float(abs(x)):.{nd}f}".rstrip("0").rstrip(".")
        return (MINUS if x < 0 else "") + s
    return fr(x)


def sup(n):
    return "".join(SUP[int(c)] for c in str(n))


def keyed(q):
    return q["options"]["ABCD".index(q["answer"])]


def letters(opt):
    return set(re.findall(r"[ABCD]", opt.replace("only", "")))


def statements(stem):
    body = stem.split("Choose the correct answer")[0]
    body = body.split("statements", 1)[-1] if "statements" in body else body
    parts = re.split(r"\s([ABCD])\.\s", " " + body)
    return {parts[i]: parts[i + 1].strip().rstrip(".") for i in range(1, len(parts) - 1, 2)}


def strip_working(e):
    return re.sub(r"\s*Working: .*?(?=Source note:|Official answer:)", " ", e, flags=re.S).strip()


def num(s):
    s = s.strip().replace(MINUS, "-")
    m = re.fullmatch(r"(-?\d+)/(\d+)", s)
    return F(int(m.group(1)), int(m.group(2))) if m else F(s)


# ---------- polynomials (coefficient lists, lowest power first) ----------

def pmul(a, b):
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def pev(c, x):
    return sum(F(v) * F(x) ** i for i, v in enumerate(c))


def pder(c):
    return [i * F(v) for i, v in enumerate(c)][1:] or [F(0)]


def parse_poly(s):
    """'−x³ + 6x² − 9x + 2', '3 − x', '−(1/4)x² + 1', '2' -> coefficients."""
    t = s.replace(" ", "").replace(MINUS, "-")
    c = [F(0)] * 4
    pos = 0
    for m in re.finditer(r"([+-]?)(\(\d+/\d+\)|\d+(?:\.\d+)?)?(x([²³])?)?", t):
        if not m.group(0):
            continue
        check("poly term contiguous " + s, m.start() == pos)
        pos = m.end()
        k = F(m.group(2).strip("()")) if m.group(2) else F(1)
        if m.group(1) == "-":
            k = -k
        p = 0 if not m.group(3) else {"²": 2, "³": 3}.get(m.group(4), 1)
        c[p] += k
    check("poly parsed whole " + s, pos == len(t))
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    return c


def fpoly(c):
    """Coefficients -> '3x² − 12x + 9'."""
    s = ""
    for p in range(len(c) - 1, -1, -1):
        v = F(c[p])
        if v == 0:
            continue
        a = abs(v)
        body = ("" if a == 1 and p else fr(a) if a.denominator == 1 else "(" + fr(a) + ")") + ("x" + ("²" if p == 2 else "³" if p == 3 else "") if p else "")
        if not s:
            s = (MINUS if v < 0 else "") + body
        else:
            s += (" − " if v < 0 else " + ") + body
    return s or "0"


def lin(r):
    """the factor (x − r): 'x', '(x − 3)', '(x + 1)'."""
    r = F(r)
    return "x" if r == 0 else f"(x − {fr(r)})" if r > 0 else f"(x + {fr(-r)})"


def quad_roots(c):
    """rational roots of c0 + c1 x + c2 x², ascending."""
    a, b, k = F(c[2]), F(c[1]), F(c[0])
    d = b * b - 4 * a * k
    n, m = d.numerator, d.denominator
    rn, rm = int(round(n ** 0.5)), int(round(m ** 0.5))
    check("rational discriminant", rn * rn == n and rm * rm == m)
    r = F(rn, rm)
    return sorted([(-b - r) / (2 * a), (-b + r) / (2 * a)])


# ===================== maths =====================

def exp_extreme(q):
    st = q["stem"]
    m = re.search(r"(maximum|minimum) value of (?:the function )?f\(x\) = (\d+)\^\(x\((\d+) − x\)\)|(maximum|minimum) value of (?:the function )?f\(x\) = (\d+)\^\(x\(x − (\d+)\)\)", st)
    if m.group(1):
        kind, B, p, down = m.group(1), int(m.group(2)), F(m.group(3)), True
    else:
        kind, B, p, down = m.group(4), int(m.group(5)), F(m.group(6)), False
    check(q["id"] + " interval is [0, p]", f"0 ≤ x ≤ {fr(p)}" in st)
    check(q["id"] + " max for a cap, min for a cup", (kind == "maximum") == down)
    x0 = p / 2
    t = x0 * (p - x0) if down else x0 * (x0 - p)
    val = F(B) ** t if t.denominator == 1 else None
    target = float(B) ** float(t)

    def value(o):
        o = o.replace(MINUS, "-").replace(" ", "")
        if mm := re.fullmatch(r"(\d+)\^\((-?[\d.]+(?:/\d+)?)\)", o):
            return float(mm.group(1)) ** float(F(mm.group(2)))
        if o == "√2":
            return 2 ** 0.5
        return float(F(o))
    check(q["id"] + " keyed option is the extreme value", abs(value(keyed(q)) - target) < 1e-9 * max(1, target))
    check(q["id"] + " no other option equals it", sum(abs(value(o) - target) < 1e-9 * max(1, target) for o in q["options"]) == 1)
    sh = "B^t" if False else f"{B}^t"
    ex = f"x({fr(p)} − x)" if down else f"x(x − {fr(p)})"
    tv = fr(t)
    fv = fr(val) if val is not None else f"{B}^({tv})"
    work = [f"Identify: the base {B} is greater than 1, so {sh} increases with t: f is {'largest' if down else 'smallest'} where the exponent t = {ex} is {'largest' if down else 'smallest'}.",
            f"Vertex: t = {ex} is {'a downward' if down else 'an upward'} parabola with roots 0 and {fr(p)}, so its {'peak' if down else 'lowest point'} is midway, at x = {fr(x0)}, where t = {fr(x0)} × ({fr(p) + ' − ' + fr(x0) if down else fr(x0) + ' − ' + fr(p)}) = {tv}.",
            f"Ends: x = 0 and x = {fr(p)} give t = 0 and f = 1, the {'minimum' if down else 'maximum'}.",
            f"Conclude: the {kind} is {B}^({tv})" + (f" = {fv}." if val is not None else ".")]
    viz = {"type": "fcurve", "base": B, "c": [0, float(p), -1] if down else [0, -float(p), 1], "a": 0, "b": float(p), "pts": [float(x0)],
           "show": [f"exponent at x = {fr(x0)}", f"f({fr(x0)})"],
           "cap": f"f follows its exponent: {'highest' if down else 'lowest'} at the midpoint x = {fr(x0)}, and 1 at both ends."}
    return work, viz


def cubic_extrema(q):
    st = q["stem"]
    m = re.search(r"f\(x\) = (.+?) and the statements", st)
    c = parse_poly(m.group(1))
    check(q["id"] + " cubic", len(c) == 4)
    d1 = pder(c)
    r1, r2 = quad_roots(d1)
    d2 = pder(d1)
    k1, k2 = pev(d2, r1), pev(d2, r2)
    check(q["id"] + " non-degenerate", k1 != 0 and k2 != 0)
    vs = {}
    for L, s in statements(st).items():
        mm = re.fullmatch(r"x = (−?\d+) is a point of local (minimum|maximum)", s)
        x, kind = num(mm.group(1)), mm.group(2)
        check(q["id"] + " statement names a critical point", x in (r1, r2))
        k = pev(d2, x)
        vs[L] = (kind == ("maximum" if k < 0 else "minimum"))
    check(q["id"] + " true statements match key", {L for L, v in vs.items() if v} == letters(keyed(q)))
    a3 = 3 * c[3]
    fac = (fr(a3) if abs(a3) != 1 else ("" if a3 > 0 else MINUS)) + lin(r1) + lin(r2)
    cls = lambda k: "a local maximum" if k < 0 else "a local minimum"
    work = [f"Differentiate: f′(x) = {fpoly(d1)} = {fac}.",
            f"Critical points: f′(x) = 0 at x = {fr(r1)} and x = {fr(r2)}.",
            f"Second derivative: f″(x) = {fpoly(d2)}, so f″({fr(r1)}) = {fr(k1)} and f″({fr(r2)}) = {fr(k2)}.",
            f"Classify: negative means a local maximum, positive a local minimum: x = {fr(r1)} is {cls(k1)} and x = {fr(r2)} is {cls(k2)}.",
            f"Shortcut: a cubic with {'positive' if c[3] > 0 else 'negative'} leading coefficient {'rises, falls, then rises' if c[3] > 0 else 'falls, rises, then falls'}, so its smaller critical point is the {'maximum' if c[3] > 0 else 'minimum'}."]
    w = r2 - r1
    viz = {"type": "fcurve", "c": [float(v) for v in c], "a": float(r1 - w / 2), "b": float(r2 + w / 2), "pts": [float(r1), float(r2)],
           "show": [f"f″({fr(r1)})", f"f″({fr(r2)})", f"f({fr(r1)})", f"f({fr(r2)})"],
           "cap": f"The tangent is flat at x = {fr(r1)} and x = {fr(r2)}; the sign of f″ there says which is the hilltop and which the valley."}
    return work, viz


def factors(expr):
    """'(x − 1)²(x − 7)' -> list of (root, multiplicity)."""
    t = expr.replace(" ", "").replace(MINUS, "-")
    fs, pos = [], 0
    for m in re.finditer(r"(?:\(x([+-]\d+)?\)|x)([²³]?)", t):
        check("factor contiguous " + expr, m.start() == pos)
        pos = m.end()
        fs.append((-F(m.group(1)) if m.group(1) else F(0), {"": 1, "²": 2, "³": 3}[m.group(2)]))
    check("factors whole " + expr, pos == len(t))
    return fs


def rolle(q):
    st = q["stem"]
    m = re.search(r"For f\(x\) = (.+?) on \[(−?\d+), (−?\d+)\]", st)
    fs = factors(m.group(1))
    a, b = num(m.group(2)), num(m.group(3))
    c = [F(1)]
    for r, k in fs:
        for _ in range(k):
            c = pmul(c, [-r, F(1)])
    check(q["id"] + " f(a) = f(b) = 0", pev(c, a) == 0 and pev(c, b) == 0)
    d1 = pder(c)
    roots = quad_roots(d1)
    inside = [r for r in roots if a < r < b]
    check(q["id"] + " exactly one c inside", len(inside) == 1)
    cc = inside[0]
    check(q["id"] + " keyed c", num(keyed(q)) == cc)
    dbl = [r for r, k in fs if k == 2][0]
    sim = [r for r, k in fs if k == 1][0]
    check(q["id"] + " one third of the way", cc == sim + (dbl - sim) / 3)
    other = [r for r in roots if r != cc][0]
    work = [f"Check: f is a polynomial, so it is continuous on [{fr(a)}, {fr(b)}] and differentiable on ({fr(a)}, {fr(b)}); f({fr(a)}) = f({fr(b)}) = 0. Rolle's theorem applies.",
            f"Differentiate: f′(x) = {fpoly(d1)} = {(fr(3) if True else '')}{lin(roots[0])}{lin(roots[1])}.",
            f"Pick: the roots of f′ are {fr(roots[0])} and {fr(roots[1])}; {fr(other)} is an endpoint, so c = {fr(cc)}, inside ({fr(a)}, {fr(b)}).",
            f"Shortcut: for (x − α)(x − β)², the Rolle point is one third of the way from the single root α to the double root β: {fr(sim)} + ({fr(dbl)} − {fr(sim)})/3 = {fr(cc)}.".replace("− −", "+ ")]
    viz = {"type": "fcurve", "c": [float(v) for v in c], "a": float(a), "b": float(b), "pts": [float(cc)], "level": 1,
           "show": [f"f({fr(a)})", f"f({fr(b)})", f"f′({fr(cc)})", f"f({fr(cc)})"],
           "cap": f"Equal end values, a smooth curve, and a flat tangent at c = {fr(cc)} strictly inside."}
    return work, viz


def piecewise(q):
    st = q["stem"]
    m = re.search(r"f\(x\) = (.+?) (?:for|when) (−?\d+) ≤ x ≤ (−?\d+), and f\(x\) = (.+?) (?:for|when) (−?\d+) < x ≤ (−?\d+)", st)
    c1, a, j, c2, j2, b = parse_poly(m.group(1)), num(m.group(2)), num(m.group(3)), parse_poly(m.group(4)), num(m.group(5)), num(m.group(6))
    check(q["id"] + " join", j == j2)
    yl, yr = pev(c1, j), pev(c2, j)
    sl, sr = pev(pder(c1), j), pev(pder(c2), j)
    cont = yl == yr
    diff = cont and sl == sr
    fa, fb = pev(c1, a), pev(c2, b)
    rol = cont and diff and fa == fb
    truth = {"A": cont and diff, "B": not diff, "C": rol, "D": not rol}
    check(q["id"] + " true statements match key", {L for L, v in truth.items() if v} == letters(keyed(q)))
    J = fr(j)
    if not cont:
        dv = f"Slopes: left {fr(sl)}, right {fr(sr)}, but f jumps at x = {J}, so it is not differentiable there whatever the slopes."
    else:
        dv = f"Slopes at the join: left piece f′ = {fr(sl)}, right piece f′ = {fr(sr)}; " + ("equal, so f is differentiable at x = " + J + "." if diff else "they differ, so there is a corner and f is not differentiable at x = " + J + ".")
    fails = [w for w, bad in [("continuity", not cont), ("differentiability", cont and not diff), (f"f({fr(a)}) = f({fr(b)})", fa != fb)] if bad]
    work = [f"Continuity at x = {J}: the left piece gives {fr(yl)}, the right piece tends to {fr(yr)}; " + ("they agree, so f is continuous." if cont else "they differ, so f jumps there."),
            dv,
            f"End values: f({fr(a)}) = {fr(fa)} and f({fr(b)}) = {fr(fb)}.",
            "Rolle: " + ("all three conditions hold, so the theorem applies." if rol else "it fails on " + " and ".join(fails) + ", so the theorem does not apply."),
            f"Conclude: A is {'true' if truth['A'] else 'false'}, B {'true' if truth['B'] else 'false'}, C {'true' if truth['C'] else 'false'}, D {'true' if truth['D'] else 'false'}."]
    viz = {"type": "fcurve", "c": [float(v) for v in c1], "c2": [float(v) for v in c2], "j": float(j), "a": float(a), "b": float(b), "level": 1,
           "show": [f"left value at {J}", f"right value at {J}", f"left slope at {J}", f"right slope at {J}", f"f({fr(a)})", f"f({fr(b)})"],
           "cap": f"The two pieces at x = {J}: " + ("a jump." if not cont else "a corner." if not diff else "a smooth join.") + " The dashed line joins the end values."}
    return work, viz


def mat2(s):
    rows = re.findall(r"\[(−?\d+), (−?\d+)\]", s)
    return [[F(x.replace(MINUS, "-")) for x in r] for r in rows]


EIG = {  # expression in A -> (function of λ, how it reads)
    "A⁻¹": (lambda l: 1 / l, "1/λ"), "A²": (lambda l: l * l, "λ²"), "A³": (lambda l: l ** 3, "λ³"),
    "A − 2I": (lambda l: l - 2, "λ − 2"), "3A + I": (lambda l: 3 * l + 1, "3λ + 1"), "A′": (lambda l: l, "λ"),
    "(A − I)⁻¹": (lambda l: 1 / (l - 1), "1/(λ − 1)"), "A² − A": (lambda l: l * l - l, "λ² − λ"), "2A⁻¹": (lambda l: 2 / l, "2/λ")}


def eigen(q):
    st = q["stem"]
    m = re.search(r"A = (\[\[.+?\]\]) has λ = (\d+) as an eigenvalue\. Which of the following is an eigenvalue of (.+?)(?: \(the transpose of A\))?\?", st)
    A, l, expr = mat2(m.group(1)), F(m.group(2)), m.group(3)
    tr, det = A[0][0] + A[1][1], A[0][0] * A[1][1] - A[0][1] * A[1][0]
    check(q["id"] + " λ is an eigenvalue", l * l - tr * l + det == 0)
    g, how = EIG[expr]
    v = g(l)
    check(q["id"] + " keyed value", num(keyed(q)) == v)
    other = tr - l
    sym = A[0][1] == A[1][0]
    rule = ("Rule: A′ has the same characteristic polynomial as A, so the same eigenvalues" + (" (here A is symmetric, so A′ = A)." if sym else ".")) if expr == "A′" else \
        "Rule: if Av = λv, then Aᵏv = λᵏv, (A + cI)v = (λ + c)v and, for λ ≠ 0, A⁻¹v = (1/λ)v: the same v, with λ put through the same function."
    sub = how.replace("λ", fr(l)) if "/" not in how else how.replace("λ", fr(l))
    work = [f"Check: tr(A) = {fr(tr)} and det(A) = {fr(det)}; λ² − {fr(tr)}λ + {fr(det)} = 0 at λ = {fr(l)}, and the other eigenvalue is {fr(tr)} − {fr(l)} = {fr(other)}.",
            rule,
            f"Substitute: the eigenvalue of {expr} is {how} = {sub} = {fr(v)}." if how != "λ" else f"Substitute: the eigenvalue of {expr} is λ itself, {fr(v)}."]
    return work


MS = "maths"
MVS = json.load(open(f"seed/{MS}_j26rs_pyq_variants.json", encoding="utf-8"))
for q in MVS["items"]:
    fam = q["id"].split("-")[1]
    if fam == "id114523":
        w, v = exp_extreme(q)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114525":
        w, v = cubic_extrema(q)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114516":
        w, v = rolle(q)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114524":
        w, v = piecewise(q)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114519":
        out[q["id"]] = dict(work=eigen(q))
check("all 50 maths variants worked", sum(1 for q in MVS["items"] if q["id"] in out) == 50)

MSRC = json.load(open(f"seed/{MS}_pyq_j26_rs.json", encoding="utf-8"))
msrc = {q["id"]: q for q in MSRC["items"]}
q = msrc["j26-id114516"]
check("516 key", letters(keyed(q)) == {"A", "B", "C", "D"})
c = pmul([F(0), F(1)], pmul([F(-3), F(1)], [F(-3), F(1)]))
check("516 f′ roots", quad_roots(pder(c)) == [1, 3])
out[q["id"]] = dict(work=["A: f is a polynomial, so it is continuous on [0, 3]; true.",
                          "B: a polynomial is differentiable everywhere, so on (0, 3) too; true.",
                          f"C: f′(x) = {fpoly(pder(c))} = 3(x − 1)(x − 3), which is 0 at x = 1, inside (0, 3); true.",
                          "D: f(0) = 0 = f(3), and A and B hold, so Rolle's theorem is satisfied; true.",
                          "Shortcut: for x(x − 3)², c is one third of the way from the single root 0 to the double root 3: c = 1."],
                    viz={"type": "fcurve", "c": [float(v) for v in c], "a": 0, "b": 3, "pts": [1], "level": 1, "show": ["f(0)", "f(3)", "f′(1)", "f(1)"],
                         "cap": "Equal end values, a smooth curve, and a flat tangent at c = 1 strictly inside."})
q = msrc["j26-id114519"]
check("519 key", keyed(q).startswith("λ⁻¹ is an eigenvalue of A⁻¹ and"))
out[q["id"]] = dict(work=["Start: Av = λv with v ≠ 0; A is invertible, so λ ≠ 0 (otherwise Av = 0 for a non-zero v).",
                          "Multiply by A⁻¹: v = λA⁻¹v.",
                          "Divide by λ: A⁻¹v = λ⁻¹v, so λ⁻¹ is an eigenvalue of A⁻¹ and v (the options' x) is still its eigenvector.",
                          "Check: A = [[2, 1], [1, 2]] has eigenvalue 3 with v = (1, 1)′; A⁻¹ = (1/3)[[2, −1], [−1, 2]] gives A⁻¹v = (1/3)v."])
check("519 example", F(2 - 1, 3) == F(1, 3))
q = msrc["j26-id114523"]
w, v = exp_extreme(dict(q, stem=q["stem"].replace("x(1−x)", "x(1 − x)")))
out[q["id"]] = dict(work=w, viz=v)
q = msrc["j26-id114524"]
w, v = piecewise(q)
out[q["id"]] = dict(work=w, viz=v)
q = msrc["j26-id114525"]
w, v = cubic_extrema(dict(q, stem=q["stem"].replace("Consider the function f(x) = ", "f(x) = ").replace(" and the statements that follow:", " and the statements:")))
out[q["id"]] = dict(work=w, viz=v)


# ===================== design =====================

def anova_f(q, t, N, sst, sse):
    d1, d2 = t - 1, N - t
    m1, m2 = F(sst) / d1, F(sse) / d2
    f = m1 / m2
    check(q["id"] + " keyed F", abs(float(num(keyed(q))) - float(f)) < 5e-5)
    work = [f"Degrees of freedom: treatments t − 1 = {d1}; error N − t = {N} − {t} = {d2}; total N − 1 = {N - 1}.",
            f"Mean squares: MS_Tr = {dec(sst)}/{d1} = {dec(m1)}; MS_E = {dec(sse)}/{d2} = {dec(m2)}.",
            f"F-ratio: F = MS_Tr/MS_E = {dec(m1)}/{dec(m2)} = {float(f):.4f}, on ({d1}, {d2}) df."]
    viz = {"type": "anova-split", "ss": [float(sst), float(sse)], "df": [d1, d2], "show": ["MS treatments", "MS error", "F = MS treatments / MS error", "error df"],
           "cap": "Divide each slice of the sum of squares by its slice of the degrees of freedom, then take the ratio."}
    return work, viz


def rbd_mse(q, t, b, sstr, ssb, sst):
    sse = F(sst) - sstr - ssb
    d = (t - 1) * (b - 1)
    mse = sse / d
    check(q["id"] + " keyed MSE", num(keyed(q)) == mse)
    work = [f"Error SS: Total = Treatments + Blocks + Error, so SSE = {sst} − {sstr} − {ssb} = {fr(sse)}.",
            f"Error df: (t − 1)(b − 1) = {t - 1} × {b - 1} = {d}; check: {t * b - 1} total = {t - 1} + {b - 1} + {d}.",
            f"Mean square: MSE = {fr(sse)}/{d} = {fr(mse)}."]
    viz = {"type": "anova-split", "ss": [float(sstr), float(ssb), float(sse)], "df": [t - 1, b - 1, d], "show": ["MS treatments", "MS blocks", "MS error", "error df"],
           "cap": "The error slice is what the treatments and blocks leave of the total, in sums of squares and in degrees of freedom alike."}
    return work, viz


def bibd(q):
    m = re.search(r"v = (\d+), b = (\d+), r = (\d+), k = (\d+), λ = (\d+)", q["stem"])
    v, b, r, k, l = map(int, m.groups())
    check(q["id"] + " vr = bk", v * r == b * k)
    check(q["id"] + " λ(v − 1) = r(k − 1)", l * (v - 1) == r * (k - 1))
    val = r * k * (r - l) ** (v - 1)
    check(q["id"] + " keyed |NN′|", int(keyed(q)) == val)
    return [f"Check the parameters: vr = {v * r} = bk, and λ(v − 1) = {l * (v - 1)} = r(k − 1).",
            f"Structure: NN′ has r = {r} on the diagonal and λ = {l} off it, so NN′ = (r − λ)I + λJ.",
            f"Eigenvalues: r + (v − 1)λ = {r} + {(v - 1) * l} = {r * k} = rk once (eigenvector 1), and r − λ = {r - l}, v − 1 = {v - 1} times.",
            f"Multiply: |NN′| = rk(r − λ)^(v−1) = {r * k} × {r - l}{sup(v - 1)} = {val}."]


def factorial(q):
    st = q["stem"]
    m = re.search(r"2([²³⁴⁵]) factorial experiment is replicated (\d+) times, (completely randomized|laid out in)", st)
    kk, r, crd = SUP.index(m.group(1)), int(m.group(2)), m.group(3).startswith("completely")
    T = 2 ** kk
    N = T * r
    blk = 0 if crd else r - 1
    e = N - 1 - (T - 1) - blk
    check(q["id"] + " keyed df", int(keyed(q)) == e)
    work = [f"Count: 2{sup(kk)} = {T} treatment combinations × {r} replicates = {N} observations, so total df = {N - 1}.",
            f"Treatments: the {T - 1} factorial effects (main effects and interactions) take {T - 1} df.",
            "Blocks: none in a CRD." if crd else f"Blocks: {r} blocks take r − 1 = {blk} df.",
            f"Error: {N - 1} − {T - 1}" + ("" if crd else f" − {blk}") + f" = {e}" + (f" = 2{sup(kk)}(r − 1)." if crd else f" = (r − 1)(2{sup(kk)} − 1).")]
    viz = {"type": "anova-split", "df": [T - 1, blk, e] if blk else [T - 1, e], "show": ["total df", "error df"],
           "cap": f"The {N - 1} degrees of freedom split into treatments" + (", blocks" if blk else "") + " and error."}
    return work, viz


DS = "design"
DVS = json.load(open(f"seed/{DS}_j26rs_pyq_variants.json", encoding="utf-8"))
for q in DVS["items"]:
    fam, st = q["id"].split("-")[1], q["stem"]
    if fam == "id114526":
        m = re.search(r"compares (\d+) treatments using (\d+) observations in all\. The treatment sum of squares is (\d+) and the error sum of squares is (\d+)", st)
        w, v = anova_f(q, *map(int, m.groups()))
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114527":
        m = re.search(r"with (\d+) treatments and (\d+) blocks, the treatment sum of squares is (\d+), the block sum of squares is (\d+) and the total sum of squares is (\d+)", st)
        w, v = rbd_mse(q, *map(int, m.groups()))
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114528":
        out[q["id"]] = dict(work=bibd(q))
    elif fam == "id114529":
        w, v = factorial(q)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114534":
        # these explanations already give a reason for each statement; only confirm the key
        why = dict(re.findall(r"([ABCD]) is (true|false):", q["explanation"]))
        check(q["id"] + " explained verdicts match key", {L for L, v in why.items() if v == "true"} == letters(keyed(q)) and len(why) == 4)
check("all 40 computed design variants worked", sum(1 for q in DVS["items"] if q["id"] in out) == 40)

DSRC = json.load(open(f"seed/{DS}_pyq_j26_rs.json", encoding="utf-8"))
dsrc = {q["id"]: q for q in DSRC["items"]}
q = dsrc["j26-id114526"]
w, v = anova_f(q, 4, 20, 66870, 5344)
check("526 stem numbers", "66870.00, df 3" in q["stem"] and "5344.00, df 16" in q["stem"])
out[q["id"]] = dict(work=w, viz=v)
q = dsrc["j26-id114527"]
w, v = rbd_mse(q, 4, 6, 177, 195, 477)
out[q["id"]] = dict(work=w, viz=v)
q = dsrc["j26-id114528"]
check("528 key", keyed(q) == "rk(r − λ)^(v−1)")
out[q["id"]] = dict(work=["Structure: each treatment occurs in r blocks and each pair together in λ blocks, so NN′ has r on the diagonal and λ off it: NN′ = (r − λ)I + λJ.",
                          "Eigenvalues: J has eigenvalue v once (eigenvector 1) and 0 otherwise, so NN′ has r − λ + λv = r + (v − 1)λ once and r − λ the other v − 1 times.",
                          "Simplify: λ(v − 1) = r(k − 1) for a BIBD, so r + (v − 1)λ = rk.",
                          "Multiply: |NN′| = rk(r − λ)^(v−1). Since r > λ the determinant is positive, so options with (λ − r) cannot be right."])
q = dsrc["j26-id114529"]
w, v = factorial(dict(q, stem="2³ factorial experiment is replicated 2 times, completely randomized"))
check("529 key", keyed(q) == "8")
out[q["id"]] = dict(work=w + ["Note: if the two replicates were blocks, one more df would go to blocks and error would have 7."], viz=v)
q = dsrc["j26-id114534"]
check("534 key", letters(keyed(q)) == {"B", "C"})
out[q["id"]] = dict(work=["Rule: the three principles are randomization, replication and local control (blocking).",
                          "A: a CRD randomizes and replicates but has no blocking; it misses local control.",
                          "B: an RBD randomizes within blocks, replicates across them and blocks in one direction; all three.",
                          "C: a Latin square blocks in two directions (rows and columns) and randomizes and replicates; all three.",
                          "D: a BIBD also blocks, though the official key leaves it out; among the options, only B and C fits."])


# ===================== sampling =====================

def neyman(q, n, N, S, h):
    NS = [N[0] * S[0], N[1] * S[1]]
    nh = F(n * NS[h - 1], sum(NS))
    check(q["id"] + " keyed nₕ", num(keyed(q)) == nh)
    work = [f"Rule: Neyman allocation takes nₕ = n·NₕSₕ/ΣNₕSₕ (sizes weighted by spread).",
            f"Weights: N₁S₁ = {N[0]} × {fr(S[0])} = {fr(NS[0])}; N₂S₂ = {N[1]} × {fr(S[1])} = {fr(NS[1])}; total {fr(sum(NS))}.",
            f"Allocate: n{'₁₂'[h - 1]} = {n} × {fr(NS[h - 1])}/{fr(sum(NS))} = {dec(nh)}."]
    if S[0] == S[1]:
        work.append("Shortcut: the two Sₕ are equal, so Neyman reduces to proportional allocation, nₕ ∝ Nₕ.")
    viz = {"type": "alloc", "N": N, "S": [float(s) for s in S], "n": n, "show": ["N₁S₁", "N₂S₂", f"n{'₁₂'[h - 1]} Neyman", f"n{'₁₂'[h - 1]} proportional"],
           "cap": "Top bar splits n by stratum size alone; the bottom bar, Neyman's, by size times standard deviation."}
    return work, viz


def lahiri(q, X, i):
    N, M, s = len(X), max(X), sum(X)
    p = F(X[i - 1], s)
    check(q["id"] + " keyed probability", num(keyed(q)) == p)
    work = [f"Set up: N = {N} units, M = max Xⱼ = {M}. A trial picks a unit at random and a number from 1 to {M}; it accepts the unit if the number is at most its size.",
            f"One trial: unit {i} is accepted with probability (1/{N}) × ({X[i - 1]}/{M}) = {fr(F(X[i - 1], N * M))}; some unit is accepted with probability ΣXⱼ/(NM) = {s}/{N * M}{'' if F(s, N * M).denominator == N * M else ' = ' + fr(F(s, N * M))}.",
            f"Repeat until accepted: P(unit {i}) = ({fr(F(X[i - 1], N * M))}) ÷ ({fr(F(s, N * M))}) = Xᵢ/ΣXⱼ = {X[i - 1]}/{s} = {dec(p)}, the same as cumulative-total PPS."]
    viz = {"type": "lahiri", "X": X, "i": i, "show": ["one trial accepts unit i", "a trial accepts some unit", "ΣXⱼ", "P(unit i on a draw)"],
           "cap": f"Shaded cells are accepted pairs; unit {i}'s column holds {X[i - 1]} of the {s} shaded cells."}
    return work, viz


def pairs_from(q):
    """LIST-I letters and LIST-II numerals, and the pairs the explanation states as 'item → match'."""
    m = re.search(r"LIST-I(?: \([^)]*\))?: (.*?)\.? LIST-II(?: \([^)]*\))?: (.*?)\.?(?: Choose the correct|$)", q["stem"], flags=re.S)
    one = {t.strip(): L for L, t in re.findall(r"([ABCD])\. (.+?)(?=; [ABCD]\. |$)", m.group(1))}
    two = {t.strip(): R for R, t in re.findall(r"(?<![A-Z])(IV|I{1,3})\. (.+?)(?=; (?:IV|I{1,3})\. |$)", m.group(2))}
    check(q["id"] + " four and four", len(one) == 4 and len(two) == 4)
    return one, two


def match_work(q, mapping, glosses):
    """mapping {'A': 'I', ...}; glosses {'A': 'Simple random sampling → Homogeneous population', ...}"""
    opts = [dict(p.split("-") for p in o.split(", ")) for o in q["options"]]
    ki = "ABCD".index(q["answer"])
    check(q["id"] + " keyed matching", opts[ki] == mapping)
    best = None
    for size in (1, 2, 3, 4):
        for sub in itertools.combinations("ABCD", size):
            if [all(o[x] == mapping[x] for x in sub) for o in opts].count(True) == 1:
                best = sub
                break
        if best:
            break
    sure = " and ".join(f"{x}-{mapping[x]}" for x in best)
    w = ["Match: " + "; ".join(f"{x}-{mapping[x]}: {glosses[x]}" for x in "ABCD") + "."]
    if len(best) < 4:
        w.append(f"Shortcut: {sure} already single{'s' if len(best) == 1 else ''} out the answer; no other option has {'it' if len(best) == 1 else 'both' if len(best) == 2 else 'all three'}.")
    return w


def match_from_arrows(q):
    one, two = pairs_from(q)
    arr = re.findall(r"(?:: |; )([^;:→]+?) → ([^;→]+?)(?=;|\. So)", q["explanation"])
    check(q["id"] + " four arrows", len(arr) == 4)
    mapping, gl = {}, {}
    for a, b in arr:
        L, R = one[a.strip()], two[b.strip()]
        mapping[L], gl[L] = R, f"{a.strip()} → {b.strip()}"
    return match_work(q, mapping, gl)


SM = "sampling"
SVS = json.load(open(f"seed/{SM}_j26rs_pyq_variants.json", encoding="utf-8"))
for q in SVS["items"]:
    fam, st = q["id"].split("-")[1], q["stem"]
    if fam == "id114530":
        m = re.search(r"sample of size (\d+) .* N₁ = (\d+), N₂ = (\d+), S₁ = (\d+) and S₂ = (\d+)\. The number of units to be selected from stratum (\d)", st)
        n, N1, N2, S1, S2, h = map(int, m.groups())
        w, v = neyman(q, n, [N1, N2], [F(S1), F(S2)], h)
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114531":
        m = re.search(r"sizes X = \(([\d, ]+)\)\. The probability that unit (\d+)", st)
        w, v = lahiri(q, [int(x) for x in m.group(1).split(", ")], int(m.group(2)))
        out[q["id"]] = dict(work=w, viz=v)
    elif fam == "id114535":
        out[q["id"]] = dict(work=match_from_arrows(q))
    elif fam == "id114533":
        why = dict(re.findall(r"([ABCD]) is (true|false):", q["explanation"]))
        check(q["id"] + " explained verdicts match key", {L for L, v in why.items() if v == "true"} == letters(keyed(q)) and len(why) == 4)
check("all 30 computed sampling variants worked", sum(1 for q in SVS["items"] if q["id"] in out) == 30)

SSRC = json.load(open(f"seed/{SM}_pyq_j26_rs.json", encoding="utf-8"))
ssrc = {q["id"]: q for q in SSRC["items"]}
q = ssrc["j26-id114530"]
w, v = neyman(q, 50, [150, 350], [F(2), F(2)], 2)
out[q["id"]] = dict(work=w, viz=v)
q = ssrc["j26-id114531"]
check("531 key", keyed(q) == "Xᵢ/(NX̄)")
_, v = lahiri(dict(q, options=["0.4"] * 4, answer="A"), [2, 5, 3, 8, 2], 4)
v["cap"] = "An illustration with sizes 2, 5, 3, 8, 2: unit 4's column holds 8 of the 20 shaded cells, so it is drawn with probability 8/20."
out[q["id"]] = dict(work=["Set up: M = max Xⱼ. A trial picks a unit i at random (probability 1/N) and a number from 1 to M; it accepts i if the number is at most Xᵢ.",
                          "One trial: P(accept unit i) = (1/N)(Xᵢ/M); P(accept some unit) = ΣXⱼ/(NM).",
                          "Repeat until accepted: P(unit i) = [Xᵢ/(NM)] ÷ [ΣXⱼ/(NM)] = Xᵢ/ΣXⱼ = Xᵢ/(NX̄), since ΣXⱼ = NX̄.",
                          "Note: this is exactly PPS selection, obtained without forming cumulative totals."], viz=v)
q = ssrc["j26-id114533"]
check("533 key", letters(keyed(q)) == {"B", "C"})
out[q["id"]] = dict(work=["A: V(ȳ) is (1 − n/N)S²/n without replacement and (N − 1)S²/(Nn) with it; the first is smaller, so SRSWOR is the more efficient; false.",
                          "B: ȳ/x̄ · X̄ is a ratio of random variables, so E(ȳ_R) ≠ Ȳ in general (bias of order 1/n); true.",
                          "C: the design effect of cluster sampling is about 1 + (M − 1)ρ, below 1 when ρ < 0; true.",
                          "D: systematic sampling beats SRS when the intraclass correlation is less than −1/(kn − 1), not greater; false."])
q = ssrc["j26-id114535"]
out[q["id"]] = dict(work=match_work(q, {"A": "III", "B": "IV", "C": "II", "D": "I"},
                                    {"A": "simple random sampling suits a homogeneous population", "B": "stratification handles a heterogeneous one",
                                     "C": "clusters are used when there is no frame of elementary units", "D": "PPS gives larger units more weight"}))


# ===================== official statistics =====================

def years_from(expl, stem):
    items = dict((L, t.strip().rstrip(".")) for L, t in re.findall(r"([A-E])\. (.+?)(?= [A-E]\. |\. Choose|$)", stem.split(":", 1)[1]))
    ys = {}
    for L, t in items.items():
        m = re.search(re.escape(t) + r" (\d{4})", expl)
        check("year found for " + t, m is not None)
        ys[L] = (int(m.group(1)), t)
    return ys


def order_work(q, ys):
    seq = sorted(ys, key=lambda L: ys[L][0])
    check(q["id"] + " distinct years", len({ys[L][0] for L in ys}) == len(ys))
    check(q["id"] + " keyed order", keyed(q).replace(" ", "") == ",".join(seq))
    opts = [o.replace(" ", "").split(",") for o in q["options"]]
    k = next(k for k in range(1, 6) if [o[:k] == seq[:k] for o in opts].count(True) == 1)
    abbr = lambda t: re.search(r"\(([^)]+)\)", t).group(1) if "(" in t else t
    w = ["Timeline: " + " → ".join(f"{abbr(ys[L][1])} {ys[L][0]}" for L in seq) + ".",
         f"Order: {', '.join(seq)}."]
    if k <= 3:
        w.append(f"Shortcut: the first {['', 'one', 'two', 'three', 'four'][k]} place{'s' if k > 1 else ''} ({', '.join(seq[:k])}) already single{'' if k > 1 else 's'} out the answer.")
    return w


OF = "official"
OVS = json.load(open(f"seed/{OF}_j26rs_pyq_variants.json", encoding="utf-8"))
for q in OVS["items"]:
    fam = q["id"].split("-")[1]
    if fam == "id114590":
        out[q["id"]] = dict(work=order_work(q, years_from(q["explanation"], q["stem"].split("Choose")[0])))
    elif fam == "id114593":
        out[q["id"]] = dict(work=match_from_arrows(q))
check("all 20 official variants worked", sum(1 for q in OVS["items"] if q["id"] in out) == 20)

OSRC = json.load(open(f"seed/{OF}_pyq_j26_rs.json", encoding="utf-8"))
osrc = {q["id"]: q for q in OSRC["items"]}
q = osrc["j26-id114590"]
yr = {"A": (1951, "Central Statistics Office (CSO)"), "B": (1950, "National Sample Survey Office (NSSO)"), "C": (2019, "National Statistical Office (NSO)"),
      "D": (1999, "Ministry of Statistics and Programme Implementation (MOSPI)"), "E": (2006, "National Statistical Commission (NSC)")}
for L, (y, t) in yr.items():
    check("590 year stated in explanation " + t, str(y) in q["explanation"])
out[q["id"]] = dict(work=order_work(q, yr) + ["Remember: the NSO (2019) is the newest; it was formed by merging the CSO and the NSSO."])
q = osrc["j26-id114593"]
out[q["id"]] = dict(work=match_work(q, {"A": "IV", "B": "III", "C": "I", "D": "II"},
                                    {"A": "Mahalanobis distance", "B": "Des Raj, ordered estimates in sampling with varying probabilities",
                                     "C": "Bose with Nair introduced PBIB designs", "D": "Roy's union–intersection multivariate tests"}))


# ===================== nonparametric =====================

NP = "nonparam"
NVS = json.load(open(f"seed/{NP}_j26rs_pyq_variants.json", encoding="utf-8"))
for q in NVS["items"]:
    out[q["id"]] = dict(work=match_from_arrows(q))
check("all 10 nonparametric variants worked", sum(1 for q in NVS["items"] if q["id"] in out) == 10)
NSRC = json.load(open(f"seed/{NP}_pyq_j26_rs.json", encoding="utf-8"))
q = NSRC["items"][0]
out[q["id"]] = dict(work=match_work(q, {"A": "II", "B": "IV", "C": "III", "D": "I"},
                                    {"A": "chi-square tests homogeneity in a contingency table", "B": "the signed-rank test uses paired (related) samples",
                                     "C": "Mann–Whitney compares two independent samples", "D": "Kruskal–Wallis is the rank version of one-way ANOVA"}))


# ===================== R =====================

R_STEPS = {
    "j26-id114589": ["Global: x <- 3 sets x = 3 in the global environment.",
                     "Call f(4): y = 4, and x <- 5 inside f creates a local x = 5 that hides the global one.",
                     "Return: the last value, x + y = 5 + 4 = 9. The global x is still 3 afterwards."],
    "01": ["Global: x = 2.", "Call f(3): y = 3; x <- 10 makes a local x = 10.", "Return: x * y = 10 × 3 = 30."],
    "02": ["Global: x = 1.", "Call f(): x <<- 5 assigns to the x found in the enclosing (here global) environment, so the global x becomes 5; f returns 6, which is printed.",
           "Last line: x is now 5. <<- reaches outside the function; <- would not."],
    "03": ["Call f(3): a = 3, and b is missing, so its default a * 2 is evaluated lazily, with a = 3: b = 6.", "Return: a + b = 3 + 6 = 9."],
    "04": ["Filter: x > 2 gives FALSE FALSE TRUE TRUE, so x[x > 2] keeps 3 and 4.", "Sum: 3 + 4 = 7."],
    "05": ["Loop: s starts at 0 and adds i = 1, 2, 3, 4: 1, 3, 6, 10.", "Return: the last expression, s = 10."],
    "06": ["Call h(x): the argument is copied in, so the local x = 5 becomes 6 and h returns 6.", "Last line: the global x was never changed; it is still 5."],
    "07": ["Recycle: 1:4 * 1:2 recycles the shorter vector: (1, 2, 3, 4) × (1, 2, 1, 2) = (1, 4, 3, 8).", "Sum: 1 + 4 + 3 + 8 = 16."],
    "08": ["Recurse: f(4) = 4 × f(3) = 4 × 3 × f(2) = 4 × 3 × 2 × f(1).", "Base case: f(1) = 1, so f(4) = 24, i.e. 4!."],
    "09": ["Replace: x[2] <- 10 changes the second element, so x = (2, 10, 6).", "Mean: (2 + 10 + 6)/3 = 6."],
    "10": ["Call f(): a <- a + 2 reads the global a = 3 and makes a local a = 5.",
           "Inner g: g has no a of its own, so lexical scoping finds f's a = 5; g() returns 5 × 2 = 10.", "Return: f() returns g()'s value, 10."]}
R_LAST = {"01": "30", "02": "5", "03": "9", "04": "7", "05": "10", "06": "5", "07": "16", "08": "24", "09": "6", "10": "10"}


def rscript():
    p = shutil.which("Rscript")
    if p:
        return p
    for root in (r"C:\Program Files\R",):
        if os.path.isdir(root):
            for v in sorted(os.listdir(root), reverse=True):
                c = os.path.join(root, v, "bin", "Rscript.exe")
                if os.path.exists(c):
                    return c
    return None


def run_r(stem):
    code = "\n".join(re.sub(r"^[>+] ?", "", ln) for ln in stem.splitlines() if re.match(r"^[>+]", ln))
    last = code.strip().splitlines()[-1]
    body = "\n".join(code.strip().splitlines()[:-1])
    rs = rscript()
    if not rs:
        return None
    with tempfile.NamedTemporaryFile("w", suffix=".R", delete=False, encoding="utf-8") as fh:
        fh.write("invisible(capture.output({\n" + body + "\n}))\ncat(format(" + last + "), \"\\n\")\n")
    try:
        res = subprocess.run([rs, "--vanilla", fh.name], capture_output=True, text=True, timeout=60)
    finally:
        os.unlink(fh.name)
    return res.stdout.strip().splitlines()[-1] if res.stdout.strip() else None


RP = "rprog"
RVS = json.load(open(f"seed/{RP}_j26rs_pyq_variants.json", encoding="utf-8"))
r_ran = 0
for q in RVS["items"]:
    k = q["id"].split("-")[2]
    check(q["id"] + " keyed output", keyed(q) == R_LAST[k])
    got = run_r(q["stem"])
    if got is not None:
        check(q["id"] + " Rscript agrees", got.split()[-1] == R_LAST[k])
        r_ran += 1
    out[q["id"]] = dict(work=R_STEPS[k])
RSRC = json.load(open(f"seed/{RP}_pyq_j26_rs.json", encoding="utf-8"))
q = RSRC["items"][0]
check("589 key", keyed(q) == "9")
got = run_r(q["stem"].replace("f = function", "> f = function") if False else "> x <- 3\n> f <- function(y) {\n+ x <- 5\n+ x + y\n+ }\n> f(4)")
if got is not None:
    check("589 Rscript agrees", got == "9")
    r_ran += 1
out[q["id"]] = dict(work=R_STEPS["j26-id114589"])


# ===================== typographic mends in the variant explanations =====================

def mend(e):
    e = re.sub(r"(\b\d+\^\([^)]*\)) = \1\.", r"\1.", e)          # "2^(0.25) = 2^(0.25)."
    e = re.sub(r"f″\(\((−\d+)\)\)", r"f″(\1)", e)                 # "f″((−1))"
    e = re.sub(r"here ((?:\S+ [−+] \S+)) v = ", r"here (\1)v = ", e)  # "A − 2I v" -> "(A − 2I)v"
    e = re.sub(r"here (\S+) v = ", r"here \1v = ", e)
    return e


print(f"all {ok} checks passed ({len(out)} questions; R confirmed by Rscript for {r_ran})")

if "--write" in sys.argv:
    docs = [(MS, MVS, MSRC), (DS, DVS, DSRC), (SM, SVS, SSRC), (OF, OVS, OSRC), (NP, NVS, NSRC), (RP, RVS, RSRC)]
    for mod, vdoc, sdoc in docs:
        for path, doc, variant in [(f"seed/{mod}_j26rs_pyq_variants.json", vdoc, True), (f"seed/{mod}_pyq_j26_rs.json", sdoc, False)]:
            n = m = 0
            for q in doc["items"]:
                if variant and "explanation" in q:
                    e2 = mend(q["explanation"])
                    if e2 != q["explanation"]:
                        q["explanation"], m = e2, m + 1
                o = out.get(q["id"])
                if not o:
                    continue
                q["work"] = o["work"]
                if o.get("viz"):
                    q["viz"] = o["viz"]
                if not variant:
                    q["explanation"] = strip_working(q["explanation"])
                n += 1
            raw = open(path, encoding="utf-8", newline="").read()
            nl = "\r\n" if "\r\n" in raw else "\n"
            txt = json.dumps(doc, ensure_ascii=False, indent=1)
            open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + (nl if raw.endswith("\n") else ""))
            print("wrote", path, n, "worked,", m, "mended")
