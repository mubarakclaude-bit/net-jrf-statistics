#!/usr/bin/env node
/* The coverage matrix for Statistics: official syllabus -> subtopic -> lesson -> section -> questions.
 *
 *   node tools/coverage.js                 the measures, each on its own, and every gap
 *   node tools/coverage.js check           exit 1 if the breakdown, the sections or the question links are broken (CI)
 *   node tools/coverage.js topic <id>      everything about one subtopic
 *   node tools/coverage.js question <id>   where the lesson teaches what a question needs
 *   node tools/coverage.js write [--out <dir>]   write the matrix and the reports (default: .cache/coverage/)
 *
 * tools/syllabus/official-107.txt   the official text
 * tools/syllabus/topics-107.txt     its subtopics and the sections that teach them, by hand; the format is explained there
 * tools/syllabus/practice-107.txt   practice the comparison of words cannot see, by hand: other words, or another lesson
 * tools/question-sections.js        which section a question needs, found by comparing words
 *
 * What the words mean. "Taught": the named sections exist, are teaching sections, and contain every idea listed for the
 * subtopic. "Practised": the lesson solves a problem that uses at least half of those ideas, or practice-107.txt names one. "Pictured": one of the sections
 * has a drawing. "Asked": bank questions lead to one of the sections. None of these says that a learner understands, and
 * they are never added up into one percentage. */
const fs = require("fs"), path = require("path"), { ROOT, buildDocs } = require("./seed-docs");
const { indexer, textOf, TEACH, PRACTICE } = require("./question-sections");
const DIR = path.join(ROOT, "tools/syllabus"), KINDS = new Set(["concept", "theorem", "formula", "method", "fact"]);
const read = f => fs.readFileSync(path.join(DIR, f), "utf8").split(/\r?\n/).filter(l => l.trim() && l[0] !== "#");
const re = p => new RegExp(p, /[A-Z]{2}/.test(p) ? "" : "i");

function official(lines) {
  const u = {}; let k;
  for (const l of lines) { const m = l.match(/^== (\w+): (.*)/); if (m) u[k = m[1]] = { title: m[2], text: "" }; else u[k].text += (u[k].text ? " " : "") + l.trim(); }
  return u;
}
function topics(lines) {
  const rows = [], phrases = [], bad = []; let unit = "", phrase = null;
  for (const l of lines) {
    if (l.startsWith("== ")) { unit = l.slice(3).trim(); phrase = null; continue; }
    if (l.startsWith("= ")) { phrases.push(phrase = { unit, text: l.slice(2).trim(), rows: 0 }); continue; }
    const c = l.split(/\s+\|(?:\s+|$)/);     // " | " separates the columns; a "|" inside a pattern has no spaces round it
    if (c.length < 5 || !phrase) { bad.push("cannot read this row: " + l); continue; }
    phrase.rows++;
    rows.push({ id: c[0].trim().replace(/^[!+]+/, ""), gap: /^\+?!/.test(c[0].trim()), beyond: /^!?\+/.test(c[0].trim()), unit, official: phrase.text, kind: c[1], name: c[2], must: c[4].split(/\s+;\s+/).map(s => s.trim()).filter(Boolean), needs: (c[5] || "").trim().split(/\s+/).filter(Boolean),
      where: c[3].trim() === "-" ? [] : c[3].trim().split(/\s+/).flatMap(w => { const [t, s] = w.split(":"); return (s || "").split(",").map(x => ({ lesson: t, section: x })); }) });
  }
  return { rows, phrases, bad };
}
/* every word of the official text must be claimed by a phrase, in order; only punctuation may be left between phrases */
function unclaimed(off, phrases) {
  const out = [];
  for (const u in off) {
    let at = 0; const t = off[u].text;
    for (const p of phrases.filter(p => p.unit === u)) {
      const i = t.indexOf(p.text, at);
      if (i < 0) { out.push(u + ": not in the official text, or out of order: \"" + p.text + "\""); continue; }
      const gap = t.slice(at, i); if (/[\p{L}\p{N}]/u.test(gap)) out.push(u + ": no row covers \"" + gap.trim() + "\"");
      at = i + p.text.length;
    }
    if (/[\p{L}\p{N}]/u.test(t.slice(at))) out.push(u + ": no row covers \"" + t.slice(at).trim() + "\"");
  }
  for (const p of phrases) { if (!off[p.unit]) out.push("unknown unit " + p.unit); if (!p.rows) out.push(p.unit + ": no subtopic under \"" + p.text + "\""); }
  return out;
}
function circles(rows) {
  const by = Object.fromEntries(rows.map(r => [r.id, r])), state = {}, out = [];
  const go = (id, trail) => { if (state[id] === 2 || !by[id]) return; if (state[id] === 1) { out.push(trail.slice(trail.indexOf(id)).concat(id).join(" -> ")); return; }
    state[id] = 1; by[id].needs.forEach(n => go(n, trail.concat(id))); state[id] = 2; };
  rows.forEach(r => go(r.id, [])); return out;
}

