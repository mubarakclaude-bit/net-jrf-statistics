#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Visuals for inference-t16 (contingency tables), seed/lesson_t16.json."""
import sys
from fractions import Fraction as F
from math import sqrt
sys.path.insert(0, "tools")
from visuals_lib import *

VIS = {}

# s3: the 3 x 2 table of section 4: improved 45, 33, 22 of 60 at each of three centres
imp = [45, 33, 22]; N = [60, 60, 60]
tot_imp = sum(imp); n = sum(N)
assert (tot_imp, n) == (100, 180)
E_imp = [F(m * tot_imp, n) for m in N]
E_not = [F(m * (n - tot_imp), n) for m in N]
O_not = [m - i for m, i in zip(N, imp)]
chi = sum((o - e) ** 2 / e for o, e in zip(imp + O_not, E_imp + E_not))
assert round(float(chi), 3) == 17.865 and E_imp[0] == F(100, 3)
VIS["s3"] = [anatomy("expected-count", "Where one expected count comes from: first centre, improved",
    "The formula E of 1,1 equals R one times C one over n, which is 60 times 100 over 180, which is 33.33. The row total, the column total and the grand total all come from the table.",
    [("E₁₁", "expected improved at centre 1", "dim"), ("=", None, None), ("R₁", "row total: 60 patients", "ac"), ("×", None, None),
     ("C₁ / n", "overall improved rate: 100/180", "ok"), ("=", None, None), ("33.33", None, "dim")], at=1,
    caption="If centre made no difference, every centre would improve at the overall rate of 100 in 180, so each centre of 60 would expect 33.33."),
  chart("observed-expected", "bar", "Section 4's table: improved patients observed against expected under independence",
    "Bar chart over three centres. Observed improved: 45, 33, 22. Expected improved if centre made no difference: 33.33 at each centre. The statistic over the whole table is 17.865.",
    [1, 2, 3], [series("observed improved", imp), series("expected improved", E_imp, "alt")], at=2, xlabels=["centre 1", "centre 2", "centre 3"],
    xlab="centre", ylab="patients improved", ymin=0, ymax=60,
    caption="Expected counts are flat because independence says every centre improves alike. Centres 1 and 3 sit far from the line, and they carry most of χ² = 17.865.")]

# s3 blocks[4]: common wrong answers for a 4 x 3 table
r_, c_ = 4, 3
assert (r_ - 1) * (c_ - 1) == 6 and r_ * c_ == 12 and r_ * c_ - 1 == 11
VIS["s3"].append(chart("wrong-df", "bar", "Degrees of freedom for a 4 by 3 table: the right answer and the two common wrong ones",
    "Bar chart with three bars: rc equals 12 labelled the number of cells, rc minus 1 equals 11 labelled the goodness of fit rule, and the correct r minus 1 times c minus 1 equals 6.",
    [1, 2, 3], [series("df", [12, 11, 6])], at=4, xlabels=["rc = 12 (cells)", "rc − 1 = 11 (fully specified)", "(r − 1)(c − 1) = 6"], ylab="degrees of freedom", ymin=0, ymax=14,
    caption="12 and 11 forget that the margins were estimated from the data. Only 6 cells are free once the row and column totals are fixed."))

# s7 blocks[2]: three designs
VIS["s7"] = [compare("three-designs", "Independence, homogeneity and goodness of fit",
    "Three columns comparing the three tests by how many samples and classifications there are, what is fixed in advance, and the degrees of freedom.",
    [("Independence", "ac", ["One sample, two attributes", "No margin fixed", "df = (r − 1)(c − 1)", "'300 people classified by city and brand'"]),
     ("Homogeneity", "ok", ["Several samples, one attribute", "One margin fixed by design", "df = (r − 1)(c − 1)", "'100 from each of three cities'"]),
     ("Goodness of fit", "och", ["One sample, one attribute", "Compared with a claimed distribution", "df = k − 1 − m", "'Does it fit a Poisson?'"])],
    at=2, caption="The first two use the same arithmetic and differ only in the sentence at the end. Goodness of fit has a different degrees-of-freedom rule.")]

# s11 blocks[2]: doubling counts in the 2 x 2 table: pass A 12, fail A 18, pass B 22, fail B 8
def chi2x2(a, b, c, d):
    N_ = a + b + c + d
    return F((a * d - b * c) ** 2 * N_, (a + b) * (c + d) * (a + c) * (b + d))
ks = [1, 2, 3, 4]
x2 = [chi2x2(12 * k, 18 * k, 22 * k, 8 * k) for k in ks]
phis = [sqrt(x / (60 * k)) for x, k in zip(x2, ks)]
assert round(float(x2[0]), 3) == 6.787 and round(float(x2[1]), 3) == 13.575 and all(abs(p - phis[0]) < 1e-12 for p in phis) and round(phis[0], 3) == 0.336
VIS["s11"] = [chart("double-counts", "line", "Multiply every count in the 2 by 2 table: χ² grows, φ does not",
    "Line chart over a multiplier of 1 to 4 on every count. The chi-square statistic rises from 6.787 to 13.575, 20.362 and 27.150. Phi stays flat at 0.336.",
    ks, [series("χ²", x2), series("φ = √(χ²/n)", phis, "alt")], at=2, xlab="every count multiplied by", ylab="value", ymin=0, ymax=30,
    caption="The pattern of association is identical at every point, but χ² is proportional to n. φ divides n out, so it stays at 0.336.")]

# s14 blocks[2]: derivation by dim
for r_ in range(2, 8):
    for c_ in range(2, 8):
        assert (r_ * c_ - 1) - (r_ - 1) - (c_ - 1) == (r_ - 1) * (c_ - 1)
VIS["s14"] = [steps("df-derivation", "Counting the dimension: the (r − 1)(c − 1) derivation",
    "Four steps: the unrestricted multinomial has rc minus 1 free parameters, independence has r minus 1 plus c minus 1, subtracting gives rc minus r minus c plus 1, which factors as r minus 1 times c minus 1.",
    [("Unrestricted model", "One multinomial over rc cells; probabilities sum to 1.", "dim Θ = rc − 1"),
     ("Under independence", "pᵢⱼ = αᵢβⱼ. The αᵢ sum to 1 and so do the βⱼ.", "dim Θ₀ = (r − 1) + (c − 1)"),
     ("Subtract", "Wilks: df = dim Θ − dim Θ₀.", "(rc − 1) − (r − 1) − (c − 1) = rc − r − c + 1"),
     ("Factor", "It is the same count as free cells once the margins are fixed.", "= (r − 1)(c − 1)")],
    at=2, caption="Same principle as k − 1 − m: here k = rc and m = (r − 1) + (c − 1).")]

write("seed/lesson_t16.json", VIS, "1.10",
      "visuals added (visuals_t16.py) — the expected-count formula with its numbers, observed against expected for section 4's table, wrong and right degrees of freedom for a 4 by 3 table, the three designs compared, χ² against φ as counts double, and the dimension derivation. Asserts E = 100/3, χ² = 17.865, 6.787 and 13.575 on doubling, φ = 0.336 at every scale, and (rc − 1) − (r − 1) − (c − 1) = (r − 1)(c − 1) for r, c up to 7.")
