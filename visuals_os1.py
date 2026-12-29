#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for official-t1 (MoSPI, NSO, NSC), seed/lesson_10a1.json. Every fact is quote-checked against the
lesson's own text; nothing comes from outside it. Method: docs/VISUALS.md."""
import sys
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_os_util import checker

SEED = "seed/lesson_10a1.json"
q = checker(SEED)
VIS = {}

# s2 blocks[1]: the three sub-wings of the statistics wing, with what each holds
q("It carries three sub-wings, each headed by a Director General",
   "Central Statistics (economic statistics, national accounts, social statistics, price statistics)",
   "National Sample Survey (household surveys, enterprise surveys, field operations, coordination and quality control)",
   "Data Governance (capacity development, international cooperation, administrative statistics, data informatics, the subordinate statistical service)")
# s2 blocks[2]: the two divisions of the programme implementation wing, with their numbers
q("monitors eleven key infrastructure sectors and every central sector project costing ₹150 crore or more",
   "each MP has ₹5 crore a year for works recommended in the constituency",
   "administered end to end through the eSAKSHI portal since April 2023",
   "The Twenty Point Programme is also monitored from this wing")
VIS["s2"] = [
  compare("nso-subwings", "The statistics wing: three sub-wings, three jobs",
    "Three columns for the three sub-wings of the statistics wing, the National Statistics Office, each headed by a Director General: "
    "Central Statistics, National Sample Survey, and Data Governance, with the work the lesson lists under each.",
    [("Central Statistics", "ac", ["economic statistics", "national accounts", "social statistics", "price statistics"]),
     ("National Sample Survey", "ok", ["household surveys", "enterprise surveys", "field operations", "coordination and quality control"]),
     ("Data Governance", "och", ["capacity development", "international cooperation", "administrative statistics", "data informatics", "the subordinate statistical service"])],
    at=1, caption="Each sub-wing is headed by a Director General. Price statistics, which produce the index in the headline, sit under Central Statistics; the field work sits under the National Sample Survey.")]

# s3 blocks[4]: dates in order, with the body each belongs to
q("1950 — the first National Sample Survey", "1951 — the Central Statistical Organisation", "2019 — the merger into the NSO",
   "On 23 May 2019 the CSO and the NSSO were merged into a single National Statistics Office under MoSPI",
   "The NSS directorate was placed under the Cabinet Secretariat in 1957",
   "became an independent ministry on 15 October 1999",
   "The survey came first (1950), the national accounts office second (1951)", "the ministry (1999) is younger than both by half a century")
assert 1999 - 1950 == 49 and 1999 - 1951 == 48          # "by half a century": about fifty years
rows = [["1950", "NSS", "first survey"], ["1951", "CSO", "accounts"], ["1957", "NSS", "Cabinet Secy"],
        ["1999", "MoSPI", "15 October"], ["2019", "NSO", "CSO + NSSO"]]
assert all(len(c) <= 12 for rw in rows for c in rw)
VIS["s3"] = [plotgrid("dates-in-order", "The dates in order: survey, accounts, ministry, merger",
    "A table of five rows in date order with columns year, body and event: 1950 the National Sample Survey, 1951 the Central Statistical "
    "Organisation for national accounts, 1957 the NSS directorate placed under the Cabinet Secretariat, 1999 MoSPI as an independent ministry on 15 October, "
    "and 2019 the merger into the National Statistics Office on 23 May.",
    rows, at=4, colh=["Year", "Body", "What"],
    caption="Read down the first column and the trap disappears: the survey (1950) comes before the national accounts office (1951), and the ministry (1999) comes half a century after both.")]

# s5 blocks[1]: the seats of the commission
q("A part-time Chairperson and four part-time Members", "one ex-officio Member (the CEO of NITI Aayog)",
   "as Secretary to the Commission", "Five appointed seats plus one ex-officio, with the CSI as Secretary")
