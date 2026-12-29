#!/usr/bin/env python3
# Lesson 4.7 - Bayesian estimation and conjugate priors (Unit IV).
#
# Every number in this lesson was computed, not recalled:
#   Beta-Binomial  prior Beta(2,3), x=7 of n=10 -> Beta(9,6); mean 0.6, mode 8/13=0.615385,
#                  prior weight (a+b)/(a+b+n)=1/3, and (1/3)(0.4)+(2/3)(0.7)=0.6 exactly.
#   Normal-Normal  prior N(100,25), sigma^2=36, n=9, xbar=112 -> precision 0.29,
#                  posterior variance 3.448276, sd 1.856953, mean 110.344828,
#                  prior weight 0.137931, 95% credible (106.7053, 113.9844).
#   Gamma-Poisson  prior Gamma(3,2), sum x=14, n=7 -> Gamma(17,9); mean 1.888889,
#                  mode 1.777778, exact median 1.851984 (bisection on the incomplete
#                  gamma), against the approximation (a-1/3)/b = 1.851852.
import json, io

def P(*x): return list(x)
SC = []

SC.append(dict(
  kind="foundation", id="s0", title="Before the lesson — four things it will assume", mins=5,
  objective="Have Bayes' theorem, the standard densities and the idea of a loss function ready, so the conjugate "
            "machinery is bookkeeping rather than new mathematics.",
  body=P(
   "This topic is less new mathematics than it looks. Bayes' theorem you already have; the Beta and Gamma densities "
   "you already have; what is new is pointing them at a parameter instead of at data, and noticing that certain "
   "prior-likelihood pairs leave the algebra in the same family it started in.",
   "The four checks below are the pieces. If they are solid, every conjugate update in this lesson is a matter of "
   "adding two numbers to two numbers."),
  items=[
   dict(ask="State Bayes' theorem in the form used for a parameter, and say which piece is usually not computed.",
     recall="π(θ | x) = f(x | θ) π(θ) / ∫ f(x | θ) π(θ) dθ, or simply posterior ∝ likelihood × prior. The denominator "
            "— the marginal or prior predictive m(x) — is a constant in θ and is usually left out, because it only "
            "normalises.",
     refresh=P(
      "The numerator is the whole of the statistical content: the likelihood you already know how to write, multiplied "
      "by whatever you were willing to assume before seeing the data. The denominator does not involve θ at all, so it "
      "cannot change the SHAPE of the posterior, only its scale.",
      "That is why the working symbol is ∝ rather than =. You multiply prior by likelihood, recognise the resulting "
      "kernel as a standard density, and read off its parameters. The normalising constant comes free with the "
      "recognition.",
      "When the kernel is not recognisable, the integral has to be done or approximated, and that is where "
      "computational Bayes begins. The syllabus stays on the conjugate cases, where recognition always works.")),
   dict(ask="Write the Beta(α, β) and Gamma(α, β) densities, with their means.",
     recall="Beta: f(θ) ∝ θ^(α−1)(1 − θ)^(β−1) on (0,1), with mean α/(α+β) and, for α, β > 1, mode "
            "(α−1)/(α+β−2). Gamma in the rate parameterisation: f(λ) ∝ λ^(α−1) e^(−βλ) on (0,∞), with mean α/β, "
            "variance α/β² and, for α > 1, mode (α−1)/β.",
     refresh=P(
      "These two densities are the ones that absorb binomial and Poisson data without changing family, so their "
      "kernels have to be instantly recognisable. In each case the kernel is a power of the variable times something "
      "simple, and the parameters are read off the exponents.",
      "Watch the Gamma parameterisation. In the rate form the second parameter multiplies λ in the exponential and the "
      "mean is α/β; in the scale form the mean is αβ. Indian textbooks use both, and an exam answer should state which "
      "one it is using. This lesson uses the rate form throughout.",
      "For the Beta, note that mean and mode are different, and that the mode exists only when both parameters exceed "
      "1. Which one you report is not a matter of taste; it is decided by the loss function, as the lesson will show.")),
   dict(ask="For a Bernoulli and a Poisson sample, write the likelihood as a function of the parameter, keeping only "
            "what depends on it.",
     recall="Bernoulli: L(p) ∝ p^(Σxᵢ) (1 − p)^(n − Σxᵢ). Poisson: L(λ) ∝ λ^(Σxᵢ) e^(−nλ). In both cases the sum of "
            "the observations is all the data contribute — it is the sufficient statistic.",
     refresh=P(
      "Dropping the factors that do not involve the parameter is not laziness; it is the same step as writing the "
      "posterior with ∝. The binomial coefficient and the factorials carry no information about p or λ.",
      "Having stripped them, look at what is left. The Bernoulli likelihood is a power of p times a power of (1 − p) — "
      "which is exactly the Beta kernel. The Poisson likelihood is a power of λ times e^(−nλ) — exactly the Gamma "
      "kernel in rate form.",
      "That is the whole explanation of conjugacy. The prior and the likelihood have the same algebraic shape, so "
      "multiplying them adds the exponents, and the result is the same shape again with larger parameters.")),
   dict(ask="What is a loss function, and what are the three standard ones?",
     recall="A function L(θ, θ̂) measuring the penalty for estimating θ̂ when the truth is θ. The three standard "
            "choices are squared-error loss (θ − θ̂)², absolute-error loss |θ − θ̂|, and 0–1 loss, which charges 1 "
            "unless the estimate is exactly right.",
     refresh=P(
      "The loss function is not decoration. In the Bayesian framework the estimate is whatever minimises the expected "
      "loss computed under the posterior, so changing the loss changes the estimator even though the posterior is "
      "unchanged.",
      "The three results worth memorising: squared error gives the posterior MEAN, absolute error gives the posterior "
      "MEDIAN, and 0–1 loss gives the posterior MODE. Nothing else in this topic is as reliably examined.",
      "This is also where decision theory, which is the next topic, joins on. Risk is expected loss averaged over the "
      "data; Bayes risk averages it over the prior as well. The vocabulary is shared and the exam moves between them "
      "freely."))]))

