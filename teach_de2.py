#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teaching rewrite, Design of Experiments 3B.5 to 3B.8. Every figure in the new text is computed or asserted here."""
import itertools, math, sys; sys.path.insert(0, "tools")
from fractions import Fraction as F
from teach_lib import *

# ---------- 3B.5 numbers
assert (64 + 64) / 2 - (40 + 40) / 2 == 24 and (64 - 60) == (44 - 40) == 4      # A = B + 4, top strip 60, bottom strip 40
se = lambda r: 6 * math.sqrt(2 / r); assert round(se(4), 2) == 4.24 and round(se(16), 2) == 2.12 and abs(se(4) / se(16) - 2) < 1e-12

with lesson("seed/lesson_design_t5.json", "4.3", "teaching rewrite (teach_de2.py): stock reasons, hints and repeated paragraphs replaced; the guided solution now shows its working; "
            "added a computed example of what blocking protects against (24 against a true 4) and of what replication buys.") as L:
    L["s0.body.0"] = ("You grow fertiliser A on the sunny side of a garden and B on the shady side. A wins. Was it the fertiliser or the sun?\n"
                      "No calculation can answer that afterwards. The answer had to be protected before planting, by deciding which plot gets which treatment.")
    L["s0.body.1"] = "That decision is the experimental design. A good one does three jobs. It keeps comparisons fair, it gives an honest estimate of experimental error, and it removes known sources of unwanted variation."
    L["s0.items.0.refresh"] = ["A design is a plan for which unit receives which treatment, and how that is decided.", "Fair: no treatment is given the better units on purpose. Precise: unwanted variation is small. Interpretable: a difference can be traced to the treatment.", "Example: tossing a coin to decide which of two plots gets fertiliser A is already a design decision."]
    L["s0.ask"] = {"q": "Fertiliser A was tested on sunny plots and B on shady plots. Why can no analysis rescue this experiment?", "nudge": "Two things changed together. Can the data tell them apart?"}
    L["s1.body.0"] = "Fisher's three principles each answer a different worry.\nReplication: could this difference be luck? Repeat each treatment on several units.\nRandomisation: did someone favour a treatment? Let chance decide the allocation.\nLocal control: is something else varying? Group similar units and compare inside the groups."
    L["s1.body.1"] = "They work together. Replicating without randomising repeats the same bias many times. Randomising without replicating leaves no way to measure error. Blocking takes out the variation you know about, and randomisation handles the rest."
    L["s1.scenario.body"] = ["The team wants to compare four fertilisers, and the top of the field is richer than the bottom.",
        "Replication: each fertiliser goes on several separate plots, so the ordinary plot-to-plot variation can be measured. Randomisation: inside each group of plots, a random draw decides which fertiliser goes where, so nobody can give a favourite the best corner.",
        "Local control: plots at the same height on the slope are grouped, and every fertiliser is grown in every group. The slope still affects yield, but it affects all four fertilisers equally. Leave out any one principle and a different thing goes wrong."]
    L["s2.blocks.1.body"] = "Replication applies the same treatment to several independent units. It does two things. It shows how much units vary when treated alike, which is the experimental error. It also makes each treatment mean more precise, because var(ȳ) = σ²/r.\nIf each unit has variance σ² and the r units vary independently, the variance of their sum is rσ². Dividing that sum by r to form the mean divides its variance by r², giving σ²/r."
    L["s2.blocks.2.body"] = "Weigh one plot's harvest five times and you learn about the scale, not about plots. Those are repeated measurements on one unit, not automatically independent replicates. Counting them as five replicates makes the error look far too small, and chance differences then look significant."
    L["s3.hints"] = ["Direction: each treatment needs its own separate units.", "Method: number of units = treatments × replicates per treatment.", "Next step: multiply 5 by 4."]
    L["s3.solution"] = [step("Count the treatments and the units each one gets.", "t = 5, r = 4"), step("No unit receives two treatments, so multiply.", "N = t × r = 5 × 4 = 20"), step("See what this buys in the analysis of a CRD.", "Error df = N − t = 20 − 5 = 15")]
    L["s3.steps"] = []
    L["s3.answer"] = "20 experimental units."
    L["s3.check"] = "4 + 4 + 4 + 4 + 4 = 20, one group of four for each treatment."
    L["s4.blocks.1.body"] = "People favour good units without noticing. Randomisation removes the choice. It also gives the analysis its foundation: because the allocation was made by chance, you can ask how often chance alone would give a difference this large.\nImagine repeating the same random allocation many times while keeping the measured outcomes fixed, as they would be if the treatments made no difference. The fraction of allocations that give a difference at least this large is the p-value of the randomisation test."
    L["s4.blocks.2.body"] = "Randomisation does not make the groups identical. One group may still get slightly better units by luck. The promise is about the method: over all possible allocations no treatment is favoured, and the standard error already allows for the luck."
    L["s5.body.0"] = "Suppose one part of the field is richer than the rest, and you know it. Do not leave that to luck. Put similar plots together in a block and grow every treatment inside every block. This is local control."
    L["s5.body.1"] = "Treatments are now compared under like conditions. The differences between blocks get their own row in the ANOVA table instead of inflating the error. Blocking helps when units are alike within blocks and different between them."
    L["s5.scenario.body"] = ["Say the north strip yields 60 with fertiliser B, the south strip yields 40 with B, and A adds 4 anywhere. The true difference is 4.",
        "Badly placed: A gets the two north plots and B the two south plots. A averages 64 and B averages 40, a difference of 24. Most of that is soil.",
        "Blocked: each strip grows both. The north gives 64 against 60 and the south gives 44 against 40. The difference is 4 in each strip, so the average is 4. The strips still differ by 20, but that gap never enters the comparison. Within each strip, a random draw still decides which plot gets A."]
    L["s7.steps"] = [step("Ask the first question: is there a known source of unwanted variation?", "Units are homogeneous; no blocking variable", "The design should follow the nuisance variation, so look for that before counting anything."),
                     step("None, so randomise over all the units.", "Completely randomised design (CRD)", "Blocking here would spend error degrees of freedom and remove nothing in return."),
                     step("Compare with the two cases it is not.", "One nuisance direction: RBD\nTwo crossed nuisance directions: Latin square", "The rule is to count the nuisance directions: none, one or two.")]
    L["s7.after"] = "A CRD. With homogeneous units it is the best choice, not a poor relation of the others: it leaves the most degrees of freedom for error."
    L["s8.blocks.2.body"] = "In a Latin square each treatment must appear once in every row and every column. So you may shuffle whole rows, whole columns and the letters. You may not draw each cell separately, because that breaks the pattern."
    L["s9.blocks.0.body"] = "Precision is about spread: how much would the estimate change if the experiment were repeated? With r units per treatment, a difference of two means has standard error σ√(2/r). Each treatment mean has variance σ²/r, and the two means come from separate groups, so the variance of their difference is σ²/r + σ²/r = 2σ²/r. Standard error is the square root of that variance.\nTake σ = 6. With r = 4 it is 4.24. With r = 16 it is 2.12. Four times the units halves it."
    L["s9.blocks.1.body"] = "Bias is about aim: is the estimate centred on the truth? Randomisation protects the aim. It does nothing for the spread. A tiny randomised experiment is fair but vague."
    L["s9.blocks.2.body"] = "Validity is about reach. An experiment on one farm in one wet year can be precise and unbiased for that farm and that year, and still say little about a dry district."
    L["s10.hints"] = ["Direction: check the three principles one at a time.", "Method: ask how many plots were separately given each treatment, and who chose the plots.", "Next step: count the error df with 3 plots and 3 treatments."]
    L["s10.solution.0"] = step("Replication: count plots, not readings.", "Units = 3, treatments = 3, error df = 3 − 3 = 0. Thirty readings, but no information about plot-to-plot error.")
    L["s12.steps"] = [step("Count the nuisance directions.", "North–south fertility and east–west irrigation: two", "They are crossed: a plot has a position on each. One set of blocks can handle only one of them. Think of each plot as having two labels, one row and one column: the row tracks one gradient and the column tracks the other. A Latin square balances each treatment across both labels by placing it once in every row and once in every column."),
                      step("Group by both at once.", "Rows for fertility, columns for irrigation: a Latin square", "Each treatment appears once in every row and every column, so both gradients affect all treatments equally."),
                      step("Name the principle.", "Local control", "The question asks for the principle, not the design. Grouping similar units is local control, whether it uses one direction or two.")]
    L["s12.after"] = "Local control, carried out by a Latin square. Keep the two levels apart in an answer: replication, randomisation and local control are principles; CRD, RBD and Latin square are designs that use them."

