# -*- coding: utf-8 -*-
"""Helper for the regression visuals_rg*.py scripts: keeps the visuals a scene already carries
(the lesson's flow diagrams) and adds this pass's visuals beside them. Idempotent."""
import io, json, sys
sys.path.insert(0, "tools")
from visuals_lib import *

class Vis:
    def __init__(self, seed):
        with io.open(seed, encoding="utf-8") as f:
            L = json.load(f)
        self.old = {s["id"]: s.get("visuals", []) for s in L["scenes"]}
        self.new = {}
    def add(self, sid, *vs):
        self.new.setdefault(sid, []).extend(vs)
    def out(self):
        res = {}
        for sid, mine in self.new.items():
            ids = {v["id"] for v in mine}
            res[sid] = [v for v in self.old.get(sid, []) if v["id"] not in ids] + mine
            assert len(res[sid]) <= 4, (sid, len(res[sid]))
        return res

def fs(x):
    """Fraction as a short string."""
    from fractions import Fraction
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)