SC.append(dict(
  kind="intuition", id="s1", title="A prior is a sample you have already seen", mins=5,
  objective="Read the conjugate update as pooling two batches of evidence, which makes every formula in the topic "
            "predictable.",
  body=P(
   "The formal statement of Bayesian estimation is about degrees of belief. The useful mental picture is more concrete: "
   "a conjugate prior is a record of data you are pretending to have already collected.",
   "Take a Beta(α, β) prior for a probability. Its kernel is θ^(α−1)(1 − θ)^(β−1), which is the likelihood of α − 1 "
   "successes and β − 1 failures. So Beta(3, 7) carries the same information as a previous sample of 2 successes and 6 "
   "failures — eight observations' worth of opinion. Beta(1, 1), the uniform prior, carries zero successes and zero "
   "failures: no opinion at all.",
   "Now the update needs no derivation. Observe x successes in n trials and you simply pool the two batches: the "
   "posterior is Beta(α + x, β + n − x). The posterior mean, (α + x)/(α + β + n), is the total successes over the "
   "total trials — including the imaginary ones.",
   "Everything else follows from that reading. The posterior mean must lie between the prior mean and the sample "
   "proportion, because a pooled average lies between the two averages being pooled. The prior's influence must fade "
   "as n grows, because α + β stays fixed while n does not. And the weight on the prior must be (α + β)/(α + β + n) — "
   "its share of the total sample. That formula is not something to memorise; it is a count.",
   "The same reading works for every conjugate pair in the syllabus. In the Gamma–Poisson case, Gamma(α, β) behaves "
   "like α events observed in β units of exposure, and the update adds Σxᵢ events and n units. In the Normal–Normal "
   "case, what gets added is precision rather than counts, but the structure is identical."),
  aside=dict(h="The sentence to carry into the exam",
    body="A conjugate prior is a pretend sample; the update pools it with the real one; the posterior mean is a "
         "weighted average with weight equal to the pretend sample's share of the total."),
  ask=dict(q="If the posterior mean is always between the prior mean and the MLE, can a Bayes estimator ever be "
             "better than the MLE at every value of the parameter?",
    nudge="Think about what happens at a parameter value far from the prior mean, and whether 'better' has been "
          "defined yet."),
  scenario=dict(
    teaser="Two statisticians, the same data, different answers — and both are right.",
    title="Where the prior comes from, and why it is not cheating",
    body=P(
      "A quality inspector tests 10 items from a new supplier and finds 7 acceptable. A frequentist reports p̂ = 0.7. "
      "A Bayesian with a Beta(2, 3) prior reports 0.6. A second Bayesian, who has worked with this supplier's industry "
      "for years and uses Beta(20, 30), reports 0.54. The data are identical.",
      "The objection writes itself: the answer depends on who is answering. The reply is that the dependence is "
      "explicit and quantified, which is the opposite of a defect. The first Bayesian has declared five observations' "
      "worth of prior opinion; the second has declared fifty. Both have published the weight their opinion carries — "
      "(α + β)/(α + β + n), which is 1/3 and 5/6 respectively — and both answers converge to the data as n grows. The "
      "frequentist has declared no opinion, which is itself the choice Beta(1, 1) makes, and one that nobody would "
      "defend as sensible if the supplier were known to be reputable.",
      "There are three defensible routes to a prior, and an exam answer should be able to name them. An informative "
      "prior encodes real previous evidence, which is what the second Bayesian is doing. A weakly informative prior "
      "deliberately carries little weight, so the data dominate but the estimate stays away from impossible values. "
      "And a non-informative or reference prior tries to let the data speak entirely — of which Jeffreys' prior, "
      "proportional to √I(θ), is the principled version, giving Beta(½, ½) for a Bernoulli probability.",
      "Note what the three Bayesians agree on. The posterior always lies between the prior mean and the MLE; the prior "
      "always washes out as n grows; and every one of them can state exactly how much their prior contributed. The "
      "disagreement is a declared parameter of the analysis, not a hidden one.",
      "For the exam, the examinable content of all this is small and specific: posterior ∝ prior × likelihood, the "
      "posterior mean as a weighted average, the weight formula, and Jeffreys' prior as √I(θ). The philosophy is "
      "context, not content."),
    close="A Bayesian answer carries its assumptions in its arithmetic, where they can be inspected and, as n grows, "
          "watched to stop mattering.")))

SC.append(dict(
  kind="explore", id="s2", title="Watch a prior meet a sample", mins=6,
  objective="See the posterior sit between the prior mean and the MLE, and the prior's weight fall as n grows.",
  viz=dict(type="beta-posterior", a=2, b=2, n=10, x=7),
  body=P(
   "Three curves: the Beta prior in teal, the rescaled binomial likelihood dotted in ochre, and the Beta posterior as "
   "the solid line. The three vertical marks are the prior mean, the MLE and the posterior mean.",
   "Start as it opens — Beta(2, 2) with 7 successes in 10. The posterior mean sits strictly between the other two "
   "marks, and the readout gives the weight on the prior as 0.286. Now raise n, keeping the proportion roughly fixed: "
   "take n to 20 with x near 14, then n to 40 with x near 28. The posterior mark slides towards the MLE and the weight "
   "falls. That is the prior washing out, and the readout quantifies it.",
   "Next, set α = β = 1. The prior is flat, and the readout reports that the posterior MODE equals the MLE exactly. "
   "This is the precise sense in which a uniform prior recovers maximum likelihood — the mode, not the mean, and the "
   "distinction matters because the posterior mean of Beta(1 + x, 1 + n − x) is (x + 1)/(n + 2), which is Laplace's "
   "rule of succession, not x/n.",
   "Finally push the prior hard: α = 20, β = 20 with n = 10. The weight on the prior goes above 0.8 and the posterior "
   "barely moves off 0.5 whatever the data do. A strong prior is not a neutral choice, and the readout makes the "
   "strength visible as a number rather than leaving it as a matter of opinion."),
  ask=dict(q="With α = β = 1 and n = 10, x = 7, the posterior mode is 0.7 but the posterior mean is 8/12 = 0.667. "
             "Which would you report, and on what grounds?",
    nudge="The grounds are not statistical taste. Ask what you are being penalised for getting wrong.")))

