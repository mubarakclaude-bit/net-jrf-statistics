#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for official-t5 (census and vital statistics), seed/lesson_10a5.json. Every fact is quote-checked
against the lesson's own text; derived numbers are computed here. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
from decimal import Decimal as D
sys.path.insert(0, "tools")
from visuals_lib import *
from visuals_os_util import checker

SEED = "seed/lesson_10a5.json"
q = checker(SEED)
VIS = {}

# s2 blocks[2], blocks[4]: the general Census 2027 schedule, in time order
q("Phase I Houselisting and Housing Census was notified for 1 April to 30 September 2026",
  "Phase-II Population Enumeration is scheduled for 25 January to 28 February 2027, with a revisional round from 1 to 5 March 2027 and optional self-enumeration from 10 to 24 January 2027",
  "The reference moment is 00:00 hours on 1 March 2027 for the regions covered by the general schedule",
  "Reference moments define the date to which population particulars refer; they are not the fieldwork dates",
  "For the regions covered by ORGI Gazette Notification_13 (30 October 2026",
  "Do not apply the general 30 October schedule to these separately notified areas")
rows = [["Houselisting", "1 Apr 2026", "30 Sep 2026"], ["Self-enum.", "10 Jan 2027", "24 Jan 2027"],
        ["Enumeration", "25 Jan 2027", "28 Feb 2027"], ["Revision", "1 Mar 2027", "5 Mar 2027"], ["Ref. moment", "1 Mar 2027", "at 00:00"]]
assert all(len(c) <= 12 for rw in rows for c in rw)
VIS["s2"] = [plotgrid("census-2027-schedule", "Census 2027: the general schedule in time order",
    "A table of five rows with start and end dates. Phase I houselisting, 1 April to 30 September 2026. Optional self-enumeration, 10 to 24 January 2027. "
    "Population enumeration, 25 January to 28 February 2027. Revisional round, 1 to 5 March 2027. The reference moment, 00:00 hours on 1 March 2027, which is a date for the data and not a fieldwork window.",
    rows, at=2, colh=["Step", "From", "To"],
    caption="This is the schedule for the regions covered by the 30 October 2026 notification. The reference moment is the date the answers refer to; it is not a fieldwork window. Goa, Uttar Pradesh, Punjab and non-snow-bound Uttarakhand have their own schedule.")]

# s3 blocks[4]: registration completeness, 2011 and 2024
q("Registration levels are 99.1% for births and 99.4% for deaths in 2024, compared with 82.4% and 66.4% respectively in 2011",
  "These are completeness levels of event registration; they are not the SRS birth rate, death rate or infant mortality rate")
b11, d11, b24, d24 = D("82.4"), D("66.4"), D("99.1"), D("99.4")
gb, gd = b24 - b11, d24 - d11
assert gb == D("16.7") and gd == D("33.0")
VIS["s3"] = [chart("registration-levels", "bar", "Civil registration completeness, 2011 and 2024",
    "Bars of registration level for births and deaths. Solid, 2011: births 82.4 percent, deaths 66.4 percent. Dashed, 2024: births 99.1 percent, deaths 99.4 percent. Deaths rose by 33.0 points and births by 16.7.",
    [1, 2], [series("2011", [float(b11), float(d11)]), series("2024", [float(b24), float(d24)], "alt")],
    at=4, xlabels=["Births", "Deaths"], xlab="events registered", ylab="registration level, %", ymin=0, ymax=100,
    caption="Deaths started lower and gained more: 66.4% to 99.4%, a rise of 33.0 points, against 16.7 points for births. These are completeness levels of registration, not SRS rates.")]

# s6 blocks[6], blocks[0], blocks[1]: SRS and CRS side by side
q("The SRS gives rates estimated from a sample; the CRS gives legal counts of individually registered events",
  "The CRS is the administrative record of each birth or death, while the SRS remains an independent source of demographic rates",
  "it rests on no statute, being an administrative survey rather than a legal register",
  "the informant must report the event within 21 days", "The Registration of Births and Deaths Act, 1969",
  "The SRS uses two independent records of the same events, which are then matched",
  "continuous enumeration by a resident part-time enumerator", "a full-time supervisor conducts an independent retrospective survey every six months",
  "The census and the CRS and the SRS all sit under the Registrar General of India in the Ministry of Home Affairs")
VIS["s6"] = [compare("srs-vs-crs", "SRS against CRS, row by row",
    "Two columns with the same four rows. CRS: legal counts of individually registered events; the Registration of Births and Deaths Act, 1969; registered with local registrars within 21 days; the administrative record of each event. "
    "SRS: rates estimated from a sample; no statute, an administrative survey; two independent records matched, the enumerator's and the supervisor's six-monthly survey; an independent source of demographic rates.",
    [("CRS: Civil Registration System", "ac", ["gives: legal counts of individually registered events", "law: the Registration of Births and Deaths Act, 1969",
                                                "how: local registrars; the informant reports within 21 days", "role: the administrative record of each birth or death"]),
     ("SRS: Sample Registration System", "ok", ["gives: rates estimated from a sample", "law: none; an administrative survey",
                                                 "how: two independent records matched: the enumerator's, and the supervisor's survey every six months", "role: an independent source of demographic rates"])],
    at=6, caption="Both sit under the Registrar General of India in the Ministry of Home Affairs. What differs is the instrument, and high CRS levels do not make the SRS unnecessary.")]