function build(docs, src) {
  docs = docs || buildDocs().docs; src = src || { official: read("official-107.txt"), topics: read("topics-107.txt"), practice: read("practice-107.txt") };
  const errors = [], off = official(src.official), { rows, phrases, bad } = topics(src.topics); errors.push(...bad);
  const mods = new Set(docs["meta/catalog"].modules.filter(m => (m.subject || "statistics") === "statistics" && m.paper === 2).map(m => m.id));
  const L = {}, cards = {};
  for (const k in docs) if (k.startsWith("lessons/") && mods.has(docs[k].moduleId)) L[docs[k].topicId] = docs[k];
  for (const c of docs["meta/concepts"].concepts) cards[c.id] = c;
  errors.push(...unclaimed(off, phrases));
  const ids = new Set();
  for (const r of rows) {
    if (ids.has(r.id)) errors.push(r.id + ": used twice"); ids.add(r.id);
    if (!KINDS.has(r.kind)) errors.push(r.id + ": unknown kind " + r.kind);
  }
  for (const r of rows) for (const n of r.needs) if (!ids.has(n)) errors.push(r.id + ": needs an unknown subtopic, " + n);
  for (const c of circles(rows)) errors.push("prerequisites go round in a circle: " + c);

  const hand = {};
  for (const l of src.practice || []) {
    const [id, at] = l.split(/\s+\|\s+/).map(s => s.trim());
    if (!ids.has(id) || !at) { errors.push("practice-107.txt: cannot use this line: " + l); continue; }
    hand[id] = at.split(/\s+/).flatMap(w => { const [t, s] = w.split(":"); return (s || "").split(",").map(x => t + ":" + x); });
    for (const w of hand[id]) { const [t, s] = w.split(":"), x = L[t] && L[t].scenes.find(x => x.id === s); if (!x || !PRACTICE.has(x.kind)) errors.push("practice-107.txt: " + id + " names " + w + ", which is not a solved problem"); }
  }

  /* questions */
  const ix = indexer(Object.values(L)), questions = [];
  for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/")).sort()) for (const q of docs[k].items) {
    const m = q.moduleId || docs[k].moduleId || "", card = cards[q.concept];
    if (card ? !L[card.topic] : !mods.has(m)) continue;
    const l = card ? ix.link(q, [card.topic]) : null;
    questions.push({ id: q.id, no: q.no || null, set: k.slice(6), source: docs[k].source, card: q.concept || null, lesson: card ? card.topic : null, teach: l && l.teach, second: l && l.second, practise: l && l.practise, lead: l && l.lead });
  }
  const asked = {}; for (const q of questions) for (const [f, s] of [["first", q.teach], ["second", q.second]]) if (s) { const a = asked[q.lesson + ":" + s] = asked[q.lesson + ":" + s] || { first: [], second: [] }; a[f].push(q.id); }

  /* subtopics */
  for (const r of rows) {
    const secs = [];
    for (const w of r.where) {
      const s = L[w.lesson] && L[w.lesson].scenes.find(s => s.id === w.section);
      if (!s) errors.push(r.id + ": no section " + w.lesson + ":" + w.section); else secs.push({ w, s });
    }
    const t = secs.map(x => textOf(x.s) + "\n" + x.s.title).join("\n");
    r.missing = r.where.length ? r.must.filter(p => !re(p).test(t)) : r.must;
    r.taught = !r.where.length ? "no" : r.missing.length || !secs.some(x => TEACH.has(x.s.kind) || x.s.kind === "recall") ? "partly" : "yes";
    if (r.taught !== "yes" && !r.gap) errors.push(r.id + " (" + r.name + "): its sections no longer teach " + (r.missing.join(" ; ") || "it: they only solve problems") + ". Put the idea back, name the section that has it, or mark the row ! in topics-107.txt");
    if (r.taught === "yes" && r.gap) errors.push(r.id + " (" + r.name + "): the gap is filled, so take the ! away in topics-107.txt");
    r.worked = [...new Set(r.where.map(w => w.lesson))].flatMap(l => ((L[l] || {}).scenes || []).filter(s => PRACTICE.has(s.kind) && r.must.filter(p => re(p).test(textOf(s) + "\n" + s.title)).length * 2 >= r.must.length).map(s => l + ":" + s.id));
    r.worked = [...new Set(r.worked.concat(hand[r.id] || []))];
    r.pictures = secs.filter(x => x.s.visuals && x.s.visuals.length || x.s.viz || x.s.kind === "explore").map(x => x.w.lesson + ":" + x.w.section);
    const at = r.where.map(w => asked[w.lesson + ":" + w.section] || { first: [], second: [] });
    r.questions = [...new Set(at.flatMap(a => a.first))]; r.maybe = [...new Set(at.flatMap(a => a.second))].filter(q => !r.questions.includes(q));
    r.gaps = [];
    if (r.taught === "no") r.gaps.push("no section teaches it"); else if (r.missing.length) r.gaps.push("not found in the sections: " + r.missing.join(" ; "));
    else if (r.taught === "partly") r.gaps.push("only shown in a solved problem; no teaching section");
    if (!r.worked.length) r.gaps.push("no worked or guided problem"); if (!r.pictures.length) r.gaps.push("no picture");
    if (r.questions.length + r.maybe.length === 0) r.gaps.push("no bank question"); else if (r.questions.length < 3) r.gaps.push("fewer than 3 bank questions lead here first");
  }
  const claimed = new Set(rows.flatMap(r => r.where.map(w => w.lesson + ":" + w.section)));
  const extra = Object.values(L).flatMap(l => l.scenes.filter(s => TEACH.has(s.kind) && !claimed.has(l.topicId + ":" + s.id)).map(s => ({ lesson: l.topicId, section: s.id, title: s.title, optional: !!s.ext, questions: (asked[l.topicId + ":" + s.id] || { first: [] }).first.length })));
  for (const q of questions) if (!q.card) errors.push("question " + q.id + " has no concept card");
  return { units: off, rows, questions, extra, errors, lessons: L };
}
const n = (a, f) => a.filter(f).length;
function measures(M) {
  const all = M.rows, R = all.filter(r => !r.beyond), X = all.filter(r => r.beyond), Q = M.questions;
  return [
    ["Official phrases broken into subtopics", new Set(R.map(r => r.unit + r.official)).size, new Set(R.map(r => r.unit + r.official)).size],
    ["Subtopics whose sections contain every listed idea", n(R, r => r.taught === "yes"), R.length],
    ["Subtopics with a worked or guided problem", n(R, r => r.worked.length), R.length],
    ["Subtopics with a picture", n(R, r => r.pictures.length), R.length],
    ["Subtopics that 3 or more bank questions lead to first", n(R, r => r.questions.length > 2), R.length],
    ["Theorems with every listed idea", n(R, r => r.kind === "theorem" && r.taught === "yes"), n(R, r => r.kind === "theorem")],
    ["Formulas with every listed idea", n(R, r => r.kind === "formula" && r.taught === "yes"), n(R, r => r.kind === "formula")],
    ["Subtopics the syllabus does not name but questions need, with every listed idea", n(X, r => r.taught === "yes"), X.length],
    ["Questions linked to a lesson section", n(Q, q => q.teach), Q.length],
  ];
}
module.exports = { build, measures, official, topics, unclaimed, circles };