SC.append(dict(
  kind="theory", id="s3", title="The conjugate pairs, and the update rule for each", mins=9,
  objective="Carry the five pairs in the syllabus with their updates, and derive any one of them on demand.",
  blocks=[
   dict(t="def", h="What conjugacy means",
     body="A family of priors is conjugate to a likelihood if the posterior stays in that family for every possible "
          "sample. It is a property of the PAIR, not of the prior alone: Beta is conjugate to the binomial and not to "
          "anything else in this syllabus. Conjugacy buys two things — the posterior is available in closed form, and "
          "its parameters are a simple function of the prior's parameters and the sufficient statistic."),
   dict(t="formula", h="Beta–Binomial",
     body="Prior θ ~ Beta(α, β); data x successes in n Bernoulli trials. Posterior θ | x ~ Beta(α + x, β + n − x). "
          "Posterior mean (α + x)/(α + β + n); posterior mode (α + x − 1)/(α + β + n − 2) when both exceed 1. The "
          "sufficient statistic is x, and nothing else about the sample enters."),
   dict(t="formula", h="Gamma–Poisson",
     body="Prior λ ~ Gamma(α, β) in the rate parameterisation; data x₁,…,xₙ iid Poisson(λ). Posterior "
          "λ | x ~ Gamma(α + Σxᵢ, β + n). Posterior mean (α + Σxᵢ)/(β + n). Read α as prior events and β as prior "
          "exposure, and the update is pooling again."),
   dict(t="formula", h="Gamma–Exponential",
     body="Prior λ ~ Gamma(α, β); data x₁,…,xₙ iid Exponential(λ) with rate λ. Posterior "
          "λ | x ~ Gamma(α + n, β + Σxᵢ). Note which slot each piece lands in: here the COUNT adds to the shape and "
          "the TOTAL TIME adds to the rate, the reverse of the Poisson case. Getting these two the wrong way round is "
          "the single commonest error in the topic."),
   dict(t="formula", h="Normal–Normal, variance known",
     body="Prior μ ~ N(μ₀, τ²); data x̄ from n observations with known variance σ². Precisions add: "
          "1/σₙ² = 1/τ² + n/σ². And the posterior mean is the precision-weighted average "
          "μₙ = (μ₀/τ² + n x̄/σ²) / (1/τ² + n/σ²). Posterior μ | x ~ N(μₙ, σₙ²). The structure is the same weighted "
          "average as before, with precision in place of counts."),
   dict(t="def", h="The other two the syllabus may name",
     body="Inverse-Gamma is conjugate to the normal VARIANCE with the mean known, and Dirichlet is conjugate to the "
          "multinomial — the multi-category generalisation of Beta–Binomial, updating Dirichlet(α₁,…,α_k) to "
          "Dirichlet(α₁ + n₁,…,α_k + n_k). Both are worth recognising by name even if the algebra is not asked."),
   dict(t="step", h="How to derive any of them in two lines",
     body="Write the prior kernel and the likelihood kernel, keeping only what involves the parameter. Multiply, which "
          "adds exponents. Recognise the result. For Gamma–Poisson: λ^(α−1)e^(−βλ) × λ^(Σx)e^(−nλ) = "
          "λ^(α+Σx−1)e^(−(β+n)λ), which is the Gamma(α + Σx, β + n) kernel. There is no integration anywhere in that, "
          "which is the point of the whole device."),
   dict(t="trap", h="Which summary of the posterior to report",
     body="The posterior is the answer; a single number is a decision. Squared-error loss gives the posterior MEAN, "
          "absolute-error loss the posterior MEDIAN, and 0–1 loss the posterior MODE. For a symmetric posterior all "
          "three coincide, which is why the Normal–Normal case hides the distinction; for a skewed Beta or Gamma "
          "posterior they are three different numbers and the question has to say which loss applies.")],
  flow=dict(caption="One procedure, five pairs: what gets added to what",
    nodes=[
      dict(id="p", r=0, c=0, w=2, label="Prior kernel in θ", kind="start"),
      dict(id="l", r=0, c=2, w=2, label="Likelihood kernel in θ", kind="start"),
      dict(id="m", r=1, c=0, w=4, label="Multiply — exponents add; no integration", kind="note"),
      dict(id="bb", r=2, c=0, label="Beta(α+x, β+n−x)", kind="step"),
      dict(id="gp", r=2, c=1, label="Gamma(α+Σx, β+n)", kind="step"),
      dict(id="ge", r=2, c=2, label="Gamma(α+n, β+Σx)", kind="step"),
      dict(id="nn", r=2, c=3, label="N: precisions add", kind="step"),
      dict(id="s", r=3, c=0, w=4, label="Summarise by the loss: mean · median · mode", kind="end")],
    edges=[dict({"from":"p","to":"m"}), dict({"from":"l","to":"m"}), dict({"from":"m","to":"bb"}),
           dict({"from":"m","to":"gp"}), dict({"from":"m","to":"ge"}), dict({"from":"m","to":"nn"}),
           dict({"from":"bb","to":"s"}), dict({"from":"gp","to":"s"}), dict({"from":"ge","to":"s"}),
           dict({"from":"nn","to":"s"})])))

SC.append(dict(
  kind="worked", id="s4", title="Worked in full — a Beta prior and a binomial sample", mins=7,
  objective="Produce the posterior, its three summaries, and the weighted-average decomposition, in one pass.",
  problem="A prior for a success probability θ is Beta(2, 3). In n = 10 independent trials, x = 7 successes are "
          "observed. Find the posterior; give the Bayes estimate under squared-error loss and under 0–1 loss; and "
          "express the first as a weighted average of the prior mean and the MLE.",
  steps=[
   dict(say="Write the two kernels, dropping everything free of θ.",
     math="prior ∝ θ^(2−1)(1−θ)^(3−1) = θ(1−θ)²;   likelihood ∝ θ⁷(1−θ)³",
     why="The binomial coefficient C(10,7) does not involve θ, so it cannot affect the posterior's shape and is "
         "discarded at the start rather than carried and cancelled later."),
   dict(say="Multiply; the exponents add.",
     math="posterior ∝ θ^(1+7)(1−θ)^(2+3) = θ⁸(1−θ)⁵",
     why="This is the whole of the computation. No integral is done, because the result is about to be recognised."),
   dict(say="Recognise the kernel and read off the parameters.",
     math="θ^(A−1)(1−θ)^(B−1) with A − 1 = 8, B − 1 = 5  ⟹  posterior = Beta(9, 6)",
     why="Check against the rule: Beta(α + x, β + n − x) = Beta(2 + 7, 3 + 10 − 7) = Beta(9, 6). ✓ Deriving it and "
         "quoting the rule should always agree; if they do not, the exponents were mismatched by one."),
   dict(say="Squared-error loss wants the posterior mean.",
     math="E[θ | x] = A/(A+B) = 9/15 = 0.6",
     why="Compare the MLE of 0.7 and the prior mean of 2/5 = 0.4. The posterior mean lies strictly between them, as a "
         "pooled average must."),
   dict(say="0–1 loss wants the posterior mode.",
     math="mode = (A−1)/(A+B−2) = 8/13 = 0.6154",
     why="Both parameters exceed 1, so the mode exists and is interior. It is above the mean here because Beta(9, 6) "
         "is left-skewed — for a Beta with A > B the mode sits to the right of the mean."),
   dict(say="Decompose the mean as a weighted average.",
     math="w = (α+β)/(α+β+n) = 5/15 = 1/3;   0.6 = (1/3)(0.4) + (2/3)(0.7)",
     why="Exactly 0.6, with no rounding. The prior carried five observations' worth of opinion against ten real "
         "observations, so it gets one third of the weight — and that is a count, not a formula to memorise."),
   dict(say="State what would change with more data.",
     math="n = 100, x = 70  ⟹  Beta(72, 33), mean 0.6857, w = 5/105 = 0.0476",
     why="Same prior, same proportion, ten times the data: the posterior mean has moved from 0.600 to 0.686, closing "
         "most of the gap to 0.7. This is consistency of the Bayes estimator, visible in two lines of arithmetic.")],
  after="Four numbers worth carrying from this: posterior Beta(9, 6), mean 0.6, mode 0.6154, prior weight 1/3. And one "
        "habit: always check the derived posterior against the standard update rule, because they must agree."))

SC.append(dict(
  kind="recall", id="s5", title="Pause and recall", mins=3,
  objective="Retrieve the five updates and the three loss results before the harder material.",
  intro="Answer aloud, then look. Everything here was in the last two scenes.",
  items=[
   dict(q="Give the Beta–Binomial update and the posterior mean.",
     a="Beta(α, β) with x successes in n trials gives Beta(α + x, β + n − x), posterior mean (α + x)/(α + β + n)."),
   dict(q="Give the Gamma–Poisson and the Gamma–Exponential updates, and say how they differ.",
     a="Poisson: Gamma(α + Σxᵢ, β + n) — the total of the counts adds to the shape and the sample size to the rate. "
       "Exponential: Gamma(α + n, β + Σxᵢ) — the sample size adds to the shape and the total time to the rate. They "
       "are the reverse of each other."),
   dict(q="In the Normal–Normal case with known variance, what adds?",
     a="Precisions: 1/σₙ² = 1/τ² + n/σ², and the posterior mean is the precision-weighted average of μ₀ and x̄."),
   dict(q="Which posterior summary does each of the three standard losses give?",
     a="Squared error → posterior mean. Absolute error → posterior median. 0–1 loss → posterior mode."),
   dict(q="What weight does the posterior mean place on the prior mean in the Beta–Binomial case?",
     a="(α + β)/(α + β + n) — the prior's share of the pooled sample size."),
   dict(q="What is Jeffreys' prior, and what is it for a Bernoulli probability?",
     a="π(θ) ∝ √I(θ). For a Bernoulli, I(p) = 1/(p(1−p)), so Jeffreys' prior is ∝ p^(−½)(1−p)^(−½), the Beta(½, ½) "
       "kernel.")]))

