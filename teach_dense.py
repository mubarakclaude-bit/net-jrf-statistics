#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Puts teach_dense.txt into eleven lessons: passages that ran four or more relations together, set with one relation to a line.
An entry "@@ stem path | words" replaces the line of that passage that starts with those words. Every figure is computed below."""
import collections, glob, io, json, math, re, subprocess, sys; sys.path.insert(0, "tools")
from fractions import Fraction as F
from itertools import permutations
from teach_lib import lesson

def near(a, b, d): assert abs(a - b) <= 0.5 * 10 ** -d + 1e-12, (a, b)
# ts9: exact bracket for rho = 1/2 (the old text had 1 + (n-1) - (n-1)/n); n_eff exact and asymptotic
for n in (2, 5, 50): assert 1 + sum(1 - F(k, n) for k in range(1, n)) == F(n + 1, 2) and F(2, n) * F(n + 1, 2) == 1 + F(1, n)
for ph, ex, asy in ((.9, 11.0, 10.5), (.95, 5.7, 5.1)):
    near(200 / (1 + 2 * sum((1 - k / 200) * ph ** k for k in range(1, 200))), ex, 1); near(200 * (1 - ph) / (1 + ph), asy, 1)
near(200 / 3, 66.7, 1); near(200 * .2 / 1.8, 22.2, 1); near(3 ** .5, 1.73, 2); near(19 ** .5, 4.36, 2); near(39 ** .5, 6.24, 2); near(10000 / 39, 256, 0)
# t7: Beta(15, 15)
assert F(30, 40) == F(3, 4) and F(15, 40) == F(3, 8) and F(25, 40) == F(5, 8); near(30 / 230, .13, 2); near(112 - 3.92, 108.08, 2)
# np4
P6 = [sum((a - b) ** 2 for a, b in zip(p, range(6))) for p in permutations(range(6))]; P5 = [sum((a - b) ** 2 for a, b in zip(p, range(5))) for p in permutations(range(5))]
assert len(P6) == 720 and P6.count(0) == 1 and max(P6) == 70 and sum(d <= 4 for d in P5) == 8; near(1 / 720, .001389, 6); near(8 / 120, .066667, 6)
near(1 / 9, .111111, 6); near(2 * 25 / 810, .061728, 6)
for r, a, s in ((.3, .290960, .287564), (.5, .5, .482584), (.8, .885502, .785939)): near(1.5 * 2 / math.pi * math.asin(r), a, 6); near(6 / math.pi * math.asin(r / 2), s, 6)
near(100 * (.885502 / .785939 - 1), 13, 0)
# pr7
near((3 * math.log(3) - 2) / 2, .647918, 6); near(math.log(2), .693147, 6); near(math.log(3) / 2, .549306, 6); near(math.exp(-2), .13534, 5); near(math.exp(-5), .00674, 5)
# ts11
for k, v in ((1, 1), (2, 1.49), (3, 1.7301), (5, 1.9054), (10, 1.9592), (30, 1.9608)): near((1 - .7 ** (2 * k)) / .51, v, 4)
near(.737856 / .36, 2.0496, 4); near(1 / .36, 2.7778, 4); near(100 * 2.0496 / 2.7778, 74, 0); near(1 / .19, 5.26, 2); near((1 / .19) ** .5, 2.29, 2); near((1 / .0975) ** .5, 3.2, 1)
w = [1, .5]
while len(w) < 400: w.append(.5 * w[-1] + .3 * w[-2])
for k, v in enumerate((1, 1.25, 1.5525, 1.7331, 1.8756)): near(sum(x * x for x in w[:k + 1]), v, 4)
near(sum(x * x for x in w), 2.2436, 4); near(.6 / 1.36, .4412, 4); near(1 / 1.36, .7353, 4)
v, th = [1.25], []                                              # innovations for y_t = e_t - 0.5 e_(t-1)
for _ in range(3): th.append(-.5 / v[-1]); v.append(1.25 - th[-1] ** 2 * v[-2 + 1])
for a, b in zip(th + v[1:], (-.4, -.4762, -.4941, 1.05, 1.0119, 1.0029)): near(a, b, 4)
y, p = [1, -.5, .8], [0]
for t, x in zip(th, y): p.append(t * (x - p[-1]))
for a, b in zip(p[1:], (-.4, .0476, -.3718)): near(a, b, 4)
# ts7, ts8, ts10, mle
near(1 / (2 * math.pi * .04), 3.9789, 4); near(1 / (2 * math.pi * 3.24), .0491, 4); near(1.49 - 1.4, .09, 2); near(1.49 + 1.4, 2.89, 2); near(3.24 / .04, 81, 0)
near(11 / 12, .9167, 4); assert 2 * 50 - 46 == 54; near(.2 * 4 / .8, 1, 6); near(1 / .3, 3.33, 2); near(.85 / .2, 4.25, 2)
f0, f2, g2 = 1 / math.sqrt(2 * math.pi), math.exp(-2) / math.sqrt(2 * math.pi), math.exp(-2) / 2
near(.5 * g2, .03383, 5); near((f0 + .5) / 2 * (f2 + g2) / 2, .02734, 5); near(f0 * f2, .02154, 5)

NOTE = "maths-dense passages set with one relation to a line, figures recomputed (teach_dense.py)."
EXTRA = {"ts9": " Section 14's bracket for the non-ergodic example corrected to (n + 1)/2.", "t7": " Scene 8: the prior weight is exactly 0.75 and the posterior mean lies in 0.375 to 0.625."}
D = collections.OrderedDict()
for part in io.open("teach_dense.txt", encoding="utf-8").read().split("@@ ")[1:]:
    head, text = part.split("\n", 1); where, start = head.split(" | ", 1); stem, path = where.split()
    D.setdefault(stem, []).append((path, start, text.rstrip("\n")))
BASE = "6d688c7"                                                # the versions these edits build on
for stem, items in D.items():
    seed = "seed/lesson_%s.json" % stem
    major, minor = json.loads(subprocess.check_output(["git", "show", BASE + ":" + seed]).decode("utf-8"))["version"].split(".")
    ver = "%s.%d" % (major, int(minor) + 1)
    with lesson(seed, ver, NOTE + EXTRA.get(stem, "")) as L:
        for path, start, text in items:
            now = L[path]
            if text in now: continue
            lines = now.split("\n"); hit = [i for i, x in enumerate(lines) if x.startswith(start)]
            assert len(hit) == 1, (stem, path, start, now[:80]); lines[hit[0]] = text; L[path] = "\n".join(lines)
    for vis in glob.glob("visuals_*.py"):
        s = io.open(vis, encoding="utf-8", newline="").read()
        if '"%s"' % seed not in s: continue
        n = re.sub(r'(write\((?:"%s"|SEED), (?:VIS|V\.out\(\)),\s*)"[0-9.]+"' % re.escape(seed), r'\g<1>"%s"' % ver, s)
        if n != s: io.open(vis, "w", encoding="utf-8", newline="").write(n)
