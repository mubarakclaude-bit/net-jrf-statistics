#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teaching rewrite, Design of Experiments 3B.1 to 3B.4. Every figure in the new text is computed or asserted here."""
import math, sys; sys.path.insert(0, "tools")
from fractions import Fraction as F
from teach_lib import *

def f_tail(x, a, b, n=20000):
    """P(F(a,b) > x) by Simpson on the beta form."""
    z = b / (b + a * x); c = math.exp(math.lgamma((a + b) / 2) - math.lgamma(a / 2) - math.lgamma(b / 2))
    # I_z(b/2, a/2); b/2 >= 1 here, and the a/2 endpoint is away from 1 because z < 1
    h = z / n; g = lambda t: t ** (b / 2 - 1) * (1 - t) ** (a / 2 - 1) if t > 0 else (1.0 if b == 2 else 0.0)
    return c * h / 3 * sum((1 if i in (0, n) else 4 if i % 2 else 2) * g(i * h) for i in range(n + 1))

# ---------- 3B.1 numbers
crd = {"A": [8, 9, 6, 7], "B": [10, 12, 9, 11], "C": [7, 8, 5, 6]}
G = sum(map(sum, crd.values())); CF = F(G * G, 12); sst = sum(y * y for v in crd.values() for y in v) - CF
sstr = sum(F(sum(v) ** 2, 4) for v in crd.values()) - CF; sse = sst - sstr
assert (G, sse) == (98, 15) and (sstr / 2) / (sse / 9) == F(104, 10)
assert abs(f_tail(10.4, 2, 9) - (1 + 20.8 / 9) ** -4.5) < 1e-6 and round(f_tail(10.4, 2, 9), 4) == 0.0046
assert abs(f_tail(4.2565, 2, 9) - 0.05) < 1e-4                      # F(0.05; 2, 9) = 4.26
rbd = [[9, 9, 9, 13], [9, 11, 10, 14], [7, 9, 8, 12]]
CF = F(120 ** 2, 12); T = [sum(r[j] for r in rbd) for j in range(4)]; B = [sum(r) for r in rbd]
st = sum(F(t * t, 3) for t in T) - CF; sb = sum(F(b * b, 4) for b in B) - CF; se = sum(y * y for r in rbd for y in r) - CF - st - sb
assert (T, B, st, sb, se) == ([25, 29, 27, 39], [40, 44, 36], F(116, 3), 8, F(4, 3))
assert (st / 3) / (se / 6) == 58 and (sb / 2) / (se / 6) == 18 and abs(f_tail(4.757, 3, 6) - 0.05) < 1e-4
assert (st / 3) / ((sb + se) / 8) == F(232, 21) and round(232 / 21, 1) == 11.0                      # the same data without the block row

