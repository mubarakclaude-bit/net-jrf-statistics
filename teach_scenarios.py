#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 54 real-world scenarios that ran over 250 words, retold in at most 175: the problem, why it arises, the idea, a small
calculation, what it means. The text is in teach_scenarios.txt ("@@ stem scene", paragraphs separated by a blank line, then
an optional "Q:" and "A:"). Every number that was recalculated is asserted here; several corrected an error in the old text."""
import io, re, sys
from itertools import permutations
from math import atanh, comb, log, sqrt, tanh
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts

BASE = "4499318"
NOTE = "long real-world scenarios retold in short steps (teach_scenarios.txt)."

def near(a, b, d=2): assert abs(a - b) <= 0.51 * 10 ** -d, (a, b)

# ---- corrections: the old text had other values ----
g0 = lambda a, b: (1 - b) / ((1 + b) * ((1 - b) ** 2 - a * a))
near(g0(1.3, -.35), 15.67); assert g0(1.4, -.35) < 0; near(g0(4, -2), .43)         # was 7.547; "positive iff stationary" was false
near(27 / 60, .45); near(9 / 15, .60)                                              # Beta(20, 30) posterior mean, was 0.54
r = [(1 - s * sqrt(1 - 4 * .42 ** 2)) / .84 for s in (1, -1)]; near(r[0], .545, 3); near(r[1], 1.836, 3)   # was 0.577, 1.733
assert .05 < 2 / sqrt(1095) < .08; near(2 / sqrt(1095), .06)                       # 0.08 was said to be inside the band
z = atanh(.6); near(tanh(z - 1.96 / sqrt(197)), .50); near(tanh(z + 1.96 / sqrt(197)), .68)                # was 0.51
near(tanh(z - 1.96 / 3), .04); near(tanh(z + 1.96 / 3), .87)
near(2 * (1 - .97) / 2, .03)                                                       # P(|r| >= 0.97), n = 4: was 6%
d2 = [sum((a - b) ** 2 for a, b in zip(p, range(5))) for p in permutations(range(5))]
near(sum(x <= 0 for x in d2) / 120, .0083, 4); near(sum(x <= 2 for x in d2) / 120, .0417, 4); near(sum(x <= 4 for x in d2) / 120, .0667, 4)  # 0.0167 is not attained
near(200 * .05 / 1.95, 5, 0); near(200 * (1 - .9025) / 1.9025, 10, 0); near(200 * .5 / 1.5, 67, 0); near(200 * .75 / 1.25, 120, 0)
near(log(150), 5.0, 1)                                                             # AIC, BIC: gain in log L needed is 1 and 2.5
# ---- the other calculations ----
near(1 / .3, 3.33); near(.85 / .2, 4.25); near(4.25 / (1 / .3), 1.28); near(1 / .05, 20); near(1 / .02, 50)
near(1 + .49 + .2401, 1.73); near(1 / .51, 1.96); near(sqrt(1 / .19), 2.29); near(sqrt(1 / .0975), 3.20); near(1 - .7 ** 10, .97)
near(.9 ** 10, .349, 3); near(.6 ** 12, .0022, 4); near(1 / .0975, 10.26)
near(1 / (1 / 25 + 1 / 4), 3.448, 3); near(1.96 * sqrt(3.448), 3.64)
near(1 - (.1 * .9 / 9) / (1 / 64), .36); near((1 / 64) / .01 - 1, .5625, 4); near(1 - (1 / 64) / (1 / 36), .4375, 4)
near(.1693 * .8307 / 9, 1 / 64, 5); assert 2.9 < (1 / 64) / (.05 * .95 / 9) < 3; near(1.25 / 5, .25)
near(30 / 110, .27); near(2.4 * 40 / 49, 1.96)
near(sum(comb(10, k) * .4 ** k * .6 ** (10 - k) for k in range(3)), .167, 3)
near(sum(comb(20, k) * comb(30, 10 - k) for k in range(3)) / comb(50, 10), .139, 3)
for f, v in ((.5, 1.73), (.8, 3), (.9, 4.36), (.95, 6.24)): near(sqrt((1 + f) / (1 - f)), v)
near(10000 * .05 / 1.95, 256, 0); near(log(2), .69); near(1000 / 1.05, 952, 0); near(log(3) / 2, .549, 3)
assert 1200 + 120 - 1 == 1319; near(4 * (1 / 3) * (2 / 3) ** 3, .395, 3); near(sqrt(20), 4.47); near(.5 * sqrt(20), 2.24)
near(sqrt(20) / 1.96, 2.3, 1); near(1 - .95 ** 20, .6415, 4); near(1 - .95 ** .05, .00256, 5)
near(25 / 1505, .017, 3); near(.49 / .3, 1.63); near(1 - .8 ** 4, .590, 3); near(1 - .8 ** 7, .7903, 4)

FIX = {  # the same errors in the text around the scenarios
    "ts4": [("s1.scenario.answer", "n(1−φ)/(1+φ) is about 5 at n = 200 and φ = 0.95", "for a variance, n(1−φ²)/(1+φ²) is about 10 at n = 200 and φ = 0.95"),
            ("s8.scenario.answer", "each is positive precisely when the corresponding inequality holds, so the whole denominator is positive if and only if the coefficients lie inside the AR(2) triangle.", "each is positive precisely when the corresponding inequality holds. Inside the AR(2) triangle all three are positive, and so is the variance."),
            ("s9.items.5.why", "so the variance is positive exactly when the process is stationary.", "so a stationary process always gives a positive variance."),
            ("s14.blocks.3.body", "So the variance is positive if and only if the process is stationary, which makes the formula a stationarity test in disguise.", "So a stationary process has a positive variance, and a negative result proves that a condition has failed. A positive result is not proof: two negative factors cancel, as at φ = (4, −2).")],
    "pr13": [("s8.scenario.answer", "roughly (0.51, 0.68)", "(0.50, 0.68)")],
}
CORRECTED = {"ts4": "the AR(2) variance at (1.3, −0.35) is 15.67σ²; a positive variance does not prove stationarity.", "t7": "the Beta(20, 30) posterior mean is 0.45.",
             "ts2": "θ for ρ₁ = −0.42 is 0.545.", "ts7": "the autocorrelations now lie inside the stated band.", "pr13": "lower limit at n = 200 is 0.50; P(|r| ≥ 0.97) at n = 4 is 3%.",
             "np4": "one-sided p-values at n = 5."}

def main():
    todo = {}
    for part in io.open("teach_scenarios.txt", encoding="utf-8").read().split("@@ ")[1:]:
        head, text = part.split("\n", 1); stem, scene = head.split()
        m = re.match(r"(.*?)(?:\nQ: (.*?)\nA: (.*))?$", text.rstrip("\n"), re.S)
        body = m.group(1).rstrip("\n").split("\n\n")
        assert len(" ".join(body).split()) <= 175, (head, "too long")
        todo.setdefault(stem, []).append((scene, body, m.group(2), m.group(3)))
    for stem, items in todo.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        note = NOTE + (" Corrected: " + CORRECTED[stem] if stem in CORRECTED else "")
        with lesson(seed, ver, note) as L:
            for scene, body, q, a in items:
                L[scene + ".scenario.body"] = body
                if q: L[scene + ".scenario.q"] = q; L[scene + ".scenario.answer"] = a
            for path, old, new in FIX.get(stem, []):
                now = L[path]
                if new not in now:
                    assert now.count(old) == 1, (stem, path); L[path] = now.replace(old, new)
        sync_visual_scripts(seed, ver)

if __name__ == "__main__": main()
