#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for official-t3 (Indian statisticians), seed/lesson_10a3.json. Every fact is quote-checked
against the lesson's own text. Method: docs/VISUALS.md."""
import sys
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_os_util import checker

SEED = "seed/lesson_10a3.json"
q = checker(SEED)
VIS = {}

# s1 body[1], body[2] and s2, s3, s6: the five names, their dates and where they worked
q("Four of them worked at the same institute in Calcutta, founded by the fifth", "Bose and Roy arrived in the 1930s, Rao in the 1940s",
  "Sukhatme is the exception that completes the picture",
  "Prasanta Chandra Mahalanobis, 29 June 1893 – 28 June 1972", "founding meeting 17 December 1931",
  "R. C. Bose, 1901–1987", "Invited to the ISI by Mahalanobis in December 1932", "He later headed the Department of Statistics at Calcutta University and then moved to the United States",
  "S. N. Roy, 1906–1964", "later moved to the University of North Carolina at Chapel Hill",
  "P. V. Sukhatme, 1911–1997", "From 1952 to 1970 he directed the Statistics Division of the Food and Agriculture Organization in Rome",
  "Calyampudi Radhakrishna Rao, 10 September 1920 – 22 August 2023, died at 102", "He joined the Indian Statistical Institute in the 1940s")
rows = [["1893–1972", "founded 1931", "—"], ["1901–1987", "Dec 1932", "US"], ["1906–1964", "1930s", "Chapel Hill"],
        ["1911–1997", "not at ISI", "FAO, Rome"], ["1920–2023", "1940s", "—"]]
assert all(len(c) <= 12 for rw in rows for c in rw)
# the lesson's own arithmetic: Mahalanobis died a day before his 79th birthday; Rao at 102
assert 1972 - 1893 == 79 and 2023 - 1920 - 1 == 102
VIS["s1"] = [plotgrid("five-names", "The five named statisticians: when they lived, when they met the ISI, where they went",
    "A table of five statisticians. Mahalanobis, 1893 to 1972, founded the Indian Statistical Institute in 1931. Bose, 1901 to 1987, joined in December 1932 and later moved to the United States. "
    "Roy, 1906 to 1964, arrived in the 1930s and later went to Chapel Hill. Sukhatme, 1911 to 1997, was not at the ISI and worked at the FAO in Rome. Rao, 1920 to 2023, joined in the 1940s.",
    rows, at=2, rowh=["P. C. Mahalanobis", "R. C. Bose", "S. N. Roy", "P. V. Sukhatme", "C. R. Rao"],
    colh=["Lived", "Joined the ISI", "Later"],
    caption="Four of the five were at the Calcutta institute, one after another; Sukhatme is the exception. A dash means the lesson does not say.")]
# 'not at ISI' for Sukhatme rests on the lesson naming Delhi and the FAO and calling him the exception
q("he worked on agricultural statistics in Delhi and then at the Food and Agriculture Organization in Rome")

# s3: Rao's results, and the two Raos
q("The Cramér–Rao bound, which he derived independently of Harald Cramér; the Rao–Blackwell theorem; Rao's score test, the third of the classical trio with the likelihood ratio and Wald tests; orthogonal arrays, which became central to industrial experimentation; and the Rao distance and the Fisher–Rao framework, which founded information geometry",
  "Three of these — the Cramér–Rao bound, Rao–Blackwell and the score test — are taught in Unit IV and Unit V as pure technique",
  "C. R. Rao the statistician is not V. K. R. V. Rao the economist, who sat on the National Income Committee of 1949 with Mahalanobis and Gadgil",
  "took his doctorate at Cambridge under R. A. Fisher")
VIS["s3"] = [
  compare("rao-results", "What carries C. R. Rao's name",
    "Two columns: the three results taught in the estimation and testing units as technique, which are the Cramér–Rao bound, the Rao–Blackwell theorem and Rao's score test; "
    "and the other results named after him, orthogonal arrays, the Rao distance and the Fisher–Rao framework.",
    [("Already met as technique (Units IV and V)", "ac", ["Cramér–Rao bound", "Rao–Blackwell theorem", "Rao's score test"]),
     ("Named after him as well", "ok", ["orthogonal arrays, central to industrial experimentation", "Rao distance", "Fisher–Rao framework, which founded information geometry"])],
    at=1, caption="Three of these are in earlier units as pure technique. A question in this unit asks only who they belong to."),
  compare("two-raos", "Two Raos: do not swap them",
    "Two columns. C. R. Rao the statistician, 1920 to 2023, doctorate at Cambridge under R. A. Fisher. V. K. R. V. Rao the economist, who sat on the National Income Committee of 1949 with Mahalanobis and Gadgil.",
    [("C. R. Rao, statistician", "ac", ["10 September 1920 – 22 August 2023", "doctorate at Cambridge under R. A. Fisher", "Cramér–Rao bound, Rao–Blackwell theorem, score test"]),
     ("V. K. R. V. Rao, economist", "och", ["sat on the National Income Committee of 1949", "with Mahalanobis and Gadgil"])],
    at=4, caption="Both appear in this module. The statistician carries the results; the economist sat on the 1949 committee.")]

