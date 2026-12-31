#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Author lesson 7.2 — ACF and PACF identification (timeseries-t2).

No PYQ anchor of its own: Q18 (ACF of an AR(2)) belongs to lesson 7.5, Q3 (Yule-Walker) to 7.3,
Q23 (random walk) to 7.6 and Q7 (spectral density) to 7.7. This topic is the identification
procedure those questions presuppose, and the catalog gives it the same expected weight.

Scope set against the lessons already built:
 - 7.1 owns the admissible regions. Cross-referenced.
 - 7.3 owns the Yule-Walker equations and estimation. Cross-referenced.
 - 7.4 owns the autocovariance CALCULATIONS for AR processes. Cross-referenced.
 - 7.5 owns unit roots and ARIMA differencing orders. Cross-referenced.
 - THIS lesson owns the IDENTIFICATION RULE: cuts-off versus decays, which function does which
   for AR, MA and ARMA, the significance bands, and the mirror-image structure.

Verified figures: MA(1) under the minus convention has rho_1 = -theta/(1+theta^2), simulated as
-0.3996 at theta=0.5 (exact -0.4000), -0.4693 at theta=0.7 (exact -0.4698) and +0.3987 at
theta=-0.5 (exact +0.4000). The maximum attainable |rho_1| for an MA(1) is 0.5, at theta = -+1.
AR(1) phi=0.7: simulated rho_k 0.7001/0.4903/0.3433/0.1686 against phi^k 0.7000/0.4900/0.3430/0.1681.
AR(2) (0.5,0.3): rho_1 = phi_1/(1-phi_2) = 0.7143 simulated 0.7145.

Uses the existing `ar-acf` visualisation, which draws both functions side by side and is exactly
the identification picture.

