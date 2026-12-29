#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One plain line under each key result that stated a formula with almost no words. audits/inwords.txt: lesson, section id, block
position (from 0), the words. The line is added at the end of the block as "In words: ..."; nothing else changes."""
import collections, io, sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
BASE = "6949d8d0"
MARK = "\nIn words: "
D = collections.OrderedDict()
for l in io.open("audits/inwords.txt", encoding="utf-8").read().strip().split("\n"):
    s, sid, i, t = l.split(" ", 3); assert len(t.split()) <= 40 and t.endswith("."), l; D.setdefault(s, []).append((sid, int(i), t))
for s, rows in D.items():
    seed = "seed/lesson_%s.json" % s; ver = next_version(seed, BASE)
    with lesson(seed, ver, "a line in plain words under key results that were a bare formula (teach_inwords.py).") as L:
        ids = {x["id"]: x for x in L.L["scenes"]}
        for sid, i, t in rows:
            b = ids[sid]["blocks"][i]; assert b["t"] == "formula", (s, sid, i)
            b["body"] = b["body"].split(MARK)[0].rstrip() + MARK + t
    sync_visual_scripts(seed, ver)
print(sum(map(len, D.values())), "lines in", len(D), "lessons")
