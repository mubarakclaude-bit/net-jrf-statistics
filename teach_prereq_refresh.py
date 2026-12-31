#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Six refreshers for ideas that lessons assume and that no section explained (found when every assumed idea was linked to
the section that teaches it, tools/syllabus/prereqs-107.txt). Checked by verify_prereq_refresh.py. Running this twice gives
the same files."""
import io, json, re, sys
sys.path.insert(0, "tools")
from teach_lib import next_version, sync_visual_scripts
BASE = "537b77fe"
ITEMS = {   # file stem: (what, first in the list?, item)
"pr4": ("a worked mean and variance", True, {
  "ask": "X is 0, 1 or 2 with probabilities 0.2, 0.5 and 0.3. Find E(X) and Var(X).",
  "recall": "E(X) = 1.1 and Var(X) = 0.49.",
  "refresh": [
    "The expectation E(X) is the long-run average. Multiply each value by its probability and add: 0(0.2) + 1(0.5) + 2(0.3) = 1.1. For a continuous variable, integrate x·f(x) instead of adding.",
    "The variance is the average squared distance from the mean. The quick way is Var(X) = E(X²) − [E(X)]². Here E(X²) = 0(0.2) + 1(0.5) + 4(0.3) = 1.7, so Var(X) = 1.7 − 1.21 = 0.49. The standard deviation is √0.49 = 0.7.",
    "Two rules are used all the time: E(aX + b) = aE(X) + b and Var(aX + b) = a²Var(X). Adding b moves every value by the same amount, so it does not change the spread."]}),
"ma16": ("a refresher on multiplying matrices", True, {
  "ask": "Let A = [[1,2],[3,4]] and B = [[5,6],[7,8]]. What is AB, and what is the transpose of A?",
  "recall": "AB = [[19,22],[43,50]] and Aᵀ = [[1,3],[2,4]].",
  "refresh": [
    "Entry (i, j) of AB uses row i of A and column j of B. Multiply the matching entries and add. The top-left entry is 1·5 + 2·7 = 19, and the top-right entry is 1·6 + 2·8 = 22.",
    "The product AB exists only when A has as many columns as B has rows. A 2×3 matrix times a 3×4 matrix gives a 2×4 matrix.",
    "The order matters. Here BA = [[23,34],[31,46]], which is not AB.",
    "The transpose turns rows into columns. For a product the order is reversed: (AB)ᵀ = BᵀAᵀ."]}),
"ma5": ("the rules of differentiation", False, {
  "ask": "Differentiate x³, x²eˣ and log(1 + x²).",
  "recall": "3x², (2x + x²)eˣ and 2x/(1 + x²).",
  "refresh": [
    "Learn four derivatives: xⁿ gives nxⁿ⁻¹, eˣ gives eˣ, log x gives 1/x (for x > 0), and a constant gives 0.",
    "Product rule: (uv)′ = u′v + uv′. With u = x² and v = eˣ this gives 2xeˣ + x²eˣ.",
    "Chain rule: differentiate the outer function, then multiply by the derivative of the inner one. For log(1 + x²) the outer part gives 1/(1 + x²) and the inner part gives 2x.",
    "Quotient rule: (u/v)′ = (u′v − uv′)/v², where v is not 0."]}),
"ma4": ("a refresher on partial fractions", False, {
  "ask": "Write 1/(n(n + 1)) as a difference of two fractions. What is 1/(1·2) + 1/(2·3) + 1/(3·4)?",
  "recall": "1/n − 1/(n + 1). The sum is 3/4.",
  "refresh": [
    "To split 1/(n(n + 1)), write it as A/n + B/(n + 1). Multiplying by n(n + 1) gives 1 = A(n + 1) + Bn. Putting n = 0 gives A = 1, and n = −1 gives B = −1.",
    "The sum then becomes (1 − 1/2) + (1/2 − 1/3) + (1/3 − 1/4). Everything in the middle cancels and 1 − 1/4 = 3/4 is left. This is called telescoping. The first N terms add to 1 − 1/(N + 1), which tends to 1.",
    "Ratios of factorials cancel in the same way: (n + 1)!/n! = n + 1, because (n + 1)! = (n + 1)·n!."]}),
"pr5": ("a refresher on the binomial theorem", False, {
  "ask": "What is C(4, 2)? Expand (a + b)⁴.",
  "recall": "C(4, 2) = 6, and (a + b)⁴ = a⁴ + 4a³b + 6a²b² + 4ab³ + b⁴.",
  "refresh": [
    "C(n, k) = n!/[k!(n − k)!] counts the ways to choose k things out of n when the order does not matter. C(4, 2) = 24/(2·2) = 6.",
    "The binomial theorem says (a + b)ⁿ = Σ C(n, k) aᵏ bⁿ⁻ᵏ, added over k = 0, 1, …, n. To get aᵏ you choose which k of the n brackets give an a, and there are C(n, k) ways.",
    "With a = p and b = 1 − p the sum is 1ⁿ = 1. So the binomial probabilities add to 1."]}),
"rg11": ("a refresher on logarithms and percentage changes", False, {
  "ask": "In a model for log(wage), a dummy variable has the coefficient 0.20. By what percentage does the predicted wage differ?",
  "recall": "By 100(e^0.20 − 1), which is about 22.1%.",
  "refresh": [
    "Adding 0.20 to log(wage) multiplies the wage by e^0.20, because e^(a + b) = e^a·e^b. Since e^0.20 is about 1.2214, the wage is about 22.1% higher.",
    "For a small coefficient, 100 times the coefficient is a good approximation: 0.03 means about 3% (exactly 3.05%). For a larger one it is not: 0.20 would be read as 20% instead of 22.1%.",
    "A negative coefficient works the same way. For −0.20 the change is 100(e^−0.20 − 1), about −18.1%, not −20%."]}),
}
if __name__ == "__main__":
    for stem, (what, first, item) in ITEMS.items():
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE); raw = io.open(seed, encoding="utf-8").read(); L = json.loads(raw)
        s = next(x for x in L["scenes"] if x["kind"] == "foundation")
        rest = [x for x in s["items"] if x["ask"] != item["ask"]]; s["items"] = [item] + rest if first else rest + [item]
        if L["version"] != ver:
            s["mins"] += 1; L["estMin"] += 1; L["version"] = ver
            L["provenance"] = "v%s, December 2026: added %s to the opening section (teach_prereq_refresh.py; checked in verify_prereq_refresh.py). " % (ver, what) + L["provenance"]
        m = re.search(r"\n( +)\S", raw)
        io.open(seed, "w", encoding="utf-8", newline="\n").write(json.dumps(L, ensure_ascii=False, indent=len(m.group(1)) if m else 1) + ("\n" if raw.endswith("\n") else ""))
        sync_visual_scripts(seed, ver); print(stem, ver, len(s["items"]), "refreshers")