with lesson("seed/lesson_design_t1.json", "4.3", "teaching rewrite (teach_de1.py): the takeaways of both worked examples quoted F values "
            "(147.0 and 20.4) that contradicted their own working; corrected to 10.4 and 58. Repeated reasons replaced by the reason for each step.") as L:
    L["s4.steps.0.why"] = "Treatment SS will need the three totals. Total SS will need the sum of the squared observations. Collect both now and the rest is substitution."
    L["s4.steps.2.why"] = "This is all the variation there is: how far the 12 yields spread around the grand mean, whatever the cause. Every later row is a share of this number."
    L["s4.steps.3.why"] = "This share comes from the treatment means being different. Each squared total is divided by 4 because each total adds 4 plots."
    L["s4.after"] = ("F = 10.4 on (2, 9) degrees of freedom. The 5% critical value is 4.26, so reject equal treatment means (the p-value is about 0.005).\n"
                     "What this says: the three fertiliser means are not all equal.\nWhat it does not say: which pairs differ. That needs a follow-up comparison.")
    # the table showed 8, 10, 9, 13 for block 1 and totals 24, 30: not the problem's data, and with them the error would be 0
    L["s8.table.rows"] = [[str(i + 1)] + [str(v) for v in r] + [str(sum(r))] for i, r in enumerate(rbd)] + \
        [["Treatment total"] + [str(sum(r[j] for r in rbd)) for j in range(4)] + ["120"]]
    st = L["s8.steps"]
    L["s8.steps"] = [
        step("Count the layout and calculate the correction factor.", "a = 4; b = 3; N = 12; G = 120\nCF = 120²/12 = 1200", "Every block holds all four treatments once, so this is a complete RBD with one observation per cell."),
        step("Calculate the total sum of squares.", "Σy² = 1248\nSS_Total = 1248 − 1200 = 48", "Square the 12 responses, add them, then subtract CF. The result is the spread around the grand mean, 10."),
        step("Calculate the treatment sum of squares from the column totals.", "T = (25, 29, 27, 39)\nSS_T = (25² + 29² + 27² + 39²)/3 − 1200 = 116/3", "Divide by 3, because each treatment total adds 3 plots, one from each block."),
        step("Calculate the block sum of squares from the row totals.", "B = (40, 44, 36)\nSS_B = (40² + 44² + 36²)/4 − 1200 = 8", "Divide by 4 this time, because each block total adds 4 plots. Always divide by the number of observations inside the total."),
        step("What is left is error.", "SS_E = 48 − 116/3 − 8 = 4/3", "Take out what treatments explain and what blocks explain. The remainder is the plot-to-plot variation the model cannot explain."),
        step("Share out the degrees of freedom.", "df_T = 4 − 1 = 3\ndf_B = 3 − 1 = 2\ndf_E = 3 × 2 = 6\ndf_Total = 12 − 1 = 11", "Check before going on: 3 + 2 + 6 = 11. If this fails, a row is wrong."),
        step("Turn each sum of squares into a mean square.", "MS_T = (116/3)/3 = 116/9\nMS_E = (4/3)/6 = 2/9", "A sum of squares grows with its degrees of freedom. Dividing makes the two rows comparable."),
        step("Form the treatment F statistic.", "F_T = (116/9)/(2/9) = 58, with df (3, 6)", "The denominator is the residual mean square, the variation left after the block differences have been taken out."),
    ]
    L["s8.after"] = ("F = 58 on (3, 6) degrees of freedom. The 5% critical value is 4.76, so the treatment means are not all equal.\n"
                     "Now see what blocking bought. Leave the blocks out, and their SS of 8 falls into the error: 8 + 4/3 = 28/3 on 8 df. The same treatments then give F = 11.0 instead of 58.\n"
                     "The denominator is always residual MS. Using block MS is the common slip.")

# ---------- 3B.2 numbers
assert F(123 ** 2, 12) == F(5043, 4) and F(36 ** 2 + 46 ** 2 + 41 ** 2, 4) - F(5043, 4) == F(25, 2)
sb2 = F(28 ** 2 + 33 ** 2 + 26 ** 2 + 36 ** 2, 3) - F(5043, 4); assert sb2 == F(251, 12)
assert 1295 - F(5043, 4) - F(25, 2) - sb2 == F(5, 6) and F(25, 4) / F(5, 36) == 45
assert abs(f_tail(5.1433, 2, 6) - 0.05) < 1e-4 and abs(f_tail(19.0, 2, 2) - 0.05) < 1e-4
assert (sb2 + F(5, 6)) / 9 == F(29, 12) and round(float(F(25, 4) / F(29, 12)), 2) == 2.59 and f_tail(2.59, 2, 9) > 0.05
CF = 1024; assert F(30 ** 2 + 34 ** 2 + 32 ** 2, 3) - CF == F(8, 3) and F(28 ** 2 + 34 ** 2 + 34 ** 2, 3) - CF == 8 and F(29 ** 2 + 34 ** 2 + 33 ** 2, 3) - CF == F(14, 3)
assert 20 - F(8, 3) - 8 - F(14, 3) == F(14, 3)