# ---------- 3B.6 numbers
sg = {"(1)": (-1, -1, -1), "a": (1, -1, -1), "b": (-1, 1, -1), "ab": (1, 1, -1), "c": (-1, -1, 1), "ac": (1, -1, 1), "bc": (-1, 1, 1), "abc": (1, 1, 1)}
plus = [k for k, (a, b, c) in sg.items() if a * b * c == 1]; assert sorted(plus) == ["a", "abc", "b", "c"]
assert sum(sg[k][0] * 10 for k in plus) == 0 and sum(sg[k][0] * sg[k][1] * sg[k][2] * 10 for k in plus) == 40
B = [[1, 2, 3, 4], [1, 2, 5, 6], [3, 4, 5, 6]]; lam = lambda i, j: sum(i in b and j in b for b in B)
assert lam(1, 2) == 2 and lam(1, 3) == lam(1, 4) == lam(1, 5) == lam(1, 6) == 1 and 2 * (4 - 1) == 1 * 2 + 4 * 1
a, b, r = 2, 3, 3; assert ((r - 1) * (a - 1), a * (r - 1) * (b - 1)) == (2, 8) and (r - 1) + (a - 1) + 2 + (b - 1) + (a - 1) * (b - 1) + 8 == a * b * r - 1

with lesson("seed/lesson_design_t6.json", "4.3", "teaching rewrite (teach_de2.py): stock reasons, hints and the paragraph repeated in all three scenarios replaced; guided solutions show their working; "
            "added a computed demonstration that a block difference of 10 moves the ABC contrast by 40 and the A contrast by 0.") as L:
    L["s0.body.0"] = "Three practical problems, three designs.\nToo many combinations for one block: use confounding.\nOne factor is hard to change: use a split plot.\nPairs cannot all meet equally often: use a PBIBD."
    L["s0.body.1"] = "Each design gives something up on purpose. Confounding gives up one effect, usually a high-order interaction. A split plot gives up precision on the hard-to-change factor. A PBIBD gives up equal pair counts. The exam skill is to say exactly what was given up."
    L["s0.items.0.refresh"] = ["Confounding: an effect cannot be told apart from a block difference.", "Split plot: large units for one factor, small units inside them for the other.", "PBIBD: the number of blocks a pair shares depends on which class the pair belongs to."]
    L["s0.ask"] = {"q": "An oven takes three hours to change temperature, but baking tins can be swapped in seconds. Which of the three designs fits, and why?", "nudge": "One factor is hard to change and the other is easy."}
    L["s1.body.0"] = "A 2³ factorial has eight runs, but one batch of raw material makes only four. So the runs go into two blocks. Now the two batches may differ, and that difference has to land on some comparison."
    L["s1.body.1"] = "Whichever effect compares block 1 with block 2 is lost. Its contrast now measures the effect plus the batch difference, and nothing can separate them. That effect is confounded with blocks. The design lets you choose which one, so sacrifice the one you need least."
    L["s1.scenario.body"] = ["The eight runs are (1), a, b, ab, c, ac, bc, abc. Give each run its ABC sign, the product of its A, B and C signs. The plus runs are a, b, c and abc. The minus runs are (1), ab, ac and bc. Each set becomes a block.",
        "Suppose the plus block comes from a better batch that adds 10 to every run. The ABC contrast adds the plus runs and subtracts the minus runs, so it rises by 4 × 10 = 40 even if ABC has no effect at all.",
        "Now look at A. Inside the plus block, a and abc have A high, while b and c have A low. The extra 10 enters twice with a plus and twice with a minus, so it cancels. A is safe, and only ABC is lost."]
    L["s2.blocks.0.body"] = "Every replicate uses the same split, for example always by ABC. Then ABC is lost completely, and every other effect is estimated from all the replicates."
    L["s2.blocks.1.body"] = "Different replicates use different splits: say ABC in the first, AB in the second. AB is then estimated from the replicates where it was not confounded, and so is ABC. Each loses some information, and neither loses all of it."
    L["s2.blocks.2.body"] = "Choose complete confounding when one interaction does not matter. Choose partial confounding when you want some information on every effect. The total information given up is similar. What changes is how it is shared. With three replicates, a fully confounded effect is unavailable in all three. Under this partial plan each of the three named effects is still available in two replicates, so each keeps two thirds of its replicate information."
    L["s3.hints"] = ["Direction: the eight runs are shared equally between the blocks.", "Method: block size = runs ÷ blocks, and block df = blocks − 1.", "Next step: work out 8 ÷ 2 and 2 − 1."]
    L["s3.solution"] = [step("Share the runs equally.", "Block size = 8/2 = 4"), step("Count the block degrees of freedom.", "Block df = 2 − 1 = 1"),
                        step("Match this with the effects.", "8 − 1 = 7 effects, each with 1 df. One block df means exactly one effect is confounded.")]
    L["s3.steps"] = []
    L["s3.answer"] = "Four combinations per block and one block degree of freedom, so one factorial effect is confounded."
    L["s4.blocks.0.body"] = "Give each run a sign for each factor: + if high, − if low. Multiply to get an interaction's sign.\nFor run ab: A = +, B = +, C = −, so ABC = −."
    L["s4.blocks.1.body"] = "To confound ABC, put the runs with ABC = + in one block and those with ABC = − in the other. The ABC contrast is then exactly block + minus block −.\nTo read a design you are given, reverse this: find the sign column that is constant inside every block."
    L["s4.blocks.2.body"] = "With two blocks, only one contrast is lost. In each block A, B, C, AB, AC and BC still take both signs twice, so the block difference cancels out of them."
    L["s5.body.0"] = "Watering a field needs a pipe that covers a large area. Changing the seed needs only a small patch. So water is set for a large area, called a whole plot, and each whole plot is divided into small subplots for the seeds."
    L["s5.body.1"] = "Now count the units. Six whole plots with three subplots each give 18 readings, but water was assigned only six times. Seed was assigned 18 times. The two factors have different amounts of replication, so they need two different error terms."
    L["s5.scenario.body"] = ["A farm tests two irrigation levels and three seed varieties in three replicates. Each replicate has two whole plots. A random draw decides which one gets the heavier irrigation. Then each whole plot is cut into three subplots, and a second random draw places the three varieties.",
        "There are 2 × 3 × 3 = 18 yields. Whole-plot error has (3 − 1)(2 − 1) = 2 df. Subplot error has 2(3 − 1)(3 − 1) = 8 df. Within each replicate, compare the two whole plots to get one irrigation difference. Three replicates give three such differences. Fitting their common irrigation effect leaves two independent differences, which are the 2 df of the whole-plot error.",
        "So irrigation is judged on 2 error df and variety on 8. A real irrigation effect is harder to detect. That is the price of moving the pipe only six times instead of 18."]
    L["s6.blocks.2.body"] = "Three subplots in one whole plot share the same water, the same pipe and the same patch of soil. If the pipe leaks, all three suffer together. They are three readings on one irrigation unit, not three irrigation replicates."
    L["s7.hints"] = ["Direction: for each effect, ask which unit it was randomised to.", "Method: an effect is tested against the variation between units of that size.", "Next step: B changes from subplot to subplot. Does AB?"]
    L["s7.solution"] = [step("A was randomised to whole plots, so compare it with whole-plot variation.", "F_A = MS_A / MS_(whole-plot error)"),
                        step("B was randomised to subplots, so compare it with subplot variation.", "F_B = MS_B / MS_(subplot error)"),
                        step("AB asks whether the B differences change with A. B differences are measured inside whole plots, so whole-plot effects cancel.", "F_AB = MS_AB / MS_(subplot error)")]
    L["s7.steps"] = []
    L["s7.check"] = "Only the effect applied to whole plots uses whole-plot error. Anything measured inside whole plots uses subplot error."
    L["s8.blocks.0.body"] = "There are fewer whole plots than subplots, so whole-plot error has fewer degrees of freedom. Whole plots also lie further apart, so they usually differ more, and the error mean square is usually larger."
    L["s8.blocks.1.body"] = "So the hard-to-change factor is usually estimated less precisely, and the easy factor and the interaction more precisely. If you can choose, put the factor you care about most in the subplots."
    L["s8.blocks.2.body"] = "The common mistake is an ordinary two-way ANOVA with one error term. It counts every subplot as a replicate for irrigation. The irrigation F is then usually too large, and chance differences look significant."
    L["s9.body.0"] = "A BIBD asks a lot: every pair must meet equally often. For many values of v, k and r this is impossible, or needs far more blocks than you can afford."
    L["s9.body.1"] = "A partially balanced design (PBIBD) relaxes that in an organised way. Sort the pairs into classes, called associate classes. Pairs in class 1 meet λ₁ times and pairs in class 2 meet λ₂ times. Inside a class, all pairs are treated alike."
    L["s9.scenario.body"] = ["Look at the design above: six treatments in blocks {1,2,3,4}, {1,2,5,6} and {3,4,5,6}. Think of the treatments as three couples: 1 and 2, 3 and 4, 5 and 6.",
        "Couples always travel together. Treatments 1 and 2 share two blocks, so λ₁ = 2. Treatments from different couples, such as 1 and 3, share one block, so λ₂ = 1.",
        "Check from treatment 1. It appears in r = 2 blocks and meets 3 others in each, which is 6 meetings. Counted by class: one partner met twice, plus four others met once, is 2 + 4 = 6. The counts agree. This is the BIBD identity with one term for each class."]
    L["s10.blocks.0.body"] = "Fix one treatment. Its first associates are the treatments in class 1 with it, its second associates are those in class 2, and so on. Every treatment has the same number of i-th associates, written nᵢ."
    L["s10.blocks.1.body"] = "λᵢ is the number of blocks shared by a pair of i-th associates. Counting one treatment's meetings in two ways gives\n    n₁λ₁ + n₂λ₂ = r(k − 1)\nIf λ₁ = λ₂ = λ, this becomes λ(v − 1) = r(k − 1), the BIBD identity. Fix one treatment. It meets n1 first associates λ₁ times each and n2 second associates λ₂ times each; together those are all its meetings. Independently, it appears in r blocks with k−1 other treatments per block, giving r(k−1)."
    L["s10.blocks.2.body"] = "Partial does not mean careless. You cannot call any unequal design a PBIBD. The classes must follow an association scheme, so that the pair counts depend only on the class."
    L["s12.steps"] = [step("Write down the pair counts.", "λ₁ = 2, λ₂ = 1", "Balance is a statement about pairs, so go straight to how often pairs meet."),
                      step("Compare them with what a BIBD needs.", "BIBD: one λ for every pair. Here 2 ≠ 1.", "One unequal pair is enough to rule out a BIBD."),
                      step("Name what is left.", "Two associate classes, one λ for each: a PBIBD", "The counts are unequal but organised by class, and that is what partially balanced means.")]
    L["s12.after"] = "No. It is partially balanced, with λ₁ = 2 and λ₂ = 1. Had the two values been equal, the classes would no longer matter and the pair balance would be that of a BIBD."
    L["s13.body.0"] = "Confounding: a block difference and an effect share one contrast, so that effect is lost. Partial confounding changes the lost effect from one replicate to the next.\nSplit plot: A is on whole plots and tested against whole-plot error. B and AB are tested against subplot error."
    L["s13.body.1"] = "PBIBD: pairs are sorted into associate classes, and class i meets λᵢ times. Before any analysis, ask two questions. Which unit was each factor randomised to? How often does each pair meet?"

