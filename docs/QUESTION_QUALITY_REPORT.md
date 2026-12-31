# Question bank quality report, 25 December 2026

Figures come from `node tools/question-audit.js` and `node tools/lesson-coverage.js`; the row for each question is in
`reports/question_audit.csv`. "Checked" means the answer was worked out again or argued for in writing. It does not mean that the
original exam paper was read again.

Update, 28 December 2026: the 320 questions that the intake added on 25 December (182 Statistics, 138 Physical Education) now have steps,
notes and concept cards too. The bank holds 5,868 questions, all with notes; the mean score is 94.7. Section G describes this batch. The
tables in sections A to E describe the 5,548 questions before it.

## A. Audit

| | Start (4,906 questions) | Now (5,548 questions) |
|---|---|---|
| Mean score out of 100 | 45.9 | 94.8 |
| Questions at 80 or more | 0 | 5,548 |
| Answers checked with notes | 0 | 5,548 |
| Marked complete | 0 | 5,548 |
| Answer in doubt | 0 | 0 |
| Without a concept card | 4,906 | 0 |
| Without notes on wrong options, where the format has them | 4,155 | 0 |

The lowest score is 88. "Complete" is the audit's own mark: it counts which parts are present, not how good they are.

### Statistics against each requirement of the brief

5,078 of the questions are Statistics. The total score can hide a gap, so each requirement is counted on its own.

| Requirement | Met | Not met |
|---|---|---|
| Answer worked out again and recorded; none in doubt | 5,078 | 0 |
| Formulas drawn without a fault | 5,078 | 0 |
| Fact to remember, idea, how to recognise it, tip, two or more mistakes | 5,078 | 0 |
| What is asked, in plain words | 5,078 | 0 |
| Note on every wrong option, or a check of each statement | 5,078 | 0 |
| Linked to a lesson | 5,078 | 0 |
| Lesson covers all that the concept needs | 5,004 | 74 |
| At least two solution steps | 5,078 | 0 |
| At least three solution steps | 5,078 | 0 |
| At least three steps that are all full sentences (five words or more) | 5,078 | 0 |
| Its own chart or statement table | 987 | 4,091 |
| "What is given" and "what to find" as separate parts (section P) | 318 | 4,760 |

The original paper was compared only for the June 2026 key and 173 CSIR questions.

**A key that the earlier checks missed.** `ts-t3-m-13` had the wrong key: its explanation gave the right answer, but the key and the
steps both pointed to another choice. It is corrected. After that, a script compared the key of all 5,396 questions with four choices
with the wording of their own explanation and steps, and the 608 statement questions with their own true/false reasons. The doubtful
cases were read, except for a few at the end of the weakest list. No other wrong key was found. "Checked" is strong evidence, not proof.

Writing the last steps found one more wrong figure: the right choice of `pr-t13-m-19` gave the chance of |r| ≥ 0.97 as 0.06. It is 0.03
(r is uniform on (−1, 1), with density 1/2). The choice and its explanation are corrected; the key was right. For `ma-t4-m-01` the full
set of convergence is [4, 6], which no choice offers; (4, 6) stays the best answer, and the steps and explanation say so.

## B. Mathematical quality

- 2,481 answers are backed by an independent calculation that `tools/teach.js check` repeats. 3,067 are backed by a written reason.
- Wrong keys and faulty questions found on the way were corrected. The last two: `inf-t12-m-10` (0.8023 to 0.6387) and
  `csir-est-q106`, which had two correct options and is now a statement question.
- Formula drawing is tested: no question, lesson or answer loses a character when it is drawn.

## C. Learning experience

- Every question shows what is asked, a concept card (idea, how to spot it, common mistakes), the answer with its reason, and where
  the question came from. Exam relevance is shown apart from the origin.
- 448 questions have a chart of their own. The others have none.
- By `tools/lesson-coverage.js`, 5,423 questions have a lesson that teaches and practises what the card needs, 74 have one that
  does so partly, and 51 belong to units without a lesson. This looks for the needed ideas in the lesson; nobody has judged the lessons one by one.

## D. Technical

- The checks run on every pull request: content contract, all calculations, card formulas, worked answers, the app, every lesson by
  clicking, and acceptance on desktop and phone sizes. `tests/explain.test.js` was added to CI on 25 December, after it was found failing on main.

## E. Remaining work

**Corrected on the owner's instruction (9).** Each question was wrong or ambiguous as printed. The learner sees what the source says
under "About the printed answer key".

