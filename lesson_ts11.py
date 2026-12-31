#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Author lesson 7.11 — Forecasting stationary and invertible processes (timeseries-t11).

No PYQ anchor of its own, and the last lesson of the time-series module. It is where every
earlier topic is used: the admissible regions of 7.1, the identification of 7.2, the
autocovariances of 7.4, the psi weights of 7.10.

Scope set against the lessons already built:
 - 7.1 owns the invertibility condition. This lesson shows WHY forecasting needs it.
 - 7.10 owns the psi weights. The forecast error variance is sigma^2 sum_{j<k} psi_j^2.
 - 7.8 owns exponential smoothing as a method, and its flat forecast. Cross-referenced.
 - 7.6 owns the random walk, whose forecast variance grows without bound. Cross-referenced.
 - THIS lesson owns the forecasting theory: minimum-MSE forecast as conditional expectation,
   the forecast function for AR and MA processes, the error variance at each horizon, its
   limit at gamma_0, and prediction intervals.

Verified by simulation over 400,000 observations. AR(1) with phi=0.7, sigma^2=1, k-step forecast
phi^k y_t, error variance (1-phi^(2k))/(1-phi^2):
  k=1 : exact 1.00000  simulated 0.99897
  k=2 : exact 1.49000  simulated 1.48388
  k=3 : exact 1.73010  simulated 1.71927
  k=5 : exact 1.90540  simulated 1.88749
  k=10: exact 1.95922  simulated 1.93759
  k=30: exact 1.96078  simulated 1.93893   (gamma_0 = 1.96078)
MA(1) theta=0.6 minus convention: 1-step forecast -theta*e_t with MSE sigma^2 = 1
(simulated 0.99801); 2-step forecast 0 with MSE gamma_0 = 1 + theta^2 = 1.36
(simulated 1.35464).

