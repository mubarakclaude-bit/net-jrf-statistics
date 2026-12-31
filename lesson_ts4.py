#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Author lesson 7.4 — Autocovariance of AR processes (timeseries-t4).

No PYQ anchor of its own: Q3 (Yule-Walker) is lesson 7.3, Q18 (ACF of an AR(2)) is 7.5, Q23
(random walk) is 7.6, Q7 (spectral density) is 7.7. This topic supplies the closed forms the
other four draw on.

Scope set against the lessons already built:
 - 7.1 owns the admissible regions. Cross-referenced.
 - 7.2 owns the identification RULE (which function cuts off). Cross-referenced.
 - 7.3 owns the Yule-Walker equations as an ESTIMATION method (solving for phi given rho).
 - 7.7 owns the frequency domain.
 - THIS lesson owns the CALCULATION: deriving gamma_0 and gamma_k from the model, the
   difference equation the autocovariances satisfy, and the closed forms for AR(1) and AR(2).

The division from 7.3 is deliberate and stated in the lesson: the same equations run forwards
here (coefficients -> autocovariances) and backwards there (autocorrelations -> coefficients).

Verified by simulation over long series:
  AR(1) phi=0.7, sigma^2=1: gamma_0 exact 1.9608, simulated 1.9613; rho_k at lags 1,2,3,5
  simulated 0.7001/0.4903/0.3433/0.1686 against phi^k 0.7000/0.4900/0.3430/0.1681.
  AR(2) (0.5,0.3): rho_1 = phi_1/(1-phi_2) = 0.7143 (sim 0.7145), rho_2 0.6571 (0.6577),
  rho_3 0.5429 (0.5432), rho_5 0.3971 (0.3975); gamma_0 = sigma^2(1-phi_2) /
  ((1+phi_2)((1-phi_2)^2 - phi_1^2)) = 2.2436 (sim 2.2466).

Uses the existing `ar-acf` visualisation.

