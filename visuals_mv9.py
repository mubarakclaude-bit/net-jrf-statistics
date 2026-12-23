# -*- coding: utf-8 -*-
"""Visuals for multivariate-t9 (factor and cluster analysis), seed/lesson_multivariate_t9.json."""
from visuals_mv_common import *
from scipy.cluster.hierarchy import linkage, fcluster
from scipy.cluster.vq import kmeans2
SEED = "seed/lesson_multivariate_t9.json"
VIS = {}

# s5 blocks[1]: rotation of the guided loadings. Communalities do not change; the pattern gets simple.
L = np.array([[.82, .10], [.76, .18], [.08, .79]])
rot = lambda a: np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
circ = ellipse([0, 0], np.eye(2), 1); axes = cross([0, 0], [1, 0], [0, 1])
h2 = (L ** 2).sum(1); frames = []
for deg in (-40, -30, -20, -10, 0):
    Lr = L @ rot(np.deg2rad(deg)); assert np.allclose((Lr ** 2).sum(1), h2) and np.abs(Lr).max() < 1
    px = [Lr[0, 0], 0, Lr[1, 0], 0, Lr[2, 0]]; py = [Lr[0, 1], 0, Lr[1, 1], 0, Lr[2, 1]]
    hi = lambda r: "(%.2f, %.2f)" % tuple(r)
    frames.append(frame("rotated by %d°" % deg if deg else "final loadings", [circ[1], axes[1], py], xs=[circ[0], axes[0], px],
        note="A %s, B %s, C %s. Communalities stay %.2f, %.2f, %.2f." % (hi(Lr[0]), hi(Lr[1]), hi(Lr[2]), *h2)))
assert np.all(np.abs(L[:2, 0]) > .7) and abs(L[2, 1]) > .7 and np.all(h2 < 1)
f0 = frames[0]["series"]
VIS["s5"] = [chart("mv-rotation", "line", "Rotation changes the axes, not the communalities",
    "Animated plane picture: a unit circle, two perpendicular factor axes, and a path from the origin out to the loadings of variables A, B and C "
    "(A and B first, C last). As the axes are rotated the points move round the circle; at the final angle A and B lie near the first axis and C near the second.",
    None, [series("unit circle (communality 1)", f0[0]["y"], x=f0[0]["x"]), series("factor axes", f0[1]["y"], "alt", x=f0[1]["x"]),
           series("path through A, B, C (each from the origin)", f0[2]["y"], "aux", x=f0[2]["x"])],
    at=1, equal=True, xmin=-1.2, xmax=1.2, ymin=-1.2, ymax=1.2, xlab="factor 1 loading", ylab="factor 2 loading", frames=frames, ms=1300,
    caption="Press play. Each variable's distance from the origin, the root of its communality, never changes under rotation. What changes is how close each point sits to an axis: the last frame is the simple pattern A, B on factor 1 and C on factor 2.")]

# s7 blocks[1..2]: single versus complete linkage on a chain and a small group
P = np.array([[i, 0.] for i in range(8)] + [[9., .3], [9.4, -.3], [9.2, 0.]])
sl, cl = fcluster(linkage(P, "single"), 2, "maxclust"), fcluster(linkage(P, "complete"), 2, "maxclust")
grpS = [set(np.where(sl == k)[0]) for k in (1, 2)]; grpC = [set(np.where(cl == k)[0]) for k in (1, 2)]
assert {frozenset(g) for g in grpS} == {frozenset(range(8)), frozenset(range(8, 11))}        # single: chain | small group
assert {frozenset(g) for g in grpC} == {frozenset(range(4)), frozenset(range(4, 11))}        # complete: cuts the chain in half
def parts(lab):
    a = np.where(lab == lab[0])[0]; b = np.where(lab != lab[0])[0]; return a, b
frames = []
for name, lab, note in (("single linkage", sl, "Single linkage keeps the chain whole and splits off the three close points, because the chain's gaps (1) are smaller than the gap to them (about 2)."),
                        ("complete linkage", cl, "Complete linkage cuts the chain in half: it merges clusters whose worst pair is closest, so it avoids one long cluster.")):
    a, b = parts(lab); frames.append(frame(name, [P[a, 1], P[b, 1]], xs=[P[a, 0], P[b, 0]], note=note))
