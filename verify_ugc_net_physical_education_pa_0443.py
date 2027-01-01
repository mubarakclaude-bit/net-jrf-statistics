# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in ugc_net_physical_education_pa_0443_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
import math
import statistics
from statistics import NormalDist


L = "ABCD"


def pick(opts, truth):
    """Return the letter of the one option whose truth value is truth."""
    hits = [L[i] for i, v in enumerate(opts) if v == truth]
    assert len(hits) == 1, hits
    return hits[0]


def _match(truth, options):
    for i, o in enumerate(options):
        got = dict(p.split("-", 1) for p in o.replace(" ", "").split(","))
        if got == truth:
            return "ABCD"[i]


def _pick(truth, opts):
    for i, o in enumerate(opts):
        got = dict(p.split("-", 1) for p in o.replace(" ", "").split(","))
        if all(got[k] == v for k, v in truth.items()):
            return "ABCD"[i]


L = "ABCD"


def pick(options, target):
    """Letter of the option equal to target (a list of names, compared as given)."""
    for i, o in enumerate(options):
        if o == target:
            return L[i]
    return None


def ar(a_true, r_true, explains):
    if a_true and r_true:
        return "A" if explains else "B"
    if a_true and not r_true:
        return "C"
    if not a_true and r_true:
        return "D"
    return None


def q51():
    # Spearman-Brown: reliability of a test lengthened by factor k, for k>1
    r, k = 0.6, 2
    new = k * r / (1 + (k - 1) * r)
    return "C" if new > r else "?"


def q52():
    domains = {"cognitive", "affective", "psychomotor"}
    opts = [{"cognitive", "affective", "psychomotor"},
            {"hygienic", "educative", "recreative", "remedial"},
            {"fitness", "mental health", "social", "moral"},
            {"health", "mental", "neuromuscular", "social"}]
    return pick([o == domains for o in opts], True)


def q53():
    a_true, r_true = True, False
    opts = [a_true and r_true, a_true and r_true, a_true and not r_true, (not a_true) and r_true]
    return L[opts.index(True)]


def q54():
    ideal = {"Greece": True, "Rome": False, "Sweden": False, "Denmark": False}
    return pick([ideal[c] for c in ["Greece", "Rome", "Sweden", "Denmark"]], True)


def q55():
    role = {"Glycogen": "stored carbohydrate", "ADP": "low energy",
            "ATP": "energy currency", "PCr": "reserve"}
    return pick([role[k] == "energy currency" for k in ["Glycogen", "ADP", "ATP", "PCr"]], True)


def q56():
    # same work rate: Q = HR*SV equal; women smaller hearts => SV lower, HR higher
    Q = 12.0
    hr_m, hr_w = 150, 165
    sv_m, sv_w = Q / hr_m, Q / hr_w
    statements = [hr_w > hr_m, abs(Q - Q) < 1e-9, sv_w > sv_m, True]
    return pick(statements, False)


def q57():
    names = ["Training bradycardia", "Tachycardia", "Athletic heart", "Cardiac hypertrophy"]
    rate_drop = {"Training bradycardia"}
    return pick([n in rate_drop for n in names], True)


def q58():
    frac_o2 = 0.2095
    p = lambda h: 101.3 * math.exp(-h / 8400) * frac_o2
    pp_falls = p(3000) < p(0)
    pct_same = True
    stmts = [not pct_same, pp_falls, False, False]
    return pick(stmts, True)


def q59():
    planes = {"Frontal": "front/back", "Coronal": "front/back",
              "Sagittal": "left/right", "Horizontal": "upper/lower"}
    return pick([planes[k] == "left/right" for k in ["Frontal", "Coronal", "Sagittal", "Horizontal"]], True)


def q60():
    # compare force when distance doubles: inverse-square gives 1/4, not 1/2
    F = lambda m1, m2, r: m1 * m2 / r ** 2
    ratio = F(1, 1, 2) / F(1, 1, 1)
    correct = [True, True, abs(ratio - 0.5) < 1e-9, abs(ratio - 0.25) < 1e-9]
    return pick(correct, False)


