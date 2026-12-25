# -*- coding: utf-8 -*-
"""Computes every figure used by the intake additions to designt2, designt3, designt4 and designt6."""
import itertools, json, sys
import numpy as np
from fractions import Fraction as F

R = {}

# ---- designt4: Fano plane BIBD (7,7,3,3,1), efficiency, symmetric, Bose, analysis ----
blocks = [(0,1,3),(1,2,4),(2,3,5),(3,4,6),(4,5,0),(5,6,1),(6,0,2)]
v = b = 7; r = k = 3; lam = 1
N = np.zeros((v, b), int)
for j, bl in enumerate(blocks):
    for i in bl: N[i, j] = 1
assert (N @ N.T == (r-lam)*np.eye(v, dtype=int) + lam).all()
assert b*k == v*r and lam*(v-1) == r*(k-1)
E = F(lam*v, r*k)
assert E == F(7, 9)
var_bibd = F(2*k, lam*v)          # in units of sigma^2
var_rbd = F(2, r)
assert var_rbd / var_bibd == E
assert round(np.linalg.det(N)**2) == r*k*(r-lam)**(v-1) == 576
# symmetric with v even needs k-lam square: (16,6,2)
assert 6-2 == 4
# resolvable (9,12,4,3,1): Bose b >= v + r - 1
assert 12 >= 9 + 4 - 1 and 12 == 9+4-1
R["t4_E"] = "7/9"; R["t4_error_df"] = b*k-b-v+1
assert R["t4_error_df"] == 8

y = np.array([[12,14,0],[0,0,0]])  # placeholder to keep structure
Y = {0:[10,12,15],1:[14,11,13],2:[16,12,18],3:[9,13,11],4:[15,17,14],5:[12,10,16],6:[18,14,13]}
yy = np.array([Y[j] for j in range(b)], float)       # block j observations in blocks order
T = np.zeros(v); B = yy.sum(1)
for j, bl in enumerate(blocks):
    for pos, i in enumerate(bl): T[i] += yy[j, pos]
Q = T - (N @ B)/k
tau = k*Q/(lam*v)
G = yy.sum(); CF = G**2/(b*k)
SST = (yy**2).sum() - CF
SSB = (B**2).sum()/k - CF
SSTa = k*(Q**2).sum()/(lam*v)
SSE = SST - SSB - SSTa
F_ = (SSTa/(v-1))/(SSE/R["t4_error_df"])
# cross-check by least squares (blocks first, then treatments)
X = []; yv = []
for j, bl in enumerate(blocks):
    for pos, i in enumerate(bl):
        row = np.zeros(b+v); row[j] = 1; row[b+i] = 1; X.append(row); yv.append(yy[j, pos])
X = np.array(X); yv = np.array(yv)
rss_full = ((yv - X @ np.linalg.lstsq(X, yv, rcond=None)[0])**2).sum()
assert abs(rss_full - SSE) < 1e-8, (rss_full, SSE)
R["t4"] = dict(G=G, B=B.tolist(), T=T.tolist(), Q=[round(x, 4) for x in Q], SST=round(SST,4), SSB=round(SSB,4),
               SSTa=round(SSTa,4), SSE=round(SSE,4), F=round(F_,3))

# ---- designt3: 2^3 half fraction ----
runs = list(itertools.product([-1, 1], repeat=3))
half = [x for x in runs if x[0]*x[1]*x[2] == 1]
comp = [x for x in runs if x[0]*x[1]*x[2] == -1]
names = lambda rs: ["".join(n for n, s in zip("abc", x) if s == 1) or "(1)" for x in rs]
R["t3_half"] = names(half); R["t3_comp"] = names(comp)
assert set(R["t3_half"]) == {"a", "b", "c", "abc"}
assert set(R["t3_comp"]) == {"(1)", "ab", "ac", "bc"}
A = np.array([x[0] for x in half]); Bc = np.array([x[1]*x[2] for x in half])
assert (A == Bc).all()                                  # A aliased with BC
# 2^(5-2): I=ABD=ACE, generalised interaction BCDE
def word_mul(a, c): return "".join(sorted(set(a) ^ set(c)))
g = word_mul("ABD", "ACE"); assert g == "BCDE"
res = min(len(w) for w in ["ABD", "ACE", g]); assert res == 3
assert len(word_mul("A", "ABD")) == 2                   # A = BD
# 2^(6-1) I=ABCDEF resolution VI
assert len("ABCDEF") == 6
# 2^(4-1) I=ABCD resolution IV: AB aliased with CD
assert word_mul("AB", "ABCD") == "CD"
R["t3_gen"] = g

