#!/usr/bin/env python3
"""Numbers for the lognormal and Pareto Type I scenes in seed/lesson_pr6.json."""
import json
import math


def phi_cdf(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def simpson(f, a, b, n=20000):
    h = (b - a) / n
    total = f(a) + f(b)
    for i in range(1, n):
        total += (4 if i % 2 else 2) * f(a + i * h)
    return total * h / 3


# Lognormal: ln X ~ N(1, 4). P(X <= e^3) = P(Z <= 1).
mu, sigma = 1.0, 2.0
z = (math.log(math.exp(3)) - mu) / sigma
assert abs(z - 1) < 1e-12
assert round(phi_cdf(z), 4) == 0.8413
assert abs(math.exp(mu) - 2.7183) < 5e-5  # median e^mu

# The stated density integrates to the same probability (substitute x = e^y).
def lognormal_pdf(x):
    return math.exp(-(math.log(x) - mu) ** 2 / (2 * sigma ** 2)) / (x * sigma * math.sqrt(2 * math.pi))

area = simpson(lambda y: lognormal_pdf(math.exp(y)) * math.exp(y), mu - 12 * sigma, 3.0)
assert abs(area - phi_cdf(1)) < 1e-9

# Pareto Type I: minimum 2, shape 3.
xm, alpha = 2.0, 3.0

def survival(x):
    return 1.0 if x < xm else (xm / x) ** alpha

def pareto_pdf(x):
    return alpha * xm ** alpha / x ** (alpha + 1)

assert abs(survival(4) - 0.125) < 1e-12
assert abs(survival(8) / survival(4) - 0.125) < 1e-12  # P(X>8 | X>4)
# Integral of the density over (4, infinity), with x = 4/u.
tail = simpson(lambda u: 0.0 if u == 0 else pareto_pdf(4 / u) * 4 / u ** 2, 0.0, 1.0)
assert abs(tail - 0.125) < 1e-9
assert abs(survival(12) / survival(8) - 8 / 27) < 1e-12
median = xm * 2 ** (1 / alpha)
assert abs(survival(median) - 0.5) < 1e-12
assert round(median, 4) == 2.5198

with open("seed/lesson_pr6.json", encoding="utf-8") as handle:
    lesson = json.load(handle)
scenes = {s["id"]: s for s in lesson["scenes"]}
text = json.dumps([scenes["s13"], scenes["s14"]], ensure_ascii=False)
for token in ("0.8413", "0.125", "2.5198", "8/27", "(xₘ/x)^α"):
    assert token in text, token
assert tuple(map(int, lesson["version"].split("."))) >= (1, 1)   # later edits raise it
print("Lognormal and Pareto Type I additions: PASS")
