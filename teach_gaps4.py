#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Brownian motion: an optional scene for the Poisson process lesson (December 2026).

The GATE papers of 2021 to 2025 each ask one question on it and no lesson taught it. Works like teach_gaps3.py. Every number
is asserted in verify_lesson_gaps4.py. Running it twice gives the same file."""
import io, json, re, sys
sys.path.insert(0, "tools")
from teach_lib import next_version, sync_visual_scripts
from teach_gaps2 import b
BASE, SEED = "f5fc9bbf", "seed/lesson_stochastic_t5.json"
SCENE = {"kind": "theory", "id": "brownian", "mins": 9, "ext": True, "title": "Brownian motion: independent normal increments", "objective": "Find means, variances, covariances and conditional means of a standard Brownian motion.", "blocks": [
  b("def", "Standard Brownian motion", "The Poisson process has independent increments that are counts. Standard Brownian motion W(t) also has independent increments, but they are normal:\n    W(0) = 0\n    W(t) − W(s) ~ N(0, t − s) for s < t\n    increments over separate intervals are independent\n    the path has no jumps\nIt is also called the Wiener process. Taking s = 0 gives W(t) ~ N(0, t), so the variance is t and the standard deviation is √t.
Here N(μ,σ²) means a normal distribution with mean μ and variance σ². Thus this increment has mean 0, variance t−s, and standard deviation √(t−s)."),
  b("step", "Two times are related", "Find E[W(2)W(6)]. Split the later value at time 2:\n    W(6) = W(2) + D, where D = W(6) − W(2) ~ N(0, 4)\nD is independent of W(2) and has mean 0. So\n    E[W(2)W(6)] = E[W(2)²] + E[W(2)]E[D] = 2 + 0 = 2\nIn general Cov(W(s), W(t)) = min(s, t), the smaller of the two times."),
  b("step", "Sums and differences", "The variance of W(1) + W(4) needs the covariance:\n    Var = 1 + 4 + 2 × min(1, 4) = 7\nThe variance of W(4) − W(1) needs only the length of the interval:\n    Var = 4 − 1 = 3"),
  b("step", "Given the present value", "Suppose W(3) = 2. What is known about W(8)?\nThe increment from time 3 to time 8 is N(0, 5) and is independent of W(3). So, given W(3) = 2,\n    W(8) ~ N(2, 5)\nThe mean is 2 and E[W(8)² | W(3) = 2] = 5 + 2² = 9. For any variable Y, E[Y²]=Var(Y)+(E[Y])². Given W(3)=2, W(8) has variance 5 and mean 2, so its conditional second moment is 5+2².\nA probability uses the standard deviation √t: P(W(4) > 2) = P(Z > 2/2) = 1 − Φ(1) = 0.1587. If Y~N(0,4), then Y/√4~N(0,1), called the standard normal Z. Φ(z) is the probability that Z≤z, so the upper-tail probability is 1−Φ(z)."),
  b("step", "A product of two values", "Find the variance of W(1)W(3). Write W(3) = W(1) + D with D ~ N(0, 2), independent of W(1).\nFor a standard normal variable the fourth moment is 3. Then\n    E[W(1)²W(3)²] = E[W(1)⁴] + E[W(1)²]E[D²] = 3 + 2 = 5\nThe term with 2W(1)³D has mean 0. The mean of the product is min(1, 3) = 1, so\n    Var = 5 − 1² = 4")],
  "ask": {"q": "W(t) is a standard Brownian motion. Find Var(W(7) − W(5)) and Var(W(7) + W(5)). Why are they different?", "nudge": "The difference is one increment. For the sum, use Cov(W(5), W(7)) = min(5, 7)."},
  "visuals": [{"id": "brownian-cov", "kind": "grid", "title": "Cov(W(s), W(t)) = min(s, t)", "alt": "A table of covariances for s and t equal to 1, 2, 3 and 4. Each entry is the smaller of s and t, and the diagonal entries 1, 2, 3, 4 are the variances.", "at": 1,
    "colh": ["t = 1", "2", "3", "4"], "rowh": ["s = 1", "2", "3", "4"], "rows": [["1", "1", "1", "1"], ["1", "2", "2", "2"], ["1", "2", "3", "3"], ["1", "2", "3", "4"]], "caption": "Each entry is the smaller of the two times. The diagonal gives the variances."}]}
OBJ = "Use independent normal increments to work with a standard Brownian motion."
SHEET = "Brownian motion: W(t) − W(s) ~ N(0, t − s) for s < t, separate increments are independent, and Cov(W(s), W(t)) = min(s, t)."
if __name__ == "__main__":
    ver = next_version(SEED, BASE); raw = io.open(SEED, encoding="utf-8").read(); L = json.loads(raw)
    sc = [x for x in L["scenes"] if x["id"] != "brownian"]; at = max(i for i, x in enumerate(sc) if x["kind"] != "quiz")
    L["scenes"] = sc[:at + 1] + [SCENE] + sc[at + 1:]
    if OBJ not in L["objectives"]: L["objectives"].append(OBJ)
    if SHEET not in L["revision"]["sheet"]: L["revision"]["sheet"].append(SHEET)
    if L["version"] != ver:
        L["provenance"] = "v%s, December 2026: added Brownian motion as an optional scene, asked in each GATE paper from 2021 to 2025 (teach_gaps4.py; numbers asserted in verify_lesson_gaps4.py). " % ver + L["provenance"]; L["version"] = ver
    m = re.search(r"\n( +)\S", raw)
    io.open(SEED, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=len(m.group(1)) if m else 1) + ("\n" if raw.endswith("\n") else ""))
    sync_visual_scripts(SEED, ver); print("stochastic-t5", ver)
