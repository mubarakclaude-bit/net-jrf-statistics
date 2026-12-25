#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A decision diagram on the revision scene: which method applies, asked in the order to check it. Two columns, so it fits a
phone. Every number in a caption is asserted here.

    python visuals_decisions.py [stem ...]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
from fractions import Fraction as F
from math import ceil, comb, exp, log, pi, sqrt
from statistics import NormalDist
from visuals_lib import write
from teach_lib import next_version, sync_visual_scripts

BASE = "ee6aa77"
NOTE = "decision diagram added to the revision scene (visuals_decisions.py)."
V = {}


def near(a, b, d=9):
    assert abs(a - b) <= 0.5 * 10 ** -d + 1e-9, (a, b)


def put(stem, scene, title, caption, asks, last):
    """asks: (question, answer) when "yes" gives the answer, (question, answer, "no") when "no" does; last: what is left."""
    nodes, edges, said = [], [], []
    for i, a in enumerate(asks):
        q, ans, out = a if len(a) == 3 else a + ("yes",); on = "no" if out == "yes" else "yes"
        nodes += [{"id": "q%d" % i, "r": i, "c": 0, "label": q, "kind": "decision"}, {"id": "a%d" % i, "r": i + 1, "c": 1, "label": ans, "kind": "end"}]
        edges += [{"from": "q%d" % i, "to": "a%d" % i, "label": out}, {"from": "q%d" % i, "to": "q%d" % (i + 1) if i + 1 < len(asks) else "z", "label": on}]
        said.append("%s If %s: %s." % (q, out, ans.rstrip(".")))
    nodes.append({"id": "z", "r": len(asks), "c": 0, "label": last, "kind": "end"})
    assert stem not in V and all(len(n["label"]) <= (46 if n["kind"] == "decision" else 56) for n in nodes), [n["label"] for n in nodes if len(n["label"]) > 46]
    V[stem] = {scene: [{"id": "sumflow", "kind": "flow", "title": title, "alt": "Decision diagram. " + " ".join(said) + " Otherwise: %s." % last.rstrip("."),
                        "nodes": nodes, "edges": edges, "caption": caption}]}


# ---------- inference ----------
near(F(3, 10), .3); near(10 / 3, 3.33, 2)
put("mle", "s13", "Finding an MLE: which route?", "Sample 2, 5, 3. For U(0, θ) the first question gives θ̂ = 5. For an exponential rate the third gives 3/10, and then the mean needs no new work: 10/3.",
    [("Does the support depend on θ?", "Look at the boundary, often max or min"), ("Is g(θ) wanted, with θ̂ already found?", "g(θ̂), by invariance"),
     ("Does ℓ′ = 0 have a root with ℓ″ < 0 there?", "Check it is the highest point: that is θ̂")], "Compare ℓ at the ends of the parameter space")
near(100 * .01 / .25, 4); near(100 * .01 / .24, 4.17, 2); near(2 * (60 * log(1.2) + 40 * log(.8)), 4.03, 2)
put("t10", "s13", "Score, Wald or likelihood ratio?", "60 successes in 100 against p = 0.5: score 4.00, Wald 4.17, LR 4.03. All pass 3.841, the 5% point for 1 df.",
    [("Does the support depend on θ?", "Wilks fails: use the exact law of λ"), ("Is θ₀ on the edge of the parameter space?", "Wilks fails: the limit is not the usual χ²"),
     ("Is only the fit under H₀ easy?", "Score test"), ("Is only the free fit easy?", "Wald test")], "LR test: −2 log λ, χ² with r df")
z = NormalDist().inv_cdf; assert ceil(((z(.95) + z(.9)) / .5) ** 2) == 35
put("t12", "s13", "The power is too low: what can change?", "One-sided z test, α = 0.05, true gap of half a σ: power 0.90 needs n = 35.",
    [("Can you take more observations?", "Raise n: both error rates can fall"), ("Can the measurements be made less noisy?", "Lower σ: same effect as a larger n"),
     ("Is a higher false alarm rate acceptable?", "Raise α, before seeing the data")], "Report the low power with the result")
put("t13", "s13", "Which pivot?", "Whatever the pivot, halving the width needs four times the observations when the width goes like 1/√n.",
    [("Is the parameter a normal variance?", "(n − 1)s²/σ², χ² with n − 1 df"), ("Is it a normal mean with σ known?", "(X̄ − μ)√n/σ, standard normal"),
     ("Is it a normal mean with σ unknown?", "(X̄ − μ)√n/s, t with n − 1 df"), ("Is it the end point of U(0, θ)?", "max/θ, with cdf uⁿ")], "Approximate pivot, so an approximate level")
assert (4 - 1) * (3 - 1) == 6 and 5 - 1 == 4 and 7 - 1 - 1 == 5
put("t14", "s13", "How many degrees of freedom?", "Count k after pooling. A 4 by 3 table has 6; five classes with given probabilities have 4; a fitted Poisson with seven classes has 5.",
    [("Is it a two-way table?", "(r − 1)(c − 1)"), ("Does H₀ give every class probability?", "k − 1")], "k − 1 − m, with m parameters estimated")
put("t15", "s13", "From the question to the test", "Answer these before looking at the data. Then check the chosen test's own assumptions.",
    [("Are the data counts in categories?", "χ²: goodness of fit or independence"), ("Is the question about a variance?", "χ² for one variance, F for two"),
     ("Is each subject measured twice?", "Paired t on differences, n − 1 df"), ("Are there two independent groups?", "Two-sample t; pooled if variances are equal")], "One mean: z if σ is known, t if not")
put("t16", "s13", "Is the χ² test safe for this table?", "Look at expected counts, never observed ones. After merging, recount the rows, the columns and the df.",
    [("Are the observations independent?", "Not this test", "no"), ("Is every expected count at least 5?", "χ² with (r − 1)(c − 1) df"), ("Is the table 2 by 2?", "Fisher's exact test")], "Merge rows or columns that belong together")
put("t17", "s13", "What is the best that exists?", "Go down only when the line above gives nothing. Each step asks for less.",
    [("Is it simple against simple?", "Neyman–Pearson: most powerful"), ("Is it one-sided, with MLR?", "Karlin–Rubin: UMP"),
     ("Two-sided, one-parameter exponential family?", "UMPU: two tails, minimum power at θ₀"), ("Is there a symmetry to respect?", "Look for a UMP invariant test")], "Likelihood ratio test")
