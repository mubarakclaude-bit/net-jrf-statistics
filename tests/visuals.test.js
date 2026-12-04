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
ok(R.visualHTML(c2, "k").includes("data-visplay"), "an animated chart has a play control");
ok(R.visChartSVG(c2, 1).svg !== R.visChartSVG(c2, 0).svg, "frames draw differently");
const tree = R.visualHTML(GOOD[5], "k");
ok(tree.includes("= 0.0095") && tree.includes("= 0.891"), "tree prints the leaf products 0.01 x 0.95 and 0.99 x 0.9");
ok(R.visualHTML({ id: "t2", kind: "tree", title: "T", alt: ALT, leaf: "product", branches: [{ label: "a", p: 0.01, children: [{ label: "x", p: 0.95 }, { label: "y", p: 0.05 }] }, { label: "b", p: 0.99 }] }, "k").includes("= 0.0005"),
  "a leaf of 0.0005 prints as a decimal, not 5.00e-4");
ok(GOOD[5].branches[0]._leaf === undefined, "drawing a tree does not write into the lesson data");
ok(R.visualHTML(GOOD[4], "k").match(/hidden/g).length === 1, "the stepper starts with only the first step showing");

// every lesson that carries visuals passes the same check the agent runs
const { listSeeds } = require("../tools/seed-docs");
const { checkLesson } = require("../tools/visuals.js");
listSeeds().lessons.filter(l => l.data && (l.data.scenes || []).some(s => s.visuals)).forEach(l => {
  const r = checkLesson(l, R);
  ok(!r.problems.length, l.stem + ": " + r.problems.join("; "));
  l.data.scenes.forEach((s, i) => { const e = V.vScene(s, i); ok(!e.length, l.stem + " " + s.id + ": " + e.join("; ")); });
});

console.log((fail ? "FAIL" : "PASS") + " visuals: " + pass + " checks, " + fail + " failed");
process.exit(fail ? 1 : 0);
