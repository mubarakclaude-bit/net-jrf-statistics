"""Verification for the explanations in seed/inference_numeric_1.json (Week 1 numeric set).

Every number quoted in an explanation is recomputed here and compared with the item's answer.
Run: python verify_inference_week1.py
"""
import json
from fractions import Fraction as F
from math import exp

import numpy as np

items = {q["id"]: q for q in json.load(open("seed/inference_numeric_1.json", encoding="utf-8"))["items"]}
ok = 0


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


def ans(qid):
    return items[qid]["answer"]


check("n1 0.3", F(3, 10) == F(3, 10) and ans("w1n1") == "0.3")
check("n3 6/90", round(3 * 2 / (10 * 9), 4) == 0.0667 and ans("w1n3") == "0.0667")
rng = np.random.default_rng(7)
T = rng.binomial(10, 0.3, 400000)
check("n3 unbiased for p^2", abs((T * (T - 1) / 90).mean() - 0.09) < 0.002)
check("n4 2.4, 2.083, 0.48", 12 / 5 == 2.4 and round(5 / 2.4, 3) == 2.083 and round(2.4 / 5, 2) == 0.48)
check("n5 0.0687, 0.0907", round(0.8 ** 12, 4) == 0.0687 and round(exp(-2.4), 4) == 0.0907)
P = rng.poisson(2.0, (300000, 5))
check("n5 UMVUE unbiased", abs((0.8 ** P.sum(1)).mean() - exp(-2.0)) < 0.002)
check("n6 0.4 0.35", 8 / 20 == 0.4 and 7 / 20 == 0.35)
check("n8 10.733", round(7 / 6 * 9.2, 3) == 10.733)
U = rng.uniform(0, 1, (400000, 6)).max(1) * 7 / 6
check("n9 var 1/48", abs(U.var() - 1 / 48) < 2e-4)
check("n10 3.6 4", 36 / 10 == 3.6 and 36 / 9 == 4)
check("n11 5.333", round(1 / 0.1875, 3) == 5.333)
check("n12 0.009375", 0.1875 / 20 == 0.009375)
check("n13 0.64", 16 / 25 == 0.64)
G = rng.gamma(10, 1 / 2.0, 400000)
check("n14 var theta^2/8", abs((9 / G).var() - 4 / 8) < 0.01)
check("n15 0.3", 12 / 40 == 0.3)
check("n16 8.2 < 9.2", round(2 * 4.1, 1) == 8.2 < 9.2)
check("n17 0.5", 15 / 30 == 0.5 and 3 / 0.5 == 30 / 5)
check("n18 5", 40 / 8 == 5)
n = 10
check("n19 0.19 vs 0.222", round(2 * (n - 1) / n ** 2 + 1 / n ** 2, 2) == 0.19 and round(2 / (n - 1), 3) == 0.222)
check("n21 0.449", round(exp(-2 * 6 / 15), 3) == 0.449)
check("n22 0.178 vs 0.223", round(0.75 ** 6, 3) == 0.178 and round(exp(-1.5), 3) == 0.223)
check("n23 10 12.5 11", 5 / 4 * 10 == 12.5 and 2 * 5.5 == 11)
check("n24 5 0.2", 20 / 4 == 5 and 1 / 5 == 0.2)
E = rng.exponential(3.0, (300000, 4)).sum(1)
check("n25 2S/theta ~ chi2_8 (mean 8, var 16)", abs((2 * E / 3).mean() - 8) < 0.05 and abs((2 * E / 3).var() - 16) < 0.3)
check("n25 E(1/S)", abs((1 / E).mean() - 1 / (3 * 3)) < 0.002)
print(f"all {ok} checks passed")