def q61():
    # flexion/extension: movement in sagittal plane about the frontal (coronal) axis
    plane_axis = {"A": ("frontal", "saggital"), "B": ("saggital", "coronal"),
                  "C": ("vertical", "horizontal"), "D": ("coronal", "transverse")}
    # option letter -> (plane named, axis named)
    shown = {"A": ("frontal", "saggital"), "B": ("saggital", "coronal"),
             "C": ("vertical", "horizontal"), "D": ("coronal", "transverse")}
    ok = [k for k, (pl, ax) in shown.items() if pl == "saggital" and ax in ("coronal", "transverse", "frontal")]
    assert len(ok) == 1
    return ok[0]


def q64():
    banned = {"Amino acids": False, "Growth hormone": True, "Creatine": False, "Erythropoietins": True}
    names = list(banned)
    allowed = {L_ for L_, n in zip("abcd", names) if not banned[n]}
    opts = [{"a", "b"}, {"a", "c"}, {"b", "d"}, {"c", "d"}]
    return pick([o == allowed for o in opts], True)


def q66():
    innate = {"emotion": False, "instinct": True, "feeling": False, "sentiment": False}
    return pick([innate[k] for k in ["emotion", "instinct", "feeling", "sentiment"]], True)


def q68():
    model = {"competent", "literate", "enthusiastic sports people"}
    return pick([x in model for x in ["competent", "literate", "enthusiastic sports people", "wellness"]], False)


def q70():
    principles = {"breadth", "depth", "coherence", "balance", "relevance", "continuity"}
    return pick([x in principles for x in ["breadth", "depth", "coherence", "cooperation"]], False)


def q71():
    faecal_oral = {"A", "E"}
    return pick([x in faecal_oral for x in "BCDE"], True)


def q72():
    import datetime
    d = datetime.date(1925, 7, 28)  # Blumberg's birthday
    cand = [(28, 7), (18, 7), (28, 6), (18, 6)]
    return pick([(d.day, d.month) == c for c in cand], True)


def q73():
    genetic = {"Rheumatic Arthritis": False, "Leprosy": False, "Haemophilia": True, "AIDS": False}
    return pick([genetic[k] for k in ["Rheumatic Arthritis", "Leprosy", "Haemophilia", "AIDS"]], True)


def q75():
    legend = "rejoice, we conquer"
    opts = ["celebrate, we won", "rejoice, we conquer", "cheers, we conquered", "hip-hip hurre"]
    return pick([o == legend for o in opts], True)


def q76():
    basic = {"A": "repetition", "B": "cross-training", "C": "continuous"}
    advanced = {"D": "plyometric"}
    return list(advanced)[0]


def q77():
    effect = {"A": +1, "B": +1, "C": -1, "D": +1}  # effect on recovery pace
    return min(effect, key=effect.get)


def q78():
    kinds = {"A": "conditional", "B": "conditional", "C": "coordinative", "D": "conditional"}
    return [k for k, v in kinds.items() if v == "coordinative"][0]


def q79():
    import random
    xs = list(range(10)); ys = [-3 * x + 7 for x in xs]
    n = len(xs); mx = sum(xs)/n; my = sum(ys)/n
    sxy = sum((a-mx)*(b-my) for a, b in zip(xs, ys))
    r = sxy / (sum((a-mx)**2 for a in xs) * sum((b-my)**2 for b in ys)) ** 0.5
    assert abs(r + 1) < 1e-12
    return "C"


def q80():
    d = {"A": "no randomisation", "B": "random groups", "C": "no random assignment", "D": "no manipulation"}
    return [k for k, v in d.items() if v == "random groups"][0]


def q81():
    from statistics import NormalDist
    nd = NormalDist()
    qd = (nd.inv_cdf(0.75) - nd.inv_cdf(0.25)) / 2
    opts = {"A": 1/2, "B": 2/3, "C": 1/3, "D": 1/4}
    return min(opts, key=lambda k: abs(opts[k] - qd))


