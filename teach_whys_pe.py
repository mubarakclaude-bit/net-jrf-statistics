#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A reason for each of the 48 guided solution steps of the ten Physical Education lessons (teach_whys_pe.txt)."""
import sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
from teach_whys import read, near

BASE = "8e1a4a1"
NOTE = "a reason added to every guided solution step (teach_whys_pe.txt)."

assert 75 * 68 == 5100 and 5100 // 60 == 85 and 85 - 68 == 17
near(2.4 - 2.0, .4); near(4.96 / 4.73 - 1, .05); near(18.6 / 12.8 - 1, .45); assert (60 - 30) // 10 == 3
near(45 * .9 ** 3, 32.8, 1); near(45 * .95 ** 3, 38.6, 1); near(1 - .5 ** 4, .94); near(1 - .5 ** 6, .98)

for stem, scenes in read("teach_whys_pe.txt").items():
    seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
    with lesson(seed, ver, NOTE) as L:
        for scene, lines in scenes:
            steps = L.sc[scene]["solution"]; assert len(steps) == len(lines), (stem, scene)
            for x in lines:
                i, why = x.split(" ", 1); assert steps[int(i)].get("why") in (None, "", why); steps[int(i)]["why"] = why
    sync_visual_scripts(seed, ver)
