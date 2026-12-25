# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in ugc_net_physical_education_paper_i_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
def q1():
    order = ["blue", "yellow", "black", "green", "red"]
    opts = {"A": ["blue","red","yellow","black","green"], "B": ["blue","black","green","yellow","red"],
            "C": ["blue","yellow","black","green","red"], "D": ["blue","black","red","yellow","green"]}
    return [k for k, v in opts.items() if v == order][0]


def q2():
    phases = {"reaction": "stimulus to start of movement", "reflex": "involuntary response",
              "movement": "start of movement to its end", "response": "stimulus to end of movement"}
    want = "start of movement to its end"
    name = [k for k, v in phases.items() if v == want][0]
    return {"reaction": "A", "reflex": "B", "movement": "C", "response": "D"}[name]


def q3():
    first_women_1900 = {"lawn tennis", "golf", "equestrian", "sailing", "croquet"}
    opts = {"A": {"100 m", "200 m"}, "B": {"lawn tennis", "equestrian"}, "C": {"long jump", "high jump"},
            "D": {"shot put", "javelin"}}
    return [k for k, v in opts.items() if v <= first_women_1900][0]


def q4():
    parts = {"health instruction", "health supervision", "health services"}
    opts = {"A": "health instruction", "B": "health supervision", "C": "health services", "D": "health research"}
    return [k for k, v in opts.items() if v not in parts][0]


def q5():
    vaso = {"diathermy": "vasodilation", "hydrotherapy": "vasodilation (warm)", "cryotherapy": "vasoconstriction",
            "diapulse": "vasodilation"}
    opts = {"A": "diathermy", "B": "hydrotherapy", "C": "cryotherapy", "D": "diapulse"}
    return [k for k, v in opts.items() if vaso[v] == "vasoconstriction"][0]


def q6():
    ob = {"interdisciplinary", "productivity", "contingency"}
    opts = {"A": "interdisciplinary", "B": "productivity", "C": "inter-efficiency", "D": "contingency"}
    return [k for k, v in opts.items() if v not in ob][0]


def q7():
    opts = {"A": "data", "B": "norm", "C": "primary score", "D": "grade"}
    return [k for k, v in opts.items() if v == "norm"][0]


def q8():
    methods = {"face validity": "validity", "tournament standing": "validity", "reliability": "reliability",
               "objectivity": "objectivity"}
    # Kuder-Richardson rational equivalence estimates reliability
    opts = {"A": "face validity", "B": "tournament standing", "C": "reliability", "D": "objectivity"}
    return [k for k, v in opts.items() if methods[v] == "reliability"][0]


def q10():
    from fractions import Fraction
    var = Fraction(20, 100) ** 2
    opts = {"A": Fraction(5), "B": Fraction(4, 100), "C": Fraction(25), "D": None}
    return [k for k, v in opts.items() if v == var][0]


def q11():
    adv = {"A": "easy to analyse", "B": "eliminates bias", "C": "depth and variety", "D": "reflects true opinion"}
    closed_true = {"easy to analyse"}
    return [k for k, v in adv.items() if v in closed_true][0]


def q13():
    wrist = {"ulnar flexion": "adduction", "radial flexion": "abduction", "pronation": "rotation", "supination": "rotation"}
    opts = {"A": "ulnar flexion", "B": "radial flexion", "C": "pronation", "D": "supination"}
    return [k for k, v in opts.items() if wrist[v] == "abduction"][0]


def q14():
    opts = {"A": "reaching a level", "B": "past self", "C": "past standard", "D": "others, same activity, same circumstances"}
    return [k for k, v in opts.items() if v.startswith("others")][0]


def q15():
    effects = {"maturation": "growth over time", "reactive": "pre-test/testing changes the subject",
               "training": "practice", "regression": "extreme scores drift to mean"}
    opts = {"A": "maturation", "B": "reactive", "C": "training", "D": "regression"}
    return [k for k, v in opts.items() if effects[v].startswith("pre-test")][0]


def q16():
    chosen_by_researcher = {"boys", "fifteen subjects"}
    uncontrolled = {"natural surface", "no running shoes"}
    opts = {"A": {"boys", "natural surface"}, "B": {"fifteen subjects", "natural surface"},
            "C": {"boys", "no running shoes"}, "D": {"natural surface", "no running shoes"}}
    return [k for k, v in opts.items() if v <= uncontrolled][0]


