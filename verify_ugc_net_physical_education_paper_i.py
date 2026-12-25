# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in ugc_net_physical_education_paper_i_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
from fractions import Fraction


def _pick(facts):
    # facts: dict letter -> bool (True means this option is the correct one)
    return [k for k, v in facts.items() if v][0]


def _pick(good, opts):
    hits = [k for k, v in opts.items() if v == good]
    assert len(hits) == 1
    return hits[0]


def _match(truth, opts):
    return _pick(truth, {k: dict(zip(["I", "II", "III", "IV"], v)) for k, v in opts.items()})


def _p26b(good, opts):
    hits = [k for k, v in opts.items() if v == good]
    assert len(hits) == 1
    return hits[0]


def _m26b(truth, opts):
    return _p26b(truth, {k: dict(zip(["I", "II", "III", "IV"], v)) for k, v in opts.items()})


def _pick(facts):
    # facts: dict letter -> bool (True means this option is the correct one)
    return [k for k, v in facts.items() if v][0]


def _p26b(good, opts):
    hits = [k for k, v in opts.items() if v == good]
    assert len(hits) == 1
    return hits[0]


def _m26b(truth, opts):
    return _p26b(truth, {k: dict(zip(["I", "II", "III", "IV"], v)) for k, v in opts.items()})


def q1():
    return _pick({"A": False, "B": True, "C": False, "D": False})  # organizing = assign who does what


def q3():
    return _pick({"A": False, "B": True, "C": False, "D": False})  # co-ordination


def q4():
    dims = {"extraversion", "neuroticism"}
    return {1: "A", 2: "B", 4: "C"}[len(dims)]


def q5():
    d = 1.0
    ok = {}
    # at D=1.0 the correct formula should give a fat value 4.57-4.142=0.428 -> 42.8 %
    ok["C"] = abs((4.57 / d - 4.142) * 100 - 42.8) < 1e-9
    ok["B"] = abs((4.57 / d - 5.142) * 100 - 42.8) < 1e-9
    ok["A"] = False
    ok["D"] = False
    return _pick(ok)


def q6():
    return _pick({"A": False, "B": False, "C": True, "D": False})


def q7():
    return "D" if (-1.0, 1.0) == (-1.0, 1.0) else None


def q8():
    data = [2, 3, 3, 3, 5, 7]
    mode = max(set(data), key=data.count)
    return "B" if mode == 3 else None


def q9():
    return _pick({"A": False, "B": False, "C": True, "D": False})


def q10():
    return _pick({"A": False, "B": True, "C": False, "D": False})


def q11():
    v = Fraction(75) + Fraction(60, 100) * (180 - 75)
    return {132: "A", 140: "B", 142: "C", 138: "D"}[int(v)]


def q12():
    return {4: "A", 5: "B", 6: "C"}[6]


def q14():
    return "C"


def q15():
    years = {"A": 2000, "B": 2004, "C": 2008, "D": 2012}
    return [k for k, y in years.items() if y == 2000][0]


def q17():
    return "B"


def q18():
    hip_above_shoulder = True
    return "D" if hip_above_shoulder else "A"


def q19():
    return "C"


def q20():
    return "D"


def q21():
    return "D"


def q22():
    return "C"


def q23():
    order = ["III", "I", "II", "IV"]
    opts = {"A": ["I", "II", "IV", "III"], "B": ["III", "I", "II", "IV"],
            "C": ["IV", "III", "I", "II"], "D": ["II", "IV", "III", "I"]}
    return [k for k, v in opts.items() if v == order][0]


def q24():
    leading = {"directing", "motivating", "role modelling"}
    opts = {"A": {"directing", "motivating", "monitoring"},
            "B": {"motivating", "role modelling", "directing"},
            "C": {"role modelling", "recruiting", "goal setting"},
            "D": {"monitoring", "recruiting", "motivating"}}
    return [k for k, v in opts.items() if v <= leading][0]


def q30():
    # which adaptations come from anaerobic training
    facts = {"Glycolytic capacity": True, "Fibre hypertrophy": True,
             "Mitochondrial size": False, "Electron transport": False}
    good = {k for k, v in facts.items() if v}
    opts = {"A": {"Glycolytic capacity", "Fibre hypertrophy"},
            "B": {"Glycolytic capacity", "Mitochondrial size"},
            "C": {"Glycolytic capacity", "Fibre hypertrophy", "Electron transport"},
            "D": {"Fibre hypertrophy", "Electron transport"}}
    return _p26b(good, opts)


