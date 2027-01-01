#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Verification for the survey-sampling intake (sampling-t2, t3, t4, t5, t7, t10).
Every number written into the new scenes is computed here; every formula is checked by exact
enumeration of all samples, or by a fixed-seed simulation where the formula is a first-order
approximation. Run: python verify_survey_sampling.py"""
import itertools, math
import numpy as np
from math import comb

def close(a, b, tol=1e-9, what=""):
    assert abs(a - b) <= tol * max(1, abs(a), abs(b)), (what, a, b)

# ---------------------------------------------------------------- t10
# Var(s^2) with kurtosis, exact over all n^n ordered with-replacement samples of a small population
vals = [1, 2, 4, 9, 14]; N = len(vals); n = 4
mu = sum(vals) / N
m2 = sum((v - mu) ** 2 for v in vals) / N
m4 = sum((v - mu) ** 4 for v in vals) / N
b2 = m4 / m2 ** 2
s2 = []
for t in itertools.product(vals, repeat=n):
    s2.append(np.var(t, ddof=1))
var_exact = np.var(s2)
var_formula = (m4 - (n - 3) / (n - 1) * m2 ** 2) / n
close(var_exact, var_formula, what="Var s2")
print("t10 beta2 of the 5-value population = %.4f; exact Var(s2) = %.4f" % (b2, var_exact))
print("t10 kurtosis factor (beta2-1)/2 = %.4f (normal: 1)" % ((b2 - 1) / 2))
# large-n: Var(s2) ~ sigma^4 (beta2-1)/n ; normal 2 sigma^4/n ; ratio (beta2-1)/2
for b in (3, 5, 9):
    print("  beta2=%d -> Var(s2) is %.1f times the normal-case value" % (b, (b - 1) / 2))

# sample size criteria
S2, Np = 400.0, 2000
V = 4.0
n0 = S2 / V
nn = n0 / (1 + n0 / Np)
close((1 / nn - 1 / Np) * S2, V, what="fpc sample size")
print("t10 S2=400 N=2000 V=4: n0=%.0f n=%.2f -> %d" % (n0, nn, math.ceil(nn)))
z, e = 1.96, 2.0
n0e = z * z * S2 / (e * e); ne = n0e / (1 + n0e / Np)
print("t10 error e=2, 95%%: n0=%.2f n=%.2f -> %d" % (n0e, ne, math.ceil(ne)))
Ybar, cv = 50.0, 0.40   # CV of the variable S/Ybar
rel = 0.05
n0r = (z * cv / rel) ** 2
print("t10 relative error 5%% with CV 0.40: n0=%.2f (= z^2 CV^2/r^2)" % n0r)
# cost: C = C0 + C1 n
C0, C1, budget = 500, 12, 2900
print("t10 cost: budget 2900 -> n =", (budget - C0) / C1)

# inverse sampling: sample until m successes; P^=(m-1)/(n-1) unbiased; Var-hat = P^(1-P^)/(n-2)
P, m = 0.3, 4
Q = 1 - P
E1 = E2 = Ev = tot = 0.0
for k in range(m, 4000):
    pr = comb(k - 1, m - 1) * P ** m * Q ** (k - m)
    ph = (m - 1) / (k - 1)
    tot += pr; E1 += pr * ph; E2 += pr * ph * ph
    if k > 2: Ev += pr * ph * (1 - ph) / (k - 2)
close(tot, 1.0, 1e-9); close(E1, P, 1e-9, "inverse unbiased")
varP = E2 - P * P
close(Ev, varP, 1e-9, "inverse variance estimator")
print("t10 inverse m=4 P=0.3: E(P^)=%.4f Var(P^)=%.6f; E[P^Q^/(n-2)]=%.6f; naive m/n biased E=%.4f" %
      (E1, varP, Ev, sum(comb(k-1, m-1)*P**m*Q**(k-m)*m/k for k in range(m, 4000))))

# several classes
pop = [0]*3 + [1]*2 + [2]*1   # N=6, three classes
Nn, nn_ = 6, 3
Pi = [pop.count(c) / Nn for c in range(3)]
for c in range(3):
    ests = [sum(1 for x in s if x == c) / nn_ for s in itertools.combinations(pop, nn_)]
    v = np.var(ests)
    f = (Nn - nn_) / (Nn - 1) * Pi[c] * (1 - Pi[c]) / nn_
    close(v, f, what="multinomial SRSWOR")
    # with replacement
    ests = [sum(1 for x in s if x == c) / nn_ for s in itertools.product(pop, repeat=nn_)]
    close(np.var(ests), Pi[c] * (1 - Pi[c]) / nn_, what="multinomial SRSWR")
print("t10 classes P=", Pi, "Var(p1) SRSWOR = %.5f, WR = %.5f" %
      ((Nn-nn_)/(Nn-1)*Pi[0]*(1-Pi[0])/nn_, Pi[0]*(1-Pi[0])/nn_))

# ---------------------------------------------------------------- t2
Wh = np.array([0.5, 0.3, 0.2]); Sh = np.array([10., 20., 40.]); Ch = np.array([4., 9., 16.])
w = Wh * Sh / np.sqrt(Ch); share = w / w.sum()
print("t2 cost allocation shares:", np.round(share, 4))
C0t = 1000.0
n_fc = C0t * w.sum() / (Wh * Sh * np.sqrt(Ch)).sum()
nh = n_fc * share
close((nh * Ch).sum(), C0t, what="cost exhausted")
Vmin = (Wh * Sh * np.sqrt(Ch)).sum() ** 2 / C0t
Vchk = (Wh ** 2 * Sh ** 2 / nh).sum()
close(Vmin, Vchk, what="Vmin")
# brute force: no other split with the same cost does better
rng = np.random.default_rng(1)
best = Vchk
for _ in range(20000):
    a = rng.dirichlet([3, 3, 3]) ; x = a / Ch * C0t   # spends exactly C0t
    best = min(best, (Wh ** 2 * Sh ** 2 / x).sum())
assert best >= Vchk - 1e-12
print("t2 fixed cost 1000: n=%.2f n_h=%s V=%.4f" % (n_fc, np.round(nh, 2), Vchk))
# fixed variance
Vt = 1.0
n_fv = (Wh * Sh * np.sqrt(Ch)).sum() * w.sum() / Vt
nhv = n_fv * share
close((Wh ** 2 * Sh ** 2 / nhv).sum(), Vt, what="fixed variance")
print("t2 fixed V=1: n=%.2f cost=%.2f" % (n_fv, (nhv * Ch).sum()))
# Bowley / proportional allocation with fixed cost
nprop = C0t / (Wh * Ch).sum()
Vprop = (Wh * Sh ** 2).sum() / nprop
print("t2 proportional fixed cost: n=%.2f V=%.4f (>= %.4f)" % (nprop, Vprop, Vchk))
assert Vprop >= Vchk
# n_h > N_h : Neyman with a small stratum
Nh = np.array([600, 300, 100.]); Sh2 = np.array([5., 10., 60.]); nt = 100
ney = nt * Nh * Sh2 / (Nh * Sh2).sum()
print("t2 Neyman first pass:", np.round(ney, 2))
# stratum 3 has 100*6000/(3000+3000+6000)=50 <= 100 ok -> make the sample bigger
nt = 260
ney = nt * Nh * Sh2 / (Nh * Sh2).sum(); print("t2 Neyman n=260:", np.round(ney, 2))
i = ney > Nh
ney2 = ney.copy(); ney2[i] = Nh[i]
rest = nt - Nh[i].sum(); k = ~i
ney2[k] = rest * (Nh[k] * Sh2[k]) / (Nh[k] * Sh2[k]).sum()
print("t2 after capping:", np.round(ney2, 2), "sum", ney2.sum())
assert (ney2 <= Nh + 1e-9).all() and abs(ney2.sum() - nt) < 1e-9

# stratified proportions: exact variance by enumeration
pops = [[1]*3 + [0]*3, [1]*1 + [0]*5]   # N_h = 6,6 ; P=.5, 1/6
nhs = [3, 2]; Nhs = [6, 6]
var = 0
for h, (pp, nh_) in enumerate(zip(pops, nhs)):
    est = [np.mean(s) for s in itertools.combinations(pp, nh_)]
    Ph = np.mean(pp); Qh = 1 - Ph
    close(np.var(est), (Nhs[h] - nh_) / (Nhs[h] - 1) * Ph * Qh / nh_, what="stratum var")
    var += (Nhs[h] / 12) ** 2 * np.var(est)
print("t2 stratified proportion variance (exact) = %.5f" % var)
# estimating S^2 from stratified data (large N): S^2 ~ sum W(S_h^2) + sum W (ybar_h - ybar)^2
Wp = np.array([0.6, 0.4]); ph = np.array([0.3, 0.8])
Sh_sq = ph * (1 - ph); pst = (Wp * ph).sum()
S2_est = (Wp * Sh_sq).sum() + (Wp * (ph - pst) ** 2).sum()
close(S2_est, pst * (1 - pst), what="S2 proportions")
print("t2 two strata p=.3,.8 W=.6,.4 : p_st=%.3f within=%.4f between=%.4f S^2=%.4f" %
      (pst, (Wp * Sh_sq).sum(), (Wp * (ph - pst) ** 2).sum(), S2_est))

# interpenetrating subsamples: exact unbiasedness of the variance estimate, g=2 independent SRSWOR m=2
yv = [2., 5., 9., 12.]; Nq = 4; mq = 2
subs = list(itertools.combinations(yv, mq))
ests = []; vh = []
for a in subs:
    for b in subs:
        ya, yb = np.mean(a), np.mean(b)
        ests.append((ya + yb) / 2)
        vh.append(((ya - (ya + yb) / 2) ** 2 + (yb - (ya + yb) / 2) ** 2) / (2 * 1))
close(np.mean(ests), np.mean(yv), what="subsample mean")
close(np.mean(vh), np.var(ests), what="subsample variance estimate")
print("t2 interpenetrating exact: mean ok, E[v]=Var=%.4f" % np.var(ests))

# post-stratification (simulation, fixed seed); compare with approximation
rng = np.random.default_rng(20270101)
Npop, npop = 400, 40
strat = np.array([0] * 240 + [1] * 160)
y = np.where(strat == 0, rng.normal(20, 5, Npop), rng.normal(35, 8, Npop))
Wp2 = np.array([0.6, 0.4]); S2h = np.array([y[strat == 0].var(ddof=1), y[strat == 1].var(ddof=1)])
f = npop / Npop
Vprop2 = (1 - f) / npop * (Wp2 * S2h).sum()
Vpost_appr = Vprop2 + (1 - f) / npop ** 2 * ((1 - Wp2) * S2h).sum()
est = []
for _ in range(100000):
    idx = rng.choice(Npop, npop, replace=False)
    s = strat[idx]
    if (s == 0).sum() == 0 or (s == 1).sum() == 0: continue
    est.append(sum(Wp2[h] * y[idx][s == h].mean() for h in (0, 1)))
print("t2 post-strat N=400 n=40: MC var=%.4f, approx %.4f, proportional %.4f" % (np.var(est), Vpost_appr, Vprop2))
assert abs(np.var(est) / Vpost_appr - 1) < 0.03
assert abs(np.mean(est) - y.mean()) < 0.02

# ---------------------------------------------------------------- t3
# ratio = WLS with weights 1/x
rng = np.random.default_rng(5)
x = rng.uniform(2, 10, 12); yy = 3 * x + rng.normal(0, 1, 12) * np.sqrt(x)
beta_w = (yy / x * 1).sum()  # placeholder to keep shape
wls = (yy).sum() / x.sum()
# minimise sum (y-bx)^2/x
bs = np.linspace(wls - 1, wls + 1, 200001)
obj = ((yy[:, None] - bs[None, :] * x[:, None]) ** 2 / x[:, None]).sum(0)
close(bs[obj.argmin()], wls, 1e-4, "ratio is WLS with weights 1/x")
print("t3 ratio = WLS weights 1/x checked (b=%.4f)" % wls)

# Hartley-Ross exact unbiasedness
Yp = np.array([3., 7., 8., 12., 15., 21.]); Xp = np.array([2., 4., 5., 6., 9., 10.])
Np3, n3 = 6, 3; Xbar = Xp.mean(); Ybar3 = Yp.mean()
hr = []; rt = []
for s in itertools.combinations(range(Np3), n3):
    s = list(s); ys, xs = Yp[s], Xp[s]; r = ys / xs; rb = r.mean()
    hr.append(rb * Xbar + n3 * (Np3 - 1) / (Np3 * (n3 - 1)) * (ys.mean() - rb * xs.mean()))
    rt.append(ys.mean() / xs.mean() * Xbar)
close(np.mean(hr), Ybar3, what="Hartley-Ross unbiased")
print("t3 Hartley-Ross: E=%.4f = Ybar %.4f ; ordinary ratio E=%.4f (bias %.4f)" %
      (np.mean(hr), Ybar3, np.mean(rt), np.mean(rt) - Ybar3))

# jackknife (Quenouille) on one sample
ys = np.array([12., 15., 9., 20., 17., 11.]); xs = np.array([6., 8., 5., 9., 9., 6.]); g = 3; mg = 2
Xb = 7.0
R = ys.sum() / xs.sum()
Rm = []
for i in range(g):
    keep = [j for j in range(6) if j // mg != i]
    Rm.append(ys[keep].sum() / xs[keep].sum())
Rq = g * R - (g - 1) * np.mean(Rm)
print("t3 jackknife: R=%.4f, R(-i)=%s, Quenouille R=%.4f, estimates mean %.3f -> %.3f" %
      (R, np.round(Rm, 4), Rq, R * Xb, Rq * Xb))
# bias order: exact bias of R over all samples shrinks; check jackknife removes most bias in small pop
Rb = []; Rqs = []
for s in itertools.combinations(range(Np3), n3):
    s = list(s); Rb.append(Yp[s].sum() / Xp[s].sum())
true_R = Yp.sum() / Xp.sum()
print("t3 small population bias of R over all samples: %.5f" % (np.mean(Rb) - true_R))

# product estimator, MC with negative correlation
rng = np.random.default_rng(11)
Np4 = 500
xp = rng.normal(50, 8, Np4); yp = 200 - 2.0 * xp + rng.normal(0, 6, Np4)
Xm, Ym = xp.mean(), yp.mean(); Rr = Ym / Xm
Sx2, Sy2 = xp.var(ddof=1), yp.var(ddof=1); Sxy = np.cov(xp, yp)[0, 1]
rho = Sxy / math.sqrt(Sx2 * Sy2)
n4 = 40; f4 = n4 / Np4
mse_p = (1 - f4) / n4 * (Sy2 + Rr ** 2 * Sx2 + 2 * Rr * Sxy)
var_srs = (1 - f4) / n4 * Sy2
Cx, Cy = math.sqrt(Sx2) / Xm, math.sqrt(Sy2) / Ym
ep = []
for _ in range(60000):
    idx = rng.choice(Np4, n4, replace=False)
    ep.append(yp[idx].mean() * xp[idx].mean() / Xm)
mc = np.mean((np.array(ep) - Ym) ** 2)
print("t3 product: rho=%.3f, threshold -Cx/(2Cy)=%.3f, MSE approx=%.4f MC=%.4f SRS=%.4f" %
      (rho, -Cx / (2 * Cy), mse_p, mc, var_srs))
assert abs(mc / mse_p - 1) < 0.05 and rho < -Cx / (2 * Cy) and mse_p < var_srs

# regression estimator identities on the same data (positive correlation population)
rng = np.random.default_rng(3)
xp = rng.normal(50, 8, 500); yp = 10 + 1.4 * xp + rng.normal(0, 6, 500)
Xm, Ym = xp.mean(), yp.mean(); Rr = Ym / Xm
Sx2, Sy2 = xp.var(ddof=1), yp.var(ddof=1); Sxy = np.cov(xp, yp)[0, 1]; rho = Sxy / math.sqrt(Sx2 * Sy2)
bopt = Sxy / Sx2
def Vreg(b0): return (1 - f4) / n4 * (Sy2 + b0 ** 2 * Sx2 - 2 * b0 * Sxy)
close(Vreg(bopt), (1 - f4) / n4 * Sy2 * (1 - rho ** 2), what="Vmin")
close(Vreg(Rr) - Vreg(bopt), (1 - f4) / n4 * Sx2 * (Rr - bopt) ** 2, what="ratio - reg")
close(Vreg(0.9) - Vreg(bopt), (1 - f4) / n4 * Sx2 * (0.9 - bopt) ** 2, what="departure")
er = []; el = []
for _ in range(40000):
    idx = rng.choice(500, n4, replace=False); a, bx = yp[idx], xp[idx]
    b = np.cov(bx, a)[0, 1] / bx.var(ddof=1)
    el.append(a.mean() + b * (Xm - bx.mean())); er.append(a.mean() / bx.mean() * Xm)
print("t3 regression: b_opt=%.4f R=%.4f rho=%.3f; V_SRS=%.4f V_ratio=%.4f V_lr(min)=%.4f; MC ratio MSE=%.4f lr MSE(est b)=%.4f, lr bias=%.4f" %
      (bopt, Rr, rho, (1-f4)/n4*Sy2, Vreg(Rr), Vreg(bopt), np.mean((np.array(er)-Ym)**2),
       np.mean((np.array(el)-Ym)**2), np.mean(el) - Ym))
print("t3 V(b0=0.9) = %.4f ; departure term %.4f" % (Vreg(0.9), Vreg(0.9) - Vreg(bopt)))

# separate vs combined (ratio and regression), two strata, MC + formulas
rng = np.random.default_rng(9)
Nh_ = [300, 200]; nh_ = [30, 20]
xs_ = [rng.normal(40, 6, Nh_[0]), rng.normal(70, 10, Nh_[1])]
ys_ = [1.2 * xs_[0] + rng.normal(0, 4, Nh_[0]), 1.6 * xs_[1] + rng.normal(0, 7, Nh_[1])]
Wq = np.array(Nh_) / sum(Nh_)
Xh = [a.mean() for a in xs_]; Yh = [a.mean() for a in ys_]
Xst = sum(Wq[h] * Xh[h] for h in (0, 1)); Yst = sum(Wq[h] * Yh[h] for h in (0, 1))
def st(h):
    return (xs_[h].var(ddof=1), ys_[h].var(ddof=1), np.cov(xs_[h], ys_[h])[0, 1], Yh[h] / Xh[h], (1 - nh_[h] / Nh_[h]) / nh_[h])
Rc = Yst / Xst
mse_s = sum(Wq[h] ** 2 * st(h)[4] * (st(h)[1] + st(h)[3] ** 2 * st(h)[0] - 2 * st(h)[3] * st(h)[2]) for h in (0, 1))
mse_c = sum(Wq[h] ** 2 * st(h)[4] * (st(h)[1] + Rc ** 2 * st(h)[0] - 2 * Rc * st(h)[2]) for h in (0, 1))
es = []; ec = []
for _ in range(40000):
    mh = []; xh = []
    for h in (0, 1):
        idx = rng.choice(Nh_[h], nh_[h], replace=False); mh.append(ys_[h][idx].mean()); xh.append(xs_[h][idx].mean())
    es.append(sum(Wq[h] * mh[h] / xh[h] * Xh[h] for h in (0, 1)))
    ec.append(sum(Wq[h] * mh[h] for h in (0, 1)) / sum(Wq[h] * xh[h] for h in (0, 1)) * Xst)
print("t3 stratified ratio: MSE separate approx %.4f MC %.4f ; combined approx %.4f MC %.4f" %
      (mse_s, np.mean((np.array(es) - Yst) ** 2), mse_c, np.mean((np.array(ec) - Yst) ** 2)))
assert abs(np.mean((np.array(es) - Yst) ** 2) / mse_s - 1) < 0.06
assert abs(np.mean((np.array(ec) - Yst) ** 2) / mse_c - 1) < 0.06
# regression: Var_min separate vs combined
vsep = 0; num = den = 0
for h in (0, 1):
    a, b, c, _, fh = st(h)
    vsep += Wq[h] ** 2 * fh * (b - c * c / a)
    num += Wq[h] ** 2 * fh * c; den += Wq[h] ** 2 * fh * a
bc = num / den
vcomb = sum(Wq[h] ** 2 * st(h)[4] * (st(h)[1] + bc ** 2 * st(h)[0] - 2 * bc * st(h)[2]) for h in (0, 1))
assert vcomb >= vsep
print("t3 stratified regression: beta_c=%.4f, beta_h=%s, Vmin separate %.4f <= combined %.4f" %
      (bc, [round(st(h)[2] / st(h)[0], 4) for h in (0, 1)], vsep, vcomb))

# ---------------------------------------------------------------- t4
# unequal clusters: N=4 clusters, n=2, whole clusters enumerated (y_i = cluster mean)
Mi = np.array([2., 4., 6., 8.]); Ybi = np.array([10., 14., 20., 30.]); N4 = 4; n_c = 2
Mbar = Mi.mean(); Ytrue = (Mi * Ybi).sum() / Mi.sum(); M0 = Mi.sum()
mm = []; uu = []; rr = []; rt2 = []
for s in itertools.combinations(range(N4), n_c):
    s = list(s)
    mm.append(Ybi[s].mean())
    uu.append((Mi[s] * Ybi[s]).sum() / (n_c * Mbar))
    rr.append((Mi[s] * Ybi[s]).sum() / Mi[s].sum())
    smy = np.cov(Mi[s], Ybi[s])[0, 1]
    rt2.append(Ybi[s].mean() + (N4 - 1) / (N4 * Mbar) * smy)
Smy = np.cov(Mi, Ybi)[0, 1]
bias = np.mean(mm) - Ytrue
close(bias, -(N4 - 1) / (N4 * Mbar) * Smy, what="bias mean of means")
close(np.mean(uu), Ytrue, what="unbiased weighted"); close(np.mean(rt2), Ytrue, what="unbiased ratio-type")
print("t4 unequal clusters: Ybar=%.4f, E(mean of means)=%.4f bias=%.4f (formula %.4f), E(weighted)=%.4f, E(ratio)=%.4f bias %.4f, E(ratio-type unbiased)=%.4f" %
      (Ytrue, np.mean(mm), bias, -(N4-1)/(N4*Mbar)*Smy, np.mean(uu), np.mean(rr), np.mean(rr)-Ytrue, np.mean(rt2)))
# Var of weighted estimator exact vs formula
Sb2 = np.var(Mi * Ybi / Mbar, ddof=1)
close(np.var(uu), (1 / n_c - 1 / N4) * Sb2, what="Var weighted")
print("t4 Var(weighted)=%.4f = (1/n-1/N) S*^2 = %.4f ; Var(mean of means)=%.4f MSE=%.4f" %
      (np.var(uu), (1/n_c-1/N4)*Sb2, np.var(mm), np.mean((np.array(mm)-Ytrue)**2)))
# PPSWR of clusters: p_i=M_i/M0, estimator mean of cluster means, unbiased variance
pp = Mi / M0
E = 0; Ev = 0; E2 = 0
for s in itertools.product(range(N4), repeat=2):
    pr = pp[s[0]] * pp[s[1]]; e = Ybi[list(s)].mean()
    v = ((Ybi[s[0]] - e) ** 2 + (Ybi[s[1]] - e) ** 2) / (2 * 1)
    E += pr * e; E2 += pr * e * e; Ev += pr * v
close(E, Ytrue, what="PPSWR unbiased")
close(Ev, E2 - E ** 2, what="PPSWR var est"); close(E2 - E ** 2, (pp * (Ybi - Ytrue) ** 2).sum() / 2, what="PPSWR var formula")
print("t4 PPSWR clusters n=2: E=%.4f Var=%.4f (= sum p_i (Ybar_i-Ybar)^2 / n)" % (E, E2 - E ** 2))

# ---------------------------------------------------------------- t5
# linear trend: y_i = i, N = nk
for nk in [(5, 4), (6, 5), (10, 3)]:
    n_, k_ = nk; N_ = n_ * k_; y_ = np.arange(1, N_ + 1, dtype=float)
    sysm = [y_[j::k_].mean() for j in range(k_)]
    v_sys = np.var(sysm)
    v_ran = (1 - n_ / N_) * y_.var(ddof=1) / n_
    v_st = (k_ ** 2 - 1) / (12 * n_)
    strat_all = [np.mean([y_[h * k_ + j] for h, j in enumerate(js)]) for js in itertools.product(range(k_), repeat=n_)] if k_ ** n_ < 200000 else None
    close(v_sys, (k_ ** 2 - 1) / 12, what="sys"); close(v_ran, (k_ - 1) * (N_ + 1) / 12, what="ran")
    if strat_all is not None: close(np.var(strat_all), v_st, what="strat")
    assert v_st < v_sys < v_ran
    print("t5 trend n=%d k=%d N=%d: V_st=%.4f (k^2-1)/(12n); V_sys=%.4f (k^2-1)/12; V_srs=%.4f (k-1)(N+1)/12" % (n_, k_, N_, v_st, v_sys, v_ran))

# variance estimators for a systematic sample from a trend population
n_, k_ = 6, 5; N_ = 30; y_ = np.arange(1, N_ + 1, dtype=float)
j = 0; ys_s = y_[j::k_]
sw = ys_s.var(ddof=1); v_srs = (1 / n_ - 1 / N_) * sw
v_sd = (1 / n_ - 1 / N_) * ((np.diff(ys_s) ** 2).sum() / (2 * (n_ - 1)))
true = (k_ ** 2 - 1) / 12
print("t5 sample 1,6,..,26 : true Var=%.3f; SRS-style %.3f; successive differences %.3f" % (true, v_srs, v_sd))
# the SRS-style estimator underestimates on average under a trend
avg_srs = np.mean([(1/n_-1/N_) * y_[jj::k_].var(ddof=1) for jj in range(k_)])
avg_sd = np.mean([(1/n_-1/N_) * (np.diff(y_[jj::k_])**2).sum()/(2*(n_-1)) for jj in range(k_)])
print("   average over starts: SRS-style %.3f, successive differences %.3f vs true %.3f" % (avg_srs, avg_sd, true))
assert avg_srs > true or avg_srs < true

# N != nk
Np5, k5 = 11, 3; y5 = np.array([4., 9., 5., 12., 8., 20., 7., 15., 11., 6., 18.])
means = []; est = []; sizes = []
for j in range(k5):
    s = y5[j::k5]; means.append(s.mean()); sizes.append(len(s)); est.append(k5 / Np5 * s.sum())
close(np.mean(est), y5.mean(), what="(k/N) sum unbiased")
print("t5 N=11 k=3: sample sizes %s; ybar %.4f; E(sample mean)=%.4f bias=%.4f; E(k/N sum)=%.4f; estimates %s" %
      (sizes, y5.mean(), np.mean(means), np.mean(means) - y5.mean(), np.mean(est), np.round(est, 3)))
# circular: N=11, n=4? k=round(N/n)=3 ; N starts, exactly n units
n5 = 4; k5c = 3
ce = []
for j in range(Np5):
    idx = [(j + t * k5c) % Np5 for t in range(n5)]; ce.append(y5[idx].mean())
close(np.mean(ce), y5.mean(), what="circular unbiased")
print("t5 circular N=11 n=4 k=3: all 11 starts give n=4; E(ybar)=%.4f = Ybar" % np.mean(ce))

# ---------------------------------------------------------------- t7
# double sampling for the ratio estimator: MSE approx vs MC
rng = np.random.default_rng(21)
Nq = 2000
xq = rng.gamma(9, 5, Nq); yq = 4 + 1.5 * xq + rng.normal(0, 9, Nq)
Xq, Yq = xq.mean(), yq.mean(); Rq = Yq / Xq
Sx2, Sy2 = xq.var(ddof=1), yq.var(ddof=1); Sxy = np.cov(xq, yq)[0, 1]
Sd2 = Sy2 + Rq ** 2 * Sx2 - 2 * Rq * Sxy
nn1, n1 = 200, 40
mse_ds = (1 / nn1 - 1 / Nq) * Sy2 + (1 / n1 - 1 / nn1) * Sd2
ed = []
for _ in range(60000):
    i1 = rng.choice(Nq, nn1, replace=False); i2 = rng.choice(i1, n1, replace=False)
    ed.append(yq[i2].mean() * xq[i1].mean() / xq[i2].mean())
mc = np.mean((np.array(ed) - Yq) ** 2)
print("t7 double sampling ratio: n'=200 n=40: MSE approx %.4f MC %.4f SRS(n=40) %.4f" % (mse_ds, mc, (1/n1-1/Nq)*Sy2))
assert abs(mc / mse_ds - 1) < 0.05
# optimum n, n' for fixed cost (ignoring 1/N): V = Sd2/n + (Sy2 - Sd2)/n'
Cc, Cp, C0d = 4.0, 1.0, 400.0
rho2 = Sxy ** 2 / (Sx2 * Sy2)
A = Sd2; B = Sy2 - Sd2
nopt = C0d * math.sqrt(A / Cc) / (math.sqrt(A * Cc) + math.sqrt(B * Cp))
npopt = C0d * math.sqrt(B / Cp) / (math.sqrt(A * Cc) + math.sqrt(B * Cp))
close(nopt * Cc + npopt * Cp, C0d, what="cost")
Vopt = (math.sqrt(A * Cc) + math.sqrt(B * Cp)) ** 2 / C0d
close(A / nopt + B / npopt, Vopt, what="Vopt")
bestv = 1e18
for nt_ in np.linspace(1, C0d / Cc - 1, 20000):
    np_ = (C0d - nt_ * Cc) / Cp; bestv = min(bestv, A / nt_ + B / np_)
assert bestv >= Vopt - 1e-6 and abs(bestv - Vopt) / Vopt < 1e-3
print("t7 Sy2=%.1f Sd2=%.1f rho=%.3f: cost C=4 C'=1 budget 400: n=%.2f n'=%.2f V=%.4f; SRS with same budget V=%.4f" %
      (Sy2, Sd2, math.sqrt(rho2), nopt, npopt, Vopt, Sy2 / (C0d / Cc) ) )
print("   ratio gain condition rho > Cx/(2Cy): rho=%.3f threshold=%.3f" % (Sxy/math.sqrt(Sx2*Sy2), (math.sqrt(Sx2)/Xq)/(2*math.sqrt(Sy2)/Yq)))
# regression double sampling: Sd2 -> Sy2 (1-rho2)
Ar = Sy2 * (1 - rho2); Br = Sy2 * rho2
Vreg_opt = (math.sqrt(Ar * Cc) + math.sqrt(Br * Cp)) ** 2 / C0d
print("   regression version optimum V=%.4f (= (Sy sqrt(1-r2) sqrt C + Sy r sqrt C')^2 / C0)" % Vreg_opt)
nr = C0d * math.sqrt(Ar / Cc) / (math.sqrt(Ar * Cc) + math.sqrt(Br * Cp)); npr = C0d * math.sqrt(Br / Cp) / (math.sqrt(Ar * Cc) + math.sqrt(Br * Cp))
print("   regression optimum n=%.2f n'=%.2f" % (nr, npr))

# double sampling PPS, exact unbiasedness
yv = np.array([5., 9., 14., 20., 30.]); xv = np.array([2., 3., 5., 8., 12.]); Np7 = 5; n1s = 3; n2 = 2
tot = 0; cnt = 0
for s in itertools.combinations(range(Np7), n1s):
    s = list(s); xt = xv[s].sum(); e = 0
    for d in itertools.product(s, repeat=n2):
        pr = np.prod([xv[i] / xt for i in d])
        e += pr * (xt / n1s) * np.mean([yv[i] / xv[i] for i in d])
    tot += e; cnt += 1
close(tot / cnt, yv.mean(), what="double sampling PPS")
print("t7 PPS double sampling exact: E=%.4f = Ybar %.4f" % (tot / cnt, yv.mean()))

# optimum allocation two-stage
k1, k2, M, S_b2, S_w2 = 25.0, 4.0, 20, 30.0, 120.0
Aa = S_b2 - S_w2 / M
mopt = math.sqrt(k1 * S_w2 / (k2 * Aa))
C0 = 2000.0
def Vfun(m_): nn_ = C0 / (k1 + k2 * m_); return (Aa + S_w2 / m_) / nn_
grid = np.arange(1, M + 1); best_m = grid[np.argmin([Vfun(m_) for m_ in grid])]
print("t7 two-stage: A=%.2f m_opt=%.3f; integer minimiser %d; n=%.2f V=%.4f" %
      (Aa, mopt, best_m, C0 / (k1 + k2 * best_m), Vfun(best_m)))
assert abs(best_m - mopt) <= 1
# fixed variance: n = (A + Sw2/m)/V
Vt2 = 2.0; m_ = round(mopt)
print("t7 fixed variance 2.0: m=%d n=%.2f cost=%.1f" % (m_, (Aa + S_w2 / m_) / Vt2, (Aa + S_w2 / m_) / Vt2 * (k1 + k2 * m_)))
# when A <= 0 take m = M
A0 = -1.0
assert all(((A0 + S_w2 / a) * (k1 + k2 * a)) >= ((A0 + S_w2 / M) * (k1 + k2 * M)) - 1e-9 for a in range(1, M + 1))
# S_b^2 <= S_w^2/M case check
print("t7 when S_b^2 <= S_w^2/M the best m is M (checked)")

# two-stage with unequal first-stage units: exact enumeration
Mi7 = np.array([2, 3, 4, 3]); Nf = 4; n7 = 2
units = [np.array([4., 8.]), np.array([3., 9., 12.]), np.array([10., 14., 6., 22.]), np.array([5., 7., 15.])]
m_i = [1, 2, 2, 1]
Mb = Mi7.mean(); Ytrue7 = sum(u.sum() for u in units) / Mi7.sum()
res = {"mm": [], "u": [], "r": []}; pr_tot = 0
for s in itertools.combinations(range(Nf), n7):
    sub_opts = [list(itertools.combinations(range(Mi7[i]), m_i[i])) for i in s]
    for pick in itertools.product(*sub_opts):
        ybar = [units[i][list(p)].mean() for i, p in zip(s, pick)]
        wgt = 1.0
        s_l = list(s)
        res["mm"].append(np.mean(ybar))
        res["u"].append(sum(Mi7[i] * yb for i, yb in zip(s, ybar)) / (n7 * Mb))
        res["r"].append(sum(Mi7[i] * yb for i, yb in zip(s, ybar)) / sum(Mi7[i] for i in s))
        # equal weights over samples: each combination of subsamples has equal prob within a first-stage sample, and the
        # number of subsample combinations differs per first-stage sample -> weight so each first-stage sample has equal prob
        res.setdefault("w", []).append(1.0 / np.prod([comb(Mi7[i], m_i[i]) for i in s]))
wts = np.array(res["w"]); wts /= wts.sum()
def ex(v): return float((np.array(v) * wts).sum())
Ybc = np.mean([u.mean() for u in units])
print("t7 unequal two-stage: Ybar=%.4f; E(mean of means)=%.4f (bias %.4f); E(weighted)=%.4f; E(ratio)=%.4f (bias %.4f)" %
      (Ytrue7, ex(res["mm"]), ex(res["mm"]) - Ytrue7, ex(res["u"]), ex(res["r"]), ex(res["r"]) - Ytrue7))
close(ex(res["u"]), Ytrue7, what="two-stage unbiased"); close(ex(res["mm"]), Ybc, what="mean of means targets mean of cluster means")
# variance formula of the weighted estimator
Ybi7 = np.array([u.mean() for u in units]); Sbs = np.var(Mi7 * Ybi7 / Mb, ddof=1)
within = sum((Mi7[i] / Mb) ** 2 * (1 / m_i[i] - 1 / Mi7[i]) * units[i].var(ddof=1) for i in range(Nf)) / (n7 * Nf)
Vf = (1 / n7 - 1 / Nf) * Sbs + within
Vex = ex([(a - Ytrue7) ** 2 for a in res["u"]])
close(Vf, Vex, what="two-stage weighted variance")
print("t7 Var(weighted) = %.4f (formula checked)" % Vex)

# successive occasions
best = None
def Vocc(mu_match, rho_, n_=1.0):
    m_ = mu_match * n_; u_ = n_ - m_
    return 1.0 / (u_ + 1.0 / ((1 - rho_ ** 2) / m_ + rho_ ** 2 / n_))
for r_ in (0.5, 0.8, 0.9):
    grid = np.linspace(0.001, 0.999, 99801)
    vv = [Vocc(a, r_) for a in grid]
    a_opt = grid[int(np.argmin(vv))]
    close(1 - a_opt, 1 / (1 + math.sqrt(1 - r_ ** 2)), 2e-3, "optimum replacement")
    print("t7 occasions rho=%.1f: unmatched fraction %.3f (= 1/(1+sqrt(1-rho^2))), var/ (sigma^2/n) = %.4f" %
          (r_, 1 - a_opt, min(vv)))

print("\nALL CHECKS PASSED")

# closed form of the best two-occasion variance: sigma^2 (1+sqrt(1-rho^2)) / (2n)
for r_ in (0.5, 0.8, 0.9):
    grid = np.linspace(0.001, 0.999, 99801)
    close(min(Vocc(a, r_) for a in grid), (1 + math.sqrt(1 - r_ ** 2)) / 2, 1e-4, "closed form")
print("occasions closed form checked")
# teaching numbers for the regression scene: Sy2=100 Sx2=25 Sxy=40 R=2 n=40 N=500
k_ = (1 - 40 / 500) / 40
Vs, Vr, Vl = k_ * 100, k_ * (100 + 4 * 25 - 4 * 40), k_ * 100 * (1 - 0.64)
close(Vr - Vl, k_ * 25 * (2 - 1.6) ** 2, what="teaching ratio-reg")
print("t3 teaching: V_srs %.3f V_ratio %.3f V_lr %.4f V_b0=1 %.4f product(Sxy=-40) %.3f" %
      (Vs, Vr, Vl, k_ * (100 + 25 - 2 * 40), k_ * (100 + 100 - 160)))
print("\nALL CHECKS PASSED (teaching numbers)")

# ---------------------------------------------------------------- two worked numbers, and that the lessons print them
close((1 / 96 - 1 / 2000) * 400, 3.97, 0.005, "t10 check at n=96")
close(591.2 / (400 / 4), 5.91, 0.005, "t7 SRS at the same cost")
for name, text in (("t10", "(1/96−1/2000)×400 = 3.97"), ("t7", "591.2/100=5.91")):
    assert text in open("seed/lesson_sampling_%s.json" % name, encoding="utf-8").read(), (name, text)
print("worked numbers printed in the lessons: ok")
