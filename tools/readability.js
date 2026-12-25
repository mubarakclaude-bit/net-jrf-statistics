#!/usr/bin/env node
/* The readability and visual-density audit: every scene of every lesson, measured the same way.
 *
 *     npm run readability                     lessons ranked by need, and totals
 *     npm run readability -- <topicId>        one lesson: every paragraph or step worth rewriting, with its text
 *     npm run readability -- --module <id>    one module, ranked
 *     npm run readability -- --write          also write audits/readability/{scenes.csv,README.md}
 *
 * It measures; it does not judge. The 1-5 figures are computed from the counts beside them (see score()), so they say
 * where to look, not whether the teaching or the mathematics is right. That needs a reader. There is no pass mark. */
const fs = require("fs"), path = require("path");
const { ROOT, readSeed, listSeeds } = require("./seed-docs");
const words = t => (String(t || "").match(/\S+/g) || []).length;
const LONG = 90, MED = 60, DENSE_REL = 4;
const TEACH = new Set(["foundation", "intuition", "explore", "theory", "worked", "completion", "guided"]);
const rel = t => (String(t).match(/[=≤≥≈∝~]/g) || []).length;
const BANNED = /\b(clearly|obviously|recall that|as we know|it is easy to see|trivially)\b/i;

/* the app shows "(a) … (b) …" one part to a line (partLines, src/45-learn.js) */
const asShown = t => /\(a\)\s/.test(t) ? String(t).replace(/([.;:,?!)])\s+(?=\([a-h]\)\s)/g, "$1\n") : t;
/* every run of prose the learner reads as one block; an authored line break starts a new one */
function prose(sc) {
  const out = [], add = (where, t) => String(t || "").split(/\n+/).forEach(x => { if (words(x) > 2) out.push({ where, text: x.trim(), n: words(x), rel: rel(x), eq: /^\s{2,}/.test(x) }); });
  if (sc.kind !== "theory" && sc.kind !== "summary") (sc.body || []).forEach((t, i) => add("body[" + i + "]", t));
  (sc.blocks || []).forEach((b, i) => add("blocks[" + i + "]", b.body));
  if (sc.problem) add("problem", asShown(sc.problem));
  for (const k of ["steps", "solution"]) (sc[k] || []).forEach((s, i) => { add(k + "[" + i + "].say", s.say); add(k + "[" + i + "].why", s.why); });
  if (sc.after) add("after", asShown(sc.after));
  if (sc.aside) add("aside", sc.aside.body);
  if (sc.scenario) (sc.scenario.body || []).forEach((t, i) => add("scenario[" + i + "]", t));
  (sc.items || []).forEach((it, i) => [].concat(it.refresh || []).forEach((t, k) => add("items[" + i + "].refresh[" + k + "]", t)));
  return out;
}
const visuals = sc => (sc.visuals || []).length + (sc.viz ? 1 : 0) + (sc.flow ? 1 : 0) + (sc.table ? 1 : 0);
/* longest run of teaching paragraphs with nothing between them */
function longestRun(sc) {
  if (sc.kind === "theory" || !Array.isArray(sc.body)) return 0;       // theory blocks are already separate, headed units
  const at = new Set((sc.visuals || []).map(v => v.at)); let best = 0, run = 0;
  sc.body.forEach((t, i) => { run++; best = Math.max(best, run); if (at.has(i)) run = 0; });
  return best;
}
const cl = x => Math.max(1, Math.min(5, Math.round(x)));
function scene(sc) {
  const P = prose(sc).filter(p => !p.eq), main = P.filter(p => !/^(scenario|items)/.test(p.where));
  const long = P.filter(p => p.n > LONG), med = P.filter(p => p.n > MED && p.n <= LONG), dense = P.filter(p => p.rel >= DENSE_REL && p.n > 45);
  const longest = Math.max(0, ...P.map(p => p.n)), avg = P.length ? P.reduce((s, p) => s + p.n, 0) / P.length : 0;
  const run = longestRun(sc), vis = visuals(sc), total = main.reduce((s, p) => s + p.n, 0);
  const eq = (sc.steps || []).concat(sc.solution || []).filter(s => s.math).length + (sc.blocks || []).filter(b => b.t === "formula").length +
    prose(sc).filter(p => p.eq).length;
  const interactive = (sc.viz ? 1 : 0) + (sc.visuals || []).filter(v => v.frames || v.kind === "steps").length + (sc.ask && sc.ask.q ? 1 : 0) +
    (sc.steps || []).filter(s => s.blank).length + (sc.hints || []).length + (sc.kind === "recall" || sc.kind === "trapcheck" ? (sc.items || []).length : 0);
  const bare = TEACH.has(sc.kind) && !["worked", "completion", "guided"].includes(sc.kind) && !vis && total > 180;
  const density = long.length || run > 5 ? "High" : med.length > 1 || run > 3 ? "Medium" : "Low";
  const issue = long.length ? long.length + " passage(s) over " + LONG + " words (longest " + longest + ")" : dense.length ? dense.length + " passage(s) with " + DENSE_REL + "+ relations inside prose" :
    run > 5 ? run + " paragraphs in a row with no break" : bare ? total + " words and nothing drawn" : med.length > 1 ? med.length + " passages over " + MED + " words" : "";
  const fix = long.length ? "Split into one idea per line; set the algebra on its own lines" : dense.length ? "Set each relation on its own line and say what it means" :
    run > 5 ? "Place a visual or merge repeated points" : bare ? "Add the picture the text describes" : med.length > 1 ? "Tighten" : "";
  return { P, long, med, dense, longest, avg, run, vis, total, eq, interactive, bare, density, issue, fix,
    clarity: cl(5 - long.length * 1.5 - med.length * .4 - Math.max(0, run - 3) * .4), maths: cl(5 - dense.length * 1.2),
    banned: P.filter(p => BANNED.test(p.text)).length };
}
/* sentences that say nearly the same thing twice in one lesson */
function repeats(les) {
  const S = []; les.scenes.forEach(sc => { if (TEACH.has(sc.kind)) prose(sc).forEach(p => p.text.split(/(?<=[.!?])\s+/).forEach(t => { const w = new Set(t.toLowerCase().match(/[a-z]{4,}/g) || []); if (w.size >= 7) S.push([sc.id, t, w]); })); });
  const out = [];
  for (let i = 0; i < S.length; i++) for (let j = i + 1; j < S.length; j++) { let c = 0; S[i][2].forEach(x => { if (S[j][2].has(x)) c++; }); if (c / (S[i][2].size + S[j][2].size - c) >= .7) out.push([S[i][0], S[j][0], S[i][1]]); }
  return out;
}
function all() {
  const marks = {}; readSeed("catalog.json").modules.forEach(m => (m.topics || []).forEach(t => { marks[t.id] = t.marks != null ? t.marks : 1; }));
  return listSeeds().lessons.filter(l => l.data && l.data.topicId).map(l => {
    const les = l.data, sc = les.scenes.map(s => [s, scene(s)]), sum = f => sc.reduce((a, x) => a + f(x[1]), 0);
    const r = { id: les.topicId, mod: les.moduleId, title: les.title, stem: l.stem, les, sc, long: sum(x => x.long.length), med: sum(x => x.med.length), dense: sum(x => x.dense.length),
      run: Math.max(...sc.map(x => x[1].run)), vis: sum(x => x.vis), words: sum(x => x.P.reduce((a, p) => a + p.n, 0)), bare: sum(x => x.bare ? 1 : 0), rep: repeats(les), banned: sum(x => x.banned),
      longest: Math.max(...sc.map(x => x[1].longest)), eq: sum(x => x.eq), inter: sum(x => x.interactive), worked: les.scenes.filter(s => s.kind === "worked").length };
    r.need = r.long * 5 + r.dense * 3 + r.med + r.bare * 2 + r.rep.length * 2 + r.banned * 2 + Math.max(0, r.run - 4);
    r.marks = marks[les.topicId] || 1; return r;
  });
}
const row = r => r.id.padEnd(18) + [r.need, r.long, r.dense, r.med, r.longest, r.run, r.vis, r.bare, r.rep.length, r.banned].map(x => String(x).padEnd(8)).join("") + r.title.slice(0, 44);
const HEAD = "topic".padEnd(18) + ["need", "long", "dense", "medium", "longest", "run", "visuals", "bare", "repeats", "banned"].map(x => x.padEnd(8)).join("") + "title";
function totals(R) {
  const s = f => R.reduce((a, r) => a + f(r), 0);
  return R.length + " lessons, " + s(r => r.les.scenes.length) + " scenes, " + s(r => r.words) + " words of teaching prose; " + s(r => r.long) + " passages over " + LONG + " words, " +
    s(r => r.dense) + " maths-dense, " + s(r => r.med) + " of " + (MED + 1) + "-" + LONG + " words; " + s(r => r.vis) + " visuals, " + s(r => r.bare) + " text-heavy scenes with none; " + s(r => r.rep.length) + " repeated sentences; " + s(r => r.banned) + " banned phrases";
}
function write(R) {
  const dir = path.join(ROOT, "audits", "readability"); fs.mkdirSync(dir, { recursive: true });
  const q = v => /[",\n]/.test(String(v)) ? '"' + String(v).replace(/"/g, '""') + '"' : String(v);
  const L = ["topic_id,lesson_id,scene_id,scene_type,paragraph_density,readability_1to5,maths_layout_1to5,visual_opportunity,avg_paragraph,longest_paragraph,paragraphs_in_a_row,equations,visuals,interactions,words,main_issue,proposed_improvement,status"];
  R.forEach(r => r.sc.forEach(([s, x]) => L.push([r.id, r.les.id, s.id, s.kind, x.density, x.clarity, x.maths, x.vis ? "Has " + x.vis : x.bare ? "Yes" : "None", Math.round(x.avg), x.longest, x.run, x.eq, x.vis, x.interactive, x.total, x.issue, x.fix, x.issue ? "Rewrite" : "Audited"].map(q).join(","))));
  fs.writeFileSync(path.join(dir, "scenes.csv"), L.join("\n") + "\n");
  fs.writeFileSync(path.join(dir, "README.md"), "# Readability audit\n\nGenerated by `npm run readability -- --write`. Do not edit. The scores are computed from the counts, not a reader's judgement\n(`tools/readability.js`). `scenes.csv` has one row per scene.\n\n" + totals(R) + ".\n\n```\n" + HEAD + "\n" + R.map(row).join("\n") + "\n```\n");
  console.log("wrote audits/readability/scenes.csv and README.md");
}
if (require.main === module) {
  const a = process.argv.slice(2); let R = all();
  if (a[0] && !a[0].startsWith("--")) {
    const r = R.find(x => x.id === a[0]); if (!r) { console.error("FAILED: no lesson for " + a[0]); process.exit(2); }
    console.log(HEAD + "\n" + row(r) + "\n");
    r.sc.forEach(([s, x]) => { const S = new Set([...x.long, ...x.dense]); x.P.forEach(p => { if (S.has(p)) console.log("seed/" + r.stem + ".json " + s.id + " " + p.where + " (" + p.n + " words, " + p.rel + " relations)\n  " + p.text + "\n"); }); });
    r.rep.forEach(x => console.log("REPEATED in " + x[0] + " and " + x[1] + ": " + x[2]));
  } else {
    if (a[0] === "--module") R = R.filter(r => r.mod === a[1]);
    R.sort((x, y) => y.need - x.need || x.id.localeCompare(y.id, undefined, { numeric: true }));
    console.log(HEAD + "\n" + R.map(row).join("\n") + "\n\n" + totals(R));
    if (a.includes("--write")) write(R);
  }
}
module.exports = { all, scene, prose };