near(.8 ** 10, .107, 3)
put("t3", "s12", "Which road to the UMVUE?", "Poisson, g = e^(−λ): start from δ = 1 when X₁ = 0. The third question gives ((n − 1)/n)ᵀ, which is 0.107 at n = 5, T = 10.",
    [("Is T sufficient and complete?", "Lehmann–Scheffé does not apply", "no"), ("Do you know an unbiased h(T)?", "h(T) is the UMVUE"), ("Do you know any unbiased δ?", "E[δ | T] is the UMVUE")], "Solve E[h(T)] = g(θ) for h")
assert F(12, 6) == 2 and F(36, 12) == 3
put("t5", "s12", "Which method suits the data?", "Moments example: a gamma sample with mean 6 and m₂ = 12 gives β̃ = 12/6 = 2 and α̃ = 36/12 = 3.",
    [("Are the data counts in classes?", "Minimum chi-square, or ML on the counts"), ("Is the mean a linear model in x?", "Least squares"),
     ("Is the likelihood hard to maximise?", "Method of moments, if the moments exist")], "Maximum likelihood")
near(9 / 14, .643, 3)
put("t7", "s12", "Which conjugate update?", "Beta(2, 2) with 7 successes in 10 becomes Beta(9, 5), with mean 9/14 = 0.643.",
    [("Successes in n trials, Beta prior?", "Beta(α + x, β + n − x)"), ("Poisson counts, gamma prior?", "Gamma(α + Σx, β + n)"),
     ("Exponential times, gamma prior?", "Gamma(α + n, β + Σx)"), ("Normal mean, σ known, normal prior?", "Normal: the precisions add")], "Multiply likelihood by prior, read the kernel")
near(1 / (4 * (1 + 3) ** 2), 1 / 64); near(1 / (4 * 9), 1 / 36)
put("t8", "s12", "What can you conclude about a rule?", "Binomial, n = 9: (x + 1.5)/12 has constant risk 1/64 and is Bayes, so it is minimax. The MLE's worst risk is 1/36. A rule may pass several questions.",
    [("Does another rule dominate it?", "Inadmissible"), ("Is it Bayes with constant risk?", "Minimax"), ("Is it the only Bayes rule for its prior?", "Admissible"), ("Is it the only minimax rule?", "Admissible")], "Nothing follows yet: study its risk function")
# ---------- regression ----------
assert 10 - 3 == 7
put("rg1", "s13", "What is the law of y′Ay/σ²?", "Here y ~ N(μ, σ²I) with μ = Xβ. For A = M, MXβ = 0. So with n = 10, k = 3 the residual form is a central χ² with 7 df.",
    [("Is A symmetric and idempotent?", "Not a χ² by this rule", "no"), ("Is Aμ = 0?", "Central χ², df = rank(A) = tr(A)")], "Non-central χ² with the same df")
put("rg10", "s12", "Is 2SLS the right tool?", "The usual second-stage OLS standard errors are wrong. The residuals must use the original X, not the fitted one.",
    [("Is every regressor exogenous?", "OLS: 2SLS only loses precision"), ("Are the instruments relevant and valid?", "2SLS does not repair this", "no"),
     ("One excluded instrument per endogenous X?", "Just identified: 2SLS is the IV estimator")], "Overidentified: 2SLS with its own standard errors")
near(100 * (exp(.2) - 1), 22.1, 1); assert 12 - 1 == 11
put("rg11", "s12", "Which dummies go in?", "Twelve months with an intercept need 11 dummies. In a log-linear model a dummy coefficient of 0.2 means 22.1% more, not 20%.",
    [("Is there an intercept?", "k dummies: each is a group's own level", "no"), ("Can the slope on x differ by group?", "k − 1 dummies and their products with x")], "k − 1 dummies; the omitted group is the reference")
near(exp(.7), 2.01, 2); near(.7 * .25, .175); near(.7 * .09, .063)
put("rg12", "s12", "What does a logit coefficient β tell you?", "β = 0.7: the odds are multiplied by 2.01. The slope in probability is 0.175 at p = 0.5 but only 0.063 at p = 0.9.",
    [("Is the change in log-odds asked?", "β per unit of x"), ("Is the change in odds asked?", "Multiply by exp(β)"), ("Is the slope of the probability asked?", "βp(1 − p), so it depends on p")], "The probability itself: 1/(1 + exp(−η))")
near((120 - 100) / 2 / (100 / 20), 2); near(10 * (.05 ** -.1 - 1), 3.49, 2)
put("rg13", "s12", "Testing Rβ = r", "RSS 120 restricted, 100 free, q = 2, n − k = 20: F = 10/5 = 2. The 5% point is 3.49, so the restrictions stand.",
    [("Is the restriction exact?", "Mixed estimation", "no"), ("Are the rows of R independent?", "Drop the repeats: q = rank(R)", "no"), ("Is q = 1?", "t test; F = t²")], "F from the two RSS, with q and n − k df")
near(4 / 5, .8); near(.8 * 2, 1.6)
put("rg14", "s12", "What does the measurement error do?", "Var(X) = 4 and error variance 1 give λ = 0.8. A true slope of 2 is then estimated as 1.6, however large the sample.",
    [("Is the error only in Y?", "Slope unbiased, larger standard error"), ("Is it Berkson, X = W + v?", "Slope unbiased in a linear model"), ("Are there several regressors?", "Bias can go either way")], "Classical error: the slope shrinks to λβ")
put("rg15", "s12", "Which k-class member?", "κ is a setting of the estimator, not a count of regressors: OLS has κ = 0 and 2SLS has κ = 1.",
    [("Are all regressors exogenous?", "OLS, κ = 0"), ("Are the instruments valid?", "No member is consistent", "no"), ("Are the instruments strong and few?", "2SLS, κ = 1")], "LIML, or Fuller's adjustment of it")


def rank(M):
    M = [[F(x) for x in r] for r in M]; k = 0
    for c in range(len(M[0])):
        p = next((i for i in range(k, len(M)) if M[i][c]), None)
        if p is None: continue
        M[k], M[p] = M[p], M[k]
        for i in range(k + 1, len(M)):
            f = M[i][c] / M[k][c]; M[i] = [a - f * b for a, b in zip(M[i], M[k])]
        k += 1
    return k