if (require.main === module) {
  const [cmd, arg] = process.argv.slice(2), M = build();
  if (cmd === "topic") { const r = M.rows.find(r => r.id === arg); if (!r) { console.error("no subtopic " + arg); process.exit(1); } console.log(JSON.stringify(r, null, 1)); }
  else if (cmd === "question") { const q = M.questions.filter(q => q.id === arg || String(q.no) === arg); if (!q.length) { console.error("no Statistics question " + arg); process.exit(1); } console.log(JSON.stringify(q, null, 1)); }
  else {
    if (cmd !== "check") { for (const [w, a, b] of measures(M)) console.log(w + ": " + a + " of " + b); for (const r of M.rows) if (r.gaps.length) console.log("  " + r.unit + " " + r.id + " | " + r.name + " | " + r.gaps.join("; ")); }
    if (cmd === "write") require("./coverage-report").write(M, measures(M), process.argv.includes("--out") ? process.argv[process.argv.indexOf("--out") + 1] : path.join(ROOT, ".cache/coverage"));
    const lost = M.rows.filter(r => r.taught !== "yes").map(r => r.id + ": " + r.gaps[0]);
    M.errors.forEach(e => console.log("FAIL " + e));
    if (cmd === "check") console.log("coverage: " + M.rows.length + " syllabus subtopics, " + (M.rows.length - lost.length) + " taught in full, " + M.questions.length + " questions linked, " + M.errors.length + " errors");
    process.exitCode = M.errors.length ? 1 : 0;
  }
}
