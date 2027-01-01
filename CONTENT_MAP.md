# Content map

Generated from `seed/` by `node tools/content.js map`; never edit by hand. It is rebuilt from production after every merge and published on the `content-map` branch.
Past-paper links come from a lesson's `anchors` field, its provenance text (read as paper `j26`) and variant-bank `srcQ`/`srcPaper` fields, so treat them as a guide.

## At a glance

- **150 lessons** cover **150 of 264 catalog topics** in 31 modules (14 have at least one lesson).
- **150 mastery pools** (3000 questions), **29 previous-year variant banks** (1050 questions), **337 practice sets**, and **1 past paper** (`j26`).
- Past paper `j26` (UGC NET June 2026 — Paper 2, questions 1–50 (actual paper)): 50 questions, 34 answered wrongly; named by a lesson **50/50**; with a variant bank **50/50**; with neither **0**.

## Modules, ranked by marks still without a lesson

| Module | Unit | Marks | Topics | With lesson | Marks without a lesson |
|---|---|---|---|---|---|
| `pe1` Foundations, history and sociology of physical education | 1 | 20 | 10 | 0 | 20.2 |
| `pe9` Test, measurement and evaluation | 9 | 20 | 10 | 0 | 20.2 |
| `pe4` Sports psychology | 4 | 20 | 9 | 0 | 20.2 |
| `pe5` Professional preparation and curriculum | 5 | 20 | 9 | 0 | 20.1 |
| `pe6` Health education and nutrition | 6 | 20 | 10 | 0 | 20.0 |
| `p1-highered` Higher education and national integration | P1-9 | 20 | 6 | 0 | 19.8 |
| `pe7` Sports training | 7 | 20 | 10 | 0 | 19.8 |
| `pe8` Research methods and statistics | 8 | 20 | 10 | 0 | 19.8 |
| `pe10` Sports management | 10 | 20 | 8 | 0 | 19.8 |
| `p1-ict` ICT | P1-7 | 12 | 4 | 0 | 12.0 |
| `p1-logical` Logical reasoning | P1-5 | 12 | 5 | 0 | 12.0 |
| `p1-mathreason` Mathematical reasoning and aptitude | P1-4 | 12 | 4 | 0 | 12.0 |
| `p1-di` Data interpretation | P1-6 | 10 | 4 | 0 | 10.0 |
| `p1-environment` People, development and environment | P1-8 | 10 | 4 | 0 | 10.0 |
| `p1-teaching` Teaching aptitude | P1-1 | 10 | 4 | 0 | 10.0 |
| `p1-communication` Communication | P1-3 | 8 | 3 | 0 | 8.1 |
| `p1-research` Research aptitude | P1-2 | 6 | 4 | 0 | 6.0 |
| `design` Design of experiments | 3B | 10 | 8 | 8 | 0.0 |
| `inference` Statistical inference | 4 | 34 | 17 | 17 | 0.0 |
| `maths` Mathematics | 2 | 18 | 16 | 16 | 0.0 |
| `multivariate` Multivariate analysis | 8 | 18 | 9 | 9 | 0.0 |
| `nonparam` Nonparametric methods | 5 | 6 | 8 | 8 | 0.0 |
| `official` Official statistics | 10A | 8 | 5 | 5 | 0.0 |
| `pe2` Exercise physiology | 2 | 20 | 10 | 10 | 0.0 |
| `pe3` Kinesiology and biomechanics | 3 | 20 | 10 | 10 | 0.0 |
| `probability` Probability and distributions | 1 | 22 | 13 | 13 | 0.0 |
| `regression` Regression and linear models | 6 | 22 | 15 | 15 | 0.0 |
| `rprog` R programming | 10B | 12 | 9 | 9 | 0.0 |
| `sampling` Sampling theory | 3A | 10 | 10 | 10 | 0.0 |
| `stochastic` Stochastic processes | 9 | 20 | 9 | 9 | 0.0 |
| `timeseries` Time series | 7 | 20 | 11 | 11 | 0.0 |

## Topics (one row per catalog topic)

`extent` and `imp` come from the catalog; `marks` is the topic's expected marks.