SC.append(dict(
  kind="completion", id="s6", title="Your turn, with the scaffolding removed — four updates", mins=7,
  objective="Produce each conjugate update and summary without being shown the pattern first.",
  problem="Fill in each blank. The arithmetic is small; what is being tested is which quantity lands in which slot.",
  steps=[
   dict(say="A Beta(4, 6) prior meets 12 successes in 20 trials.",
     blank=dict(prompt="The posterior, and its mean?", answer="Beta(16, 14), mean 16/30 = 0.5333",
       accept=["Beta(16,14), 0.5333", "Beta(16, 14) mean 0.533", "Beta(16,14) and 8/15",
               "Beta(16,14), mean = 0.5333", "Beta(16,14) mean 16/30"],
       hint="Add x to the first parameter and n − x to the second."),
     why="The base case. Everything else in this topic is this step with different letters."),
   dict(say="A Gamma(3, 2) prior, rate form, meets a Poisson sample with Σxᵢ = 14 from n = 7.",
     blank=dict(prompt="The posterior?", answer="Gamma(17, 9)",
       accept=["Gamma(17,9)", "Gamma (17, 9)", "Gamma(17, 9) rate form", "gamma 17 9"],
       hint="The total of the counts goes to the shape; the sample size goes to the rate."),
     why="Poisson is the case where the SUM adds to the shape — the opposite of the exponential."),
   dict(say="A Gamma(3, 2) prior meets an exponential sample with n = 7 and Σxᵢ = 14.",
     blank=dict(prompt="The posterior?", answer="Gamma(10, 16)",
       accept=["Gamma(10,16)", "Gamma (10, 16)", "Gamma(10, 16) rate form", "gamma 10 16"],
       hint="Here the sample SIZE goes to the shape and the total time to the rate — the reverse of the Poisson case."),
     why="Same prior and same two numbers as the previous blank, and a different answer. This pair is the most "
         "productive confusion in the topic, which is why they appear back to back."),
   dict(say="A prior μ ~ N(50, 16) meets n = 4 observations with known σ² = 8 and x̄ = 56.",
     blank=dict(prompt="The posterior variance and mean?", answer="variance 16/9 = 1.778, mean 55.33",
       accept=["1.778 and 55.33", "variance 1.778, mean 55.33", "16/9 and 55.33", "var = 1.778, mean = 55.33",
               "posterior variance 1.778 posterior mean 55.33"],
       hint="Precisions add: 1/16 + 4/8. Then take the precision-weighted average of 50 and 56."),
     why="The precisions are 1/16 and 4/8 = 8/16, which add to 9/16, so the variance is 16/9 = 1.778. The mean is "
         "(1 × 50 + 8 × 56)/9 = 498/9 = 55.33. It lies close to 56 because the data carry 8 of the 9 parts of the "
         "precision."),
   dict(say="The posterior from the first blank is Beta(16, 14), which is close to symmetric but not exactly so.",
     blank=dict(prompt="Under 0–1 loss, what is the estimate?", answer="the posterior mode, 15/28 = 0.5357",
       accept=["posterior mode 0.5357", "mode = 15/28", "the mode, 0.5357", "posterior mode, 15/28",
               "mode 15/28 = 0.536"],
       hint="(A − 1)/(A + B − 2), with A = 16 and B = 14."),
     why="Mean 0.5333 against mode 0.5357: close, but not the same number. A question that specifies the loss is "
         "specifying which of these it wants.")],
  after="If the second and third blanks came out the same, go back to them: that is the error the exam is built to "
        "catch. Poisson sends the sum to the shape; the exponential sends the count to the shape."))

SC.append(dict(
  kind="theory", id="s7", title="Credible intervals, Jeffreys priors, and what can go wrong", mins=8,
  objective="Separate a credible interval from a confidence interval, and know what an improper prior is for.",
  blocks=[
   dict(t="def", h="Credible intervals",
     body="A 95% credible interval is any set C with ∫_C π(θ | x) dθ = 0.95. The equal-tailed version cuts 2.5% from "
          "each tail of the posterior; the highest posterior density, or HPD, interval is the shortest such set, and "
          "contains every θ with posterior density above some threshold. For a symmetric unimodal posterior the two "
          "coincide; for a skewed one the HPD is strictly shorter, which is why it is preferred when it can be found."),
   dict(t="trap", h="Credible against confidence — the distinction that is actually examined",
     body="A credible interval is a probability statement about θ given the data: P(θ ∈ C | x) = 0.95. A confidence "
          "interval is a probability statement about the PROCEDURE over repeated samples: 95% of such intervals would "
          "contain the fixed θ. The Bayesian statement is the one people wrongly make about confidence intervals, and "
          "the exam tests exactly that slip. They are numerically close in large samples with a weak prior, and they "
          "mean different things in every sample."),
   dict(t="formula", h="Jeffreys' prior",
     body="π(θ) ∝ √I(θ), where I(θ) is the Fisher information. Its merit is invariance: the same rule applied after "
          "reparameterising gives the prior you would get by transforming the original, which no flat prior does. For "
          "a Bernoulli probability, I(p) = 1/(p(1−p)), so Jeffreys' prior is ∝ p^(−½)(1−p)^(−½), the Beta(½, ½) "
          "kernel — which puts MORE mass near 0 and 1 than the uniform prior, not less."),
   dict(t="def", h="Improper priors",
     body="A prior that does not integrate to a finite value — π(μ) ∝ 1 on the whole real line, or π(σ) ∝ 1/σ on the "
          "positive half-line, which is Jeffreys' prior for a scale parameter. These are not probability "
          "distributions, and they are used anyway, because the posterior they produce is often perfectly proper. The "
          "obligation they create is to CHECK that properness; an improper prior with too little data can give an "
          "improper posterior, and then there is no answer at all."),
   dict(t="step", h="Why a flat prior is not neutral",
     body="A uniform prior on θ is not uniform on θ² or on log θ, so 'no information' expressed as flatness depends on "
          "the parameterisation chosen — which is information. This is the whole motivation for Jeffreys' rule. "
          "A second point: a uniform prior on a probability is Beta(1, 1), which behaves like one success and one "
          "failure already observed, so even the flat prior is a pretend sample of size two. Laplace's rule of "
          "succession, (x + 1)/(n + 2), is exactly that prior's posterior mean."),
   dict(t="formula", h="Predictive distributions",
     body="The prior predictive m(x) = ∫ f(x | θ) π(θ) dθ is the denominator of Bayes' theorem, and is used to compare "
          "models. The posterior predictive, ∫ f(x_new | θ) π(θ | x) dθ, is what a Bayesian uses to forecast a new "
          "observation — it averages the sampling distribution over the posterior rather than plugging in a point "
          "estimate, and is therefore wider than the plug-in version. For Beta–Binomial the prior predictive is the "
          "beta-binomial distribution, which is the name worth recognising."),
   dict(t="trap", h="Three things that look like results and are not",
     body="First, the posterior mean is not always between the prior mean and the MLE for non-conjugate problems; the "
          "weighted-average reading is a property of these particular families. Second, a Bayes estimator is generally "
          "BIASED in the frequentist sense, and that is not a criticism of it — it is optimising a different "
          "criterion. Third, 'the Bayes estimator' is not well defined until the loss is stated, so a question asking "
          "for it without naming a loss is asking for the posterior mean by convention.")]))