| Question | Correction |
|---|---|
| `j26-id114512` | Density (1/4)(1 + cy) is now (1/4)(1 + xy); key unchanged. |
| `j26-id114593` | P. V. Sukhatme is now Des Raj; key unchanged. |
| `j26-id114598` | The keyed choice is now the general answer (q²/s, pq/s, p²/s), s = q² + pq + p². |
| `j26-id114604` | The keyed choice is now 1.49 − 1.4cos(2πω), which fits the printed model. |
| `jamprob-q13` | The garbled last line is reworded; key unchanged. |
| `probability-assignment-315-q078` | Key changed from 1/6 to 1/3. |
| `probability-assignment-315-q081` | The two inequalities are now strict; key unchanged. |
| `probability-assignment-315-q141` | "Dependent" is replaced by "Equally likely"; key unchanged. |
| `probability-assignment-315-q215` | Key changed from 3/5 to 11/20, which replaces the choice 2/3. |

**Needs outside material.** Original papers were compared only for the June 2026 key and 173 CSIR questions.

**Not done.**

- Steps often say what is done without naming the theorem or the reason.
- "What is given" and "what can be ignored" are not shown as separate parts.
- 52 concept cards belong to Physical Education units that have no lesson.
- Eight or more State SETs could not be read from their own site, so they are not mapped (section V).
- 54 questions repeat another one. Their answers agree. (The 49 in Statistics have been replaced: section T.)

## F. Delivery

Pull requests 209, 210, 212, 219, 221, 223, 227, 230, 240, 251, 256, 260, 261 (the nine corrections above), 263 and 266, and the pull request that
gave the last 1,730 two-step Statistics questions a third step and corrected `ts-t3-m-13` (271). After it, one more wrote full steps for
700 Statistics and 469 Physical Education questions.

## G. The 320 questions of 25 December 2026

Sources: BHU PhD 2019 (37), UPPSC GDC 2017 (88), UP Higher Education 2026 (57), UGC NET Physical Education September 2013 papers 2 and 3
(31 and 46) and September 2020 (61). Every question was solved again before its key was trusted.

- **Checked against a printed key: BHU PhD 2019 only.** The paper marks its answers. 34 of 37 agree with ours. In the other three the paper's
  mark is wrong (Q57, Q76, Q78); the learner sees this under "About the printed answer key". The other papers print no key.
- **One key corrected:** `ugc-net-pe-sep-2013-paper-3-q019`. The total training time of a group is relative volume, not absolute volume.
- **Marked as doubtful (3):** `uppsc-gdc-2017-q119` (a second choice is also a true inequality), `ugc-net-pe-sep-2013-paper-3-q038` (Whitehead as
  an idealist holds only by elimination), `ugc-net-pe-sep-2013-paper-2-q043` (two list entries mean the same).
- 150 answers have a computed check. The rest, mostly facts and definitions, have a written reason. Many Physical Education facts come from
  general knowledge and were not looked up.
- 18 new concept cards cover Physical Education topics that had none. Units 1 and 4 to 10 still have no lessons.

## H. The last partly covered lessons, 28 December 2026

Four Statistics lessons lacked an idea that their questions need. Each now teaches it, and `tools/lesson-coverage.js` finds no partly
covered card: all 176 cards that have a lesson are covered. The tool looks for the needed ideas; it does not judge how well they are explained.

- Randomised blocks and Latin squares (`design-t2`): relative efficiency and the replications it saves.
- Balanced incomplete blocks (`design-t4`): Fisher's inequality b ≥ v, with parameters that fail only that test.
- Sequences and series (`maths-t4`): countable and dense sets, as an optional scene.
- Moments (`probability-t4`): mean, median and spread of a data set, with an exercise.

Every number is computed again in `verify_lesson_gaps2.py`.

## I. GATE Statistics 2023, 29 December 2026

The 55 subject questions of the paper have steps, notes and a concept card. The mean score
of the 5,923 questions with notes is 94.7. Each question was solved again, and all 55 answers agree with the key printed in the paper. 50 answers have a computed check; the other
five have a written reason. Two questions need σ-fields, which no lesson taught: the lesson on Bayes' theorem (`probability-t12`) now has an
optional scene on them, with every set and probability checked in `verify_lesson_gaps3.py`.

## J. GATE Statistics 2024, 29 December 2026

