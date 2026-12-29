# -*- coding: utf-8 -*-
"""Computes every figure used by the Shalabh ANOVA/design intake additions (designt1, t2, t3, t6, t8)."""
import itertools
import numpy as np
from scipy import stats

out = {}

# ---- t2: Studentized range, Tukey HSD, SNK, Duncan ----
a, r, dfe, mse = 4, 5, 16, 2.5
se = (mse / r) ** 0.5
q = {p: stats.studentized_range.ppf(0.95, p, dfe) for p in (2, 3, 4)}
assert abs(q[2] - 2 ** 0.5 * stats.t.ppf(0.975, dfe)) < 1e-6      # q(2) = sqrt2 * t
hsd = q[4] * se
snk = {p: round(q[p] * se, 3) for p in q}
duncan_alpha = {p: round(1 - 0.95 ** (p - 1), 4) for p in (2, 3, 4)}
lsd = stats.t.ppf(0.975, dfe) * (2 * mse / r) ** 0.5
print("t2 q", {p: round(v, 3) for p, v in q.items()}, "HSD", round(hsd, 3), "SNK", snk, "LSD", round(lsd, 3), duncan_alpha)
# Tukey-Kramer, n_i=4, n_j=6
tk = q[4] / 2 ** 0.5 * (mse * (1 / 4 + 1 / 6)) ** 0.5
print("Tukey-Kramer", round(tk, 3), "harmonic n", round(2 / (1 / 4 + 1 / 6), 3))
# familywise error for 6 uncorrected pairs at .05 if independent (upper idea only)
print("1-.95^6", round(1 - 0.95 ** 6, 4))

# ---- t2: T and S intervals ----
Fcrit = stats.f.ppf(0.95, a - 1, dfe)
S_mult = ((a - 1) * Fcrit) ** 0.5
for name, c in (("pair", (1, -1, 0, 0)), ("complex", (1, 1, -1, -1))):
    c = np.array(c, float)
    T = q[4] * (mse / r) ** 0.5 * np.abs(c).sum() / 2
    S = S_mult * (mse * (c ** 2).sum() / r) ** 0.5
    print(name, "T", round(T, 3), "S", round(S, 3))
print("Fcrit", round(Fcrit, 3), "S mult", round(S_mult, 3))

# ---- t2: Tukey nonadditivity ----
y = np.array([[12, 14, 15, 19], [13, 16, 19, 25], [15, 19, 24, 32]], float)  # 3 x 4
I, J = y.shape
gm = y.mean(); ai = y.mean(1) - gm; bj = y.mean(0) - gm
SSA = J * (ai ** 2).sum(); SSB = I * (bj ** 2).sum(); SST = ((y - gm) ** 2).sum()
SSE = SST - SSA - SSB
num = (ai[:, None] * bj[None, :] * y).sum()
SSN = num ** 2 / ((ai ** 2).sum() * (bj ** 2).sum())
lam = num / ((ai ** 2).sum() * (bj ** 2).sum())
Fn = SSN / ((SSE - SSN) / ((I - 1) * (J - 1) - 1))
pN = 1 - stats.f.cdf(Fn, 1, (I - 1) * (J - 1) - 1)
print("NA: SSA", SSA, "SSB", SSB, "SSE", SSE, "sum a_i b_j y", num, "lam", round(lam, 4), "SSN", round(SSN, 3),
      "Fn", round(Fn, 2), "p", round(pN, 4), "df2", (I - 1) * (J - 1) - 1, "ai", ai, "bj", bj)
# cross-check by regression on (mu+a_i+b_j)^2 type term
X = np.column_stack([np.ones(12)] + [np.eye(I)[i].repeat(1) for i in range(0)] )
rows = []; yy = []
for i in range(I):
    for j in range(J):
        rows.append([1] + [1.0 if i == k else 0.0 for k in range(1, I)] + [1.0 if j == k else 0.0 for k in range(1, J)]
                    + [(ai[i] * bj[j])]); yy.append(y[i, j])
Xf = np.array(rows); yy = np.array(yy)
rss1 = ((yy - Xf @ np.linalg.lstsq(Xf, yy, rcond=None)[0]) ** 2).sum()
assert abs(rss1 - (SSE - SSN)) < 1e-8, (rss1, SSE - SSN)

# ---- t2: Greco-Latin ----
for p in (3, 4):
    L = [[(i + j) % p for j in range(p)] for i in range(p)]
    G = [[(i + 2 * j) % p for j in range(p)] for i in range(p)] if p == 3 else None
    if p == 3:
        pairs = {(L[i][j], G[i][j]) for i in range(p) for j in range(p)}
        assert len(pairs) == 9
    print("GLS p", p, "total df", p * p - 1, "error df", p * p - 1 - 4 * (p - 1), "(p-1)(p-3)", (p - 1) * (p - 3))
