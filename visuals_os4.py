#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for official-t4 (major surveys and indices), seed/lesson_10a4.json. Every fact is quote-checked
against the lesson's own text; every derived number is computed here. Method: docs/VISUALS.md."""
import sys
from decimal import Decimal as D
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_os_util import checker

SEED = "seed/lesson_10a4.json"
q = checker(SEED)
VIS = {}

# s3 blocks[1]: food share of consumption, three rounds
q("Food share of consumption in 2023-24 was 47.04% rural and 39.68% urban",
  "It rose slightly from 2022-23 (46.38% rural and 39.17% urban), but remained below 2011-12 levels (52.90% rural and 42.62% urban)")
rural = [D("52.90"), D("46.38"), D("47.04")]
urban = [D("42.62"), D("39.17"), D("39.68")]
assert rural[2] > rural[1] and urban[2] > urban[1] and rural[2] < rural[0] and urban[2] < urban[0]

# s3 blocks[0], blocks[1]: the urban-rural gap in MPCE, relative to rural
q("average MPCE at about ₹4,122 rural and ₹6,996 urban",
  "was 83.9% in 2011-12, 71.2% in 2022-23 and 69.7% in 2023-24",
  "it is (urban MPCE − rural MPCE) / rural MPCE × 100",
  "Do not call 69.7% the rural MPCE as a percentage of urban MPCE")
ru, ur = 4122, 6996
diff = ur - ru
gap = D(diff) / D(ru) * 100
assert diff == 2874 and round(gap, 1) == D("69.7")                 # the lesson's 69.7%
wrong = D(ru) / D(ur) * 100                                         # the quantity the lesson says not to report
assert round(wrong, 1) == D("58.9")
assert D("83.9") > D("71.2") > D("69.7")
VIS["s3"] = [
  chart("food-share", "bar", "Food share of consumption: three rounds, rural and urban",
    "Grouped bars of the food share of consumption for 2011-12, 2022-23 and 2023-24. Rural, solid: 52.90, 46.38, 47.04 percent. Urban, dashed: 42.62, 39.17, 39.68 percent. "
    "Both fell sharply from 2011-12 to 2022-23 and rose slightly in 2023-24.",
    [1, 2, 3], [series("Rural", [float(v) for v in rural]), series("Urban", [float(v) for v in urban], "alt")],
    at=1, xlabels=["2011-12", "2022-23", "2023-24"], xlab="consumption round", ylab="food share of consumption, %", ymin=0, ymax=60,
    caption="In both areas the 2023-24 bar is a little above 2022-23 and well below 2011-12. Rural is higher than urban in every round."),
  steps("gap-steps", "The urban-rural gap in MPCE, step by step",
    "Five steps computing the 2023-24 urban-rural gap in monthly per capita consumption expenditure as a percentage of the rural figure: "
    "6,996 minus 4,122 is 2,874; divided by 4,122 gives 69.7 percent; the reverse ratio would be 58.9 percent and is not the published measure; the gap narrowed from 83.9 to 71.2 to 69.7 percent.",
    [("Start with the two averages", "The 2023-24 round: about ₹4,122 rural and ₹6,996 urban a month.", None),
     ("Subtract: how much more urban spends", "The numerator is urban minus rural.", "6996 − 4122 = %d" % diff),
     ("Divide by the rural figure", "The denominator is rural MPCE, not urban.", "%d / %d = %s" % (diff, ru, round(D(diff) / D(ru), 4))),
     ("Multiply by 100", "That is the 69.7% the lesson quotes for 2023-24.", "× 100 = %s%%" % round(gap, 1)),
     ("Do not turn it round", "Rural as a percentage of urban is a different number and is not the published measure.", "%d / %d × 100 = %s%%" % (ru, ur, round(wrong, 1))),
     ("Read the trend", "The relative gap narrows round by round.", "83.9% → 71.2% → 69.7%")],
    at=1, caption="The published gap is measured against the rural figure. Only the first three numbers above come straight from the round; the rest follows from them.")]

# s3 blocks[3], blocks[4]: PLFS before and after January 2025
q("Quarterly estimates for urban areas only, on Current Weekly Status",
  "Annual estimates for rural and urban, on both Usual Status and CWS, for a July-to-June year",
  "About 12,800 first stage units a year, 8 households each, roughly 1,02,400 households",
  "monthly all-India estimates of LFPR, WPR and UR on CWS for rural and urban, which did not exist before; the first monthly bulletin was for April 2025",
  "quarterly estimates extended from urban only to rural, urban and combined, including major states",
  "the annual year moved from July-June to the calendar year, from 2025",
  "22,692 first stage units a year and 12 households each, about 2,72,304 households — roughly 2.66 times the old size")
old_h, new_h = 12800 * 8, 22692 * 12
assert old_h == 102400 and new_h == 272304
ratio = D(new_h) / D(old_h)
assert round(ratio, 1) == D("2.7") and D("2.6") < ratio < D("2.7")    # "roughly 2.65 times"
VIS["s3"].append(compare("plfs-before-after", "PLFS before 2025 and after the January 2025 redesign",
    "Two columns with the same four rows: monthly estimates, quarterly estimates, the annual year, and the sample. Before 2025: no monthly estimates; quarterly for urban only; "
    "annual on a July-to-June year; 12,800 first stage units of 8 households, about 102,400 households. From January 2025: monthly all-India estimates; quarterly for rural, urban and combined; "
    "calendar-year annual; 22,692 units of 12 households, about 272,304 households, nearly 2.7 times as many.",
    [("Before 2025", "dim", ["Monthly: none; the first monthly bulletin came for April 2025", "Quarterly: urban areas only, on Current Weekly Status",
                            "Annual: July-to-June year, rural and urban, Usual Status and CWS", "Sample: 12,800 first stage units × 8 households = 1,02,400 households"]),
     ("From January 2025", "ac", ["Monthly: all-India LFPR, WPR and UR on CWS, rural and urban", "Quarterly: rural, urban and combined, including major states",
                                 "Annual: the calendar year, from 2025", "Sample: 22,692 first stage units × 12 households = 2,72,304 households"])],
    at=4, caption="Read across each row. The sample grew by nearly 2.7 times. MoSPI's own note says figures from January 2025 should not be compared casually with those up to December 2024."))