# ---------- 3B.7 numbers
x = F(3 * 20 + 3 * 18 - 48, 4); assert x == F(33, 2) and F(20 + x) / 3 + F(18 + x) / 3 - F(48 + x) / 9 == x
assert round(float((20 + x) / 3), 2) == 12.17 and (18 + x) / 3 == F(23, 2) and round(float((48 + x) / 9), 2) == 7.17
bad = F(3 * 20 + 3 * 18 - (48 + 10), 4); assert bad == 14
y = F(3 * (14 + 12 + 13) - 60, 2); assert y == F(57, 2) and F(14 + y + 12 + y + 13 + y) / 3 - 2 * F(30 + y) / 9 == y and F(39 + 3 * y, 3) == F(83, 2) and F(30 + y, 9) == F(13, 2)
assert (5 - 1) * (4 - 1) == 12 and 4 + 3 + 11 == 18

with lesson("seed/lesson_design_t7.json", "4.4", "teaching rewrite (teach_de2.py): shows where the missing-plot formula comes from (the value whose residual is zero) and checks both worked estimates against it; "
            "computes the effect of the double count (14 instead of 16.5); stock reasons, hints and repeated paragraphs replaced; guided solutions show their working.") as L:
    L["s0.body.0"] = "A cow walks through one plot the night before harvest. You planned nine yields and have eight. The simple RBD formulas need every treatment in every block, and one cell is now empty."
    L["s0.body.1"] = "The classical repair is to fill the cell with the value the model itself would predict, finish the ANOVA, and then pay for it with one error degree of freedom. The filled value is a calculation aid. It is not the lost harvest."
    L["s0.items.0.refresh"] = ["In a complete RBD every treatment meets every block once, so block differences cancel out of treatment totals.", "Lose one cell, and one treatment total has a block missing. It is no longer comparable with the others.", "Example: if the lost plot was in the best block, that treatment looks worse than it is."]
    L["s0.ask"] = {"q": "One treatment lost its plot in the most fertile block. If you just averaged the plots that are left, would that treatment look better or worse than it should?", "nudge": "It misses the block where every other treatment did well."}
    L["s1.body.0"] = "Start with the layout, because the formula depends on it.\nRBD: the lost plot sits in one block and has one treatment. You need two totals.\nLatin square: it sits in one row and one column and has one treatment. You need three."
    L["s1.scenario.body"] = ["Three treatments are grown in three blocks, and the plot with treatment 2 in block 3 is lost. Two totals pass through the empty cell.",
        "B is the block total: add the two plots that survive in block 3. T is the treatment total: add the two plots that survive for treatment 2. G is the total of all eight surviving plots.",
        "All three are sums of real harvests. Nothing has been guessed yet. The number of treatments is t = 3 and the number of blocks is r = 3. Write these five values down first, with their labels. Most lost marks come from swapping t with r, or B with T."]
    L["s2.blocks.0.body"] = "    x̂ = (rB + tT − G)/[(t − 1)(r − 1)]\nt is the number of treatments and r is the number of blocks."
    L["s2.blocks.1.body"] = "B is the total of the affected block, T the total of the affected treatment, and G the grand total. All three leave out the missing plot.\nWatch the cross-pairing: B is multiplied by r and T by t."
    L["s2.blocks.2.body"] = ("Where it comes from. Choose x so that the empty cell fits the model exactly:\n    x = (block mean) + (treatment mean) − (grand mean)\n    x = (B + x)/t + (T + x)/r − (G + x)/(rt)\n"
                             "Multiply by rt and collect x, and the formula appears. A cell that fits exactly adds nothing to the error, so this x also makes the error SS as small as possible.\nAfter multiplying, rtx = r(B + x) + t(T + x) − (G + x). Move the x terms to the left: (rt − r − t + 1)x = rB + tT − G. Since rt − r − t + 1 = (r − 1)(t − 1), this is the stated formula.\nIt assumes the usual additive model and one missing plot.")
    L["s3.hints"] = ["Direction: this is an RBD, so two totals pass through the empty cell.", "Method: x̂ = (rB + tT − G)/[(t − 1)(r − 1)].", "Next step: the numerator is 3 × 20 + 3 × 18 − 48."]
    L["s3.solution"] = [step("Work out the numerator.", "rB + tT − G = 60 + 54 − 48 = 66"), step("Work out the denominator.", "(t − 1)(r − 1) = 2 × 2 = 4"), step("Divide.", "x̂ = 66/4 = 16.5"),
                        step("Test it: the filled value should equal block mean + treatment mean − grand mean.", "Block mean = 36.5/3 = 12.17\nTreatment mean = 34.5/3 = 11.5\nGrand mean = 64.5/9 = 7.17\n12.17 + 11.5 − 7.17 = 16.5")]
    L["s3.steps"] = []
    L["s3.answer"] = "The estimated missing value is 16.5."
    L["s3.check"] = "The value fits the model exactly, so its residual is 0."
    L["s4.blocks.0.body"] = "    x̂ = [p(R + C + T) − 2G]/[(p − 1)(p − 2)]\np is the number of rows, which is also the number of columns and of treatments."
    L["s4.blocks.2.body"] = ("The idea is the same: the cell should fit the model exactly. A Latin square has three classifications, so the fit is row mean + column mean + treatment mean − 2 × grand mean. That is where the 2G comes from.\n"
                             "The formula requires p≥3. At p = 2 the denominator, which is also the error df, is zero, so this method cannot give an estimate. The exact-fit equation is x = (R + x)/p + (C + x)/p + (T + x)/p − 2(G + x)/p². Collecting x gives the coefficient p² − 3p + 2 = (p − 1)(p − 2), which is where the denominator comes from.")
    L["s5.steps"] = [step("Add the three totals that pass through the cell.", "R + C + T = 14 + 12 + 13 = 39", "An RBD would need two totals. The square has rows, columns and treatments, so it needs three."),
                     step("Work out the numerator.", "p(R + C + T) − 2G = 3 × 39 − 2 × 30 = 57", "G is subtracted twice. Forgetting the 2 gives 87, the usual wrong option."),
                     step("Divide.", "x̂ = 57/[(3 − 1)(3 − 2)] = 57/2 = 28.5", "The denominator is also the error df of the complete square, here only 2.")]
    L["s5.after"] = "The estimate is 28.5. Test it: with x filled in, the row, column and treatment means add to 41.5 and the grand mean is 58.5/9 = 6.5. Then 41.5 − 2 × 6.5 = 28.5, so the cell fits the model exactly."
    L["s6.body.0"] = "Every total in the formula means the plots you actually harvested. The algebra has already allowed for the empty cell. If you add a guess to a total, the unknown is counted twice."
    L["s6.body.1"] = "Keep the order fixed. First totals from real plots, then the formula, then fill the cell, then recompute the totals for the ANOVA."
    L["s6.scenario.body"] = ["Go back to the worked RBD: r = 3, t = 3, B = 20, T = 18 and G = 48, and the correct estimate is 66/4 = 16.5.",
        "The student writes G = 48 + 10 = 58, because ten looked like a reasonable yield. The numerator becomes 60 + 54 − 58 = 56, and the estimate is 56/4 = 14.",
        "Nothing in the working looks wrong, and 14 is a believable yield. That is what makes the slip dangerous. The answer now depends on the guess: start from a different guess and you get a different estimate. A correct method gives 16.5 whatever anyone guessed."]
    L["s7.blocks.0.body"] = "Put x̂ in the empty cell. Recompute the totals that contain it: the block, the treatment and the grand total. Then calculate the sums of squares in the usual way."
    L["s7.blocks.1.body"] = "Subtract one from the error df, and one from the total df. You planned rt plots but observed only rt − 1. The treatment and block df do not change."
    L["s7.blocks.2.body"] = "The filled cell fits the model perfectly by construction, so it adds nothing to the error. Treating it as a real observation would make the error mean square too small.\nThe completed table also slightly overstates the treatment SS, so read a borderline F with care. Always report that a value was estimated. The filled value was chosen to make its residual zero, so the completed-data error sum of squares is preserved. But that fitted value is partly determined by the treatment total, making the treatment sum of squares from the filled table too large; the correction below removes that fitted contribution."
    L["s8.steps"] = [step("Start from the complete design.", "Error df = (t − 1)(r − 1) = 12", "For example, 5 treatments in 4 blocks: 4 × 3 = 12."),
                     step("Take one away for the estimated plot.", "Adjusted error df = 12 − 1 = 11", "The estimate was calculated from the other plots, so it brings no new information."),
                     step("Check the whole table.", "4 + 3 + 11 = 18 = 19 − 1", "With 5 treatments and 4 blocks, 20 plots were planned and 19 observed. So the total df is 18.")]
    L["s8.after"] = "Adjusted error df is 11. Only error and total change. Use 11 both when dividing SS_E and when looking up the critical value."
    L["s9.blocks.0.body"] = "Lose two plots in the same block, and the block total for one cell now lacks the other cell as well. Each estimate needs the other one first."
    L["s9.blocks.1.body"] = "Two ways out. Write one equation for each missing cell and solve them together. Or iterate: guess the second value, estimate the first, use it to re-estimate the second, and repeat until neither changes. Take one error df off for each estimated plot."
    L["s9.blocks.2.body"] = "Do not use the one-plot formula once for each gap and stop. Each answer would treat the other gap as a harvest of zero."
    L["s10.hints"] = ["Direction: ask what the empty cell belongs to.", "Method: a Latin square cell has a row, a column and a treatment.", "Next step: which formula uses three totals and 2G?"]
    L["s10.solution"] = [step("List the classifications.", "RBD: blocks and treatments\nLatin square: rows, columns and treatments"), step("See what the RBD formula would ignore.", "It uses two totals, so either the row effect or the column effect would be left out."),
                         step("Use the formula with three totals.", "x̂ = [p(R + C + T) − 2G]/[(p − 1)(p − 2)]")]
    L["s12.steps"] = [step("RBD: two classifications, two totals.", "x̂ = (rB + tT − G)/[(t − 1)(r − 1)]", "Block mean + treatment mean − grand mean. One grand mean is taken off, so G appears once."),
                      step("Latin square: three classifications, three totals.", "x̂ = [p(R + C + T) − 2G]/[(p − 1)(p − 2)]", "Three means each contain the grand mean, and only one should stay. So two are taken off, which gives 2G."),
                      step("Look at the denominators.", "(t − 1)(r − 1) and (p − 1)(p − 2)", "Each one is the error df of its own complete design. This is the quickest way to remember them.")]
    L["s12.after"] = "To rebuild either formula in the exam: the denominator is the error df, there is one total for each classification, and G is multiplied by one less than the number of classifications."
    L["s13.body.0"] = "    RBD: x̂ = (rB + tT − G)/[(t − 1)(r − 1)]\n    Latin square: x̂ = [p(R + C + T) − 2G]/[(p − 1)(p − 2)]\nBoth pick the value that fits the model exactly. All totals leave out the missing cell."
    L["s13.body.1"] = "Then fill the cell, recompute the ANOVA and take one off the error df. Several missing plots need simultaneous equations or iteration. The estimate is never a recovered observation."

