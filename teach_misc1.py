#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Teaching rewrite: R 3 (scoping), R 4 (matrices), R 9 (LaTeX), Stochastic 3 and 4, Multivariate 9, and the closing question of
nine Sampling lessons. R results quoted here are checked by verify_teach_misc1.R; the other figures are asserted below."""
import sys; sys.path.insert(0, "tools")
from fractions import Fraction as F
from math import gcd
from teach_lib import *

N3 = "teaching rewrite (teach_misc1.py): "
with lesson("seed/lesson_rprog_t3.json", "1.2", N3 + "one stock hint shown under all thirteen questions replaced by a hint for each; repeated prerequisite notes and rules rewritten; problems no longer give their answers away.") as L:
    L["s0.body.0"] = ("Think of an environment as a labelled shelf. Each label is a name and each label points to an object. Every shelf also knows its parent shelf.\n"
                      "To find a name, R looks on the current shelf first. If the name is not there, it goes to the parent, then the parent's parent. It stops at the first match. A nearer name hides a farther one.")
    L["s0.items.0.refresh"] = ["R looks first in the environment where the code is running now. Inside a function call, that is the call's own environment.", "Example: x = 1 outside, and f = function(){x = 2; x}. Inside f, x is found at once, so f() is 2. R never needs to look outside."]
    L["s0.items.1.refresh"] = ["Hidden does not mean changed. In the example x = 1 outside and x = 2 inside f, the outer x is still 1 after f() has run.", "Exam use: when a question asks for the global value after a call, check whether the function only masked it."]
    L["s0.items.2.refresh"] = ["The names point to objects: numbers, vectors, functions. The parent link says where to look next.", "Draw it as a box with a list of names and one arrow going out to the parent box. Scoping questions become a matter of following arrows."]
    L["s0.ask.nudge"] = "Which one does R reach first?"
    L["s1.body.0"] = ("Two environments are easy to confuse.\nEnclosing: where the function was created.\nCalling: where the function was used.\n"
                      "R looks up free names through the enclosing one. Who called the function makes no difference. This rule is called lexical scoping. A free name is a name the function uses but does not get as an argument or create locally. For example, if the function uses tax_rate without defining it, tax_rate is free.")
    L["s1.ask.nudge"] = "Was it fixed when the function was written, or when it was called?"
    L["s2.blocks.0.body"] = "Follow the search in order.\nFirst: the arguments and names made inside the function.\nThen: the environment where the function was created.\nThen: that environment's parent, and so on up to the global environment and the loaded packages."
    L["s2.blocks.1.body"] = "Draw a box for each environment, write its names inside, and draw the arrow to its parent. Then follow the arrows and stop at the first box that holds the name."
    L["s2.ask.nudge"] = "One is where the function was used, the other is where it was made. Which one is searched?"
    L["s3.problem"] = "Global x = 10. Define g = function() x. Define f = function(){x = 20; g()}. What does f() return?"
    L["s3.after"] = "f() returns 10. The tempting answer is 20, because 20 is the most recent x. But g was made in the global environment, so g looks there. Ask where a function was born, not who called it."
    L["s3.ask.nudge"] = "Start from where the function was created."
    L["s4.ask.nudge"] = "It is a function plus one more thing that travels with it."
    L["s5.blocks.0.body"] = "Inside a function, x <- value makes or changes x in that function call only. A global x with the same name is hidden while the function runs, and is unchanged afterwards."
    L["s5.blocks.1.body"] = "When you see <- inside a function, write the new value in the function's own box. Do not touch any other box."
    L["s5.ask.nudge"] = "Whose box does it write in?"
    L["s6.problem"] = "Global score = 80. Define f = function(){score = 25; score + 5}. What does f() return, and what is the global score afterwards?"
    L["s6.hints"] = ["Direction: there are two boxes here, the global one and the one for the call to f.", "Method: = inside a function writes in the function's own box, as <- does.", "Next step: read score inside f, add 5, then look back at the global box."]
    L["s6.check"] = "The two scores are different bindings with the same name. Only the one inside f was set to 25."
    L["s6.ask.nudge"] = "It has two angle brackets instead of one."
    L["s7.blocks.0.body"] = "x <<- value does not write in the function's own box. It starts at the enclosing environment, goes outward, and changes the first x it finds. If it finds none, it creates x in the global environment."
    L["s7.blocks.1.body"] = "When you see <<-, skip the function's own box. Follow the arrows and change the first match. This can change values far from the code you are reading, which is why it is used sparingly."
    L["s7.ask.nudge"] = "Suppose no enclosing environment has that name. Where does R put it?"
    L["s8.problem"] = "Global level = 1. Define outer = function(){level = 2; inner = function(){level <<- 9}; inner(); level}. What does outer() return, and what is the global level afterwards?"
    L["s8.hints"] = ["Direction: there are three boxes: global, the call to outer, and the call to inner.", "Method: <<- skips inner's own box and changes the first level it meets going outward.", "Next step: inner was created inside outer, so which box comes first?"]
    L["s8.check"] = "The search stopped at outer's level, so it never reached the global one."
    L["s8.ask.nudge"] = "The search goes outward and stops at the first match."
    L["s9.blocks.0.body"] = ("make_counter = function(){n = 0; function(){n <<- n + 1; n}}\nCalling make_counter() returns the inner function. That function keeps its enclosing environment, where n lives. So successive calls give 1, 2, 3.\n"
                             "A function together with its enclosing environment is a closure.")
    L["s9.blocks.1.body"] = "Every call to make_counter() makes a new environment with its own n. Two counters therefore count separately. In a trace, draw one box for each time the factory was called."
    L["s9.ask.nudge"] = "Where does n live after make_counter() has finished?"
    L["s10.ask.nudge"] = "It is the claim that makes the caller matter."
    L["s11.body.0"] = ("Lookup: own box, then where the function was created, then outward. First match wins.\n<- writes in the function's own box.\n<<- skips the own box and changes the first match outside, or creates a global.\n"
                       "A closure keeps the environment it was created in.")
    L["s11.ask.nudge"] = "Draw the boxes, then the arrows, then search."

with lesson("seed/lesson_rprog_t4.json", "1.2", N3 + "the same question and hint stood under all thirteen scenes and are replaced by one for each scene; the scenario filler is replaced by worked detail; the determinant example now solves a system.") as L:
    q = {"s0": ("dim(A) is c(3, 2). How many rows and how many columns does A have?", "The order never changes: rows first."),
         "s1": ("Without running it, what is the second column of matrix(1:6, nrow = 2)?", "The numbers run down the columns, two at a time."),
         "s2": ("A is a 3 × 4 matrix. What is the difference between A[2, ] and A[, 2]?", "The position before the comma is the row."),
         "s3": ("What is row 2 of matrix(c(2,4,6,8,10,12), nrow = 2, byrow = TRUE)?", "With byrow = TRUE the first three values fill row 1."),
         "s4": ("Which of A*B and A%*%B needs the two matrices to have the same shape?", "One of them pairs entries in the same position."),
         "s5": ("A is 2 × 3 and B is 2 × 3. Does A*B exist? Does A%*%B?", "For the matrix product, compare the 3 of A with the 2 of B."),
         "s6": ("In the same problem, does BA exist?", "Write (2×4)(3×2) and look at the inner numbers."),
         "s7": ("Why does det(A) give an error when A is 2 × 3?", "What shape must a matrix have before it has a determinant?"),
         "s8": ("What would det(A) be if the second row were (4, 2) instead of (3, 2)? What would that tell you?", "Compute 2×2 − 1×4."),
         "s9": ("diag(3) and diag(A) look alike. What does each one return?", "One is given a single number and the other is given a matrix."),
         "s10": ("X has 50 rows and 4 columns. What size is t(X)%*%X?", "Transpose first: (4×50)(50×4)."),
         "s11": ("Which one of these four traps would you be most likely to fall for, and how will you check for it?", "Think of a quick test: a shape, or a two by two example."),
         "s12": ("You see A%*%B in a question. What do you check before doing any arithmetic?", "Write the two sizes side by side.")}
    for k, (a, b) in q.items(): L[k + ".ask"] = {"q": a, "nudge": b}
    L["s1.scenario.body"] = ["A researcher types six measurements, 1 to 6, in the order they were read: three from machine A, then three from machine B. The plan is one row for each machine.",
        "matrix(1:6, nrow = 2) gives rows (1, 3, 5) and (2, 4, 6). Each row now mixes the two machines. R raised no error, because the shape is right and only the meaning is wrong.",
        "Adding byrow = TRUE gives rows (1, 2, 3) and (4, 5, 6), one for each machine. The row means are 2 and 5. With the wrong layout they would have been 3 and 4, and the difference between the machines would look three times smaller than it is."]
    L["s7.blocks.0.body"] = "t(A) turns rows into columns, so an m × n matrix becomes n × m. The entry in row i, column j moves to row j, column i."
    L["s7.blocks.1.body"] = "For A = [[a, b], [c, d]],\n    det(A) = ad − bc\nOnly a square matrix has a determinant. If it is 0, one row is a multiple of the other and A has no inverse. For a larger matrix, det(A) = 0 means the rows are linearly dependent."
    L["s7.blocks.2.body"] = "solve(A, b) finds the x with Ax = b. With one argument, solve(A) returns the inverse. Prefer solve(A, b) to solve(A)%*%b: it is one step and more accurate."
    L["s8.scenario.body"] = ["A statistician has the equations 2x + y = 5 and 3x + 2y = 8. In matrix form A = [[2, 1], [3, 2]] and b = (5, 8).",
        "First, is there exactly one solution? det(A) = 2×2 − 1×3 = 1, which is not zero, so yes. Then solve(A, b) returns x = 2 and y = 1. Check: 2×2 + 1 = 5 and 3×2 + 2×1 = 8.",
        "Had the matrix been [[2, 1], [4, 2]], the determinant would be 0. The second row is twice the first, so the two equations say the same thing or contradict each other. R stops with an error that the system is singular."]
    L["s8.after"] = "det(A) = 1. The value matters less than whether it is zero: not zero means invertible, zero means singular."
    L["s10.hints"] = ["Direction: find the size of t(A) first.", "Method: write the two sizes side by side. The inner numbers must match and the outer ones give the answer.", "Next step: t(A)%*%A is (3×2)(2×3)."]

with lesson("seed/lesson_rprog_t9.json", "1.3", N3 + "the LaTeX commands had lost their backslashes in the text learners see, and are now shown as they are typed; scenario filler replaced.") as L:
    L["s2.blocks.0.body"] = "A command starts with a backslash. Its argument goes in braces.\n\\section{Introduction} makes a heading.\n\\textbf{important} makes bold text."
    L["s2.blocks.1.body"] = "An environment treats everything between two matching lines in one way. It opens with \\begin{name} and closes with \\end{name}. The two names must be the same."
    L["s2.blocks.2.body"] = "The smallest useful file has four lines:\n\\documentclass{article}\n\\begin{document}\nHello.\n\\end{document}\nEverything before \\begin{document} is called the preamble."
    L["s3.steps.0.math"] = "\\documentclass{article}"
    L["s3.steps.1.math"] = "\\begin{document}\n\\title{My report}\n\\maketitle\n\\section{Introduction}"
    L["s3.steps.1.why"] = "\\title only stores the title. \\maketitle prints it. Leaving out \\maketitle is a common reason for a missing title."
    L["s3.steps.2.math"] = "\\end{document}"
    L["s3.steps.2.why"] = "Anything written after this line is ignored."
    L["s5.blocks.0.body"] = "Inside a sentence, wrap the mathematics in \\( and \\). The older form with a dollar sign on each side does the same."
    L["s5.blocks.1.body"] = "For an equation on its own line, use \\[ and \\]. If you need a number to refer to, use the equation environment instead."
    L["s5.blocks.2.body"] = "Three commands to know:\n\\frac{a}{b} makes a fraction\n\\sum makes a summation sign\n\\int makes an integral sign"
    L["s1.scenario.body"] = ["A scholar is writing a note with numbered sections, equations and references. In the first draft Equation 4 is mentioned six times. Then a new equation is added before it.",
        "Typed by hand, all six mentions are now wrong. In LaTeX the scholar gives the equation a name with \\label and refers to it with \\ref. The numbers are worked out each time the file is compiled, so they correct themselves. Give the equation an identifier, for example \\label{eq:mean}, beside the equation. Write \\ref{eq:mean} where you need its number; LaTeX fills in the number when it compiles.",
        "All of this sits inside the same simple skeleton: a document class, the preamble, and the document environment. A longer paper adds content, not a new structure."]
    L["s8.scenario.body"] = ["A supervisor returns a thesis chapter. Some sentences have been changed, two paragraphs have questions beside them, and the reference list mixes three styles.",
        "Track Changes shows every edit, and the student can accept or reject each one. Comments hold the questions without touching the text. A citation manager stores each source once and prints the whole list in one chosen style.",
        "The three tools answer three questions: what was changed, what needs discussing, and where did this come from? Exam items often describe the need and ask for the tool, so match the need first."]

# ---------- Stochastic 3 and 4
assert F(1) + F(1, 2) * 2 == 2 and F(1) + F(3, 4) * 2 == F(5, 2) and gcd(2, 4) == 2
assert F(1, 2) * 1 == F(1, 2)
with lesson("seed/lesson_stochastic_t3.json", "4.4", N3 + "a stock hint replaced and the last guided step split so the substitution is shown.") as L:
    L["s3.ask.nudge"] = "By symmetry the two states have the same mean, so solve h = 1 + h/2."
    L["s4.solution.3"] = step("Write the state-1 equation, then put in h₂ = 2 and h₃ = 0.", "h₁ = 1 + (3/4)h₂ + (1/4)h₃\nh₁ = 1 + (3/4)(2) + 0 = 5/2")
    L["s4.solution.2"] = step("Solve it: take (1/2)h₂ from both sides.", "(1/2)h₂ = 1\nh₂ = 2")
with lesson("seed/lesson_stochastic_t4.json", "4.4", N3 + "the answers and hints of both guided examples belonged to other problems (s4 showed the answer to s3, s5 the answer to s4); each now has its own. A stock hint replaced.") as L:
    L["s3.ask.nudge"] = "Which states can you leave and never get back to?"
    L["s4.hints"] = ["Direction: check whether each state can reach the other, then whether anything leads out.", "Method: the period of state 1 is the gcd of all the times at which a return to 1 is possible.", "Next step: starting from 1 the chain goes 2, 1, 2, 1. At which times is it back at 1?"]
    L["s4.answer"] = "The two states form one closed communicating class, so both are recurrent, and each has period 2."
    L["s4.check"] = "P² = I: after two steps the chain is certainly back where it started, and after one step it never is."
    L["s5.hints"] = ["Direction: treat the outside state and the two classes separately.", "Method: in a finite chain, a state is recurrent exactly when its communicating class is closed.", "Next step: once the chain enters C₁ or C₂, can it come back to the outside state?"]
    L["s5.answer"] = "The outside state is transient. C₁ and C₂ are both recurrent classes, and the chain has more than one stationary distribution."
    L["s5.check"] = "If π₁ is stationary on C₁ and π₂ on C₂, then tπ₁ + (1 − t)π₂ is stationary for every t between 0 and 1."

# ---------- Multivariate 9
hB = F(8, 10) ** 2; assert hB == F(64, 100) and 1 - hB == F(36, 100) and F(8, 10) * F(7, 10) == F(56, 100)
with lesson("seed/lesson_multivariate_t9.json", "1.2", N3 + "the opening section repeated the same three notes about covariance matrices under every question; replaced by notes that rebuild each prerequisite.") as L:
    L["s0.body.0"] = "A table of data has rows and columns. The rows are cases, such as customers. The columns are variables, such as survey answers. This lesson has two methods, and each one simplifies a different side of the table."
    L["s0.body.1"] = "Factor analysis works on the columns. If ten answers move together, perhaps two hidden traits lie behind them. The hidden traits are called common factors."
    L["s0.body.2"] = "Cluster analysis works on the rows. It puts similar customers in the same group, using a distance between them."
    L["s0.items.0.refresh"] = ["Think of a questionnaire with ten items. If people who score high on item 1 also tend to score high on items 2 and 3, one hidden trait may explain all three.",
        "In numbers: if one factor has loadings 0.8 and 0.7 on two standardised items, the model says their correlation is 0.8 × 0.7 = 0.56. Factor analysis looks for loadings that reproduce the observed correlations.",
        "The word latent means not measured directly. Nobody records the factor. It is inferred from the way the measured variables move together, and the analyst has to give it a name afterwards."]
    L["s0.items.1.refresh"] = ["Rows of the table are cases: people, shops, plants. Two cases are similar when their whole profiles are close, not when a single variable happens to agree.",
        "Closeness needs a distance. For points (1, 2) and (4, 6) the Euclidean distance is √(3² + 4²) = 5. Standardise the variables first, or the one with the largest units decides everything."]
    L["s0.items.2.refresh"] = ["Discriminant analysis starts with groups that are already known, and learns a rule for placing a new case. Cluster analysis starts with no groups at all and proposes some.",
        "So there is no right answer to check against. A different distance, or a different linkage rule, can give different groups from the same data. That is why the choices made must always be reported."]

# ---------- the question that closes nine Sampling lessons
S = {"1": ("s11", "1.2", "Every unit is weighted the same way in the Horvitz–Thompson total. What is the weight, and what must be true of every unit for the total to be unbiased?", "The weight is one over something. That something must never be zero."),
     "2": ("s2s12", "1.2", "You must split a sample between two strata of equal size, and one is much more variable. Which allocation responds to that, and in which direction?", "Neyman allocation uses NₕSₕ. Which stratum has the larger S?"),
     "3": ("s11", "1.3", "A plot of y against x is a straight line, but it does not go through the origin. Ratio or regression estimator, and why?", "The ratio estimator assumes y is proportional to x."),
     "4": ("s11", "1.3", "Clusters are cheap but units inside them are alike. What does that do to the variance, and which quantity measures it?", "Look at the sign of ρ in 1 + (m − 1)ρ."),
     "5": ("s11", "1.3", "Name one ordering of the frame that makes systematic sampling very good, and one that makes it very bad.", "Think of a steady trend, and of a cycle whose length equals k."),
     "6": ("s11", "1.3", "You are given numbers called pᵢ in one question and πᵢ in another. Which estimator goes with each?", "One is the chance at a single draw. The other is the chance of being in the sample at all."),
     "7": ("s11", "1.3", "Two-stage and two-phase sampling both have two steps. What is selected at the second step in each?", "One selects smaller units inside larger ones. The other goes back to some of the same units for more information."),
     "8": ("s11", "1.3", "The sample size is doubled. Which part of the total error shrinks, and which part can stay exactly as it was?", "More interviews do not repair a bad frame or a misleading question."),
     "9": ("s11", "1.5", "The Sen–Yates–Grundy estimate can come out negative. Which condition on the inclusion probabilities rules that out?", "Compare πᵢπⱼ with πᵢⱼ for every pair.")}
for k, (sc, ver, q, n) in S.items():
    with lesson("seed/lesson_sampling_t%s.json" % k, ver, N3 + "the closing question, worded the same in nine lessons, now asks about this lesson.") as L:
        L[sc + ".ask"] = {"q": q, "nudge": n}
