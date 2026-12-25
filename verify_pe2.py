#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recomputes the numbers in the Exercise physiology lessons: pe2_t1, pe2_t2, pe2_t3, pe2_t4, pe2_t5, pe2_t6, pe2_t7,
pe2_t8, pe2_t9, pe2_t10. Standard library only. Run: python verify_pe2.py

1. Every numeric pool item is solved again from its own data, and the keyed option must show that value. No other option may.
2. Every line of arithmetic printed in a lesson or pool (a x b = c) is evaluated.
3. The computed charts and results written in words are recomputed.
It cannot check facts of physiology; those rest on the references of each lesson."""
import json, os, re, sys
try: sys.stdout.reconfigure(encoding="utf-8")
except AttributeError: pass
HERE = os.path.dirname(os.path.abspath(__file__))
bad, count = [], 0

def ok(name, good, detail=""):
    global count
    count += 1
    if not good:
        bad.append(name); print("FAIL", name, detail)

def load(name):
    with open(os.path.join(HERE, "seed", name), encoding="utf-8") as f: return json.load(f)
TOPICS = ["pe2_t%d" % n for n in range(1, 11)]
LESSON = {t: load("lesson_%s.json" % t) for t in TOPICS}
POOL = {t: load("%s_mastery.json" % t) for t in TOPICS}
POOL = {t: (p if isinstance(p, list) else p["items"]) for t, p in POOL.items()}

def places(s): return len(s.split(".")[1]) if "." in s else 0
def near(value, shown, slack=0.5001):
    """shown is a printed number; value must round to it."""
    s = shown.replace(",", "").replace("−", "-")
    return abs(value - float(s)) <= slack * 10 ** -places(s) + 1e-9
def first(s): return re.search(r"−?\d[\d,]*(?:\.\d+)?", s).group(0)

# ---------------------------------------------------------------- 1. numeric pool items
airway = lambda p: 0.2093 * (p - 47)
karvonen = lambda age, rest, share: (220 - age - rest) * share + rest
fat_left = lambda kcal, mass, cho, pro: (kcal - 4 * mass * (cho + pro)) / 9
SOLVED = {
    "pe2_t1": [("30 times a minute with a tidal volume of 2", 30 * 2), ("30-year-old has a resting", karvonen(30, 70, .60)),
               ("cardiac output is 24 litres", 24 * 160 / 80)],
    "pe2_t5": [("2.5 litres of oxygen", 2.0 / 2.5), ("70 kg woman walks at 4 METs", 4 * 3.5 * 70),
               ("50 kg student cycles", 8 * 3.5 * 50 / 1000 * 20 * 5)],
    "pe2_t6": [("half-time of 30 seconds", 100 * (1 - .5 ** (90 / 30))), ("70 kg cyclist", 1.2 * 70 * 4)],
    "pe2_t7": [("wet bulb reads 25", .7 * 25 + .2 * 45 + .1 * 35), ("447 mmHg", airway(447))],
    "pe2_t8": [("50 kg runner has 16%", (1800 - 700) / (50 * .84)), ("at 70 is", 208 - .7 * 70), ("VO₂max is 40 at the age of 25", 40 * .9 ** 4)],
    "pe2_t9": [("112 newton metres", .9 * 140 - 112)],
    "pe2_t10": [("70 kg athlete is told", 1.6 * 70 * 4), ("weighs 70.0 kg before", (70 - 68.6) / 70 * 100), ("7 g of carbohydrate and 1.5 g", fat_left(2600, 60, 7, 1.5))],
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
            ok("%s option %s" % (q["id"], letter), fits == (letter == q["answer"]), "%r against %.4f" % (text, value))
    for q in numeric: ok("%s is solved in this script" % q["id"], q["id"] in seen, q["stem"][:70])

# ---------------------------------------------------------------- 2. printed arithmetic
SPAN = re.compile(r"[\d(][\d.,()×÷+−=%\s]*[\d)%]")
def value_of(seg):
    s = re.sub(r"(?<=\d),(?=\d{3})", "", seg.strip()).replace("×", "*").replace("÷", "/").replace("−", "-")
    percent = s.endswith("%"); s = s.rstrip("%").strip()
    if not re.fullmatch(r"[\d.()*/+\-\s]+", s) or re.search(r"\d\s+\d", s): return None
    try: return eval(s, {"__builtins__": {}}), percent, s
    except SyntaxError: return None
    except ZeroDivisionError: return None

def strings(node):
    if isinstance(node, str): yield node
    elif isinstance(node, list):
        for x in node: yield from strings(x)
    elif isinstance(node, dict):
        if isinstance(node.get("prompt"), str) and isinstance(node.get("answer"), str) and node["prompt"].rstrip().endswith("="):
            yield node["prompt"].rstrip() + " " + node["answer"]
        for x in node.values(): yield from strings(x)

equations = {t: 0 for t in TOPICS}
for t in TOPICS:
    for text in strings([LESSON[t], POOL[t]]):
        for m in SPAN.finditer(text):
            if "=" not in m.group(0): continue
            parts = [value_of(p.strip(" ,.")) for p in m.group(0).split("=")]
            for a, b in zip(parts, parts[1:]):
                if not a or not b: continue
                left, right = a[0], b[0]
                shown = b[2] if re.fullmatch(r"[\d.]+", b[2]) else None
                tol = .5001 * 10 ** -(places(shown) if shown else 1)
                good = abs(left - right) <= tol + 1e-9 or (b[1] and not a[1] and abs(100 * left - right) <= tol + 1e-9)
                equations[t] += 1
                ok("%s arithmetic '%s'" % (t, m.group(0).strip()), good, "%.4f against %.4f" % (left, right))

# ---------------------------------------------------------------- 3. charts and results in words
def chart(t, vid):
    found = []
    def walk(n):
        if isinstance(n, dict):
            if n.get("id") == vid and n.get("kind") == "chart": found.append(n)
            for x in n.values(): walk(x)
        elif isinstance(n, list):
            for x in n: walk(x)
    walk(LESSON[t]); ok("%s has chart %s" % (t, vid), len(found) == 1); return found[0]
def curve(t, vid, k, f):
    c = chart(t, vid); ys = c["series"][k]["y"]
    ok("%s chart %s series %d" % (t, vid, k), all(abs(y - f(x)) < .02 for x, y in zip(c["x"], ys)), ys)
air = lambda h: 760 * (1 - 2.25577e-5 * h) ** 5.25588      # international standard atmosphere, mmHg
lusk = lambda q: 4.686 + (5.047 - 4.686) * (q - .707) / (1 - .707)
curve("pe2_t5", "kcal", 0, lusk)
curve("pe2_t6", "pcr", 0, lambda s: 100 * (1 - .5 ** (s / 30)))
curve("pe2_t7", "alt", 0, lambda h: airway(air(h)))
curve("pe2_t8", "hrm", 0, lambda a: 220 - a)
curve("pe2_t8", "hrm", 1, lambda a: 208 - .7 * a)
for k, share in enumerate([(3, 5, 6, 8), (5, 7, 10, 12)]):
    ok("pe2_t10 chart cho series %d" % k, chart("pe2_t10", "cho")["series"][k]["y"] == [60 * g for g in share])
WHOLE = {t: "\n".join(strings([LESSON[t], POOL[t]])) for t in TOPICS}
SAID = [  # topic, value, how it is printed, words that must appear around it
    ("pe2_t1", 70 * 70 / 1000, "4.9", "4.9 L a minute"), ("pe2_t1", 195 * 110 / 1000, "21.45", "21.45 L a minute"),
    ("pe2_t1", 195 * 110 / 1000 * 150 / 60, "53.6", "53.6 mL per kg"), ("pe2_t1", karvonen(25, 65, .7), "156", "156"),
    ("pe2_t1", 75 * 68 / 60, "85", "85 mL"),
    ("pe2_t2", 2.4 - 1.6, "0.8", "0.8"), ("pe2_t2", 2.0 - 1.6, "0.4", "0.4"), ("pe2_t2", 2.1 - 1.6, "0.5", "0.5 micrometre"),
    ("pe2_t5", 10 * 3.5 * 60 / 1000 * 30 * 5, "315", "315 kcal"), ("pe2_t5", 315 / 4, "79", "80 g of carbohydrate"),
    ("pe2_t5", 315 / 9, "35", "35 g of fat"), ("pe2_t5", lusk(.74), "4.73", "4.73"), ("pe2_t5", lusk(.93), "4.96", "4.96"),
    ("pe2_t7", air(2000), "596", "596"), ("pe2_t7", air(3500), "493", "493"), ("pe2_t7", air(5000), "405", "405"),
    ("pe2_t7", airway(760), "149", "149"), ("pe2_t7", airway(air(2000)), "115", "115"), ("pe2_t7", airway(air(5000)), "75", "75"),
    ("pe2_t7", 100 * 93 / 149, "62", "62%"),
    ("pe2_t8", (45 * 44 + 600) - 2000, "580", "580 kcal more"), ("pe2_t8", .65 * 160, "104", "104"),
    ("pe2_t8", 45 * .9 ** 3, "32.8", "32.8"), ("pe2_t8", 45 * .95 ** 3, "38.6", "38.6"), ("pe2_t8", 100 * (1 - .9 ** 3), "27.1", "27.1%"),
    ("pe2_t10", 100 * 1920 / 2900, "66", "66% carbohydrate"), ("pe2_t10", 100 * 384 / 2900, "13", "13% protein"),
    ("pe2_t10", 100 * 596 / 2900, "21", "21% fat"),
]
for t, value, shown, words in SAID:
    ok("%s: %s" % (t, words), near(value, shown) and words in WHOLE[t], "%.4f" % value)
ok("both heart rate formulas agree at 40", 220 - 40 == 208 - .7 * 40)

print("printed equations checked:", ", ".join("%s %d" % kv for kv in equations.items()))
print("%d checks, %d failed" % (count, len(bad)))
sys.exit(1 if bad else 0)
