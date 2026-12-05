#!/usr/bin/env node
/* Explanations in the Question bank, drill and mock review (src/52-bank.js: explSplit, explHTML, srcKeyOf,
 * lessonsFor, learnRow), against the real seed and the built lesson index.
 *
 *   1. meta/lessons carries each lesson's anchors as "paper:q" keys (tools/seed-docs.js)
 *   2. every June 2026 question, and every variant built on one, resolves to at least one lesson
 *   3. explSplit never loses, adds or reorders text: body + tagged sentences rebuild the original
 *   4. explHTML keeps every visible character of every bank explanation (formula layout is display only)
 *   5. learnRow renders one button per lesson, at most two, each opening the lesson by topic id
 * Run:  npm run build && node tests/explain.test.js   (exit 1 on any failure). No browser needed. */
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, ".."), SITE = path.join(ROOT, "site");
if (!fs.existsSync(path.join(SITE, "data.json"))) { console.error("FAILED: site/ is not built. Run: npm run build"); process.exit(2); }
const results = [];
const check = (name, ok, detail) => { results.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + name + (ok || !detail ? "" : "  — " + detail)); };

const data = JSON.parse(fs.readFileSync(path.join(SITE, "data.json"), "utf8"));
const docs = data.docs || data;
const read = f => fs.readFileSync(path.join(ROOT, "src", f), "utf8");
// The helpers under test, with the real esc and the real formula renderer. topNo needs the catalog numbering, which is
// not what is tested here, so it is stubbed.
const S = { lessonIdx: docs["meta/lessons"] };
const api = Function("S", "topNo",
  read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\n" + read("52-bank.js").slice(read("52-bank.js").indexOf("const XTAGS")) +
  "\nreturn {esc, richText, mathBare, mathVis, explSplit, explHTML, srcKeyOf, lessonsFor, learnRow};")(S, () => "");

/* 1 */
const T = S.lessonIdx.topics;
const anchored = Object.keys(T).filter(t => (T[t].anchors || []).length);
check("meta/lessons lists anchors as paper:q keys", anchored.length > 0 && anchored.every(t => T[t].anchors.every(k => /^[a-z0-9]+:\d+$/.test(k))),
  anchored.length + " lessons with anchors");

/* 2 */
const paper = docs["qsets/pyq_j26_full"];
const noLesson = paper.items.filter(q => !api.lessonsFor({ ...q, source: paper.source }).length).map(q => q.id);
check("all 50 June 2026 questions have a lesson", paper.items.length === 50 && !noLesson.length, noLesson.join(" "));
const variants = Object.keys(docs).filter(k => /^qsets\/[a-z]+_pyq_variants$/.test(k));
let vTotal = 0; const vMiss = [];
for (const k of variants) for (const q of docs[k].items) { vTotal++; if (!api.lessonsFor(q).length) vMiss.push(q.id); }
check("every June 2026 variant (" + vTotal + ") has a lesson", vTotal >= 500 && !vMiss.length, vMiss.slice(0, 5).join(" "));
check("a question with no source has no lesson link", api.lessonsFor({ id: "x1", source: "variant" }).length === 0 && api.learnRow({ id: "x1" }) === "");

/* 3 and 4, over every explanation in every question set */
let n = 0, lost = [], drift = [], tagged = 0;
const norm = s => String(s).replace(/\s+/g, " ").trim();
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items || []) {
  const e = q.explanation; if (!e) continue; n++;
  const x = api.explSplit(e);
  tagged += x.tags.length;
  // rebuild: body sentences in place, tagged sentences carry their label back
  const parts = norm(e).split(/(?<=[.!?])\s+(?=[A-Z(“"'])/);
  const rebuilt = parts.filter(p => !/^(Shortcut|Trap|Check):\s*\S/.test(p)).join(" ");
  if (norm(x.body) !== rebuilt) lost.push(q.id);
  const tagText = x.tags.map(t => t[0] + ": " + t[1]);
  if (tagText.some(t => parts.indexOf(t) < 0)) lost.push(q.id);
  const html = api.explHTML(e);
  const vis = api.mathBare(api.mathVis(html.replace(/<b>(Shortcut|Trap|Check)<\/b>/g, "")));
  // richText's own guarantee: what is shown equals the source text (it compares against the raw string)
  if (vis !== api.mathBare(x.body + x.tags.map(t => t[1]).join(""))) drift.push(q.id);
}
check("explSplit keeps every sentence, in order (" + n + " explanations, " + tagged + " tagged sentences)", !lost.length, lost.slice(0, 5).join(" "));
check("explHTML keeps every visible character", !drift.length, drift.slice(0, 5).join(" "));
const sample = api.explSplit("ρ₂ = 0.25. Trap: the sign. Shortcut: factor (1 − B). Official answer C.");
check("tags are lifted and the rest stays in order",
  sample.body === "ρ₂ = 0.25. Official answer C." && sample.tags.length === 2 && sample.tags[0][0] === "Trap" && sample.tags[1][0] === "Shortcut");
check("a sentence that only mentions a trap is not a tag", api.explSplit("This is the usual trap: careful.").tags.length === 0);

/* 5 */
const two = paper.items.find(q => api.lessonsFor({ ...q, source: "pyq" }).length >= 2);
const row = api.learnRow({ ...two, source: "pyq" });
const btns = row.match(/data-topic="[a-z0-9]+-[a-z0-9]+"/g) || [];
check("learnRow shows one button per lesson, at most two, opening by topic id", btns.length === 2 && btns.every(b => T[b.slice(12, -1)]), row.slice(0, 120));

const failed = results.filter(r => !r).length;
console.log((failed ? "FAILED: " + failed : "all " + results.length) + " explanation checks" + (failed ? "" : " passed"));
process.exit(failed ? 1 : 0);
