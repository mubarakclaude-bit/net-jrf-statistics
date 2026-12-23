"""Worked steps and charts for the time-series questions of the second June 2026 set (identified by official question
ID) and their variants: seed/timeseries_pyq_j26_rs.json and seed/timeseries_j26rs_pyq_variants.json.

Every question is parsed for its own numbers, solved here with exact fractions, and the result is checked against the
answer key before anything is written. The steps (`work`), the chart (`viz`, drawn in the app by src/30-viz.js) and, for
the variants, the summary explanation with its Trap/Check notes are all generated from that computation.

  python verify_ts_worked.py           check only: every computed answer must match its key (exit 1 otherwise)
  python verify_ts_worked.py --write   check, then write work/viz/explanations into the two seed files
"""
import json
import re
import sys
from fractions import Fraction as F

MINUS = "−"
SRC = "seed/timeseries_pyq_j26_rs.json"
VAR = "seed/timeseries_j26rs_pyq_variants.json"
ok = 0


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


def fmt(x):
    """Exact where it terminates within 4 decimals, else a fraction; the minus sign is U+2212."""
    x = F(x)
    s = MINUS if x < 0 else ""
    x = abs(x)
    for k in range(5):
        if (x * 10 ** k).denominator == 1:
            v = x * 10 ** k
            n = str(v.numerator)
            if k:
                n = n.rjust(k + 1, "0")
                n = n[:-k] + "." + n[-k:]
            return s + n
    return s + f"{x.numerator}/{x.denominator}"


def paren(x):
    return "(" + fmt(x) + ")" if F(x) < 0 else fmt(x)


def num(s):
    """An option such as 225/41, 2.25 or −1 as an exact fraction; None if it is not a plain number."""
    s = s.strip().replace(MINUS, "-")
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return F(s)
    m = re.fullmatch(r"(-?\d+)/(\d+)", s)
    return F(int(m.group(1)), int(m.group(2))) if m else None


def keyed(q):
    return q["options"]["ABCD".index(q["answer"])]


def g(p):
    """A coefficient as written in a stem: '−0.6' -> Fraction(-3, 5)."""
    return F(p.replace(MINUS, "-"))


def inside(a1, a2):
    return a1 + a2 < 1 and a2 - a1 < 1 and abs(a2) < 1


def tri_steps(a1, a2, sym, poly_name):
    s, d = a1 + a2, a2 - a1
    good = inside(a1, a2)
    fails = [t for t, bad in [(f"{sym}₁ + {sym}₂ = {fmt(s)}", s >= 1), (f"{sym}₂ − {sym}₁ = {fmt(d)}", d >= 1),
                              (f"|{sym}₂| = {fmt(abs(a2))}", abs(a2) >= 1)] if bad]
    line = (f"{sym}₁ + {sym}₂ = {fmt(s)}, {sym}₂ − {sym}₁ = {fmt(d)}, |{sym}₂| = {fmt(abs(a2))}")
    if good:
        return line + ": all below 1", True
    return line + ": " + ", ".join(fails) + (" is not below 1" if len(fails) == 1 else " are not below 1"), False


out = {}  # id -> dict(work=..., viz=..., explanation=... (variants only))


