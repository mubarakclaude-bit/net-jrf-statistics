#!/usr/bin/env node
/* The visual pass: where a lesson is still a wall of text, and whether the visuals it has
   draw. It is the work list for the lesson-visualiser agent (docs/VISUALS.md) and for
   anyone doing the same job by hand.

     node tools/visuals.js queue [module]   lessons with no visual pass first, then marks x paragraphs with no picture
     node tools/visuals.js audit <topicId>  scene by scene, paragraph by paragraph: what is drawn, what is
                                            not, and which kind of visual the text is asking for
     node tools/visuals.js extract <topicId> the full text of every paragraph a visual can sit beside, with its
                                            `at` index: read this, not the seed JSON (a fraction of the tokens)
     node tools/visuals.js check <topicId>  validate the lesson's visuals and draw every one headlessly,
                                            every animation frame and every step included
     node tools/visuals.js check --all      the same for every lesson that carries visuals

   Nothing here writes a file. A lesson's visuals live in its seed JSON (sc.visuals), put
   there by the lesson's own visuals_<stem>.py, which computes every number it plots.
*/
const fs = require("fs"), path = require("path"), vm = require("vm"), cp = require("child_process");
const { ROOT, readSeed, listSeeds } = require("./seed-docs");

const TEACH = ["foundation", "intuition", "explore", "theory", "worked", "completion", "guided"];

function load() {
  const cat = readSeed("catalog.json"), topics = {};
  for (const m of cat.modules) (m.topics || []).forEach(t => { topics[t.id] = Object.assign({}, t, { moduleId: m.id }); });
  const lessons = listSeeds().lessons.filter(l => l.data && l.data.topicId);
  return { topics, lessons };
}

/* The text units of a scene that a visual can sit beside, with what already illustrates each. */
function units(sc) {
  const out = [], vis = sc.visuals || [];
  const near = i => vis.filter(v => v.at === i).map(v => v.kind);
  if (Array.isArray(sc.body) && sc.kind !== "theory") sc.body.forEach((t, i) => out.push({ where: "body[" + i + "]", at: i, text: String(t), drawn: near(i) }));
  if (Array.isArray(sc.blocks)) sc.blocks.forEach((b, i) => out.push({ where: "blocks[" + i + "] " + (b.t || ""), at: i, text: (b.h || "") + ". " + (b.body || ""), drawn: near(i) }));
  if (sc.problem) out.push({ where: "problem", text: String(sc.problem), drawn: [] });
  (sc.steps || []).forEach((s, i) => out.push({ where: "steps[" + i + "]", text: [s.say, s.math, s.why].filter(Boolean).join(" | "), drawn: [] }));
  (sc.solution || []).forEach((s, i) => out.push({ where: "solution[" + i + "]", text: [s.say, s.math].filter(Boolean).join(" | "), drawn: [] }));
  return out;
}
function sceneDrawn(sc) {
  const d = [];
  if (sc.viz) d.push("viz:" + sc.viz.type);
  if (sc.flow) d.push("flow");
  if (sc.table) d.push("table");
  (sc.visuals || []).forEach(v => d.push(v.kind + (v.frames ? "(animated)" : "")));
  return d;
}

/* What the words are asking for. Heuristics, deliberately loose: they point the agent at
   a paragraph; the agent still decides whether a picture would teach it better. */
const SIGNALS = [
  ["chart", /\b(density|pdf|pmf|curve|tail|skew|shape|peak|spread|histogram|distribution of|power function|grows|decays|increases|decreases|converge|as n (grows|increases)|larger n)\b/i],
  ["chart(animated)", /\b(as n (grows|increases)|as .{1,20} (grows|increases|shrinks|falls)|in the limit|tends to|approaches|converges?)\b/i],
  ["steps", /\b(first|second|then|next|finally|step \d|procedure|algorithm|recipe|in order|to compute|to find|to test)\b/i],
  ["tree", /(P\([^)]*\|[^)]*\)|\bgiven that\b|\bconditional\b|\bBayes\b|\btotal probability\b|\bbranch|\bdraws? without replacement\b)/i],
  ["anatomy", /[=∝].*[Σ∏∫√^]|\b(each term|the numerator|the denominator|the factor|exponent)\b/i],
  ["compare", /\b(whereas|unlike|in contrast|versus|vs\.?|differ|the difference between|compared with|on the other hand|one-sided|two-sided)\b/i],
  ["flow", /\b(if .{1,40} then|otherwise|reject|decide|choose between|which test|depends on whether)\b/i],
];
function signals(text, where) {
  // worked steps and solutions are already a sequence of moves; only their shape is a hint
  const pool = /^(steps|solution)/.test(where || "") ? SIGNALS.filter(([k]) => k === "chart" || k === "tree") : SIGNALS;
  return pool.filter(([k, re]) => re.test(text) && (k !== "anatomy" || /^(blocks\[\d+\] (formula|def)|body)/.test(where || ""))).map(([k]) => k);
}

