#!/usr/bin/env node
/* Measures every Statistics lesson against docs in SPEC.md and writes audits/learn-quality.md: one row per lesson, counted from the seed,
 * so a lesson is never marked better than it is. Run: node tools/learn-quality.js   (--check fails if the file is out of date) */
const fs = require("fs"), path = require("path"), ROOT = path.join(__dirname, ".."), OUT = path.join(ROOT, "audits", "learn-quality.md");
const words = t => (String(t).match(/\S+/g) || []).length, rows = [];
for (const f of fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f))) {
  const L = JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")); if (/^pe\d/.test(L.moduleId)) continue;
  const S = L.scenes, vis = S.flatMap(s => s.visuals || []), own = S.flatMap(s => s.kind === "summary" ? [] : (s.body || []).concat((s.blocks || []).map(b => b.body)));
  rows.push({ id: L.topicId, title: L.title, v: L.version, n: S.length, overview: !!L.overview, vis: vis.length, viz: S.filter(s => s.viz).length,
    parts: vis.filter(v => v.kind === "anatomy").length, bare: S.filter(s => s.kind === "theory" && !s.flow && !s.table && !(s.visuals || []).length).length, long: own.filter(t => words(t) > 75).length,
    cases: S.filter(s => s.scenario && (s.scenario.heads || s.scenario.body.length === 1)).length + "/" + S.filter(s => s.scenario).length });
}
const num = id => id.replace(/\d+$/, d => d.padStart(3, "0")); rows.sort((a, b) => num(a.id) < num(b.id) ? -1 : 1);
const c = f => rows.filter(f).length, sum = k => rows.reduce((a, r) => a + r[k], 0);
const text = "# Learn module: quality of each Statistics lesson\n\nWritten by `node tools/learn-quality.js` from the lessons themselves. Do not edit by hand.\n\n" +
  "- Lessons: " + rows.length + "; with an overview: " + c(r => r.overview) + "\n- Pictures and charts: " + sum("vis") + "; lessons with an interactive chart: " + c(r => r.viz) +
  "\n- Lessons with a formula taken apart piece by piece: " + c(r => r.parts) + "; **still without one: " + c(r => !r.parts) + "**\n- Theory sections with no picture, flow chart or table: " + sum("bare") + "\n- Stored paragraphs over 75 words: " + sum("long") +
  " (the app shows these as shorter ones, split between sentences)\n\n" +
  "| Lesson | Title | Version | Sections | Overview | Pictures | Interactive | Formula breakdowns | Long paragraphs | Cases in steps |\n|---|---|---|---|---|---|---|---|---|---|\n" +
  rows.map(r => "| " + [r.id, r.title.replace(/\|/g, "\\|"), r.v, r.n, r.overview ? "yes" : "no", r.vis, r.viz, r.parts, r.long, r.cases].join(" | ") + " |").join("\n") + "\n";
if (process.argv.includes("--check")) { const ok = fs.existsSync(OUT) && fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") === text; console.log(ok ? "learn-quality.md is current" : "FAILED: run node tools/learn-quality.js"); process.exit(ok ? 0 : 1); }
fs.writeFileSync(OUT, text); console.log(text.split("\n").slice(4, 10).join("\n"));