# ---------- A. AR(1) variance ----------
def ar1_var(q, phi, s2, variant):
    ans = s2 / (1 - phi * phi)
    check(q["id"] + " AR(1) variance matches key", num(keyed(q)) == ans)
    work = [
        f"Identify: φ = {fmt(phi)} and σ² = {fmt(s2)}.",
        f"Check stationarity: |φ| = {fmt(abs(phi))} < 1, so Var(yₜ) is the same at every t; call it γ₀.",
        "Take variances: Var(yₜ) = φ²Var(yₜ₋₁) + σ², so γ₀ = φ²γ₀ + σ² and γ₀ = σ²/(1 − φ²).",
        f"Substitute: {fmt(s2)}/[1 − {paren(phi)}²] = {fmt(s2)}/(1 − {fmt(phi * phi)}) = {fmt(s2)}/{fmt(1 - phi * phi)} = {fmt(ans)}.",
    ]
    pat = ("alternates in sign and shrinks: ρ(k) = " + paren(phi) + "ᵏ = " if phi < 0
           else "stays positive and decays: ρ(k) = " + fmt(phi) + "ᵏ = ")
    cap = (f"φ = {fmt(phi)}: the ACF {pat}{fmt(phi)}, {fmt(phi ** 2)}, {fmt(phi ** 3)}, … "
           f"The readout 1/(1 − φ²) = {fmt(1 / (1 - phi * phi))} is the variance multiplier: × {fmt(s2)} = {fmt(ans)}.")
    viz = {"type": "ar-acf", "p1": float(phi), "p2": 0, "K": 14, "cap": cap, "show": "ρ₁|Var(yₜ)/σ²ε  (AR(1) only)"}
    expl = None
    if variant:
        traps = []
        for v, why in [(s2 / (1 - phi), "divides by 1 − φ instead of 1 − φ²"),
                       (s2 / (1 + phi * phi), "adds φ² instead of subtracting it"),
                       (s2 * (1 - phi * phi), "multiplies by 1 − φ² instead of dividing")]:
            if v != ans and any(num(o) == v for o in q["options"]):
                traps.append(f"Trap: {fmt(v)} {why}.")
        low = [o for o in q["options"] if num(o) is not None and num(o) < s2]
        chk = (f"Check: 1/(1 − φ²) is always above 1, so Var(yₜ) must exceed σ² = {fmt(s2)}; that rules out "
               + " and ".join(low) + " before any arithmetic.") if low else ""
        expl = (f"A stationary AR(1) has the same variance at every t, so taking variances of yₜ = φyₜ₋₁ + εₜ gives "
                f"γ₀ = φ²γ₀ + σ², hence Var(yₜ) = σ²/(1 − φ²) = {fmt(ans)}. " + " ".join(traps + ([chk] if chk else []))).strip()
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


# ---------- B. AR(1) autocovariance at lag h ----------
def ar1_acov(q, phi, s2, h):
    g0 = s2 / (1 - phi * phi)
    ans = phi ** h * g0
    check(q["id"] + " AR(1) autocovariance matches key", num(keyed(q)) == ans)
    work = [
        f"Identify: φ = {fmt(phi)}, σ² = {fmt(s2)}, lag h = {h}.",
        f"Variance first: γ(0) = σ²/(1 − φ²) = {fmt(s2)}/(1 − {fmt(phi * phi)}) = {fmt(g0)}.",
        "Each extra lag multiplies the autocovariance by φ: γ(h) = φʰγ(0).",
        f"Substitute: γ({h}) = {paren(phi)}^{h} × {fmt(g0)} = {fmt(phi ** h)} × {fmt(g0)} = {fmt(ans)}.",
    ]
    cap = (f"The stems are the autocorrelations ρ(k) = {paren(phi)}ᵏ. The autocovariance is the same picture scaled by "
           f"γ(0) = {fmt(g0)}: γ({h}) = ρ({h}) × {fmt(g0)} = {fmt(phi ** h)} × {fmt(g0)} = {fmt(ans)}.")
    viz = {"type": "ar-acf", "p1": float(phi), "p2": 0, "K": 14, "cap": cap, "show": "ρ₁|ρ₂"}
    traps = []
    for v, why in [(phi ** h, f"is ρ({h}), the autocorrelation, not the autocovariance γ({h})"),
                   (phi ** h * s2, "uses σ² where γ(0) = σ²/(1 − φ²) belongs"),
                   (g0, "is γ(0), the variance, not the autocovariance at lag " + str(h))]:
        if v != ans and any(num(o) == v for o in q["options"]):
            traps.append(f"Trap: {fmt(v)} {why}.")
    expl = (f"For a stationary AR(1), γ(0) = σ²/(1 − φ²) = {fmt(g0)} and each lag multiplies the autocovariance by φ, "
            f"so γ({h}) = φ^{h}γ(0) = {fmt(ans)}. " + " ".join(traps)).strip()
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