assert 1 + 4 == 5 and 5 + 1 == 6
VIS["s5"] = [
  anatomy("nsc-seats", "Counting the seats of the National Statistical Commission",
    "The seats of the commission added up: one part-time Chairperson and four part-time Members make five appointed seats; one ex-officio Member, "
    "the CEO of NITI Aayog, makes six; the Chief Statistician of India sits as Secretary and is counted separately.",
    [("1", "part-time Chairperson", "ac"), ("+", None, None), ("4", "part-time Members", "ac"), ("=", None, None),
     ("5", "appointed seats", "ok"), ("+", None, None), ("1", "ex-officio Member: CEO of NITI Aayog", "och"),
     ("=", None, None), ("6", "seats, plus the Secretary (Chief Statistician of India)", "dim")], at=1,
    caption="The Chief Statistician of India is Secretary to the Commission and also Secretary to the Government of India in MoSPI. The Secretary is not one of the six."),
  compare("body-origins", "Three ways a body comes into being, and where the NSC sits",
    "Three columns: constitutional bodies named in the Constitution, such as the Election Commission and the CAG; statutory bodies created by an Act, "
    "such as SEBI and the UGC; and executive bodies created by a government resolution, which is where the National Statistical Commission sits.",
    [("Constitutional", "dim", ["named in the Constitution", "examples: the Election Commission, the CAG"]),
     ("Statutory", "och", ["created by an Act", "examples: the SEBI, the UGC", "powers come from that Act"]),
     ("Executive (non-statutory)", "ac", ["created by a government resolution or order", "the government can amend it at will", "the NSC: resolution of 1 June 2005, in effect 2006"])],
    at=3, caption="The NSC is in the third column, so it has no statutory powers over the agencies it advises.")]
q("a constitutional body is named in the Constitution (the Election Commission, the CAG)",
  "a statutory body is created by an Act (the SEBI, the UGC)",
  "an executive or non-statutory body is created by a government resolution or order, which the government can amend at will",
  "The government acted on it by a resolution dated 1 June 2005, and the National Statistical Commission came into effect in 2006",
  "It is an executive body created by resolution, not an Act, so it has no statutory powers over the agencies it advises")

# s7 blocks[1]: the base-year revisions
q("The new CPI series, base year 2024, was released on 12 February 2026", "The new GDP series, base year 2022-23, was released on 27 February 2026",
  "the first monthly index release on base 2022-23 followed on 1 June 2026",
  "The series they replaced were on 2011-12 for GDP and IIP and 2012 for the CPI")
q("The CPI (Rural, Urban and Combined) is compiled by the NSO", "The CPI for Industrial Workers is compiled by the Labour Bureau, a different body under a different ministry",
  "The Wholesale Price Index belongs to the Office of the Economic Adviser in the Ministry of Commerce and Industry", "Three price indices, three owners")
rows = [["CPI", "2012", "2024", "12 Feb 2026"], ["GDP", "2011-12", "2022-23", "27 Feb 2026"], ["IIP", "2011-12", "2022-23", "1 Jun 2026"]]
assert all(len(c) <= 12 for rw in rows for c in rw)
VIS["s7"] = [
  plotgrid("rebase-table", "The 2026 base revision: old base, new base, first release",
    "A table of three headline series with columns old base, new base and release date: the CPI moved from 2012 to 2024 and was released on 12 February 2026; "
    "GDP moved from 2011-12 to 2022-23 on 27 February 2026; the IIP moved from 2011-12 to 2022-23, with its first monthly release on 1 June 2026.",
    rows, at=1, colh=["Series", "Old base", "New base", "First release"],
    caption="Only the CPI moved to a calendar year (2024). GDP and IIP both moved to 2022-23. For the IIP the date is the first monthly index on the new base."),
  compare("three-owners", "Three price indices, three owners",
    "Three columns, one per index: the CPI (Rural, Urban, Combined) compiled by the NSO; the CPI for Industrial Workers compiled by the Labour Bureau; "
    "and the Wholesale Price Index belonging to the Office of the Economic Adviser in the Ministry of Commerce and Industry.",
    [("CPI (Rural, Urban, Combined)", "ac", ["compiled by the NSO", "under MoSPI"]),
     ("CPI for Industrial Workers", "ok", ["compiled by the Labour Bureau", "a different body under a different ministry"]),
     ("Wholesale Price Index", "och", ["Office of the Economic Adviser", "Ministry of Commerce and Industry"])],
    at=2, caption="Only the first is MoSPI's own. The question is almost always which of the three belongs to whom.")]
# the 1 June release date and the replaced bases are quoted above; the rows repeat them exactly

write(SEED, VIS, "1.11", "visuals added: sub-wing compare, dates table, NSC seat count, body-origins compare, rebase table, index-owners compare; every fact quote-checked against the lesson text.")
