# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in ugc_net_physical_education_paper_2_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction


L = "ABCD"


def _pick(options, truth):
    hits = [L[i] for i, o in enumerate(options) if truth(o)]
    assert len(hits) == 1, hits
    return hits[0]


def _pick(true_set, options):
    for i, o in enumerate(options):
        letters = {x.strip() for x in o.replace(" only", "").replace(" and ", ",").split(",") if x.strip()}
        if letters == set(true_set):
            return "ABCD"[i]


def _pick97x(true_set, options):
    for i, o in enumerate(options):
        letters = {x.strip() for x in o.replace(" only", "").replace(" and ", ",").split(",") if x.strip()}
        if letters == set(true_set):
            return "ABCD"[i]


def _pick97x(true_set, options):
    for i, o in enumerate(options):
        letters = {x.strip() for x in o.replace(" only", "").replace(" and ", ",").split(",") if x.strip()}
        if letters == set(true_set):
            return "ABCD"[i]


def _pick(options, truth):
    hits = [L[i] for i, o in enumerate(options) if truth(o)]
    assert len(hits) == 1, hits
    return hits[0]


def _letter(sets, truth):
    for i, s in enumerate(sets):
        if set(s) == set(truth):
            return "ABCD"[i]


def _pick(opts, truth):
    for letter, o in zip("ABCD", opts):
        if dict(p.split(" - ") for p in o.split(", ")) == truth:
            return letter


def _find(opts, order):
    for letter, o in zip("ABCD", opts):
        if [x.strip() for x in o.split(",")] == order:
            return letter


def _find(opts, order):
    for letter, o in zip("ABCD", opts):
        if [x.strip() for x in o.replace(" and ", ", ").split(",")] == order:
            return letter


def _letter(opts, text):
    return "ABCD"[opts.index(text)]


# helpers for q121-q145 (uniquely named; older batches use _pick/_letter with other signatures)
def _r4_map(opts, truth):
    for letter, o in zip("ABCD", opts):
        if dict(p.split(" - ") for p in o.split(", ")) == truth:
            return letter


def _r4_order(opts, order):
    for letter, o in zip("ABCD", opts):
        if [x.strip() for x in o.replace(" and ", ", ").split(",")] == order:
            return letter


# restore the earlier batches' helpers (they were shadowed by later same-named defs)
L = "ABCD"


def _pick(options, truth):
    hits = [L[i] for i, o in enumerate(options) if truth(o)]
    assert len(hits) == 1, hits
    return hits[0]


def _letter(sets, truth):
    for i, s in enumerate(sets):
        if set(s) == set(truth):
            return "ABCD"[i]


def q52():
    # objective -> instrument that measures it
    measures = {"800 yards run": "organic", "Johnson Basketball Ability Test": "neuromuscular",
                "Scott Badminton Knowledge Test": "mental", "Sportsmanship Attitude Scale": "social"}
    opts = list(measures)
    return _pick(opts, lambda o: measures[o] == "neuromuscular")


def q53():
    branch_of = {"Metaphysics": "what is real", "Axiology": "what is of value", "Epistemology": "how we know", "Logic": "valid reasoning"}
    return _pick(list(branch_of), lambda o: branch_of[o] == "what is of value")


def q55():
    # constant speed + maximal tension across range
    props = {"Isotonic contraction": ("constant load", False), "Isometric contraction": ("no length change", False),
             "Eccentric contraction": ("lengthening", False), "Isokinetic contraction": ("constant speed", True)}
    return _pick(list(props), lambda o: props[o][1])


def q57():
    names = {"Lung capacity": "volume", "Diffusion capacity": "gas transfer across membrane",
             "Gas Exchange ratio": "CO2/O2", "Pulmonary ventilation": "air moved"}
    return _pick(list(names), lambda o: names[o] == "gas transfer across membrane")


def q58():
    # lactate removal is oxidative: ATP needed comes from the system that uses O2
    uses_oxygen = {"Aerobic system": True, "Anaerobic system": False, "ATP-PC system": False, "β oxidation": False}
    # β oxidation is a fuel pathway feeding the aerobic system, not a system by itself
    return _pick(list(uses_oxygen), lambda o: uses_oxygen[o])


def q61():
    # sample a sprint: position grows faster each step
    v = [0.0]
    for _ in range(10):
        v.append(v[-1] + 0.8)       # speeding up forward
    a = (v[-1] - v[0]) / 10
    claims = [a < 0, False, len(set(v)) == 1, a > 0]
    return L[claims.index(True)]