Writes seed/lesson_ts11.json and seed/timeseries_t11_mastery.json.
"""
import json, io, os, re

OUT = "seed/lesson_ts11.json"
POOL = "seed/timeseries_t11_mastery.json"

S = []

S.append({
 "kind": "foundation", "id": "s0", "mins": 7,
 "title": "Before the lesson — four things it will assume",
 "objective": "Fix what is being minimised and what the forecast is built from.",
 "ask": {
  "q": "You know the model and the entire past of a series. What is the best possible forecast of the next value, and what does 'best' mean?",
  "nudge": "Best under which criterion? And does the answer change if you change the criterion?"},
 "body": [
  "This lesson works out the optimal forecast of a stationary process and the uncertainty attached to it. 'Optimal' means minimum mean squared error, which is the criterion the whole classical theory uses and which has an unusually clean answer.",
  "The answer is the conditional expectation: the best forecast of yₜ₊ₖ given everything known at time t is E(yₜ₊ₖ | yₜ, yₜ₋₁, …). Everything else in the lesson is working out what that is for particular models, and how large the error is.",
  "Two earlier results do most of the work. Topic 7.10's weight representation gives the forecast and its error variance in one formula, and topic 7.1's invertibility is what makes the shocks recoverable from the data so the forecast can actually be computed.",
  "Four checks before starting."],
 "items": [
  {"ask": "What does minimising mean squared error give as the optimal predictor?",
   "recall": "The conditional expectation E(Y | X).",
   "refresh": [
    "For any function g, E(Y − g(X))² is minimised at g(X) = E(Y | X). The proof is the usual decomposition: adding and subtracting the conditional mean leaves a cross term that vanishes.",
    "So the forecasting problem is a conditional-expectation problem, and the model is what tells you the conditional expectation.",
    "The criterion matters: minimising mean ABSOLUTE error gives the conditional median instead. For a Gaussian process the two coincide, which is why the distinction rarely surfaces, but it is a real one."]},
  {"ask": "Give the general linear process and its weights.",
   "recall": "yₜ = μ + Σ(j≥0) ψⱼεₜ₋ⱼ, with ψ₀ = 1 and Σψⱼ² < ∞.",
   "refresh": [
    "Topic 7.10's Wold result: this is the general shape of every stationary process, so a forecast derived in this form applies universally.",
    "For an AR(1), ψⱼ = φʲ. For an MA(1) under the minus convention, ψ = (1, −θ). For an ARMA(1,1), ψⱼ = φ^(j−1)(φ − θ) for j ≥ 1.",
    "The weights are the impulse response, so they say how much of a past shock is still present — which is exactly what a forecast needs to know."]},
  {"ask": "Why does forecasting require invertibility?",
   "recall": "Because the shocks εₜ are unobserved and must be reconstructed from the observed past, which the AR(∞) representation does.",
   "refresh": [
    "An invertible MA can be written εₜ = yₜ + θyₜ₋₁ + θ²yₜ₋₂ + ⋯, convergent when |θ| < 1. Without that, the shock cannot be computed from the data, and you must first switch to the invertible model with the same autocorrelations.",
    "Topic 7.1 established the condition and gave the second reason for it — identifiability, since θ and 1/θ have identical autocorrelations.",
    "So invertibility is not decoration. It is the condition under which the forecast formulas of this lesson are computable at all."]},
  {"ask": "What is the variance of the process, in terms of the weights?",
   "recall": "γ₀ = σ²Σψⱼ².",
   "refresh": [
    "Topic 7.10's result. It will turn out to be the LIMIT of the forecast error variance as the horizon grows, which is the central structural fact of this lesson.",
    "The reason is intuitive: a forecast far enough ahead carries no information, so its error is just the variability of the process about its mean.",
    "At φ = 0.7 and σ² = 1 that limit is 1/0.51 = 1.9608, and the simulated error variance at a thirty-step horizon was 1.939 — close, as it should be."]}]})

S.append({
 "kind": "intuition", "id": "s1", "mins": 7,
 "title": "Forecasts decay to the mean, and uncertainty rises to the variance",
 "objective": "See the shape of the whole answer before the formulas.",
 "body": [
  "Two things happen as the forecast horizon lengthens, and both are inevitable for a stationary process.",
  "The forecast itself decays towards the unconditional mean. For an AR(1) with φ = 0.7, the k-step forecast is 0.7ᵏyₜ: at one step it is 70% of the current deviation, at five steps 17%, at ten steps 2.8%. Beyond about fifteen steps the forecast is indistinguishable from the mean, because the model says the process reverts and nothing about the current value survives that long.",
  "The error variance rises towards the unconditional variance. At one step it is σ² = 1 — the shock that is about to arrive and cannot be anticipated. At two steps 1.49, at five 1.905, at ten 1.959, converging to γ₀ = 1.9608. Simulated values were 0.999, 1.484, 1.887 and 1.938, tracking the exact figures throughout.",
  "Put together, these say something worth internalising about forecasting a stationary series: beyond a certain horizon there is nothing to forecast. The best available answer is the mean, with the full variance of the process as the uncertainty, which is the same answer anyone would give knowing only the model and no data at all. The data buy you a finite number of useful periods.",
  "How many depends on the persistence. At φ = 0.5 the forecast is down to 3% of the deviation by five steps; at φ = 0.95 it is still 77%, and useful forecasts extend much further. Near a unit root the horizon is effectively unlimited — but so is the error variance, which is topic 7.6's random-walk case."],
 "scenario": {
  "teaser": "A forecasting system is judged on twelve-month-ahead accuracy and performs no better than a constant.",
  "title": "When the model is right and the forecast is worthless",
  "body": [
   "A team builds a careful ARMA model of a monthly series. Identification is clean, the residuals pass every check, and one-step forecasts are clearly better than naive alternatives. The system is then evaluated on twelve-month-ahead forecasts and found to perform no better than simply predicting the series mean. The team concludes the model has failed.",
   "The model has not failed; it has told the truth. If the fitted process is an AR(1) with φ̂ = 0.6, the twelve-step forecast multiplier is 0.6¹² = 0.0022, so the forecast IS essentially the mean. Any model of a stationary series with moderate persistence says the same thing: twelve months out, the current value carries almost no information.",
   "The error was in the evaluation design, not the model. Comparing a twelve-step forecast with the mean at a horizon where theory says they coincide tests nothing, and finding them equal confirms the model rather than refuting it. The honest statement is that the series is not twelve-month predictable, which is itself a useful finding.",
   "There is a subtler version worth guarding against. A forecast that beats the mean at long horizons is a warning sign, not a triumph: for a genuinely stationary process it should not be possible, so beating the mean suggests either a trend that was mishandled or an evaluation that leaked future information. The expected result is the diagnostic.",
   "What a stationary model does deliver at long horizons is a calibrated INTERVAL. The point forecast is uninformative but the uncertainty is quantified: a ±1.96√γ₀ interval around the mean is correct and may be exactly what a planning decision needs. 'We cannot predict the level but we can bound it' is a real output.",
   "The design lesson is to choose the evaluation horizon from the model's own implications. The quantity to inspect is the weight sequence: the horizon at which Σ(j<k)ψⱼ² reaches most of Σψⱼ² is the horizon beyond which forecasting adds nothing, and it can be computed before any evaluation is run."],
  "q": "Why should a stationary model's long-horizon forecast NOT beat the unconditional mean?",
  "answer": "Because for a stationary process the optimal k-step forecast converges to the mean as k grows, so at long horizons the model's own best answer IS the mean and there is nothing left to beat it with. For an AR(1) the forecast is φᵏ times the current deviation, which is 0.0022 at φ = 0.6 and k = 12 — numerically the mean. If a long-horizon forecast does beat the mean systematically, the likely explanations are that the series is not in fact stationary and carries a trend or unit root that was removed incorrectly, or that the evaluation has leaked information from the future, for instance by estimating parameters on the full sample including the forecast period. So the expected outcome is a diagnostic: equality with the mean confirms the model, and outperformance calls for an audit of the setup rather than celebration."},
 "ask": {
  "q": "At φ = 0.95 the ten-step forecast is still 60% of the current deviation. What does that say about how far ahead this series is predictable?",
  "nudge": "Compare with φ = 0.5, where it is 0.1%."}})

S.append({
 "kind": "explore", "id": "s2", "mins": 7,
 "title": "The ACF is the forecast function",
 "objective": "See that the forecast decay and the autocorrelation decay are one sequence.",
 "viz": {"type": "ar-acf", "p1": 0.7, "p2": 0.0,
         "caption": "An AR(1) with φ = 0.7. For this process the k-step forecast multiplier IS ρₖ, so the ACF read off this chart is literally the forecast function."},
 "body": [
  "At φ = 0.7 the ACF is 0.700, 0.490, 0.343, 0.240. The k-step forecast of an AR(1) is φᵏyₜ, and φᵏ is exactly ρₖ — so the ACF plotted here is the sequence of forecast multipliers. The chart is a picture of how fast forecasting power decays.",
  "That identity is special to the AR(1), but the principle is general: forecastability and autocorrelation are the same information. A process with high autocorrelation at lag k is one whose value k steps ahead is partly predictable, and a process whose ACF has died by lag k is unpredictable at that horizon.",
  "Set φ to 0.95. The ACF is now 0.95, 0.90, 0.86, 0.81 — barely decaying over the plotted range, so forecasts remain informative far out. Set it to 0.3 and the ACF is 0.30, 0.09, 0.027 — forecasting power is gone by lag three.",
  "Now set φ₁ = 0, φ₂ = 0 for white noise. Every autocorrelation is zero, and correspondingly the best forecast at every horizon is the mean, with error variance σ² at all horizons. Nothing is predictable, and the formulas say so.",
  "Finally set φ₁ = 0.3, φ₂ = −0.7, giving complex roots. The ACF oscillates and crosses zero, which means the forecast function oscillates too — the model predicts a value above the mean at some horizons and below it at others, with the oscillation damping out. For an AR(2) the forecast follows the same recursion the autocorrelations do."],
 "ask": {
  "q": "White noise has every autocorrelation zero. What is its optimal k-step forecast, and its error variance?",
  "nudge": "If nothing is correlated with anything, what can the data tell you?"}})

S.append({
 "kind": "theory", "id": "s3", "mins": 9,
 "title": "The forecast, the error variance, and the intervals",
 "objective": "Get the general result and the standard cases.",
 "blocks": [
  {"t": "def", "h": "The optimal forecast",
   "body": "The minimum mean-squared-error forecast of yₜ₊ₖ given the information available at time t is the conditional expectation\n    ŷₜ(k) = E(yₜ₊ₖ | yₜ, yₜ₋₁, …).\nFor a Gaussian process this is also the conditional median, so it minimises mean absolute error as well. For a general linear process it is the best LINEAR predictor, which is what the Wold representation delivers. The best linear predictor equals the conditional expectation, which is the best of all predictors, when the process is Gaussian. For a non-Gaussian process a nonlinear predictor may do better."},
  {"t": "formula", "h": "The forecast from the weights",
   "body": "Write yₜ₊ₖ = μ + Σ(j≥0)ψⱼεₜ₊ₖ₋ⱼ and split the sum at j = k:\n    yₜ₊ₖ = μ + [Σ(j≥k) ψⱼεₜ₊ₖ₋ⱼ] + [Σ(j<k) ψⱼεₜ₊ₖ₋ⱼ].\nThe first bracket involves shocks dated t and earlier — known at time t. The second involves shocks dated t+1 to t+k — not yet arrived, each with expectation zero. So\n    ŷₜ(k) = μ + Σ(j≥k) ψⱼ εₜ₊ₖ₋ⱼ,   and the error is  Σ(j<k) ψⱼ εₜ₊ₖ₋ⱼ."},
  {"t": "formula", "h": "The forecast error variance",
   "body": "    Var(eₜ(k)) = σ² Σ(j=0..k−1) ψⱼ².\nIt is increasing in k, since each extra horizon adds a non-negative term, and its limit is σ²Σψⱼ² = γ₀, the variance of the process. At k = 1 it is σ²ψ₀² = σ², the one-step error, which no model can reduce."},
  {"t": "formula", "h": "The AR(1) case",
   "body": "ψⱼ = φʲ, so\n    ŷₜ(k) = μ + φᵏ(yₜ − μ),   Var(eₜ(k)) = σ²(1 − φ^(2k))/(1 − φ²).\nAt φ = 0.7, σ² = 1: the error variance is 1.0000, 1.4900, 1.7301, 1.9054, 1.9592 and 1.9608 at k = 1, 2, 3, 5, 10 and 30, against simulated 0.9990, 1.4839, 1.7193, 1.8875, 1.9376 and 1.9389. The limit γ₀ = 1.9608 is reached for practical purposes by about k = 10."},
  {"t": "formula", "h": "The MA(q) case",
   "body": "For an MA(1), yₜ = εₜ − θεₜ₋₁:\n    ŷₜ(1) = −θεₜ,  with error variance σ²\n    ŷₜ(k) = 0 for k ≥ 2,  with error variance σ²(1 + θ²) = γ₀.\nSo an MA(q) is forecastable for exactly q steps and no further — beyond that the forecast is the mean. At θ = 0.6: one-step variance 1 (simulated 0.998), two-step 1.36 (simulated 1.355). Note the one-step forecast needs εₜ, which only invertibility makes computable."},
  {"t": "formula", "h": "Prediction intervals",
   "body": "Under normality, a (1 − α) interval for yₜ₊ₖ is\n    ŷₜ(k) ± z(α/2) √(σ²Σ(j<k)ψⱼ²).\nThese intervals WIDEN with k, towards ŷ = μ ± z√γ₀. They understate the true uncertainty in practice, because they treat the parameters and σ² as known when both are estimated — a correction that matters most in small samples. The symbol z(α/2) is the standard-normal cutoff that leaves probability α/2 in the upper tail (and α/2 in the lower tail). Multiplying it by the forecast error's standard deviation gives the distance from the forecast to each endpoint."}],
 "table": {
  "caption": "AR(1) with φ = 0.7, σ² = 1. Forecast multiplier and error variance by horizon, exact against simulation over 400,000 observations.",
  "head": ["k", "multiplier φᵏ", "error variance (exact)", "simulated", "95% half-width"],
  "rows": [
   ["1", "0.700", "1.0000", "0.9990", "1.960"],
   ["2", "0.490", "1.4900", "1.4839", "2.393"],
   ["3", "0.343", "1.7301", "1.7193", "2.578"],
   ["5", "0.168", "1.9054", "1.8875", "2.705"],
   ["10", "0.028", "1.9592", "1.9376", "2.743"],
   ["30", "0.000", "1.9608", "1.9389", "2.744"]]},
 "flow": {
  "title": "Forming a forecast",
  "alt": "Flow chart for producing a forecast from a fitted ARMA model",
  "nodes": [
   {"id": "a", "r": 0, "c": 1, "label": "A fitted stationary, invertible model", "kind": "start"},
   {"id": "b", "r": 1, "c": 1, "label": "Recover the shocks from the observed past (needs invertibility)", "kind": "step"},
   {"id": "c", "r": 2, "c": 0, "label": "Forecast: the part of Σψⱼε already determined", "kind": "step"},
   {"id": "d", "r": 2, "c": 2, "label": "Error variance: σ²Σ(j<k)ψⱼ²", "kind": "step"},
   {"id": "e", "r": 3, "c": 1, "label": "Interval: forecast ± z × √(error variance)", "kind": "end"},
   {"id": "f", "r": 4, "c": 1, "label": "As k grows: forecast → μ, variance → γ₀", "kind": "note"}],
  "edges": [
   {"from": "a", "to": "b"}, {"from": "b", "to": "c"}, {"from": "b", "to": "d"},
   {"from": "c", "to": "e"}, {"from": "d", "to": "e"}, {"from": "e", "to": "f"}],
  "note": "Both halves come from the same weight sequence: the tail beyond k gives the forecast, the head below k gives its error."},
 "ask": {
  "q": "The forecast uses the weights from j ≥ k and the error variance those from j < k. Why does that split exhaust the sequence?",
  "nudge": "Which shocks are known at time t, and which are not?"}})

S.append({
 "kind": "worked", "id": "s4", "mins": 8,
 "title": "Worked — an AR(1) forecast with intervals",
 "objective": "Produce a full forecast and check it against simulation.",
 "ask": {
  "q": "At which horizon does the interval stop widening appreciably, and why there?",
  "nudge": "Compare the error variance at each k with γ₀."},
 "problem": "An AR(1) with μ = 0, φ = 0.7 and σ² = 1 has current value yₜ = 2. Give the forecasts and 95% intervals at k = 1, 2 and 10, and the limits as k grows.",
 "steps": [
  {"say": "The forecasts.",
   "math": "ŷₜ(k) = φᵏyₜ\nk=1:  0.7(2)    = 1.400\nk=2:  0.49(2)   = 0.980\nk=10: 0.0282(2) = 0.056",
   "why": "The current deviation of 2 decays geometrically. By ten steps the forecast is 0.056 — within 3% of the mean, so the data have stopped being informative at that horizon."},
  {"say": "The error variances.",
   "math": "Var = σ²(1 − φ^(2k))/(1 − φ²)\nk=1:  (1 − 0.49)/0.51    = 1.0000\nk=2:  (1 − 0.2401)/0.51  = 1.4900\nk=10: (1 − 0.0008)/0.51  = 1.9592",
   "why": "Simulated: 0.9990, 1.4839 and 1.9376 — agreement to two or three decimals. Note the one-step variance is exactly σ² = 1: the next shock cannot be anticipated, and no model improves on that."},
  {"say": "The intervals.",
   "math": "half-width = 1.96√Var\nk=1:  1.96(1.0000) = 1.960 ⟹ (−0.560, 3.360)\nk=2:  1.96(1.2207) = 2.393 ⟹ (−1.413, 3.373)\nk=10: 1.96(1.3997) = 2.743 ⟹ (−2.687, 2.799)",
   "why": "The intervals widen while the centre moves towards zero. By k = 10 the interval is almost symmetric about the mean and almost as wide as it will ever get."},
  {"say": "The limits.",
   "math": "ŷₜ(k) → μ = 0\nVar → γ₀ = σ²/(1 − φ²) = 1.9608\nhalf-width → 1.96√1.9608 = 2.744 ⟹ (−2.744, 2.744)",
   "why": "The limiting interval is the unconditional 95% interval for the process. Simulated error variance at k = 30 was 1.9389 against the exact 1.9608, confirming the limit."},
  {"say": "How much of the widening happens early.",
   "math": "k=1:  1.0000/1.9608 = 51% of the limit\nk=2:  76%\nk=3:  88%\nk=5:  97%\nk=10: 99.9%",
   "why": "Over half the eventual uncertainty is present at one step, and 97% by five. So most of the useful forecast horizon is short, and the interval's growth decelerates sharply — which answers the question above: the widening effectively stops around k = 5, because by then Σ(j<k)ψⱼ² has captured almost all of Σψⱼ²."}],
 "after": "Answering the question above: around k = 5, where the error variance reaches 97% of γ₀. The general way to find that horizon is to compute the partial sums of ψⱼ² and see where they approach their total — a calculation available from the fitted model before any forecast is made, and the right basis for choosing an evaluation horizon."})

S.append({
 "kind": "recall", "id": "s5", "mins": 2,
 "title": "Pause and recall",
 "objective": "Retrieve the main results.",
 "intro": "Answer each before revealing it.",
 "items": [
  {"q": "What is the minimum mean-squared-error forecast?",
   "a": "The conditional expectation E(yₜ₊ₖ | yₜ, yₜ₋₁, …)."},
  {"q": "Give the forecast error variance in terms of the weights.",
   "a": "σ²Σ(j=0..k−1)ψⱼ², increasing in k with limit γ₀."},
  {"q": "Give the AR(1) k-step forecast and its error variance.",
   "a": "φᵏ(yₜ − μ) added to μ, with variance σ²(1 − φ^(2k))/(1 − φ²)."},
  {"q": "How many steps ahead is an MA(q) forecastable?",
   "a": "Exactly q. Beyond that the forecast is the mean and the error variance is γ₀."},
  {"q": "Why is invertibility needed for forecasting?",
   "a": "Because the shocks are unobserved and must be recovered from the observed past, which needs the AR(∞) representation."}]})

S.append({
 "kind": "completion", "id": "s6", "mins": 8,
 "title": "Your turn — five forecasts",
 "objective": "Apply the formulas to the standard cases.",
 "problem": "Take μ = 0 and σ² = 1 unless stated otherwise.",
 "steps": [
  {"say": "An AR(1) with φ = 0.8 and yₜ = 5.",
   "blank": {"prompt": "Give the three-step forecast and its error variance.",
             "answer": "0.8³(5) = 2.56; variance (1 − 0.8⁶)/0.36 = 2.0496",
             "accept": ["2.56 and 2.0496", "2.56, 2.05", "2.56 / 2.0496"],
             "hint": "φᵏyₜ and σ²(1 − φ^(2k))/(1 − φ²)."},
   "why": "0.8³ = 0.512, so the forecast is 2.56. And 0.8⁶ = 0.262144, giving (1 − 0.262144)/0.36 = 0.737856/0.36 = 2.0496. The limit is γ₀ = 1/0.36 = 2.7778, so the three-step variance is 74% of it — and it must lie between σ² = 1 and that limit, which it does."},
  {"say": "The same AR(1), the limit.",
   "blank": {"prompt": "Give the limiting forecast and error variance.",
             "answer": "Forecast → 0; variance → γ₀ = 2.7778",
             "accept": ["0 and 2.7778", "0, 2.778", "zero and 2.78"],
             "hint": "What does φᵏ tend to, and what is σ²Σψⱼ²?"},
   "why": "The forecast decays to the mean and the variance rises to the process variance. At φ = 0.8 the forecast is 1.1% of the current deviation by k = 20, so the horizon of useful forecasting is around fifteen to twenty periods."},
  {"say": "An MA(1) with θ = 0.6 and the current shock εₜ = 1.5.",
   "blank": {"prompt": "Give the one-step and two-step forecasts.",
             "answer": "One-step −0.6(1.5) = −0.9; two-step 0",
             "accept": ["-0.9 and 0", "−0.9, 0", "-0.9 then 0"],
             "hint": "ŷₜ(1) = −θεₜ, and beyond lag q the forecast is the mean."},
   "why": "An MA(1) is forecastable one step and no further, because yₜ₊₂ = εₜ₊₂ − θεₜ₊₁ involves only future shocks. Note that εₜ had to be recoverable from the data, which is what invertibility provides."},
  {"say": "The same MA(1), the error variances.",
   "blank": {"prompt": "Give the one-step and two-step error variances.",
             "answer": "σ² = 1 and γ₀ = 1 + 0.36 = 1.36",
             "accept": ["1 and 1.36", "1, 1.36", "1.00 and 1.36"],
             "hint": "σ²Σ(j<k)ψⱼ² with ψ = (1, −0.6)."},
   "why": "At k = 1 only ψ₀² = 1 contributes; at k = 2 both, giving 1 + 0.36 = 1.36 = γ₀. Simulated: 0.998 and 1.355. The limit is reached immediately at k = 2, which is the MA cut-off showing up in the forecast variance."},
  {"say": "White noise.",
   "blank": {"prompt": "Give the k-step forecast and error variance for any k.",
             "answer": "Forecast μ; variance σ² at every horizon",
             "accept": ["mean and sigma^2", "mu, sigma squared", "the mean, σ²"],
             "hint": "ψ₀ = 1 and nothing else."},
   "why": "Nothing is predictable at any horizon, and the error variance is σ² = γ₀ from k = 1 onwards — the limit is attained at the first step. This is the degenerate case that bounds all the others: every stationary process eventually looks like this to a forecaster."}],
 "after": "The structure to carry: the forecast is the part of the weight representation already determined, the error variance is σ² times the squared weights not yet determined, and the two always sum to the whole sequence. An MA(q) is forecastable exactly q steps; an AR is forecastable indefinitely but with geometrically shrinking usefulness."})

S.append({
 "kind": "theory", "id": "s7", "mins": 7,
 "title": "Updating, recursion, and what the intervals leave out",
 "objective": "Cover the practical machinery and its limitations.",
 "blocks": [
  {"t": "formula", "h": "Computing an AR forecast recursively",
   "body": "Rather than deriving ψ weights, forecasts of an AR(p) are generated by iterating the model with future shocks set to zero and future values replaced by their forecasts:\n    ŷₜ(1) = φ₁yₜ + ⋯ + φₚyₜ₋ₚ₊₁\n    ŷₜ(k) = φ₁ŷₜ(k−1) + ⋯ + φₚŷₜ(k−p),  using actual values where available.\nFor an AR(2) this is the same recursion the autocorrelations satisfy, which is why the forecast function and the ACF have the same shape."},
  {"t": "formula", "h": "The forecast update",
   "body": "When yₜ₊₁ arrives, the forecast of yₜ₊ₖ is revised by\n    ŷₜ₊₁(k−1) = ŷₜ(k) + ψₖ₋₁ eₜ(1),\nwhere eₜ(1) = yₜ₊₁ − ŷₜ(1) is the one-step error just observed. So each new observation revises every forecast in proportion to the surprise, with the weight ψₖ₋₁. This is the error-correction structure that topic 7.8's exponential smoothing exhibits in its simplest form."},
  {"t": "step", "h": "What the intervals understate",
   "body": "The interval ŷ ± z√(σ²Σψⱼ²) treats the coefficients and σ² as known, when both are estimated. Accounting for that widens the interval, and the effect is largest in small samples. There is also model uncertainty — the choice of orders — which no conventional interval reflects at all, and which section 1 of topic 7.10 showed can matter more than parameter uncertainty for long-run quantities."},
  {"t": "step", "h": "Non-stationary comparison",
   "body": "For a random walk the k-step forecast is yₜ itself at every horizon and the error variance is kσ², growing without bound — topic 7.6's result. So the two limits of this lesson fail together: the forecast does not revert to a mean, because there is none, and the uncertainty does not settle, because γ₀ is infinite. A trend-stationary series behaves the other way, with forecasts following the trend and bounded error variance about it, and distinguishing the two cases changes the forecast fundamentally."},
  {"t": "def", "h": "Evaluating forecasts",
   "body": "Out-of-sample mean squared error is the standard measure, and it should be computed with parameters estimated only on data preceding each forecast — otherwise information leaks from the future and the evaluation flatters the model. The benchmark matters too: at long horizons the unconditional mean is the right comparison, and matching it is the expected result rather than a failure, as section 1's scenario sets out."}],
 "ask": {
  "q": "The update formula revises forecasts in proportion to ψₖ₋₁. What does that say about revising a very long-horizon forecast?",
  "nudge": "How large is ψₖ₋₁ for large k in a stationary process?"}})

S.append({
 "kind": "guided", "id": "s8", "mins": 8,
 "title": "On your own — four parts",
 "objective": "Work an AR(2), an MA(2) and the limits.",
 "problem": "σ² = 1 throughout. (a) An AR(2) with φ = (0.5, 0.3), yₜ = 2 and yₜ₋₁ = 1: give ŷₜ(1) and ŷₜ(2). (b) An MA(2) with θ = (0.4, 0.2): how many steps is it forecastable, and what is the three-step error variance? (c) For an AR(1) with φ = 0.9, at what horizon does the error variance reach 90% of γ₀? (d) Give the random-walk forecast and error variance at horizon k, and contrast with the stationary case.",
 "hints": [
  "For (a), iterate the model with future shocks set to zero.",
  "For (b), an MA(q) is forecastable q steps; the variance beyond that is γ₀.",
  "For (c), solve 1 − φ^(2k) = 0.9."],
 "answer": "(a) ŷₜ(1) = 1.3 and ŷₜ(2) = 1.25. (b) Two steps; three-step variance γ₀ = 1 + 0.16 + 0.04 = 1.20. (c) k = 11, since 0.81^k = 0.1 gives k = 10.9. (d) Forecast yₜ at every k, variance kσ² — unbounded, so neither limit of the stationary case holds.",
 "check": "In (a) note ŷₜ(2) uses ŷₜ(1) for the one-step-ahead value and the actual yₜ for the other: 0.5(1.3) + 0.3(2) = 0.65 + 0.6 = 1.25. In (c) the answer is sensitive to the arithmetic: ln(0.1)/ln(0.81) = (−2.3026)/(−0.2107) = 10.93, so k = 11 — and at φ = 0.5 the same calculation gives ln(0.1)/ln(0.25) = 1.66, so k = 2. The contrast is the point: persistence extends the useful horizon by roughly a factor of six here.",
 "scenario": {
  "teaser": "A forecast interval is reported as ±1.96σ̂ at every horizon.",
  "title": "The interval that forgot to widen",
  "body": [
   "A reporting system produces forecasts from a fitted AR(1) at horizons one through twelve, each with an interval of ±1.96σ̂ where σ̂ is the estimated residual standard deviation. The point forecasts are correct. The intervals are not.",
   "The error is that σ̂ is the ONE-STEP forecast error standard deviation, and the interval should widen with the horizon. At φ = 0.7 the correct error variances are 1.00, 1.49, 1.73 and so on, rising to γ₀ = 1.96, so the twelve-step interval should be about 40% wider than the one-step one — a factor of √1.96 = 1.40. Reporting the one-step width at every horizon understates the long-horizon uncertainty by that amount.",
   "The understatement is worse for a more persistent process. At φ = 0.9 the limit is γ₀ = 1/0.19 = 5.26σ², so the correct long-horizon interval is √5.26 = 2.29 times the one-step width. At φ = 0.95 the factor is 3.2. The more persistent the series, the larger the error in holding the interval fixed.",
   "The diagnostic is that the intervals should be visibly fanning out. A forecast chart whose band has constant width is almost certainly wrong for anything but white noise, and the shape of the correct fan is informative: it widens quickly at first and then flattens, since most of the eventual uncertainty appears in the first few steps. At φ = 0.7, 51% of the limiting variance is present at one step and 97% by five.",
   "There is a second, opposite error worth knowing. Even the correct fan is too narrow, because it treats φ̂ and σ̂ as the true values. Accounting for parameter uncertainty widens it further, and that correction is proportionally largest at short horizons and in small samples — so a system can get the fan's shape right and still be overconfident.",
   "The practical check is cheap. Compute the partial sums of ψⱼ², confirm they rise towards Σψⱼ², and verify that the reported intervals follow their square roots. If the band is flat, the horizon dependence has been dropped somewhere."],
  "q": "By roughly what factor should an AR(1) forecast interval widen from the one-step to the long-run horizon?",
  "answer": "By √(γ₀/σ²) = 1/√(1 − φ²), since the one-step error variance is σ² and the limiting error variance is γ₀ = σ²/(1 − φ²). That is 1.15 at φ = 0.5, 1.40 at φ = 0.7, 1.67 at φ = 0.8, 2.29 at φ = 0.9 and 3.20 at φ = 0.95 — so the more persistent the process, the more the band must fan out, and the worse the error of holding it fixed. Most of that widening happens early: at φ = 0.7 the one-step variance is already 51% of the limit and the five-step variance is 97%, so the fan widens sharply and then flattens. A forecast band of constant width is wrong for any process other than white noise, where the limit is attained at the first step."},
 "solution": [
  {"say": "(a) The AR(2) forecasts.",
   "math": "ŷₜ(1) = 0.5(2) + 0.3(1) = 1.0 + 0.3 = 1.3\nŷₜ(2) = 0.5 ŷₜ(1) + 0.3 yₜ = 0.5(1.3) + 0.3(2)\n      = 0.65 + 0.6 = 1.25",
   "why": "Future shocks are set to zero and unavailable future values replaced by their forecasts, while actual values are used where they exist. At the second step yₜ is still an actual observation, which is why it enters directly."},
  {"say": "(b) The MA(2).",
   "math": "forecastable for q = 2 steps\nψ = (1, −0.4, −0.2)\n3-step variance = σ²(ψ₀² + ψ₁² + ψ₂²) = 1 + 0.16 + 0.04 = 1.20 = γ₀",
   "why": "Beyond lag 2 every shock in yₜ₊ₖ is in the future, so the forecast is the mean and the variance is the full γ₀. The limit is attained exactly at k = 3, not approached — which is the MA cut-off appearing in the forecast variance."},
  {"say": "(c) The 90% horizon at φ = 0.9.",
   "math": "1 − φ^(2k) = 0.9\nφ^(2k) = 0.1\n(0.81)ᵏ = 0.1\nk = ln(0.1)/ln(0.81) = (−2.3026)/(−0.2107) = 10.93\n⟹ k = 11",
   "why": "Compare φ = 0.5, where (0.25)ᵏ = 0.1 gives k = 1.66, so k = 2. Persistence extends the horizon over which uncertainty is still growing by roughly a factor of six between these two cases."},
  {"say": "(d) The random walk.",
   "math": "ŷₜ(k) = yₜ for every k\nVar(eₜ(k)) = kσ², unbounded\nvs stationary: forecast → μ, variance → γ₀",
   "why": "Both stationary limits fail. There is no mean to revert to, so the forecast stays at the current value, and γ₀ is infinite, so the uncertainty grows without limit — topic 7.6's result. A trend-stationary series does the opposite: forecasts track the trend and the error variance is bounded, so mistaking one case for the other changes the forecast fundamentally."}]})

S.append({
 "kind": "trapcheck", "id": "s9", "mins": 6,
 "title": "Six statements — verdict on each before you look",
 "objective": "Rule on the claims this topic turns on.",
 "intro": "Decide true or false on all six before revealing any.",
 "items": [
  {"claim": "The minimum mean-squared-error forecast is the conditional expectation.",
   "tf": True,
   "why": "True. E(Y − g(X))² is minimised at g(X) = E(Y | X) for any function g. Note that minimising mean ABSOLUTE error gives the conditional median instead; the two coincide for a Gaussian process, which is why the distinction rarely surfaces."},
  {"claim": "The forecast error variance of a stationary process grows without bound as the horizon increases.",
   "tf": False,
   "why": "False — it increases towards γ₀, the variance of the process, and no further. At φ = 0.7 with σ² = 1 it goes 1.00, 1.49, 1.73, 1.91, 1.96 and settles at 1.9608. Unbounded growth is the NON-stationary case: a random walk has variance kσ²."},
  {"claim": "An MA(2) process can be usefully forecast four steps ahead.",
   "tf": False,
   "why": "False. An MA(q) is forecastable for exactly q steps, because yₜ₊ₖ for k > q involves only shocks dated after t. Beyond lag 2 the forecast is the mean and the error variance is exactly γ₀ — attained, not approached."},
  {"claim": "The one-step forecast error variance equals σ², whatever the model.",
   "tf": True,
   "why": "True for any general linear process with the normalisation ψ₀ = 1: the error variance at k = 1 is σ²ψ₀² = σ². The next shock cannot be anticipated by any model, which is the irreducible floor on forecast accuracy."},
  {"claim": "A forecast interval should have the same width at every horizon.",
   "tf": False,
   "why": "False except for white noise. The interval is ŷ ± z√(σ²Σ(j<k)ψⱼ²), which widens with k towards ±z√γ₀. For an AR(1) the widening factor from one step to the limit is 1/√(1 − φ²) — 1.40 at φ = 0.7 and 2.29 at φ = 0.9. A flat band is a reporting error."},
  {"claim": "Forecasting an MA process requires invertibility.",
   "tf": True,
   "why": "True. The forecast involves εₜ, which is unobserved, so it must be reconstructed from the data via εₜ = yₜ + θyₜ₋₁ + θ²yₜ₋₂ + ⋯ — convergent only when |θ| < 1. Without invertibility this sum does not converge, and you must first switch to the invertible model with the same autocorrelations, which is the practical reason topic 7.1 imposes the condition."}]})

S.append({
 "kind": "guided", "id": "s10", "mins": 8,
 "title": "On your own — six quick values",
 "objective": "Compute at exam speed.",
 "problem": "μ = 0 and σ² = 1 throughout. (a) AR(1), φ = 0.6, yₜ = 10: ŷₜ(2). (b) Same: two-step error variance. (c) MA(1), θ = 0.5, εₜ = 2: ŷₜ(1) and ŷₜ(3). (d) AR(1), φ = 0.9: the ratio of the limiting interval width to the one-step width. (e) White noise: three-step error variance. (f) Random walk, yₜ = 7: ŷₜ(4) and its error variance.",
 "hints": [
  "For (b), (1 − φ⁴)/(1 − φ²).",
  "For (d), 1/√(1 − φ²).",
  "For (f), the forecast is the current value."],
 "answer": "(a) 0.36(10) = 3.6. (b) (1 − 0.1296)/0.64 = 1.36. (c) ŷₜ(1) = −1.0 and ŷₜ(3) = 0. (d) 1/√0.19 = 2.294. (e) σ² = 1 at every horizon. (f) ŷₜ(4) = 7, variance 4σ² = 4.",
 "check": "Part (e) is the degenerate landmark: for white noise the error variance is σ² at every horizon, so the limit γ₀ = σ² is attained at the first step and the forecast band is genuinely flat — the one case where a constant-width interval is right. Part (f) is the contrast: the random walk's forecast never reverts and its variance never settles, so neither of this lesson's two limits applies.",
 "solution": [
  {"say": "(a), (b) and (d): the AR(1) cases.",
   "math": "φ=0.6: ŷₜ(2) = 0.36(10) = 3.6\n  Var = (1 − 0.6⁴)/(1 − 0.36) = (1 − 0.1296)/0.64 = 1.3600\nφ=0.9: width ratio = 1/√(1 − 0.81) = 1/√0.19 = 2.2942",
   "why": "In (b) the limit is γ₀ = 1/0.64 = 1.5625, so the two-step variance is already 87% of it. In (d) the long-horizon interval is 2.29 times the one-step width, which is why a flat band is badly wrong for a persistent series."},
  {"say": "(c) and (e): the MA and white-noise cases.",
   "math": "MA(1) θ=0.5, εₜ=2: ŷₜ(1) = −0.5(2) = −1.0\n  ŷₜ(3) = 0, since only future shocks remain\nwhite noise: Var = σ² = 1 at every k",
   "why": "An MA(1) is forecastable one step; white noise none at all. Both reach their limiting error variance immediately rather than approaching it."},
  {"say": "(f) The random walk.",
   "math": "ŷₜ(4) = yₜ = 7\nVar = 4σ² = 4",
   "why": "The forecast is the current value at every horizon and the variance grows linearly — unbounded. Topic 7.6's result, and the opposite of everything in this lesson, which is why the stationarity check precedes any forecasting."}]})

S.append({
 "kind": "theory", "id": "s11", "mins": 6,
 "title": "The module, assembled",
 "objective": "See how the eleven topics fit together.",
 "blocks": [
  {"t": "step", "h": "The sequence of a complete analysis",
   "body": "Check stationarity and difference if needed (topics 7.1, 7.5, 7.6). Identify the orders from the ACF and PACF (7.2). Estimate the coefficients (7.3). Compute the implied autocovariances and check them against the sample (7.4). Verify that the single realisation can bear all this (7.9). Then forecast (this topic), with the weight representation (7.10) supplying both the forecast and its uncertainty."},
  {"t": "step", "h": "The two descriptions",
   "body": "Everything above is the time domain. Topic 7.7's spectral density is the same information Fourier-transformed, and topic 7.8's classical decomposition is a third, more descriptive view. None contains anything the others lack; they differ in what they make easy to see."},
  {"t": "step", "h": "Where the weights unify it",
   "body": "The ψ sequence of topic 7.10 appears at every stage: the autocovariances are its self-overlaps, the spectrum is the squared modulus of its transform, the long-run variance of the sample mean is σ²(Σψⱼ)², and the forecast and its error variance split the sequence at the horizon. One object, seen from several directions."},
  {"t": "step", "h": "What the module does not cover",
   "body": "Multivariate time series, vector autoregressions and cointegration; state-space models and the Kalman filter; conditional-variance models such as GARCH, which topic 7.10 noted sit outside the Wold framework; and non-linear models. The NET syllabus stops at the univariate linear theory, and knowing where the boundary lies is worth something in itself."},
  {"t": "def", "h": "The one thing to carry",
   "body": "A stationary series is the accumulated echo of past shocks, and the weight sequence says how loudly each still sounds. Identification reads the shape of that sequence, estimation pins down its parameters, the spectrum is its transform, and forecasting splits it at the horizon between what is known and what is not."}],
 "ask": {
  "q": "Which single object would you keep if you could carry only one piece of machinery from this module?",
  "nudge": "What did the previous blocks keep returning to?"}})

S.append({
 "kind": "recall", "id": "s12", "mins": 2,
 "title": "Second recall — the parts most likely to fade",
 "objective": "Retrieve the numbers and the limits.",
 "intro": "Answer, then reveal.",
 "items": [
  {"q": "Give the AR(1) forecast error variance at horizon k.",
   "a": "σ²(1 − φ^(2k))/(1 − φ²), rising to γ₀ = σ²/(1 − φ²)."},
  {"q": "At φ = 0.7 and σ² = 1, what fraction of the limiting variance is present at one step?",
   "a": "1.0000/1.9608 = 51%; 97% by five steps."},
  {"q": "Give the MA(1) one-step and two-step forecasts and error variances.",
   "a": "−θεₜ with variance σ²; then 0 with variance γ₀ = σ²(1 + θ²)."},
  {"q": "Give the forecast update formula.",
   "a": "ŷₜ₊₁(k−1) = ŷₜ(k) + ψₖ₋₁eₜ(1), revising in proportion to the one-step surprise."},
  {"q": "By what factor does an AR(1) interval widen from one step to the limit?",
   "a": "1/√(1 − φ²) — 1.40 at φ = 0.7, 2.29 at φ = 0.9, 3.20 at φ = 0.95."},
  {"q": "Give the random-walk forecast and error variance at horizon k.",
   "a": "ŷₜ(k) = yₜ with variance kσ² — neither limit of the stationary case holds."}]})

S.append({
 "kind": "summary", "id": "s13", "mins": 3,
 "title": "What you should now be able to do unaided",
 "objective": "Close the loop before the mastery test, and the module.",
 "body": [
  "State that the minimum-MSE forecast is the conditional expectation, and when the median differs.",
  "Derive the forecast and its error variance by splitting the weight representation at the horizon.",
  "Give the AR(1) forecast φᵏ(yₜ − μ) and variance σ²(1 − φ^(2k))/(1 − φ²).",
  "Give the MA(q) forecast and say why it is forecastable for exactly q steps.",
  "Say that the one-step error variance is σ² for any model with ψ₀ = 1.",
  "Construct a prediction interval that widens correctly, and say what it still understates.",
  "Explain why forecasting needs invertibility.",
  "Contrast with the random walk, where neither the forecast nor the variance settles."]})

S.append({
 "kind": "theory", "id": "s14", "mins": 8, "ext": True,
 "title": "Why the conditional expectation is optimal, and the AR(2) forecast function",
 "objective": "Prove the main claim and work the AR(2) shape.",
 "blocks": [
  {"t": "step", "h": "The optimality argument",
   "body": "Let g(X) be any predictor of Y and write m(X) = E(Y | X). Then\n    E(Y − g)² = E(Y − m + m − g)² = E(Y − m)² + 2E[(Y − m)(m − g)] + E(m − g)².\nThe cross term vanishes: conditioning on X and using E(Y − m | X) = 0 makes it zero. So E(Y − g)² = E(Y − m)² + E(m − g)² ≥ E(Y − m)², with equality only when g = m almost surely."},
  {"t": "step", "h": "Why that applies here",
   "body": "Taking X to be the observed past and Y to be yₜ₊ₖ gives the result directly. Note that it holds for ANY predictor, linear or not — the conditional expectation is optimal among all functions of the past. For a Gaussian process the conditional expectation is linear, so the best predictor and the best linear predictor coincide, which is what makes the weight-based formula exact rather than merely best-in-class."},
  {"t": "formula", "h": "The AR(2) forecast function",
   "body": "Iterating yₜ = φ₁yₜ₋₁ + φ₂yₜ₋₂ + εₜ with future shocks at zero gives\n    ŷₜ(k) = φ₁ŷₜ(k−1) + φ₂ŷₜ(k−2)   for k ≥ 3,\nthe same difference equation the autocorrelations satisfy, with characteristic equation z² − φ₁z − φ₂ = 0. So the forecast function has the same three regimes as the ACF: two decaying exponentials, a repeated root, or a damped sine when the roots are complex.\nTo see why, try a forecast deviation proportional to zᵏ and substitute it into the recursion. After cancelling the common factor, z² − φ₁z − φ₂ = 0 remains. Distinct real roots decay separately, a repeated root adds a factor k, and complex roots give a damped oscillation."},
  {"t": "step", "h": "What that means for a forecast chart",
   "body": "With complex roots the forecast OSCILLATES about the mean as the horizon grows — above it at some horizons, below at others, with the oscillation damping out. That can look like a mistake on a chart and is not: it is what the model implies. The damping factor is √|φ₂|, so the oscillation dies out over roughly a dozen steps at φ₂ = −0.4."},
  {"t": "step", "h": "The error variance in the AR(2) case",
   "body": "The weights are obtained from the recursion ψⱼ = φ₁ψⱼ₋₁ + φ₂ψⱼ₋₂ with ψ₀ = 1 and ψ₁ = φ₁, and the error variance is then σ²Σ(j<k)ψⱼ² as usual. At φ = (0.5, 0.3) the weights are 1, 0.5, 0.55, 0.425, 0.3775, giving error variances 1, 1.25, 1.5525, 1.7331 and 1.8756 at k = 1 to 5, rising towards γ₀ = 2.2436 — topic 7.4's value, which is the consistency check."}],
 "ask": {
  "q": "The AR(2) forecast function satisfies the same recursion as its ACF. Does that mean the two sequences are equal?",
  "nudge": "Compare their starting values."}})

S.append({
 "kind": "quiz", "id": "s15", "mins": 12,
 "title": "Mastery test",
 "objective": "Demonstrate it independently, on questions you have not seen.",
 "setId": "timeseries_t11_mastery"})

CORE = [s for s in S if not s.get("ext")]

LES = {
 "id": "timeseriest11",
 "topicId": "timeseries-t11",
 "moduleId": "timeseries",
 "title": "Forecasting Stationary and Invertible Processes",
 "breadcrumb": "Time series → Forecasting → The optimal forecast and its uncertainty",
 "engine": "B",
 "engineName": "Time series — split the weight sequence at the horizon",
 "version": "1.0",
 "status": "approved",
 "estMin": sum(s["mins"] for s in CORE),
 "objectives": [
  "State that the minimum-MSE forecast is the conditional expectation, and when the median differs.",
  "Derive the forecast and its error variance by splitting the weight representation at the horizon.",
  "Give the AR(1) forecast and error variance, and the MA(q) q-step cut-off.",
  "Say why the one-step error variance is σ² for any model with ψ₀ = 1.",
  "Construct a prediction interval that widens correctly and say what it understates.",
  "Explain why forecasting requires invertibility, and contrast with the random walk."],
 "prereq": [
  {"id": "p1", "name": "General linear process (topic 7.10)",
   "why": "The forecast and its error variance are the two halves of the weight sequence, split at the horizon."},
  {"id": "p2", "name": "Invertibility (topic 7.1)",
   "why": "The shocks are unobserved and must be recovered from the data, which only an invertible model permits."},
  {"id": "p3", "name": "Conditional expectation",
   "why": "The optimal forecast under squared error is exactly that, and the proof is a short decomposition."},
  {"id": "p4", "name": "Autocovariance of AR processes (topic 7.4)",
   "why": "γ₀ is the limit of the forecast error variance, so that topic's values are this one's asymptotes."}],
 "traps": [
  "The forecast error variance rises to γ₀ and stops — unbounded growth is the non-stationary case.",
  "An MA(q) is forecastable for EXACTLY q steps, no more.",
  "The one-step error variance is σ² for any model — no model beats that floor.",
  "A forecast interval must WIDEN with the horizon, except for white noise.",
  "A long-horizon forecast equalling the mean confirms the model rather than refuting it.",
  "Intervals understate uncertainty, since the parameters are estimated and not known.",
  "Forecasting needs invertibility — otherwise εₜ cannot be computed from the data.",
  "For an AR(2) with complex roots the forecast OSCILLATES about the mean; that is correct."],
 "revision": {
  "sheet": [
   "OPTIMAL FORECAST: ŷₜ(k) = E(yₜ₊ₖ | yₜ, yₜ₋₁, …), the conditional expectation.",
   "Minimising mean ABSOLUTE error would give the conditional median; the two agree for Gaussian processes.",
   "From the weights: split yₜ₊ₖ = μ + Σψⱼεₜ₊ₖ₋ⱼ at j = k.",
   "  j ≥ k: shocks dated t and earlier — KNOWN. These give the forecast.",
   "  j < k: shocks dated t+1 to t+k — UNKNOWN, mean zero. These give the error.",
   "FORECAST: ŷₜ(k) = μ + Σ(j≥k) ψⱼεₜ₊ₖ₋ⱼ.   ERROR VARIANCE: σ²Σ(j=0..k−1) ψⱼ².",
   "The error variance INCREASES in k with limit σ²Σψⱼ² = γ₀. It never exceeds the process variance.",
   "At k = 1 it is σ²ψ₀² = σ² for any model — the irreducible floor.",
   "AR(1): ŷₜ(k) = μ + φᵏ(yₜ − μ); Var = σ²(1 − φ^(2k))/(1 − φ²).",
   "  φ=0.7, σ²=1: Var = 1.0000, 1.4900, 1.7301, 1.9054, 1.9592, 1.9608 at k=1,2,3,5,10,30.",
   "  Simulated (400,000 obs): 0.9990, 1.4839, 1.7193, 1.8875, 1.9376, 1.9389. Limit γ₀ = 1.9608.",
   "  51% of the limiting variance is present at k=1, 76% at k=2, 88% at k=3, 97% at k=5.",
   "MA(1) minus convention: ŷₜ(1) = −θεₜ with Var σ²; ŷₜ(k) = 0 for k ≥ 2 with Var γ₀ = σ²(1+θ²).",
   "  θ=0.6: one-step Var 1 (sim 0.998), two-step 1.36 (sim 1.355). The limit is ATTAINED at k=2.",
   "MA(q) is forecastable for EXACTLY q steps. White noise for none: Var = σ² at every horizon.",
   "AR RECURSION: ŷₜ(k) = φ₁ŷₜ(k−1) + ⋯, future shocks zero, actual values where available.",
   "For an AR(2) that is the SAME recursion as the ACF, so complex roots make the forecast oscillate.",
   "UPDATE: ŷₜ₊₁(k−1) = ŷₜ(k) + ψₖ₋₁eₜ(1) — revise in proportion to the one-step surprise.",
   "PREDICTION INTERVAL: ŷₜ(k) ± z√(σ²Σ(j<k)ψⱼ²), widening towards μ ± z√γ₀.",
   "Width ratio, one step to the limit, for an AR(1): 1/√(1−φ²) = 1.15, 1.40, 1.67, 2.29, 3.20",
   "  at φ = 0.5, 0.7, 0.8, 0.9, 0.95. A FLAT band is wrong for anything but white noise.",
   "Intervals still UNDERSTATE: parameters and σ² are estimated, and model uncertainty is unreflected.",
   "RANDOM WALK (topic 7.6): ŷₜ(k) = yₜ at every k, Var = kσ² — unbounded. Neither limit holds.",
   "EVALUATION: estimate on data preceding each forecast; at long horizons the mean is the right benchmark,",
   "  and MATCHING it is the expected result. Beating it suggests a trend or leaked information."],
  "cards": [
   ["Optimal forecast", "The conditional expectation"],
   ["Forecast from the weights", "μ + Σ(j≥k) ψⱼεₜ₊ₖ₋ⱼ"],
   ["Forecast error variance", "σ²Σ(j<k) ψⱼ²"],
   ["Its limit", "γ₀, the process variance"],
   ["One-step error variance", "σ², for any model"],
   ["AR(1) forecast", "φᵏ(yₜ − μ) added to μ"],
   ["AR(1) error variance", "σ²(1 − φ^(2k))/(1 − φ²)"],
   ["MA(q) forecastable for", "Exactly q steps"],
   ["MA(1) one-step forecast", "−θεₜ, needing invertibility"],
   ["Interval width ratio", "1/√(1 − φ²)"],
   ["Update formula", "ŷₜ₊₁(k−1) = ŷₜ(k) + ψₖ₋₁eₜ(1)"],
   ["Random walk", "Forecast yₜ, variance kσ² — unbounded"]],
  "tricks": [
   "Split the weight sequence at the horizon: tail gives the forecast, head gives the error.",
   "The one-step error variance is always σ² — a free check on any error-variance formula.",
   "Any error variance must lie between σ² and γ₀; outside that range means an error.",
   "For an MA(q) the limit is attained exactly at k = q+1, not approached.",
   "1/√(1−φ²) is the factor by which a correct interval fans out.",
   "If a long-horizon forecast beats the mean, audit the setup rather than celebrating."],
  "shortcuts": [
   "(1 − φ^2k)/(1 − φ²) at φ=0.7: 1.000, 1.490, 1.730, 1.905, 1.959.",
   "1/√(1−φ²) is 1.15, 1.40, 1.67, 2.29, 3.20 at φ = 0.5, 0.7, 0.8, 0.9, 0.95.",
   "0.7ᵏ is 0.700, 0.490, 0.343, 0.168, 0.028 at k = 1, 2, 3, 5, 10."],
  "remember": [
   "Forecast → the mean; variance → γ₀.",
   "An MA(q) forecasts exactly q steps.",
   "The interval must widen."]},
 "howto": "Section 1 states the whole answer before any algebra: for a stationary process the forecast decays to the mean and the error variance rises to γ₀, so beyond a certain horizon there is nothing to forecast. Section 3 then derives both from one idea — split the weight representation at the horizon, since shocks dated t and earlier are known and later ones are not — and section 4 works a complete AR(1) forecast with intervals, checked against a 400,000-observation simulation at six horizons. The figure worth remembering from section 4 is that 51% of the eventual uncertainty is present at one step and 97% by five, so the useful forecast horizon is short and the interval's growth decelerates sharply. Section 1's scenario and section 8's are the two most examinable practical points: a long-horizon forecast matching the unconditional mean confirms the model rather than refuting it, and a forecast band of constant width is a reporting error. Section 7 adds the recursion and update formulas and is honest that even a correctly widening interval understates uncertainty, since the parameters are estimated. If short of time, sections 1, 3 and 4 are the lesson. This topic uses topic 7.10's weights, topic 7.1's invertibility and topic 7.4's γ₀ without re-deriving any of them, and section 11 assembles the whole module. The optional section proves that the conditional expectation minimises squared error and works the AR(2) forecast function, which oscillates when the roots are complex.",
 "refs": [
  {"title": "Time Series Analysis: Forecasting and Control", "where": "Chapter 5",
   "site": "Box, Jenkins and Reinsel", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The minimum-MSE forecast theory with the weight representation, the update formula and the error variances."},
  {"title": "Time Series Analysis", "where": "Chapter 4",
   "site": "Hamilton", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "Forecasting from the Wold representation, including the optimality proof and the infinite-past versus finite-sample distinction."},
  {"title": "Forecasting: Principles and Practice, 3rd edition", "where": "Chapters 5 and 9.8",
   "site": "Hyndman and Athanasopoulos", "url": "https://otexts.com/fpp3/",
   "type": "Free online textbook", "free": True, "checked": "2026-11-03",
   "why": "Prediction intervals, evaluation design and the practical cautions; freely available."},
  {"title": "Time Series Analysis", "where": "Weeks on forecasting",
   "site": "NPTEL / SWAYAM", "url": "https://archive.nptel.ac.in/courses/111104049",
   "type": "Video course", "free": True, "checked": "2026-11-03",
   "why": "Indian-syllabus treatment of ARMA forecasting in the form NET sets it."}],
 "mastery": {
  "minQ": 10, "pass": 80, "draw": 10,
  "fmtMin": {"numeric": 70, "multi": 70},
  "diffMix": {"easy": 3, "moderate": 5, "hard": 2},
  "noHints": True, "retestDays": 7,
  "note": "Proposed platform settings, not an NTA rule. Overall 80%, with 70% floors on numerical and multi-statement items, answered without hints. Each paper is drawn to the mix below — 3 easy, 5 moderate, 2 hard — which models a NET-style paper; NTA publishes no official difficulty split."},
 "provenance": "Authored November 2026, the eleventh and final lesson of the time-series module. No PYQ anchor of its own; it is where every earlier topic is used — the admissible regions of 7.1, the identification of 7.2, the autocovariances of 7.4, the weight representation of 7.10. Scope was set so that nothing is re-derived: 7.1 owns the invertibility condition and this lesson shows why forecasting needs it, 7.10 owns the ψ weights and this lesson splits them at the horizon, 7.8 owns exponential smoothing as a method, and 7.6 owns the random walk whose forecast variance grows without bound. Every figure was verified by simulation over 400,000 observations. For an AR(1) with φ = 0.7 and σ² = 1, the k-step forecast φᵏyₜ had error variance (1 − φ^(2k))/(1 − φ²) exactly 1.00000, 1.49000, 1.73010, 1.90540, 1.95922 and 1.96078 at k = 1, 2, 3, 5, 10 and 30, against simulated 0.99897, 1.48388, 1.71927, 1.88749, 1.93759 and 1.93893 — the limit being γ₀ = 1.96078, which topic 7.4 computed independently. For an MA(1) with θ = 0.6 under the minus convention, the one-step forecast −θεₜ had error variance exactly σ² = 1 against simulated 0.99801, and the two-step forecast of zero had error variance γ₀ = 1 + θ² = 1.36 against simulated 1.35464 — confirming that an MA(q) is forecastable for exactly q steps and that its limiting variance is attained rather than approached. Two practical points are given scenarios rather than footnotes, because both are examinable and both are commonly got wrong in applied work. The first is that a long-horizon forecast MATCHING the unconditional mean confirms a stationary model rather than refuting it, since the model's own optimal forecast converges to the mean — so an evaluation that compares them at a long horizon tests nothing, and a forecast that beats the mean is a warning of a mishandled trend or leaked information. The second is that a prediction interval must widen with the horizon, by a factor of up to 1/√(1 − φ²) — 1.40 at φ = 0.7 and 2.29 at φ = 0.9 — so a constant-width band is a reporting error for any process but white noise. The lesson also records the decomposition of that widening: 51% of the limiting variance at one step, 76% at two, 97% at five, which both explains why the band flattens and gives a principled basis for choosing an evaluation horizon from the partial sums of ψⱼ². Previous-year questions are stored separately and carry their exam cycle.",
 "scenes": S}

# ---------------------------------------------------------------- pool

def q(i, fmt, diff, stem, opts, ans, exp, **kw):
    d = {"id": "ts-t11-m-%02d" % i, "format": fmt, "topic": "timeseries-t11",
         "diff": diff, "stem": stem, "options": opts, "answer": ans, "explanation": exp}
    d.update(kw)
    return d

def verd(a, b, c, dd):
    return {"A": {"tf": a[0], "why": a[1]}, "B": {"tf": b[0], "why": b[1]},
            "C": {"tf": c[0], "why": c[1]}, "D": {"tf": dd[0], "why": dd[1]}}

I = []

# --- easy (6)
I.append(q(1, "single", "easy",
 "The forecast that minimises mean squared error is:",
 ["the conditional expectation given the observed past", "the conditional median",
  "the most recent observation", "the unconditional mean"],
 "A",
 "E(Y − g(X))² is minimised at g(X) = E(Y | X) for any function g. The conditional MEDIAN minimises mean ABSOLUTE error instead; the two coincide for a Gaussian process, which is why the distinction rarely surfaces in practice."))

I.append(q(2, "numeric", "easy",
 "For an AR(1) with mean 0, the k-step forecast is:",
 ["φᵏyₜ", "φyₜ", "kφyₜ", "yₜ"],
 "A",
 "Iterating the model with future shocks set to zero multiplies by φ at each step. Note φᵏ equals ρₖ for an AR(1), so the ACF is literally the forecast function.",
 check="At k = 1 this must give φyₜ, the one-step forecast, which it does; and as k grows it tends to 0, the mean."))

I.append(q(3, "numeric", "easy",
 "The forecast error variance at horizon k, in terms of the weights, is:",
 ["σ²Σ(j=0..k−1) ψⱼ²", "σ²Σ(j≥k) ψⱼ²", "σ²ψₖ²", "σ²/k"],
 "A",
 "The error consists of the shocks dated t+1 to t+k, which carry weights ψ₀ through ψₖ₋₁. Option B is the complementary sum, which belongs to the forecast rather than the error.",
 check="At k = 1 the sum is σ²ψ₀² = σ², the one-step error variance, which holds for any model with ψ₀ = 1."))

I.append(q(4, "single", "easy",
 "As the forecast horizon grows, the forecast error variance of a stationary process:",
 ["increases towards γ₀, the variance of the process", "grows without bound",
  "decreases towards σ²", "stays at σ²"],
 "A",
 "Each extra horizon adds a non-negative term σ²ψₖ₋₁², and the total converges to σ²Σψⱼ² = γ₀. Unbounded growth is the NON-stationary case: a random walk has error variance kσ²."))

I.append(q(5, "single", "easy",
 "An MA(q) process can be forecast beyond the mean for:",
 ["exactly q steps", "q + 1 steps", "indefinitely", "one step only"],
 "A",
 "For k > q, yₜ₊ₖ = εₜ₊ₖ − θ₁εₜ₊ₖ₋₁ − ⋯ involves only shocks dated after t, all with expectation zero, so the forecast is the mean. Beyond q steps the error variance is exactly γ₀ — attained, not approached."))

I.append(q(6, "single", "easy",
 "Forecasting an MA process requires invertibility because:",
 ["the unobserved shocks must be reconstructed from the observed past",
  "it guarantees a finite variance",
  "it makes the process Gaussian",
  "otherwise the forecast would be biased"],
 "A",
 "The forecast involves εₜ, which is never observed, so it must be computed as εₜ = yₜ + θyₜ₋₁ + θ²yₜ₋₂ + ⋯ — convergent only when |θ| < 1. Without invertibility the shocks cannot be recovered from the observed past, so the model must first be rewritten in its equivalent invertible form. A finite MA has finite variance whatever its coefficients."))

# --- moderate (10)
I.append(q(7, "numeric", "moderate",
 "For an AR(1) with φ = 0.7 and σ² = 1, the two-step forecast error variance is:",
 ["1.49", "1.00", "1.96", "0.49"],
 "A",
 "σ²(1 − φ⁴)/(1 − φ²) = (1 − 0.2401)/0.51 = 0.7599/0.51 = 1.4900, with simulated 1.48388 over 400,000 observations. Option B is the one-step value and option C the limit γ₀ = 1.9608.",
 check="It must lie strictly between σ² = 1 and γ₀ = 1.9608, which 1.49 does."))

I.append(q(8, "numeric", "moderate",
 "The one-step forecast error variance of any general linear process with ψ₀ = 1 is:",
 ["σ²", "γ₀", "σ²(1 + ψ₁²)", "0"],
 "A",
 "The error at one step is ψ₀εₜ₊₁ = εₜ₊₁, with variance σ². No model can do better, since the next shock is by construction unforecastable — this is the irreducible floor on forecast accuracy.",
 check="It is also the k = 1 case of σ²Σ(j<k)ψⱼ², where the sum contains the single term ψ₀² = 1."))

I.append(q(9, "numeric", "moderate",
 "An MA(1) with θ = 0.6, σ² = 1, and current shock εₜ = 2 has one-step and two-step forecasts of:",
 ["−1.2 and 0", "1.2 and 0", "−1.2 and −1.2", "0 and 0"],
 "A",
 "ŷₜ(1) = −θεₜ = −0.6(2) = −1.2, taking the sign from the minus convention yₜ = εₜ − θεₜ₋₁. At two steps only future shocks remain, so the forecast is the mean, 0.",
 check="The corresponding error variances are σ² = 1 and γ₀ = 1 + 0.36 = 1.36, simulated as 0.998 and 1.355."))

I.append(q(10, "single", "moderate",
 "A twelve-step forecast from a fitted stationary model performs no better than the unconditional mean. The correct conclusion is:",
 ["this confirms the model — the optimal long-horizon forecast IS the mean",
  "the model has failed and should be respecified",
  "the series needs differencing",
  "a higher-order model is required"],
 "A",
 "For an AR(1) with φ = 0.6 the twelve-step multiplier is 0.6¹² = 0.0022, so the model's own best forecast is numerically the mean. Comparing them at that horizon tests nothing. If a long-horizon forecast DID beat the mean, that would be the warning sign — of a mishandled trend or of information leaking from the future into the evaluation."))

I.append(q(11, "multi", "moderate",
 "Consider forecasting a stationary process.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true — each horizon adds σ²ψₖ₋₁² and the total converges to γ₀. B is true: the error at one step is εₜ₊₁ whatever the model. C is true, and the factor is 1/√(1 − φ²) for an AR(1). D is false — an MA(q) is forecastable for exactly q steps.",
 statements=["The forecast error variance never falls as the horizon grows, and it converges to γ₀.",
             "The one-step error variance is σ² for any model with ψ₀ = 1.",
             "A prediction interval never gets narrower as the horizon grows.",
             "An MA(2) process is forecastable three steps ahead."],
 verdicts=verd(
  (True, "True. Each extra horizon contributes a non-negative σ²ψₖ₋₁², and the total tends to σ²Σψⱼ² = γ₀ — at φ = 0.7 the values for one to five steps are 1.00, 1.49, 1.73, 1.85 and 1.91, settling at 1.9608."),
  (True, "True: the error is ψ₀εₜ₊₁ = εₜ₊₁, so the variance is σ². The next shock cannot be anticipated by any model, which makes this the irreducible floor."),
  (True, "True, because the error variance never falls. It stops growing at step 1 for white noise and at step q + 1 for an MA(q). For an AR(1) the fan-out factor is 1/√(1 − φ²): 1.40 at φ = 0.7 and 2.29 at φ = 0.9."),
  (False, "False — exactly TWO steps. At three steps yₜ₊₃ = εₜ₊₃ − θ₁εₜ₊₂ − θ₂εₜ₊₁ involves only future shocks, so the forecast is the mean and the error variance is γ₀ exactly."))))

I.append(q(12, "numeric", "moderate",
 "By what factor should an AR(1) forecast interval widen from the one-step horizon to the long run?",
 ["1/√(1 − φ²)", "1/(1 − φ²)", "1/(1 − φ)", "√(1 − φ²)"],
 "A",
 "The one-step error variance is σ² and the limiting one is γ₀ = σ²/(1 − φ²), so the VARIANCE ratio is 1/(1 − φ²) and the interval width, being a standard deviation, scales as its square root. Option B is the variance factor.",
 check="At φ = 0.7 the factor is 1/√0.51 = 1.400, and at φ = 0.9 it is 1/√0.19 = 2.294."))

I.append(q(13, "single", "moderate",
 "A reporting system shows forecast intervals of the same width at every horizon from one to twelve. This is:",
 ["an error, except for white noise", "correct for any stationary process",
  "correct for an AR(1) only", "correct provided the model is invertible"],
 "A",
 "The interval is ŷ ± z√(σ²Σ(j<k)ψⱼ²), which increases with k towards ±z√γ₀. A flat band reports the one-step width at every horizon, understating long-horizon uncertainty by up to 1/√(1 − φ²) — a factor of 2.29 at φ = 0.9. Only white noise, where γ₀ = σ², has a genuinely flat band."))

I.append(q(14, "numeric", "moderate",
 "For an AR(2) with φ = (0.5, 0.3), yₜ = 2 and yₜ₋₁ = 1, the one-step and two-step forecasts are:",
 ["1.3 and 1.25", "1.3 and 0.65", "1.0 and 0.5", "1.3 and 1.3"],
 "A",
 "ŷₜ(1) = 0.5(2) + 0.3(1) = 1.3. Then ŷₜ(2) = 0.5 ŷₜ(1) + 0.3 yₜ = 0.65 + 0.6 = 1.25 — the forecast replaces the unavailable future value while yₜ, still an actual observation, enters directly.",
 check="Option B omits the 0.3yₜ term, which is the commonest slip: at the second step one of the two lagged values is still observed."))

I.append(q(15, "single", "moderate",
 "The forecast update formula ŷₜ₊₁(k−1) = ŷₜ(k) + ψₖ₋₁eₜ(1) says that:",
 ["each new observation revises every forecast in proportion to the one-step surprise",
  "forecasts are never revised",
  "only the one-step forecast is revised",
  "revisions are proportional to the horizon"],
 "A",
 "eₜ(1) is the one-step error just observed, and the weight ψₖ₋₁ determines how much of that surprise is carried into the horizon-(k−1) forecast. Since ψⱼ decays for a stationary process, very long-horizon forecasts are barely revised — consistent with their being near the mean already. This is the error-correction structure exponential smoothing exhibits in its simplest form."))

I.append(q(16, "numeric", "moderate",
 "For a random walk with yₜ = 7 and σ² = 1, the four-step forecast and its error variance are:",
 ["7 and 4", "0 and 4", "7 and 1", "7 and 16"],
 "A",
 "The forecast is the current value at every horizon, since the best prediction of the next change is zero, and the error variance is kσ² = 4 — growing without bound. Both limits of the stationary case fail: there is no mean to revert to and γ₀ is infinite.",
 check="At k = 1 the variance must be σ² = 1, which kσ² gives, so the formula is consistent with the universal one-step floor."))

# --- hard (4)
I.append(q(17, "multi", "hard",
 "Consider the finer structure of forecasting.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true and is why most of the useful horizon is short. B is true: the AR(2) forecast satisfies the same difference equation as its ACF. C is true — intervals treat estimated quantities as known. D is false: the forecast function and the ACF satisfy the same recursion but have different starting values, so they are not equal.",
 statements=["At φ = 0.7, over half the limiting forecast error variance is already present at one step.",
             "An AR(2) with complex roots has a forecast function that oscillates about the mean.",
             "A correctly widening prediction interval still understates the true uncertainty.",
             "For an AR(2) the forecast function and the autocorrelation function are the same sequence."],
 verdicts=verd(
  (True, "True: 1.0000/1.9608 = 51% at one step, 76% at two, 88% at three and 97% by five. The band fans out sharply and then flattens, so most of the eventual uncertainty appears immediately."),
  (True, "True. The forecast satisfies ŷₜ(k) = φ₁ŷₜ(k−1) + φ₂ŷₜ(k−2), whose characteristic equation z² − φ₁z − φ₂ = 0 gives a damped sine when the roots are complex. The oscillation looks odd on a chart and is what the model implies."),
  (True, "True — it treats the coefficients and σ² as known when both are estimated, and reflects no model uncertainty at all. The effect of estimating the parameters is largest in small samples."),
  (False, "False. They satisfy the same recursion but start differently: the ACF starts at ρ₀ = 1 and ρ₁ = φ₁/(1 − φ₂), while the forecast starts from the observed values. For an AR(1) the forecast multiplier does equal ρₖ, but that is special to that case."))))

I.append(q(18, "numeric", "hard",
 "For an AR(1) with φ = 0.9, at approximately what horizon does the forecast error variance reach 90% of its limit?",
 ["k = 11", "k = 2", "k = 5", "k = 30"],
 "A",
 "Solving 1 − φ^(2k) = 0.9 gives (0.81)ᵏ = 0.1, so k = ln(0.1)/ln(0.81) = (−2.3026)/(−0.2107) = 10.93, hence k = 11. The same calculation at φ = 0.5 gives k = 1.66, so k = 2 — persistence extends the horizon over which uncertainty is still growing by about a factor of six between these cases.",
 check="At φ = 0.7 the answer would be ln(0.1)/ln(0.49) = 3.23, so k = 4 — between the two, as the ordering in φ requires."))

I.append(q(19, "single", "hard",
 "An out-of-sample evaluation estimates the model's parameters on the full sample, including the periods being forecast. The consequence is:",
 ["information leaks from the future and the evaluation flatters the model",
  "the forecasts become unbiased",
  "the error variance is correctly estimated",
  "nothing, provided the model is stationary"],
 "A",
 "Parameters fitted partly on the forecast period encode information not available when the forecast would have been made, so the measured accuracy exceeds what the model could achieve in use. Each forecast should be made from parameters estimated only on preceding data. This is also one explanation to check when a long-horizon forecast appears to beat the unconditional mean, which for a stationary process should not be possible."))

I.append(q(20, "single", "hard",
 "Why does the conditional expectation minimise mean squared error among ALL predictors, not just linear ones?",
 ["because the cross term in E(Y − m + m − g)² vanishes for any g, leaving E(Y − m)² + E(m − g)²",
  "because all predictors of a stationary process are linear",
  "because the process is assumed Gaussian",
  "because squared error is itself a linear criterion"],
 "A",
 "Writing m(X) = E(Y | X) and expanding, the cross term 2E[(Y − m)(m − g)] is zero by conditioning on X, since E(Y − m | X) = 0 and (m − g) is a function of X. So E(Y − g)² = E(Y − m)² + E(m − g)² ≥ E(Y − m)², with equality only when g = m. No linearity or normality is used. For an invertible linear process with independent shocks the conditional expectation is linear, so the weight-based formula is then the best of all predictors, not only the best linear one."))

LET = "ABCD"
WANT = {"ts-t11-m-01": "C", "ts-t11-m-02": "B", "ts-t11-m-03": "D",
        "ts-t11-m-04": "C", "ts-t11-m-05": "B", "ts-t11-m-06": "D",
        "ts-t11-m-07": "C", "ts-t11-m-08": "B", "ts-t11-m-09": "D",
        "ts-t11-m-10": "C", "ts-t11-m-12": "B", "ts-t11-m-13": "D",
        "ts-t11-m-14": "C", "ts-t11-m-15": "B", "ts-t11-m-16": "D",
        "ts-t11-m-18": "C", "ts-t11-m-19": "B", "ts-t11-m-20": "D"}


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
 "moduleId": "timeseries", "topicId": "timeseries-t11", "source": "mastery",
 "label": "Forecasting stationary and invertible processes — mastery test (unseen)",
 "count": len(I), "items": I}

os.makedirs("seed", exist_ok=True)
with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(LES, f, ensure_ascii=False, indent=1)
with io.open(POOL, "w", encoding="utf-8") as f:
    json.dump(POOLD, f, ensure_ascii=False, indent=1)

print("wrote %s: %d scenes (%d core), estMin %d" % (OUT, len(S), len(CORE), LES["estMin"]))
print("wrote %s: %d items" % (POOL, len(I)))
