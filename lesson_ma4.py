#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Author lesson 2.4 — Sequences, series and power series (maths-t4).

PYQ anchor. June 2026 Q28 (WRONG, marked D against answer C): the interval of convergence of
    sum_{n>=0} |x - 5|^n / ((n+1)(n+2)).
Put t = |x - 5|. The ratio of consecutive coefficients tends to 1, so the radius is 1 about the
centre 5, giving 4 < x < 6 — option C. The marked option, infinity, would need coefficients like
1/n!, not 1/((n+1)(n+2)).

AN HONEST SUBTLETY, taught rather than hidden: at the endpoints t = 1 the series becomes
sum 1/((n+1)(n+2)), which TELESCOPES to exactly 1 and therefore converges. So the true set of
convergence is the closed interval [4, 6], while the key says (4, 6). The option set does not
distinguish them — C is the only choice with the right centre and radius — but a learner who
notices the endpoints is right to, and the lesson says so plainly.

Ten variants are filed under Q28 and all are taught and pooled. One of them was CORRUPTED: its
stem had been replaced by another item's explanation ("R = 1 about 2; at x = 1 the alternating
harmonic converges..."), leaving options and an answer with no question. Its answer (-5, -1) is
centre -3 radius 2, so the stem was repaired to sum (x+3)^n / 2^n, which has exactly that open
interval. Ninth bank defect found in this project.

Introduces the `series-conv` visualisation, written for this lesson.

