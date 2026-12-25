#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The 43 passages that still had over 90 words in one paragraph, set as short ones (teach_over90.txt), figures recomputed."""
import sys
from math import atanh, isclose, log, sqrt, tanh
sys.path.insert(0, "tools")
from teach_lib import apply_file
from teach_whys import near

BASE = "0da7f40"
near((6996 / 4122 - 1) * 100, 69.7, 1)
z = atanh(.6); near(z - 1.96 / 3, .0398, 4); near(tanh(z - 1.96 / 3), .0398, 4); near(tanh(z + 1.96 / 3) - .6, .273, 3); near(.6 - .0398, .560, 3)
assert 2 / .5 == 4 and 2 * .5 / .25 == 4 and 1 / .5 == .5 / .25 == 2                     # tosses to the 1st and 2nd head
near(1 - .999 ** 12, .011934, 6); near((.012 / (1 - .999 ** 12) - 1) * 100, .55); assert isclose(7 * .2, 1.4)
u, v = log(2), log(.4 / .7); near(u - v, 1.2528, 4); near(-v / (u - v), .4467, 4); near(u, .6931, 4)
near(1.645 + 1.282, 2.927, 3); near(36 / 19.023, 1.89); near(36 / 2.7, 13.33)
near(1 - .95 ** 20, .642, 3); near(1 - (1 - .05 / 20) ** 20, .0488, 4); near(1.959964 ** 2, 3.841, 3)
assert 75 + 75 + 80 + 70 == 300; near(80 / 3, 26.667, 3); near(70 / 3, 23.333, 3)
D = sqrt(1 - 4 * 9 / 64); near((1 - sqrt(1 - 36 / 64)) / 2, .1693, 4); near((1 + D) / 2, .8307, 4); near(1 / 64, .0156, 4); near(1 / 36, .0278, 4)
near(.98 ** 20, .67); near(1 + .7 ** 2, 1.49); near(2 * .7, 1.4)
near(.25 * .75 ** 11, .01056, 5); near(.25 * .75 ** 12, .00792, 5); near(log(.5) / log(.75), 2.409, 3); assert isclose(1 / 12 + 10 / 12, 11 / 12)

EXTRA = {
    "pr5": " Corrected: a negative binomial that counts trials can also have mean = variance = 4.",
    "ts3": " Corrected: a stationary AR(1) can still have a large ACF at lag 20.",
    "ts8": " Corrected: 0.25(0.75)¹¹ = 0.01056 and 0.25(0.75)¹² = 0.00792; ten inner weights sum to 11/12.",
}

if __name__ == "__main__":
    apply_file("teach_over90.txt", BASE, "paragraphs over 90 words set as short ones, figures recomputed (teach_over90.py).", EXTRA)
    f = "seed/lesson_ts8.json"; s = open(f, encoding="utf-8", newline="").read()          # the same two weights in the solution
    open(f, "w", encoding="utf-8", newline="").write(s.replace("0.01054", "0.01056").replace("0.00790", "0.00792"))
