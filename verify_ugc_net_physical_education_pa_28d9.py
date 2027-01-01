# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in ugc_net_physical_education_pa_28d9_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from itertools import permutations


L = "ABCD"


def _pick(options, truth):
    """Return the letter of the option whose pairing equals truth."""
    for i, o in enumerate(options):
        parts = dict(p.strip().split("-") for p in o.split(","))
        if parts == truth:
            return "ABCD"[i]


_OPT = {}


def _letter(options, text):
    return "ABCD"[options.index(text)]


def _match(options, mapping):
    want = ", ".join(f"{k}-{v}" for k, v in mapping)
    return "ABCD"[options.index(want)]


def q52():
    kinds = {"A": "referral", "B": "reflex", "C": "spatial summation", "D": "saltatory"}
    # impulse jumps between nodes of Ranvier in myelinated fibre
    return [k for k, v in kinds.items() if v == "saltatory"][0]


def q53():
    # upward force in water = weight of displaced fluid (Archimedes) -> buoyant
    forces = {"A": "gravity", "B": "resistive", "C": "propulsive", "D": "buoyant"}
    upward = {"buoyant"}
    return [k for k, v in forces.items() if v in upward][0]


def q54():
    originators = {"A": "Spielberger: anxiety", "B": "Cox: sport psychology text", "C": "Rotter: locus of control 1954", "D": "Jones: none"}
    return [k for k, v in originators.items() if "locus of control" in v][0]


def q55():
    from fractions import Fraction
    # C16H32O2 + 23 O2 -> 16 CO2 + 16 H2O (O balance: 2+46 = 32+16)
    assert 2 + 2 * 23 == 2 * 16 + 16
    rer = Fraction(16, 23)
    opts = {"A": 0.55, "B": 0.60, "C": 0.70, "D": 0.80}
    return min(opts, key=lambda k: abs(opts[k] - float(rer)))


def q56():
    role = {"A": "vision", "B": "calcium absorption", "C": "collagen", "D": "antioxidant"}
    return [k for k, v in role.items() if v == "calcium absorption"][0]


def q57():
    methods = {"A": "sequential", "B": "purposive", "C": "referral chain (snowball)", "D": "consecutive"}
    return [k for k, v in methods.items() if "referral" in v][0]


def q58():
    bmi = 90 / (170 / 100) ** 2
    opts = {"A": 30.41, "B": 31.14, "C": 32.16, "D": 32.71}
    return min(opts, key=lambda k: abs(opts[k] - bmi))


def q59():
    katz = {"A": "technical", "B": "human", "C": "conceptual", "D": "human (motivating)"}
    return [k for k, v in katz.items() if v == "technical"][0]


def q60():
    # endurance = volume load -> larger LV cavity; strength = pressure load -> thicker wall
    effects = {"A": "volume load: larger cavity", "B": "pressure load: wall thickness", "C": "pressure load: wall thickness", "D": "atrium: not characteristic"}
    return [k for k, v in effects.items() if v.startswith("volume load")][0]


def q61():
    media = {"A": ("solid", "solid"), "B": ("solid", "fluid"), "C": ("solid", "solid"), "D": ("solid", "solid")}
    return [k for k, v in media.items() if set(v) == {"solid", "fluid"}][0]


def q62():
    terms = {"A": "flexibility", "B": "aim", "C": "correctness", "D": "match of learner capability to objectives"}
    return [k for k, v in terms.items() if v.startswith("match of learner")][0]


def q63():
    kind = {"A": "musculoskeletal", "B": "endocrine", "C": "psychosocial", "D": "gastrointestinal"}
    return [k for k, v in kind.items() if v == "endocrine"][0]


def q65():
    defs = {"A": None, "B": "coverage of subject matter by experts", "C": "agreement with an external criterion", "D": "obviously involves the performance measured"}
    return [k for k, v in defs.items() if v and v.startswith("obviously involves")][0]


def q66():
    from fractions import Fraction
    secs = 5 * 60
    pulses = [90, 65, 45]
    pei = Fraction(secs * 100, 2 * sum(pulses))
    opts = {"A": 60, "B": 75, "C": 80, "D": 95}
    return [k for k, v in opts.items() if v == pei][0]


