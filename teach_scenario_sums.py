#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Real-world scenarios of Statistics: a question with a worked answer where there was none, a small calculation where there
was no figure, and the long answers, problems and explanations outside the lesson body cut into short paragraphs.

teach_scenario_sums.txt        "@@ stem scene" (new question) or "@@ +stem scene" (added below the present one), then Q: and A:
teach_step_maths.txt       "stem scene key step | sentence | formula" (⏎ is a new line): the maths of a step on its own line
teach_scenario_sums_fixes.txt  and teach_scenario_sums_cuts.txt: see apply_cuts in tools/teach_lib.py"""
import io, sys
from math import comb, exp, factorial, log, pi, sqrt
sys.path.insert(0, "tools")
import numpy as np
from teach_lib import apply_cuts, lesson, next_version, sync_visual_scripts
from teach_whys import near

BASE = "c4b3ed0"
NOTE = "real-world scenarios given a question or a small calculation (teach_scenario_sums.py)."
Q = lambda z: .5 * (1 - __import__("math").erf(z / sqrt(2)))          # P(Z > z)
A = np.array

# official statistics and mathematics
near(120 * .295, 35.4); near(120 * .25, 30); near(50000 / 24e5 * 1000, 20.8, 1); near(50000 / 25e5 * 1000, 20)
assert (A([[2, 1], [1, 2]]) @ [3, 1]).tolist() == [7, 5]; near(.9 ** 10, .349, 3); near(.5 ** 10, .001, 3)
assert A([1, 1]) @ A([[1, 1], [1, 1]]) @ A([1, 1]) == 4 and A([1, -1]) @ A([[1, 1], [1, 1]]) @ A([1, -1]) == 0
C = lambda q: 2 * q ** 3 - 15 * q * q + 24 * q + 30; assert [C(0), C(4), C(5)] == [30, 14, 25] and min(C(i / 100) for i in range(501)) == 14
f = lambda x: x ** 3 - 3 * x; assert [f(-1), f(1), f(-3), f(2)] == [2, -2, -18, 2]
assert 20 * 4 + 3 * 16 == 128; near(log(1000), 6.91, 2); near(1.65 * .125 / 6, .0344, 4); near(exp(.5) - 1.625, .0237, 4); assert exp(.5) < 1.65
near(1.01 ** 2 - 1, .0201); near(1000.01 ** 2 - 1e6, 20.0001, 3)
near(5 * sqrt(9 / 4), 7.5); near(5 * sqrt(4 / 9), 3.33, 2); near(7.5 * .1 + 5 * sqrt(4 / 9) * .3, 1.75); near(3 * .8 - 4 * .6, 0)
assert 2 * 2 - 4 ** 2 == -12 and 1 + 4 + 1 == 6 and 1 - 4 + 1 == -2; near(5.5 ** 2, 30.25)
near((6 + 4.5) * 2, 21); near(3 * 5 * pi * 16, 240 * pi); near(5 * 4 * 2 * pi * 3, 120 * pi)
near(2.1 / 2, 1.05); near(1.1 - 1.05, .05); assert (np.allclose(A([[3, -4], [-1, 2]]) / 2 @ A([[2, 4], [1, 3]]), np.eye(2)))
X = np.random.default_rng(0).normal(size=(100, 3)); near(np.trace(X @ np.linalg.inv(X.T @ X) @ X.T), 3)
# multivariate
near(.3 - .6 * .5, 0); near((.6 - .35) / sqrt(.75 * .51), .40, 2); near(sqrt(.75 * .51), .618, 3)
D = lambda r, d: A(d) @ np.linalg.inv(A([[1, r], [r, 1]])) @ A(d)
near(D(.8, [1, 1]), 1.11, 2); near(D(.8, [1, -1]), 10); near(D(.6, [1, 1]), 1.25); near(D(.6, [1, -1]), 5)
assert (np.outer([1, 2], [1, 2]) + np.outer([3, -1], [3, -1])).tolist() == [[10, -1], [-1, 5]]
g = [abs(a - b) for a in (1, 2) for b in (5, 9)]; assert sorted(g) == [3, 4, 7, 8] and sum(g) / 4 == 5.5
# inference
near(exp(-6) * 6 ** 6 / factorial(6), .161, 3); near(1 - exp(-1.5) * 2.5, .442, 3); assert 4 + 9 + 16 == 29 and 1 + 9 + 25 == 35
assert np.var([1, 2, 3], ddof=1) == 1 and np.var([2, 4, 6], ddof=1) == 4; near(.95 ** 4, .815, 3)
near(Q(2.645), .004, 3); near(Q(2.326), .01, 3); near(Q(.326), .37, 2); near(Q(-.674), .75, 2)
near(sqrt(39), 6.24, 2)
# design and nonparametric
near(20 / 2, 10); near(20 / (104 / 16), 3.08, 2); near((comb(5, 0) + comb(5, 1)) / 32, .1875)
near(12 / 48 * (16 + 64 + 144) - 48, 8); near(2 * 5 * 3 / 8 + 1, 4.75)
x = [2, 3, 5, 9]; near(max(max((i + 1) / 4 - v / 10, v / 10 - i / 4) for i, v in enumerate(x)), .25)
# R and regression
assert np.cumsum([4, 7, 6]).tolist() == [4, 11, 17]; near(np.polyfit([25, 35, 45], [30, 42, 51], 1)[0], 1.05)
assert 9 + 1 + 16 == 26 and 4 + 16 + 81 == 101; near(.8 ** 2 + .2 ** 2, .68); near(2 * 9 / 12, 1.5); near((60 / 2) / (40 / 20), 15)
near(1 - .5 * 11 / 9, .389, 3); near(1 - .49 * 11 / 8, .326, 3)
for u, p in ((0, 30), (6, 32)): assert 100 - 2 * p + u == 10 + p
# sampling and stochastic processes
near((500 / .1 + 60 / .01) / 2, 5500); near(300 / .6 + 120 / .3, 900); near(.1 * .2 * .05, .001); near(.9 * 30 + .1 * 40, 31)
near((700 * 30 + 200 * 40) / 900, 32.2, 1); near(.7 * 30 + .3 * 40, 33); near((.2 - .25) / .25, -.2)
P = A([[.9, .1], [.6, .4]]); near((P @ P)[0, 0], .87); near((P @ P @ P)[0, 0], .861); near(.75 ** 2 * .25, .141, 3)

if __name__ == "__main__":
    apply_cuts("teach_scenario_sums_fixes.txt", "teach_scenario_sums_cuts.txt", BASE,
               "long answers, problems and explanations cut into short paragraphs%s (teach_scenario_sums.py).")
    todo = {}
    for part in io.open("teach_scenario_sums.txt", encoding="utf-8").read().split("@@ ")[1:]:
        head, text = part.strip().split("\n", 1); q, a = text[3:].split("\nA: "); stem, scene = head.lstrip("+").split()
        todo.setdefault(stem, []).append((scene, head[0] == "+", q, a))
    for stem, items in todo.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, NOTE) as L:
            for scene, add, q, a in items:
                s = L.sc[scene]["scenario"]
                if s.get("q", "").endswith(q): assert s["answer"].endswith(a); continue
                assert bool(s.get("q")) == add, (stem, scene)
                s["q"], s["answer"] = (s["q"] + "\n" + q, s["answer"] + "\n" + a) if add else (q, a)
        sync_visual_scripts(seed, ver)
    todo = {}
    for line in io.open("teach_step_maths.txt", encoding="utf-8").read().strip().split("\n"):
        where, say, math = line.split(" | "); stem, scene, key, i = where.split(); todo.setdefault(stem, []).append((scene, key, int(i), say, math))
    for stem, items in todo.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, "the maths of each solution step put on its own line (teach_scenario_sums.py).") as L:
            for scene, key, i, say, math in items:
                x = L.sc[scene][key][i]; math = math.replace(" ⏎ ", "\n"); assert x.get("math") in (None, "", math), (stem, scene, i)
                x["say"], x["math"] = say, math
        sync_visual_scripts(seed, ver)
    for stem, what in (("ma1", "numbers in the caption of the spotting steps printed plainly"), ("sampling_t7", "branch chances of the path tree written as fractions"),
                       ("t11", "added a comparison of the Neyman–Pearson test and the SPRT in s11"), ("t1", "added a comparison of statistic, estimator and estimate in s1b"), ("ma4", "added a chart of Abel's theorem at x = 1 in s14"),
                       ("ts7", "added a chart of the three lag windows in s14")):
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, "visuals: %s (visuals_%s.py)." % (what, stem)): pass
        sync_visual_scripts(seed, ver)
    for stem in ("t5", "t9"):   # on a phone the decision box is drawn as a hexagon
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, "'diamond' reads 'decision box' under the flow diagram (teach_scenario_sums.py).") as L:
            for s in L.L["scenes"]:
                if s.get("flow", {}).get("note"): s["flow"]["note"] = s["flow"]["note"].replace("The last diamond", "The last decision box")
        sync_visual_scripts(seed, ver)
