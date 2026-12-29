#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Ideas that questions need and their lesson did not teach, found by tools/lesson-coverage.js (December 2026).

Adds whole scenes, and theory blocks at the END of an existing scene, so visuals placed by block position do not move and no
scene id changes. Every number is asserted in verify_lesson_gaps.py. Running it twice gives the same files."""
import datetime, io, json, sys
sys.path.insert(0, "tools")
from teach_lib import next_version, step, sync_visual_scripts
BASE = "ed76814"

def b(t, h, body): return {"t": t, "h": h, "body": body}

SCENES = {   # stem: [(id of the scene it follows, scene)]
 "pr8": [("s1", {"kind": "theory", "id": "s16", "mins": 9, "title": "Counting, when every outcome is equally likely", "objective": "Count outcomes with the right rule, and know when a ratio of counts is a probability.", "blocks": [
   b("def", "Classical probability", "If a sample space has finitely many outcomes and all are equally likely, then\n    P(A) = (outcomes in A) / (all outcomes)\nThe condition matters. The sum of two dice takes 11 values, but they are not equally likely. Count the 36 ordered pairs instead: 6 of them give a sum of 7, so P(sum 7) = 6/36 = 1/6, not 1/11."),
   b("formula", "Four counting rules", "Stages:                          multiply the number of choices at each stage\nArrange r of n (order matters):  n!/(n − r)!\nChoose r of n (order ignored):   C(n, r) = n!/[r!(n − r)!]\nArrange n letters with repeats:  n!/(n₁! n₂! ⋯)"),
   b("step", "Which rule? Ask two questions", "Does order matter? If swapping two items gives a different outcome, arrange them. If not, choose them.\nCan an item be used twice? With replacement there are n choices every time, so r draws give nʳ sequences."),
   b("step", "Count the top the same way as the bottom", "A bag has 5 red and 4 blue balls. Draw 3 without replacement. For exactly 2 red:\n    all samples:         C(9, 3) = 84\n    2 red and 1 blue:    C(5, 2) × C(4, 1) = 10 × 4 = 40\n    P(exactly 2 red) = 40/84 = 10/21\nCounting ordered draws gives the same answer, as long as both counts are ordered: (3 × 5 × 4 × 4)/(9 × 8 × 7) = 240/504 = 10/21."),
   b("step", "Items that must stay together", "Glue them into one block, arrange the blocks, then arrange inside the block. For 5 people in a row with 2 friends side by side:\n    P = (2! × 4!)/5! = 48/120 = 2/5")],
   "ask": {"q": "A coin is tossed twice. Someone says there are three outcomes, 0, 1 or 2 heads, so P(1 head) = 1/3. What went wrong?", "nudge": "Write the four ordered outcomes. Are the three counts equally likely?"}}),
  ("s16", {"kind": "guided", "id": "s17", "mins": 8, "title": "On your own: four counting problems", "objective": "Choose the counting rule before calculating.",
   "problem": "(a) How many different arrangements has the word STATISTICS? (b) Three cards are drawn from 52 without replacement. Find P(all three are hearts). (c) A fair die is thrown 4 times. Find P(at least one six). (d) Four letters are put at random into four addressed envelopes. Find P(no letter is in its own envelope).",
   "hints": ["For (a), count how often S, T and I repeat.", "For (b), order does not matter, so choose on the top and on the bottom.", "For (d), use inclusion–exclusion on the events 'letter i is in its own envelope'."],
   "answer": "(a) 50,400. (b) 11/850 = 0.0129. (c) 1 − (5/6)⁴ = 0.5177. (d) 9/24 = 0.375.",
   "check": "Part (c) is quicker by the complement than by counting sequences with one, two, three or four sixes. Part (d) barely depends on the number of letters: it is already close to 1/e = 0.3679.",
   "solution": [
    step("(a) Letters that repeat.", "S × 3, T × 3, I × 2, A, C: 10 letters\n10!/(3! 3! 2!) = 3,628,800/72 = 50,400", "Swapping two equal letters changes nothing, so divide by the ways of arranging them."),
    step("(b) Choose, on the top and the bottom.", "C(13, 3)/C(52, 3) = 286/22,100 = 11/850 = 0.0129", "A hand is a set of cards, so order is ignored in both counts."),
    step("(c) Go through the complement.", "P(no six) = (5/6)⁴ = 625/1296\nP(at least one six) = 1 − 625/1296 = 671/1296 = 0.5177", "'No six' is one event, with a simple product."),
    step("(d) Inclusion–exclusion over the matches.", "P(no match) = 1 − 1 + 1/2! − 1/3! + 1/4!\n            = 12/24 − 4/24 + 1/24 = 9/24 = 0.375", "For k chosen letters the chance that all k match is (4 − k)!/4!. There are C(4, k) such sets, so each sum is 1/k!.")]})],
 "ma4": [("s1", {"kind": "theory", "id": "s16", "mins": 8, "title": "Sequences first: bounded, monotone and Cauchy", "objective": "Decide whether a sequence converges, even when its limit is not known.", "blocks": [
   b("def", "Convergence and boundedness", "aₙ → L means the terms are as close to L as you like from some point on.\nEvery convergent sequence is bounded. The converse fails: (−1)ⁿ is bounded and does not converge."),
   b("formula", "The monotone convergence theorem", "increasing and bounded above ⟹ convergent, with limit sup aₙ\ndecreasing and bounded below ⟹ convergent, with limit inf aₙ"),
   b("step", "Using it: a₁ = √2 and aₙ₊₁ = √(2 + aₙ)", "The terms are 1.4142, 1.8478, 1.9616, 1.9904, … By induction they increase and stay below 2, so a limit L exists.\nNow the limit must satisfy the rule:\n    L = √(2 + L)\n    L² − L − 2 = 0\n    L = 2, since L cannot be −1\nThe existence step comes first. Without it, solving for L proves nothing."),
   b("def", "Cauchy sequences", "A sequence is Cauchy if ALL later terms are close to each other: |aₘ − aₙ| < ε for all m, n beyond some N.\nFor real numbers, convergent and Cauchy mean the same.\nIt is not enough that neighbouring terms get close. For Hₙ = 1 + 1/2 + ⋯ + 1/n the gap Hₙ₊₁ − Hₙ = 1/(n + 1) → 0, yet H₂ₙ − Hₙ ≥ n × 1/(2n) = 1/2 always. So Hₙ is not Cauchy, and it diverges."),
   b("def", "lim sup and lim inf", "They are the largest and the smallest limit that any subsequence can have. A bounded sequence converges exactly when the two are equal.\nFor aₙ = (−1)ⁿ(1 + 1/n) the even terms tend to 1 and the odd terms to −1. So lim sup = 1, lim inf = −1, and there is no limit.")],
   "ask": {"q": "A sequence is bounded and aₙ₊₁ − aₙ → 0. Must it converge?", "nudge": "Try sin(√n): the steps shrink, but the terms keep moving between −1 and 1."}})],
 "sampling_t10": [("s10s10", {"kind": "theory", "id": "s10s13", "mins": 7, "title": "Choosing a sampling method", "objective": "Match a description of the population to the design that suits it.", "blocks": [
   b("def", "What simple random sampling asks for", "Simple random sampling gives every sample of size n the same chance. It needs a complete list of units, called a frame, and it uses no other information. It works well when the units are much alike."),
   b("step", "Stratified or cluster? Look at where the variation is", "Stratified: groups that are alike INSIDE and different from each other. Sample some units from EVERY group. The aim is precision.\nCluster: groups that are mixed inside, each like a small copy of the population. Take SOME groups and measure all their units. The aim is lower cost."),
   b("step", "Systematic and PPS", "Systematic: a random start, then every k-th unit of a list. It is simple and spreads the sample evenly. It goes wrong when the list has a cycle whose length matches k.\nPPS: when units differ greatly in size and the total grows with size, select with probability proportional to size."),
   b("def", "Methods without known probabilities", "Quota, convenience, judgement and snowball sampling do not give each unit a known, non-zero chance. So there is no design-based standard error, and unbiasedness cannot be claimed however large the sample is.")],
   "ask": {"q": "A state has 30 districts, each with rich and poor villages in similar proportions. Travel is expensive. Which design suits it?", "nudge": "Is each district uniform, or a small copy of the state?"}})]}

BLOCKS = {   # stem: (scene, blocks added at its end)
 "pr8": ("s6", [b("step", "Two random variables: independent is stronger than uncorrelated", "X and Y are INDEPENDENT if the joint probability or density factorises everywhere: f(x, y) = f(x)f(y) for all x and y. Then E(XY) = E(X)E(Y), so Cov(X, Y) = 0.\nThe converse fails. Let X be −1, 0 or 1 with probability 1/3 each, and let Y = X². Then\n    Cov(X, Y) = E(X³) − E(X)E(X²) = 0 − 0 = 0\n    P(X = 0, Y = 0) = 1/3, but P(X = 0)P(Y = 0) = 1/9\nSo X and Y are uncorrelated and dependent. For jointly normal variables, zero correlation does give independence.\nA quick check for densities: if the region where f(x, y) > 0 is a triangle, a disc or any other shape that is not "a set of x values times a set of y values", X and Y are dependent.")]),
 "multivariate_t8": ("s6", [b("formula", "How often the best rule is wrong", "Two normal groups with common Σ, equal priors and equal costs. Let Δ² = (μ₁ − μ₂)′Σ⁻¹(μ₁ − μ₂). The best rule assigns x to the nearer mean in Mahalanobis distance, and each misclassification probability is\n    P(1|2) = P(2|1) = Φ(−Δ/2)\nFor Δ = 2 this is Φ(−1) = 0.1587. Groups that are further apart are confused less often."),
   b("step", "The cut-off, and what unequal priors do", "In one dimension take means 0 and 4 with common variance 4. The cut-off with equal priors is the midpoint, 2.\nIf group 1 has prior 0.8 and group 2 has 0.2, the cut-off moves towards the rarer group:\n    2 + [σ²/(μ₂ − μ₁)] ln(π₁/π₂) = 2 + ln 4 = 3.386\nMore values are now assigned to the common group.")]),
 "design_t7": ("s7", [b("step", "The treatment SS from the completed table is too large", "The estimate x̂ makes the ERROR sum of squares right. The treatment sum of squares worked out from the completed table is biased upward. In an RBD the excess is\n    [B − (t − 1)x̂]² / [t(t − 1)]\nTake t = 4, r = 3, B = 33, T = 18, G = 111. Then x̂ = (99 + 72 − 111)/6 = 10, and the excess is (33 − 30)²/12 = 0.75. Subtract it before the F test.\nThe error df also falls by one, here from 6 to 5.")]),
 "rg5": ("s3", [b("formula", "Tolerance and condition number", "tolerance of xⱼ = 1 − Rⱼ² = 1/VIFⱼ\nIf Rⱼ² = 0.96, the tolerance is 0.04 and the VIF is 25, so the standard error is √25 = 5 times what it would be with uncorrelated regressors. A common rule of thumb worries when VIF > 10, which is tolerance below 0.1.\nThe condition number is √(λmax/λmin) for the eigenvalues of the correlation matrix. With two regressors and r = 0.9 the eigenvalues are 1.9 and 0.1, so it is √19 = 4.36.")]),
 "stochastic_t3": ("s2", [b("formula", "Mean return time and the stationary distribution", "For an irreducible chain with stationary distribution π, the mean recurrence time of state j, the expected number of steps to come back to j, is\n    mⱼⱼ = 1/πⱼ\nTwo states with p₀₁ = 0.3 and p₁₀ = 0.2 have π = (0.4, 0.6), so m₀₀ = 1/0.4 = 2.5.\nCheck by the first step: one step is always taken, and with probability 0.3 the chain is at state 1, from where the return takes 1/0.2 = 5 steps on average. So m₀₀ = 1 + 0.3 × 5 = 2.5.")]),
 "sampling_t3": ("s7", [b("step", "When does the ratio estimator beat the plain mean?", "Write C_x and C_y for the coefficients of variation and ρ for the correlation of x and y. To first order, dividing each variance by (1 − f)Ȳ²/n:\n    plain mean:   C_y²\n    ratio:        C_y² + C_x² − 2ρC_xC_y\n    regression:   C_y²(1 − ρ²)\nFor positive R the ratio estimator wins only if ρ > C_x/(2C_y). With C_x = 0.4 and C_y = 0.5 that means ρ > 0.4.\nThe regression estimator is never worse than the ratio one to this order. They tie when ρ = C_x/C_y, when the true line passes through the origin: at ρ = 0.8 both give 0.09, against 0.25 for the plain mean.")])}
WHAT = {"pr8": "counting rules and classical probability, a counting exercise, and independent against uncorrelated variables", "ma4": "bounded, monotone and Cauchy sequences, lim sup and lim inf", "sampling_t10": "choosing a sampling method",
 "multivariate_t8": "misclassification probability and the effect of priors", "design_t7": "the upward bias of the treatment sum of squares", "rg5": "tolerance and condition number", "stochastic_t3": "mean return time as 1/π", "sampling_t3": "when the ratio estimator beats the mean"}

if __name__ == "__main__":
    for stem in WHAT:
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        raw = io.open(seed, encoding="utf-8").read(); L = json.loads(raw); sc = L["scenes"]
        for after, s in SCENES.get(stem, []):
            sc[:] = [x for x in sc if x["id"] != s["id"]]; sc.insert([x["id"] for x in sc].index(after) + 1, s)
        if stem in BLOCKS:
            sid, new = BLOCKS[stem]; s = next(x for x in sc if x["id"] == sid); heads = {x["h"] for x in new}
            s["blocks"] = [x for x in s["blocks"] if x["h"] not in heads] + new
        if L["version"] != ver:
            L["estMin"] += sum(s["mins"] for _, s in SCENES.get(stem, []))
            L["provenance"] = "v%s, %s: added %s, which its questions need (teach_gaps.py; numbers asserted in verify_lesson_gaps.py). " % (ver, datetime.date.today().strftime("%B %Y"), WHAT[stem]) + L["provenance"]
            L["version"] = ver
        import re
        m = re.search(r"\n( +)\S", raw)
        io.open(seed, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=len(m.group(1)) if m else 1) + ("\n" if raw.endswith("\n") else ""))
        sync_visual_scripts(seed, ver); print(stem, ver)
