#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared plumbing for lesson_<stem>.py in a factual subject, so each script holds only its own words. The shape is
lessons/TEMPLATE.py: the same scenes, the same fields, the same 20-item pool.

    import sys; sys.path.insert(0, "tools"); from lesson_lib import *
    foundation(...); intuition(...); theory(...)        scenes, in order; ids s0, s1, ... are given by position
    one(...); num(...); multi(...); match(...); order(...)   questions, in order
    finish("pe2-t1", title=..., ...)                     writes seed/lesson_pe2_t1.json and seed/pe2_t1_mastery.json

What the library decides, so an author cannot get it wrong: where the right answer goes (each letter is right five times),
the option strings of match, order and multi-statement questions (built from the facts themselves), and the ids."""
import io, itertools, json, os, random
from visuals_lib import chart, series, compare, steps, grid   # noqa: F401  (for the lesson scripts)

S, Q = [], []
UNIT = {"pe2": "Exercise physiology", "pe3": "Kinesiology and biomechanics"}   # first part of the breadcrumb
LET, ROM = "ABCD", ["I", "II", "III", "IV"]
NOTE = ("Proposed platform settings, not an NTA rule. Overall 80%, with a 50% floor on match and order questions, answered "
        "without hints. Each paper is drawn to the mix below, 3 easy, 5 moderate and 2 hard; NTA publishes no official split.")

# ---------------------------------------------------------------- scenes
def _s(kind, mins, title, obj, ask=None, **kw):
    d = {"kind": kind, "id": "s%d" % len(S), "mins": mins, "title": title, "objective": obj}
    if ask: d["ask"] = {"q": ask[0], "nudge": ask[1]}
    d.update({k: v for k, v in kw.items() if v is not None}); S.append(d); return d

def scen(teaser, title, body, q, answer): return {"teaser": teaser, "title": title, "body": body, "q": q, "answer": answer}

def flow(title, alt, labels, note=None):
    """A chain of boxes, top to bottom."""
    n = [{"id": "n%d" % i, "r": i, "c": 0, "w": 2, "label": l, "kind": "start" if i == 0 else "end" if i == len(labels) - 1 else "step"} for i, l in enumerate(labels)]
    d = {"title": title, "alt": alt, "nodes": n, "edges": [{"from": a["id"], "to": b["id"]} for a, b in zip(n, n[1:])]}
    if note: d["note"] = note
    return d

def foundation(title, obj, ask, body, items, mins=6, **kw):
    _s("foundation", mins, title, obj, ask, body=body, items=[{"ask": a, "recall": r, "refresh": f} for a, r, f in items], **kw)
def intuition(title, obj, ask, body, mins=6, **kw): _s("intuition", mins, title, obj, ask, body=body, **kw)
def theory(title, obj, ask, blocks, table=None, mins=7, **kw):
    _s("theory", mins, title, obj, ask, blocks=[{"t": t, "h": h, "body": b} for t, h, b in blocks],
       table=table and {"caption": table[0], "head": table[1], "rows": table[2]}, **kw)
def worked(title, obj, ask, problem, st, after, mins=6, **kw):
    _s("worked", mins, title, obj, ask, problem=problem, steps=[{"say": a, "math": b, "why": c} for a, b, c in st], after=after, **kw)
def recall(title, obj, items, mins=3): _s("recall", mins, title, obj, intro="Answer each one before you reveal it.", items=[{"q": q, "a": a} for q, a in items])
def completion(title, obj, problem, st, after, mins=5, **kw):
    """st: [(say, prompt, answer, accept, hint, why)]"""
    _s("completion", mins, title, obj, problem=problem, after=after, steps=[{"say": s, "blank": {"prompt": p, "answer": a, "accept": acc, "hint": h}, "why": w} for s, p, a, acc, h, w in st], **kw)
def guided(title, obj, problem, hints, answer, check, sol, mins=5, **kw):
    """sol: [(say, math)]"""
    _s("guided", mins, title, obj, problem=problem, hints=hints, answer=answer, check=check, solution=[{"say": a, "math": b} for a, b in sol], **kw)
def trapcheck(obj, items, mins=5): _s("trapcheck", mins, "Six statements", obj, intro="Decide true or false on all six before you see any reason.", items=[{"claim": c, "tf": t, "why": w} for c, t, w in items])
def summary(body, mins=3): _s("summary", mins, "What you should now be able to do", "Check yourself against the whole topic.", body=body)

# ---------------------------------------------------------------- questions
def _q(fmt, diff, stem, right, wrong, exp, **kw):
    assert len(wrong) == 3 and len({right, *[w[0] for w in wrong]}) == 4, stem
    Q.append(dict(format=fmt, diff=diff, stem=stem, right=right, wrong=wrong, explanation=exp, **kw))
def _w(xs): return [tuple(p.strip() for p in x.split("|", 1)) for x in xs]
def one(diff, stem, right, wrong, exp):
    """wrong: ["option text | why it is wrong", ...] three of them; exp explains the right answer."""
    _q("single", diff, stem, right, _w(wrong), exp)
def num(diff, stem, right, wrong, exp, check): _q("numeric", diff, stem, right, _w(wrong), exp, check=check)
def _names(ls): return (", ".join(ls[:-1]) + " and " + ls[-1] if len(ls) > 1 else ls[0]) + ("" if len(ls) == 4 else " only")
def multi(diff, stem, sts, exp):
    """sts: [(statement, True/False, why)] four of them. The options are built from which are true."""
    key = tuple(l for l, s in zip(LET, sts) if s[1]); assert 2 <= len(key) <= 4 and len(sts) == 4, stem
    pool = [c for r in (2, 3, 4) for c in itertools.combinations(LET, r) if c != key]
    rnd = random.Random(stem); rnd.shuffle(pool); pool.sort(key=lambda c: len(set(c) ^ set(key)))
    wrong = []
    for c in pool[:3]:
        extra, miss = [x for x in c if x not in key], [x for x in key if x not in c]
        why = ("It includes statement " + " and ".join(extra) + ", which is false" if extra else "") + ("; it also " if extra and miss else "It " if miss else "") + ("leaves out statement " + " and ".join(miss) + ", which is true" if miss else "")
        wrong.append((_names(list(c)), why + "."))
    _q("multi", diff, stem, _names(list(key)), wrong, exp, statements=[s[0] for s in sts], verdicts={l: {"tf": s[1], "why": s[2]} for l, s in zip(LET, sts)})
def match(diff, stem, pairs, exp):
    """pairs: [(left, its right partner)] four of them, matched correctly. List II is then shuffled."""
    rnd = random.Random(stem); perm = list(range(4))
    while any(i == p for i, p in enumerate(perm)) and perm == sorted(perm): rnd.shuffle(perm)
    shown = [pairs[p][1] for p in perm]; assert len(set(shown)) == 4, stem
    key = [perm.index(i) for i in range(4)]; txt = lambda k: ", ".join("%s-%s" % (LET[i], ROM[k[i]]) for i in range(4))
    others = [list(p) for p in itertools.permutations(range(4)) if list(p) != key]; rnd.shuffle(others)
    near = lambda p: sum(a == b for a, b in zip(p, key)); wrong = []
    for want in (2, 1, 0): wrong.append(next(p for p in others if near(p) == want))
    def why(p): i = next(i for i in range(4) if p[i] != key[i]); return "%s belongs with “%s”, not with “%s”." % (pairs[i][0], pairs[i][1], shown[p[i]])
    _q("match", diff, stem, txt(key), [(txt(p), why(p)) for p in wrong], exp, pairs=[["%s. %s" % (LET[i], pairs[i][0]), "%s. %s" % (ROM[i], shown[i])] for i in range(4)])
def order(diff, stem, items, exp):
    """items: four, given in the right order. They are shown shuffled."""
    rnd = random.Random(stem); perm = list(range(4))
    while perm == sorted(perm): rnd.shuffle(perm)
    key = [perm.index(i) for i in range(4)]; txt = lambda k: ", ".join(LET[i] for i in k)
    others = [list(p) for p in itertools.permutations(range(4)) if list(p) != key]; rnd.shuffle(others)
    near = lambda p: sum(a == b for a, b in zip(p, key)); wrong = [next(p for p in others if near(p) == 2)]
    wrong += [p for p in others if near(p) == 1][:1] + [p for p in others if near(p) == 0][:1]
    def why(p): i = next(i for i in range(4) if p[i] != key[i]); return "%s place goes to “%s”, not to “%s”." % (["First", "Second", "Third", "Last"][i], items[i], items[perm[p[i]]])
    _q("order", diff, stem, txt(key), [(txt(p), why(p)) for p in wrong], exp, items=["%s. %s" % (LET[i], items[perm[i]]) for i in range(4)])

def ref(title, where, site, url, typ, free, why, checked="2026-12-25"):
    return {"title": title, "where": where, "site": site, "url": url, "type": typ, "free": free, "checked": checked, "why": why}
def openstax(section, slug, why): return ref("Anatomy and Physiology 2e", "Section " + section, "OpenStax", "https://openstax.org/books/anatomy-and-physiology-2e/pages/" + slug, "Free online textbook", True, why)
def physics(section, slug, why): return ref("College Physics 2e", "Section " + section, "OpenStax", "https://openstax.org/books/college-physics-2e/pages/" + slug, "Free online textbook", True, why)
MCARDLE = lambda ch, why: ref("Exercise Physiology: Nutrition, Energy, and Human Performance", ch, "McArdle, Katch and Katch", "", "Textbook", False, why)
KENNEY = lambda ch, why: ref("Physiology of Sport and Exercise", ch, "Kenney, Wilmore and Costill", "", "Textbook", False, why)

def finish(topic, title, area, engine, engineName, objectives, prereq, traps, sheet, cards, tricks, shortcuts, remember, howto, refs, provenance, anchors=()):
    mod, t = topic.split("-"); setid = "%s_%s_mastery" % (mod, t)
    _s("quiz", 12, "Mastery test", "Show it on questions you have not seen.", setId=setid)
    assert len(Q) == 20, "%d questions" % len(Q)
    letters = list(LET * 5); rnd = random.Random(topic); rnd.shuffle(letters); items = []
    for i, (q, L) in enumerate(zip(Q, letters), 1):
        k = LET.index(L); wrong = q.pop("wrong"); right = q.pop("right"); random.Random(q["stem"]).shuffle(wrong)
        opts = wrong[:k] + [(right, None)] + wrong[k:]
        d = {"id": "%s-m-%02d" % (topic, i), "format": q.pop("format"), "topic": topic, "diff": q.pop("diff"), "stem": q.pop("stem"), "options": [o[0] for o in opts], "answer": L, "explanation": q.pop("explanation")}
        d.update(q); notes = {LET[j]: o[1] for j, o in enumerate(opts) if o[1]}; assert L not in notes and len(notes) == 3
        d["optNotes"] = notes; items.append(d)
    les = {"id": mod + t, "topicId": topic, "moduleId": mod, "title": title, "breadcrumb": UNIT[mod] + " → " + area,
           "engine": engine, "engineName": engineName, "version": "1.0", "status": "approved", "estMin": sum(s["mins"] for s in S if not s.get("ext")),
           "objectives": objectives, "prereq": [{"id": "p%d" % (i + 1), "name": n, "why": w} for i, (n, w) in enumerate(prereq)], "traps": traps,
           "revision": {"sheet": sheet, "cards": [list(c) for c in cards], "tricks": tricks, "shortcuts": shortcuts, "remember": remember},
           "howto": howto, "refs": refs,
           "mastery": {"minQ": 10, "pass": 80, "draw": 10, "fmtMin": {"match": 50, "order": 50}, "diffMix": {"easy": 3, "moderate": 5, "hard": 2}, "noHints": True, "retestDays": 7, "note": NOTE},
           "provenance": provenance, "scenes": S}
    if anchors: les["anchors"] = [{"paper": p, "q": n} for p, n in anchors]
    pool = {"moduleId": mod, "topicId": topic, "source": "mastery", "label": title + " — mastery test (unseen)", "count": 20, "items": items}
    for path, doc in (("seed/lesson_%s_%s.json" % (mod, t), les), ("seed/%s.json" % setid, pool)):
        with io.open(path, "w", encoding="utf-8", newline="\n") as f: json.dump(doc, f, ensure_ascii=False, indent=1)
    print("wrote lesson_%s_%s: %d scenes, %d min, 20 questions" % (mod, t, len(S), les["estMin"]))
