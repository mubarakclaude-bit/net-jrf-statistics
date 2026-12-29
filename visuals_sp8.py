#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for sampling-t8 (non-sampling errors), seed/lesson_sampling_t8.json. Method: docs/VISUALS.md."""
import sys
from math import sqrt
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}
VIS["s0"] = [compare("samp-vs-nonsamp", "Sampling error against non-sampling error",
    "Two columns. Sampling error comes from observing a sample; it shrinks as the sample grows and can be estimated by design-based variance. Non-sampling error comes from frames, response, measurement and processing; it does not shrink with sample size and affects censuses too.",
    [("Sampling error", "ac", ["Arises because only a sample is observed.", "Shrinks as n grows.", "Estimable under a probability design.", "Absent in a complete census."]),
     ("Non-sampling error", "bad", ["Arises in frame, contact, response, measurement, processing.", "Does not shrink as n grows.", "Often systematic (bias).", "Present in censuses and sample surveys."])], at=2)]

sd, bias = 20.0, 2.0
ns = [10 + 25 * k for k in range(41)]
se = [sd / sqrt(n) for n in ns]; rmse = [sqrt(s * s + bias * bias) for s in se]
assert all(rm > bias for rm in rmse) and se[0] > bias > se[-1] and abs(sd / sqrt(100) - bias) < 1e-12
assert rmse[-1] / bias < 1.05
r100, r400 = sqrt(bias**2 + sd**2/100), sqrt(bias**2 + sd**2/400)
VIS["s7"] = [chart("rmse-floor", "line", "A bigger sample does not remove a fixed bias",
    "Line chart against sample size from 10 to 1,010. The solid curve is the sampling standard error 20 over the square root of n, falling steadily. The dashed line is a fixed bias of 2. The dotted curve is the total error, the square root of bias squared plus standard error squared; it falls at first and then flattens just above 2.",
    ns, [series("sampling standard error", se), series("fixed bias from non-sampling error", [bias] * len(ns), "alt"), series("total error √(bias² + SE²)", rmse, "aux")],
    at=0, xlab="sample size n", ylab="error (in units of y)", ymin=0, ymax=7, marks=[{"x": 100, "label": "n = 100: SE = bias"}],
    caption="At n = 100 the standard error 20/√100 equals the bias 2. Quadrupling n to 400 halves the standard error, but the total error only falls from %.2f to %.2f, because the floor is the bias. By n = 1,010 the total error is within 5%% of the bias alone." % (r100, r400))]
rr = grid(0.2, 1.0, 16)
gaps = [0, 5, 10]
for g in gaps:
    pass
VIS["s7"].append(chart("nr-bias", "line", "Nonresponse bias depends on the gap, not just the response rate",
    "Line chart of the bias of the respondent mean against the response rate from 20% to 100%, bias equals (1 minus the response rate) times the gap between respondents and nonrespondents. Solid line: gap 10, falling from 8 to 0. Dashed line: gap 5, falling from 4 to 0. Dotted line: gap 0, flat at zero for every response rate.",
    rr, [series("gap 10", [(1 - q) * 10 for q in rr]), series("gap 5", [(1 - q) * 5 for q in rr], "alt"), series("gap 0 (nonrespondents like respondents)", [0 for q in rr], "aux")],
    at=2, xlab="response rate", ylab="bias of the respondent mean", ymin=-0.5, ymax=9,
    caption="At a 50%% response rate and no gap there is no bias at all. At 90%% with a gap of 10 the bias is %.0f. A low response rate is a warning; the bias is the nonresponse share times the respondent–nonrespondent difference." % ((1 - 0.9) * 10)))
assert abs((1 - 0.9) * 10 - 1) < 1e-9
write("seed/lesson_sampling_t8.json", VIS, "1.10", "visuals added: sampling vs non-sampling compare, total error floor, nonresponse bias lines; computed from the stated formulas")
