# -*- coding: utf-8 -*-
"""Shared helpers for visuals_mv<N>.py (multivariate module): plane pictures built from computed numbers."""
import sys
import numpy as np
sys.path.insert(0, "tools")
from visuals_lib import *

def ellipse(mean, cov, c=1.0, n=120):
    """Closed contour {x: (x-mean)' cov^-1 (x-mean) = c^2}, as (xs, ys)."""
    L = np.linalg.cholesky(np.asarray(cov, float))
    t = np.linspace(0, 2 * np.pi, n + 1)
    p = np.asarray(mean, float)[:, None] + c * L @ np.vstack([np.cos(t), np.sin(t)])
    return p[0], p[1]

def cross(center, d1, d2):
    """One polyline drawing two axes through center: d1 both ways, then d2 both ways (d1, d2 are half-vectors)."""
    c = np.asarray(center, float); d1 = np.asarray(d1, float); d2 = np.asarray(d2, float)
    pts = [c - d1, c + d1, c, c + d2, c - d2]
    return [p[0] for p in pts], [p[1] for p in pts]

def exact_sample(mean, cov, n, seed=1):
    """n points whose sample mean and (n-1)-divisor sample covariance equal mean and cov exactly."""
    rng = np.random.default_rng(seed)
    p = len(mean)
    Z = rng.standard_normal((n, p)); Z -= Z.mean(0)
    Z = Z @ np.linalg.inv(np.linalg.cholesky(np.cov(Z.T))).T
    return np.asarray(mean, float) + Z @ np.linalg.cholesky(np.asarray(cov, float)).T

def lines(label, xy, style="main", fill=False):
    return series(label, xy[1], style, x=xy[0], fill=fill)

def inside(vals, lo, hi):
    return min(np.min(v) for v in vals) >= lo and max(np.max(v) for v in vals) <= hi
