#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every Statistics paragraph of 61 to 90 words becomes two or three shorter ones, cut where the thought changes.

    python teach_split60.py            apply the corrections, then the cuts (running it again changes nothing)

teach_split60_fixes.txt  wording that was wrong or could not be cut: "@@ stem path | old words", then the new words on the
                         next line (⏎ starts a new paragraph)
teach_split60_cuts.txt   "stem path | first words of the new paragraph"; no word changes"""
import collections, io, sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
from teach_whys import near

BASE = "c431fa8"
NOTE = "paragraphs over 60 words cut into shorter ones%s (teach_split60.py)."

# the figures in the corrected sentences
assert 40 / 50 == .8 and 20 / 50 == .4 and 30 / 50 == .6                      # t7: Beta(20, 20), n = 10, x from 0 to 10
near(1 - .95 ** 20, .64, 2)                                                   # t15
d = (1 - 4 * .49 ** 2) ** .5; near((1 - d) / .98, .817, 3); near((1 + d) / .98, 1.223, 3)     # ts2
for f in (.95, .99): near((1 / (1 - f)) / (1 / (1 - f * f)), 1 + f)           # ts10
for z in (1, -1): assert 1 - z ** 2 == 0                                      # ts1: roots of 1 − B²

def rows(name): return io.open(name, encoding="utf-8").read()
todo = collections.OrderedDict()
for part in rows("teach_split60_fixes.txt").split("@@ ")[1:]:
    head, new = part.rstrip("\n").split("\n"); where, old = head.split(" | ", 1); stem, path = where.split()
    todo.setdefault(stem, ([], []))[0].append((path, old, new.replace("⏎", "\n")))
for line in rows("teach_split60_cuts.txt").strip().split("\n"):
    where, start = line.split(" | ", 1); stem, path = where.split(); todo.setdefault(stem, ([], []))[1].append((path, start))

if __name__ == "__main__":
    for stem, (fixes, cuts) in todo.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, NOTE % (", and wording corrected" if fixes else "")) as L:
            for path, old, new in fixes:
                # a fix that keeps the old words is done once the new ones are there; cuts may have broken its lines since
                now = L[path]; flat = " ".join(now.split())
                if " ".join(new.split()) in flat and (old not in now or old in new): continue
                assert now.count(old) == 1, (stem, path, old[:60]); L[path] = now.replace(old, new)
            for path, start in cuts:
                now = L[path]
                if "\n" + start in now: continue
                assert now.count(" " + start) == 1, (stem, path, start); L[path] = now.replace(" " + start, "\n" + start)
        sync_visual_scripts(seed, ver)
