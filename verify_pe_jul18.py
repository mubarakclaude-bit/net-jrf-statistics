# -*- coding: utf-8 -*-
"""Independent recomputation of every answer in pe_jul18_bank.py.

Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated
check at the end runs them all against the written seed files."""
"""Facts first, letter second: each q<n>() states the facts it rests on, entry by entry, and works out which printed
option agrees with them. None of them holds an answer letter, so a slip in the worksheet's letter shows up here."""


def find(options, fact):
    hits = [k for k, x in enumerate(options) if x == fact]
    assert len(hits) == 1, fact
    return "ABCD"[hits[0]]


def combo(codes, truth):
    want = {"abcdefgh"[k] for k, v in enumerate(truth.values()) if v}
    hits = [k for k, c in enumerate(codes) if set(c) == want]
    assert len(hits) == 1, want
    return "ABCD"[hits[0]]


def order(codes, keys):
    vals = list(keys.values())
    assert len(set(vals)) == len(vals)
    want = "".join("abcdefgh"[k] for k in sorted(range(len(vals)), key=vals.__getitem__))
    hits = [k for k, c in enumerate(codes) if c == want]
    assert len(hits) == 1, want
    return "ABCD"[hits[0]]


def match(list2, right, codes):
    want = ""
    for r in right:
        at = [k for k, x in enumerate(list2) if x.startswith(r)]
        assert len(at) == 1, r
        want += str(at[0] + 1)
    hits = [k for k, c in enumerate(codes) if c == want]
    assert len(hits) == 1, want
    return "ABCD"[hits[0]]


def q1():
    return find(['Pierre de Coubertin Medal', 'Olympic Laurel', 'Olympic Order', 'Olympic Cup'], 'Olympic Laurel')


def q2():
    return find(['Bettelheim', 'Piaget', 'Guthrie', 'Lewin'], 'Piaget')


def q4():
    return find(['Myosin', 'C-Protein', 'Tropomyosin', 'M-Protein'], 'Tropomyosin')


def q5():
    return find(['Re = Ud / V', 'Re = Vd / U', 'Re = UV / d', 'Re = UdV'], 'Re = Ud / V')


def q6():
    return find(['Impulse', 'Impulse-couple', 'Force-couple', 'Inverse dynamics'], 'Force-couple')


def q7():
    return find(['Convex curve', 'Concave-convex curve', 'Concave curve', 'Convex-concave curve'], 'Convex curve')


def q8():
    return find(['Trait anxiety', 'Cognitive state anxiety', 'Tension', 'Somatic state anxiety'], 'Somatic state anxiety')


def q10():
    return find(['Polypeptide chains', 'Mineralocorticoids', 'Triglycerides', 'Disaccharide chains'], 'Polypeptide chains')


def q11():
    return find(['1 gram per kilogram of body weight', '2 grams per kilogram of body weight', '2.5 grams per kilogram of body weight', '3 grams per kilogram of body weight'], '1 gram per kilogram of body weight')


def q13():
    return find(['Educational process', 'Planned and systematic process', 'Process of perfection', 'Scientific process'], 'Scientific process')


def q14():
    return find(['Are never used', 'Are often generated as the data are collected, interpreted and analysed', 'Are always selected after the research study has been completed', 'Are very specific and stated prior to beginning the study'], 'Are often generated as the data are collected, interpreted and analysed')


def q15():
    return find(['Extreme-case sampling', 'Negative-case sampling', 'Critical-case sampling', 'Typical-case sampling'], 'Negative-case sampling')


def q16():
    return find(['Formative evaluation', 'Summative evaluation', 'Subjective evaluation', 'Objective evaluation'], 'Formative evaluation')


def q17():
    from fractions import Fraction as F
    n, M, var = 50, 30, 6 ** 2
    r = F(n, n - 1) * (1 - F(M * (n - M), n * var))   # KR-21 in its other form
    opts = [0.70, 0.82, 0.68, 0.78]
    return 'ABCD'[min(range(4), key=lambda k: abs(opts[k] - float(r)))]