with lesson("seed/lesson_design_t2.json", "4.4", "teaching rewrite (teach_de1.py): the two worked ANOVAs told as one move per step with a reason for each, "
            "guided solutions given their algebra, and the gain from blocking computed (F = 45 with operators blocked, 2.59 without).") as L:
    L["s0.ask.q"] = "Four plots lie along a slope, and yield falls as you go down it. Why is it a poor plan to give treatment A the top two plots and treatment B the bottom two?"
    L["s0.ask.nudge"] = "If A does better, name two different reasons that could explain it."
    L["s1.body.0"] = ("Suppose a crop experiment compares fertilisers. Look at the field first.\n"
                      "Plots all alike: allocate the fertilisers completely at random. That is a CRD.\n"
                      "Fertility changes along one slope: group similar plots into blocks, and randomise all the fertilisers inside each block. That is an RBD.\n"
                      "Fertility changes in two crossed directions, north–south and east–west: a Latin square blocks rows and columns at the same time.")
    L["s5.steps"] = [
        step("Count the layout and calculate CF.", "a = 3, b = 4, N = 12, G = 123\nCF = 123²/12 = 1260.75", "Each of the four operators tested all three settings, so operators are complete blocks."),
        step("Calculate total SS.", "Σy² = 1295\nSS_Total = 1295 − 1260.75 = 34.25", "This is all the variation there is to share out."),
        step("Take out the share due to settings.", "SS_T = (36² + 46² + 41²)/4 − 1260.75 = 12.5", "Each setting total adds 4 readings, one per operator, so divide by 4."),
        step("Take out the share due to operators.", "SS_B = (28² + 33² + 26² + 36²)/3 − 1260.75 = 251/12 = 20.9167", "Each operator total adds 3 readings, so divide by 3. This share is larger than the settings' share: operators differ a lot."),
        step("What is left is error.", "SS_E = 34.25 − 12.5 − 20.9167 = 0.8333 = 5/6", "Very little is left once settings and operators are accounted for."),
        step("Share out the degrees of freedom.", "df_T = 2\ndf_B = 3\ndf_E = 2 × 3 = 6\ndf_Total = 11", "Check: 2 + 3 + 6 = 11."),
        step("Turn the two rows of the test into mean squares.", "MS_T = 12.5/2 = 6.25\nMS_E = (5/6)/6 = 5/36", "The test compares settings with error. The operator row is not part of the ratio."),
        step("Form F.", "F_T = 6.25/(5/36) = 45, with df (2, 6)", "6.25 ÷ (5/36) = 6.25 × 7.2 = 45."),
    ]
    L["s5.after"] = ("F = 45 on (2, 6) degrees of freedom, far above the 5% critical value of 5.14.\n"
                     "See what the blocks did. Had we ignored operators, their 20.9167 would sit in the error row: 21.75 on 9 df, a mean square of 2.4167, and F = 2.59. The same readings would then not be significant.\n"
                     "Blocking did not change the settings. It removed the noise that was hiding them.")
    L["s5.ask"] = {"q": "The operators differ from one another. Where will that variation go in the ANOVA table, and where would it have gone in a CRD?", "nudge": "One table has a row for it. The other has only treatments and error."}
    L["s7.steps"] = [
        step("Check the Latin property.", "Each row holds A, B, C once; each column holds A, B, C once.", "Being square is not enough. If a letter repeats in a row, treatment and row differences are mixed and the formulas below do not apply."),
        step("Calculate CF and total SS.", "G = 96, N = 9\nCF = 96²/9 = 1024\nSS_Total = 1044 − 1024 = 20", "Nine readings with a mean of 96/9. Their squares add to 1044."),
        step("Collect three sets of totals.", "Rows: 30, 34, 32\nColumns: 28, 34, 34\nTreatments: A = 29, B = 34, C = 33", "The same nine readings are added up three ways. Each set must come to 96, which is a free check."),
        step("Calculate the three model sums of squares.", "SS_Row = (30² + 34² + 32²)/3 − 1024 = 8/3\nSS_Column = (28² + 34² + 34²)/3 − 1024 = 8\nSS_Treatment = (29² + 34² + 33²)/3 − 1024 = 14/3", "One formula used three times. Every total adds 3 readings, so every divisor is 3."),
        step("What is left is error.", "SS_Error = 20 − 8/3 − 8 − 14/3 = 14/3", "Three sources are removed here, not two. That is the cost and the benefit of the second blocking direction."),
        step("Share out the degrees of freedom.", "Rows 2, columns 2, treatments 2, error 2, total 8", "Error df = (p − 1)(p − 2) = 2 × 1 = 2. Check: 2 + 2 + 2 + 2 = 8."),
        step("Form the treatment F.", "MS_T = (14/3)/2 = 7/3\nMS_E = (14/3)/2 = 7/3\nF_T = 1", "The treatments vary by exactly as much as the error does, so there is no evidence of a difference."),
    ]
    L["s7.after"] = ("F = 1 on (2, 2) degrees of freedom: no evidence that the treatments differ.\n"
                     "Look at the error df. With only 2, the 5% critical value is 19.0, so even a real difference would be hard to detect. A 3 × 3 square controls two nuisance directions but leaves almost nothing to estimate the error with.")
    L["s7.ask"] = {"q": "In a 3 × 3 square, rows, columns and treatments each take 2 degrees of freedom. How many of the 8 are left for error?", "nudge": "Start at 9 − 1 = 8 and subtract three times."}
    L["s8.solution"] = [step("Name the two roles.", "Treatments: a = 4\nBlocks (batches): b = 5"), step("Test for completeness: does every batch hold every treatment?", "Yes, each batch holds all 4 treatments once, so N = 4 × 5 = 20"),
                        step("One nuisance factor and complete blocks: a complete RBD. Randomise inside each batch, then count df.", "df_E = (4 − 1)(5 − 1) = 12\n3 + 4 + 12 = 19 = 20 − 1")]
    L["s9.solution"] = [step("Rows, columns and treatments each have five levels.", "5 − 1 = 4 df each"), step("Error df.", "(5 − 1)(5 − 2) = 4 × 3 = 12"), step("Check against the total.", "4 + 4 + 4 + 12 = 24 = 25 − 1")]
    L["s11.solution"] = [step("Count the nuisance directions.", "Light by row, temperature by column: two directions"), step("Check that a square is possible.", "4 treatments = 4 rows = 4 columns"),
                         step("Use a 4 × 4 Latin square, randomised by shuffling whole rows and whole columns, never single cells.", "df: 3 + 3 + 3 + 6 = 15 = 16 − 1")]

