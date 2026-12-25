#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Physical Education unit 3: a reason for each of the 62 guided solution steps (teach_whys_pe3.txt), and 14 scenario
paragraphs over 90 words split where the thought changes, words unchanged (teach_splits_pe3.txt)."""
import io, sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
from teach_whys import read, near

BASE = "0eb9879"
NOTE = "a reason added to every guided solution step and long scenario paragraphs split (teach_whys_pe3.py)."

assert 90 + 110 == 200 and 90 * 6 - 110 * 4 == 100; near((1600 - 65 * 9.8) / 65, 14.8, 1)
near(1 - (9 / 10) ** 2, .19); assert (12 / 8) ** 2 == 2.25; near(25.92 / 11.52, 2.25); near(.8 ** 2, .64)
near((2 * 1.6 / 9.8) ** .5, .571, 3); near(2.94 / 2 * .3, .441, 3); assert 45 * 8 / 5 == 4 * 45 * 2 / 5 == 72

cuts = [x.split(" | ") for x in io.open("teach_splits_pe3.txt", encoding="utf-8").read().strip().split("\n")]
for stem, scenes in read("teach_whys_pe3.txt").items():
    seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
    with lesson(seed, ver, NOTE) as L:
        for scene, lines in scenes:
            steps = L.sc[scene]["solution"]; assert len(steps) == len(lines), (stem, scene)
            for x in lines:
                i, why = x.split(" ", 1); assert steps[int(i)].get("why") in (None, "", why); steps[int(i)]["why"] = why
        for where, start in cuts:
            s, scene, k = where.split()
            if s != stem: continue
            path = "%s.scenario.body.%s" % (scene, k); now = L[path]
            if "\n" + start not in now: assert now.count(" " + start) == 1, (where, start); L[path] = now.replace(" " + start, "\n" + start)
    sync_visual_scripts(seed, ver)