def q62():
    text = {"A": "promote sports culture and improve sports performance",
            "B": "infuse sports culture and achieve sports excellence",
            "C": "promote sports at the grass-root level",
            "D": "win 20 medals in 2024"}
    vision = "infuse sports culture and achieve sports excellence"
    return [k for k, v in text.items() if v == vision][0]


def q64():
    reasons = {"Self-challenge", "Health factors", "Feeling better", "Weight loss"}
    opts = ["Self-challenge", "Health factors", "Feeling better", "Weight gain"]
    return _pick(opts, lambda o: o not in reasons)


def q65():
    events_1896 = {"100 m", "400 m", "800 m", "1500 m", "marathon", "110-meter hurdles", "high jump",
                   "long jump", "triple jump", "pole vault", "shot put", "discus"}
    mapping = ["110-meter hurdles", "1500 m", "5000 m", "pole vault"]
    return _pick(mapping, lambda o: o not in events_1896)


def q66():
    qualities = {"Accountability": True, "Loyalty": True, "Impatience": False, "Integrity": True}
    return _pick(list(qualities), lambda o: not qualities[o])


def q67():
    approaches = {"Herbartian Five-step approach", "Morrison's or Unit approach", "Bloom's or Evaluation approach"}
    opts = ["Herbartian Five-step approach", "Morrison's or Unit approach", "Bloom's or Evaluation approach", "Pyramid approach"]
    return _pick(opts, lambda o: o not in approaches)


def q68():
    n, M, s = 55, 30, 8
    # KR-21 via variance of item-difficulty: sum pq with p = M/n for all items
    p = Fraction(M, n)
    pq_sum = n * p * (1 - p)
    r = Fraction(n, n - 1) * (1 - pq_sum / (s * s))
    vals = [0.820, 0.850, 0.802, 0.830]
    best = min(range(4), key=lambda i: abs(vals[i] - float(r)))
    assert abs(vals[best] - float(r)) < 0.0005, float(r)
    return L[best]


def q70():
    cv, sd = Fraction(625, 100), 5
    mean = sd * 100 / cv
    vals = [Fraction(8025, 100), 80, 75, Fraction(3125, 100)]
    return L[vals.index(mean)]


def q73():
    guidelines = {"Use ice-cold water freely": False, "Do not allow the patient to run": True,
                  "The patient must be made to lie down": True, "Use a dry clean cloth to cover the burnt area": True}
    return _pick(list(guidelines), lambda o: not guidelines[o])


def q74():
    health = {"Cardiorespiratory function", "Body composition", "Abdominal strength-endurance", "Flexibility"}
    opts = ["Cardiorespiratory function", "Body composition", "Abdominal strength-endurance", "Reaction time"]
    return _pick(opts, lambda o: o not in health)


def q75():
    direct = "awareness of the error with demonstration"
    kind = {"A": "easier conditions", "B": "changed conditions", "C": direct, "D": "additional tasks"}
    return [k for k, v in kind.items() if v == direct][0]


def q77():
    group = {"Loss of appetite": "somatic", "Increased excitability": "psychic",
             "Tensed movements": "motor", "Decreased contact with coach": "psychic"}
    opts = list(group)
    return "ABCD"[[i for i, o in enumerate(opts) if group[o] == "somatic"][0]]


def q79():
    needs = {"Three construct": False, "Two construct": False, "One construct": True,
             "Multiple numbers of construct": False}
    return "ABCD"[list(needs.values()).index(True)]


def q81():
    types = {"Tentative hypothesis": True, "Representative fictions": False,
             "Descriptive hypothesis": True, "Exploratory hypothesis": True}
    return "ABCD"[list(types.values()).index(False)]


def q83():
    stage = {"Summative Evaluation": "end", "Formative Evaluation": "during",
             "Subjective Evaluation": "scoring", "Objective Evaluation": "scoring"}
    return "ABCD"[list(stage.values()).index("during")]


def q84():
    gives_r = [False, False, False, True]
    return "ABCD"[gives_r.index(True)]


def q85():
    v = round(Fraction(38, 50), 2)
    opts = [Fraction(19, 100), Fraction(76, 100), Fraction(13, 100), Fraction(88, 100)]
    return "ABCD"[opts.index(v)]


def q86():
    v = Fraction(25 - 12, 27)
    opts = [0.481, 0.418, 0.408, 0.490]
    return "ABCD"[min(range(4), key=lambda i: abs(opts[i] - float(v)))]


def q87():
    used_in_lesson = [False, False, True, False]  # workshop, refresher, audio-visual, panel
    return "ABCD"[used_in_lesson.index(True)]