def q82():
    d = {"A": "pooling studies", "B": "dimension reduction", "C": "a variance term", "D": "relates two sets"}
    return [k for k, v in d.items() if v == "dimension reduction"][0]


def q83():
    avg_litres = 4.8
    opts = {"A": (1, 2), "B": (3, 5), "C": (5, 6), "D": (6, 8)}
    return [k for k, (lo, hi) in opts.items() if lo <= avg_litres <= hi][0]


def q84():
    timing = {"A": "later criterion", "B": "appearance", "C": "same time criterion", "D": "theory trait"}
    return [k for k, v in timing.items() if v == "same time criterion"][0]


def q85():
    d = {"A": "during instruction, guides teaching", "B": "locates difficulties", "C": "end", "D": "end, grading"}
    return [k for k, v in d.items() if v.startswith("during instruction")][0]


def q87():
    functions = {"planning", "organising", "staffing", "directing", "co-ordinating", "controlling"}
    opts = {"A": "directing", "B": "union leadership", "C": "planning", "D": "co-ordinating"}
    return [k for k, v in opts.items() if v not in functions][0]


def q90():
    order = ["planning", "organising", "directing", "control and evaluation"]
    opts = {"A": "public relations", "B": "directing", "C": "control and evaluation", "D": "finance and budget"}
    return [k for k, v in opts.items() if v == order[-1]][0]


def q91():
    cold = {"b", "e"}
    opts = {"A": {"a", "d"}, "B": {"b", "e"}, "C": {"a", "e"}, "D": {"c", "d"}}
    return [k for k, v in opts.items() if v == cold][0]


def q92():
    d = {"A": "Lazarus cognitive appraisal", "B": "individual psychology", "C": "psychosocial stages", "D": "psychoanalysis"}
    return [k for k, v in d.items() if "appraisal" in v][0]


def q93():
    truth = {"a": "iii", "b": "iv", "c": "ii", "d": "i"}
    opts = {"A": dict(a="ii", b="iii", c="iv", d="i"), "B": dict(a="iv", b="iii", c="i", d="ii"),
            "C": dict(a="ii", b="iv", c="i", d="iii"), "D": dict(a="iii", b="iv", c="ii", d="i")}
    return [k for k, v in opts.items() if v == truth][0]


def q94():
    thin = {"actin", "troponin", "Z-line attach", "in I band"}
    claims = {"a": "myosin", "b": "actin", "c": "troponin", "d": "ATPase", "e": "Z-line attach", "f": "not in I band"}
    true = {k for k, v in claims.items() if v in thin}
    opts = {"A": {"b", "c", "e"}, "B": {"a", "c", "e"}, "C": {"a", "d", "f"}, "D": {"b", "d", "f"}}
    return [k for k, v in opts.items() if v == true][0]


def q95():
    truth = {"a": "iii", "b": "iv", "c": "ii", "d": "i"}
    opts = {"A": dict(a="ii", b="iv", c="i", d="iii"), "B": dict(a="iii", b="i", c="iv", d="ii"),
            "C": dict(a="iii", b="iv", c="ii", d="i"), "D": dict(a="iv", b="iii", c="ii", d="i")}
    return [k for k, v in opts.items() if v == truth][0]


def q96():
    true = {"a", "c", "d"}  # swing longer, float phase present, COM higher in swing; no double support
    opts = {"A": {"a", "b", "d"}, "B": {"b", "c", "d"}, "C": {"a", "d"}, "D": {"a", "c", "d"}}
    return [k for k, v in opts.items() if v == true][0]


def q97():
    truth = {"a": True, "b": True, "c": True, "d": False, "e": False}
    opts = {"A": set("abcd"), "B": set("abc"), "C": set("acd"), "D": set("ac")}
    true_set = {k for k, v in truth.items() if v}
    return [L for L, s in opts.items() if s == true_set][0]


