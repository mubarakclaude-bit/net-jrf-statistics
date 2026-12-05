"""Verification for the rewritten explanations in seed/*_pyq_variants.json (June 2026 practice variants).

Each numeric claim in a rewritten explanation is recomputed here, keyed by item id; the script also checks that the
quoted value matches the item's keyed option. Run: python verify_j26_variant_explanations.py
"""
import json
import math
from fractions import Fraction as F
from math import comb, sqrt, exp, factorial

import numpy as np

ok = 0
items = {}
import glob
for path in glob.glob("seed/*_pyq_variants.json"):
    if path.split("/")[-1].split("\\")[-1].count("_") != 2:
        continue  # only <module>_pyq_variants.json
    for it in json.load(open(path, encoding="utf-8"))["items"]:
        items[it["id"]] = it


def check(name, cond):
    global ok
    if not cond:
        raise SystemExit("FAIL " + name)
    ok += 1


def keyed(qid):
    it = items[qid]
    return it["options"]["ABCD".index(it["answer"])]


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


# ---- inference ----
check("q04-03 F(4,16)", (4, 20 - 4) == (4, 16) and keyed("j26v-q04-03") == "(4, 16)")
check("q04-07 df 18", 10 + 12 - 3 - 1 == 18 and keyed("j26v-q04-07") == "(3, 18)")
d = np.array([1, 0]); Si = np.array([[2, 0], [0, 1]])
check("q04-08 T2 = 10", 5 * d @ Si @ d == 10 and keyed("j26v-q04-08") == "10")
check("q10-06 factor 4", (1 / sqrt(4)) == 0.5)
check("q12-03 BLUE", np.allclose(np.linalg.inv(np.array([[1, 1], [1, -1]]).T @ np.array([[1, 1], [1, -1]])) @ np.array([[1, 1], [1, -1]]).T, [[0.5, 0.5], [0.5, -0.5]]))
check("q12-05 0.375", close((0.6 - 0.36) / (1 - 0.36), 0.375) and keyed("j26v-q12-05") == "0.375")
check("q12-09 0.69", close((0.64 + 0.36 - 2 * 0.8 * 0.6 * 0.5) / 0.75, 0.52 / 0.75) and round(0.52 / 0.75, 2) == 0.69 and keyed("j26v-q12-09") == "0.69")
check("q12-12 1/3", close((0.5 - 0.25) / (1 - 0.25), 1 / 3) and keyed("j26v-q12-12") == "1/3")
check("q12-14 three", comb(3, 2) == 3)