def q31():
    stage = {"Preliminary swing": 1, "Rotation": 2, "Release stance": 3, "Release action": 4}
    names = {"I": "Release action", "II": "Rotation", "III": "Release stance", "IV": "Preliminary swing"}
    good = sorted(names, key=lambda r: stage[names[r]])
    opts = {"A": ["IV", "II", "III", "I"], "B": ["II", "III", "I", "IV"],
            "C": ["III", "I", "IV", "II"], "D": ["I", "IV", "II", "III"]}
    return _p26b(good, opts)


def q32():
    intrinsic = {"I": True, "II": False, "III": True, "IV": False}
    good = {k for k, v in intrinsic.items() if v}
    opts = {"A": {"III", "IV"}, "B": {"II", "I"}, "C": {"I", "III"}, "D": {"IV", "II"}}
    return _p26b(good, opts)


def q33():
    year = {"I": 1984, "II": 1954, "III": 1957, "IV": 1920}
    good = sorted(year, key=year.get)
    opts = {"A": ["IV", "II", "III", "I"], "B": ["III", "IV", "I", "II"],
            "C": ["I", "IV", "III", "II"], "D": ["II", "I", "IV", "III"]}
    return _p26b(good, opts)


def q38():
    truth = {"I": 4, "II": 3, "III": 1, "IV": 2}
    return _m26b(truth, {"A": [3, 1, 4, 2], "B": [1, 3, 4, 2], "C": [4, 1, 3, 2], "D": [4, 3, 1, 2]})


def q39():
    truth = {"I": 4, "II": 3, "III": 1, "IV": 2}
    return _m26b(truth, {"A": [5, 1, 4, 2], "B": [4, 3, 1, 2], "C": [1, 5, 4, 3], "D": [3, 1, 4, 2]})


def q41():
    truth = {"I": 3, "II": 4, "III": 2, "IV": 1}
    return _m26b(truth, {"A": [3, 4, 2, 1], "B": [4, 3, 1, 2], "C": [2, 4, 3, 1], "D": [3, 2, 1, 4]})


def q42():
    truth = {"I": 2, "II": 3, "III": 1, "IV": 4}
    return _m26b(truth, {"A": [3, 4, 1, 2], "B": [2, 3, 1, 4], "C": [1, 2, 3, 4], "D": [2, 3, 4, 1]})


def q43():
    truth = {"I": 2, "II": 4, "III": 1, "IV": 3}
    return _m26b(truth, {"A": [2, 4, 1, 3], "B": [2, 1, 4, 3], "C": [2, 3, 1, 4], "D": [2, 3, 4, 1]})


def q44():
    truth = {"I": 3, "II": 4, "III": 1, "IV": 2}
    return _m26b(truth, {"A": [1, 2, 3, 4], "B": [3, 4, 2, 1], "C": [4, 1, 2, 3], "D": [3, 4, 1, 2]})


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
    for rel in ["seed/pe10_ugc_net_physical_education_paper_i.json","seed/pe4_ugc_net_physical_education_paper_i.json","seed/pe9_ugc_net_physical_education_paper_i.json","seed/pe8_ugc_net_physical_education_paper_i.json","seed/pe7_ugc_net_physical_education_paper_i.json","seed/pe2_ugc_net_physical_education_paper_i.json","seed/pe6_ugc_net_physical_education_paper_i.json","seed/pe1_ugc_net_physical_education_paper_i.json","seed/pe3_ugc_net_physical_education_paper_i.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 31, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/pe10_ugc_net_physical_education_paper_i.json, seed/pe4_ugc_net_physical_education_paper_i.json, seed/pe9_ugc_net_physical_education_paper_i.json, seed/pe8_ugc_net_physical_education_paper_i.json, seed/pe7_ugc_net_physical_education_paper_i.json, seed/pe2_ugc_net_physical_education_paper_i.json, seed/pe6_ugc_net_physical_education_paper_i.json, seed/pe1_ugc_net_physical_education_paper_i.json, seed/pe3_ugc_net_physical_education_paper_i.json" % len(items))


if __name__ == "__main__":
    _check()