# ---------- C. stationarity and invertibility of an ARMA(2, 2) ----------
VERDICT = {(True, True): "Both stationary and invertible", (True, False): "Stationary but not invertible",
           (False, True): "Invertible but not stationary", (False, False): "Neither stationary nor invertible"}


def arma_si(q, p1, p2, t1, t2, variant):
    ar, st = tri_steps(p1, p2, "Φ", "AR")
    ma, iv = tri_steps(t1, t2, "θ", "MA")
    check(q["id"] + " stationarity/invertibility matches key", keyed(q) == VERDICT[(st, iv)])
    work = [
        "Rule: stationarity depends only on the AR polynomial 1 − Φ₁z − Φ₂z², invertibility only on the MA polynomial "
        "1 − θ₁z − θ₂z². A polynomial 1 − a₁z − a₂z² has both roots outside the unit circle exactly when "
        "a₁ + a₂ < 1, a₂ − a₁ < 1 and |a₂| < 1.",
        "AR part: " + ar + (", so stationary." if st else ", so not stationary."),
        "MA part: " + ma + (", so invertible." if iv else ", so not invertible."),
        "Conclude: " + VERDICT[(st, iv)].lower() + ".",
    ]
    where = lambda good, what: "inside the triangle" if good else "outside the triangle (or on its edge)"
    cap = (f"The filled point is (Φ₁, Φ₂) = ({fmt(p1)}, {fmt(p2)}), {where(st, 'AR')}: "
           + ("stationary. " if st else "not stationary. ")
           + f"The ring is (θ₁, θ₂) = ({fmt(t1)}, {fmt(t2)}), tested against the same triangle: "
           + ("invertible." if iv else "not invertible."))
    viz = {"type": "ar2-triangle", "p1": float(p1), "p2": float(p2), "t1": float(t1), "t2": float(t2), "cap": cap,
           "show": "stationary|invertible"}
    expl = None
    if variant:
        edge = [n for n, v in [("Φ₁ + Φ₂", p1 + p2), ("θ₁ + θ₂", t1 + t2)] if v == 1]
        tr = ("Trap: " + edge[0] + " = 1 exactly puts a root on the unit circle; the conditions are strict, so that fails."
              if edge else "Trap: the MA part never affects stationarity, and the AR part never affects invertibility.")
        expl = (f"Test each polynomial against the triangle a₁ + a₂ < 1, a₂ − a₁ < 1, |a₂| < 1: the AR part "
                + ("passes" if st else "fails") + " and the MA part " + ("passes" if iv else "fails")
                + f", so the process is {VERDICT[(st, iv)].lower()}. " + tr)
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