| Topic | Name | Extent | Imp | Marks | Lesson | Pool | Past-paper Qs named | Authoring script | Verification |
|---|---|---|---|---|---|---|---|---|---|
| `inference-t1` | Sufficiency, factorisation, minimal sufficiency | Derive | 3 | 2.8 | v4.17 · 104 min · 17 scenes (`seed/lesson_t1.json`) | 20 items (`seed/inference_t1_mastery.json`) | j26 Q6 | `lesson_t1.py` | `verify_csir_pyq.py`, `verify_inference_t13_twomeans.py`, `verify_mastery_worked.py` |
| `inference-t2` | Completeness, exponential families, ancillarity, Basu | Derive | 3 | 2.8 | v1.17 · 51 min · 14 scenes (`seed/lesson_t2.json`) | 20 items (`seed/inference_t2_mastery.json`) |  | none | `verify_csir_pyq.py`, `verify_mastery_worked.py` |
| `inference-t3` | Rao–Blackwell and Lehmann–Scheffé | Derive | 3 | 2.8 | v1.18 · 58 min · 15 scenes (`seed/lesson_t3.json`) | 20 items (`seed/inference_t3_mastery.json`) | j26 Q40, j26 Q41 | none | `verify_csir_pyq.py`, `verify_inference_t3_unbiased.py`, `verify_mastery_worked.py` |
| `inference-t4` | MLE: computation, invariance, properties | Derive | 3 | 2.8 | v1.23 · 46 min · 17 scenes (`seed/lesson_mle.json`) | 20 items (`seed/inference_t4_mastery.json`) | j26 Q40, j26 Q41 | none | `verify_csir_pyq.py`, `verify_inference_t4.py`, `verify_mastery_worked.py` |
| `inference-t5` | Method of moments, minimum chi-square, least squares | Apply | 2 | 1.8 | v1.24 · 51 min · 16 scenes (`seed/lesson_t5.json`) | 20 items (`seed/inference_t5_mastery.json`) |  | none | `verify_csir_pyq.py`, `verify_mastery_worked.py` |
| `inference-t6` | Cramér–Rao bound and Fisher information | Apply | 3 | 2.8 | v1.17 · 51 min · 14 scenes (`seed/lesson_t6.json`) | 20 items (`seed/inference_t6_mastery.json`) |  | none | `verify_mastery_worked.py` |
| `inference-t7` | Bayesian estimation and conjugate priors | Apply | 2 | 1.8 | v1.18 · 101 min · 16 scenes (`seed/lesson_t7.json`) | 20 items (`seed/inference_t7_mastery.json`) |  | `lesson_t7.py` | `verify_csir_pyq.py`, `verify_mastery_worked.py` |
| `inference-t8` | Decision theory: loss, risk, admissibility, minimax | State | 1 | 0.9 | v1.16 · 93 min · 14 scenes (`seed/lesson_t8.json`) | 20 items (`seed/inference_t8_mastery.json`) |  | `lesson_t8.py` | `verify_mastery_worked.py` |
| `inference-t9` | Neyman–Pearson, MLR, UMP, when UMP fails | State | 3 | 2.8 | v1.15 · 56 min · 14 scenes (`seed/lesson_t9.json`) | 20 items (`seed/inference_t9_mastery.json`) | j26 Q14 | none | `verify_mastery_worked.py` |
| `inference-t10` | Likelihood ratio test and Wilks | State | 2 | 1.8 | v1.17 · 108 min · 18 scenes (`seed/lesson_t10.json`) | 20 items (`seed/inference_t10_mastery.json`) | j26 Q30, j26 Q31 | `lesson_t10.py` | `verify_mastery_worked.py` |
| `inference-t11` | SPRT | State | 1 | 0.9 | v1.15 · 106 min · 17 scenes (`seed/lesson_t11.json`) | 20 items (`seed/inference_t11_mastery.json`) |  | `lesson_t11.py` | `verify_mastery_worked.py` |
| `inference-t12` | Size and power computation | Derive | 2 | 1.8 | v1.16 · 99 min · 16 scenes (`seed/lesson_t12.json`) | 20 items (`seed/inference_t12_mastery.json`) | j26 Q39, j26 Q43, j26 Q49 | `lesson_t12.py` | `verify_mastery_worked.py` |
| `inference-t13` | Confidence intervals and pivots | Derive | 2 | 1.8 | v1.22 · 113 min · 18 scenes (`seed/lesson_t13.json`) | 20 items (`seed/inference_t13_mastery.json`) | j26 Q10 | `lesson_t13.py` | `verify_csir_pyq.py`, `verify_inference_t13_twomeans.py`, `verify_mastery_worked.py` |
| `inference-t14` | Chi-square goodness of fit | Derive | 2 | 1.8 | v1.16 · 98 min · 16 scenes (`seed/lesson_t14.json`) | 20 items (`seed/inference_t14_mastery.json`) | j26 Q28, j26 Q29 | `lesson_t14.py` | `verify_mastery_worked.py` |
| `inference-t15` | Choosing the right test | Recall | 1 | 0.9 | v1.14 · 106 min · 17 scenes (`seed/lesson_t15.json`) | 20 items (`seed/inference_t15_mastery.json`) | j26 Q33, j26 Q43 | `lesson_t15.py` | `verify_mastery_worked.py` |
| `inference-t16` | Contingency tables: independence and homogeneity | Apply | 2 | 1.8 | v1.16 · 98 min · 16 scenes (`seed/lesson_t16.json`) | 20 items (`seed/inference_t16_mastery.json`) | j26 Q29, j26 Q33 | `lesson_t16.py` | `verify_mastery_worked.py` |
| `inference-t17` | UMP unbiased and UMP invariant tests | Derive | 2 | 1.8 | v1.15 · 98 min · 16 scenes (`seed/lesson_t17.json`) | 20 items (`seed/inference_t17_mastery.json`) | j26 Q14 | `lesson_t17.py` | `verify_mastery_worked.py` |
| `probability-t1` | Order statistics | Derive | 2 | 1.7 | v1.16 · 98 min · 16 scenes (`seed/lesson_pr1.json`) | 20 items (`seed/probability_t1_mastery.json`) | j26 Q13, j26 Q32 | `lesson_pr1.py` | `verify_mastery_worked.py` |
| `probability-t2` | Conditional distributions | Derive | 2 | 1.7 | v1.8 · 95 min · 13 scenes (`seed/lesson_pr2.json`) | 20 items (`seed/probability_t2_mastery.json`) |  | none | `verify_mastery_worked.py` |
| `probability-t3` | Conditional expectation, total variance, mixtures | Derive | 2 | 1.7 | v1.16 · 100 min · 18 scenes (`seed/lesson_pr3.json`) | 20 items (`seed/probability_t3_mastery.json`) | j26 Q45, j26 Q46 | `lesson_pr3.py` | `verify_mastery_worked.py` |
| `probability-t4` | MGFs, cumulants, central moments | Derive | 2 | 1.7 | v1.12 · 116 min · 16 scenes (`seed/lesson_pr4.json`) | 20 items (`seed/probability_t4_mastery.json`) |  | none | `verify_lesson_gaps2.py`, `verify_mastery_worked.py` |
| `probability-t5` | Standard discrete distributions | Recall | 2 | 1.7 | v1.20 · 100 min · 18 scenes (`seed/lesson_pr5.json`) | 20 items (`seed/probability_t5_mastery.json`) | j26 Q6 | `lesson_pr5.py` | `verify_mastery_worked.py` |
| `probability-t6` | Standard continuous distributions | Apply | 2 | 1.7 | v1.13 · 132 min · 18 scenes (`seed/lesson_pr6.json`) | 20 items (`seed/probability_t6_mastery.json`) |  | none | `verify_intake_lognormal_pareto.py`, `verify_mastery_worked.py` |
| `probability-t7` | Jensen, Markov, Chebyshev, Cauchy–Schwarz | State | 2 | 1.7 | v1.17 · 100 min · 17 scenes (`seed/lesson_pr7.json`) | 20 items (`seed/probability_t7_mastery.json`) | j26 Q31 | `lesson_pr7.py` | `verify_mastery_worked.py` |
| `probability-t8` | Independence and inclusion–exclusion | Apply | 2 | 1.7 | v1.19 · 123 min · 18 scenes (`seed/lesson_pr8.json`) | 20 items (`seed/probability_t8_mastery.json`) | j26 Q34 | `lesson_pr8.py` | `verify_csir_pyq.py`, `verify_lesson_gaps.py`, `verify_mastery_worked.py` |
| `probability-t9` | Convergence, WLLN, SLLN, CLT | State | 2 | 1.7 | v1.11 · 123 min · 17 scenes (`seed/lesson_pr9.json`) | 20 items (`seed/probability_t9_mastery.json`) |  | none | `verify_mastery_worked.py` |
| `probability-t10` | Transformations and Jacobians | Derive | 2 | 1.7 | v1.14 · 100 min · 17 scenes (`seed/lesson_pr10.json`) | 20 items (`seed/probability_t10_mastery.json`) | j26 Q25 | `lesson_pr10.py` | `verify_mastery_worked.py` |
| `probability-t11` | Characteristic functions | State | 2 | 1.7 | v1.8 · 100 min · 14 scenes (`seed/lesson_pr11.json`) | 20 items (`seed/probability_t11_mastery.json`) |  | none | `verify_mastery_worked.py` |
| `probability-t12` | Bayes theorem and conditional probability | Apply | 2 | 1.7 | v1.10 · 95 min · 18 scenes (`seed/lesson_pr12.json`) | 20 items (`seed/probability_t12_mastery.json`) |  | none | `verify_mastery_worked.py` |
| `probability-t13` | Sampling distributions: t, chi-square and F | Derive | 2 | 1.7 | v1.18 · 105 min · 18 scenes (`seed/lesson_pr13.json`) | 20 items (`seed/probability_t13_mastery.json`) | j26 Q46 | `lesson_pr13.py` | `verify_mastery_worked.py` |
| `regression-t1` | Hat matrix, residual maker, quadratic forms | Derive | 2 | 1.5 | v1.11 · 100 min · 16 scenes (`seed/lesson_rg1.json`) | 20 items (`seed/regression_t1_mastery.json`) | j26 Q5, j26 Q9 | `lesson_rg1.py` | `verify_mastery_worked.py`, `verify_regression_t1.py`, `verify_regression_t10.py`, `verify_regression_t11.py`, `verify_regression_t12.py`, `verify_regression_t13.py`, `verify_regression_t14.py`, `verify_regression_t15.py`, `verify_regression_t1_t4.py` |
| `regression-t2` | Gauss–Markov, BLUE, estimability | Derive | 2 | 1.5 | v4.16 · 106 min · 18 scenes (`seed/lesson_rg2.json`) | 20 items (`seed/regression_t2_mastery.json`) | j26 Q11 | `lesson_rg2.py` | `verify_csir_pyq.py`, `verify_mastery_worked.py`, `verify_regression_t2.py` |
| `regression-t3` | ANOVA decomposition and the F test from R² | Derive | 2 | 1.5 | v1.12 · 109 min · 18 scenes (`seed/lesson_rg3.json`) | 20 items (`seed/regression_t3_mastery.json`) | j26 Q9 | `lesson_rg3.py` | `verify_mastery_worked.py`, `verify_regression_t3.py` |
| `regression-t4` | R², adjusted R², model comparison | Apply | 2 | 1.5 | v1.12 · 107 min · 18 scenes (`seed/lesson_rg4.json`) | 20 items (`seed/regression_t4_mastery.json`) | j26 Q9, j26 Q15 | `lesson_rg4.py` | `verify_csir_pyq.py`, `verify_mastery_worked.py`, `verify_regression_t4.py` |
| `regression-t5` | Multicollinearity | State | 2 | 1.5 | v1.13 · 90 min · 16 scenes (`seed/lesson_rg5.json`) | 20 items (`seed/regression_t5_mastery.json`) | j26 Q38 | `lesson_rg5.py` | `verify_lesson_gaps.py`, `verify_mastery_worked.py`, `verify_regression_t5.py` |
| `regression-t7` | Heteroscedasticity and GLS | State | 2 | 1.5 | v4.11 · 105 min · 16 scenes (`seed/lesson_rg7.json`) | 20 items (`seed/regression_t7_mastery.json`) |  | none | `verify_csir_pyq.py`, `verify_mastery_worked.py`, `verify_regression_t7.py` |
| `regression-t6` | Autocorrelation and Durbin–Watson | Apply | 2 | 1.5 | v4.11 · 100 min · 16 scenes (`seed/lesson_rg6.json`) | 20 items (`seed/regression_t6_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t6.py` |
| `regression-t8` | Endogeneity and instrumental variables | State | 2 | 1.5 | v1.9 · 92 min · 15 scenes (`seed/lesson_rg8.json`) | 20 items (`seed/regression_t8_mastery.json`) | j26 Q9, j26 Q11, j26 Q38 | none | `verify_mastery_worked.py`, `verify_regression_t8.py` |
| `regression-t9` | Identification in simultaneous equations | Apply | 2 | 1.5 | v1.10 · 92 min · 15 scenes (`seed/lesson_rg9.json`) | 20 items (`seed/regression_t9_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t9.py` |
| `regression-t10` | Two-stage least squares | State | 2 | 1.5 | v1.10 · 92 min · 15 scenes (`seed/lesson_rg10.json`) | 20 items (`seed/regression_t10_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t10.py` |
| `regression-t11` | Indicator and dummy variables | Apply | 2 | 1.5 | v1.8 · 93 min · 15 scenes (`seed/lesson_rg11.json`) | 20 items (`seed/regression_t11_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t11.py` |
| `regression-t12` | Logistic regression models | Apply | 2 | 1.5 | v1.7 · 92 min · 15 scenes (`seed/lesson_rg12.json`) | 20 items (`seed/regression_t12_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t12.py` |
| `regression-t13` | Restricted regression: exact, stochastic and mixed restrictions | Derive | 2 | 1.5 | v1.10 · 92 min · 16 scenes (`seed/lesson_rg13.json`) | 20 items (`seed/regression_t13_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t13.py` |
| `regression-t14` | Errors in variables and stochastic regressors | Derive | 2 | 1.5 | v1.11 · 107 min · 17 scenes (`seed/lesson_rg14.json`) | 20 items (`seed/regression_t14_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t14.py` |
| `regression-t15` | k-class estimators | Recall | 2 | 1.5 | v1.7 · 92 min · 15 scenes (`seed/lesson_rg15.json`) | 20 items (`seed/regression_t15_mastery.json`) |  | none | `verify_mastery_worked.py`, `verify_regression_t15.py` |
| `stochastic-t1` | Markov chains: n-step, Chapman–Kolmogorov | Derive | 2 | 2.2 | v1.11 · 108 min · 18 scenes (`seed/lesson_stochastic_t1.json`) | 20 items (`seed/stochastic_t1_mastery.json`) |  | `lesson_stochastic_t1.py` | `verify_markov_chains_2.py`, `verify_stochastic_t1.py` |
| `stochastic-t2` | Stationary distribution | Derive | 2 | 2.2 | v4.15 · 122 min · 18 scenes (`seed/lesson_stochastic_t2.json`) | 20 items (`seed/stochastic_t2_mastery.json`) |  | `lesson_stochastic_t2.py` | `verify_stochastic_t2.py` |
| `stochastic-t3` | First passage and first return, mean passage time | Derive | 2 | 2.2 | v4.17 · 96 min · 13 scenes (`seed/lesson_stochastic_t3.json`) | 20 items (`seed/stochastic_t3_mastery.json`) |  | `lesson_stochastic_t3.py` | `verify_lesson_gaps.py`, `verify_stochastic_t3.py` |
| `stochastic-t4` | Classification of states | State | 2 | 2.2 | v4.13 · 98 min · 14 scenes (`seed/lesson_stochastic_t4.json`) | 20 items (`seed/stochastic_t4_mastery.json`) |  | `lesson_stochastic_t4.py` | `verify_stochastic_t4.py` |
| `stochastic-t5` | Poisson process | Derive | 2 | 2.2 | v4.15 · 103 min · 18 scenes (`seed/lesson_stochastic_t5.json`) | 20 items (`seed/stochastic_t5_mastery.json`) | j26 Q25 | `lesson_stochastic_t5.py` | `verify_stochastic_t5.py` |
| `stochastic-t6` | Gambler's ruin and random walks | Apply | 2 | 2.2 | v4.13 · 114 min · 18 scenes (`seed/lesson_stochastic_t6.json`) | 20 items (`seed/stochastic_t6_mastery.json`) |  | `lesson_stochastic_t6.py` | `verify_stochastic_t6.py` |
| `stochastic-t7` | Birth–death and M/M/1 | Apply | 2 | 2.2 | v4.11 · 103 min · 18 scenes (`seed/lesson_stochastic_t7.json`) | 20 items (`seed/stochastic_t7_mastery.json`) |  | `lesson_stochastic_t7.py` | `verify_stochastic_t7.py` |
| `stochastic-t8` | Branching processes | State | 2 | 2.2 | v4.13 · 134 min · 18 scenes (`seed/lesson_stochastic_t8.json`) | 20 items (`seed/stochastic_t8_mastery.json`) |  | `lesson_stochastic_t8.py` | `verify_stochastic_t8.py` |
| `stochastic-t9` | Renewal processes | State | 2 | 2.2 | v4.13 · 95 min · 16 scenes (`seed/lesson_stochastic_t9.json`) | 20 items (`seed/stochastic_t9_mastery.json`) |  | `lesson_stochastic_t9.py` | `verify_stochastic_t9.py` |
| `timeseries-t1` | Stationarity and invertibility | Derive | 2 | 1.8 | v1.17 · 100 min · 18 scenes (`seed/lesson_ts1.json`) | 20 items (`seed/timeseries_t1_mastery.json`) |  | `lesson_ts1.py` | none |
| `timeseries-t2` | ACF and PACF identification | Recall | 2 | 1.8 | v1.18 · 100 min · 18 scenes (`seed/lesson_ts2.json`) | 20 items (`seed/timeseries_t2_mastery.json`) |  | `lesson_ts2.py` | none |
| `timeseries-t3` | Yule–Walker equations | Derive | 2 | 1.8 | v1.17 · 106 min · 18 scenes (`seed/lesson_ts3.json`) | 20 items (`seed/timeseries_t3_mastery.json`) | j26 Q2, j26 Q3, j26 Q18 | `lesson_ts3.py` | none |
| `timeseries-t4` | Autocovariance of AR processes | Derive | 2 | 1.8 | v1.14 · 107 min · 17 scenes (`seed/lesson_ts4.json`) | 20 items (`seed/timeseries_t4_mastery.json`) |  | `lesson_ts4.py` | none |
| `timeseries-t5` | Unit roots, differencing, ARIMA | Derive | 2 | 1.8 | v1.17 · 98 min · 18 scenes (`seed/lesson_ts5.json`) | 20 items (`seed/timeseries_t5_mastery.json`) | j26 Q18 | `lesson_ts5.py` | none |
| `timeseries-t6` | Random walk with and without drift | Apply | 2 | 1.8 | v1.15 · 109 min · 17 scenes (`seed/lesson_ts6.json`) | 20 items (`seed/timeseries_t6_mastery.json`) | j26 Q23 | `lesson_ts6.py` | none |
| `timeseries-t7` | Spectral density and the periodogram | Apply | 2 | 1.8 | v1.17 · 112 min · 18 scenes (`seed/lesson_ts7.json`) | 20 items (`seed/timeseries_t7_mastery.json`) | j26 Q7 | `lesson_ts7.py` | none |
| `timeseries-t8` | Components, moving averages, exponential smoothing | Apply | 2 | 1.8 | v1.18 · 100 min · 18 scenes (`seed/lesson_ts8.json`) | 20 items (`seed/timeseries_t8_mastery.json`) |  | `lesson_ts8.py` | none |
| `timeseries-t9` | Ergodicity | Recall | 2 | 1.8 | v1.18 · 108 min · 17 scenes (`seed/lesson_ts9.json`) | 20 items (`seed/timeseries_t9_mastery.json`) |  | `lesson_ts9.py` | none |
| `timeseries-t10` | General linear process and Wold decomposition | Derive | 2 | 1.8 | v1.13 · 100 min · 16 scenes (`seed/lesson_ts10.json`) | 20 items (`seed/timeseries_t10_mastery.json`) |  | `lesson_ts10.py` | none |
| `timeseries-t11` | Forecasting with stationary and invertible processes | Apply | 2 | 1.8 | v1.17 · 100 min · 18 scenes (`seed/lesson_ts11.json`) | 20 items (`seed/timeseries_t11_mastery.json`) |  | `lesson_ts11.py` | none |
| `maths-t1` | Rank, nullity, Sylvester and Frobenius | Derive | 2 | 1.1 | v1.15 · 98 min · 15 scenes (`seed/lesson_ma1.json`) | 20 items (`seed/maths_t1_mastery.json`) | j26 Q1, j26 Q25, j26 Q26 | `lesson_ma1.py` | none |
| `maths-t2` | Eigenvalues, eigenvectors, Cayley–Hamilton | Derive | 2 | 1.1 | v1.11 · 105 min · 17 scenes (`seed/lesson_ma2.json`) | 20 items (`seed/maths_t2_mastery.json`) | j26 Q21 | none | `verify_maths_t2_rank_one.py` |
| `maths-t3` | Quadratic forms and positive definiteness | Apply | 2 | 1.1 | v1.11 · 112 min · 16 scenes (`seed/lesson_ma3.json`) | 20 items (`seed/maths_t3_mastery.json`) |  | none | none |
| `maths-t4` | Sequences, series, power series | Apply | 2 | 1.1 | v1.19 · 111 min · 18 scenes (`seed/lesson_ma4.json`) | 20 items (`seed/maths_t4_mastery.json`) | j26 Q28 | `lesson_ma4.py` | `verify_lesson_gaps.py`, `verify_lesson_gaps2.py` |
| `maths-t5` | Continuity, differentiability, Rolle, MVT | State | 2 | 1.1 | v1.14 · 118 min · 18 scenes (`seed/lesson_ma5.json`) | 20 items (`seed/maths_t5_mastery.json`) |  | none | none |
| `maths-t6` | Maxima, minima, local extrema | Derive | 2 | 1.1 | v1.8 · 112 min · 16 scenes (`seed/lesson_ma6.json`) | 20 items (`seed/maths_t6_mastery.json`) |  | none | none |
| `maths-t7` | Riemann and improper integrals | Apply | 2 | 1.1 | v1.11 · 113 min · 18 scenes (`seed/lesson_ma7.json`) | 20 items (`seed/maths_t7_mastery.json`) |  | none | none |
| `maths-t8` | Generalised inverse | State | 2 | 1.1 | v1.10 · 105 min · 15 scenes (`seed/lesson_ma8.json`) | 20 items (`seed/maths_t8_mastery.json`) |  | none | none |
| `maths-t9` | Taylor's theorem, L'Hôpital's rule, uniform continuity | Apply | 2 | 1.1 | v1.12 · 113 min · 17 scenes (`seed/lesson_ma9.json`) | 20 items (`seed/maths_t9_mastery.json`) |  | none | none |
| `maths-t10` | Functions of two variables: partial and total derivatives | Apply | 2 | 1.1 | v1.11 · 114 min · 16 scenes (`seed/lesson_ma10.json`) | 20 items (`seed/maths_t10_mastery.json`) |  | none | none |
| `maths-t11` | Saddle points and Lagrange multipliers | Apply | 2 | 1.1 | v1.11 · 105 min · 15 scenes (`seed/lesson_ma11.json`) | 20 items (`seed/maths_t11_mastery.json`) |  | none | none |
| `maths-t12` | Double and triple integrals and their applications | Apply | 2 | 1.1 | v1.9 · 105 min · 15 scenes (`seed/lesson_ma12.json`) | 20 items (`seed/maths_t12_mastery.json`) |  | none | none |
| `maths-t13` | Vector spaces, basis, dimension, row and column space | Recall | 2 | 1.1 | v1.10 · 105 min · 17 scenes (`seed/lesson_ma13.json`) | 20 items (`seed/maths_t13_mastery.json`) |  | none | none |
| `maths-t14` | Systems of linear equations and row reduced echelon form | Apply | 2 | 1.1 | v1.8 · 105 min · 15 scenes (`seed/lesson_ma14.json`) | 20 items (`seed/maths_t14_mastery.json`) |  | none | none |
| `maths-t15` | Gram–Schmidt orthogonalisation and orthogonal matrices | Apply | 2 | 1.1 | v1.11 · 113 min · 16 scenes (`seed/lesson_ma15.json`) | 20 items (`seed/maths_t15_mastery.json`) |  | none | none |
| `maths-t16` | Trace, determinant and inverse of a matrix | Apply | 2 | 1.1 | v1.10 · 121 min · 16 scenes (`seed/lesson_ma16.json`) | 20 items (`seed/maths_t16_mastery.json`) |  | none | none |
| `multivariate-t1` | Multivariate normal: marginals and conditionals | Derive | 2 | 2 | v1.16 · 103 min · 18 scenes (`seed/lesson_multivariate_t1.json`) | 20 items (`seed/multivariate_t1_mastery.json`) | j26 Q19, j26 Q24, j26 Q44 | `lesson_multivariate_t1.py` | `verify_bvn_intake.py`, `verify_multivariate_t1.py`, `verify_mvn_linear.py` |
| `multivariate-t2` | Partial and multiple correlation | Derive | 2 | 2 | v1.10 · 91 min · 18 scenes (`seed/lesson_multivariate_t2.json`) | 20 items (`seed/multivariate_t2_mastery.json`) | j26 Q12, j26 Q24 | `lesson_multivariate_t2.py` | `verify_csir_pyq.py`, `verify_multivariate_t2.py` |
| `multivariate-t3` | Principal component analysis | Derive | 2 | 2 | v1.9 · 96 min · 14 scenes (`seed/lesson_multivariate_t3.json`) | 20 items (`seed/multivariate_t3_mastery.json`) | j26 Q2 | `lesson_multivariate_t3.py` | `verify_multivariate_t3.py` |
| `multivariate-t4` | Hotelling's T² | Derive | 2 | 2 | v1.12 · 103 min · 13 scenes (`seed/lesson_multivariate_t4.json`) | 20 items (`seed/multivariate_t4_mastery.json`) | j26 Q4 | `lesson_multivariate_t4.py` | `verify_multivariate_t4.py` |
| `multivariate-t5` | Wishart distribution | State | 2 | 2 | v1.11 · 104 min · 14 scenes (`seed/lesson_multivariate_t5.json`) | 20 items (`seed/multivariate_t5_mastery.json`) | j26 Q17 | `lesson_multivariate_t5.py` | `verify_multivariate_t5.py` |
| `multivariate-t6` | Canonical correlation | Apply | 2 | 2 | v1.8 · 94 min · 12 scenes (`seed/lesson_multivariate_t6.json`) | 20 items (`seed/multivariate_t6_mastery.json`) | j26 Q20 | `lesson_multivariate_t6.py` | `verify_multivariate_t6.py` |
| `multivariate-t7` | MLE of mean vector and covariance | Apply | 2 | 2 | v1.12 · 115 min · 15 scenes (`seed/lesson_multivariate_t7.json`) | 20 items (`seed/multivariate_t7_mastery.json`) | j26 Q37 | `lesson_multivariate_t7.py` | `verify_csir_pyq.py`, `verify_multivariate_t7.py` |
| `multivariate-t8` | Mahalanobis distance, discriminant analysis, MANOVA | State | 2 | 2 | v1.11 · 84 min · 13 scenes (`seed/lesson_multivariate_t8.json`) | 20 items (`seed/multivariate_t8_mastery.json`) |  | `lesson_multivariate_t8.py` | `verify_lesson_gaps.py`, `verify_multivariate_t8.py` |
| `multivariate-t9` | Factor and cluster analysis | Recall | 2 | 2 | v1.10 · 65 min · 13 scenes (`seed/lesson_multivariate_t9.json`) | 20 items (`seed/multivariate_t9_mastery.json`) |  | `lesson_multivariate_t9.py` | `verify_multivariate_t9.py` |
| `rprog-t1` | sort, rank, order, which, range | Apply | 2 | 1.3 | v1.9 · 77 min · 17 scenes (`seed/lesson_rprog_t1.json`) | 20 items (`seed/rprog_t1_mastery.json`) | j26 Q16, j26 Q48 | `lesson_rprog_t1.py` | `verify_rprog_t1.py` |
| `rprog-t2` | Loops, functions, return values | Apply | 2 | 1.3 | v1.9 · 71 min · 14 scenes (`seed/lesson_rprog_t2.json`) | 20 items (`seed/rprog_t2_mastery.json`) | j26 Q22 | `lesson_rprog_t2.py` | `verify_rprog_t2.py` |
| `rprog-t3` | Scoping rules | State | 2 | 1.3 | v1.9 · 60 min · 13 scenes (`seed/lesson_rprog_t3.json`) | 20 items (`seed/rprog_t3_mastery.json`) |  | `lesson_rprog_t3.py` | `verify_rprog_t3.py` |
| `rprog-t4` | Matrices and matrix operators | Apply | 2 | 1.3 | v1.10 · 77 min · 15 scenes (`seed/lesson_rprog_t4.json`) | 20 items (`seed/rprog_t4_mastery.json`) | j26 Q27 | none | `verify_rprog_t4.py` |
| `rprog-t5` | Statement ordering questions | Apply | 2 | 1.3 | v1.12 · 65 min · 12 scenes (`seed/lesson_rprog_t5.json`) | 20 items (`seed/rprog_t5_mastery.json`) | j26 Q27, j26 Q50 | none | `verify_rprog_t5.py` |
| `rprog-t6` | Summary functions and NA handling | Recall | 2 | 1.3 | v1.9 · 61 min · 12 scenes (`seed/lesson_rprog_t6.json`) | 20 items (`seed/rprog_t6_mastery.json`) |  | none | `verify_rprog_t6.py` |
| `rprog-t7` | Lists, factors, display and formatting | Recall | 2 | 1.3 | v1.11 · 65 min · 12 scenes (`seed/lesson_rprog_t7.json`) | 20 items (`seed/rprog_t7_mastery.json`) |  | none | `verify_rprog_t7.py` |
| `rprog-t8` | Data frames, data input and output, graphics and plots | Apply | 2 | 1.3 | v1.10 · 70 min · 12 scenes (`seed/lesson_rprog_t8.json`) | 20 items (`seed/rprog_t8_mastery.json`) |  | none | `verify_rprog_t8.py` |
| `rprog-t9` | LaTeX and word processing software | Recall | 2 | 1.3 | v1.9 · 55 min · 12 scenes (`seed/lesson_rprog_t9.json`) | 20 items (`seed/rprog_t9_mastery.json`) |  | none | `verify_rprog_t9.py` |
| `sampling-t1` | Horvitz–Thompson and varying probability sampling | Derive | 2 | 1.1 | v1.10 · 99 min · 13 scenes (`seed/lesson_sampling_t1.json`) | 20 items (`seed/sampling_t1_mastery.json`) | j26 Q8 | `lesson_sampling_t1.py` | `verify_csir_pyq.py`, `verify_mastery_worked.py`, `verify_sampling.py`, `verify_sampling_t10.py` |
| `sampling-t2` | Stratified sampling and allocation | Derive | 2 | 1.1 | v1.11 · 98 min · 13 scenes (`seed/lesson_sampling_t2.json`) | 20 items (`seed/sampling_t2_mastery.json`) |  | `lesson_sampling_t2.py` | none |
| `sampling-t3` | Ratio and regression estimators | Apply | 2 | 1.1 | v1.13 · 95 min · 13 scenes (`seed/lesson_sampling_t3.json`) | 20 items (`seed/sampling_t3_mastery.json`) |  | `lesson_sampling_t3.py` | `verify_lesson_gaps.py` |
| `sampling-t4` | Cluster sampling | State | 2 | 1.1 | v1.13 · 95 min · 13 scenes (`seed/lesson_sampling_t4.json`) | 20 items (`seed/sampling_t4_mastery.json`) | j26 Q36 | `lesson_sampling_t4.py` | `verify_sampling_t4.py` |
| `sampling-t5` | Systematic sampling | State | 2 | 1.1 | v1.15 · 95 min · 13 scenes (`seed/lesson_sampling_t5.json`) | 20 items (`seed/sampling_t5_mastery.json`) |  | `lesson_sampling_t5.py` | `verify_csir_pyq.py`, `verify_sampling_t5.py` |
| `sampling-t6` | PPS schemes and their estimators | Recall | 2 | 1.1 | v1.15 · 116 min · 16 scenes (`seed/lesson_sampling_t6.json`) | 20 items (`seed/sampling_t6_mastery.json`) |  | `lesson_sampling_t6.py` | none |
| `sampling-t7` | Two-stage, multi-stage and double sampling | State | 2 | 1.1 | v1.12 · 95 min · 13 scenes (`seed/lesson_sampling_t7.json`) | 20 items (`seed/sampling_t7_mastery.json`) | j26 Q36 | `lesson_sampling_t7.py` | `verify_sampling_t7.py` |
| `sampling-t8` | Non-sampling errors | Recall | 2 | 1.1 | v1.13 · 95 min · 13 scenes (`seed/lesson_sampling_t8.json`) | 20 items (`seed/sampling_t8_mastery.json`) |  | `lesson_sampling_t8.py` | none |
| `sampling-t9` | Nonnegative variance estimation, ordered and unordered estimators | Derive | 2 | 1.1 | v1.14 · 95 min · 13 scenes (`seed/lesson_sampling_t9.json`) | 20 items (`seed/sampling_t9_mastery.json`) | j26 Q8 | `lesson_sampling_t9.py` | `verify_sampling_t9.py` |
| `sampling-t10` | Simple random sampling with and without replacement | Apply | 2 | 1.1 | v1.12 · 82 min · 13 scenes (`seed/lesson_sampling_t10.json`) | 20 items (`seed/sampling_t10_mastery.json`) | j26 Q24 | none | `verify_csir_pyq.py`, `verify_sampling_t10.py` |
| `design-t1` | ANOVA tables and degrees of freedom | Derive | 2 | 1.2 | v4.16 · 106 min · 18 scenes (`seed/lesson_design_t1.json`) | 20 items (`seed/design_t1_mastery.json`) | j26 Q42 | `lesson_design_t1.py` | `verify_csir_pyq.py`, `verify_design_t1.py` |
| `design-t2` | CRD, RBD, Latin square | Derive | 2 | 1.2 | v4.20 · 119 min · 18 scenes (`seed/lesson_design_t2.json`) | 20 items (`seed/design_t2_mastery.json`) |  | `lesson_design_t2.py` | `verify_design_t2.py`, `verify_lesson_gaps2.py` |
| `design-t3` | Factorial experiments | Derive | 2 | 1.2 | v4.15 · 111 min · 18 scenes (`seed/lesson_design_t3.json`) | 20 items (`seed/design_t3_mastery.json`) |  | `lesson_design_t3.py` | `verify_design_t3.py` |
| `design-t4` | BIBD and incidence matrices | Apply | 2 | 1.2 | v4.13 · 112 min · 18 scenes (`seed/lesson_design_t4.json`) | 20 items (`seed/design_t4_mastery.json`) |  | `lesson_design_t4.py` | `verify_design_t4.py`, `verify_lesson_gaps2.py` |
| `design-t5` | Principles of design | Recall | 2 | 1.2 | v4.13 · 88 min · 17 scenes (`seed/lesson_design_t5.json`) | 20 items (`seed/design_t5_mastery.json`) |  | `lesson_design_t5.py` | `verify_design_t5.py` |
| `design-t6` | Confounding, split-plot, PBIBD | State | 2 | 1.2 | v4.14 · 111 min · 18 scenes (`seed/lesson_design_t6.json`) | 20 items (`seed/design_t6_mastery.json`) |  | `lesson_design_t6.py` | `verify_design_t6.py` |
| `design-t7` | Missing plot technique | Apply | 2 | 1.2 | v4.15 · 96 min · 15 scenes (`seed/lesson_design_t7.json`) | 20 items (`seed/design_t7_mastery.json`) |  | `lesson_design_t7.py` | `verify_design_t7.py`, `verify_lesson_gaps.py` |
| `design-t8` | Connectedness and orthogonality of block designs | Recall | 2 | 1.2 | v4.13 · 109 min · 18 scenes (`seed/lesson_design_t8.json`) | 20 items (`seed/design_t8_mastery.json`) |  | `lesson_design_t8.py` | `verify_design_t8.py` |
| `official-t1` | CSO, NSSO, NSO, MoSPI, NSC | Recall | 2 | 1.6 | v1.13 · 79 min · 13 scenes (`seed/lesson_10a1.json`) | 20 items (`seed/official_t1_mastery.json`) | j26 Q47 | `lesson_10a1.py` | none |
| `official-t2` | Commissions and committees | Recall | 2 | 1.6 | v1.14 · 80 min · 13 scenes (`seed/lesson_10a2.json`) | 20 items (`seed/official_t2_mastery.json`) | j26 Q47 | `lesson_10a2.py` | none |
| `official-t3` | Indian statisticians | Recall | 2 | 1.6 | v1.13 · 80 min · 13 scenes (`seed/lesson_10a3.json`) | 20 items (`seed/official_t3_mastery.json`) |  | `lesson_10a3.py` | none |
| `official-t4` | Major surveys and indices | Recall | 2 | 1.6 | v1.18 · 84 min · 14 scenes (`seed/lesson_10a4.json`) | 20 items (`seed/official_t4_mastery.json`) | j26 Q36 | `lesson_10a4.py` | none |
| `official-t5` | Census and vital statistics | Recall | 2 | 1.6 | v1.18 · 83 min · 13 scenes (`seed/lesson_10a5.json`) | 20 items (`seed/official_t5_mastery.json`) |  | `lesson_10a5.py` | none |
| `nonparam-t1` | Mann–Whitney U | Derive | 2 | 0.8 | v1.11 · 96 min · 16 scenes (`seed/lesson_nonparam_t1.json`) | 20 items (`seed/nonparam_t1_mastery.json`) | j26 Q33, j26 Q42 | `lesson_nonparam_t1.py` | none |
| `nonparam-t2` | Wilcoxon signed-rank and sign test | Apply | 2 | 0.8 | v1.10 · 96 min · 15 scenes (`seed/lesson_nonparam_t2.json`) | 20 items (`seed/nonparam_t2_mastery.json`) | j26 Q42 | `lesson_nonparam_t2.py` | none |
| `nonparam-t3` | Kruskal–Wallis and Friedman | Apply | 2 | 0.8 | v1.11 · 96 min · 15 scenes (`seed/lesson_nonparam_t3.json`) | 20 items (`seed/nonparam_t3_mastery.json`) |  | `lesson_nonparam_t3.py` | none |
| `nonparam-t4` | Spearman and Kendall | Derive | 2 | 0.8 | v1.16 · 100 min · 16 scenes (`seed/lesson_np4.json`) | 20 items (`seed/nonparam_t4_mastery.json`) | j26 Q35 | `lesson_np4.py` | `verify_nonparam_t4.py` |
| `nonparam-t5` | Matching test to design | Recall | 2 | 0.8 | v1.11 · 103 min · 17 scenes (`seed/lesson_nonparam_t5.json`) | 20 items (`seed/nonparam_t5_mastery.json`) | j26 Q42 | `lesson_nonparam_t5.py` | none |
| `nonparam-t6` | Kolmogorov–Smirnov, run test | State | 2 | 0.8 | v1.9 · 96 min · 15 scenes (`seed/lesson_nonparam_t6.json`) | 20 items (`seed/nonparam_t6_mastery.json`) | j26 Q33, j26 Q42 | `lesson_nonparam_t6.py` | none |
| `nonparam-t7` | Empirical distribution function and its properties | Derive | 2 | 0.8 | v1.10 · 96 min · 16 scenes (`seed/lesson_nonparam_t7.json`) | 20 items (`seed/nonparam_t7_mastery.json`) | j26 Q33, j26 Q42 | `lesson_nonparam_t7.py` | none |
| `nonparam-t8` | Linear rank tests for location and scale | Apply | 2 | 0.8 | v1.8 · 96 min · 15 scenes (`seed/lesson_nonparam_t8.json`) | 20 items (`seed/nonparam_t8_mastery.json`) | j26 Q33, j26 Q42 | `lesson_nonparam_t8.py` | none |
| `p1-highered-t1` | Governance, UGC, AICTE, NAAC, NCTE | Recall | 2 | 3.3 | — | — |  |  |  |
| `p1-highered-t2` | Types of universities | Recall | 2 | 3.3 | — | — |  |  |  |
| `p1-highered-t3` | NEP 2020 and HECI | Recall | 2 | 3.3 | — | — |  |  |  |
| `p1-highered-t4` | Schemes, platforms, institutions | Recall | 2 | 3.3 | — | — |  |  |  |
| `p1-highered-t5` | Commissions and policies | Recall | 2 | 3.3 | — | — |  |  |  |
| `p1-highered-t6` | National integration | Recall | 2 | 3.3 | — | — |  |  |  |
| `p1-mathreason-t1` | Number series | Derive | 2 | 3 | — | — |  |  |  |
| `p1-mathreason-t2` | Percentages, profit and loss | Derive | 2 | 3 | — | — |  |  |  |
| `p1-mathreason-t3` | Interest and ratios | Derive | 2 | 3 | — | — |  |  |  |
| `p1-mathreason-t4` | Basic statistics in Paper 1 | Apply | 2 | 3 | — | — |  |  |  |
| `p1-logical-t1` | Syllogisms | Apply | 2 | 2.4 | — | — |  |  |  |
| `p1-logical-t2` | Indian logic | Recall | 2 | 2.4 | — | — |  |  |  |
| `p1-logical-t3` | Analogies and classification | Apply | 2 | 2.4 | — | — |  |  |  |
| `p1-logical-t4` | Coding and decoding | Apply | 2 | 2.4 | — | — |  |  |  |
| `p1-logical-t5` | Fallacies | State | 2 | 2.4 | — | — |  |  |  |
| `p1-ict-t1` | Generations and hardware | Recall | 2 | 3 | — | — |  |  |  |
| `p1-ict-t2` | Networking and internet | Recall | 2 | 3 | — | — |  |  |  |
| `p1-ict-t3` | Security terms | Recall | 2 | 3 | — | — |  |  |  |
| `p1-ict-t4` | E-governance and digital initiatives | Recall | 2 | 3 | — | — |  |  |  |
| `p1-di-t1` | Tables | Apply | 2 | 2.5 | — | — |  |  |  |
| `p1-di-t2` | Bar and line charts | Apply | 2 | 2.5 | — | — |  |  |  |
| `p1-di-t3` | Pie charts | Apply | 2 | 2.5 | — | — |  |  |  |
| `p1-di-t4` | Speed drills | Apply | 2 | 2.5 | — | — |  |  |  |
| `p1-teaching-t1` | Learner characteristics | State | 2 | 2.5 | — | — |  |  |  |
| `p1-teaching-t2` | Methods of teaching | State | 2 | 2.5 | — | — |  |  |  |
| `p1-teaching-t3` | Evaluation systems | Recall | 2 | 2.5 | — | — |  |  |  |
| `p1-teaching-t4` | Theories of learning | Recall | 2 | 2.5 | — | — |  |  |  |
| `p1-environment-t1` | Pollution types and effects | Recall | 2 | 2.5 | — | — |  |  |  |
| `p1-environment-t2` | Natural hazards and disasters | Recall | 2 | 2.5 | — | — |  |  |  |
| `p1-environment-t3` | Energy resources | Recall | 2 | 2.5 | — | — |  |  |  |
| `p1-environment-t4` | Environmental protocols | Recall | 2 | 2.5 | — | — |  |  |  |
| `p1-communication-t1` | Types and barriers | Recall | 2 | 2.7 | — | — |  |  |  |
| `p1-communication-t2` | Mass media | Recall | 2 | 2.7 | — | — |  |  |  |
| `p1-communication-t3` | Classroom communication | State | 2 | 2.7 | — | — |  |  |  |
| `p1-research-t1` | Types and methods of research | State | 2 | 1.5 | — | — |  |  |  |
| `p1-research-t2` | Research ethics | Recall | 2 | 1.5 | — | — |  |  |  |
| `p1-research-t3` | Thesis and paper writing | Recall | 2 | 1.5 | — | — |  |  |  |
| `p1-research-t4` | Sampling in research | State | 2 | 1.5 | — | — |  |  |  |
| `pe1-t1` | Physical education and adapted physical education: meaning, aims, objectives | Recall | 3 | 2.9 | — | — |  |  |  |
| `pe1-t2` | Philosophies of education applied to physical education | Apply | 3 | 2.9 | — | — |  |  |  |
| `pe1-t3` | Physical education in Greece, Rome and other countries | Recall | 2 | 1.9 | — | — |  |  |  |
| `pe1-t4` | Growth of physical education in India | Recall | 2 | 1.9 | — | — |  |  |  |
| `pe1-t5` | Recreation: principles, programmes and modern trends | Recall | 1 | 1 | — | — |  |  |  |
| `pe1-t6` | Wellness: importance, development and maintenance | Recall | 1 | 1 | — | — |  |  |  |
| `pe1-t7` | Teaching aptitude and teaching methods in physical education | Apply | 2 | 1.9 | — | — |  |  |  |
| `pe1-t8` | Sports sociology: socialisation, values, leadership and culture | Apply | 2 | 1.9 | — | — |  |  |  |
| `pe1-t9` | Olympic, Asian and Commonwealth Games | Recall | 3 | 2.9 | — | — |  |  |  |
| `pe1-t10` | Sports bodies, honours and awards | Recall | 2 | 1.9 | — | — |  |  |  |
| `pe2-t1` | Exercise physiology: scope, and cardiorespiratory adaptations | Apply | 3 | 2.5 | v1.1 · 84 min · 14 scenes (`seed/lesson_pe2_t1.json`) | 20 items (`seed/pe2_t1_mastery.json`) | j26 Q23 | none | none |
| `pe2-t2` | Muscle: types, microscopic structure and sliding filament theory | Apply | 3 | 2.5 | v1.2 · 80 min · 13 scenes (`seed/lesson_pe2_t2.json`) | 20 items (`seed/pe2_t2_mastery.json`) | j26 Q4 | none | none |
| `pe2-t3` | Muscle fibre types and muscular adaptations to exercise | Apply | 3 | 2.5 | v1.1 · 85 min · 14 scenes (`seed/lesson_pe2_t3.json`) | 20 items (`seed/pe2_t3_mastery.json`) |  | none | none |
| `pe2-t4` | Neuromuscular junction, kinesthetic sense organs and motor control | Apply | 2 | 1.7 | v1.1 · 86 min · 14 scenes (`seed/lesson_pe2_t4.json`) | 20 items (`seed/pe2_t4_mastery.json`) |  | none | none |
| `pe2-t5` | Bioenergetics: aerobic and anaerobic systems, energy cost | Apply | 3 | 2.5 | v1.1 · 94 min · 15 scenes (`seed/lesson_pe2_t5.json`) | 20 items (`seed/pe2_t5_mastery.json`) | j26 Q81, j26 Q98, j26 Q99 | none | none |
| `pe2-t6` | Fatigue, recovery oxygen and restoration of energy stores | Apply | 2 | 1.7 | v1.2 · 82 min · 14 scenes (`seed/lesson_pe2_t6.json`) | 20 items (`seed/pe2_t6_mastery.json`) |  | none | none |
| `pe2-t7` | Environmental influences: heat, cold and altitude | Apply | 2 | 1.7 | v1.2 · 86 min · 14 scenes (`seed/lesson_pe2_t7.json`) | 20 items (`seed/pe2_t7_mastery.json`) |  | none | none |
| `pe2-t8` | Women in sport, and ageing | Recall | 2 | 1.7 | v1.1 · 86 min · 14 scenes (`seed/lesson_pe2_t8.json`) | 20 items (`seed/pe2_t8_mastery.json`) |  | none | none |
| `pe2-t9` | Therapeutic modalities, massage and rehabilitation | Recall | 2 | 1.7 | v1.2 · 88 min · 14 scenes (`seed/lesson_pe2_t9.json`) | 20 items (`seed/pe2_t9_mastery.json`) |  | none | none |
| `pe2-t10` | Ergogenic aids and nutrition for performance | Recall | 2 | 1.7 | v1.2 · 93 min · 15 scenes (`seed/lesson_pe2_t10.json`) | 20 items (`seed/pe2_t10_mastery.json`) |  | none | none |
| `pe3-t1` | Planes, axes, joints and their movements | Apply | 3 | 2.5 | v1.1 · 84 min · 13 scenes (`seed/lesson_pe3_t1.json`) | 20 items (`seed/pe3_t1_mastery.json`) |  | none | none |
| `pe3-t2` | Muscle attachments, actions and leverage | Recall | 3 | 2.5 | v1.1 · 92 min · 14 scenes (`seed/lesson_pe3_t2.json`) | 20 items (`seed/pe3_t2_mastery.json`) |  | none | none |
| `pe3-t3` | Laws of motion and their application in sport | Apply | 3 | 2.5 | v1.1 · 85 min · 14 scenes (`seed/lesson_pe3_t3.json`) | 20 items (`seed/pe3_t3_mastery.json`) |  | none | none |
| `pe3-t4` | Projectile motion and its principles | Apply | 3 | 2.5 | v1.1 · 85 min · 14 scenes (`seed/lesson_pe3_t4.json`) | 20 items (`seed/pe3_t4_mastery.json`) |  | none | none |
| `pe3-t5` | Linear and angular kinematics and kinetics | Apply | 3 | 2.5 | v1.1 · 90 min · 14 scenes (`seed/lesson_pe3_t5.json`) | 20 items (`seed/pe3_t5_mastery.json`) |  | none | none |
| `pe3-t6` | Friction, spin, impact and elasticity | Apply | 2 | 1.7 | v1.1 · 83 min · 13 scenes (`seed/lesson_pe3_t6.json`) | 20 items (`seed/pe3_t6_mastery.json`) |  | none | none |
| `pe3-t7` | Air and water dynamics | Apply | 2 | 1.7 | v1.1 · 83 min · 13 scenes (`seed/lesson_pe3_t7.json`) | 20 items (`seed/pe3_t7_mastery.json`) |  | none | none |
| `pe3-t8` | Levers and mechanical advantage | Apply | 2 | 1.7 | v1.1 · 83 min · 13 scenes (`seed/lesson_pe3_t8.json`) | 20 items (`seed/pe3_t8_mastery.json`) |  | none | none |
| `pe3-t9` | Posture, deformities and corrective exercises | Recall | 2 | 1.7 | v1.1 · 82 min · 13 scenes (`seed/lesson_pe3_t9.json`) | 20 items (`seed/pe3_t9_mastery.json`) |  | none | none |
| `pe3-t10` | Analysis of fundamental movements and major sports skills | Apply | 1 | 0.8 | v1.1 · 93 min · 14 scenes (`seed/lesson_pe3_t10.json`) | 20 items (`seed/pe3_t10_mastery.json`) |  | none | none |
| `pe4-t1` | Sports psychology: meaning, scope and importance | Recall | 1 | 1 | — | — |  |  |  |
| `pe4-t2` | Motivation: types, theories and dynamics | Apply | 3 | 2.9 | — | — |  |  |  |
| `pe4-t3` | Emotion, anxiety, stress and aggression | Apply | 3 | 2.9 | — | — |  |  |  |
| `pe4-t4` | Self-confidence, concentration, mental practice and goal setting | Apply | 2 | 1.9 | — | — |  |  |  |
| `pe4-t5` | Personality: theories and measurement | Apply | 3 | 2.9 | — | — |  |  |  |
| `pe4-t6` | Group dynamics, cohesion, leadership and spectators | Apply | 2 | 1.9 | — | — |  |  |  |
| `pe4-t7` | Memory, thinking and motor skill learning | Apply | 3 | 2.9 | — | — |  |  |  |
| `pe4-t8` | Transfer of training | Apply | 2 | 1.9 | — | — |  |  |  |
| `pe4-t9` | Psychological preparation and skill training | Apply | 2 | 1.9 | — | — |  |  |  |
| `pe5-t1` | Development of teacher education in physical education in India | Recall | 3 | 3.2 | — | — |  |  |  |
| `pe5-t2` | Professional preparation in other countries | Recall | 1 | 1.1 | — | — |  |  |  |
| `pe5-t3` | Courses, and government agencies that monitor them | Recall | 2 | 2.1 | — | — |  |  |  |
| `pe5-t4` | Qualities, qualifications and responsibilities of personnel | Recall | 2 | 2.1 | — | — |  |  |  |
| `pe5-t5` | Government policies, organisational set-up and public and private roles | Recall | 2 | 2.1 | — | — |  |  |  |
| `pe5-t6` | Curriculum: concepts, principles and planning | Apply | 3 | 3.2 | — | — |  |  |  |
| `pe5-t7` | Curriculum design and content for different groups | Apply | 2 | 2.1 | — | — |  |  |  |
| `pe5-t8` | Teaching aids, time-table, credit system and technology | Recall | 2 | 2.1 | — | — |  |  |  |
| `pe5-t9` | Curriculum evaluation | Apply | 2 | 2.1 | — | — |  |  |  |
| `pe6-t1` | Health, health education and health-related fitness | Recall | 2 | 2 | — | — |  |  |  |
| `pe6-t2` | Community health programmes and health agencies | Recall | 2 | 2 | — | — |  |  |  |
| `pe6-t3` | School health programme and personal hygiene | Recall | 2 | 2 | — | — |  |  |  |
| `pe6-t4` | Communicable diseases and immunisation | Recall | 3 | 3 | — | — |  |  |  |
| `pe6-t5` | Psychosomatic and lifestyle diseases | Apply | 2 | 2 | — | — |  |  |  |
| `pe6-t6` | Obesity and weight control | Apply | 2 | 2 | — | — |  |  |  |
| `pe6-t7` | First aid | Apply | 2 | 2 | — | — |  |  |  |
| `pe6-t8` | Pollution and health | Recall | 1 | 1 | — | — |  |  |  |
| `pe6-t9` | Balanced diet, deficiencies and malnutrition | Recall | 3 | 3 | — | — |  |  |  |
| `pe6-t10` | Smoking, alcohol and drugs | Recall | 1 | 1 | — | — |  |  |  |
| `pe7-t1` | Sports training: characteristics and principles | Recall | 3 | 2.3 | — | — |  |  |  |
| `pe7-t2` | Training load, adaptation and overload | Apply | 3 | 2.3 | — | — |  |  |  |
| `pe7-t3` | Strength and its development | Apply | 3 | 2.3 | — | — |  |  |  |
| `pe7-t4` | Endurance and its development | Apply | 3 | 2.3 | — | — |  |  |  |
| `pe7-t5` | Speed and its development | Apply | 3 | 2.3 | — | — |  |  |  |
| `pe7-t6` | Flexibility and its development | Apply | 2 | 1.5 | — | — |  |  |  |
| `pe7-t7` | Coordinative abilities and their development | Apply | 2 | 1.5 | — | — |  |  |  |
| `pe7-t8` | Technique, skill, tactics and strategy | Apply | 2 | 1.5 | — | — |  |  |  |
| `pe7-t9` | Planning and periodisation | Apply | 3 | 2.3 | — | — |  |  |  |
| `pe7-t10` | Competitions and talent identification | Recall | 2 | 1.5 | — | — |  |  |  |
| `pe8-t1` | Research in physical education: importance, classification and ethics | Recall | 2 | 1.8 | — | — |  |  |  |
| `pe8-t2` | Research methods and experimental designs | Apply | 3 | 2.7 | — | — |  |  |  |
| `pe8-t3` | Research problem, hypotheses and hypothesis testing | Apply | 3 | 2.7 | — | — |  |  |  |
| `pe8-t4` | Tools of research | Recall | 2 | 1.8 | — | — |  |  |  |
| `pe8-t5` | Literature search, note taking and critical reading | Recall | 1 | 0.9 | — | — |  |  |  |
| `pe8-t6` | Sampling techniques | Apply | 2 | 1.8 | — | — |  |  |  |
| `pe8-t7` | Data, normal curve and grading scales | Apply | 3 | 2.7 | — | — |  |  |  |
| `pe8-t8` | Parametric and non-parametric statistics in research | Apply | 3 | 2.7 | — | — |  |  |  |
| `pe8-t9` | Computer applications in research | Recall | 1 | 0.9 | — | — |  |  |  |
| `pe8-t10` | Research proposal, report, abstract and paper | Recall | 2 | 1.8 | — | — |  |  |  |
| `pe9-t1` | Test, measurement and evaluation: types and principles | Recall | 2 | 1.7 | — | — |  |  |  |
| `pe9-t2` | Test selection criteria and administration | Apply | 3 | 2.5 | — | — |  |  |  |
| `pe9-t3` | Construction of knowledge and skill tests | Apply | 2 | 1.7 | — | — |  |  |  |
| `pe9-t4` | Tests of physical fitness, motor fitness and motor ability | Recall | 3 | 2.5 | — | — |  |  |  |
| `pe9-t5` | Tests of fitness components | Recall | 3 | 2.5 | — | — |  |  |  |
| `pe9-t6` | Sports skill tests | Recall | 3 | 2.5 | — | — |  |  |  |
| `pe9-t7` | Anthropometric measurement and body indices | Apply | 2 | 1.7 | — | — |  |  |  |
| `pe9-t8` | Somatotype and posture evaluation | Apply | 2 | 1.7 | — | — |  |  |  |
| `pe9-t9` | Testing of physiological phenomena | Recall | 2 | 1.7 | — | — |  |  |  |
| `pe9-t10` | Tests of psychological variables | Recall | 2 | 1.7 | — | — |  |  |  |
| `pe10-t1` | Management: principles, theories and scope | Recall | 3 | 3.3 | — | — |  |  |  |
| `pe10-t2` | Personnel management and administrative skills | Recall | 2 | 2.2 | — | — |  |  |  |
| `pe10-t3` | Financial management, budget, purchase and audit | Apply | 3 | 3.3 | — | — |  |  |  |
| `pe10-t4` | Supervision: principles and techniques | Recall | 2 | 2.2 | — | — |  |  |  |
| `pe10-t5` | Facility management and records | Recall | 2 | 2.2 | — | — |  |  |  |
| `pe10-t6` | Sports manager: roles and managerial skills | Apply | 2 | 2.2 | — | — |  |  |  |
| `pe10-t7` | Event management | Apply | 2 | 2.2 | — | — |  |  |  |
| `pe10-t8` | Public relations and mass media | Recall | 2 | 2.2 | — | — |  |  |  |

## Past paper `j26`: UGC NET June 2026 — Paper 2, questions 1–50 (actual paper), question by question

`marked` is what the candidate marked; a question is a priority when it was answered wrongly.

| Q | Format | Key | Marked | Named by lesson | Variant bank |
|---|---|---|---|---|---|
| 1 | single | D | C ✗ | maths-t1 | maths_j26fill_pyq_variants, maths_pyq_variants |
| 2 | single | D | A ✗ | multivariate-t3, timeseries-t3 | maths_pyq_variants, multivariate_j26fill_pyq_variants, multivariate_pyq_variants |
| 3 | single | A | B ✗ | timeseries-t3 | timeseries_pyq_variants |
| 4 | single | C | B ✗ | multivariate-t4, pe2-t2 | inference_pyq_variants |
| 5 | single | C | C | regression-t1 | maths_j26fill_pyq_variants, maths_pyq_variants |
| 6 | single | A | B ✗ | inference-t1, probability-t5 | probability_pyq_variants |
| 7 | single | D | D | timeseries-t7 | timeseries_pyq_variants |
| 8 | single | C | D ✗ | sampling-t1, sampling-t9 | inference_pyq_variants, sampling_pyq_variants |
| 9 | single | B | A ✗ | regression-t1, regression-t3, regression-t4, regression-t8 | regression_pyq_variants |
| 10 | single | A | B ✗ | inference-t13 | inference_pyq_variants |
| 11 | single | B | D ✗ | regression-t2, regression-t8 | regression_j26fill_pyq_variants, regression_pyq_variants |
| 12 | single | D | C ✗ | multivariate-t2 | inference_pyq_variants |
| 13 | single | A | D ✗ | probability-t1 | probability_pyq_variants |
| 14 | single | D | A ✗ | inference-t17, inference-t9 | inference_j26fill_pyq_variants, inference_pyq_variants |
| 15 | single | A | A | regression-t4 | probability_pyq_variants |
| 16 | single | C | C | rprog-t1 | rprog_pyq_variants |
| 17 | single | B | B | multivariate-t5 | probability_pyq_variants |
| 18 | single | C | A ✗ | timeseries-t3, timeseries-t5 | timeseries_pyq_variants |
| 19 | single | C | A ✗ | multivariate-t1 | probability_pyq_variants |
| 20 | single | B | B | multivariate-t6 | multivariate_j26fill_pyq_variants, multivariate_pyq_variants |
| 21 | single | A | A | maths-t2 | rprog_pyq_variants |
| 22 | single | D | B ✗ | rprog-t2 | rprog_j26fill_pyq_variants |
| 23 | single | D | D | pe2-t1, timeseries-t6 | timeseries_j26fill_pyq_variants, timeseries_pyq_variants |
| 24 | single | B | B | multivariate-t1, multivariate-t2, sampling-t10 | multivariate_pyq_variants |
| 25 | single | C | D ✗ | maths-t1, probability-t10, stochastic-t5 | probability_j26fill_pyq_variants, probability_pyq_variants |
| 26 | single | B | C ✗ | maths-t1 | maths_pyq_variants |
| 27 | single | D | D | rprog-t4, rprog-t5 | maths_j26fill_pyq_variants, maths_pyq_variants |
| 28 | single | C | D ✗ | inference-t14, maths-t4 | maths_pyq_variants |
| 29 | single | C | B ✗ | inference-t14, inference-t16 | maths_j26fill_pyq_variants, maths_pyq_variants |
| 30 | single | C | A ✗ | inference-t10 | inference_j26fill_pyq_variants, inference_pyq_variants |
| 31 | single | C | C | inference-t10, probability-t7 | inference_pyq_variants |
| 32 | single | C | C | probability-t1 | probability_pyq_variants |
| 33 | single | C | C | inference-t15, inference-t16, nonparam-t1, nonparam-t6, nonparam-t7, nonparam-t8 | nonparam_pyq_variants |
| 34 | single | D | A ✗ | probability-t8 | probability_j26fill_pyq_variants, probability_pyq_variants |
| 35 | single | B | C ✗ | nonparam-t4 | maths_pyq_variants |
| 36 | single | D | B ✗ | official-t4, sampling-t4, sampling-t7 | official_pyq_variants, sampling_pyq_variants |
| 37 | single | D | B ✗ | multivariate-t7 | inference_pyq_variants |
| 38 | single | C | B ✗ | regression-t5, regression-t8 | regression_j26fill_pyq_variants, regression_pyq_variants |
| 39 | single | B | D ✗ | inference-t12 | inference_pyq_variants |
| 40 | single | C | B ✗ | inference-t3, inference-t4 | inference_pyq_variants |
| 41 | single | D | A ✗ | inference-t3, inference-t4 | nonparam_j26fill_pyq_variants, nonparam_pyq_variants |
| 42 | single | A | C ✗ | design-t1, nonparam-t1, nonparam-t2, nonparam-t5, nonparam-t6, nonparam-t7, nonparam-t8 | nonparam_j26fill_pyq_variants, nonparam_pyq_variants |
| 43 | single | D | A ✗ | inference-t12, inference-t15 | inference_pyq_variants |
| 44 | single | B | B | multivariate-t1 | probability_j26fill_pyq_variants, probability_pyq_variants |
| 45 | single | D | A ✗ | probability-t3 | probability_j26fill_pyq_variants, probability_pyq_variants |
| 46 | single | C | B ✗ | probability-t13, probability-t3 | probability_pyq_variants |
| 47 | single | C | B ✗ | official-t1, official-t2 | official_pyq_variants |
| 48 | single | B | B | rprog-t1 | rprog_j26fill_pyq_variants, rprog_pyq_variants |
| 49 | single | B | A ✗ | inference-t12 | inference_pyq_variants |
| 50 | order | D | D | rprog-t5 | rprog_pyq_variants |

## What to build or fix next

### Topics without a lesson, most marks first (top 25)

| Topic | Module | Marks | Extent |
|---|---|---|---|
| `p1-highered-t1` Governance, UGC, AICTE, NAAC, NCTE | p1-highered | 3.3 | Recall |
| `p1-highered-t2` Types of universities | p1-highered | 3.3 | Recall |
| `p1-highered-t3` NEP 2020 and HECI | p1-highered | 3.3 | Recall |
| `p1-highered-t4` Schemes, platforms, institutions | p1-highered | 3.3 | Recall |
| `p1-highered-t5` Commissions and policies | p1-highered | 3.3 | Recall |
| `p1-highered-t6` National integration | p1-highered | 3.3 | Recall |
| `pe10-t1` Management: principles, theories and scope | pe10 | 3.3 | Recall |
| `pe10-t3` Financial management, budget, purchase and audit | pe10 | 3.3 | Apply |
| `pe5-t1` Development of teacher education in physical education in India | pe5 | 3.2 | Recall |
| `pe5-t6` Curriculum: concepts, principles and planning | pe5 | 3.2 | Apply |
| `p1-ict-t1` Generations and hardware | p1-ict | 3 | Recall |
| `p1-ict-t2` Networking and internet | p1-ict | 3 | Recall |
| `p1-ict-t3` Security terms | p1-ict | 3 | Recall |
| `p1-ict-t4` E-governance and digital initiatives | p1-ict | 3 | Recall |
| `p1-mathreason-t1` Number series | p1-mathreason | 3 | Derive |
| `p1-mathreason-t2` Percentages, profit and loss | p1-mathreason | 3 | Derive |
| `p1-mathreason-t3` Interest and ratios | p1-mathreason | 3 | Derive |
| `p1-mathreason-t4` Basic statistics in Paper 1 | p1-mathreason | 3 | Apply |
| `pe6-t4` Communicable diseases and immunisation | pe6 | 3 | Recall |
| `pe6-t9` Balanced diet, deficiencies and malnutrition | pe6 | 3 | Recall |
| `pe1-t1` Physical education and adapted physical education: meaning, aims, objectives | pe1 | 2.9 | Recall |
| `pe1-t2` Philosophies of education applied to physical education | pe1 | 2.9 | Apply |
| `pe1-t9` Olympic, Asian and Commonwealth Games | pe1 | 2.9 | Recall |
| `pe4-t2` Motivation: types, theories and dynamics | pe4 | 2.9 | Apply |
| `pe4-t3` Emotion, anxiety, stress and aggression | pe4 | 2.9 | Apply |

### Past paper `j26`: questions with no lesson and no variant bank

None.

### Lessons and pools to tighten

- `timeseries-t1`: no verification script mentions this topic
- `timeseries-t2`: no verification script mentions this topic
- `timeseries-t3`: no verification script mentions this topic
- `timeseries-t4`: no verification script mentions this topic
- `timeseries-t5`: no verification script mentions this topic
- `timeseries-t6`: no verification script mentions this topic
- `timeseries-t7`: no verification script mentions this topic
- `timeseries-t8`: no verification script mentions this topic
- `timeseries-t9`: no verification script mentions this topic
- `timeseries-t10`: no verification script mentions this topic
- `timeseries-t11`: no verification script mentions this topic
- `maths-t1`: no verification script mentions this topic
- `maths-t3`: no verification script mentions this topic
- `maths-t5`: no verification script mentions this topic
- `maths-t6`: no verification script mentions this topic
- `maths-t7`: no verification script mentions this topic
- `maths-t8`: no verification script mentions this topic
- `maths-t9`: no verification script mentions this topic
- `maths-t10`: no verification script mentions this topic
- `maths-t11`: no verification script mentions this topic
- `maths-t12`: no verification script mentions this topic
- `maths-t13`: no verification script mentions this topic
- `maths-t14`: no verification script mentions this topic
- `maths-t15`: no verification script mentions this topic
- `maths-t16`: no verification script mentions this topic
- `sampling-t2`: no verification script mentions this topic
- `sampling-t6`: no verification script mentions this topic
- `sampling-t8`: no verification script mentions this topic
- `official-t1`: no verification script mentions this topic
- `official-t2`: no verification script mentions this topic
- `official-t3`: no verification script mentions this topic
- `official-t4`: no verification script mentions this topic
- `official-t5`: no verification script mentions this topic
- `nonparam-t1`: no verification script mentions this topic
- `nonparam-t2`: no verification script mentions this topic
- `nonparam-t3`: no verification script mentions this topic
- `nonparam-t5`: no verification script mentions this topic
- `nonparam-t6`: no verification script mentions this topic
- `nonparam-t7`: no verification script mentions this topic
- `nonparam-t8`: no verification script mentions this topic
- `pe2-t1`: no verification script mentions this topic
- `pe2-t2`: no verification script mentions this topic
- `pe2-t3`: no verification script mentions this topic
- `pe2-t4`: no verification script mentions this topic
- `pe2-t5`: no verification script mentions this topic
- `pe2-t6`: no verification script mentions this topic
- `pe2-t7`: no verification script mentions this topic
- `pe2-t8`: no verification script mentions this topic
- `pe2-t9`: no verification script mentions this topic
- `pe2-t10`: no verification script mentions this topic
- `pe3-t1`: no verification script mentions this topic
- `pe3-t2`: no verification script mentions this topic
- `pe3-t3`: no verification script mentions this topic
- `pe3-t4`: no verification script mentions this topic
- `pe3-t5`: no verification script mentions this topic
- `pe3-t6`: no verification script mentions this topic
- `pe3-t7`: no verification script mentions this topic
- `pe3-t8`: no verification script mentions this topic
- `pe3-t9`: no verification script mentions this topic
- `pe3-t10`: no verification script mentions this topic

## Where things live

| What | Where | Edit by |
|---|---|---|
| A lesson, once merged | `seed/lesson_<stem>.json` | edit the JSON directly (docs/CONTENT_GUIDE.md, 3a); a new lesson starts from `lessons/TEMPLATE.py` and `./addlesson.sh` |
| A lesson's mastery pool (20 questions) | `seed/<topic>_mastery.json` | the same: edit the JSON once merged |
| Previous-year variant banks | `seed/<module>_pyq_variants.json` | edit the JSON; `npm run check` validates it |
| A past paper, with keys and what was marked | `seed/pyq_<id>_full.json` (`source: "pyq"`); `pyq_j26_full.json` is June 2026 | rarely; keys are facts. A new paper is a new file; see docs/CONTENT_GUIDE.md, 3d |
| Which past questions a lesson is built on | the lesson's `anchors` field: `[{ "paper": "j26", "q": 38 }]` | edit the lesson JSON; CI checks every anchor exists |
| Modules, topics, marks, extent | `seed/catalog.json`; unit numbers in `seed/meta_syllabus.json` | the owner; changes move marks |
| Numbers a lesson relies on | `verify_<group>.py` | whoever authors the lesson |

