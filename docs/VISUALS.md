# The visual pass: making every lesson easier to see

A lesson that is only paragraphs makes the learner build every picture in their head. This pass goes through
each lesson, scene by scene and paragraph by paragraph, and adds the picture that teaches that paragraph
fastest: a chart, an animation, a step-by-step build, a probability tree, a formula taken apart, or a
side-by-side comparison. It keeps going, lesson after lesson, until the queue is empty, and then starts
again on whatever the queue shows as weakest.

Any assistant or person can run it. Claude runs it as the `lesson-visualizer` agent
(`.claude/agents/lesson-visualizer.md`), which follows this file.

## The loop: a module at a time

```sh
npm run visuals -- queue                  # 1. the top line's module; lessons with no visual pass come first
npm run visuals -- extract <topicId>      # 2. per lesson: the paragraphs a visual can sit beside, with `at` indices
python visuals_<stem>.py                  # 3. per lesson: compute every number, assert every claim, patch the seed
npm run visuals -- check --all            # 4. once for the module: validate and draw every visual, every frame
npm run lesson -- check <topicId>         #    and each lesson's full check
npm run build                             # 5. once: look at the new animations and trees in site/
```

Then the next module. **One commit and one PR per module** (Vercel allows 100 deployments a day; `AGENTS.md`,
"Pull requests"). A lesson already merged is changed by editing its seed JSON, which is exactly what
`visuals_<stem>.py` does through `tools/visuals_lib.py`: it rewrites only the `visuals` list of the scenes it
names, bumps `version`, and prepends one line to `provenance`. Re-running it is safe.

A picture whose id starts with `line-` comes from `visuals_line.py`. That script holds one picture for each section that had only text, for many
lessons at once, and touches no other picture. Correct such a picture there. A lesson's text may have been corrected in the seed
after its own script was written: before running an old `visuals_<stem>.py`, compare what it writes with `git diff`.

## Spending as little as possible

The pass touches 130 lessons, so its cost per lesson matters more than any single choice.

- **Read `extract`, never the seed JSON.** A seed is mostly question pool, revision sheet and provenance;
  `extract` is about a third of it and holds everything a visual needs. `audit` is optional (a one-line-per-
  paragraph map) when a lesson is long.
- **Build each script on `tools/visuals_lib.py`.** The helpers (`chart`, `frame`, `steps`, `tree`, `anatomy`,
  `compare`, `write`) keep a lesson's script to its own numbers and words. `visuals_t1.py` is the pattern; read it
  once per run, not per lesson.
- **Batch every check.** Write all the module's scripts, then run `check --all` and the lesson checks once. Build
  once. Fix failures together.
- **Look selectively.** The headless check already catches NaN, missing fields, wrong lengths, out-of-range
  placement and drawing errors. Screenshot only new animations and trees, once per module.
- **No deploys, no CI churn.** Nothing is pushed until the module is complete; then one commit, one push. Branch
  pushes create no Vercel deployment; only the merge to `main` does, once per module.
- **No model calls at run time.** Every visual is static data drawn by the app; learners viewing them cost
  nothing.
- Claude runs the agent on Sonnet (`model:` in `.claude/agents/lesson-visualizer.md`); the scripts' asserts are
  what guard correctness, so a cheaper model is safe for the bulk work. Change it there if quality slips.

## Deciding what to draw

Read the paragraph and ask what the learner has to *imagine* to follow it. Draw that.

| The paragraph is about | Draw | Kind |
|---|---|---|
| a quantity that depends on another (a density, a power function, a likelihood, a bias against n) | the curve, with the point the text talks about marked | `chart` line or area |
| what happens **as something changes** (n grows, a parameter moves, a prior is updated, a test's size shrinks) | the change itself, played | `chart` with `frames` |
| a discrete distribution, counts, a table of probabilities | bars | `chart` bar, `xlabels` for categories |
| data, residuals, a fitted line | the points | `chart` scatter (with a line series for the fit) |
| a procedure: a test, an algorithm, a derivation the learner must reproduce | one move at a time, revealed on demand | `steps` |
| conditioning, Bayes, total probability, draws without replacement, sequential trials | the tree, with branch probabilities and leaf products | `tree` |
| a formula whose pieces each mean something | the formula with each piece labelled | `anatomy` |
| two or three things that are easily confused (one-sided vs two-sided, MVUE vs UMVUE, sufficient vs complete) | them side by side, same rows in each column | `compare` |
| a decision: which test, which estimator, which case applies | the decision diagram | `flow` |
| a field layout or arrangement: a Latin square, RBD blocks, a BIBD, an incidence table, confounded blocks, a missing plot | the grid itself, symbols coloured; `check` proves Latin or BIBD properties | `grid` |
| a Markov chain, a queue's or a walk's states and the moves between them | the state diagram, with transition probabilities or rates; `row` for birth-death chains and walks | `states` |
| a shape in the plane: a level curve, a constraint, a confidence ellipse, a region of integration, a feasible set | the curve itself, with `equal` axes so a circle looks round; `fill` for a region | `chart` line, series with own `x` |

**What makes a visual worth adding**

1. **It shows something the words cannot show as quickly.** A chart of a curve the text describes, an animation
   of a change the text asserts, a tree for a calculation the text does in a line. Never redraw a sentence as a
   box with the same sentence in it.
2. **It carries the lesson's own numbers.** Use the example the text uses: the ten tosses, the sample (2.1, 0.7,
   3.6, 1.9), the same n. The learner should see the picture and the paragraph agree.