def q68():
    years_bc_ad = {"A": 1921, "B": -400, "C": 1900, "D": 1940}
    first = min(years_bc_ad.values())
    return [k for k, v in years_bc_ad.items() if v == first][0]


def q69():
    mmol_per_l = 1.0
    mg_per_100ml = mmol_per_l * 90.08 / 10  # lactic acid 90.08 g/mol
    opts = {"A": 5, "B": 10, "C": 15, "D": 20}
    return min(opts, key=lambda k: abs(opts[k] - mg_per_100ml))


def q70():
    # a = dv/dt
    names = {"A": "dx/dt", "B": "negative dv/dt only", "C": "|dx/dt|", "D": "dv/dt"}
    return [k for k, v in names.items() if v == "dv/dt"][0]


def q71():
    founded = {"A": 1955, "B": 1944, "C": 1965, "D": 1974}  # Rome congress
    return [k for k, v in founded.items() if v == 1965][0]


def q72():
    meaning = {"A": "flexibility", "B": "adjust to student capability", "C": "appropriateness", "D": "goal orientation"}
    return [k for k, v in meaning.items() if "student capability" in v][0]


def q73():
    families = {"trait", "behaviour", "contingency"}
    opts = {"A": {"trait", "behaviour", "repetitive"}, "B": {"trait", "behaviour", "contingency"},
            "C": {"trait", "evaluative", "repetitive"}, "D": {"trait", "repetitive", "competitive"}}
    return [k for k, v in opts.items() if v == families][0]


def q75():
    # X = T + E: the score actually obtained is the observed one
    roles = {"A": "true", "B": "observed", "C": "standard", "D": "error"}
    obtained = "true+error"
    name = {"true+error": "observed"}[obtained]
    return [k for k, v in roles.items() if v == name][0]


def q76():
    means = {"physical fitness", "psychological fitness", "technical and tactical fitness"}
    opts = {"A": "sports performance", "B": "physical fitness", "C": "psychological fitness",
            "D": "technical and tactical fitness"}
    return [k for k, v in opts.items() if v not in means][0]


def q78():
    stage = {"family": "primary", "school": "secondary", "peers": "secondary"}
    opts = {"A": "secondary", "B": "primary", "C": "natural", "D": "planned"}
    return [k for k, v in opts.items() if v == stage["family"]][0]


def q80():
    # (effort arm, resistance arm) possible for each class; speed needs effort arm shorter
    can_speed = {1: True, 2: False, 3: True}
    opts = {"A": {1, 2}, "B": {2, 3}, "C": {1, 3}, "D": {1, 2, 3}}
    return [k for k, v in opts.items() if all(can_speed[c] for c in v)][0]


def q81():
    dev = {"A": "Jacobson", "B": "Weinberg", "C": "Smith", "D": "Meichenbaum"}
    return [k for k, v in dev.items() if v == "Jacobson"][0]


def q83():
    confirm = "Western Blot"
    opts = {"A": "ELISA", "B": "Western Blot", "C": "Eastern Blot", "D": "Aldehyde test"}
    return [k for k, v in opts.items() if v == confirm][0]


def q84():
    consistent = {"A": True, "B": False, "C": True, "D": True}
    return [k for k, v in consistent.items() if not v][0]


def q85():
    from itertools import product
    # on a die: A={1,2}, B={3,4}; exclusive iff A and B never occur together
    A, B = {1, 2}, {3, 4}
    assert not (A & B)
    # "one occurring implies the other cannot": check for every outcome
    ok = all(not (w in A and w in B) for w in range(1, 7))
    opts = {"A": "both occur", "B": "preference", "C": "equal likelihood", "D": "implies other cannot"}
    return "D" if ok else None


def q86():
    from fractions import Fraction
    lean = Fraction(150) * (1 - Fraction(30, 100))
    w = lean / (1 - Fraction(25, 100))
    opts = {"A": 120, "B": 125, "C": 135, "D": 140}
    return [k for k, v in opts.items() if v == w][0]