def q17():
    opts = {"A": ("accepted", True), "B": ("rejected", True), "C": ("rejected", False), "D": ("accepted", False)}
    return [k for k, v in opts.items() if v == ("rejected", True)][0]


def q19():
    defs = {"absolute volume": "total time of a group in a session/phase", "absolute intensity": "work per unit time",
            "relative volume": "fraction of time for a component", "relative intensity": "percent of maximum"}
    opts = {"A": "absolute volume", "B": "absolute intensity", "C": "relative volume", "D": "relative intensity"}
    return [k for k, v in opts.items() if defs[v].startswith("total time")][0]


def q20():
    opts = {"A": "cooperation", "B": "team satisfaction", "C": "task orientation", "D": "affiliation and attraction"}
    return [k for k, v in opts.items() if v.startswith("affiliation")][0]


def q22():
    problems = {"I": True, "II": True, "III": False, "IV": True}  # True = human resource
    opts = {"A": "I II III", "B": "II III IV", "C": "III IV I", "D": "IV I II"}
    for k, v in opts.items():
        if all(problems[x] for x in v.split()):
            return k


def q26():
    valid = {"I": True, "II": False, "III": True, "IV": False}
    opts = {"A": "I II", "B": "II IV", "C": "III IV", "D": "I III"}
    for k, v in opts.items():
        if all(valid[x] for x in v.split()):
            return k


def q28():
    psych = {"I": True, "II": False, "III": True, "IV": False}
    opts = {"A": "I III", "B": "II IV", "C": "III IV", "D": "I II"}
    for k, v in opts.items():
        if all(psych[x] for x in v.split()):
            return k


def q29():
    red = {"I": False, "II": True, "III": True, "IV": False}
    opts = {"A": "I II", "B": "I III", "C": "II III", "D": "II IV"}
    for k, v in opts.items():
        if all(red[x] for x in v.split()):
            return k


def q31():
    air_less, weight_less = True, True
    opts = {"A": (True, False), "B": (True, True), "C": (False, False), "D": (False, True)}
    for k, v in opts.items():
        if v == (air_less, weight_less):
            return k


def q32():
    rank = {"III": 1, "I": 2, "IV": 3, "II": 4, "V": 5}
    opts = {"A": "IV II I III V", "B": "III I IV II V", "C": "I II IV III V", "D": "I III II IV V"}
    for k, v in opts.items():
        r = [rank[x] for x in v.split()]
        if r == sorted(r):
            return k


def q36():
    truth = {"I": 4, "II": 1, "III": 2, "IV": 3}
    opts = {"A": (2, 1, 3, 4), "B": (2, 3, 1, 4), "C": (2, 4, 1, 3), "D": (4, 1, 2, 3)}
    for k, v in opts.items():
        if v == tuple(truth[x] for x in ["I", "II", "III", "IV"]):
            return k


