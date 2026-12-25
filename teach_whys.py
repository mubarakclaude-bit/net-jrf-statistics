#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A reason for every solution step that had none, and the one-step maths solutions split into steps.

teach_whys.txt: "@@ stem scene", then "<step number> <reason>" lines.
teach_steps_maths.txt: "@@ stem scene", then "say | math | why" lines that replace the whole solution.
The figures used in the new reasons are asserted below."""
import io, sys
from fractions import Fraction as F
from math import comb, exp, isclose, log, sqrt
sys.path.insert(0, "tools")
from teach_lib import lesson, next_version, sync_visual_scripts, step

BASE = "24f63f3"
NOTE = "a reason added to every solution step that had none (teach_whys.txt)."
NOTE_M = "one-step solutions split into steps with reasons (teach_steps_maths.txt)."

def near(a, b, d=2): assert abs(a - b) <= 0.51 * 10 ** -d, (a, b)

# inference
assert F(17, 9) > F(16, 9) and F(3, 2) < F(17, 9) < 2                       # t7: gamma summaries
near(1 / .29, 3.448, 3); near(sum(comb(20, k) * .3 ** k * .7 ** (20 - k) for k in range(9, 21)), .1133, 4)
near(sum(comb(20, k) * .3 ** k * .7 ** (20 - k) for k in range(10, 21)), .0480, 4); near(.1133 - .0480, .0653, 4); near(exp(-2.5), .08)
R = lambda p, a, b: (16 * p * (1 - p) + (a + (16 - b) * p) ** 2) / b ** 2   # t8: risk of (x + a)/b
for p in (.05, .3, .5, .9): assert isclose(R(p, 2, 20), .01) and isclose(R(p, 0, 16), p * (1 - p) / 16)
# regression and design
near(1 - .4 * 29 / 26, .554, 3); near((.6 / 3) / (.4 / 26), 13.0); assert F(3) / F(5, 4) == F(12, 5) and 2 * 2 - 4 * 1 == 0
assert F(20 - 5, 10 - 4) == F(5, 2) and F(35, 2) / 8 == F(35, 16)
assert (4 + 12 + 3, 2 + 4 + 8, 3 * 4 + 12, 3 + 3 + 3 + 6) == (19, 14, 24, 15) and 6 * 2 == 12 and F(2 - 3, 2) == F(-1, 2)
def f_tail(f, d1, d2, n=40000):                                              # P(F > f), d1 even: closed form
    x = d2 / (d2 + d1 * f); a = d2 / 2; s = t = 1.0
    for j in range(1, d1 // 2): t *= (a + j - 1) / j * (1 - x); s += t
    return x ** a * s
near(f_tail(3.26, 4, 12), .05, 3); near(f_tail(3.49, 2, 20), .05, 3)
# sampling
assert (30 * 400 / 1600, 30 * 1200 / 1600) == (7.5, 22.5) and 4 * 54 == 216 and 50 * 12 / 10 == 60 and 50 - 15 == 35
near(200 / 1.9, 105, 0); near(200 / 1.4, 143, 0)
# stochastic
assert F(3, 10) * F(2, 5) + F(8, 10) * F(3, 5) == F(3, 5); assert F(2, 3) + F(1, 3) * F(4, 7) == F(6, 7) and F(2, 3) * F(6, 7) == F(4, 7)
m1 = F(15, 7); m2 = 1 + m1 / 3; assert 1 + F(2, 3) * m2 == m1; near(5 * exp(-2), .6767, 4)
assert F(1, 7) == F(1, 10) + F(2, 10) * F(1, 7) + F(7, 10) * F(1, 49) and F(1, 4) + F(9, 4) == F(5, 2)
near((1.5 - .9), .6); near((.5 - .3) * 60, 12)
# official statistics and maths
near(189.4 * .5267, 99.76); near(189.4 / .5267, 360, 0); near(1.85 * 918 / 1918, .8855, 4); near(.8855 * .95, .8412, 4)
assert F(6, 5) + F(16, 5) == F(22, 5) and 4.4 < sqrt(20) and 27 * 2 == 54; near(sqrt(20), 4.47); near(log(1.001) / .001, 1)

FIX = {
    "t8": [("s9.solution.6.math", "neither is dominated ⟹ both admissible", "δ₁ and δ₂ are each the unique Bayes rule of a suitable problem ⟹ both admissible"),
           ("s9.solution.6.say", "(d) Admissibility follows from (b).", "(d) Admissibility needs its own argument: a unique Bayes rule is admissible."),
           ("s9.answer", "so neither dominates and both are admissible.", "so neither dominates. Both are admissible, because each is the unique Bayes rule of a suitable problem.")],
    "rg14": [("s11.solution.3.math", "E[Z(Y−βX)]=0", "E[Z(Y−βW)]=0")],
    "ma12": [("s5.problem", "Evaluate ∬ᴿx dA over 0≤x≤1", "Evaluate the double integral ∬ x dA over 0≤x≤1"), ("s7.problem", "∬ᴰ1 dA", "∬ 1 dA")],
    "ma7": [("s5.problem", "∫₁∞x⁻³dx", "∫₁^∞ x⁻³ dx"), ("s5.ask.q", "∫₁∞1/x dx", "∫₁^∞ (1/x) dx")],
}
CORRECTED = {"t8": " Corrected: admissibility no longer rests on the two rules not dominating each other.", "rg14": " Corrected: the IV moment condition uses the observed W.",
             "ma15": " Corrected: the length of (1, 1) is √2."}

def read(name):
    out = {}
    for part in io.open(name, encoding="utf-8").read().split("@@ ")[1:]:
        head, text = part.split("\n", 1); stem, scene = head.split()
        out.setdefault(stem, []).append((scene, text.strip("\n").split("\n")))
    return out

def main():
    whys, maths = read("teach_whys.txt"), read("teach_steps_maths.txt")
    assert not set(whys) & set(maths)
    for stem in list(whys) + list(maths):
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        with lesson(seed, ver, (NOTE if stem in whys else NOTE_M) + CORRECTED.get(stem, "")) as L:
            for scene, lines in whys.get(stem, []):
                key = "steps" if L.sc[scene]["kind"] == "completion" else "solution"
                for x in lines:
                    i, why = x.split(" ", 1); st = L.sc[scene][key][int(i)]
                    assert st.get("why") in (None, "", why), (stem, scene, i, "has another reason already")
                    st["why"] = why
                assert all(x.get("why") for x in L.sc[scene][key]), (stem, scene, "a step is still without a reason")
            for scene, lines in maths.get(stem, []):
                L.sc[scene]["solution"] = [step(*[p.strip() for p in x.split(" | ")]) for x in lines]
            for path, old, new in FIX.get(stem, []):
                now = L[path]
                if new not in now: assert now.count(old) == 1, (stem, path); L[path] = now.replace(old, new)
        sync_visual_scripts(seed, ver)

if __name__ == "__main__": main()
