#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recomputes the numbers in the Kinesiology and biomechanics lessons: pe3_t1, pe3_t2, pe3_t3, pe3_t4, pe3_t5, pe3_t6, pe3_t7,
pe3_t8, pe3_t9, pe3_t10. Standard library only. Run: python verify_pe3.py

1. Every numeric pool item is solved again from its own data, and the keyed option must show that value. No other option may.
2. Every line of arithmetic printed in a lesson or pool (a × b = c, with squares, roots, sines and cosines) is evaluated.
3. Every chart is recomputed from its formula, and results written in words are checked.
4. Where an order question ranks by a number, the numbers are computed and must rise or fall in the keyed order.
It cannot check facts of anatomy or coaching; those rest on the references of each lesson. g = 9.8 m/s² throughout."""
import json, os, re, sys
from math import asin, cos, degrees, exp, pi, radians, sin, sqrt
try: sys.stdout.reconfigure(encoding="utf-8")
except AttributeError: pass
HERE, g = os.path.dirname(os.path.abspath(__file__)), 9.8
bad, count = [], 0

def ok(name, good, detail=""):
    global count
    count += 1
    if not good:
        bad.append(name); print("FAIL", name, detail)

def load(name):
    with open(os.path.join(HERE, "seed", name), encoding="utf-8") as f: return json.load(f)
TOPICS = ["pe3_t%d" % n for n in range(1, 11)]
LESSON = {t: load("lesson_%s.json" % t) for t in TOPICS}
POOL = {t: load("%s_mastery.json" % t)["items"] for t in TOPICS}

def places(s): return len(s.split(".")[1]) if "." in s else 0
def near(value, shown, slack=0.5001):
    """shown is a printed number; value must round to it."""
    s = shown.replace(",", "").replace("−", "-")
    return abs(value - float(s)) <= slack * 10 ** -places(s) + 1e-9
def first(s): return re.search(r"−?\d[\d,]*(?:\.\d+)?", s).group(0)
S = lambda a: sin(radians(a))
C = lambda a: cos(radians(a))
def flight(v, a, drop=0):
    """seconds in the air and metres travelled, no air resistance, landing `drop` metres below release"""
    up = v * S(a); t = (up + sqrt(up * up + 2 * g * drop)) / g; return t, v * C(a) * t
height = lambda v, a: (v * S(a)) ** 2 / (2 * g)
air_drag = lambda ca, v: .5 * 1.2 * ca * v * v

# ---------------------------------------------------------------- 1. numeric pool items
SOLVED = {
    "pe3_t1": [("from 5° to 132°", 132 - 5)],
    "pe3_t2": [("300 N at 30°", 300 * S(30)), ("500 N at 90°", 500 * .05)],
    "pe3_t3": [("450 N acts on a 75 kg", 450 / 75), ("0.4 kg football", .4 * 25 / .01), ("average force of 1386 N", (1386 - 70 * g) * .3 / 70),
               ("80 kg player running at 5", 80 * 5 / (80 + 70))],
    "pe3_t4": [("14 m/s at 30°", height(14, 30)), ("in the air for 0.5 s", 100 * g * .25 ** 2 / 2), ("9.5 m/s at 20°", flight(9.5, 20, .5)[1])],
    "pe3_t5": [("1.2 m from the axis", 1.2 * 25), ("from 4 m/s to 9 m/s", (9 - 4) / 2), ("3 revolutions per second", 3 * 2 / 5),
               ("2 kg ball moves at 6", .5 * 2 * (10 ** 2 - 6 ** 2))],
    "pe3_t6": [("50 kg box", .4 * 50 * g), ("bounces to 0.49 m", sqrt(.49 / 1.0)), ("e = 0.6 is dropped", 2.5 * .6 ** 2)],
    "pe3_t7": [("8 N at 5 m/s", 8 * (10 / 5) ** 2), ("150 W against the air at 9", 150 * (12 / 9) ** 3), ("volume of 0.0715", 100 * 70 / .0715 / 1000)],
    "pe3_t8": [("crowbar", 500 * .2 / 1.0), ("30 N is held 0.6 m", 30 * .6 / .03), ("load of 40 N in the hand", (40 * .30 + 16 * .15) / .04)],
    "pe3_t10": [("3 steps a second", 3 * 1.6), ("120 pictures a second", (30 + 45) / 120)],
}
for t in TOPICS:
    numeric = [q for q in POOL[t] if q["format"] == "numeric"]
    seen = set()
    for piece, value in SOLVED.get(t, []):
        hit = [q for q in numeric if piece in q["stem"]]
        ok("%s has one numeric item with '%s'" % (t, piece), len(hit) == 1, len(hit))
        if len(hit) != 1: continue
        q = hit[0]; seen.add(q["id"])
        for letter, text in zip("ABCD", q["options"]):
            fits = near(value, first(text))
            if "pictures" in q["stem"]: fits = fits and "%d%%" % round(100 * 30 / (30 + 45)) in text      # this item asks for two numbers
            ok("%s option %s" % (q["id"], letter), fits == (letter == q["answer"]), "%r against %.4f" % (text, value))
    for q in numeric: ok("%s is solved in this script" % q["id"], q["id"] in seen, q["stem"][:70])

# ---------------------------------------------------------------- 2. printed arithmetic
NUM = r"(?:(?:sin|cos) ?\d+(?:\.\d+)?°|½|√?\(?√?\d+(?:,\d{3})*(?:\.\d+)?[²³]?%?\)*[²³]?)"
SPAN = re.compile(r"(?<![\w.,])[(√]*" + NUM + r"(?:\s*[×÷+−=]\s*[(√]*" + NUM + r")+")
UNIT = re.compile(r"(?<=\d) (?:kg m/s|N m|N|J|W|m/s²|m/s|m|s|cm|g|rad/s)(?: (?:east|west))?(?= =)")
def value_of(seg):
    s = re.sub(r"(?<=\d),(?=\d{3})", "", seg.strip())
    s = re.sub(r"(sin|cos) ?(\d+(?:\.\d+)?)°", lambda m: "%s(%s)" % ("S" if m.group(1) == "sin" else "C", m.group(2)), s)
    s = s.replace("×", "*").replace("÷", "/").replace("−", "-").replace("½", "0.5").replace("²", "**2").replace("³", "**3")
    s = re.sub(r"√\(", "sqrt(", s); s = re.sub(r"√(\d+(?:\.\d+)?)", r"sqrt(\1)", s)
    percent = s.endswith("%"); s = s.rstrip("%").strip()
    s += ")" * (s.count("(") - s.count(")"))
    if s.count("(") < s.count(")"): s = s[:len(s) - (s.count(")") - s.count("("))]
    try: return eval(s, {"__builtins__": {}, "S": S, "C": C, "sqrt": sqrt}), percent, s
    except (SyntaxError, ZeroDivisionError, TypeError): return None

def strings(node):
    if isinstance(node, str): yield node
    elif isinstance(node, list):
        for x in node: yield from strings(x)
    elif isinstance(node, dict):
        if isinstance(node.get("prompt"), str) and isinstance(node.get("answer"), str) and node["prompt"].rstrip().endswith("="):
            yield node["prompt"].rstrip() + " " + node["answer"]
        for x in node.values(): yield from strings(x)

equations, skipped = {t: 0 for t in TOPICS}, []
for t in TOPICS:
    for text in strings([LESSON[t], POOL[t]]):
        for m in SPAN.finditer(UNIT.sub("", text)):
            if "=" not in m.group(0): continue
            parts = [value_of(p) for p in m.group(0).split("=")]
            for a, b in zip(parts, parts[1:]):
                if not a or not b: skipped.append((t, m.group(0))); continue
                left, right = a[0], b[0]
                shown = b[2] if re.fullmatch(r"[\d.]+", b[2]) else None
                tol = .5001 * 10 ** -(places(shown) if shown else 1)
                good = abs(left - right) <= tol + 1e-9 or (b[1] and not a[1] and abs(100 * left - right) <= tol + 1e-9)
                equations[t] += 1
                ok("%s arithmetic '%s'" % (t, m.group(0).strip()), good, "%.4f against %.4f" % (left, right))
ok("no printed equation was skipped", not skipped, skipped[:5])

# ---------------------------------------------------------------- 3. charts and results in words
CHARTS = set()
def chart(t, vid):
    found = []
    def walk(n):
        if isinstance(n, dict):
            if n.get("id") == vid and n.get("kind") == "chart": found.append(n)
            for x in n.values(): walk(x)
        elif isinstance(n, list):
            for x in n: walk(x)
    walk(LESSON[t]); ok("%s has chart %s" % (t, vid), len(found) == 1); CHARTS.add((t, vid)); return found[0]
def curve(t, vid, k, f):
    c = chart(t, vid); s = c["series"][k]; xs = s.get("x", c.get("x"))
    ok("%s chart %s series %d" % (t, vid, k), all(abs(y - f(x)) < 1e-3 * (1 + abs(y)) for x, y in zip(xs, s["y"])), s["y"])
def bars(t, vid, values): ok("%s bars %s" % (t, vid), all(abs(a - b) < 1e-6 for a, b in zip(chart(t, vid)["series"][0]["y"], values)))
def ball(v, a): return lambda x: max(0, x * S(a) / C(a) - g * x * x / (2 * (v * C(a)) ** 2))
bars("pe3_t1", "rom", [180, 150, 135, 120, 50, 20])             # clinical norms, not computed
curve("pe3_t2", "angle", 0, lambda a: 100 * S(a))
curve("pe3_t3", "stop", 0, lambda s: 60 * 5 / s)
for k, a in enumerate((30, 45, 60)): curve("pe3_t4", "paths", k, ball(20, a))
curve("pe3_t4", "best", 0, lambda a: flight(13, a, 2.1)[1]); curve("pe3_t4", "best", 1, lambda a: flight(13, a)[1])
curve("pe3_t5", "sprint", 0, lambda s: 11 * (1 - exp(-s / 1.3)))
two = chart("pe3_t6", "two")["series"][0]
ok("pe3_t6 friction example", two["y"] == [min(x, 500 * .6) if x <= 300 else 500 * .48 for x in two["x"]], two)
bars("pe3_t6", "bounce", [100 * e * e for e in (.9, .75, .5, .3)])
curve("pe3_t7", "drag", 0, lambda v: air_drag(.3, v))
curve("pe3_t8", "arm", 0, lambda c: (49 * .35 + 15 * .15) / (c / 100))
bars("pe3_t9", "head", [45 * d / 5 for d in (2, 4, 6, 8)])
bars("pe3_t10", "gait", [60, 40, 22])                           # rounded shares from the running literature, not computed
def all_charts(t):
    def walk(n):
        if isinstance(n, dict):
            if n.get("kind") == "chart": yield (t, n["id"])
            for x in n.values(): yield from walk(x)
        elif isinstance(n, list):
            for x in n: yield from walk(x)
    return set(walk(LESSON[t]))
for t in TOPICS: ok("%s: every chart is recomputed" % t, all_charts(t) <= CHARTS, all_charts(t) - CHARTS)

WHOLE = {t: "\n".join(strings([LESSON[t], POOL[t]])) for t in TOPICS}
best = degrees(asin(13 / sqrt(2 * 13 ** 2 + 2 * g * 2.1)))      # angle of greatest range from a height
forearm = 49 * .35 + 15 * .15
SAID = [  # topic, value, how it is printed, words that must appear
    ("pe3_t2", 100 * (S(60) / S(30) - 1), "73", "about 73%"), ("pe3_t2", 300 * C(30), "260", "260 N"),
    ("pe3_t3", 560 / (70 * g), "0.82", "0.82 of body weight"), ("pe3_t3", 60 * g, "588", "588 N"), ("pe3_t3", 300 / .1 / 588, "5", "About five times her weight"),
    ("pe3_t3", 100 * 3.0 ** 2 / (2 * g), "46", "46 cm"), ("pe3_t3", 1600 - 65 * g, "963", "Net force 963 N"), ("pe3_t3", 7.26 * 14, "102", "about 102"),
    ("pe3_t4", best, "42", "about 42°"), ("pe3_t4", flight(20, 60)[0] / flight(20, 30)[0], "1.7", "1.7 times as long"), ("pe3_t4", flight(20, 30)[1], "35", "land at 35 metres"),
    ("pe3_t4", flight(20, 45)[1], "41", "45 degrees lands at 41 metres"), ("pe3_t4", 25 ** 2 / g, "63.8", "63.8 m"), ("pe3_t4", 100 * S(60), "87", "87% of the greatest range"),
    ("pe3_t4", 14 ** 2 / (2 * g), "10", "reaches 10 m"), ("pe3_t4", 100 * g * .6 ** 2 / 8, "44", "gives 44 cm"), ("pe3_t4", g / 8, "1.225", "1.225 × (flight time)²"),
    ("pe3_t4", flight(13, 45)[1], "17.2", "at 17.2 metres"), ("pe3_t4", flight(13, best, 2.1)[1], "19.2", "at 19.2 metres"),
    ("pe3_t4", flight(9.5, 20, .5)[0], "0.79", "after 0.79 s"), ("pe3_t4", flight(20, 60)[0], "3.5", "3.5 s and 2.0 s"), ("pe3_t4", flight(20, 30)[0], "2.0", "3.5 s and 2.0 s"),
    ("pe3_t4", sqrt(2 * 1.6 / g), "0.571", "0.571 s"), ("pe3_t4", 30 * sqrt(2 * 1.6 / g), "17", "about 17 m"),
    ("pe3_t5", 180 / pi, "57.3", "57.3°"), ("pe3_t5", 2 * pi, "6.28", "6.28 radians"), ("pe3_t5", 28 / 1.8 / (2 * pi), "2.5", "two and a half turns"),
    ("pe3_t5", 60 * g * 4.5 / 10, "265", "about 265 W"), ("pe3_t5", 100 * (1 - .9 ** 2), "19", "about 19%"), ("pe3_t5", 11 * (1 - exp(-1 / 1.3)), "5.9", "5.9 metres per second"),
    ("pe3_t5", 11 * (1 - exp(-2 / 1.3)), "8.6", "8.6 after 2"), ("pe3_t5", 11 * (1 - exp(-5 / 1.3)), "10.8", "10.8 after 5"),
    ("pe3_t6", sqrt(.5), "0.71", "about 0.71"), ("pe3_t6", 1.28 * .64, "0.82", "0.82 m"), ("pe3_t6", 2 * .4 ** 2, "0.32", "0.32 m"), ("pe3_t6", 2 * .5 ** 2, "0.50", "0.50 m"),
    ("pe3_t6", 1.94 / sqrt(.6), "2.5", "1.94 m"),
    ("pe3_t7", 100 * (1.2 ** 3 - 1), "73", "73% more power"), ("pe3_t7", 1000 / 1.2 / 100, "8", "some 800 times less"), ("pe3_t7", (12 / 8) ** 2, "2.25", "2.25 times the drag"),
    ("pe3_t7", 100 - 60 / .062 / 10, "3", "about 3%"), ("pe3_t7", 62 * g - 60 * g, "19.6", "19.6 N"), ("pe3_t7", 150 * (12 / 9) ** 2, "267", "267 W"), ("pe3_t7", 150 * (12 / 9) ** 4, "474", "474 W"),
    ("pe3_t8", forearm / .05, "388", "388 N"), ("pe3_t8", forearm / .03 - forearm / .04, "162", "65 to 160"), ("pe3_t8", forearm / .05 - forearm / .06, "65", "65 to 160"),
    ("pe3_t8", 20 * g * .6, "118", "118 N m"), ("pe3_t8", 20 * g * .25, "49", "49 in the second"), ("pe3_t8", 20 * g * .35, "69", "69 N m less"),
    ("pe3_t8", 20 * g * .35 / .05 / 10, "137", "1370 N less"),
    ("pe3_t10", 100 * (22 / 240) / (2 / 4.3), "20", "about 20% of the cycle"), ("pe3_t10", 1.3 * 60 / 60, "1.3", "1.2 to 1.4 m/s"),
]
for t, value, shown, words in SAID:
    ok("%s: %s" % (t, words), near(value, shown) and words in WHOLE[t], "%.4f, words found: %s" % (value, words in WHOLE[t]))
ok("a third class push of 1 at 10 cm against 90 cm is one ninth", abs(10 / 90 - 1 / 9) < 1e-12 and "one ninth" in WHOLE["pe3_t8"])
ok("half of the flight time is spent in the top quarter of the height", abs(1 - .5 ** 2 - .75) < 1e-12 and "about half of the flight time" in WHOLE["pe3_t4"])
gain = flight(13, 40, 2.2)[1] - flight(13, 40, 1.9)[1]
ok("0.3 m more release height gives roughly 0.3 m", .25 < gain < .35, gain)
ok("5% speed beats 5% height for a shot", flight(13 * 1.05, 40, 2.1)[1] > flight(13, 40, 2.1 * 1.05)[1])
ok("a foot holds at 0.9 and slips at 0.6", .6 * 70 * g < 500 < .9 * 70 * g)
ok("she floats with full lungs and sinks after breathing out", 60 / .062 < 1000 < 60 / .058)

# ---------------------------------------------------------------- 4. order questions that rank by a number
def ranked(t, piece, values, rising=True):
    """values: a piece of each item's text -> its number. The keyed order must be strictly rising (or falling)."""
    q = [x for x in POOL[t] if x["format"] == "order" and piece in x["stem"]]
    ok("%s has the order question '%s'" % (t, piece), len(q) == 1)
    if len(q) != 1: return
    text = {i[0]: i for i in q[0]["items"]}; key = q[0]["options"]["ABCD".index(q[0]["answer"])].split(", ")
    nums = [[v for w, v in values.items() if w in text[k]] for k in key]
    ok("%s order '%s'" % (t, piece), all(len(n) == 1 for n in nums) and all((a[0] < b[0]) == rising and a[0] != b[0] for a, b in zip(nums, nums[1:])), nums)