SC.append(dict(
  kind="explore", id="s8", title="A flat prior, a sharp prior, and what each costs", mins=6,
  objective="See that no prior is neutral, and watch the posterior mode and mean separate on a skewed posterior.",
  viz=dict(type="beta-posterior", a=1, b=1, n=10, x=9),
  body=P(
   "It opens on the uniform prior, Beta(1, 1), with 9 successes in 10. The readout confirms that the posterior mode is "
   "exactly 0.9, the MLE — a flat prior recovers maximum likelihood at the mode. But the posterior MEAN is 10/12 = "
   "0.8333, which is Laplace's rule of succession. Two defensible answers from one posterior, separated only by the "
   "loss function.",
   "Now set α = β = 0.5, which is Jeffreys' prior for this problem. Notice something counter-intuitive: the prior puts "
   "more mass at the ends than the uniform did, so with 9 of 10 successes the posterior mean moves UP, to about 0.864, "
   "rather than being dragged towards 0.5. A non-informative prior is not the same thing as a prior that pulls towards "
   "the middle, and the readout is the quickest way to see it.",
   "Next, test the extreme. Set x = 10, n = 10 — ten successes out of ten. The MLE is 1.0, which asserts that failure "
   "is impossible on the strength of ten trials. With Beta(1, 1) the posterior mean is 11/12 = 0.917, and with "
   "Jeffreys it is about 0.955. Neither is 1. Keeping the estimate off the boundary with no real prior information is "
   "the practical argument for a weakly informative prior, and here it is a one-line calculation.",
   "Finally make the prior dominate: α = 15, β = 15 with n = 10. The weight on the prior exceeds 0.75 and the posterior "
   "sits near 0.57 however strong the data. Compare that with the same prior at n = 200: the weight falls below 0.14. "
   "The prior has not changed; only its share of the pooled evidence has."),
  ask=dict(q="With 10 successes in 10 trials, the MLE is 1.0 and every Bayes estimate is strictly below it. Is the "
             "MLE wrong here, or is the criticism of it something other than wrongness?",
    nudge="Ask what the MLE is optimising, and whether 'the value that makes the data most likely' was ever meant to "
          "be a statement about the next trial.")))

SC.append(dict(
  kind="guided", id="s9", title="Now without the steps — a normal mean with a normal prior", mins=8,
  objective="Run the precision-weighted update and produce a credible interval unaided.",
  problem="A measurement process has known variance σ² = 36. Prior belief about its mean is μ ~ N(100, 25). A sample "
          "of n = 9 gives x̄ = 112. Find the posterior distribution of μ, give the Bayes estimate under squared-error "
          "loss, and construct a 95% equal-tailed credible interval.",
  hints=["Work in precisions, not variances: the reciprocals are what add.",
         "The posterior mean is the precision-weighted average of the prior mean and the sample mean — check it lies "
         "between 100 and 112.",
         "For the interval, the posterior is normal, so the equal-tailed and HPD intervals coincide and 1.96 posterior "
         "standard deviations each way is correct."],
  solution=[
   dict(say="Write the two precisions.",
     math="prior precision = 1/τ² = 1/25 = 0.04;   data precision = n/σ² = 9/36 = 0.25"),
   dict(say="Add them for the posterior precision, then invert for the variance.",
     math="1/σₙ² = 0.04 + 0.25 = 0.29  ⟹  σₙ² = 1/0.29 = 3.4483,  σₙ = 1.8570"),
   dict(say="Take the precision-weighted average for the posterior mean.",
     math="μₙ = (100 × 0.04 + 112 × 0.25)/0.29 = (4 + 28)/0.29 = 32/0.29 = 110.3448"),
   dict(say="Check it by reading off the weight on the prior.",
     math="w = 0.04/0.29 = 0.1379;   0.1379 × 100 + 0.8621 × 112 = 110.3448 ✓"),
   dict(say="State the posterior and the point estimate.",
     math="μ | x ~ N(110.3448, 3.4483);   squared-error Bayes estimate = 110.3448"),
   dict(say="Build the interval from the posterior standard deviation.",
     math="110.3448 ± 1.96 × 1.8570 = 110.3448 ± 3.6397  ⟹  (106.705, 113.984)"),
   dict(say="Note what the interval means, because this is where marks are lost.",
     math="P(106.705 < μ < 113.984 | x) = 0.95 — a statement about μ, not about the procedure")],
  answer="μ | x ~ N(110.345, 3.448), so σₙ = 1.857. The squared-error Bayes estimate is 110.345, and the 95% credible "
         "interval is (106.705, 113.984). Because the posterior is normal and symmetric, the mean, median and mode "
         "coincide, so all three standard losses give the same point estimate here.",
  check="Two checks. The posterior mean must lie between 100 and 112, and 110.345 does. And the posterior variance "
        "must be SMALLER than both 25 and σ²/n = 4, because adding information cannot increase uncertainty — 3.448 is "
        "below both. If your variance came out above 4, you averaged variances instead of adding precisions.",
  scenario=dict(
    teaser="The same interval, computed two ways, meaning two different things.",
    title="Why the frequentist interval here is (108.08, 115.92) and the Bayesian one is narrower",
    body=P(
      "Take the same numbers and do the frequentist calculation. With σ² = 36 known and n = 9, the standard error is "
      "6/3 = 2, and the 95% confidence interval for μ is 112 ± 1.96 × 2 = (108.08, 115.92). The Bayesian credible "
      "interval was (106.705, 113.984). The two differ in centre and in width, and both are correct.",
      "The centre differs because the prior pulled the estimate down from 112 towards 100, by an amount the weight "
      "0.1379 made explicit. The width differs because the prior contributed information: posterior variance 3.448 is "
      "below σ²/n = 4, so the credible interval is shorter — width 7.279 against 7.840. Information from any source "
      "narrows an interval, and a prior is a source.",
      "Now the part that is actually examined. The confidence statement is about the procedure: if this experiment "
      "were repeated indefinitely with μ fixed, 95% of the intervals so constructed would contain it. Nothing is being "
      "asserted about this particular interval, which either contains μ or does not. The credible statement is about "
      "μ: given the prior and these data, there is a 0.95 posterior probability that μ lies in the stated range. Only "
      "the second statement is a probability about the parameter, and it is available only because a prior was "
      "supplied.",
      "The exam exploits the fact that most people state the Bayesian interpretation while computing the frequentist "
      "interval. If a question gives you a confidence interval and four readings of it, the one that says 'there is a "
      "95% probability that μ lies in this interval' is wrong — and the one that says it about a credible interval is "
      "right.",
      "A last observation worth carrying: as n grows with the prior fixed, the weight on the prior goes to zero, the "
      "posterior variance approaches σ²/n, and the two intervals converge. The disagreement is a small-sample "
      "phenomenon, which is exactly when a prior is worth having and exactly when it is worth declaring."),
    close="Same data, two intervals: one is a statement about the parameter, the other about the method, and only the "
          "prior makes the first available.")))