# s6 blocks[5]: who is paired with whom
q("Bose with Nair (PBIBD), Mesner (algebra), Shrikhande and Parker (Euler), Ray-Chaudhuri (codes). Sukhatme with Panse (Statistical Methods for Agricultural Workers) and Margen (the nutrition hypothesis)",
  "With K. R. Nair he introduced partially balanced incomplete block designs in 1939",
  "With D. M. Mesner he developed association schemes and the algebra now called the Bose–Mesner algebra, in 1959",
  "With D. K. Ray-Chaudhuri he gave the BCH family of error-correcting codes",
  "The work appeared in 1959–60 and the three became known as Euler's spoilers",
  "the Sukhatme–Margen hypothesis, that the body adapts its efficiency at low intakes")
rows = [["Bose", "PBIBD", "1939"], ["Bose", "algebra", "1959"], ["Bose", "BCH codes", "—"],
        ["Bose", "Euler", "1959–60"], ["Sukhatme", "ag. methods", "—"], ["Sukhatme", "nutrition", "—"]]
assert all(len(c) <= 12 for rw in rows for c in rw)
VIS["s6"] = [plotgrid("who-with-whom", "The pairings the matching question will mix",
    "A table of six partnerships. Bose with Nair: partially balanced incomplete block designs, 1939. Bose with Mesner: the Bose–Mesner algebra, 1959. Bose with Ray-Chaudhuri: BCH codes. "
    "Bose with Shrikhande and Parker: the Euler disproof, 1959 to 1960. Sukhatme with Panse: Statistical Methods for Agricultural Workers. Sukhatme with Margen: the nutrition hypothesis.",
    rows, at=5, rowh=["with K. R. Nair", "with D. M. Mesner", "with D. K. Ray-Chaudhuri", "with Shrikhande and Parker", "with Panse", "with Margen"],
    colh=["Who", "Result", "Year"],
    caption="Learn it by row: every partner on the left belongs to one of two names. Four rows are Bose's and two are Sukhatme's. A dash means the lesson gives no year.")]

# s7: the others, and the institutional facts
q("D. Basu — Basu's theorem, on the independence of a complete sufficient statistic from any ancillary statistic",
  "A. Bhattacharyya — the Bhattacharyya bound, a refinement of Cramér–Rao, and the Bhattacharyya distance between distributions",
  "K. R. Nair, Bose's co-author on partially balanced designs", "S. S. Shrikhande, 1917–2020, of the Euler disproof, after whom the Shrikhande graph is named",
  "The geneticist J. B. S. Haldane spent his later career at the ISI",
  "The ISI was declared an Institute of National Importance by an Act of Parliament in 1959, and it awards its own degrees",
  "National Statistics Day is 29 June, Mahalanobis's birthday; it was designated by Gazette notification dated 5 June 2007 and has been observed annually since 2007",
  "The International Statistical Institute is a different body altogether — an international learned society, not Indian")
VIS["s7"] = [compare("the-others", "The names the syllabus leaves open, grouped",
    "Three columns. Named results: Basu's theorem and the Bhattacharyya bound and distance. Design theory and beyond: Nair, Shrikhande and Haldane. "
    "Institutional facts: the ISI Act of 1959, its own degrees, National Statistics Day on 29 June, and the International Statistical Institute, which is a different body.",
    [("Named results", "ac", ["D. Basu: Basu's theorem", "A. Bhattacharyya: the Bhattacharyya bound and the Bhattacharyya distance", "both in the same Calcutta school"]),
     ("Design theory and beyond", "ok", ["K. R. Nair: Bose's co-author on partially balanced designs", "S. S. Shrikhande (1917–2020): the Euler disproof; the Shrikhande graph", "J. B. S. Haldane: later career at the ISI"]),
     ("Institutional facts", "och", ["ISI: Institute of National Importance by an Act of Parliament, 1959; awards its own degrees", "National Statistics Day: 29 June, notified 5 June 2007", "the International Statistical Institute is not Indian"])],
    at=2, caption="For these names the result and the name are enough. The last column holds the deliberate trap: two institutes with the same initials.")]

write(SEED, VIS, "1.10", "visuals added: five-names table, Rao results and two-Raos compares, who-with-whom table, other-names compare; every fact quote-checked against the lesson text.")