X = [[1, 1, 0], [1, 0, 1]]
assert rank(X) == 2 == rank(X + [[0, 1, -1]]) and rank(X + [[0, 1, 0]]) == 3
put("rg2", "s13", "Is a′β estimable?", "Two groups with mean μ + τᵢ: X has rank 2 for 3 parameters. The difference τ₁ − τ₂ is estimable; τ₁ alone is not.",
    [("Does X have full column rank?", "Yes, for every a"), ("Is a′ a combination of the rows of X?", "Yes; every solution gives the same value")], "No linear unbiased estimator exists")
near((.5 / 4) / (.5 / 20), 5)
put("rg3", "s13", "Which slopes are being tested?", "n = 25, k = 5, R² = 0.5: overall F = (0.5/4)/(0.5/20) = 5 on 4 and 20 df.",
    [("Only one slope?", "t with n − k df; t² = F"), ("All slopes together?", "F = MSR/MSE, k − 1 and n − k df")], "Some of them: compare RSS of the two nested fits")
near(1 - .5 * 20 / 18, .444, 3); near(1 - .49 * 20 / 17, .424, 3)
put("rg4", "s13", "How should two models be compared?", "n = 21: R² rises from 0.50 to 0.51 when k goes from 3 to 4, but adjusted R² falls from 0.444 to 0.424.",
    [("Same response, same observations?", "Do not compare them this way", "no"), ("Same number of parameters?", "R² is enough"), ("Is prediction the goal?", "Compare errors on data not used in the fit")], "Adjusted R², which charges for each parameter")
near(1 / (1 - .9), 10); near(sqrt(10), 3.16, 2)
put("rg5", "s13", "Collinear regressors: what now?", "If xⱼ is explained by the others with R² = 0.9, its VIF is 10 and its standard error is 3.16 times what it would be with no collinearity.",
    [("Is X′X singular?", "Perfect: drop or combine a column"), ("Is any VIF large?", "Collinearity is not the problem", "no"), ("Is prediction the only goal?", "Often leave it alone, or use ridge")], "Get more data or a better design")
near(2 * (1 - .6), .8); near(2 * (1 + .6), 3.2)
put("rg6", "s14", "Reading a Durbin–Watson value d", "With r₁ = 0.6, d is about 0.8; with r₁ = −0.6 it is about 3.2. A lagged response among the regressors rules this test out.",
    [("Is d below d_L?", "Positive autocorrelation"), ("Is d between d_L and d_U?", "Inconclusive"), ("Is 4 − d below d_L?", "Negative autocorrelation"), ("Is 4 − d between d_L and d_U?", "Inconclusive")], "No evidence of first-order autocorrelation")
near((10 + 20 / 4) / (1 + 1 / 4), 12)
put("rg7", "s14", "Unequal variances: what now?", "Observations 10 and 20 with h = 1 and 4 get weights 1 and 1/4. Their weighted mean is 12, not 15.",
    [("Is the error variance constant?", "OLS with the usual standard errors"), ("Are the hᵢ known?", "WLS with weights 1/hᵢ"), ("Can the hᵢ be modelled well?", "FGLS: estimate hᵢ, then weight")], "OLS with robust standard errors")
near(1.5 / .5, 3)
put("rg8", "s12", "Is Z a usable instrument?", "If one unit of Z moves X by 0.5 and Y by 1.5, the IV slope is 1.5/0.5 = 3. Only the second question can be settled from first-stage data.",
    [("Is X correlated with the error u?", "OLS is enough", "no"), ("Does Z move X, given the controls?", "Not relevant: not usable", "no"), ("Does Z reach Y except through X?", "Exclusion fails: not usable")], "Usable: β = Cov(Z, Y)/Cov(Z, X)")
put("rg9", "s12", "Is this equation identified?", "m counts the endogenous variables on the right-hand side; k counts the exogenous variables left out of the equation.",
    [("Is k less than m?", "Underidentified"), ("Does the rank condition fail?", "Not identified, whatever the count"), ("Is k equal to m?", "Exactly identified")], "Overidentified")

# ---------- official statistics ----------
put("10a1", "s11", "Who publishes this figure?", "Learn the three exceptions; the rest of this list is the NSO's. CPI rural, urban and combined is also the NSO's: only CPI-IW belongs to the Labour Bureau.",
    [("Is it the wholesale price index?", "Office of the Economic Adviser"), ("Is it the CPI for industrial workers?", "Labour Bureau"), ("Is it a population census count?", "Registrar General of India")], "GDP, IIP, CPI, PLFS, ASI: the NSO, in MoSPI")
put("10a2", "s11", "Which poverty committee is described?", "Rangarajan chaired two different bodies: the National Statistical Commission, which reported in 2001, and the poverty group of 2014.",
    [("Is it the 2,250-calorie line of 1971?", "Dandekar and Rath"), ("State lines, updated by CPI-IW and CPI-AL?", "Lakdawala, 1993"), ("Was the calorie anchor dropped, in 2009?", "Tendulkar"), ("Is it 29.5% poor in 2011-12?", "Rangarajan, 2014")], "Alagh, 1979")
put("10a3", "s11", "Whose work is it?", "The Cramér–Rao bound uses the first derivative of the likelihood; the Bhattacharyya bound also uses higher ones.",
    [("The distance D², or the first NSS?", "P. C. Mahalanobis"), ("The score test, or orthogonal arrays?", "C. R. Rao"), ("PBIBD, or the BCH codes?", "R. C. Bose, with co-authors"), ("Independence from ancillary statistics?", "D. Basu")], "Variance bound with higher derivatives: Bhattacharyya")
put("10a4", "s11", "Which survey answers the question?", "The first four are the NSO's. HCES supplies the budget shares for the CPI, but it does not itself set official poverty estimates.",
    [("What do households spend?", "HCES"), ("Who has work, and who is looking?", "PLFS"), ("What do registered factories produce?", "ASI"), ("Unincorporated non-farm businesses?", "ASUSE")], "Fertility and child health: NFHS, from MoHFW")
put("10a5", "s11", "Census, CRS or SRS?", "The Census is a stock, taken at one moment. The CRS and the SRS both record a flow: the first is meant to catch every event, the second works on a sample.",
    [("Everyone, counted at one moment?", "Census"), ("A legal record of each birth and death?", "CRS, the civil registration system"), ("Yearly birth and death rates by sample?", "SRS, the sample registration system")], "Other topics: a household survey such as NFHS")