gap = min(np.linalg.norm(P[7] - P[j]) for j in (8, 9, 10)); assert 1.9 < gap < 2.1
f0 = frames[0]["series"]
VIS["s7"] = [chart("mv-linkage", "scatter", "The same 11 points, two linkage rules, two different groupings",
    "Animated scatter of 11 points: a row of eight evenly spaced points and a small group of three to the right. Under single linkage the "
    "two clusters are the row and the small group. Under complete linkage the row is cut in half.",
    None, [series("cluster 1", f0[0]["y"], x=f0[0]["x"]), series("cluster 2", f0[1]["y"], "alt", x=f0[1]["x"])],
    at=2, equal=True, xmin=-1, xmax=11, ymin=-3, ymax=3, xlab="x₁", ylab="x₂", frames=frames, ms=2200,
    caption="Press play. Single linkage looks only at the nearest pair, so it follows chains. Complete linkage looks at the farthest pair, so it prefers compact groups.")]

# s9 blocks[1]: Lloyd's algorithm, two clusters, bad start
rng = np.random.default_rng(4)
Xk = np.vstack([rng.normal(0, .8, (12, 2)) + [-3, 0], rng.normal(0, .8, (12, 2)) + [3, 0]])
c = np.array([[-4., 1.], [-2., -1.]]); frames = []; wss_prev = np.inf; it = 0
while True:
    lab = np.argmin(((Xk[:, None] - c[None]) ** 2).sum(2), 1); assert len(set(lab)) == 2
    wss = sum(((Xk[lab == j] - c[j]) ** 2).sum() for j in (0, 1)); assert wss <= wss_prev + 1e-9
    frames.append(frame("step %d" % it, [Xk[lab == 0, 1], Xk[lab == 1, 1], c[:, 1]], xs=[Xk[lab == 0, 0], Xk[lab == 1, 0], c[:, 0]],
        note="Assign each point to the nearest centre: within-cluster sum of squares %.1f. Centres at (%.1f, %.1f) and (%.1f, %.1f)." % (wss, *c.ravel())))
    new = np.array([Xk[lab == j].mean(0) for j in (0, 1)])
    if np.allclose(new, c) or it > 7: break
    c, wss_prev, it = new, wss, it + 1
assert np.allclose(new, c) and len(frames) <= 8 and frames[-1]["label"] != frames[0]["label"]
assert np.abs(Xk).max() < 6 and np.abs(c).max() < 6
f0 = frames[0]["series"]
VIS["s9"] = [chart("mv-kmeans", "scatter", "k-means: assign, re-centre, repeat",
    "Animated scatter of 24 points in two groups, with two cluster centres that start badly placed on the left. Each step reassigns points to the nearest centre and "
    "moves each centre to the mean of its points, until the centres sit in the middle of the two groups and nothing changes.",
    None, [series("cluster 1", f0[0]["y"], x=f0[0]["x"]), series("cluster 2", f0[1]["y"], "alt", x=f0[1]["x"]), series("centres", f0[2]["y"], "aux", x=f0[2]["x"])],
    at=1, equal=True, xmin=-6, xmax=6, ymin=-4, ymax=4, xlab="x₁", ylab="x₂", frames=frames, ms=1800,
    caption="Press play. The sum of squares never rises from one step to the next, and the process stops when assignments no longer change. "
            "A different start can end somewhere else, which is why results depend on the initial centres.")]

# s9 blocks[3]: elbow plot, three true groups
rng = np.random.default_rng(8)
Xe = np.vstack([rng.normal(0, .7, (20, 2)) + m for m in ([0, 0], [5, 0], [2.5, 4.5])])
def best_wss(k):
    b = np.inf
    for s in range(30):
        cen, lab = kmeans2(Xe, k, minit="++", seed=s, iter=50)
        b = min(b, sum(((Xe[lab == j] - Xe[lab == j].mean(0)) ** 2).sum() for j in set(lab)))
    return b
ks = list(range(1, 9)); wss = [best_wss(k) for k in ks]
assert all(wss[i] > wss[i + 1] for i in range(7))
drop = [wss[i] - wss[i + 1] for i in range(7)]; assert drop[1] > 3 * drop[2]                # big drops to k = 3, small after
VIS["s9"].append(chart("mv-elbow", "line", "An elbow plot: WSS against k",
    "Curve of the within-cluster sum of squares for k from 1 to 8 on data with three groups. It falls steeply to k = 3, from about %.0f to %.0f, "
    "and then flattens." % (wss[0], wss[2]),
    ks, [series("within-cluster sum of squares", wss)], at=3, xlab="k", ylab="WSS", ymin=0, marks=[{"x": 3, "label": "elbow, k = 3"}],
    caption="WSS always falls as k grows, so the lowest value is not the goal. The bend where extra clusters stop paying (k = 3 here) is a hint, not a rule."))
write(SEED, VIS, "1.1", "visuals added: factor rotation, linkage comparison, k-means steps, elbow plot; every number computed in visuals_mv9.py")