# ---------- D. where the PACF cuts off ----------
def arma_pacf(q, p1, p2, t1, t2, variant):
    if t1 == 0 and t2 == 0:
        p = 2 if p2 else (1 if p1 else 0)
        check(q["id"] + " AR part stationary", inside(p1, p2))
        claim = {0: "α(h) = 0 for all h ≥ 1", 1: "α(h) = 0 for all h ≥ 2", 2: "α(h) = 0 for all h ≥ 3"}[p]
    else:
        p = None
        claim = "α(h) ≠ 0 for all h ≥ 1"
    check(q["id"] + " PACF claim matches key", keyed(q) == claim)
    if p == 0:
        work = ["Identify: every coefficient is 0, so yₜ = εₜ is white noise.",
                "White noise is uncorrelated at every lag, so every partial autocorrelation is 0 as well.",
                "Conclude: α(h) = 0 for all h ≥ 1."]
        tr = "Shortcut: white noise has every autocorrelation and every partial autocorrelation equal to zero."
        head = "With every coefficient 0 the model is white noise"
    elif p:
        model = "AR(1)" if p == 1 else "AR(2)"
        work = [f"Identify: θ₁ = θ₂ = 0, so this is a pure {model} with Φ₁ = {fmt(p1)}" + (f", Φ₂ = {fmt(p2)}." if p == 2 else "."),
                f"Stationary: Φ₁ + Φ₂ = {fmt(p1 + p2)}, Φ₂ − Φ₁ = {fmt(p2 - p1)} and |Φ₂| = {fmt(abs(p2))} are all below 1.",
                f"Rule: the PACF of an AR(p) is non-zero up to lag p and exactly zero after it; here α({p}) = Φ{'₁' if p == 1 else '₂'} = {fmt(p1 if p == 1 else p2)}.",
                f"Conclude: α(h) = 0 for all h ≥ {p + 1}."]
        tr = "Trap: it is the ACF, not the PACF, that cuts off for a pure moving average."
        head = f"With θ₁ = θ₂ = 0 this is a stationary {model}, and the PACF of an AR(p) cuts off after lag p"
    else:
        work = [f"Identify: Φ₁ = Φ₂ = 0 and θ₁ = {fmt(t1)}, so this is a pure MA(1): yₜ = εₜ − {paren(t1)}εₜ₋₁.",
                "Rule: an MA(q) can be inverted into an AR(∞), so its PACF never cuts off; it decays geometrically. It is the ACF that cuts off, after lag q.",
                "Conclude: α(h) ≠ 0 for all h ≥ 1."]
        tr = "Trap: an MA's ACF cuts off after lag q; its PACF tails off forever."
        head = "A pure MA(1) is an AR(∞) in disguise, so its PACF never cuts off"
    cap = {0: "Every stem is zero: white noise.",
           1: "Top: the ACF tails off geometrically. Bottom: the PACF has a single spike at lag 1 and nothing after it.",
           2: "Top: the ACF tails off. Bottom: the PACF has spikes at lags 1 and 2 and is exactly zero from lag 3.",
           None: "Top: the ACF is a single spike at lag 1, then zero. Bottom: the PACF decays but never reaches zero: the mirror image of an AR(1)."}[p]
    viz = {"type": "arma-acf", "p1": float(p1), "p2": float(p2), "t1": float(t1), "t2": 0, "K": 8, "cap": cap,
           "show": "α(1)|α(2)|α(3)|PACF cuts off"}
    expl = (head + f": {claim}. " + tr) if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


# ---------- E. ARMA or ARIMA: look for a unit root ----------
def arima(q, p1, p2, t1, t2, variant):
    qq = 2 if t2 else (1 if t1 else 0)
    unit = p1 + p2 == 1
    if unit:
        a = -p2                      # 1 − Φ₁z − Φ₂z² = (1 − z)(1 − az) with a = −Φ₂
        check(q["id"] + " factorisation", 1 + a == p1 and -a == p2)
        pr = 1 if a else 0
        name = f"ARIMA({pr}, 1, {qq}) process"
        fac = f"1 − {fmt(p1)}z" + (f" − {paren(p2)}z²" if p2 else "") + f" = (1 − z)" + (f"(1 − {paren(a)}z)" if a else "")
        work = [f"Identify: Φ₁ = {fmt(p1)}, Φ₂ = {fmt(p2)}, θ₁ = {fmt(t1)}, θ₂ = {fmt(t2)}.",
                f"Unit root test: at z = 1 the AR polynomial is 1 − Φ₁ − Φ₂ = 1 − {fmt(p1 + p2)} = 0, so z = 1 is a root.",
                "Factor out (1 − z): " + fac + ".",
                f"Difference once: Δyₜ has AR order {pr}" + (f" (coefficient {fmt(a)})" if a else "") + f" and MA order {qq}.",
                f"Conclude: ARIMA({pr}, 1, {qq})."]
        cap = (f"The point (Φ₁, Φ₂) = ({fmt(p1)}, {fmt(p2)}) sits on the edge Φ₁ + Φ₂ = 1 of the stationarity triangle: "
               "a root exactly at z = 1, which differencing removes.")
        tr = f"Trap: Φ₁ + Φ₂ = 1 means a unit root, so this is not a stationary ARMA(2, {qq}); one AR factor is the difference operator."
        head = "The AR polynomial vanishes at z = 1, so one factor is (1 − z): difference once"
    else:
        check(q["id"] + " stationary", inside(p1, p2))
        pr = 2 if p2 else (1 if p1 else 0)
        name = f"ARMA({pr}, {qq}) process"
        work = [f"Identify: Φ₁ = {fmt(p1)}, Φ₂ = {fmt(p2)}, θ₁ = {fmt(t1)}, θ₂ = {fmt(t2)}.",
                f"Unit root test: 1 − Φ₁ − Φ₂ = {fmt(1 - p1 - p2)} ≠ 0, so z = 1 is not a root; the triangle conditions hold, so the AR part is stationary.",
                f"No differencing: the orders are read straight off, AR order {pr} and MA order {qq}.",
                f"Conclude: ARMA({pr}, {qq})."]
        cap = f"The point (Φ₁, Φ₂) = ({fmt(p1)}, {fmt(p2)}) lies strictly inside the triangle: stationary, no unit root."
        tr = f"Check: Φ₁ + Φ₂ = {fmt(p1 + p2)} < 1, so there is no unit root and no 'I' in the name."
        head = "There is no unit root, so no differencing"
    check(q["id"] + " ARIMA class matches key", keyed(q) == name)
    viz = {"type": "ar2-triangle", "p1": float(p1), "p2": float(p2), "cap": cap, "show": "AR: φ₁ + φ₂|stationary"}
    expl = (head + f"; the model is an {name.replace(' process', '')}. " + tr) if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