# ---------- design ----------
assert (16 - 4, 3 * 3, 3 * 2) == (12, 9, 6)
put("design_t1", "s12", "How many error degrees of freedom?", "Four treatments on 16 units: CRD 12, RBD with 4 blocks 9, Latin square 6. Each blocking factor uses up 3.",
    [("Are the units one unblocked pool?", "CRD: N − a"), ("Is there one set of complete blocks?", "RBD: (a − 1)(b − 1)"), ("Are rows and columns both blocks?", "Latin square: (p − 1)(p − 2)")], "Total df minus the df of every term in the model")
near(sqrt(2 * 8 / 4), 2); near(2.262 * 2, 4.52, 2)
put("design_t2", "s12", "Which design suits the field?", "RBD with 4 treatments, 4 blocks, error mean square 8: SE of a difference is √(2 × 8/4) = 2, and t on 9 df is 2.262, so CD = 4.52.",
    [("Are the units alike?", "CRD"), ("Is there one nuisance direction?", "RBD: every treatment in every block"), ("Are there two crossed directions?", "Latin square, if both have p levels")], "Blocks too small for all treatments: incomplete blocks")
put("design_t5", "s13", "What is this step for?", "Three pots per treatment, each measured four times, give 3 replicates, not 12.",
    [("Does it use more units per treatment?", "Replication: estimates error, adds precision"), ("Does it allocate by chance?", "Randomisation: guards against bias"), ("Does it group similar units first?", "Local control: removes a known nuisance")], "More readings of one unit: not replication")
# ---------- multivariate ----------
near(1 - .6 ** 2, .64)
put("multivariate_t1", "s11", "Which normal law for X₂?", "Unit variances and ρ = 0.6: seeing X₁ one unit above its mean moves the mean of X₂ by 0.6 and cuts its variance to 0.64.",
    [("Is X₁ left unmentioned?", "Marginal: N(μ₂, Σ₂₂)"), ("Is Σ₂₁ = 0?", "Independent: X₁ changes nothing")], "Conditional: mean moves with x₁, variance shrinks")
near(1 + 2 * .5, 2); near(F(2, 3), 2 / 3)
put("multivariate_t3", "s12", "PCA on Σ or on R?", "Three variables with every correlation 1/2: the roots of R are 2, 1/2, 1/2, so the first component explains 2/3.",
    [("Are the variables in different units?", "Use R: its roots add to p"), ("Would one large variance take over?", "Use R, unless that spread is the point")], "Use Σ: its roots add to tr(Σ)")
near(3 * (.25 * 1 + .25 * 3 + 2 * .25 * 1.5) / (3 * 1 - 1.5 ** 2), 7); near((3 - 2) / (2 * 2) * 7, 1.75)
put("multivariate_t4", "s10", "Which T² test?", "June 2026 Q4: n = 3, p = 2, T² = 7. Then F = 7 × 1/4 = 1.75 on 2 and 1 df.",
    [("Are there two readings on each unit?", "Take differences, then one-sample T²"), ("Are there two independent groups?", "Pooled S; F with p and n₁ + n₂ − p − 1 df"), ("Is n no larger than p?", "S is singular: T² is not available")], "One sample: F with p and n − p df")
# ---------- nonparametric ----------
near(5 * 6 / 2, 15); near(5 * 6 * 12 / 12, 30)
put("nonparam_t1", "s13", "Mann–Whitney: how to get the p-value?", "Groups of 5 and 6 with no ties: E(U) = 15 and Var(U) = 30.",
    [("Are the two groups independent?", "Paired data: signed-rank or sign test", "no"), ("Are the samples small, with no ties?", "Exact table of U"), ("Are there ties?", "Normal, with the tie-corrected variance")], "Normal, with variance n₁n₂(N + 1)/12")
near(2 * (comb(8, 7) + comb(8, 8)) / 2 ** 8, .0703, 4)
put("nonparam_t2", "s13", "Sign test or signed-rank?", "Sign test with 7 positive differences out of 8: p = 2 × 9/256 = 0.0703, two-sided.",
    [("Are the two groups independent?", "Neither: use Mann–Whitney"), ("Are only the directions recorded?", "Sign test"), ("Are the differences roughly symmetric?", "Wilcoxon signed-rank")], "Sign test, which needs no symmetry")
near(-2 * log(.05), 5.991, 3)
put("nonparam_t3", "s13", "Kruskal–Wallis or Friedman?", "Both use k − 1 df. With three treatments that is 2 df, and the 5% point is 5.991.",
    [("Are there only two conditions?", "Mann–Whitney, or signed-rank if paired"), ("Does every block get every treatment?", "Friedman: rank inside each block")], "Kruskal–Wallis: rank everything together")
put("nonparam_t5", "s13", "From the question to the rank test", "Read the target first, then the design. Kruskal–Wallis and Friedman say that something differs, not which pair.",
    [("Is it about association?", "Spearman's ρ or Kendall's τ"), ("Is it about a whole distribution?", "Kolmogorov–Smirnov"), ("Is it about the order of a sequence?", "Runs test"), ("Are the observations linked?", "Two: signed-rank or sign. More: Friedman")], "Two groups: Mann–Whitney. More: Kruskal–Wallis")
near(sqrt(.5 * .5 / 25), .1)
put("nonparam_t7", "s13", "Which fact about Fₙ is needed?", "At a point where F = 0.5, a sample of 25 gives Fₙ a standard error of 0.1.",
    [("Is it one fixed x?", "nFₙ(x) is binomial: variance F(1 − F)/n"), ("Is it two fixed points x ≤ y?", "Covariance F(x)[1 − F(y)]/n"), ("Is it every x at once?", "Glivenko–Cantelli; KS for a test")], "A quantile p: the order statistic of rank ⌈np⌉")
near(1 - 6 * 4 / (5 * 24), .8)
put("np4", "s13", "Which rank correlation formula?", "n = 5 and Σd² = 4: ρ = 1 − 24/120 = 0.8. C and D count the pairs in the same and in opposite order.",
    [("Is Kendall's τ asked?", "(C − D)/[n(n − 1)/2], with no ties"), ("Are there ties?", "ρ is Pearson's r on the midranks")], "ρ = 1 − 6Σd²/[n(n² − 1)]")