print("max MOLS p=3,4,5:", 2, 3, 4)

# ---- t1: Bartlett ----
groups = [[12, 14, 11, 13, 15], [20, 25, 17, 28, 22], [16, 18, 15, 17, 19]]
k = 3; ni = [len(g) for g in groups]; N = sum(ni)
s2 = [np.var(g, ddof=1) for g in groups]
sp = sum((n - 1) * s for n, s in zip(ni, s2)) / (N - k)
num_b = (N - k) * np.log(sp) - sum((n - 1) * np.log(s) for n, s in zip(ni, s2))
corr = 1 + (sum(1 / (n - 1) for n in ni) - 1 / (N - k)) / (3 * (k - 1))
B = num_b / corr
st = stats.bartlett(*[np.array(g, float) for g in groups])
assert abs(st.statistic - B) < 1e-9
print("Bartlett s2", [round(x, 3) for x in s2], "sp", round(sp, 3), "B", round(B, 3), "p", round(st.pvalue, 4),
      "crit", round(stats.chi2.ppf(0.95, k - 1), 3))
print("F two var 0.05 (4,4) upper", round(stats.f.ppf(0.975, 4, 4), 3))

# ---- t1: ANCOVA one-way ----
t_ = [[3, 5, 4, 6], [4, 6, 7, 5], [6, 8, 7, 9]]
yv = [[10, 13, 12, 15], [12, 14, 17, 14], [17, 20, 18, 22]]
v = 3; n = 12
Y = np.concatenate(yv).astype(float); T = np.concatenate(t_).astype(float)
grp = np.repeat(range(v), 4)
def ss(a, b):
    sa = sum(a[grp == g].sum() * b[grp == g].sum() / 4 for g in range(v))
    return (a * b).sum() - a.sum() * b.sum() / n, sa - a.sum() * b.sum() / n
Tyy, Ayy = ss(Y, Y); Ttt, Att = ss(T, T); Tyt, Ayt = ss(Y, T)
Eyy, Ett, Eyt = Tyy - Ayy, Ttt - Att, Tyt - Ayt
gam = Eyt / Ett
SSE_adj = Eyy - Eyt ** 2 / Ett
SSTot_adj = Tyy - Tyt ** 2 / Ttt
SSTr_adj = SSTot_adj - SSE_adj
dfe_c = n - v - 1
Fc = (SSTr_adj / (v - 1)) / (SSE_adj / dfe_c)
Funadj = (Ayy / (v - 1)) / (Eyy / (n - v))
# regression cross-check
Xf = np.column_stack([np.eye(v)[grp], T]); Xr = np.column_stack([np.ones(n), T])
rf = ((Y - Xf @ np.linalg.lstsq(Xf, Y, rcond=None)[0]) ** 2).sum()
assert abs(rf - SSE_adj) < 1e-8
print("ANCOVA Eyy", Eyy, "Ett", Ett, "Eyt", Eyt, "gamma", round(gam, 4), "SSE_adj", round(SSE_adj, 3), "SSTot_adj", round(SSTot_adj, 3),
      "SSTr_adj", round(SSTr_adj, 3), "F", round(Fc, 2), "df", (v - 1, dfe_c), "unadj F", round(Funadj, 2), "Ayy", Ayy,
      "Tyy", Tyy, "Tyt", Tyt, "Ttt", Ttt, "Att", Att, "Ayt", Ayt, "p", round(1 - stats.f.cdf(Fc, 2, dfe_c), 5))

# ---- t1: variance component, mixed E(MS) ----
MSTr, MSE, rr = 46.0, 10.0, 5
print("sigma_a^2 =", (MSTr - MSE) / rr)
chi_lo = stats.chi2.ppf(0.025, 20); chi_hi = stats.chi2.ppf(0.975, 20)
print("CI sigma2 (MSE=10, df 20):", round(20 * 10 / chi_hi, 2), round(20 * 10 / chi_lo, 2))

# ---- t3: Yates for 2^3, r = 1 ----
order = ["(1)", "a", "b", "ab", "c", "ac", "bc", "abc"]
data = [12, 18, 14, 22, 16, 26, 19, 31]
col = np.array(data, float); cols = [col]
for _ in range(3):
    s = col[0::2] + col[1::2]; d = col[1::2] - col[0::2]
    col = np.concatenate([s, d]); cols.append(col)
