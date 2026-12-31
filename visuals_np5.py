#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for nonparam-t5 (matching tests to design), seed/lesson_nonparam_t5.json. Method: docs/VISUALS.md."""
import sys, itertools
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s2: design map, by what is being compared
VIS["s2"] = [compare("design-map", "The design map in three columns",
    "Three columns. Independent groups: Mann–Whitney for two groups, Kruskal–Wallis for several. Related conditions: sign or "
    "signed-rank for two, Friedman for several. Other targets: Spearman or Kendall for association, Kolmogorov–Smirnov for "
    "distribution, the runs test for sequence randomness.",
    [("Independent groups", "ac", ["Two groups: Mann–Whitney", "Several groups: Kruskal–Wallis"]),
     ("Related conditions", "och", ["Two conditions: sign or signed-rank", "Several treatments: Friedman"]),
     ("Other targets", "ok", ["Monotonic association: Spearman or Kendall", "Distribution: Kolmogorov–Smirnov", "Binary sequence order: runs test"])],
    at=1, caption="Read the design words first to choose a column, then the number of groups to choose the row. The third "
                  "column does not depend on the design.")]

# s7: a run is a maximal block of one label
seq = "PPPFFPFF"
runs = [k for k, _ in itertools.groupby(seq)]
lens = [len(list(g)) for _, g in itertools.groupby(seq)]
assert ["".join(g) for _, g in itertools.groupby(seq)] == ["PPP", "FF", "P", "FF"] and len(runs) == 4 and sum(lens) == 8
ton = ["ac", "och", "ac", "och"]
cells = []
for i, (k, g) in enumerate(itertools.groupby(seq)):
    cells += [{"t": k, "tone": ton[i]} for _ in g]
VIS["s7"] = [plotgrid("run-count", "Counting runs in a sequence",
    "A single row of eight symbols, P P P F F P F F, coloured by run. The first run is PPP, the second FF, the third a single P "
    "and the fourth FF, so there are four runs.",
    [cells], at=2, key=[("ac", "runs 1 and 3"), ("och", "runs 2 and 4")],
    caption="A run ends when the label changes: PPP, FF, P, FF. Eight symbols, four runs. The count ignores everything except "
            "order."),
  compare("targets", "Three targets, three tests",
    "Three columns. Kolmogorov–Smirnov asks whether values follow a distribution, using the largest CDF gap. Runs asks whether "
    "the order of two labels is random, using the number of runs. Mann–Whitney or Friedman asks whether groups or treatments differ.",
    [("Kolmogorov–Smirnov", "ac", ["Question: does a sample follow F₀, or do two samples share a distribution?", "Looks at: the values",
                                    "Statistic: the largest vertical gap between CDFs"]),
     ("Runs", "och", ["Question: is the order of two labels random?", "Looks at: the sequence of labels",
                       "Statistic: the number of runs"]),
     ("Mann–Whitney or Friedman", "ok", ["Question: do groups or treatments differ?", "Looks at: ranks across groups or within blocks",
                                          "Statistic: rank sums"])],
    at=3, caption="Match the question to the statistic. These are not substitutes for one another.")]

# s11: the four checks as a procedure
VIS["s11"] = [steps("four-checks", "The checklist, one check at a time", "Four checks in order: the observational unit, "
    "independent paired or blocked, how many groups or treatments, and whether the target is a group difference, association, "
    "distributional fit or sequence randomness.",
    [("Identify the unit", "What is one observation, and who or what contributes it?", None),
     ("Independent, paired or blocked", "Do values link to each other, as the same person twice or matched pairs?", None),
     ("Count groups or treatments", "Two points to a two-sample test, several to an omnibus test.", None),
     ("State the target", "Group difference, association, distributional fit or sequence randomness.", None)],
    at=0, caption="Each answer removes some tests from the table above, until one is left.")]

write("seed/lesson_nonparam_t5.json", VIS, "1.10",
      "visuals added: design-by-target table, run-count row, three-target compare, checklist steps; "
      "verified the run decomposition PPP, FF, P, FF (4 runs from 8 symbols).")