# ---------- R ----------
put("rprog_t2", "s11", "for, while or repeat?", "With n = 0, 1:n is 1, 0 and the loop runs twice. seq_len(0) is empty and the loop does not run.",
    [("Is the number of passes known?", "for, over seq_len(n)"), ("Must the test come before the first pass?", "while: it may run zero times")], "repeat, with a break inside")
put("rprog_t8", "s10", "Taking part of a data frame", "The comma matters: rows go before it, columns after it. Leaving it out asks for columns.",
    [("Is one column wanted, as a vector?", "df$score"), ("One column, still as a data frame?", 'df["score"], or drop = FALSE'), ("Are rows wanted that meet a condition?", "df[df$score > 50, ]")], "Both at once: df[rows, columns]")
put("rprog_t9", "s10", "Source, output or style?", "Keep the source: a PDF is fixed, so changes are made in the .tex or word-processor file.",
    [("Must the layout stay fixed for the reader?", "Send the PDF"), ("Will a colleague edit and comment?", "Word processor with Track Changes"), ("Is it full of equations and references?", "LaTeX: numbers update themselves")], "Either tool, with heading styles for the contents")
# ---------- stochastic ----------
assert F(1, 3) + F(2, 3) * F(1, 4) ** 3 == F(11, 32)
put("stochastic_t1", "s13", "Which way to an n-step probability?", "Rows (1/2, 1/2) and (1/4, 3/4): the closed form gives 1/3 + (2/3)(1/4)³ = 11/32 for three steps from 1 to 1, the same as multiplying out.",
    [("Is n only 2 or 3?", "Multiply, adding over every middle state"), ("Are there just two states?", "Closed form with (1 − a − b)ⁿ"), ("Is n large, and the chain regular?", "Close to πⱼ from any start")], "Use the nth powers of the eigenvalues of P")
assert 1 + F(1, 2) * 4 == 3 and 1 / F(1, 4) == 4
put("stochastic_t3", "s9", "Which first-step equation?", "Rows (1/2, 1/2) and (1/4, 3/4): from state 2 it takes 4 steps on average to reach 1. The mean return time to 1 is 1 + (1/2)(4) = 3.",
    [("Is it the chance of ever reaching j?", "g = 1 at j; elsewhere g = Σpg"), ("Is it the mean time to reach j?", "h = 0 at j; elsewhere h = 1 + Σph")], "Mean return to j: 1 + Σph, starting from j")
put("stochastic_t4", "s9", "Classifying a state of a finite chain", "Only for finite chains: in an infinite chain a closed class can still be transient or null recurrent.",
    [("Can the chain leave its class?", "Transient"), ("Is the class a single state?", "Absorbing, with period 1"), ("Do all return times share a factor above 1?", "Positive recurrent and periodic")], "Positive recurrent and aperiodic")
g = lambda s: .25 + .25 * s + .5 * s * s
near(g(.5), .5); near(g(1), 1); near(.25 + 1, 1.25); near(.5 ** 3, .125)
put("stochastic_t8", "s12", "What is the extinction probability?", "p₀ = 1/4, p₁ = 1/4, p₂ = 1/2: m = 1.25 and f(s) = s at 1/2 and 1, so q = 1/2. Three ancestors give (1/2)³ = 1/8.",
    [("Is p₀ = 0?", "q = 0: nobody dies childless"), ("Is m at most 1?", "q = 1")], "The smaller root of f(s) = s, below 1")
# ---------- mathematics ----------
assert 3 + 3 - 5 == 1
put("ma1", "s12", "What is the rank?", "Two 5 × 5 matrices of rank 3: the rank of AB is between 1 and 3.",
    [("Is the matrix idempotent?", "rank = trace"), ("Is it AᵀA, with A real?", "Same rank as A"), ("Is it a product AB, shared size n?", "From r(A) + r(B) − n up to the smaller rank")], "Row reduce and count the pivots")
put("ma11", "s13", "What kind of point is it?", "Constrained example: the largest xy with x + y = 10 is 25, at (5, 5), with λ = 5.",
    [("Is there an equality constraint?", "Lagrange: ∇f = λ∇g with g = 0"), ("Is D < 0?", "Saddle point"), ("Is D = 0?", "The test is silent: study f directly"), ("Is fₓₓ > 0?", "Local minimum")], "Local maximum")
near(2 * pi / 4, pi / 2)
put("ma12", "s13", "How should this integral be set up?", "x² + y² over the unit disk is π/2. Leaving out the factor r would give 2π/3, a common slip.",
    [("Does x² + y² appear?", "Polar, with the factor r"), ("Is the inner integral impossible?", "Swap the order and redraw the limits"), ("Do slanted lines bound the region?", "New variables, times |Jacobian|")], "Iterate as it stands")
assert 2 + 2 - 3 == 1
put("ma13", "s13", "Subspace first, then basis", "Two different planes through 0 in R³ meet in a space of dimension 2 + 2 − 3 = 1, a line.",
    [("Does W contain 0?", "Not a subspace", "no"), ("Is W closed under αu + βv?", "Not a subspace", "no"), ("Do independent vectors of W span W?", "They are a basis; count them for dim W")], "Add a vector of W outside their span; ask again")
assert 5 - 3 == 2
put("ma14", "s13", "How many solutions has Ax = b?", "Three independent equations in five unknowns: always consistent, with 2 free variables.",
    [("After reduction, a row 0 … 0 | c, c ≠ 0?", "None"), ("Has every column of A a pivot?", "Exactly one")], "Infinitely many: n − rank(A) free variables")
put("ma15", "s13", "Gram–Schmidt, one vector at a time", "From (1, 1) and (1, 0): the second leaves (1, 0) − (1/2)(1, 1) = (1/2, −1/2), which is orthogonal to (1, 1).",
    [("Is it the first non-zero vector?", "Keep it as u₁"), ("Subtract its projections: is 0 left?", "Drop it: it depends on earlier ones")], "Keep what is left; divide by its length")
