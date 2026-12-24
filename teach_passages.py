#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Puts the passages in teach_passages.txt into their lessons: every teaching passage that ran over 90 words, set as one idea per
line with its algebra on lines of its own. Facts and figures are unchanged except where a check below computes a new one.
Bumps each lesson once above its version on origin/main, and keeps the version in its visuals script equal."""
import collections, glob, io, json, re, subprocess, sys; sys.path.insert(0, "tools")
from fractions import Fraction as F
from teach_lib import lesson

assert 12000 * F(4, 3) == 16000 and F(2, 10) * F(2, 3) == F(4, 10) * F(1, 3)                    # sampling_t3, stochastic_t2
assert F(1, 2 * 1) == F(1, 2) and F(1, 1 * 3) == F(1, 3) and 4 / 2 == 2                         # multivariate_t6, ts2
assert 2 * F(1, 5) - F(1, 2) * F(4, 5) == 0 and 4 * F(1, 5) + F(1, 4) * F(4, 5) == 1            # pr7
for m in (3, 5, 9):                                                                             # mle: the three variances are consistent
    vx, vm, c = F(1, 3 * m), F(1, m + 2), F(m + 1, 2 * m * (m + 2)); t = (vx + vm + 2 * c) / 4
    assert t == F(7 * m + 5, 12 * m * (m + 2)) and vx < t < vm
assert F(1, 11) / F(15, 128) == F(128, 165)

NOTE = "teaching passages over 90 words set as one idea per line, algebra on its own lines (teach_passages.py)."
NOTE2 = "filler words such as clearly and obviously replaced by what they stood for (teach_passages.py)."
D = collections.OrderedDict()
for part in io.open("teach_passages.txt", encoding="utf-8").read().split("@@ ")[1:]:
    head, text = part.split("\n", 1); stem, path = head.split()
    D.setdefault(stem, []).append((path, text.rstrip("\n")))
# words the house style leaves out ("clearly", "obviously", "trivially"): stem, path, old, new
WORDS = [
 ("mle", "s1.scenario.body.2", "It is also obviously biased — it can never", "It is also biased: it can never"),
 ("mle", "s12b.steps.5.why", "State clearly whether", "Check whether"),
 ("pr13", "s10.solution.3.why", "makes the p-value almost trivially computable:", "makes the p-value one subtraction:"),
 ("rg11", "s13.blocks.1.body", "with a clearly stated reference for each", "and state the reference category of each"),
 ("rg8", "s7.scenario.body.0", "so distance is clearly relevant in the sample", "so distance is relevant in the sample"),
 ("t1", "s9.blocks.0.body", "The whole sample is sufficient, trivially — keep everything and you have certainly kept enough.", "The whole sample is sufficient: keep everything and you have kept enough."),
 ("t14", "s4.after", "plausibly wrong rather than obviously wrong — which is exactly what the four options are built to exploit", "wrong but believable, which is exactly what the four options are built to exploit"),
 ("t15", "s10.solution.0.why", "even though it is trivially small in the units that matter", "even though it is far too small to matter in practice"),
 ("t15", "s11.blocks.3.body", "small sample, clearly non-normal", "small sample, far from normal"),
 ("t3", "s0.items.1.refresh.2", "The same move, less obviously:", "The same move in a harder place:"),
 ("t6", "s1.body.1", "Obviously the first.", "The first."),
 ("ts11", "s1.scenario.body.0", "clearly better than naive alternatives", "better than naive alternatives"),
 ("ts9", "s1.body.1", "depending on the lag only — trivially so, since it is the same at every lag.", "the same at every lag, so it certainly depends on the lag only."),
 ("ts9", "s2.body.0", "Persistent, and clearly slow to decay — but decaying.", "Persistent and slow to decay, but decaying."),
 ("ts9", "s6.steps.4.why", "the sufficient condition holds trivially and", "the sufficient condition holds and"),
 ("ts9", "s8.scenario.body.0", "the series is clearly autocorrelated", "the series is autocorrelated"),
]
for w in WORDS: D.setdefault(w[0], [])
for stem, items in D.items():
    seed = "seed/lesson_%s.json" % stem
    base = json.loads(subprocess.check_output(["git", "show", "origin/main:" + seed]).decode("utf-8"))["version"]
    major, minor = base.split("."); ver = "%s.%d" % (major, int(minor) + 1)
    with io.open(seed, encoding="utf-8") as f: now = json.load(f)["version"]
    ver = max(ver, now, key=lambda v: [int(x) for x in v.split(".")])                           # already raised by another teach script
    with lesson(seed, ver, NOTE if items else NOTE2) as L:
        for path, text in items: L[path] = text
        for s, path, old, new in WORDS:
            if s != stem: continue
            now = L[path]; assert old in now or new in now, (s, path); L[path] = now.replace(old, new)
    for v in glob.glob("visuals_*.py"):
        s = io.open(v, encoding="utf-8", newline="").read()
        if '"%s"' % seed not in s: continue
        n = re.sub(r'(write\((?:"%s"|SEED), (?:VIS|V\.out\(\)),\s*)"[0-9.]+"' % re.escape(seed), r'\g<1>"%s"' % ver, s)
        if n != s: io.open(v, "w", encoding="utf-8", newline="").write(n)
