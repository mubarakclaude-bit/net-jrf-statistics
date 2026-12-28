#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The main formula of a lesson taken apart, for the lessons that had no such picture. The words are in audits/parts/*.txt:

  @@ stem                 the lesson (seed/lesson_<stem>.json)
  at: s3 1                optional: scene, and the block it follows; otherwise the block that holds most of the formula
  title: ...
  f: text ^label^tone ¦ text ¦ ...     the pieces in order; label and tone are optional
  cap: ...                what it is for, when it holds and a small example; {expressions} are computed here, never typed

These visuals have the id "parts-1". tools/visuals_lib.write() keeps them when a lesson's own visuals_<stem>.py is run."""
import glob, io, json, math, re, sys
sys.path.insert(0, "tools")
import numpy as np
from scipy import stats as st
from visuals_lib import anatomy
from teach_lib import lesson, next_version, sync_visual_scripts
BASE = "3bd8093"
NOTE = "the main formula taken apart piece by piece, with a computed example (visuals_parts.py)."
TONES = ("ac", "ok", "och", "bad", "dim")

def compute(cap, stem):
    def one(m):
        v = eval("f'''{%s}'''" % m.group(1).replace("\n", " "), {"math": math, "np": np, "st": st})
        return re.sub(r"^-|(?<=[\s(])-(?=\d)", "−", v)
    out = re.sub(r"\{([^{}]+)\}", one, cap); assert "{" not in out, stem
    return out

def grams(t):
    t = re.sub(r"\s+", "", t); return {t[i:i + 3] for i in range(len(t) - 2)}

n, show = 0, "-v" in sys.argv
for f in sorted(glob.glob("audits/parts/*.txt")):
    for part in io.open(f, encoding="utf-8").read().split("@@ ")[1:]:
        stem, rest = part.strip().split("\n", 1); d = dict(l.split(": ", 1) for l in rest.split("\n"))
        parts = []
        for p in d["f"].split("¦"):
            x = [y.strip() for y in p.split("^", 1)]
            # "^" also writes a power: a label starts at " ^" only
            m = re.match(r"^(.*?)\s\^(.+?)(?:\^(%s))?$" % "|".join(TONES), p.strip())
            parts.append((m.group(1).strip(), m.group(2).strip(), m.group(3)) if m else (p.strip(), None, None))
        assert 2 <= sum(1 for p in parts if p[1]) <= 7, stem
        assert all(len(p[1].split()) <= 9 for p in parts if p[1]), (stem, "a label of more than nine words")
        cap = compute(d["cap"], stem); assert len(cap.split()) <= 62, (stem, len(cap.split()))
        alt = "The formula " + " ".join(p[0] for p in parts) + ". " + "; ".join("%s: %s" % (p[0], p[1]) for p in parts if p[1]) + "."
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, NOTE) as L:
            for s in L.L["scenes"]:
                if s.get("visuals"): s["visuals"] = [v for v in s["visuals"] if v["id"] != "parts-1"]
                if s.get("visuals") == []: del s["visuals"]
            G = grams("".join(p[0] for p in parts)); best = None
            if "at" in d:
                sid, at = d["at"].split(); best = (9, [s for s in L.L["scenes"] if s["id"] == sid][0], int(at))
            else:
                for s in L.L["scenes"]:
                    if s["kind"] not in ("theory", "intuition", "explore") or s.get("ext"): continue
                    bl = [b.get("title", "") + " " + b["body"] for b in s["blocks"]] if s["kind"] == "theory" and s.get("blocks") else (s.get("body") or [])
                    for i, b in enumerate(bl):
                        sc = len(G & grams(b)) / len(G)
                        if best is None or sc > best[0] + 1e-9: best = (sc, s, i)
            sc, s, at = best
            s.setdefault("visuals", []).append(anatomy("parts-1", d["title"], alt, parts, at=at, caption=cap))
            if show:
                b = (s.get("blocks") if s["kind"] == "theory" else s.get("body"))[at]; b = b if isinstance(b, str) else b.get("title", "") + " · " + b["body"]
                print("%-15s %.2f %s@%d | %s\n      %s" % (stem, sc, s["id"], at, b[:110].replace("\n", " / "), cap))
        sync_visual_scripts(seed, ver); n += 1
print(n, "lessons")
