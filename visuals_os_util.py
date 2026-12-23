# -*- coding: utf-8 -*-
"""Helper for the official-statistics visual scripts: loads a lesson's text (without its visuals) so every
fact a visual states can be checked against the lesson itself."""
import io, json, re

def norm(t):
    t = t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    return re.sub(r"\s+", " ", t)

def lesson_text(seed):
    with io.open(seed, encoding="utf-8") as f:
        L = json.load(f)
    out = []
    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k != "visuals": walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
        elif isinstance(o, str): out.append(o)
    walk(L)
    return norm(" ".join(out))

def checker(seed):
    lt = lesson_text(seed)
    def q(*phrases):
        for p in phrases:
            assert norm(p) in lt, "not in lesson: " + p
    return q