# ---------- 3B.8 numbers
assert (9 - 6) + (10 - 8) + (5 - 4) == 6
T1, B1 = [1, -1, 0, 1, -1, 0], [1, 1, 1, -1, -1, -1]; assert sum(p * q for p, q in zip(T1, B1)) == 0
def rank(M):
    M = [[F(v) for v in row] for row in M]; rk = 0
    for c in range(len(M[0])):
        p = next((i for i in range(rk, len(M)) if M[i][c]), None)
        if p is None: continue
        M[rk], M[p] = M[p], M[rk]
        for i in range(len(M)):
            if i != rk and M[i][c]:
                q = M[i][c] / M[rk][c]; M[i] = [u - q * w for u, w in zip(M[i], M[rk])]
        rk += 1
    return rk
def Cmat(v, blocks):
    return [[(sum(i in b for b in blocks) if i == j else 0) - sum(F(1, len(b)) for b in blocks if i in b and j in b) for j in range(1, v + 1)] for i in range(1, v + 1)]
C3 = Cmat(3, [[1, 2], [2, 3]]); h = F(1, 2); assert C3 == [[h, -h, 0], [-h, 1, -h], [0, -h, h]] and rank(C3) == 2
assert rank(Cmat(5, [[1, 2], [2, 3], [4, 5]])) == 3 and rank(Cmat(4, [[1, 2], [2, 3], [3, 4]])) == 3 and rank(Cmat(4, [[1,2],[1,3],[1,4],[2,3],[2,4],[3,4]])) == 3

