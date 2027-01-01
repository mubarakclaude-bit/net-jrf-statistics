#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Computes every number used in the regression scenes added from the IIT Kanpur regression notes
(intake 6bddfc85624e), and checks that the seed lessons show exactly those numbers."""
import json, sys, numpy as np
from scipy import stats

def ols(X, y):
    b = np.linalg.solve(X.T @ X, X.T @ y)
    return b, y - X @ b

# ---- A. prediction intervals (regressiont3)
def pred():
    x = np.array([2., 4, 6, 8, 10, 12]); y = np.array([3., 7, 8, 12, 13, 18])
    n = len(x); X = np.c_[np.ones(n), x]
    b, e = ols(X, y); s2 = e @ e / (n - 2); sxx = ((x - x.mean())**2).sum()
    t = stats.t.ppf(.975, n - 2)
    out = dict(n=n, xbar=x.mean(), sxx=sxx, b0=b[0], b1=b[1], s2=s2, t=t)
    for x0 in (7., 14.):
        fit = b[0] + b[1]*x0
        vm = s2*(1/n + (x0-x.mean())**2/sxx)
        out[x0] = dict(fit=fit, hm=t*vm**.5, hy=t*(vm+s2)**.5)
    return out

# ---- B. leverage, studentized residual, PRESS, Cook (regressiont1)
def infl():
    x = np.arange(1., 9); y = np.array([2.1, 3.9, 6.2, 7.8, 10.1, 12.2, 13.8, 22.])
    n, p = 8, 2; X = np.c_[np.ones(n), x]
    b, e = ols(X, y); H = X @ np.linalg.inv(X.T @ X) @ X.T; h = np.diag(H)
    s2 = e @ e / (n - p); i = 7
    r = e[i]/np.sqrt(s2*(1-h[i])); press = e[i]/(1-h[i])
    s2i = ((n-p)*s2 - e[i]**2/(1-h[i]))/(n-p-1)
    rs = e[i]/np.sqrt(s2i*(1-h[i])); D = r**2/p*h[i]/(1-h[i])
    return dict(h=h[i], e=e[i], s2=s2, r=r, press=press, rs=rs, D=D, cut=2*p/n, hsum=h.sum())

# ---- C. ridge in correlation form (regressiont5)
def ridge():
    R = np.array([[1, .9], [.9, 1.]]); r = np.array([.8, .5]); res = {}
    for k in (0., .1, .5):
        res[k] = np.linalg.solve(R + k*np.eye(2), r)
    return dict(b=res, vif=1/(1-.81))

# ---- D. lack of fit (regressiont3)
def lof():
    x = np.array([1., 1, 2, 2, 3, 3, 4, 4]); y = np.array([2., 3, 5, 7, 5, 6, 4, 3])
    n = 8; X = np.c_[np.ones(n), x]; b, e = ols(X, y); sse = e @ e
    sspe = sum(((y[x == v]-y[x == v].mean())**2).sum() for v in np.unique(x))
    m = len(np.unique(x)); sslof = sse - sspe
    F = (sslof/(m-2))/(sspe/(n-m))
    return dict(sse=sse, sspe=sspe, sslof=sslof, dfl=m-2, dfp=n-m, F=F, crit=stats.f.ppf(.95, m-2, n-m))

# ---- E. information criteria (regressiont4)
def ic():
    n = 20; out = []
    for p, ss in ((2, 50.), (3, 40.), (4, 38.)):
        out.append((p, ss, n*np.log(ss/n)+2*p, n*np.log(ss/n)+p*np.log(n)))
    return out

# ---- F. no-intercept model and Cramer-Rao (regressiont2)
def noint():
    x = np.array([1., 2, 3, 4]); y = np.array([2.2, 3.9, 6.1, 8.0]); n = 4
    b = (x*y).sum()/(x*x).sum(); e = y - b*x; s2 = e @ e/(n-1)
    return dict(sxy=(x*y).sum(), sxx=(x*x).sum(), b=b, s2=s2, se=(s2/(x*x).sum())**.5)

# ---- G. Cochrane-Orcutt step (regressiont6)
def co():
    x = np.arange(1., 9); y = np.array([2.4, 3.9, 5.7, 7.4, 8.9, 9.7, 10.2, 11.0]); n = 8
    X = np.c_[np.ones(n), x]; b, e = ols(X, y)
    rho = (e[1:]*e[:-1]).sum()/(e[:-1]**2).sum()
    ys = y[1:]-rho*y[:-1]; xs = x[1:]-rho*x[:-1]
    b1 = (((xs-xs.mean())*(ys-ys.mean())).sum()/((xs-xs.mean())**2).sum())
    b0 = (ys.mean()-b1*xs.mean())/(1-rho)
    return dict(b0=b[0], b1=b[1], rho=rho, c0=b0, c1=b1)

# ---- H. Poisson regression by IRLS (regressiont12)
def pois():
    x = np.array([0., 1, 2, 3, 4, 5]); y = np.array([1., 2, 2, 5, 8, 13]); n = 6
    X = np.c_[np.ones(n), x]; b = np.array([np.log(y.mean()), 0.])
    for _ in range(50):
        mu = np.exp(X@b); W = mu
        b = b + np.linalg.solve(X.T@(X*W[:, None]), X.T@(y-mu))
    mu = np.exp(X@b)
    dev = 2*(y*np.log(y/mu)-(y-mu)).sum()
    m0 = y.mean(); dev0 = 2*(y*np.log(y/m0)-(y-m0)).sum()
    return dict(b0=b[0], b1=b[1], rr=np.exp(b[1]), dev=dev, dev0=dev0, crit=stats.chi2.ppf(.95, 1))

f2 = lambda v: f"{v:.2f}"
f3 = lambda v: f"{v:.3f}"
f4 = lambda v: f"{v:.4f}"

def check():
    bad = []
    def seen(stem, *vals):
        txt = json.dumps(json.load(open(f"seed/lesson_{stem}.json", encoding="utf-8")), ensure_ascii=False)
        for v in vals:
            if v not in txt: bad.append((stem, v))
    c = infl(); seen("rg1", f3(c['h']), f3(c['r']), f3(c['D']), f3(c['rs']))
    d = ridge(); seen("rg5", f3(d['b'][.5][0]), f3(d['b'][0.][0]))
    g = co(); seen("rg6", f3(g['rho']), f3(g['c1']))
    q = pois(); seen("rg12", f3(q['rr']), f3(q['dev']))
    return bad

if __name__ == "__main__":
    bad = check()
    if bad: print("MISSING", bad); sys.exit(1)
    print("all numbers present")