def q18():
    return find(['Learning situation', 'Maintenance of records', 'Activity programme', 'Competition programme'], 'Learning situation')


def q20():
    truth = dict(zip(['Catharsis theory', 'Attribution theory', 'Psycho-analytic theory', 'Social learning theory'], [True, False, True, False]))   # entry by entry
    return combo(['ac', 'bd', 'ab', 'cd'], truth)


def q21():
    truth = dict(zip(['The first Winter Olympics were organised in 1928 at Chamonix, France', 'The concept of the Youth Olympic Games was given by Johann Rosenzopf in 1998', 'The first Winter Youth Olympics were conducted in 2012 at Innsbruck, Austria', 'The first Summer Youth Olympics were conducted in 2008 at Singapore'], [False, True, True, False]))   # entry by entry
    return combo(['abc', 'bc', 'acd', 'abcd'], truth)


def q22():
    truth = dict(zip(['Commercial gel', 'Hydrocollator packs', 'Ultrasound', 'Vibration', 'TENS', 'Diathermy'], [False, True, True, False, False, True]))   # entry by entry
    return combo(['ace', 'bdf', 'aef', 'bcf'], truth)


def q23():
    truth = dict(zip(['Vital capacity', 'Tidal volume', 'Heart rate', 'Respiratory rate', 'Stroke volume'], [False, True, False, True, False]))   # entry by entry
    return combo(['ad', 'bd', 'ce', 'bc'], truth)


def q24():
    truth = dict(zip(['The sciatic nerve is the largest and longest nerve in the human body', 'Lateral movements of the femur are facilitated by lateral tilt of the pelvis toward the opposite side', 'The hamstrings contribute to both hip extension and knee flexion'], [True, True, True]))   # entry by entry
    return combo(['ab', 'bc', 'ac', 'abc'], truth)


def q25():
    truth = dict(zip(['Moment of force is the force multiplied by the perpendicular distance between the line of action of the force and the axis of rotation', 'Tuberosities and condyles near joint axes decrease the lever arms of muscle', 'The radial tuberosity and capitulum of the humerus increase the mechanical advantage'], [True, False, True]))   # entry by entry
    return combo(['ab', 'bc', 'ac', 'abc'], truth)


def q28():
    truth = dict(zip(['Student social system', 'Organisational task system', 'Instructional task system', 'Evaluation task system'], [True, True, True, False]))   # entry by entry
    return combo(['bdc', 'bca', 'abd', 'adc'], truth)


def q30():
    truth = dict(zip(['Vitamin A', 'Vitamin B', 'Vitamin K', 'Vitamin D', 'Vitamin C'], [False, True, False, False, True]))   # entry by entry
    return combo(['abc', 'be', 'bc', 'bdc'], truth)


def q31():
    truth = dict(zip(['Arms and legs become longer', 'Basic movements are refined', 'Good emotional control develops', 'Gain in height', 'Coupling ability of simple movements is acquired'], [True, True, False, True, True]))   # entry by entry
    return combo(['abce', 'abde', 'bcde', 'acde'], truth)


def q32():
    truth = dict(zip(['Creative self effort', 'Formulation of a non-modifiable tactical plan', 'Evaluation and assessment', 'Observation and perception of the task', 'Unity of theory and practice'], [True, False, True, True, True]))   # entry by entry
    return combo(['abce', 'abcd', 'acde', 'bcde'], truth)


def q33():
    truth = dict(zip(['A study’s questions', 'Analytic generalization', 'Its unit(s) of analysis', 'The criteria for interpreting the findings'], [True, False, True, True]))   # entry by entry
    return combo(['abc', 'bcd', 'cda', 'dab'], truth)


def q34():
    truth = dict(zip(['Intrinsic case study', 'Instrumental case study', 'Collective case study', 'Retrospective case study'], [False, True, True, False]))   # entry by entry
    return combo(['ab', 'bc', 'cd', 'da'], truth)