labels = ["Total", "A", "B", "AB", "C", "AC", "BC", "ABC"]
print("Yates col3", cols[3].tolist(), "SS", [round(x ** 2 / 8, 3) for x in cols[3][1:]])
# sign-rule cross-check
def contrast(eff):
    tot = 0
    for name, val in zip(order, data):
        letters = "" if name == "(1)" else name
        overlap = sum(ch in letters for ch in eff.lower())
        tot += val * (-1) ** (len(eff) - overlap)
    return tot
for lab, val in zip(labels[1:], cols[3][1:]):
    assert contrast(lab) == val, (lab, contrast(lab), val)
print("sum SS", round(sum(x ** 2 / 8 for x in cols[3][1:]), 3), "corrected total",
      round(((np.array(data) - np.mean(data)) ** 2).sum(), 3))
print("effect A =", cols[3][1] / 4)

# ---- t6: generalised interaction, 2^5 in 4 blocks with ABC and CDE ----
def gi(x, y): return "".join(sorted(set(x) ^ set(y)))
print("GI ABC x CDE =", gi("ABC", "CDE"), "; AB^2C^2D ~ AD:", gi("ABC", "BCD"))
runs = [""] + ["".join(c) for r_ in range(1, 6) for c in itertools.combinations("abcde", r_)]
def ev(run, eff): return len(set(run) & set(eff.lower())) % 2
blocks = {}
for rn in runs: blocks.setdefault((ev(rn, "ABC"), ev(rn, "CDE")), []).append(rn or "(1)")
print("principal block", blocks[(0, 0)])
assert len(blocks) == 4 and all(len(b) == 8 for b in blocks.values())
print("others confounded for p=2: 2^p-p-1 =", 2 ** 2 - 2 - 1, "; p=3:", 2 ** 3 - 3 - 1)
# closure
pb = blocks[(0, 0)]
def mult(x, y): return "".join(sorted(set(x if x != "(1)" else "") ^ set(y if y != "(1)" else ""))) or "(1)"
assert all(mult(x, y) in pb for x in pb for y in pb)

# ---- t8: adjusted treatment totals, incomplete two-way ----
# 3 treatments in 3 blocks, one missing cell pattern: block1 (T1,T2), block2 (T2,T3), block3 (T1,T3,T2)
cells = [(0, 0, 10), (0, 1, 14), (1, 1, 12), (1, 2, 17), (2, 0, 13), (2, 2, 15), (2, 1, 16)]  # (block, treat, y)
b_, v_ = 3, 3
N = np.zeros((v_, b_)); Yt = np.zeros(v_); Bt = np.zeros(b_)
for bl, tr, val in cells:
    N[tr, bl] += 1; Yt[tr] += val; Bt[bl] += val
R_ = N.sum(1); K_ = N.sum(0)
Q = Yt - N @ (Bt / K_)
C = np.diag(R_) - N @ np.diag(1 / K_) @ N.T
print("N", N.tolist(), "T", Yt.tolist(), "B", Bt.tolist(), "Q", np.round(Q, 4).tolist(), "C", np.round(C, 4).tolist(),
      "Q sum", round(Q.sum(), 10))
tau = np.linalg.pinv(C) @ Q
SS_t_adj = tau @ Q
G = Yt.sum(); CF = G ** 2 / 7
SS_b_unadj = (Bt ** 2 / K_).sum() - CF
SS_t_unadj = (Yt ** 2 / R_).sum() - CF
yy = np.array([c[2] for c in cells], float)
SSTot = (yy ** 2).sum() - CF
SSE = SSTot - SS_b_unadj - SS_t_adj
print("SS_t_adj", round(SS_t_adj, 4), "SS_b_unadj", round(SS_b_unadj, 4), "SS_t_unadj", round(SS_t_unadj, 4),
      "SSTot", round(SSTot, 4), "SSE", round(SSE, 4), "tau", np.round(tau, 4).tolist())
# adjusted blocks too
P = Bt - N.T @ (Yt / R_)
SS_b_adj = (SSTot - SS_t_unadj) - SSE
print("SS_b_adj", round(SS_b_adj, 4), "treat_adj+block_adj", round(SS_t_adj + SS_b_adj, 4), "vs total less error", round(SSTot - SSE, 4))
Xd = np.zeros((7, 6))
for idx, (bl, tr, val) in enumerate(cells): Xd[idx, bl] = 1; Xd[idx, 3 + tr] = 1
rss = ((yy - Xd @ np.linalg.lstsq(Xd, yy, rcond=None)[0]) ** 2).sum()
assert abs(rss - SSE) < 1e-8, (rss, SSE)
print("error df", 7 - 1 - 2 - 2, "F_trt", round((SS_t_adj / 2) / (SSE / 2), 3))
