#!/usr/bin/env node
/* Scene visuals: the renderer (src/33-visuals.js) draws every kind without NaN or undefined,
   and the validator (vVisuals in src/62-gen.js, as vcheck.js assembles it) accepts good
   visuals and rejects each kind of bad one with a message that names the problem. */
const fs = require("fs"), path = require("path");
const { renderer } = require("../tools/visuals.js");
const ROOT = path.join(__dirname, "..");

let pass = 0, fail = 0;
const ok = (c, m) => { if (c) pass++; else { fail++; console.log("FAIL " + m); } };

// the validator, assembled the way vcheck.js does it
const src = fs.readFileSync(path.join(ROOT, "src/62-gen.js"), "utf8");
function grab(name, fn) {
  const i = src.indexOf((fn ? "function " : "const ") + name);
  if (!fn) return src.slice(i, src.indexOf(";", i) + 1);
  let b = src.indexOf("{", i), d = 0, j = b;
  for (; j < src.length; j++) { if (src[j] === "{") d++; else if (src[j] === "}") { d--; if (!d) break; } }
  return src.slice(i, j + 1);
}
const V = {};
new Function("V", grab("VIZ_OK") + grab("VIS_KINDS") + grab("vVisuals", 1) + grab("vScene", 1) + "V.vScene=vScene;V.vVisuals=vVisuals;")(V);

const scene = vis => ({ kind: "intuition", id: "s1", title: "t", body: ["a", "b", "c"], visuals: vis });
const errs = vis => V.vVisuals(scene(vis), "scene 2");
const ALT = "A description long enough for a screen reader.";

const GOOD = [
  { id: "c1", kind: "chart", type: "line", title: "Curve", alt: ALT, at: 0, x: [0, 1, 2, 3], series: [{ y: [0, 1, 4, 9] }],
    marks: [{ x: 1.5, label: "m" }], hline: [{ y: 2 }], shade: { from: 1, to: 3 } },
  { id: "c2", kind: "chart", type: "bar", title: "Bars", alt: ALT, x: [1, 2, 3], xlabels: ["a", "b", "c"], ymin: 0, ymax: 1,
    series: [{ label: "one", y: [0.2, 0.3, 0.5] }, { label: "two", y: [0.3, 0.3, 0.4], style: "alt" }],
    frames: [{ label: "f1", series: [{ y: [0.2, 0.3, 0.5] }, { y: [0.3, 0.3, 0.4] }], note: "n1" },
             { label: "f2", series: [{ y: [0.5, 0.3, 0.2] }, { y: [0.3, 0.3, 0.4] }] }] },
  { id: "c3", kind: "chart", type: "scatter", title: "Pts", alt: ALT, x: [1, 2, 3], series: [{ y: [1, 3, 2] }] },
  { id: "c4", kind: "chart", type: "area", title: "Area", alt: ALT, x: [1, 2, 3], series: [{ y: [1, 3, 2] }] },
  { id: "s", kind: "steps", title: "Steps", alt: ALT, at: 2, items: [{ h: "one", math: "x = 1/2" }, { h: "two", body: "then" }] },
  { id: "t", kind: "tree", title: "Tree", alt: ALT, root: "start", leaf: "product",
    branches: [{ label: "D", p: 0.01, children: [{ label: "+", p: 0.95 }, { label: "−", p: 0.05 }] },
               { label: "no D", p: 0.99, children: [{ label: "+", p: 0.1 }, { label: "−", p: 0.9 }] }] },
  { id: "a", kind: "anatomy", title: "Parts", alt: ALT, parts: [{ text: "g(T, θ)", label: "g", tone: "ac" }, { text: "·" }, { text: "h(x)", label: "h", tone: "ok" }] },
  { id: "k", kind: "compare", title: "Cmp", alt: ALT, cols: [{ h: "A", items: ["x"] }, { h: "B", items: ["y"], tone: "och" }] },
  { id: "f", kind: "flow", title: "Flow", alt: ALT, nodes: [{ id: "a", r: 0, c: 0, label: "start", kind: "start" }, { id: "b", r: 1, c: 0, label: "end", kind: "end" }],
    edges: [{ from: "a", to: "b" }] }
];
ok(errs(GOOD).length === 0, "good visuals accepted: " + JSON.stringify(errs(GOOD)));
ok(V.vScene(scene(GOOD), 1).length === 0, "vScene passes a scene carrying them");
ok(V.vVisuals({ kind: "summary", body: ["x"] }, "s").length === 0, "a scene without visuals is untouched");

