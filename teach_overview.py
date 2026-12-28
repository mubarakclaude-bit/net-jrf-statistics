#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""What a learner sees first on a lesson's own page, and section numbers that match the screen.

  audits/overview/<module>.txt   one entry per lesson: idea, why it matters, level (1 gentle, 2 moderate, 3 demanding) with the
      reason, a tiny worked picture ("row: label | cell ; cell^tag"), a note under it, and the study route ("n what to do", n as shown
      on screen; stored as scene ids, so a scene inserted later cannot shift it).
  REFS   "section 4" inside a lesson meant the fifth section on screen in most lessons, because the author counted from 0. Each lesson
      has the step that turns its old numbers into the numbers shown, and the exceptions, by position in reading order.

Running it again changes nothing: every value is worked out from the text at BASE."""
import collections, glob, io, json, re, subprocess, sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
BASE = "493df94"
NOTE = "an overview that opens with the idea, a small worked picture and a study route%s (teach_overview.py)."
RX = re.compile(r"\b([Ss]ections?|[Ss]cenes?)\s+(\d+(?:(?:,\s*(?:and\s+)?|\s+and\s+|\s+to\s+|\s*[–-]\s*)\d+)*)(?![\d(A-Z]|\.\d)")
REFS = {  # stem: (step, {position: number(s) shown})
 "ma1": (0, {2: "7", 3: "8", 4: "3, 4, 6 and 7", 6: "7"}), "ma4": (2, {}), "mle": (1, {}), "np4": (1, {}), "pr1": (1, {7: "4", 8: "2"}),
 "pr10": (0, {2: "8"}), "pr13": (1, {5: "5", 6: "8", 8: "9", 9: "9", 12: "2"}), "pr3": (0, {2: "8 and 10"}), "pr5": (0, {3: "11", 5: "7"}),
 "pr7": (1, {}), "pr8": (2, {}), "t1": (1, {0: "2"}), "t10": (1, {1: "5, 8 and 9", 5: "11"}), "t11": (1, {4: "9", 5: "11"}), "t12": (0, {}),
 "t13": (1, {0: "5, 7 and 9", 1: "8", 2: "8"}), "t14": (1, {5: "8", 6: "8"}), "t15": (1, {}), "t16": (1, {}), "t17": (1, {3: "4", 4: "15", 5: "4"}),
 "t2": (1, {}), "t3": (1, {4: "13", 7: "10"}), "t5": (1, {}), "t6": (1, {}), "t8": (0, {}), "t9": (1, {}), "ts1": (1, {1: "3", 5: "3, 4 and 7"}),
 "ts10": (1, {}), "ts11": (1, {}), "ts2": (1, {}), "ts3": (1, {1: "7", 13: "2", 18: "11", 19: "12", 21: "13"}), "ts4": (1, {}),
 "ts5": (2, {6: "5", 10: "5", 11: "7", 12: "5"}), "ts6": (0, {}), "ts7": (0, {}), "ts8": (1, {}), "ts9": (1, {})}

FIXES = {"ts3": [("There is no interactive chart here because the app has no time-series visualisation yet; the reference table in section 4 shows the ACF decay patterns instead.",
                  "The interactive chart in section 3 and the reference table in section 4 show how the ACF decays.")]}

def strings(x, path):
    if isinstance(x, dict):
        for k, v in x.items():
            if k not in ("refs", "provenance", "url", "id", "overview"): yield from strings(v, path + [k])
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from strings(v, path + [i])
    elif isinstance(x, str): yield path, x

def renumber(stem, old, new):
    """Set in `new` every string of `old` (the lesson at BASE) with its section numbers as shown on screen."""
    step, exc = REFS[stem]; seen = [0]; n = len(old["scenes"]); changed = []
    def one(m):
        k = seen[0]; seen[0] += 1
        to = exc.get(k) or re.sub(r"\d+", lambda d: str(int(d.group()) + step), m.group(2))
        assert all(1 <= int(d) <= n for d in re.findall(r"\d+", to)), (stem, m.group(0), to)
        word = {"S": "Section", "s": "section"}[m.group(1)[0]] + ("s" if m.group(1).endswith("s") else "")   # the screen says "section"
        return word + " " + to
    for path, s in strings(old, []):
        t = RX.sub(one, s)
        for a, b in FIXES.get(stem, []): t = t.replace(a, b)
        if t != s:
            o = new
            for p in path[:-1]: o = o[p]
            assert o[path[-1]] in (s, t), (stem, path, "edited since BASE"); o[path[-1]] = t; changed.append((s, t))
    assert not [k for k in exc if k >= seen[0]], (stem, "position past the last reference", seen[0])
    return changed

def entry(text, scenes):
    o = {"look": {"rows": []}}
    for line in text.strip().split("\n"):
        k, v = line.split(": ", 1); v = v.strip()
        if k == "row":
            label, cells = v.split(" | ", 1)
            tag = label.split("^"); cells = [(c.strip().split("^") if "^" in c else c.strip()) for c in cells.split(" ; ")]
            if len(tag) > 1: label = tag[0]; cells[0] = [cells[0], tag[1]]
            o["look"]["rows"].append([label, cells])
        elif k == "note": o["look"]["note"] = v
        elif k == "level": o["level"], o["levelWhy"] = int(v[0]), v[2:]
        elif k == "route":
            o["route"] = []
            for r in v.split(" / "):
                m = re.match(r"(\d+) (.+)$", r); assert m, r
                o["route"].append([scenes[int(m.group(1)) - 1]["id"], m.group(2)])
        else: assert k in ("idea", "why"), k; o[k] = v
    return {k: o[k] for k in ("idea", "why", "level", "levelWhy", "look", "route")}

done, swaps = set(), []
for f in sorted(glob.glob("audits/overview/*.txt")):
    for part in io.open(f, encoding="utf-8").read().split("@@ ")[1:]:
        stem, text = part.split("\n", 1); stem = stem.strip(); assert stem not in done, stem; done.add(stem)
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        old = json.loads(subprocess.check_output(["git", "show", BASE + ":" + seed]).decode("utf-8"))
        with lesson(seed, ver, NOTE % (", and section numbers that match the screen" if stem in REFS else "")) as L:
            if stem in REFS: swaps += renumber(stem, old, L.L)
            out = {}
            for k, v in L.L.items():
                if k == "overview": continue
                out[k] = v
                if k == "estMin": out["overview"] = entry(text, L.L["scenes"])
            L.L = out
        sync_visual_scripts(seed, ver)
assert set(REFS) <= done
# the same words stand in some visuals scripts, which can write a caption again
for vis in glob.glob("visuals_*.py"):
    with io.open(vis, encoding="utf-8", newline="") as fh: s = fh.read()
    n = s
    for a, b in swaps:
        if len(a) < 300 and a in n and b not in n: n = n.replace(a, b)
    if n != s:
        with io.open(vis, "w", encoding="utf-8", newline="") as fh: fh.write(n)
        print("caption", vis)
print(len(done), "lessons,", len(swaps), "passages renumbered")
