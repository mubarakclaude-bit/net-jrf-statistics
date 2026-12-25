#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for stochastic-t2 (stationary distributions), seed/lesson_stochastic_t2.json. Method: docs/VISUALS.md."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import *
VIS = {}
def vm(a, P): return [sum(a[i] * P[i][j] for i in range(len(a))) for j in range(len(P[0]))]

# s2 body[1]: pi P = pi for a stationary pi, not for another distribution
P = [[F(9, 10), F(1, 10)], [F(3, 10), F(7, 10)]]
pi = [F(3, 4), F(1, 4)]; al = [F(1, 2), F(1, 2)]
assert vm(pi, P) == pi and vm(al, P) != al and vm(al, P) == [F(3, 5), F(2, 5)]
VIS["s2"] = [chart("pi-p-equals-pi", "bar", "Stationary: one step leaves the bars where they were",
    "Two bars per state, before and after one transition. For the stationary vector (0.75, 0.25) the bars are equal; for (0.5, 0.5) the after bars become 0.6 and 0.4.",
    [1, 2], [series("before: π", pi), series("after: πP", vm(pi, P), "alt")], at=1, xlabels=["state A", "state B"], ymin=0, ymax=1,
    xlab="state", ylab="probability", ms=2200,
    frames=[frame("stationary π = (0.75, 0.25)", [pi, vm(pi, P)], "The solid and dashed bars match: πP = π."),
            frame("not stationary: (0.5, 0.5)", [al, vm(al, P)], "One step moves mass from (0.5, 0.5) to (0.6, 0.4): this vector is not stationary.")],
    caption="Chain with P = [[0.9, 0.1], [0.3, 0.7]]. Press play to switch between the two starting vectors. "
            "Stationarity means the dashed bar equals the solid bar in every state.")]

# s3 blocks[2]: the method on the lesson's own matrix is the worked example, so use a fresh one
P = [[F(1, 2), F(1, 2), F(0)], [F(1, 4), F(1, 2), F(1, 4)], [F(0), F(1, 2), F(1, 2)]]
pi = [F(1, 4), F(1, 2), F(1, 4)]
assert vm(pi, P) == pi and sum(pi) == 1
VIS["s3"] = [steps("solve-recipe", "The recipe, run once on a three-state chain",
    "Four steps for P = [[1/2,1/2,0],[1/4,1/2,1/4],[0,1/2,1/2]]: write the equations, see that they are dependent, drop one and add normalisation, solve to get (1/4, 1/2, 1/4).",
    [("Write πP = π coordinate by coordinate", "π = (x, y, z)", "x = ½x + ¼y,  y = ½x + ½y + ½z,  z = ¼y + ½z"),
     ("Notice the redundancy", "Adding the three equations gives x + y + z = x + y + z, so any one follows from the other two.", None),
     ("Keep two equations and add the total", "Drop the middle one.", "x = ½y,  z = ½y,  x + y + z = 1"),
     ("Solve", "Then 2y = 1... that is, ½y + y + ½y = 2y = 1.", "y = ½,  x = z = ¼"),
     ("Verify", "Substitute into the dropped equation: ½·¼ + ½·½ + ½·¼ = ½ = y.", "πP = π ✓")], at=2)]
VIS["s3"][0]["items"][3]["body"] = "Then ½y + y + ½y = 2y = 1."
write("seed/lesson_stochastic_t2.json", VIS, "4.10", "visuals added: stationarity bars, solve recipe; verified in visuals_st2.py")