// each bad visual is rejected, and the message says why
const BAD = [
  [{ id: "x", kind: "pie", title: "t", alt: ALT }, /unknown kind/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: "short", x: [1, 2], series: [{ y: [1, 2] }] }, /alt text/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: ALT, at: 3, x: [1, 2], series: [{ y: [1, 2] }] }, /placed at 3/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: ALT, x: [1, 2], series: [{ y: [1, NaN] }] }, /finite/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: ALT, x: [1, 2, 3], series: [{ y: [1, 2] }] }, /3 finite numbers/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: ALT, x: [1, 2], series: [{ y: [1, 2] }, { y: [2, 1] }] }, /label for the legend/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: ALT, x: [1, 2], series: [{ y: [1, 2] }], frames: [{ label: "a", series: [{ y: [1, 2] }] }] }, /at least 2 frames/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: ALT, x: [1, 2], xlabels: ["a", "b"], series: [{ y: [1, 2] }] }, /xlabels/],
  [{ id: "x", kind: "chart", type: "line", title: "t", alt: ALT, x: [1, 2], ylab: "e^(−λ)", series: [{ y: [1, 2] }] }, /\^ notation/],
  [{ id: "x", kind: "steps", title: "t", alt: ALT, items: [{ h: "only one" }] }, /wanted 2-10/],
  [{ id: "x", kind: "tree", title: "t", alt: ALT, branches: [{ label: "a", p: 0.5 }, { label: "b", p: 0.4 }] }, /summing to/],
  [{ id: "x", kind: "anatomy", title: "t", alt: ALT, parts: [{ text: "a" }, { text: "b" }] }, /labels none/],
  [{ id: "x", kind: "compare", title: "t", alt: ALT, cols: [{ h: "a", items: ["x"] }] }, /2 or 3 columns/],
  [{ id: "x", kind: "flow", title: "t", alt: ALT, nodes: [{ id: "a", r: 0, c: 0, label: "a" }], edges: [{ from: "a", to: "z" }] }, /does not exist/],
  [{ kind: "steps", title: "t", alt: ALT, items: [{ h: "a" }, { h: "b" }] }, /no id/],
  [{ id: "x", kind: "flow", title: "t", alt: ALT, nodes: [{ id: "a", r: 0, c: 0, label: "a" }, { id: "b", r: 1, c: 0, label: "b" }], edges: [{ from: "b", to: "a" }] }, /does not go down a row/]
];
BAD.forEach(([v, re], i) => { const e = errs([v]); ok(e.some(m => re.test(m)), "bad visual " + (i + 1) + " rejected with " + re + ": got " + JSON.stringify(e)); });
ok(errs([GOOD[4], GOOD[4]]).some(m => /repeats the id/.test(m)), "duplicate ids rejected");

// "null hypothesis" is statistics, not a leaked JavaScript null
ok(!/NaN|Infinity|undefined|[>"(=]null[<")]|\[object Object\]/.test(require("../tools/visuals.js").renderer().visualHTML(
  { id: "n", kind: "compare", title: "Under the null", alt: ALT, cols: [{ h: "the null hypothesis", items: ["reject the null"] }, { h: "B", items: ["y"] }] }, "k")),
  "the word null in prose is not flagged");