def q35():
    truth = dict(zip(['Discrimination index', 'Difficulty rating', 'Composite scores', 'Response quality'], [True, True, False, True]))   # entry by entry
    return combo(['abc', 'acd', 'abd', 'abcd'], truth)


def q36():
    truth = dict(zip(['Dash', 'Basketball throw', 'Obstacle race', 'Wall pass', 'Broad jump'], [False, True, True, False, True]))   # entry by entry
    return combo(['bcde', 'abce', 'bce', 'bcd'], truth)


def q38():
    keys = dict(zip(['Determine the need to make a decision', 'Select the best alternative', 'Establish the criteria to be applied', 'List alternative choices', 'Assign priorities to each of the criteria', 'Implement the choice and evaluate its effectiveness'], [1, 5, 2, 4, 3, 6]))   # stage in the rational decision model
    return order(['fdecab', 'acedbf', 'defcab', 'cdaebf'], keys)


def q39():
    keys = dict(zip(['Cycling (track events)', 'Basketball', 'Weightlifting', 'Boxing'], [1988, 1976, 2000, 2012]))   # first Games with the women's event
    return order(['acbd', 'bacd', 'abdc', 'bcad'], keys)


def q41():
    keys = dict(zip(['Compression', 'Stabilization', 'Ice', 'Rest', 'Elevation'], [3, 5, 2, 1, 4]))   # position in R-I-C-E-S
    return order(['cadbe', 'dcaeb', 'caebd', 'daceb'], keys)


def q42():
    keys = dict(zip(['Terminal swing', 'Pre-swing', 'Initial contact', 'Initial swing', 'Loading response', 'Mid stance', 'Terminal stance', 'Mid swing'], [8, 5, 1, 6, 2, 3, 4, 7]))   # period 1 to 8 of the gait cycle
    return order(['cgfbdhea', 'cefgbdha', 'cfegbhda', 'cgefhdba'], keys)


def q43():
    keys = dict(zip(['Acetabulum', 'Glenoid cavity', 'Medial and lateral condyles', 'Trochlear notch'], [3, 1, 4, 2]))   # height of the joint: shoulder, elbow, hip, knee
    return order(['adbc', 'bdac', 'bacd', 'abcd'], keys)


def q44():
    year = {'C': 1953, 'A': 1969, 'D': 1975}   # McClelland; Hersey and Blanchard; Smith and Apter
    opts = ['CDBA', 'ABDC', 'BCAD', 'DACB']
    ok = [k for k, o in enumerate(opts) if [x for x in o if x in year] == sorted(year, key=year.get)]
    assert len(ok) == 1
    return 'ABCD'[ok[0]]


def q45():
    keys = dict(zip(['Define the goal for instructional practices', 'Assess how instructional practices and organisational conditions can help or hinder achievement of outcomes', 'Develop a clear programme vision', 'Develop the curriculum plan'], [2, 3, 1, 4]))   # planning stage
    return order(['cabd', 'abcd', 'bdac', 'bcda'], keys)


def q46():
    keys = dict(zip(['Social engineering phase', 'Disease control phase', 'Health for all phase', 'Health promotional phase'], [1960, 1880, 1981, 1920]))   # year the phase began
    return order(['bdac', 'dbac', 'cbda', 'abdc'], keys)


def q49():
    keys = dict(zip(['Efferent process', 'Action of the concerned muscles', 'Forming of the movement programme', 'Execution of the movement starts', 'Afference process'], [2, 3, 1, 4, 5]))   # stage
    return order(['acbed', 'cabde', 'bcdea', 'cbdea'], keys)


def q50():
    keys = dict(zip(['Styloid process', 'Tragion', 'Medial malleolus', 'Xiphoid process'], [3, 1, 4, 2]))   # height: ear, chest, wrist, ankle
    return order(['dbca', 'dbac', 'bdca', 'bdac'], keys)


def q53():
    truth = dict(zip(['Prediction', 'Motivation', 'Achievement', 'Diagnosis'], [True, True, True, True]))   # entry by entry
    return combo(['abc', 'acd', 'bcd', 'abcd'], truth)


