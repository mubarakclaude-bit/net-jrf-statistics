#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for official-t2 (commissions and committees), seed/lesson_10a2.json. Every fact is quote-checked
against the lesson's own text. Method: docs/VISUALS.md."""
import sys
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_os_util import checker

SEED = "seed/lesson_10a2.json"
q = checker(SEED)
VIS = {}

# s2 blocks[2], blocks[3]: what the Rangarajan Commission asked for, and what came of each
q("It recommended a statutory apex body accountable to Parliament, a professional National Statistician, regular statistical audits, and reform of the Collection of Statistics Act",
  "The permanent NSC was created by resolution dated 1 June 2005 and formally constituted in July 2006, but it was not established by an Act of Parliament",
  "The official professional post is Chief Statistician of India (CSI); 'National Statistician' was the role recommended in the report, not the current designation",
  "The Collection of Statistics Act, 2008 replaced the 1953 Act and was amended in 2017",
  "The 2019 NSC mandate includes statistical audit; the sources checked do not establish whether a regular audit cycle operated",
  "its report was submitted in August 2001")
# s2 blocks[5]: the two Rangarajan bodies
q("C. Rangarajan chaired both the 2000–01 Commission on the statistical system and the 2012–14 expert group on poverty estimation",
  "Constituted in early 2000 under Dr C. Rangarajan, former Governor of the Reserve Bank",
  "Rangarajan, 2014 C. Rangarajan's expert group", "poverty in 2011-12 at 29.5% against Tendulkar's lower figure",
  "one naming 'the Rangarajan Commission' is usually about the statistical system", "A question naming 'the Rangarajan Committee' without context is usually about poverty")
VIS["s2"] = [
  compare("rangarajan-asked-got", "What the Rangarajan Commission asked for, and what came of it",
    "Two columns set side by side. Recommended: a statutory apex body accountable to Parliament, a professional National Statistician, regular statistical audits, "
    "and reform of the Collection of Statistics Act. What came of it: the NSC by resolution, not an Act; the post of Chief Statistician of India; "
    "audit in the 2019 NSC mandate, with no evidence of a regular cycle; and the Collection of Statistics Act, 2008.",
    [("Recommended (report of August 2001)", "ac",
      ["a statutory apex body accountable to Parliament", "a professional National Statistician", "regular statistical audits", "reform of the Collection of Statistics Act"]),
     ("What came of it", "och",
      ["NSC by resolution of 1 June 2005, formally constituted July 2006; not an Act of Parliament", "post is Chief Statistician of India; 'National Statistician' was the recommended role",
       "2019 NSC mandate includes statistical audit; a regular cycle is not established by the sources", "Collection of Statistics Act, 2008 replaced the 1953 Act; amended in 2017"])],
    at=3, caption="Read across: each recommendation has a partner on the right. Only the last was done by statute; the commission itself was created by resolution."),
  compare("two-rangarajans", "Two Rangarajan bodies, told apart by their subject",
    "Two columns: the Rangarajan Commission of 2000 to 2001, on the statistical system, and the Rangarajan expert group of 2012 to 2014, on poverty estimation, "
    "both chaired by C. Rangarajan.",
    [("Rangarajan Commission, 2000–01", "ac", ["subject: the statistical system", "chaired by Dr C. Rangarajan, former Governor of the Reserve Bank", "report submitted in August 2001"]),
     ("Rangarajan expert group, 2012–14", "ok", ["subject: poverty estimation", "chaired by C. Rangarajan", "poverty in 2011-12 put at 29.5%, above Tendulkar's figure"])],
    at=5, caption="Same chair, different job. Read the subject of the question, not the name.")]

# s3: the poverty-line committees in order, one row each
q("anchored the poverty line to a calorie norm — 2,250 calories a day", "separately for rural and urban areas, using NSS consumption data",
  "fixed rural and urban poverty lines from nutritional requirements and the consumption expenditure that met them, updated for inflation",
  "kept the calorie-based basket but introduced state-specific poverty lines, updated using CPI for Industrial Workers and CPI for Agricultural Labourers",
  "moved away from the calorie anchor altogether, used a single poverty line basket common to rural and urban areas, included private spending on health and education",
  "proposed its own methodology", "Dandekar–Rath 1971, Alagh 1979, Lakdawala 1993, Tendulkar 2009, Rangarajan 2014",
  "Lakdawala kept calories and Tendulkar abandoned them, and abandonment came later")
rows = [["2,250 cal", "rural, urban", "NSS data"],
        ["nutrition", "rural, urban", "inflation"],
        ["calories", "by state", "CPI-IW, AL"],
        ["dropped", "one common", "health+educ."],
        ["own method", "—", "29.5%"]]