SC.append(dict(
  kind="trapcheck", id="s10", title="Six statements — verdict on each before you look", mins=6,
  objective="Meet the specific errors this topic generates.",
  intro="Each is either a standard result or a plausible-looking corruption of one.",
  items=[
   dict(claim="With a Beta(α, β) prior and x successes in n trials, the posterior is Beta(α + x, β + n − x).",
     tf=True,
     why="The exponents add: θ^(α−1)(1−θ)^(β−1) × θ^x(1−θ)^(n−x). Note the second parameter takes n − x, the failures, "
         "not n."),
   dict(claim="For a Gamma(α, β) prior and an exponential sample, the posterior is Gamma(α + Σxᵢ, β + n).",
     tf=False,
     why="That is the POISSON update. For the exponential it is Gamma(α + n, β + Σxᵢ): the sample size adds to the "
         "shape and the total time to the rate. The two are reversed, and this is the most productive trap in the "
         "topic."),
   dict(claim="A uniform prior on a probability makes the Bayes estimator identical to the MLE.",
     tf=False,
     why="It makes the posterior MODE identical to the MLE. The posterior mean, which is the estimator under "
         "squared-error loss, is (x + 1)/(n + 2) — Laplace's rule of succession. The claim is true only if 0–1 loss "
         "is specified."),
   dict(claim="Under absolute-error loss the Bayes estimator is the posterior median.",
     tf=True,
     why="Squared error gives the mean, absolute error the median, 0–1 loss the mode. For a symmetric posterior all "
         "three agree, which is why the normal case does not reveal the distinction."),
   dict(claim="Jeffreys' prior for a Bernoulli probability is the uniform prior on (0, 1).",
     tf=False,
     why="Jeffreys' prior is ∝ √I(θ), and I(p) = 1/(p(1−p)), giving ∝ p^(−½)(1−p)^(−½) — the Beta(½, ½) kernel, which "
         "puts more mass near 0 and 1 than the uniform does. The uniform is Beta(1, 1), a different prior."),
   dict(claim="A 95% credible interval and a 95% confidence interval both say there is a 0.95 probability that the "
              "parameter lies in the computed interval.",
     tf=False,
     why="Only the credible interval says that. The confidence statement is about the procedure under repeated "
         "sampling — 95% of such intervals would cover the fixed parameter. Making the Bayesian statement about a "
         "confidence interval is the single commonest error in inference, and it is examined directly.")]))

SC.append(dict(
  kind="guided", id="s11", title="Transfer — a skewed posterior and a loss that is not squared error", mins=7,
  objective="Handle a case where the three posterior summaries differ, and justify the one you report.",
  problem="Counts of defects per batch are modelled as Poisson(λ). A Gamma(3, 2) prior, rate form, is used. A sample "
          "of n = 7 batches gives Σxᵢ = 14. Find the posterior, then give the Bayes estimate under squared-error loss, "
          "under 0–1 loss, and under absolute-error loss. Which differs most from the MLE, and why are they not all "
          "equal?",
  hints=["The posterior is a Gamma, and the Poisson update sends the sum of the counts to the shape.",
         "Mean and mode of a Gamma(A, B) in rate form are A/B and (A − 1)/B. The median has no closed form, but a "
         "standard approximation is (A − 1/3)/B.",
         "A Gamma is right-skewed, so order the three summaries before computing them and use that as your check."],
  solution=[
   dict(say="Apply the Poisson update.",
     math="posterior = Gamma(α + Σxᵢ, β + n) = Gamma(3 + 14, 2 + 7) = Gamma(17, 9)"),
   dict(say="Squared-error loss — the posterior mean.",
     math="A/B = 17/9 = 1.8889"),
   dict(say="0–1 loss — the posterior mode.",
     math="(A − 1)/B = 16/9 = 1.7778"),
   dict(say="Absolute-error loss — the posterior median, by the standard approximation.",
     math="(A − 1/3)/B = (17 − 0.3333)/9 = 1.8519   [exact value 1.8520]"),
   dict(say="Order them and check against the skew.",
     math="mode 1.7778 < median 1.8519 < mean 1.8889 — the right-skewed ordering ✓"),
   dict(say="Compare with the MLE and decompose the mean.",
     math="MLE = Σx/n = 14/7 = 2.0;  w = β/(β+n) = 2/9 = 0.2222;  0.2222(1.5) + 0.7778(2.0) = 1.8889 ✓"),
   dict(say="Answer the 'why' part.",
     math="mean − mode = 1/9 = 0.1111, the skew of Gamma(17,9) expressed in the summaries")],
  answer="Posterior Gamma(17, 9). Squared-error estimate 1.889, 0–1 estimate 1.778, absolute-error estimate 1.852. "
         "The mode differs most from the MLE of 2.0. They are not equal because the Gamma posterior is right-skewed, "
         "while mean, median and mode are sure to coincide when the posterior is symmetric with one peak — so the loss function genuinely changes "
         "the answer here, unlike in the normal case.",
  check="Three checks that catch most errors. All three summaries must lie between the prior mean 1.5 and the MLE 2.0. "
        "They must come in the order mode < median < mean for a right-skewed posterior. And the weighted-average "
        "decomposition must reproduce the mean exactly — if it does not, the shape and rate were swapped in the "
        "update."))

