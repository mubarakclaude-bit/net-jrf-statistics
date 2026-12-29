#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Shared plumbing for visuals_<stem>.py, so each lesson's script holds only its own numbers and
visuals. docs/VISUALS.md is the method.

    import sys; sys.path.insert(0, "tools"); from visuals_lib import *
    VIS = {}
    VIS["s1"] = [chart("id", "line", "Title", "alt text ...", x, [series("label", y)], at=3, caption="...")]
    write("seed/lesson_x.json", VIS, "1.1", "visuals added: ...; verified ...")
"""
import datetime, io, json, re
from fractions import Fraction

def r(x, k=6):
    """Round for the JSON; compute with Fraction or float, round only here."""
    return round(float(x), k)

def rs(xs, k=6):
    return [r(x, k) for x in xs]

def grid(a, b, n):
    """n+1 evenly spaced points from a to b, rounded for the JSON."""
    return [r(a + (b - a) * i / n, 6) for i in range(n + 1)]

def series(label, y, style="main", x=None, fill=False, dots=False):
    """x: this series' own x values (a curve such as a circle or level set; line or scatter only).
    fill: close the curve and shade the region inside it (line only).
    dots: draw this series as points on a line chart, so data and a fitted line share one chart."""
    s = {"label": label, "y": rs(y), "style": style}
    if x is not None: s = {"label": label, "x": rs(x), "y": rs(y), "style": style}
    if fill: s["fill"] = True
    if dots: s["dots"] = True
    return s

def _base(vid, kind, title, alt, at, caption, extra):
    v = {"id": vid, "kind": kind, "title": title, "alt": alt}
    if at is not None: v["at"] = at
    v.update(extra)
    if caption: v["caption"] = caption
    return v

def chart(vid, type_, title, alt, x, ser, at=None, caption=None, **kw):
    """kw: xlab, ylab, xlabels, ymin, ymax, xmin, xmax, equal, marks, hline, shade, frames, ms.
    x may be None when every series carries its own x. equal=True draws one unit the same length on both axes."""
    base = {"type": type_, "series": ser}
    if x is not None: base["x"] = rs(x)
    return _base(vid, "chart", title, alt, at, caption, dict(base, **kw))

def frame(label, ys, note=None, marks=None, xs=None):
    """xs: per-series x lists, for series that carry their own x (None keeps a series' x)."""
    f = {"label": label, "series": [{"y": rs(y)} for y in ys]}
    if xs:
        for d, xv in zip(f["series"], xs):
            if xv is not None: d["x"] = rs(xv)
    if note: f["note"] = note
    if marks: f["marks"] = marks
    return f

def steps(vid, title, alt, items, at=None, caption=None):
    """items: [(heading, body or None, math or None)]"""
    its = []
    for h, b, m in items:
        d = {"h": h}
        if b: d["body"] = b
        if m: d["math"] = m
        its.append(d)
    return _base(vid, "steps", title, alt, at, caption, {"items": its})

def tree(vid, title, alt, branches, root="", at=None, caption=None, leaf="product"):
    """branches: [node(label, p, [children])]; p may be a Fraction, siblings must sum to 1."""
    return _base(vid, "tree", title, alt, at, caption, {"root": root, "branches": branches, "leaf": leaf})

def node(label, p=None, children=None, pl=None):
    d = {"label": label}
    if p is not None: d["p"] = r(p, 8)
    if pl: d["pl"] = pl
    if children: d["children"] = children
    return d

def anatomy(vid, title, alt, parts, at=None, caption=None):
    """parts: [(text, label or None, tone or None)]"""
    ps = []
    for t, l, tone in parts:
        d = {"text": t}
        if l: d["label"] = l
        if tone: d["tone"] = tone
        ps.append(d)
    return _base(vid, "anatomy", title, alt, at, caption, {"parts": ps})

def compare(vid, title, alt, cols, at=None, caption=None):
    """cols: [(heading, tone, [items])]"""
    return _base(vid, "compare", title, alt, at, caption,
                 {"cols": [{"h": h, "tone": t, "items": its} for h, t, its in cols]})

def frac(x, limit=1000):
    """A probability as a short label: Fraction(3, 8) -> "3/8", 0.25 -> "1/4", 0.3 -> "0.3"."""
    f = Fraction(x).limit_denominator(limit)
    if abs(float(f) - float(x)) < 1e-12 and f.denominator <= 24:
        return str(f.numerator) if f.denominator == 1 else "%d/%d" % (f.numerator, f.denominator)
    return ("%.4f" % float(x)).rstrip("0").rstrip(".")

def states(vid, title, alt, nodes, edges, at=None, caption=None, layout="circle", stochastic=False, key=None, undirected=False):
    """A state diagram. nodes: [(id, label or None, tone or None)]; edges: [(from, to, label)].
    layout "row" for a birth-death chain or random walk. stochastic=True makes the validator check that each
    state's outgoing labels add to 1. key: [(tone, label)] explains the node tones (e.g. transient / recurrent)."""
    d = {"layout": layout, "nodes": [], "edges": [{"from": a, "to": b, "label": l} for a, b, l in edges]}
    for i, l, tone in nodes:
        n = {"id": i}
        if l: n["label"] = l
        if tone: n["tone"] = tone
        d["nodes"].append(n)
    if stochastic: d["stochastic"] = True
    if undirected: d["undirected"] = True   # a graph, not transitions: plain lines, each pair given once
    if key: d["key"] = [{"tone": t, "label": l} for t, l in key]
    return _base(vid, "states", title, alt, at, caption, d)

def matrix_edges(ids, P):
    """Edges for every positive entry of a transition matrix, labelled with frac()."""
    return [(ids[i], ids[j], frac(P[i][j])) for i in range(len(ids)) for j in range(len(ids)) if P[i][j] > 0]

def plotgrid(vid, title, alt, rows, at=None, caption=None, rowh=None, colh=None, tones=None, key=None, check=None, bibd=None):
    """A table of cells: a Latin square, a block layout, an incidence table. A cell is a string or {"t":..., "tone":...}.
    tones: {"A": "ac", ...} colours every cell holding that symbol. check="latin" makes the validator prove each symbol
    appears once per row and column; check="bibd" with bibd={"v","b","r","k","lambda"} proves rows (blocks) form that BIBD."""
    d = {"rows": rows}
    for k, val in (("rowh", rowh), ("colh", colh), ("tones", tones), ("check", check), ("bibd", bibd)):
        if val is not None: d[k] = val
    if key: d["key"] = [{"tone": t, "label": lab} for t, lab in key]
    return _base(vid, "grid", title, alt, at, caption, d)

def write(seed, vis, version, note):
    """Rebuild `visuals` on the named scenes only, bump version, prepend one provenance line. Idempotent."""
    with io.open(seed, encoding="utf-8") as f:
        L = json.load(f)
    ids = {s["id"]: s for s in L["scenes"]}
    for sid, vs in vis.items():
        assert sid in ids, "no scene %s in %s" % (sid, seed)
        sc = ids[sid]   # a theory scene places visuals after its blocks; other scenes after body paragraphs
        span = len((sc.get("blocks") if sc.get("kind") == "theory" else (sc.get("body") or sc.get("blocks"))) or [])
        for v in vs:
            assert v.get("at") is None or v["at"] < span, (sid, v["id"], v.get("at"), span)
        # visuals_play.py owns ids starting "play-" and visuals_parts.py those starting "parts-": they stay, after the lesson's own
        ids[sid]["visuals"] = vs + [v for v in ids[sid].get("visuals") or [] if v["id"].startswith(("play-", "parts-", "line-"))]
    head = "v%s, " % version
    line = head + datetime.date.today().strftime("%B %Y") + ": " + note + " "
    prov = L.get("provenance", "")
    # re-running replaces this script's own line (same version and note, any date); otherwise prepend
    mine = re.match(re.escape(head) + r"[A-Z][a-z]+ \d{4}: " + re.escape(note) + " ", prov)
    if mine: L["provenance"] = line + prov[mine.end():]
    elif not prov.startswith(head): L["provenance"] = line + prov
    L["version"] = version
    # keep the file's own layout (indent width, final newline) so the diff shows only what changed
    with io.open(seed, encoding="utf-8") as f:
        raw = f.read()
    m = re.search(r"\n( +)\S", raw)
    out = json.dumps(L, ensure_ascii=False, indent=len(m.group(1)) if m else 1)
    with io.open(seed, "w", encoding="utf-8", newline="\n") as f:
        f.write(out + ("\n" if raw.endswith("\n") else ""))
    print("wrote %s: %d visuals across %d scenes" % (seed, sum(len(v) for v in vis.values()), len(vis)))