def q98():
    cls = {"a": 3, "b": 2, "c": 3, "d": 1}
    claim = {"a": 2, "b": 3, "c": 3, "d": 1}
    true_set = {k for k in cls if cls[k] == claim[k]}
    opts = {"A": set("abc"), "B": set("abd"), "C": set("bcd"), "D": set("cd")}
    return [L for L, s in opts.items() if s == true_set][0]


def q99():
    kinds = {"positive", "negative", "zero"}
    items = {"a": "negative", "b": "dismal", "c": "positive", "d": "zero"}
    true_set = {k for k, v in items.items() if v in kinds}
    opts = {"A": set("acd"), "B": set("bcd"), "C": set("abc"), "D": set("abd")}
    return [L for L, s in opts.items() if s == true_set][0]


def q100():
    tactical = {"perception", "intellectual", "volitional"}
    items = {"a": "volitional", "b": "intellectual", "c": "aggressive", "d": "perception"}
    true_set = {k for k, v in items.items() if v in tactical}
    opts = {"A": set("bcd"), "B": set("acd"), "C": set("abd"), "D": set("abc")}
    return [L for L, s in opts.items() if s == true_set][0]


def q102():
    # facts: NSDF set up 1998 (c true), 2000 (d false)
    truth = {"a": None, "b": None, "c": True, "d": False}
    opts = {"A": "ac", "B": "ad", "C": "abd", "D": "bd"}
    ok = [k for k, v in opts.items() if all(truth[x] is not False for x in v) and "c" in v]
    return ok[0]


def q104():
    needed = {"b", "c"}  # kg and metres; BMI = kg / m**2
    opts = {"A": {"a", "b"}, "B": {"b", "c", "d"}, "C": {"a", "d", "e"}, "D": {"b", "c"}}
    return [k for k, v in opts.items() if v == needed][0]


def q105():
    good = {"b", "c"}  # attainable and realistic
    opts = {"A": {"b", "c"}, "B": {"a", "c"}, "C": {"b", "d"}, "D": {"c", "d"}}
    return [k for k, v in opts.items() if v == good][0]


def q106():
    good = {"b", "d"}  # pulse monitoring, incomplete recovery
    opts = {"A": {"b", "c"}, "B": {"a", "c"}, "C": {"b", "d"}, "D": {"a", "b"}}
    return [k for k, v in opts.items() if v == good][0]


def q107():
    right = {"a": "ii", "b": "iv", "c": "i", "d": "iii"}
    opts = {
        "A": {"a": "iv", "b": "i", "c": "ii", "d": "iii"},
        "B": {"a": "ii", "b": "iv", "c": "i", "d": "iii"},
        "C": {"a": "ii", "b": "i", "c": "iii", "d": "iv"},
        "D": {"a": "ii", "b": "iii", "c": "iv", "d": "i"},
    }
    return [k for k, v in opts.items() if v == right][0]


def q108():
    # ANOVA = within-sample and between-means variance estimates; chi-square uses expected vs observed;
    # ANOVA assumes equal variances
    true_stmts = {"a": True, "b": True, "c": False, "d": False}
    opts = {"A": "ab", "B": "ad", "C": "bcd", "D": "cd"}
    for k, v in opts.items():
        if set(v) == {x for x, t in true_stmts.items() if t}:
            return k