SC.append(dict(
  kind="summary", id="s12", title="What you should now be able to do unaided", mins=4,
  objective="Compress the topic to the updates, the loss results and the one distinction that is always examined.",
  body=P(
   "The mechanism. Posterior ∝ likelihood × prior; the denominator normalises and is dropped. Write both kernels in "
   "the parameter, multiply so the exponents add, and recognise the result. No integration is needed in any conjugate "
   "case, which is what conjugacy is for.",
   "The five updates. Beta(α, β) with x of n → Beta(α + x, β + n − x). Gamma(α, β) with a Poisson sample → "
   "Gamma(α + Σxᵢ, β + n). Gamma(α, β) with an exponential sample → Gamma(α + n, β + Σxᵢ) — the reverse, and the "
   "commonest error in the topic. Normal prior with known variance → precisions add, 1/σₙ² = 1/τ² + n/σ², and the mean "
   "is the precision-weighted average. Dirichlet with a multinomial sample → add the category counts.",
   "The weighted average. In each case the posterior mean is w × (prior mean) + (1 − w) × (MLE), with w the prior's "
   "share of the pooled evidence: (α + β)/(α + β + n) for Beta–Binomial, β/(β + n) for Gamma–Poisson, and the "
   "precision share for Normal–Normal. The posterior mean therefore lies between the prior mean and the MLE, and the "
   "prior washes out as n grows.",
   "The loss results. Squared error → posterior mean. Absolute error → posterior median. 0–1 loss → posterior mode. "
   "For a symmetric posterior all three coincide; for a skewed Beta or Gamma they are three different numbers and the "
   "ordering follows the skew. Asked for 'the Bayes estimator' with no loss named, give the posterior mean.",
   "Priors. Jeffreys' prior is ∝ √I(θ), which is invariant to reparameterisation; for a Bernoulli it is Beta(½, ½), "
   "not the uniform. A uniform prior on a probability is Beta(1, 1) and behaves like one success and one failure, so "
   "its posterior mean is Laplace's (x + 1)/(n + 2). Improper priors do not integrate but may still give proper "
   "posteriors, which must be checked.",
   "The distinction. A credible interval is a probability statement about the parameter given the data; a confidence "
   "interval is a statement about the procedure over repeated samples. They converge in large samples and mean "
   "different things in every sample, and the exam tests this directly.",
   "The habit. Derive the posterior from the kernels, then check it against the standard update rule. The two must "
   "agree, and when they do not, the exponents are out by one or the shape and rate have been swapped.")))

SC.append(dict(kind="quiz", id="s13", title="Mastery test", mins=12,
  objective="Ten unseen questions, drawn 3 easy / 5 moderate / 2 hard.", setId="inference_t7_mastery"))

