#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Events, σ-fields and random variables: an optional scene for the Bayes and conditional probability lesson (December 2026).

GATE 2023 asked two questions on it and no lesson taught it. Works like teach_gaps2.py. Every number is asserted in
verify_lesson_gaps3.py. Running it twice gives the same file."""
import io, json, re, sys
sys.path.insert(0, "tools")
from teach_lib import next_version, sync_visual_scripts
from teach_gaps2 import b
BASE, SEED = "9e90278", "seed/lesson_pr12.json"
SCENE = {"kind": "theory", "id": "sigma", "mins": 7, "ext": True, "title": "Events, σ-fields and random variables", "objective": "Decide which sets have a probability, and which functions are random variables.", "blocks": [
  b("def", "Which sets are events?", "A probability is given only to the sets in a chosen list G, called a σ-field. The list must satisfy three rules:\n    it contains Ω\n    if it contains A, it contains the complement of A\n    if it contains A₁, A₂, …, it contains their union\nA set in G is called an event."),
  b("step", "A small example", "Let Ω = {1, 2, 3, 4}, split into the parts {1}, {2, 3} and {4}. All unions of these parts form a σ-field with 2³ = 8 sets, including the empty set. For each of the three parts, choose whether it is included in a union or left out. That gives 2 choices three times, so 2³=8 unions, including choosing none (the empty set).\nSuppose P({1}) = 0.2 and P({1, 2, 3}) = 0.7. Then\n    P({4}) = 1 − 0.7 = 0.3\n    P({2, 3}) = 0.7 − 0.2 = 0.5\n    P({1, 4}) = 0.2 + 0.3 = 0.5\nThe set {2} is not in this G, so it has no probability here."),
  b("def", "Random variable", "A function X on Ω is a random variable with respect to G if the set {ω: X(ω) ≤ x} is in G for every number x.\nWithout this, P(X ≤ x) would have no meaning for some x."),
  b("step", "Testing two functions", "Keep the parts {1}, {2, 3} and {4}.\nLet X take the values 5, 6, 6, 8 at 1, 2, 3, 4. The sets {X ≤ x} are ∅, {1}, {1, 2, 3} and Ω. All are in G, so X is a random variable.\nLet Y take the values 5, 6, 7, 8. Then {Y ≤ 6} = {1, 2}, which is not in G, so Y is not a random variable with respect to G."),
  b("step", "The short test, and two extremes", "When G is made from a few parts, a function is a random variable exactly when it is constant on each part. A set in G can include a whole part, but cannot select only some outcomes inside it. If the function takes two different values in one part, a threshold between them selects only one value and creates a set outside G.\nIf G contains every subset of Ω, every function is a random variable.\nIf G contains only ∅ and Ω, only constant functions are.")],
  "ask": {"q": "Ω = {1, 2, 3, 4} and G = {∅, Ω, {1, 2}, {3, 4}}. Let X(ω) be 1 for odd ω and 0 for even ω. Is X a random variable with respect to G?", "nudge": "Which ω have X ≤ 0? Is that set in G?"},
  "visuals": [{"id": "sigma-parts", "kind": "grid", "title": "Two functions on the parts {1}, {2, 3}, {4}", "alt": "A table with the outcomes 1, 2, 3, 4 as columns. The part row shows a, b, b, c. X is 5, 6, 6, 8, constant on each part. Y is 5, 6, 7, 8, which differs inside part b.", "at": 3,
    "colh": ["1", "2", "3", "4"], "rowh": ["part", "X", "Y"], "rows": [["a", "b", "b", "c"], ["5", "6", "6", "8"], ["5", "6", "7", "8"]], "caption": "X has one value inside part b. Y has two, so Y splits a part that G cannot split."}]}
OBJ = "Decide whether a function is a random variable with respect to a given σ-field."
SHEET = "X is a random variable for G when {X ≤ x} is in G for every x; for a G made of parts, X must be constant on each part."
if __name__ == "__main__":
    ver = next_version(SEED, BASE); raw = io.open(SEED, encoding="utf-8").read(); L = json.loads(raw)
    sc = [x for x in L["scenes"] if x["id"] != "sigma"]; at = max(i for i, x in enumerate(sc) if x["kind"] != "quiz")
    L["scenes"] = sc[:at + 1] + [SCENE] + sc[at + 1:]
    if OBJ not in L["objectives"]: L["objectives"].append(OBJ)
    if SHEET not in L["revision"]["sheet"]: L["revision"]["sheet"].append(SHEET)
    if L["version"] != ver:
        L["provenance"] = "v%s, December 2026: added σ-fields and random variables as an optional scene, which two GATE 2023 questions need (teach_gaps3.py; numbers asserted in verify_lesson_gaps3.py). " % ver + L["provenance"]; L["version"] = ver
    m = re.search(r"\n( +)\S", raw)
    io.open(SEED, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=len(m.group(1)) if m else 1) + ("\n" if raw.endswith("\n") else ""))
    sync_visual_scripts(SEED, ver); print("pr12", ver)
