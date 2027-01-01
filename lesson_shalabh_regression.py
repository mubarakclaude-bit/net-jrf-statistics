#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Adds worked extension scenes to the regression lessons (intake 6bddfc85624e). Every number comes
from verify_shalabh_regression.py."""
import json
import verify_shalabh_regression as V

SRC = "IIT Kanpur regression notes (intake 6bddfc85624e)"
f2, f3, f4 = [lambda v, f=f: f(v).replace("-", "−") for f in (V.f2, V.f3, V.f4)]

def W(id, title, objective, problem, steps, after, qa):
    return {"kind": "worked", "id": id, "mins": 7, "ext": True, "title": title, "objective": objective,
            "ask": {"q": qa[0], "nudge": qa[1]}, "problem": problem,
            "steps": [{"say": a, "math": b, "why": c} for a, b, c in steps], "after": after}

new = {}

a = V.pred(); p7 = a[7.]; p14 = a[14.]
new["rg3"] = [
 W("predw", "Worked: predicting a mean and a new observation",
   "Build the interval for the mean response and the wider interval for one new observation.",
   f"Six points (x = 2, 4, 6, 8, 10, 12; y = 3, 7, 8, 12, 13, 18) give ŷ = {f3(a['b0'])} + {f3(a['b1'])}x, "
   f"s² = {f3(a['s2'])} on 4 degrees of freedom. Find 95% intervals at x₀ = 7 and x₀ = 14.",
   [("Find the centre and spread of x.", f"x̄ = 7, Sxx = {a['sxx']:.0f}\nt(0.975, 4) = {f3(a['t'])}",
     "The distance of x₀ from x̄ is what makes the interval widen."),
    ("Interval for the mean response E(y | x₀ = 7).",
     f"ŷ = {f3(p7['fit'])}\nvariance = s²(1/6 + 0/70)\nhalf-width = {f3(p7['hm'])}",
     "At x₀ = x̄ the estimate carries only the noise of ȳ."),
    ("Interval for one new observation at x₀ = 7.",
     f"variance = s²(1 + 1/6 + 0/70)\nhalf-width = {f3(p7['hy'])}",
     "The new observation has its own error, so one extra s² is added."),
    ("Move to x₀ = 14, far from x̄.",
     f"ŷ = {f3(p14['fit'])}\nmean half-width = {f3(p14['hm'])}\nnew-observation half-width = {f3(p14['hy'])}",
     "Both intervals are wider than at x̄. The mean interval grows fastest, because the extra s² is a fixed part.")],
   "The interval for a mean shrinks to nothing with more data; the interval for a new observation never gets narrower than about ±t·s.",
   ("Where is the interval for E(y | x₀) narrowest?", "Look at (x₀ − x̄)².")),
 W("lofw", "Worked: the lack-of-fit test with replicated x values",
   "Split the residual sum of squares into pure error and lack of fit, then test.",
   "Eight observations at x = 1, 1, 2, 2, 3, 3, 4, 4 with y = 2, 3, 5, 7, 5, 6, 4, 3. Test whether a straight line fits.",
   [("Fit the line and take its residual sum of squares.", f"SS_res = {f2(V.lof()['sse'])} on 6 df", "This holds both pure noise and any curvature."),
    ("Pure error from the repeated points.", f"SS_PE = {f3(V.lof()['sspe'])} on 8 − 4 = 4 df",
     "Within each pair only noise remains, whatever the model."),
    ("Lack of fit is the rest.", f"SS_LOF = {f2(V.lof()['sse'])} − {f3(V.lof()['sspe'])} = {f2(V.lof()['sslof'])} on 4 − 2 = 2 df", "This is what the straight line failed to capture."),
    ("Form F and compare.", f"F = ({f2(V.lof()['sslof'])}/2)/({f3(V.lof()['sspe'])}/4) = {f3(V.lof()['F'])}\nF(0.05; 2, 4) = {f3(V.lof()['crit'])}",
     "F exceeds the point, so the straight line shows lack of fit.")],
   "The test needs repeated observations at the same x. Without them there is no pure-error estimate.",
   ("Why is pure error unaffected by the chosen model?", "It compares repeats at one x with each other.")),
]

c = V.infl()
new["rg1"] = [W("inflw", "Worked: leverage, studentized residual, PRESS and Cook's distance",
   "Judge one suspicious point with the hat diagonal and the residual-based measures.",
   f"Eight points x = 1..8, y = 2.1, 3.9, 6.2, 7.8, 10.1, 12.2, 13.8, 22. Look at the last point (p = 2 coefficients).",
   [("Leverage.", f"h₈₈ = {f3(c['h'])}; the cut-off 2p/n = {f2(c['cut'])}\nΣh_ii = {c['hsum']:.0f} = p",
     "The last x sits at the end of the range, so its leverage is above the average p/n = 0.25, but still below the cut-off."),
    ("Raw residual and its variance.", f"e₈ = {f3(c['e'])}, s² = {f3(c['s2'])}\nvar(e₈) = σ²(1 − h₈₈)",
     "Residuals at high-leverage points have smaller variance, so raw sizes mislead."),
    ("Internally studentized residual.", f"r₈ = e₈/√(s²(1 − h₈₈)) = {f3(c['r'])}", "Divides by the estimated standard deviation of that residual."),
    ("PRESS residual and R-student.", f"e₈/(1 − h₈₈) = {f3(c['press'])}\nt₈ = {f3(c['rs'])} with n − p − 1 = 5 df",
     "PRESS is the error of predicting the point from a fit that leaves it out. R-student uses s without the point."),
    ("Cook's distance.", f"D₈ = (r₈²/p)·h₈₈/(1 − h₈₈) = {f3(c['D'])}", "A value above 1 marks a point that moves the fit a lot.")],
   "Leverage says how strongly a point can pull the fit; the studentized residual says how far the point lies from it. Cook's D combines both. Here the leverage alone raises no alarm, yet D is well above 1.",
   ("Can a point have high leverage and a small residual?", "Yes, when it lies on the line the others define."))]

d = V.ridge()
new["rg5"] = [W("ridgew", "Worked: ridge regression shrinks unstable coefficients",
   "Compute ridge estimates for two highly correlated standardised regressors.",
   "Two standardised regressors have correlation 0.9, and correlations with y of 0.8 and 0.5. Solve (R + kI)b = r for k = 0, 0.1, 0.5.",
   [("Variance inflation.", f"VIF = 1/(1 − 0.81) = {f2(d['vif'])}", "Each ordinary coefficient variance is over five times larger than with uncorrelated regressors."),
    ("Ordinary least squares (k = 0).", f"b = ({f3(d['b'][0.][0])}, {f3(d['b'][0.][1])})", "The second weight is negative although that regressor correlates +0.5 with y. Near-collinear regressors often give such sign changes."),
    ("Add k = 0.1 to the diagonal.", f"b = ({f3(d['b'][.1][0])}, {f3(d['b'][.1][1])})", "Adding k to the diagonal stabilises the inverse and pulls the values toward 0."),
    ("Add k = 0.5.", f"b = ({f3(d['b'][.5][0])}, {f3(d['b'][.5][1])})", "Shrinkage is stronger. The estimate is now biased, but its variance is much smaller.")],
   "Choose k where the ridge trace flattens. The bias grows with k while the variance falls, so some k gives a smaller mean squared error than OLS.",
   ("Is the ridge estimator unbiased?", "It is biased for every k > 0.")) ]

i = V.ic()
new["rg4"] = [W("icw", "Worked: AIC and BIC for three models",
   "Compare models with a penalty that grows with the number of parameters.",
   "With n = 20, three nested models have p = 2, 3, 4 parameters and residual sums of squares 50, 40, 38.",
   [("Write the criteria.", "AIC = n ln(SS_res/n) + 2p\nBIC = n ln(SS_res/n) + p ln n", "The first term rewards fit; the second penalises size."),
    ("Compute for each model.", "\n".join(f"p = {p}: AIC = {f2(a_)}, BIC = {f2(b_)}" for p, _, a_, b_ in i), "Smaller is better for both."),
    ("Choose.", "Both criteria pick p = 3", "Adding the fourth parameter cut SS_res only from 40 to 38, less than the penalty.")],
   "R² would always prefer p = 4. BIC's penalty ln n exceeds 2 once n ≥ 8, so it picks smaller models than AIC.",
   ("Which criterion penalises size more for n = 20?", "Compare 2 with ln 20."))]

z = V.noint()
new["rg2"] = [W("noint", "Worked: regression through the origin, and why s² misses the Cramér–Rao bound",
   "Fit y = βx with no intercept and use n − 1 degrees of freedom.",
   "Four points x = 1, 2, 3, 4; y = 2.2, 3.9, 6.1, 8.0.",
   [("The estimator.", f"Σxy = {z['sxy']:.1f}, Σx² = {z['sxx']:.0f}\nb = Σxy/Σx² = {f4(z['b'])}", "Minimising Σ(y − βx)² gives this single normal equation."),
    ("The variance estimate.", f"s² = Σe²/(n − 1) = {f4(z['s2'])}", "One parameter is estimated, so n − 1 is the divisor. The residuals need not sum to zero."),
    ("Standard error of b.", f"√(s²/Σx²) = {f4(z['se'])}", "Var(b) = σ²/Σx²."),
    ("Cramér–Rao.", "Var(b) equals the bound σ²(X′X)⁻¹.\nVar(s²) = 2σ⁴/(n − k), the bound is 2σ⁴/n.\nFor n = 20, k = 4 the ratio is 20/16 = 1.25.",
     "b attains the bound, s² does not, yet s² is the best unbiased estimator of σ² (it is a function of a complete sufficient statistic).")],
   "Without an intercept, R² computed in the usual centred way is not meaningful.",
   ("Why is the divisor n − 1 here and not n − 2?", "Count the parameters."))]

g = V.co()
new["rg6"] = [W("cow", "Worked: one Cochrane–Orcutt step",
   "Estimate ρ from OLS residuals, transform, and refit.",
   "Eight observations x = 1..8, y = 2.4, 3.9, 5.7, 7.4, 8.9, 9.7, 10.2, 11.0 with suspected positive autocorrelation.",
   [("OLS fit.", f"ŷ = {f3(g['b0'])} + {f3(g['b1'])}x", "The residuals run in long same-sign stretches."),
    ("Estimate ρ.", f"ρ̂ = Σe_t e_(t−1)/Σe²_(t−1) = {f3(g['rho'])}", "Regress each residual on the previous one."),
    ("Transform.", "y*_t = y_t − ρ̂ y_(t−1), x*_t = x_t − ρ̂ x_(t−1), t = 2..8", "This removes the AR(1) part of the error, at the cost of the first observation."),
    ("Refit and convert back.", f"slope = {f3(g['c1'])}\nintercept = {f3(g['c0'])}", "The intercept of the transformed fit is divided by 1 − ρ̂. Repeat until ρ̂ stops changing.")],
   "Hildreth–Lu instead searches a grid of ρ and keeps the one with the smallest residual sum of squares.",
   ("Why is one observation lost?", "t = 1 has no previous value."))]

q = V.pois()
new["rg12"] = [W("poisw", "Worked: Poisson regression with a log link",
   "Fit log μ = β₀ + β₁x to counts and read the rate ratio and deviance.",
   "Counts y = 1, 2, 2, 5, 8, 13 at x = 0..5.",
   [("Model.", "y ~ Poisson(μ), log μ = β₀ + β₁x", "The log link keeps μ positive; the variance equals the mean."),
    ("Maximum likelihood (iterative weighted least squares).", f"β̂₀ = {f3(q['b0'])}, β̂₁ = {f3(q['b1'])}", "There is no closed form; the algorithm refits a weighted regression until it settles."),
    ("Interpret the slope.", f"exp(β̂₁) = {f3(q['rr'])}", "Each unit of x multiplies the expected count by this amount."),
    ("Deviance.", f"fitted {f3(q['dev'])}, null {f3(q['dev0'])}\ndifference = {f3(q['dev0'] - q['dev'])} against χ²(1) point {f3(q['crit'])}", "The drop in deviance is a likelihood-ratio test of β₁ = 0. It is far above the point.")],
   "Deviance is twice the gap between the log-likelihood of the saturated model and the fitted model.",
   ("What does the log link do to effects?", "Effects multiply rather than add."))]

for stem, scenes in new.items():
    if stem in ("rg2","rg3","rg4"): continue  # lessons already at the 18-scene cap
    path = f"seed/lesson_{stem}.json"
    d = json.load(open(path, encoding="utf-8"))
    have = {s["id"] for s in d["scenes"]}
    scenes = [s for s in scenes if s["id"] not in have]
    if not scenes: continue
    pos = len(d["scenes"]) - 1 if d["scenes"][-1]["kind"] == "quiz" else len(d["scenes"])
    d["scenes"][pos:pos] = scenes
    maj, mn = d["version"].split(".")
    d["version"] = f"{maj}.{int(mn)+1}"
    d["provenance"] = f"v{d['version']}, January 2027: worked extension added from {SRC}; numbers asserted in verify_shalabh_regression.py. " + d["provenance"]
    json.dump(d, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(stem, d["version"], [s["id"] for s in scenes])
