#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Exact time-series helpers shared by the visuals_ts*.py scripts (Fractions throughout, so every
asserted claim is exact). Minus convention for MA: y_t = e_t - theta e_{t-1}."""
import sys
from fractions import Fraction as F
sys.path.insert(0, "tools")
from visuals_lib import _base


def ar_acf(phi, K):
    """rho_0..rho_K of a stationary AR(1) or AR(2), exact."""
    phi = [F(p) for p in phi]
    if len(phi) == 1:
        return [phi[0] ** k for k in range(K + 1)]
    p1, p2 = phi
    rho = [F(1), p1 / (1 - p2)]
    for k in range(2, K + 1):
        rho.append(p1 * rho[k - 1] + p2 * rho[k - 2])
    return rho[:K + 1]


def ma1_acf(theta, K):
    t = F(theta)
    return [F(1), -t / (1 + t * t)] + [F(0)] * (K - 1)


def arma11_acf(phi, theta, K):
    p, t = F(phi), F(theta)
    r1 = (p - t) * (1 - p * t) / (1 + t * t - 2 * p * t)
    rho = [F(1), r1]
    for k in range(2, K + 1):
        rho.append(p * rho[-1])
    return rho[:K + 1]


def pacf_dl(rho, K):
    """Durbin-Levinson: phi_11..phi_KK from rho_0..rho_K, exact."""
    out, prev = [], []
    for k in range(1, K + 1):
        if k == 1:
            kk = rho[1]
            cur = [kk]
        else:
            num = rho[k] - sum(prev[j] * rho[k - 1 - j] for j in range(k - 1))
            den = 1 - sum(prev[j] * rho[j + 1] for j in range(k - 1))
            kk = num / den
            cur = [prev[j] - kk * prev[k - 2 - j] for j in range(k - 1)] + [kk]
        out.append(kk)
        prev = cur
    return out


def psi_arma(phi, theta, J):
    """MA(inf) weights psi_0..psi_J of ARMA(p,q), minus convention for theta (lists)."""
    phi = [F(x) for x in phi]
    th = [F(x) for x in theta]
    psi = []
    for j in range(J + 1):
        v = F(1) if j == 0 else (-th[j - 1] if j - 1 < len(th) else F(0))
        for i, p in enumerate(phi):
            if j - 1 - i >= 0:
                v += p * psi[j - 1 - i]
        psi.append(v)
    return psi


def flow(vid, title, alt, nodes, edges, at=None, caption=None, note=None):
    d = {"nodes": [dict(id=a, r=r, c=c, label=l, kind=k) for a, r, c, l, k in nodes],
         "edges": [dict(**{"from": a, "to": b}, **({"label": l} if l else {})) for a, b, l in edges]}
    if note:
        d["note"] = note
    return _base(vid, "flow", title, alt, at, caption, d)