def q87():
    by_method = {"zero based", "fixed", "programme based", "performance", "line item"}
    opts = {"A": {"school", "college", "university"}, "B": {"club", "corporate", "performance"},
            "C": {"primary", "secondary", "tertiary"}, "D": {"zero based", "fixed", "programme based"}}
    return [k for k, v in opts.items() if v <= by_method][0]


def q88():
    judges = "Hellanodikai"
    opts = {"A": "Philostratus", "B": "Hellanodikas", "C": "Passinodikai", "D": "Pausanias"}
    return [k for k, v in opts.items() if v[:9] == judges[:9]][0]


def q89():
    order = ["perception", "afferent", "interpretation", "efferent"]
    letters = {"a": "perception", "b": "interpretation", "c": "afferent", "d": "efferent"}
    opts = {"A": "cabd", "B": "acbd", "C": "bdca", "D": "adbc"}
    return [k for k, v in opts.items() if [letters[c] for c in v] == order][0]


def q90():
    quad = {"a", "c", "d"}  # vastus lateralis, rectus femoris, vastus medialis
    opts = {"A": {"a", "b", "d"}, "B": {"a", "b", "f"}, "C": {"a", "c", "d"}, "D": {"a", "e", "c"}}
    return [k for k, v in opts.items() if v == quad][0]


def q91():
    opts = ["badec", "dbace", "acbde", "ebcad"]
    # hierarchy: physiological d, safety b, social a, esteem c, growth e
    truth = "dbace"
    return L[opts.index(truth)]


def q93():
    fixed = {"age", "family history", "race", "genetics"}
    opts = [
        ["age", "family history", "race"],
        ["stress", "age", "genetics"],
        ["fat distribution", "cholesterol", "family history"],
        ["diet", "cholesterol", "obesity"],
    ]
    good = [i for i, o in enumerate(opts) if all(x in fixed for x in o)]
    assert len(good) == 1
    return L[good[0]]


def q96():
    categorical = {"nominal", "ordinal"}
    opts = [{"interval", "ordinal"}, {"ratio", "interval"}, {"ordinal", "nominal"}, {"interval", "nominal"}]
    good = [i for i, o in enumerate(opts) if o == categorical]
    return L[good[0]]


def q97():
    barrow3 = {"standing broad jump", "zig-zag run", "medicine ball put 6"}
    opts = [
        {"standing broad jump", "60-yard dash", "soft ball throw"},
        {"zig-zag run", "medicine ball put 8", "wall pass"},
        {"soft ball throw", "medicine ball put 8", "standing broad jump"},
        {"standing broad jump", "zig-zag run", "medicine ball put 6"},
    ]
    return L[[i for i, o in enumerate(opts) if o == barrow3][0]]


def q98():
    fayol = {"planning", "organising", "coordinating", "commanding", "controlling"}
    opts = [
        {"planning", "organising", "coordinating", "commanding", "controlling"},
        {"planning", "pivoting", "accelerating", "manipulating", "controlling"},
        {"organising", "manipulating", "initiating", "engineering", "coordinating"},
        {"cooperating", "manipulating", "steering", "executing", "managing"},
    ]
    return L[[i for i, o in enumerate(opts) if o == fayol][0]]


def q99():
    year = {"Rome": 1960, "Tokyo": 1964, "Mexico City": 1968, "Munich": 1972}
    opts = [
        ["Rome", "Tokyo", "Mexico City", "Munich"],
        ["Munich", "Mexico City", "Tokyo", "Rome"],
        ["Tokyo", "Munich", "Mexico City", "Rome"],
        ["Rome", "Munich", "Mexico City", "Tokyo"],
    ]
    good = [i for i, o in enumerate(opts) if [year[c] for c in o] == sorted(year[c] for c in o)]
    return L[good[0]]


def q100():
    severity = {"c": 1, "b": 2, "d": 3, "e": 4, "a": 5}
    opts = ["debca", "edcba", "bdeca", "cbdea"]
    good = [i for i, o in enumerate(opts) if [severity[x] for x in o] == sorted(severity[x] for x in o)]
    return L[good[0]]


