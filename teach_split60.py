#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Every Statistics paragraph of 61 to 90 words becomes two or three shorter ones, cut where the thought changes.

    python teach_split60.py            apply the corrections, then the cuts (running it again changes nothing)

teach_split60_fixes.txt  wording that was wrong or could not be cut: "@@ stem path | old words", then the new words on the
                         next line (⏎ starts a new paragraph)
teach_split60_cuts.txt   "stem path | first words of the new paragraph"; no word changes"""
import sys
sys.path.insert(0, "tools")
from teach_lib import apply_cuts
from teach_whys import near

BASE = "c431fa8"
NOTE = "paragraphs over 60 words cut into shorter ones%s (teach_split60.py)."

# the figures in the corrected sentences
assert 40 / 50 == .8 and 20 / 50 == .4 and 30 / 50 == .6                      # t7: Beta(20, 20), n = 10, x from 0 to 10
near(1 - .95 ** 20, .64, 2)                                                   # t15
d = (1 - 4 * .49 ** 2) ** .5; near((1 - d) / .98, .817, 3); near((1 + d) / .98, 1.223, 3)     # ts2
for f in (.95, .99): near((1 / (1 - f)) / (1 / (1 - f * f)), 1 + f)           # ts10
for z in (1, -1): assert 1 - z ** 2 == 0                                      # ts1: roots of 1 − B²

if __name__ == "__main__": apply_cuts("teach_split60_fixes.txt", "teach_split60_cuts.txt", BASE, NOTE)