with lesson("seed/lesson_design_t8.json", "4.3", "teaching rewrite (teach_de2.py): connectedness shown first with numbers (a chain of within-block differences), the C matrix worked out for a two-block design, "
            "orthogonality shown as a sum that cancels; stock reasons, hints and repeated paragraphs replaced; guided solutions show their working.") as L:
    L["s0.body.0"] = "Two judges score wines. Judge 1 tastes wines 1 and 2. Judge 2 tastes wines 3 and 4. Wine 3 scores higher than wine 1. Is it the better wine, or is judge 2 more generous? The data cannot say."
    L["s0.body.1"] = "If one judge had tasted a wine from each pair, there would be a link. A design is connected when such links join all the treatments, so that every treatment comparison can be estimated after allowing for blocks."
    L["s0.items.0.refresh"] = ["A comparison is estimable when the data can separate it from the block effects.", "With v treatments there are v − 1 independent comparisons. Connected means all of them are estimable.", "Example: blocks {1,2} and {2,3} compare 1 with 3 through 2, even though 1 and 3 never meet."]
    L["s0.ask"] = {"q": "Judge 1 tastes wines 1 and 2, and judge 2 tastes wines 3 and 4. What is the smallest change that lets you compare wine 1 with wine 3?", "nudge": "Some wine has to be tasted by both judges."}
    L["s1.body.0"] = "Draw one dot for each treatment. Join two dots if the two treatments share a block. This is the concurrence graph."
    L["s1.body.1"] = "Inside a block, the difference of two readings does not contain the block effect. So each line in the graph is a fair comparison. Follow lines from one dot to another, add the differences, and you have compared treatments that never met. For a reading in block j, write yᵢⱼ = μ + τᵢ + βⱼ + error. Subtracting two readings from that same block cancels the shared βⱼ, leaving the treatment difference plus the two plot errors."
    L["s1.scenario.body"] = ["Suppose the readings are 9 and 6 in block {1,2}, 10 and 8 in block {2,3}, and 5 and 4 in block {3,4}. The three blocks sit at different levels.",
        "Take differences inside each block, so the levels cancel: treatment 1 minus 2 is 3, treatment 2 minus 3 is 2, and treatment 3 minus 4 is 1. Now add along the chain: treatment 1 minus 4 is estimated by 3 + 2 + 1 = 6.",
        "Treatments 1 and 4 never shared a block, yet their difference has been estimated. Subtracting the raw readings, 9 − 4 = 5, would be wrong, because that also contains the difference between the first and last blocks."]
    L["s2.blocks.0.body"] = "Connected graph: you can walk from any treatment to any other along the lines. Every treatment comparison can then be estimated, some directly and others through a chain."
    L["s2.blocks.1.body"] = "Disconnected graph: the dots fall into separate groups, called components, with no line between them. A difference between treatments in different groups always contains an unknown block difference, so it cannot be estimated."
    L["s2.blocks.2.body"] = "A disconnected design is not useless. Inside each group, comparisons still work. Only comparisons across groups are lost."
    L["s3.steps"] = [step("Draw a line for every pair that shares a block.", "{1,2} gives 1–2\n{2,3} gives 2–3\n{4,5} gives 4–5", "Each line is a comparison free of block effects."),
                     step("Start at treatment 1 and collect everything you can reach.", "1 → 2 → 3, then no more lines", "If the walk had reached all five treatments, the design would be connected."),
                     step("Collect what is left.", "Components: {1, 2, 3} and {4, 5}", "Treatments 4 and 5 form an island. No block joins them to the others.")]
    L["s3.after"] = "The design is disconnected. You can compare 1 with 3, through 2, and 4 with 5. You cannot compare 1 with 4. Adding one block such as {3,4} would connect the whole design."
    L["s3.ask"] = {"q": "Which single extra block of size two would make this design connected?", "nudge": "It must hold one treatment from {1, 2, 3} and one from {4, 5}."}
    L["s4.blocks.0.body"] = "Three matrices describe the layout. N is the v × b incidence matrix. R is diagonal and holds each treatment's number of replications. K is diagonal and holds each block's size."
    L["s4.blocks.1.body"] = "    C = R − NK⁻¹N′\nRead it as a subtraction. R is the information from all the plots. NK⁻¹N′ is the part used up in estimating the block effects. C is what remains for comparing treatments. N has one row per treatment and one column per block; its entry is 1 when that treatment is in that block, otherwise 0. K⁻¹ is diagonal with entries 1 divided by each block size, so NK⁻¹N′ is treatment-by-treatment, like R and C."
    L["s4.blocks.2.body"] = ("If all blocks have size k, then C = R − (1/k)NN′.\nTake blocks {1,2} and {2,3}. Then R has diagonal 1, 2, 1, and k = 2, which gives\n    C = [[1/2, −1/2, 0], [−1/2, 1, −1/2], [0, −1/2, 1/2]]\n"
                             "The 0 says treatments 1 and 3 never meet. Every row adds to zero. That is always true, so C can never have full rank.\nHere N = [[1,0],[1,1],[0,1]]. Thus NN′/2 has diagonal (1/2, 1, 1/2), with −1/2 where two treatments share a block; subtracting it from R gives the displayed C.")
    L["s5.blocks.0.body"] = "A design with v treatments is connected exactly when rank(C) = v − 1.\nFor the 3 × 3 matrix in the previous scene the rank is 2 = 3 − 1, so that design is connected."
    L["s5.blocks.1.body"] = "Add 10 to every treatment effect and no comparison changes, so the data on comparisons cannot fix that common level. One dimension is always missing, and the most the rank can be is v − 1."
    L["s5.blocks.2.body"] = "Each separate component has its own common level that cannot be fixed. With c components,\n    rank(C) = v − c\nFor blocks {1,2}, {2,3}, {4,5} there are two components, so the rank is 5 − 2 = 3."
    L["s6.hints"] = ["Direction: find the largest rank that C can have.", "Method: the design is connected exactly when rank(C) = v − 1.", "Next step: work out 5 − 1 and compare it with 4."]
    L["s6.solution"] = [step("Find the rank a connected design must have.", "v − 1 = 5 − 1 = 4"), step("Compare it with the rank you were given.", "rank(C) = 4 = v − 1, so the design is connected"), step("Confirm by counting components.", "rank(C) = v − c, so 4 = 5 − c and c = 1")]
    L["s6.steps"] = []
    L["s6.answer"] = "Yes, the design is connected, because the rank equals v − 1."
    L["s6.check"] = "c = 1 means one component, so every treatment can be reached from every other."
    L["s7.body.0"] = "In a BIBD every pair shares λ blocks. If λ is at least 1, every pair of dots is joined directly. You never need a chain, so the design is certainly connected."
    L["s7.body.1"] = "The reverse fails. A design can be connected through chains while some pairs never meet. Connected asks: can we compare? Balanced asks: do we compare every pair equally well?"
    L["s7.scenario.body"] = ["The blocks are the six pairs 12, 13, 14, 23, 24 and 34. Draw the graph: four dots with all six lines. Nothing is more than one step away.",
        "Compare it with the chain {1,2}, {2,3}, {3,4}. That design is connected too, and its C matrix also has rank 3. So connectedness alone cannot tell the two designs apart.",
        "The difference is in quality. In the BIBD every comparison is made with the same precision. In the chain, 1 against 2 is a direct comparison, but 1 against 4 adds three differences and collects the error of each. Balance is about that fairness."]
    L["s8.blocks.0.body"] = "Two sets of effects are orthogonal when their contrast columns multiply to zero. In practice this means you can estimate one without adjusting for the other."
    L["s8.blocks.1.body"] = ("In a complete RBD every treatment appears once in every block. Take 3 treatments in 2 blocks. Treatment 1 against 2 has signs 1, −1, 0 in each block. Block 1 against block 2 has signs 1, 1, 1 and then −1, −1, −1.\n"
                             "    Products: 1 − 1 + 0 − 1 + 1 + 0 = 0\nSo treatments and blocks are orthogonal. For each block, multiply its block-contrast sign by the treatment-contrast sum in that block. The treatment signs (1, −1, 0) sum to 0 in each block, so the two block contributions are 1×0 and −1×0, totaling 0.")
    L["s8.blocks.2.body"] = "Do not mix up the two ideas. Connected: can the comparison be estimated at all? Orthogonal: can it be estimated without any adjustment for blocks? The chain design is connected but not orthogonal, because its treatment means do need adjusting."
    L["s9.blocks.1.body"] = "Take any treatment comparison. Every treatment appears once in each row, so a good row raises all treatments equally and cancels. The same holds for columns. So treatments are orthogonal to rows and to columns."
    L["s9.blocks.2.body"] = "This is why the Latin square ANOVA is simple. The row, column and treatment sums of squares are each calculated from their own totals and add up without overlap."
    L["s10.hints"] = ["Direction: the two questions test two different properties.", "Method: connected needs a path between every pair of treatments. A BIBD needs the same count for every pair.", "Next step: compare the counts 2 and 0."]
    L["s10.solution"] = [step("Connected? Look for paths.", "The graph is connected, so every treatment comparison is estimable. Yes."), step("BIBD? Look at the pair counts.", "Some pairs have count 2, others 0. A BIBD needs one λ. No."),
                         step("Put the two together.", "BIBD with λ ≥ 1 ⇒ connected\nConnected does not imply BIBD")]
    L["s10.steps"] = []
    L["s12.steps"] = [step("Write down how often each treatment meets each block.", "nᵢⱼ = 1 for every treatment i and block j", "Equal counts everywhere are the feature to look for."),
                      step("Take any treatment contrast inside one block.", "The coefficients cᵢ add to 0, so in block j: c₁ + c₂ + … + c_t = 0", "Whatever level the block has, it is multiplied by this sum and disappears."),
                      step("Conclude.", "Every cross-product is 0: treatments are orthogonal to blocks", "Zero cross-products are the definition of orthogonal contrasts.")]
    L["s12.after"] = "Orthogonality. That is why ordinary treatment means can be compared directly in a complete RBD, but must be adjusted for blocks in an incomplete one."
    L["s13.body.0"] = "Connected: every treatment comparison can be estimated. Check it with a path in the concurrence graph, or with rank(C) = v − 1, where C = R − NK⁻¹N′. With c components the rank is v − c."
    L["s13.body.1"] = "Balanced: every pair meets equally often. Orthogonal: treatment and block contrasts have zero cross-products, so no adjustment is needed. A complete RBD and a Latin square are orthogonal. A BIBD is connected and balanced, but not orthogonal."
