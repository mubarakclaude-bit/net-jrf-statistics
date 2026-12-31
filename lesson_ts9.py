#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Author lesson 7.9 — Ergodicity (timeseries-t9).

No PYQ anchor of its own. The syllabus lists it, and it is the topic that answers the question
every other time-series topic quietly assumes: why may one realisation be used to estimate
features of the whole process?

Scope set against the lessons already built:
 - 7.6 owns weak versus strict stationarity. Cross-referenced; ergodicity is a SEPARATE property.
 - 7.4 owns the autocovariance calculations. Their results are used here.
 - 7.1 owns the admissible regions. Cross-referenced.
 - THIS lesson owns ergodicity: what it means, the variance-of-the-mean calculation, the
   sufficient conditions, effective sample size, and the standard non-ergodic counterexample.

Verified by simulation (20,000 replications each) against the exact formula
Var(ybar_n) = (gamma_0/n)(1 + 2 sum_{k=1}^{n-1} (1 - k/n) rho_k):
  phi=0.5 n=50 : exact 0.077867  asymptotic 0.080000  simulated 0.077667
  phi=0.5 n=200: exact 0.019867  asymptotic 0.020000  simulated 0.019601
  phi=0.8 n=50 : exact 0.455556  asymptotic 0.500000  simulated 0.457048
  phi=0.8 n=200: exact 0.122222  asymptotic 0.125000  simulated 0.121690
  phi=0.9 n=50 : exact 1.623006  asymptotic 2.000000  simulated 1.636208
  phi=0.9 n=200: exact 0.476316  asymptotic 0.500000  simulated 0.478797
The asymptotic form is n Var(ybar) -> sigma^2/(1-phi)^2, since gamma_0(1+phi)/(1-phi) reduces
to that. Effective sample size n(1-phi)/(1+phi) is itself asymptotic: at n=200 the exact figure
is 11.0 against the formula's 10.5 (phi=0.9), and 5.7 against 5.1 (phi=0.95). The lesson states
it as approximate for that reason.

Non-ergodic counterexample y_t = Z + e_t with Z drawn once per realisation: stationary with
gamma_0 = 2 and gamma_k = 1 for all k >= 1, so rho_k = 0.5 and does not decay. Var(ybar_n)
simulated 1.0167 at n=100, 0.9901 at n=1000, 1.0412 at n=10000 -> Var(Z) = 1, not 0.