# ---------- F. spectral density of an MA(1) ----------
def ma1_spec(q, c, s2):
    a, b = 1 + c * c, 2 * c
    sc = "" if s2 == 1 else fmt(s2)
    sign = "+" if b > 0 else "−"
    ans = f"{sc}[{fmt(a)} {sign} {fmt(abs(b))}cos(2πω)]"
    check(q["id"] + " MA(1) spectrum matches key", keyed(q) == ans)
    work = [f"Identify: yₜ = εₜ + cεₜ₋₁ with c = {fmt(c)} and σ² = {fmt(s2)}.",
            "Expand: |1 + ce^(−2πiω)|² = (1 + ce^(−2πiω))(1 + ce^(2πiω)) = 1 + c² + 2c cos(2πω).",
            f"Substitute: 1 + c² = 1 + {fmt(c * c)} = {fmt(a)} and 2c = {fmt(b)}.",
            f"Conclude: f(ω) = σ²|1 + ce^(−2πiω)|² = {ans}."]
    where = ("low frequencies: neighbouring values move together and the series is smooth"
             if c > 0 else "high frequencies: neighbouring values tend to reverse and the series is jagged")
    cap = (f"The spectrum of yₜ = εₜ {'+' if c > 0 else '−'} {fmt(abs(c))}εₜ₋₁, drawn against angular frequency 2πω from 0 to π "
           f"with σ² = 1: c {'>' if c > 0 else '<'} 0 puts the variance at {where}.")
    viz = {"type": "spectral", "kind": 2, "phi": float(-c), "cap": cap}
    expl = (f"An MA(1) spectrum is σ² times |1 + ce^(−2πiω)|² = 1 + c² + 2c cos(2πω); with c = {fmt(c)}, f(ω) = {ans}. "
            "Trap: the sign of the cosine term follows the sign of c; a reciprocal [·]⁻¹ is the shape of an AR(1) spectrum.")
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


# ---------- the variants ----------
V = json.load(open(VAR, encoding="utf-8"))
COEF = r"Φ₁ = (\S+), Φ₂ = (\S+), θ₁ = (\S+), θ₂ = (\S+?),? "
for q in V["items"]:
    st, qid = q["stem"], q["id"]
    fam = qid.split("-")[1]
    if fam == "id114568":
        m = re.search(r"yₜ = (\S+) yₜ₋₁ \+ εₜ with E\(εₜ\) = 0 and E\(εₜ²\) = (\d+)", st)
        ar1_var(q, g(m.group(1)), F(m.group(2)), True)
    elif fam == "id114605":
        m = re.search(r"yₜ = (\S+) yₜ₋₁ \+ εₜ, where \{εₜ\} is white noise with variance (\d+), the autocovariance at lag (\d)", st)
        ar1_acov(q, g(m.group(1)), F(m.group(2)), int(m.group(3)))
    elif fam in ("id114603", "id114607", "id114606"):
        m = re.search(COEF, st)
        p1, p2, t1, t2 = (g(x.rstrip(",")) for x in m.groups())
        {"id114603": arma_si, "id114607": arma_pacf, "id114606": arima}[fam](q, p1, p2, t1, t2, True)
    elif fam == "id114604":
        m = re.search(r"yₜ = εₜ ([+−]) (\S+)εₜ₋₁ has white-noise variance (\d+)", st)
        c = g(m.group(2)) * (1 if m.group(1) == "+" else -1)
        ma1_spec(q, c, F(m.group(3)))