# ---- designt2: 2x2 cross-over ----
# group AB (A in period 1, B in period 2), n1=6; group BA, n2=6.  rows: (y1, y2)
g1 = np.array([[20,26],[18,25],[23,27],[21,30],[19,24],[22,28]], float)   # AB
g2 = np.array([[27,21],[24,20],[29,25],[26,22],[25,19],[28,23]], float)   # BA
n1, n2 = len(g1), len(g2)
def two_t(a, c):
    sp = ((len(a)-1)*a.var(ddof=1) + (len(c)-1)*c.var(ddof=1))/(len(a)+len(c)-2)
    t = (a.mean()-c.mean())/np.sqrt(sp*(1/len(a)+1/len(c)))
    return t, sp
# carry-over: subject totals
tot_t, tot_sp = two_t(g1.sum(1), g2.sum(1))
# treatment (A - B): d = y_period1 - y_period2 ; group1 d estimates (A-B)+..., group2 -(A-B)
d1 = g1[:,0]-g1[:,1]; d2 = g2[:,0]-g2[:,1]
pe_t, pe_sp = two_t(d1, -d2)   # period effect: d1 and -d2 both estimate A - B, with +/- the period difference
# period effect: use sum-of-differences orientation (d1 + d2 means)
tr_t, tr_sp = two_t(d1, d2)    # treatment: d1 - d2 = 2(tauA - tauB)
df = n1+n2-2
from scipy import stats
R["t2"] = dict(sum1=g1.sum(1).mean(), sum2=g2.sum(1).mean(), carry_t=round(tot_t,3), carry_p=round(2*stats.t.sf(abs(tot_t), df),3),
               dmean1=d1.mean(), dmean2=d2.mean(), tau_hat=round((d1.mean()-d2.mean())/2,3),
               treat_t=round(tr_t,3), treat_p=float("%.2e"%(2*stats.t.sf(abs(tr_t), df))),
               period_t=round(pe_t,3), period_p=round(2*stats.t.sf(abs(pe_t), df),3), df=df)
# independent check with scipy
assert abs(stats.ttest_ind(g1.sum(1), g2.sum(1)).statistic - tot_t) < 1e-9
assert abs(stats.ttest_ind(d1, d2).statistic - tr_t) < 1e-9
# design matrix rank for parametrisation (mu,pi,tau,lambda): 4 obs (group x period), 4 parameters kept, 5 incl. intercept
Xc = np.array([[1,-1, 1, 0],   # AB period1: A, no carry
               [1, 1,-1, 1],   # AB period2: B, carry of A
               [1,-1,-1, 0],   # BA period1: B
               [1, 1, 1,-1]])  # BA period2: A, carry of B  (carry coded +/- with tau)
R["t2_rank"] = int(np.linalg.matrix_rank(Xc))
assert R["t2_rank"] == Xc.shape[1] == 4                  # full rank: all four parameters estimable
V = np.linalg.inv(Xc.T @ Xc)
assert abs(V[3,3] - 2*V[2,2]) < 1e-12 and abs(V[2,3]) > .1   # Var(lambda) = 2 Var(tau), correlated
assert abs(np.linalg.inv(Xc[:,:3].T @ Xc[:,:3])[2,2] - V[2,2]/2) < 1e-12   # dropping lambda halves Var(tau)
assert np.linalg.matrix_rank(np.c_[Xc, [1,1,-1,-1]]) == 4  # a sequence effect is a fifth column, not separable

# ---- designt6: df of split-plot (CRD) and strip-plot ----
t, rr, s = 4, 3, 3
df_sp = dict(W=t-1, E1=t*(rr-1), S=s-1, WS=(t-1)*(s-1), E2=t*(s-1)*(rr-1))
assert sum(df_sp.values()) == t*rr*s-1
R["t6_sp"] = df_sp
rep, a, bb = 3, 4, 3
df_st = dict(Rep=rep-1, A=a-1, EA=(rep-1)*(a-1), B=bb-1, EB=(rep-1)*(bb-1), AB=(a-1)*(bb-1), EAB=(rep-1)*(a-1)*(bb-1))
assert sum(df_st.values()) == rep*a*bb-1
R["t6_strip"] = df_st
# whole-plot contrast variance 2(s2^2 + s*s1^2)/(r s): with s1^2=4, s2^2=2, s=3, r=3
R["t6_wp_var"] = str(F(2*(2+3*4), 3*3))
R["t6_sp_var"] = str(F(2*2, 3*4))  # split-plot contrast between two split levels: 2 s2^2 /(r t)

json.dump(R, sys.stdout, indent=1, default=str)
print("\nOK")