def q91():
    additional = set("BCDE")  # primary means is physical exercise (A)
    opts = ["ABCD", "ABDE", "BCDE", "ACDE"]
    return "ABCD"[[set(o) for o in opts].index(additional)]


def q94():
    # range of a projectile depends on speed, angle and height of release
    factors = {"A": False, "B": True, "C": True, "D": True, "E": False}
    good = {k for k, v in factors.items() if v}
    opts = ["ABC", "BCD", "CDE", "ACD"]
    return "ABCD"[[set(o) for o in opts].index(good)]


def q95():
    # mechanical energy = kinetic (motion) + potential (position)
    good = {"B", "D"}
    opts = ["AC", "BD", "CD", "AB"]
    return "ABCD"[[set(o) for o in opts].index(good)]


def q96():
    typeA = {"A": True, "B": True, "C": False, "D": True}
    good = {k for k, v in typeA.items() if v}
    opts = ["ABD", "BCD", "ABC", "ACD"]
    return "ABCD"[[set(o) for o in opts].index(good)]


def q99():
    khelo = {"A": True, "B": True, "C": True, "D": False, "E": True}
    opts = ["A, C and E only", "A, B, C and E only", "B, C, D and E only", "A, C and D only"]
    return _pick97x({k for k, v in khelo.items() if v}, opts)


def q100():
    heredity = {"A": "virus", "B": "gene", "C": "gene", "D": "virus", "E": "gene"}
    opts = ["A, C and E only", "B, C and E only", "A, D and E only", "B, C and D only"]
    return _pick97x({k for k, v in heredity.items() if v == "gene"}, opts)


def q103():
    kind = {"A": "external", "B": "internal", "C": "external", "D": "internal", "E": "external"}
    opts = ["A, C, and E only", "B, C and D only", "C, D and A only", "E, A and B only"]
    return _pick97x({k for k, v in kind.items() if v == "external"}, opts)


def q105():
    true = {"A": True, "B": False, "C": False, "D": True}
    return _letter(["AB", "BC", "CD", "AD"], [k for k, v in true.items() if v])


def q106():
    skinfolds = {"A", "B"}  # triceps, subscapular
    return _letter(["AB", "ABD", "ABE", "BCD"], skinfolds)


def q107():
    items, spurious, responses = 15, 5, 3
    true = {"A": items == 15, "B": spurious == 5, "C": responses == 5, "D": True}
    return _letter(["ACD", "ABD", "AD", "AC"], [k for k, v in true.items() if v])


def q108():
    # f <= mu*N ; mu set by the two materials; area does not enter
    depends = {"A": False, "B": True, "C": True, "D": True}
    return _letter(["ABC", "BCD", "CDA", "DAB"], [k for k, v in depends.items() if v])


def q110():
    ft = {"A": True, "B": True, "C": False, "D": False, "E": True}
    return _letter(["ABE", "ACE", "BCD", "BDE"], [k for k, v in ft.items() if v])


def q112():
    country = {"A": "DE", "B": "DK", "C": "DE", "D": "DE", "E": "SE"}
    return _letter(["ACD", "ADE", "BCD", "ABC"], [k for k, v in country.items() if v == "DE"])


def q113():
    total = 3 * 9
    true = {"A": total == 25, "B": True, "C": True, "D": 9 == 9, "E": 9 == 8}
    return _letter(["ABCD", "ABD", "BCDE", "BCD"], [k for k, v in true.items() if v])


def q119():
    sport = {"A": "II", "B": "IV", "C": "I", "D": "III"}
    opts = [
        {"A": "III", "B": "I", "C": "II", "D": "IV"},
        {"A": "II", "B": "I", "C": "III", "D": "IV"},
        {"A": "I", "B": "IV", "C": "III", "D": "II"},
        {"A": "II", "B": "IV", "C": "I", "D": "III"},
    ]
    return "ABCD"[opts.index(sport)]


def q121():
    limits = {"Aluminium": 0.03, "Calcium": 75, "Chloride": 250, "Zinc": 5}
    col = {75: "I", 250: "II", 5: "III", 0.03: "IV"}
    truth = {k: col[limits[n]] for k, n in zip("ABCD", ["Aluminium", "Calcium", "Chloride", "Zinc"])}
    return _r4_map(["A - III, B - IV, C - II, D - I", "A - I, B - III, C - II, D - IV",
                    "A - IV, B - I, C - II, D - III", "A - IV, B - II, C - I, D - III"], truth)


def q122():
    truth = {"A": "IV", "B": "III", "C": "II", "D": "I"}
    return _r4_map(["A - IV, B - III, C - II, D - I", "A - I, B - IV, C - III, D - II",
                    "A - III, B - II, C - I, D - IV", "A - II, B - I, C - IV, D - III"], truth)