Writes seed/lesson_ts9.json and seed/timeseries_t9_mastery.json.
"""
import json, io, os, re

OUT = "seed/lesson_ts9.json"
POOL = "seed/timeseries_t9_mastery.json"

S = []

S.append({
 "kind": "foundation", "id": "s0", "mins": 7,
 "title": "Before the lesson — four things it will assume",
 "objective": "See the question ergodicity answers, and why stationarity does not answer it.",
 "ask": {
  "q": "You have one run of a process, 200 observations long. What entitles you to treat its sample mean as an estimate of the process mean?",
  "nudge": "In ordinary statistics you would appeal to having many independent draws. How many do you have here?"},
 "body": [
  "Every other time-series topic takes something for granted. A sample ACF is computed from one realisation and compared with a theoretical ACF; coefficients are estimated from one stretch of data; a forecast is built from one history. In each case a time average over one realisation stands in for an expectation over the ensemble of all possible realisations.",
  "Stationarity does not license that. Stationarity says the distribution does not change over time — but a process can be perfectly stationary and still have each realisation stuck in its own corner of the distribution, so that no amount of data from one run reveals the whole picture.",
  "ERGODICITY is the extra property that makes time averages converge to ensemble expectations. It is what justifies the whole enterprise, and the standard counterexample in section 1 shows exactly what goes wrong without it.",
  "Four checks before starting."],
 "items": [
  {"ask": "What does weak stationarity give you, and what does it not?",
   "recall": "Constant mean and variance and lag-dependent autocovariance. It does NOT say one realisation reveals them.",
   "refresh": [
    "Topic 7.6 covers the definitions. The point to carry here is that stationarity is a statement about the ENSEMBLE — the collection of all realisations the process could produce — at each point in time.",
    "An expectation such as E(yₜ) = μ is an average across that ensemble. A sample mean ȳ is an average across TIME within one realisation. Stationarity relates the ensemble at different times; it says nothing about the relation between the two kinds of average.",
    "Ergodicity is precisely the bridge between them, and it has to be assumed or proved separately."]},
  {"ask": "What is the variance of a sample mean of n independent observations?",
   "recall": "σ²/n.",
   "refresh": [
    "The result rests on the cross-covariances vanishing. With dependence they do not, and the variance of the mean picks up n(n−1) covariance terms as well as the n variances.",
    "For a positively autocorrelated series those extra terms are positive, so the variance of the mean is LARGER than σ²/n — sometimes much larger. That is the quantitative content of this lesson.",
    "The intuition is that neighbouring observations carry overlapping information, so n of them are worth fewer than n independent ones."]},
  {"ask": "Give the autocorrelations of an AR(1) and say what they do as the lag grows.",
   "recall": "ρₖ = φᵏ, which tends to 0 as k grows whenever |φ| < 1.",
   "refresh": [
    "Topic 7.4 derives this. The decay to zero is the feature that will turn out to matter: memory of the distant past fades, so widely separated stretches of the series are nearly uncorrelated, and averaging over time works almost as if they were separate samples.",
    "The decay is geometric, so it is fast in the mathematical sense but can be slow in practice: at φ = 0.95 the autocorrelation at lag 50 is still 0.077.",
    "A process whose autocorrelations do NOT decay is the warning sign, and section 1's counterexample has ρₖ = 0.5 at every lag."]},
  {"ask": "What is an ensemble, in this context?",
   "recall": "The collection of all realisations the process could produce — the probability space the process lives on.",
   "refresh": [
    "Imagine running the process a thousand times from scratch, each run giving a complete series. Averaging the value at time t across those thousand runs estimates E(yₜ): that is an ensemble average.",
    "In practice there is exactly one run — one history of GDP, one record of a river's flow. So the ensemble average is never available, and everything must come from the single realisation.",
    "Ergodicity is the assumption that this is enough. Without it, time-series inference has no foundation; with it, the single realisation is as good as repeated sampling."]}]})

S.append({
 "kind": "intuition", "id": "s1", "mins": 7,
 "title": "A stationary process that tells you nothing",
 "objective": "See the counterexample that makes the concept necessary.",
 "body": [
  "Here is a process. Draw a single number Z once, from a standard normal, at the beginning of time. Then set yₜ = Z + εₜ, with εₜ independent standard normal shocks. Z is drawn ONCE per realisation and never changes within it.",
  "This process is stationary. Its mean is E(Z) + E(εₜ) = 0 at every t. Its variance is Var(Z) + Var(εₜ) = 1 + 1 = 2 at every t. Its autocovariance is Cov(Z + εₜ, Z + εₜ₋ₖ) = Var(Z) = 1 for every k ≥ 1, depending on the lag only — trivially so, since it is the same at every lag. All three conditions for weak stationarity hold.",
  "Now take the sample mean of one realisation. As n grows, ȳₙ = Z + ε̄ₙ, and ε̄ₙ tends to zero — so ȳₙ tends to Z. Not to 0, the process mean, but to whatever Z happened to be for THIS realisation. The variance of the sample mean does not go to zero: it converges to Var(Z) = 1. Simulated at n = 100, 1,000 and 10,000: 1.0167, 0.9901, 1.0412 — no decay at all.",
  "So an analyst with a million observations of this process would estimate the mean as Z, with a standard error that never shrinks, and would be wrong by an amount they could not reduce. The process is stationary and NOT ergodic.",
  "What went wrong is visible in the autocorrelations: ρₖ = 1/2 at every lag, never decaying. The realisation never forgets Z, so there is only ever one piece of information about the level however long the series runs. Ergodicity, in essence, is the requirement that the process forget."],
 "scenario": {
  "teaser": "A dataset of 50,000 observations gives a standard error that will not shrink.",
  "title": "When more data does not help",
  "body": [
   "An analyst has 50,000 readings from a single sensor and wants the long-run mean of the quantity being measured. The sample mean is computed and a standard error of σ̂/√50000 is reported — a very small number, and the estimate is treated as essentially exact.",
   "Suppose the sensor has a fixed calibration offset, drawn from some distribution when the unit was manufactured and constant thereafter. Then the readings are yₜ = μ + Z + εₜ with Z the unit's offset, and the situation is exactly section 1's counterexample. The sample mean converges to μ + Z, not μ, and no number of readings removes Z.",
   "The reported standard error is therefore meaningless: it describes the precision with which this sensor's own mean has been estimated, not the precision of the quantity of interest. The uncertainty that matters, Var(Z), does not appear in it at all and does not shrink with n.",
   "The remedy is not more data from this sensor but data from more sensors — that is, a sample from the ENSEMBLE rather than a longer time series from one realisation. Ten sensors with 500 readings each would be far more informative about μ than one with 50,000, even though the total is the same.",
   "This is the practical shape of non-ergodicity, and it recurs wherever a single unit carries a persistent individual effect: one patient, one firm, one region, one instrument. Panel data methods exist largely because of it: they combine a cross-section, which samples the ensemble, with a time dimension, which samples within each realisation.",
   "The diagnostic that would have caught it is the one from section 1. If the sample autocorrelations show no tendency to decay — staying at a similar level out to large lags rather than tapering — the process may not be ergodic, and a standard error computed as if it were will be far too small."],
  "q": "Why does collecting more readings from the same sensor not reduce the error in estimating μ?",
  "answer": "Because the error has two parts and only one of them shrinks. The readings are μ + Z + εₜ, so the sample mean is μ + Z + ε̄ₙ: the ε̄ₙ part has variance σ²/n and vanishes, but Z is a single fixed draw for this sensor and is present in every reading identically, so averaging cannot touch it. The sample mean converges to μ + Z, which is off by Z however long the series runs. The uncertainty that remains is Var(Z), and it does not appear in σ̂/√n at all. Reducing it requires sampling the ensemble — readings from several sensors — not sampling longer from one. Non-ergodicity is exactly this: a component of the realisation that is never revisited and so never averaged away."},
 "ask": {
  "q": "In the counterexample ρₖ = 1/2 at every lag. What would the sample ACF of such a series look like, and would you notice?",
  "nudge": "Compare it with the geometric decay of an AR(1)."}})

S.append({
 "kind": "explore", "id": "s2", "mins": 7,
 "title": "Decaying memory against persistent memory",
 "objective": "Compare an ergodic ACF with a non-ergodic one.",
 "viz": {"type": "ar-acf", "p1": 0.9, "p2": 0.0,
         "caption": "An AR(1) with φ = 0.9 — a highly persistent but ergodic process. Its autocorrelations decay, slowly: 0.90, 0.81, 0.73, 0.66. The non-ergodic counterexample would show a flat line at 0.5 instead."},
 "body": [
  "At φ = 0.9 the ACF reads 0.90, 0.81, 0.73, 0.66, 0.59. Persistent, and clearly slow to decay — but decaying. This process IS ergodic, and the sample mean does converge to the process mean. It just converges slowly: at n = 200 the variance of the sample mean is 0.476, against the 0.0263 it would be for independent observations of the same variance. Nearly twenty times larger.",
  "Now lower φ to 0.5. The ACF becomes 0.50, 0.25, 0.125, 0.0625 — decaying fast. At n = 200 the variance of the mean is 0.0199, about three times the 0.0067 that independence would give. Memory fades quickly, so the loss is far smaller than at φ = 0.9: the 200 observations are worth about 67 independent ones.",
  "Raise φ to 0.99. The ACF is almost flat over the plotted lags, which is what a near-unit-root process looks like and also what a NON-ergodic process looks like over a finite window. That similarity is the practical difficulty: ergodicity is an asymptotic property, and no finite sample can settle it.",
  "The distinction is nonetheless real. At φ = 0.99 the autocorrelations do eventually reach zero — ρ₅₀₀ = 0.0066 — so the process forgets, and the sample mean converges. The counterexample's ρₖ = 0.5 never moves. One process is slow; the other never finishes.",
  "The lesson for practice is that near-unit-root and non-ergodic data look alike and both make standard errors computed as σ̂/√n badly misleading. The correction differs — a long-run variance estimator for the first, more realisations for the second — so distinguishing them matters, and it has to be done from knowledge of the process rather than from the data alone."],
 "ask": {
  "q": "At φ = 0.99 the ACF looks flat over twenty lags, like the non-ergodic example. What distinguishes them?",
  "nudge": "Look much further out — at lag 500."}})

S.append({
 "kind": "theory", "id": "s3", "mins": 9,
 "title": "The definitions and the variance of the mean",
 "objective": "State ergodicity properly and get the calculation that tests it.",
 "blocks": [
  {"t": "def", "h": "Ergodicity for the mean",
   "body": "A stationary process is ERGODIC FOR THE MEAN if its sample mean converges in probability to the process mean: ȳₙ → μ as n → ∞. Equivalently, since ȳₙ is unbiased for μ, if Var(ȳₙ) → 0. That equivalence is what makes the property computable: ergodicity for the mean is a statement about one variance.\nOne caution: a variance tending to zero guarantees convergence in probability, by Chebyshev's inequality. The reverse needs an extra condition that rules out rare, very large errors; it holds for a Gaussian series."},
  {"t": "formula", "h": "The variance of the sample mean",
   "body": "    Var(ȳₙ) = (1/n²) Σᵢ Σⱼ γ|ᵢ₋ⱼ|\n            = (γ₀/n) [ 1 + 2 Σ(k=1..n−1) (1 − k/n) ρₖ ].\nThe second form collects terms by lag: there are n − k pairs at lag k, giving the weight (1 − k/n). With independence every ρₖ is zero and the expression reduces to γ₀/n, the familiar result."},
  {"t": "def", "h": "The sufficient condition",
   "body": "If γₖ → 0 as k → ∞, the process is ergodic for the mean. A weaker and sharper sufficient condition is that the autocovariances be absolutely summable, Σ|γₖ| < ∞, which also gives the asymptotic variance below. The essential idea in both is that the process must FORGET: distant stretches of one realisation behave like separate samples, which is what makes a long series play the role of many short ones."},
  {"t": "formula", "h": "The asymptotic variance",
   "body": "When Σ|γₖ| < ∞,\n    n Var(ȳₙ) → Σ(k=−∞..∞) γₖ = γ₀ + 2Σ(k≥1) γₖ,\nthe LONG-RUN VARIANCE. For an AR(1) this is γ₀(1 + φ)/(1 − φ) = σ²/(1 − φ)². So Var(ȳₙ) ≈ σ²/(n(1 − φ)²) — larger than σ²/n by the factor 1/(1 − φ)², which is 4 at φ = 0.5, 25 at φ = 0.8 and 100 at φ = 0.9."},
  {"t": "step", "h": "Effective sample size",
   "body": "Comparing Var(ȳₙ) with γ₀/n gives the number of independent observations the sample is worth:\n    n_eff ≈ n(1 − φ)/(1 + φ).\nAt n = 200 this is 66.7 at φ = 0.5, 22.2 at φ = 0.8 and 10.5 at φ = 0.9. The formula is asymptotic: the exact figures at n = 200 are 11.0 at φ = 0.9 and 5.7 at φ = 0.95, against 10.5 and 5.1 from the formula, so treat it as a guide rather than a precise count."},
  {"t": "def", "h": "Ergodicity for second moments, and strict ergodicity",
   "body": "Ergodicity for the mean does not guarantee that sample autocovariances converge to their population values — that is ergodicity for SECOND moments, a separate requirement needing conditions on fourth moments. A process is ERGODIC in the full sense if time averages of every integrable function of the process converge to the corresponding expectations. For a Gaussian stationary process, γₖ → 0 is sufficient for full ergodicity, which is why the condition is usually stated so simply."}],
 "table": {
  "caption": "Var(ȳₙ) for an AR(1) with σ² = 1. Exact formula against the asymptotic form and a 20,000-replication simulation.",
  "head": ["φ", "n", "exact", "asymptotic", "simulated", "vs γ₀/n"],
  "rows": [
   ["0.5", "50", "0.077867", "0.080000", "0.077667", "×2.92"],
   ["0.5", "200", "0.019867", "0.020000", "0.019601", "×2.98"],
   ["0.8", "50", "0.455556", "0.500000", "0.457048", "×8.20"],
   ["0.8", "200", "0.122222", "0.125000", "0.121690", "×8.80"],
   ["0.9", "50", "1.623006", "2.000000", "1.636208", "×15.4"],
   ["0.9", "200", "0.476316", "0.500000", "0.478797", "×18.1"]]},
 "flow": {
  "title": "Is the process ergodic for the mean?",
  "alt": "Flow chart for checking ergodicity for the mean of a stationary process",
  "nodes": [
   {"id": "a", "r": 0, "c": 1, "label": "A weakly stationary process", "kind": "start"},
   {"id": "b", "r": 1, "c": 1, "label": "Do the autocovariances γₖ tend to 0?", "kind": "step"},
   {"id": "c", "r": 2, "c": 0, "label": "Yes → ergodic for the mean; Var(ȳₙ) → 0", "kind": "end"},
   {"id": "d", "r": 2, "c": 2, "label": "No → may not be ergodic; check Var(ȳₙ) directly", "kind": "step"},
   {"id": "e", "r": 3, "c": 2, "label": "Var(ȳₙ) → a positive constant → NOT ergodic", "kind": "end"},
   {"id": "f", "r": 4, "c": 1, "label": "Stationary does not imply ergodic — the two are separate", "kind": "note"}],
  "edges": [
   {"from": "a", "to": "b"}, {"from": "b", "to": "c"}, {"from": "b", "to": "d"},
   {"from": "d", "to": "e"}, {"from": "c", "to": "f"}, {"from": "e", "to": "f"}],
  "note": "γₖ → 0 is sufficient, not necessary, so a failure of that test calls for computing Var(ȳₙ) rather than concluding non-ergodicity at once."},
 "ask": {
  "q": "Var(ȳₙ) → 0 is equivalent to ergodicity for the mean. Why does that equivalence make the property checkable?",
  "nudge": "What do you need to know to compute that variance?"}})

S.append({
 "kind": "worked", "id": "s4", "mins": 8,
 "title": "Worked — both cases computed",
 "objective": "Apply the variance formula to an ergodic and a non-ergodic process.",
 "ask": {
  "q": "In which of the two does the (1 − k/n) weighting matter, and why?",
  "nudge": "What happens to Σ(1 − k/n)ρₖ when every ρₖ is the same constant?"},
 "problem": "(a) For an AR(1) with φ = 0.8 and σ² = 1, compute Var(ȳₙ) at n = 200 exactly and asymptotically, and give the effective sample size. (b) For yₜ = Z + εₜ with Z and εₜ independent standard normals, compute γ₀, γₖ and the limit of Var(ȳₙ), and state whether the process is ergodic.",
 "steps": [
  {"say": "(a) First the pieces.",
   "math": "γ₀ = σ²/(1 − φ²) = 1/0.36 = 2.777778\nρₖ = 0.8ᵏ",
   "why": "Topic 7.4's results. The variance is 2.78 times the shock variance, which is the amplification a coefficient of 0.8 produces."},
  {"say": "The asymptotic variance of the mean.",
   "math": "long-run variance = γ₀(1 + φ)/(1 − φ) = 2.777778 × 1.8/0.2 = 25\nalso σ²/(1 − φ)² = 1/0.04 = 25 ✓\nVar(ȳ₂₀₀) ≈ 25/200 = 0.125",
   "why": "Two routes to the same 25, which is the check. Compare γ₀/n = 2.777778/200 = 0.01389: the true variance is nine times larger than the independence formula would give."},
  {"say": "Now the exact value.",
   "math": "Var(ȳₙ) = (γ₀/n)[1 + 2Σ(k=1..199)(1 − k/200)(0.8)ᵏ]\nthe bracket evaluates to 8.800\nVar = (2.777778/200) × 8.800 = 0.122222",
   "why": "Slightly below the asymptotic 0.125, because the (1 − k/n) weights discount the higher lags. Simulated over 20,000 replications: 0.121690 — agreement to three decimals. At n = 50 the gap is wider, 0.4556 against 0.5000, since the finite-sample discount bites harder on a shorter series."},
  {"say": "The effective sample size.",
   "math": "n_eff ≈ n(1 − φ)/(1 + φ) = 200(0.2)/1.8 = 22.2\nexact: γ₀/(Var × 1) = 2.777778/0.122222 = 22.7",
   "why": "So 200 observations of this process carry about as much information about the mean as 22 or 23 independent ones. The formula's 22.2 against the exact 22.7 shows why it is quoted as approximate."},
  {"say": "(b) The non-ergodic process.",
   "math": "E(yₜ) = E(Z) + E(εₜ) = 0\nγ₀ = Var(Z) + Var(εₜ) = 1 + 1 = 2\nγₖ = Cov(Z + εₜ, Z + εₜ₋ₖ) = Var(Z) = 1  for all k ≥ 1\n⟹ ρₖ = 1/2 for all k ≥ 1",
   "why": "Stationary: constant mean, constant variance, lag-dependent autocovariance. But γₖ does NOT tend to zero — it is stuck at 1 — so the sufficient condition fails and ergodicity must be checked directly."},
  {"say": "The limit of the variance of the mean.",
   "math": "ȳₙ = Z + ε̄ₙ\nVar(ȳₙ) = Var(Z) + Var(ε̄ₙ) = 1 + 1/n\n→ 1  as n → ∞,  NOT 0\n⟹ NOT ergodic for the mean",
   "why": "Simulated: 1.0167 at n = 100, 0.9901 at n = 1,000, 1.0412 at n = 10,000 — no decay. The sample mean converges to Z rather than to 0, so one realisation can never reveal the process mean however long it runs."}],
 "after": "Answering the question above: in (a) the (1 − k/n) weighting matters and pulls the exact value below the asymptotic one. In (b) it does not help at all — with every ρₖ equal to 1/2, the sum Σ(1 − k/n)(1/2) grows like n/4, so the bracket grows with n and cancels the 1/n entirely, which is the algebraic signature of non-ergodicity."})

S.append({
 "kind": "recall", "id": "s5", "mins": 2,
 "title": "Pause and recall",
 "objective": "Retrieve the definitions before the harder material.",
 "intro": "Answer each before revealing it.",
 "items": [
  {"q": "Define ergodicity for the mean.",
   "a": "The sample mean converges in probability to the process mean; equivalently Var(ȳₙ) → 0."},
  {"q": "Give the variance of the sample mean of a stationary series.",
   "a": "Var(ȳₙ) = (γ₀/n)[1 + 2Σ(k=1..n−1)(1 − k/n)ρₖ]."},
  {"q": "State a sufficient condition for ergodicity for the mean.",
   "a": "γₖ → 0 as k → ∞. Absolute summability Σ|γₖ| < ∞ is sharper and also gives the asymptotic variance."},
  {"q": "Does stationarity imply ergodicity?",
   "a": "No. yₜ = Z + εₜ with Z fixed per realisation is stationary but not ergodic."},
  {"q": "Give the long-run variance of an AR(1).",
   "a": "γ₀(1 + φ)/(1 − φ) = σ²/(1 − φ)², which is 25 at φ = 0.8 with σ² = 1."}]})

S.append({
 "kind": "completion", "id": "s6", "mins": 8,
 "title": "Your turn — five parts",
 "objective": "Compute the variances and classify the processes.",
 "problem": "Take σ² = 1 throughout.",
 "steps": [
  {"say": "An AR(1) with φ = 0.5, n = 200.",
   "blank": {"prompt": "Give the asymptotic Var(ȳₙ) and the factor over γ₀/n.",
             "answer": "σ²/(n(1−φ)²) = 1/(200 × 0.25) = 0.02; a factor of 3 over γ₀/n",
             "accept": ["0.02 and factor 3", "0.020, 3 times", "0.02, x3"],
             "hint": "The long-run variance is σ²/(1−φ)², and γ₀/n = 1.3333/200."},
   "why": "Long-run variance 1/0.25 = 4, so Var ≈ 4/200 = 0.02 against the exact 0.019867 and simulated 0.019601. Dividing by γ₀/n = 0.006667 gives a factor of 3 — equivalently (1+φ)/(1−φ) = 1.5/0.5 = 3."},
  {"say": "The same AR(1), its effective sample size.",
   "blank": {"prompt": "Give n_eff.",
             "answer": "200(0.5)/1.5 = 66.7",
             "accept": ["66.7", "66.67", "about 67"],
             "hint": "n(1−φ)/(1+φ)."},
   "why": "So 200 mildly autocorrelated observations are worth about 67 independent ones. Compare 22 at φ = 0.8 and 10.5 at φ = 0.9 — the cost of persistence rises sharply."},
  {"say": "An AR(1) with φ = −0.5.",
   "blank": {"prompt": "Is Var(ȳₙ) larger or smaller than γ₀/n?",
             "answer": "Smaller — negative autocorrelation reduces it",
             "accept": ["smaller", "less than", "reduced"],
             "hint": "What sign do the cross-covariance terms have?"},
   "why": "The long-run variance is γ₀(1 + φ)/(1 − φ) = γ₀(0.5)/(1.5) = γ₀/3, so the variance of the mean is a THIRD of the independence value and n_eff = 3n. Negative autocorrelation makes consecutive observations offset each other, which is more informative than independence — a point often missed."},
  {"say": "A process with yₜ = Z + εₜ, Var(Z) = 4, Var(εₜ) = 1.",
   "blank": {"prompt": "Give the limit of Var(ȳₙ) and say whether it is ergodic.",
             "answer": "Limit 4 = Var(Z); not ergodic",
             "accept": ["4, not ergodic", "limit 4 and non-ergodic", "4; no"],
             "hint": "ȳₙ = Z + ε̄ₙ."},
   "why": "Var(ȳₙ) = 4 + 1/n → 4. The sample mean converges to Z, which varies across realisations with variance 4, so one realisation gives an estimate off by an amount that no quantity of data reduces."},
  {"say": "A pure MA(1) process, yₜ = εₜ − θεₜ₋₁.",
   "blank": {"prompt": "Is it ergodic for the mean? Give a reason.",
             "answer": "Yes — γₖ = 0 for k ≥ 2, so γₖ → 0",
             "accept": ["yes", "yes, gamma_k = 0 beyond lag 1", "ergodic"],
             "hint": "What are the autocovariances of a finite MA beyond its order?"},
   "why": "A finite MA has γₖ exactly zero beyond lag q, so the sufficient condition holds trivially and the process is ergodic. The long-run variance is γ₀ + 2γ₁ = σ²(1 + θ²) − 2θσ² = σ²(1 − θ)², so Var(ȳₙ) ≈ σ²(1 − θ)²/n — smaller than σ²(1+θ²)/n when θ > 0, since γ₁ is then negative."}],
 "after": "The structure to carry: ergodicity for the mean is Var(ȳₙ) → 0, the sufficient condition is that the autocovariances decay, and the size of the effect is captured by the long-run variance. Negative autocorrelation helps rather than hurts, and a finite MA is always ergodic."})

S.append({
 "kind": "theory", "id": "s7", "mins": 7,
 "title": "Where it matters, and what to do about it",
 "objective": "Connect the concept to practice.",
 "blocks": [
  {"t": "step", "h": "Standard errors",
   "body": "The commonest consequence of ignoring autocorrelation is a standard error computed as σ̂/√n when the true value is √(long-run variance/n). At φ = 0.8 that understates the standard error by a factor of 3 and the variance by 9, so a nominal 95% interval has far less than 95% coverage. Long-run variance estimators — Newey–West and its relatives — exist precisely to correct this. The long-run variance adds the variance at lag zero to twice the covariances at positive lags. Newey-West estimates this total from the sample, so the standard error includes the extra uncertainty caused by serial dependence."},
  {"t": "step", "h": "The near-unit-root case",
   "body": "As φ approaches 1 the long-run variance σ²/(1 − φ)² diverges, so the sample mean becomes uninformative. At a unit root the process is not stationary at all and has no mean to estimate: the sample mean of a random walk does not converge to anything, as topic 7.6 shows. Ergodicity fails in the limit, and the near-unit-root case is where its failure is approached."},
  {"t": "step", "h": "Individual effects",
   "body": "The counterexample's structure — a fixed draw present in every observation of one realisation — is exactly a fixed individual effect. One patient, one firm, one region, one instrument. That is why panel data combines a cross-section, sampling the ensemble, with a time dimension, sampling within each realisation: the cross-section supplies what no amount of time can."},
  {"t": "step", "h": "Second moments",
   "body": "Topic 7.2's sample ACF and topic 7.3's Yule–Walker estimates need the sample autocovariances to converge, which is ergodicity for SECOND moments and a stronger requirement than for the mean. For Gaussian processes γₖ → 0 delivers both, which is why the distinction rarely surfaces in practice — but it is a genuine distinction and worth knowing that it exists."},
  {"t": "def", "h": "What is and is not testable",
   "body": "Ergodicity is an asymptotic property of the process and cannot be established from a finite sample. What a sample can do is raise suspicion: autocorrelations that show no tendency to decay out to large lags, or a sample mean that drifts as the window is extended rather than settling. Judgement about the mechanism — is there a fixed individual effect? — usually does more than any test."}],
 "ask": {
  "q": "Ergodicity cannot be tested from a finite sample. What should that change about how you use it?",
  "nudge": "Is it a conclusion from data or an assumption about the mechanism?"}})

S.append({
 "kind": "guided", "id": "s8", "mins": 8,
 "title": "On your own — four parts",
 "objective": "Work the formulas and build a counterexample.",
 "problem": "(a) For an AR(1) with φ = 0.9 and σ² = 1, give the long-run variance and the asymptotic Var(ȳ₅₀). (b) Explain why the exact value 1.623 is below that. (c) Construct a stationary non-ergodic process whose limiting Var(ȳₙ) is 9. (d) For an AR(1) with φ = −0.8, give n_eff as a multiple of n.",
 "hints": [
  "For (a), σ²/(1 − φ)².",
  "For (b), what do the (1 − k/n) weights do at n = 50 when ρₖ decays slowly?",
  "For (c), adapt yₜ = Z + εₜ."],
 "answer": "(a) Long-run variance 100; Var(ȳ₅₀) ≈ 2.0. (b) The (1 − k/n) weights discount higher lags, and at n = 50 with slow decay the discount is substantial. (c) yₜ = Z + εₜ with Var(Z) = 9. (d) n_eff = 9n.",
 "check": "Part (d) is the surprising one: φ = −0.8 gives (1 − φ)/(1 + φ) = 1.8/0.2 = 9, so 200 observations are worth 1,800 independent ones. Strong negative autocorrelation makes consecutive observations offset, so the mean is estimated far more precisely than independence allows. Part (b) is worth noticing quantitatively: at φ = 0.9 the asymptotic figure overstates the variance by 23% at n = 50 but only 5% at n = 200, so the asymptotic approximation needs a reasonably long series when persistence is high.",
 "scenario": {
  "teaser": "A reviewer asks whether 10,000 observations is enough to be confident about a mean.",
  "title": "How many observations is enough",
  "body": [
   "A study reports the mean of a series of 10,000 observations with a standard error of σ̂/√10000 = σ̂/100. A reviewer asks whether that is right, given that the series is clearly autocorrelated.",
   "The answer depends entirely on how fast the autocorrelation decays, and the right correction is the long-run variance rather than γ₀. If the series behaves like an AR(1), the standard error should be multiplied by √((1+φ)/(1−φ)): a factor of 1.73 at φ = 0.5, 3 at φ = 0.8, 4.36 at φ = 0.9 and 6.24 at φ = 0.95. At the last of those, the honest standard error is more than six times the reported one, and 10,000 observations are worth about 256 independent ones.",
   "That is a large correction, but it is a correction — the estimate still converges, just more slowly. The reviewer's concern is answerable: estimate the long-run variance, report the corrected interval, and the inference stands.",
   "The situation is different if the series is not ergodic. Then there is no multiple of the standard error that fixes the problem, because the error does not shrink at all: the sample mean converges to the wrong thing. No correction to a standard error can repair an estimator that is inconsistent, and the only route is more realisations.",
   "So the practical question divides into two. Is the series ergodic, which is a judgement about the mechanism — is there a persistent fixed component attached to this particular realisation? And if so, how fast does it forget, which determines the size of the correction and is estimable from the data.",
   "The order matters. A long-run variance estimator applied to non-ergodic data will produce some number, and that number will be wrong in a way the data do not reveal. The ergodicity question has to be settled first, and it is settled by thinking about where the data came from."],
  "q": "Why can a standard-error correction rescue inference on a persistent ergodic series but not on a non-ergodic one?",
  "answer": "Because the two problems are different in kind. On a persistent but ergodic series the estimator is consistent — the sample mean does converge to the process mean — and the only error is that the usual standard error understates the uncertainty; replacing γ₀ with the long-run variance Σγₖ fixes that, and at φ = 0.95 the correction factor is √((1+φ)/(1−φ)) = 6.24. On a non-ergodic series the estimator is INCONSISTENT: the sample mean converges to μ + Z rather than μ, and the residual error Var(Z) does not shrink with n at all. No scaling of a standard error can repair a point estimate that converges to the wrong value, so the remedy is to sample the ensemble — observations from more realisations — rather than to lengthen the series. This is also why the ergodicity question must be settled before any long-run variance estimator is applied, since such an estimator will return a plausible-looking number either way."},
 "solution": [
  {"say": "(a) The persistent AR(1).",
   "math": "long-run variance = σ²/(1 − φ)² = 1/0.01 = 100\nVar(ȳ₅₀) ≈ 100/50 = 2.0\ncompare γ₀/n = (1/0.19)/50 = 5.2632/50 = 0.1053",
   "why": "So the true variance is about nineteen times the independence value. The sample mean of 50 observations of this process is a poor estimate — its standard deviation is √2 = 1.41, against a process standard deviation of √5.26 = 2.29."},
  {"say": "(b) Why the exact value is lower.",
   "math": "exact 1.623006 vs asymptotic 2.000000 — 19% lower\nat n = 200: exact 0.476316 vs 0.500000 — 5% lower",
   "why": "The exact formula weights lag k by (1 − k/n), which discounts the long lags that the asymptotic sum counts in full. When ρₖ decays slowly, much of the long-run variance sits at those discounted lags, so the shortfall is large on a short series and shrinks as n grows. Simulated values 1.636 and 0.479 confirm the exact figures rather than the asymptotic ones."},
  {"say": "(c) A non-ergodic process with limit 9.",
   "math": "yₜ = Z + εₜ,  Z ~ N(0, 9) drawn once per realisation\nγ₀ = 9 + σ², γₖ = 9 for k ≥ 1 — stationary\nVar(ȳₙ) = 9 + σ²/n → 9",
   "why": "Any Var(Z) = 9 works; the shock variance only affects γ₀ and the rate of approach, not the limit. The construction is general: a fixed draw present identically in every observation of a realisation is never averaged away."},
  {"say": "(d) Negative autocorrelation.",
   "math": "n_eff = n(1 − φ)/(1 + φ) = n(1.8)/(0.2) = 9n",
   "why": "Nine times the nominal sample size. Consecutive observations are strongly negatively correlated, so each pair's average is far less variable than a single observation — which is more information about the mean than independence provides, not less. The long-run variance σ²/(1 − φ)² = 1/3.24 = 0.309 is below σ², confirming it."}]})

S.append({
 "kind": "trapcheck", "id": "s9", "mins": 6,
 "title": "Six statements — verdict on each before you look",
 "objective": "Rule on the claims this topic turns on.",
 "intro": "Decide true or false on all six before revealing any.",
 "items": [
  {"claim": "Every weakly stationary process is ergodic.",
   "tf": False,
   "why": "False, and the counterexample is the point of the topic. yₜ = Z + εₜ with Z drawn once per realisation is stationary — mean 0, variance 2, γₖ = 1 for every k — yet Var(ȳₙ) → Var(Z) = 1 rather than 0, so the sample mean converges to Z and not to the process mean."},
  {"claim": "γₖ → 0 is sufficient for ergodicity for the mean.",
   "tf": True,
   "why": "True. If the autocovariances decay, distant stretches of one realisation are nearly uncorrelated, so averaging over time works and Var(ȳₙ) → 0. Absolute summability Σ|γₖ| < ∞ is a sharper sufficient condition and additionally gives the asymptotic variance."},
  {"claim": "Negative autocorrelation makes the sample mean less precise than independence would.",
   "tf": False,
   "why": "False — MORE precise. The long-run variance is γ₀(1 + φ)/(1 − φ), which at φ = −0.8 is γ₀/9, so n_eff = 9n. Consecutive observations offset each other, so their average is less variable than a single observation. Only positive autocorrelation costs information."},
  {"claim": "For an AR(1), the variance of the sample mean exceeds σ²/n by the factor 1/(1 − φ)².",
   "tf": True,
   "why": "True, relative to σ²/n: the long-run variance is σ²/(1 − φ)², which is 4 at φ = 0.5, 25 at 0.8 and 100 at 0.9. Note the factor relative to γ₀/n is different — it is (1 + φ)/(1 − φ), being 3, 9 and 19 respectively — so the comparison must specify which baseline is meant."},
  {"claim": "Ergodicity can be established from a sufficiently long sample.",
   "tf": False,
   "why": "False. It is an asymptotic property of the process, and a near-unit-root ergodic series and a non-ergodic one look alike over any finite window. A sample can raise suspicion — autocorrelations that never decay, a mean that drifts as the window extends — but the judgement rests on the mechanism, particularly whether a fixed component attaches to the realisation."},
  {"claim": "A finite-order MA process is always ergodic for the mean.",
   "tf": True,
   "why": "True. Its autocovariances are exactly zero beyond lag q, so γₖ → 0 holds trivially. Its long-run variance for an MA(1) under the minus convention is γ₀ + 2γ₁ = σ²(1 − θ)², which is smaller than γ₀ when θ > 0, so the mean is estimated more precisely than independence would allow."}]})

S.append({
 "kind": "guided", "id": "s10", "mins": 8,
 "title": "On your own — six quick values",
 "objective": "Compute at exam speed.",
 "problem": "σ² = 1 throughout. (a) AR(1), φ = 0.6: long-run variance. (b) Same, n_eff as a multiple of n. (c) AR(1), φ = 0.95, n = 400: asymptotic Var(ȳ). (d) yₜ = Z + εₜ, Var(Z) = 0.25: limit of Var(ȳₙ). (e) MA(1), θ = 0.5: long-run variance. (f) Is a random walk ergodic for the mean?",
 "hints": [
  "For (a) and (c), σ²/(1 − φ)².",
  "For (e), γ₀ + 2γ₁ = σ²(1 − θ)².",
  "For (f), is a random walk stationary?"],
 "answer": "(a) 1/0.16 = 6.25. (b) 0.25n, since (1−0.6)/(1+0.6) = 0.25. (c) Long-run variance 1/0.0025 = 400, so Var(ȳ₄₀₀) ≈ 400/400 = 1.0. (d) 0.25. (e) (1 − 0.5)² = 0.25. (f) The question does not arise — a random walk is not stationary.",
 "check": "Part (c) is worth doing carefully: σ²/(1−φ)² = 1/0.0025 = 400, so Var(ȳ₄₀₀) ≈ 400/400 = 1.0 — the variance of the sample mean of 400 observations equals the shock variance, and n_eff is only 400(0.05)/1.95 ≈ 10. Part (f) is the trap: ergodicity is defined for a STATIONARY process, and a random walk has a variance that grows with t, so it is not stationary, even though without drift its mean is constant. Topic 7.6 shows its sample mean does not settle at all.",
 "solution": [
  {"say": "(a), (b) and (c): the AR(1) cases.",
   "math": "φ=0.6: σ²/(1−φ)² = 1/0.16 = 6.25; n_eff = n(0.4)/(1.6) = 0.25n\nφ=0.95, n=400: 1/(0.05)² = 400; Var ≈ 400/400 = 1.0\n  n_eff = 400(0.05)/1.95 = 10.3",
   "why": "At φ = 0.95, four hundred observations are worth about ten independent ones, and the sample mean has a standard deviation of 1 against a process standard deviation of √10.26 = 3.2."},
  {"say": "(d) and (e): the other two processes.",
   "math": "Z + εₜ, Var(Z) = 0.25: Var(ȳₙ) = 0.25 + 1/n → 0.25\nMA(1), θ=0.5: γ₀ = 1.25, γ₁ = −0.5\n  long-run variance = 1.25 + 2(−0.5) = 0.25 = (1 − 0.5)²",
   "why": "The two limits coincide numerically at 0.25 but mean entirely different things: in (d) it is a floor the variance of the mean cannot go below, and in (e) it is the numerator of a variance that still shrinks as 0.25/n."},
  {"say": "(f) The random walk.",
   "math": "Var(yₜ) = tσ², growing without bound\n⟹ not stationary ⟹ ergodicity is not defined for it",
   "why": "Ergodicity is a property of stationary processes, so the question is ill-posed for a random walk. Topic 7.6 shows the sample mean of a random walk does not converge: it is itself a random quantity whose variance grows with n."}]})

S.append({
 "kind": "theory", "id": "s11", "mins": 6,
 "title": "What the rest of the module was assuming",
 "objective": "See ergodicity as the module's hidden premise.",
 "blocks": [
  {"t": "step", "h": "Identification (topic 7.2)",
   "body": "A sample ACF computed from one realisation is compared with a theoretical ACF defined as an ensemble expectation. That comparison is valid only if the sample autocovariances converge to the population ones — ergodicity for second moments. Every identification exercise in the module assumes it silently."},
  {"t": "step", "h": "Estimation (topic 7.3)",
   "body": "Yule–Walker estimation substitutes sample autocorrelations into equations derived for population ones. The substitution is justified by the same convergence. The consistency of the resulting estimates rests on ergodicity, not on stationarity alone."},
  {"t": "step", "h": "The autocovariance function (topic 7.4)",
   "body": "That topic computes γₖ as an ensemble quantity. Ergodicity is what makes those computed values comparable with anything measurable from data. Its results are used in this lesson in the other direction: the γₖ it derives are the inputs to the variance-of-the-mean formula."},
  {"t": "step", "h": "The spectrum (topic 7.7)",
   "body": "The periodogram is computed from one realisation and interpreted as an estimate of the spectral density, an ensemble quantity. Topic 7.7's finding that the periodogram's variability does NOT shrink with n is a separate issue — inconsistency at each frequency rather than non-ergodicity — but the interpretation still presumes ergodicity throughout."},
  {"t": "def", "h": "Why it is listed as its own topic",
   "body": "Because it is the assumption on which everything else rests, and because the counterexample is simple enough to state in a line and important enough to change how data are treated. A syllabus that taught estimation without ergodicity would be teaching a method with no justification."}],
 "ask": {
  "q": "Ergodicity underpins the whole module but is rarely mentioned in applied work. Is that a problem?",
  "nudge": "What kinds of data make it fail, and are those the data people usually have?"}})

S.append({
 "kind": "recall", "id": "s12", "mins": 2,
 "title": "Second recall — the parts most likely to fade",
 "objective": "Retrieve the formulas and the counterexample.",
 "intro": "Answer, then reveal.",
 "items": [
  {"q": "Give the exact variance of the sample mean of a stationary series.",
   "a": "(γ₀/n)[1 + 2Σ(k=1..n−1)(1 − k/n)ρₖ]."},
  {"q": "Give the long-run variance of an AR(1), two ways.",
   "a": "γ₀(1 + φ)/(1 − φ), which equals σ²/(1 − φ)²."},
  {"q": "Give the effective sample size for an AR(1).",
   "a": "Approximately n(1 − φ)/(1 + φ) — 66.7 at φ = 0.5 and n = 200, 22.2 at φ = 0.8."},
  {"q": "State the standard non-ergodic counterexample and its autocovariances.",
   "a": "yₜ = Z + εₜ with Z drawn once per realisation: γ₀ = 2, γₖ = 1 for all k ≥ 1, so ρₖ = 1/2 and never decays."},
  {"q": "What happens to Var(ȳₙ) in that example?",
   "a": "It converges to Var(Z) rather than 0, so the sample mean converges to Z, not the process mean."},
  {"q": "Does negative autocorrelation help or hurt the precision of the mean?",
   "a": "Helps — at φ = −0.8, n_eff = 9n."}]})

S.append({
 "kind": "summary", "id": "s13", "mins": 3,
 "title": "What you should now be able to do unaided",
 "objective": "Close the loop before the mastery test.",
 "body": [
  "Define ergodicity for the mean and give the equivalent condition Var(ȳₙ) → 0.",
  "Write down the exact variance of the sample mean and explain the (1 − k/n) weights.",
  "State the sufficient condition γₖ → 0 and say why decaying memory is what matters.",
  "Compute the long-run variance of an AR(1) and an MA(1), and the effective sample size.",
  "Produce the standard non-ergodic counterexample and verify it is stationary.",
  "Say why negative autocorrelation improves rather than degrades precision.",
  "Explain why no correction to a standard error can rescue non-ergodic data.",
  "Say which results in the rest of the module depend on ergodicity."]})

S.append({
 "kind": "theory", "id": "s14", "mins": 8, "ext": True,
 "title": "The variance formula derived, and the two sums compared",
 "objective": "See where the (1 − k/n) weights come from.",
 "blocks": [
  {"t": "step", "h": "Counting the pairs",
   "body": "Var(ȳₙ) = (1/n²)Var(Σyᵢ) = (1/n²)ΣᵢΣⱼγ|ᵢ₋ⱼ|. The double sum has n² terms. Of these, n have i = j and contribute γ₀. For each lag k from 1 to n−1 there are n − k ordered pairs with i − j = k and the same number with j − i = k, so 2(n − k) terms contribute γₖ."},
  {"t": "formula", "h": "Collecting by lag",
   "body": "    Var(ȳₙ) = (1/n²)[ nγ₀ + 2Σ(k=1..n−1)(n − k)γₖ ]\n            = (γ₀/n)[ 1 + 2Σ(k=1..n−1)(1 − k/n)ρₖ ].\nThe (1 − k/n) factor is simply the proportion of pairs available at lag k: all of them at lag 0, and none at lag n."},
  {"t": "step", "h": "Why the asymptotic form drops the weights",
   "body": "If Σ|γₖ| < ∞ the tail of the sum is negligible, so for large n the weights (1 − k/n) are close to 1 over the lags that matter and the sum tends to Σ(k≥1)γₖ. Hence nVar(ȳₙ) → γ₀ + 2Σγₖ = Σ(k=−∞..∞)γₖ. Without summability the argument fails, which is exactly the non-ergodic case."},
  {"t": "step", "h": "The counterexample in this language",
   "body": "With ρₖ = 1/2 for all k, the bracket is 1 + 2Σ(k=1..n−1)(1 − k/n)(1/2) = 1 + (n − 1) − (n − 1)/n ≈ n − 1. So Var(ȳₙ) ≈ (γ₀/n)(n − 1) → γ₀/2 × … — evaluating exactly with γ₀ = 2 gives Var(ȳₙ) = 1 + 1/n, matching the direct calculation. The bracket grows like n and cancels the 1/n, which is the algebraic signature of non-ergodicity."},
  {"t": "step", "h": "How large the finite-sample gap is",
   "body": "The weights always make the exact variance smaller than the asymptotic one for a positively autocorrelated process. At φ = 0.9 the gap is 19% at n = 50 (1.623 against 2.000) but only 5% at n = 200 (0.4763 against 0.5000). So the asymptotic formula needs a reasonably long series when persistence is high, and the exact formula is worth using when it is not. Simulation confirmed the exact values at 1.636 and 0.479."}],
 "ask": {
  "q": "The bracket grows like n in the non-ergodic case. Why does that make the (1 − k/n) weights irrelevant there?",
  "nudge": "Does discounting the high lags by a factor under 1 change an order of magnitude?"}})

S.append({
 "kind": "quiz", "id": "s15", "mins": 12,
 "title": "Mastery test",
 "objective": "Demonstrate it independently, on questions you have not seen.",
 "setId": "timeseries_t9_mastery"})

CORE = [s for s in S if not s.get("ext")]

LES = {
 "id": "timeseriest9",
 "topicId": "timeseries-t9",
 "moduleId": "timeseries",
 "title": "Ergodicity",
 "breadcrumb": "Time series → Foundations → Why one realisation is enough",
 "engine": "B",
 "engineName": "Time series — the assumption the rest of the module rests on",
 "version": "1.0",
 "status": "approved",
 "estMin": sum(s["mins"] for s in CORE),
 "objectives": [
  "Define ergodicity for the mean and give the equivalent condition Var(ȳₙ) → 0.",
  "Write down the exact variance of the sample mean and explain the (1 − k/n) weights.",
  "State the sufficient condition γₖ → 0 and say why decaying memory is what matters.",
  "Compute the long-run variance and effective sample size for an AR(1) and an MA(1).",
  "Produce the standard non-ergodic counterexample and verify it is stationary.",
  "Explain why no standard-error correction can rescue non-ergodic data."],
 "prereq": [
  {"id": "p1", "name": "Weak stationarity (topic 7.6)",
   "why": "Ergodicity is defined for stationary processes and is a strictly separate property from stationarity."},
  {"id": "p2", "name": "Variance of a sum of correlated variables",
   "why": "The whole calculation is the variance of a sample mean when the cross-covariances do not vanish."},
  {"id": "p3", "name": "Autocovariance of AR processes (topic 7.4)",
   "why": "Its γₖ are the inputs to the variance-of-the-mean formula, and ρₖ = φᵏ is what makes the sums tractable."},
  {"id": "p4", "name": "Convergence in probability",
   "why": "Ergodicity for the mean is a convergence statement, and the equivalence with Var(ȳₙ) → 0 uses unbiasedness."}],
 "traps": [
  "Stationary does NOT imply ergodic — yₜ = Z + εₜ is the counterexample.",
  "γₖ → 0 is sufficient, not necessary, so its failure does not prove non-ergodicity.",
  "Negative autocorrelation IMPROVES the precision of the mean: n_eff = 9n at φ = −0.8.",
  "Specify the baseline: the factor over σ²/n is 1/(1−φ)², over γ₀/n it is (1+φ)/(1−φ).",
  "Ergodicity cannot be established from a finite sample — it is an assumption about the mechanism.",
  "A random walk is not stationary, so the ergodicity question does not arise for it.",
  "No standard-error correction fixes non-ergodic data; the estimator is inconsistent, not merely imprecise.",
  "Ergodicity for the mean does not give ergodicity for second moments — they are separate."],
 "revision": {
  "sheet": [
   "ERGODIC FOR THE MEAN: ȳₙ → μ in probability. Equivalently, since ȳₙ is unbiased, Var(ȳₙ) → 0.",
   "Stationarity is about the ENSEMBLE at each time; ergodicity bridges ensemble and TIME averages.",
   "EXACT: Var(ȳₙ) = (1/n²)ΣᵢΣⱼγ|ᵢ₋ⱼ| = (γ₀/n)[1 + 2Σ(k=1..n−1)(1 − k/n)ρₖ].",
   "The (1 − k/n) factor is the proportion of pairs available at lag k. With independence the bracket is 1.",
   "SUFFICIENT CONDITION: γₖ → 0. Sharper: Σ|γₖ| < ∞, which also gives the asymptotic variance.",
   "ASYMPTOTIC: n Var(ȳₙ) → Σ(k=−∞..∞) γₖ = γ₀ + 2Σ(k≥1)γₖ — the LONG-RUN VARIANCE.",
   "AR(1): long-run variance = γ₀(1+φ)/(1−φ) = σ²/(1−φ)². At φ=0.8, σ²=1: 25.",
   "σ²/(1−φ)² is 4 at φ=0.5, 25 at 0.8, 100 at 0.9, 400 at 0.95 — relative to σ²/n.",
   "Relative to γ₀/n the factor is (1+φ)/(1−φ): 3, 9, 19, 39 at those values. State which baseline.",
   "EFFECTIVE SAMPLE SIZE ≈ n(1−φ)/(1+φ). At n=200: 66.7 at φ=0.5, 22.2 at 0.8, 10.5 at 0.9.",
   "That formula is asymptotic — exact at n=200 is 11.0 (φ=0.9) and 5.7 (φ=0.95) vs 10.5 and 5.1.",
   "Exact vs asymptotic Var(ȳₙ), σ²=1: φ=0.8 n=200 → 0.1222 vs 0.1250 (sim 0.1217).",
   "  φ=0.9 n=50 → 1.6230 vs 2.0000 (sim 1.6362); φ=0.9 n=200 → 0.4763 vs 0.5000 (sim 0.4788).",
   "The exact value is always BELOW the asymptotic one for positive autocorrelation — the weights discount.",
   "NEGATIVE autocorrelation HELPS: at φ = −0.8, (1−φ)/(1+φ) = 9, so n_eff = 9n.",
   "COUNTEREXAMPLE: yₜ = Z + εₜ, Z drawn ONCE per realisation, both standard normal.",
   "  Stationary: mean 0, γ₀ = 2, γₖ = 1 for all k ≥ 1 (so ρₖ = 1/2, never decaying).",
   "  ȳₙ = Z + ε̄ₙ → Z, so Var(ȳₙ) = 1 + 1/n → 1, NOT 0. Not ergodic.",
   "  Simulated: 1.0167 at n=100, 0.9901 at n=1000, 1.0412 at n=10000 — no decay.",
   "A finite MA is ALWAYS ergodic: γₖ = 0 beyond lag q. MA(1) long-run variance = σ²(1−θ)².",
   "Non-ergodicity means INCONSISTENCY, not imprecision — no standard-error correction helps.",
   "The fix for non-ergodicity is more REALISATIONS (panel data), not a longer series.",
   "Ergodicity for second moments is separate and stronger; for Gaussian processes γₖ → 0 gives both."],
  "cards": [
   ["Ergodic for the mean", "ȳₙ → μ; equivalently Var(ȳₙ) → 0"],
   ["Exact Var(ȳₙ)", "(γ₀/n)[1 + 2Σ(1 − k/n)ρₖ]"],
   ["Sufficient condition", "γₖ → 0 (sharper: Σ|γₖ| < ∞)"],
   ["Long-run variance", "Σ(k=−∞..∞) γₖ"],
   ["AR(1) long-run variance", "σ²/(1 − φ)²"],
   ["Effective sample size", "≈ n(1 − φ)/(1 + φ)"],
   ["Non-ergodic counterexample", "yₜ = Z + εₜ, Z fixed per realisation"],
   ["Its autocovariances", "γ₀ = 2, γₖ = 1 for all k ≥ 1"],
   ["Its Var(ȳₙ) limit", "Var(Z) = 1, not 0"],
   ["Negative φ", "Helps: n_eff = 9n at φ = −0.8"],
   ["Finite MA", "Always ergodic — γₖ = 0 beyond q"],
   ["Fix for non-ergodicity", "More realisations, not more time"]],
  "tricks": [
   "σ²/(1−φ)² is the quickest route to the long-run variance of an AR(1).",
   "Multiply a naive standard error by √((1+φ)/(1−φ)) to correct it: 3 at φ = 0.8, 6.24 at 0.95.",
   "A finite MA needs no check — its autocovariances vanish beyond its order.",
   "If the sample ACF shows no tendency to decay out to large lags, suspect non-ergodicity.",
   "Ask where the data came from: a fixed component attached to one unit is the usual culprit.",
   "The exact formula is worth using over the asymptotic one when n is small and φ large."],
  "shortcuts": [
   "1/(1−φ)² is 4, 25, 100, 400 at φ = 0.5, 0.8, 0.9, 0.95.",
   "(1+φ)/(1−φ) is 3, 9, 19, 39 at the same values.",
   "√39 = 6.24, the standard-error correction at φ = 0.95."],
  "remember": [
   "Stationary does not imply ergodic.",
   "The process must forget.",
   "Non-ergodicity is inconsistency, not imprecision."]},
 "howto": "Section 1's counterexample is the lesson: yₜ = Z + εₜ with Z drawn once per realisation is stationary by every test and yet its sample mean converges to the wrong thing, with a variance that never shrinks. Everything else follows from understanding that one example, so it comes before any formula. Section 3 then gives the definitions and the variance-of-the-mean calculation, and section 4 applies it to both an ergodic AR(1) and the counterexample side by side, which is where the contrast becomes quantitative. The figures in section 3's table are worth a minute: at φ = 0.9 and n = 200 the variance of the sample mean is eighteen times what independence would give, so the effective sample size is about ten. Section 7 is the applied half — standard errors understated by a factor of three at φ = 0.8, and why panel data exists. Section 8's scenario makes the distinction that matters most in practice: a persistent ergodic series needs a corrected standard error, while a non-ergodic one cannot be rescued by any correction, because the estimator is inconsistent rather than imprecise. If short of time, sections 1, 3 and 4 are the lesson. This topic deliberately does not repeat topic 7.6's stationarity definitions or topic 7.4's autocovariance derivations, though it uses both. The optional section derives the (1 − k/n) weights by counting pairs and shows the counterexample's bracket growing like n, which is the algebraic signature of non-ergodicity.",
 "refs": [
  {"title": "Time Series Analysis", "where": "Chapter 7.1 and 7.2",
   "site": "Hamilton", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "Ergodicity stated carefully with the variance-of-the-mean calculation and the long-run variance."},
  {"title": "Time Series Analysis and Its Applications", "where": "Chapter 1.4 and Appendix A",
   "site": "Shumway and Stoffer", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The mean-ergodic theorem and the conditions on the autocovariances, with the Gaussian case."},
  {"title": "Introduction to Statistical Time Series", "where": "Chapter on ergodic theorems",
   "site": "Fuller", "url": "", "type": "Textbook", "free": False,
   "checked": "2026-11-03",
   "why": "The standard non-ergodic counterexamples and the distinction between first- and second-moment ergodicity."},
  {"title": "Time Series Analysis", "where": "Weeks on stationarity and ergodicity",
   "site": "NPTEL / SWAYAM", "url": "https://archive.nptel.ac.in/courses/111104049",
   "type": "Video course", "free": True, "checked": "2026-11-03",
   "why": "Indian-syllabus treatment of ergodicity in the form NET sets it."}],
 "mastery": {
  "minQ": 10, "pass": 80, "draw": 10,
  "fmtMin": {"numeric": 70, "multi": 70},
  "diffMix": {"easy": 3, "moderate": 5, "hard": 2},
  "noHints": True, "retestDays": 7,
  "note": "Proposed platform settings, not an NTA rule. Overall 80%, with 70% floors on numerical and multi-statement items, answered without hints. Each paper is drawn to the mix below — 3 easy, 5 moderate, 2 hard — which models a NET-style paper; NTA publishes no official difficulty split."},
 "provenance": "Authored November 2026, the ninth lesson of the time-series module. No PYQ anchor of its own; the syllabus lists it, and it is the topic that answers the question every other time-series topic quietly assumes — why one realisation may be used to estimate features of the whole process. Scope was set against the lessons already built: topic 7.6 owns weak versus strict stationarity, 7.4 owns the autocovariance calculations whose results are used here, and this lesson owns ergodicity itself. Every figure was verified by simulation with 20,000 replications against the exact formula Var(ȳₙ) = (γ₀/n)[1 + 2Σ(1 − k/n)ρₖ]. At φ = 0.5: exact 0.077867 against simulated 0.077667 at n = 50, and 0.019867 against 0.019601 at n = 200. At φ = 0.8: 0.455556 against 0.457048 at n = 50, and 0.122222 against 0.121690 at n = 200. At φ = 0.9: 1.623006 against 1.636208 at n = 50, and 0.476316 against 0.478797 at n = 200. The asymptotic form n Var(ȳₙ) → σ²/(1 − φ)² was confirmed algebraically, since γ₀(1+φ)/(1−φ) reduces to it, and numerically — 0.080, 0.020, 0.500, 0.125, 2.000 and 0.500 for the six cases, each above the exact value as the (1 − k/n) discount requires. One point is flagged honestly in the lesson rather than smoothed over: the effective-sample-size formula n(1 − φ)/(1 + φ) is itself asymptotic, and at n = 200 the exact figures are 11.0 at φ = 0.9 and 5.7 at φ = 0.95 against the formula's 10.5 and 5.1 — so it is stated as approximate throughout. The non-ergodic counterexample yₜ = Z + εₜ with Z drawn once per realisation was verified to be stationary with γ₀ = 2 and γₖ = 1 at every lag, giving ρₖ = 1/2 which never decays, and its Var(ȳₙ) was simulated as 1.0167 at n = 100, 0.9901 at n = 1,000 and 1.0412 at n = 10,000 — converging to Var(Z) = 1 rather than to 0. That example is placed first in the lesson because it is the only thing in the topic that cannot be reconstructed from a formula, and the lesson develops it into the practical case of a fixed individual effect, which is why panel data methods exist. The lesson also makes a point of the fact that NEGATIVE autocorrelation improves the precision of the mean — n_eff = 9n at φ = −0.8 — since the instinct that all dependence costs information is wrong and is a natural distractor. Previous-year questions are stored separately and carry their exam cycle.",
 "scenes": S}

# ---------------------------------------------------------------- pool

def q(i, fmt, diff, stem, opts, ans, exp, **kw):
    d = {"id": "ts-t9-m-%02d" % i, "format": fmt, "topic": "timeseries-t9",
         "diff": diff, "stem": stem, "options": opts, "answer": ans, "explanation": exp}
    d.update(kw)
    return d

def verd(a, b, c, dd):
    return {"A": {"tf": a[0], "why": a[1]}, "B": {"tf": b[0], "why": b[1]},
            "C": {"tf": c[0], "why": c[1]}, "D": {"tf": dd[0], "why": dd[1]}}

I = []

# --- easy (6)
I.append(q(1, "single", "easy",
 "A stationary process is ergodic for the mean if:",
 ["the sample mean converges in probability to the process mean",
  "its mean is constant over time",
  "its variance is finite",
  "its autocorrelations are all positive"],
 "A",
 "Equivalently, since the sample mean is unbiased, if Var(ȳₙ) → 0. Option B is part of stationarity, which does NOT imply ergodicity — the two are separate properties, and yₜ = Z + εₜ satisfies the first without the second."))

I.append(q(2, "single", "easy",
 "Does weak stationarity imply ergodicity?",
 ["No — they are separate properties", "Yes, always",
  "Yes, for Gaussian processes only", "Only if the mean is zero"],
 "A",
 "The standard counterexample is yₜ = Z + εₜ with Z drawn once per realisation: it is stationary with mean 0, variance 2 and γₖ = 1 at every lag, yet its sample mean converges to Z rather than to 0. Stationarity concerns the ensemble at each time; ergodicity bridges ensemble and time averages."))

I.append(q(3, "single", "easy",
 "A sufficient condition for a stationary process to be ergodic for the mean is:",
 ["γₖ → 0 as k → ∞", "γₖ > 0 for all k",
  "γ₀ < ∞", "the process is Gaussian"],
 "A",
 "If the autocovariances decay, distant stretches of one realisation are nearly uncorrelated, so averaging over time works and Var(ȳₙ) → 0. The sharper sufficient condition Σ|γₖ| < ∞ additionally delivers the asymptotic variance. Note it is sufficient, not necessary."))

I.append(q(4, "numeric", "easy",
 "The variance of the sample mean of a stationary series equals:",
 ["(γ₀/n)[1 + 2Σ(1 − k/n)ρₖ]", "γ₀/n always",
  "γ₀/n²", "γ₀ × n"],
 "A",
 "The (1 − k/n) factor is the proportion of pairs available at lag k: there are n − k ordered pairs at that lag out of n possible. With independence every ρₖ is zero and the bracket reduces to 1, giving the familiar γ₀/n.",
 check="At n = 1 the formula must give γ₀, the variance of a single observation, which it does since the sum is empty."))

I.append(q(5, "numeric", "easy",
 "The long-run variance of an AR(1) with coefficient φ and shock variance σ² is:",
 ["σ²/(1 − φ)²", "σ²/(1 − φ²)", "σ²(1 − φ)²", "σ²/(1 + φ)"],
 "A",
 "It is γ₀(1 + φ)/(1 − φ), and since γ₀ = σ²/(1 − φ²) = σ²/((1−φ)(1+φ)) this reduces to σ²/(1 − φ)². At φ = 0.8 with σ² = 1 it is 25. Note option B is γ₀ itself, not the long-run variance.",
 check="At φ = 0 the two must coincide at σ², since the process is then white noise — and both formulas give σ²."))

I.append(q(6, "single", "easy",
 "In the process yₜ = Z + εₜ with Z drawn once per realisation, the sample mean converges to:",
 ["Z, the value drawn for that realisation", "0, the process mean",
  "the variance of Z", "nothing — it diverges"],
 "A",
 "ȳₙ = Z + ε̄ₙ, and ε̄ₙ → 0, so ȳₙ → Z. The realisation never forgets Z, so there is only ever one piece of information about the level however long the series runs. Simulated Var(ȳₙ) stayed at about 1 from n = 100 through n = 10,000."))

# --- moderate (10)
I.append(q(7, "numeric", "moderate",
 "For an AR(1) with φ = 0.8, σ² = 1 and n = 200, the asymptotic variance of the sample mean is:",
 ["0.125", "0.0139", "0.005", "25"],
 "A",
 "Long-run variance σ²/(1−φ)² = 1/0.04 = 25, so Var(ȳₙ) ≈ 25/200 = 0.125. The exact value is 0.122222 and the simulated 0.121690. Option B is γ₀/n = 2.7778/200, the value independence would give — nine times too small.",
 check="The exact figure must be slightly below the asymptotic one, since the (1 − k/n) weights discount the higher lags, and 0.1222 < 0.1250 ✓."))

I.append(q(8, "numeric", "moderate",
 "The effective sample size of an AR(1) series of n observations is approximately:",
 ["n(1 − φ)/(1 + φ)", "n(1 + φ)/(1 − φ)", "n(1 − φ²)", "n/φ"],
 "A",
 "At n = 200 this is 66.7 at φ = 0.5, 22.2 at φ = 0.8 and 10.5 at φ = 0.9. The formula is asymptotic: the exact figures at n = 200 are 11.0 at φ = 0.9 and 5.7 at φ = 0.95, so it is a guide rather than a precise count.",
 check="Positive autocorrelation must REDUCE the effective sample size, so the factor has to be below 1 for φ > 0 — which rules out option B at once."))

I.append(q(9, "single", "moderate",
 "In the process yₜ = Z + εₜ with Z and εₜ independent standard normals, Z drawn once per realisation, the autocovariance at lag k ≥ 1 is:",
 ["1, the variance of Z", "0", "2", "1/2"],
 "A",
 "Cov(Z + εₜ, Z + εₜ₋ₖ) = Var(Z) = 1, since the ε terms are independent of each other and of Z. The variance is γ₀ = 1 + 1 = 2, so ρₖ = 1/2 at every lag — never decaying, which is why the process is not ergodic. Option D is the autoCORRELATION, not the autocovariance."))

I.append(q(10, "single", "moderate",
 "For an AR(1) with φ = −0.8, the variance of the sample mean compared with γ₀/n is:",
 ["smaller — the effective sample size is 9n", "larger by a factor of 9",
  "the same", "undefined"],
 "A",
 "The factor is (1 + φ)/(1 − φ) = 0.2/1.8 = 1/9, so the variance is a NINTH of the independence value and n_eff = 9n. Consecutive observations are strongly negatively correlated, so they offset each other and their average is less variable than a single observation. Only positive autocorrelation costs information."))

I.append(q(11, "multi", "moderate",
 "Consider ergodicity and its consequences.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true — the counterexample establishes it. B is true: a finite MA has γₖ exactly zero beyond lag q. C is true, and it is the key practical distinction. D is false — negative autocorrelation improves precision, giving n_eff = 9n at φ = −0.8.",
 statements=["A stationary process need not be ergodic.",
             "A finite-order MA process is always ergodic for the mean.",
             "Non-ergodicity makes the sample mean inconsistent, not merely imprecise.",
             "Any autocorrelation, of either sign, reduces the precision of the sample mean."],
 verdicts=verd(
  (True, "True. yₜ = Z + εₜ with Z fixed per realisation is stationary with γ₀ = 2 and γₖ = 1 at every lag, yet Var(ȳₙ) → Var(Z) = 1 rather than 0."),
  (True, "True: γₖ is exactly zero beyond lag q, so the sufficient condition γₖ → 0 holds trivially. The MA(1) long-run variance is σ²(1 − θ)²."),
  (True, "True, and it is why no standard-error correction helps: the sample mean converges to μ + Z rather than μ, and scaling a standard error cannot repair a point estimate that converges to the wrong value."),
  (False, "False. Negative autocorrelation IMPROVES precision — the factor (1+φ)/(1−φ) is 1/9 at φ = −0.8, so n_eff = 9n. Consecutive observations offset each other, which is more informative than independence."))))

I.append(q(12, "numeric", "moderate",
 "For an AR(1) with φ = 0.95, by what factor should a naive standard error σ̂/√n be multiplied?",
 ["about 6.24", "about 39", "about 20", "about 1.95"],
 "A",
 "The variance correction relative to γ₀/n is (1 + φ)/(1 − φ) = 1.95/0.05 = 39, so the STANDARD ERROR correction is √39 = 6.245. Option B is the variance factor, not the standard-error factor — confusing the two is the natural error here.",
 check="A standard-error multiplier must be the square root of a variance multiplier, so it has to be the smaller of the two candidates."))

I.append(q(13, "single", "moderate",
 "An analyst has 50,000 readings from a single instrument with a fixed unknown calibration offset. To estimate the underlying quantity more precisely, the best route is:",
 ["readings from more instruments", "more readings from the same instrument",
  "a longer moving average of the existing readings", "a higher-order ARIMA model"],
 "A",
 "The readings are μ + Z + εₜ with Z the instrument's offset, so the sample mean converges to μ + Z and the residual error Var(Z) does not shrink with n. Averaging cannot touch a component present identically in every observation. Reducing it requires sampling the ENSEMBLE — more instruments — which is exactly why panel data combines a cross-section with a time dimension."))

I.append(q(14, "single", "moderate",
 "Can ergodicity be established from a finite sample?",
 ["No — it is an asymptotic property, and near-unit-root ergodic data look like non-ergodic data",
  "Yes, by testing whether the autocorrelations are zero",
  "Yes, by a Dickey–Fuller test",
  "Yes, provided the sample exceeds 1,000 observations"],
 "A",
 "At φ = 0.99 the autocorrelations look flat over twenty lags although they do eventually reach zero — ρ₅₀₀ = 0.0066 — whereas the non-ergodic example's ρₖ = 1/2 never moves. No finite window distinguishes them. A sample can raise suspicion, but the judgement rests on the mechanism: is there a fixed component attached to this realisation?"))

I.append(q(15, "numeric", "moderate",
 "For an MA(1) with yₜ = εₜ − θεₜ₋₁ and θ = 0.5, the long-run variance is:",
 ["0.25σ²", "1.25σ²", "0.75σ²", "2.25σ²"],
 "A",
 "γ₀ = σ²(1 + θ²) = 1.25σ² and γ₁ = −θσ² = −0.5σ², so the long-run variance is γ₀ + 2γ₁ = 1.25σ² − σ² = 0.25σ² = σ²(1 − θ)². The negative γ₁ reduces it well below γ₀, so the mean is estimated more precisely than independence would allow.",
 check="Option B is γ₀ itself, which would be the answer only if γ₁ were zero."))

I.append(q(16, "single", "moderate",
 "Is a random walk ergodic for the mean?",
 ["The question does not arise — a random walk is not stationary",
  "Yes, since its increments are independent",
  "No, because its autocorrelations do not decay",
  "Yes, but only asymptotically"],
 "A",
 "Ergodicity is defined for stationary processes. A random walk has Var(yₜ) = tσ², growing without bound, so it is not stationary, and topic 7.6 shows that its sample mean does not settle at all. Option C gives a reason that sounds right but applies to a stationary non-ergodic process, not to a non-stationary one."))

# --- hard (4)
I.append(q(17, "multi", "hard",
 "Consider the variance-of-the-mean formula in detail.",
 ["A, B and C only", "A and C only", "B and D only", "A, B, C and D"],
 "A",
 "A is true — n − k ordered pairs out of n at each lag. B is true and is the finite-sample discount. C is true, and it is the algebraic signature of non-ergodicity. D is false: ergodicity for second moments is a separate and stronger requirement.",
 statements=["The (1 − k/n) weight is the proportion of observation pairs available at lag k.",
             "For a positively autocorrelated process the exact variance is below the asymptotic one.",
             "In the non-ergodic counterexample the bracket grows like n, cancelling the 1/n.",
             "Ergodicity for the mean implies ergodicity for second moments."],
 verdicts=verd(
  (True, "True. The double sum has n − k ordered pairs with i − j = k and the same with j − i = k, out of n² terms in all, which collects to the (1 − k/n) factor."),
  (True, "True — the weights discount the higher lags that the asymptotic sum counts in full. At φ = 0.9 the gap is 19% at n = 50 (1.623 against 2.000) but only 5% at n = 200 (0.4763 against 0.5000)."),
  (True, "True. With ρₖ = 1/2 at every lag the bracket is 1 + (n − 1)/2 = (n + 1)/2, so Var(ȳₙ) = (γ₀/n)(n + 1)/2 tends to a positive constant — exactly 1 + 1/n with γ₀ = 2, matching the direct calculation."),
  (False, "False — they are separate, and the second needs conditions on fourth moments. For a Gaussian stationary process γₖ → 0 delivers both, which is why the distinction rarely surfaces, but it is a genuine one."))))

I.append(q(18, "numeric", "hard",
 "For an AR(1) with φ = 0.9, σ² = 1 and n = 50, the exact variance of the sample mean is 1.623 while the asymptotic formula gives 2.000. The 19% gap arises because:",
 ["the (1 − k/n) weights discount the long lags, which carry much of the long-run variance",
  "the asymptotic formula is wrong",
  "the simulation was too short",
  "the process is not ergodic at n = 50"],
 "A",
 "When ρₖ = 0.9ᵏ decays slowly, a large share of Σγₖ sits at lags that the exact formula discounts by (1 − k/50) and the asymptotic sum counts in full. The gap shrinks to 5% at n = 200, so the asymptotic approximation needs a reasonably long series when persistence is high. Simulation gave 1.636, confirming the exact value.",
 check="The exact value must be the smaller of the two for a positively autocorrelated process, since every weight is at most 1."))

I.append(q(19, "single", "hard",
 "A series is persistent and ergodic. A colleague suggests a Newey–West long-run variance estimator; another says the data may have a fixed individual effect. Which concern must be resolved first?",
 ["the individual effect — a long-run variance estimator returns a plausible number either way",
  "the long-run variance, since it is estimable from the data",
  "neither, since both corrections can be applied together",
  "whichever gives the smaller standard error"],
 "A",
 "The two problems differ in kind. A persistent ergodic series has a consistent sample mean and merely an understated standard error, which the estimator corrects. A non-ergodic series has an INCONSISTENT sample mean, and no scaling of a standard error repairs a point estimate converging to the wrong value — yet the estimator will still return a number, wrong in a way the data do not reveal. So ergodicity has to be settled first, by thinking about where the data came from."))

I.append(q(20, "single", "hard",
 "Why is ergodicity listed as a syllabus topic in its own right rather than mentioned in passing?",
 ["because it is the assumption on which identification, estimation and forecasting all rest",
  "because it is difficult to compute",
  "because it is needed only for Gaussian processes",
  "because it replaces stationarity"],
 "A",
 "A sample ACF compared with a theoretical one, Yule–Walker estimates substituted from sample autocorrelations, a periodogram read as a spectral density — each takes a time average from one realisation as standing in for an ensemble expectation, and each is justified by ergodicity rather than by stationarity. Teaching estimation without it would be teaching a method with no justification."))

LET = "ABCD"
WANT = {"ts-t9-m-01": "C", "ts-t9-m-02": "B", "ts-t9-m-03": "D",
        "ts-t9-m-04": "C", "ts-t9-m-05": "B", "ts-t9-m-06": "D",
        "ts-t9-m-07": "C", "ts-t9-m-08": "B", "ts-t9-m-09": "D",
        "ts-t9-m-10": "C", "ts-t9-m-12": "B", "ts-t9-m-13": "D",
        "ts-t9-m-14": "C", "ts-t9-m-15": "B", "ts-t9-m-16": "D",
        "ts-t9-m-18": "C", "ts-t9-m-19": "B", "ts-t9-m-20": "D"}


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
 "moduleId": "timeseries", "topicId": "timeseries-t9", "source": "mastery",
 "label": "Ergodicity — mastery test (unseen)",
 "count": len(I), "items": I}

os.makedirs("seed", exist_ok=True)
with io.open(OUT, "w", encoding="utf-8") as f:
    json.dump(LES, f, ensure_ascii=False, indent=1)
with io.open(POOL, "w", encoding="utf-8") as f:
    json.dump(POOLD, f, ensure_ascii=False, indent=1)

print("wrote %s: %d scenes (%d core), estMin %d" % (OUT, len(S), len(CORE), LES["estMin"]))
print("wrote %s: %d items" % (POOL, len(I)))