# ---------- 3B.3 numbers
c = {"--": 9, "+-": 13, "-+": 11, "++": 19}; assert (c["+-"] + c["++"] - c["--"] - c["-+"]) / 2 == 6 and (c["-+"] + c["++"] - c["--"] - c["+-"]) / 2 == 4
Ca, Cb, Cab = 13 + 19 - 9 - 11, 11 + 19 - 9 - 13, 9 + 19 - 13 - 11; assert (Ca, Cb, Cab) == (12, 8, 4) and [F(2 * x * x, 4) for x in (Ca, Cb, Cab)] == [72, 32, 8]
assert abs(f_tail(7.7086, 1, 4) - 0.05) < 2e-4

with lesson("seed/lesson_design_t3.json", "4.3", "teaching rewrite (teach_de1.py): each step of both worked examples now has its own reason, the contrast that gives each "
            "sum of squares is shown (12, 8, 4 giving 72, 32, 8), and the two conventions for the size of an interaction are separated.") as L:
    L["s0.ask"] = {"q": "You change temperature alone, then pressure alone. Which question can these two experiments never answer?", "nudge": "What happens when both are high?"}
    L["s0.body.0"] = ("Bake a cake at two temperatures and for two lengths of time. The best time depends on the temperature, so testing one at a time will mislead you.\n"
                      "Three words name the parts. A factor is something you control, such as temperature. A level is a chosen setting of it, such as 180°. A treatment combination is one level of every factor: 180° for 30 minutes.")
    L["s2.body.1"] = ("Write the cell means as y₁₁ (both low), y₂₁ (A high only), y₁₂ (B high only) and y₂₂ (both high).\n"
                      "    A effect = [(y₂₁ + y₂₂) − (y₁₁ + y₁₂)]/2\n    B effect = [(y₁₂ + y₂₂) − (y₁₁ + y₂₁)]/2\n"
                      "Read the first one aloud: the average of the two A-high cells, minus the average of the two A-low cells. The 2 is there because each average covers two cells.")
    L["s3.blocks.1.body"] = ("AB contrast = (A effect at B+) − (A effect at B−)\nIf this is not zero, the A effect changes with B. If it is zero, the two lines of an interaction plot are parallel. The lines below are not.\n"
                             "Books differ on scale: many divide this difference by 2 and call that the AB effect. The sign, the F test and the conclusion are the same. Check which one the question defines.")
    L["s5.steps.0.why"] = "Average the two A-high cells, average the two A-low cells, and subtract. Each average contains one low-pressure and one high-pressure cell, so pressure is balanced out."
    L["s5.steps.1.why"] = "The same four numbers, now split by pressure instead of temperature. Nothing new is measured. This is why a factorial is efficient."
    L["s5.steps.2.why"] = "Raising the temperature adds 4 at low pressure but 8 at high pressure. The gap, 4, is the interaction. If both had been 6, it would be 0."
    L["s5.after"] = ("A = 6 and B = 4 are averages. The interaction, 4, warns that neither average holds everywhere: raising the temperature is worth 4 or 8, never 6.\n"
                     "The habit to keep: compute the simple effects first, and quote a main effect only after comparing them.")
    L["s5.ask"] = {"q": "Look back at the four cell means. Does raising the temperature help by the same amount at both pressures?", "nudge": "Compare 13 − 9 with 19 − 11."}
    L["s7.steps"] = [
        step("Find the grand total and total SS.", "G = 104, N = 8\nCF = 104²/8 = 1352\nSS_Total = 1472 − 1352 = 120", "The squares of the eight readings add to 1472."),
        step("Write the three contrasts in the cell means 9, 13, 11, 19.", "C_A = −9 + 13 − 11 + 19 = 12\nC_B = −9 − 13 + 11 + 19 = 8\nC_AB = 9 − 13 − 11 + 19 = 4", "Each contrast gives a plus or a minus to every cell. The AB signs are the A signs times the B signs."),
        step("Turn each contrast into a sum of squares.", "SS = r·C²/4, with r = 2\nSS_A = 2 × 144/4 = 72\nSS_B = 2 × 64/4 = 32\nSS_AB = 2 × 16/4 = 8", "The 4 is the sum of the squared signs. These contrasts are orthogonal, so the three add up exactly: SS_Treat = 112."),
        step("Find pure error from inside the cells.", "Each cell gives (−1)² + (+1)² = 2\nSS_E = 4 × 2 = 8", "Two units with the same treatment differ only by chance. Check: 72 + 32 + 8 + 8 = 120."),
        step("Complete the F tests.", "df: A, B and AB have 1 each; error 4; total 7\nMS_E = 8/4 = 2\nF_A = 72/2 = 36\nF_B = 32/2 = 16\nF_AB = 8/2 = 4", "Each effect has 1 df, so its mean square equals its sum of squares."),
    ]
    L["s7.after"] = ("The 5% critical value of F(1, 4) is 7.71. So A (36) and B (16) are significant, and the interaction (4) is not.\n"
                     "The cell means did show an interaction of 4. With only four error df, this experiment cannot tell it from chance. Not significant does not mean absent.")
    L["s12.scenario.body"] = ["The hospital wants better record-keeping. It compares a standard and an intensive training course, with and without text reminders. Four combinations, and every one is given to several independent teams, so this is a replicated 2² factorial.",
        "The result: without reminders, intensive training helps a lot. With reminders, it adds almost nothing, because the reminders already prevent most of the mistakes that training would have prevented.",
        "Now read a single average training effect. It would say that intensive training helps a moderate amount, which is true for no team in the hospital. The useful answer has two parts: train intensively where there are no reminders, and save the cost where there are."]