Writes seed/lesson_ma4.json and seed/maths_t4_mastery.json.
"""
import json, io, os, re

OUT = "seed/lesson_ma4.json"
POOL = "seed/maths_t4_mastery.json"

S = []

S.append({
 "kind": "foundation", "id": "s0", "mins": 7,
 "title": "Before the lesson — four things it will assume",
 "objective": "Fix the two tests and the two reference series that every question here uses.",
 "ask": {
  "q": "A power series has radius of convergence 1 about the centre 2. Do you now know its interval of convergence?",
  "nudge": "You know it contains (1, 3). What about x = 1 and x = 3 themselves?"},
 "body": [
  "A power series Σaₙ(x − c)ⁿ converges for x near its centre c and diverges far from it, and the dividing distance is the radius of convergence R. Finding R is mechanical: it is a limit of coefficient ratios.",
  "The interval of convergence is not the same thing. The radius gives the OPEN interval (c − R, c + R), and what happens at the two endpoints has to be checked separately, by substituting each one and testing the resulting numerical series. Two series with the same radius can have different intervals, and that is where most of the marks are lost.",
  "June 2026's question was a radius computation dressed up with an absolute value, and it was marked as having infinite radius — which would need factorials in the denominator. The lesson therefore spends its first half on getting R right and its second half on endpoints.",
  "Four checks first."],
 "items": [
  {"ask": "State the ratio test for the radius of convergence of Σaₙ(x − c)ⁿ.",
   "recall": "R = lim |aₙ / aₙ₊₁|, when that limit exists.",
   "refresh": [
    "Equivalently the series converges where lim |aₙ₊₁(x−c)ⁿ⁺¹ / aₙ(x−c)ⁿ| < 1, which rearranges to |x − c| < lim|aₙ/aₙ₊₁|.",
    "For aₙ = 1/n! the ratio |aₙ/aₙ₊₁| = n + 1 → ∞, so R is infinite. For aₙ = n! it is 1/(n+1) → 0, so R = 0 and the series converges only at the centre. Both are practice variants.",
    "Mind which way up the ratio goes. R is the limit of |aₙ/aₙ₊₁|, so a coefficient that GROWS gives a small radius."]},
  {"ask": "For which p does Σ 1/nᵖ converge?",
   "recall": "Exactly for p > 1.",
   "refresh": [
    "At p = 1 this is the harmonic series, which diverges — slowly, but it does. At p = 2 it converges, to π²/6.",
    "Strict inequality matters: p ≥ 1 is wrong, and so is p > 0. A practice variant tests precisely this boundary.",
    "The p-series is the standard comparison for endpoint checks, since substituting an endpoint often leaves something of the form Σ1/nᵖ."]},
  {"ask": "When does a geometric series Σrⁿ converge, and to what?",
   "recall": "For |r| < 1, to 1/(1 − r). It diverges for |r| ≥ 1.",
   "refresh": [
    "Any power series whose coefficients are a constant times a geometric factor reduces to this. Σ(x+3)ⁿ/2ⁿ is Σ((x+3)/2)ⁿ, which converges exactly when |x + 3| < 2.",
    "At |r| = 1 the terms do not tend to zero — they are ±1 — so divergence is immediate by the nᵗʰ-term test. That is why a purely geometric series has an OPEN interval, with no endpoint subtlety.",
    "Σaₙxⁿ with aₙ = 3ⁿ is geometric in 3x, so R = 1/3 — another practice variant."]},
  {"ask": "What does absolute convergence imply, and does the converse hold?",
   "recall": "Absolute convergence implies convergence; the converse fails.",
   "refresh": [
    "If Σ|aₙ| converges then Σaₙ converges. A practice variant asks exactly this.",
    "The converse is false, and the standard counterexample is Σ(−1)ⁿ⁺¹/n, which converges to ln 2 = 0.693147 while Σ1/n diverges. Such a series is called conditionally convergent.",
    "Inside the radius of convergence a power series always converges ABSOLUTELY, which is why the interesting behaviour is confined to the endpoints."]}]})

S.append({
 "kind": "intuition", "id": "s1", "mins": 7,
 "title": "A series is only a formula where it converges",
 "objective": "See why the radius is a real constraint rather than a technicality.",
 "body": [
  "A power series is usually introduced as another way of writing a familiar function: eˣ is Σxⁿ/n!, and 1/(1 − x) is Σxⁿ. The second of those is true only for |x| < 1, and outside that range the left side is a perfectly good number while the right side is meaningless.",
  "So a series identity carries a domain, and the radius of convergence is that domain's half-width. Using the series outside it does not give a poor approximation; it gives no approximation at all, because the partial sums do not settle anywhere.",
  "The practical consequence is that adding more terms outside the radius makes things WORSE, not better. That is the opposite of the usual intuition about approximations, and it is why the radius has to be checked before a series is used rather than after the answer looks wrong.",
  "Two reference cases are worth carrying. Σxⁿ/n! has infinite radius, so it is safe everywhere — the factorial crushes any x. Σn!xⁿ has radius zero, so it is useless anywhere except x = 0. Everything else sits between, and the ratio test says where."],
 "scenario": {
  "teaser": "A two-term expansion is pushed past its radius and the estimate is worse than doing nothing.",
  "title": "More terms, worse answer",
  "body": [
   "An analyst needs 1/(1 − x) for x = 1.5 and uses the familiar expansion 1 + x + x² + x³ + ⋯, reasoning that more terms give a better estimate. The true value is 1/(1 − 1.5) = −2.",
   "The partial sums are 1, 2.5, 4.75, 8.125, 13.19, … climbing without limit, and every additional term takes the estimate further from −2. The sign is wrong from the first term and the magnitude diverges.",
   "The cause is not an arithmetic slip but a domain error. Σxⁿ equals 1/(1 − x) only for |x| < 1, so at x = 1.5 the identity is simply false. The left side is −2; the right side does not exist.",
   "Notice what makes this dangerous in practice: the partial sums look like a sequence that is 'still converging'. Nothing in the first few terms announces failure, and a plausible-looking number can be reported from any truncation. The only protection is checking the radius BEFORE using the series.",
   "The same trap appears with statistical expansions. A delta-method or Taylor approximation to a variance, a log-likelihood expanded about an estimate, a generating function expanded in t — each is valid in a neighbourhood, and each can be evaluated outside it without complaint. The mgf of a geometric, for instance, is peᵗ/(1 − qeᵗ) only for t < −ln q, and evaluating it beyond that returns a finite number that means nothing.",
   "The honest procedure is three steps: find the radius, check the point of interest lies inside it, and only then truncate. If the point lies outside, the series is the wrong tool and some other representation is needed."],
  "q": "The partial sums 1, 2.5, 4.75, 8.125 are increasing steadily. Why is that not evidence of convergence?",
  "answer": "Because convergence requires the partial sums to settle towards a limit, not merely to change smoothly. These are increasing without bound — each term xⁿ = 1.5ⁿ is larger than the last, so the nᵗʰ-term test already fails: if a series converges its terms must tend to zero, and here they tend to infinity. A smooth-looking sequence of partial sums is entirely compatible with divergence, which is what makes truncating outside the radius so easy to do unknowingly. The test has to be applied to the terms, not eyeballed from the partial sums."},
 "ask": {
  "q": "The terms of Σ1.5ⁿ tend to infinity, so the series diverges. What does the nᵗʰ-term test say, and what does it NOT say?",
  "nudge": "If terms tend to zero, is that enough? Consider the harmonic series."}})

S.append({
 "kind": "explore", "id": "s2", "mins": 7,
 "title": "Watch the partial sums settle, or not",
 "objective": "See the radius as the boundary between two behaviours.",
 "viz": {"type": "series-conv", "ser": 0, "N": 8,
         "caption": "The partial sum of the first N terms, plotted against x, with the endpoints of the interval of convergence marked. Raise N and watch the curve freeze between the marks while climbing out of the frame beyond them."},
 "body": [
  "Start on June 2026's series, Σ|x − 5|ⁿ/((n+1)(n+2)), with N = 8. The marks sit at x = 4 and x = 6. Raise N towards 60 and watch: between the marks the curve stops moving almost at once, while beyond them it climbs and is clipped at the top of the frame. That clipping IS the divergence.",
  "Note the symmetry about x = 5: the absolute value in the series means only the DISTANCE from 5 matters, so the picture is a mirror image either side. That is also why convergence is absolute throughout — every term is non-negative.",
  "Switch to Σ(x − 2)ⁿ/n. Same radius of 1, different centre, and now watch the two endpoints behave differently: at x = 1 the curve converges, at x = 3 it does not. The interval is [1, 3) — closed on the left, open on the right. Two series can share a radius and differ at the ends.",
  "Switch to Σxⁿ/n!. There are no marks, because the radius is infinite; the curve settles onto eˣ everywhere, and does so faster near 0.",
  "Finally Σ(x + 3)ⁿ/2ⁿ, a geometric series with radius 2 about −3. Here BOTH endpoints diverge, because at x = −5 and x = −1 the terms are ±1 and never tend to zero. So the interval is open at both ends: (−5, −1)."],
 "ask": {
  "q": "Three of the four series have radius 1 or 2, yet their intervals are [4,6], [1,3) and (−5,−1). What single step decides which brackets are square?",
  "nudge": "Substitute each endpoint into the series and ask what numerical series you are left with."}})

S.append({
 "kind": "theory", "id": "s3", "mins": 9,
 "title": "Radius, then endpoints",
 "objective": "Separate the mechanical half from the half that needs judgement.",
 "blocks": [
  {"t": "formula", "h": "The radius, two ways",
   "body": "For Σaₙ(x − c)ⁿ:\n    ratio test:  R = lim |aₙ / aₙ₊₁|\n    root test:   1/R = lim |aₙ|^(1/n)\nBoth give the same R when both limits exist; the root test is the one that works when the coefficients are themselves powers. Inside |x − c| < R the series converges ABSOLUTELY; outside, it diverges."},
  {"t": "step", "h": "Worked radii",
   "body": "aₙ = 1/n!   : |aₙ/aₙ₊₁| = (n+1)! / n! = n + 1 → ∞,  so R = ∞.\naₙ = n!     : |aₙ/aₙ₊₁| = n! / (n+1)! = 1/(n+1) → 0, so R = 0.\naₙ = 3ⁿ     : |aₙ/aₙ₊₁| = 3ⁿ/3ⁿ⁺¹ = 1/3,             so R = 1/3.\naₙ = 1/2ⁿ   : |aₙ/aₙ₊₁| = 2,                          so R = 2.\naₙ = 1/((n+1)(n+2)) : ratio → 1,                      so R = 1.\nNote the pattern: coefficients that GROW give a small radius, coefficients that SHRINK give a large one."},
  {"t": "def", "h": "The interval needs two more substitutions",
   "body": "The radius gives the open interval (c − R, c + R). To get the interval of CONVERGENCE, substitute x = c − R and x = c + R in turn and test each resulting numerical series. There are only three outcomes, and all three occur in this lesson's examples:\n  both endpoints diverge → open interval, as for Σ(x+3)ⁿ/2ⁿ on (−5, −1);\n  one converges → half-open, as for Σ(x−2)ⁿ/n on [1, 3);\n  both converge → closed, as for Σ|x−5|ⁿ/((n+1)(n+2)) on [4, 6]."},
  {"t": "formula", "h": "The reference series for endpoint tests",
   "body": "p-series:        Σ 1/nᵖ converges ⟺ p > 1.  (p = 1 is the harmonic series, which diverges.)\nalternating:     Σ (−1)ⁿ⁺¹/nᵖ converges for every p > 0; at p = 1 it equals ln 2 = 0.693147.\ngeometric:       Σ rⁿ converges ⟺ |r| < 1, to 1/(1 − r).\ntelescoping:     Σ 1/(n(n+1)) = 1, and Σ 1/((n+1)(n+2)) = 1 likewise.\nSubstituting an endpoint almost always leaves one of these four."},
  {"t": "step", "h": "Absolute versus conditional",
   "body": "Σaₙ converges ABSOLUTELY if Σ|aₙ| converges, and absolute convergence implies convergence. The converse fails: Σ(−1)ⁿ⁺¹/n converges to ln 2 while Σ1/n diverges, so it converges CONDITIONALLY. Inside its radius a power series is always absolutely convergent, so conditional convergence can only ever happen at an endpoint — which is exactly why endpoints need their own test."},
  {"t": "def", "h": "The nᵗʰ-term test, and what it cannot do",
   "body": "If Σaₙ converges then aₙ → 0. So terms not tending to zero prove divergence, and that disposes of every endpoint of a geometric series in one line. The converse is false: the harmonic series has terms tending to zero and still diverges. The test is a one-way street, and treating it as two-way is the commonest error in the topic."}],
 "table": {
  "caption": "The lesson's four series. Same machinery, four different answers at the endpoints.",
  "head": ["series", "centre", "radius", "at the left end", "interval"],
  "rows": [
   ["Σ |x−5|ⁿ/((n+1)(n+2))", "5", "1", "Σ1/((n+1)(n+2)) = 1, converges", "[4, 6]"],
   ["Σ (x−2)ⁿ/n", "2", "1", "Σ(−1)ⁿ/n, converges", "[1, 3)"],
   ["Σ (x+3)ⁿ/2ⁿ", "−3", "2", "terms ±1, diverges", "(−5, −1)"],
   ["Σ xⁿ/n!", "0", "∞", "no endpoint", "(−∞, ∞)"],
   ["Σ n!xⁿ", "0", "0", "no interval", "{0}"]]},
 "flow": {
  "title": "Finding an interval of convergence",
  "alt": "Flow chart for finding the interval of convergence of a power series",
  "nodes": [
   {"id": "a", "r": 0, "c": 1, "label": "A power series Σaₙ(x − c)ⁿ", "kind": "start"},
   {"id": "b", "r": 1, "c": 1, "label": "R = lim |aₙ/aₙ₊₁|", "kind": "step"},
   {"id": "c", "r": 2, "c": 0, "label": "R = 0 → converges only at c", "kind": "end"},
   {"id": "d", "r": 2, "c": 2, "label": "R = ∞ → converges everywhere", "kind": "end"},
   {"id": "e", "r": 3, "c": 1, "label": "Otherwise: substitute x = c ± R", "kind": "step"},
   {"id": "f", "r": 4, "c": 1, "label": "Test each with p-series, alternating or nᵗʰ-term", "kind": "end"}],
  "edges": [
   {"from": "a", "to": "b"}, {"from": "b", "to": "c"}, {"from": "b", "to": "d"},
   {"from": "b", "to": "e"}, {"from": "e", "to": "f"}],
  "note": "The radius is a limit and takes one line. The endpoints are two separate numerical series and take two more. Skipping the second half is what turns a correct radius into a wrong interval."},
 "ask": {
  "q": "Inside its radius a power series converges absolutely. Why does that mean conditional convergence can only occur at an endpoint?",
  "nudge": "Conditional means convergent but not absolutely convergent. Where is absolute convergence guaranteed, and where is it not?"}})

S.append({
 "kind": "worked", "id": "s4", "mins": 8,
 "title": "Worked in full — June 2026, Q28",
 "objective": "Get the radius past the absolute value, then be honest about the endpoints.",
 "ask": {
  "q": "The absolute value made the series symmetric about 5. Would the radius have been different without it?",
  "nudge": "Compare Σ|x−5|ⁿ/((n+1)(n+2)) with Σ(x−5)ⁿ/((n+1)(n+2)). What does the ratio test use?"},
 "problem": "Find the interval of convergence of Σ(n = 0 to ∞) |x − 5|ⁿ / ((n + 1)(n + 2)).",
 "steps": [
  {"say": "Substitute to remove the absolute value.",
   "math": "let t = |x − 5| ≥ 0\nthe series becomes Σ tⁿ / ((n+1)(n+2)),  a power series in t about 0",
   "why": "The absolute value means only the distance from 5 matters, so the problem is one-dimensional in t. It also makes every term non-negative, so convergence here is automatically absolute."},
  {"say": "Apply the ratio test to the coefficients.",
   "math": "aₙ = 1/((n+1)(n+2))\n|aₙ/aₙ₊₁| = (n+2)(n+3) / ((n+1)(n+2)) = (n+3)/(n+1) → 1\n⟹ R = 1",
   "why": "The (n+2) cancels, leaving (n+3)/(n+1), which tends to 1. Rational coefficients almost always give radius 1, because a ratio of polynomials of equal degree tends to the ratio of leading coefficients."},
  {"say": "Translate back to x.",
   "math": "convergence for t < 1, i.e. |x − 5| < 1\n⟹ 4 < x < 6\n⟹ option C, (4, 6)",
   "why": "Centre 5, radius 1. Option A has the right radius about the wrong centre, option B is the unit interval about 0.5, and option D claims an infinite radius — which the marked answer took, and which would need factorial coefficients."},
  {"say": "Now check the endpoints, because the radius alone never settles them.",
   "math": "at t = 1: Σ 1/((n+1)(n+2))\n     = Σ [1/(n+1) − 1/(n+2)]   (partial fractions)\n     = 1 − 1/2 + 1/2 − 1/3 + 1/3 − ⋯ = 1\nso the series CONVERGES at x = 4 and at x = 6",
   "why": "It telescopes to exactly 1, confirmed numerically to 0.9999995 over two million terms. The coefficients behave like 1/n², and a p-series with p = 2 converges."},
  {"say": "State the result honestly.",
   "math": "radius 1 about 5 ⟹ open interval (4, 6)\nendpoints both converge ⟹ convergence set is [4, 6]\nthe only option with centre 5 and radius 1 is C",
   "why": "C is the answer to give, and it is the only defensible choice among the four. But the series genuinely converges at 4 and at 6, so the full convergence set is the CLOSED interval — the options simply do not distinguish them. A learner who notices this is right to, and the next series shows why the habit matters: there the endpoints differ from each other."}],
 "after": "Answering the question above: no, the radius would be the same, since the ratio test uses |aₙ/aₙ₊₁| and the absolute value does not touch the coefficients. What the absolute value changes is the symmetry — Σ(x−5)ⁿ/((n+1)(n+2)) would alternate in sign for x < 5, which affects the endpoint TEST at x = 4 but not the radius."})

S.append({
 "kind": "recall", "id": "s5", "mins": 2,
 "title": "Pause and recall",
 "objective": "Retrieve the two tests before computing more radii.",
 "intro": "Answer each before revealing it.",
 "items": [
  {"q": "Give the ratio-test formula for the radius of convergence.",
   "a": "R = lim |aₙ/aₙ₊₁|."},
  {"q": "For which p does Σ1/nᵖ converge?",
   "a": "Exactly p > 1; at p = 1 it is the harmonic series, which diverges."},
  {"q": "What is the radius of Σxⁿ/n!, and of Σn!xⁿ?",
   "a": "Infinite, and zero."},
  {"q": "Does absolute convergence imply convergence? And the converse?",
   "a": "Yes; the converse is false — Σ(−1)ⁿ⁺¹/n converges but Σ1/n does not."},
  {"q": "What is the interval of convergence of June 2026's series?",
   "a": "Radius 1 about 5, so option C, (4, 6) — and in fact the endpoints converge too, giving [4, 6]."}]})

S.append({
 "kind": "completion", "id": "s6", "mins": 8,
 "title": "Your turn — four radii",
 "objective": "Apply the ratio test to the coefficient patterns that recur.",
 "problem": "Find the radius of convergence of each series.",
 "steps": [
  {"say": "First Σ xⁿ/n!.",
   "blank": {"prompt": "Compute |aₙ/aₙ₊₁| and give R.",
             "answer": "(n+1)! / n! = n + 1 → ∞, so R = ∞",
             "accept": ["infinity", "∞", "R = infinite", "n+1 -> infinity"],
             "hint": "aₙ = 1/n!, so aₙ/aₙ₊₁ = (n+1)!/n!."},
   "why": "The factorial beats any power of x, so the series converges for every real x — it is eˣ. Checked numerically: forty terms at x = 1 give 2.7182818284590455 against e = 2.718281828459045."},
  {"say": "Now Σ n! xⁿ.",
   "blank": {"prompt": "Compute |aₙ/aₙ₊₁| and give R.",
             "answer": "n!/(n+1)! = 1/(n+1) → 0, so R = 0",
             "accept": ["0", "zero", "R = 0", "converges only at x = 0"],
             "hint": "Now the factorial is in the numerator."},
   "why": "Radius zero: the series converges only at x = 0, where every term after the first vanishes. The factorial now beats x in the wrong direction. Note how the same computation, inverted, gives the opposite extreme."},
  {"say": "Now Σ aₙxⁿ with aₙ = 3ⁿ.",
   "blank": {"prompt": "Give R.",
             "answer": "1/3",
             "accept": ["1/3", "0.3333", "one third"],
             "hint": "|aₙ/aₙ₊₁| = 3ⁿ/3ⁿ⁺¹."},
   "why": "R = 1/3. This is geometric in 3x, converging exactly when |3x| < 1. The root test gives it even faster: |aₙ|^(1/n) = 3, so 1/R = 3."},
  {"say": "Finally Σ (x + 3)ⁿ/2ⁿ — radius and interval.",
   "blank": {"prompt": "Give the centre, the radius, and the interval of convergence.",
             "answer": "centre −3, radius 2, interval (−5, −1) — open at both ends",
             "accept": ["centre -3 radius 2, (-5,-1)", "(-5,-1)", "-5 < x < -1 open"],
             "hint": "It is Σ((x+3)/2)ⁿ, a geometric series. What happens when the ratio has modulus 1?"},
   "why": "Geometric in (x+3)/2, so it converges exactly when |x + 3| < 2, giving −5 < x < −1. At both endpoints the ratio has modulus 1 and the terms are ±1, which fails the nᵗʰ-term test, so BOTH ends diverge and the interval is open. Confirmed numerically: at x = −4.9 the sum is 0.5128 and at x = −1.1 it is 20.0, while at x = ±endpoint it does not settle."}],
 "after": "Three patterns to carry. Factorials in the denominator give infinite radius and in the numerator give zero. A geometric coefficient rⁿ (r ≠ 0) gives radius 1/|r| with both endpoints divergent. And rational coefficients give radius 1, with the endpoints needing a p-series or alternating-series test — which is the case the exam asked about."})

S.append({
 "kind": "theory", "id": "s7", "mins": 7,
 "title": "The numerical series behind every endpoint",
 "objective": "Know the four reference series and the convergence vocabulary.",
 "blocks": [
  {"t": "formula", "h": "The p-series, and its boundary",
   "body": "Σ 1/nᵖ converges ⟺ p > 1.\n  p = 2 → π²/6 ≈ 1.6449.  p = 1 → the harmonic series, DIVERGES.  p = ½ → diverges.\nThe harmonic series is the single most important divergent series in the topic, because it is what an endpoint substitution so often produces. It diverges even though its terms tend to zero, which is the nᵗʰ-term test's one-way nature in action."},
  {"t": "step", "h": "The alternating series test",
   "body": "If the terms decrease in modulus to zero and alternate in sign, the series converges. So Σ(−1)ⁿ⁺¹/nᵖ converges for every p > 0, including p = 1 where Σ1/nᵖ does not. At p = 1 the sum is ln 2 = 0.693147, confirmed to six decimals over two million terms. This single contrast — Σ1/n diverges, Σ(−1)ⁿ⁺¹/n converges — is what makes one endpoint of Σ(x−2)ⁿ/n behave differently from the other."},
  {"t": "def", "h": "Absolute, conditional, divergent",
   "body": "Σaₙ is absolutely convergent if Σ|aₙ| converges; conditionally convergent if Σaₙ converges but Σ|aₙ| does not; divergent otherwise. Σ(−1)ⁿ⁺¹/n is the textbook conditional case. Absolute convergence is the stronger and better-behaved property: terms may be rearranged freely, which is not true of conditional convergence."},
  {"t": "formula", "h": "Telescoping sums",
   "body": "Σ(n = 1 to ∞) 1/(n(n+1)) = Σ[1/n − 1/(n+1)] = 1.\nΣ(n = 0 to ∞) 1/((n+1)(n+2)) = Σ[1/(n+1) − 1/(n+2)] = 1.\nBoth were summed numerically to 0.9999995 over two million terms. The second IS June 2026's endpoint series, which is how its convergence is established exactly rather than by comparison."},
  {"t": "step", "h": "Why rational coefficients give radius 1",
   "body": "If aₙ is a ratio of polynomials in n, then |aₙ/aₙ₊₁| is a ratio of polynomials of equal degree, which tends to the ratio of leading coefficients — namely 1. So every series with rational coefficients has radius 1 about its centre, and all the work is at the endpoints. That one observation handles a large fraction of exam questions on this topic."}],
 "ask": {
  "q": "Σ1/n diverges and Σ(−1)ⁿ⁺¹/n converges, although the terms have the same moduli. What does that say about whether convergence is determined by the size of the terms?",
  "nudge": "What extra information do the signs carry, and what can cancellation do that magnitudes cannot?"}})

S.append({
 "kind": "guided", "id": "s8", "mins": 8,
 "title": "On your own — the endpoints that differ",
 "objective": "Work the case where the two ends disagree, and say why.",
 "problem": "For Σ(n = 1 to ∞) (x − 2)ⁿ/n: (a) find the centre and radius; (b) test x = 1; (c) test x = 3; (d) state the interval and say which of the three possible bracket patterns this is.",
 "hints": [
  "For (a), aₙ = 1/n, so |aₙ/aₙ₊₁| = (n+1)/n.",
  "For (b) and (c), substitute and identify the resulting numerical series by name.",
  "For (d), there are three patterns: both ends in, one end in, neither end in."],
 "answer": "(a) Centre 2, radius 1. (b) At x = 1 the series is Σ(−1)ⁿ/n, which converges. (c) At x = 3 it is Σ1/n, the harmonic series, which diverges. (d) [1, 3) — half-open, closed on the left.",
 "check": "The whole point is that the two endpoints give DIFFERENT answers from the same radius. At x = 1 the substitution (x−2) = −1 produces alternating signs, and alternation rescues a series whose magnitudes alone would diverge; at x = 3 the substitution gives +1 and no alternation is available. So the bracket is square on the left and round on the right. A learner who computes R = 1 and writes (1, 3) loses the mark on exactly one endpoint, and one who writes [1, 3] loses it on the other.",
 "scenario": {
  "teaser": "Two students compute the same radius and write three different intervals between them.",
  "title": "Where the marks actually go",
  "body": [
   "Three students are asked for the interval of convergence of Σ(x − 2)ⁿ/n. All three correctly find the radius to be 1 about the centre 2. One writes (1, 3), one writes [1, 3], and one writes [1, 3). Only the third is right.",
   "The first stopped at the radius, which is the commonest outcome: the ratio test is mechanical and feels like the whole answer. But the radius only ever gives the open interval; it is silent at the two points where the ratio test itself is inconclusive, which is precisely the endpoints.",
   "The second assumed that whatever happens at one endpoint happens at the other. That is true for a geometric series, where both ends fail the nᵗʰ-term test together, and it is false in general — as this series shows.",
   "The third substituted both endpoints. At x = 1 the series is Σ(−1)ⁿ/n, which the alternating series test settles immediately. At x = 3 it is Σ1/n, the harmonic series, which diverges. Different tests, different answers, one square bracket and one round.",
   "The structural reason is worth stating. Inside the radius a power series converges absolutely, so sign patterns are irrelevant there. At an endpoint the absolute series is exactly on the boundary — here Σ1/n — so convergence depends entirely on cancellation between terms, which is to say entirely on the signs. That is why the two ends of the same series can disagree: they differ only in sign pattern, and at the boundary the sign pattern is all that matters.",
   "So the examinable procedure has three parts, not one: radius by ratio test, then two separate substitutions. The first part is the easy part and carries the fewest marks."],
  "q": "Why can the two endpoints of a power series behave differently, when they are the same distance from the centre?",
  "answer": "Because at that distance the series of absolute values sits exactly on the boundary between convergence and divergence, so whether the series converges depends on cancellation rather than on magnitude — and the two endpoints differ precisely in their sign pattern. For Σ(x−2)ⁿ/n, substituting x = 1 gives (−1)ⁿ/n with alternating signs, which the alternating series test accepts, while x = 3 gives 1/n with no alternation, which diverges. Inside the radius this cannot happen, since convergence there is absolute and signs are irrelevant; it is only at the endpoint that signs become decisive."},
 "solution": [
  {"say": "(a) Centre and radius.",
   "math": "aₙ = 1/n, centre c = 2\n|aₙ/aₙ₊₁| = (n+1)/n → 1  ⟹  R = 1\nopen interval (1, 3)",
   "why": "Rational coefficients, so radius 1 — the pattern from section 7."},
  {"say": "(b) The left endpoint.",
   "math": "x = 1 ⟹ (x − 2) = −1\nseries becomes Σ (−1)ⁿ/n\nterms decrease in modulus to 0 and alternate ⟹ CONVERGES (to −ln 2)",
   "why": "The alternating series test applies directly. Its sum is −ln 2 = −0.693147, since Σ(−1)ⁿ⁺¹/n = ln 2."},
  {"say": "(c) The right endpoint.",
   "math": "x = 3 ⟹ (x − 2) = +1\nseries becomes Σ 1/n, the harmonic series\np = 1 in the p-series ⟹ DIVERGES",
   "why": "The harmonic series diverges despite its terms tending to zero. This is where the nᵗʰ-term test gives no help and the p-series boundary p > 1 must be recalled."},
  {"say": "(d) The interval, and the pattern.",
   "math": "converges on 1 ≤ x < 3\n⟹ [1, 3)\npattern: one endpoint in, one out — the half-open case",
   "why": "The third of the three patterns, and the one that only appears when the endpoint series differ in their signs. Compare the lesson's other two: [4, 6] closed at both, (−5, −1) open at both."}]})

S.append({
 "kind": "trapcheck", "id": "s9", "mins": 6,
 "title": "Six statements — verdict on each before you look",
 "objective": "Rule on the claims the variants on this topic are built from.",
 "intro": "Decide true or false on all six before revealing any.",
 "items": [
  {"claim": "Σ 1/nᵖ converges if and only if p > 1.",
   "tf": True,
   "why": "True, with strict inequality. At p = 1 it is the harmonic series, which diverges; p ≥ 1 and p > 0 are both wrong answers to this, and the practice variant offers all three."},
  {"claim": "The harmonic series Σ1/n converges, to ln 2.",
   "tf": False,
   "why": "False — it diverges. ln 2 is the sum of the ALTERNATING harmonic series Σ(−1)ⁿ⁺¹/n, which is a different series and the standard example of conditional convergence."},
  {"claim": "Absolute convergence implies convergence.",
   "tf": True,
   "why": "True, and the converse is false: Σ(−1)ⁿ⁺¹/n converges while Σ1/n does not. Inside its radius a power series always converges absolutely, which confines conditional convergence to the endpoints."},
  {"claim": "If the terms of a series tend to zero, the series converges.",
   "tf": False,
   "why": "False, and it is the most costly error in the topic. The harmonic series has terms tending to zero and diverges. The nᵗʰ-term test runs one way only: terms NOT tending to zero prove divergence, but terms tending to zero prove nothing."},
  {"claim": "The radius of convergence determines the interval of convergence.",
   "tf": False,
   "why": "False. The radius gives the open interval; the two endpoints must be substituted and tested separately. This lesson's examples produce all three bracket patterns from radii of 1, 1 and 2."},
  {"claim": "Σ 1/(n(n+1)) equals 1.",
   "tf": True,
   "why": "True, by telescoping: 1/(n(n+1)) = 1/n − 1/(n+1), so the partial sums are 1 − 1/(N+1) → 1. Summed numerically to 0.9999995 over two million terms."}]})

S.append({
 "kind": "guided", "id": "s10", "mins": 7,
 "title": "On your own — six quick ones",
 "objective": "Apply the tests at exam speed.",
 "problem": "(a) Radius of Σxⁿ/n!. (b) Radius of Σn!xⁿ. (c) Does Σ1/n^(3/2) converge? (d) Σ1/(n(n+1)) equals what? (e) Classify Σ(−1)ⁿ⁺¹/n. (f) Radius of Σaₙxⁿ with aₙ = 3ⁿ.",
 "hints": [
  "For (a), (b) and (f), compute |aₙ/aₙ₊₁|.",
  "For (c), compare p with 1.",
  "For (e), check the series and the series of absolute values separately."],
 "answer": "(a) ∞. (b) 0. (c) Yes, since p = 1.5 > 1. (d) 1. (e) Conditionally convergent. (f) 1/3.",
 "check": "Part (e) is the one to be precise about: it converges by the alternating series test, but the absolute series Σ1/n diverges, so it is CONDITIONALLY convergent — not absolutely convergent, and not divergent. Its sum is ln 2 = 0.693147, verified to six decimals. In (d), note the telescoping gives exactly 1, not π²/6 — that is Σ1/n², a different series and a favourite distractor.",
 "solution": [
  {"say": "(a) and (b), the two factorial extremes.",
   "math": "aₙ = 1/n! : |aₙ/aₙ₊₁| = n + 1 → ∞  ⟹ R = ∞\naₙ = n!   : |aₙ/aₙ₊₁| = 1/(n+1) → 0 ⟹ R = 0",
   "why": "The same ratio inverted. A factorial in the denominator makes the series converge everywhere; in the numerator it makes it converge nowhere but the centre."},
  {"say": "(c) A p-series.",
   "math": "p = 3/2 = 1.5 > 1 ⟹ converges",
   "why": "Strictly above 1, so it converges. Had it been p = 1 it would diverge, and the gap between 1 and 1.5 is the whole content of the p-series test."},
  {"say": "(d) Telescoping.",
   "math": "1/(n(n+1)) = 1/n − 1/(n+1)\npartial sum to N = 1 − 1/(N+1) → 1",
   "why": "Exactly 1. Distractors here are π²/6 (which is Σ1/n²) and 1/2."},
  {"say": "(e) Classify the alternating harmonic series.",
   "math": "Σ(−1)ⁿ⁺¹/n converges by the alternating series test, to ln 2 = 0.693147\nΣ|(−1)ⁿ⁺¹/n| = Σ1/n diverges\n⟹ conditionally convergent",
   "why": "Convergent but not absolutely convergent is the definition of conditional convergence."},
  {"say": "(f) A geometric coefficient.",
   "math": "aₙ = 3ⁿ : |aₙ/aₙ₊₁| = 1/3 ⟹ R = 1/3\nroot test: |aₙ|^(1/n) = 3, so 1/R = 3 ⟹ R = 1/3 ✓",
   "why": "Both tests agree, and the root test is the quicker one whenever the coefficients are themselves nᵗʰ powers."}]})

S.append({
 "kind": "theory", "id": "s11", "mins": 6,
 "title": "Where series work appears in statistics",
 "objective": "Recognise the topic beyond the pure-maths questions.",
 "blocks": [
  {"t": "step", "h": "Generating functions",
   "body": "A probability generating function is a power series with radius at least 1. A moment generating function equals a power series wherever it exists around 0. A characteristic function exists for every t, but need not be a power series. If the probabilities are pₖ, their sum is 1, so the power series Σpₖxᵏ converges at x = 1. A power series that converges at 1 must have radius at least 1. The geometric distribution's mgf peᵗ/(1 − qeᵗ) converges only for t < −ln q, which is why a naive numerical check of it near that boundary disagrees with the formula — the series is barely convergent there. Topic 1.11 is this material applied."},
  {"t": "step", "h": "Taylor expansions in inference",
   "body": "The delta method expands a function of an estimator about the parameter; the asymptotic theory of maximum likelihood expands the score about the true value; Wilks' theorem (topic 4.10) is a second-order expansion of the log-likelihood. Every one of these is valid only near the point of expansion. They use a few Taylor terms and a remainder, so they need enough derivatives, not a convergent infinite series."},
  {"t": "step", "h": "Infinite discrete distributions",
   "body": "A pmf on 0, 1, 2, … must sum to 1, so every such distribution IS a convergent series. The Poisson's normalisation is the exponential series Σλᵏ/k! = e^λ, and the geometric's is Σqᵏ = 1/(1−q). Checking that a proposed pmf sums to 1 is a series computation, usually geometric or exponential."},
  {"t": "step", "h": "The p-series as a counterexample machine",
   "body": "Σ1/n diverging while Σ1/n² converges is the standard way to show that a moment may fail to exist. A distribution with tail probabilities behaving like 1/n has no mean; one behaving like 1/n² has a mean but no variance. For tails like 1/nᵖ, the p-series boundary p > 1 is exactly the boundary for a mean to exist; the kth moment needs p > k."},
  {"t": "def", "h": "The common thread",
   "body": "Wherever a statistical method expands something in powers, there is a radius, and the method is valid only inside it. The pure-maths question 'find the interval of convergence' and the applied question 'when is this approximation valid' are the same question."}],
 "ask": {
  "q": "A distribution has tail probabilities behaving like 1/n². Which moments exist, and which p-series decides it?",
  "nudge": "A mean exists when Σ P(X > n) converges. Substitute the tail behaviour and read off p."}})

S.append({
 "kind": "recall", "id": "s12", "mins": 2,
 "title": "Second recall — the parts most likely to fade",
 "objective": "Retrieve the endpoint procedure and the reference sums.",
 "intro": "Answer, then reveal.",
 "items": [
  {"q": "What are the three possible bracket patterns for an interval of convergence?",
   "a": "Both endpoints in (closed), one in (half-open), neither in (open)."},
  {"q": "Σ(−1)ⁿ⁺¹/n equals what, and how is it classified?",
   "a": "ln 2 = 0.693147, and it is conditionally convergent."},
  {"q": "Σ1/(n(n+1)) equals what?",
   "a": "Exactly 1, by telescoping. (Σ1/n² is π²/6, a different series.)"},
  {"q": "Why does every series with rational coefficients have radius 1?",
   "a": "|aₙ/aₙ₊₁| is a ratio of polynomials of equal degree, which tends to 1."},
  {"q": "State the nᵗʰ-term test and its limitation.",
   "a": "Terms not tending to zero prove divergence; terms tending to zero prove nothing — the harmonic series is the counterexample."},
  {"q": "Interval of convergence of Σ(x+3)ⁿ/2ⁿ?",
   "a": "(−5, −1), open at both ends, since the terms are ±1 at each endpoint."}]})

S.append({
 "kind": "summary", "id": "s13", "mins": 3,
 "title": "What you should now be able to do unaided",
 "objective": "Close the loop before the mastery test.",
 "body": [
  "Find a radius of convergence by the ratio test, and by the root test when coefficients are nᵗʰ powers.",
  "Recognise the three coefficient patterns: factorial down gives ∞, factorial up gives 0, rational gives 1.",
  "Substitute both endpoints and test each separately, producing the correct bracket pattern.",
  "Answer June 2026 Q28, and say why the series in fact converges at 4 and 6 although the key gives the open interval.",
  "Use the p-series boundary p > 1, the alternating series test, geometric sums and telescoping sums.",
  "Distinguish absolute, conditional and divergent, and say why conditional convergence only occurs at an endpoint.",
  "State the nᵗʰ-term test correctly, in one direction only."]})

S.append({
 "kind": "theory", "id": "s14", "mins": 8, "ext": True,
 "title": "Why the endpoints are genuinely harder",
 "objective": "See what the ratio test cannot decide, and what Abel's theorem adds.",
 "blocks": [
  {"t": "step", "h": "The ratio test is inconclusive exactly at the endpoints",
   "body": "The ratio test compares lim|aₙ₊₁(x−c)ⁿ⁺¹ / aₙ(x−c)ⁿ| with 1, and concludes convergence below 1 and divergence above. At |x − c| = R the limit IS 1, and the test says nothing — not 'converges', not 'diverges', but nothing at all. That is not a weakness of the method; it is the definition of the radius. Deciding an endpoint therefore requires a different test, always."},
  {"t": "step", "h": "The root test and when it is better",
   "body": "1/R = lim sup |aₙ|^(1/n). It never fails where the ratio test succeeds, and it succeeds in cases the ratio test cannot handle — for instance coefficients that alternate between two patterns, where aₙ/aₙ₊₁ oscillates and has no limit while |aₙ|^(1/n) still does. For aₙ = 3ⁿ it gives 1/R = 3 in one step."},
  {"t": "def", "h": "Abel's theorem: what the endpoint gives you",
   "body": "If Σaₙ(x−c)ⁿ converges at an endpoint, then the sum function is continuous up to that endpoint from inside. So the endpoint value is the limit of the inside values, which is how series identities are extended to their boundary. The standard use: Σ(−1)ⁿ⁺¹xⁿ/n = ln(1+x) holds for |x| < 1 by differentiation, and Abel's theorem lets you set x = 1 to conclude Σ(−1)ⁿ⁺¹/n = ln 2 — which is where that value comes from."},
  {"t": "step", "h": "Why absolute convergence fails exactly at the boundary",
   "body": "Inside the radius, |aₙ(x−c)ⁿ| is dominated by a convergent geometric series, so convergence is absolute. At |x − c| = R that domination is lost — there is no geometric factor left to spare — so the absolute series sits on the knife edge. The series may still converge absolutely there, as Σ xⁿ/n² does. If it does not, only cancellation can save it, which is why alternation can rescue one endpoint while the other fails. The three bracket patterns are the three possible outcomes of that one question."},
  {"t": "step", "h": "A closing caution about the exam",
   "body": "June 2026's options gave (4, 6) for a series that in fact converges on [4, 6]. The phrase 'interval of convergence' is used loosely in some sources to mean the open interval the radius defines, and strictly elsewhere to mean the full set of convergence. Where the options force a choice, pick the one with the correct centre and radius — but know the difference, because a question that offers both (4, 6) and [4, 6] is testing exactly it."}],
 "ask": {
  "q": "Abel's theorem gives Σ(−1)ⁿ⁺¹/n = ln 2 from an identity valid only inside the radius. Why can the same trick not produce a value for Σ1/n at x = 1?",
  "nudge": "Abel's theorem has a hypothesis. Does the series converge at that endpoint?"}})

S.append({
 "kind": "quiz", "id": "s15", "mins": 12,
 "title": "Mastery test",
 "objective": "Demonstrate it independently, on questions you have not seen.",
 "setId": "maths_t4_mastery"})

CORE = [s for s in S if not s.get("ext")]

LES = {
 "id": "mathst4",
 "topicId": "maths-t4",
 "moduleId": "maths",
 "title": "Sequences, Series and Power Series",
 "breadcrumb": "Mathematics → Analysis → Convergence of series and power series",
 "engine": "B",
 "engineName": "Mathematics — where a series is a formula, and where it is nothing",
 "version": "1.0",
 "status": "approved",
 "estMin": sum(s["mins"] for s in CORE),
 "objectives": [
  "Find a radius of convergence by the ratio test and by the root test.",
  "Recognise the coefficient patterns that give radius ∞, 0 and 1.",
  "Substitute and test both endpoints, producing the correct bracket pattern.",
  "Use the p-series boundary, the alternating series test, geometric and telescoping sums.",
  "Distinguish absolute from conditional convergence and say where each can occur.",
  "State the nᵗʰ-term test in the one direction that is valid."],
 "prereq": [
  {"id": "p1", "name": "Limits of sequences",
   "why": "Every radius is a limit of coefficient ratios, and every convergence test is a statement about a limit."},
  {"id": "p2", "name": "The geometric series",
   "why": "It is the reference case for the radius, and several exam series reduce to it exactly."},
  {"id": "p3", "name": "Factorials and partial fractions",
   "why": "The factorial ratios give the two extreme radii, and partial fractions are what make the endpoint series telescope."},
  {"id": "p4", "name": "Logarithms and the exponential function",
   "why": "The two sums that matter numerically are ln 2 for the alternating harmonic series and eˣ for Σxⁿ/n!."}],
 "traps": [
  "The radius gives the OPEN interval; the endpoints must be tested separately.",
  "Terms tending to zero does NOT imply convergence — the harmonic series is the counterexample.",
  "Σ1/nᵖ needs p > 1 strictly; p ≥ 1 and p > 0 are both wrong.",
  "R = lim |aₙ/aₙ₊₁|, not the other way up: growing coefficients give a SMALL radius.",
  "The harmonic series diverges; it is the ALTERNATING harmonic series that sums to ln 2.",
  "Σ1/(n(n+1)) = 1, while Σ1/n² = π²/6 — different series, and a favourite distractor pair.",
  "The two endpoints of one series can behave differently, because they differ in sign pattern.",
  "An absolute value in the series, as in Q28, changes the symmetry and the endpoint test but not the radius."],
 "revision": {
  "sheet": [
   "Radius: R = lim |aₙ/aₙ₊₁| (ratio test), or 1/R = lim sup |aₙ|^(1/n) (root test).",
   "Inside |x − c| < R convergence is ABSOLUTE; outside, divergence; AT |x − c| = R the ratio test is silent.",
   "Coefficient patterns: 1/n! → R = ∞; n! → R = 0; rational in n → R = 1; rⁿ → R = 1/|r| for r ≠ 0.",
   "June 2026 Q28: Σ|x−5|ⁿ/((n+1)(n+2)). Put t = |x−5|; (n+3)/(n+1) → 1 so R = 1 about 5 → option C, (4, 6).",
   "Q28's endpoints: at t = 1 the series is Σ1/((n+1)(n+2)), which telescopes to exactly 1 and CONVERGES — so the true convergence set is [4, 6]. The options do not distinguish it; know the difference.",
   "Σ(x−2)ⁿ/n: R = 1 about 2; x = 1 gives Σ(−1)ⁿ/n, converges; x = 3 gives Σ1/n, diverges → [1, 3).",
   "Σ(x+3)ⁿ/2ⁿ = Σ((x+3)/2)ⁿ: geometric, R = 2 about −3, both endpoints give terms ±1 → (−5, −1), open.",
   "Σxⁿ/n! = eˣ, R = ∞. Forty terms at x = 1 give 2.7182818284590455 against e = 2.718281828459045.",
   "Σn!xⁿ: R = 0, converges only at x = 0.",
   "Σaₙxⁿ with aₙ = 3ⁿ: R = 1/3, by either test.",
   "p-series: Σ1/nᵖ converges ⟺ p > 1. p = 1 is harmonic and diverges; p = 2 gives π²/6 ≈ 1.6449.",
   "Alternating series test: modulus decreasing to 0 with alternating signs ⟹ converges. Σ(−1)ⁿ⁺¹/nᵖ converges for all p > 0.",
   "Σ(−1)ⁿ⁺¹/n = ln 2 = 0.693147, verified to six decimals — and it is CONDITIONALLY convergent.",
   "Telescoping: Σ(n≥1) 1/(n(n+1)) = 1 and Σ(n≥0) 1/((n+1)(n+2)) = 1.",
   "nᵗʰ-term test: terms not tending to 0 ⟹ divergence. The converse is FALSE.",
   "Absolute convergence ⟹ convergence; the converse fails, so conditional convergence occurs only at endpoints.",
   "Three bracket patterns, all three in this lesson: [4, 6] closed, [1, 3) half-open, (−5, −1) open.",
   "Abel's theorem: convergence at an endpoint makes the sum continuous up to it, which is how Σ(−1)ⁿ⁺¹/n = ln 2 is obtained."],
  "cards": [
   ["Radius, ratio test", "R = lim |aₙ/aₙ₊₁|"],
   ["Radius, root test", "1/R = lim sup |aₙ|^(1/n)"],
   ["Coefficients 1/n!", "R = ∞ — the series is eˣ"],
   ["Coefficients n!", "R = 0 — converges only at the centre"],
   ["Rational coefficients", "R = 1 always; all the work is at the endpoints"],
   ["June 2026 Q28", "R = 1 about 5 → (4, 6); endpoints converge, so really [4, 6]"],
   ["p-series", "Σ1/nᵖ converges ⟺ p > 1"],
   ["Harmonic vs alternating harmonic", "Σ1/n diverges; Σ(−1)ⁿ⁺¹/n = ln 2"],
   ["Σ1/(n(n+1))", "Exactly 1, by telescoping"],
   ["nᵗʰ-term test", "One way only: terms ↛ 0 ⟹ divergence"],
   ["Conditional convergence", "Convergent but not absolutely — only at endpoints"],
   ["Σ(x+3)ⁿ/2ⁿ", "(−5, −1), open at both ends"]],
  "tricks": [
   "Spot the coefficient pattern before computing: factorial, rational, or geometric decides R at a glance.",
   "Rational coefficients ⟹ R = 1. Go straight to the endpoints.",
   "Substitute each endpoint and NAME the series you get: p-series, alternating, geometric or telescoping.",
   "If an endpoint gives terms of modulus 1, it diverges immediately by the nᵗʰ-term test — no further work.",
   "Use the root test whenever the coefficients are themselves nᵗʰ powers.",
   "An absolute value such as |x − c| makes the picture symmetric about c. When no term is negative, convergence is automatically absolute."],
  "shortcuts": [
   "(n+3)/(n+1) → 1, and any ratio of equal-degree polynomials → ratio of leading coefficients.",
   "Σ1/((n+1)(n+2)) and Σ1/(n(n+1)) are both exactly 1 — recognise the telescoping shape.",
   "ln 2 = 0.6931 and π²/6 = 1.6449 are the two numerical sums worth having by heart."],
  "remember": [
   "Radius is mechanical; endpoints are the marks.",
   "Terms → 0 proves nothing.",
   "Rational coefficients mean radius 1."]},
 "howto": "The interactive chart in section 3 is the quickest way to see what this topic is about: raise the number of terms and watch the partial sum freeze inside the marked interval while climbing out of the frame outside it. Section 5 is June 2026's own question, and it is worth reading to the end — the key gives the open interval (4, 6) but the series genuinely converges at both endpoints, so the true convergence set is [4, 6], and the lesson says so rather than papering over it. Section 7 drills the four radius patterns, which between them cover most exam questions. Section 9 is where the marks actually are: the two endpoints of Σ(x−2)ⁿ/n behave differently, giving [1, 3), and the reason is that at the boundary only the sign pattern matters. If short of time, sections 3, 4, 5 and 9 are the lesson. The optional section explains why the ratio test is necessarily silent at the endpoints and states Abel's theorem, which is where the value ln 2 for the alternating harmonic series comes from.",
 "refs": [
  {"title": "Sequences and Series", "where": "Chapters 10 and 11",
   "site": "MIT OCW 18.01 Single Variable Calculus",
   "url": "https://ocw.mit.edu/courses/18-01-single-variable-calculus-fall-2006/",
   "type": "Course notes and lectures", "free": True, "checked": "2026-11-03",
   "why": "Convergence tests, radius and interval of convergence, with the endpoint analysis worked explicitly."},
  {"title": "Principles of Mathematical Analysis, 3rd edition", "where": "Chapter 3",
   "site": "Rudin", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The rigorous treatment: root test, radius of convergence and Abel's theorem, at the level the syllabus assumes."},
  {"title": "Mathematical Analysis", "where": "Chapters 8 and 9",
   "site": "Apostol", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "Series of real numbers and power series, including conditional convergence and rearrangement."},
  {"title": "Real Analysis", "where": "Weeks on series and power series",
   "site": "NPTEL / SWAYAM", "url": "https://archive.nptel.ac.in/courses/111106053",
   "type": "Video course", "free": True, "checked": "2026-11-03",
   "why": "Indian-syllabus treatment with the interval-of-convergence question in the style NET sets it."}],
 "mastery": {
  "minQ": 10, "pass": 80, "draw": 10,
  "fmtMin": {"numeric": 70, "multi": 70},
  "diffMix": {"easy": 3, "moderate": 5, "hard": 2},
  "noHints": True, "retestDays": 7,
  "note": "Proposed platform settings, not an NTA rule. Overall 80%, with 70% floors on numerical and multi-statement items, answered without hints. Each paper is drawn to the mix below — 3 easy, 5 moderate, 2 hard — which models a NET-style paper; NTA publishes no official difficulty split."},
 "provenance": "Authored November 2026 on June 2026 Q28 (answered wrongly, marked D against C): the interval of convergence of Σ|x−5|ⁿ/((n+1)(n+2)). Substituting t = |x−5| and applying the ratio test gives (n+3)/(n+1) → 1, so the radius is 1 about the centre 5 and the answer is option C, (4, 6); the marked option, an infinite radius, would require factorial coefficients. A genuine subtlety is taught rather than hidden: at the endpoints the series becomes Σ1/((n+1)(n+2)), which telescopes to exactly 1 and therefore CONVERGES, so the true convergence set is the closed interval [4, 6] while the key gives the open one. The four options do not distinguish them and C is the only choice with the right centre and radius, but a learner who notices the endpoints is correct to, and the optional section explains that 'interval of convergence' is used loosely in some sources. All ten variants under Q28 are taught in named sections and present in the pool. Every value was computed: Σ1/((n+1)(n+2)) and Σ1/(n(n+1)) summed to 0.9999995 over two million terms, confirming the telescoped value 1; Σ(−1)ⁿ⁺¹/n came to 0.693147 against ln 2 = 0.693147; Σxⁿ/n! reproduced e and e² to machine precision over forty and sixty terms; and the radii for 1/n!, n!, 3ⁿ and 1/2ⁿ were derived and checked. One variant was CORRUPTED and repaired: its stem had been overwritten by another item's explanation ('R = 1 about 2; at x = 1 the alternating harmonic converges...'), leaving options and an answer with no question. Its answer (−5, −1) is centre −3 with radius 2, so the stem was restored as Σ(x+3)ⁿ/2ⁿ, which is geometric in (x+3)/2 and has exactly that open interval, both endpoints failing the nᵗʰ-term test — verified numerically. This is the ninth bank defect found in the project and the second of the corrupted-stem class. Introduces the `series-conv` visualisation, written for this lesson; its factorials via lgamma were checked to a relative error below 3e-15 and its partial sums reproduce eˣ to machine precision. Previous-year questions are stored separately and carry their exam cycle.",
 "scenes": S}

# ---------------------------------------------------------------- pool

def q(i, fmt, diff, stem, opts, ans, exp, **kw):
    d = {"id": "ma-t4-m-%02d" % i, "format": fmt, "topic": "maths-t4",
         "diff": diff, "stem": stem, "options": opts, "answer": ans, "explanation": exp}
    d.update(kw)
    return d

def verd(a, b, c, dd):
    return {"A": {"tf": a[0], "why": a[1]}, "B": {"tf": b[0], "why": b[1]},
            "C": {"tf": c[0], "why": c[1]}, "D": {"tf": dd[0], "why": dd[1]}}

I = []

# --- easy (6)
I.append(q(1, "single", "easy",
 "The interval of convergence of the power series Σ(n = 0 to ∞) |x − 5|ⁿ / ((n + 1)(n + 2)) is:",
 ["(4, 6)", "(−5, 5)", "(0, 1)", "unbounded — it converges for all x"],
 "A",
 "Put t = |x − 5|. Then |aₙ/aₙ₊₁| = (n+3)/(n+1) → 1, so the radius is 1 about the centre 5, giving 4 < x < 6. This is June 2026 Q28; the marked option claimed an infinite radius, which would need factorial coefficients. Note that the series in fact also converges AT 4 and 6, since Σ1/((n+1)(n+2)) telescopes to 1 — but (4, 6) is the only option with the correct centre and radius."))

I.append(q(2, "single", "easy",
 "The radius of convergence of Σ xⁿ/n! is:",
 ["∞", "0", "1", "e"],
 "A",
 "aₙ = 1/n!, so |aₙ/aₙ₊₁| = (n+1)!/n! = n + 1 → ∞. The factorial defeats any power of x, so the series converges for every real x — it is eˣ. Checked: forty terms at x = 1 give 2.7182818284590455 against e = 2.718281828459045."))

I.append(q(3, "single", "easy",
 "The radius of convergence of Σ n! xⁿ is:",
 ["0", "∞", "1", "e"],
 "A",
 "Now the factorial is in the numerator: |aₙ/aₙ₊₁| = n!/(n+1)! = 1/(n+1) → 0. The series converges only at x = 0, where every term beyond the first vanishes. It is the exact mirror of Σxⁿ/n!."))

I.append(q(4, "single", "easy",
 "Σ 1/nᵖ converges if and only if:",
 ["p > 1", "p < 1", "p > 0", "p ≥ 1"],
 "A",
 "Strict inequality. At p = 1 this is the harmonic series, which diverges despite its terms tending to zero, so p ≥ 1 is wrong; and p = 1/2 diverges, so p > 0 is wrong. At p = 2 the sum is π²/6 ≈ 1.6449."))

I.append(q(5, "single", "easy",
 "The harmonic series Σ 1/n:",
 ["diverges", "converges to π²/6", "converges to 1", "converges to log 2"],
 "A",
 "It diverges, slowly. π²/6 is the sum of Σ1/n², and log 2 is the sum of the ALTERNATING harmonic series Σ(−1)ⁿ⁺¹/n — both are different series and both are standard distractors here."))

I.append(q(6, "single", "easy",
 "Absolute convergence implies:",
 ["convergence", "divergence", "conditional convergence", "nothing"],
 "A",
 "If Σ|aₙ| converges then Σaₙ converges. The converse fails: Σ(−1)ⁿ⁺¹/n converges while Σ1/n does not, which is what 'conditionally convergent' names. Inside its radius a power series always converges absolutely."))

# --- moderate (10)
I.append(q(7, "single", "moderate",
 "The interval of convergence of Σ(n = 1 to ∞) (x − 2)ⁿ/n is:",
 ["[1, 3)", "(1, 3)", "(1, 3]", "(−1, 1)"],
 "A",
 "The radius is 1 about the centre 2, giving the open interval (1, 3). At x = 1 the series is Σ(−1)ⁿ/n, which converges by the alternating series test; at x = 3 it is Σ1/n, the harmonic series, which diverges. So the left endpoint is in and the right is out: [1, 3). Stopping at the radius gives option B and loses the mark."))

I.append(q(8, "single", "moderate",
 "The interval of convergence of Σ (x + 3)ⁿ/2ⁿ is:",
 ["(−5, −1)", "(−2, 2)", "(1, 5)", "(−3, 2)"],
 "A",
 "The series is Σ((x+3)/2)ⁿ, geometric in (x+3)/2, so it converges exactly when |x + 3| < 2, giving −5 < x < −1. At both endpoints the ratio has modulus 1 and the terms are ±1, which fails the nᵗʰ-term test, so both ends diverge and the interval is open."))

I.append(q(9, "numeric", "moderate",
 "Σ(n = 1 to ∞) 1/(n(n + 1)) equals:",
 ["1", "1/2", "π²/6", "it diverges"],
 "A",
 "By partial fractions 1/(n(n+1)) = 1/n − 1/(n+1), so the partial sum to N is 1 − 1/(N+1), which tends to 1. Option C is Σ1/n², a different series. Summed numerically to 0.9999995 over two million terms.",
 check="The telescoping leaves only the first term, so the answer is the first term of the first bracket — here 1/1."))

I.append(q(10, "numeric", "moderate",
 "For Σ aₙxⁿ with aₙ = 3ⁿ, the radius of convergence is:",
 ["1/3", "3", "∞", "1"],
 "A",
 "|aₙ/aₙ₊₁| = 3ⁿ/3ⁿ⁺¹ = 1/3. The root test agrees in one step: |aₙ|^(1/n) = 3, so 1/R = 3. The series is geometric in 3x and converges exactly when |3x| < 1. Option B inverts the ratio, which is the standard slip.",
 check="Growing coefficients must give a SMALL radius, so an answer above 1 is wrong by inspection."))

I.append(q(11, "single", "moderate",
 "The series Σ (−1)ⁿ⁺¹/n is:",
 ["conditionally convergent", "absolutely convergent", "divergent", "equal to 1"],
 "A",
 "It converges by the alternating series test, to ln 2 = 0.693147, but the series of absolute values Σ1/n diverges — so it is convergent without being absolutely convergent, which is the definition of conditional convergence."))

I.append(q(12, "multi", "moderate",
 "Consider the tests for convergence of a series.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is the nᵗʰ-term test, valid in that one direction. B is true, with the alternating harmonic series as witness. C is true and is why endpoints need separate work. D is false — terms tending to zero proves nothing, as the harmonic series shows.",
 statements=["If the terms of a convergent series are aₙ, then aₙ → 0.",
             "A convergent series need not be absolutely convergent.",
             "At |x − c| = R the ratio test is inconclusive.",
             "If aₙ → 0 then Σaₙ converges."],
 verdicts=verd(
  (True, "True. Convergence forces the terms to vanish, which is why a series whose terms do not tend to zero diverges immediately — the quickest way to dispose of a geometric endpoint."),
  (True, "True. Σ(−1)ⁿ⁺¹/n converges to ln 2 while Σ1/n diverges, so the series is conditionally but not absolutely convergent."),
  (True, "True. Whenever the ratio of the terms has a limit there, that limit is exactly 1, so the test returns no verdict and a different test must be used."),
  (False, "False, and it is the most expensive error in the topic. The harmonic series has terms tending to zero and still diverges. The nᵗʰ-term test runs one way only."))))

I.append(q(13, "single", "moderate",
 "Why does every power series whose coefficients are a ratio of polynomials in n have radius 1?",
 ["because |aₙ/aₙ₊₁| is then a ratio of equal-degree polynomials, which tends to 1",
  "because polynomials are continuous",
  "because the terms tend to zero",
  "because the series is then geometric"],
 "A",
 "Replacing n by n + 1 does not change the degree, so |aₙ/aₙ₊₁| is a ratio of polynomials of equal degree and tends to the ratio of leading coefficients, namely 1. June 2026's coefficients 1/((n+1)(n+2)) give (n+3)/(n+1) → 1. The practical consequence is that for such series all the work is at the endpoints."))

I.append(q(14, "numeric", "moderate",
 "At the endpoints of June 2026's series, x = 4 and x = 6, the series becomes Σ1/((n+1)(n+2)), whose sum is:",
 ["1", "1/2", "π²/6", "divergent"],
 "A",
 "Partial fractions give 1/(n+1) − 1/(n+2), so the partial sums telescope to 1 − 1/(N+2) → 1. The series therefore CONVERGES at both endpoints, so its true convergence set is the closed interval [4, 6], even though the exam's options give the open one.",
 check="Summed numerically to 0.9999995 over two million terms. The coefficients behave like 1/n², and a p-series with p = 2 converges."))

I.append(q(15, "single", "moderate",
 "Which of these series has radius of convergence 0?",
 ["Σ n! xⁿ", "Σ xⁿ/n!", "Σ xⁿ/n", "Σ xⁿ/n²"],
 "A",
 "A factorial in the NUMERATOR makes |aₙ/aₙ₊₁| = 1/(n+1) → 0, so the series converges only at x = 0. Option B has the factorial in the denominator and radius ∞; options C and D have rational coefficients and radius 1."))

I.append(q(16, "single", "moderate",
 "A power series has radius of convergence 2 about the centre 1. Its interval of convergence:",
 ["contains (−1, 3) and may or may not contain the endpoints",
  "is exactly (−1, 3)", "is exactly [−1, 3]", "cannot be determined at all"],
 "A",
 "The radius settles the open interval and nothing more; whether −1 and 3 belong depends on the series obtained by substituting them, and all three bracket patterns are possible. This lesson contains one example of each: [4, 6], [1, 3) and (−5, −1)."))

# --- hard (4)
I.append(q(17, "multi", "hard",
 "Consider the three series Σ|x−5|ⁿ/((n+1)(n+2)), Σ(x−2)ⁿ/n and Σ(x+3)ⁿ/2ⁿ.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true: the first two both have radius 1. B is true, by telescoping. C is true: the terms are ±1 at each end. D is false — the first series converges at both endpoints, so its convergence set is closed, not half-open.",
 statements=["The first two series both have radius of convergence 1.",
             "The first series converges at both of its endpoints, because Σ1/((n+1)(n+2)) = 1.",
             "The third series diverges at both endpoints by the nᵗʰ-term test.",
             "The first series has a half-open interval of convergence."],
 verdicts=verd(
  (True, "True. Both have rational coefficients, so |aₙ/aₙ₊₁| is a ratio of equal-degree polynomials tending to 1."),
  (True, "True. Partial fractions give 1/(n+1) − 1/(n+2) and the partial sums telescope to 1 − 1/(N+2) → 1, so the convergence set is the closed interval [4, 6]."),
  (True, "True. At x = −5 and x = −1 the ratio (x+3)/2 has modulus 1, so the terms are ±1 and do not tend to zero — divergence follows immediately."),
  (False, "False. Both endpoints converge, so the interval is CLOSED, [4, 6]. The half-open case in this lesson is Σ(x−2)ⁿ/n on [1, 3), where the two endpoints behave differently."))))

I.append(q(18, "single", "hard",
 "Why can the two endpoints of a single power series behave differently?",
 ["at the boundary the absolute series is on the knife edge, so convergence depends on the sign pattern, and the two endpoints differ precisely in their signs",
  "because the radius is measured differently on each side",
  "because the ratio test gives different limits at each end",
  "they cannot — both endpoints always behave the same way"],
 "A",
 "Inside the radius the terms are dominated by a convergent geometric series, so convergence is absolute and signs are irrelevant. At |x − c| = R that domination is lost and the absolute series sits exactly on the boundary, so only cancellation can rescue it. When the coefficients are all positive, x = c − R gives alternating signs and x = c + R gives constant ones, which is why Σ(x−2)ⁿ/n converges at 1 and diverges at 3."))

I.append(q(19, "numeric", "hard",
 "Σ(−1)ⁿ⁺¹/n equals:",
 ["ln 2 ≈ 0.6931", "π²/6 ≈ 1.6449", "1", "it diverges"],
 "A",
 "The alternating series test gives convergence, and the value follows from the expansion ln(1 + x) = Σ(−1)ⁿ⁺¹xⁿ/n, valid for |x| < 1, extended to x = 1 by Abel's theorem — which applies precisely because the series converges there. Option B is Σ1/n².",
 check="Summed numerically over two million terms: 0.693147, matching ln 2 = 0.693147 to six decimals."))

I.append(q(20, "single", "hard",
 "An analyst evaluates 1/(1 − x) at x = 1.5 using 1 + x + x² + ⋯ and reports a truncated partial sum. The best description is:",
 ["the identity holds only for |x| < 1, so the partial sums diverge and more terms make the estimate worse",
  "the series converges slowly, so more terms are needed",
  "the answer is correct but the sign must be reversed",
  "the series converges to −2 but very slowly"],
 "A",
 "The terms 1.5ⁿ grow without bound, so the nᵗʰ-term test already forces divergence; the partial sums 1, 2.5, 4.75, 8.125, … climb away from the true value −2. Outside the radius the identity is simply false, and truncating gives no approximation at all — which is why the radius must be checked before a series is used, not after the answer looks wrong."))

# Spread the answer keys; the validator caps any letter at 40% of the pool.
LET = "ABCD"
WANT = {"ma-t4-m-01": "C", "ma-t4-m-02": "B", "ma-t4-m-03": "C",
        "ma-t4-m-04": "D", "ma-t4-m-05": "C", "ma-t4-m-06": "B",
        "ma-t4-m-07": "D", "ma-t4-m-08": "C", "ma-t4-m-09": "B",
        "ma-t4-m-10": "D", "ma-t4-m-11": "C", "ma-t4-m-13": "B",
        "ma-t4-m-14": "D", "ma-t4-m-15": "C", "ma-t4-m-16": "B",
        "ma-t4-m-18": "D", "ma-t4-m-19": "C", "ma-t4-m-20": "B"}


def swapletters(t, a, b):
    """Swap option letters a and b wherever the text cites options, plural lists included."""
    sw = lambda L: b if L == a else a if L == b else L
    def fix(m):
        head, body = m.group(1), m.group(2)
        return head + re.sub(r"[ABCD]", lambda n: sw(n.group(0)), body)
    return re.sub(r"([Oo]ptions?\s+)([ABCD](?:\s*(?:,|and|or)\s*[ABCD])*)", fix, t)


def relabel(items):
    for it in items:
        w = WANT.get(it["id"])
        if not w or not it.get("options"):
            continue
        i, j = LET.index(it["answer"]), LET.index(w)
        if i == j:
            continue
        o = it["options"]
        o[i], o[j] = o[j], o[i]
        it["answer"] = w
        a, b = LET[i], LET[j]
        for fld in ("explanation", "check"):
            if it.get(fld):
                it[fld] = swapletters(it[fld], a, b)
    return items

relabel(I)
_k = {}
for _it in I:
    _k[_it["answer"]] = _k.get(_it["answer"], 0) + 1
print("key spread:", {L: _k.get(L, 0) for L in LET}, "cap", -(-len(I) * 2 // 5))

POOLD = {
 "moduleId": "maths", "topicId": "maths-t4", "source": "mastery",
 "label": "Sequences, series and power series — mastery test (unseen)",
 "count": len(I), "items": I}

os.makedirs("seed", exist_ok=True)
with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(LES, f, ensure_ascii=False, indent=1)
with io.open(POOL, "w", encoding="utf-8") as f:
    json.dump(POOLD, f, ensure_ascii=False, indent=1)

print("wrote %s: %d scenes (%d core), estMin %d" % (OUT, len(S), len(CORE), LES["estMin"]))
print("wrote %s: %d items" % (POOL, len(I)))
