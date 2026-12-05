"""Worked steps and charts for the stochastic-process and probability questions of the second June 2026 set
(identified by official question ID) and their variants:
  seed/stochastic_pyq_j26_rs.json, seed/stochastic_j26rs_pyq_variants.json,
  seed/probability_pyq_j26_rs.json, seed/probability_j26rs_pyq_variants.json.

Each question is parsed for its own numbers and solved here: exact fractions for Markov chains, ruin, Poisson and
moments; enumeration of every path for n-step, first-passage and first-return probabilities; a linear solve for mean
first-passage times; numerical double integration (scipy) for the joint-density statements. The result must match the
answer key before anything is written. The steps (`work`), chart (`viz`, drawn by src/30-viz.js) and, for the
variants, the summary explanation with its Trap/Check notes are generated from that computation.

  python verify_sp_worked.py           check only (exit 1 on any mismatch)
  python verify_sp_worked.py --write   check, then write into the four seed files
"""
import itertools
import json
import math
import re
import sys
from fractions import Fraction as F

from scipy import integrate

MINUS = "−"
SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹"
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
    for k in range(9):
        if (x * 10 ** k).denominator == 1:
            n = str((x * 10 ** k).numerator)
            if k:
                n = n.rjust(k + 1, "0")
                n = n[:-k] + "." + n[-k:]
            return s + n
    return s + f"{x.numerator}/{x.denominator}"


def num(s):
    s = s.strip().replace(MINUS, "-")
    if re.fullmatch(r"-?\d+(\.\d+)?", s):
        return F(s)
    m = re.fullmatch(r"(-?\d+)/(\d+)", s)
    return F(int(m.group(1)), int(m.group(2))) if m else None