3. **Animation only for change.** Use `frames` when the point is *how* something moves as a parameter moves. A
   static fact does not need to move. Four to eight frames; each frame's `note` says what this frame shows.
4. **Steps for things the learner must do, not read.** A worked scene already reveals steps; do not add a
   `steps` visual to a worked or guided scene. Put it beside the theory that states the method.
5. **The caption says what to notice,** in one or two sentences. Not a title, not a description of the axes.
6. **Name series by their label or by solid / dashed / dotted, never by colour.** The theme sets the colours,
   and they differ between light and dark mode.
7. **Do not repeat what is already drawn.** If an explore scene's slider shows a likelihood, do not add a static
   chart of the same likelihood. Different view of the same idea: yes. Same picture again: no.
8. **Density: about one visual for every two or three teaching paragraphs, at most three per scene.** A lesson of
   16 scenes typically gains 6 to 10. The audit's arrows are hints, not orders; most paragraphs need nothing.
9. **Labels inside a chart are plain text.** `xlab`, `ylab` and mark, line and shade labels are printed as typed, so
   write `exp(−λ)` or `x²`, never `e^(−λ)`. Titles, captions, notes, series labels and steps go through the formula
   renderer and may use `^` and `/`.
10. **Flow diagrams read top to bottom.** Edges go to a lower row. One short loop back up is allowed ("take the next
   observation"): it is drawn in the gap beside the boxes. On a phone, or in a narrow lesson column, a diagram of three or
   more columns is laid out again in narrower, taller boxes, and a decision becomes a hexagon, so call it "the decision box".
11. **Short names under bars.** On a phone a chart is redrawn on a narrower canvas so that all of it shows. Names in
   `xlabels` wrap there onto two or three lines; a single long word that cannot wrap keeps the wide drawing, which scrolls.
12. **Accessibility:** every visual has an `alt` of at least 20 characters that states what the picture shows,
   including the key numbers, for a screen reader.
13. **Every lesson has something to change.** One slider scene, or one chart with `frames`, or one step-by-step trace, in the
    scene where changing something is the point. `visuals_play.py` adds these to the Statistics lessons that had none. Their
    ids start `play-`, and `visuals_lib.write()` keeps them when the lesson's own `visuals_<stem>.py` rebuilds that scene.
    `visuals_parts.py` does the same for the main formula of a lesson taken apart (ids `parts-`, words in `audits/parts/`).
    An `explore` scene without a fitting slider leaves `viz` out and carries such a chart or trace instead. Never borrow a
    slider from another subject: `vcheck.js` refuses the subject-specific ones outside their own lessons.
    A comparison in words belongs in the scene's `table`; a `grid` is for short symbols (`visuals_text.py` shows both).

## Non-negotiables (the same as for a lesson)

- **Compute every number; never recall one.** Every value a chart plots, every branch probability, every
  number in a caption or frame note comes from `visuals_<stem>.py`, which asserts the claims the captions
  make (`visuals_t1.py` asserts C(10,7) = 120, the exact cancellation to 1/120, the peak at p = 0.7).
- Use exact arithmetic (`fractions.Fraction`) where the claim is exact; round only when writing the JSON.
- Writing rules from `SPEC.md` apply to titles, captions and notes: plain words, no *clearly*, *obviously*,
  *recall that*; short sentences.
- Module and topic cross-references come from `seed/meta_syllabus.json` labels.
- The `visuals_<stem>.py` script is committed with the lesson: the reviewer reads it (`AGENTS.md`, review
  checklist item 1).

## The kinds, field by field

Every visual: `id` (unique in the scene), `kind`, `title`, `alt` (20+ characters), optional `caption`, optional
`at`. `at` places it after `body[at]` (foundation, intuition, explore scenes) or `blocks[at]` (theory scenes);
without `at` it follows the scene's content. `vVisuals` in `src/62-gen.js` checks all of this, and
`src/33-visuals.js` draws it.

```jsonc
{"kind":"chart", "type":"line|area|bar|scatter",
 "x":[...numbers], "xlabels":["HHTT", ...]          // bar charts only, one per x
 "series":[{"label":"...", "y":[...one per x], "style":"main|alt|aux"}],   // 1-3 series; labels needed if 2+
 "xlab":"...", "ylab":"...", "ymin":0, "ymax":0.2,  // fix the axis when frames would rescale it
 "marks":[{"x":0.7, "label":"p = 0.7", "style":"alt"}], "hline":[{"y":0.05, "label":"α"}],
 "shade":{"from":1.64, "to":4, "series":0, "label":"rejection region"},
 "frames":[{"label":"n = 5", "series":[{"y":[...]}], "marks":[...], "note":"what this frame shows"}],
 "ms":1100}                                           // milliseconds per frame when playing

// a curve or region: each series carries its own x (line or scatter only), and the chart-level x may go
{"kind":"chart", "type":"line", "equal":true,          // equal: one unit is the same length on both axes
 "xmin":-2, "xmax":2,                                  // optional, like ymin/ymax
 "series":[{"label":"x² + y² = 1", "x":[...], "y":[...one per own x]},
           {"label":"feasible set", "x":[...], "y":[...], "fill":true, "style":"aux"}],  // fill: closed, shaded
 // "dots":true on a line series draws it as points: data and its fitted line or axes in one chart
 "frames":[{"label":"c = 1", "series":[{"x":[...], "y":[...]}, {"y":[...]}]}]}         // frames may move x too

{"kind":"steps", "items":[{"h":"what this move is", "body":"why", "math":"the algebra"}]}   // 2-10 items

{"kind":"tree", "root":"start", "leaf":"product",
 "branches":[{"label":"D", "p":0.01, "children":[{"label":"+", "p":0.95}, {"label":"−", "p":0.05}]},
             {"label":"no D", "p":0.99, "children":[{"label":"+", "p":0.1}, {"label":"−", "p":0.9}]}]}
 // siblings must sum to 1; leaf:"product" prints each path's probability; "pl" overrides a branch's printed p

{"kind":"anatomy", "parts":[{"text":"g(T(x), θ)", "label":"sees the data only through T", "tone":"ac|ok|och|bad|dim"},
                            {"text":"·"}]}

{"kind":"compare", "cols":[{"h":"Sufficient", "tone":"ac", "items":["...", "..."]}, ...]}     // 2-3 columns

{"kind":"grid", "rows":[["A","B","C"],["B","C","A"],["C","A","B"]],   // 1-12 rows of 1-12 cells; a cell is "A" or {"t":"?","tone":"bad"}
 "rowh":["Row 1","Row 2","Row 3"], "colh":["Col 1","Col 2","Col 3"], "tones":{"A":"ac","B":"ok","C":"och"},
 "check":"latin"}                     // or "check":"bibd", "bibd":{"v":7,"b":7,"r":3,"k":3,"lambda":1}: rows are blocks, all five must hold

{"kind":"states", "layout":"circle|row", "stochastic":true,      // stochastic: each state's out-labels must add to 1
 "nodes":[{"id":"S", "label":"Sunny", "tone":"ac|ok|och|bad|dim"}],   // 2-8 states; label up to 8 characters
 "undirected":true,                   // a graph (e.g. treatment concurrence), not transitions: plain lines, each pair once; not with stochastic
 "edges":[{"from":"S","to":"R","label":"1/2"}, {"from":"S","to":"S","label":"1/2"}],  // a self-loop is from = to
 "key":[{"tone":"och","label":"transient"}, {"tone":"ok","label":"recurrent"}]}       // explains the tones
 // visuals_lib: states(...), and matrix_edges(ids, P) to draw every positive entry of P

{"kind":"flow", "nodes":[{"id":"a","r":0,"c":0,"label":"...","kind":"start|step|decision|note|end"}],
 "edges":[{"from":"a","to":"b","label":"yes"}], "note":"..."}
```

## When no kind fits

Some ideas need an interactive the kinds above cannot express (a draggable sample, a simulation that draws
fresh data). Two routes, in order of preference:

1. **Reuse an explore visualisation** (`SPEC.md` section 5: eighteen exist, with sliders). An `explore` scene
   can be added to the lesson if the scene budget allows.
2. **Propose a new kind or a new explore visualisation** as a separate core-change PR (`AGENTS.md`, section C):
   add it to `src/33-visuals.js` (or `src/30-viz.js`), extend `vVisuals` and `VIS_KINDS`, the contract enum in
   `contracts/lesson.schema.json`, and this file, then use it. Do not mix a renderer change into a lesson PR.
   Until then, write the idea down in `docs/VISUALS_WISHLIST.md` with the lesson and paragraph it was for.

## What a finished lesson looks like

`npm run visuals -- check <topicId>` prints READY, `npm run lesson -- check <topicId>` prints READY, the lesson
falls down `npm run visuals -- queue`, and in the built app each visual sits beside the paragraph it explains,
reads at phone width, and its caption tells the learner what to look at.
