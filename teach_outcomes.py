#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Learning outcomes a learner can read at a glance: the 58 that ran past 17 words, shortened. audits/outcomes.txt holds one line
each: lesson, position (from 0), new words. The detail that was cut is taught in the lesson itself."""
import collections, io, sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
BASE = "3bd8093"
D = collections.OrderedDict()
for l in io.open("audits/outcomes.txt", encoding="utf-8").read().strip().split("\n"):
    s, i, t = l.split(" ", 2); assert len(t.split()) <= 17, l; D.setdefault(s, []).append((int(i), t))
for s, rows in D.items():
    seed = "seed/lesson_%s.json" % s; ver = next_version(seed, BASE)
    with lesson(seed, ver, "learning outcomes shortened to one glance each (teach_outcomes.py).") as L:
        for i, t in rows: L.L["objectives"][i] = t
    sync_visual_scripts(seed, ver)
print(sum(map(len, D.values())), "outcomes in", len(D), "lessons")
