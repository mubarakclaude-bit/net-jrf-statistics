#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Notation typed as plain letters, put right after looking at every lesson on screen: N_p for Np, d_L for dL, σ_ε² for σ²ε, a sum
over i∈s with its range below the sign, matrices as matrices, and computer-style values (0e+00, True, [1.0, 3.0]) in plain
words. RULES are (pattern, replacement) for one lesson; ONE is a single passage. No number and no meaning changes. A picture's
own script gets the same words, so running it again keeps them."""
import glob, io, re, sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
BASE = "6949d8d0"
SKIP = {"id", "alt", "accept", "url", "provenance", "refs", "version", "topicId", "moduleId", "kind", "title", "breadcrumb"}
MV = [(r"(?<![A-Za-z_])([NW])([pq])\((?!X)", r"\1_\2("), (r"(?<![A-Za-z_])Sp(?![A-Za-z(])", "S_p")]
EPS = [(r"σ²ε", "σ_ε²"), (r"ε²ₜ", "εₜ²")]
RULES = {
    "multivariate_t1": MV, "multivariate_t4": MV, "multivariate_t5": MV, "multivariate_t7": MV,
    "multivariate_t9": [(r"ΣⱼΣᵢ∈Cⱼ", "Σⱼ Σ_{i∈Cⱼ}")],
    "sampling_t1": [(r"Σᵢ∈sΣⱼ∈s", "Σ_{i∈s} Σ_{j∈s}"), (r"Σᵢ∈s", "Σ_{i∈s}")], "sampling_t3": [(r"Σᵢ∈s", "Σ_{i∈s}")],
    "rg6": [(r"(?<![A-Za-z_])d([LU])(?![A-Za-z])", r"d_\1")], "rg2": [(r"(?<![A-Za-z_])s([XY])(?![A-Za-z])", r"s_\1")],
    "stochastic_t7": [(r"(?<![A-Za-z_])([LW])q(?![A-Za-z])", r"\1_q")],
    "ts3": EPS, "ts5": EPS, "ts6": EPS,
    "ts9": [(r"γ\|ᵢ₋ⱼ\|", "γ_{|i−j|}")], "ts1": [(r"θ_qB\^q", "θ_q B^q"), ("εₜ₋q", "ε_{t−q}")], "ts2": [("εₜ₋q", "ε_{t−q}")],
    "pr11": [(r"i\^rE\(", "i^r E(")], "pr9": [(r"\(−1\)\^nX", "(−1)^n X")], "ma1": [("βˆ", "β̂")],
    "pr1": [("X₍ₙ/₂₎", "X_(n/2)"), ("X₍ₙ/₂₊₁₎", "X_(n/2+1)")],
    "ts8": [("Aₜ₊½", "A_{t+½}"), ("Aₜ₋½", "A_{t−½}"), ("yₜ₋ₖ/₂₊₁", "y_{t−k/2+1}"), ("yₜ₊ₖ/₂", "y_{t+k/2}")],
}
ONE = {
    "ma1": [("s3.problem", "Find the rank of\n    [[2, 6, 4, 2], [3, 7, 4, 2], [4, 8, 4, 2], [5, 9, 4, 2]]")],
    "t16": [("s4.steps.0.math", "improved: 45, 33, 22 (total 100)\nnot improved: 15, 27, 38 (total 80)\neach centre: 60 (total 180)")],
    "t5": [("s3.blocks.1.body", "For r = 1, …, k, set the model's rth moment equal to the sample's:\n    μ_r'(θ) = m_r'\nThe model side is μ_r'(θ) = E[X^r]. The sample side is m_r' = (1/n) Σ xᵢ^r.\nIn words: The left side is a formula in θ and the right side a number from the data. Use as many equations as there are parameters.")],
    "np4": [("s2.body.1", ("ρ = 1 − 2(Σd²/max Σd²)", "ρ = 1 − 2Σd²/(max Σd²)"))],
    "ts2": [("s3.blocks.0.body", "AR(p): the ACF decays and never reaches zero. The PACF CUTS OFF after lag p.\nMA(q): the ACF CUTS OFF after lag q. The PACF decays and never reaches zero.\nARMA(p,q): both decay.\nThe letters are crossed: the ACF reads MA order, the PACF reads AR order. For an ARMA neither cuts off, which is the diagnostic for a mixed model.")],
    "design_t1": [("s16.blocks.1.body", (" / C,   C = 1", " / C\nThe correction is\nC = 1"))],
    "rg5": [("s3.blocks.4.body", ("tolerance of xⱼ = 1 − Rⱼ² = 1/VIFⱼ", "The tolerance of a regressor xⱼ is\n    1 − Rⱼ² = 1/VIFⱼ"))],
    "rg9": [("s13.visuals.0.cols.0.items", ["[[1, 2], [3, 1]]", "determinant −5, rank 2"]), ("s13.visuals.0.cols.1.items", ["[[1, 2], [2, 4]]", "determinant 0, rank 1"])],
    "10a4": [("s7.visuals.1.title", None)],
    "ma8": [("s10.visuals.0.caption", ("sum of residuals = 0e+00, sum of x·residual = 0e+00.", "the residuals add to 0, and so do the products x·residual."))],
    "ma15": [("s6.visuals.1.cols.0.items.0", "QᵀQ = I holds"), ("s6.visuals.1.cols.1.items.0", "QᵀQ = I holds"), ("s2.visuals.0.caption", ("v − 2.0·u = [-1.0, 2.0]", "v − 2u = (−1, 2)"))],
    "ma3": [("s5.visuals.0.caption", ("For this matrix: [1.0, 3.0].", "For this matrix they are 1 and 3."))],
    "ts3": [("s14.visuals.0.parts.0.text", "[[1, ρ₁], [ρ₁, 1]]")],
}
ONE["10a4"] = [("s7.visuals.1.parts.4.label", "for the IIP: old ÷ new, for the same period")]
# a paragraph over sixty words starts a new one at this sentence
BREAK = {
    "design_t4": [("s15.blocks.1.body", "The adjusted treatment")], "t10": [("s11.blocks.1.body", "Normal mean, σ² unknown"), ("s11.blocks.1.body", "Normal variance"), ("s11.blocks.1.body", "Multinomial"), ("s11.blocks.1.body", "The LR principle")],
    "t13": [("s14.blocks.0.body", "It comes from")], "mle": [("s7.blocks.4.body", "For N(μ,σ²)"), ("s7.blocks.4.body", "Both biases")],
    "ma2": [("s15.blocks.4.body", "It is a projection")], "pr8": [("s10.blocks.1.body", "Note that")], "ts2": [("s14.blocks.4.body", "Under the null")],
    "ts8": [("s14.blocks.1.body", "So the inner"), ("s16.blocks.1.body", "For large n"), ("s16.blocks.1.body", "A rougher")], "stochastic_t1": [("s2.body.0", "The first row"), ("s2.body.0", "The second row")],
}
SCRIPTS = {f: io.open(f, encoding="utf-8", newline="").read() for f in glob.glob("visuals_*.py")}
DIRTY, LOST = set(), []

def same_in_script(seed, old, new):
    hit = [f for f, s in SCRIPTS.items() if seed in s and old in s]
    for f in hit: SCRIPTS[f] = SCRIPTS[f].replace(old, new); DIRTY.add(f)
    if not hit and not any(new.replace('"', '') in s for s in SCRIPTS.values()): LOST.append((seed, old[:60]))

for s in sorted(set(RULES) | set(ONE) | set(BREAK)):
    seed = "seed/lesson_%s.json" % s; ver = next_version(seed, BASE); n = 0
    def walk(o, key="", vis=False):
        global n
        if isinstance(o, dict): return {k: v if (k in SKIP and not (vis and k == "title")) else walk(v, k, vis or k == "visuals") for k, v in o.items()}
        if isinstance(o, list): return [walk(v, key, vis) for v in o]
        if not isinstance(o, str): return o
        t = o
        for a, b in RULES.get(s, []): t = re.sub(a, b, t)
        if t != o:
            n += 1
            if vis: same_in_script(seed, o, t)
        return t
    with lesson(seed, ver, "symbols set as they are written on paper, long paragraphs divided (teach_notation.py).") as L:
        for k in list(L.L):
            if k not in SKIP: L.L[k] = walk(L.L[k], k)
        L.sc = {x["id"]: x for x in L.L["scenes"]}
        for path, v in ONE.get(s, []):
            now = L[path]
            new = now if isinstance(v, tuple) and v[1] in now else now.replace(*v) if isinstance(v, tuple) else v
            assert new != now or not isinstance(v, tuple) or v[1] in now, (s, path, now[:120])
            if new != now:
                n += 1
                if ".visuals." in path and isinstance(now, str): same_in_script(seed, v[0] if isinstance(v, tuple) else now, v[1] if isinstance(v, tuple) else v)
                L[path] = new
        for path, start in BREAK.get(s, []):
            now = L[path]; assert now.count(start) == 1, (s, path, start)
            if "\n" + start not in now: L[path] = now.replace(" " + start, "\n" + start); n += 1
    sync_visual_scripts(seed, ver); print(s, n)
for f in DIRTY:
    import subprocess
    now = io.open(f, encoding="utf-8", newline="").read()          # the version line may just have been raised
    for a, b in zip(now.split("\n"), SCRIPTS[f].split("\n")):
        pass
    out = "\n".join(x if re.search(r'write\(', x) else y for x, y in zip(now.split("\n"), SCRIPTS[f].split("\n")))
    io.open(f, "w", encoding="utf-8", newline="").write(out)
print("scripts:", sorted(DIRTY)); print("not found in a script:", *LOST, sep="\n  ")