# s7: current figures
q("Crude birth rate 18.3 per 1,000", "Crude death rate 6.4 per 1,000", "Infant mortality rate 24 per 1,000 live births", "Total fertility rate 1.9",
  "918 for 2022-24 — females per 1,000 males", "87 per 1,00,000 live births for 2022-24",
  "CBR, CDR, IMR and TFR are annual, currently 2024. Sex ratio at birth is a three-year average, currently 2022-24. MMR is a three-year figure, currently 2022-24",
  "CBR and CDR are events per 1,000 mid-year population", "IMR is deaths under one year per 1,000 LIVE BIRTHS", "MMR is maternal deaths per 1,00,000 live births",
  "the multiplier is a lakh rather than a thousand")
rows = [["18.3", "1,000 pop.", "2024"], ["6.4", "1,000 pop.", "2024"], ["24", "1,000 births", "2024"], ["1.9", "woman", "2024"],
        ["918", "1,000 males", "2022-24"], ["87", "lakh births", "2022-24"]]
assert all(len(c) <= 12 for rw in rows for c in rw)

# illustrative age pattern (per 1,000 women), chosen so that the TFR matches the lesson's 1.9; not lesson data
q("TFR = 5 × Σ ASFR, with ASFRs expressed per woman", "Forgetting the factor of 5, or forgetting to divide by 1,000, is the most common arithmetic slip in this topic",
  "the total fertility rate 1.9".replace("the total fertility rate", "Total fertility rate"))
asfr = [25, 110, 120, 70, 35, 15, 5]
ages = ["15-19", "20-24", "25-29", "30-34", "35-39", "40-44", "45-49"]
assert len(asfr) == len(ages) == 7 and sum(asfr) == 380
tfr = 5 * F(sum(asfr), 1000)
assert tfr == F(19, 10) and float(tfr) == 1.9
q("GRR = TFR × proportion of births that are female", "A shortcut approximation is GRR multiplied by survival to the mean age of childbearing",
  "GRR narrows TFR to daughters, because only daughters reproduce in the next generation",
  "NRR narrows it again by letting some of those daughters die before they reproduce, so NRR = 1 is exactly replacement",
  "TFR = sum of ASFRs across the reproductive span, times the width of each age group — the number of children a woman would bear under current rates")
VIS["s7"] = [
  chart("asfr-to-tfr", "bar", "Age-specific fertility rates add up to the TFR (illustrative)",
    "Bar chart of seven age-specific fertility rates per 1,000 women, ages 15-19 to 45-49: 25, 110, 120, 70, 35, 15 and 5, peaking at 25-29. They sum to 380 per 1,000, which is 0.38 per woman; "
    "times the five-year width gives a TFR of 1.9.",
    [1, 2, 3, 4, 5, 6, 7], [series("ASFR per 1,000 women", asfr)], at=1, xlabels=ages, xlab="age group of the mother", ylab="births per 1,000 women", ymin=0, ymax=140,
    caption="Illustrative figures, chosen to add to the 1.9 of the lesson, not survey data. The seven rates sum to 380 per 1,000, which is 0.38 per woman. Times the width of each age group, 5 years, that is 1.9 children a woman."),
  anatomy("tfr-ladder", "From TFR to GRR to NRR: each step narrows the count",
    "A chain of four pieces. TFR, the children a woman would bear under current rates; times the proportion of births that are female gives the GRR; "
    "times survival to the mean age of childbearing gives an approximate NRR; NRR of 1 is exact replacement.",
    [("TFR", "children a woman would bear under current rates", "ac"), ("×", None, None),
     ("proportion of births that are female", "only daughters reproduce in the next generation", "och"), ("=", None, None),
     ("GRR", "daughters per woman, before any die", "ok"), ("×", None, None),
     ("survival to the mean age of childbearing", "some daughters die before they reproduce", "bad"), ("≈", None, None),
     ("NRR", "1 is exactly replacement; below 1, eventual decline", "ac")], at=1,
    caption="Each step removes something: first the sons, then the daughters who die before they reproduce. The survival form is the shortcut approximation."),
  plotgrid("period-labels", "Each current figure with its denominator and its period",
    "A table of six figures. Crude birth rate 18.3 and crude death rate 6.4, per 1,000 population, 2024. Infant mortality rate 24 per 1,000 live births, 2024. Total fertility rate 1.9 per woman, 2024. "
    "Sex ratio at birth 918 females per 1,000 males, 2022 to 2024. Maternal mortality 87 per lakh live births, 2022 to 2024.",
    rows, at=5, rowh=["CBR", "CDR", "IMR", "TFR", "Sex ratio at birth", "MMR"], colh=["Value", "Per", "Period"],
    caption="Four are annual (2024); the last two are three-year figures (2022-24). IMR and MMR are per live births; CBR and CDR are per 1,000 population. A right number with the wrong period is a wrong answer.")]

write(SEED, VIS, "1.10", "visuals added: Census 2027 schedule table, registration-level bars, SRS-against-CRS compare, illustrative ASFR-to-TFR bars, TFR-GRR-NRR ladder, figures-with-periods table; every fact quote-checked against the lesson text and every derived number computed.")