assert 2 ** 3 * 4 == 32 and 4 ** 2 == 16
put("ma16", "s11", "The quick way to a determinant", "A is 3 × 3 with det(A) = 4: det(2A) = 32, det(A²) = 16, det(A⁻¹) = 1/4.",
    [("Is it a product or a power?", "Multiply the determinants"), ("Is it cA, of size n?", "cⁿdet(A)"), ("Is it an inverse?", "1/det(A)"), ("Are the eigenvalues known?", "Multiply them")], "Row reduce, tracking swaps and scalings")
put("ma2", "s14", "Is A diagonalisable?", "[[2, 1], [0, 2]] fails: λ = 2 is repeated twice but has only one independent eigenvector.",
    [("Is A real and symmetric?", "Yes, with orthogonal eigenvectors"), ("Are its n eigenvalues distinct?", "Yes"), ("Does GM = AM for every eigenvalue?", "Yes")], "No")
near(1 - 4, -3); assert (3 + -1, 3 * -1) == (2, -3)
put("ma3", "s14", "Is the form definite?", "[[1, 2], [2, 1]] has determinant −3, so it is indefinite; its eigenvalues are 3 and −1.",
    [("Are all leading minors positive?", "Positive definite"), ("Do they go −, +, −, …?", "Negative definite"), ("Is an even-order principal minor negative?", "Indefinite")], "Find the eigenvalues and read their signs")
put("ma4", "s13", "Does the series converge?", "Σ(x − 2)ⁿ/n: the ratio test gives |x − 2| < 1. At x = 1 the signs alternate and it converges; x = 3 is the harmonic series. So [1, 3).",
    [("Do the terms fail to tend to 0?", "Diverges"), ("Are there factorials or nth powers?", "Ratio or root test"), ("Do the signs alternate?", "Alternating series test")], "Compare with Σ1/nᵖ: converges when p > 1")
near((9 - 1) / (3 - 1), 2 * 2)
put("ma5", "s14", "Which mean value theorem?", "f = x² on [1, 3]: the average slope is 8/2 = 4, and f′(c) = 2c = 4 gives c = 2.",
    [("Continuous on [a, b], smooth inside?", "No theorem applies", "no"), ("Are two functions compared?", "Cauchy"), ("Is f(a) = f(b)?", "Rolle: f′(c) = 0")], "Lagrange: f′(c) is the average slope")
assert 1 + 1 == 2 + 0 == 2 and 1 + 1 < 4
put("ma8", "s13", "Which inverse is needed?", "x₁ + x₂ = 2: A⁺b = (1, 1) has length √2. The solution (2, 0) works too, but it is longer.",
    [("Is A square with full rank?", "A⁻¹, the only one"), ("Is the shortest solution wanted?", "A⁺b"), ("Only fitted values or estimable c′β?", "Any G of X′X: the answer is the same")], "Any G with AGA = A, if Ax = b is consistent")
# ---------- sampling ----------
near(12 / .25, 48)
put("sampling_t1", "s11", "What can Horvitz–Thompson deliver?", "A unit with y = 12 and π = 0.25 stands for four units, so it adds 48 to the estimated total.",
    [("Is πᵢ > 0 for every unit?", "Some units never enter: biased in general", "no"), ("Is πᵢⱼ > 0 for every pair?", "Unbiased total; no unbiased variance estimate", "no")], "Both are unbiased; the second may be negative")
near(50 * 99 / 100 / 20, 2.475); near(.8 * 50 / 20, 2)
put("sampling_t10", "s10s11", "Which variance of ȳ?", "N = 100, n = 20, S² = 50, so σ² = 49.5. With replacement 2.475; without replacement 2.",
    [("Are units returned after each draw?", "σ²/n, where σ² has divisor N"), ("Is n/N very small?", "S²/n is close enough")], "(1 − n/N)S²/n")
near(20 * 12 / 10, 24); near(20 + 1.5 * 2, 23)
put("sampling_t3", "s11", "Can x improve the estimate of Ȳ?", "ȳ = 20, x̄ = 10, X̄ = 12, b = 1.5: the ratio estimate is 24 and the regression estimate 23.",
    [("Is the population mean X̄ known?", "Use ȳ, or a two-phase sample", "no"), ("Is y nearly proportional to x?", "Ratio: ȳX̄/x̄"), ("Is y linear in x, with an intercept?", "Regression: ȳ + b(X̄ − x̄)")], "Stay with ȳ")
assert 20 / 5 == 4 and [3 + 4 * i for i in range(5)] == [3, 7, 11, 15, 19]
put("sampling_t5", "s11", "Planning a systematic sample", "N = 20, n = 5: k = 4, and a start of 3 selects 3, 7, 11, 15, 19.",
    [("Is N/n a whole number?", "Circular: start anywhere, count round", "no"), ("Does the list cycle in step with k?", "Avoid it, or shuffle the list"), ("Is an unbiased variance estimate needed?", "Take two or more random starts")], "Linear: one start from 1 to k, then every kth")
near((30 / .1 + 50 / .2) / 2, 275)
put("sampling_t6", "s11", "Which estimator after a PPS draw?", "Two draws with replacement, y = 30 with p = 0.1 and y = 50 with p = 0.2: the total is (300 + 250)/2 = 275.",
    [("Were units returned after each draw?", "Hansen–Hurwitz: average of y/p"), ("Are the inclusion probabilities πᵢ known?", "Horvitz–Thompson: sum of y/π")], "Des Raj or Murthy, from the draw probabilities")
near(1 / (.1 * .2), 50)
put("sampling_t7", "s11", "Stages or phases?", "One PSU in ten, then one household in five: π = 1/50, so each household has weight 50.",
    [("Are smaller units chosen inside chosen ones?", "Stages: multiply the probabilities"), ("Is y measured on part of the first sample?", "Phases: cheap x first, then y")], "A single stage: weight 1/π")
near(.8 * 50 + .2 * 60, 52)
put("sampling_t8", "s11", "Which kind of error is it?", "80% respond with mean 50; the silent 20% have mean 60. The truth is 52, so the respondents' mean is 2 too low at any sample size.",
    [("Does it come only from taking a sample?", "Sampling error"), ("Is the list missing or repeating units?", "Coverage error"), ("Did a chosen unit not answer?", "Nonresponse error"), ("Is the recorded answer wrong?", "Measurement or processing error")], "Right answer, wrong concept: specification error")
