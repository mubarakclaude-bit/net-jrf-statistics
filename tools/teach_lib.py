#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Plumbing for teach_<module>.py: rewriting the teaching text of merged lessons (docs/CONTENT_GUIDE.md, 3a).

    from teach_lib import *
    with lesson("seed/lesson_x.json", "4.5", "what changed") as L:
        L["s1.body.0"] = "new text"          # scene s1, body paragraph 0
        L["s5.steps.2.why"] = "..."

A path must already exist, except that a missing last key of an object may be added (such as "after"). Scene ids, scene order
and the number of body paragraphs and theory blocks cannot change, because visuals are placed by those positions and learners'
progress is stored by scene id. Values are set, not appended, so running a script twice gives the same file."""
import copy, datetime, io, json, re

class lesson:
    def __init__(self, seed, version, note):
        self.seed, self.version, self.note = seed, version, note
    def __enter__(self):
        with io.open(self.seed, encoding="utf-8") as f: self.raw = f.read()
        self.L = json.loads(self.raw); self.before = copy.deepcopy(self.L)
        self.sc = {s["id"]: s for s in self.L["scenes"]}
        return self
    def _at(self, path):
        head, *rest = path.split("."); o = self.sc[head] if head in self.sc else self.L[head]
        if not rest: raise KeyError(path)
        for k in rest[:-1]: o = o[int(k)] if isinstance(o, list) else o[k]
        return o, (int(rest[-1]) if isinstance(o, list) else rest[-1])
    def __getitem__(self, path):
        o, k = self._at(path); return o[k]
    def __setitem__(self, path, v):
        o, k = self._at(path)
        if isinstance(o, list): o[k]                      # must exist
        o[k] = v
    def __exit__(self, et, *_):
        if et: return False
        for a, b in zip(self.before["scenes"], self.L["scenes"]):
            assert a["id"] == b["id"] and a["kind"] == b["kind"], "scene ids and kinds are fixed"
            for k in ("body", "blocks"):
                assert len(a.get(k) or []) == len(b.get(k) or []), (a["id"], k, "count changed: visuals are placed by position")
        assert len(self.before["scenes"]) == len(self.L["scenes"])
        head = "v%s, " % self.version
        # replace this note's own line wherever it stands (same version, any date), so a second run changes nothing
        prov = re.sub(re.escape(head) + r"[A-Z][a-z]+ \d{4}: " + re.escape(self.note) + " ", "", self.L["provenance"])
        self.L["provenance"] = head + datetime.date.today().strftime("%B %Y") + ": " + self.note + " " + prov
        self.L["version"] = self.version
        m = re.search(r"\n( +)\S", self.raw)
        out = json.dumps(self.L, ensure_ascii=False, indent=len(m.group(1)) if m else 1) + ("\n" if self.raw.endswith("\n") else "")
        with io.open(self.seed, "w", encoding="utf-8", newline="\n") as f: f.write(out)
        print("wrote", self.seed, "v" + self.version)
        return False

def step(say, math, why=None):
    return {"say": say, "math": math, "why": why} if why else {"say": say, "math": math}


def next_version(seed, base):
    """One minor version above the one this lesson had at the commit `base`, however often the script runs."""
    import subprocess
    major, minor = json.loads(subprocess.check_output(["git", "show", base + ":" + seed]).decode("utf-8"))["version"].split(".")
    return "%s.%d" % (major, int(minor) + 1)


def sync_visual_scripts(seed, ver):
    """A lesson's own visuals script writes a version too: keep it equal to the seed's, so running it never lowers it."""
    import glob
    for vis in glob.glob("visuals_*.py"):
        with io.open(vis, encoding="utf-8", newline="") as f: s = f.read()
        new = re.sub(r'(write\((?:"%s"|SEED), (?:VIS|V\.out\(\)),\s*)"[0-9.]+"' % re.escape(seed), r'\g<1>"%s"' % ver, s) if '"%s"' % seed in s else s
        if new != s:
            with io.open(vis, "w", encoding="utf-8", newline="") as f: f.write(new)


def apply_file(txt, base, note, extra=None):
    """Put a text file of passages into their lessons. An entry "@@ stem path | words" replaces the line of that passage that
    starts with those words by the lines under it. base is the commit whose versions these edits build on; each lesson is
    raised once above it, and so is the version in its visuals script. Running it again changes nothing."""
    import collections
    todo = collections.OrderedDict()
    for part in io.open(txt, encoding="utf-8").read().split("@@ ")[1:]:
        head, text = part.split("\n", 1); where, start = head.split(" | ", 1); stem, path = where.split()
        todo.setdefault(stem, []).append((path, start, text.rstrip("\n")))
    for stem, items in todo.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, base)
        with lesson(seed, ver, note + (extra or {}).get(stem, "")) as L:
            for path, start, text in items:
                now = L[path]
                if text in now: continue
                lines = now.split("\n"); hit = [i for i, x in enumerate(lines) if x.lstrip().startswith(start)]
                assert len(hit) == 1, (stem, path, start, now[:80])
                lines[hit[0]] = text; L[path] = "\n".join(lines)
        sync_visual_scripts(seed, ver)


def apply_cuts(fixes_txt, cuts_txt, base, note):
    """Reword, then cut, passages of several lessons. Running it again changes nothing.

    fixes_txt  "@@ stem path | old words", then the new words on the next line (⏎ starts a new paragraph)
    cuts_txt   "stem path | first words of the new paragraph"; no word changes
    note       has one %s, which becomes ", and wording corrected" for a lesson with a fix"""
    import collections
    todo = collections.OrderedDict()
    for part in io.open(fixes_txt, encoding="utf-8").read().split("@@ ")[1:]:
        head, new = part.rstrip("\n").split("\n"); where, old = head.split(" | ", 1); stem, path = where.split()
        todo.setdefault(stem, ([], []))[0].append((path, old, new.replace("⏎", "\n")))
    for line in io.open(cuts_txt, encoding="utf-8").read().strip().split("\n"):
        where, start = line.split(" | ", 1); stem, path = where.split(); todo.setdefault(stem, ([], []))[1].append((path, start))
    for stem, (fixes, cuts) in todo.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, base)
        with lesson(seed, ver, note % (", and wording corrected" if fixes else "")) as L:
            for path, old, new in fixes:
                now = L[path]; flat = " ".join(now.split())            # cuts may have broken the new words over lines
                if " ".join(new.split()) in flat and (old not in now or old in new): continue
                assert now.count(old) == 1, (stem, path, old[:60]); L[path] = now.replace(old, new)
            for path, start in cuts:
                now = L[path]
                if re.search(r"\n" + r"\s+".join(map(re.escape, start.split())), now): continue   # a later cut may fall inside `start`
                assert now.count(" " + start) == 1, (stem, path, start); L[path] = now.replace(" " + start, "\n" + start)
        sync_visual_scripts(seed, ver)