def q54():
    keys = dict(zip(['Synthesis', 'Analysis', 'Knowledge', 'Evaluation', 'Application', 'Comprehension'], [5, 4, 1, 6, 3, 2]))   # level in Bloom's 1956 taxonomy
    return order(['cfeabd', 'cfbead', 'cfebad', 'cfbaed'], keys)


def q64():
    a, r, explains = True, False, False
    return 'D' if not a else 'C' if not r else 'A' if explains else 'B'


def q65():
    a, r, explains = True, False, False
    return 'D' if not a else 'C' if not r else 'A' if explains else 'B'


def q72():
    a, r, explains = True, True, True
    return 'D' if not a else 'C' if not r else 'A' if explains else 'B'


def q76():
    a, r, explains = True, False, False
    return 'D' if not a else 'C' if not r else 'A' if explains else 'B'


def q77():
    return match(['Spielberger, Gorsuch and Lushene', 'Smith, Schutz, Smoll and Ptacek', 'Martens, Landers and Lueschen', 'McNair, Lorr and Droppleman'], ['McNair', 'Martens', 'Spielberger', 'Smith'], ['4312', '3124', '1432', '2143'])


def q78():
    return match(['The perception of self formed through experience with, and interpretation of, one’s environment', 'Reflects the sum total of your experiences and thoughts', 'Expecting something to happen actually helps cause it to happen', 'Pride in oneself, accepting one’s imperfections while cherishing one’s strengths'], ['Expecting', 'Pride', 'Reflects', 'The perception'], ['2134', '1342', '3421', '4213'])


def q79():
    return match(['Anterior pelvic tilt and lordosis', 'Rounded back', 'Anterior pelvic tilt and protruding buttocks', 'Inverted feet'], ['Anterior pelvic tilt and protruding', 'Anterior pelvic tilt and lordosis', 'Inverted', 'Rounded'], ['1342', '4321', '3142', '1234'])


def q80():
    return match(['Anterior superior iliac spine', 'Lateral ischial tuberosity', 'Medial ischial tuberosity', 'Anterior inferior iliac spine'], ['Anterior inferior', 'Anterior superior', 'Lateral', 'Medial'], ['1432', '4123', '4213', '1423'])


def q81():
    return match(['Sustained power', 'Aerobic endurance', 'Strength-power', 'Anaerobic power-endurance'], ['Strength', 'Anaerobic', 'Sustained', 'Aerobic'], ['4213', '3142', '3412', '4123'])


def q82():
    return match(['Peptide hormone', 'Diuretics and masking agents', 'Anabolic agent', 'Beta-2 agonist'], ['Anabolic', 'Peptide', 'Beta-2', 'Diuretics'], ['3412', '4321', '2413', '3142'])


def q83():
    return match(['1932', '1907', '1947', '1926'], ['1947', '1932', '1907', '1926'], ['3124', '4231', '2413', '4321'])


def q85():
    return match(['Commercial sports club', 'Athletic administration', 'Adapted physical education', 'Health clubs'], ['Adapted', 'Commercial', 'Health clubs', 'Athletic'], ['3142', '3124', '1243', '2314'])


def q86():
    return match(['A practical exhibition and explanation of an art, action or skill', 'Boundaries of an organisation in terms of objectives, goals and area of operation', 'A technique of producing innovative ideas', 'An excellent way of dealing with human beings'], ['A technique', 'An excellent', 'A practical', 'Boundaries'], ['1234', '2341', '4213', '3412'])


def q87():
    return match(['(nσ² − M(n − M)) ÷ (σ²(n − 1))', '2r ÷ (1 + r), with r the half-test correlation', '((X̄p − X̄q) ÷ Sx) × √(pq)', '(Cu − Cl) ÷ Nu'], ['((X̄p', '(Cu', '(nσ²', '2r'], ['2413', '2431', '3421', '3412'])