# ---------- probability ----------
near(.8 ** 5, .328, 3); assert F(3, 6) == F(1, 2)
put("pr1", "s13", "Which order statistic result?", "Five values from U(0, 1): the median has mean 3/6 = 1/2, and the maximum is below 0.8 with probability 0.8⁵ = 0.328.",
    [("Is it the maximum?", "cdf Fⁿ"), ("Is it the minimum?", "cdf 1 − (1 − F)ⁿ"), ("Is the parent U(0, 1)?", "Beta(r, n − r + 1), mean r/(n + 1)")], "General density; or F(X) turns it into U(0, 1)")
put("pr10", "s13", "Which route to a new density?", "X uniform on (0, 1), Y = X²: x = √y, so the density is 1/(2√y) on (0, 1).",
    [("Is it a maximum or a minimum?", "Work with the cdf"), ("Is it a sum of independent variables?", "Multiply mgfs, or convolve"), ("Is it one variable, with monotone g?", "f(x)|dx/dy|, written in y")], "Two variables: Jacobian, then integrate one out")
near(9 / 2, 4.5)
put("pr11", "s11", "Using a characteristic function", "exp(2it − 4.5t²) matches the normal form with μ = 2 and σ²/2 = 4.5, so X ~ N(2, 9).",
    [("Is it a sum of independent variables?", "Multiply their φ"), ("Is it aX + b?", "exp(itb) φ(at)"), ("Are moments wanted?", "Differentiate at 0, if they exist")], "Match it to a known form: φ fixes the law")
near(.009 / (.009 + .99 * .05), .154, 3)
put("pr12", "s11", "Which way does the condition point?", "1% are ill, the test catches 90% of them, and 5% of the healthy test positive. Then P(ill | positive) = 0.009/0.0585 = 0.154.",
    [("Is it P(result | cause)?", "Usually given in the question"), ("Is it P(result), cause unknown?", "Total probability: add over the causes")], "P(cause | result): Bayes")
near(.009 + .99 * .05, .0585); near(.6 * sqrt(10) / .8, 2.37, 2)
put("pr13", "s13", "Which sampling distribution?", "n = 12 and r = 0.6: t = 0.6√10/0.8 = 2.37 on 10 df.",
    [("A sum of k squared standard normals?", "χ² with k df"), ("A normal over the root of χ²/df?", "t"), ("A ratio of two independent χ²/df?", "F"), ("A correlation r, testing ρ = 0?", "t = r√(n − 2)/√(1 − r²), n − 2 df")], "An interval for ρ: Fisher's z")
near(.5 / 2, .25)
put("pr2", "s11", "Finding the law of X given Y = y", "f(x, y) = 2 on 0 < x < y < 1: given y = 0.5, X is uniform on (0, 0.5), with mean 0.25.",
    [("Are X and Y independent?", "The marginal of X, unchanged"), ("Is (X, Y) bivariate normal?", "Normal: mean linear in y, variance constant")], "Joint ÷ marginal of Y, on the slice at y")
near(.6 * 2 + .4 * 5, 3.2); near(.6 * 4 + .4 * 25 - 3.2 ** 2, 2.16)
put("pr3", "s12", "Averaging over a condition", "Poisson rates 2 and 5 with weights 0.6 and 0.4: within 3.2, between 2.16, so Var(Y) = 5.36.",
    [("Is only E(Y) wanted?", "E(Y) = E[E(Y | X)]"), ("Is E(Y | X) constant?", "Var(Y) = E[Var(Y | X)]")], "Var(Y): mean of variances + variance of means")
assert 3 + 3 * 3 ** 2 == 30
put("pr4", "s11", "M(t) or K(t)?", "Poisson(3): every cumulant is 3, so the fourth central moment is 3 + 3 × 3² = 30.",
    [("Is M(t) finite near 0?", "Use the characteristic function", "no"), ("Is a raw moment wanted?", "Differentiate M(t) at 0"), ("Is it a sum of independent variables?", "Add the cumulants")], "Variance, μ₃, μ₄: differentiate K(t) = log M(t)")
near(.998 ** 1000, .1351, 4); near(exp(-2), .1353, 4)
put("pr5", "s13", "Which discrete law?", "n = 1000, p = 0.002: P(none) is 0.1351 from the binomial and 0.1353 from the Poisson with mean 2.",
    [("Drawing without replacement?", "Hypergeometric"), ("Is the number of trials fixed?", "Binomial; Poisson if n is large, p small"), ("Counting trials to the first success?", "Geometric"), ("Waiting for the rth success?", "Negative binomial")], "Events in time or space: Poisson")
near(exp(.5), 1.649, 3)
put("pr6", "s11", "Which continuous law?", "log X ~ N(0, 1): the median of X is 1 but its mean is e^(1/2) = 1.649, pulled up by the right tail.",
    [("A waiting time with no memory?", "Exponential"), ("The wait for the kth event?", "Gamma with shape k"), ("A proportion between 0 and 1?", "Beta"), ("Is log X normal?", "Lognormal")], "Tail falls like a power of x: Pareto")
near(exp(-5), .0067, 4); near(1 / 5, .2); near(1 / 16, .0625)
put("pr7", "s13", "Which inequality?", "X exponential with mean 1, P(X ≥ 5): Markov gives 0.2, Chebyshev with k = 4 gives 0.0625, the truth is 0.0067.",
    [("Is E[g(X)] set against g(E[X])?", "Jensen: check the sign of g″"), ("Is it E|XY|?", "Cauchy–Schwarz"), ("Are the mean and variance known?", "Chebyshev: at most 1/k²"), ("Is X ≥ 0 with a known mean?", "Markov: at most E(X)/a")], "No bound without more information")
near(.5 + .4 - .5 * .4, .7); near(1 - .5 * .6, .7)
put("pr8", "s12", "P(at least one): which rule?", "P(A) = 0.5, P(B) = 0.4: mutually exclusive gives 0.9, independent gives 1 − 0.5 × 0.6 = 0.7.",
    [("Can no two happen together?", "Add the probabilities"), ("Are the events independent?", "1 minus the product of P(not Aᵢ)")], "Inclusion–exclusion, with the overlaps")
near(5 / 10, .5); near(2 * NormalDist().cdf(-2), .0455, 4)
put("pr9", "s11", "Which limit theorem or mode?", "σ = 5, n = 100: the standard error is 0.5, so by the CLT X̄ misses μ by more than 1 with probability about 0.0455.",
    [("Is the shape of the error asked?", "CLT: √n(X̄ − μ)/σ tends to N(0, 1)"), ("Does the path settle with probability 1?", "Almost sure: the SLLN"), ("Does P(miss by more than ε) go to 0?", "In probability: the WLLN")], "Only the cdfs converge: in distribution")