# ---------- 3B.4 numbers
N = [[1,1,1,0,0,0],[1,0,0,1,1,0],[0,1,0,1,0,1],[0,0,1,0,1,1]]
assert all(sum(x) == 3 for x in N) and sum(a * b for a, b in zip(N[0], N[1])) == 1
for v, b, r, k, lam in [(5, 10, 6, 3, 3), (7, 14, 6, 3, 2), (6, 10, 5, 3, 2), (9, 12, 4, 3, 1), (4, 6, 3, 2, 1)]: assert b * k == v * r and lam * (v - 1) == r * (k - 1)
assert 43 * 7 == 43 * 7 and 1 * 42 == 7 * 6     # (43, 43, 7, 7, 1): both identities hold; no such design exists (Bruck-Ryser, projective plane of order 6)

with lesson("seed/lesson_design_t4.json", "4.3", "teaching rewrite (teach_de1.py): every worked and guided step now has its own reason, the guided solution shows the working "
            "instead of repeating the answer, stock paragraphs were replaced, and (43, 43, 7, 7, 1) is given as a parameter set that passes both identities although no design exists.") as L:
    L["s0.body.0"] = ("A judge can taste three wines before the palate tires, but there are seven wines to compare. No judge can taste them all.\n"
                      "Each judge is a block. A block that cannot hold all v treatments, and holds only k of them with k < v, is an incomplete block.")
    L["s0.body.1"] = ("Which three should each judge taste? If wines 1 and 2 meet often but wines 1 and 7 never meet, some comparisons are sharp and others are weak.\n"
                      "A balanced incomplete block design (BIBD) makes it fair: every block has k treatments, every treatment appears r times, and every pair meets in exactly λ blocks.")
    L["s0.items.0.refresh"] = ["Count what one block holds. If it holds all v treatments, it is complete. If it holds only k of them, with k < v, it is incomplete.", "Example: 7 wines and 3 glasses per judge gives v = 7 and k = 3.", "Incomplete does not mean balanced. Balance is an extra property about pairs."]
    L["s0.ask"] = {"q": "Seven wines, three per judge. Why is it not enough that every wine is tasted equally often?", "nudge": "Think about one particular pair of wines. Does any judge ever compare them directly?"}
    L["s1.body.0"] = "Five letters describe the design.\nv: number of treatments\nb: number of blocks\nk: treatments in each block\nr: blocks containing each treatment\nλ: blocks containing each pair of treatments"
    L["s1.body.1"] = "Sort them by what they count. v and b count the whole design. k looks inside one block. r follows one treatment. λ follows one pair. Most exam slips are a mix-up between the last two."
    L["s1.scenario.body"] = ["An agricultural station has five wheat varieties, but its blocks of uniform soil hold only three plots. It uses ten blocks, one for every possible set of three varieties.",
        "Follow one variety, say variety 1. It is in 6 of the 10 blocks, so r = 6. Now follow one pair, varieties 1 and 2. A block holding both needs one more variety, and there are three choices, so λ = 3.",
        "Check by counting plots. Ten blocks of three make 30 plots. Five varieties grown six times each also make 30. The two counts must agree, and that is the first identity in the next scene."]
    L["s2.blocks.0.body"] = "Count every plot in the experiment, block by block. There are b blocks with k plots each, so there are bk plots."
    L["s2.blocks.1.body"] = "Now count the same plots treatment by treatment. There are v treatments, each used r times, so there are vr plots.\nThe same plots were counted twice, so the two totals are equal:\n    bk = vr"
    L["s2.blocks.2.body"] = "If bk and vr differ, no such design exists and you can stop. If they agree, you have checked only the plots. Nothing has been said yet about pairs."
    L["s3.problem"] = "A design has v = 7 treatments, b = 14 blocks and k = 3 treatments per block. Find r, the number of blocks containing each treatment."
    L["s3.hints"] = ["Direction: count the plots in two ways, by block and by treatment.", "Method: the two counts give bk = vr.", "Next step: work out bk, then divide by the number of treatments."]
    L["s3.solution"] = [step("Count the plots by blocks.", "bk = 14 × 3 = 42"), step("Count the same plots by treatments.", "vr = 7r"), step("The two counts are equal, so solve for r.", "7r = 42\nr = 6")]
    L["s3.answer"] = "r = 6: each treatment appears in six of the 14 blocks."
    L["s3.check"] = "bk = 14 × 3 = 42 and vr = 7 × 6 = 42."
    L["s3.steps"] = []
    L["s4.blocks.0.body"] = "Follow one treatment, say treatment 1. It appears in r blocks. In each of them it shares the block with k − 1 others. So it has r(k − 1) meetings in all."
    L["s4.blocks.1.body"] = "Now count the same meetings partner by partner. Treatment 1 has v − 1 possible partners and meets each of them λ times, which is λ(v − 1) meetings.\nThe two counts are equal:\n    λ(v − 1) = r(k − 1)"
    L["s4.blocks.2.body"] = "r counts blocks containing one treatment. λ counts blocks containing a pair. A pair cannot meet more often than either member appears, so λ is never larger than r. In a BIBD with k < v it is strictly smaller."
    L["s5.steps"] = [step("Start with the identity that has only one unknown.", "λ(v − 1) = r(k − 1)\n5λ = 5 × 2 = 10\nλ = 2", "v, r and k are given, so the pair identity gives λ at once. The plot identity would give b but tells you nothing about λ."),
                     step("Now count the plots to get b.", "bk = vr\n3b = 6 × 5 = 30\nb = 10", "Both answers are whole numbers. If either had been a fraction, no such design could exist.")]
    L["s5.after"] = "λ = 2 and b = 10. Two identities and five letters: give any three letters that fix the rest, and the other two follow. Look for the identity with a single unknown and start there."
    L["s6.body.0"] = "Write the design as a table of 0s and 1s. Give each treatment a row and each block a column. Put 1 where the treatment is in the block and 0 where it is not. This v × b table is the incidence matrix N."
    L["s6.body.1"] = "Read it both ways. Along a row, the 1s count the blocks containing that treatment, so each row adds to r. Down a column, the 1s count the treatments in that block, so each column adds to k. The number of 1s altogether is vr, which is also bk."
    L["s6.scenario.body"] = ["Four fertilisers are compared in blocks that hold only two plots. The blocks are all six possible pairs: 12, 13, 14, 23, 24 and 34. So N has 4 rows and 6 columns.",
        "Row 1 has a 1 under blocks 12, 13 and 14 and a 0 elsewhere: (1, 1, 1, 0, 0, 0). It adds to 3, so fertiliser 1 is used three times. The column for block 13 has a 1 in rows 1 and 3 and adds to 2, the block size.",
        "The table stores the whole layout in a form a computer can use. Multiply row 1 by row 2, entry by entry, and add: you get 1, the number of blocks where fertilisers 1 and 2 meet. That idea returns in a later scene as NN′."]
    L["s7.steps.0.math"] = "N = [[1,1,1,0,0,0],[1,0,0,1,1,0],[0,1,0,1,0,1],[0,0,1,0,1,1]]"
    L["s7.steps.0.why"] = "The columns are in the order 12, 13, 14, 23, 24, 34. The first column is block 12, so it has 1s in rows 1 and 2."
    L["s7.steps.1.why"] = "Rows answer questions about a treatment, and columns answer questions about a block. All rows agree and all columns agree, so r and k are properly defined."
    L["s7.steps.2.why"] = "Multiply two different rows entry by entry. A 1 appears only where both treatments are in the block, so the sum counts their shared blocks. Every pair gives the same count, and that is what balanced means."
    L["s7.steps.3.why"] = "These check the arithmetic. They come last because the design was already proved balanced by looking at every pair."
    L["s7.after"] = "This is a BIBD with v = 4, b = 6, r = 3, k = 2 and λ = 1. The one step that proves balance is the third: every pair was checked. The identities alone could not have shown it."
    L["s8.blocks.0.body"] = "Multiply row i of N by itself, entry by entry, and add. Since 1 × 1 = 1 and 0 × 0 = 0, this counts the 1s in the row. That is r, so every diagonal entry of NN′ is r."
    L["s8.blocks.1.body"] = "Multiply row i by a different row j. You get a 1 only for a block containing both treatments. The sum counts their shared blocks, which is λ. So every off-diagonal entry of NN′ is λ."
    L["s8.blocks.2.body"] = ("A matrix with r on the diagonal and λ everywhere else can be written in one line:\n    NN′ = (r − λ)I + λJ\nI is the identity matrix and J is the matrix of all 1s. λJ puts λ in every cell, and (r − λ)I then lifts the diagonal from λ to r.")
    L["s9.blocks.0.body"] = "Every BIBD must have whole-number parameters with k < v, and must satisfy both identities: bk = vr and λ(v − 1) = r(k − 1). Fail any one of these and the design is impossible."
    L["s9.blocks.1.body"] = ("Passing them proves nothing about existence. Take v = b = 43, r = k = 7, λ = 1. Both identities hold: 43 × 7 = 43 × 7, and 1 × 42 = 7 × 6. Yet it is a proved theorem that no such design exists.\n"
                             "In an exam, say the parameters are feasible. Say the design exists only if you can construct it or cite a theorem.")
    L["s10.hints"] = ["Direction: decide whether each symbol follows one treatment or a pair.", "Method: r follows one treatment and λ follows a pair.", "Next step: read off which number answers how many blocks contain a given treatment."]
    L["s12.steps"] = [step("Use the pair identity, which has one unknown.", "λ(9 − 1) = 4(3 − 1)\n8λ = 8\nλ = 1", "Each treatment has 8 partners and 4 × 2 = 8 meetings, so it meets every partner exactly once."),
                      step("Use the plot identity for b.", "3b = 9 × 4 = 36\nb = 12", "Twelve blocks of three hold 36 plots, which is nine treatments grown four times.")]
    L["s12.after"] = "λ = 1 and b = 12. You have already seen this design: it is the table of twelve blocks shown with the existence rules. So here the parameters are more than feasible: the design exists."
    L["s13.body.0"] = "Name the five counts: v treatments, b blocks, k in a block, r blocks per treatment, λ blocks per pair."
    L["s13.body.1"] = "Rebuild both identities by counting twice: plots give bk = vr, and one treatment's meetings give λ(v − 1) = r(k − 1). In N the rows add to r and the columns to k, and NN′ = (r − λ)I + λJ. Passing the identities does not prove that a design exists."
