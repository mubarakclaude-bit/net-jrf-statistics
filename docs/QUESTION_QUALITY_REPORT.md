# Question bank quality report, 25 December 2026

Figures come from `node tools/question-audit.js` and `node tools/lesson-coverage.js`; the row for each question is in
`reports/question_audit.csv`. "Checked" means the answer was worked out again or argued for in writing. It does not mean that the
original exam paper was read again.

## A. Audit

| | Start (4,906 questions) | Now (5,548 questions) |
|---|---|---|
| Mean score out of 100 | 45.9 | 89.3 |
| Questions at 80 or more | 0 | 4,900 |
| Answers checked with notes | 0 | 5,548 |
| Marked complete | 0 | 3,150 |
| Answer in doubt, shown to the learner | 0 | 9 |
| Without a concept card | 4,906 | 0 |
| Without notes on wrong options, where the format has them | 4,155 | 0 |

648 questions score below 80, the lowest 70. 469 of them are in Physical Education. What most of them lack is a written set of steps.

## B. Mathematical quality

- 2,474 answers are backed by an independent calculation that `tools/teach.js check` repeats. 3,074 are backed by a written reason.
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

**Needs the owner's decision (9).** The source key is kept and the learner sees that it is in doubt.

| Question | Why it is in doubt |
|---|---|
| `j26-id114512` | The key needs the density (1/4)(1 + xy); (1/4)(1 + cy) is printed. |
| `j26-id114593` | Ordered estimates are usually credited to Des Raj, not to Sukhatme. |
| `j26-id114598` | The key holds only for p = q = 1/2. |
| `j26-id114604` | The key fits a plus sign; a minus sign is printed. |
| `jamprob-q13` | The last line of the question is garbled. |
| `probability-assignment-315-q078` | The wording fits 1/3, the key says 1/6. |
| `probability-assignment-315-q081` | Two options are true, and the key is "None of these". |
| `probability-assignment-315-q141` | "Dependent" is true as well as the key. |
| `probability-assignment-315-q215` | The wording fits 11/20, which is not offered. |

**Needs outside material.** Original papers were compared only for the June 2026 key and 173 CSIR questions.

**Not done.**

- 2,390 questions have no full set of steps. Most ask for a single fact; 55 are Physical Education calculations.
- Steps often say what is done without naming the theorem or the reason.
- "What is given" and "what can be ignored" are not shown as separate parts.
- 34 concept cards belong to Physical Education units that have no lesson. Four cards have a lesson that covers them partly:
  `design-t2.basic`, `design-t4.bibd`, `maths-t4.countable`, `probability-t4.data`.
- State SET syllabuses are not mapped.
- 54 questions repeat another one. Their answers agree.

## F. Delivery

Pull requests 209, 210, 212, 219, 221, 223, 227, 230, 240, 251 and 256 are merged and live. Pull request 260 carries this report.
