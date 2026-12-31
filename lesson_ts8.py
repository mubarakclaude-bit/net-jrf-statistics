#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Author lesson 7.8 — Components, moving averages and exponential smoothing (timeseries-t8).

No PYQ anchor of its own. This is the classical (pre-Box-Jenkins) half of the syllabus topic,
and NET sets it regularly in the form of seasonal-index and smoothing-weight computations.

Scope set against the lessons already built:
 - 7.5 owns differencing, unit roots and ARIMA orders. Cross-referenced.
 - 7.6 owns trend- versus difference-stationarity and the random walk. Cross-referenced.
 - 7.2 owns ACF/PACF identification. Cross-referenced.
 - THIS lesson owns the classical decomposition: the four components, additive versus
   multiplicative, moving-average trend estimation with the centring problem, seasonal indices,
   and exponential smoothing with its weight structure and ARIMA equivalence.

Verified:
  SES weights alpha(1-alpha)^j sum to exactly 1 (checked to 8 dp at alpha = 0.1, 0.3, 0.5).
  Half-life ln(0.5)/ln(1-alpha): 6.579 at alpha=0.1, 1.943 at 0.3, 1.000 at 0.5.
  Average age of the weights (1-alpha)/alpha: 9.000, 2.333, 1.000 respectively.
  2x4 centred MA weights (1/8, 1/4, 1/4, 1/4, 1/8), summing to 1.
  2x12 centred MA: end weights 1/24 = 0.041667, inner weights 1/12 = 0.083333, sum 1.
  A simple MA(k) applied to white noise reduces the variance to sigma^2/k AND induces
  rho_1 = (k-1)/k: 0.6667 at k=3, 0.8000 at k=5, 0.9167 at k=12. This is the Slutsky-Yule
  effect and the lesson treats it as the central warning about smoothing.
  SES is equivalent to ARIMA(0,1,1) with theta = 1 - alpha.