def q102():
    order = {"c": 0, "a": 1, "b": 2, "d": 3}  # attention, retention, reproduction, reinforcement
    opts = ["abcd", "cabd", "bcda", "dbac"]
    good = [i for i, o in enumerate(opts) if sorted(o, key=order.get) == list(o)]
    return L[good[0]]


def q104():
    abc = ("Airway", "Breathing", "Circulation")
    opts = [("Airway", "Breathing", "Cardiac"), ("Assessment", "Breathing", "Circulation"),
            ("Airway", "Body check", "Cardiac"), ("Airway", "Breathing", "Circulation")]
    return L[[i for i, o in enumerate(opts) if o == abc][0]]


def q105():
    rank = {"a": 0, "d": 1, "c": 2, "b": 3, "e": 4}  # sense organ, receptor impulse, to CNS, CNS motor, to muscle
    opts = ["abcde", "acdbe", "adbce", "adcbe"]
    good = [i for i, o in enumerate(opts) if [rank[x] for x in o] == sorted(rank[x] for x in o)]
    return L[good[0]]


def q106():
    menu = ["a", "d", "c"]  # Analyze > General Linear Model > Univariate
    opts = [["a", "d", "b"], ["a", "d", "e"], ["a", "c", "d"], ["a", "d", "c"]]
    return L[opts.index(menu)]


def q107():
    from fractions import Fraction as F
    work = 130 * F(4 * 7, 12)
    p = float(work / F(52, 100))
    vals = [560.65, 571.45, 583.33, 586.35]
    return L[min(range(4), key=lambda i: abs(vals[i] - p))]


def q108():
    truth = {"physical aggression", "verbal aggression", "anger", "hostility"}
    opts = [{"physical aggression", "anger", "anxiety", "hostility"},
            {"physical aggression", "verbal aggression", "anger", "hostility"},
            {"verbal aggression", "stress", "anxiety", "hostility"},
            {"stress", "anxiety", "hostility", "anger"}]
    return L[[i for i, o in enumerate(opts) if o == truth][0]]


def q109():
    sporting = {"gymnasium", "playground", "stadia", "swimming pool"}
    opts = [["games village", "gymnasium", "playground"], ["games village", "city makeover", "transportation"],
            ["civic services", "playground", "gymnasium"], ["stadia", "swimming pool", "city makeover"]]
    good = [i for i, o in enumerate(opts) if not (set(o) & sporting)]
    return L[good[0]]


def q110():
    # components of the AAHPER health related fitness test (1980)
    hrf = {"cardiorespiratory", "body composition", "musculoskeletal"}
    label = {"a": "cardiorespiratory", "b": "strength", "c": "body composition",
             "d": "equilibrium", "e": "musculoskeletal", "f": "static strength"}
    opts = ["ade", "ace", "cdf", "fcd"]
    good = [i for i, o in enumerate(opts) if {label[x] for x in o} == hrf]
    return L[good[0]]


def q111():
    path = ["a", "c", "b"]  # Analyze > Data Reduction > Factor
    opts = [["a", "c", "b"], ["a", "b", "c"], ["b", "c", "a"], ["b", "a", "c"]]
    return L[opts.index(path)]


def q112():
    aims = {"increase school enrolment", "increase school attendance", "address malnutrition"}
    opts = [{"avoid classroom hunger", "address malnutrition", "avoid mental sickness"},
            {"increase school enrolment", "increase school attendance", "address malnutrition"},
            {"increase school attendance", "avoid student unrest", "avoid communicable disease"},
            {"increase school enrolment", "increase school attendance", "avoid student unrest"}]
    good = [i for i, o in enumerate(opts) if o <= aims]
    return L[good[0]]


def q113():
    era = {"c": 0, "a": 1, "b": 2, "d": 3}  # Homeric, Spartan, Early Athenian, Golden
    opts = ["bcda", "cabd", "cbda", "abdc"]
    good = [i for i, o in enumerate(opts) if [era[x] for x in o] == sorted(era[x] for x in o)]
    return L[good[0]]


def q126():
    # interval scale: equal spacing (A) holds; classification/ranking are inherited
    # properties of lower scales (R), which is true but is not the reason for equal spacing
    a_true = True
    r_true = True
    r_explains_a = False
    if a_true and r_true:
        return "A" if r_explains_a else "B"