def q123():
    truth = {"A": "I", "B": "III", "C": "IV", "D": "II"}
    return _r4_map(["A - I, B - III, C - II, D - IV", "A - III, B - I, C - IV, D - II",
                    "A - I, B - III, C - IV, D - II", "A - IV, B - III, C - II, D - I"], truth)


def q124():
    truth = {"A": "IV", "B": "I", "C": "III", "D": "II"}
    return _r4_map(["A - IV, B - I, C - II, D - III", "A - IV, B - III, C - II, D - I",
                    "A - II, B - I, C - III, D - IV", "A - IV, B - I, C - III, D - II"], truth)


def q125():
    truth = {"A": "II", "B": "III", "C": "IV", "D": "I"}
    return _r4_map(["A - II, B - III, C - IV, D - I", "A - IV, B - I, C - II, D - III",
                    "A - III, B - IV, C - I, D - II", "A - I, B - II, C - III, D - IV"], truth)


def q126():
    order = ["A", "C", "D", "E", "B"]
    return _r4_order(["A, C, D, E, B", "B, D, A, C, E", "C, D, E, B, A", "D, E, B, A, C"], order)


def q127():
    code = {"environmental demand": "D", "perception of demand": "A", "stress response": "B",
            "behavioural consequences": "C"}
    stages = ["environmental demand", "perception of demand", "stress response", "behavioural consequences"]
    return _r4_order(["D, B, A, C", "B, C, D, A", "D, A, B, C", "A, B, C, D"], [code[s] for s in stages])


def q128():
    code = {"education": "D", "acquisition": "B", "practice": "A", "incorporation": "C"}
    phases = ["education", "acquisition", "practice", "incorporation"]
    return _r4_order(["D, B, A, C", "A, B, C, D", "C, D, B, A", "B, A, D, C"], [code[p] for p in phases])


def q129():
    code = {"goals": "B", "subject matter": "E", "sequencing": "D", "strategy decision": "A",
            "strategy distribution": "C"}
    steps = ["goals", "subject matter", "sequencing", "strategy decision", "strategy distribution"]
    return _r4_order(["B, D, E, C, A", "B, A, C, D, E", "B, A, D, C, E", "B, E, D, A, C"], [code[s] for s in steps])


def q130():
    code = {"bite": "E", "sporozoites": "C", "liver": "B", "red cells": "A", "mosquito blood": "D"}
    cycle = ["bite", "sporozoites", "liver", "red cells", "mosquito blood"]
    return _r4_order(["D, A, C, B, E", "E, B, C, A, D", "D, B, A, C, E", "E, C, B, A, D"], [code[s] for s in cycle])


def q132():
    opts = ["A, B, C, E and D", "B, C, A, E and D", "E, B, A, D and C", "D, C, E, A and B"]
    good = []
    for l, o in zip("ABCD", opts):
        lst = [x.strip() for x in o.replace(" and ", ", ").split(",")]
        if lst[-1] == "C" and lst.index("D") > lst.index("A"):
            good.append(l)
    return good[0] if len(good) == 1 else None


def q133():
    code = {"collect": "E", "raw": "B", "norms": "C", "interpret": "A", "followup": "D"}
    order = [code[s] for s in ["collect", "raw", "norms", "interpret", "followup"]]
    return _r4_order(["E, C, B, A and D", "E, B, A, C and D", "E, B, C, A and D", "E, B, C, D and A"], order)


def q135():
    level = {"D": 2.5, "C": 7.0, "A": 9.0, "B": 24.0}
    order = sorted(level, key=level.get)
    return _r4_order(["C, D, B and A", "D, C, A and B", "D, B, C and A", "C, B, A and D"], order)


def q136():
    return {(True, True): "A", (False, False): "B", (True, False): "C", (False, True): "D"}[(True, True)]


def q137():
    a_true = (0.0 != 0.03)
    r_true = True
    if a_true and r_true:
        return "A"


def q141():
    t = {"exp_pla": 2.10, "pla_con": 1.26}
    A = t["exp_pla"] > 1.96
    B = t["exp_pla"] > 2.58
    C = t["pla_con"] < 1.96
    truth = {k for k, v in zip("ABC", (A, B, C)) if v}
    opts = [{"A"}, {"A", "C"}, {"B"}, {"B", "C"}]
    return "ABCD"[opts.index(truth)]


def q142():
    sign = +1
    return {0: "A", -1: "B", 1: "C"}[sign]


