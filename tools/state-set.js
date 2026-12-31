#!/usr/bin/env node
/* State SET (State Eligibility Test) papers and what the course has for them.
 *
 *   node tools/state-set.js          per exam: questions and topics, and the topics no lesson teaches
 *   node tools/state-set.js check    exit 1 if the map is broken or seed/meta_exams.json is out of date (npm run check)
 *   node tools/state-set.js write    put the maps into seed/meta_exams.json
 *
 * Kerala (Statistics) and West Bengal (Mathematical Sciences) publish a syllabus of their own, mapped by hand in the files
 * MAPS names. The other State SETs listed in seed/meta_exams.json use the UGC NET or CSIR NET syllabus, so they carry "same"
 * in place of a list of concepts. */
const fs = require("fs"), path = require("path"), { ROOT, readSeed, listSeeds } = require("./seed-docs");
const { textOf } = require("./question-sections");
const MAPS = { "Kerala SET Statistics": "tools/syllabus/kerala-set.txt", "West Bengal SET Mathematical Sciences": "tools/syllabus/west-bengal-set.txt" }, re = p => new RegExp(p, /[A-Z]{2}/.test(p) ? "" : "i");

function parse(text) {
  const rows = [], bad = []; let unit = "";
  for (const l of text.split(/\r?\n/)) {
    if (!l.trim() || l[0] === "#") continue;
    if (l.startsWith("== ")) { unit = l.slice(3).trim(); continue; }
    const c = l.split(/\s+\|(?:\s+|$)/);
    if (c.length < 5) { bad.push("cannot read this row: " + l); continue; }
    const list = s => s.trim() === "-" ? [] : s.trim().split(/\s+/);
    rows.push({ gap: c[0][0] === "!", module: c[0].replace("!", "").trim(), unit, topic: c[1].trim(), cards: list(c[2]), where: list(c[3]), must: c[4].split(/\s+;\s+/).map(s => s.trim()).filter(Boolean) });
  }
  return { rows, bad };
}
function checkRows(rows, lessons, cards) {
  const bad = [], seen = new Set();
  for (const r of rows) {
    const at = r.unit.split(".")[0] + "." + r.module + " " + r.topic + ": ";
    for (const c of r.cards) { if (!cards.has(c)) bad.push(at + "no concept card " + c); if (seen.has(c)) bad.push(at + c + " is named twice"); seen.add(c); }
    if (r.gap) { if (r.cards.length || r.where.length) bad.push(at + "a gap cannot name cards or lessons"); continue; }
    if (!r.where.length || !r.must.length) { bad.push(at + "needs a lesson and a pattern"); continue; }
    let text = "";
    for (const w of r.where) {
      const [t, s] = w.split(":"), L = lessons[t], sc = L && L.scenes.filter(x => x.kind !== "quiz" && (!s || x.id === s));
      if (!sc || !sc.length) bad.push(at + "no section " + w); else text += " " + sc.map(textOf).join(" ");
    }
    for (const p of r.must) if (!re(p).test(text)) bad.push(at + "the lessons do not contain /" + p + "/");
  }
  return bad;
}
function build() {
  const seeds = listSeeds(), lessons = {}; for (const l of seeds.lessons) if (l.data && l.data.topicId) lessons[l.data.topicId] = l.data;
  const cards = new Set(readSeed("meta_concepts.json").concepts.map(c => c.id)), exams = readSeed("meta_exams.json").exams;
  const maps = Object.entries(MAPS).map(([name, file]) => {
    const { rows, bad } = parse(fs.readFileSync(path.join(ROOT, file), "utf8"));
    bad.push(...checkRows(rows, lessons, cards));
    return { name, rows, bad, want: { concepts: rows.flatMap(r => r.cards).sort(), missing: rows.filter(r => r.gap).map(r => r.topic) } };
  });
  return { maps, exams, seeds };
}
module.exports = { parse, checkRows };
if (require.main === module) {
  const mode = process.argv[2] || "", { maps, exams, seeds } = build(), of = n => exams.find(e => e.name === n), general = [];
  if (mode === "write") {
    const f = path.join(ROOT, "seed/meta_exams.json"), d = JSON.parse(fs.readFileSync(f, "utf8"));
    for (const m of maps) {
      const e = d.exams.find(e => e.name === m.name); if (!e) throw new Error("seed/meta_exams.json has no entry named " + m.name);
      Object.assign(e, m.want);
    }
    fs.writeFileSync(f, JSON.stringify(d, null, 1) + "\n");
  } else for (const m of maps) {
    const e = of(m.name);
    if (!e || JSON.stringify([e.concepts, e.missing]) !== JSON.stringify([m.want.concepts, m.want.missing])) m.bad.push("seed/meta_exams.json is out of date: run node tools/state-set.js write");
  }
  for (const e of exams) if (e.same && !(of(e.same) || {}).concepts) general.push(e.name + ': "same" names no exam with concepts: ' + e.same);
  if (!mode) for (const e of exams.filter(e => e.set)) {
    const own = new Set((e.same ? of(e.same) : e).concepts), n = seeds.qsets.reduce((s, x) => s + x.data.items.filter(q => own.has(q.concept)).length, 0);
    console.log(e.name + ": " + n + " questions on " + own.size + " concepts" + (e.same ? " (the " + e.same + " syllabus)" : ""));
  }
  for (const m of maps) {
    if (!mode) console.log("\n" + m.name + ", topics that no lesson teaches:\n" + (m.rows.filter(r => r.gap).map(r => "  " + r.unit.split(".")[0] + "." + r.module + "  " + r.topic).join("\n") || "  none"));
    m.bad.forEach(b => console.error("  " + b));
    console.log(m.name + ": " + m.rows.length + " topics, " + m.rows.filter(r => !r.gap).length + " taught, " + m.want.missing.length + " not taught, " + m.bad.length + " errors");
  }
  general.forEach(b => console.error("  " + b));
  process.exit(general.length || maps.some(m => m.bad.length) ? 1 : 0);
}