Writes seed/lesson_ts8.json and seed/timeseries_t8_mastery.json.
"""
import json, io, os, re

OUT = "seed/lesson_ts8.json"
POOL = "seed/timeseries_t8_mastery.json"

S = []

S.append({
 "kind": "foundation", "id": "s0", "mins": 7,
 "title": "Before the lesson — four things it will assume",
 "objective": "Fix the four components and what each method is for.",
 "ask": {
  "q": "To estimate a trend in monthly data, why can you not simply average each twelve consecutive months and attach the result to the middle month?",
  "nudge": "Where is the middle of twelve consecutive months?"},
 "body": [
  "This lesson covers the classical approach to a time series: treat the observed values as a combination of a few interpretable components, estimate each, and use them to describe or project the series. It predates the ARMA machinery of the other time-series topics and is still what most applied reporting uses.",
  "Three tasks sit inside it. Decomposing a series into trend, seasonal, cyclical and irregular parts; estimating the trend with a moving average; and forecasting with exponential smoothing, which weights the past geometrically rather than equally.",
  "The thread connecting them is that each is a LINEAR FILTER — a weighted average of observations — and the lesson's central warning is that filtering changes the correlation structure of what it touches. A smoothed series looks more cyclical than the raw one even when the raw one had no cycle at all.",
  "Four checks before starting."],
 "items": [
  {"ask": "Name the four classical components of a time series.",
   "recall": "Trend, seasonal, cyclical and irregular.",
   "refresh": [
    "TREND is the long-run movement in the level. SEASONAL is a pattern of fixed and known period — twelve months, four quarters, seven days. CYCLICAL is a longer, irregular swing with no fixed period, typically several years. IRREGULAR is whatever is left.",
    "The seasonal and cyclical parts are often confused, and the distinction is period: seasonal has a KNOWN fixed length, cyclical does not. In practice trend and cycle are hard to separate and are frequently combined into a single trend-cycle component.",
    "Topic 7.6 treats trend in the stochastic sense — difference-stationary versus trend-stationary — which is a different question from estimating a deterministic trend here."]},
  {"ask": "What distinguishes an additive from a multiplicative decomposition?",
   "recall": "Additive: yₜ = Tₜ + Sₜ + Cₜ + Iₜ. Multiplicative: yₜ = Tₜ × Sₜ × Cₜ × Iₜ.",
   "refresh": [
    "Additive suits a series whose seasonal swing is roughly the same SIZE whatever the level. Multiplicative suits one whose seasonal swing is a roughly constant PROPORTION of the level, so the swings widen as the series grows.",
    "Taking logarithms converts a multiplicative decomposition into an additive one, since log(TSCI) = log T + log S + log C + log I. That is usually the easiest route in practice.",
    "In the multiplicative form the seasonal factors are indices averaging 1 (or 100 if expressed as percentages); in the additive form they are deviations averaging 0."]},
  {"ask": "Why does a moving average of even order need centring?",
   "recall": "Because the average of an even number of terms falls between two time points, so a second averaging of two consecutive values is needed to place it on one.",
   "refresh": [
    "The average of the twelve months January to December belongs at the midpoint between June and July, which is not an observation time. Averaging two such consecutive twelve-month means puts the result squarely on July.",
    "The combined weights of this 2×12 filter are 1/24 at each end and 1/12 for the eleven inner terms — thirteen terms in all, summing to 1. Verified: end weight 0.041667, inner 0.083333.",
    "An odd-order moving average needs no such correction, since the average of five terms sits on the third."]},
  {"ask": "What does exponential smoothing do differently from a moving average?",
   "recall": "It weights every past observation, with weights declining geometrically, rather than weighting a fixed window equally.",
   "refresh": [
    "The recursion is Ŝₜ = αyₜ + (1 − α)Ŝₜ₋₁, which unrolls to a weighted sum of all past observations with weights α(1 − α)ʲ. Those weights sum to exactly 1, verified to eight decimals at α = 0.1, 0.3 and 0.5.",
    "So it needs only the latest observation and the previous smoothed value to update, which made it the standard method when computation was expensive and keeps it standard in high-volume forecasting now.",
    "Large α means fast adaptation and a noisy forecast; small α means heavy smoothing and slow response. The trade-off is the whole content of choosing α."]}]})

S.append({
 "kind": "intuition", "id": "s1", "mins": 7,
 "title": "Smoothing creates the thing it is used to find",
 "objective": "Meet the Slutsky–Yule effect before any technique.",
 "body": [
  "Take pure white noise — no trend, no season, no cycle, nothing but independent shocks. Apply a simple five-term moving average. The result has one fifth of the original variance, which is the point of smoothing. But it also has a lag-1 autocorrelation of 0.8, where the original had zero.",
  "That autocorrelation is not a discovery about the data. It is arithmetic: consecutive five-term averages share four of their five terms, so they are bound to be highly correlated. The general result is that a simple k-term moving average of white noise has ρ₁ = (k − 1)/k — verified as 0.6667 at k = 3, 0.8000 at k = 5 and 0.9167 at k = 12.",
  "A series with autocorrelation near 0.9 at lag 1, decaying slowly, LOOKS like it has a cycle. Plotted, it rises and falls in long smooth waves. Those waves are entirely manufactured by the filter. This is the Slutsky–Yule effect, named for the two statisticians who established it independently in the 1920s, and it is the reason 'business cycles' found in smoothed data must be treated with suspicion.",
  "The lesson is not that smoothing is wrong, but that the smoothed series is a different object from the raw one and its autocorrelation structure says as much about the filter as about the data. Anything inferred from a smoothed series — a cycle, a turning point, a correlation with another smoothed series — has to be checked against the unsmoothed data.",
  "Keep this in view through the rest of the lesson. Every method here is a filter."],
 "scenario": {
  "teaser": "A report identifies a seven-year business cycle in a smoothed economic series.",
  "title": "A cycle that came from the filter",
  "body": [
   "An analyst takes an annual economic series, applies a five-year centred moving average to remove noise, plots the result, and observes clear waves with peaks roughly seven years apart. The report concludes that the sector has a seven-year cycle and projects the next peak accordingly.",
   "The projection is unsafe, and the reason is the Slutsky–Yule effect. A five-term moving average applied to a series with no cycle at all produces a smoothed series with ρ₁ = 0.8, which traced on a chart looks exactly like smooth multi-year waves. The apparent period depends on the filter length, not on anything in the data: a longer filter produces longer apparent waves.",
   "The diagnostic is straightforward and should be routine. Apply the same filter to simulated white noise of the same length and plot it. If the simulated result shows waves of similar amplitude and spacing, the waves in the real series are not evidence of a cycle. This takes a few lines of code and settles the question.",
   "A second check is to look at the ACF of the RAW series. A genuine seven-year cycle would show as a peak in the raw autocorrelations near lag 7, which no amount of filtering creates or destroys. If the raw ACF is flat, there is no cycle to find.",
   "The historical irony is worth knowing: Slutsky's 1927 paper was written precisely to warn economists that the business cycles they were extracting from smoothed data might be artefacts of their own smoothing. The warning is a century old and is still regularly ignored.",
   "None of this means the smoothing was a mistake. A moving average is the right tool for estimating a trend, and reducing the variance by a factor of five is a real gain. What is not permitted is to read the correlation structure of the smoothed series as though it belonged to the data."],
  "q": "How would you test whether an apparent cycle in a smoothed series is real?",
  "answer": "Two checks, both cheap. First, apply the identical filter to simulated white noise of the same length and plot it: a k-term moving average of pure noise has ρ₁ = (k−1)/k — 0.8 for k = 5 — and traces smooth waves whose apparent period comes from the filter width, so if the simulation shows comparable waves the real series' waves are not evidence of anything. Second, examine the ACF of the RAW, unfiltered series: a genuine cycle of period p shows as elevated autocorrelation near lag p, and filtering neither creates nor removes that feature. If the raw ACF is flat and the simulation reproduces the waves, the cycle belongs to the filter. The general rule is that any inference from a smoothed series must be checkable against the unsmoothed data."},
 "ask": {
  "q": "A twelve-term moving average of white noise has ρ₁ = 0.9167. What would you expect its plot to look like?",
  "nudge": "What does a slowly decaying ACF look like when drawn as a series?"}})

S.append({
 "kind": "explore", "id": "s2", "mins": 7,
 "title": "The filter's correlation, seen as an ACF",
 "objective": "Confirm that a smoothing filter's output is an MA process.",
 "viz": {"type": "ar-acf", "p1": 0.0, "p2": 0.0,
         "caption": "With both coefficients at zero this is white noise — a flat ACF. A smoothing filter applied to such a series does not leave it flat, which is the point of this section."},
 "body": [
  "Set both coefficients to zero. The chart shows white noise: every autocorrelation is zero, which is the input to a smoothing filter.",
  "Now consider what a simple three-term moving average does to it. The output is zₜ = (εₜ + εₜ₋₁ + εₜ₋₂)/3 — which is a moving-average process of order 2 with equal weights. Its variance is σ²/3, and its autocorrelations are ρ₁ = 2/3 and ρ₂ = 1/3, zero beyond. Verified: 0.6667 at lag 1 for k = 3.",
  "That is an exact statement, and it connects this lesson to topic 7.2: a smoothing filter of length k turns white noise into an MA(k−1), so the smoothed series has an ACF cutting off at lag k−1. The apparent 'structure' in a smoothed series is MA structure with a known order, put there by the filter.",
  "The general formula is ρⱼ = (k − j)/k for j < k and zero beyond, so for k = 5 the autocorrelations are 0.8, 0.6, 0.4, 0.2, then zero. A triangular decay, which looks convincingly like a real decaying ACF.",
  "Set the chart to φ₁ = 0.8, φ₂ = 0 for comparison. The AR(1) ACF is 0.8, 0.64, 0.51, 0.41 — geometric, not triangular. So the two are distinguishable if you look carefully, but on a noisy sample of 100 observations they are not easy to tell apart, which is why the simulation check of section 1 matters."],
 "ask": {
  "q": "A five-term moving average of white noise gives autocorrelations 0.8, 0.6, 0.4, 0.2, 0. Which model class is that exactly?",
  "nudge": "What cuts off after lag 4?"}})

S.append({
 "kind": "theory", "id": "s3", "mins": 9,
 "title": "The three methods, properly stated",
 "objective": "Get decomposition, moving averages and smoothing with their formulas.",
 "blocks": [
  {"t": "formula", "h": "The two decompositions",
   "body": "ADDITIVE:        yₜ = Tₜ + Sₜ + Cₜ + Iₜ,   seasonal deviations averaging 0\nMULTIPLICATIVE:  yₜ = Tₜ × Sₜ × Cₜ × Iₜ,   seasonal indices averaging 1 (or 100%)\nTaking logs turns the second into the first. Choose additive when the seasonal swing is a constant SIZE, multiplicative when it is a constant PROPORTION of the level."},
  {"t": "step", "h": "Estimating the trend by moving average",
   "body": "For an odd period k, the trend estimate at time t is the simple average of the k observations centred on t. For an EVEN period the average falls between two time points, so a second two-term average is taken: the 2×k filter. The filter spans k + 1 observations: its weights are 1/(2k) at the two ends and 1/k for the k−1 inner terms. For k = 12: thirteen terms, 1/24 = 0.041667 at each end and 1/12 = 0.083333 for the eleven inside, summing to 1. For k = 4: five terms, (1/8, 1/4, 1/4, 1/4, 1/8)."},
  {"t": "step", "h": "Extracting the seasonal component",
   "body": "Detrend first — subtract the moving-average trend for an additive model, divide for a multiplicative one. Then average the detrended values by season: all the Januaries together, all the Februaries, and so on. Finally normalise, so the twelve figures sum to 0 (additive) or average to 1 (multiplicative). The normalisation step is routinely forgotten and is where marks are lost."},
  {"t": "formula", "h": "Simple exponential smoothing",
   "body": "    Ŝₜ = αyₜ + (1 − α)Ŝₜ₋₁,   0 < α < 1.\nUnrolling: Ŝₜ = αΣ(j≥0)(1 − α)ʲyₜ₋ⱼ, with weights α(1 − α)ʲ summing to exactly 1 (verified to 8 dp at α = 0.1, 0.3, 0.5). The one-step forecast is ŷₜ₊₁ = Ŝₜ, and the k-step forecast is the SAME value for every k — a flat forecast, since the method carries no trend."},
  {"t": "formula", "h": "Two summaries of the weights",
   "body": "HALF-LIFE, the lag at which the weight has halved: ln(0.5)/ln(1 − α).\n    α = 0.1 → 6.579;   α = 0.3 → 1.943;   α = 0.5 → 1.000.\nAVERAGE AGE of the weighted observations: (1 − α)/α.\n    α = 0.1 → 9.000;   α = 0.3 → 2.333;   α = 0.5 → 1.000.\nSo α = 0.1 behaves roughly like a nineteen-term moving average, and α = 0.5 like a three-term one. These give a feel for what a given α is doing. The weight j steps back is the current weight times (1 − α)ʲ. Set that factor equal to 0.5 and take logs: at α = 0.3, j = log 0.5 / log 0.7 = 1.943 periods."},
  {"t": "def", "h": "The extensions, briefly",
   "body": "Simple exponential smoothing has no trend and no seasonality, so its forecasts are flat. HOLT's method adds a smoothed trend term with its own parameter β, giving a linear forecast. HOLT–WINTERS adds a seasonal term with parameter γ, in additive or multiplicative form. The three together are the standard exponential-smoothing family, and the syllabus expects the simple case in detail and the others by name."},
  {"t": "step", "h": "The ARIMA equivalence",
   "body": "Simple exponential smoothing produces exactly the same forecasts as an ARIMA(0,1,1) with MA coefficient θ = 1 − α. So it is not an ad hoc rule but the optimal forecast for a specific model — which also says when it is appropriate: when the series is a random walk plus noise. Holt's method corresponds to ARIMA(0,2,2). This link is why exponential smoothing survived the Box–Jenkins revolution."}],
 "table": {
  "caption": "Exponential smoothing weights and their summaries. All figures verified.",
  "head": ["α", "weight on yₜ", "on yₜ₋₁", "half-life", "average age", "like an MA of"],
  "rows": [
   ["0.1", "0.100", "0.090", "6.579", "9.000", "≈19 terms"],
   ["0.2", "0.200", "0.160", "3.106", "4.000", "≈9 terms"],
   ["0.3", "0.300", "0.210", "1.943", "2.333", "≈5.7 terms"],
   ["0.5", "0.500", "0.250", "1.000", "1.000", "≈3 terms"],
   ["0.8", "0.800", "0.160", "0.431", "0.250", "≈1.5 terms"]]},
 "flow": {
  "title": "Classical decomposition, step by step",
  "alt": "Flow chart for decomposing a seasonal time series",
  "nodes": [
   {"id": "a", "r": 0, "c": 1, "label": "Plot the series; is the seasonal swing constant in size or in proportion?", "kind": "start"},
   {"id": "b", "r": 1, "c": 0, "label": "Constant size → additive", "kind": "step"},
   {"id": "c", "r": 1, "c": 2, "label": "Constant proportion → multiplicative (or take logs)", "kind": "step"},
   {"id": "d", "r": 2, "c": 1, "label": "Estimate the trend by a 2×k centred moving average", "kind": "step"},
   {"id": "e", "r": 3, "c": 1, "label": "Detrend: subtract (additive) or divide (multiplicative)", "kind": "step"},
   {"id": "f", "r": 4, "c": 1, "label": "Average the detrended values by season, then NORMALISE", "kind": "step"},
   {"id": "g", "r": 5, "c": 1, "label": "The remainder is the irregular component", "kind": "end"}],
  "edges": [
   {"from": "a", "to": "b"}, {"from": "a", "to": "c"},
   {"from": "b", "to": "d"}, {"from": "c", "to": "d"},
   {"from": "d", "to": "e"}, {"from": "e", "to": "f"}, {"from": "f", "to": "g"}],
  "note": "The normalisation at the end — seasonal figures summing to 0 or averaging to 1 — is the step most often skipped."},
 "ask": {
  "q": "Simple exponential smoothing gives a flat k-step forecast. For what kind of series is that the right answer rather than a limitation?",
  "nudge": "What is the best forecast of tomorrow's value for a random walk?"}})

S.append({
 "kind": "worked", "id": "s4", "mins": 8,
 "title": "Worked — smoothing weights and the centred average",
 "objective": "Compute the two things questions ask for.",
 "ask": {
  "q": "Why must the exponential weights sum to exactly 1?",
  "nudge": "What would happen to a constant series if they did not?"},
 "problem": "(a) For simple exponential smoothing with α = 0.3, give the weights on the four most recent observations, the half-life and the average age. (b) Give the weights of a 2×4 centred moving average and verify they sum to 1. (c) State the equivalent ARIMA model for the smoothing in (a).",
 "steps": [
  {"say": "(a) The weights.",
   "math": "weight on yₜ₋ⱼ is α(1 − α)ʲ = 0.3(0.7)ʲ\nj=0: 0.300\nj=1: 0.3(0.7) = 0.210\nj=2: 0.3(0.49) = 0.147\nj=3: 0.3(0.343) = 0.1029",
   "why": "Geometrically declining with ratio 0.7. The four shown already account for 0.300 + 0.210 + 0.147 + 0.103 = 0.760 of the total weight, so three quarters of the forecast comes from the last four observations."},
  {"say": "Confirm they sum to 1.",
   "math": "Σ(j≥0) α(1−α)ʲ = α × 1/(1 − (1−α)) = α/α = 1",
   "why": "A geometric series with ratio 1 − α. Verified numerically to eight decimal places at α = 0.1, 0.3 and 0.5. This is what makes the smoothed value a genuine weighted average: applied to a constant series c, it returns c exactly, which a filter whose weights did not sum to 1 would not."},
  {"say": "Half-life and average age.",
   "math": "half-life = ln(0.5)/ln(1 − α) = ln(0.5)/ln(0.7)\n          = (−0.693147)/(−0.356675) = 1.9434\naverage age = (1 − α)/α = 0.7/0.3 = 2.3333",
   "why": "The weight halves in under two periods, and the weighted observations are on average 2.33 periods old — so α = 0.3 is a fairly responsive setting, comparable to a moving average of about 2(2.333) + 1 ≈ 5.7 terms."},
  {"say": "(b) The 2×4 centred weights.",
   "math": "first average of 4 terms: each weight 1/4, centred between two times\nsecond average of two consecutive such: each 1/2\ncombined: ends 1/(2×4) = 1/8 = 0.125\n          inner three 1/4 = 0.250",
   "why": "Five weights in all: (0.125, 0.250, 0.250, 0.250, 0.125). The end observations get half the inner weight because each appears in only one of the two four-term averages, while the inner ones appear in both."},
  {"say": "Verify the sum.",
   "math": "0.125 + 0.250 + 0.250 + 0.250 + 0.125 = 1.000 ✓",
   "why": "As it must, for the same reason as in (a): a trend estimator has to reproduce a constant. The 2×12 case follows the same pattern with ends 1/24 = 0.041667 and eleven inner weights of 1/12 = 0.083333, thirteen weights in all."},
  {"say": "(c) The ARIMA equivalence.",
   "math": "SES with α is ARIMA(0,1,1) with θ = 1 − α\nα = 0.3 ⟹ θ = 0.7",
   "why": "So this smoothing is the optimal forecast for a differenced series following an MA(1) with coefficient 0.7 — well inside the invertible region, as topic 7.1 requires. Note that α near 0 gives θ near 1, the invertibility boundary, which is the over-differencing case."}],
 "after": "Answering the question above: if the weights did not sum to 1, the smoothed value of a constant series would not equal that constant, so the filter would introduce a systematic bias in the level. Both methods in this problem are weighted averages with unit total weight, and checking that sum is the quickest way to catch an error in either."})

S.append({
 "kind": "recall", "id": "s5", "mins": 2,
 "title": "Pause and recall",
 "objective": "Retrieve the formulas before the computations.",
 "intro": "Answer each before revealing it.",
 "items": [
  {"q": "Name the four classical components and say what distinguishes seasonal from cyclical.",
   "a": "Trend, seasonal, cyclical, irregular. Seasonal has a known fixed period; cyclical does not."},
  {"q": "Give the exponential smoothing recursion and the weight on yₜ₋ⱼ.",
   "a": "Ŝₜ = αyₜ + (1 − α)Ŝₜ₋₁, with weight α(1 − α)ʲ on yₜ₋ⱼ."},
  {"q": "Why does an even-order moving average need centring, and what are the 2×12 weights?",
   "a": "The average falls between two time points. Weights are 1/24 at each end and 1/12 inside."},
  {"q": "What does a simple k-term moving average do to white noise?",
   "a": "Reduces the variance to σ²/k and induces ρ₁ = (k−1)/k — the Slutsky–Yule effect."},
  {"q": "Which ARIMA model does simple exponential smoothing correspond to?",
   "a": "ARIMA(0,1,1) with θ = 1 − α."}]})

S.append({
 "kind": "completion", "id": "s6", "mins": 8,
 "title": "Your turn — five computations",
 "objective": "Work the weights, the indices and the filter effects.",
 "problem": "Give exact values where they are exact.",
 "steps": [
  {"say": "Exponential smoothing with α = 0.2.",
   "blank": {"prompt": "Give the weights on yₜ, yₜ₋₁ and yₜ₋₂, and the average age.",
             "answer": "0.200, 0.160, 0.128; average age 4",
             "accept": ["0.2, 0.16, 0.128, age 4", "0.200 0.160 0.128 and 4"],
             "hint": "α(1−α)ʲ, and the average age is (1−α)/α."},
   "why": "0.2(0.8)ʲ gives 0.200, 0.160, 0.128. The average age (1 − 0.2)/0.2 = 4 makes this roughly a nine-term moving average, so a fairly heavy smoothing."},
  {"say": "The same, for α = 0.1.",
   "blank": {"prompt": "Give the half-life.",
             "answer": "ln(0.5)/ln(0.9) = 6.579",
             "accept": ["6.579", "6.58", "6.6"],
             "hint": "ln(0.5)/ln(1 − α)."},
   "why": "(−0.693147)/(−0.105361) = 6.5788. The weight takes over six and a half periods to halve, so α = 0.1 responds very slowly to a change in level."},
  {"say": "A simple seven-term moving average applied to white noise.",
   "blank": {"prompt": "Give the variance reduction factor and ρ₁ of the output.",
             "answer": "variance σ²/7; ρ₁ = 6/7 = 0.857",
             "accept": ["1/7 and 6/7", "sigma^2/7, 0.857", "1/7, 0.8571"],
             "hint": "ρ₁ = (k−1)/k."},
   "why": "Both exact: consecutive seven-term averages share six of their seven terms. The output is an MA(6) with equal weights, and its ACF is triangular — 6/7, 5/7, 4/7, 3/7, 2/7, 1/7, then zero."},
  {"say": "Quarterly detrended values averaging to 0.92, 1.05, 1.10 and 0.95 by quarter.",
   "blank": {"prompt": "Give the normalised multiplicative seasonal indices.",
             "answer": "divide each by 1.005: 0.9154, 1.0448, 1.0945, 0.9453",
             "accept": ["0.9154, 1.0448, 1.0945, 0.9453", "divide by 1.005"],
             "hint": "The four indices must average exactly 1; what do these average to?"},
   "why": "The raw figures average (0.92 + 1.05 + 1.10 + 0.95)/4 = 1.005, so each is divided by 1.005. This normalisation step is the one most often omitted, and it is worth marks."},
  {"say": "Simple exponential smoothing with α = 0.4.",
   "blank": {"prompt": "Give the equivalent ARIMA model.",
             "answer": "ARIMA(0,1,1) with θ = 0.6",
             "accept": ["arima(0,1,1) theta 0.6", "(0,1,1), theta = 0.6"],
             "hint": "θ = 1 − α."},
   "why": "So the smoothing is optimal when the first difference of the series follows an MA(1) with coefficient 0.6 — invertible, since |0.6| < 1. The equivalence is what justifies the method rather than merely describing it."}],
 "after": "The structure to carry: exponential weights are α(1−α)ʲ and always sum to 1; an even-order moving average needs the 2×k centring; seasonal figures must be normalised at the end; and any filter applied to a series changes its autocorrelation structure in a way given exactly by (k−j)/k."})

S.append({
 "kind": "theory", "id": "s7", "mins": 7,
 "title": "Why exponential smoothing works, and when it does not",
 "objective": "Understand the method rather than just applying it.",
 "blocks": [
  {"t": "step", "h": "Discounted least squares",
   "body": "Simple exponential smoothing is the solution to minimising Σ(1 − α)ʲ(yₜ₋ⱼ − S)² over S — a least-squares problem in which older observations are discounted geometrically. So it is a local level estimate that takes recent data more seriously, which is the right thing to do when the level itself moves.\nFor a fixed time t, call the unknown level S and differentiate the weighted sum of squared errors with respect to S. Setting the derivative to zero gives S as the weighted average of past observations, with weights α(1 − α)ʲ, exactly the smoothing weights."},
  {"t": "formula", "h": "The error-correction form",
   "body": "Rewriting the recursion:\n    Ŝₜ = Ŝₜ₋₁ + α(yₜ − Ŝₜ₋₁) = Ŝₜ₋₁ + αeₜ,\nwhere eₜ is the one-step forecast error. So the method adjusts the previous estimate by a fraction α of the error it just made. That is the form in which the method generalises — Holt and Holt–Winters both add further error-correction terms."},
  {"t": "step", "h": "Why the forecast is flat",
   "body": "Since the model contains only a level, the k-step forecast is Ŝₜ for every k. That is a limitation on a trending series — the forecast will systematically lag behind — but it is exactly right for a random walk plus noise, where the best forecast of any future value is the current level. The ARIMA(0,1,1) equivalence is the formal statement of that."},
  {"t": "step", "h": "Choosing α",
   "body": "Classically chosen by minimising the sum of squared one-step forecast errors over the sample, which is maximum likelihood for the equivalent ARIMA model under normality. A value near 1 means the series is close to a pure random walk; near 0 means the level is nearly constant and the data are mostly noise. An estimate pinned at 0 or 1 is informative in the way topic 7.1 described."},
  {"t": "def", "h": "The initialisation question",
   "body": "The recursion needs Ŝ₀. Common choices are the first observation, the mean of the first few, or treating it as a parameter to estimate. For a long series the choice is immaterial, since its influence decays as (1 − α)ᵗ, but for a short one with small α it matters — at α = 0.1 the initial value still carries weight 0.9²⁰ = 0.12 after twenty periods."}],
 "ask": {
  "q": "The error-correction form is Ŝₜ = Ŝₜ₋₁ + αeₜ. What does that say about a method with α = 0?",
  "nudge": "How much would such a method learn from its mistakes?"}})

S.append({
 "kind": "guided", "id": "s8", "mins": 8,
 "title": "On your own — a decomposition and a filter",
 "objective": "Put the pieces together on numbers.",
 "problem": "(a) Monthly data: how many terms does the centred trend filter have, and what are its weights? (b) A series has additive seasonal deviations averaging 12, −5, −9 and 3 by quarter. Normalise them. (c) A three-term moving average is applied to white noise of variance 4. Give the output variance and ρ₂. (d) Exponential smoothing with α = 0.25: after how many periods does the weight fall below 1% of the total?",
 "hints": [
  "For (a), the 2×12 filter has k + 1 weights.",
  "For (b), additive seasonal figures must sum to 0.",
  "For (c), ρⱼ = (k − j)/k."],
 "answer": "(a) Thirteen terms: 1/24 at each end, 1/12 for the eleven inner. (b) Subtract 0.25 from each: 11.75, −5.25, −9.25, 2.75. (c) Variance 4/3 = 1.3333 and ρ₂ = 1/3. (d) From j = 12 onwards.",
 "check": "In (a) the count is THIRTEEN, not twelve — the second averaging shifts the window by one, so the filter spans k + 1 observations. The sum check settles it: 2(1/24) + 11(1/12) = 1/12 + 11/12 = 1. If you had counted eleven inner terms as nine, the weights would have summed to 11/12 and the error would have shown immediately. In (b) the raw deviations sum to 1, so 0.25 is subtracted from each. In (d) 0.25(0.75)¹¹ = 0.01054 and 0.25(0.75)¹² = 0.00790, so the weight first falls below 1% at j = 12 — about a year back, at a half-life of 2.409 periods.",
 "scenario": {
  "teaser": "Two forecasters disagree about whether to difference a series or smooth it.",
  "title": "The same model, two vocabularies",
  "body": [
   "A forecaster fits simple exponential smoothing with α̂ = 0.35 and reports a flat forecast. A colleague fits an ARIMA(0,1,1) to the same data, obtains θ̂ = 0.65, and reports a flat forecast at the same value. Each believes they have used a different method.",
   "They have used the same method. Simple exponential smoothing produces identical forecasts to an ARIMA(0,1,1) with θ = 1 − α, and 1 − 0.35 = 0.65. The two are reparameterisations of one model, and the agreement is exact rather than approximate.",
   "This matters for more than tidiness. The ARIMA formulation makes the model's assumptions explicit — the series has a unit root, and its first difference is an MA(1) — which the smoothing formulation hides behind a recursion. Someone who knows the equivalence can ask whether those assumptions hold: is there really a unit root, which is topic 7.5's test, and does the differenced series really have an ACF cutting off at lag 1, which is topic 7.2's check.",
   "It also places the method's limitations. The flat forecast is not a deficiency of exponential smoothing but a property of the ARIMA(0,1,1): a random walk with MA noise has no trend to project, so the best forecast at any horizon is the current level. If the series does have a trend, the right response is Holt's method, which corresponds to ARIMA(0,2,2) — two differences, and a forecast that is linear rather than flat.",
   "The historical reason the two vocabularies exist is that exponential smoothing was developed in the 1950s for operational forecasting, where the recursion's tiny memory and computational cost were decisive, while the ARIMA framework arrived in the 1970s with a general theory. The equivalence was noticed early and is why smoothing was not displaced: it was already optimal for a well-defined model.",
   "For an exam the point to carry is the correspondence itself — SES to ARIMA(0,1,1) with θ = 1 − α, Holt to ARIMA(0,2,2) — because questions test exactly that link between the classical and the modern halves of the syllabus."],
  "q": "What does the ARIMA(0,1,1) equivalence tell you about when exponential smoothing is appropriate?",
  "answer": "It tells you precisely when: the series should have a unit root, so that differencing is warranted, and its first difference should be a moving average of order 1. Those are checkable assumptions — the unit root by a Dickey–Fuller test, the MA(1) structure by looking for an ACF of the differenced series that cuts off at lag 1 with a PACF that decays. If the series is stationary without differencing, exponential smoothing is over-differencing it; if the differenced series needs an AR component or a higher-order MA, the smoothing is misspecified. The equivalence also explains the flat forecast as a property of the model rather than a shortcoming of the method, and points to Holt's method, which is ARIMA(0,2,2), when a trend needs projecting."},
 "solution": [
  {"say": "(a) The monthly centred filter.",
   "math": "2×12 filter: thirteen terms\nends: 1/24 = 0.041667 each\ninner eleven: 1/12 = 0.083333 each\nsum: 2(1/24) + 11(1/12) = 1/12 + 11/12 = 1 ✓",
   "why": "Thirteen terms spanning thirteen months, with the two ends half-weighted because each appears in only one of the two twelve-term averages. The sum check is the way to be sure of the count."},
  {"say": "(b) Normalising additive deviations.",
   "math": "sum = 12 − 5 − 9 + 3 = 1\nmean = 0.25\nsubtract: 11.75, −5.25, −9.25, 2.75\nnew sum = 0 ✓",
   "why": "Additive seasonal figures must sum to zero, so that they redistribute the level without changing it. Dividing instead of subtracting would be the multiplicative procedure, and mixing the two is a common error."},
  {"say": "(c) The three-term filter on noise of variance 4.",
   "math": "output variance = 4/3 = 1.3333\nρ₁ = 2/3 = 0.6667,  ρ₂ = 1/3 = 0.3333,  ρ₃ = 0",
   "why": "The output is an equal-weight MA(2), with a triangular ACF cutting off at lag 2. The variance falls by the factor 1/k while the autocorrelation rises — the trade-off at the heart of the Slutsky–Yule warning."},
  {"say": "(d) When the weight falls below 1%.",
   "math": "0.25(0.75)ʲ < 0.01\n(0.75)ʲ < 0.04\nj > ln(0.04)/ln(0.75) = (−3.2189)/(−0.2877) = 11.19\n⟹ j = 12\ncheck: 0.25(0.75)¹¹ = 0.01054,  0.25(0.75)¹² = 0.00790",
   "why": "So observations more than about a year old contribute under 1% each at α = 0.25. The half-life here is ln(0.5)/ln(0.75) = 2.409 periods, which is the quicker summary of the same fact."}]})

S.append({
 "kind": "trapcheck", "id": "s9", "mins": 6,
 "title": "Six statements — verdict on each before you look",
 "objective": "Rule on the claims this topic turns on.",
 "intro": "Decide true or false on all six before revealing any.",
 "items": [
  {"claim": "Smoothing a white-noise series leaves it uncorrelated, only less variable.",
   "tf": False,
   "why": "False, and it is the central warning of the topic. A simple k-term moving average reduces the variance to σ²/k but induces ρⱼ = (k−j)/k — 0.6667 at lag 1 for k = 3, 0.8 for k = 5, 0.9167 for k = 12. The smoothed series looks cyclical when the raw one was not. This is the Slutsky–Yule effect."},
  {"claim": "The exponential smoothing weights α(1 − α)ʲ sum to 1.",
   "tf": True,
   "why": "True — a geometric series with ratio 1 − α, giving α/(1 − (1 − α)) = 1. Verified to eight decimals at α = 0.1, 0.3 and 0.5. It is what makes the smoothed value a weighted average, returning c exactly for a constant series c."},
  {"claim": "A twelve-month centred moving average uses twelve terms with equal weights.",
   "tf": False,
   "why": "False on both counts. It uses THIRTEEN terms, and the two end weights are 1/24 while the eleven inner ones are 1/12. The unequal ends arise because an even-order average falls between two time points and must be averaged again to be centred."},
  {"claim": "Simple exponential smoothing gives the same forecast at every horizon.",
   "tf": True,
   "why": "True — the model carries only a level, so ŷₜ₊ₖ = Ŝₜ for every k. That is correct behaviour for a random walk plus noise, which is what the ARIMA(0,1,1) equivalence says the model is. A trending series needs Holt's method instead, which corresponds to ARIMA(0,2,2)."},
  {"claim": "Multiplicative seasonal indices should sum to zero.",
   "tf": False,
   "why": "False — they should AVERAGE to 1, or sum to the number of seasons. It is the ADDITIVE seasonal deviations that sum to zero. Mixing the two normalisations is a common and costly error, and taking logarithms converts the multiplicative case into the additive one if that is easier."},
  {"claim": "Simple exponential smoothing with parameter α is equivalent to ARIMA(0,1,1) with θ = α.",
   "tf": False,
   "why": "False — the coefficient is θ = 1 − α, not α. At α = 0.3 the equivalent MA coefficient is 0.7. Note that a small α gives θ near 1, the invertibility boundary, which is the heavy-smoothing and near-over-differenced end of the range."}]})

S.append({
 "kind": "guided", "id": "s10", "mins": 8,
 "title": "On your own — six quick values",
 "objective": "Compute at exam speed.",
 "problem": "(a) α = 0.4: weight on yₜ₋₂. (b) α = 0.5: half-life and average age. (c) 2×4 centred MA: the five weights. (d) Simple MA(4) on white noise: ρ₁ and ρ₃. (e) Additive seasonal deviations 8, −3, −7, 4: normalise. (f) SES with α = 0.15: the equivalent ARIMA.",
 "hints": [
  "For (b), both summaries happen to be 1 at α = 0.5.",
  "For (d), ρⱼ = (k − j)/k with k = 4.",
  "For (e), find the sum first."],
 "answer": "(a) 0.4(0.36) = 0.144. (b) Half-life 1, average age 1. (c) (1/8, 1/4, 1/4, 1/4, 1/8). (d) ρ₁ = 0.75, ρ₃ = 0.25. (e) Sum is 2, so subtract 0.5: 7.5, −3.5, −7.5, 3.5. (f) ARIMA(0,1,1) with θ = 0.85.",
 "check": "Part (b) is a useful landmark: α = 0.5 is the value at which the weight halves every single period and the average age is exactly one, so it behaves like a three-term moving average. Part (f) has θ = 0.85, close to the invertibility boundary, which reflects how heavily α = 0.15 smooths — the half-life is ln(0.5)/ln(0.85) = 4.265 periods.",
 "solution": [
  {"say": "(a), (b) and (f): the smoothing quantities.",
   "math": "α=0.4, j=2: 0.4(0.6)² = 0.4(0.36) = 0.144\nα=0.5: half-life ln0.5/ln0.5 = 1; average age 0.5/0.5 = 1\nα=0.15: θ = 1 − 0.15 = 0.85",
   "why": "All three are direct substitutions. The α = 0.5 case is worth remembering as the landmark where both summaries equal 1."},
  {"say": "(c) and (d): the moving-average filters.",
   "math": "2×4 weights: (1/8, 1/4, 1/4, 1/4, 1/8), sum 1\nMA(4) on noise: ρ₁ = 3/4 = 0.75, ρ₂ = 0.5, ρ₃ = 0.25, ρ₄ = 0",
   "why": "The output of a four-term filter is an equal-weight MA(3) with a triangular ACF. Its variance is a quarter of the input's."},
  {"say": "(e) Normalising.",
   "math": "sum = 8 − 3 − 7 + 4 = 2\nmean = 0.5\nsubtract: 7.5, −3.5, −7.5, 3.5\nsum = 0 ✓",
   "why": "Additive deviations must sum to zero. Note how small the adjustment is relative to the figures themselves, which is why it is easy to omit and easy to overlook when checking."}]})

S.append({
 "kind": "theory", "id": "s11", "mins": 6,
 "title": "How the classical methods relate to the modern ones",
 "objective": "Place this lesson against the rest of the module.",
 "blocks": [
  {"t": "step", "h": "Deterministic trend versus unit root (topic 7.6)",
   "body": "The classical decomposition treats the trend as a deterministic function to be estimated and removed. Topic 7.6's distinction is between that view and the stochastic one, where the 'trend' is an accumulation of shocks. Removing a deterministic trend from a difference-stationary series leaves a non-stationary residual, and differencing a trend-stationary series over-differences it — the two mistakes are symmetric and both are common."},
  {"t": "step", "h": "Filters as MA processes (topic 7.2)",
   "body": "An equal-weight average of k terms, applied to white noise, produces a genuine MA(k − 1) process with a triangular ACF. The other filters here also create correlation: a centred 2×k average gives an MA(k), and exponential smoothing gives an AR(1). That is why a smoothed series has structure in exactly the sense topic 7.2 identifies, and why identification must be done on the raw series."},
  {"t": "step", "h": "Smoothing as an ARIMA model (topic 7.5)",
   "body": "SES is ARIMA(0,1,1) with θ = 1 − α; Holt's method is ARIMA(0,2,2). So the classical forecasting methods are special cases of the ARIMA family, with their differencing orders fixed in advance rather than chosen by a test. Topic 7.5's unit-root testing is how one would check whether that fixed choice is right."},
  {"t": "step", "h": "The frequency view (topic 7.7)",
   "body": "A filter's effect is cleanest in the frequency domain: a moving average is a low-pass filter, passing slow movements and attenuating fast ones. The transfer function of a k-term average has zeros at frequencies 2πj/k, which is why such a filter removes a seasonal component of exactly period k. That is the formal reason a 2×12 filter is the right trend estimator for monthly data."},
  {"t": "def", "h": "Which to use",
   "body": "Decomposition is for description and reporting — it produces interpretable components a non-specialist can read. ARIMA is for forecasting with honest uncertainty intervals, since it comes with a probability model. Exponential smoothing sits between them: cheap and recursive like the classical methods, optimal for a specific model like the modern ones."}],
 "ask": {
  "q": "A twelve-term moving average has zeros at frequencies 2πj/12. Why does that make it the natural trend filter for monthly data?",
  "nudge": "What frequency does an annual seasonal pattern sit at?"}})

S.append({
 "kind": "recall", "id": "s12", "mins": 2,
 "title": "Second recall — the parts most likely to fade",
 "objective": "Retrieve the numbers and the equivalences.",
 "intro": "Answer, then reveal.",
 "items": [
  {"q": "Give ρⱼ for the output of a simple k-term moving average applied to white noise.",
   "a": "ρⱼ = (k − j)/k for j < k, zero beyond — a triangular ACF, and the output is an MA(k−1)."},
  {"q": "Give the 2×12 centred moving-average weights and the number of terms.",
   "a": "Thirteen terms: 1/24 at each end, 1/12 for the eleven inner ones."},
  {"q": "Give the half-life of exponential smoothing at α = 0.3.",
   "a": "ln(0.5)/ln(0.7) = 1.943 periods."},
  {"q": "Give the average age of the weights at α = 0.1.",
   "a": "(1 − 0.1)/0.1 = 9 periods."},
  {"q": "Which ARIMA models correspond to SES and to Holt's method?",
   "a": "ARIMA(0,1,1) with θ = 1 − α, and ARIMA(0,2,2)."},
  {"q": "How are additive and multiplicative seasonal figures normalised?",
   "a": "Additive deviations sum to 0; multiplicative indices average to 1."}]})

S.append({
 "kind": "summary", "id": "s13", "mins": 3,
 "title": "What you should now be able to do unaided",
 "objective": "Close the loop before the mastery test.",
 "body": [
  "Name the four components and distinguish seasonal from cyclical by period.",
  "Choose between additive and multiplicative from the behaviour of the seasonal swing.",
  "Build a 2×k centred moving average and state its weights and term count.",
  "Extract and NORMALISE seasonal figures in either form.",
  "Give the exponential smoothing weights, their sum, half-life and average age.",
  "State the ARIMA equivalences for SES and Holt's method.",
  "Give the Slutsky–Yule result ρⱼ = (k−j)/k and say why a smoothed cycle may be an artefact.",
  "Test an apparent cycle by filtering simulated noise and by checking the raw ACF."]})

S.append({
 "kind": "theory", "id": "s14", "mins": 8, "ext": True,
 "title": "Why the centred filter has those weights",
 "objective": "Derive the 2×k weights and see what they remove.",
 "blocks": [
  {"t": "step", "h": "The problem with even orders",
   "body": "An average of k consecutive observations is naturally located at their midpoint. For odd k that midpoint is an observation time; for even k it falls halfway between two of them. A trend estimate at a non-observation time is useless, so a second averaging is applied."},
  {"t": "formula", "h": "Composing the two averages",
   "body": "Let Aₜ₊½ be the average of yₜ₋ₖ/₂₊₁ through yₜ₊ₖ/₂, located at t + ½, and Aₜ₋½ the previous one. The centred estimate is\n    Tₜ = (Aₜ₋½ + Aₜ₊½)/2.\nEach of the two averages gives every observation it contains weight 1/k, and the outer-most observation on each side appears in only ONE of them while every inner observation appears in both. So the inner weights are 2 × (1/2) × (1/k) = 1/k and the two end weights are (1/2) × (1/k) = 1/(2k)."},
  {"t": "step", "h": "Counting the terms",
   "body": "The filter spans k + 1 observations: the k covered by one average plus one more from the shift. So the 2×12 filter has thirteen terms — two ends at 1/24 and eleven inner at 1/12 — and 2(1/24) + 11(1/12) = 1/12 + 11/12 = 1. The 2×4 filter has five terms, (1/8, 1/4, 1/4, 1/4, 1/8), also summing to 1."},
  {"t": "step", "h": "Why it removes a season of period k exactly",
   "body": "Suppose the seasonal component repeats with period k and sums to zero over any k consecutive periods — which is what the additive normalisation guarantees. Each of the two k-term averages then contains exactly one full cycle, so the seasonal contribution to each is zero, and hence to their average. The filter annihilates the season exactly rather than approximately, which is the reason for matching the filter length to the period."},
  {"t": "step", "h": "The frequency view",
   "body": "A k-term average has transfer function sin(kω/2)/(k sin(ω/2)), which vanishes at ω = 2πj/k for j = 1, …, k−1. The seasonal frequency for monthly data is 2π/12 and its harmonics, exactly the zeros of a twelve-term filter. So the annihilation above is the statement that the filter has a zero at the seasonal frequency, which is topic 7.7's language for the same fact."}],
 "ask": {
  "q": "The filter removes a season that sums to zero over k consecutive periods. What does that tell you about the order of operations in a classical decomposition?",
  "nudge": "Can you normalise the seasonal figures before you have detrended?"}})

S.append({
 "kind": "quiz", "id": "s15", "mins": 12,
 "title": "Mastery test",
 "objective": "Demonstrate it independently, on questions you have not seen.",
 "setId": "timeseries_t8_mastery"})

CORE = [s for s in S if not s.get("ext")]

LES = {
 "id": "timeseriest8",
 "topicId": "timeseries-t8",
 "moduleId": "timeseries",
 "title": "Components, Moving Averages and Smoothing",
 "breadcrumb": "Time series → Classical methods → Decomposition and smoothing",
 "engine": "B",
 "engineName": "Time series — the classical half, and what filters do to data",
 "version": "1.0",
 "status": "approved",
 "estMin": sum(s["mins"] for s in CORE),
 "objectives": [
  "Name the four classical components and distinguish seasonal from cyclical.",
  "Choose between additive and multiplicative decomposition from the data's behaviour.",
  "Build a 2×k centred moving average, with its weights and term count.",
  "Extract and normalise seasonal figures in additive and multiplicative form.",
  "Give the exponential smoothing weights with their sum, half-life and average age.",
  "State the ARIMA equivalences and the Slutsky–Yule result ρⱼ = (k−j)/k."],
 "prereq": [
  {"id": "p1", "name": "Weighted averages and geometric series",
   "why": "Exponential smoothing is a geometrically weighted average, and the weights summing to 1 is a geometric-series result."},
  {"id": "p2", "name": "Autocorrelation function",
   "why": "The Slutsky–Yule effect is a statement about what a filter does to the autocorrelations of its input."},
  {"id": "p3", "name": "Trend and differencing (topic 7.6)",
   "why": "The classical deterministic-trend view and the stochastic-trend view are different, and confusing them causes symmetric errors."},
  {"id": "p4", "name": "ARIMA models (topic 7.5)",
   "why": "Simple exponential smoothing is ARIMA(0,1,1) and Holt's method ARIMA(0,2,2) — the link the syllabus tests."}],
 "traps": [
  "A k-term moving average INDUCES ρⱼ = (k−j)/k in white noise — a smoothed cycle may be an artefact.",
  "A 2×12 filter has THIRTEEN terms, with unequal end weights of 1/24.",
  "Additive seasonal deviations sum to 0; multiplicative indices average to 1. Do not mix them.",
  "The normalisation step at the end of a decomposition is the one most often omitted.",
  "SES corresponds to θ = 1 − α, not θ = α.",
  "SES gives a FLAT forecast at every horizon — correct for a random walk, wrong for a trend.",
  "Seasonal has a known fixed period; cyclical does not. They are not interchangeable.",
  "Detrend before averaging by season, not the other way round."],
 "revision": {
  "sheet": [
   "FOUR COMPONENTS: trend, seasonal (known fixed period), cyclical (no fixed period), irregular.",
   "ADDITIVE yₜ = T+S+C+I when the seasonal swing is a constant SIZE; deviations sum to 0.",
   "MULTIPLICATIVE yₜ = T×S×C×I when it is a constant PROPORTION; indices average to 1.",
   "Logs convert multiplicative to additive: log(TSCI) = log T + log S + log C + log I.",
   "Odd-order moving average: simple average, already centred on an observation.",
   "EVEN order needs centring — the 2×k filter, with k+1 terms.",
   "2×12 weights: THIRTEEN terms, ends 1/24 = 0.041667, eleven inner 1/12 = 0.083333, sum 1.",
   "2×4 weights: (1/8, 1/4, 1/4, 1/4, 1/8), five terms, sum 1.",
   "The 2×k filter annihilates a season of period k exactly, since each k-term average spans one full cycle.",
   "DECOMPOSITION ORDER: trend by moving average → detrend → average by season → NORMALISE.",
   "SES: Ŝₜ = αyₜ + (1−α)Ŝₜ₋₁; error-correction form Ŝₜ = Ŝₜ₋₁ + αeₜ.",
   "Weight on yₜ₋ⱼ is α(1−α)ʲ, summing to exactly 1 (verified to 8 dp at α = 0.1, 0.3, 0.5).",
   "HALF-LIFE ln(0.5)/ln(1−α): 6.579 at α=0.1, 3.106 at 0.2, 1.943 at 0.3, 1.000 at 0.5.",
   "AVERAGE AGE (1−α)/α: 9.000 at α=0.1, 4.000 at 0.2, 2.333 at 0.3, 1.000 at 0.5.",
   "SES forecast is FLAT at every horizon. Holt adds a trend (parameter β); Holt–Winters a season (γ).",
   "EQUIVALENCES: SES ≡ ARIMA(0,1,1) with θ = 1 − α. Holt ≡ ARIMA(0,2,2).",
   "SLUTSKY–YULE: a simple k-term MA on white noise gives variance σ²/k and ρⱼ = (k−j)/k.",
   "So ρ₁ = 0.6667 at k=3, 0.8000 at k=5, 0.8571 at k=7, 0.9167 at k=12 — all verified.",
   "The output is an equal-weight MA(k−1) with a TRIANGULAR ACF cutting off at lag k−1.",
   "A smoothed series therefore LOOKS cyclical when the raw one was not. Test by filtering simulated noise.",
   "Also check the RAW ACF: a real cycle of period p shows near lag p and filtering cannot create it.",
   "A k-term filter's transfer function sin(kω/2)/(k sin(ω/2)) has zeros at ω = 2πj/k."],
  "cards": [
   ["Four components", "Trend, seasonal, cyclical, irregular"],
   ["Seasonal vs cyclical", "Known fixed period vs no fixed period"],
   ["Additive normalisation", "Deviations sum to 0"],
   ["Multiplicative normalisation", "Indices average to 1"],
   ["2×12 filter", "13 terms: 1/24, then eleven at 1/12"],
   ["2×4 filter", "(1/8, 1/4, 1/4, 1/4, 1/8)"],
   ["SES recursion", "Ŝₜ = αyₜ + (1−α)Ŝₜ₋₁"],
   ["Weight on yₜ₋ⱼ", "α(1−α)ʲ, summing to 1"],
   ["Half-life", "ln(0.5)/ln(1−α)"],
   ["Average age", "(1−α)/α"],
   ["SES ≡ which ARIMA?", "(0,1,1) with θ = 1 − α"],
   ["Slutsky–Yule", "MA(k) on noise gives ρⱼ = (k−j)/k"]],
  "tricks": [
   "Check that any filter's weights sum to 1 — it catches most arithmetic errors at once.",
   "For a 2×k filter, the term count is k+1, not k. Verify by summing the weights.",
   "Find the sum of the raw seasonal figures first; the normalisation follows in one step.",
   "α = 0.5 is the landmark: half-life 1, average age 1, like a three-term average.",
   "θ = 1 − α, so heavy smoothing (small α) means θ near the invertibility boundary.",
   "If a cycle appears only after smoothing, filter simulated noise before believing it."],
  "shortcuts": [
   "1/24 = 0.041667 and 1/12 = 0.083333, the 2×12 weights.",
   "ln(0.5) = −0.693147; ln(0.7) = −0.356675; ln(0.9) = −0.105361.",
   "(k−1)/k is 0.667, 0.750, 0.800, 0.857, 0.917 at k = 3, 4, 5, 7, 12."],
  "remember": [
   "Smoothing manufactures autocorrelation.",
   "θ = 1 − α.",
   "Normalise the seasonal figures."]},
 "howto": "Section 1 comes before any technique on purpose: the Slutsky–Yule effect is the one idea in this topic that changes how you read results, and meeting it first stops the methods from being learned as recipes. Section 3 then gives all three methods with their formulas, and section 4 works the two computations questions actually ask for — the exponential weights with their half-life and average age, and the centred moving-average weights. Section 6 and section 10 drill those plus the seasonal normalisation, which is the step most often skipped and most often worth marks. Section 7 explains exponential smoothing as discounted least squares and in error-correction form, which is what makes the Holt and Holt–Winters extensions follow naturally. The ARIMA equivalences in sections 3 and 8 are the link between the classical and modern halves of the syllabus and are directly examinable. If short of time, sections 1, 3 and 4 are the lesson. This topic deliberately does not repeat topic 7.6's trend- versus difference-stationarity, topic 7.5's unit-root testing, or topic 7.2's identification rule, though section 11 shows how each connects. The optional section derives the 2×k weights and shows why a filter of length k removes a season of period k exactly.",
 "refs": [
  {"title": "Forecasting: Principles and Practice, 3rd edition", "where": "Chapters 3, 7 and 8",
   "site": "Hyndman and Athanasopoulos", "url": "https://otexts.com/fpp3/",
   "type": "Free online textbook", "free": True, "checked": "2026-11-03",
   "why": "Decomposition, moving averages and the exponential smoothing family in full, with the ARIMA equivalences; freely available."},
  {"title": "Time Series Analysis: Forecasting and Control", "where": "Chapter 4 and Appendix",
   "site": "Box, Jenkins and Reinsel", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The ARIMA(0,1,1) equivalence of exponential smoothing, from the side that established it."},
  {"title": "Fundamentals of Applied Statistics", "where": "Chapter on time series",
   "site": "Gupta and Kapoor", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The classical decomposition and seasonal-index computations in the exact form Indian examinations set them."},
  {"title": "Time Series Analysis", "where": "Weeks on decomposition and smoothing",
   "site": "NPTEL / SWAYAM", "url": "https://archive.nptel.ac.in/courses/111104049",
   "type": "Video course", "free": True, "checked": "2026-11-03",
   "why": "Indian-syllabus treatment of moving averages and seasonal indices."}],
 "mastery": {
  "minQ": 10, "pass": 80, "draw": 10,
  "fmtMin": {"numeric": 70, "multi": 70},
  "diffMix": {"easy": 3, "moderate": 5, "hard": 2},
  "noHints": True, "retestDays": 7,
  "note": "Proposed platform settings, not an NTA rule. Overall 80%, with 70% floors on numerical and multi-statement items, answered without hints. Each paper is drawn to the mix below — 3 easy, 5 moderate, 2 hard — which models a NET-style paper; NTA publishes no official difficulty split."},
 "provenance": "Authored November 2026, the eighth lesson of the time-series module. No PYQ anchor of its own, but this is the classical pre-Box-Jenkins half of the syllabus topic and NET sets it regularly as seasonal-index and smoothing-weight computations. Scope was set against the lessons already built: topic 7.5 owns differencing and ARIMA orders, 7.6 owns trend- versus difference-stationarity, 7.2 owns identification, and this lesson owns the classical decomposition — the four components, the additive/multiplicative choice, moving-average trend estimation with the centring problem, seasonal indices, and exponential smoothing. Every figure was verified. The exponential weights α(1−α)ʲ sum to 1 to eight decimal places at α = 0.1, 0.3 and 0.5; the half-life ln(0.5)/ln(1−α) is 6.579, 1.943 and 1.000 at those values, and the average age (1−α)/α is 9.000, 2.333 and 1.000. The 2×4 centred moving average has weights (1/8, 1/4, 1/4, 1/4, 1/8) summing to 1, and the 2×12 filter has end weights 1/24 = 0.041667 and inner weights 1/12 = 0.083333 across thirteen terms. The Slutsky–Yule result was computed directly: a simple k-term moving average applied to white noise reduces the variance to σ²/k but induces ρ₁ = (k−1)/k, giving 0.6667 at k = 3, 0.8000 at k = 5 and 0.9167 at k = 12, with the output being an equal-weight MA(k−1) whose ACF is triangular, ρⱼ = (k−j)/k. That effect is placed first in the lesson rather than as a footnote, because it is the one idea here that changes how a reader interprets any smoothed series — and the lesson gives two concrete tests for an apparent cycle, filtering simulated noise and inspecting the raw ACF. The ARIMA equivalences are stated with the correct parameterisation, θ = 1 − α for simple exponential smoothing and ARIMA(0,2,2) for Holt's method; the sign of that relation is a deliberate trap in the pool, since θ = α is the natural wrong answer. Previous-year questions are stored separately and carry their exam cycle.",
 "scenes": S}

# ---------------------------------------------------------------- pool

def q(i, fmt, diff, stem, opts, ans, exp, **kw):
    d = {"id": "ts-t8-m-%02d" % i, "format": fmt, "topic": "timeseries-t8",
         "diff": diff, "stem": stem, "options": opts, "answer": ans, "explanation": exp}
    d.update(kw)
    return d

def verd(a, b, c, dd):
    return {"A": {"tf": a[0], "why": a[1]}, "B": {"tf": b[0], "why": b[1]},
            "C": {"tf": c[0], "why": c[1]}, "D": {"tf": dd[0], "why": dd[1]}}

I = []

# --- easy (6)
I.append(q(1, "single", "easy",
 "The four classical components of a time series are:",
 ["trend, seasonal, cyclical and irregular", "mean, variance, skewness and kurtosis",
  "level, slope, curvature and noise", "autoregressive, moving average, trend and season"],
 "A",
 "Seasonal has a KNOWN fixed period — twelve months, four quarters — while cyclical is a longer swing with no fixed period, typically several years. Trend and cycle are often hard to separate in practice and are combined into a single trend-cycle component."))

I.append(q(2, "single", "easy",
 "A multiplicative decomposition is preferred when:",
 ["the seasonal swing is a roughly constant proportion of the level",
  "the seasonal swing is a roughly constant size",
  "there is no trend", "the series is stationary"],
 "A",
 "If the swings widen as the series grows, the seasonal effect is proportional and the model should be multiplicative. Taking logarithms converts it to an additive one, which is usually the easiest route in practice."))

I.append(q(3, "numeric", "easy",
 "In simple exponential smoothing with parameter α, the weight on the observation j periods ago is:",
 ["α(1 − α)ʲ", "(1 − α)αʲ", "αʲ", "α/j"],
 "A",
 "Unrolling Ŝₜ = αyₜ + (1−α)Ŝₜ₋₁ gives weights α(1−α)ʲ, which form a geometric series summing to exactly 1 — verified to eight decimals at α = 0.1, 0.3 and 0.5.",
 check="At j = 0 the weight must be α, the weight on the current observation, which it is."))

I.append(q(4, "single", "easy",
 "Additive seasonal components should be normalised so that they:",
 ["sum to zero", "average to one", "sum to one", "are all positive"],
 "A",
 "Additive deviations redistribute the level without changing it, so they must sum to zero over a full cycle. It is the MULTIPLICATIVE indices that average to one, and mixing the two normalisations is a common error."))

I.append(q(5, "single", "easy",
 "A moving average of even order requires centring because:",
 ["the average falls between two time points", "the weights do not sum to one",
  "it removes the trend as well", "it cannot handle seasonality"],
 "A",
 "The average of twelve consecutive months belongs at the midpoint between the sixth and seventh, which is not an observation time. A second averaging of two consecutive such values places the result on a time point, giving the 2×k filter."))

I.append(q(6, "numeric", "easy",
 "The average age of the observations in simple exponential smoothing with parameter α is:",
 ["(1 − α)/α", "α/(1 − α)", "1/α", "α"],
 "A",
 "It is 9 at α = 0.1, 4 at α = 0.2, 2.333 at α = 0.3 and 1 at α = 0.5. It gives a feel for the smoothing: α = 0.1 behaves roughly like a nineteen-term moving average.",
 check="As α approaches 1 the average age must approach 0, since all the weight goes on the current observation — which this formula gives."))

# --- moderate (10)
I.append(q(7, "numeric", "moderate",
 "A simple five-term moving average is applied to a white-noise series. The lag-1 autocorrelation of the output is:",
 ["0.8", "0", "0.2", "1.0"],
 "A",
 "Consecutive five-term averages share four of their five terms, so ρ₁ = (k−1)/k = 4/5 = 0.8. This is the Slutsky–Yule effect: smoothing reduces the variance to σ²/5 but manufactures autocorrelation, and the smoothed series LOOKS cyclical when the raw one was not.",
 check="The output is an equal-weight MA(4) with triangular ACF 0.8, 0.6, 0.4, 0.2, then zero."))

I.append(q(8, "numeric", "moderate",
 "The weights of a 2×4 centred moving average are:",
 ["1/8, 1/4, 1/4, 1/4, 1/8", "1/4, 1/4, 1/4, 1/4",
  "1/5 each", "1/8, 1/8, 1/4, 1/4, 1/4"],
 "A",
 "Five terms in all. The two end observations appear in only one of the two four-term averages and so get half the inner weight: 1/(2×4) = 1/8 against 1/4. The sum is 0.125 + 0.250 + 0.250 + 0.250 + 0.125 = 1.",
 check="A trend filter's weights must sum to 1, so that it reproduces a constant series exactly."))

I.append(q(9, "single", "moderate",
 "Simple exponential smoothing with parameter α produces the same forecasts as:",
 ["ARIMA(0,1,1) with θ = 1 − α", "ARIMA(0,1,1) with θ = α",
  "ARIMA(1,0,0) with φ = α", "ARIMA(0,2,2) with θ = α"],
 "A",
 "The coefficient is 1 − α, not α — at α = 0.3 the equivalent MA coefficient is 0.7. This equivalence says exactly when the method is appropriate: the series should have a unit root and its first difference should be an MA(1). Holt's method corresponds to ARIMA(0,2,2)."))

I.append(q(10, "numeric", "moderate",
 "The half-life of the exponential smoothing weights at α = 0.3 is approximately:",
 ["1.94 periods", "3.33 periods", "0.70 periods", "2.33 periods"],
 "A",
 "Half-life = ln(0.5)/ln(1 − α) = (−0.693147)/(−0.356675) = 1.9434. Note this differs from the average age, which is (1−0.3)/0.3 = 2.333 — the two summaries answer different questions and are easy to confuse.",
 check="At α = 0.5 the half-life must be exactly 1, since the weight halves every period, and the formula gives ln(0.5)/ln(0.5) = 1."))

I.append(q(11, "numeric", "moderate",
 "A 2×12 centred moving average has how many terms, and what are its end weights?",
 ["13 terms, with end weights 1/24", "12 terms, with end weights 1/12",
  "13 terms, all weights 1/13", "12 terms, with end weights 1/24"],
 "A",
 "The filter spans thirteen observations: two ends at 1/24 = 0.041667 and eleven inner at 1/12 = 0.083333. The sum is 2(1/24) + 11(1/12) = 1/12 + 11/12 = 1.",
 check="Counting by the sum is the reliable way: equal weights of 1/13 would not annihilate a twelve-period season, which is the filter's purpose."))

I.append(q(12, "multi", "moderate",
 "Consider filters and smoothing.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true and is the Slutsky–Yule effect. B is true — a geometric series with ratio 1−α sums to α/α = 1. C is true: the model carries only a level. D is false — the coefficient is 1 − α, which is the trap in this topic.",
 statements=["A simple k-term moving average applied to white noise induces ρ₁ = (k−1)/k.",
             "The exponential smoothing weights sum to exactly 1.",
             "Simple exponential smoothing gives the same forecast at every horizon.",
             "Simple exponential smoothing with parameter α is ARIMA(0,1,1) with θ = α."],
 verdicts=verd(
  (True, "True. Consecutive averages share k−1 of their k terms, giving 0.6667 at k=3, 0.8 at k=5 and 0.9167 at k=12. The output is an equal-weight MA(k−1) with a triangular ACF."),
  (True, "True: Σα(1−α)ʲ = α/(1 − (1−α)) = 1, verified to eight decimals. This makes the smoothed value a genuine weighted average, returning c exactly for a constant series c."),
  (True, "True — the model has only a level, so ŷₜ₊ₖ = Ŝₜ for every k. That is correct for a random walk plus noise; a trending series needs Holt's method."),
  (False, "False. It is θ = 1 − α, so α = 0.3 corresponds to θ = 0.7. Note that a small α gives θ near 1, the invertibility boundary and the heavy-smoothing end of the range."))))

I.append(q(13, "numeric", "moderate",
 "Quarterly detrended values average 0.92, 1.05, 1.10 and 0.95. The normalised multiplicative seasonal index for the third quarter is approximately:",
 ["1.0945", "1.1000", "1.0500", "0.9154"],
 "A",
 "The four figures average (0.92 + 1.05 + 1.10 + 0.95)/4 = 1.005, so each is divided by 1.005. For the third quarter, 1.10/1.005 = 1.0945. Omitting this normalisation is the commonest error in a decomposition question.",
 check="The four normalised indices 0.9154, 1.0448, 1.0945, 0.9453 average to exactly 1."))

I.append(q(14, "single", "moderate",
 "An apparent multi-year cycle appears in a series only after a five-year moving average is applied. The soundest response is:",
 ["apply the same filter to simulated white noise and compare, and check the raw ACF",
  "report the cycle and project the next peak",
  "apply a longer moving average to confirm it",
  "conclude the series is non-stationary"],
 "A",
 "A five-term filter gives white noise a lag-1 autocorrelation of 0.8, which traced on a chart looks like smooth multi-year waves whose apparent period comes from the filter width. Filtering simulated noise settles whether the waves are real, and a genuine cycle of period p would also show in the RAW autocorrelations near lag p, which filtering can neither create nor remove. Applying a longer filter would make the artefact worse, not clearer."))

I.append(q(15, "single", "moderate",
 "In a classical decomposition, the correct order of operations is:",
 ["estimate the trend, detrend, average by season, then normalise",
  "average by season, normalise, then estimate the trend",
  "normalise, estimate the trend, then detrend",
  "estimate the trend and the season simultaneously"],
 "A",
 "The seasonal figures are obtained from the DETRENDED values, so the trend must come first. Averaging the raw values by season would confound the seasonal effect with whatever the trend was doing in those months. The normalisation comes last, once all the seasonal averages are in hand."))

I.append(q(16, "single", "moderate",
 "Holt's method extends simple exponential smoothing by:",
 ["adding a smoothed trend term, giving a linear rather than flat forecast",
  "adding a seasonal term", "using a moving average instead of exponential weights",
  "estimating α by maximum likelihood"],
 "A",
 "Holt adds a trend component with its own smoothing parameter β, so the k-step forecast becomes level plus k times slope rather than a constant. It corresponds to ARIMA(0,2,2). Adding a SEASONAL term as well, with parameter γ, gives Holt–Winters."))

# --- hard (4)
I.append(q(17, "multi", "hard",
 "Consider the properties of the centred moving-average filter.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true — the two end observations each appear in only one of the two k-term averages. B is true, and it is the reason for matching the filter length to the seasonal period. C is true: that transfer function has zeros at exactly the seasonal frequency and its harmonics. D is false — the filter spans k+1 observations, so a 2×12 filter has thirteen terms.",
 statements=["The end weights of a 2×k filter are half the inner weights.",
             "A 2×k filter annihilates a season of period k exactly, not approximately.",
             "A k-term average has transfer function sin(kω/2)/(k sin(ω/2)), with zeros at ω = 2πj/k.",
             "A 2×k centred filter spans exactly k observations."],
 verdicts=verd(
  (True, "True: each end observation is in only one of the two averages and so receives (1/2)(1/k) = 1/(2k), while each inner one is in both and receives 1/k. For k = 12 that is 1/24 against 1/12."),
  (True, "True, provided the seasonal component sums to zero over any k consecutive periods — which the additive normalisation guarantees. Each k-term average then contains exactly one full cycle, so the seasonal contribution is zero."),
  (True, "True, and it is the frequency-domain statement of the previous point: the annihilation is the filter having a zero at the seasonal frequency 2π/k and its harmonics. That is topic 7.7's language."),
  (False, "False — it spans k+1 observations, because the second averaging shifts the window by one. A 2×12 filter therefore has thirteen terms, not twelve, and summing the weights is the way to be sure."))))

I.append(q(18, "numeric", "hard",
 "A simple twelve-term moving average is applied to white noise of variance σ². The output variance and lag-1 autocorrelation are:",
 ["σ²/12 and 0.9167", "σ²/12 and 0", "σ² and 0.9167", "σ²/144 and 0.9167"],
 "A",
 "The variance of an average of twelve independent terms is σ²/12, and consecutive averages share eleven of their twelve terms, giving ρ₁ = 11/12 = 0.9167. A series with autocorrelation that high looks strongly cyclical, which is exactly the Slutsky–Yule warning.",
 check="The ACF is triangular: 11/12, 10/12, …, 1/12, then zero — an equal-weight MA(11)."))

I.append(q(19, "single", "hard",
 "The error-correction form of simple exponential smoothing is Ŝₜ = Ŝₜ₋₁ + αeₜ. This shows that the method:",
 ["adjusts the previous estimate by a fraction α of the error just made",
  "ignores the previous estimate entirely",
  "requires the whole data history at each step",
  "is equivalent to a simple moving average"],
 "A",
 "The method is an error-correction rule: a large α means it responds strongly to its own mistakes and so adapts quickly; α = 0 would mean learning nothing. This is also the form in which the method generalises, since Holt and Holt–Winters add further error-correction terms for trend and season."))

I.append(q(20, "single", "hard",
 "Why did exponential smoothing survive the arrival of the Box–Jenkins framework rather than being displaced by it?",
 ["because it is the optimal forecast for a specific ARIMA model, not an ad hoc rule",
  "because it is easier to compute",
  "because ARIMA models cannot handle seasonality",
  "because it makes no assumptions about the data"],
 "A",
 "Simple exponential smoothing gives exactly the ARIMA(0,1,1) forecast with θ = 1 − α, and Holt's method the ARIMA(0,2,2) forecast. So the classical recursions were already optimal for well-defined models, which is why they remained respectable rather than merely convenient. Computational cheapness mattered historically but is not the reason the methods are still taught."))

LET = "ABCD"
WANT = {"ts-t8-m-01": "C", "ts-t8-m-02": "B", "ts-t8-m-03": "D",
        "ts-t8-m-04": "C", "ts-t8-m-05": "B", "ts-t8-m-06": "D",
        "ts-t8-m-07": "C", "ts-t8-m-08": "B", "ts-t8-m-09": "D",
        "ts-t8-m-10": "C", "ts-t8-m-11": "B", "ts-t8-m-13": "D",
        "ts-t8-m-14": "C", "ts-t8-m-15": "B", "ts-t8-m-16": "D",
        "ts-t8-m-18": "C", "ts-t8-m-19": "B", "ts-t8-m-20": "D"}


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
 "moduleId": "timeseries", "topicId": "timeseries-t8", "source": "mastery",
 "label": "Components, moving averages and smoothing — mastery test (unseen)",
 "count": len(I), "items": I}

os.makedirs("seed", exist_ok=True)
with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(LES, f, ensure_ascii=False, indent=1)
with io.open(POOL, "w", encoding="utf-8") as f:
    json.dump(POOLD, f, ensure_ascii=False, indent=1)

print("wrote %s: %d scenes (%d core), estMin %d" % (OUT, len(S), len(CORE), LES["estMin"]))
print("wrote %s: %d items" % (POOL, len(I)))