The 54 questions of this set have steps, notes and a concept card, so 5,977 questions have notes (mean score 94.7). The 126 questions
of GATE 2026 and ISS Paper I 2016 and 2017, added the same day, follow in section K. Each
question was solved again. 53 answers agree with the printed key. Q62 does not: the key (0.60 to 0.70) is the mean distance between potholes,
but the question asks for the rate, 15/9.7 = 1.55; its key note says so. 51 answers have a computed check and three have a written reason.
The GATE papers of 2021 to 2025 each ask one question on Brownian motion, which no lesson taught. The lesson on the Poisson process
(`stochastic-t5`) now has an optional scene on it, checked in `verify_lesson_gaps4.py`, and the five questions use the new concept card.

## K. GATE Statistics 2026 and ISS Paper I 2016 and 2017, 29 December 2026

These 126 questions (53, 41 and 32) have steps, notes and a concept card, so all 6,103 questions in the bank have notes (mean score 94.7).
Each question was solved again and every answer in the bank stayed as it was. For GATE 2026, 52 answers agree with the printed key. Q51 does not:
the key gives B and D, but the surface contains whole lines, so statement B is false and only D is true; its key note says so. The two ISS papers
print no key, so their answers rest on our own working alone. 111 answers have a computed check and 15 have a written reason.
One GATE 2026 question is not in the bank: Q19, where two options are right. Q31 on Brownian motion was added afterwards, once the
lesson had a scene on it: the answer 8.94 agrees with the printed key, and the bank has 6,104 questions, all with notes. A new concept card on the variance and covariance of combinations (`multivariate-t3.covariance`) serves seven questions.

## L. ISS Paper I 2018, 2019 and 2023 to 2026, and Paper II 2016, 29 December 2026

These 272 questions (33, 33, 39, 37, 35, 35 and 60) have steps, notes and a concept card, so all 6,376 questions in the bank have notes (mean
score 94.7). Each question was solved again and every answer in the bank stayed as it was. Only the papers of 2025 and 2026 print a key (the one of
2026 is provisional), and the import record lists no kept question that differs from it. The other five papers print no key, so their answers rest
on our own working alone. 215 answers have a computed check and 57 have a written reason. The facts on official statistics (12 questions) come from
general knowledge and were not looked up again. In two questions of Paper II 2016 (Q12 and Q13) the printed choice differs a little from the exact
value; the explanation says so.

## M. Charts at the question's own numbers, 29 December 2026

190 more Statistics questions have a chart, so 638 of the 6,376 questions have one. No answer, step or note changed. The new charts cover binomial, waiting-time,
Poisson and without-replacement counts (`pmf`), shaded areas under a density and the size and power of a test (`area`), total probability and Bayes' theorem
(`causes`), and two dice (`dice2`). They are listed in `teach/question-charts.json`. `tools/question-charts.js` refuses a chart whose own numbers do not lead to
the keyed answer, and `tests/explain.test.js` repeats that check on the built bank. The check covers the numbers, not the wording of the captions, which was read once.
Most of the other questions still have only the drawing in the lesson they link to; many of them ask for a fact or a proof, where a chart would add little.

## N. More charts, and lost labels restored, 29 December 2026

176 more Statistics questions have a chart, so 814 of the 6,376 questions have one. No answer, step or note changed. New drawings: two independent events as a
unit square (`square`), the number of independent events that happen (`pmf` with `events`), a walk between two barriers (`barriers`) and the extinction of a
branching process (`branch`). State diagrams (`markov`) can now also show a chance after k steps and a mean number of steps. Each chart is held against the keyed
answer as in section M. Charts marked "Drawn for ..." use example numbers, because the question is general.

One fault was found on the way: the function that keeps labels inside a drawing read the size of an arrowhead instead of the size of the drawing, so all state
diagrams in the bank, 78 of them already live, had lost their labels. It is corrected, and `tests/explain.test.js` now checks every state diagram for it.

## O. Order statistics, intervals, observed counts and bounds, 29 December 2026

190 more Statistics questions have a chart, so 1,004 of the 6,376 questions have one. No answer, step or note changed. The area chart (`area`) has eleven more
densities, among them beta, t, F, Laplace, Weibull, Cauchy and the largest of n exponential values. It now covers order statistics, sampling
distributions, and the pivot behind a confidence interval. New drawings: a distribution function with its jumps (`cdf`), observed beside expected counts with
the chi-square value (`counts`), and the bounds of Markov and Chebyshev (`bound`). Each chart is held against the keyed answer as in section M, and
`tests/explain.test.js` also checks every density against its distribution function, mean and spread. The captions were read once and are not checked by machine.

## P. Long questions taken apart (29 December 2026)