q("estimates from January 2025 onwards should not be compared casually with those published up to December 2024")

# s6 blocks[4]: IIP weights by sector
q("By sector: manufacturing 76.062, mining and quarrying 11.053, electricity and gas supply 10.865, and — new to the index — water supply, sewerage and waste management 2.020",
  "Gas supply is inside the electricity sector with a weight of 0.694, not a sector of its own")
sec = [D("76.062"), D("11.053"), D("10.865"), D("2.020")]
assert sum(sec) == D("100.000")
VIS["s6"] = [
  chart("iip-sector-weights", "bar", "IIP sector weights, new series: manufacturing dominates",
    "Bar chart of four IIP sector weights that add to 100: manufacturing 76.062, mining and quarrying 11.053, electricity and gas supply 10.865, and water supply, sewerage and waste management 2.020.",
    [1, 2, 3, 4], [series("Weight", [float(v) for v in sec])], at=4,
    xlabels=["Manufact.", "Mining", "Elec. & gas", "Water etc."], xlab="sector", ylab="weight in the index", ymin=0, ymax=100,
    caption="The four weights add to 100. Water supply, sewerage and waste management is new to the index. Gas supply, with a weight of 0.694, sits inside the electricity bar rather than standing as a sector."),
]
# s6 blocks[0], [3], [2], [6]: base, producer and base-year type for the three indices
q("Consumer Price Index, base 2024=100", "Produced by the NSO, MoSPI", "replacing base 2012=100",
  "Index of Industrial Production, base 2022-23=100", "Produced by the NSO", "replacing base 2011-12",
  "Its base was revised from 2011-12 to 2022-23", "is produced by the Office of the Economic Adviser in DPIIT, not by MoSPI",
  "CPI moved to a calendar base year, 2024. IIP and WPI both moved to a financial year, 2022-23")
rows = [["2012", "2024", "calendar", "NSO"], ["2011-12", "2022-23", "financial", "NSO"], ["2011-12", "2022-23", "financial", "DPIIT (OEA)"]]
assert all(len(c) <= 12 for rw in rows for c in rw)
VIS["s6"].append(plotgrid("three-index-revisions", "Three indices, three revisions: old base, new base, base-year type, producer",
    "A table with rows CPI, IIP and WPI and columns old base, new base, kind of base year and producer. CPI: 2012 to 2024, a calendar year, produced by the NSO. "
    "IIP: 2011-12 to 2022-23, a financial year, produced by the NSO. WPI: 2011-12 to 2022-23, a financial year, produced by the Office of the Economic Adviser in DPIIT.",
    rows, at=6, rowh=["CPI", "IIP", "WPI"], colh=["Old base", "New base", "Base year", "Produced by"],
    caption="Only the CPI moved to a calendar year. The WPI is the one not produced by MoSPI."))

# s7 blocks[1], blocks[2]: the two linking factors and their directions
q("the annual geometric mean of the new series in 2025 divided by that of the old series in 2025", "The factors are 0.5222 rural, 0.5320 urban and 0.5267 combined",
  "you MULTIPLY an old-base figure by it: an old combined index of 200 becomes 200 × 0.5267 = 105.34 on base 2024=100",
  "the general linking factor is 1.3834; the published sector factors are 1.1890 for mining, 1.3700 for manufacturing and 1.8495 for electricity",
  "The new water-supply, sewerage and waste-management sector has no direct old-series counterpart",
  "the geometric mean of the OLD series during the new base year divided by that of the new series in the same year", "an old-base figure is DIVIDED by the factor",
  "growth rates across the two IIP series are not strictly comparable", "CPI sub-indices also cannot be directly linked where the old and new classifications do not align")
assert D(200) * D("0.5267") == D("105.34")
VIS["s7"] = [compare("linking-direction", "Linking factors: the CPI multiplies, the IIP divides",
    "Three columns. CPI: factor is new over old in 2025, factors 0.5222, 0.5320, 0.5267, multiply the old figure, for example 200 times 0.5267 is 105.34. "
    "IIP: factor is old over new in the new base year, general factor 1.3834, divide the old figure. Cautions: growth rates across the IIP series are not strictly comparable, and CPI sub-indices cannot always be linked.",
    [("CPI", "ac", ["factor = new series ÷ old series, 2025 (the overlap year)", "0.5222 rural, 0.5320 urban, 0.5267 combined", "MULTIPLY the old figure by it", "200 × 0.5267 = 105.34 on base 2024=100"]),
     ("IIP, 2022-23 series", "och", ["factor = old series ÷ new series, in the new base year", "general 1.3834; mining 1.1890, manufacturing 1.3700, electricity 1.8495", "DIVIDE the old figure by it", "water supply, sewerage and waste management: no old counterpart"]),
     ("Cautions", "bad", ["a linked series is a convenience, not a continuation", "IIP growth rates across the two series are not strictly comparable", "CPI sub-indices cannot be linked where classifications do not align"])],
    at=2, caption="Always read the definition first: the same word, linking factor, runs in opposite directions for the two indices.")]

write(SEED, VIS, "1.12", "visuals added: food-share bars, MPCE gap steps, PLFS before-and-after compare, IIP sector weights, three-index revision table, linking-direction compare; every fact quote-checked against the lesson text and every derived number computed.")