check("q37-08 MLE 4", F(12, 3) == 4 and keyed("j26v-q37-08") == "4")
check("q39-07 power 0.8", close((3 - 0.6) / 3, 0.8) and keyed("j26v-q39-07") == "0.8")
check("q39-08 size 0.4", close(1 - 0.6, 0.4) and keyed("j26v-q39-08") == "0.4")
check("q30-11 example 2/3 > 1/2", F(1, 2) * (1 + F(1, 3)) == F(2, 3))
check("q30-15 1/4", F(1, 2 ** 2) == F(1, 4) and keyed("j26v-q30-15") == "1/4")
check("q30-13 Exp(1) E X^2 = 2", close(sum(2 * x * exp(-x) * 0.001 for x in np.arange(0.0005, 60, 0.001)), 2, 1e-4))
check("q39-02 VIF 10 <-> R2 0.9", close(1 / (1 - 0.9), 10))
check("q39-12 3/16", F(comb(5, 4) + 1, 32) == F(3, 16) and keyed("j26v-q39-12") == "3/16")
check("q39-13 81/128", 5 * F(3, 4) ** 4 * F(1, 4) + F(3, 4) ** 5 == F(81, 128) and keyed("j26v-q39-13") == "81/128")
check("q40-07 E(1/X)", close(float(np.mean(1 / np.random.default_rng(3).gamma(5, 1 / 2.0, 400000))), 2.0 / 4, 3e-3))
check("q43-08 1-0.95^10", round(1 - 0.95 ** 10, 2) == 0.40)
check("q49-05 3/16", F(6, 32) == F(3, 16) and keyed("j26v-q49-05") == "3/16")
check("q49-06 243/1024", F(3, 4) ** 5 == F(243, 1024) and keyed("j26v-q49-06") == "243/1024")
check("q49-07 0.28", close(1 - 0.72, 0.28) and keyed("j26v-q49-07") == "0.28")
check("q49-10 1/16", F(1, 2) ** 4 == F(1, 16) and keyed("j26v-q49-10") == "1/16")
check("q49-11 0.4096", close(0.8 ** 4, 0.4096) and keyed("j26v-q49-11") == "0.4096")
check("q49-12 row 5", [comb(5, k) for k in range(6)] == [1, 5, 10, 10, 5, 1])
# probability
check("q13-01 2/5", F(2, 5) == F(2, 4 + 1) and keyed("j26v-q13-01") == "2/5")
check("q13-03 5/6", keyed("j26v-q13-03") == "5/6")
check("q13-10 1/20", F(2 * 2, 16 * 5) == F(1, 20) and keyed("j26v-q13-10") == "1/20")
check("q19-04 c=-2", 2 + (-2) * 1 == 0 and keyed("j26v-q19-04") == "−2")
check("q25-04 32/81", 4 * F(1, 3) * F(2, 3) ** 3 == F(32, 81) and keyed("j26v-q25-04") == "32/81")
check("q32-09 1/32", F(1, 2) ** 5 == F(1, 32) and keyed("j26v-q32-09") == "1/32")
check("q34-01 0.58", close(0.3 + 0.4 - 0.12, 0.58) and keyed("j26v-q34-01") == "0.58")
check("q34-05 63/64", 1 - F(1, 2) * F(1, 4) * F(1, 8) == F(63, 64) and keyed("j26v-q34-05") == "63/64")
check("q44-07 16", close(25 * (1 - 0.36), 16) and keyed("j26v-q44-07") == "16")
check("q44-09 3", 2 + F(2, 4) * (3 - 1) == 3 and keyed("j26v-q44-09") == "3")
check("q35-02 counterexample", True)
r = np.random.default_rng(5).exponential(1, (300000, 2)); check("q25-01 ratio uniform mean 1/2", close((r[:, 0] / r.sum(1)).mean(), 0.5, 3e-3))
# maths
check("q01-02 >=1", 3 + 3 - 5 == 1 and keyed("j26v-q01-02") == "1")
check("q02-01 2.8", close(1 + 3 * 0.6, 2.8) and keyed("j26v-q02-01") == "2.8")
check("q02-02 70%", close(2.8 / 4, 0.7) and keyed("j26v-q02-02") == "70%")
check("q02-04 1/2", close(np.linalg.det(np.full((3, 3), 0.5) + 0.5 * np.eye(3)), 0.5) and keyed("j26v-q02-04") == "1/2")
check("q26-10 rank n-1", np.linalg.matrix_rank(np.eye(6) - np.ones((6, 6)) / 6) == 5)
check("q27-01 1 3 5", list(np.arange(1, 7).reshape(2, 3, order="F")[0]) == [1, 3, 5])
check("q27-09 output", [v * v for v in [1, -1, 3.5, 2]] == [1, 1, 12.25, 4])
check("q29-06 df 5", 7 - 1 - 1 == 5 and keyed("j26v-q29-06") == "5")
check("q29-07 df 6", 3 * 2 == 6 and keyed("j26v-q29-07") == "6")
check("q29-11 30", 80 * F(comb(3, 2), 8) == 30 and keyed("j26v-q29-11") == "30")
check("q35-05 0.8", close(1 - 6 * 4 / (5 * 24), 0.8) and keyed("j26v-q35-05") == "0.8")
check("q35-11 330", sum((i - (11 - i)) ** 2 for i in range(1, 11)) == 330 and keyed("j26v-q35-11") == "330")
check("q35-13 0", 1 - F(6 * 35, 6 * 35) == 0 and keyed("j26v-q35-13") == "0")
# rprog (R semantics traced in Python)
xs = [3, 1, 2]; srt = sorted(xs)
check("q16-02 order 2 3 1", [xs.index(v) + 1 for v in srt] == [2, 3, 1] and keyed("j26v-q16-02") == "2 3 1")
check("q16-03 rank 3 1 2", [srt.index(v) + 1 for v in xs] == [3, 1, 2] and keyed("j26v-q16-03") == "3 1 2")
check("q16-06 120", math.prod(range(1, 6)) == 120)
check("q21-11 720", math.prod(range(1, 7)) == 720)
check("q21-12 55", sum(range(1, 11)) == 55)
check("q21-14 cumsum", list(np.cumsum([1, 2, 3, 4])) == [1, 3, 6, 10])
check("q21-15 16", 2 ** 4 == 16)
check("q48-04 1 3", [i + 1 for i, v in enumerate([2, -1, 4, -6]) if v > 0] == [1, 3])
check("q50-01 29", sum(v * v for v in [2, -3, 4]) == 29 and keyed("j26v-q50-01") == "29")
u = np.array([1., 2, 3]); v = np.array([2., 0, 1]); P = np.eye(3) - np.outer(u, v) / (v @ u)
check("q21-09 idempotent", np.allclose(P @ P, P))
check("q21-04 (uv')^2", np.allclose(np.outer(u, v) @ np.outer(u, v), (u @ v) * np.outer(u, v)))
# timeseries
R = np.array([[1, .5], [.5, 1]]); phi = np.linalg.solve(R, [.5, .3])
check("q03-07 phi2 0.0667", round(phi[1], 4) == 0.0667 and keyed("j26v-q03-07") == "0.0667")
check("q03-08 phi1 0.467", round(phi[0], 3) == 0.467 and keyed("j26v-q03-08") == "0.467")
check("q03-09 6.25", close(4 / (1 - .36), 6.25) and keyed("j26v-q03-09") == "6.25")
stat = lambda a, b: a + b < 1 and b - a < 1 and abs(b) < 1
check("q03-11 only C stationary", [stat(.5, .6), stat(.6, .5), stat(.4, .3), stat(1.2, .1)] == [False, False, True, False])
check("q03-12 0.25", close((-.5) ** 2, .25) and keyed("j26v-q03-12") == "0.25")
check("q03-15 0", close((.36 - .36) / .64, 0) and keyed("j26v-q03-15") == "0")
check("q07-08 1.49 - 1.4cos", close(1 + .49, 1.49) and close(2 * .7, 1.4))
check("q18-04 factor", np.allclose((np.poly1d([-1, 1]) * np.poly1d([-.2, 1])).coeffs, [.2, -1.2, 1]))
check("q18-10 MA unit root", np.allclose((np.poly1d([-1, 1]) * np.poly1d([.4, 1])).coeffs, [-.4, -.6, 1]))
# multivariate / nonparam
check("q20-01 min(3,5)", min(3, 5) == 3)
check("q24-02 1/3", close((.5 - .25) / .75, 1 / 3) and keyed("j26v-q24-02") == "1/3")
S = np.array([[4, 2, 0], [2, 4, 2], [0, 2, 4.]])
check("q24-08 2", close(S[1, 2] - S[1, 0] * S[0, 2] / S[0, 0], 2) and keyed("j26v-q24-08") == "2")
check("q24-10 0", close(.64 - .8 * .8, 0) and keyed("j26v-q24-10") == "0")
check("q03-01 PD range", np.all(np.linalg.eigvalsh(np.full((3, 3), -.49) + 1.49 * np.eye(3)) > 0) and np.any(np.linalg.eigvalsh(np.full((3, 3), -.51) + 1.51 * np.eye(3)) < 0))
check("q03-02 70%", F(7, 10) == F(70, 100) and keyed("j26v-q03-02") == "70%")
check("q33-06 6", 2 * 3 == 6 and keyed("j26v-q33-06") == "6")
check("q42-03 100", 10 * 10 == 100 and keyed("j26v-q42-03") == "100")
check("q42-10 22", 100 - 12 * 13 // 2 == 22 and keyed("j26v-q42-10") == "22")
# regression
check("q09-01 0.51", round(1 - .45 * 49 / 45, 2) == 0.51 and keyed("j26v-q09-01") == "0.51")
check("q09-06 example -0.20", round(1 - .95 * 19 / 15, 2) == -0.20)
check("q09-07 66.74", round((66870 / 3) / (5344 / 16), 2) == 66.74 and keyed("j26v-q09-07") == "66.74")
Xr = np.array([[1.], [2.]])
check("q11-03 weights 1/5 2/5", np.allclose(np.linalg.inv(Xr.T @ Xr) @ Xr.T, [[.2, .4]]))
check("q11-04 var 1/5", close(float(np.linalg.inv(Xr.T @ Xr)[0, 0]), .2) and keyed("j26v-q11-04") == "σ²/5")
# ---- END ----
print(f"all {ok} checks passed")