318 Statistics questions with a long text (265 characters or more) now open their answer with "Given", "Find" and, where the text states
something the solution does not use, "Not needed". All of them were written by hand. A script that copied the facts out of the text was
tried first and dropped: it repeated short questions and took statements that were to be judged for facts. Each "Not needed" was read next
to the worked solution. `tools/question-reads.js check` refuses a number that is neither in the question nor in its solution.
Matching questions and lists of statements to judge do not have these parts, and short questions do not either: their text already is the list.

## Q. Practice for topics that had no question (29 December 2026)

16 new Statistics questions, so the bank holds 6,392. They cover four syllabus topics that a lesson teaches and no question asked about: inter-block
analysis and recovery of information, `seq()` and `rep()`, character strings in R, and fitting a time series model by likelihood and AIC. Each topic has its own
concept card. They are practice questions written for this app, not past-paper questions, and are labelled as practice. Every figure and every R output was
confirmed by running `verify_syllabus_practice.R`. Midzuno sampling, McNemar's test, Mallows' Cp, analysis of covariance and MANOVA still have no question,
because no lesson has a teaching section on them yet.

## R. Practice for five more topics (29 December 2026)

20 new Statistics questions, so the bank holds 6,412: four each on Midzuno sampling, McNemar's test, Mallows' Cp, analysis of covariance and MANOVA. Each
topic has its own concept card. The questions are written for this app and labelled as practice. Every figure was confirmed by `verify_syllabus_practice2.R`,
which lists all samples for the Midzuno scheme and compares the others with R's own tests and model fits. The official UGC NET text does not name these topics,
so the cards make no syllabus claim. This closes the list of question gaps in section Q. The lesson sections are a separate change.

## S. Practice for twelve thin topics (30 December 2026)

36 new Statistics questions, so the bank holds 6,448. `tools/coverage.js` listed 16 subtopics that fewer than three bank questions led to. Four of them
(sufficiency, n-step probabilities, limits of a chain, Indian statisticians) have plenty of questions that link to a neighbouring section, so nothing was added.
The other twelve get three questions each: continuity and uniqueness of characteristic functions, monotone functions, Riemann sums, gamma and beta integrals,
analysis of a BIBD, intervals for a proportion, mixed estimation, random regressors, sample autocorrelations, the spectral distribution, the sample mean vector
and R arithmetic. Eight new concept cards go with them. They are labelled as practice, and `verify_syllabus_practice3.R` confirms every figure. The matrix still
marks the first topic as thin, because it links those questions to the section that defines characteristic functions.

## T. Fresh questions in the mastery tests (30 December 2026)

49 Statistics questions stood in the bank twice with the same text. In all but one pair, one copy was in a lesson's mastery test and the
other in a practice set or the June 2026 paper, so a learner could meet the test question before the test. The mastery copy now has a new question on the same
concept, most of them with numbers to work out instead of a fact to recall. Ids, options per question and answer letters are unchanged, and so is every
past-paper question. Each new question has its steps, a check and a note on every wrong option. The two questions with a chart have a new chart.
`verify_mastery_fresh.R` confirms the figures. The five repeats that `tools/question-audit.js` still lists are in Physical Education. Most of them share only a
general opening line.

A quotient written `ln 0.1/ln 0.8` was drawn with the wrong fraction. It is now `ln(0.1)/ln(0.8)`, also in three older questions that had the same form.

## U. More charts: joint densities, likelihoods and shock weights (30 December 2026)

96 more Statistics questions have a chart. Three kinds are new:

- **A joint density on its region** (26 questions). The region is drawn, darker where the density is larger. A red line marks the given value, and the conditional density on that line is drawn below it.
- **A likelihood curve** (33 questions) with its highest allowed point. Values of the parameter that are not allowed are grey, and an unbiased estimate is marked where the question compares the two.
- **The weights of past shocks** (16 questions) with the forecast error variance rising to the variance of the series.

The other 21 use the charts for autocorrelations, the stationarity triangle and the spectrum that lessons already had. `tools/question-charts.js` ties every chart
to the keyed answer: it reads the numbers from the drawing and compares them. It also checks that each joint density adds up to 1. In ISS 2016 Paper I Q23 the
printed density adds up to 1/2. The chart uses the corrected constant, and the answer is the same, because the constant cancels.

Older charts cut off the lower edge of their axis title. The drawings are now a little taller, so the title is whole.

## V. State SET papers (31 December 2026)

Seven papers of five State SETs are mapped, each from the site of the body that holds the test:

| Paper | Syllabus | Questions |
|---|---|---|
| Kerala SET Statistics | its own, mapped by hand in 106 topics | 4,413 |
| Gujarat and Rajasthan SET Statistics | UGC NET Statistics | 6,307 |
| Gujarat, Maharashtra and Goa, Rajasthan, Telangana SET Mathematical Sciences | CSIR NET Mathematical Sciences | 3,909 |

A question counts when its concept card is on that syllabus. The count includes lesson test questions. It does not mean that a State SET asked the question.
Gujarat's Statistics text was compared with the UGC NET text word by word: only the unit headings and drawn symbols differ.

The question bank can now be filtered by syllabus, and each explanation names the State SET papers that cover its topic.

**Kerala.** All 106 topics have a lesson. 18 of them were added later the same day (section X).

**The eight states missing here** were confirmed and added on 1 January 2027 (section Y).

## W. Charts for regression, ANOVA, the bivariate normal and curves (31 December 2026)

141 more questions have a chart, 1,241 in all. Four kinds of drawing are new:

| Chart | Questions | What it shows |
|---|---|---|
| Two variables that move together | 43 | ellipses that hold 50% and 95%, both regression lines, and the mean and spread of one variable once the other is known |
| How a design shares out its degrees of freedom | 52 | one bar for the sum of squares and one for the degrees of freedom, split by source; also before and after a change of the design |
| A curve and its slope | 19 | the tangent, the chord, the highest and lowest value, or a comparison with eˣ, sin x and cos x |
| The least squares line | 8 | the points, the line and the gaps it leaves |

The other 19 are shaded densities. Where a question has no numbers, the caption says for which example the chart is drawn.

`node tools/question-charts.js check` reads the numbers from each drawing and compares them with the keyed answer. No key was changed.

## X. The 18 Kerala SET topics that had no lesson (31 December 2026)

22 new sections in 16 existing lessons teach them. All are optional: they carry the label "Kerala SET" and do not count towards finishing the lesson.

| Lessons | New sections |
|---|---|
| Mathematics | metric spaces, compact sets and Heine–Borel, linear transformations, normed spaces |
| Probability | limits of sets, measure and the Lebesgue integral, convergence theorems, Radon–Nikodym, distribution functions as measures, inversion, Liapunov's inequality, the Borel zero–one law, power series distributions, logistic, Laplace and Weibull laws, non-central laws |
| Other units | the median test, Graeco-Latin squares, 3ⁿ experiments, kinds of process, pure birth, the M/M/s queue, tests for index numbers |

42 new practice questions and 20 new concept cards go with them. The questions are written for this course and are not past questions.
Six existing questions now point to a new, better fitting card. No key was changed.

`verify_kerala_topics.py` recomputes the numbers in the sections and in the practice questions that need more than one line of arithmetic.
`node tools/state-set.js check` fails if a topic loses its section. Nobody outside the project has reviewed the new text.

## Y. The eight State SETs that were not confirmed (1 January 2027)

Each now has a document from the body that holds the test. None of the eight lists a separate Statistics paper; Statistics is part of Mathematical Sciences.

| State SET | Document | Result |
|---|---|---|
| Andhra Pradesh | the file for subject 18 on the APSET site | the CSIR NET text, compared word by word |
| Karnataka | the file for subject 26 on the KSET 2026 page | the CSIR NET text, compared word by word |
| Himachal Pradesh | the Commission's file of 2019, in the Internet Archive | the CSIR NET text, compared word by word |
| Madhya Pradesh | the file for SET 2025 | the CSIR NET text; the scan reads badly, the differences are reading errors |
| Assam and the North East | the scan for subject 33 | the CSIR NET text, compared by eye |
| Chhattisgarh | the scan for SET 2026 | the CSIR NET text, compared by eye |
| Tamil Nadu | the notification for TNSET 2024, in the Internet Archive | says the syllabus is the same as in UGC NET and CSIR NET |
| West Bengal | the Commission's file of 2012 | a syllabus of its own |

**West Bengal** is mapped by hand in `tools/syllabus/west-bengal-set.txt`: 113 topics, of which the lessons teach 88. The 25 others are listed to the candidate in the
question bank. The file still divides the subject into Papers II and III, although the test has only one paper on the subject. Its pure mathematics is left out.

**CSIR NET.** Its list was checked again, because twelve State SET papers now rest on it. Seven concept cards that its syllabus names were added. Eight topics have no lesson
and are now listed: among them linear programming, inventory models and the M/G/1 queue. Before this, the bank did not say so.

**Weak points.** The Himachal Pradesh and Tamil Nadu files are archived copies, since the test websites no longer show them. Nobody outside the project has checked the maps.