function queue(moduleId) {
  const L = load(), rows = [];
  for (const l of L.lessons) {
    const les = l.data, t = L.topics[les.topicId] || {};
    if (moduleId && les.moduleId !== moduleId && t.moduleId !== moduleId) continue;
    let bare = 0, teach = 0, drawn = 0, added = 0;
    for (const sc of les.scenes) {
      if (TEACH.indexOf(sc.kind) < 0) continue;
      teach++;
      const d = sceneDrawn(sc);
      if (d.length) drawn++;
      added += (sc.visuals || []).length;
      // only paragraphs and blocks can hold a visual beside them; worked steps already reveal one move at a time
      for (const u of units(sc)) if (u.at !== undefined && !u.drawn.length && !(u.where.startsWith("body") && sc.viz)) bare += u.text.length;
    }
    const marks = t.marks != null ? t.marks : 1;
    rows.push({ id: les.topicId, title: les.title, marks, teach, drawn, added, bare, score: Math.round(marks * bare / 1000) });
  }
  // lessons never given a visual pass come first; a second pass on the rest comes after
  rows.sort((a, b) => (a.added > 0) - (b.added > 0) || b.score - a.score || a.id.localeCompare(b.id, undefined, { numeric: true }));
  console.log("Lessons by need for visuals: those with no visual pass yet first, then by marks x thousands of characters");
  console.log("of paragraphs and theory blocks with no visual beside them. Take the top line.\n");
  console.log("topic".padEnd(22) + "score".padEnd(7) + "marks".padEnd(7) + "scenes drawn".padEnd(14) + "added".padEnd(7) + "title");
  for (const r of rows) console.log(r.id.padEnd(22) + String(r.score).padEnd(7) + String(r.marks).padEnd(7) +
    (r.drawn + "/" + r.teach).padEnd(14) + String(r.added).padEnd(7) + r.title.slice(0, 60));
  return 0;
}

function lessonFor(topicId) {
  const L = load(), l = L.lessons.find(x => x.data.topicId === topicId);
  if (!l) { console.error("FAILED: no lesson seed has topicId '" + topicId + "'"); process.exit(2); }
  return l;
}

function audit(topicId) {
  const l = lessonFor(topicId), les = l.data;
  console.log(les.title + "  (seed/" + l.stem + ".json)\n");
  les.scenes.forEach((sc, i) => {
    const d = sceneDrawn(sc);
    console.log("[" + i + "] " + sc.id + " " + sc.kind + " — " + sc.title + (d.length ? "   drawn: " + d.join(", ") : "   drawn: nothing"));
    if (TEACH.indexOf(sc.kind) < 0) return;
    for (const u of units(sc)) {
      const sig = signals(u.text, u.where);
      const flag = u.drawn.length ? "  ✓ " + u.drawn.join(",") : sig.length ? "  → " + sig.join(", ") : "";
      console.log("     " + u.where.padEnd(18) + String(u.text.length).padStart(5) + " ch  " +
        u.text.replace(/\s+/g, " ").slice(0, 88) + (u.text.length > 88 ? "…" : "") + flag);
    }
  });
  console.log("\n→ marks what the wording suggests; ✓ a visual already placed there. `at` is the index in brackets.");
  return 0;
}

/* Everything the visual pass needs to read from a lesson, and nothing else: the full text of each
   paragraph and theory block a visual can sit beside, with its `at` index, plus one line per worked
   problem for context. A lesson seed is mostly pool, revision and provenance; this is a fraction of it. */
function extract(topicId) {
  const l = lessonFor(topicId), les = l.data;
  console.log("# " + les.topicId + " — " + les.title + " (seed/" + l.stem + ".json, v" + les.version + ")");
  les.scenes.forEach(sc => {
    if (TEACH.indexOf(sc.kind) < 0) return;
    const d = sceneDrawn(sc);
    console.log("\n## " + sc.id + " " + sc.kind + ": " + sc.title + (d.length ? "  [drawn: " + d.join(", ") + "]" : ""));
    if (sc.viz) console.log("viz " + sc.viz.type + ": " + (sc.viz.caption || ""));
    if (sc.kind === "theory" && sc.body) console.log("(this theory scene also has " + sc.body.length + " body paragraphs; the app does not show them, and at counts blocks)");
    else (sc.body || []).forEach((t, i) => console.log("body[" + i + "] " + t));
    (sc.blocks || []).forEach((b, i) => console.log("blocks[" + i + "] (" + b.t + ") " + (b.h || "") + ". " + (b.body || "")));
    if (sc.problem) console.log("problem: " + sc.problem);
  });
  return 0;
}