check("all 60 variants solved", sum(1 for k in out if k.startswith("j26v-")) == 60)

# ---------- the six source questions: numbers taken from the printed stems ----------
S = json.load(open(SRC, encoding="utf-8"))
src = {q["id"]: q for q in S["items"]}
ar1_var(src["j26-id114568"], F(3, 5), F(4), False)
arma_si(src["j26-id114603"], F(2, 5), F(3, 10), F(3, 5), F(2, 5), False)
arma_pacf(src["j26-id114607"], F(3, 5), F(3, 10), F(0), F(0), False)
arima(src["j26-id114606"], F(3, 5), F(2, 5), F(1, 2), F(0), False)
# Q605 asks for the whole autocovariance function, not one lag
q605 = src["j26-id114605"]
check("605 key is (0.6)^h/0.64", keyed(q605) == "(0.6)^h/0.64" and F(1) / (1 - F(9, 25)) == 1 / F(16, 25))
out["j26-id114605"] = dict(work=[
    "Identify: Φ₂ = θ₁ = θ₂ = 0, so yₜ = 0.6yₜ₋₁ + εₜ is an AR(1) with φ = 0.6 and σ² = 1.",
    "Variance: r(0) = σ²/(1 − φ²) = 1/(1 − 0.36) = 1/0.64.",
    "Each lag multiplies by φ: r(h) = φʰr(0).",
    "Conclude: r(h) = (0.6)ʰ/0.64 for h = 0, 1, 2, …"],
    viz={"type": "ar-acf", "p1": 0.6, "p2": 0, "K": 14, "show": "ρ₁|Var(yₜ)/σ²ε  (AR(1) only)",
         "cap": "The stems are ρ(h) = (0.6)ʰ: 0.6, 0.36, 0.216, … Multiply each by r(0) = 1/0.64 = 1.5625 to get the autocovariance; (0.6)ʰ alone is the autocorrelation."},
    explanation=None)
# Q604's key follows the plus-sign convention (see its explanation), so it gets the chart only, with that said.
out["j26-id114604"] = dict(work=None, explanation=None, viz={
    "type": "spectral", "kind": 2, "phi": -0.7,
    "cap": "The keyed spectrum 1.49 + 1.4cos(2πω) is that of yₜ = εₜ + 0.7εₜ₋₁ (plus-sign convention): its variance sits at low frequencies. Drawn against 2πω from 0 to π with σ² = 1."})
check("605 r(1) = 0.6/0.64 = 0.9375", F(3, 5) / F(16, 25) == F(15, 16))

print(f"all {ok} checks passed ({len(out)} questions)")

if "--write" in sys.argv:
    def apply(doc, variant):
        n = 0
        for q in doc["items"]:
            o = out.get(q["id"])
            if not o:
                continue
            if o.get("work"):
                q["work"] = o["work"]
            if o.get("viz"):
                q["viz"] = o["viz"]
            if variant and o.get("explanation"):
                q["explanation"] = o["explanation"]
            if not variant and o.get("work"):
                # the steps now carry the working; keep the idea, the traps and the official answer
                q["explanation"] = re.sub(r"\s*Working: .*?(?=Official answer:)", " ", q["explanation"], flags=re.S).strip()
            n += 1
        return n
    for path, doc, variant in [(VAR, V, True), (SRC, S, False)]:
        n = apply(doc, variant)
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        txt = json.dumps(doc, ensure_ascii=False, indent=1)
        open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + (nl if raw.endswith(("\n",)) else ""))
        print("wrote", path, n)