LES = dict(
  id="inferencet7", moduleId="inference", topicId="inference-t7",
  title="Bayesian Estimation and Conjugate Priors",
  breadcrumb="Statistical Inference → Estimation → Bayesian estimation and conjugate priors",
  engine="B", engineName="Estimation and inference — prior and likelihood pooled, and the loss that picks a number",
  estMin=sum(s["mins"] for s in SC), version="1.0", status="approved",
  provenance="Authored for this platform in October 2026. Every numerical result was computed rather than recalled, "
             "and checked independently: the Beta(2,3) + 7/10 example (posterior Beta(9,6), mean 0.6, mode 8/13, "
             "prior weight 1/3, weighted decomposition exact); the Normal–Normal case (prior N(100,25), σ²=36, n=9, "
             "x̄=112, giving posterior precision 0.29, variance 3.448276, sd 1.856953, mean 110.344828 and a 95% "
             "credible interval of (106.705, 113.984)); and the Gamma–Poisson transfer case (Gamma(3,2) with Σx=14, "
             "n=7, giving Gamma(17,9), mean 1.888889, mode 1.777778, and an exact median of 1.851984 by bisection on "
             "the regularised incomplete gamma, against the approximation (A−1/3)/B = 1.851852). The Gamma family is "
             "used in the RATE parameterisation throughout, and the lesson says so, because Indian textbooks use both.",
  objectives=[
    "Write a posterior as proportional to prior times likelihood and recognise the resulting kernel.",
    "State and apply the Beta–Binomial, Gamma–Poisson, Gamma–Exponential and Normal–Normal conjugate updates.",
    "Express a posterior mean as a weighted average of the prior mean and the MLE, and give the weight.",
    "Give the Bayes estimator under squared-error, absolute-error and 0–1 loss, and say when they differ.",
    "Construct a credible interval and distinguish its interpretation from that of a confidence interval.",
    "State Jeffreys' prior, compute it for a Bernoulli probability, and say what an improper prior requires."],
  prereq=[
    dict(id="p1", name="Bayes' theorem for a parameter",
         why="The whole topic is one application of it, with the normalising constant dropped."),
    dict(id="p2", name="The Beta and Gamma densities, with means and modes",
         why="These are the kernels that have to be recognised on sight, and the mode exists only under conditions."),
    dict(id="p3", name="Likelihoods for the Bernoulli and the Poisson",
         why="Conjugacy is visible only once the likelihood is stripped to what involves the parameter."),
    dict(id="p4", name="Loss functions and expected loss",
         why="The posterior is the answer; a single number requires a loss, and the three standard losses give three "
             "different summaries.")],
  mastery={"minQ":10, "pass":80, "draw":10, "fmtMin":{"numeric":70,"multi":70},
    "diffMix":{"easy":3,"moderate":5,"hard":2}, "noHints":True, "retestDays":7,
    "note":"Platform settings, not an NTA rule. Ten drawn from a pool of twenty at 3 easy / 5 moderate / 2 hard; a "
           "retake draws again, holding the mix and pulling back items previously got wrong."},
  refs=[
      {
          "title": "Bayes estimation",
          "where": "Bayes risk, Bayes estimators, loss functions and conjugate priors",
          "site": "Berkeley STAT 210A course reader",
          "url": "https://stat210a.berkeley.edu/fall-2024/reader/bayes-estimation.html",
          "type": "Graduate course reader",
          "free": True,
          "checked": "2026-10-14",
          "why": "Derives the posterior mean as the squared-error Bayes estimator and works the beta-binomial and normal-normal cases in the same order this lesson does, with the exponential-family account of why conjugacy happens."
      },
      {
          "title": "Mathematical Statistics 18.655 — lecture notes",
          "where": "Session 3 Bayesian Models; Session 11 Bayes Procedures",
          "site": "MIT OpenCourseWare",
          "url": "https://ocw.mit.edu/courses/18-655-mathematical-statistics-spring-2016/pages/lecture-notes/",
          "type": "Graduate lecture notes (PDF)",
          "free": True,
          "checked": "2026-10-14",
          "why": "Session 11 is the one to read for how a Bayes procedure relates to admissibility and minimaxity, which is the bridge from this topic into 4.8."
      },
      {
          "title": "Statistical Inference",
          "where": "Estimation, including Bayesian estimation",
          "site": "NPTEL / SWAYAM — IIT Delhi, Prof. Niladri Chatterjee",
          "url": "https://archive.nptel.ac.in/noc/courses/noc21/SEM1/noc21-ma23",
          "type": "Free video course with assignments",
          "free": True,
          "checked": "2026-10-14",
          "why": "Indian and free, at this syllabus's level and notation."
      },
      {
          "title": "Statistical Inference, 2nd edition",
          "where": "Section 7.2.3 Bayes estimators; Section 7.3.4 loss function optimality",
          "site": "Casella and Berger",
          "url": "",
          "type": "Textbook",
          "free": False,
          "checked": "2026-10-14",
          "why": "Section 7.2.3 gives the conjugate updates in the form this lesson states them; 7.3.4 is where the three losses are matched to mean, median and mode.",
          "isbn": "978-0534243128"
      },
      {
          "title": "Theory of Point Estimation, 2nd edition",
          "where": "Chapter 4, Average risk optimality",
          "site": "Lehmann and Casella",
          "url": "",
          "type": "Textbook",
          "free": False,
          "checked": "2026-10-14",
          "why": "The definitive treatment of Bayes estimators, including the conditions under which the posterior mean is admissible. Harder than NET requires; the right place to settle a doubt the lesson leaves open.",
          "isbn": "978-0387985022"
      }
  ],
  revision=dict(
    sheet=[
      "Posterior ∝ likelihood × prior; the marginal m(x) only normalises and is dropped.",
      "Beta(α,β) + x of n  →  Beta(α+x, β+n−x); mean (α+x)/(α+β+n); mode (α+x−1)/(α+β+n−2).",
      "Gamma(α,β) + Poisson (Σx, n)  →  Gamma(α+Σx, β+n); mean (α+Σx)/(β+n).",
      "Gamma(α,β) + Exponential (n, Σx)  →  Gamma(α+n, β+Σx). THE REVERSE OF POISSON.",
      "Normal prior N(μ₀,τ²), known σ²: 1/σₙ² = 1/τ² + n/σ²; μₙ = (μ₀/τ² + nx̄/σ²)/(1/τ² + n/σ²).",
      "Dirichlet(α₁..α_k) + multinomial  →  Dirichlet(α₁+n₁, …, α_k+n_k).",
      "Inverse-Gamma is conjugate to the normal variance with the mean known.",
      "Posterior mean = w(prior mean) + (1−w)(MLE); w = (α+β)/(α+β+n), or β/(β+n), or the precision share.",
      "Squared-error loss → posterior MEAN. Absolute-error → posterior MEDIAN. 0–1 loss → posterior MODE.",
      "Symmetric posterior: mean = median = mode. Right-skewed Gamma: mode < median < mean.",
      "Gamma(A,B) rate form: mean A/B, mode (A−1)/B, median ≈ (A−1/3)/B.",
      "Uniform prior on a probability = Beta(1,1); posterior mean (x+1)/(n+2), Laplace's rule of succession.",
      "A flat prior makes the posterior MODE equal the MLE, not the posterior mean.",
      "Jeffreys' prior ∝ √I(θ); for Bernoulli, Beta(½,½) — more mass at the ends than uniform.",
      "Improper prior: does not integrate (π(μ)∝1, π(σ)∝1/σ). The posterior may still be proper — check it.",
      "Credible interval: P(θ ∈ C | x) = 0.95, a statement about θ. HPD is the shortest such set.",
      "Confidence interval: a statement about the procedure under repeated sampling, not about θ.",
      "A Bayes estimator is generally biased in the frequentist sense; it optimises a different criterion.",
      "Posterior predictive averages the sampling distribution over the posterior, so it is wider than plug-in."],
    cards=[
      ["Beta(α,β) prior, x successes in n", "Beta(α + x, β + n − x)"],
      ["Gamma prior with a Poisson sample", "Gamma(α + Σxᵢ, β + n) — the sum goes to the shape"],
      ["Gamma prior with an exponential sample", "Gamma(α + n, β + Σxᵢ) — the count goes to the shape"],
      ["Normal prior, known variance", "Precisions add: 1/σₙ² = 1/τ² + n/σ²"],
      ["Weight on the prior mean, Beta–Binomial", "(α + β)/(α + β + n)"],
      ["Squared-error loss gives", "The posterior mean"],
      ["Absolute-error loss gives", "The posterior median"],
      ["0–1 loss gives", "The posterior mode"],
      ["Jeffreys' prior", "π(θ) ∝ √I(θ); Beta(½, ½) for a Bernoulli p"],
      ["Uniform prior posterior mean for a probability", "(x + 1)/(n + 2) — Laplace's rule of succession"],
      ["Credible versus confidence", "Probability about θ versus probability about the procedure"],
      ["Gamma(A,B) rate form: mean, mode, median", "A/B, (A−1)/B, ≈ (A−1/3)/B"]],
    tricks=[
      dict(hook="A conjugate prior is a pretend sample",
           why="Beta(α,β) is α−1 successes and β−1 failures already seen. Every update is then pooling, and every "
               "weight is a share of a total sample size."),
      dict(hook="Poisson sends the sum; the exponential sends the count",
           why="Gamma(α+Σx, β+n) for Poisson; Gamma(α+n, β+Σx) for the exponential. The two are mirror images and the "
               "exam puts them side by side."),
      dict(hook="Precisions add, variances do not",
           why="In the Normal–Normal case the reciprocals add. If your posterior variance came out larger than either "
               "input, you averaged variances."),
      dict(hook="Squared, absolute, zero-one: mean, median, mode",
           why="Three losses, three summaries, in that order. It is the most reliably examined fact in the topic."),
      dict(hook="Flat gives the mode, not the mean",
           why="A uniform prior makes the posterior mode equal the MLE. Its posterior mean is (x+1)/(n+2)."),
      dict(hook="Credible is about θ; confidence is about the method",
           why="Only the Bayesian interval licenses a probability statement about the parameter.")],
    shortcuts=[
      "Check any posterior mean against the prior mean and the MLE: it must lie between them.",
      "Check any posterior variance in the normal case: it must be below both τ² and σ²/n.",
      "For a right-skewed Gamma or Beta posterior, order the summaries mode < median < mean before computing them.",
      "Asked for 'the Bayes estimator' with no loss stated, give the posterior mean.",
      "Any option claiming a flat prior makes the posterior MEAN equal the MLE is wrong.",
      "Any option offering a 0.95 probability statement about θ for a CONFIDENCE interval is wrong."],
    remember=[
      "Derive the posterior from the kernels, then check it against the standard update rule — they must agree.",
      "State the parameterisation when you use a Gamma, because the mean is α/β in rate form and αβ in scale form."],
    traps=[
      "Swapping the Poisson and exponential updates — the single most productive error in the topic.",
      "Putting n rather than n − x into the second Beta parameter.",
      "Saying a uniform prior makes the Bayes estimator the MLE, without specifying 0–1 loss.",
      "Averaging variances instead of adding precisions in the Normal–Normal case.",
      "Taking Jeffreys' prior for a probability to be the uniform prior.",
      "Reporting a posterior mean when the question states absolute-error or 0–1 loss.",
      "Giving a credible interpretation to a confidence interval, or the reverse.",
      "Treating the bias of a Bayes estimator as evidence that it is wrong.",
      "Assuming mean, median and mode coincide on a skewed posterior because they did in the normal case."]),
  traps=[
    "Gamma–Poisson adds Σx to the shape; Gamma–Exponential adds n to the shape. They are reversed.",
    "A uniform prior equates the posterior MODE with the MLE, not the posterior mean.",
    "Jeffreys' prior for a Bernoulli probability is Beta(½, ½), not the uniform prior.",
    "Precisions add in the Normal–Normal update; variances do not.",
    "The second Beta parameter takes the failures, n − x, not n.",
    "A credible interval is a probability statement about θ; a confidence interval is not.",
    "Mean, median and mode of a posterior differ unless it is symmetric, and the loss decides which to report.",
    "'The Bayes estimator' is undefined until a loss function is named."],
  scenes=SC)

json.dump(LES, io.open("seed/lesson_t7.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
k = {}
for s in SC: k[s["kind"]] = k.get(s["kind"], 0) + 1
print("lesson 4.7 written: %d scenes %s" % (len(SC), k))
print("  flow %d · scenarios %d · viz %d · est %d min" %
      (len([s for s in SC if s.get("flow")]), len([s for s in SC if s.get("scenario")]),
       len([s for s in SC if s.get("viz")]), LES["estMin"]))