/* Load the renderer exactly as the app ships it and draw every visual in every state. */
function renderer() {
  const ctx = { console, Math, JSON, String, Number, Array, Object, isFinite, isNaN, parseFloat, Infinity, NaN };
  vm.createContext(ctx);
  const code = ["src/12-utils.js", "src/31-flow.js", "src/32-math.js", "src/33-visuals.js"]
    .map(f => fs.readFileSync(path.join(ROOT, f), "utf8")).join("\n") +
    "\nthis.visualHTML=visualHTML;this.visChartSVG=visChartSVG;";
  // 12-utils.js touches the DOM in places; run only what the renderer needs if it throws
  try { vm.runInContext(code, ctx); }
  catch (e) {
    const esc = 'const esc=s=>String(s==null?"":s).replace(/[&<>"\']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",\'"\':"&quot;","\'":"&#39;"}[c]));';
    vm.runInContext(esc + ["src/31-flow.js", "src/32-math.js", "src/33-visuals.js"].map(f => fs.readFileSync(path.join(ROOT, f), "utf8")).join("\n") +
      "\nthis.visualHTML=visualHTML;this.visChartSVG=visChartSVG;", ctx);
  }
  return ctx;
}
const BAD = /NaN|Infinity|undefined|[>"(=]null[<")]|\[object Object\]/;

function checkLesson(l, R) {
  const les = l.data, problems = [];
  let n = 0;
  les.scenes.forEach(sc => (sc.visuals || []).forEach((v, i) => {
    n++;
    const key = sc.id + "-" + (v.id || i), where = sc.id + " " + (v.id || "#" + i);
    let html;
    try { html = R.visualHTML(v, key); } catch (e) { problems.push(where + " throws: " + e.message); return; }
    if (!html) problems.push(where + " drew nothing (kind " + v.kind + ")");
    else if (html.includes("could not be drawn")) problems.push(where + " failed to draw");
    const scan = h => { const m = h.replace(/aria-label="[^"]*"/g, "").match(BAD); if (m) problems.push(where + " emits '" + m[0] + "'"); };
    if (html) scan(html);
    (v.frames || []).forEach((f, k) => { try { scan(R.visChartSVG(v, k).svg); } catch (e) { problems.push(where + " frame " + k + " throws: " + e.message); } });
    if (v.kind === "chart") {   // a fixed axis that cuts off data, in any frame
      const ys = [];
      (v.series || []).forEach(s => ys.push(...(s.y || [])));
      (v.frames || []).forEach(f => (f.series || []).forEach(s => ys.push(...(s.y || []))));
      const lo = Math.min(...ys), hi = Math.max(...ys);
      if (v.ymin !== undefined && lo < v.ymin - 1e-9) problems.push(where + " ymin " + v.ymin + " cuts off data down to " + lo);
      if (v.ymax !== undefined && hi > v.ymax + 1e-9) problems.push(where + " ymax " + v.ymax + " cuts off data up to " + hi);
      const xs = (v.x || []).slice();
      (v.series || []).forEach(s => xs.push(...(s.x || [])));
      (v.frames || []).forEach(f => (f.series || []).forEach(s => xs.push(...(s.x || []))));
      if (xs.length) {
        const xl = Math.min(...xs), xh = Math.max(...xs);
        if (v.xmin !== undefined && xl < v.xmin - 1e-9) problems.push(where + " xmin " + v.xmin + " cuts off data down to " + xl);
        if (v.xmax !== undefined && xh > v.xmax + 1e-9) problems.push(where + " xmax " + v.xmax + " cuts off data up to " + xh);
      }
    }
  }));
  return { n, problems };
}

function run(label, cmd, args) {
  const r = cp.spawnSync(cmd, args, { cwd: ROOT, encoding: "utf8" });
  const ok = r.status === 0;
  console.log((ok ? "PASS " : "FAIL ") + label);
  if (!ok) process.stdout.write((r.stdout || "") + (r.stderr || ""));
  return ok;
}

function check(topicId) {
  const R = renderer();
  const targets = topicId === "--all" ? load().lessons.filter(l => l.data.scenes.some(s => s.visuals)) : [lessonFor(topicId)];
  let ok = true;
  for (const l of targets) {
    console.log("== " + l.data.topicId + " (seed/" + l.stem + ".json)");
    ok = run("vcheck.js: structure, and every visual's fields (vVisuals)", "node", ["vcheck.js", "seed/" + l.stem + ".json"]) && ok;
    const { n, problems } = checkLesson(l, R);
    problems.forEach(p => console.log("FAIL " + p));
    console.log((problems.length ? "FAIL " : "PASS ") + n + " visual" + (n === 1 ? "" : "s") + " drawn headlessly, every frame, no NaN/undefined");
    ok = ok && !problems.length;
  }
  if (!targets.length) console.log("no lesson carries visuals yet");
  console.log(ok ? "\nREADY" : "\nNOT READY: fix the FAIL lines above.");
  return ok ? 0 : 1;
}

if (require.main === module) {
  const [cmd, arg] = process.argv.slice(2);
  let code;
  if (cmd === "queue") code = queue(arg);
  else if (cmd === "audit" && arg) code = audit(arg);
  else if (cmd === "extract" && arg) code = extract(arg);
  else if (cmd === "check" && arg) code = check(arg);
  else { console.error("usage: node tools/visuals.js queue [module] | audit <topicId> | extract <topicId> | check <topicId|--all>"); code = 2; }
  process.exit(code);
}
module.exports = { units, signals, renderer, checkLesson };