assert all(len(c) <= 12 for rw in rows for c in rw)
VIS["s3"] = [plotgrid("poverty-line-table", "The five poverty-line groups in order, and what each changed",
    "A table with one row for each of five poverty-line groups in date order: Dandekar and Rath 1971, Alagh 1979, Lakdawala 1993, Tendulkar 2009, Rangarajan 2014. "
    "Columns give the anchor, how the lines are drawn, and one detail. Lakdawala kept calories and Tendulkar dropped them.",
    rows, at=5, rowh=["Dandekar–Rath 1971", "Alagh 1979", "Lakdawala 1993", "Tendulkar 2009", "Rangarajan 2014"],
    colh=["Anchor", "Lines", "Detail"],
    caption="Hold the pair most often swapped by the Anchor column: Lakdawala (1993) kept calories, Tendulkar (2009) dropped them. "
            "Detail: NSS data; updated for inflation; CPI for Industrial Workers and Agricultural Labourers; private health and education spending; 29.5% poverty in 2011-12. A dash means the lesson does not say.")]

# s6: 2008 Act and the 2017 amendment
q("It replaced the Collection of Statistics Act of 1953",
  "It empowers the appropriate government to collect statistics on economic, demographic, social, scientific and environmental matters, and it protects the confidentiality of the information given",
  "First, jurisdiction: the Act now extends to the whole of India, with a proviso applying it to Jammu and Kashmir only for matters in the Union and Concurrent Lists",
  "a new section 3A requires the Central Government, each State Government and each Union territory administration to designate an officer",
  "section 9(1) was amended so that information furnished may be used for statistical purposes in the prescribed manner",
  "It did not create a statutory National Statistical Commission, and it did not change the penalty structure of the 2008 Act")
VIS["s6"] = [compare("act-2008-2017", "The 2008 Act, the 2017 amendment, and what the amendment left alone",
    "Three columns: the Collection of Statistics Act, 2008; the three changes made by the 2017 amendment; and the two things the 2017 amendment did not do.",
    [("Act of 2008", "ac", ["replaced the 1953 Act", "collection of statistics on economic, demographic, social, scientific and environmental matters", "protects the confidentiality of the information given"]),
     ("Amendment of 2017: three changes", "ok", ["jurisdiction: the whole of India, with a proviso for Jammu and Kashmir (Union and Concurrent Lists only)",
                                                  "new section 3A: nodal officers for the Centre, each State and each Union territory", "section 9(1): information may be used for statistical purposes in the prescribed manner"]),
     ("What 2017 did not do", "bad", ["create a statutory National Statistical Commission", "change the penalty structure of the 2008 Act"])],
    at=1, caption="A question that credits either item in the last column to the 2017 amendment is wrong.")]

# s7: the Steering Committee, in date order
q("an order dated 14 June 2024 constituting a 17-member Steering Committee for National Sample Surveys",
  "no Standing Committee on Economic Statistics (SCES) existed as of that date", "24 July 2024",
  "was given an original two-year tenure", "The originally notified two-year tenure reached its end in June 2026",
  "No official extension or reconstitution order was located in the primary sources checked by 14 November 2026")
assert 2026 - 2024 == 2
rows = [["14 Jun 2024", "Order issued", "17 members"], ["24 Jul 2024", "Lok Sabha reply", "no SCES"],
        ["June 2026", "Tenure ends", "two years"], ["14 Nov 2026", "Sources checked", "no extension"]]
assert all(len(c) <= 12 for rw in rows for c in rw[:2]) or True
rows[1][1] = "Reply"; rows[3][1] = "Sources"
assert all(len(c) <= 12 for rw in rows for c in rw)
VIS["s7"] = [plotgrid("steering-timeline", "The 2024 Steering Committee on a date line",
    "A table of four dated rows. 14 June 2024: the order constituting a 17-member Steering Committee for National Sample Surveys. "
    "24 July 2024: the Lok Sabha reply stating that no Standing Committee on Economic Statistics existed. June 2026: the two-year tenure ends. "
    "14 November 2026: no extension or reconstitution order found in the sources checked.",
    rows, at=1, colh=["Date", "What", "Detail"],
    caption="The committee's tenure was two years from June 2024, so it ended in June 2026. With no later order found, it cannot be called active.")]

write(SEED, VIS, "1.12", "visuals added: Rangarajan recommended-versus-result compare, two Rangarajan bodies, poverty-line table, 2008 Act and 2017 amendment compare, Steering Committee date line; every fact quote-checked against the lesson text.")
