# Visuals wishlist

Ideas the visual pass wanted to draw but no kind in `docs/VISUALS.md` could express. Each becomes a
core-change PR (a new kind in `src/33-visuals.js`, or a new explore visualisation in `src/30-viz.js`) once
two or more lessons ask for it.

| Idea | Lesson and paragraph | Why the existing kinds fall short |
|---|---|---|
| Live sampling: draw fresh samples and watch a statistic's histogram build up | any CLT / sampling-distribution paragraph | `chart` frames are precomputed; a live draw needs code |
| Draggable point on a curve that updates a readout (a test statistic, a quantile) | hypothesis-testing lessons | the explore viz sliders cover parameters, not a dragged point |
| State-transition diagram with cycles and self-loops (nodes, arrows both ways, loops, labelled by probability or rate) | stochastic-t1 s2/s3 (transition matrix as a diagram), t4 s0 "Read the transition graph" and s2 (communicating classes), t7 s1/s4 (birth–death and M/M/1 rate diagram) | `flow` draws edges only downward, so a back edge or self-loop is rejected; a Markov chain's graph cannot be drawn without faking it |

**Done since this list began.** Curves with their own x values, filled regions and equal axes; state diagrams with cycles and self-loops (`states`, asked for by the stochastic pass) (asked for by the
maths pass: level curves of a quadratic form, the Lagrange tangency, regions of integration). See "a curve or
region" in `docs/VISUALS.md`. Still missing: a true 3D surface; slices and level curves stand in for it.