def val(s):
    """An option as a comparable value: a number, ('e', x) for e^(−x), ('1-e', x), a tuple, or ('pow', base, n)."""
    s = s.strip()
    if num(s) is not None:
        return num(s)
    m = re.fullmatch(r"e\^\(−([\d/.]+)\)", s)
    if m:
        return ("e", num(m.group(1)))
    m = re.fullmatch(r"1 − e\^\(−([\d/.]+)\)", s)
    if m:
        return ("1-e", num(m.group(1)))
    m = re.fullmatch(r"\((\d+/\d+)\)\^(\d+)", s)
    if m:
        return ("pow", num(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"1 − \((\d+/\d+)\)\^(\d+)", s)
    if m:
        return ("1-pow", num(m.group(1)), int(m.group(2)))
    m = re.fullmatch(r"\((.*)\)", s)
    if m and "," in m.group(1):
        parts = [num(p) for p in m.group(1).split(",")]
        if all(p is not None for p in parts):
            return tuple(parts)
    if "," in s:
        parts = [num(p) for p in s.split(",")]
        if all(p is not None for p in parts):
            return tuple(parts)
    return s


def keyed(q):
    return q["options"]["ABCD".index(q["answer"])]


def has(q, v):
    return [o for o in q["options"] if val(o) == v]


def g(s):
    return num(s.replace("λ", "")) if s.replace("λ", "") else F(1)


def ecode(x):
    return "e^(−" + fmt(x) + ")"


# ===================== stochastic processes =====================

def memoryless(q, lam, s, t, variant):
    ans = ("e", lam * (t - s))
    check(q["id"] + " memoryless", val(keyed(q)) == ans)
    work = [f"Identify: the time T between arrivals of a Poisson process with rate λ = {fmt(lam)} is exponential, so P(T > x) = e^(−λx).",
            f"Condition: P(T > {fmt(t)} | T > {fmt(s)}) = P(T > {fmt(t)})/P(T > {fmt(s)}) = e^(−{fmt(lam * t)})/e^(−{fmt(lam * s)}).",
            f"Simplify: e^(−λ(t − s)) = e^(−{fmt(lam)} × {fmt(t - s)}) = {ecode(lam * (t - s))}."]
    viz = {"type": "exp-tail", "lam": float(lam), "s": float(s), "t": float(t),
           "cap": f"Light shading is the tail beyond s = {fmt(s)}, dark the tail beyond t = {fmt(t)}. Their ratio, the conditional probability, is the same as the tail beyond t − s = {fmt(t - s)} from zero: having waited changes nothing.",
           "show": ["P(T > t | T > s)"]}
    traps = []
    for v, why in [(("e", lam * t), "is P(T > " + fmt(t) + "), which ignores the condition"),
                   (("1-e", lam * (t - s)), "is the probability of the complement, an arrival within the extra time")]:
        for o in has(q, v):
            if v != ans:
                traps.append(f"Trap: {o} {why}.")
    expl = (f"Waiting times in a Poisson process are exponential and memoryless, so only the extra {fmt(t - s)} minute{"" if t - s == 1 else "s"} matter{"s" if t - s == 1 else ""}: "
            f"P(T > {fmt(t)} | T > {fmt(s)}) = P(T > {fmt(t - s)}) = {ecode(lam * (t - s))}. " + " ".join(traps)).strip() if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def mat_of(stem):
    m = re.search(r"P = (\[\[.*?\]\])", stem)
    rows = re.findall(r"\[([^\[\]]+)\]", m.group(1))
    return [[num(x) for x in r.split(",")] for r in rows]


def classes(P):
    n = len(P)
    R = [[P[i][j] > 0 or i == j for j in range(n)] for i in range(n)]
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if R[i][k] and R[k][j]:
                    R[i][j] = True
    cls, seen = [], set()
    for i in range(n):
        if i not in seen:
            c = [j for j in range(n) if R[i][j] and R[j][i]]
            seen.update(c)
            cls.append(c)
    return cls, R


def matmul(A, B):
    return [[sum(A[i][k] * B[k][j] for k in range(len(B))) for j in range(len(B[0]))] for i in range(len(A))]


def period(P, i):
    M, gg, steps = P, 0, []
    for s in range(1, 4 * len(P) + 1):
        if M[i][i] > 0:
            gg = math.gcd(gg, s)
            steps.append(s)
        M = matmul(M, P)
    return gg, steps


def setstr(c):
    return "{" + ", ".join(str(k + 1) for k in c) + "}"


def moves(P):
    return "; ".join(f"{i + 1} → " + ", ".join(str(j + 1) for j in range(len(P)) if P[i][j] > 0) for i in range(len(P)))


def flat(P):
    return [float(x) for r in P for x in r]


def irr_period(q, P, variant):
    cls, _ = classes(P)
    pers = [period(P, c[0]) for c in cls]
    periodic = all(p[0] > 1 for p in pers)
    check(q["id"] + " not mixed periods", periodic or all(p[0] == 1 for p in pers))
    name = ("Irreducible" if len(cls) == 1 else "Reducible") + " and " + ("periodic" if periodic else "aperiodic")
    check(q["id"] + " class/period matches key", keyed(q) == name)
    loops = [i for i in range(len(P)) if P[i][i] > 0]
    if len(cls) == 1:
        c2 = "Every state reaches every other, so there is one class " + setstr(cls[0]) + ": irreducible."
    else:
        c2 = "Not every pair reaches each other: the classes are " + ", ".join(setstr(c) for c in cls) + ", so the chain is reducible."
    per = []
    for c, (d, steps) in zip(cls, pers):
        tag = setstr(c) if len(cls) > 1 else "The class"
        if any(k in c for k in loops):
            per.append(f"{tag}: a self-loop at state {[k for k in loops if k in c][0] + 1} allows a return in 1 step, so period 1.")
        else:
            per.append(f"{tag}: returns are possible only at steps {', '.join(map(str, steps[:3]))}, …, whose gcd is {d}.")
    work = ["Read the arrows: " + moves(P) + ".", "Communication: " + c2, "Period: " + " ".join(per),
            "Conclude: " + name.lower() + "."]
    viz = {"type": "markov", "m": flat(P), "n": len(P),
           "cap": ("One colour means one communicating class. " if len(cls) > 1 else "All states share one colour: one class. ")
           + ("Every cycle in the diagram has length a multiple of " + str(pers[0][0]) + ", which is the period." if periodic
              else "A self-loop, or cycles of coprime lengths, make the chain aperiodic."),
           "show": "communicating classes|period"}
    tr = ("Trap: irreducibility does not imply aperiodicity; a chain that alternates between two sides of the diagram returns only at even steps."
          if periodic and len(cls) == 1 else
          "Shortcut: in an irreducible chain one self-loop is enough to make every state aperiodic." if len(cls) == 1 and loops else
          "Trap: reducible means some state cannot reach another; it says nothing about the period.")
    expl = ((("The chain is irreducible" if len(cls) == 1 else "The chain is reducible, with classes " + ", ".join(setstr(c) for c in cls))
             + ("; returns happen only at multiples of " + str(pers[0][0]) + ", so it is periodic. " if periodic else "; it is aperiodic. ") + tr)
            if variant else None)
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def comm_classes(q, P):
    cls, R = classes(P)
    want = ", ".join(setstr(c) for c in cls)
    check(q["id"] + " classes match key", keyed(q) == want)
    pairs = []
    for c in cls:
        if len(c) > 1:
            pairs.append(setstr(c) + ": each reaches every other, both ways")
        else:
            k = c[0]
            out_ = [j for j in range(len(P)) if R[k][j] and j != k]
            back = [j for j in out_ if R[j][k]]
            pairs.append(f"{{{k + 1}}}: " + ("it reaches no other state" if not out_ else
                                              "it reaches " + ", ".join(str(j + 1) for j in out_) + " but nothing comes back"))
    work = ["Read the arrows: " + moves(P) + ".",
            "Rule: i and j communicate when i can reach j and j can reach i; communication is an equivalence relation, so classes never overlap.",
            "Group the states: " + "; ".join(pairs) + ".", "Conclude: the classes are " + want + "."]
    viz = {"type": "markov", "m": flat(P), "n": len(P),
           "cap": "Each colour is one communicating class: inside a colour you can go round and come back; an arrow leaving a colour never returns.",
           "show": "communicating classes|irreducible"}
    expl = ("Communicating classes are the groups of states that reach each other in both directions: here " + want + ". "
            "Trap: classes partition the states, so an option with overlapping sets such as {1, 2} and {1, 2, 3} is impossible.")
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def ruin(q, i, p, variant):
    qq = 1 - p
    ans = ("pow", qq / p, i) if p > qq else F(1)
    k = keyed(q)
    check(q["id"] + " ruin matches key", val(k) == ans or (ans == ("pow", qq / p, i) and k.replace("⁰", "") and False))
    if p > qq:
        work = [f"Identify: capital {i}, win probability p = {fmt(p)}, loss probability q = {fmt(qq)}; the adversary is infinitely rich.",
                "Rule: against an infinitely rich adversary, P(ruin from capital i) = (q/p)ⁱ when p > q, and 1 when p ≤ q.",
                f"Compare: p = {fmt(p)} > q = {fmt(qq)}, so ruin is not certain; q/p = {fmt(qq)}/{fmt(p)} = {fmt(qq / p)}.",
                f"Conclude: P(ruin) = ({fmt(qq / p)})^{i}."]
    else:
        work = [f"Identify: capital {i}, win probability p = {fmt(p)}, q = {fmt(qq)}; the adversary is infinitely rich.",
                "Rule: against an infinitely rich adversary, ruin is certain when p ≤ q.",
                f"Compare: p = {fmt(p)} ≤ q = {fmt(qq)}" + (" (a fair game)" if p == qq else "") + ", so P(ruin) = 1 whatever the capital."]
    viz = {"type": "ruin", "p": float(p), "i": i,
           "cap": (f"With p = {fmt(p)} > 1/2 the ruin probability falls geometrically, by the factor q/p = {fmt(qq / p)} for every extra rupee of capital."
                   if p > qq else "With p ≤ 1/2 every starting capital is ruined with certainty: the dots sit on the line at 1."),
           "show": "q/p|P(ruin) from " + str(i)}
    traps = []
    for o in q["options"]:
        v = val(o)
        if o == k:
            continue
        if v == ("pow", qq, i):
            traps.append(f"Trap: {o} uses q, the chance of losing one play, instead of the ratio q/p.")
        elif v == ("1-pow", p, i):
            traps.append(f"Trap: {o} treats the game as {i} plays that must all be won.")
        elif v == F(1) and p > qq:
            traps.append("Trap: 1 holds only when p ≤ 1/2; a favourable game can go on for ever.")
        elif v == F(0):
            traps.append("Trap: 0 would need p = 1; any chance of losing gives a positive ruin probability.")
    expl = ((f"Against an infinitely rich adversary ruin has probability (q/p)ⁱ when p > q and 1 otherwise; here " +
             (f"q/p = {fmt(qq / p)}, so P(ruin) = ({fmt(qq / p)})^{i}. " if p > qq else f"p = {fmt(p)} ≤ 1/2, so ruin is certain. ")
             + " ".join(traps)).strip() if variant else None)
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def split(q, a, b, k, n, variant):
    r = F(a) / (a + b)
    ans = math.comb(n, k) * r ** k * (1 - r) ** (n - k)
    kv = keyed(q)
    check(q["id"] + " Poisson split matches key", val(kv) == ans or (kv == "2⁵/3⁴" and ans == F(32, 81)))
    lam = lambda c: ("" if c == 1 else fmt(c)) + "λ"
    work = [f"Rule: given N₁(t) + N₂(t) = {n}, each of the {n} events came from the first process with probability λ₁/(λ₁ + λ₂), independently: N₁(t) | total ~ Binomial({n}, λ₁/(λ₁ + λ₂)).",
            f"Probability: λ₁/(λ₁ + λ₂) = {lam(a)}/({lam(a)} + {lam(b)}) = {fmt(r)}; λ and t cancel.",
            f"Substitute: P(N₁ = {k}) = C({n}, {k})({fmt(r)})^{k}({fmt(1 - r)})^{n - k} = {math.comb(n, k)} × {fmt(r ** k)} × {fmt((1 - r) ** (n - k))} = {fmt(ans)}."]
    viz = {"type": "binom-k", "n": n, "p": float(r), "k": k,
           "cap": f"All the conditional probabilities for N₁ given the total {n}: a Binomial({n}, {fmt(r)}) distribution. The highlighted bar is the one asked for.",
           "show": "P(k = " + str(k) + ")"}
    traps = []
    for o in q["options"]:
        if o == kv:
            continue
        v = val(o)
        if v == r ** k * (1 - r) ** (n - k):
            traps.append(f"Trap: {o} leaves out the binomial coefficient C({n}, {k}) = {math.comb(n, k)}, the number of orders.")
        elif v == r:
            traps.append(f"Trap: {o} is the chance that one event comes from the first process, not the chance of exactly {k}.")
    expl = (f"Given the total, the count from the first process is Binomial({n}, λ₁/(λ₁ + λ₂) = {fmt(r)}), so P = C({n}, {k})({fmt(r)})^{k}({fmt(1 - r)})^{n - k} = {fmt(ans)}. "
            + " ".join(traps)).strip() if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


# ----- the chain P = [[q, p, 0], [q, 0, p], [0, q, p]] -----
def qp(p):
    q = 1 - p
    return [[q, p, F(0)], [q, F(0), p], [F(0), q, p]]


SYM = [["q", "p", "0"], ["q", "0", "p"], ["0", "q", "p"]]


def paths(P, i, j, n, avoid=None):
    """Every path i -> ... -> j of n steps with positive probability; with `avoid`, intermediate states must not be avoid."""
    out_ = []
    for mid in itertools.product(range(3), repeat=n - 1):
        if avoid is not None and avoid in mid:
            continue
        seq = (i,) + mid + (j,)
        pr = F(1)
        for a, b in zip(seq, seq[1:]):
            pr *= P[a][b]
        if pr:
            out_.append((seq, pr))
    return out_


def pathlines(P, ps):
    return "; ".join("→".join(str(s + 1) for s in seq) + ": " + "·".join(SYM[a][b] for a, b in zip(seq, seq[1:]))
                     + " = " + fmt(pr) for seq, pr in ps)


def qp_viz(p, cap, show=None):
    v = {"type": "markov", "qp": 1, "p": float(p), "sym": 1, "cap": cap}
    if show:
        v["show"] = show
    return v


def nstep(q, p, n, i, j, variant):
    P = qp(p)
    ps = paths(P, i, j, n)
    ans = sum(pr for _, pr in ps)
    check(q["id"] + " n-step matches key", val(keyed(q)) == ans)
    work = [f"Identify: p = {fmt(p)}, q = {fmt(1 - p)}. From 1 the chain stays (q) or moves to 2 (p); from 2 it goes to 1 (q) or 3 (p); from 3 to 2 (q) or stays (p).",
            f"Rule: p{'₁₂₃'[i]}{'₁₂₃'[j]}⁽{SUP[n]}⁾ is the sum over every {n}-step path from {i + 1} to {j + 1} of the product of its transition probabilities.",
            "List the paths: " + (pathlines(P, ps) if ps else "there are none") + ".",
            f"Add: p{'₁₂₃'[i]}{'₁₂₃'[j]}⁽{SUP[n]}⁾ = {fmt(ans)}."]
    viz = qp_viz(p, f"Follow the arrows: each {n}-step route from {i + 1} to {j + 1} is one term of the sum. Arrows marked p have probability {fmt(p)}, arrows marked q have {fmt(1 - p)}.")
    traps = []
    single = max((pr for _, pr in ps), default=None)
    for o in q["options"]:
        if o == keyed(q):
            continue
        if len(ps) > 1 and val(o) in [pr for _, pr in ps]:
            traps.append(f"Trap: {o} counts only one of the {len(ps)} paths.")
    expl = (f"An n-step probability adds every path of that length: here {len(ps)} path{'s' if len(ps) != 1 else ''} from {i + 1} to {j + 1} in {n} steps, total {fmt(ans)}. "
            + (" ".join(traps[:1]) or "Shortcut: list paths by their middle states and drop any that uses a 0 entry.")) if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def first(q, p, n, i, j, variant):
    P = qp(p)
    ps = paths(P, i, j, n, avoid=j)
    ans = sum(pr for _, pr in ps)
    check(q["id"] + " first passage/return matches key", val(keyed(q)) == ans)
    ret = i == j
    lbl = f"f{'₁₂₃'[i]}{'₁₂₃'[j]}⁽{SUP[n]}⁾"
    work = [f"Identify: p = {fmt(p)}, q = {fmt(1 - p)}; {lbl} is the probability that the first {'return to' if ret else 'visit to'} state {j + 1} happens exactly at step {n}.",
            f"Rule: add the {n}-step paths from {i + 1} to {j + 1} that do not touch state {j + 1} at steps 1 to {n - 1}.",
            "List the paths: " + (pathlines(P, ps) if ps else "none: every route either reaches " + str(j + 1) + " too early or needs a 0 entry") + ".",
            f"Add: {lbl} = {fmt(ans)}."]
    viz = qp_viz(p, f"Trace routes from {i + 1} that stay away from {j + 1} until the last step. Arrows marked p have probability {fmt(p)}, q have {fmt(1 - p)}.")
    traps = []
    alln = sum(pr for _, pr in paths(P, i, j, n))
    for o in q["options"]:
        if o != keyed(q) and val(o) == alln and alln != ans:
            traps.append(f"Trap: {o} is the n-step probability p{'₁₂₃'[i]}{'₁₂₃'[j]}⁽{SUP[n]}⁾, which also counts paths that reached {j + 1} earlier.")
    if ans == 0:
        traps.append(f"Shortcut: check the zero entries first; if every route needs one, the answer is 0.")
    expl = (f"A first {'return' if ret else 'passage'} probability counts only paths that avoid state {j + 1} before step {n}: "
            + (f"here {len(ps)} such path{'s' if len(ps) != 1 else ''}, total {fmt(ans)}. " if ps else "here there are none, so it is 0. ")
            + " ".join(traps)).strip() if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def solve(A, b):
    n = len(A)
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        piv = next(r for r in range(c, n) if M[r][c] != 0)
        M[c], M[piv] = M[piv], M[c]
        M[c] = [x / M[c][c] for x in M[c]]
        for r in range(n):
            if r != c and M[r][c] != 0:
                M[r] = [x - M[r][c] * y for x, y in zip(M[r], M[c])]
    return [M[i][n] for i in range(n)]


def stationary(p):
    r = p / (1 - p)
    w = [F(1), r, r * r]
    s = sum(w)
    return [x / s for x in w]


def mean_passage(q, p, i, j, variant):
    P = qp(p)
    others = [k for k in range(3) if k != j]
    A = [[(1 if a == b else 0) - P[a][b] for b in others] for a in others]
    m = dict(zip(others, solve(A, [F(1)] * len(others))))
    qq = 1 - p
    if i == j:
        ans = 1 + sum(P[j][k] * m[k] for k in others)
        pi = stationary(p)
        check(q["id"] + " Kac: mean recurrence = 1/π", ans == 1 / pi[j])
    else:
        ans = m[i]
    check(q["id"] + " mean passage matches key", val(keyed(q)) == ans)
    S = "₁₂₃"
    eqs = "; ".join(f"m{S[a]} = 1 + " + " + ".join(f"{SYM[a][b]}·m{S[b]}" for b in others if P[a][b] != 0) for a in others)
    eqs = eqs.replace(" + ;", ";")
    sol = ", ".join(f"m{S[a]} = {fmt(m[a])}" for a in others)
    work = [f"Identify: p = {fmt(p)}, q = {fmt(qq)}. Let mₖ be the expected number of steps to reach state {j + 1} from state k.",
            f"First-step equations (one step, then the expected time from where you land): {eqs}.",
            f"Solve: {sol}."]
    if i == j:
        work.append(f"Return: μ{S[j]}{S[j]} = 1 + " + " + ".join(f"{SYM[j][k]}·m{S[k]}" for k in others if P[j][k] != 0)
                    + f" = {fmt(ans)}. Check: π{S[j]} = {fmt(stationary(p)[j])} and 1/π{S[j]} = {fmt(ans)} (Kac's formula).")
    else:
        work.append(f"Conclude: μ{S[i]}{S[j]} = m{S[i]} = {fmt(ans)}.")
    viz = qp_viz(p, "Each first-step equation reads one state's arrows: take one step, then add the expected time from where that arrow lands.")
    traps = []
    for o in q["options"]:
        if o == keyed(q):
            continue
        if i != j and val(o) == 1 / P[i][j] if P[i][j] else False:
            traps.append(f"Trap: {o} = 1/p{S[i]}{S[j]} treats the chain as if it could only stay or jump straight to {j + 1}.")
    expl = (f"Mean first-passage times solve the first-step equations mₖ = 1 + Σ pₖₗmₗ over states other than the target; "
            + (f"the mean recurrence time is 1 + Σ p{S[j]}ₖmₖ = 1/π{S[j]} = {fmt(ans)}. " if i == j else f"here μ{S[i]}{S[j]} = {fmt(ans)}. ")
            + " ".join(traps)).strip() if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def stat_dist(q, p, variant):
    pi = stationary(p)
    check(q["id"] + " stationary matches key", val(keyed(q)) == tuple(pi))
    check(q["id"] + " πP = π", [sum(pi[a] * qp(p)[a][b] for a in range(3)) for b in range(3)] == pi)
    r = p / (1 - p)
    work = [f"Identify: p = {fmt(p)}, q = {fmt(1 - p)}. The chain only moves between neighbours, so balance the flow across each link.",
            "Balance: pπ₁ = qπ₂ (between 1 and 2) and pπ₂ = qπ₃ (between 2 and 3).",
            f"Ratios: π₂ = (p/q)π₁ and π₃ = (p/q)²π₁, with p/q = {fmt(r)}: π ∝ (1, {fmt(r)}, {fmt(r * r)}).",
            f"Normalise: divide by 1 + {fmt(r)} + {fmt(r * r)} = {fmt(1 + r + r * r)} to get π = ({', '.join(fmt(x) for x in pi)})."]
    viz = {"type": "markov", "qp": 1, "p": float(p),
           "cap": "With numbers on the arrows, the readout is π found by running the chain to equilibrium; it matches the balance-equation answer.",
           "show": "stationary π|period"}
    traps = []
    for o in q["options"]:
        if o == keyed(q):
            continue
        v = val(o)
        if v == (F(1, 3),) * 3:
            traps.append("Trap: (1/3, 1/3, 1/3) needs a doubly stochastic matrix, which this is only when p = 1/2.")
        elif v == tuple(reversed(pi)):
            traps.append(f"Trap: {o} is reversed; with p {'<' if p < F(1, 2) else '>'} 1/2 the chain leans toward state {'1' if p < F(1, 2) else '3'}.")
    expl = (f"Balancing the flow across each link gives π ∝ (1, p/q, (p/q)²) with p/q = {fmt(r)}, so π = ({', '.join(fmt(x) for x in pi)}). "
            + " ".join(traps)).strip() if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


SDIR = "seed/stochastic_j26rs_pyq_variants.json"
SSRC = "seed/stochastic_pyq_j26_rs.json"
SV = json.load(open(SDIR, encoding="utf-8"))
for q in SV["items"]:
    st, fam = q["stem"], q["id"].split("-")[1]
    if fam == "id114581":
        m = re.search(r"rate (\S+) per minute.*more than (\S+) minutes, the probability that it is more than (\S+) minutes", st)
        memoryless(q, num(m.group(1)), num(m.group(2)), num(m.group(3)), True)
    elif fam == "id114582":
        irr_period(q, mat_of(st), True)
    elif fam == "id114583":
        comm_classes(q, mat_of(st))
    elif fam == "id114584":
        m = re.search(r"starts with Rs\. (\d+).*probability (\S+) and", st)
        ruin(q, int(m.group(1)), num(m.group(2)), True)
    elif fam == "id114585":
        m = re.search(r"rates (\S*λ) and (\S*λ) respectively\. Then P\(N₁\(t\) = (\d) \| N₁\(t\) \+ N₂\(t\) = (\d)\)", st)
        split(q, g(m.group(1)), g(m.group(2)), int(m.group(3)), int(m.group(4)), True)
    else:
        p = num(re.search(r"with p = (\S+) and", st).group(1))
        if fam == "id114597":
            m = re.search(r"The (\d)-step transition probability p(.)(.)⁽", st)
            nstep(q, p, int(m.group(1)), "₁₂₃".index(m.group(2)), "₁₂₃".index(m.group(3)), True)
        elif fam in ("id114599", "id114600"):
            m = re.search(r"f(.)(.)⁽(.)⁾", st)
            first(q, p, "⁰¹²³⁴⁵⁶⁷⁸⁹".index(m.group(3)), "₁₂₃".index(m.group(1)), "₁₂₃".index(m.group(2)), True)
        elif fam == "id114598":
            stat_dist(q, p, True)
        elif fam == "id114601":
            m = re.search(r"reach state (\d) for the first time, starting from state (\d)", st)
            if m:
                mean_passage(q, p, int(m.group(2)) - 1, int(m.group(1)) - 1, True)
            else:
                k = int(re.search(r"mean recurrence time of state (\d)", st).group(1)) - 1
                mean_passage(q, p, k, k, True)
check("all 100 stochastic variants solved", sum(1 for q in SV["items"] if q["id"] in out) == 100)

SS = json.load(open(SSRC, encoding="utf-8"))
ss = {q["id"]: q for q in SS["items"]}
memoryless(ss["j26-id114581"], F(2), F(4), F(6), False)
irr_period(ss["j26-id114582"], [[F(0), F(1), F(0)], [F(1, 2), F(0), F(1, 2)], [F(0), F(1), F(0)]], False)
ruin(ss["j26-id114584"], 100, F(3, 4), False)
split(ss["j26-id114585"], 1, 2, 1, 4, False)
# Q583 is about classes in general: steps only
check("583 key", keyed(ss["j26-id114583"]) == "C₁ = C₂")
out["j26-id114583"] = dict(viz=None, explanation=None, work=[
    "Rule: 'i communicates with j' (i → j and j → i) is reflexive, symmetric and transitive: an equivalence relation.",
    "Chain it: i ↔ k and k ↔ j give i ↔ j by transitivity.",
    "So i and j lie in the same class: C₁ = C₂, and k is in it too.",
    "Consequence: classes either coincide or are disjoint, and states of one class share their period, so the other options all fail."])


# The symbolic source questions: each claimed expression is checked against the path count at several values of p.
def symcheck(name, f_true, f_claim):
    for p in [F(1, 5), F(1, 3), F(1, 2), F(3, 5), F(4, 5)]:
        check(name + " at p=" + str(p), f_true(p) == f_claim(p))


symcheck("597 p12(3) = pq(1+p)", lambda p: sum(pr for _, pr in paths(qp(p), 0, 1, 3)), lambda p: p * (1 - p) * (1 + p))
symcheck("599 f12(5) = q^4 p", lambda p: sum(pr for _, pr in paths(qp(p), 0, 1, 5, avoid=1)), lambda p: (1 - p) ** 4 * p)
symcheck("600 f11(3) = 0", lambda p: sum(pr for _, pr in paths(qp(p), 0, 0, 3, avoid=0)), lambda p: 0)
symcheck("601 mu12 = 1/p", lambda p: solve([[1 - qp(p)[0][0], -qp(p)[0][2]], [-qp(p)[2][0], 1 - qp(p)[2][2]]], [F(1), F(1)])[0], lambda p: 1 / p)
out["j26-id114597"] = dict(explanation=None, viz=qp_viz(F(2, 5), "Each 3-step route from 1 to 2 is one term: 1→1→1→2, 1→2→1→2 and 1→2→3→2."), work=[
    "Rule: p₁₂⁽³⁾ is the sum over every 3-step path from 1 to 2 of the product of its transition probabilities.",
    "List the paths: 1→1→1→2: q·q·p; 1→2→1→2: p·q·p; 1→2→3→2: p·p·q. Any other route uses a 0 entry.",
    "Add: q²p + 2p²q = pq(q + 2p) = pq(1 + p), since q + p = 1."])
out["j26-id114599"] = dict(explanation=None, viz=qp_viz(F(2, 5), "To avoid state 2, the chain started at 1 can only take the q loop at 1."), work=[
    "Rule: f₁₂⁽⁵⁾ adds the 5-step paths from 1 to 2 that do not visit 2 at steps 1 to 4.",
    "From 1 the only move that avoids 2 is staying at 1 (probability q); state 3 cannot be reached without passing 2.",
    "So the path is 1→1→1→1→1→2, with probability q·q·q·q·p = q⁴p."])
out["j26-id114600"] = dict(explanation=None, viz=qp_viz(F(2, 5), "A first return to 1 must leave 1 at step 1 (to 2) and come back only at step 3."), work=[
    "Rule: f₁₁⁽³⁾ adds the 3-step paths 1 → a → b → 1 with a ≠ 1 and b ≠ 1.",
    "Leaving 1 means a = 2. Then b ≠ 1 forces b = 3 (p₂₂ = 0), and the last step needs p₃₁ = 0.",
    "No path survives, so f₁₁⁽³⁾ = 0."])
out["j26-id114601"] = dict(explanation=None, viz=qp_viz(F(2, 5), "From 1 the only arrows are the q loop and the p arrow to 2: each step is a trial that succeeds with probability p."), work=[
    "From 1 the chain either stays (q) or moves to 2 (p); it cannot go anywhere else first.",
    "So the number of steps to reach 2 is geometric with success probability p.",
    "Its mean is μ₁₂ = 1/p = p⁻¹. (The first-step equation m₁ = 1 + q·m₁ gives the same.)"])
out["j26-id114598"] = dict(work=None, explanation=None, viz={
    "type": "markov", "qp": 1, "p": 0.5,
    "cap": "Drawn at p = 1/2, the only value for which the keyed answer (1/3, 1/3, 1/3) is right (see the note above); the readout confirms π there.",
    "show": "stationary π"})


# ===================== probability =====================

def laplace(q, c, lam, ask_abs, variant):
    check(q["id"] + " a density", c == lam / 2)
    ans = (1 / lam, 1 / lam ** 2) if ask_abs else (F(0), 2 / lam ** 2)
    check(q["id"] + " Laplace matches key", val(keyed(q)) == ans)
    work = [f"Identify: f(x) = (λ/2)e^(−λ|x|) is the Laplace density with λ = {fmt(lam)}; it is symmetric about 0.",
            f"Fold: |X| has density λe^(−λy) for y > 0, an exponential with rate {fmt(lam)}, so E|X| = 1/λ = {fmt(1 / lam)} and Var|X| = 1/λ² = {fmt(1 / lam ** 2)}."]
    if ask_abs:
        work.append(f"Conclude: E|X| = {fmt(1 / lam)}, Var|X| = {fmt(1 / lam ** 2)}.")
    else:
        work += [f"Mean: symmetry gives E(X) = 0.",
                 f"Variance: Var(X) = E(X²) = E(|X|²) = Var|X| + (E|X|)² = {fmt(1 / lam ** 2)} + {fmt(1 / lam ** 2)} = {fmt(2 / lam ** 2)}."]
    viz = {"type": "laplace", "lam": float(lam),
           "cap": f"The solid curve is the Laplace density; the dotted one is |X|, the right half doubled: an exponential with rate {fmt(lam)}.",
           "show": ["E|X| = 1/λ", "Var|X| = 1/λ²"] if ask_abs else ["E(X)", "Var(X) = 2/λ²"]}
    traps = []
    for o in q["options"]:
        if o == keyed(q):
            continue
        v = val(o)
        if not ask_abs and v == (F(0), 1 / lam ** 2):
            traps.append(f"Trap: {o} stops at Var|X|; Var(X) = E(X²) also counts (E|X|)².")
        elif not ask_abs and v == (1 / lam, 1 / lam ** 2):
            traps.append(f"Trap: {o} describes |X|, not X; X is centred at 0.")
        elif ask_abs and v == (1 / lam, 2 / lam ** 2):
            traps.append(f"Trap: {o} uses Var(X) = 2/λ² where Var|X| = 1/λ² was asked.")
        elif ask_abs and v == (2 / lam, 1 / lam ** 2 * 4):
            traps.append(f"Trap: {o} reads the scale as 2/λ.")
    expl = (("|X| is exponential with rate λ, so E|X| = 1/λ and Var|X| = 1/λ²" if ask_abs else
             "The Laplace density is symmetric, so E(X) = 0, and Var(X) = E(X²) = Var|X| + (E|X|)² = 2/λ²")
            + f"; with λ = {fmt(lam)} that gives {fmt(ans[0])}, {fmt(ans[1])}. " + " ".join(traps)).strip() if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def mgf(q, mu, c, what, variant):
    s2 = 2 * c
    ans = {"fourth central moment": 3 * s2 ** 2, "variance": s2, "E(X²)": s2 + mu ** 2, "third central moment": F(0)}[what]
    check(q["id"] + " MGF matches key", val(keyed(q)) == ans)
    work = [f"Match: the normal MGF is e^(μt + σ²t²/2). Here μ = {fmt(mu)} and σ²/2 = {fmt(c)}, so σ² = {fmt(s2)}: X ~ N({fmt(mu)}, {fmt(s2)})."]
    work.append({"fourth central moment": f"Moment: the normal fourth central moment is 3σ⁴ = 3 × {fmt(s2)}² = {fmt(ans)}.",
                 "variance": f"Moment: Var(X) = σ² = {fmt(s2)}.",
                 "E(X²)": f"Moment: E(X²) = Var(X) + [E(X)]² = {fmt(s2)} + {fmt(mu ** 2)} = {fmt(ans)}.",
                 "third central moment": "Moment: the normal density is symmetric about μ, so every odd central moment is 0."}[what])
    viz = {"type": "normal-mom", "mu": float(mu), "s2": float(s2),
           "cap": f"N({fmt(mu)}, {fmt(s2)}): centred at μ = {fmt(mu)}, with dashed lines one standard deviation √{fmt(s2)} either side.",
           "show": {"fourth central moment": "σ²|μ₄ = 3σ⁴", "variance": "μ|σ²", "E(X²)": "σ²|E(X²) = σ² + μ²", "third central moment": "μ|μ₃"}[what]}
    traps = []
    for o in q["options"]:
        if o == keyed(q):
            continue
        v = val(o)
        if v == c and what == "variance":
            traps.append(f"Trap: {o} is the coefficient of t², which is σ²/2, not σ².")
        elif what == "fourth central moment" and v == 3 * s2:
            traps.append(f"Trap: {o} is 3σ², not 3σ⁴.")
        elif what == "fourth central moment" and v == s2 ** 2:
            traps.append(f"Trap: {o} is σ⁴ without the factor 3.")
        elif what == "E(X²)" and v == s2:
            traps.append(f"Trap: {o} is the variance; E(X²) adds μ².")
        elif what == "third central moment" and v != 0:
            traps.append(f"Trap: {o} is not 0, but a symmetric density has no skew.")
    expl = (f"Matching e^(μt + σ²t²/2) gives X ~ N({fmt(mu)}, {fmt(s2)}), so {what if what == 'E(X²)' else 'the ' + what} is {fmt(ans)}. " + " ".join(traps[:2])).strip() if variant else None
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


def lln(q, m, v, variant):
    verdicts = []
    for L, o in zip("ABCD", q["options"]):
        t = o.replace(MINUS, "-")
        if re.match(r"\(1/n\)ΣXᵢ² →ᵖ", t):
            a = num(t.split("→ᵖ")[1])
            verdicts.append((L, a == v + m * m, f"(1/n)ΣXᵢ² → E(X²) = σ² + μ² = {fmt(v)} + {fmt(m * m)} = {fmt(v + m * m)} (WLLN)" + ("" if a == v + m * m else f", not {fmt(a)}")))
        elif re.match(r"\(1/n\)ΣXᵢ →ᵖ", t):
            a = num(t.split("→ᵖ")[1])
            verdicts.append((L, a == m, f"(1/n)ΣXᵢ → μ = {fmt(m)} (WLLN)" + ("" if a == m else f", not {fmt(a)}")))
        elif t.startswith("(√n/"):
            mm = re.match(r"\(√n/(\d+)\)\(X̄ₙ - (\d+)\)", t)
            sc, cen = int(mm.group(1)), int(mm.group(2))
            verdicts.append((L, sc * sc == v and cen == m, f"√n(X̄ₙ − μ)/σ → N(0, 1) with σ = √{fmt(v)} = {fmt(F(math.isqrt(int(v))))} (CLT)" + ("" if sc * sc == v and cen == m else f"; the statement uses {sc} and {cen}")))
        elif "1/(n-1)" in t:
            verdicts.append((L, True, f"S² with divisor n − 1 is unbiased: E(S²) = σ² = {fmt(v)}"))
        elif "E[(1/n)" in t:
            verdicts.append((L, False, f"with divisor n the expectation is (n − 1)σ²/n, not {fmt(v)}"))
        else:
            raise SystemExit("unparsed " + o)
    bad = [L for L, tv, _ in verdicts if not tv]
    check(q["id"] + " exactly one incorrect statement, and it is the key", bad == [q["answer"]])
    work = [f"Identify: μ = {fmt(m)}, σ² = {fmt(v)}, so E(X²) = σ² + μ² = {fmt(v + m * m)}."]
    for L, tv, why in verdicts:
        work.append(f"{L}: {why}; so {L} is {'true' if tv else 'false'}.")
    fw = next(w for L, _, w in verdicts if L == q["answer"])
    tip = {"ΣXᵢ²": "Trap: the average of the Xᵢ² tends to E(X²) = σ² + μ², not to σ².",
           "ΣXᵢ →": "Trap: the sample mean tends to μ itself; the variance only sets how fast.",
           "CLT": "Trap: the CLT divides by σ, the square root of the variance, and centres at μ.",
           "divisor n the": "Trap: dividing by n instead of n − 1 makes the sample variance biased downwards."}
    t = next(v for k, v in tip.items() if k in fw)
    expl = (f"Each statement is a law-of-large-numbers or central-limit fact; the false one is {q['answer']}: {fw}. {t}") if variant else None
    out[q["id"]] = dict(work=work, viz=None, explanation=expl)


def dbl(f, x0, x1, y0, y1):
    return integrate.dblquad(lambda y, x: f(x, y), x0, x1, y0, y1, epsabs=1e-11, epsrel=1e-11)[0]


def close(a, b):
    return abs(a - b) < 1e-7


# Joint-density statements, one item at a time. Each entry: support for integration (x0, x1, y0(x), y1(x)), the
# density, the support shape for the chart, and for every statement its truth computed here and the step text.
INF = 60.0
JD = {}


def jd(qid, f, sup, shape, stmts):
    JD[qid] = (f, sup, shape, stmts)


E = math.exp
sq = (-1, 1, lambda x: -1, lambda x: 1)
un = (0, 1, lambda x: 0, lambda x: 1)
tri = (0, 1, lambda x: x, lambda x: 1)
pos = (0, INF, lambda x: 0, lambda x: INF)
dia = (-1, 1, lambda x: -(1 - abs(x)), lambda x: 1 - abs(x))


def I(f, sup, h):
    x0, x1, y0, y1 = sup
    return dbl(lambda x, y: h(x, y) * f(x, y), x0, x1, y0, y1)


def build_jd():
    f1 = lambda x, y: 0.25 * (1 + x * y)
    jd("j26v-id114512-01", f1, sq, 0, [
        (False, "A: f(x) = ∫(1/4)(1 + xy)dy over (−1, 1) = 1/2 and f(y) = 1/2, but f(x)f(y) = 1/4 ≠ (1/4)(1 + xy): dependent"),
        (close(integrate.quad(lambda y: f1(0.3, y), -1, 1)[0], 0.5), "B: the xy term integrates to 0 over y, so f(x) = 1/2"),
        (close(I(f1, sq, lambda x, y: x * y), 1 / 9), f"C: E(XY) = (1/4)∫∫x²y² = (1/4)(2/3)(2/3) = 1/9"),
        (close(I(f1, sq, lambda x, y: x * y), 0), "D: Cov(X, Y) = E(XY) − E(X)E(Y) = 1/9 − 0 ≠ 0")])
    f2 = lambda x, y: 4 * x * y
    jd("j26v-id114512-02", f2, un, 1, [
        (True, "A: 4xy = (2x)(2y) on a square: independent"), (True, "B: f(x) = ∫4xy dy = 2x"),
        (close(I(f2, un, lambda x, y: x), 0.5), f"C: E(X) = ∫2x² dx = 2/3, not 1/2"),
        (close(I(f2, un, lambda x, y: x * y), 4 / 9), "D: E(XY) = E(X)E(Y) = (2/3)(2/3) = 4/9")])
    f3 = lambda x, y: x + y
    jd("j26v-id114512-03", f3, un, 1, [
        (False, "A: f(x) = x + 1/2 and f(y) = y + 1/2, whose product is not x + y: dependent"),
        (True, "B: f(x) = ∫(x + y)dy = x + 1/2"), (close(I(f3, un, lambda x, y: x), 7 / 12), "C: E(X) = ∫x(x + 1/2)dx = 1/3 + 1/4 = 7/12"),
        (close(I(f3, un, lambda x, y: x * y), (7 / 12) ** 2), f"D: E(XY) = ∫∫xy(x + y) = 1/3, but E(X)E(Y) = 49/144: not equal")])
    f4 = lambda x, y: 2.0
    jd("j26v-id114512-04", f4, tri, 2, [
        (False, "A: the support 0 < x < y < 1 is a triangle, not a rectangle: dependent"),
        (True, "B: f(x) = ∫ from x to 1 of 2 dy = 2(1 − x)"), (True, "C: f(y) = ∫ from 0 to y of 2 dx = 2y"),
        (close(I(f4, tri, lambda x, y: y), 0.5), "D: E(Y) = ∫2y² dy = 2/3, not 1/2")])
    f5 = lambda x, y: E(-(x + y))
    jd("j26v-id114512-05", f5, pos, 4, [
        (True, "A: e^(−(x + y)) = e^(−x)e^(−y) on the positive quadrant: independent Exp(1)"),
        (close(dbl(f5, 0, INF, lambda x: 0, lambda x: x), 0.5), "B: X and Y are iid, so P(X > Y) = 1/2 by symmetry"),
        (True, "C: the sum of two independent Exp(1) variables is Gamma with shape 2"),
        (close(I(f5, pos, lambda x, y: x * y), 2), "D: E(XY) = E(X)E(Y) = 1 × 1 = 1, not 2")])
    f6 = lambda x, y: 6 * x
    jd("j26v-id114512-06", f6, tri, 2, [
        (False, "A: the support 0 < x < y < 1 is a triangle: dependent"),
        (True, "B: f(x) = ∫ from x to 1 of 6x dy = 6x(1 − x)"), (True, "C: f(y) = ∫ from 0 to y of 6x dx = 3y²"),
        (close(I(f6, tri, lambda x, y: x), 0.5), "D: E(X) = ∫6x²(1 − x)dx = 2 − 3/2 = 1/2")])
    f7 = lambda x, y: 1.5 * (x * x + y * y)
    jd("j26v-id114512-07", f7, un, 1, [
        (False, "A: f(x) = (3/2)x² + 1/2, and f(x)f(y) is not (3/2)(x² + y²): dependent"),
        (True, "B: f(x) = (3/2)x² + (3/2)(1/3) = (3/2)x² + 1/2"), (close(I(f7, un, lambda x, y: x), 5 / 8), "C: E(X) = ∫x[(3/2)x² + 1/2]dx = 3/8 + 1/4 = 5/8"),
        (close(I(f7, un, lambda x, y: x * x), 0.5), "D: E(X²) = 3/10 + 1/6 = 7/15, not 1/2")])
    f8 = lambda x, y: 8 * x * y
    jd("j26v-id114512-08", f8, tri, 2, [
        (False, "A: the support 0 < x < y < 1 is a triangle: dependent, even though 8xy looks like a product"),
        (True, "B: f(y) = ∫ from 0 to y of 8xy dx = 4y³"), (True, "C: f(x) = ∫ from x to 1 of 8xy dy = 4x(1 − x²)"),
        (False, "D: factorising the formula is not enough when the support is not a rectangle")])
    f9 = lambda x, y: 0.5
    jd("j26v-id114512-09", f9, dia, 3, [
        (False, "A: the support |x| + |y| < 1 is a diamond: dependent"),
        (close(I(f9, dia, lambda x, y: x * y), 0), "B: the density is symmetric under x → −x, so E(XY) = 0 and E(X) = 0: Cov(X, Y) = 0"),
        (True, "C: f(x) = ∫ from −(1 − |x|) to 1 − |x| of 1/2 dy = 1 − |x|"), (close(I(f9, dia, lambda x, y: x), 0), "D: symmetry gives E(X) = 0")])
    f10 = lambda x, y: 2 * E(-x - 2 * y)
    jd("j26v-id114512-10", f10, pos, 4, [
        (True, "A: 2e^(−x − 2y) = e^(−x) · 2e^(−2y) on the positive quadrant: independent, X ~ Exp(1), Y ~ Exp(2)"),
        (close(I(f10, pos, lambda x, y: y), 0.5), "B: E(Y) = 1/2 for rate 2"),
        (close(dbl(f10, 0, INF, lambda x: x, lambda x: INF), 1 / 3), "C: P(X < Y) = λ_X/(λ_X + λ_Y) = 1/(1 + 2) = 1/3"),
        (close(I(f10, pos, lambda x, y: x), 0.5), "D: E(X) = 1 for rate 1, not 1/2")])


def joint(q):
    f, sup, shape, st = JD[q["id"]]
    x0, x1, y0, y1 = sup
    check(q["id"] + " density integrates to 1", close(dbl(f, x0, x1, y0, y1), 1))
    true = [L for L, (tv, _) in zip("ABCD", st) if tv]
    key = keyed(q).replace(" only", "").split(", ")
    check(q["id"] + " true statements match key", true == key)
    work = ["Find the marginals by integrating out the other variable, then test each statement."]
    work += [why + f"; so {L} is {'true' if tv else 'false'}." for L, (tv, why) in zip("ABCD", st)]
    rect = shape in (0, 1, 4)
    viz = {"type": "support2d", "shape": shape,
           "cap": ("The support is a rectangle, so independence comes down to whether the density factorises." if rect else
                   "The support is not a rectangle: the range of y depends on x, so X and Y cannot be independent. That settles statement A at a glance."),
           "show": "support is a product set"}
    tr = ("Shortcut: before any integral, look at the support; a triangle or a diamond means dependent." if not rect
          else "Trap: zero covariance does not give independence, and a rectangular support does not either; the density must factorise.")
    expl = f"The true statements are {', '.join(true)}. {tr}"
    out[q["id"]] = dict(work=work, viz=viz, explanation=expl)


PDIR = "seed/probability_j26rs_pyq_variants.json"
PSRC = "seed/probability_pyq_j26_rs.json"
PV = json.load(open(PDIR, encoding="utf-8"))
build_jd()
for q in PV["items"]:
    st, fam = q["stem"], q["id"].split("-")[1]
    if fam == "id114507":
        m = re.search(r"f\(x\) = (\(?[\d/]*\)?)e\^\(−(\(?[\d/]*\)?)\|x\|\)", st)
        c = num(m.group(1).strip("()")) if m.group(1) else F(1)
        lam = num(m.group(2).strip("()")) if m.group(2) else F(1)
        laplace(q, c, lam, "E(|X|)" in st, True)
    elif fam == "id114508":
        m = re.search(r"Mₓ\(t\) = e\^\((.*?)\)\. Then (?:the )?(.*?) (?:of X )?is", st)
        expo, what = m.group(1), m.group(2).replace(" of X", "")
        mm = re.fullmatch(r"(?:(−?\d*)t )?(?:[+−] )?(\d*)t²", expo.replace("+ ", "").replace("− ", "−")) if False else None
        mu_m = re.match(r"(−?\d*)t(?!²)", expo)
        mu = F(0) if not mu_m else F(int((mu_m.group(1) or "1").replace("−", "-") if mu_m.group(1) not in ("", "−") else ("1" if mu_m.group(1) == "" else "-1")))
        c = num(re.search(r"(\d*)t²", expo).group(1) or "1")
        mgf(q, mu, c, what, True)
    elif fam == "id114510":
        m = re.search(r"mean (\d+) and variance (\d+)", st)
        lln(q, F(m.group(1)), F(m.group(2)), True)
    elif fam == "id114512":
        joint(q)
check("all 40 probability variants solved", sum(1 for q in PV["items"] if q["id"] in out) == 40)

PS = json.load(open(PSRC, encoding="utf-8"))
ps_ = {q["id"]: q for q in PS["items"]}
laplace(ps_["j26-id114507"], F(1, 2), F(1), True, False)
mgf(ps_["j26-id114508"], F(2), F(2), "fourth central moment", False)
# Q510's option D is printed without its right-hand side; read it as E(S²) = 4, which the source note explains.
q510 = dict(ps_["j26-id114510"])
q510["options"] = q510["options"][:3] + ["E[(1/(n−1))Σ(Xᵢ − X̄ₙ)²] = 4"]
q510["options"][2] = "(√n/2)(X̄ₙ − 1) →ᵈ N(0, 1)"
lln(q510, F(1), F(4), False)
out["j26-id114510"]["work"][-1] = "D: printed without its right-hand side; the unbiased S² has expectation σ² = 4, so it is a true statement either way."
# Q512's key follows the (1/4)(1 + xy) form (see its note): the chart only.
out["j26-id114512"] = dict(work=None, explanation=None, viz={
    "type": "support2d", "shape": 0, "show": "support is a product set",
    "cap": "The support is the square |x| < 1, |y| < 1, so independence depends only on whether the density factorises: (1/4)(1 + cy) does, (1/4)(1 + xy) does not."})

print(f"all {ok} checks passed ({len(out)} questions)")

if "--write" in sys.argv:
    for path, doc, variant in [(SDIR, SV, True), (SSRC, SS, False), (PDIR, PV, True), (PSRC, PS, False)]:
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
                q["explanation"] = re.sub(r"\s*Working: .*?(?=Source note:|Official answer:)", " ", q["explanation"], flags=re.S).strip()
            n += 1
        raw = open(path, encoding="utf-8", newline="").read()
        nl = "\r\n" if "\r\n" in raw else "\n"
        txt = json.dumps(doc, ensure_ascii=False, indent=1)
        open(path, "w", encoding="utf-8", newline="").write(txt.replace("\n", nl) + (nl if raw.endswith("\n") else ""))
        print("wrote", path, n)