ranked("pe3_t2", "400 N pull", {"at %d°" % a: S(a) for a in (10, 30, 60, 90)})
ranked("pe3_t3", "by momentum", {"cricket ball": .16 * 40, "shot": 7.26 * 14, "runner": 60 * 5, "rugby": 100 * 6})
ranked("pe3_t3", "stopping the same ball", {"brick": 1 / .002, "stiff": 1 / .02, "that give": 1 / .1, "net": 1 / .5}, False)
ranked("pe3_t4", "by range at equal speed", {"%d°" % a: S(2 * a) for a in (10, 20, 60, 45)})
v0 = 20 * S(45)
ranked("pe3_t4", "vertical speed", {"hits the ground": sqrt(v0 ** 2 + 2 * g * 1.8), "At release": v0, "One tenth": v0 - g * .1, "top": 0}, False)
ranked("pe3_t6", "height of bounce", {"e = %.2f" % e: e * e for e in (.35, .55, .75, .85)})
ranked("pe3_t6", "greatest static friction", {"50 kg": .5 * 50, "80 kg": .4 * 80, "60 kg": .7 * 60, "70 kg": .9 * 70})
ranked("pe3_t8", "by mechanical advantage", {"Forearm": 5 / 35, "See-saw": 1, "Wheelbarrow": 1.2 / .5, "Crowbar": 1 / .2})
ranked("pe3_t8", "10 kg box", {"%d cm" % d: 98 * d / 100 for d in (20, 35, 50, 65)})

print("printed equations checked:", ", ".join("%s %d" % kv for kv in equations.items()))
print("%d checks, %d failed" % (count, len(bad)))
sys.exit(1 if bad else 0)