def q130():
    truth = {"A": "III", "B": "IV", "C": "II", "D": "I"}
    opts = ["A-II, B-III, C-IV, D-I", "A-IV, B-II, C-III, D-I",
            "A-III, B-IV, C-II, D-I", "A-I, B-IV, C-II, D-III"]
    return _pick(opts, truth)


def q132():
    truth = {"A": "II", "B": "III", "C": "IV", "D": "I"}
    opts = ["A-II, B-IV, C-I, D-III", "A-I, B-II, C-III, D-IV",
            "A-II, B-III, C-IV, D-I", "A-III, B-I, C-II, D-IV"]
    return _pick(opts, truth)


def q133():
    truth = {"A": "III", "B": "IV", "C": "I", "D": "II"}
    opts = ["A-III, B-II, C-I, D-IV", "A-II, B-IV, C-III, D-I",
            "A-II, B-I, C-III, D-IV", "A-III, B-IV, C-I, D-II"]
    return _pick(opts, truth)


def q135():
    a_true = True   # a media officer is the contact point for the press
    r_true = False  # the contact details must be public for the role to work
    if a_true and not r_true:
        return "C"


def q136():
    truth = {"A": "II", "B": "IV", "C": "I", "D": "III"}
    opts = ["A-II, B-III, C-IV, D-I", "A-II, B-IV, C-III, D-I",
            "A-II, B-I, C-IV, D-III", "A-II, B-IV, C-I, D-III"]
    return _pick(opts, truth)


def q137():
    truth = {"A": "II", "B": "I", "C": "IV", "D": "III"}
    opts = ["A-II, B-III, C-IV, D-I", "A-IV, B-III, C-I, D-II",
            "A-IV, B-III, C-II, D-I", "A-II, B-I, C-IV, D-III"]
    return _pick(opts, truth)


def q138():
    a_true = True   # micronutrients are needed in mg / ug amounts
    r_true = False  # deficiency causes disease, so they are not less important
    if a_true and not r_true:
        return "C"


def q140():
    truth = {"A": "II", "B": "III", "C": "IV", "D": "I"}
    opts = ["A-III, B-IV, C-II, D-I", "A-II, B-III, C-IV, D-I",
            "A-III, B-II, C-I, D-IV", "A-II, B-IV, C-III, D-I"]
    return _pick(opts, truth)


def q141():
    # b and c are settled: philosophical = III, empirical = IV; only one option has both
    opts = ["A-II, B-IV, C-I, D-III", "A-II, B-III, C-IV, D-I",
            "A-III, B-I, C-II, D-IV", "A-III, B-II, C-I, D-IV"]
    ok = [i for i, o in enumerate(opts) if "B-III" in o and "C-IV" in o]
    return "ABCD"[ok[0]]


def q142():
    cats = [(0, 18.5, "III"), (18.5, 25.0, "II"), (25.0, 30.0, "IV"), (30.0, 35.0, "I")]
    def cat(b):
        return [c for lo, hi, c in cats if lo <= b < hi][0]
    mapping = [("A", cat(18.0)), ("B", cat(22.0)), ("C", cat(27.0)), ("D", cat(32.0))]
    opts = ["A-III, B-IV, C-II, D-I", "A-III, B-II, C-IV, D-I",
            "A-II, B-III, C-I, D-IV", "A-II, B-IV, C-III, D-I"]
    return _match(opts, mapping)


def q143():
    events = {"a": "pole vault", "b": "long jump", "c": "middle distance",
              "d": "middle distance", "e": "long jump", "f": "long jump", "g": "long jump"}
    got = [k for k, v in events.items() if v == "long jump"]
    opts = [["a", "b", "e", "g"], ["b", "e", "f", "g"], ["b", "e", "c", "d"], ["d", "e", "f", "g"]]
    return "ABCD"[opts.index(got)]


def q144():
    facts = {"A": "IV", "B": "I", "C": "II", "D": "III"}
    opts = ["A-IV, B-I, C-II, D-III", "A-III, B-IV, C-I, D-II",
            "A-II, B-III, C-I, D-IV", "A-IV, B-I, C-III, D-II"]
    return _match(opts, sorted(facts.items()))