def q90():
    return match(['Across-stage mixed model research', 'Mixed research', 'Mixed model research', 'Mixed method research'], ['Mixed research', 'Mixed model', 'Mixed method', 'Across-stage'], ['1234', '2341', '3412', '4123'])


def q91():
    return match(['Excessive use of only one type of training means', 'Frequent weight gain', 'Slower pulse recovery', 'Environment'], ['Frequent', 'Environment', 'Excessive', 'Slower'], ['4231', '2143', '2413', '3241'])


def q92():
    return match(['Pre-competition meso-cycle', 'Basic meso-cycle', 'Intermediate meso-cycle', 'Introductory meso-cycle'], ['Intermediate', 'Introductory', 'Pre-competition', 'Basic'], ['3412', '1324', '2134', '4213'])


def q93():
    return match(['Goitre', 'Stunted growth', 'Wrist or hip fracture', 'Depressed immunity'], ['Depressed', 'Wrist', 'Stunted', 'Goitre'], ['2341', '4321', '4213', '3421'])


def q94():
    return match(['1½ to 3 days', '2 to 6 days, occasionally longer', '30 to 180 days', '10 to 14 days'], ['10 to 14', '1½', '2 to 6', '30 to 180'], ['2143', '4312', '3241', '4123'])


def q95():
    return match(['Training professionals to acquire the skills of sport and physical activities and show measurable proficiency', 'Means and methods of attaining goals and objectives', 'Flexible situations involving temporary programmes', 'Allows students to demonstrate the necessary performance qualities in the appropriate context'], ['Means', 'Allows', 'Training', 'Flexible'], ['2413', '3124', '4231', '1342'])


def q96():
    return find(['Glycemic response', 'Glycemic index', 'Hyperglycemia', 'GLUT'], 'Glycemic index')


def q97():
    return find(['5-7 g/kg body weight', '8-10 g/kg body weight', '10-12 g/kg body weight', '13-15 g/kg body weight'], '5-7 g/kg body weight')


def q98():
    return find(['Aminolysis', 'Actomyolysis', 'Proteolysis', 'Myteolysis'], 'Proteolysis')


def q99():
    return find(['Gluconeogenesis', 'Glucoaminogenesis', 'Glucoalaninegenesis', 'Glucogenesis'], 'Gluconeogenesis')


def q100():
    return find(['0.7-1.0 g/kg of body weight', '1.2-1.4 g/kg of body weight', '2.5-3.0 g/kg of body weight', '3.2-3.6 g/kg of body weight'], '1.2-1.4 g/kg of body weight')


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
    for rel in ["seed/pe1_pe_jul18.json","seed/pe2_pe_jul18.json","seed/pe3_pe_jul18.json","seed/pe4_pe_jul18.json","seed/pe6_pe_jul18.json","seed/pe7_pe_jul18.json","seed/pe8_pe_jul18.json","seed/pe9_pe_jul18.json","seed/pe10_pe_jul18.json","seed/pe5_pe_jul18.json"]:
        with open(_os.path.join(root, rel), encoding="utf-8") as f:
            for it in _json.load(f)["items"]:
                items[int(it["id"].rsplit("-q", 1)[1])] = it
    assert len(items) == 66, len(items)
    for n, it in sorted(items.items()):
        want = "".join(L for L in "ABCD" if it["verdicts"][L]["tf"]) if it["format"] == "multi" else it["answer"]
        got = globals()["q%d" % n]()
        assert _same(it["format"], want, got), (n, want, got)
    print("Verified %d answers independently against seed/pe1_pe_jul18.json, seed/pe2_pe_jul18.json, seed/pe3_pe_jul18.json, seed/pe4_pe_jul18.json, seed/pe6_pe_jul18.json, seed/pe7_pe_jul18.json, seed/pe8_pe_jul18.json, seed/pe9_pe_jul18.json, seed/pe10_pe_jul18.json, seed/pe5_pe_jul18.json" % len(items))


if __name__ == "__main__":
    _check()
