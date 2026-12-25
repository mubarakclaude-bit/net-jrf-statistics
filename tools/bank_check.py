#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Compare a merged question bank with the script that first wrote it.

The seed JSON is the source of truth once merged, and teaching notes are added to it later (tools for lesson notes write the
fields in ADDED). What the build script decided must still hold: the same questions in the same order, each with the same
stem, options, key and every other field the script wrote."""
import io, json

ADDED = {"work", "concept", "asked", "optNotes", "checked", "viz"}


def differences(path, built):
    """Lines naming what differs between the seed file at `path` and the bank `built` by its script."""
    built = json.loads(json.dumps(built, ensure_ascii=False))
    try:
        with io.open(path, encoding="utf-8") as f: now = json.load(f)
    except IOError:
        return ["%s is missing" % path]
    out = ["%s: %s changed" % (path, k) for k in built if k != "items" and built[k] != now.get(k)]
    a, b = built["items"], now["items"]
    if [x["id"] for x in a] != [x["id"] for x in b]: return out + ["%s: the questions or their order changed" % path]
    for x, y in zip(a, b):
        bad = sorted(k for k in set(x) | set(y) if x.get(k) != y.get(k) and not (k in ADDED and k not in x))
        if bad: out.append("%s %s: %s changed" % (path, x["id"], ", ".join(bad)))
    return out
