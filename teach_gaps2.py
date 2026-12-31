#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The last four Statistics ideas that questions need and their lesson did not teach (tools/lesson-coverage.js, December 2026).

Works like teach_gaps.py: whole scenes are added after a named scene, theory blocks at the END of a scene, and no scene id
changes. Every number is asserted in verify_lesson_gaps2.py. Running it twice gives the same files."""
import datetime, io, json, re, sys
sys.path.insert(0, "tools")
from teach_lib import next_version, step, sync_visual_scripts
BASE = "2bc23bb"

def b(t, h, body): return {"t": t, "h": h, "body": body}

SCENES = {   # stem: [(id of the scene it follows, scene)]
 "ma4": [("s16", {"kind": "theory", "id": "s17", "mins": 8, "ext": True, "title": "Countable sets and dense sets", "objective": "Decide whether a set of real numbers is countable, and whether it is dense.", "blocks": [
   b("def", "Countable: the elements can be listed", "A set is countable if it is finite or its elements can be written in one list, first, second, third, …, with none left out.\nThe integers are countable: 0, 1, −1, 2, −2, 3, −3, …\nAn infinite set can therefore be countable. The question is whether a list exists, not how big the set looks."),
   b("step", "The rational numbers are countable", "Take the positive fractions p/q in order of the sum p + q:\n    sum 2: 1/1\n    sum 3: 1/2, 2/1\n    sum 4: 1/3, (2/2), 3/1\nSkip a value that has come before, such as 2/2. Each sum has finitely many fractions, so every fraction is reached. Add 0 and the negatives as for the integers."),
   b("step", "The real numbers are not", "Suppose someone lists all numbers between 0 and 1. Build a new decimal: make its 1st digit differ from the 1st digit of the 1st number, its 2nd digit from the 2nd digit of the 2nd number, and so on, using only the digits 4 and 5.\nThe new number differs from every number in the list, so the list was not complete. The reals are uncountable, and so are the irrationals."),
   b("formula", "Rules that settle most options", "a subset of a countable set is countable\na union of countably many countable sets is countable\nA × B is countable when A and B are\nevery interval (a, b) with a < b is uncountable\nthe set of ALL infinite 0–1 sequences is uncountable"),
   b("def", "Dense: in every interval", "A set D is dense in ℝ if every interval (a, b) with a < b contains a point of D.\nBoth ℚ and the irrationals are dense. Countable and dense are separate properties:\n    ℚ: countable and dense\n    ℤ: countable, not dense, since (0, 1) contains no integer\n    irrationals: uncountable and dense\n    [0, 1]: uncountable, not dense in ℝ\nWhy the irrationals are dense: take any open interval (u, v). Since the rationals are dense, choose a rational q inside (u − √2, v − √2). Then q + √2 is inside (u, v) and is irrational."),
   b("step", "Shifting ℚ", "Let ℚ + a be the set of all q + a with q rational. Shifting keeps it countable and dense.\nℚ + a and ℚ + b are the same set when a − b is rational, and have no point in common otherwise. If q₁ + a = q₂ + b then a − b = q₂ − q₁ is rational.\nSo ℚ, ℚ + √2, ℚ + 2√2, … are infinitely many countable dense sets, no two of which meet.")],
   "ask": {"q": "Is the set of all numbers m + n√2, with m and n integers, countable?", "nudge": "Each number comes from a pair (m, n), and ℤ × ℤ is countable."},
   "visuals": [{"id": "rat-grid", "kind": "grid", "title": "Listing the positive fractions by p + q", "alt": "A table of fractions with numerator plus denominator equal to 2, 3, 4 and 5. Sum 2 has 1/1. Sum 3 has 1/2 and 2/1. Sum 4 has 1/3, a repeat and 3/1. Sum 5 has 1/4, 2/3, 3/2 and 4/1.", "at": 1,
     "rows": [["1/1", "", "", ""], ["1/2", "2/1", "", ""], ["1/3", "repeat", "3/1", ""], ["1/4", "2/3", "3/2", "4/1"]], "rowh": ["sum 2", "sum 3", "sum 4", "sum 5"], "caption": "Read row by row. Every row is finite, so each fraction gets a place in the list."}]})],
 "pr4": [("s6", {"kind": "theory", "id": "s13", "mins": 8, "title": "Mean, median and spread of a data set", "objective": "Compute the summaries of a small data set and use the inequalities that connect them.", "blocks": [
   b("def", "The same moments, for data", "Give each of n observations the weight 1/n. Then the mean and variance of the data are moments of that distribution.\nFor 2, 3, 3, 5, 7:\n    mean = 20/5 = 4\n    median = 3, the middle value in order\n    mode = 3, the value seen most often"),
   b("formula", "Variance from the mean of the squares", "variance = (mean of the squares) − (square of the mean)\nFor these data the squares add to 4 + 9 + 9 + 25 + 49 = 96, so\n    variance = 96/5 − 4² = 3.2\n    standard deviation = √3.2 = 1.789\nThis uses the divisor n. With the divisor n − 1 the variance is 16/4 = 4. Check which divisor a question means."),
   b("step", "Shift and scale", "If every value x becomes a·x + c, then\n    mean and median become a·(old) + c\n    standard deviation becomes |a|·(old)\nAdding a constant moves the centre and leaves the spread alone."),
   b("formula", "Five quantities that are always in this order", "With standard deviation s (divisor n) and range R:\n    |mean − median| ≤ average |x − median| ≤ average |x − mean| ≤ s ≤ R/2\nFor the data above: 1 ≤ 1.4 ≤ 1.6 ≤ 1.789 ≤ 2.5.\nSo the median is never more than one standard deviation from the mean."),
   b("step", "Why the order holds", "First step: mean − median is the average of (x − median), and an average is never larger in size than the average of the sizes.\nSecond: the median is the point with the smallest average distance. If you move a proposed centre a little to the right, each observation to its left gets farther away and each one to its right gets closer. At the median, at least half the observations are on each side, so moving either way cannot reduce the total distance.\nThird: a mean of absolute values is at most the root of the mean of the squares.\nFourth: every value lies within R/2 of the middle of the range, and the mean is the point with the smallest mean square distance. For any proposed centre c, the average of (x − c)² equals the variance of the data plus (x̄ − c)². The second term is smallest at c = x̄, so the mean is the centre with the smallest average squared distance."),
   b("step", "Data with only two values", "Let a proportion p of the values be x + r and the rest x, with r > 0:\n    mean = x + p·r,   variance = r²·p(1 − p)\nThe variance is 0 only when p = 0 or p = 1. If n is odd there is no tie, so the median and the mode are both the commoner value.")],
   "ask": {"q": "A data set has mean 40 and standard deviation 3. Can its median be 44?", "nudge": "How far from the mean can the median be?"},
   "visuals": [{"id": "order-bars", "kind": "chart", "title": "The five quantities for 2, 3, 3, 5, 7", "alt": "Bar chart rising from left to right: distance between mean and median 1, average distance from the median 1.4, average distance from the mean 1.6, standard deviation 1.79 and half the range 2.5.", "at": 3, "type": "bar",
     "series": [{"label": "size", "y": [1, 1.4, 1.6, 1.788854, 2.5], "style": "main"}], "x": [1, 2, 3, 4, 5], "xlabels": ["mean−med", "avg to med", "avg to mean", "s", "R/2"], "ylab": "size", "ymin": 0, "ymax": 3, "caption": "The bars never change their order, whatever the data."}]}),
  ("s13", {"kind": "guided", "id": "s14", "mins": 7, "title": "On your own: four small data sets", "objective": "Use the summaries without the full data.",
   "problem": "(a) Ten values have Σx = 50 and Σx² = 290. Find the mean and the standard deviation (divisor n). (b) A data set has mean 2.5 and standard deviation 0.5. Between which limits must its median lie? (c) Marks have mean 20 and standard deviation 4. Each mark x is changed to 3x − 5. Find the new mean and standard deviation. (d) Of 25 observations, 10 equal 10 and 15 equal 5. Find the mean, the median and the variance (divisor n).",
   "hints": ["For (a), use the mean of the squares.", "For (b), the median is within one standard deviation of the mean.", "For (d), the 13th value in order is the median."],
   "answer": "(a) mean 5, standard deviation 2. (b) from 2 to 3. (c) mean 55, standard deviation 12. (d) mean 7, median 5, variance 6.",
   "check": "In (c) the −5 changes the mean and not the standard deviation. In (d) the mean 7 is not a value in the data, but the median is.",
   "solution": [
    step("(a) Mean of the squares, less the square of the mean.", "mean = 50/10 = 5\nvariance = 290/10 − 5² = 29 − 25 = 4\nstandard deviation = 2", "The two sums are all you need."),
    step("(b) One standard deviation each way.", "2.5 − 0.5 = 2\n2.5 + 0.5 = 3", "|mean − median| ≤ s holds for every data set."),
    step("(c) Scale both, shift only the mean.", "mean = 3 × 20 − 5 = 55\nstandard deviation = 3 × 4 = 12", "Subtracting 5 from every mark leaves the distances between marks alone."),
    step("(d) Two values with p = 10/25 = 0.4.", "mean = 5 + 0.4 × 5 = 7\nvariance = 5² × 0.4 × 0.6 = 6\nmedian = 5", "In order, the first 15 values are 5, so the 13th is 5.")]})]}

BLOCKS = {   # stem: (scene, blocks added at its end)
 "design_t2": ("s6", [b("step", "Was the blocking worth it? Relative efficiency", "A treatment mean over r plots has variance σ²/r, where σ² is the error variance of the design used. Suppose blocks cut σ² from 10 to 6. Then 6 replications in blocks give variance 6/6 = 1, and without blocks you need 10 to get 10/10 = 1.\n    relative efficiency (RE) of design 1 over design 2 = σ₂²/σ₁²\n    replications for equal precision: r₂/r₁ = RE\nHere RE = 10/6 = 5/3 and r₂ : r₁ = 10 : 6. The LESS efficient design needs more plots."),
   b("formula", "Estimating RE after an RBD", "No CRD was run, so its error variance is estimated from the RBD table with a treatments and b blocks:\n    s²(CRD) = [(b − 1)·MS_B + b(a − 1)·MS_E]/(ab − 1)\n    RE = s²(CRD)/MS_E\nIn the worked RBD with three settings and four operators:\n    SS_B = 251/12\n    MS_E = 5/36\n    s²(CRD) = [251/12 + 8 × (5/36)]/11 = 2.0025\n    RE = 2.0025/0.1389 = 14.4\nThe operators differ a great deal there, so the gain is unusually large. If MS_B were equal to MS_E, RE would be 1."),
   b("assume", "A Latin square can also lose", "Against an RBD that uses only the rows as blocks,\n    RE = [MS_C + (p − 1)·MS_E]/(p·MS_E)\nThe columns helped only if MS_C > MS_E. If MS_C < MS_E then RE < 1.\nBlocking also costs error df, which makes the t and F cut-offs larger. With p = 3 an RBD has (3 − 1)(3 − 1) = 4 error df and the Latin square only (3 − 1)(3 − 2) = 2.")]),
 "design_t4": ("s9", [b("formula", "Fisher's inequality: b ≥ v", "Every BIBD with k < v has at least as many blocks as treatments. Since bk = vr, this is the same as r ≥ k.\nThe reason is in the matrix N, which has v rows and b columns:\n    |NN′| = rk(r − λ)^(v−1)\nThe second identity gives r > λ whenever k < v, so this determinant is not zero. Then N has rank v, and a matrix with b columns can have rank v only if b ≥ v. Here |NN′| means the determinant of NN′; its positive value means the rows of N are independent. So N has v independent rows, while b columns can support at most b independent rows, forcing b ≥ v."),
   b("step", "Parameters that fail only here", "Take v = 16 and b = 8 with r = 3, k = 6 and λ = 1. Both identities hold:\n    bk = 8 × 6 = 48\n    vr = 16 × 3 = 48\n    λ(v − 1) = 1 × 15 = 15\n    r(k − 1) = 3 × 5 = 15\nBut b = 8 is less than v = 16, so no such design exists.\nSo a BIBD must pass both identities and b ≥ v. The relation r = k is not general: it holds only when b = v, the symmetric case.")])}
MORE = {"design_t2": 4, "design_t4": 3}   # minutes for the added blocks
WHAT = {"design_t2": "relative efficiency of blocking and what it means for replications", "design_t4": "Fisher's inequality, its reason and a set of parameters that fails it", "ma4": "countable and dense sets", "pr4": "the mean, median and spread of a data set, with an exercise"}
OBJ = {"design_t2": "Compute the relative efficiency of a blocked design and the replications it saves.", "design_t4": "Use Fisher's inequality b ≥ v to rule out parameters.", "ma4": "Decide whether a set of real numbers is countable and whether it is dense.", "pr4": "Compute the mean, median and spread of a data set and use the inequalities between them."}
SHEET = {"design_t2": "RE of design 1 over design 2 = σ₂²/σ₁² = r₂/r₁ for equal precision.", "design_t4": "Fisher: b ≥ v, equivalently r ≥ k. r = k only in a symmetric design.", "ma4": "ℚ is countable and dense; the irrationals are uncountable and dense; ℤ is countable and not dense.", "pr4": "Data (divisor n): variance = mean of squares − square of mean; |mean − median| ≤ s ≤ R/2."}

if __name__ == "__main__":
    for stem in WHAT:
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        raw = io.open(seed, encoding="utf-8").read(); L = json.loads(raw); sc = L["scenes"]
        for after, s in SCENES.get(stem, []):
            sc[:] = [x for x in sc if x["id"] != s["id"]]; sc.insert([x["id"] for x in sc].index(after) + 1, s)
        if stem in BLOCKS:
            sid, new = BLOCKS[stem]; s = next(x for x in sc if x["id"] == sid); heads = {x["h"] for x in new}
            s["blocks"] = [x for x in s["blocks"] if x["h"] not in heads] + new
        if OBJ[stem] not in L["objectives"]: L["objectives"].append(OBJ[stem])
        if SHEET[stem] not in L["revision"]["sheet"]: L["revision"]["sheet"].append(SHEET[stem])
        if L["version"] != ver:
            L["estMin"] += sum(s["mins"] for _, s in SCENES.get(stem, []) if not s.get("ext"))
            L["provenance"] = "v%s, %s: added %s, which its questions need (teach_gaps2.py; numbers asserted in verify_lesson_gaps2.py). " % (ver, datetime.date.today().strftime("%B %Y"), WHAT[stem]) + L["provenance"]
            if stem in BLOCKS: next(x for x in sc if x["id"] == BLOCKS[stem][0])["mins"] += MORE[stem]; L["estMin"] += MORE[stem]
            L["version"] = ver
        m = re.search(r"\n( +)\S", raw)
        io.open(seed, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=len(m.group(1)) if m else 1) + ("\n" if raw.endswith("\n") else ""))
        sync_visual_scripts(seed, ver); print(stem, ver)