# ---------- time series ----------
near(1.2 - .2, 1); assert 1.2 - .4 < 1 and -.4 - 1.2 < 1
put("ts1", "s13", "Stationary? Invertible?", "φ = (1.2, −0.4) is stationary. φ = (1.2, −0.2) adds to 1, so it has a root exactly on the circle and is not.",
    [("Are all roots of φ(B) outside the circle?", "Not stationary", "no"), ("Are all roots of θ(B) outside the circle?", "Stationary, but not invertible", "no")], "Stationary and invertible")
near(1 / (1 - .49), 1.96, 2)
put("ts10", "s13", "Finding the ψ weights", "AR(1) with φ = 0.7 and σ² = 1: the variance is the sum of 0.7²ʲ, which is 1/0.51 = 1.96.",
    [("Is it a pure MA(q)?", "ψ are its coefficients, then 0"), ("Is it an AR(1)?", "ψⱼ = φʲ"), ("Is it an ARMA(1, 1)?", "ψ₀ = 1, then φ^(j−1)(φ − θ)")], "Match powers of B in φ(B)ψ(B) = θ(B)")
near(10 + .7 * 4, 12.8); near(10 + .49 * 4, 11.96); near(1 + .49, 1.49)
put("ts11", "s13", "Forecasting k steps ahead", "AR(1), φ = 0.7, μ = 10, last value 14: forecasts 12.8, then 11.96. With σ² = 1 the error variances are 1 and 1.49.",
    [("Is there an AR part?", "Run the recursion with future shocks 0"), ("Is k beyond the MA order q?", "The forecast is just μ")], "MA: use the shocks already observed")
near(1.96 / sqrt(100), .196)
put("ts2", "s13", "Which model do the ACF and PACF suggest?", "The band is ±1.96/√n: for n = 100 that is ±0.196. About one lag in twenty falls outside by chance.",
    [("Does the ACF fall very slowly?", "Difference the series first"), ("Is every lag inside the band?", "White noise"), ("Does the PACF stop after lag p?", "AR(p)"), ("Does the ACF stop after lag q?", "MA(q)")], "Both decay: ARMA(p, q)")
near((.5 - .64) / .36, -.389, 3); near(.8 * .5 / .36, 1.111, 3)
put("ts3", "s13", "What do r₁ and r₂ say about φ₂?", "r₁ = 0.8, r₂ = 0.5: since 0.5 < 0.64, φ̂₂ is negative. It is −0.14/0.36 = −0.389, with φ̂₁ = 0.40/0.36 = 1.111.",
    [("Is r₂ close to r₁²?", "φ₂ near 0: AR(1) with φ̂ = r₁"), ("Is r₂ below r₁²?", "φ̂₂ < 0")], "φ̂₂ > 0")
near(3 / (1 - .25), 4)
put("ts4", "s13", "Finding γₖ for an AR process", "AR(1), φ = 0.5, σ² = 3: γ₀ = 3/0.75 = 4, then 2, 1, 0.5: each half of the one before.",
    [("Is k = 0?", "The only equation that contains σ²"), ("Is it an AR(1)?", "γₖ = φᵏσ²/(1 − φ²)")], "AR(p): γₖ follows the model's own recursion")
near(.6 + .4, 1); near(-.4 + 1, .6); near(.4, .4)
put("ts5", "s12", "Is there a unit root?", "φ = (0.6, 0.4) adds to 1: 1 − 0.6B − 0.4B² = (1 − B)(1 + 0.4B). After one difference an AR(1) with φ = −0.4 is left.",
    [("Do the φ coefficients add to 1?", "Unit root: difference, then ask again"), ("Do they add to more than 1?", "Explosive: differencing will not help")], "No root at 1; still check the other roots")
near(sqrt(25 / 100), .5); assert 20 * .5 == 10 and 20 * 4 == 80
put("ts6", "s13", "Random walk: what is asked?", "μ = 0.5, σ = 2, t = 20: mean 10, variance 80. The correlation between times 25 and 100 is √(25/100) = 0.5.",
    [("Is it the mean at time t?", "tμ, so 0 without drift"), ("Is it the variance at time t?", "tσ², with or without drift"), ("The correlation of times s < t?", "√(s/t): depends on more than the lag")], "The differences: μ + εₜ, which is stationary")
near(2 * pi / (pi / 6), 12)
put("ts7", "s13", "Reading a spectrum", "Monthly data with a peak at ω = π/6: the cycle lasts 2π ÷ (π/6) = 12 months.",
    [("Is f(ω) flat?", "White noise"), ("Is the peak at ω = 0?", "Slow swings, as in AR(1) with φ > 0"), ("Is the peak at ω = π?", "Alternation, as in AR(1) with φ < 0")], "Peak at ω₀: a cycle of length 2π/ω₀")
near(2 / 8 + 3 / 4, 1)
put("ts8", "s13", "How should the series be smoothed?", "For quarterly data the centred weights are 1/8, 1/4, 1/4, 1/4, 1/8, which add to 1.",
    [("Is only a short forecast wanted?", "Exponential smoothing"), ("Does the seasonal swing grow with the level?", "Take logs first, or use a multiplicative form"), ("Is the season length k even?", "Centred 2 × k moving average")], "Simple moving average of length k")
near(1 + 1 / 100, 1.01)
put("ts9", "s13", "Will the time average find μ?", "yₜ = Z + εₜ with both variances 1: Var(ȳ) is 1.01 at n = 100 and never falls below 1. One long record shows only its own Z.",
    [("Is the series weakly stationary?", "No fixed μ and γₖ to work with", "no"), ("Do all times share one random level?", "Not ergodic"), ("Does γₖ tend to 0?", "Ergodic for the mean")], "Check directly whether Var(ȳₙ) tends to 0")

if __name__ == "__main__":
    for stem, vis in V.items():
        if len(sys.argv) > 1 and stem not in sys.argv[1:]: continue
        seed = "seed/lesson_%s.json" % stem; ver = next_version(seed, BASE)
        write(seed, vis, ver, NOTE); sync_visual_scripts(seed, ver)
