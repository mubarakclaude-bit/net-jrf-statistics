# Visuals wishlist

Ideas the visual pass wanted to draw but no kind in `docs/VISUALS.md` could express. Each becomes a
core-change PR (a new kind in `src/33-visuals.js`, or a new explore visualisation in `src/30-viz.js`) once
two or more lessons ask for it.

| Idea | Lesson and paragraph | Why the existing kinds fall short |
|---|---|---|
| Live sampling: draw fresh samples and watch a statistic's histogram build up | any CLT / sampling-distribution paragraph | `chart` frames are precomputed; a live draw needs code |
| Draggable point on a curve that updates a readout (a test statistic, a quantile) | hypothesis-testing lessons | the explore viz sliders cover parameters, not a dragged point |
| Repeated-sampling strip: 20 to 100 fresh intervals drawn as horizontal bars against the true parameter, with the misses highlighted | inference-t13, "What '95% confidence' means" (blocks[0]) | `chart` has no interval or segment series, and the draw must be fresh each time |