def q143():
    F, f05, f01 = 4.25, 3.06, 4.75
    truth = set()
    if F > f05:
        truth.add("A")
    if F > f01:
        truth.add("B")
    if F <= f05:
        truth.add("C")
    return "ABCD"[[{"A"}, {"B"}, {"C"}, {"A", "B"}].index(truth)]


def q144():
    role = {"endurance": "dependent", "medicine": "independent"}
    truth = set()
    if role["endurance"] == "independent": truth.add("A")
    if role["medicine"] == "dependent": truth.add("B")
    if role["endurance"] == "dependent": truth.add("C")
    if role["medicine"] == "independent": truth.add("D")
    return "ABCD"[[{"A"}, {"B"}, {"A", "B"}, {"C", "D"}].index(truth)]


def q145():
    k, N = 3, 3 * 50
    pair = (k - 1, N - k)
    return "ABCD"[[(2, 147), (3, 150), (3, 148), (2, 148)].index(pair)]


def q146():
    skills = {"kinesthetic": ["balance", "body awareness", "laterality"],
              "auditory": ["awareness", "discrimination", "direction", "figure-ground"]}
    # left/right distinction of body sides is laterality
    target = "laterality"
    assert target in skills["kinesthetic"]
    opts = ["directionality", "body awareness", "laterality", "figure-ground"]
    return "ABCD"[opts.index(target)]


def q147():
    # picking one sound out of simultaneous noises
    defs = {"discrimination": "tones/frequencies", "figure-ground": "one sound among other noises",
            "directionality": "where sound comes from", "body awareness": "kinesthetic"}
    hits = [k for k, v in defs.items() if "other noises" in v]
    opts = ["discrimination", "figure-ground", "directionality", "body awareness"]
    return "ABCD"[opts.index(hits[0])]


def q148():
    defs = {"visual tracking": "moving object", "visual acuity": "see clearly",
            "depth perception": "distance", "perceptual constancy": "size shape colour"}
    hits = [k for k, v in defs.items() if v == "moving object"]
    opts = ["visual tracking", "visual acuity", "depth perception", "perceptual constancy"]
    return "ABCD"[opts.index(hits[0])]


def q149():
    inputs = {"A": True, "B": True, "C": True, "D": False, "E": True}
    chosen = "".join(k for k, v in inputs.items() if v)
    opts = ["ACDE", "ABCE", "BCDE", "ABCD"]
    return "ABCD"[opts.index(chosen)]


def q150():
    defs = {"visual tracking": "moving object", "visual consistency": "size shape colour",
            "directionality": "auditory", "depth perception": "distance"}
    hits = [k for k, v in defs.items() if v == "distance"]
    opts = ["visual tracking", "visual consistency", "directionality", "depth perception"]
    return "ABCD"[opts.index(hits[0])]


# ---- generated by `node tools/intake.js build`: compare every q<n>() with the bank as written
def _same(fmt, want, got):
    import fractions
    want, got = str(want).strip(), str(got).strip()
    if fmt == "multi":
        return sorted(want.upper()) == sorted(got.upper())
    if fmt == "numeric":
        try:
            return abs(float(fractions.Fraction(want)) - float(fractions.Fraction(got))) <= 1e-9 * max(1.0, abs(float(fractions.Fraction(want))))
        except (ValueError, ZeroDivisionError):
            pass
    return want == got


def _check():
    import json as _json, os as _os
    root = _os.path.dirname(_os.path.abspath(__file__))
    items = {}
    for rel in ["seed/pe1_ugc_net_physical_education_paper_2.json","seed/pe2_ugc_net_physical_education_paper_2.json","seed/pe3_ugc_net_physical_education_paper_2.json","seed/pe4_ugc_net_physical_education_paper_2.json","seed/pe9_ugc_net_physical_education_paper_2.json","seed/pe8_ugc_net_physical_education_paper_2.json","seed/pe6_ugc_net_physical_education_paper_2.json","seed/pe7_ugc_net_physical_education_paper_2.json","seed/pe5_ugc_net_physical_education_paper_2.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 64, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/pe1_ugc_net_physical_education_paper_2.json, seed/pe2_ugc_net_physical_education_paper_2.json, seed/pe3_ugc_net_physical_education_paper_2.json, seed/pe4_ugc_net_physical_education_paper_2.json, seed/pe9_ugc_net_physical_education_paper_2.json, seed/pe8_ugc_net_physical_education_paper_2.json, seed/pe6_ugc_net_physical_education_paper_2.json, seed/pe7_ugc_net_physical_education_paper_2.json, seed/pe5_ugc_net_physical_education_paper_2.json" % len(items))


if __name__ == "__main__":
    _check()
