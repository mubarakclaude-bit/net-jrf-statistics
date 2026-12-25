#!/usr/bin/env node
/* The question-bank audit: one row per question, scored on the same scale every time, so improvement can be measured.
 *
 *   node tools/question-audit.js                 summary, by module
 *   node tools/question-audit.js --write         also write reports/question_audit.csv (the inventory) and .json (the summary)
 *   node tools/question-audit.js --weak <n>      the n weakest sets
 *   node tools/question-audit.js --set <stem>    every question of one set, with what it lacks
 *
 * The score is computed from what the learner is actually shown. It CANNOT see whether the mathematics is right: that is
 * recorded separately, by `checked` on the item, when someone has re-solved the question (tools/teach.js writes it).
 * A question without `checked` is therefore never COMPLETE here, whatever it scores. "Not checked" means "no independent
 * re-solution is recorded in this field", not "wrong": older sets were checked by their verify_*.py scripts. */
const fs = require("fs"), path = require("path");
const { ROOT, buildDocs } = require("./seed-docs");

// the app's own formula renderer, run outside the browser
const src = f => fs.readFileSync(path.join(ROOT, "src", f), "utf8");
const draw = Function("S", "topNo", src("12-utils.js").split("\n")[2] + "\n" + src("32-math.js") + "\nreturn t => displayText(t || '')")({}, () => "");
/* what to do next with a question: the inventory's "required action" */
const actionOf = a => a.status === "NEEDS_MANUAL_VERIFICATION" ? "Verify by hand" : a.need.includes("maths layout") ? "Correct layout" : a.need.includes("lesson") ? "Add lesson" : a.need.includes("steps") ? "Rewrite steps" : a.need.includes("other options") ? "Add option notes" : "Retain";
const LETTERS = ["A", "B", "C", "D"];
const words = s => String(s || "").split(/\s+/).filter(Boolean).length;
const norm = s => String(s || "").toLowerCase().replace(/[\s.,;:]+/g, " ").trim();
function examOf(set, q) {
  const s = set + " " + q.id;
  const y = q.year || (/(20[12]\d)/.exec(set) || [])[1] || (/gate25/.test(set) ? 2025 : "") || (/j26/.test(s) ? 2026 : "");
  if (/csir/.test(s)) return ["CSIR NET", y];
  if (/gate/.test(s)) return ["GATE", y];
  if (/jam/.test(s)) return ["IIT JAM", y];
  if (/pyq_j26/.test(set)) return ["UGC NET", 2026];
  if (/pyq_variants/.test(set)) return ["Variant of UGC NET", y];
  return ["Practice", ""];
}
function wrongLetters(q) { return LETTERS.slice(0, (q.options || []).length).filter(l => l !== q.answer); }
function audit(q, set, src, ctx) {
  const steps = (q.work || []).filter(s => !/^so\s+[A-D]\.?$/i.test(s.trim()));
  const c = q.concept && ctx.concepts[q.concept], text = [q.explanation, ...(q.work || [])].join(" ");
  const need = [];
  // conceptual clarity, 15
  const clarity = (c ? 9 : 0) + (q.asked ? 3 : 0) + (words(q.explanation) >= 12 ? 3 : words(q.explanation) >= 6 ? 1 : 0);
  if (!c) need.push("concept");
  if (!q.asked) need.push("asked");
  // step by step, 20: real steps, each saying more than a bare symbol
  const full = steps.filter(s => words(s) >= 5).length;
  const stepScore = Math.min(20, Math.min(steps.length, 3) * 3 + Math.min(full, 3) * 3 + (steps.some(s => /^[A-Z][^:]{0,28}:\s/.test(s)) ? 2 : 0));
  if (stepScore < 14) need.push("steps");
  // formatting, 10: judged on what the app draws, so markup the renderer handles is not a fault. In R code ^ is an operator.
  const code = /^rprog/.test(q.concept || "") || /<-/.test(q.stem);
  const latex = q.concept === "rprog-t9.latex";   // there the LaTeX source is the subject
  const drawn = [q.stem, q.explanation, ...(q.work || []), ...(q.options || []), ...(q.statements || [])].map(t => draw(t).replace(/<[^>]+>/g, "")).join("\n");
  const fmt = !latex && /[\uFFFD]|\$\$|\\frac|\bNaN\b/.test(drawn.replace(/NaN/g, code ? "" : "NaN")) || (!code && !latex && /\^|_\{/.test(drawn)) ? 0 : 10;
  if (!fmt) need.push("maths layout");
  // visual, 10: a chart, an elimination grid or a drawing in the lesson it links to
  const vis = q.viz ? 10 : q.verdicts ? 8 : c ? 6 : 3;
  // exam strategy, 10
  const strat = (c && c.spot ? 4 : 0) + (c && (c.mistakes || []).length >= 2 ? 3 : 0) + (/\b(Shortcut|Trap):/.test(text) || (c && c.shortcut) ? 3 : 0);
  // why the others are wrong: part of explanation quality; counted inside mathematical correctness as "justified"
  const wrong = wrongLetters(q), noted = q.verdicts || !q.options.length || q.format === "match" || q.format === "order" ? wrong.length : wrong.filter(l => (q.optNotes || {})[l]).length;
  if (noted < wrong.length) need.push("other options");
  const correct = (q.checked ? 15 : 5) + (wrong.length ? Math.round(10 * noted / wrong.length) : 10);
  const lesson = ctx.hasLesson(q);
  if (!lesson) need.push("lesson");
  const map = lesson ? 5 : 0, source = q.checked ? 5 : examOf(set, q)[1] || src === "mastery" ? 3 : 1;
  const score = correct + clarity + stepScore + fmt + vis + strat + map + source;
  const status = !q.checked ? (c ? "AUDITED" : "NOT_AUDITED") : q.checked.status === "manual" ? "NEEDS_MANUAL_VERIFICATION" : need.length || score < 80 ? "ANSWER_VERIFIED" : "COMPLETE";
  return { score, need, status, exam: examOf(set, q), lesson };
}
function run() {
  const { docs, index } = buildDocs(), T = index.topics;
  const concepts = {}; ((docs["meta/concepts"] || {}).concepts || []).forEach(c => concepts[c.id] = c);
  const topicsOf = t => String(t || "").split(/\s+·\s+/).filter(x => T[x]);
  const bySrc = {}, byQid = {};
  for (const t in T) for (const a of T[t].anchors || []) (bySrc[a] = bySrc[a] || []).push(t);
  for (const k in docs) if (k.startsWith("qsets/")) for (const q of docs[k].items) if (q.questionId) byQid[q.questionId] = topicsOf(q.topic);
  const lessonsOf = q => { const m = /^([a-z0-9]+)-q0*(\d+)$/.exec(q.id), k = q.srcQ ? (q.srcPaper || "j26") + ":" + q.srcQ : m ? m[1] + ":" + +m[2] : "";
    const a = topicsOf(q.topic); return a.length ? a : bySrc[k] || byQid[q.srcQid] || (q.concept && concepts[q.concept] ? [concepts[q.concept].topic] : []); };
  const ctx = { concepts, hasLesson: q => lessonsOf(q).length > 0 }, taught = require("./lesson-coverage").coverage(docs);
  const rows = [], seen = {};
  for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/")).sort()) { const d = docs[k], set = k.slice(6);
    for (const q of d.items) { const a = audit(q, set, d.source, ctx);
      const key = norm(q.stem) + "|" + (q.statements || []).map(norm).join("|") + "|" + (q.options || []).map(norm).sort().join("|");
      const dup = seen[key] || ""; if (!dup) seen[key] = q.id;
      rows.push({ id: q.id, set, module: q.moduleId || d.moduleId, lessons: lessonsOf(q).join(" "), topics: lessonsOf(q), concept: q.concept || "", exam: a.exam[0], year: a.exam[1], format: q.format, answer: q.answer, score: a.score, status: a.status, rendering: a.need.includes("maths layout") ? "fail" : "pass", lessonAvailable: a.lesson ? "yes" : "no", lessonAdequate: (taught[q.concept] || {}).adequate || "not assessed", action: actionOf(a), need: a.need.join("; "), dup, q }); } }
  return rows;
}
const tally = (rows, f) => rows.filter(f).length;
function summary(rows) {
  const g = r => ({ questions: r.length, meanScore: +(r.reduce((s, x) => s + x.score, 0) / r.length).toFixed(1), at80: tally(r, x => x.score >= 80),
    checked: tally(r, x => x.q.checked), complete: tally(r, x => x.status === "COMPLETE"), manual: tally(r, x => x.status === "NEEDS_MANUAL_VERIFICATION"),
    noConcept: tally(r, x => /concept/.test(x.need)), thinSteps: tally(r, x => /steps/.test(x.need)), noOptionNotes: tally(r, x => /other options/.test(x.need)),
    noLesson: tally(r, x => /lesson/.test(x.need)), layout: tally(r, x => /maths layout/.test(x.need)), charts: tally(r, x => x.q.viz), duplicates: tally(r, x => x.dup) });
  const by = {}; for (const x of rows) (by[x.module] = by[x.module] || []).push(x);
  return { all: g(rows), modules: Object.fromEntries(Object.keys(by).sort().map(m => [m, g(by[m])])) };
}
module.exports = { run, summary, audit, wrongLetters };
if (require.main === module) {
  const arg = n => { const i = process.argv.indexOf(n); return i < 0 ? null : process.argv[i + 1]; };
  const rows = run(), S = summary(rows);
  if (arg("--set")) { for (const r of rows.filter(r => r.set === arg("--set"))) console.log(r.score, r.id, r.status, "|", r.need); process.exit(0); }
  if (arg("--weak")) { const by = {}; for (const r of rows) (by[r.set] = by[r.set] || []).push(r.score);
    Object.entries(by).map(([k, v]) => [k, v.length, v.reduce((a, b) => a + b) / v.length]).sort((a, b) => a[2] - b[2]).slice(0, +arg("--weak")).forEach(x => console.log(x[2].toFixed(1), x[0], x[1])); process.exit(0); }
  console.log("module".padEnd(14) + Object.keys(S.all).join(" "));
  for (const [m, v] of [...Object.entries(S.modules), ["ALL", S.all]]) console.log(m.padEnd(14) + Object.entries(v).map(([k, x]) => String(x).padStart(k.length)).join(" "));
  if (process.argv.includes("--write")) {
    const cols = ["id", "set", "module", "lessons", "concept", "exam", "year", "format", "answer", "score", "status", "rendering", "lessonAvailable", "lessonAdequate", "action", "need", "dup"];
    const cell = v => { v = String(v == null ? "" : v); return /[",\n]/.test(v) ? '"' + v.replace(/"/g, '""') + '"' : v; };
    fs.writeFileSync(path.join(ROOT, "reports/question_audit.csv"), [cols.join(","), ...rows.map(r => cols.map(c => cell(r[c])).join(","))].join("\n") + "\n");
    fs.writeFileSync(path.join(ROOT, "reports/question_audit.json"), JSON.stringify(S, null, 1) + "\n");
    console.log("wrote reports/question_audit.csv and .json");
  }
}