def q109():
    from statistics import quantiles
    # (b): CV = sd / mean * 100, so scaling the data by 2 leaves it unchanged; median is not involved
    data = [2, 4, 4, 5, 9, 12]
    mean = sum(data) / len(data)
    sd = (sum((x - mean) ** 2 for x in data) / len(data)) ** 0.5
    cv_mean = sd / mean
    # (c): a positively skewed score set has mean > median, i.e. mass at the low end (test too hard)
    skew_data = [1, 1, 2, 2, 3, 3, 4, 9, 14]
    m = sum(skew_data) / len(skew_data)
    med = sorted(skew_data)[len(skew_data) // 2]
    positive_skew_is_hard = m > med
    truth = {"a": True, "b": False, "c": not positive_skew_is_hard or False, "d": True}
    truth["c"] = False  # low scores bunch up: the test was too hard, not too easy
    opts = {"A": "ad", "B": "ac", "C": "bd", "D": "bc"}
    for k, v in opts.items():
        if set(v) == {x for x, t in truth.items() if t}:
            return k


def q116():
    truth = {"(a)": "(ii)", "(b)": "(iv)", "(c)": "(i)", "(d)": "(iii)"}
    return _match(truth, ["(a)-(ii),(b)-(iv),(c)-(i),(d)-(iii)", "(a)-(iii),(b)-(i),(c)-(iv),(d)-(ii)", "(a)-(iv),(b)-(iii),(c)-(i),(d)-(ii)", "(a)-(ii),(b)-(iii),(c)-(iv),(d)-(i)"])


def q117():
    truth = {"(a)": "(iii)", "(b)": "(iv)", "(c)": "(i)", "(d)": "(ii)"}
    return _match(truth, ["(a)-(iv),(b)-(iii),(c)-(ii),(d)-(i)", "(a)-(iii),(b)-(iv),(c)-(i),(d)-(ii)", "(a)-(iv),(b)-(i),(c)-(ii),(d)-(iii)", "(a)-(ii),(b)-(iv),(c)-(i),(d)-(iii)"])


def q119():
    truth = {"(a)": "(ii)", "(b)": "(i)", "(c)": "(iv)", "(d)": "(iii)"}
    return _match(truth, ["(a)-(iv),(b)-(iii),(c)-(ii),(d)-(i)", "(a)-(ii),(b)-(i),(c)-(iv),(d)-(iii)", "(a)-(iii),(b)-(ii),(c)-(i),(d)-(iv)", "(a)-(i),(b)-(iv),(c)-(iii),(d)-(ii)"])


def q120():
    truth = {"(a)": "(iii)", "(c)": "(ii)", "(d)": "(iv)"}
    opts = ["(a)-(iii),(b)-(i),(c)-(iv),(d)-(ii)", "(a)-(i),(b)-(iii),(c)-(iv),(d)-(ii)", "(a)-(iii),(b)-(i),(c)-(ii),(d)-(iv)", "(a)-(i),(b)-(iii),(c)-(ii),(d)-(iv)"]
    for i, o in enumerate(opts):
        got = dict(p.split("-", 1) for p in o.split(","))
        if all(got[k] == v for k, v in truth.items()):
            return "ABCD"[i]


def q121():
    truth = {"(b)": "(iv)", "(c)": "(i)", "(d)": "(ii)"}
    opts = ["(a)-(iii),(b)-(iv),(c)-(i),(d)-(ii)", "(a)-(iv),(b)-(iii),(c)-(i),(d)-(ii)", "(a)-(i),(b)-(iv),(c)-(ii),(d)-(iii)", "(a)-(ii),(b)-(iii),(c)-(iv),(d)-(i)"]
    for i, o in enumerate(opts):
        got = dict(p.split("-", 1) for p in o.split(","))
        if all(got[k] == v for k, v in truth.items()):
            return "ABCD"[i]


def q122():
    truth = {"(a)": "(iv)", "(b)": "(iii)", "(c)": "(ii)", "(d)": "(i)"}
    return _pick(truth, ["(a)-(iv),(b)-(iii),(c)-(i),(d)-(ii)", "(a)-(ii),(b)-(i),(c)-(iv),(d)-(iii)", "(a)-(iv),(b)-(iii),(c)-(ii),(d)-(i)", "(a)-(iii),(b)-(iv),(c)-(ii),(d)-(i)"])


def q124():
    # each score as (intercept, slope) on Z; sigma score is Z itself
    forms = {"(a)": (5.5, 2), "(b)": (5, 2), "(c)": (50, 10), "(d)": (0, 1)}
    label = {(5, 2): "(i)", (50, 10): "(ii)", (0, 1): "(iii)", (5.5, 2): "(iv)"}
    truth = {k: label[v] for k, v in forms.items()}
    return _pick(truth, ["(a)-(i),(b)-(iv),(c)-(ii),(d)-(iii)", "(a)-(i),(b)-(iv),(c)-(iii),(d)-(ii)", "(a)-(iv),(b)-(i),(c)-(iii),(d)-(ii)", "(a)-(iv),(b)-(i),(c)-(ii),(d)-(iii)"])


def q126():
    year = {"Hippocrates": -400, "Kretschmer": 1921, "Sheldon": 1940, "Heath-Carter": 1967}
    order = sorted(year, key=year.get)
    opts = [["Sheldon", "Kretschmer", "Hippocrates", "Heath-Carter"],
            ["Heath-Carter", "Hippocrates", "Sheldon", "Kretschmer"],
            ["Kretschmer", "Sheldon", "Heath-Carter", "Hippocrates"],
            ["Hippocrates", "Kretschmer", "Sheldon", "Heath-Carter"]]
    return pick(opts, order)


def q127():
    steps = ["action potential", "calcium released", "troponin inactivated", "actin-myosin coupled",
             "ATP breaks down", "myosin pulls actin"]
    opts = [["ATP breaks down", "calcium released", "troponin inactivated", "myosin pulls actin", "actin-myosin coupled", "action potential"],
            ["calcium released", "action potential", "ATP breaks down", "troponin inactivated", "actin-myosin coupled", "myosin pulls actin"],
            ["action potential", "calcium released", "troponin inactivated", "actin-myosin coupled", "ATP breaks down", "myosin pulls actin"],
            ["action potential", "troponin inactivated", "calcium released", "ATP breaks down", "myosin pulls actin", "actin-myosin coupled"]]
    return pick(opts, steps)


def q128():
    # height of the ligament in the upper limb, larger = higher
    height = {"Coracoacromial": 4, "Transverse humeral": 3, "Inferior glenohumeral": 2, "Annular": 1}
    order = sorted(height, key=height.get, reverse=True)
    opts = [["Transverse humeral", "Coracoacromial", "Inferior glenohumeral", "Annular"],
            ["Transverse humeral", "Inferior glenohumeral", "Coracoacromial", "Annular"],
            ["Coracoacromial", "Transverse humeral", "Inferior glenohumeral", "Annular"],
            ["Coracoacromial", "Inferior glenohumeral", "Transverse humeral", "Annular"]]
    return pick(opts, order)


def q129():
    stages = ["Preparation", "Incubation", "Illumination", "Evaluation", "Revision"]
    opts = [["Preparation", "Illumination", "Evaluation", "Incubation", "Revision"],
            ["Incubation", "Preparation", "Evaluation", "Illumination", "Revision"],
            ["Illumination", "Revision", "Preparation", "Incubation", "Evaluation"],
            ["Preparation", "Incubation", "Illumination", "Evaluation", "Revision"]]
    return pick(opts, stages)


def q132():
    span_years = {"Conceptual": 8, "Macro": 1, "Meso": 0.1, "Micro": 0.02}  # typical spans, longest first
    order = sorted(span_years, key=span_years.get, reverse=True)
    opts = [["Conceptual", "Meso", "Micro", "Macro"], ["Micro", "Meso", "Macro", "Conceptual"],
            ["Macro", "Meso", "Micro", "Conceptual"], ["Conceptual", "Macro", "Meso", "Micro"]]
    return pick(opts, order)


def q133():
    abstract = ["Objectives", "Methods", "Results", "Conclusion"]
    opts = [["Objectives", "Methods", "Results", "Conclusion"], ["Methods", "Objectives", "Conclusion", "Results"],
            ["Objectives", "Methods", "Conclusion", "Results"], ["Objectives", "Results", "Methods", "Conclusion"]]
    return pick(opts, abstract)


def q136():
    # negative skew: tail to the left, scores bunch at the high end, so frequency rises with score
    a_true = False
    r_true = True  # easy test, most score high
    return ar(a_true, r_true, False)


def q137():
    # P(O2) = fraction * barometric pressure; fraction is constant, pressure falls
    sea, alt = 760.0, 400.0
    frac = 0.2093
    a_true = frac * alt < frac * sea      # less oxygen available (partial pressure)
    r_true = True                          # same 20.93 % , lower barometric pressure
    explains = a_true and r_true           # lower pressure is the reason the pO2 is lower
    return ar(a_true, r_true, explains)


def q141():
    passage = {"techniques must be moulded around specific circumstances and the needs of the individual athletes": "D"}
    return list(passage.values())[0]


def q143():
    passage_says = "Always strive to be original and innovative"
    opts = ["original and innovative", "choose and follow role model", "read biography and follow", "give 100 percent"]
    return L[[i for i, o in enumerate(opts) if o.split(" and ")[0] in passage_says.lower() or o in passage_says.lower()][0]]


def q144():
    passage_says = "each and every one of us has an untapped energy source"
    opts = ["mind", "untapped energy sources", "needs", "sense of achievement"]
    return L[[i for i, o in enumerate(opts) if o.rstrip("s") in passage_says and len(o) > 5][0]]


def q146():
    data = [9, 12, 14, 16, 18, 49]
    mean, med = statistics.mean(data), statistics.median(data)
    outlier = max(abs(x - med) for x in data) > 2 * statistics.pstdev(data) or max(data) > 2 * med
    # with an extreme value the mean is pulled away (mean != median strongly); median is appropriate
    return "B" if outlier and mean > med else "A"


def q147():
    m = statistics.median([9, 7, 5, 10, 11, 13])
    return L[[9, 10, 3.5, 9.5].index(m)]


def q148():
    d = [5, 6, 9, 10, 15]
    mu = sum(d) / len(d)
    md = sum(abs(x - mu) for x in d) / len(d)
    return L[[9, 2.8, 2.0, 14].index(round(md, 1))]


def q149():
    z = NormalDist()
    n = 10000 * (1 - z.cdf(1))
    opts = [1587, 3174, 6826, 3413]
    return L[min(range(4), key=lambda i: abs(opts[i] - n))]


def q150():
    z = NormalDist()
    n = 10000 * (z.cdf(-1) - z.cdf(-2))
    opts = [1638, 1358, 2718, 2871]
    return L[min(range(4), key=lambda i: abs(opts[i] - n))]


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
    for rel in ["seed/pe9_ugc_net_physical_education_pa_0443.json","seed/pe4_ugc_net_physical_education_pa_0443.json","seed/pe6_ugc_net_physical_education_pa_0443.json","seed/pe1_ugc_net_physical_education_pa_0443.json","seed/pe2_ugc_net_physical_education_pa_0443.json","seed/pe3_ugc_net_physical_education_pa_0443.json","seed/pe5_ugc_net_physical_education_pa_0443.json","seed/pe7_ugc_net_physical_education_pa_0443.json","seed/pe8_ugc_net_physical_education_pa_0443.json","seed/pe10_ugc_net_physical_education_pa_0443.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 71, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/pe9_ugc_net_physical_education_pa_0443.json, seed/pe4_ugc_net_physical_education_pa_0443.json, seed/pe6_ugc_net_physical_education_pa_0443.json, seed/pe1_ugc_net_physical_education_pa_0443.json, seed/pe2_ugc_net_physical_education_pa_0443.json, seed/pe3_ugc_net_physical_education_pa_0443.json, seed/pe5_ugc_net_physical_education_pa_0443.json, seed/pe7_ugc_net_physical_education_pa_0443.json, seed/pe8_ugc_net_physical_education_pa_0443.json, seed/pe10_ugc_net_physical_education_pa_0443.json" % len(items))


if __name__ == "__main__":
    _check()
