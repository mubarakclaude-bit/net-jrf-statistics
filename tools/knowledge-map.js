#!/usr/bin/env node
/* The knowledge graph of Statistics: how the subtopics of the syllabus depend on each other, and why.
 *
 *   node tools/knowledge-map.js             what the graph holds, and the ideas most others rest on
 *   node tools/knowledge-map.js check       exit 1 if a link has no reason, or its lesson no longer says it (CI)
 *   node tools/knowledge-map.js topic <id>  one subtopic: what it needs, what needs it, and why
 *
 * The nodes and their needs are in tools/syllabus/topics-107.txt; the reason for each link, and the links the lesson order
 * does not show, are in tools/syllabus/links-107.txt. Both are written by hand. The questions of a subtopic are the ones
 * tools/question-sections.js leads to its sections: a program's match, right first time for 47 of 60 that were checked.
 * build_site.js puts mapDoc() into the site as meta/map; src/56-map.js and src/features/map show it. */
const fs = require("fs"), path = require("path"), { ROOT, buildDocs } = require("./seed-docs"), { textOf } = require("./question-sections");
const FILE = path.join(ROOT, "tools/syllabus/links-107.txt");

function parse(src) {
  const needs = new Map(), hidden = [], errors = [];
  for (const l of src.split(/\r?\n/)) {
    if (!l.trim() || l[0] === "#") continue;
    const m = l.match(/^([\w-]+) ([<~]) ([\w-]+) \| (.*)$/);
    if (!m) { errors.push("cannot read this line: " + l); continue; }
    const [, a, how, b, rest] = m;
    if (how === "<") { const k = a + " < " + b; if (needs.has(k)) errors.push(k + ": written twice"); needs.set(k, rest.trim()); continue; }
    const at = rest.match(/^(.*) \| ((?:[\w-]+:\w+ ?)+) \| (.*)$/);     // the reason may hold a "|" of its own, as in E(Y | X)
    if (!at) { errors.push(a + " ~ " + b + ": needs a reason, a section and a pattern"); continue; }
    hidden.push({ a, b, why: at[1].trim(), at: at[2].trim().split(" ").map(w => { const [t, s] = w.split(":"); return { t, s }; }), must: at[3].split(" ; ").map(s => s.trim()) });
  }
  return { needs, hidden, errors };
}

/* everything reachable from id along to(id), nearest first */
function reach(id, to) { const seen = new Set([id]), out = []; let now = [id]; while (now.length) { const next = []; for (const x of now) for (const y of to(x)) if (!seen.has(y)) { seen.add(y); out.push(y); next.push(y); } now = next; } return out; }

function build(docs, src, M) {
  docs = docs || buildDocs().docs; M = M || require("./coverage").build(docs);
  const P = parse(src === undefined ? fs.readFileSync(FILE, "utf8") : src), errors = [...M.errors, ...P.errors], by = {}; M.rows.forEach(r => { by[r.id] = r; });
  const used = new Set();
  for (const r of M.rows) for (const n of r.needs) { const k = r.id + " < " + n; if (P.needs.get(k)) used.add(k); else errors.push(k + ": no reason in links-107.txt"); }
  for (const k of P.needs.keys()) if (!used.has(k)) errors.push(k + ": topics-107.txt has no such need");
  const seen = new Set();
  for (const h of P.hidden) {
    const name = h.a + " ~ " + h.b, key = [h.a, h.b].sort().join(" "); if (seen.has(key)) errors.push(name + ": written twice"); seen.add(key);
    if (!by[h.a] || !by[h.b]) { errors.push(name + ": unknown subtopic"); continue; }
    if (h.a === h.b || by[h.a].needs.includes(h.b) || by[h.b].needs.includes(h.a)) errors.push(name + ": this is already a direct need");
    let text = "";
    for (const w of h.at) { const s = M.lessons[w.t] && M.lessons[w.t].scenes.find(s => s.id === w.s); if (s) { text += s.title + "\n" + textOf(s) + "\n"; w.h = s.title; } else errors.push(name + ": no section " + w.t + ":" + w.s); }
    if (!h.why || !h.must[0]) errors.push(name + ": needs a reason and a pattern");
    const gone = h.must.filter(p => !new RegExp(p).test(text)); if (gone.length) errors.push(name + ": its section does not say " + gone.join(" ; "));
  }
  const nodes = M.rows.map(r => {
    const l = r.where.map(w => { const s = M.lessons[w.lesson] && M.lessons[w.lesson].scenes.find(s => s.id === w.section); return { t: w.lesson, s: w.section, h: s ? s.title : "" }; });
    return { id: r.id, name: r.name, kind: r.kind, m: l.length ? M.lessons[l[0].t].moduleId : "", at: l, needs: r.needs.map(n => [n, P.needs.get(r.id + " < " + n) || ""]), q: r.questions };
  });
  return { nodes, hidden: P.hidden, errors };
}
/* what the app reads */
function mapDoc(docs) {
  const G = build(docs);
  if (G.errors.length) throw new Error("the knowledge graph has problems: " + G.errors.slice(0, 5).join("; "));
  /* q: the questions a learner may practise. test: those of a mastery pool, which stay unseen and only count towards how the
     topic stands. An id two sets share cannot be told apart, so it is in neither. */
  const home = {}, twice = new Set();
  for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items) { if (q.id in home) twice.add(q.id); home[q.id] = docs[k].source === "mastery" ? "" : q.moduleId || docs[k].moduleId; }
  for (const n of G.nodes) { const own = n.q.filter(id => !twice.has(id)); n.q = own.filter(id => home[id]); n.test = own.filter(id => !home[id]); n.mods = [...new Set(n.q.map(id => home[id]))]; }
  return { subject: "statistics", nodes: G.nodes, hidden: G.hidden.map(({ must, ...h }) => h) };
}
module.exports = { parse, build, mapDoc, reach };

if (require.main === module) {
  const [cmd, arg] = process.argv.slice(2), G = build(), by = {}; G.nodes.forEach(n => { by[n.id] = n; });
  const after = id => G.nodes.filter(n => n.needs.some(x => x[0] === id)).map(n => n.id), rests = G.nodes.map(n => [reach(n.id, after).length, n]).sort((a, b) => b[0] - a[0]);
  if (cmd === "topic") {
    const n = by[arg]; if (!n) { console.error("no subtopic " + arg); process.exit(1); }
    console.log(n.name + "\nneeds:"); n.needs.forEach(x => console.log("  " + by[x[0]].name + ": " + x[1]));
    console.log("needed by:"); after(arg).forEach(x => console.log("  " + by[x].name + ": " + by[x].needs.find(y => y[0] === arg)[1]));
    console.log("also linked:"); G.hidden.filter(h => h.a === arg || h.b === arg).forEach(h => console.log("  " + by[h.a === arg ? h.b : h.a].name + ": " + h.why));
  } else {
    if (cmd !== "check") rests.slice(0, 15).forEach(([k, n]) => console.log("  " + k + " subtopics rest on: " + n.name));
    G.errors.forEach(e => console.error("ERROR " + e));
    console.log("knowledge graph: " + G.nodes.length + " subtopics, " + G.nodes.reduce((a, n) => a + n.needs.length, 0) + " direct links and " + G.hidden.length + " hidden ones, each with a reason, " + G.errors.length + " errors");
    if (G.errors.length) process.exit(1);
  }
}
