# Visuals wishlist

Ideas the visual pass wanted to draw but no kind in `docs/VISUALS.md` could express. Each becomes a
core-change PR (a new kind in `src/33-visuals.js`, or a new explore visualisation in `src/30-viz.js`) once
two or more lessons ask for it.

| Idea | Lesson and paragraph | Why the existing kinds fall short |
|---|---|---|
| Live sampling: draw fresh samples and watch a statistic's histogram build up | any CLT / sampling-distribution paragraph | `chart` frames are precomputed; a live draw needs code |
| Draggable point on a curve that updates a readout (a test statistic, a quantile) | hypothesis-testing lessons | the explore viz sliders cover parameters, not a dragged point |
| Points and curves in one chart: a scatter with a fitted line, PC axes or a decision boundary drawn as true lines (scatter type draws only dots, so lines are faked as dense rows of dots) | multivariate-t2 s3 (residual scatter), t3 s1 (PCA axes), t6 s1, t9 s7/s9 | a chart has one `type`; a series cannot be a line while others are scatter |
| Dendrogram, and points coloured by cluster in one chart with a line boundary (max 3 series) | multivariate-t9 s7 (hierarchical clustering) | no tree-of-merges kind; linkage is shown as two grouped scatter frames |
| QDA boundary that is a hyperbola or has two branches | multivariate-t8 s6 | a series is one polyline; only star-shaped closed boundaries were drawn |

**Done since this list began.** Curves with their own x values, filled regions and equal axes (asked for by the
maths pass: level curves of a quadratic form, the Lagrange tangency, regions of integration). See "a curve or
region" in `docs/VISUALS.md`. Still missing: a true 3D surface; slices and level curves stand in for it.

