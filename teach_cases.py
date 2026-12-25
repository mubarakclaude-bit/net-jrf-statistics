#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""The real-world case under a scene, set out in steps: the idea at work, a heading for every paragraph, the case's own figures,
and long cases cut to under 200 words. The text is in audits/scenarios/, one entry per case, so it can be read and corrected there:

  steps1.txt, steps2.txt   stem scene :: idea :: heading | heading ^first words of a new step | ... :: label=figure; label=figure
      The first paragraph is always "The situation"; each heading takes the next paragraph. A heading with ^ starts a new step
      inside the current paragraph, at those words. No word of the paragraphs changes.
  long.txt                 @@ stem scene :: idea :: figures, then the new text; "# heading" starts a step

Every figure shown must stand in the case itself. Running this again changes nothing."""
import collections, glob, io, json, re, subprocess, sys
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts
BASE = "2e1159e"
NOTE = "real-world cases set out in steps, with the idea at work named%s (teach_cases.py)."
D = "audits/scenarios/"
read = lambda p: io.open(D + p, encoding="utf-8").read()
flat = lambda t: " ".join(t.split())
digits = lambda t: re.findall(r"\d[\d,.]*\d|\d|one|two|three|four|five|six|seven|eight|nine|ten|twelve|sixteen|twenty", t)

def figures(s, body, where):
    out = [x.strip().split("=", 1) for x in s.split(";") if x.strip()]
    text = " " + flat(" ".join(body)) + " "
    for k, v in out:
        for n in digits(v): assert re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d]|\.\d)", text, re.I), (where, "figure not in the case", k, n)
    assert not out or 2 <= len(out) <= 4, (where, "2 to 4 figures")
    return out

old = lambda seed: {s["id"]: s["scenario"] for s in json.loads(subprocess.check_output(["git", "show", BASE + ":" + seed]).decode("utf-8"))["scenes"] if s.get("scenario")}
todo, orig = collections.OrderedDict(), {}
def before(stem, scene):
    seed = "seed/lesson_%s.json" % stem
    if stem not in orig: orig[stem] = old(seed)
    return orig[stem][scene]["body"]

for line in (read("steps1.txt") + read("steps2.txt")).strip().split("\n"):
    part = [x.strip() for x in line.split(" :: ")]; stem, scene = part[0].split()
    src, k, body, heads = before(stem, scene), 0, [], ["The situation"]
    body.append(src[0])
    for h in part[2].split(" | "):
        if "^" in h:
            h, start = [x.strip() for x in h.split("^")]
            assert body[-1].count(start) == 1, (stem, scene, start); i = body[-1].index(start)
            a, b = body[-1][:i].rstrip(), body[-1][i:]; assert a, (stem, scene, start); body[-1:] = [a, b]
        else: k += 1; assert k < len(src), (stem, scene, "too many headings"); body.append(src[k])
        heads.append(h.strip())
    assert k == len(src) - 1, (stem, scene, "headings", k, "paragraphs", len(src) - 1)
    assert flat(" ".join(body)) == flat(" ".join(src)), (stem, scene, "words changed")
    todo.setdefault(stem, []).append((scene, part[1], heads, body, figures(part[3] if len(part) > 3 else "", body, stem + " " + scene), False))
for part in read("long.txt").split("@@ ")[1:]:
    head, text = part.split("\n", 1); f = [x.strip() for x in head.split(" :: ")]; stem, scene = f[0].split(); before(stem, scene)
    chunks = re.split(r"^# (.+)\n", text, flags=re.M); body = [x.rstrip("\n") for x in chunks[::2]]; heads = ["The situation"] + chunks[1::2]
    todo.setdefault(stem, []).append((scene, f[1], heads, body, figures(f[2] if len(f) > 2 else "", body, f[0]), True))

for stem, items in todo.items():
    assert {i[0] for i in items} == set(orig[stem]), (stem, "a case is missing", set(orig[stem]) - {i[0] for i in items})
    seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
    with lesson(seed, ver, NOTE % (", and the longest shortened" if any(i[5] for i in items) else "")) as L:
        for scene, uses, heads, body, facts, _ in items:
            sn = L.sc[scene]["scenario"]; new = collections.OrderedDict((k, sn[k]) for k in ("teaser", "title") if k in sn)
            new.update(uses=uses, body=body, heads=heads)
            if facts: new["facts"] = facts
            new.update((k, v) for k, v in sn.items() if k not in new and k != "facts")
            assert len(heads) == len(body) and all(0 < len(h) <= 44 for h in heads) and len(uses) <= 48, (stem, scene, heads, uses)
            assert sum(len(b.split()) for b in body) <= 200, (stem, scene, "over 200 words")
            L.sc[scene]["scenario"] = new
    sync_visual_scripts(seed, ver)
print(len(todo), "lessons,", sum(map(len, todo.values())), "cases")