// the renderer draws every kind, every frame, with nothing undefined in it
const R = renderer();
const BADOUT = /NaN|Infinity|undefined|[>"(=]null[<")]|\[object Object\]/;
GOOD.forEach(v => {
  const h = R.visualHTML(v, "s1-" + v.id);
  ok(h && h.includes('class="visbox vis-' + v.kind), v.kind + " draws a figure");
  ok(!BADOUT.test(h.replace(/aria-label="[^"]*"/g, "")), v.kind + " emits no NaN/undefined: " + (h.match(BADOUT) || [""])[0]);
  ok(!h.includes("could not be drawn"), v.kind + " does not fall back to the error note");
});
const c2 = GOOD[1];
// a negative bar hangs from zero: its top is where the positive bar's foot is
const NEG = R.visualHTML({ id: "nb", kind: "chart", type: "bar", title: "Up and down", alt: ALT, x: [1, 2], series: [{ y: [0.7, -0.5] }] }, "k");
const bars = [...NEG.matchAll(/class="visbar"[^>]* y="([\d.]+)"[^>]* height="([\d.]+)"/g)].map(m => [+m[1], +m[2]]);
ok(bars.length === 2 && Math.abs(bars[0][0] + bars[0][1] - bars[1][0]) < 0.3, "a negative bar hangs from zero: " + JSON.stringify(bars));
ok(R.visualHTML(c2, "k").includes("data-visplay"), "an animated chart has a play control");
ok(R.visChartSVG(c2, 1).svg !== R.visChartSVG(c2, 0).svg, "frames draw differently");
const tree = R.visualHTML(GOOD[5], "k");
ok(tree.includes("= 0.0095") && tree.includes("= 0.891"), "tree prints the leaf products 0.01 x 0.95 and 0.99 x 0.9");
ok(R.visualHTML({ id: "t2", kind: "tree", title: "T", alt: ALT, leaf: "product", branches: [{ label: "a", p: 0.01, children: [{ label: "x", p: 0.95 }, { label: "y", p: 0.05 }] }, { label: "b", p: 0.99 }] }, "k").includes("= 0.0005"),
  "a leaf of 0.0005 prints as a decimal, not 5.00e-4");
ok(GOOD[5].branches[0]._leaf === undefined, "drawing a tree does not write into the lesson data");
ok(R.visualHTML(GOOD[4], "k").match(/hidden/g).length === 1, "the stepper starts with only the first step showing");

// every lesson that carries visuals passes the same check the agent runs
// curves: a series with its own x (a circle, a level set), a filled region, equal axes
const th = Array.from({ length: 41 }, (_, i) => 2 * Math.PI * i / 40);
const CURVE = { id: "cv", kind: "chart", type: "line", title: "Circle and line", alt: ALT, equal: true,
  series: [{ label: "x² + y² = 1", x: th.map(Math.cos), y: th.map(Math.sin) },
           { label: "x + y = 1.41", x: [-0.5, 2], y: [1.91, -0.59], style: "alt" },
           { label: "region", x: [0, 1, 0], y: [0, 0, 1], fill: true, style: "aux" }] };
ok(!errs([CURVE]).length, "a curve chart with per-series x and no chart-level x is valid: " + errs([CURVE]).join("; "));
ok(errs([Object.assign({}, CURVE, { type: "bar" })]).some(m => /only a line or scatter/.test(m)), "per-series x on a bar chart rejected");
ok(errs([Object.assign({}, CURVE, { series: [{ label: "a", x: [0, 1, 2], y: [0, 1] }] })]).some(m => /y must be 3 finite/.test(m)), "a series' y must match its own x");
ok(errs([Object.assign({}, CURVE, { series: [{ label: "a", y: [0, 1] }] })]).some(m => /x is not a list/.test(m)), "without own x, the chart still needs x");
ok(errs([Object.assign({}, CURVE, { type: "scatter", series: [{ label: "a", x: [0, 1], y: [0, 1], fill: true }] })]).some(m => /fill must be true, on a line/.test(m)), "fill on a scatter rejected");
ok(errs([Object.assign({}, CURVE, { xmin: "0" })]).some(m => /xmin is not a number/.test(m)), "non-numeric xmin rejected");
const cv = R.visChartSVG(CURVE, -1).svg;
ok(!BADOUT.test(cv), "the curve chart draws without NaN/undefined");
ok(/class="vcurve visregion aux" d="M[^"]*Z"/.test(cv), "a filled series is drawn as a closed region");
const pts = (cv.match(/<path class="vcurve viscurve" d="([^"]*)"/) || [])[1].trim().split(/\s*[ML]/).filter(Boolean).map(p => p.trim().split(" ").map(Number));
const wx = Math.max(...pts.map(p => p[0])) - Math.min(...pts.map(p => p[0])), wy = Math.max(...pts.map(p => p[1])) - Math.min(...pts.map(p => p[1]));
ok(Math.abs(wx - wy) < 1.5, "equal axes draw the unit circle round (" + wx.toFixed(1) + " by " + wy.toFixed(1) + " px)");
const anim = Object.assign({}, CURVE, { frames: [{ label: "r = 1", series: [{}, {}, {}] }, { label: "r = 2", series: [{ x: th.map(t => 2 * Math.cos(t)), y: th.map(t => 2 * Math.sin(t)) }, {}, {}] }] });
anim.frames[0].series = CURVE.series.map(s => ({ y: s.y })); anim.frames[1].series[1] = { y: CURVE.series[1].y }; anim.frames[1].series[2] = { y: CURVE.series[2].y };
ok(!errs([anim]).length, "frames may move a curve's x as well as its y: " + errs([anim]).join("; "));
ok(R.visChartSVG(anim, 0).svg !== R.visChartSVG(anim, 1).svg && !BADOUT.test(R.visChartSVG(anim, 1).svg), "a frame that moves x redraws the curve");

// points and a line in one chart: a line series drawn as dots
const DOTS = { id: "dt", kind: "chart", type: "line", title: "Points and fit", alt: ALT, x: [0, 1, 2, 3],
  series: [{ label: "data", y: [0.1, 1.2, 1.9, 3.1], dots: true }, { label: "fit", y: [0.1, 1.1, 2.1, 3.1], style: "alt" }] };
ok(!errs([DOTS]).length, "a line chart may draw one series as dots: " + errs([DOTS]).join("; "));
const dsvg = R.visChartSVG(DOTS, -1);
ok((dsvg.svg.match(/<circle class="visdot"/g) || []).length === 4 && /viscurve alt/.test(dsvg.svg), "dots series draws 4 points, the other a curve");
ok(/vislg dots/.test(dsvg.legend) && !/vislg alt dots/.test(dsvg.legend), "the legend shows a dot for the dots series only");
ok(errs([Object.assign({}, DOTS, { type: "scatter" })]).some(m => /dots must be true, on a line chart/.test(m)), "dots on a scatter rejected (it is already dots)");
ok(errs([Object.assign({}, DOTS, { series: [{ label: "a", y: [0, 1, 2, 3], dots: true, fill: true }] })]).some(m => /without fill/.test(m)), "dots with fill rejected");

// a theory scene places visuals after its blocks, so `at` counts blocks even when the scene also has a body
const th2 = { kind: "theory", id: "s9", title: "t", body: ["a", "b"], blocks: [{ t: "def", h: "1", body: "x" }, { t: "def", h: "2", body: "y" }, { t: "def", h: "3", body: "z" }],
  visuals: [{ id: "a3", kind: "steps", title: "S", alt: ALT, at: 2, items: [{ h: "one" }, { h: "two" }] }] };
ok(!V.vVisuals(th2, "scene").length, "theory scene: at = 2 is valid with 3 blocks and only 2 body paragraphs");
th2.visuals[0].at = 3;
ok(V.vVisuals(th2, "scene").some(m => /has 3 paragraphs or blocks/.test(m)), "theory scene: at = 3 is out of range with 3 blocks");

// state diagrams
const ST = { id: "sd", kind: "states", title: "Weather", alt: ALT, stochastic: true,
  nodes: [{ id: "S", label: "Sunny" }, { id: "R", label: "Rainy", tone: "ok" }, { id: "C", label: "Cloudy", tone: "och" }],
  edges: [{ from: "S", to: "S", label: "1/2" }, { from: "S", to: "R", label: "0.25" }, { from: "S", to: "C", label: "1/4" },
          { from: "R", to: "S", label: "1/3" }, { from: "R", to: "R", label: "2/3" }, { from: "C", to: "C", label: "1" }],
  key: [{ tone: "och", label: "absorbing" }] };
ok(!errs([ST]).length, "a stochastic state diagram whose rows add to 1 is valid: " + errs([ST]).join("; "));
const bad = JSON.parse(JSON.stringify(ST)); bad.edges[1].label = "0.3";
ok(errs([bad]).some(m => /S's outgoing probabilities add to 1.05, not 1/.test(m)), "a row that adds to 1.05 is rejected");
const noOut = JSON.parse(JSON.stringify(ST)); noOut.edges.pop();
ok(errs([noOut]).some(m => /state C has no outgoing transition/.test(m)), "a state with no way out is rejected under stochastic");
ok(errs([Object.assign({}, ST, { edges: ST.edges.concat([{ from: "S", to: "X", label: "1" }]) })]).some(m => /does not exist: S→X/.test(m)), "an edge to a missing state is rejected");
ok(errs([Object.assign({}, ST, { edges: ST.edges.concat([ST.edges[0]]) })]).some(m => /repeats the transition S→S/.test(m)), "a repeated transition is rejected");
ok(errs([Object.assign({}, ST, { nodes: ST.nodes.concat([{ id: "L", label: "Lightning" }]) })]).some(m => /longer than 8/.test(m)), "a long state label is rejected");
const sh = R.visualHTML(ST, "k");
ok(!BADOUT.test(sh), "the state diagram draws without NaN/undefined");
ok((sh.match(/class="vsedge"/g) || []).length === 6 && (sh.match(/<circle class="vsnode/g) || []).length === 3, "6 arrows and 3 states drawn");
ok((sh.match(/class="vsedge" d="M[^"]*C/g) || []).length === 3, "the three self-loops are drawn as loops");
ok(/marker-end="url\(#vsa-k\)"/.test(sh) && /vskey t-och/.test(sh), "arrowheads use a per-visual marker; the key is drawn");
const both = sh.match(/class="vsedge" d="M[^"]*Q[^"]*"/g) || [];
ok(both.length === 3, "the transitions between states are drawn as curves (S→R and R→S curve apart)");
const RW = { id: "rw", kind: "states", title: "Walk", alt: ALT, layout: "row",
  nodes: ["0", "1", "2", "3"].map(i => ({ id: i })), edges: [{ from: "0", to: "0", label: "1" }, { from: "1", to: "2", label: "p" }, { from: "1", to: "0", label: "q" },
  { from: "2", to: "3", label: "p" }, { from: "2", to: "1", label: "q" }, { from: "3", to: "3", label: "1" }] };
ok(!errs([RW]).length && !BADOUT.test(R.visualHTML(RW, "r")), "a row-layout walk with symbolic labels is valid without stochastic");

// grids: Latin squares and BIBDs are proved, not trusted
const LS = { id: "ls", kind: "grid", title: "Latin square", alt: ALT, check: "latin", rows: [["A", "B", "C"], ["B", "C", "A"], ["C", "A", "B"]],
  rowh: ["r1", "r2", "r3"], colh: ["c1", "c2", "c3"], tones: { A: "ac", B: "ok", C: "och" } };
ok(!errs([LS]).length, "a valid 3x3 Latin square passes: " + errs([LS]).join("; "));
const LSb = JSON.parse(JSON.stringify(LS)); LSb.rows[2] = ["C", "B", "A"];
ok(errs([LSb]).some(m => /column 2 repeats a symbol/.test(m)), "a column with a repeated symbol is caught");
const fano = [["1","2","4"],["2","3","5"],["3","4","6"],["4","5","7"],["5","6","1"],["6","7","2"],["7","1","3"]];
const BI = { id: "bi", kind: "grid", title: "BIBD", alt: ALT, check: "bibd", bibd: { v: 7, b: 7, r: 3, k: 3, lambda: 1 }, rows: fano };
ok(!errs([BI]).length, "the (7,7,3,3,1) BIBD passes: " + errs([BI]).join("; "));
ok(errs([Object.assign({}, BI, { bibd: { v: 7, b: 7, r: 3, k: 3, lambda: 2 } })]).some(m => /lambda \(pair 1,2\) = 2, but the layout gives 1/.test(m)), "a wrong lambda is caught");
const BIb = JSON.parse(JSON.stringify(BI)); BIb.rows[0] = ["1", "2", "3"];
ok(errs([BIb]).some(m => /r \(treatment/.test(m) || /lambda/.test(m)), "a block that breaks balance is caught");
ok(errs([Object.assign({}, LS, { colh: ["c1", "c2"] })]).some(m => /colh must give one heading per column/.test(m)), "colh of the wrong length is rejected");
const gh = R.visualHTML(Object.assign({}, LS, { rows: [["A", "B", "C"], ["B", { t: "?", tone: "bad" }, "A"], ["C", "A", "B"]], check: undefined }), "g");
ok(!BADOUT.test(gh) && /<td class="t-bad">\?<\/td>/.test(gh) && /<th scope="row">r2<\/th>/.test(gh) && (gh.match(/<td class="t-ac">/g) || []).length === 3, "the grid draws a table: tones by symbol, a flagged missing cell, row headings");

// undirected graphs: plain lines, each pair once
const UG = { id: "ug", kind: "states", title: "Concurrence", alt: ALT, undirected: true, layout: "row",
  nodes: [{ id: "1" }, { id: "2" }, { id: "3" }], edges: [{ from: "1", to: "2", label: "B1" }, { from: "2", to: "3", label: "B2" }] };
ok(!errs([UG]).length, "an undirected graph passes: " + errs([UG]).join("; "));
const ugh = R.visualHTML(UG, "u");
ok(!/marker/.test(ugh) && (ugh.match(/class="vsedge"/g) || []).length === 2, "undirected edges are plain lines with no arrowheads");
ok(errs([Object.assign({}, UG, { edges: UG.edges.concat([{ from: "2", to: "1" }]) })]).some(m => /gives the link 2–1 twice/.test(m)), "an undirected pair given twice is rejected");
ok(errs([Object.assign({}, UG, { stochastic: true })]).some(m => /both undirected and stochastic/.test(m)), "undirected and stochastic together are rejected");

const { listSeeds } = require("../tools/seed-docs");
const { checkLesson } = require("../tools/visuals.js");
listSeeds().lessons.filter(l => l.data && (l.data.scenes || []).some(s => s.visuals)).forEach(l => {
  const r = checkLesson(l, R);
  ok(!r.problems.length, l.stem + ": " + r.problems.join("; "));
  l.data.scenes.forEach((s, i) => { const e = V.vScene(s, i); ok(!e.length, l.stem + " " + s.id + ": " + e.join("; ")); });
});

// on a phone the same chart is drawn on a narrower canvas, so nothing has to scroll sideways
{
  const box = svg => svg.match(/viewBox="0 0 ([0-9.]+)/)[1], N5 = [1, 2, 3, 4, 5];
  const bars = { id: "b", kind: "chart", type: "bar", title: "t", alt: ALT, x: N5, series: [{ y: N5 }], marks: [{ x: 1, label: "a long label at the edge" }, { x: 1.2, label: "a second label beside it" }] };
  const named = Object.assign({}, bars, { xlabels: N5.map(i => "a long category name " + i) });
  const wide = R.visChartSVG(bars, -1).svg;
  ok(box(wide) === "620", "a desktop chart keeps the wide canvas");
  R.window = { innerWidth: 390 };
  const phone = R.visChartSVG(bars, -1).svg;
  ok(box(phone) === "380" && /min-width:0/.test(phone), "a phone chart is drawn narrow with no minimum width");
  ok((phone.match(/<rect/g) || []).length === 5 && !BADOUT.test(phone), "a phone chart draws every bar");
  const wrapped = R.visChartSVG(named, -1).svg;
  ok(box(wrapped) === "380" && !BADOUT.test(wrapped), "long names under bars wrap, so the chart stays narrow");
  const endless = Object.assign({}, named, { xlabels: named.xlabels.map(() => "x".repeat(60)) });
  ok(box(R.visChartSVG(endless, -1).svg) === "620", "names that cannot wrap keep the wide canvas");
  const wide4 = { kind: "flow", title: "t", alt: ALT, nodes: [0, 1, 2, 3].map(c => ({ id: "n" + c, r: c ? 1 : 0, c: c, label: "a name of several words", kind: "step" })), edges: [1, 2, 3].map(c => ({ from: "n0", to: "n" + c, label: "when it is so" })) };
  const f4 = R.visualHTML(wide4, "k");
  ok(+f4.match(/class="flow" viewBox="0 0 ([\d.]+)/)[1] <= 380 && /min-width:0px/.test(f4) && !BADOUT.test(f4), "a four-column diagram is laid out again to fit a phone");
  const L = [...phone.matchAll(/class="vt vl" x="([0-9.]+)" y="([0-9.]+)"/g)];
  ok(L.length === 2 && L[0][2] !== L[1][2], "labels that would touch go on two lines");
  ok(+L[0][1] - "a long label at the edge".length * 2.8 >= 0, "a label at the edge stays inside the drawing");
  delete R.window;
  const two = R.visualHTML({ kind: "flow", title: "t", alt: ALT, nodes: [{ id: "a", r: 0, c: 0, label: "a", kind: "decision" }, { id: "b", r: 1, c: 1, label: "b", kind: "end" }], edges: [{ from: "a", to: "b" }] }, "k");
  ok(+two.match(/min-width:(\d+)px/)[1] <= 300, "a two-column diagram fits a phone");
  // an arrow back up leaves and enters from the side; it never runs through the boxes between
  const loop = R.visualHTML({ kind: "flow", title: "t", alt: ALT, nodes: ["a", "b", "c"].map((id, r) => ({ id, r, c: 0, label: id, kind: "step" })), edges: [{ from: "a", to: "b" }, { from: "b", to: "c" }, { from: "c", to: "a", label: "again" }] }, "k");
  const W = +loop.match(/viewBox="0 0 ([\d.]+)/)[1], right = Math.max(...[...loop.matchAll(/<rect[^>]* x="([\d.]+)"[^>]* width="([\d.]+)"/g)].map(m => +m[1] + +m[2]));
  const xs = [...loop.matchAll(/<path d="M([^"]+)" class="fe"/g)].map(m => m[1]).pop().split(" L").map(p => +p.split(" ")[0]);
  ok(Math.max(...xs) > right && Math.max(...xs) < W && xs.every(x => x >= right), "a loop runs beside the boxes, inside the drawing");
}

console.log((fail ? "FAIL" : "PASS") + " visuals: " + pass + " checks, " + fail + " failed");
process.exit(fail ? 1 : 0);