def q37():
    left = ['I. Tallest competitor at London 2012', 'II. Oldest competitor at London 2012', 'III. Youngest competitor at London 2012', 'IV. The first competitor to be caught in dope test at London 2012']
    right = ['1. Hiroshi Hoketsu', '2. Zhaoxu Zhang', '3. Hysen Pulaka', '4. Adzo Kpossi']
    facts = {'I. Tallest competitor at London 2012': '2. Zhaoxu Zhang', 'II. Oldest competitor at London 2012': '1. Hiroshi Hoketsu', 'III. Youngest competitor at London 2012': '4. Adzo Kpossi', 'IV. The first competitor to be caught in dope test at London 2012': '3. Hysen Pulaka'}
    opts = {'A': [2, 1, 4, 3], 'B': [1, 2, 3, 4], 'C': [3, 4, 1, 2], 'D': [4, 3, 2, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q38():
    left = ['I. Naturalism', 'II. Idealism', 'III. Pragmatism', 'IV. Realism']
    right = ['1. Aristotle', '2. Charles Sanders Pierce', '3. Pestalozzi', '4. White Head']
    facts = {'I. Naturalism': '3. Pestalozzi', 'II. Idealism': '4. White Head', 'III. Pragmatism': '2. Charles Sanders Pierce', 'IV. Realism': '1. Aristotle'}
    opts = {'A': [3, 1, 2, 4], 'B': [3, 2, 1, 4], 'C': [3, 4, 2, 1], 'D': [3, 2, 4, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q39():
    left = ['I. Competitive Games', 'II. Games of Chance', 'III. Games of Pretense', 'IV. Games of Vertigo']
    right = ['1. Alea', '2. Agon', '3. Ilinx', '4. Mimicry']
    facts = {'I. Competitive Games': '2. Agon', 'II. Games of Chance': '1. Alea', 'III. Games of Pretense': '4. Mimicry', 'IV. Games of Vertigo': '3. Ilinx'}
    opts = {'A': [3, 2, 1, 4], 'B': [2, 1, 4, 3], 'C': [1, 3, 2, 4], 'D': [4, 2, 3, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q41():
    left = ['I. Angular momentum', 'II. Force', 'III. Potential energy', 'IV. Power']
    right = ['1. mgh', '2. w.d/t', '3. IW', '4. ma']
    facts = {'I. Angular momentum': '3. IW', 'II. Force': '4. ma', 'III. Potential energy': '1. mgh', 'IV. Power': '2. w.d/t'}
    opts = {'A': [3, 4, 1, 2], 'B': [4, 1, 2, 3], 'C': [1, 2, 3, 4], 'D': [2, 3, 4, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q42():
    left = ['I. Government agencies', 'II. Voluntary agencies', 'III. Private agencies', 'IV. Commercial agencies']
    right = ['1. Night clubs', '2. Sports organisations', '3. YMCA', '4. National Park Service']
    facts = {'I. Government agencies': '4. National Park Service', 'II. Voluntary agencies': '3. YMCA', 'III. Private agencies': '2. Sports organisations', 'IV. Commercial agencies': '1. Night clubs'}
    opts = {'A': [3, 4, 1, 2], 'B': [4, 3, 1, 2], 'C': [4, 3, 2, 1], 'D': [2, 3, 4, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q43():
    left = ['I. Vitamin D', 'II. Vitamin B2', 'III. Vitamin B12', 'IV. Vitamin C']
    right = ['1. Scurvy', '2. Anemia', '3. Skin disease', '4. Rickets']
    facts = {'I. Vitamin D': '4. Rickets', 'II. Vitamin B2': '3. Skin disease', 'III. Vitamin B12': '2. Anemia', 'IV. Vitamin C': '1. Scurvy'}
    opts = {'A': [3, 2, 1, 4], 'B': [2, 4, 1, 3], 'C': [4, 3, 2, 1], 'D': [1, 2, 3, 4]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q46():
    left = ['I. Goniometer', 'II. Dynamometer', 'III. Douglas Bag', 'IV. Sphygmomanometer']
    right = ['1. Energy cost', '2. Range of motion', '3. Blood pressure', '4. Strength', '5. Relative strength']
    facts = {'I. Goniometer': '2. Range of motion', 'II. Dynamometer': '4. Strength', 'III. Douglas Bag': '1. Energy cost', 'IV. Sphygmomanometer': '3. Blood pressure'}
    opts = {'A': [2, 5, 1, 3], 'B': [2, 4, 1, 3], 'C': [5, 4, 1, 1], 'D': [4, 5, 1, 3]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q47():
    left = ['I. Aldosterone', 'II. Parathyroid', 'III. Anti dieuretic', 'IV. Steroid']
    right = ['1. Protein synthesis', '2. Water balance', '3. C++ regulation', '4. Max VO2', '5. Blood pressure']
    facts = {'I. Aldosterone': '5. Blood pressure', 'II. Parathyroid': '3. C++ regulation', 'III. Anti dieuretic': '2. Water balance', 'IV. Steroid': '1. Protein synthesis'}
    opts = {'A': [4, 3, 5, 1], 'B': [5, 3, 2, 1], 'C': [3, 5, 4, 1], 'D': [5, 4, 2, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q48():
    left = ['I. Length of Bar in Parallel Bar', 'II. Length of Pommel Horse at the top', 'III. Length of Vaulting table', 'IV. Length between attachment point in horizontal bar']
    right = ['1. 120 cm', '2. 240 cm', '3. 350 cm', '4. 160 cm']
    facts = {'I. Length of Bar in Parallel Bar': '3. 350 cm', 'II. Length of Pommel Horse at the top': '4. 160 cm', 'III. Length of Vaulting table': '1. 120 cm', 'IV. Length between attachment point in horizontal bar': '2. 240 cm'}
    opts = {'A': [3, 1, 2, 4], 'B': [1, 3, 4, 2], 'C': [3, 4, 1, 2], 'D': [3, 2, 4, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q49():
    left = ['I. Top-Management', 'II. Middle-Management', 'III. Supervisory Management', 'IV. Secondary Management']
    right = ['1. Human skills', '2. Technical skills', '3. Conceptual skills', '4. Additional skills']
    facts = {'I. Top-Management': '3. Conceptual skills', 'II. Middle-Management': '1. Human skills', 'III. Supervisory Management': '2. Technical skills', 'IV. Secondary Management': '4. Additional skills'}
    opts = {'A': [2, 3, 4, 1], 'B': [4, 3, 2, 1], 'C': [1, 2, 3, 4], 'D': [3, 1, 2, 4]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q50():
    left = ['I. Planning', 'II. Staffing', 'III. Leading', 'IV. Controlling']
    right = ['1. Training and professional development', '2. Monitoring', '3. Goal setting', '4. Conflict resolution']
    facts = {'I. Planning': '3. Goal setting', 'II. Staffing': '1. Training and professional development', 'III. Leading': '4. Conflict resolution', 'IV. Controlling': '2. Monitoring'}
    opts = {'A': [1, 2, 3, 4], 'B': [2, 4, 3, 1], 'C': [3, 1, 4, 2], 'D': [4, 3, 1, 2]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q51():
    left = ['I. Group Environment Questionnaire', 'II. Test of Attentional and Interpersonal style', 'III. Sport Competitive Anxiety test', 'IV. Athletic Coping Skill Inventory']
    right = ['1. Smith Schutz, Small & Ptacek', '2. Martens', '3. Robert N. Nideffer', '4. Carron, Brawley & Widmeyer']
    facts = {'I. Group Environment Questionnaire': '4. Carron, Brawley & Widmeyer', 'II. Test of Attentional and Interpersonal style': '3. Robert N. Nideffer', 'III. Sport Competitive Anxiety test': '2. Martens', 'IV. Athletic Coping Skill Inventory': '1. Smith Schutz, Small & Ptacek'}
    opts = {'A': [3, 4, 1, 2], 'B': [1, 2, 3, 4], 'C': [4, 3, 2, 1], 'D': [2, 1, 4, 3]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q52():
    left = ['I. Leadership Scale for Sports', 'II. Profile of Mood States', 'III. Competitive State Anxiety Inventory', 'IV. Sport Cohesive Questionnaire']
    right = ['1. McNair Lorre and Droppleman', '2. Martens, Lander & Lay', '3. Chelladurai', '4. Martens, Burton, Vealey, Bump & Smith']
    facts = {'I. Leadership Scale for Sports': '3. Chelladurai', 'II. Profile of Mood States': '1. McNair Lorre and Droppleman', 'III. Competitive State Anxiety Inventory': '4. Martens, Burton, Vealey, Bump & Smith', 'IV. Sport Cohesive Questionnaire': '2. Martens, Lander & Lay'}
    opts = {'A': [3, 1, 4, 2], 'B': [2, 3, 1, 4], 'C': [1, 4, 2, 3], 'D': [4, 2, 3, 1]}
    want = [right.index(facts[x]) + 1 for x in left]
    return [k for k, v in opts.items() if v == want][0]


def q54():
    a_true = False   # kurtosis = peakedness; direction of the hump (asymmetry) is skewness
    r_true = True    # normal curve: mean = median = mode
    opts = {"A": (True, False), "B": (False, True)}
    return [k for k, v in opts.items() if v == (a_true, r_true)][0]


def q56():
    a_true = True    # definition of placement
    pegs = {"round": "round", "square": "square"}   # correct dictum: peg shape matches hole shape
    stated = {"round": "square", "square": "round"}  # (R) as printed
    r_true = stated == pegs
    opts = {"A": (False, True), "B": (True, False), "C": (True, True), "D": (False, False)}
    return [k for k, v in opts.items() if v == (a_true, r_true)][0]


def q61():
    plane_of_flexion = "sagittal"
    axis_of_flexion = "frontal"
    # the axis of a movement is the normal of its plane; sagittal plane's normal is the side-to-side (frontal) axis
    normal = {"sagittal": "frontal", "frontal": "sagittal", "transverse": "longitudinal"}
    a_true = plane_of_flexion == "sagittal" and axis_of_flexion == normal[plane_of_flexion]
    r_true = normal["sagittal"] == "frontal"
    explains = a_true and r_true
    opts = {"A": (True, True, False), "B": (True, True, True), "C": (True, False, False), "D": (False, True, False)}
    return [k for k, v in opts.items() if v == (a_true, r_true, explains)][0]


def q65():
    # Bohr effect: higher temperature and H+ shift curve right -> haemoglobin affinity falls -> more unloading
    shift_right = True
    a_true = shift_right
    unloading_change = +1 if shift_right else -1
    r_true = unloading_change < 0   # (R) says lesser unloading
    opts = {"A": (True, True), "B": (True, True), "C": (True, False), "D": (False, False)}
    # A and B both need R true; R is false so only C or D can match
    return [k for k, v in opts.items() if v == (a_true, r_true)][-1] if r_true else ("C" if a_true else "D")


def q66():
    rest = {"liver": 0.27, "kidneys": 0.22}   # approximate resting shares of cardiac output
    a_true = True   # flow follows tissue demand
    r_true = abs(sum(rest.values()) - 0.75) < 0.1
    return "C" if a_true and not r_true else "?"


def q71():
    passage = {"I": True, "II": False, "III": True, "IV": False}
    opts = {"A": "I II", "B": "III IV", "C": "I III", "D": "II IV"}
    want = " ".join(k for k, v in passage.items() if v)
    return [k for k, v in opts.items() if v == want][0]


def q72():
    basis = "problem solving"
    opts = {"A": "common elements", "B": "basic movements", "C": "problem solving", "D": "combination of movements"}
    return [k for k, v in opts.items() if v == basis][0]


def q73():
    helps = "developing skills"
    opts = {"A": "improving learning", "B": "developing skills", "C": "developing motor coordination", "D": "developing balance"}
    return [k for k, v in opts.items() if v == helps][0]


def q74():
    concern = "natural movements"
    opts = {"A": "complex movement", "B": "problem solving", "C": "stylized patterns of movement", "D": "natural movements"}
    return [k for k, v in opts.items() if v == concern][0]


def q75():
    named_as_use = {"balance", "technique"}   # leverage also named; time and space are what is related to
    items = {"I": "balance", "II": "time", "III": "technique", "IV": "space"}
    want = " ".join(k for k, v in items.items() if v in named_as_use)
    opts = {"A": "I II", "B": "II IV", "C": "I III", "D": "III IV"}
    return [k for k, v in opts.items() if v == want][0]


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
    for rel in ["seed/pe1_ugc_net_physical_education_paper_i.json","seed/pe4_ugc_net_physical_education_paper_i.json","seed/pe6_ugc_net_physical_education_paper_i.json","seed/pe2_ugc_net_physical_education_paper_i.json","seed/pe10_ugc_net_physical_education_paper_i.json","seed/pe9_ugc_net_physical_education_paper_i.json","seed/pe8_ugc_net_physical_education_paper_i.json","seed/pe3_ugc_net_physical_education_paper_i.json","seed/pe7_ugc_net_physical_education_paper_i.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 47, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/pe1_ugc_net_physical_education_paper_i.json, seed/pe4_ugc_net_physical_education_paper_i.json, seed/pe6_ugc_net_physical_education_paper_i.json, seed/pe2_ugc_net_physical_education_paper_i.json, seed/pe10_ugc_net_physical_education_paper_i.json, seed/pe9_ugc_net_physical_education_paper_i.json, seed/pe8_ugc_net_physical_education_paper_i.json, seed/pe3_ugc_net_physical_education_paper_i.json, seed/pe7_ugc_net_physical_education_paper_i.json" % len(items))


if __name__ == "__main__":
    _check()