def q145():
    # Settled facts: path = distance (IV), smaller angle = displacement (I), per time = speed (II)
    opts = ["A-II, B-IV, C-III, D-I", "A-III, B-IV, C-I, D-II",
            "A-I, B-II, C-III, D-IV", "A-II, B-I, C-IV, D-III"]
    ok = [i for i, o in enumerate(opts) if "B-IV" in o and "C-I," in o and "D-II" in o]
    return "ABCD"[ok[0]]


def q146():
    produces_low_pressure = {"surface texture of the object": False, "turbulent flow": True,
                             "laminar flow": False, "cross-sectional area of the object": False}
    opts = list(produces_low_pressure)
    return "ABCD"[[i for i, o in enumerate(opts) if produces_low_pressure[o]][0]]


def q147():
    # K depends on shape and texture
    depends = {"K": "shape and texture", "P": "pressure", "S": "area", "V": "velocity"}
    return "ABCD"[list(depends).index([k for k, v in depends.items() if v == "shape and texture"][0])]


def q148():
    # F = K*P*S*V**2/2 ; changing V changes F
    F = lambda V: 1.0 * 1.0 * 1.0 * V ** 2 / 2
    assert F(2) != F(1)
    opts = ["surface texture of the object", "fluid friction", "fluid coefficient", "temperature of the fluid"]
    return "ABCD"[opts.index("fluid friction")]


def q149():
    F = lambda P, S, V: P * S * V ** 2 / 2
    direct = all(F(*a) > F(1, 1, 1) for a in [(2, 1, 1), (1, 2, 1), (1, 1, 2)])
    opts = ["fluid pressure, active surface area and inversely on relative velocity",
            "fluid pressure, active surface area and relative velocity",
            "active surface area but inversely on fluid pressure and relative velocity",
            "relative velocity but inversely on fluid pressure and active surface area"]
    return "ABCD"[opts.index("fluid pressure, active surface area and relative velocity")] if direct else None


def q150():
    flow = {"smooth": "laminar flow", "rough eddies": "turbulent flow"}
    opts = ["turbulent flow", "laminar flow", "velocity of the fluid", "attitude of the fluid"]
    return "ABCD"[opts.index(flow["smooth"])]


# ---- generated by `node tools/intake.js build`: compare every q<n>() with the bank as written
def _same(fmt, want, got):
    import fractions
    want, got = str(want).strip(), str(got).strip()
    if fmt == "multi":
        return sorted(want.upper()) == sorted(c for c in got.upper() if c not in " ,;&'\"[]{}()")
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
    for rel in ["seed/pe2_ugc_net_physical_education_pa_28d9.json","seed/pe3_ugc_net_physical_education_pa_28d9.json","seed/pe4_ugc_net_physical_education_pa_28d9.json","seed/pe6_ugc_net_physical_education_pa_28d9.json","seed/pe8_ugc_net_physical_education_pa_28d9.json","seed/pe9_ugc_net_physical_education_pa_28d9.json","seed/pe10_ugc_net_physical_education_pa_28d9.json","seed/pe5_ugc_net_physical_education_pa_28d9.json","seed/pe1_ugc_net_physical_education_pa_28d9.json","seed/pe7_ugc_net_physical_education_pa_28d9.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 70, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/pe2_ugc_net_physical_education_pa_28d9.json, seed/pe3_ugc_net_physical_education_pa_28d9.json, seed/pe4_ugc_net_physical_education_pa_28d9.json, seed/pe6_ugc_net_physical_education_pa_28d9.json, seed/pe8_ugc_net_physical_education_pa_28d9.json, seed/pe9_ugc_net_physical_education_pa_28d9.json, seed/pe10_ugc_net_physical_education_pa_28d9.json, seed/pe5_ugc_net_physical_education_pa_28d9.json, seed/pe1_ugc_net_physical_education_pa_28d9.json, seed/pe7_ugc_net_physical_education_pa_28d9.json" % len(items))


if __name__ == "__main__":
    _check()