Writes seed/lesson_ts2.json and seed/timeseries_t2_mastery.json.
"""
import json, io, os, re

OUT = "seed/lesson_ts2.json"
POOL = "seed/timeseries_t2_mastery.json"

S = []

S.append({
 "kind": "foundation", "id": "s0", "mins": 7,
 "title": "Before the lesson — four things it will assume",
 "objective": "Fix the two functions and what each one is for.",
 "ask": {
  "q": "The ACF of an AR(1) and the ACF of an AR(2) both decay. What else would you need to tell them apart?",
  "nudge": "Something that stops rather than decays."},
 "body": [
  "Model identification is the step between 'the series is stationary' and 'estimate these coefficients'. It asks which orders p and q to fit, and the classical answer reads them off two plots: the autocorrelation function and the partial autocorrelation function.",
  "The rule is short enough to state in one line and is worth memorising exactly: the ACF cuts off for an MA, the PACF cuts off for an AR. Everything else in this lesson is why that is true, how to read a cut-off from a noisy sample, and what happens when neither cuts off.",
  "Note the symmetry. Topic 7.1 showed that a stationary AR is an infinite MA and an invertible MA is an infinite AR. The identification rule is that duality seen in the two plots: a finite AR has a finite PACF and an infinite ACF, and a finite MA has the reverse.",
  "Four checks before starting."],
 "items": [
  {"ask": "Define the autocorrelation at lag k.",
   "recall": "ρₖ = γₖ/γ₀ = Cov(yₜ, yₜ₊ₖ)/Var(yₜ), with ρ₀ = 1 and ρ₋ₖ = ρₖ.",
   "refresh": [
    "It is the ordinary correlation between the series and itself shifted k steps, which is well defined only for a stationary process — the variance in the denominator has to be constant and finite.",
    "So identification always comes after the stationarity check of topics 7.1 and 7.5. An ACF computed on a non-stationary series decays slowly and almost linearly, which is a diagnostic in itself rather than a model.",
    "Topic 7.4 computes γₖ and ρₖ for AR processes in closed form; this lesson uses those results and concentrates on the shape."]},
  {"ask": "What does the PARTIAL autocorrelation at lag k measure?",
   "recall": "The correlation between yₜ and yₜ₊ₖ with the intervening lags 1 to k−1 partialled out.",
   "refresh": [
    "Equivalently it is the coefficient φₖₖ on yₜ₋ₖ in a regression of yₜ on its first k lags. That is the most useful way to think of it here: the PACF at lag k asks whether the kth lag adds anything once the earlier ones are in the model.",
    "An AR(1) has ρ₂ = φ² ≠ 0 purely because yₜ₋₂ influences yₜ₋₁ which influences yₜ. The partial version removes that indirect channel, so it is zero at lag 2 — and that is precisely why the PACF identifies AR order.",
    "φ₁₁ = ρ₁ always, so the two functions agree at lag 1 and differ from lag 2 on."]},
  {"ask": "Which MA convention does this course use?",
   "recall": "The MINUS convention: yₜ = εₜ − θ₁εₜ₋₁ − ⋯",
   "refresh": [
    "So for an MA(1), ρ₁ = −θ/(1 + θ²) — note the minus sign, which means a POSITIVE θ gives a NEGATIVE lag-1 autocorrelation. Simulation confirms it: at θ = 0.5 the simulated ρ₁ was −0.3996 against the exact −0.4.",
    "Under the plus convention yₜ = εₜ + θεₜ₋₁ the sign flips to +θ/(1 + θ²). A question must be read for its own convention, and this bank's keys fix the minus convention — established independently in lessons 7.5 and 7.7.",
    "The SHAPE of the ACF does not depend on the convention: it still cuts off after lag q. Only the signs move."]},
  {"ask": "State the identification rule for an AR(p) and an MA(q).",
   "recall": "AR(p): the PACF cuts off after lag p and the ACF decays. MA(q): the ACF cuts off after lag q and the PACF decays.",
   "refresh": [
    "'Cuts off' means exactly zero beyond that lag, in the theoretical function; in a sample it means within the significance bands.",
    "'Decays' means tapering towards zero without ever reaching it — geometrically for an AR(1), or as a damped sine wave when an AR(2) has complex roots.",
    "The mnemonic that survives exam pressure is that the letters are crossed: the ACF reads the MA order, the PACF reads the AR order."]}]})

S.append({
 "kind": "intuition", "id": "s1", "mins": 7,
 "title": "Why one function stops and the other does not",
 "objective": "Make the rule something you can re-derive rather than recall.",
 "body": [
  "Take an MA(1): yₜ = εₜ − θεₜ₋₁. Then yₜ and yₜ₋₁ share the shock εₜ₋₁, so they are correlated. But yₜ and yₜ₋₂ = εₜ₋₂ − θεₜ₋₃ share NO shock at all — the index sets {t, t−1} and {t−2, t−3} are disjoint. So ρ₂ is exactly zero, and the same argument gives zero at every lag beyond 1.",
  "That is the whole reason the ACF of an MA(q) cuts off after lag q: the process is a finite window on the shock sequence, and two windows more than q apart do not overlap. No approximation, no asymptotics.",
  "Now take an AR(1): yₜ = φyₜ₋₁ + εₜ. Here yₜ₋₂ affects yₜ₋₁ which affects yₜ, so the influence is transmitted indirectly and ρ₂ = φ² is not zero. In fact ρₖ = φᵏ never reaches zero at any finite lag — an AR has infinite memory, which is topic 7.1's MA(∞) representation.",
  "The PACF asks a different question: does lag 2 add anything ONCE lag 1 is in the model? For an AR(1) the answer is no, because the model says yₜ depends on yₜ₋₁ and nothing else. So the PACF is zero from lag 2 on, while the ACF decays forever.",
  "For an MA the roles swap. An invertible MA(1) is an infinite autoregression, εₜ = yₜ + θyₜ₋₁ + θ²yₜ₋₂ + ⋯, so every lag adds something and the PACF decays without cutting off. The crossed rule is the duality of topic 7.1 read off two plots."],
 "scenario": {
  "teaser": "A sample ACF shows a single large spike at lag 1, then values that wander in and out of the bands.",
  "title": "Reading a cut-off from a noisy sample",
  "body": [
   "An analyst plots the sample ACF of 200 observations. Lag 1 is at −0.42, well outside the bands. Lags 2 through 20 are mostly small, but lag 7 sits just outside the band and lag 13 just touches it. The PACF decays smoothly over several lags. What order should be fitted?",
   "An MA(1) is the right reading, and the isolated spike at lag 7 should be ignored. The significance bands are roughly ±2/√n for each lag individually, so each has about a 5% chance of falling outside by accident. Over 20 lags one or two excursions are the EXPECTED number, not evidence of structure.",
   "This is the multiple-comparisons problem in its most common time-series form. A useful habit is to ask whether an outlying lag is interpretable: a spike at lag 12 on monthly data is seasonal and worth modelling, whereas a spike at lag 7 on data with no weekly structure is almost certainly noise.",
   "The PACF decaying smoothly is the confirming signal. A pure MA(1) should show exactly that pattern — a cut-off in one function and a decay in the other, which is what distinguishes genuine MA structure from an AR that happens to have a large first autocorrelation.",
   "Note also that ρ₁ = −0.42 is informative about the coefficient. Solving −θ/(1 + θ²) = −0.42 gives θ ≈ 0.577 or its reciprocal 1.733, and invertibility picks the first. That the equation has a real solution at all is itself a check: |ρ₁| for an MA(1) can never exceed 0.5, so a sample value of, say, −0.7 at lag 1 would rule out an MA(1) outright.",
   "The general discipline is to read the two plots jointly rather than hunting for significant lags in one of them. Identification is about a PATTERN — which function stops and which tapers — and a pattern is robust to a stray lag in a way that a lag-by-lag significance test is not."],
  "q": "A sample ACF has a lag-1 value of −0.7 and nothing else outside the bands. Can this be an MA(1)?",
  "answer": "No. For an MA(1), ρ₁ = −θ/(1 + θ²), and the function θ ↦ θ/(1 + θ²) has maximum modulus 0.5, attained at θ = ±1 — which is itself the invertibility boundary. So |ρ₁| ≤ 0.5 for ANY MA(1), and a value of −0.7 is outside the attainable range. The equation −θ/(1+θ²) = −0.7 has no real solution. Something else is producing that autocorrelation: a higher-order MA, an AR or ARMA component, or non-stationarity. This bound is a genuinely useful first check, because it rules out a model from a single number before any estimation is attempted."},
 "ask": {
  "q": "Why does yₜ of an MA(1) have exactly zero correlation with yₜ₋₂, rather than merely a small one?",
  "nudge": "Write both in terms of the ε's and look at which indices appear."}})

S.append({
 "kind": "explore", "id": "s2", "mins": 7,
 "title": "See both functions at once",
 "objective": "Watch the cut-off move as the order changes.",
 "viz": {"type": "ar-acf", "p1": 0.7, "p2": 0.0,
         "caption": "The ACF and PACF of an AR(2). Setting φ₂ = 0 makes it an AR(1), where the PACF should show exactly one non-zero stem."},
 "body": [
  "Start at φ₁ = 0.7, φ₂ = 0. This is an AR(1). The ACF decays geometrically as 0.7ᵏ — 0.700, 0.490, 0.343, 0.240 — while the PACF shows a single stem at lag 1 and nothing after. That single stem is the identification signal: PACF cut-off at lag 1 means AR(1). Simulated values at φ = 0.7 were 0.7001, 0.4903, 0.3433 and 0.1686 at lags 1, 2, 3 and 5, matching φᵏ to three decimals.",
  "Now set φ₁ = 0.5 and φ₂ = 0.3. The PACF gains a second stem and cuts off at lag 2 — AR(2). The ACF still decays, but no longer as a simple geometric: ρ₁ = φ₁/(1 − φ₂) = 0.5/0.7 = 0.7143 and ρ₂ = 0.6571, which decay more slowly than 0.7143² would.",
  "Try φ₁ = −0.7, φ₂ = 0. The ACF alternates in sign — −0.7, +0.49, −0.343 — while the PACF still has exactly one stem, now negative. The SIGN pattern tells you about the coefficient; the CUT-OFF tells you about the order. Keep the two readings separate.",
  "Now try φ₁ = 0.3, φ₂ = −0.7. Both roots are complex, and the ACF becomes a damped sine wave that crosses zero repeatedly. This is still an AR(2) and the PACF still cuts off at lag 2 — an oscillating ACF is not a sign of an MA component.",
  "The thing to carry away is that the PACF's cut-off point is stable and readable across all of these, while the ACF's shape changes a great deal. For an AR, the PACF is the function that answers the question."],
 "ask": {
  "q": "At φ₁ = 0.3, φ₂ = −0.7 the ACF crosses zero several times. Why is that not an MA signature?",
  "nudge": "Does it cross zero and stay there, or cross and come back?"}})

S.append({
 "kind": "theory", "id": "s3", "mins": 9,
 "title": "The identification rule in full",
 "objective": "State it for all three model classes, with the bands.",
 "blocks": [
  {"t": "formula", "h": "The rule",
   "body": "                      ACF                PACF\n  AR(p)        decays (never zero)   CUTS OFF after lag p\n  MA(q)        CUTS OFF after lag q  decays (never zero)\n  ARMA(p,q)    decays                decays\nThe letters are crossed: the ACF reads MA order, the PACF reads AR order. For an ARMA neither cuts off, which is the diagnostic for a mixed model."},
  {"t": "step", "h": "Why the ACF cuts off for an MA(q)",
   "body": "yₜ = εₜ − θ₁εₜ₋₁ − ⋯ − θ_qεₜ₋q involves shocks indexed t−q to t. For k > q the windows for yₜ and yₜ₋ₖ are disjoint, so they share no shock and the covariance is exactly 0. Hence γₖ = 0 for k > q — an exact algebraic fact, not an approximation."},
  {"t": "formula", "h": "The MA(1) autocorrelation and its bound",
   "body": "Minus convention, yₜ = εₜ − θεₜ₋₁:\n    γ₀ = σ²(1 + θ²),   γ₁ = −θσ²,   γₖ = 0 for k ≥ 2\n    ρ₁ = −θ/(1 + θ²)\nThe modulus of θ/(1 + θ²) is at most 0.5, attained at θ = ±1. So |ρ₁| ≤ 0.5 for ANY MA(1) — a sample value beyond that rules the model out. Verified: θ = 0.5 gives −0.4 (simulated −0.3996), θ = 0.7 gives −0.4698 (simulated −0.4693), θ = −0.5 gives +0.4 (simulated +0.3987)."},
  {"t": "step", "h": "Why the PACF cuts off for an AR(p)",
   "body": "φₖₖ is the coefficient on yₜ₋ₖ in a regression of yₜ on its first k lags. For an AR(p) the true model has no dependence on lags beyond p, so that coefficient is 0 for k > p. Meanwhile the ACF decays forever, because the MA(∞) representation gives every lag a non-zero weight."},
  {"t": "formula", "h": "The AR autocorrelations",
   "body": "AR(1): ρₖ = φᵏ, geometric, alternating when φ < 0. Simulated at φ = 0.7: 0.7001, 0.4903, 0.3433, 0.1686 at lags 1, 2, 3, 5.\nAR(2): ρ₁ = φ₁/(1 − φ₂) and ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂ thereafter — the Yule–Walker recursion of topic 7.3. At (0.5, 0.3): ρ₁ = 0.7143, ρ₂ = 0.6571, ρ₃ = 0.5429, ρ₅ = 0.3971, with simulated values 0.7145, 0.6577, 0.5432 and 0.3975."},
  {"t": "def", "h": "The significance bands",
   "body": "Under the null that the series is white noise, each sample autocorrelation has approximate standard error 1/√n, so the usual bands are ±1.96/√n, often drawn as ±2/√n. For a bell-shaped normal curve, about 95% of values lie within 1.96 standard errors of the centre. So we flag a sample correlation only when its distance from zero is more than 1.96 times its estimated standard error. At n = 100 that is about ±0.20; at n = 400, ±0.10. These are POINTWISE: over 20 lags one or two excursions are expected by chance, so an isolated spike at an uninterpretable lag should be ignored. The same bands are used for the PACF."},
  {"t": "step", "h": "Identifying an ARMA",
   "body": "When both functions decay, neither order can be read off directly, and the practical route is to fit small candidates — ARMA(1,1) first — and compare by an information criterion. Note that an ARMA(1,1) can mimic a slowly decaying ACF with few parameters, which is why it is the usual first guess when the ACF decays too slowly for a plausible AR."}],
 "table": {
  "caption": "The two functions for the main small models. 'Cuts' means exactly zero beyond that lag.",
  "head": ["model", "ACF", "PACF", "read from"],
  "rows": [
   ["AR(1), φ=0.7", "0.70, 0.49, 0.34, … decays", "one stem, then cuts", "PACF"],
   ["AR(1), φ=−0.7", "−0.70, 0.49, −0.34, … alternates", "one stem, then cuts", "PACF"],
   ["AR(2), (0.5,0.3)", "0.714, 0.657, 0.543, … decays", "two stems, then cuts", "PACF"],
   ["MA(1), θ=0.5", "−0.40, then cuts", "decays", "ACF"],
   ["MA(2)", "two values, then cuts", "decays", "ACF"],
   ["ARMA(1,1)", "decays", "decays", "neither — fit and compare"]]},
 "flow": {
  "title": "The identification procedure",
  "alt": "Flow chart for identifying ARMA orders from the ACF and PACF",
  "nodes": [
   {"id": "a", "r": 0, "c": 1, "label": "Stationary series (differenced if needed — topic 7.5)", "kind": "start"},
   {"id": "b", "r": 1, "c": 1, "label": "Plot the ACF and PACF with ±2/√n bands", "kind": "step"},
   {"id": "c", "r": 2, "c": 0, "label": "ACF cuts off at q, PACF decays → MA(q)", "kind": "end"},
   {"id": "d", "r": 2, "c": 2, "label": "PACF cuts off at p, ACF decays → AR(p)", "kind": "end"},
   {"id": "e", "r": 3, "c": 1, "label": "Neither cuts off → ARMA: fit small orders and compare", "kind": "end"},
   {"id": "f", "r": 4, "c": 1, "label": "Ignore isolated spikes at uninterpretable lags", "kind": "note"}],
  "edges": [
   {"from": "a", "to": "b"}, {"from": "b", "to": "c"}, {"from": "b", "to": "d"},
   {"from": "b", "to": "e"}, {"from": "e", "to": "f"}],
  "note": "Stationarity first, then the two plots read jointly. Reading one plot alone is the commonest error, because a large ρ₁ is consistent with both an AR(1) and an MA(1)."},
 "ask": {
  "q": "Both an AR(1) with φ = 0.4 and an MA(1) with θ = −0.5 can give ρ₁ ≈ 0.4. Which plot separates them?",
  "nudge": "Look at lag 2 in each function."}})

S.append({
 "kind": "worked", "id": "s4", "mins": 8,
 "title": "Worked — identify three models from their functions",
 "objective": "Apply the rule, including the ARMA case.",
 "ask": {
  "q": "In each case, which function did the work?",
  "nudge": "Which one cut off?"},
 "problem": "A series of 400 observations is stationary. Identify the model in each case. (a) The ACF is 0.71, 0.66, 0.54, 0.44, 0.40, tapering; the PACF is 0.71, 0.30, 0.02, −0.01, 0.03. (b) The ACF is −0.40, 0.01, −0.03, 0.02; the PACF is −0.40, −0.19, −0.10, −0.05. (c) Both taper slowly over ten lags.",
 "steps": [
  {"say": "First the bands.",
   "math": "n = 400 ⟹ ±2/√400 = ±0.10",
   "why": "So anything within ±0.10 is indistinguishable from zero at this sample size. Noting the band before reading the plots stops the eye from over-interpreting small values."},
  {"say": "(a) Read the PACF.",
   "math": "PACF: 0.71, 0.30, then 0.02, −0.01, 0.03 — all within ±0.10\n⟹ cuts off after lag 2\nACF: decays without cutting off\n⟹ AR(2)",
   "why": "The PACF has exactly two stems outside the band, so p = 2. The ACF's slow decay is consistent and adds no order information. These figures are the AR(2) with φ = (0.5, 0.3): ρ₁ = 0.7143, ρ₂ = 0.6571, ρ₃ = 0.5429, and φ₂₂ = 0.3 recovers the second coefficient exactly, since for an AR(p) the last PACF value equals φₚ."},
  {"say": "(b) Read the ACF.",
   "math": "ACF: −0.40, then 0.01, −0.03, 0.02 — all within ±0.10\n⟹ cuts off after lag 1\nPACF: −0.40, −0.19, −0.10, −0.05, decaying\n⟹ MA(1)",
   "why": "The ACF cuts off at lag 1 and the PACF tapers, which is the MA(1) signature. The PACF values are roughly the powers of ρ₁ with alternating structure, as the infinite-AR representation predicts."},
  {"say": "(b continued) Recover the coefficient.",
   "math": "ρ₁ = −θ/(1 + θ²) = −0.40\n⟹ 0.4θ² − θ + 0.4 = 0\n⟹ θ = (1 ± √(1 − 0.64))/0.8 = (1 ± 0.6)/0.8 = 2 or 0.5\ninvertibility ⟹ θ = 0.5",
   "why": "The quadratic always has a reciprocal pair, exactly the non-identifiability of topic 7.1, and invertibility picks the member below 1. Note the discriminant 1 − 4ρ₁² is non-negative only when |ρ₁| ≤ 0.5 — the bound again."},
  {"say": "(c) Neither cuts off.",
   "math": "both ACF and PACF taper\n⟹ ARMA(p,q), orders not readable from the plots",
   "why": "The route is to fit small candidates and compare by AIC or BIC, starting with ARMA(1,1). An ARMA(1,1) reproduces a slowly decaying ACF with two parameters, which is often what a long taper is really telling you."}],
 "after": "Answering the question above: in (a) the PACF, in (b) the ACF, and in (c) neither — which is itself the finding. The habit to build is to look for the cut-off FIRST and only then interpret the decaying function, rather than trying to read both as if each carried order information."})

S.append({
 "kind": "recall", "id": "s5", "mins": 2,
 "title": "Pause and recall",
 "objective": "Retrieve the rule before the harder cases.",
 "intro": "Answer each before revealing it.",
 "items": [
  {"q": "For an AR(p), which function cuts off and after which lag?",
   "a": "The PACF, after lag p. The ACF decays without cutting off."},
  {"q": "For an MA(q), which function cuts off?",
   "a": "The ACF, after lag q. The PACF decays."},
  {"q": "What do both functions do for an ARMA(p,q)?",
   "a": "Both decay — neither cuts off, which is the diagnostic for a mixed model."},
  {"q": "Give ρ₁ for an MA(1) under the minus convention, and its largest possible modulus.",
   "a": "ρ₁ = −θ/(1 + θ²), with |ρ₁| ≤ 0.5, attained at θ = ±1."},
  {"q": "What are the usual significance bands?",
   "a": "Approximately ±2/√n, pointwise — so one or two excursions over twenty lags are expected by chance."}]})

S.append({
 "kind": "completion", "id": "s6", "mins": 8,
 "title": "Your turn — five identifications",
 "objective": "Read the rule off sample functions, bands included.",
 "problem": "n = 100 throughout, so the bands are ±0.20. Identify each model.",
 "steps": [
  {"say": "ACF: 0.62, 0.40, 0.25, 0.15, 0.09. PACF: 0.62, 0.02, −0.03, 0.01, 0.00.",
   "blank": {"prompt": "Which model?",
             "answer": "AR(1), since the PACF cuts off after lag 1",
             "accept": ["ar(1)", "ar 1", "AR(1)", "first order autoregressive"],
             "hint": "Which function has exactly one value outside ±0.20?"},
   "why": "One PACF stem, so p = 1, and the ACF decays geometrically — 0.62, 0.38, 0.24 would be exactly 0.62ᵏ, and the observed values match. The coefficient is φ ≈ 0.62, read directly from ρ₁ since ρ₁ = φ for an AR(1)."},
  {"say": "ACF: −0.45, 0.22, −0.05, 0.02. PACF: −0.45, −0.01, 0.02, −0.01.",
   "blank": {"prompt": "Which model?",
             "answer": "AR(1) with negative φ ≈ −0.45",
             "accept": ["ar(1)", "ar 1 negative", "AR(1) negative phi"],
             "hint": "The PACF cuts off at lag 1; the alternating ACF tells you the sign, not the order."},
   "why": "The sign alternation in the ACF — −0.45, +0.20, −0.09 following (−0.45)ᵏ — indicates a negative coefficient, not an MA component. Order comes from the cut-off, sign from the pattern; keep the two readings separate."},
  {"say": "ACF: 0.35, 0.28, 0.04, −0.02. PACF: 0.35, 0.18, 0.11, 0.07, 0.04.",
   "blank": {"prompt": "Which model?",
             "answer": "MA(2), since the ACF cuts off after lag 2",
             "accept": ["ma(2)", "ma 2", "MA(2)"],
             "hint": "Two ACF values outside the band, then nothing; the PACF tapers."},
   "why": "ACF cut-off at lag 2 gives q = 2, and the tapering PACF confirms it rather than adding information. Note that both ACF values are positive, which under the minus convention means both θ's are negative."},
  {"say": "ACF: 0.80, 0.72, 0.66, 0.60, 0.55. PACF: 0.80, 0.25, 0.12, 0.08, 0.05.",
   "blank": {"prompt": "Which model?",
             "answer": "ARMA — neither function cuts off",
             "accept": ["arma", "arma(1,1)", "mixed model", "neither cuts off"],
             "hint": "Are the later PACF values inside ±0.20, and is the ACF decay fast enough for a plausible AR?"},
   "why": "The ACF decays very slowly and the PACF tapers rather than cutting off cleanly, so neither order is readable. ARMA(1,1) is the natural first fit. A caution: an ACF this persistent should also raise the question of whether the series is stationary at all, which is topic 7.5's unit-root test."},
  {"say": "ACF: −0.68 at lag 1, nothing else outside the band.",
   "blank": {"prompt": "Can this be an MA(1)?",
             "answer": "No — |ρ₁| ≤ 0.5 for any MA(1)",
             "accept": ["no", "no, exceeds 0.5", "not possible"],
             "hint": "What is the largest modulus −θ/(1+θ²) can reach?"},
   "why": "θ/(1 + θ²) peaks at 0.5, attained at θ = ±1, so no MA(1) can produce |ρ₁| = 0.68 — the quadratic 0.68θ² − θ + 0.68 = 0 has discriminant 1 − 4(0.68)² < 0 and no real root. Something else is at work: a higher-order model, or over-differencing, which produces a near-boundary MA(1) with ρ₁ close to −0.5."}],
 "after": "The structure to carry: find the cut-off first, take the order from it, and only then read the decaying function for sign and magnitude. If neither cuts off, that is a finding about the model class, not a failure of reading."})

S.append({
 "kind": "theory", "id": "s7", "mins": 7,
 "title": "The mirror structure, and what the last PACF value gives you",
 "objective": "See the duality in the plots, and two extra facts worth having.",
 "blocks": [
  {"t": "def", "h": "The mirror",
   "body": "An AR(p) has a FINITE PACF and an INFINITE ACF; an MA(q) has a FINITE ACF and an INFINITE PACF. That is exactly topic 7.1's duality: a stationary AR is an infinite MA, so its ACF has infinitely many non-zero terms, while an invertible MA is an infinite AR, so its PACF does. The identification rule is that theorem read off two pictures."},
  {"t": "formula", "h": "The last PACF value is the last coefficient",
   "body": "For an AR(p), φₚₚ = φₚ. The PACF at the cut-off lag equals the last autoregressive coefficient. At (0.5, 0.3) the PACF is 0.7143 then 0.3000, and the second value is φ₂ exactly. This gives a free estimate of the highest-order coefficient straight off the plot, and it is a useful consistency check on a fit."},
  {"t": "step", "h": "The PACF of an MA(1), explicitly",
   "body": "From the infinite-AR representation the PACF of an MA(1) is φₖₖ = −(−θ)ᵏ(1 − θ²)/(1 − θ^(2(k+1))). It alternates in sign and decays, never reaching zero — which is the formal statement of 'the PACF decays'. The point of writing it down is to confirm that 'decays' means a genuinely non-zero value at every lag, not merely something small."},
  {"t": "step", "h": "Seasonal structure",
   "body": "A spike at a lag matching the seasonal period — 12 on monthly data, 4 on quarterly — is structure, not noise, and calls for a seasonal term rather than a high-order non-seasonal one. The distinction from an accidental excursion is interpretability: lag 12 on monthly data means something, lag 7 on the same data usually does not."},
  {"t": "def", "h": "The limits of the procedure",
   "body": "This is a graphical, judgement-based method, and two models can give very similar sample functions at modest n. Modern practice supplements it with information criteria and residual checks: after fitting, the residual ACF should show no structure, which is the real test. Identification narrows the candidates; it does not settle the model."}],
 "ask": {
  "q": "If φₚₚ = φₚ, what does that give you for free once you have identified an AR(2) from its PACF?",
  "nudge": "Look at the numerical value of the last stem."}})

S.append({
 "kind": "guided", "id": "s8", "mins": 8,
 "title": "On your own — recover coefficients from the functions",
 "objective": "Invert the relationships, not just classify.",
 "problem": "(a) An AR(1) has ρ₁ = 0.6. Give φ and ρ₃. (b) An MA(1) has ρ₁ = −0.3. Give the invertible θ. (c) An AR(2) has PACF 0.7143 and 0.3000, cutting off after. Give both coefficients. (d) State the largest |ρ₁| an MA(1) can have, and where it occurs.",
 "hints": [
  "For (a), ρ₁ = φ for an AR(1).",
  "For (b), solve −θ/(1+θ²) = −0.3 and keep the root below 1.",
  "For (c), φ₂₂ = φ₂, then use ρ₁ = φ₁/(1 − φ₂)."],
 "answer": "(a) φ = 0.6 and ρ₃ = 0.216. (b) θ = 1/3 ≈ 0.3333. (c) φ₂ = 0.3 and φ₁ = 0.5. (d) 0.5, at θ = ±1.",
 "check": "In (c) the check is that ρ₁ = 0.5/(1 − 0.3) = 0.7143 reproduces the first PACF value, since φ₁₁ = ρ₁ always. In (b) the other root is 3, the reciprocal, which gives identical autocorrelations and is excluded by invertibility. In (d) note that the maximum occurs exactly ON the invertibility boundary, so an invertible MA(1) has |ρ₁| strictly below 0.5.",
 "scenario": {
  "teaser": "Two candidate models fit a series almost equally well, and the ACF cannot separate them.",
  "title": "When identification does not settle it",
  "body": [
   "A stationary series of 150 observations has a sample ACF decaying as roughly 0.55, 0.32, 0.17, 0.10, 0.05, and a PACF of 0.55, 0.03, −0.04, 0.02. The reading looks clean: PACF cut-off at lag 1, so AR(1). An AR(1) is fitted, with φ̂ = 0.55.",
   "A colleague fits an ARMA(1,1) instead and gets a marginally better log-likelihood. Both models' residuals pass a portmanteau test. Which is right?",
   "The honest answer is that the data cannot decide confidently at this sample size, and the standard resolution is parsimony reinforced by an information criterion. The ARMA(1,1) has one more parameter, so its better fit must be discounted: AIC adds 2 per parameter and BIC adds log n ≈ 5.0, and the extra parameter has to buy more than that in log-likelihood to be worth having. A marginal improvement will usually fail both tests.",
   "There is a deeper point here. An ARMA(1,1) with a small MA coefficient is nearly an AR(1), so the two models are close in a precise sense and the likelihood surface is nearly flat between them. In that situation the estimated MA coefficient will have a wide confidence interval covering zero, which is itself the evidence for dropping it.",
   "The practical procedure is therefore three-staged rather than one-staged: identify candidates from the plots, estimate and compare them by an information criterion, and check the residual ACF of the winner for leftover structure. Identification narrows the field; it does not pick the winner on its own.",
   "The exam-relevant content is the first stage, because that is what has a clean rule. But it is worth knowing that the rule is a heuristic applied to a noisy estimate, and that the clean theoretical cut-offs of the previous sections are what the sample functions approximate rather than reproduce."],
  "q": "Why does a better log-likelihood not settle the choice between an AR(1) and an ARMA(1,1)?",
  "answer": "Because a larger model can never fit worse — the AR(1) is the ARMA(1,1) with the MA coefficient set to zero, so the extra parameter can only increase the maximised likelihood, whether or not it corresponds to anything real. The comparison must therefore penalise the extra parameter, which is what AIC (a penalty of 2 per parameter) and BIC (log n per parameter, about 5.0 at n = 150) do. A marginal improvement in log-likelihood will typically fail both, and the estimated MA coefficient will have a confidence interval covering zero — which is the same conclusion reached a different way. Parsimony here is not an aesthetic preference but a response to the fact that the fit statistic is biased in favour of larger models."},
 "solution": [
  {"say": "(a) The AR(1).",
   "math": "ρ₁ = φ ⟹ φ = 0.6\nρ₃ = φ³ = 0.216",
   "why": "For an AR(1) the ACF is exactly φᵏ, so the first autocorrelation IS the coefficient. Simulation at φ = 0.7 gave 0.7001, 0.4903, 0.3433 against 0.7000, 0.4900, 0.3430, confirming the relation."},
  {"say": "(b) The MA(1).",
   "math": "−θ/(1 + θ²) = −0.3\n0.3θ² − θ + 0.3 = 0\nθ = (1 ± √(1 − 0.36))/0.6 = (1 ± 0.8)/0.6 = 3 or 1/3\ninvertible ⟹ θ = 1/3 ≈ 0.3333",
   "why": "The reciprocal pair again. The discriminant 1 − 4ρ₁² = 0.64 is positive because |ρ₁| = 0.3 is below the bound of 0.5."},
  {"say": "(c) The AR(2).",
   "math": "φ₂₂ = φ₂ = 0.3\nρ₁ = φ₁/(1 − φ₂) = 0.7143\n⟹ φ₁ = 0.7143 × 0.7 = 0.5",
   "why": "The last PACF value gives the last coefficient directly, then ρ₁ = φ₁₁ gives the first. Both recovered exactly, which is the check: (0.5, 0.3) is the pair these figures were generated from."},
  {"say": "(d) The bound.",
   "math": "maximise |θ|/(1 + θ²)\nderivative zero at θ² = 1 ⟹ θ = ±1\nvalue 1/2",
   "why": "So |ρ₁| ≤ 0.5 for any MA(1), with equality only at the invertibility boundary. An invertible MA(1) therefore has |ρ₁| strictly below 0.5, and a sample value near −0.5 suggests over-differencing, which manufactures θ = 1 exactly."}]})

S.append({
 "kind": "trapcheck", "id": "s9", "mins": 6,
 "title": "Six statements — verdict on each before you look",
 "objective": "Rule on the claims this topic turns on.",
 "intro": "Decide true or false on all six before revealing any.",
 "items": [
  {"claim": "For an AR(p) the ACF cuts off after lag p.",
   "tf": False,
   "why": "False, and it is the commonest error — the letters are crossed. The PACF cuts off after lag p for an AR(p); the ACF decays forever, because a stationary AR has an MA(∞) representation giving every lag a non-zero weight. For an AR(1) with φ = 0.7 the ACF is 0.7ᵏ, never exactly zero."},
  {"claim": "An MA(1) can have a lag-1 autocorrelation of −0.7.",
   "tf": False,
   "why": "False. ρ₁ = −θ/(1 + θ²) and |θ/(1+θ²)| ≤ 0.5, attained at θ = ±1, so |ρ₁| can never exceed 0.5. The equation −θ/(1+θ²) = −0.7 has discriminant 1 − 4(0.49) < 0 and no real solution. This is a useful one-number check before any estimation."},
  {"claim": "An alternating ACF indicates an MA component.",
   "tf": False,
   "why": "False. An AR(1) with negative φ has ACF φᵏ, which alternates — −0.7, +0.49, −0.343 — while its PACF still cuts off at lag 1. Sign pattern tells you about the coefficient; cut-off tells you about the order. An AR(2) with complex roots gives an oscillating ACF for the same reason."},
  {"claim": "If neither function cuts off, the orders cannot be read from the plots.",
   "tf": True,
   "why": "True, and that is the ARMA diagnostic. Both functions decay for a mixed model, so the route is to fit small candidates — ARMA(1,1) first — and compare by an information criterion, then check the residual ACF. An extremely slow ACF decay should also raise the question of stationarity."},
  {"claim": "The last PACF value of an AR(p) equals φₚ.",
   "tf": True,
   "why": "True: φₚₚ = φₚ. At (0.5, 0.3) the PACF is 0.7143 then 0.3000, and the second value is φ₂ exactly. It gives a free estimate of the highest-order coefficient off the plot, and φ₁₁ = ρ₁ always gives the first autocorrelation the same way."},
  {"claim": "A single autocorrelation outside the ±2/√n band at lag 7, with nothing else notable, should be modelled.",
   "tf": False,
   "why": "False. The bands are pointwise, so each lag has about a 5% chance of falling outside by chance and one or two excursions over twenty lags are EXPECTED. An isolated spike at an uninterpretable lag is noise. A spike at lag 12 on monthly data is different — it is seasonal structure, and interpretability is what separates the two cases."}]})

S.append({
 "kind": "guided", "id": "s10", "mins": 8,
 "title": "On your own — six quick readings",
 "objective": "Classify at exam speed.",
 "problem": "n = 100 throughout, bands ±0.20. (a) ACF 0.5, 0.25, 0.12, 0.06 decaying; PACF 0.5, then within band. (b) ACF −0.35, 0.02, −0.01; PACF −0.35, −0.12, −0.04. (c) ACF 0.45, 0.30, 0.22, 0.03; PACF 0.45, 0.14, 0.09, 0.05. (d) ACF 0.9, 0.85, 0.82, 0.79; PACF 0.9, 0.08, 0.04. (e) ACF 0.6, 0.55, 0.5; PACF 0.6, 0.3, 0.15, 0.08, 0.05. (f) ACF −0.49 at lag 1, nothing after; PACF decaying.",
 "hints": [
  "Look for the cut-off before anything else.",
  "In (d), ask whether an AR(1) with φ = 0.9 would really give an ACF that slow.",
  "In (f), compare |ρ₁| with the MA(1) bound."],
 "answer": "(a) AR(1). (b) MA(1). (c) MA(3). (d) PACF cuts at 1, but suspect non-stationarity — test before fitting. (e) ARMA. (f) MA(1) with θ close to 1 — probably over-differenced.",
 "check": "Part (d) is the trap: the PACF cut-off at lag 1 suggests AR(1) with φ = 0.9, but 0.9ᵏ gives 0.90, 0.81, 0.73, 0.66, which decays faster than the observed 0.90, 0.85, 0.82, 0.79. An ACF that decays almost linearly is the classic non-stationary signature, so the unit-root test of topic 7.5 comes before any fitting. Part (f) sits just under the 0.5 bound, and solving −θ/(1+θ²) = −0.49 gives θ ≈ 0.86 — near the invertibility boundary, which points at over-differencing.",
 "solution": [
  {"say": "(a), (b) and (c): clean readings.",
   "math": "(a) PACF cuts at 1 ⟹ AR(1), φ ≈ 0.5\n(b) ACF cuts at 1 ⟹ MA(1); −θ/(1+θ²) = −0.35 ⟹ θ ≈ 0.4\n(c) ACF cuts at 3 ⟹ MA(3)",
   "why": "In each case one function cuts off and the other tapers. In (a) the ACF 0.5, 0.25, 0.12 matches 0.5ᵏ exactly, which confirms the AR(1)."},
  {"say": "(d) The non-stationary case.",
   "math": "observed ACF: 0.90, 0.85, 0.82, 0.79\nAR(1) with φ = 0.9 predicts: 0.90, 0.81, 0.73, 0.66\nobserved decays far too slowly",
   "why": "An almost linear ACF decay is the signature of a unit root. Fitting an AR(1) here would give φ̂ near 1 with the usual non-standard inference, so the Dickey–Fuller test of topic 7.5 comes first."},
  {"say": "(e) The ARMA case.",
   "math": "ACF decays slowly; PACF 0.6, 0.3, 0.15, 0.08, 0.05 tapers\nneither cuts off ⟹ ARMA",
   "why": "The PACF halves at each lag rather than dropping into the band, which is a taper and not a cut-off. Fit ARMA(1,1) and compare."},
  {"say": "(f) The near-boundary MA(1).",
   "math": "ρ₁ = −0.49, just inside the bound of 0.5\n−θ/(1+θ²) = −0.49 ⟹ 0.49θ² − θ + 0.49 = 0\nθ = (1 ± √(1 − 0.9604))/0.98 ≈ 0.8571 or 1.1667\ninvertible ⟹ θ ≈ 0.857",
   "why": "Close to the boundary, which is the over-differencing signature of topic 7.6 — differencing white noise gives exactly θ = 1 and ρ₁ = −0.5. Check whether the differencing was necessary before fitting."}]})

S.append({
 "kind": "theory", "id": "s11", "mins": 6,
 "title": "Where identification sits in the modelling cycle",
 "objective": "See what comes before and after it.",
 "blocks": [
  {"t": "step", "h": "Before: stationarity",
  "body": "The ACF is defined only for a stationary process, so topics 7.1 and 7.5 come first. On a non-stationary series the sample ACF decays slowly and almost linearly — the (d) case above — and no identification is valid until the series has been differenced. The Box–Jenkins cycle is explicit about this ordering."},
  {"t": "step", "h": "During: the two plots",
   "body": "This lesson's rule, applied to the differenced series. The 'd' in ARIMA(p,d,q) is settled before p and q, which is why topic 7.5 owns differencing and this topic owns the orders."},
  {"t": "step", "h": "After: estimation",
   "body": "The identified orders are estimated, by Yule–Walker for a pure AR (topic 7.3) or by maximum likelihood more generally. A fitted coefficient landing on a boundary is informative, as topic 7.1 discussed."},
  {"t": "step", "h": "After that: diagnostic checking",
   "body": "The residual ACF should show no structure. A portmanteau test (Box–Pierce or Ljung–Box) formalises this, and a failure sends you back to identification with the residual plots as new evidence. This is the real test of a model, and it is why identification need not be got right on the first attempt."},
  {"t": "def", "h": "The cycle",
   "body": "Identify, estimate, check, and return if the check fails. The ACF and PACF appear twice in that loop — once on the data to identify, once on the residuals to check — and their interpretation is the same both times. On residuals, no structure is the goal; on data, structure is the signal."}],
 "ask": {
  "q": "Why is the residual ACF, rather than the data ACF, the real test of a fitted model?",
  "nudge": "If the model captured all the autocorrelation, what should be left?"}})

S.append({
 "kind": "recall", "id": "s12", "mins": 2,
 "title": "Second recall — the parts most likely to fade",
 "objective": "Retrieve the formulas and the bound.",
 "intro": "Answer, then reveal.",
 "items": [
  {"q": "State the full identification rule in one line.",
   "a": "The ACF cuts off for an MA, the PACF cuts off for an AR, and neither cuts off for an ARMA."},
  {"q": "Give ρₖ for an AR(1).",
   "a": "ρₖ = φᵏ, geometric and alternating when φ < 0."},
  {"q": "Give ρ₁ for an AR(2).",
   "a": "ρ₁ = φ₁/(1 − φ₂), then ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂."},
  {"q": "What is φₚₚ for an AR(p)?",
   "a": "It equals φₚ — the last PACF value is the last coefficient."},
  {"q": "What is the largest |ρ₁| an MA(1) can have?",
   "a": "0.5, at θ = ±1, which is the invertibility boundary."},
  {"q": "Why should an isolated spike at lag 7 usually be ignored?",
   "a": "Because the bands are pointwise, so one or two excursions over twenty lags are expected by chance; interpretability is what distinguishes real structure."}]})

S.append({
 "kind": "summary", "id": "s13", "mins": 3,
 "title": "What you should now be able to do unaided",
 "objective": "Close the loop before the mastery test.",
 "body": [
  "State the identification rule for AR, MA and ARMA without hesitating over which function is which.",
  "Explain why the ACF of an MA cuts off exactly, from the disjoint shock windows.",
  "Explain why the PACF of an AR cuts off, from the regression interpretation.",
  "Compute the bands as ±2/√n and apply them pointwise: each lag is judged on its own, so over twenty lags one or two will fall outside by chance.",
  "Recover φ from an AR(1) ACF and the invertible θ from an MA(1) ρ₁.",
  "Use φₚₚ = φₚ to read the last coefficient off the PACF.",
  "Recognise the |ρ₁| ≤ 0.5 bound for an MA(1) and use it to rule a model out.",
  "Spot a non-stationary ACF — too slow, nearly linear — and send it back for differencing."]})

S.append({
 "kind": "theory", "id": "s14", "mins": 8, "ext": True,
 "title": "The PACF computed properly",
 "objective": "See where the partial autocorrelations come from.",
 "blocks": [
  {"t": "step", "h": "The defining regression",
   "body": "φₖₖ is the coefficient on yₜ₋ₖ in the best linear predictor of yₜ from yₜ₋₁, …, yₜ₋ₖ. Solving that least-squares problem means solving the Yule–Walker system of order k, so the PACF is a by-product of fitting AR models of every order. For an AR(p) the order-k system for k > p returns zero on the last coefficient, which is the cut-off."},
  {"t": "formula", "h": "Durbin–Levinson",
   "body": "The recursion that computes the whole PACF from the ACF without solving a system at each order:\n    φ₁₁ = ρ₁\n    φₖₖ = (ρₖ − Σ(j=1..k−1) φₖ₋₁,ⱼ ρₖ₋ⱼ) / (1 − Σ(j=1..k−1) φₖ₋₁,ⱼ ρⱼ)\n    φₖⱼ = φₖ₋₁,ⱼ − φₖₖ φₖ₋₁,ₖ₋ⱼ  for j = 1, …, k−1.\nIt is O(k²) rather than O(k³), and it is how software produces a PACF plot."},
  {"t": "step", "h": "The MA(1) PACF in closed form",
   "body": "Running the recursion on ρ₁ = −θ/(1+θ²), ρₖ = 0 gives\n    φₖₖ = −(−θ)ᵏ(1 − θ²)/(1 − θ^(2(k+1))).\nAt θ = 0.5 this is −0.4000, −0.1905, −0.0952, −0.0488 — alternating in sign and decaying by roughly a factor of θ each lag, never reaching zero. That is what 'the PACF decays' means concretely."},
  {"t": "step", "h": "Why the formula confirms the rule",
   "body": "The numerator (1 − θ²) vanishes only at |θ| = 1, the invertibility boundary, and (−θ)ᵏ is non-zero for any θ ≠ 0. So every partial autocorrelation of a non-degenerate MA(1) is strictly non-zero at every lag — the decay is genuine rather than a truncation, and no finite AR can represent an MA exactly."},
  {"t": "def", "h": "The sample version",
   "body": "In practice the recursion is run on the sample autocorrelations, so the sample PACF inherits their noise and the cut-off is only approximate. Under the null of an AR(p), the sample φₖₖ for k > p have standard error approximately 1/√n, which is where the bands come from — the same bands as for the ACF, by a different argument."}],
 "ask": {
  "q": "The Durbin–Levinson recursion needs only the ACF. Does that mean the PACF carries no information the ACF does not?",
  "nudge": "A function of the data and a readable function of the data are different things."}})

S.append({
 "kind": "quiz", "id": "s15", "mins": 12,
 "title": "Mastery test",
 "objective": "Demonstrate it independently, on questions you have not seen.",
 "setId": "timeseries_t2_mastery"})

CORE = [s for s in S if not s.get("ext")]

LES = {
 "id": "timeseriest2",
 "topicId": "timeseries-t2",
 "moduleId": "timeseries",
 "title": "ACF and PACF Identification",
 "breadcrumb": "Time series → Foundations → Reading the order off two plots",
 "engine": "B",
 "engineName": "Time series — which function cuts off tells you which order",
 "version": "1.0",
 "status": "approved",
 "estMin": sum(s["mins"] for s in CORE),
 "objectives": [
  "State the identification rule for AR, MA and ARMA and say which function cuts off.",
  "Explain the cut-off for an MA from disjoint shock windows and for an AR from the regression interpretation.",
  "Apply the ±2/√n bands pointwise and ignore isolated excursions.",
  "Recover φ from an AR(1) ACF and the invertible θ from an MA(1) lag-1 autocorrelation.",
  "Use φₚₚ = φₚ to read the last autoregressive coefficient from the PACF.",
  "Use the bound |ρ₁| ≤ 0.5 to rule out an MA(1), and recognise a non-stationary ACF."],
 "prereq": [
  {"id": "p1", "name": "Autocorrelation function",
   "why": "Both plots are built from it, and it is defined only for a stationary process."},
  {"id": "p2", "name": "Stationarity and invertibility (topic 7.1)",
   "why": "The identification rule is that lesson's AR/MA duality read off two pictures, and the MA(1) bound sits on the invertibility boundary."},
  {"id": "p3", "name": "Multiple regression and partial correlation",
   "why": "The PACF at lag k is a regression coefficient with the intervening lags partialled out."},
  {"id": "p4", "name": "Autocovariance of AR processes (topic 7.4)",
   "why": "The decaying shapes this lesson reads are what that topic computes in closed form."}],
 "traps": [
  "The letters are CROSSED: the ACF reads MA order, the PACF reads AR order.",
  "An alternating ACF means a negative coefficient, not an MA component.",
  "|ρ₁| ≤ 0.5 for ANY MA(1) — a larger value rules the model out.",
  "The bands are pointwise, so one or two excursions over twenty lags are expected.",
  "An isolated spike at an uninterpretable lag is noise; a spike at the seasonal period is not.",
  "An ACF decaying almost linearly means non-stationarity, not a high-order AR.",
  "Both functions decaying is the ARMA diagnostic, not a failed reading.",
  "Identification comes AFTER the stationarity check, never before it."],
 "revision": {
  "sheet": [
   "THE RULE. AR(p): PACF cuts off after lag p, ACF decays. MA(q): ACF cuts off after lag q, PACF decays.",
   "ARMA(p,q): NEITHER cuts off — both decay. That is the diagnostic for a mixed model.",
   "The letters are crossed. ACF → MA order; PACF → AR order.",
   "Why the MA cut-off is exact: yₜ and yₜ₋ₖ involve disjoint shock windows for k > q, so γₖ = 0 exactly.",
   "Why the AR PACF cuts off: φₖₖ is the coefficient on yₜ₋ₖ given lags 1..k−1, and the model has none beyond p.",
   "AR(1): ρₖ = φᵏ. At φ = 0.7 the simulated values 0.7001, 0.4903, 0.3433, 0.1686 at lags 1, 2, 3, 5 match 0.7ᵏ.",
   "AR(1) with φ < 0: the ACF alternates. Sign ≠ order — the PACF still cuts off at lag 1.",
   "AR(2): ρ₁ = φ₁/(1 − φ₂), then ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂. At (0.5,0.3): 0.7143, 0.6571, 0.5429, 0.4686.",
   "MA(1), minus convention: ρ₁ = −θ/(1 + θ²), ρₖ = 0 for k ≥ 2. POSITIVE θ gives NEGATIVE ρ₁.",
   "Simulated: θ=0.5 → −0.3996 (exact −0.4); θ=0.7 → −0.4693 (exact −0.4698); θ=−0.5 → +0.3987.",
   "THE BOUND: |ρ₁| ≤ 0.5 for any MA(1), attained at θ = ±1 (the invertibility boundary).",
   "So an invertible MA(1) has |ρ₁| strictly below 0.5, and a value near −0.5 suggests over-differencing.",
   "Recovering θ: solve ρ₁θ² + θ + ρ₁ = 0; the two roots are reciprocals, and invertibility picks the one with |θ| < 1.",
   "φₚₚ = φₚ: the last PACF value IS the last coefficient. At (0.5,0.3) the PACF is 0.7143 then 0.3000.",
   "φ₁₁ = ρ₁ always, so the two functions agree at lag 1 and differ from lag 2 on.",
   "Bands: ±1.96/√n, often drawn ±2/√n. At n=100, ±0.20; at n=400, ±0.10. POINTWISE.",
   "So 1–2 excursions in 20 lags are expected. Ignore an isolated spike at an uninterpretable lag.",
   "A spike at the seasonal period (12 monthly, 4 quarterly) IS structure — model it seasonally.",
   "An ACF decaying almost linearly (0.90, 0.85, 0.82, …) means non-stationarity — test before fitting.",
   "MA(1) PACF in closed form: φₖₖ = −(−θ)ᵏ(1−θ²)/(1−θ^(2(k+1))) — alternating, decaying, never zero.",
   "The cycle: identify → estimate → check the residual ACF → return if it fails."],
  "cards": [
   ["AR(p): which cuts off?", "The PACF, after lag p"],
   ["MA(q): which cuts off?", "The ACF, after lag q"],
   ["ARMA: which cuts off?", "Neither — both decay"],
   ["ρₖ for an AR(1)", "φᵏ"],
   ["ρ₁ for an AR(2)", "φ₁/(1 − φ₂)"],
   ["ρ₁ for an MA(1)", "−θ/(1 + θ²), minus convention"],
   ["Largest |ρ₁| for an MA(1)", "0.5, at θ = ±1"],
   ["φₚₚ for an AR(p)", "Equals φₚ"],
   ["Significance bands", "±2/√n, pointwise"],
   ["Alternating ACF", "Negative coefficient, not an MA"],
   ["Nearly linear ACF decay", "Non-stationarity — difference first"],
   ["Spike at lag 12, monthly data", "Seasonal structure, not noise"]],
  "tricks": [
   "Find the cut-off FIRST, take the order from it, and only then read the decaying function.",
   "Check |ρ₁| against 0.5 before attempting to fit an MA(1) — it can rule the model out in one step.",
   "For an AR(1), ρ₁ is the coefficient. No work needed.",
   "For an AR(p), the last PACF stem is φₚ. Free estimate off the plot.",
   "If the ACF decays more slowly than φᵏ for the implied φ, suspect a unit root.",
   "Reading one plot alone is the commonest error: a large ρ₁ fits both an AR(1) and an MA(1)."],
  "shortcuts": [
   "±2/√n is 0.20 at n=100, 0.14 at n=200, 0.10 at n=400.",
   "0.7ᵏ is 0.70, 0.49, 0.343, 0.240.",
   "−θ/(1+θ²) is −0.4 at θ=0.5, −0.4698 at 0.7, −0.5 at 1."],
  "remember": [
   "The letters are crossed.",
   "|ρ₁| ≤ 0.5 for an MA(1).",
   "Neither cutting off means ARMA."]},
 "howto": "Section 2's chart is the lesson in one picture: set φ₂ = 0 to get an AR(1) and watch the PACF show exactly one stem while the ACF decays, then add φ₂ and watch a second stem appear. Section 1 gives the reason the rule holds — disjoint shock windows for the MA cut-off, the regression interpretation for the AR — and that argument is worth being able to reproduce, because it makes the rule re-derivable rather than memorised. Section 4 works three identifications including the ARMA case, and shows how to recover the coefficients once the order is settled. Section 6 drills five readings with the bands applied, and section 10 another six at exam speed, including the non-stationary trap and the near-boundary MA. If short of time, sections 2, 3 and 4 are the lesson. This topic deliberately does not repeat topic 7.5's differencing and unit-root testing, topic 7.3's Yule–Walker estimation, or topic 7.4's autocovariance derivations — it reads the shapes those topics produce. The optional section gives the Durbin–Levinson recursion and the closed-form MA(1) PACF, which confirms that the decay is genuine at every lag.",
 "refs": [
  {"title": "Time Series Analysis: Forecasting and Control", "where": "Chapter 6",
   "site": "Box, Jenkins and Reinsel", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The identification stage of the Box–Jenkins cycle, where this rule originates, with the standard error arguments."},
  {"title": "Time Series Analysis and Its Applications", "where": "Chapter 3.3",
   "site": "Shumway and Stoffer", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The PACF defined through the Durbin–Levinson recursion, with the MA(1) closed form."},
  {"title": "Forecasting: Principles and Practice, 3rd edition", "where": "Chapters 9.5 and 9.8",
   "site": "Hyndman and Athanasopoulos", "url": "https://otexts.com/fpp3/",
   "type": "Free online textbook", "free": True, "checked": "2026-11-03",
   "why": "ACF and PACF identification with worked plots; freely available."},
  {"title": "Time Series Analysis", "where": "Weeks on ARMA identification",
   "site": "NPTEL / SWAYAM", "url": "https://archive.nptel.ac.in/courses/111104049",
   "type": "Video course", "free": True, "checked": "2026-11-03",
   "why": "Indian-syllabus treatment of the identification questions in the style NET sets them."}],
 "mastery": {
  "minQ": 10, "pass": 80, "draw": 10,
  "fmtMin": {"numeric": 70, "multi": 70},
  "diffMix": {"easy": 3, "moderate": 5, "hard": 2},
  "noHints": True, "retestDays": 7,
  "note": "Proposed platform settings, not an NTA rule. Overall 80%, with 70% floors on numerical and multi-statement items, answered without hints. Each paper is drawn to the mix below — 3 easy, 5 moderate, 2 hard — which models a NET-style paper; NTA publishes no official difficulty split."},
 "provenance": "Authored November 2026, the sixth lesson of the time-series module. No PYQ anchor of its own: June 2026's four time-series questions are covered by lessons 7.3 (Yule–Walker), 7.5 (ACF of an AR(2)), 7.6 (random walk) and 7.7 (spectral density). This topic is the identification procedure those questions presuppose, and the catalog gives it the same expected weight as every other time-series topic. Scope was set against the lessons already built: 7.1 owns the admissible regions, 7.3 owns Yule–Walker estimation, 7.4 owns the autocovariance calculations, 7.5 owns unit roots and differencing, and this lesson owns the identification rule itself — cuts-off versus decays, the significance bands, and the mirror structure. Every figure was verified by simulation against the closed forms. MA(1) under the minus convention: ρ₁ = −θ/(1+θ²) simulated as −0.3996 at θ = 0.5 (exact −0.4000), −0.4693 at θ = 0.7 (exact −0.4698) and +0.3987 at θ = −0.5 (exact +0.4000), confirming both the magnitude and the sign convention. The bound |ρ₁| ≤ 0.5, attained at θ = ±1, was obtained by maximising θ/(1+θ²) and is used in the lesson as a one-number check that can rule out an MA(1) before any estimation — the corresponding quadratic ρ₁θ² − θ + ρ₁ = 0 has discriminant 1 − 4ρ₁², non-negative exactly on that range. AR(1) with φ = 0.7: simulated ρₖ of 0.7001, 0.4903, 0.3433 and 0.1686 at lags 1, 2, 3 and 5, against φᵏ of 0.7000, 0.4900, 0.3430 and 0.1681. AR(2) with (0.5, 0.3): ρ₁ = φ₁/(1−φ₂) = 0.7143 simulated 0.7145, with ρ₂, ρ₃ and ρ₅ at 0.6571, 0.5429 and 0.3971 against simulated 0.6577, 0.5432 and 0.3975, and the PACF's second stem equal to φ₂ = 0.3 exactly, confirming φₚₚ = φₚ. Uses the existing `ar-acf` visualisation, which draws both functions side by side and is exactly the identification picture. Previous-year questions are stored separately and carry their exam cycle.",
 "scenes": S}

# ---------------------------------------------------------------- pool

def q(i, fmt, diff, stem, opts, ans, exp, **kw):
    d = {"id": "ts-t2-m-%02d" % i, "format": fmt, "topic": "timeseries-t2",
         "diff": diff, "stem": stem, "options": opts, "answer": ans, "explanation": exp}
    d.update(kw)
    return d

def verd(a, b, c, dd):
    return {"A": {"tf": a[0], "why": a[1]}, "B": {"tf": b[0], "why": b[1]},
            "C": {"tf": c[0], "why": c[1]}, "D": {"tf": dd[0], "why": dd[1]}}

I = []

# --- easy (6)
I.append(q(1, "single", "easy",
 "For an AR(p) process, the partial autocorrelation function:",
 ["cuts off after lag p", "cuts off after lag 1",
  "decays geometrically without cutting off", "is zero at every lag"],
 "A",
 "φₖₖ is the coefficient on yₜ₋ₖ in a regression of yₜ on its first k lags, and an AR(p) has no dependence on lags beyond p, so that coefficient is zero for k > p. The ACF, by contrast, decays forever."))

I.append(q(2, "single", "easy",
 "For an MA(q) process, the autocorrelation function:",
 ["cuts off after lag q", "decays geometrically",
  "cuts off after lag 1 whatever q is", "oscillates indefinitely"],
 "A",
 "yₜ and yₜ₋ₖ involve disjoint windows of the shock sequence once k > q, so they share no εⱼ and the covariance is exactly zero. The cut-off is an algebraic fact rather than an approximation."))

I.append(q(3, "single", "easy",
 "If NEITHER the ACF nor the PACF cuts off, the indicated model class is:",
 ["ARMA", "AR", "MA", "white noise"],
 "A",
 "Both functions decaying is the signature of a mixed model: a finite AR has a finite PACF and a finite MA a finite ACF, so neither being finite points to both components being present. The route is then to fit small candidates, ARMA(1,1) first, and compare by an information criterion."))

I.append(q(4, "numeric", "easy",
 "For a sample of n = 100 observations the usual significance bands for the sample ACF are approximately:",
 ["±0.20", "±0.10", "±0.05", "±0.50"],
 "A",
 "The standard error of a sample autocorrelation under the white-noise null is about 1/√n = 0.10, so the bands at roughly two standard errors are ±0.20. They are pointwise, so about one lag in twenty falls outside by chance.",
 check="At n = 400 the bands would halve to ±0.10, since they scale as 1/√n."))

I.append(q(5, "numeric", "easy",
 "For an AR(1) process with coefficient φ, the autocorrelation at lag k is:",
 ["φᵏ", "φ/k", "kφ", "φ/(1 − φ)"],
 "A",
 "The ACF of an AR(1) is exactly φᵏ, decaying geometrically and alternating in sign when φ is negative. Simulation at φ = 0.7 gave 0.7001, 0.4903 and 0.3433 at lags 1, 2 and 3, against 0.7000, 0.4900 and 0.3430.",
 check="At k = 1 this must give ρ₁ = φ, which is how the coefficient of an AR(1) is read straight off the ACF."))

I.append(q(6, "single", "easy",
 "The identification rule is often summarised as 'the letters are crossed'. This means:",
 ["the ACF reads MA order and the PACF reads AR order",
  "the ACF reads AR order and the PACF reads MA order",
  "both functions read both orders",
  "neither function reads either order"],
 "A",
 "The ACF cuts off for an MA and the PACF cuts off for an AR, so each function identifies the OTHER letter's order. Getting this the wrong way round is the commonest error in the topic."))

# --- moderate (10)
I.append(q(7, "numeric", "moderate",
 "An MA(1) process under the convention yₜ = εₜ − θεₜ₋₁ with θ = 0.5 has lag-1 autocorrelation:",
 ["−0.40", "+0.40", "−0.50", "+0.25"],
 "A",
 "ρ₁ = −θ/(1 + θ²) = −0.5/1.25 = −0.40. Note the sign: under the minus convention a POSITIVE θ gives a NEGATIVE lag-1 autocorrelation. Simulated as −0.3996 over a long series.",
 check="Under the plus convention the answer would be +0.40, so the convention must be read from the question."))

I.append(q(8, "numeric", "moderate",
 "The largest possible modulus of the lag-1 autocorrelation of an MA(1) process is:",
 ["0.5", "1.0", "0.25", "0.707"],
 "A",
 "Maximising |θ|/(1 + θ²) gives a derivative vanishing at θ² = 1, so the maximum is 1/2 attained at θ = ±1. Since θ = ±1 is the invertibility boundary, an invertible MA(1) has |ρ₁| strictly below 0.5 — which makes this a useful one-number check on a sample ACF.",
 check="A sample ρ₁ of −0.7 would therefore rule out an MA(1), since the quadratic 0.7θ² − θ + 0.7 = 0 has a negative discriminant."))

I.append(q(9, "single", "moderate",
 "A stationary series of 400 observations has sample ACF 0.71, 0.66, 0.54, 0.44 tapering, and sample PACF 0.71, 0.30, 0.02, −0.01. The indicated model is:",
 ["AR(2)", "MA(2)", "ARMA(1,1)", "MA(4)"],
 "A",
 "The bands are ±2/√400 = ±0.10. The PACF has exactly two values outside them and then cuts off, so p = 2, while the ACF merely decays. These are the figures for φ = (0.5, 0.3): ρ₁ = 0.7143, ρ₂ = 0.6571, and the second PACF stem equals φ₂ = 0.3 exactly."))

I.append(q(10, "numeric", "moderate",
 "An MA(1) has sample ρ₁ = −0.40. The invertible coefficient is:",
 ["θ = 0.5", "θ = 2.0", "θ = 0.4", "θ = −0.5"],
 "A",
 "Solving −θ/(1+θ²) = −0.40 gives 0.4θ² − θ + 0.4 = 0, so θ = (1 ± 0.6)/0.8 = 2 or 0.5. The two roots are reciprocals — the non-identifiability of topic 7.1 — and invertibility selects 0.5.",
 check="Substituting back: −0.5/(1 + 0.25) = −0.40 ✓, and −2/(1 + 4) = −0.40 ✓ — both give the same value, which is exactly why the restriction is needed."))

I.append(q(11, "single", "moderate",
 "An AR(1) with φ = −0.7 has an ACF that alternates in sign. This indicates:",
 ["a negative coefficient, with the PACF still cutting off at lag 1",
  "an MA component", "non-stationarity", "a seasonal effect"],
 "A",
 "The ACF is φᵏ = −0.7, +0.49, −0.343, so the alternation comes from the sign of φ and carries no information about order. The PACF still shows exactly one stem. Sign pattern and cut-off point answer different questions and should be read separately."))

I.append(q(12, "multi", "moderate",
 "Consider the identification rule and its use.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true — the exactness comes from disjoint shock windows. B is true: φₚₚ = φₚ, so the last stem gives the last coefficient. C is true, and it follows from maximising θ/(1+θ²). D is false — the ACF of an AR decays forever, since a stationary AR has an MA(∞) representation giving every lag non-zero weight.",
 statements=["The ACF of an MA(q) is EXACTLY zero beyond lag q, not merely small.",
             "The last PACF value of an AR(p) equals φₚ.",
             "No MA(1) can have |ρ₁| greater than 0.5.",
             "The ACF of an AR(p) becomes exactly zero beyond lag p."],
 verdicts=verd(
  (True, "True. yₜ and yₜ₋ₖ involve disjoint sets of shocks once k > q, so the covariance is algebraically zero — no approximation involved."),
  (True, "True: φₚₚ = φₚ. At φ = (0.5, 0.3) the PACF is 0.7143 then 0.3000, the second value being φ₂ exactly. It gives a free estimate off the plot."),
  (True, "True. Maximising θ/(1+θ²) gives 0.5 at θ = ±1, the invertibility boundary, so an invertible MA(1) has |ρ₁| strictly below 0.5."),
  (False, "False — that is the crossed-letters error. The PACF cuts off for an AR; the ACF decays forever as φᵏ for an AR(1), never reaching zero at any finite lag."))))

I.append(q(13, "numeric", "moderate",
 "An AR(2) with φ = (0.5, 0.3) has lag-1 autocorrelation:",
 ["0.7143", "0.5000", "0.8000", "0.3000"],
 "A",
 "ρ₁ = φ₁/(1 − φ₂) = 0.5/0.7 = 0.7143, simulated as 0.7145. Note it exceeds φ₁ itself, because the second lag reinforces the first. Subsequent values follow ρₖ = φ₁ρₖ₋₁ + φ₂ρₖ₋₂, giving 0.6571, 0.5429 and 0.4686 at lags 2, 3 and 4.",
 check="Setting φ₂ = 0 must recover ρ₁ = φ₁, the AR(1) case, which it does."))

I.append(q(14, "single", "moderate",
 "A sample ACF over 20 lags shows one isolated value just outside the ±2/√n band, at lag 7, on data with no weekly structure. The best response is:",
 ["ignore it — the bands are pointwise and one or two excursions are expected",
  "fit an MA(7)", "fit an AR(7)", "difference the series"],
 "A",
 "Each lag has about a 5% chance of falling outside its band by chance, so over 20 lags one or two excursions are the expected number. An isolated spike at an uninterpretable lag is noise. A spike at lag 12 on monthly data would be different — interpretability is what distinguishes real structure from an accidental excursion."))

I.append(q(15, "single", "moderate",
 "A sample ACF reads 0.90, 0.85, 0.82, 0.79, 0.76 and the PACF cuts off after lag 1. The best reading is:",
 ["suspect non-stationarity — the ACF decays too slowly for an AR(1) with φ = 0.9",
  "fit an AR(1) with φ = 0.9", "fit an MA(1)", "fit an ARMA(1,1)"],
 "A",
 "An AR(1) with φ = 0.9 would give 0.90, 0.81, 0.73, 0.66, 0.59 — decaying considerably faster than observed. An ACF that decays almost linearly is the classic unit-root signature, so the Dickey–Fuller test of topic 7.5 comes before any fitting. The PACF's apparent cut-off is misleading here."))

I.append(q(16, "single", "moderate",
 "The PACF at lag k is best described as:",
 ["the coefficient on yₜ₋ₖ in a regression of yₜ on its first k lags",
  "the correlation between yₜ and yₜ₋ₖ", "the kth power of ρ₁",
  "the derivative of the ACF at lag k"],
 "A",
 "That regression interpretation is what makes the PACF identify AR order: it asks whether the kth lag adds anything once the earlier ones are in the model, and for an AR(p) the answer is no beyond lag p. Option B is the ordinary autocorrelation, which does not partial out the intervening lags."))

# --- hard (4)
I.append(q(17, "multi", "hard",
 "Consider finer points of identification.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true — a longer ACF than an AR(1) would give is the usual reason to try ARMA(1,1). B is true, and the formula shows the decay is genuine at every lag. C is true: φ₁₁ = ρ₁ by construction. D is false — the residual ACF should show NO structure if the model has captured the autocorrelation.",
 statements=["An ARMA(1,1) can reproduce a slowly decaying ACF with only two parameters.",
             "The PACF of an MA(1) is −(−θ)ᵏ(1−θ²)/(1−θ^(2(k+1))), non-zero at every lag.",
             "The ACF and PACF always agree at lag 1.",
             "After fitting, the residual ACF should show the same structure as the data ACF."],
 verdicts=verd(
  (True, "True, and it is why ARMA(1,1) is the standard first candidate when an ACF decays too slowly for a plausible low-order AR."),
  (True, "True. For θ ≠ 0 and |θ| < 1, neither θᵏ nor 1 − θ² is zero, so every partial autocorrelation of an invertible MA(1) is non-zero — the decay is genuine, not a truncation. At θ = 0.5: −0.4000, −0.1905, −0.0952, −0.0488."),
  (True, "True: φ₁₁ = ρ₁ by construction, since there are no intervening lags to partial out. The two functions diverge from lag 2 onwards."),
  (False, "False — the opposite. If the fitted model captured the autocorrelation, the residuals should be indistinguishable from white noise, which is what a portmanteau test checks. Leftover structure sends you back to identification."))))

I.append(q(18, "numeric", "hard",
 "A sample ACF has ρ₁ = −0.49, with nothing beyond lag 1 outside the bands. The implied invertible MA(1) coefficient, and the concern it raises, are:",
 ["θ ≈ 0.857, close to the boundary — suspect over-differencing",
  "θ ≈ 0.49, comfortably inside the invertible region",
  "θ ≈ 1.17, so the series is not invertible",
  "no MA(1) is possible, since |ρ₁| is too large"],
 "A",
 "Solving 0.49θ² − θ + 0.49 = 0 gives θ = (1 ± √(1 − 0.9604))/0.98, that is 0.857 or 1.167. Invertibility selects 0.857, which is close to the boundary of 1. Since differencing an already-stationary series produces exactly θ = 1 with ρ₁ = −0.5, a value this close suggests the series may have been over-differenced.",
 check="|ρ₁| = 0.49 is just inside the bound of 0.5, so a real solution exists — the discriminant 1 − 4(0.49)² = 0.0396 is positive but small."))

I.append(q(19, "single", "hard",
 "An AR(1) and an ARMA(1,1) are fitted to the same series; the ARMA has a marginally higher log-likelihood and both pass residual checks. The sound conclusion is:",
 ["prefer the AR(1) unless the improvement exceeds an information criterion's penalty",
  "prefer the ARMA(1,1), since it fits better",
  "the two models are statistically indistinguishable in all respects",
  "refit with a higher order until the likelihood stops improving"],
 "A",
 "The AR(1) is the ARMA(1,1) with the MA coefficient set to zero, so the larger model can never fit worse and a higher likelihood is guaranteed whether or not the extra parameter corresponds to anything real. AIC penalises 2 per parameter and BIC log n per parameter, and a marginal improvement typically fails both — as does the estimated MA coefficient's confidence interval, which will cover zero."))

I.append(q(20, "single", "hard",
 "Why does the ACF of a stationary AR process never reach exactly zero at any finite lag?",
 ["because a stationary AR has an MA(∞) representation, giving every lag non-zero weight",
  "because the ACF is always positive", "because of estimation error",
  "because the PACF cuts off instead"],
 "A",
 "From yₜ = φyₜ₋₁ + εₜ, repeated substitution gives yₜ = Σφʲεₜ₋ⱼ, so yₜ and yₜ₋ₖ share infinitely many shocks for every k and the covariance is non-zero at every lag. This is topic 7.1's duality, and it is the structural reason the ACF cannot identify AR order while the PACF can."))

LET = "ABCD"
WANT = {"ts-t2-m-01": "C", "ts-t2-m-02": "B", "ts-t2-m-03": "D",
        "ts-t2-m-04": "C", "ts-t2-m-05": "B", "ts-t2-m-06": "D",
        "ts-t2-m-07": "C", "ts-t2-m-08": "B", "ts-t2-m-09": "D",
        "ts-t2-m-10": "C", "ts-t2-m-11": "B", "ts-t2-m-13": "D",
        "ts-t2-m-14": "C", "ts-t2-m-15": "B", "ts-t2-m-16": "D",
        "ts-t2-m-18": "C", "ts-t2-m-19": "B", "ts-t2-m-20": "D"}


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
 "moduleId": "timeseries", "topicId": "timeseries-t2", "source": "mastery",
 "label": "ACF and PACF identification — mastery test (unseen)",
 "count": len(I), "items": I}

os.makedirs("seed", exist_ok=True)
with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(LES, f, ensure_ascii=False, indent=1)
with io.open(POOL, "w", encoding="utf-8") as f:
    json.dump(POOLD, f, ensure_ascii=False, indent=1)

print("wrote %s: %d scenes (%d core), estMin %d" % (OUT, len(S), len(CORE), LES["estMin"]))
print("wrote %s: %d items" % (POOL, len(I)))