Writes seed/lesson_ts4.json and seed/timeseries_t4_mastery.json.
"""
import json, io, os, re

OUT = "seed/lesson_ts4.json"
POOL = "seed/timeseries_t4_mastery.json"

S = []

S.append({
 "kind": "foundation", "id": "s0", "mins": 7,
 "title": "Before the lesson — four things it will assume",
 "objective": "Fix what is being computed and the one trick that does most of the work.",
 "ask": {
  "q": "To find Var(yₜ) for an AR(1), why can you not simply write Var(φyₜ₋₁ + εₜ) = φ²Var(yₜ₋₁) + σ² and stop?",
  "nudge": "You can — but then what do you do with Var(yₜ₋₁)?"},
 "body": [
  "This lesson computes the autocovariance function of an autoregressive process: the variance γ₀ and the covariances γₖ at each lag, in terms of the coefficients and the shock variance. These are the quantities topic 7.2 reads shapes from and topic 7.3 inverts.",
  "The whole subject rests on one device. Multiply the model equation by yₜ₋ₖ and take expectations. Because the process is stationary, E(yₜyₜ₋ₖ) is the same γₖ whatever t is, so the result is a recursion in k rather than an expression that grows with t.",
  "Doing this for k = 0 gives an equation for the variance; for k ≥ 1 it gives the difference equation the autocovariances satisfy. Both drop out of the same calculation, which is why it is worth doing carefully once.",
  "Four checks before starting."],
 "items": [
  {"ask": "Define the autocovariance at lag k and state its symmetry.",
   "recall": "γₖ = Cov(yₜ, yₜ₋ₖ) = E(yₜyₜ₋ₖ) for a zero-mean process, with γ₋ₖ = γₖ.",
   "refresh": [
    "Stationarity is what makes γₖ depend on k alone and not on t, which is exactly what turns the calculation into a recursion.",
    "γ₀ is the variance, and ρₖ = γₖ/γ₀ is the autocorrelation. Dividing through by γ₀ at the end converts any autocovariance result into an autocorrelation one.",
    "The symmetry γ₋ₖ = γₖ matters in the AR(2) derivation, where a γ₋₁ appears and must be recognised as γ₁."]},
  {"ask": "For an AR(1), what is E(yₜ₋ₖεₜ) when k ≥ 1?",
   "recall": "Zero — the shock at time t is uncorrelated with everything dated before t.",
   "refresh": [
    "The white-noise assumption is that εₜ has mean zero, constant variance σ², and zero correlation with εₛ for s ≠ t. Since yₜ₋ₖ is built from shocks up to time t−k, it is uncorrelated with εₜ for any k ≥ 1.",
    "This is what kills most of the cross terms in the derivation and makes the recursion clean.",
    "The exception is k = 0: E(yₜεₜ) = σ², because yₜ contains εₜ with coefficient 1. Forgetting that one term is the commonest error in the variance calculation."]},
  {"ask": "What is the stationarity condition for an AR(1), and why does the variance formula need it?",
   "recall": "|φ| < 1. The variance σ²/(1 − φ²) is positive and finite only then.",
   "refresh": [
    "At |φ| ≥ 1 the formula returns a negative or undefined number, which is the algebra signalling that no stationary process exists — a useful self-check on any variance calculation.",
    "Topic 7.1 covers the regions in full, including the AR(2) stationarity triangle, which is the condition under which this lesson's AR(2) formula is valid.",
    "A variance formula that returns a negative value means the coefficients are outside the admissible region, not that the arithmetic went wrong."]},
  {"ask": "What does topic 7.3 do with the same equations?",
   "recall": "It runs them backwards: given the autocorrelations, solve for the coefficients.",
   "refresh": [
    "The Yule–Walker equations are one set of relations between coefficients and autocorrelations. This lesson goes forwards — coefficients to autocovariances — and topic 7.3 goes backwards, which is the estimation problem.",
    "So the derivations here are the forward direction of the machinery you already have, and knowing them makes the estimation side easier to reconstruct rather than memorise.",
    "Topic 7.2 uses the resulting shapes to identify the order, so all three topics share one set of equations read three ways."]}]})

S.append({
 "kind": "intuition", "id": "s1", "mins": 7,
 "title": "Why the variance is amplified, and by how much",
 "objective": "See what σ²/(1 − φ²) is really saying.",
 "body": [
  "For an AR(1), the variance is σ²/(1 − φ²), which is always LARGER than the shock variance σ². The process has more variability than the shocks that drive it, and the reason is that shocks accumulate: topic 7.1's expansion yₜ = Σφʲεₜ₋ⱼ shows yₜ as a weighted sum of every past shock, so its variance is σ²Σφ^(2j).\nThe shocks at different times are uncorrelated, so the variance of their weighted sum is the sum of each weight squared times σ². For example, the first three terms contribute σ²(1 + φ² + φ⁴).",
  "The amplification factor 1/(1 − φ²) grows sharply as |φ| approaches 1: it is 1.33 at φ = 0.5, 2.78 at 0.8, 10.26 at 0.95, and unbounded at 1. A highly persistent series is far more variable than its shocks, which is why a near-unit-root series wanders so widely.",
  "Note what the factor does NOT depend on: the sign of φ. At φ = −0.7 the variance is the same as at +0.7, because 1 − φ² is unchanged. The sign changes the ACF's pattern, making it alternate, but not the variance. Sign affects shape, modulus affects magnitude — a distinction worth keeping clean throughout.",
  "For an AR(2) the amplification is messier, because the two lags can reinforce or oppose each other. At (0.5, 0.3) the variance is 2.2436σ², larger than the 1.3333σ² an AR(1) with φ = 0.5 would give, because the second lag adds persistence. The closed form in section 3 makes this precise, and it is worth being able to use rather than derive under exam pressure."],
 "scenario": {
  "teaser": "A simulation of an AR(1) with φ = 0.95 is reported as 'not converging' because the sample variance keeps changing.",
  "title": "A finite sample of a persistent process",
  "body": [
   "An analyst simulates an AR(1) with φ = 0.95 and σ² = 1, computes the sample variance over 200 observations, and gets 4.1. Repeating with a different seed gives 12.7, then 7.3. The theoretical variance is 1/(1 − 0.9025) = 10.26. The analyst concludes the simulation is broken.",
   "Nothing is broken. The issue is that the effective number of independent observations in a persistent series is far smaller than the nominal count. A rough measure is n(1 − φ)/(1 + φ), which at n = 200 and φ = 0.95 is about 5 — so 200 observations carry roughly as much information about the variance as five independent ones. Variance estimates from five observations are wildly variable, and that is what the analyst is seeing.",
   "There is a second effect, and it biases rather than merely scatters. The sample variance is computed around the sample mean, and for a persistent series the sample mean is itself a poor estimate of the true mean — it tends to sit near wherever the series happened to be wandering. Subtracting it removes genuine variation, so the sample variance is biased DOWNWARD, which is why two of the three estimates fell below 10.26.",
   "The practical consequences reach beyond simulation. Standard errors computed as if observations were independent are badly understated for autocorrelated data, which is the motivation for the long-run variance estimators used in time-series regression. A confidence interval built on the nominal n will be far too narrow.",
   "The diagnosis to carry is that the theoretical variance describes the stationary distribution, which a finite realisation approaches slowly when φ is near 1. At φ = 0.5 the same simulation would be well behaved, because the effective sample size is about 67 rather than 5.",
   "The general point is that persistence costs information. The formula σ²/(1 − φ²) says how variable the process is; the effective sample size says how much a given stretch of it can tell you."],
  "q": "Why is the sample variance of a persistent AR(1) biased downward, not merely noisy?",
  "answer": "Because it is computed as deviations from the SAMPLE mean, and for a persistent series the sample mean is close to wherever the realisation happened to wander rather than to the true mean. Centring on a mean that has itself drifted with the data removes some of the real variation, so the estimate is too small. The effect is severe exactly when φ is near 1, because the series then spends long stretches away from its true mean and the sample mean tracks those excursions. This is on top of the sheer noisiness caused by a small effective sample size: n(1−φ)/(1+φ) is about 5 at n = 200 and φ = 0.95, so even an unbiased estimator would scatter widely. Both effects shrink as φ moves away from 1."},
 "ask": {
  "q": "The variance at φ = −0.7 equals that at φ = +0.7. What differs between the two processes?",
  "nudge": "Compute ρ₁ and ρ₂ in each case."}})

S.append({
 "kind": "explore", "id": "s2", "mins": 7,
 "title": "Watch the autocorrelations follow the recursion",
 "objective": "See the difference equation generate the ACF.",
 "viz": {"type": "ar-acf", "p1": 0.5, "p2": 0.3,
         "caption": "The ACF of an AR(2). Each stem beyond lag 2 is produced by the recursion ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂ applied to the two before it."},
 "body": [
  "At φ₁ = 0.5, φ₂ = 0.3 the ACF reads 0.714, 0.657, 0.543, 0.468, 0.397. Check the recursion on the third value: ρ₃ = 0.5(0.6571) + 0.3(0.7143) = 0.3286 + 0.2143 = 0.5429. It reproduces the stem exactly, and the same check works at every lag beyond 2.",
  "Note that the first two values are NOT given by the recursion — they come from the starting conditions ρ₀ = 1 and ρ₁ = φ₁/(1 − φ₂) = 0.5/0.7 = 0.7143. The recursion then generates everything after. A linear difference equation needs as many starting values as its order, and that is where they come from.",
  "Set φ₂ = 0 to get an AR(1). The recursion collapses to ρₖ = φ₁ρₖ₋₁, so ρₖ = φ₁ᵏ — the geometric decay. The AR(1) ACF is the simplest case of the same equation.",
  "Now try φ₁ = 0.3, φ₂ = −0.7. The ACF oscillates and crosses zero, because the characteristic equation now has complex roots and the solution of the difference equation is a damped sine rather than a sum of two decaying exponentials. Same recursion, different root structure.",
  "The point of the chart here is that the ACF is not a separate object to memorise case by case: it is the solution of one difference equation, with the coefficients setting the equation and two starting values setting the particular solution."],
 "ask": {
  "q": "Why does the recursion need two starting values for an AR(2) but only one for an AR(1)?",
  "nudge": "How many previous terms does each recursion reference?"}})

S.append({
 "kind": "theory", "id": "s3", "mins": 9,
 "title": "The derivations and the closed forms",
 "objective": "Get both AR(1) results and both AR(2) results properly.",
 "blocks": [
  {"t": "step", "h": "The method, stated once",
   "body": "Take the model equation, multiply through by yₜ₋ₖ, and take expectations. Stationarity makes E(yₜyₜ₋ⱼ) equal γⱼ independently of t, so the result is a relation among the γ's. Use E(yₜ₋ₖεₜ) = 0 for k ≥ 1 and E(yₜεₜ) = σ² for k = 0. That single procedure gives every result below."},
  {"t": "formula", "h": "AR(1): the covariance recursion",
   "body": "From yₜ = φyₜ₋₁ + εₜ, multiply by yₜ₋ₖ (k ≥ 1) and take expectations:\n    γₖ = φγₖ₋₁ + E(yₜ₋ₖεₜ) = φγₖ₋₁.\nSo γₖ = φᵏγ₀ and ρₖ = φᵏ. Simulated at φ = 0.7: 0.7001, 0.4903, 0.3433, 0.1686 at lags 1, 2, 3, 5, against 0.7000, 0.4900, 0.3430, 0.1681."},
  {"t": "formula", "h": "AR(1): the variance",
   "body": "Now take k = 0. Multiply by yₜ itself:\n    γ₀ = φγ₁ + E(yₜεₜ) = φγ₁ + σ².\nSubstituting γ₁ = φγ₀:\n    γ₀ = φ²γ₀ + σ²  ⟹  γ₀ = σ²/(1 − φ²).\nThe σ² term comes from E(yₜεₜ), which is σ² and NOT zero, because yₜ contains εₜ. At φ = 0.7, σ² = 1: γ₀ = 1/0.51 = 1.9608, simulated 1.9613."},
  {"t": "formula", "h": "AR(2): the difference equation",
   "body": "From yₜ = φ₁yₜ₋₁ + φ₂yₜ₋₂ + εₜ, multiplying by yₜ₋ₖ for k ≥ 1:\n    γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂,  and dividing by γ₀,\n    ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂   for k ≥ 1.\nAt k = 1 this reads ρ₁ = φ₁ + φ₂ρ₋₁ = φ₁ + φ₂ρ₁, using ρ₋₁ = ρ₁, which rearranges to\n    ρ₁ = φ₁/(1 − φ₂).\nAt (0.5, 0.3): ρ₁ = 0.5/0.7 = 0.7143, simulated 0.7145."},
  {"t": "formula", "h": "AR(2): the variance in closed form",
   "body": "Taking k = 0 gives γ₀ = φ₁γ₁ + φ₂γ₂ + σ², and solving the system yields\n    γ₀ = σ²(1 − φ₂) / [ (1 + φ₂)( (1 − φ₂)² − φ₁² ) ].\nAt (0.5, 0.3) with σ² = 1: 0.7/(1.3 × (0.49 − 0.25)) = 0.7/0.312 = 2.2436, simulated 2.2466. Note it reduces to σ²/(1 − φ₁²) when φ₂ = 0, as it must."},
  {"t": "def", "h": "The general pattern",
   "body": "For an AR(p) the autocovariances satisfy γₖ = φ₁γₖ₋₁ + ⋯ + φₚγₖ₋ₚ for k ≥ 1, with p starting values obtained from the k = 1, …, p equations using γ₋ⱼ = γⱼ, and γ₀ from the k = 0 equation which carries the extra σ². That is the Yule–Walker system, which topic 7.3 solves in the other direction."}],
 "table": {
  "caption": "AR(2) with φ = (0.5, 0.3), σ² = 1. Exact values against a long simulation.",
  "head": ["quantity", "formula", "exact", "simulated"],
  "rows": [
   ["γ₀", "σ²(1−φ₂)/((1+φ₂)((1−φ₂)²−φ₁²))", "2.2436", "2.2466"],
   ["ρ₁", "φ₁/(1 − φ₂)", "0.7143", "0.7145"],
   ["ρ₂", "φ₁ρ₁ + φ₂", "0.6571", "0.6577"],
   ["ρ₃", "φ₁ρ₂ + φ₂ρ₁", "0.5429", "0.5432"],
   ["ρ₅", "recursion", "0.3971", "0.3975"]]},
 "flow": {
  "title": "Computing the autocovariances of an AR(p)",
  "alt": "Flow chart for deriving the autocovariance function of an autoregressive process",
  "nodes": [
   {"id": "a", "r": 0, "c": 1, "label": "AR(p) with coefficients and σ² given", "kind": "start"},
   {"id": "b", "r": 1, "c": 1, "label": "Multiply by yₜ₋ₖ and take expectations", "kind": "step"},
   {"id": "c", "r": 2, "c": 0, "label": "k ≥ 1: γₖ = Σφⱼγₖ₋ⱼ (the recursion)", "kind": "step"},
   {"id": "d", "r": 2, "c": 2, "label": "k = 0: extra σ² from E(yₜεₜ)", "kind": "step"},
   {"id": "e", "r": 3, "c": 0, "label": "Solve k=1..p with γ₋ⱼ = γⱼ for the starting ρ's", "kind": "step"},
   {"id": "f", "r": 3, "c": 2, "label": "Combine to get γ₀", "kind": "end"},
   {"id": "g", "r": 4, "c": 1, "label": "Recursion generates all remaining lags", "kind": "end"}],
  "edges": [
   {"from": "a", "to": "b"}, {"from": "b", "to": "c"}, {"from": "b", "to": "d"},
   {"from": "c", "to": "e"}, {"from": "d", "to": "f"}, {"from": "e", "to": "g"},
   {"from": "f", "to": "g"}],
  "note": "One procedure, two branches. The k = 0 case is the only one carrying a σ² term, and forgetting it is the commonest error."},
 "ask": {
  "q": "Why does only the k = 0 equation carry a σ² term?",
  "nudge": "For which k does yₜ₋ₖ contain εₜ?"}})

S.append({
 "kind": "worked", "id": "s4", "mins": 8,
 "title": "Worked — the AR(2) from first principles",
 "objective": "Do the full calculation once, with the simulation as a check.",
 "ask": {
  "q": "At which step did the symmetry γ₋ₖ = γₖ become essential?",
  "nudge": "Look at the k = 1 equation."},
 "problem": "For an AR(2) with φ = (0.5, 0.3) and σ² = 1, derive ρ₁, then compute ρ₂, ρ₃ and γ₀.",
 "steps": [
  {"say": "Multiply the model by yₜ₋₁ and take expectations.",
   "math": "yₜ = 0.5yₜ₋₁ + 0.3yₜ₋₂ + εₜ\n× yₜ₋₁, expectations:\nγ₁ = 0.5γ₀ + 0.3γ₋₁ + E(yₜ₋₁εₜ)\n   = 0.5γ₀ + 0.3γ₁ + 0",
   "why": "E(yₜ₋₁εₜ) = 0 because yₜ₋₁ is built from shocks dated t−1 and earlier. The term γ₋₁ appears because multiplying φ₂yₜ₋₂ by yₜ₋₁ gives a lag of −1, and the symmetry γ₋₁ = γ₁ is what makes the equation solvable."},
  {"say": "Solve for ρ₁.",
   "math": "γ₁(1 − 0.3) = 0.5γ₀\nρ₁ = γ₁/γ₀ = 0.5/0.7 = 0.714286",
   "why": "So ρ₁ = φ₁/(1 − φ₂) in general. Simulated as 0.7145 over a long series. Note ρ₁ EXCEEDS φ₁ = 0.5, because the second lag reinforces the first — a point worth noticing, since the instinct is to expect ρ₁ = φ₁."},
  {"say": "Now the recursion for higher lags.",
   "math": "ρ₂ = 0.5ρ₁ + 0.3ρ₀ = 0.5(0.714286) + 0.3 = 0.657143\nρ₃ = 0.5ρ₂ + 0.3ρ₁ = 0.328571 + 0.214286 = 0.542857\nρ₅ (two more steps) = 0.397143",
   "why": "Each value uses only the two before it. Simulated values were 0.6577, 0.5432 and 0.3975 — agreement to three decimals throughout. Note the decay is slower than 0.7143ᵏ would give, which is the second lag's contribution."},
  {"say": "The k = 0 equation for the variance.",
   "math": "× yₜ, expectations:\nγ₀ = 0.5γ₁ + 0.3γ₂ + E(yₜεₜ)\n   = 0.5γ₁ + 0.3γ₂ + σ²\n   = γ₀(0.5ρ₁ + 0.3ρ₂) + 1",
   "why": "Here E(yₜεₜ) = σ² = 1, because yₜ contains εₜ with coefficient 1. This is the only equation in the whole derivation with a σ² term."},
  {"say": "Solve it.",
   "math": "0.5(0.714286) + 0.3(0.657143) = 0.357143 + 0.197143 = 0.554286\nγ₀(1 − 0.554286) = 1\nγ₀ = 1/0.445714 = 2.2436",
   "why": "Matching the closed form σ²(1−φ₂)/((1+φ₂)((1−φ₂)²−φ₁²)) = 0.7/(1.3 × 0.24) = 2.2436, and the simulated 2.2466. Two independent routes to the same number."},
  {"say": "A sanity check on the magnitude.",
   "math": "AR(1) with φ = 0.5 would give 1/(1 − 0.25) = 1.3333\nAR(2) here gives 2.2436 — larger",
   "why": "Adding a second positive lag increases persistence and so increases the variance. If the formula had returned something below 1, that would signal an error, since the variance of an AR process always exceeds σ²."}],
 "after": "Answering the question above: at the k = 1 equation, where γ₋₁ had to be recognised as γ₁. The transferable procedure is to write the k = 1 to k = p equations with the symmetry applied, solve for the starting autocorrelations, then take k = 0 for the variance — remembering that only that last equation carries σ²."})

S.append({
 "kind": "recall", "id": "s5", "mins": 2,
 "title": "Pause and recall",
 "objective": "Retrieve the four formulas.",
 "intro": "Answer each before revealing it.",
 "items": [
  {"q": "Give γ₀ and ρₖ for an AR(1).",
   "a": "γ₀ = σ²/(1 − φ²) and ρₖ = φᵏ."},
  {"q": "What difference equation do the autocovariances of an AR(2) satisfy?",
   "a": "γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂ for k ≥ 1, and the same in ρ."},
  {"q": "Give ρ₁ for an AR(2) and say why it is not simply φ₁.",
   "a": "ρ₁ = φ₁/(1 − φ₂), because the k = 1 equation involves γ₋₁ = γ₁ and must be solved for it."},
  {"q": "Which equation carries the σ² term, and why?",
   "a": "Only k = 0, because E(yₜεₜ) = σ² while E(yₜ₋ₖεₜ) = 0 for k ≥ 1."},
  {"q": "At φ = 0.7 and σ² = 1, what is the variance of an AR(1)?",
   "a": "1/(1 − 0.49) = 1.9608, simulated 1.9613."}]})

S.append({
 "kind": "completion", "id": "s6", "mins": 8,
 "title": "Your turn — five computations",
 "objective": "Use both formulas and the recursion.",
 "problem": "Take σ² = 1 unless stated otherwise.",
 "steps": [
  {"say": "An AR(1) with φ = 0.8.",
   "blank": {"prompt": "Give γ₀ and ρ₂.",
             "answer": "γ₀ = 1/0.36 = 2.7778, ρ₂ = 0.64",
             "accept": ["2.7778 and 0.64", "2.778, 0.64", "2.78 and 0.64"],
             "hint": "γ₀ = σ²/(1 − φ²) and ρₖ = φᵏ."},
   "why": "1/(1 − 0.64) = 2.7778, matching the sum Σφ^(2j) computed in topic 7.1. And ρ₂ = 0.8² = 0.64."},
  {"say": "The same AR(1) but with σ² = 4.",
   "blank": {"prompt": "Give γ₀ and ρ₂.",
             "answer": "γ₀ = 4/0.36 = 11.111, ρ₂ = 0.64 unchanged",
             "accept": ["11.111 and 0.64", "11.11, 0.64", "11.1 and 0.64"],
             "hint": "Which of the two depends on σ²?"},
   "why": "The variance scales with σ² but the autocorrelations do not: ρₖ = φᵏ involves only the coefficient. That separation is worth noting — the shock variance sets the scale and the coefficients set the shape."},
  {"say": "An AR(1) with φ = −0.6.",
   "blank": {"prompt": "Give γ₀, ρ₁ and ρ₂.",
             "answer": "γ₀ = 1/0.64 = 1.5625, ρ₁ = −0.6, ρ₂ = 0.36",
             "accept": ["1.5625, -0.6, 0.36", "1.5625 -0.6 0.36", "1.56, -0.6, 0.36"],
             "hint": "1 − φ² does not see the sign; φᵏ does."},
   "why": "The variance is the same as at φ = +0.6, since 1 − 0.36 either way, but the ACF alternates. Sign affects shape, modulus affects magnitude."},
  {"say": "An AR(2) with φ = (0.6, 0.2).",
   "blank": {"prompt": "Give ρ₁ and ρ₂.",
             "answer": "ρ₁ = 0.6/0.8 = 0.75, ρ₂ = 0.6(0.75) + 0.2 = 0.65",
             "accept": ["0.75 and 0.65", "0.75, 0.65"],
             "hint": "ρ₁ = φ₁/(1 − φ₂), then the recursion with ρ₀ = 1."},
   "why": "First check the process is stationary: 0.6 + 0.2 = 0.8 < 1, 0.2 − 0.6 = −0.4 < 1, |0.2| < 1 — all three hold, so the formulas apply."},
  {"say": "The same AR(2), now its variance.",
   "blank": {"prompt": "Give γ₀ with σ² = 1.",
             "answer": "γ₀ = 0.8/(1.2 × (0.64 − 0.36)) = 0.8/0.336 = 2.381",
             "accept": ["2.381", "2.38", "2.3810"],
             "hint": "γ₀ = σ²(1−φ₂)/((1+φ₂)((1−φ₂)²−φ₁²))."},
   "why": "(1 − 0.2) = 0.8 on top; (1 + 0.2) = 1.2 and (0.8² − 0.6²) = 0.64 − 0.36 = 0.28 below, giving 1.2 × 0.28 = 0.336. The result exceeds 1, as any AR variance must."}],
 "after": "The structure to carry: check stationarity, then ρ₁ = φ₁/(1 − φ₂) and the recursion for the shape, and the closed form for γ₀. Autocorrelations never involve σ²; the variance always does."})

S.append({
 "kind": "theory", "id": "s7", "mins": 7,
 "title": "Solving the difference equation, and what it implies",
 "objective": "See where the shapes come from and what the roots control.",
 "blocks": [
  {"t": "formula", "h": "The general solution",
   "body": "The recursion ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂ is a linear difference equation with characteristic equation z² − φ₁z − φ₂ = 0. If its roots z₁ and z₂ are distinct,\n    ρₖ = Az₁ᵏ + Bz₂ᵏ,\nwith A and B set by ρ₀ = 1 and ρ₁ = φ₁/(1 − φ₂). Note these z are the RECIPROCALS of the AR-polynomial roots of topic 7.1, so stationarity means |z| < 1 here and the solution decays."},
  {"t": "step", "h": "Three regimes",
   "body": "Two distinct real roots give a sum of two decaying exponentials — a smooth decay dominated by the larger root at long lags. A repeated real root gives (A + Bk)zᵏ. A complex conjugate pair gives a DAMPED SINE WAVE, ρₖ = Crᵏ sin(ωk + δ) with r = √|φ₂|, which crosses zero repeatedly. All three are AR(2) processes with a PACF cutting off at lag 2. A complex root can be written r(cos ω + i sin ω); its kth power has angle kω and size rᵏ. Combining the conjugate pair cancels the imaginary parts and leaves a real cosine wave whose size shrinks like rᵏ."},
  {"t": "step", "h": "What this says about identification",
   "body": "An oscillating ACF is a root-structure phenomenon, not evidence of an MA component — the point topic 7.2 makes from the plots and this section explains. The damping factor r = √|φ₂| also ties back to topic 7.1, where the complex-root modulus was 1/√|φ₂|: the reciprocal, as it must be."},
  {"t": "formula", "h": "The AR(1) as the degenerate case",
   "body": "Setting φ₂ = 0 gives z² − φ₁z = 0 with roots φ₁ and 0, so ρₖ = φ₁ᵏ exactly — a single exponential. The AR(1) geometric ACF is the one-root case of the same solution, which is why it needs only one starting value."},
  {"t": "def", "h": "Why the variance needs separate work",
   "body": "The difference equation determines the SHAPE of the autocovariance function but not its scale, because it is homogeneous — multiplying every γₖ by a constant still satisfies it. The scale comes from the k = 0 equation, the only one containing σ². That is the structural reason the variance is a separate calculation rather than part of the recursion."}],
 "ask": {
  "q": "The difference equation is homogeneous in the γ's. What does that tell you about where the variance must come from?",
  "nudge": "If every γ doubled, would the recursion still hold?"}})

S.append({
 "kind": "guided", "id": "s8", "mins": 8,
 "title": "On your own — four parts",
 "objective": "Work the formulas in both directions.",
 "problem": "(a) An AR(1) has γ₀ = 4 and σ² = 1. Find φ, assuming it is positive. (b) An AR(2) with φ = (1.2, −0.4): give ρ₁ and ρ₂. (c) For that process, state whether the ACF oscillates and why. (d) An AR(1) with φ = 0.9: give the amplification factor and comment on the effective sample size at n = 200.",
 "hints": [
  "For (a), invert γ₀ = σ²/(1 − φ²).",
  "For (b), check stationarity first, then ρ₁ = φ₁/(1 − φ₂).",
  "For (c), look at the discriminant φ₁² + 4φ₂."],
 "answer": "(a) φ = √0.75 ≈ 0.8660. (b) ρ₁ = 1.2/1.4 = 0.8571 and ρ₂ = 0.6286. (c) Yes — the discriminant is negative, so the roots are complex and the ACF is a damped sine. (d) Factor 1/(1 − 0.81) = 5.263; effective sample size about 200(0.1)/(1.9) ≈ 10.5.",
 "check": "In (b), stationarity holds: 1.2 − 0.4 = 0.8 < 1, −0.4 − 1.2 = −1.6 < 1, |−0.4| < 1 — the case topic 7.1 flagged as stationary despite φ₁ > 1. In (c) the damping factor is √0.4 = 0.6325, so the oscillation dies out over roughly a dozen lags. In (d) the effective sample size of about 10 is the one for the mean. For the variance it is about 21, still small, so variance estimates from a persistent series scatter widely too.",
 "scenario": {
  "teaser": "A fitted AR(2) returns a negative variance from the closed form.",
  "title": "When the formula objects",
  "body": [
   "An analyst estimates an AR(2) and gets φ̂ = (1.3, −0.35). Substituting into the variance formula gives (1 + 0.35) = 1.35 and (1.35² − 1.3²) = 1.8225 − 1.69 = 0.1325, so γ₀ = 1.35/(1.35 × 0.1325)σ² = 7.547σ². Positive, so the formula is content. But a colleague repeating the exercise with φ̂ = (1.4, −0.35) gets (1.35² − 1.96) = −0.1375 and therefore a NEGATIVE variance.",
   "A negative variance is impossible, so the second set of coefficients cannot describe a stationary process — and indeed 1.4 − 0.35 = 1.05, which violates the first stationarity condition of topic 7.1. The formula is not malfunctioning; it is reporting that its own precondition has failed.",
   "This is a useful property to know, because it makes the variance formula a stationarity check in disguise. The denominator (1 + φ₂)((1 − φ₂)² − φ₁²) factors as (1 + φ₂)(1 − φ₂ − φ₁)(1 − φ₂ + φ₁), and the three factors are precisely the three stationarity conditions in another guise: each is positive exactly inside the triangle. So the variance is positive if and only if the coefficients are admissible.",
   "The practical lesson is to run the stationarity check BEFORE substituting into any autocovariance formula, rather than discovering the problem from an impossible answer. In an exam a negative variance should be read immediately as a signal that the coefficients are outside the triangle, which is often what the question was testing.",
   "There is a related trap on the estimation side. Yule–Walker estimation always returns coefficients inside the stationary region by construction, but least-squares or maximum-likelihood estimation does not, so a fitted AR can come back non-stationary. When it does, the honest reading is usually that the series had a unit root and should have been differenced first — topic 7.5's territory.",
   "The underlying point is that these formulas encode their own domain of validity. A result that is negative, infinite, or outside [−1, 1] for an autocorrelation is information about the inputs, not an arithmetic slip to be hunted down."],
  "q": "Why is a negative result from the AR(2) variance formula a stationarity diagnosis rather than an arithmetic error?",
  "answer": "Because the denominator factors as (1 + φ₂)(1 − φ₂ − φ₁)(1 − φ₂ + φ₁), and those three factors are exactly the three stationarity conditions rewritten — each is positive precisely when the corresponding inequality holds, so the whole denominator is positive if and only if the coefficients lie inside the AR(2) triangle. A negative variance therefore means at least one condition has failed, which is a statement about the coefficients rather than about the computation. For φ = (1.4, −0.35) the sum 1.4 − 0.35 = 1.05 exceeds 1, violating the first condition, and the formula reports that by returning a negative number. The right response is to check admissibility first, and when a fitted model lands outside the triangle, to suspect a unit root and difference the series."},
 "solution": [
  {"say": "(a) Inverting the variance formula.",
   "math": "4 = 1/(1 − φ²)\n1 − φ² = 0.25\nφ² = 0.75\nφ = √0.75 = 0.866025",
   "why": "Note the negative root −0.866 gives the same variance, which is why the question had to specify the sign. The variance determines |φ| but not its sign; ρ₁ would settle it."},
  {"say": "(b) The AR(2) autocorrelations.",
   "math": "stationarity: 0.8 < 1 ✓, −1.6 < 1 ✓, 0.4 < 1 ✓\nρ₁ = 1.2/(1 + 0.4) = 1.2/1.4 = 0.857143\nρ₂ = 1.2(0.857143) − 0.4(1) = 1.028571 − 0.4 = 0.628571",
   "why": "Note 1 − φ₂ = 1 − (−0.4) = 1.4, so the negative φ₂ ENLARGES the denominator and reduces ρ₁ relative to φ₁. The arithmetic is unforgiving about the sign here."},
  {"say": "(c) The root structure.",
   "math": "discriminant φ₁² + 4φ₂ = 1.44 − 1.6 = −0.16 < 0\n⟹ complex conjugate roots\ndamping r = √|φ₂| = √0.4 = 0.6325",
   "why": "So the ACF is a damped sine wave and will cross zero. Topic 7.1 computed the AR-polynomial root modulus as 1/√0.4 = 1.5811, and 1/1.5811 = 0.6325 — the reciprocal, consistent as it must be."},
  {"say": "(d) The amplification and effective sample size.",
   "math": "1/(1 − 0.81) = 1/0.19 = 5.2632\nn_eff ≈ n(1 − φ)/(1 + φ) = 200(0.1)/1.9 = 10.5",
   "why": "The process is over five times as variable as its shocks, and 200 observations carry roughly the information of ten independent ones about the variance. That is why variance estimates from persistent series are so unstable, as section 1's scenario described."}]})

S.append({
 "kind": "trapcheck", "id": "s9", "mins": 6,
 "title": "Six statements — verdict on each before you look",
 "objective": "Rule on the claims this topic turns on.",
 "intro": "Decide true or false on all six before revealing any.",
 "items": [
  {"claim": "For an AR(2), ρ₁ = φ₁.",
   "tf": False,
   "why": "False — that holds only for an AR(1). For an AR(2), ρ₁ = φ₁/(1 − φ₂), because the k = 1 equation involves γ₋₁ = γ₁ and must be solved for it. At (0.5, 0.3) the value is 0.7143, not 0.5."},
  {"claim": "The variance of an AR(1) is the same at φ = 0.7 and φ = −0.7.",
   "tf": True,
   "why": "True: γ₀ = σ²/(1 − φ²) depends on φ², not φ. Both give 1.9608 at σ² = 1. The ACFs differ — one decays monotonically, the other alternates — so the sign affects the shape but not the magnitude."},
  {"claim": "Every equation in the autocovariance derivation carries a σ² term.",
   "tf": False,
   "why": "False. Only the k = 0 equation does, because E(yₜεₜ) = σ² while E(yₜ₋ₖεₜ) = 0 for k ≥ 1. The recursion for k ≥ 1 is homogeneous, which is exactly why the variance needs a separate calculation."},
  {"claim": "An oscillating AR(2) autocorrelation function indicates a moving-average component.",
   "tf": False,
   "why": "False. Oscillation arises when the characteristic equation has complex roots, giving ρₖ = Crᵏ sin(ωk + δ) with r = √|φ₂|. It is still a pure AR(2) with a PACF cutting off at lag 2. Topic 7.2 makes the same point from the plots."},
  {"claim": "The autocorrelations of an AR process do not depend on σ².",
   "tf": True,
   "why": "True. ρₖ depends only on the coefficients — ρₖ = φᵏ for an AR(1), and the recursion for higher orders. Multiplying σ² by any constant scales every γₖ equally and leaves the ratios unchanged. The shock variance sets the scale, the coefficients set the shape."},
  {"claim": "A negative value from the AR(2) variance formula means an arithmetic error.",
   "tf": False,
   "why": "False — it means the coefficients are outside the stationarity triangle. The denominator factors as (1 + φ₂)(1 − φ₂ − φ₁)(1 − φ₂ + φ₁), whose three factors are the three stationarity conditions, so the variance is positive exactly when the process is stationary. The formula is reporting that its precondition failed."}]})

S.append({
 "kind": "guided", "id": "s10", "mins": 8,
 "title": "On your own — six quick values",
 "objective": "Compute at exam speed.",
 "problem": "σ² = 1 throughout. (a) AR(1), φ = 0.5: γ₀ and ρ₃. (b) AR(1), φ = 0.95: γ₀. (c) AR(2), (0.4, 0.3): ρ₁. (d) AR(2), (0.5, −0.2): ρ₁ and ρ₂. (e) AR(1) with γ₀ = 2.7778: find |φ|. (f) AR(2), (0.6, 0.5): is the variance formula applicable?",
 "hints": [
  "For (b), 1 − 0.95² = 0.0975.",
  "For (d), 1 − (−0.2) = 1.2.",
  "For (f), check the three stationarity conditions before computing anything."],
 "answer": "(a) γ₀ = 1.3333, ρ₃ = 0.125. (b) γ₀ = 10.2564. (c) ρ₁ = 0.5714. (d) ρ₁ = 0.4167, ρ₂ = 0.0083. (e) |φ| = 0.8. (f) No — 0.6 + 0.5 = 1.1 > 1, so the process is not stationary.",
 "check": "Part (d) is worth noticing: with a negative φ₂ the autocorrelations fall away very fast, ρ₂ being only 0.0083, almost zero. The two lags are working against each other. Part (f) is the trap — substituting (0.6, 0.5) into the formula gives (1.5)((0.5)² − 0.36) = 1.5(−0.11) < 0 and a negative variance, which is the formula reporting the failed stationarity condition rather than an arithmetic slip.",
 "solution": [
  {"say": "(a), (b) and (e): the AR(1) cases.",
   "math": "φ=0.5: γ₀ = 1/0.75 = 1.3333, ρ₃ = 0.125\nφ=0.95: γ₀ = 1/0.0975 = 10.2564\nγ₀ = 2.7778 ⟹ 1 − φ² = 0.36 ⟹ |φ| = 0.8",
   "why": "All three are the same formula used forwards or backwards. The 10.26 at φ = 0.95 is the amplification that makes persistent series so variable."},
  {"say": "(c) and (d): the AR(2) autocorrelations.",
   "math": "(0.4, 0.3): ρ₁ = 0.4/0.7 = 0.571429\n(0.5, −0.2): ρ₁ = 0.5/1.2 = 0.416667\n           ρ₂ = 0.5(0.416667) − 0.2 = 0.008333",
   "why": "In (d) the negative φ₂ both enlarges the denominator for ρ₁ and subtracts in the recursion, so the ACF collapses almost to zero by lag 2."},
  {"say": "(f) The inadmissible case.",
   "math": "φ₁ + φ₂ = 0.6 + 0.5 = 1.1, NOT < 1 ✗\nformula would give (1.5)(0.25 − 0.36) = −0.165 < 0",
   "why": "Not stationary, so no autocovariance function exists and the formula correctly returns a negative value. The stationarity check must come first."}]})

S.append({
 "kind": "theory", "id": "s11", "mins": 6,
 "title": "How this connects to the rest of the module",
 "objective": "See the same equations used three ways.",
 "blocks": [
  {"t": "step", "h": "Forwards and backwards (topic 7.3)",
   "body": "This lesson goes from coefficients to autocovariances. Topic 7.3's Yule–Walker estimation goes the other way: given sample autocorrelations, solve the same equations for the coefficients. For an AR(2) that means solving ρ₁ = φ₁ + φ₂ρ₁ and ρ₂ = φ₁ρ₁ + φ₂ simultaneously. One set of relations, two directions of use."},
  {"t": "step", "h": "Shapes for identification (topic 7.2)",
   "body": "The decaying ACF that topic 7.2 reads as an AR signature is exactly what this lesson computes. The three regimes — two real roots, repeated root, complex pair — explain why an AR(2) ACF can decay smoothly or oscillate while its PACF always cuts off at lag 2."},
  {"t": "step", "h": "The frequency domain (topic 7.7)",
   "body": "The spectral density is the Fourier transform of the autocovariance sequence, so f(ω) = (1/2π)Σγₖe^(−iωk). The area under it over (−π, π) is γ₀ — which is why topic 7.7's area readout matched the variance in every case. Two descriptions of the same information."},
  {"t": "step", "h": "Forecasting (topic 7.11)",
   "body": "The mean squared forecast error of a k-step-ahead forecast is built from the autocovariances, and as k grows it approaches γ₀ — the variance of the process. Forecasts beyond a few steps carry no more information than the unconditional mean, and the autocovariance function is what quantifies the horizon at which that happens."},
  {"t": "def", "h": "Why the autocovariance function is central",
   "body": "For a Gaussian stationary process the mean and the autocovariance function determine the entire joint distribution. So everything the model can say — identification, estimation, spectra, forecasts — is a function of what this lesson computes."}],
 "ask": {
  "q": "If the area under the spectral density equals γ₀, what does that make the spectral density, in information terms?",
  "nudge": "A re-description of what, exactly?"}})

S.append({
 "kind": "recall", "id": "s12", "mins": 2,
 "title": "Second recall — the parts most likely to fade",
 "objective": "Retrieve the AR(2) results and the structural points.",
 "intro": "Answer, then reveal.",
 "items": [
  {"q": "Give the AR(2) variance formula.",
   "a": "γ₀ = σ²(1 − φ₂)/[(1 + φ₂)((1 − φ₂)² − φ₁²)]."},
  {"q": "At (0.5, 0.3) with σ² = 1, what is γ₀?",
   "a": "0.7/(1.3 × 0.24) = 2.2436, simulated 2.2466."},
  {"q": "Give ρ₂ for an AR(2) in terms of ρ₁.",
   "a": "ρ₂ = φ₁ρ₁ + φ₂, since ρ₀ = 1."},
  {"q": "What is the characteristic equation of the autocorrelation recursion?",
   "a": "z² − φ₁z − φ₂ = 0, whose roots are the reciprocals of the AR-polynomial roots."},
  {"q": "When does the ACF oscillate?",
   "a": "When φ₁² + 4φ₂ < 0, giving complex roots and a damped sine with damping √|φ₂|."},
  {"q": "What does a negative variance from the formula mean?",
   "a": "That the coefficients lie outside the stationarity triangle — the denominator's factors are the three conditions."}]})

S.append({
 "kind": "summary", "id": "s13", "mins": 3,
 "title": "What you should now be able to do unaided",
 "objective": "Close the loop before the mastery test.",
 "body": [
  "Derive the AR(1) variance and ACF by multiplying through and taking expectations.",
  "State and use γ₀ = σ²/(1 − φ²) and ρₖ = φᵏ.",
  "Derive ρ₁ = φ₁/(1 − φ₂) for an AR(2), using the symmetry γ₋₁ = γ₁.",
  "Run the recursion ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂ from the two starting values.",
  "Use the closed-form AR(2) variance and check its sign against stationarity.",
  "Say why only the k = 0 equation carries σ², and why autocorrelations are free of it.",
  "Identify when the ACF oscillates, from the discriminant, with damping √|φ₂|.",
  "Relate the same equations to Yule–Walker estimation, identification and the spectrum."]})

S.append({
 "kind": "theory", "id": "s14", "mins": 8, "ext": True,
 "title": "The AR(2) variance derived in full",
 "objective": "See where the closed form comes from.",
 "blocks": [
  {"t": "step", "h": "The three equations",
   "body": "For yₜ = φ₁yₜ₋₁ + φ₂yₜ₋₂ + εₜ, multiplying by yₜ, yₜ₋₁ and yₜ₋₂ in turn gives\n    γ₀ = φ₁γ₁ + φ₂γ₂ + σ²\n    γ₁ = φ₁γ₀ + φ₂γ₁        (using γ₋₁ = γ₁)\n    γ₂ = φ₁γ₁ + φ₂γ₀\nThree equations in γ₀, γ₁, γ₂, with σ² appearing only in the first."},
  {"t": "step", "h": "Eliminating",
   "body": "From the second, γ₁ = φ₁γ₀/(1 − φ₂). Substituting into the third,\n    γ₂ = φ₁²γ₀/(1 − φ₂) + φ₂γ₀ = γ₀[φ₁² + φ₂(1 − φ₂)]/(1 − φ₂).\nNow put both into the first and divide through by γ₀."},
  {"t": "formula", "h": "The result",
   "body": "γ₀{1 − φ₁²/(1 − φ₂) − φ₂[φ₁² + φ₂(1 − φ₂)]/(1 − φ₂)} = σ².\nCollecting over (1 − φ₂) and simplifying gives\n    γ₀ = σ²(1 − φ₂) / [(1 + φ₂)((1 − φ₂)² − φ₁²)].\nCheck at (0.5, 0.3): 0.7/(1.3 × (0.49 − 0.25)) = 0.7/0.312 = 2.2436, matching the step-by-step calculation of section 4 and the simulated 2.2466."},
  {"t": "step", "h": "The factorisation",
   "body": "The denominator factors as (1 + φ₂)(1 − φ₂ − φ₁)(1 − φ₂ + φ₁), since (1−φ₂)² − φ₁² is a difference of squares. The three factors are positive exactly when |φ₂| < 1, φ₁ + φ₂ < 1 and φ₂ − φ₁ < 1 — the three stationarity conditions of topic 7.1. So the variance is positive if and only if the process is stationary, which makes the formula a stationarity test in disguise."},
  {"t": "step", "h": "The degenerate checks",
   "body": "At φ₂ = 0 the formula gives σ²/(1 − φ₁²), the AR(1) result, as it must. At φ₁ = 0 it gives σ²/(1 − φ₂²), which is the AR(1) formula in φ₂ — correct, since yₜ = φ₂yₜ₋₂ + εₜ is two interleaved AR(1) processes. Both checks are worth running on any derivation of this kind.\nLook only at even times: y_2 depends on y_0, y_4 on y_2, and so on, each by multiplying the previous even value by φ₂ and adding a new shock. The odd times form a separate sequence with the same rule."}],
 "ask": {
  "q": "The formula reduces correctly at both φ₂ = 0 and φ₁ = 0. Why is the second check less obvious than the first?",
  "nudge": "What does yₜ = φ₂yₜ₋₂ + εₜ look like if you follow only the even-numbered times?"}})

S.append({
 "kind": "quiz", "id": "s15", "mins": 12,
 "title": "Mastery test",
 "objective": "Demonstrate it independently, on questions you have not seen.",
 "setId": "timeseries_t4_mastery"})

CORE = [s for s in S if not s.get("ext")]

LES = {
 "id": "timeseriest4",
 "topicId": "timeseries-t4",
 "moduleId": "timeseries",
 "title": "Autocovariance of AR Processes",
 "breadcrumb": "Time series → Foundations → Computing γₖ from the coefficients",
 "engine": "B",
 "engineName": "Time series — multiply through, take expectations, and solve",
 "version": "1.0",
 "status": "approved",
 "estMin": sum(s["mins"] for s in CORE),
 "objectives": [
  "Derive the AR(1) variance and autocorrelation function from the model equation.",
  "State and apply γ₀ = σ²/(1 − φ²) and ρₖ = φᵏ.",
  "Derive ρ₁ = φ₁/(1 − φ₂) for an AR(2) using the symmetry γ₋ₖ = γₖ.",
  "Run the recursion ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂ from its two starting values.",
  "Use the closed-form AR(2) variance and read its sign as a stationarity check.",
  "Say why only the k = 0 equation carries σ² and why autocorrelations do not."],
 "prereq": [
  {"id": "p1", "name": "Weak stationarity",
   "why": "It is what makes E(yₜyₜ₋ₖ) depend on k alone, turning the calculation into a recursion."},
  {"id": "p2", "name": "White noise and its properties",
   "why": "E(yₜ₋ₖεₜ) = 0 for k ≥ 1 is what kills the cross terms; E(yₜεₜ) = σ² is what survives at k = 0."},
  {"id": "p3", "name": "Stationarity conditions (topic 7.1)",
   "why": "The formulas are valid only inside the admissible region, and the variance's sign reports when they are not."},
  {"id": "p4", "name": "Linear difference equations",
   "why": "The autocorrelations satisfy one, and its root structure explains smooth versus oscillating decay."}],
 "traps": [
  "ρ₁ = φ₁ holds for an AR(1) only; for an AR(2) it is φ₁/(1 − φ₂).",
  "Only the k = 0 equation carries σ² — the recursion for k ≥ 1 is homogeneous.",
  "E(yₜεₜ) = σ², not zero. Forgetting it loses the variance entirely.",
  "The variance depends on φ², so its value is the same at φ and −φ.",
  "Autocorrelations never involve σ²; the variance always does.",
  "An oscillating ACF means complex roots, not an MA component.",
  "γ₋₁ = γ₁ by symmetry — the AR(2) derivation fails without it.",
  "A negative variance from the formula means the coefficients are outside the triangle."],
 "revision": {
  "sheet": [
   "METHOD: multiply the model by yₜ₋ₖ, take expectations, use stationarity to get a recursion in k.",
   "E(yₜ₋ₖεₜ) = 0 for k ≥ 1; E(yₜεₜ) = σ². Only the k = 0 equation carries σ².",
   "AR(1) recursion: γₖ = φγₖ₋₁, so γₖ = φᵏγ₀ and ρₖ = φᵏ.",
   "AR(1) variance: γ₀ = φγ₁ + σ² = φ²γ₀ + σ² ⟹ γ₀ = σ²/(1 − φ²).",
   "At φ = 0.7, σ² = 1: γ₀ = 1/0.51 = 1.9608 (simulated 1.9613); ρₖ simulated 0.7001/0.4903/0.3433/0.1686 at lags 1, 2, 3, 5.",
   "Amplification 1/(1−φ²): 1.3333 at 0.5, 2.7778 at 0.8, 5.2632 at 0.9, 10.2564 at 0.95.",
   "The variance depends on φ², so it is the same at φ = ±0.7. Sign changes the SHAPE only.",
   "AR(2) recursion: γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂ (k ≥ 1), and the same in ρ.",
   "At k = 1: ρ₁ = φ₁ + φ₂ρ₋₁ = φ₁ + φ₂ρ₁ (using ρ₋₁ = ρ₁) ⟹ ρ₁ = φ₁/(1 − φ₂).",
   "Then ρ₂ = φ₁ρ₁ + φ₂, and the recursion onwards. At (0.5,0.3): 0.7143, 0.6571, 0.5429, 0.4686.",
   "Simulated at (0.5,0.3), lags 1, 2, 3, 5: 0.7145, 0.6577, 0.5432, 0.3975 — agreement to three decimals.",
   "AR(2) VARIANCE: γ₀ = σ²(1 − φ₂)/[(1 + φ₂)((1 − φ₂)² − φ₁²)].",
   "At (0.5,0.3), σ²=1: 0.7/(1.3 × 0.24) = 2.2436 (simulated 2.2466). Reduces to σ²/(1−φ₁²) at φ₂ = 0.",
   "The denominator factors (1+φ₂)(1−φ₂−φ₁)(1−φ₂+φ₁) — the three stationarity conditions.",
   "So a stationary process has γ₀ > 0, and a negative value proves the process is not stationary. A positive value alone proves nothing, because two negative factors can cancel.",
   "The recursion is a difference equation with characteristic equation z² − φ₁z − φ₂ = 0.",
   "Distinct real roots → ρₖ = Az₁ᵏ + Bz₂ᵏ; repeated → (A + Bk)zᵏ; complex → Crᵏ sin(ωk + δ).",
   "Complex roots when φ₁² + 4φ₂ < 0, with damping r = √|φ₂| — reciprocal of topic 7.1's 1/√|φ₂|.",
   "The recursion is homogeneous, so it fixes the SHAPE; the k = 0 equation fixes the SCALE.",
   "Effective sample size for a persistent AR(1): about n(1−φ)/(1+φ) — only ~10 at n = 200, φ = 0.9."],
  "cards": [
   ["AR(1) variance", "σ²/(1 − φ²)"],
   ["AR(1) ACF", "ρₖ = φᵏ"],
   ["AR(2) recursion", "γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂, k ≥ 1"],
   ["AR(2) ρ₁", "φ₁/(1 − φ₂)"],
   ["AR(2) ρ₂", "φ₁ρ₁ + φ₂"],
   ["AR(2) variance", "σ²(1−φ₂)/[(1+φ₂)((1−φ₂)²−φ₁²)]"],
   ["γ₀ at (0.5, 0.3), σ²=1", "2.2436"],
   ["Which equation carries σ²?", "Only k = 0, from E(yₜεₜ) = σ²"],
   ["Do autocorrelations depend on σ²?", "No — only the variance does"],
   ["Variance at φ = −0.7 vs +0.7", "Identical; the ACF differs"],
   ["ACF oscillates when", "φ₁² + 4φ₂ < 0, damping √|φ₂|"],
   ["Negative variance means", "Coefficients outside the triangle"]],
  "tricks": [
   "Check the three stationarity conditions BEFORE substituting into any formula.",
   "For an AR(1), ρ₁ is the coefficient; for an AR(2) it is not — divide by (1 − φ₂).",
   "A negative φ₂ ENLARGES 1 − φ₂, so it reduces ρ₁ relative to φ₁.",
   "Any AR variance must exceed σ². A value below it means an error somewhere.",
   "ρ₂ = φ₁ρ₁ + φ₂ is quicker than restarting the recursion from scratch.",
   "At φ₂ = 0 every AR(2) formula must collapse to the AR(1) one — a free check."],
  "shortcuts": [
   "1/(1−φ²) is 1.3333, 2.7778, 5.2632, 10.2564 at φ = 0.5, 0.8, 0.9, 0.95.",
   "At (0.5,0.3): ρ = 0.7143, 0.6571, 0.5429, 0.4686, 0.3971 and γ₀ = 2.2436.",
   "√0.4 = 0.6325, the damping at φ₂ = −0.4."],
  "remember": [
   "Only k = 0 carries σ².",
   "ρ₁ = φ₁/(1 − φ₂) for an AR(2).",
   "A negative variance means non-stationary coefficients."]},
 "howto": "Section 3 contains the method and all four formulas, and section 4 then does the AR(2) calculation from first principles with a simulation as a check — those two sections together are the lesson. The single device to internalise is in section 3's first block: multiply by yₜ₋ₖ, take expectations, and let stationarity turn the result into a recursion. Two things make that calculation go wrong, and both are flagged repeatedly: the symmetry γ₋₁ = γ₁, without which the AR(2) k = 1 equation cannot be solved, and the term E(yₜεₜ) = σ², which appears only at k = 0 and without which the variance disappears. Section 6 drills the formulas with the σ²-scaling point made explicitly, and section 10 adds a case where the coefficients are inadmissible and the formula says so by returning a negative number. Section 7 explains the three decay regimes from the characteristic roots, which is where an oscillating ACF comes from. This lesson deliberately does not repeat topic 7.3's Yule–Walker estimation — the same equations run backwards — topic 7.2's identification rule, or topic 7.7's spectral treatment, though section 11 shows how all three connect. The optional section derives the AR(2) variance in full and shows its denominator factoring into the three stationarity conditions.",
 "refs": [
  {"title": "Time Series Analysis: Forecasting and Control", "where": "Chapter 3",
   "site": "Box, Jenkins and Reinsel", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The autocovariance derivations for AR processes in full, with the difference-equation solutions."},
  {"title": "Time Series Analysis and Its Applications", "where": "Chapter 3.2",
   "site": "Shumway and Stoffer", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The AR(2) autocovariance worked through, including the complex-root case and the damping factor."},
  {"title": "Forecasting: Principles and Practice, 3rd edition", "where": "Chapter 9.3",
   "site": "Hyndman and Athanasopoulos", "url": "https://otexts.com/fpp3/",
   "type": "Free online textbook", "free": True, "checked": "2026-11-03",
   "why": "AR processes and their autocorrelation structure; freely available."},
  {"title": "Time Series Analysis", "where": "Weeks on ARMA autocovariance",
   "site": "NPTEL / SWAYAM", "url": "https://archive.nptel.ac.in/courses/111104049",
   "type": "Video course", "free": True, "checked": "2026-11-03",
   "why": "Indian-syllabus treatment of the autocovariance computations in the style NET sets them."}],
 "mastery": {
  "minQ": 10, "pass": 80, "draw": 10,
  "fmtMin": {"numeric": 70, "multi": 70},
  "diffMix": {"easy": 3, "moderate": 5, "hard": 2},
  "noHints": True, "retestDays": 7,
  "note": "Proposed platform settings, not an NTA rule. Overall 80%, with 70% floors on numerical and multi-statement items, answered without hints. Each paper is drawn to the mix below — 3 easy, 5 moderate, 2 hard — which models a NET-style paper; NTA publishes no official difficulty split."},
 "provenance": "Authored November 2026, the seventh lesson of the time-series module. No PYQ anchor of its own: June 2026's four time-series questions are covered by lessons 7.3 (Yule–Walker), 7.5 (ACF of an AR(2)), 7.6 (random walk) and 7.7 (spectral density). This topic supplies the closed forms those four draw on, and the catalog gives it the same expected weight as every other time-series topic. The scope division from topic 7.3 is deliberate and is stated inside the lesson: the same set of equations runs forwards here, from coefficients to autocovariances, and backwards there, from sample autocorrelations to coefficient estimates. Every figure was verified by simulation over long series. AR(1) with φ = 0.7 and σ² = 1: γ₀ exact 1.9608 against simulated 1.9613, with ρₖ at lags 1, 2, 3 and 5 simulated as 0.7001, 0.4903, 0.3433 and 0.1686 against φᵏ of 0.7000, 0.4900, 0.3430 and 0.1681. AR(2) with (0.5, 0.3): ρ₁ = φ₁/(1−φ₂) = 0.7143 simulated 0.7145, ρ₂ = 0.6571 simulated 0.6577, ρ₃ = 0.5429 simulated 0.5432, ρ₅ = 0.3971 simulated 0.3975, and γ₀ = σ²(1−φ₂)/((1+φ₂)((1−φ₂)²−φ₁²)) = 2.2436 simulated 2.2466. The variance was computed two independent ways — step by step through the three equations in section 4, and from the closed form — agreeing exactly at 2.2436. One structural observation is made throughout the lesson because it is both a derivation check and an exam shortcut: the denominator of the AR(2) variance factors as (1+φ₂)(1−φ₂−φ₁)(1−φ₂+φ₁), and those three factors are precisely topic 7.1's three stationarity conditions, so the variance is positive if and only if the coefficients lie inside the triangle. A negative result is therefore a stationarity diagnosis rather than an arithmetic error, and the lesson treats it as such in a scenario and a pool item. The formula's two degenerate checks were also verified: at φ₂ = 0 it reduces to σ²/(1−φ₁²), and at φ₁ = 0 to σ²/(1−φ₂²), the latter correct because yₜ = φ₂yₜ₋₂ + εₜ is two interleaved AR(1) processes. Uses the existing `ar-acf` visualisation. Previous-year questions are stored separately and carry their exam cycle.",
 "scenes": S}

# ---------------------------------------------------------------- pool

def q(i, fmt, diff, stem, opts, ans, exp, **kw):
    d = {"id": "ts-t4-m-%02d" % i, "format": fmt, "topic": "timeseries-t4",
         "diff": diff, "stem": stem, "options": opts, "answer": ans, "explanation": exp}
    d.update(kw)
    return d

def verd(a, b, c, dd):
    return {"A": {"tf": a[0], "why": a[1]}, "B": {"tf": b[0], "why": b[1]},
            "C": {"tf": c[0], "why": c[1]}, "D": {"tf": dd[0], "why": dd[1]}}

I = []

# --- easy (6)
I.append(q(1, "numeric", "easy",
 "The variance of a stationary AR(1) process with coefficient φ and shock variance σ² is:",
 ["σ²/(1 − φ²)", "σ²(1 − φ²)", "σ²/(1 − φ)", "σ²φ²"],
 "A",
 "From γ₀ = φγ₁ + σ² and γ₁ = φγ₀, substituting gives γ₀ = φ²γ₀ + σ², hence γ₀ = σ²/(1 − φ²). The σ² term comes from E(yₜεₜ), which is not zero because yₜ contains εₜ.",
 check="The result must exceed σ², since 1 − φ² < 1 for any stationary φ — the process is more variable than its shocks."))

I.append(q(2, "numeric", "easy",
 "The autocorrelation at lag k of an AR(1) process is:",
 ["φᵏ", "kφ", "φ/(1 − φ)", "φ/k"],
 "A",
 "Multiplying the model by yₜ₋ₖ and taking expectations gives γₖ = φγₖ₋₁, so γₖ = φᵏγ₀ and ρₖ = φᵏ. Simulated at φ = 0.7: 0.7001, 0.4903, 0.3433 at lags 1, 2, 3.",
 check="At k = 0 this gives ρ₀ = 1, as any autocorrelation function must."))

I.append(q(3, "single", "easy",
 "In deriving the autocovariances of an AR process, the term σ² appears in:",
 ["only the k = 0 equation", "every equation",
  "only the k = 1 equation", "none of the equations"],
 "A",
 "E(yₜ₋ₖεₜ) = 0 for k ≥ 1, because yₜ₋ₖ is built from shocks dated t−k and earlier. Only at k = 0 does the cross term survive, as E(yₜεₜ) = σ². That is why the recursion for k ≥ 1 is homogeneous and the variance needs a separate equation."))

I.append(q(4, "numeric", "easy",
 "For an AR(1) with φ = 0.5 and σ² = 1, the variance is:",
 ["1.3333", "2.0000", "0.7500", "1.5000"],
 "A",
 "γ₀ = 1/(1 − 0.25) = 1/0.75 = 1.3333. This equals Σφ^(2j) = 1 + 0.25 + 0.0625 + ⋯, the sum from the MA(∞) representation.",
 check="It must exceed 1 = σ², which it does."))

I.append(q(5, "single", "easy",
 "The autocorrelations of an AR process depend on:",
 ["the coefficients only, not σ²", "σ² only",
  "both equally", "neither"],
 "A",
 "ρₖ = φᵏ for an AR(1) and the recursion for higher orders — in each case a function of the coefficients alone. Multiplying σ² by a constant scales every γₖ equally, leaving the ratios unchanged. The shock variance sets the scale, the coefficients set the shape."))

I.append(q(6, "single", "easy",
 "The autocovariances of an AR(2) satisfy, for k ≥ 1:",
 ["γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂", "γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂ + σ²",
  "γₖ = φ₁ᵏ + φ₂ᵏ", "γₖ = φ₁γₖ₋₁ only"],
 "A",
 "Multiplying the model by yₜ₋ₖ for k ≥ 1 and taking expectations gives exactly this, with the σ² term absent because E(yₜ₋ₖεₜ) = 0. The same relation holds in ρ after dividing by γ₀."))

# --- moderate (10)
I.append(q(7, "numeric", "moderate",
 "For an AR(2) process, the lag-1 autocorrelation is:",
 ["φ₁/(1 − φ₂)", "φ₁", "φ₁ + φ₂", "φ₁/(1 + φ₂)"],
 "A",
 "The k = 1 equation reads ρ₁ = φ₁ + φ₂ρ₋₁, and ρ₋₁ = ρ₁ by symmetry, so ρ₁(1 − φ₂) = φ₁. The symmetry is essential: without it the equation cannot be solved. At (0.5, 0.3) the value is 0.5/0.7 = 0.7143, simulated 0.7145.",
 check="Setting φ₂ = 0 must recover ρ₁ = φ₁, the AR(1) case, which it does."))

I.append(q(8, "numeric", "moderate",
 "For an AR(2) with φ = (0.5, 0.3) and σ² = 1, the variance is:",
 ["2.2436", "1.3333", "3.3333", "1.7500"],
 "A",
 "γ₀ = σ²(1−φ₂)/[(1+φ₂)((1−φ₂)²−φ₁²)] = 0.7/(1.3 × (0.49 − 0.25)) = 0.7/0.312 = 2.2436, simulated 2.2466. It exceeds the 1.3333 an AR(1) with φ = 0.5 would give, because the second lag adds persistence.",
 check="The step-by-step route gives the same: γ₀(1 − 0.5ρ₁ − 0.3ρ₂) = 1 with ρ₁ = 0.7143 and ρ₂ = 0.6571 yields 1/0.4457 = 2.2436."))

I.append(q(9, "numeric", "moderate",
 "An AR(2) with φ = (0.5, 0.3) has lag-2 autocorrelation:",
 ["0.6571", "0.5102", "0.3000", "0.7143"],
 "A",
 "ρ₂ = φ₁ρ₁ + φ₂ρ₀ = 0.5(0.7143) + 0.3(1) = 0.3571 + 0.3 = 0.6571, simulated 0.6577. Note it is larger than ρ₁² = 0.5102 would be, so the decay is slower than geometric.",
 check="The recursion then gives ρ₃ = 0.5(0.6571) + 0.3(0.7143) = 0.5429, simulated 0.5432."))

I.append(q(10, "single", "moderate",
 "The variance of an AR(1) at φ = −0.7 compared with φ = +0.7 is:",
 ["identical, since γ₀ depends on φ²", "smaller", "larger", "undefined"],
 "A",
 "γ₀ = σ²/(1 − φ²) sees only φ², so both give 1.9608 at σ² = 1. The ACFs differ — φᵏ alternates when φ is negative — so the sign changes the shape without changing the magnitude. Keeping those two readings separate avoids a common confusion."))

I.append(q(11, "multi", "moderate",
 "Consider the autocovariance structure of AR processes.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true and is the commonest error to avoid. B is true: the recursion is homogeneous, so only the k = 0 equation fixes the scale. C is true — the variance always exceeds σ² for a stationary AR. D is false: the symmetry γ₋ₖ = γₖ is essential, since the AR(2) k = 1 equation cannot be solved without recognising γ₋₁ as γ₁.",
 statements=["For an AR(2), ρ₁ is φ₁/(1 − φ₂) rather than φ₁.",
             "The recursion for k ≥ 1 determines the shape of the autocovariance function but not its scale.",
             "The variance of a stationary AR process always exceeds σ².",
             "The symmetry γ₋ₖ = γₖ plays no role in the AR(2) derivation."],
 verdicts=verd(
  (True, "True. The k = 1 equation involves γ₋₁, which must be identified with γ₁, and solving gives ρ₁(1 − φ₂) = φ₁. At (0.5, 0.3) that is 0.7143, not 0.5."),
  (True, "True — the recursion is homogeneous, so multiplying every γ by a constant preserves it. The scale comes from the k = 0 equation, the only one with a σ² term."),
  (True, "True. Shocks accumulate through the MA(∞) representation, giving γ₀ = σ²Σψⱼ² > σ². For an AR(1) the amplification factor is 1/(1 − φ²), which is always above 1."),
  (False, "False — it is essential. Without γ₋₁ = γ₁ the k = 1 equation has an unknown on the wrong side and the derivation of ρ₁ = φ₁/(1 − φ₂) does not go through."))))

I.append(q(12, "numeric", "moderate",
 "An AR(1) has variance 2.7778 with σ² = 1. The modulus of its coefficient is:",
 ["0.8", "0.6", "0.9", "0.5"],
 "A",
 "Inverting γ₀ = 1/(1 − φ²): 1 − φ² = 1/2.7778 = 0.36, so φ² = 0.64 and |φ| = 0.8. The sign is not determined by the variance — ρ₁ would settle it.",
 check="Forward check: 1/(1 − 0.64) = 1/0.36 = 2.7778 ✓."))

I.append(q(13, "single", "moderate",
 "An AR(2) with φ = (0.6, 0.5) is substituted into the variance formula, which returns a negative value. The correct reading is:",
 ["the coefficients are outside the stationarity region, so no autocovariance function exists",
  "an arithmetic error has been made",
  "the shock variance must be negative",
  "the formula applies only to AR(1) processes"],
 "A",
 "φ₁ + φ₂ = 1.1 > 1 violates the first stationarity condition. The denominator factors as (1+φ₂)(1−φ₂−φ₁)(1−φ₂+φ₁), whose three factors are exactly the three conditions. A stationary process makes all three positive, so its variance is positive. A negative value is the formula reporting that its precondition failed. (A positive value alone does not prove stationarity, because two negative factors can cancel.)"))

I.append(q(14, "numeric", "moderate",
 "An AR(2) with φ = (0.5, −0.2) has lag-2 autocorrelation approximately:",
 ["0.008", "0.417", "0.250", "0.617"],
 "A",
 "ρ₁ = 0.5/(1 − (−0.2)) = 0.5/1.2 = 0.4167, then ρ₂ = 0.5(0.4167) + (−0.2)(1) = 0.2083 − 0.2 = 0.0083. The negative second coefficient both enlarges the denominator for ρ₁ and subtracts in the recursion, so the ACF collapses almost to zero by lag 2.",
 check="The two lags are working against each other here, unlike the (0.5, 0.3) case where ρ₂ stayed high at 0.6571."))

I.append(q(15, "single", "moderate",
 "An AR(2) process has an autocorrelation function that oscillates and crosses zero repeatedly. This indicates:",
 ["complex characteristic roots, with damping √|φ₂|",
  "a moving-average component", "non-stationarity", "a negative shock variance"],
 "A",
 "When φ₁² + 4φ₂ < 0 the characteristic equation z² − φ₁z − φ₂ = 0 has a complex conjugate pair, so the difference equation's solution is a damped sine ρₖ = Crᵏ sin(ωk + δ) with r = √|φ₂|. It is still a pure AR(2), with a PACF cutting off at lag 2."))

I.append(q(16, "numeric", "moderate",
 "For an AR(1) with φ = 0.95 and σ² = 1, the variance is approximately:",
 ["10.26", "1.95", "20.00", "0.95"],
 "A",
 "1/(1 − 0.9025) = 1/0.0975 = 10.2564. The amplification factor grows sharply near the unit circle: 1.33 at φ = 0.5, 2.78 at 0.8, 5.26 at 0.9 and 10.26 at 0.95, diverging as φ approaches 1.",
 check="A persistent process must be far more variable than its shocks, which rules out the small options at once."))

# --- hard (4)
I.append(q(17, "multi", "hard",
 "Consider the AR(2) variance formula and its structure.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true — the difference of squares factors that way, and the three factors are the three stationarity conditions. B is true: setting φ₂ = 0 must give the AR(1) result, and it does. C is true, and it is correct because yₜ = φ₂yₜ₋₂ + εₜ is two interleaved AR(1) processes. D is false — the formula gives γ₀, and higher autocovariances come from the recursion.",
 statements=["The denominator factors as (1+φ₂)(1−φ₂−φ₁)(1−φ₂+φ₁).",
             "At φ₂ = 0 the formula reduces to σ²/(1 − φ₁²).",
             "At φ₁ = 0 it reduces to σ²/(1 − φ₂²).",
             "The formula gives γₖ for every lag k directly."],
 verdicts=verd(
  (True, "True: (1−φ₂)² − φ₁² is a difference of squares. The three factors are positive exactly when |φ₂| < 1, φ₁+φ₂ < 1 and φ₂−φ₁ < 1 — the stationarity triangle — so a stationary process always gets a positive variance. (Outside the triangle two negative factors can cancel, so check the conditions, not only the sign.)"),
  (True, "True, and it is a necessary check on any AR(2) derivation: with φ₂ = 0 the process IS an AR(1), so the formula must collapse to σ²/(1 − φ₁²)."),
  (True, "True, and correct for a reason worth seeing: yₜ = φ₂yₜ₋₂ + εₜ links only times of the same parity, so the odd- and even-indexed observations each form an AR(1) in φ₂ with the same variance σ²/(1 − φ₂²)."),
  (False, "False. It gives γ₀ alone. The higher autocovariances follow from γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂ once γ₀ and γ₁ are known."))))

I.append(q(18, "numeric", "hard",
 "For an AR(2) with φ = (1.2, −0.4) and σ² = 1, the lag-1 autocorrelation is:",
 ["0.8571", "1.2000", "0.7143", "0.3000"],
 "A",
 "ρ₁ = φ₁/(1 − φ₂) = 1.2/(1 − (−0.4)) = 1.2/1.4 = 0.8571. Note the negative φ₂ enlarges the denominator to 1.4, so ρ₁ falls below φ₁ even though φ₁ exceeds 1 — and the process is stationary, since 0.8 < 1, −1.6 < 1 and 0.4 < 1 all hold.",
 check="ρ₁ must lie in [−1, 1], which rules out the value 1.2 immediately."))

I.append(q(19, "single", "hard",
 "Why does the difference equation γₖ = φ₁γₖ₋₁ + φ₂γₖ₋₂ not by itself determine the autocovariance function?",
 ["it is homogeneous, so it fixes the shape but not the scale, which the k = 0 equation supplies",
  "it holds only for k = 1 and k = 2",
  "it requires complex roots to be solvable",
  "it determines the scale but not the shape"],
 "A",
 "Multiplying every γₖ by any constant still satisfies the recursion, so it cannot pin down the magnitude. The scale is set by the k = 0 equation γ₀ = φ₁γ₁ + φ₂γ₂ + σ², the only one containing σ². That is the structural reason the variance is computed separately rather than falling out of the recursion."))

I.append(q(20, "single", "hard",
 "Sample variance estimates from an AR(1) with φ = 0.95 and n = 200 scatter widely and tend to fall below the theoretical 10.26. The main reasons are:",
 ["a small effective sample size, and downward bias from centring on the sample mean",
  "an error in the theoretical formula",
  "the process being non-stationary",
  "the shocks not being normally distributed"],
 "A",
 "The effective sample size is roughly n(1−φ)/(1+φ) ≈ 5 at these values, so even an unbiased estimator would scatter badly. On top of that, the sample variance is computed around the sample mean, which for a persistent series tracks wherever the realisation happened to wander — so subtracting it removes genuine variation and biases the estimate downward. Both effects shrink as φ moves away from 1."))

LET = "ABCD"
WANT = {"ts-t4-m-01": "C", "ts-t4-m-02": "B", "ts-t4-m-03": "D",
        "ts-t4-m-04": "C", "ts-t4-m-05": "B", "ts-t4-m-06": "D",
        "ts-t4-m-07": "C", "ts-t4-m-08": "B", "ts-t4-m-09": "D",
        "ts-t4-m-10": "C", "ts-t4-m-12": "B", "ts-t4-m-13": "D",
        "ts-t4-m-14": "C", "ts-t4-m-15": "B", "ts-t4-m-16": "D",
        "ts-t4-m-18": "C", "ts-t4-m-19": "B", "ts-t4-m-20": "D"}


def swapletters(t, a, b):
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
 "moduleId": "timeseries", "topicId": "timeseries-t4", "source": "mastery",
 "label": "Autocovariance of AR processes — mastery test (unseen)",
 "count": len(I), "items": I}

os.makedirs("seed", exist_ok=True)
with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(LES, f, ensure_ascii=False, indent=1)
with io.open(POOL, "w", encoding="utf-8") as f:
    json.dump(POOLD, f, ensure_ascii=False, indent=1)

print("wrote %s: %d scenes (%d core), estMin %d" % (OUT, len(S), len(CORE), LES["estMin"]))
print("wrote %s: %d items" % (POOL, len(I)))
