#!/usr/bin/env node
/* The completion gates of each Statistics module, A to I, counted from the repository.
 *
 *   node tools/gates.js                          every module: the state of each gate, and the conditions that are not met
 *   node tools/gates.js check                    exit 1 if the hand-written files below are broken (npm run check)
 *   node tools/gates.js module <id>              one module, with every item that is left
 *   node tools/gates.js write [--out <dir>] [--tested <file.json>]     gates.json and README.md (default: .cache/gates/)
 *   node tools/gates.js read <maths|learner> <lesson[:section,section]>...   record that these sections, as they stand now, were read
 *
 * tools/syllabus/gates-107.txt         what no count shows: evidence and known gaps, by hand
 * tools/syllabus/gate-readings.json    a fingerprint of every section when it was last read, so a later change shows as unread
 *
 * A condition is "met", "open" (the items left are listed) or "unproven" (nothing found wrong, but nobody has confirmed it).
 * A gate passes only when all its conditions are met, and a module is "Verified complete" only when all nine gates pass.
 * There is no overall percentage on purpose. The gates judge the course, not a learner. */
const fs = require("fs"), path = require("path"), crypto = require("crypto"), { ROOT, buildDocs } = require("./seed-docs");
const { PRACTICE, textOf } = require("./question-sections");
const DIR = path.join(ROOT, "tools/syllabus"), READINGS = path.join(DIR, "gate-readings.json"), POOL = 20, FEW = 3;
const GATES = { A: "Syllabus compliance", B: "Prerequisite completeness", C: "Question bank coverage", D: "Mathematical completeness", E: "Returning-student explainability", F: "Visual completeness", G: "Examination readiness", H: "Cross-module continuity", I: "Technical verification" };
const OPENING = [["foundation", "what the lesson assumes"], ["intuition", "the idea in plain words"], ["trapcheck", "common mistakes"], ["summary", "a summary"], ["quiz", "a mastery test"]];

/* the words of a section; a new picture does not make a section unread */
const print = s => { const { visuals, flow, viz, mins, ...rest } = s; return crypto.createHash("sha256").update(textOf(rest).replace(/\s+/g, " ").trim()).digest("hex").slice(0, 10); };
const read = f => fs.readFileSync(path.join(DIR, f), "utf8").split(/\r?\n/).filter(l => l.trim() && l[0] !== "#");

function notes(lines, lessons, modules, exists) {
  const checked = {}, open = [], errors = [];
  for (const l of lines) {
    const [kind, a, b, c] = l.split(/\s+\|\s+/).map(s => s.trim()), bad = why => errors.push("gates-107.txt: " + why + ": " + l);
    if (kind === "checked" && c) { if (!exists(b)) bad("no file " + b); for (const t of a.split(/\s+/)) if (!lessons[t]) bad("no lesson " + t); else (checked[t] = checked[t] || []).push(b); }
    else if (kind === "open" && c) { const m = b.split(/\s+/); if (!GATES[a]) bad("no gate " + a); for (const t of m) if (!lessons[t] && !modules.includes(t)) bad("no module or lesson " + t); open.push({ gate: a, modules: [...new Set(m.map(t => lessons[t] ? lessons[t].moduleId : t))], what: c }); }
    else bad("cannot use this line");
  }
  return { checked, open, errors };
}

/* src (all optional, for the tests): lines of gates-107.txt, readings, scripts {file: text}, files(path), audit rows, taught cards, tested, stems */
function gates(M, docs, src = {}) {
  const L = M.lessons, cat = docs["meta/catalog"].modules, order = m => m.sylOrder == null ? 99 : m.sylOrder;
  const mods = cat.filter(m => Object.values(L).some(l => l.moduleId === m.id)).sort((a, b) => order(a) - order(b));
  const N = notes(src.notes || read("gates-107.txt"), L, mods.map(m => m.id), src.exists || (f => fs.existsSync(path.join(ROOT, f))));
  const R = src.readings || JSON.parse(fs.readFileSync(READINGS, "utf8"));
  const scripts = src.scripts || Object.fromEntries(fs.readdirSync(ROOT).filter(f => /^verify_.*\.(py|R)$/.test(f)).map(f => [f, fs.readFileSync(path.join(ROOT, f), "utf8")]));
  const stems = src.stems || Object.fromEntries(fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f)).map(f => [JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")).topicId, f.slice(7, -5)]));
  const audited = {}; for (const r of src.audit || require("./question-audit").run()) audited[r.set + "::" + r.id] = r;
  const cards = src.cards || require("./lesson-coverage").coverage(docs), rowOf = Object.fromEntries(M.rows.map(r => [r.id, r]));
  const home = r => { const w = r.where[0]; return w && L[w.lesson] ? L[w.lesson].moduleId : null; }, name = r => r.name + " (" + r.id + ")";
  const covers = t => (N.checked[t] || []).concat(Object.keys(scripts).filter(f => new RegExp("(^|[^a-z0-9])" + stems[t] + "(?![0-9])", "i").test(f + "\n" + scripts[f]) || new RegExp(t.replace("-", "[-_]?") + "(?!\\d)").test(f + "\n" + scripts[f])));
  const teach = s => s.kind !== "quiz";

  const out = mods.map(m => {
    const ls = Object.values(L).filter(l => l.moduleId === m.id), rows = M.rows.filter(r => home(r) === m.id), qs = M.questions.filter(q => L[q.lesson] && L[q.lesson].moduleId === m.id);
    const G = {}; for (const g in GATES) G[g] = [];
    /* bad: what fails; of: how many were looked at */
    const add = (g, what, of, bad, extra) => G[g].push({ what, of, left: bad.length, state: bad.length ? "open" : "met", items: bad, ...extra });
    const unproven = (g, what, why) => G[g].push({ what, state: "unproven", why, items: [] });
    const secs = ls.flatMap(l => l.scenes.filter(teach).map(s => ({ at: l.topicId + ":" + s.id, l: l.topicId, s })));
    const unread = k => secs.filter(x => ((R[k] || {}).sections[x.l] || {})[x.s.id] !== print(x.s)).map(x => x.at);

    const named = rows.filter(r => !r.beyond), extra = rows.filter(r => r.beyond);
    add("A", "Every subtopic the official syllabus names is taught, with all its listed ideas", named.length, named.filter(r => r.taught !== "yes").map(name));

    add("B", "Every subtopic that these subtopics rest on is taught", rows.flatMap(r => r.needs).length, rows.flatMap(r => r.needs.filter(n => rowOf[n].taught !== "yes").map(n => r.id + " rests on " + n)));
    if (extra.length) add("B", "Subtopics the syllabus does not name but the questions need are taught", extra.length, extra.filter(r => r.taught !== "yes").map(name));
    add("B", "The opening section of a lesson refreshes as many ideas as the lesson assumes", ls.length, ls.filter(l => l.scenes.filter(s => s.kind === "foundation").flatMap(s => s.items || []).length < (l.prereq || []).length).map(l => l.topicId));
    add("B", "Each idea a lesson assumes is linked to the section that teaches it", ls.flatMap(l => l.prereq || []).length, ls.flatMap(l => (l.prereq || []).filter(p => !(p.links || []).length).map(p => l.topicId + ": " + p.name)));

    const au = q => audited[q.set + "::" + q.id] || { need: "not audited", q: {} };
    add("C", "Every question names its concept and leads to a section of the lesson", qs.length, qs.filter(q => !q.card || !q.teach).map(q => q.id));
    const used = [...new Set(qs.map(q => q.card))].filter(Boolean);
    add("C", "The lesson teaches every idea listed for each concept that is asked", used.length, used.filter(c => (cards[c] || {}).adequate !== "yes"));
    add("C", "Every question has its steps and a note on each wrong option", qs.length, qs.filter(q => /steps|other options|asked|concept|not audited/.test(au(q).need)).map(q => q.id));
    unproven("C", "The section a question leads to is the right one", "the links are found by comparing words; a person has confirmed only a sample of them");

    for (const [k, w] of [["theorem", "theorem"], ["formula", "formula"]]) { const r = rows.filter(r => r.kind === k); if (r.length) add("D", "Every " + w + " is taught with its listed ideas, and used in a solved problem", r.length, r.filter(r => r.taught !== "yes" || !r.worked.length).map(name)); }
    add("D", "Every question has a recorded solution that was worked out independently of its key", qs.length, qs.filter(q => (au(q).q.checked || {}).status !== "verified").map(q => q.id));
    add("D", "A script or a dated audit checks numbers or facts of every lesson", ls.length, ls.filter(l => !covers(l.topicId).length).map(l => l.topicId));
    add("D", "Every section, as it stands now, has had a second reading for errors", secs.length, unread("maths"));

    add("E", "Every lesson has an overview and sections for " + OPENING.map(x => x[1]).join(", "), ls.length, ls.flatMap(l => (l.overview ? [] : [l.topicId + ": overview"]).concat(OPENING.filter(([k]) => !l.scenes.some(s => s.kind === k)).map(([, w]) => l.topicId + ": " + w))));
    add("E", "Every lesson solves at least two problems with the learner", ls.length, ls.filter(l => l.scenes.filter(s => PRACTICE.has(s.kind)).length < 2).map(l => l.topicId));
    add("E", "Every section, as it stands now, has been read as a student new to the topic", secs.length, unread("learner"));
    unproven("E", "A learner returning after three years has studied it", "no such trial is recorded");

    const pictured = s => (s.visuals || []).length || s.flow || s.viz || s.table || (s.blocks || []).some(b => b.table || b.rows);
    add("F", "Every subtopic has a picture", rows.length, rows.filter(r => !r.pictures.length).map(name));
    const th = secs.filter(x => x.s.kind === "theory");
    add("F", "Every theory section has a picture, a flow chart or a table", th.length, th.filter(x => !pictured(x.s)).map(x => x.at));

    add("G", "Every subtopic has a worked or guided problem", rows.length, rows.filter(r => !r.worked.length).map(name));
    add("G", "At least " + FEW + " bank questions lead first to every subtopic", rows.length, rows.filter(r => r.questions.length < FEW).map(r => name(r) + ": " + r.questions.length));
    add("G", "Every lesson has a mastery test of " + POOL + " questions", ls.length, ls.filter(l => { const d = docs["qsets/" + (l.scenes.find(s => s.kind === "quiz") || {}).setId]; return !d || d.items.length < POOL; }).map(l => l.topicId));
    add("G", "Every question is marked with one of the six levels, from direct use to advanced", qs.length, qs.filter(q => !au(q).q.level).map(q => q.id));

    const cross = rows.flatMap(r => r.needs.filter(n => home(rowOf[n]) !== m.id).map(n => [r.id, n]));
    add("H", "What it takes from other modules is taught there", cross.length, cross.filter(([, n]) => rowOf[n].taught !== "yes").map(([a, b]) => a + " rests on " + b));
    const joint = Object.keys(docs).filter(k => k.startsWith("qsets/") && (docs[k].joins || []).includes(m.id));
    add("H", "An assessment combines this module with another", 1, joint.length ? [] : ["no such question set"]);
    unproven("H", "Words, symbols and definitions agree with the other modules", "no such comparison is recorded");

    add("I", "Every lesson is marked approved", ls.length, ls.filter(l => l.status !== "approved").map(l => l.topicId + ": " + l.status));
    const T = src.tested;
    if (T && T.conclusion === "success") add("I", "The checks, the browser tests and the acceptance test passed (" + T.what + ")", 1, []);
    else if (T && T.conclusion) add("I", "The checks, the browser tests and the acceptance test passed (" + T.what + ")", 1, [T.conclusion]);
    else unproven("I", "The checks, the browser tests and the acceptance test passed", "this run was not told the result; the published report is");
    for (const o of N.open) if (o.modules.includes(m.id)) add(o.gate, o.what, null, ["noted by hand"], { byHand: true });

    const state = Object.fromEntries(Object.keys(GATES).map(g => [g, G[g].some(c => c.state === "open") ? "open" : G[g].some(c => c.state === "unproven") ? "unproven" : "passed"]));
    const met = w => state[w] === "passed", done = Object.keys(GATES).every(met);
    return { id: m.id, name: m.name, topics: ls.length, subtopics: rows.length, prerequisites: new Set(rows.flatMap(r => r.needs)).size, questions: qs.length, sections: secs.length, pictures: ls.flatMap(l => l.scenes.flatMap(s => s.visuals || [])).length, state, conditions: G,
      statuses: { audited: true, improvementRequired: Object.values(state).includes("open"), mathematicallyVerified: met("D"), questionMapped: met("C"), visualised: met("F"), tested: G.I.some(c => /^The checks/.test(c.what) && c.state === "met"), complete: done }, overall: done ? "Verified complete" : "In progress" };
  });
  const errors = N.errors.slice();
  for (const k of ["maths", "learner"]) { if (!R[k]) { errors.push("gate-readings.json: no reading " + k); continue; } for (const t in R[k].sections) if (!L[t]) errors.push("gate-readings.json: " + k + " names " + t + ", which is not a Statistics lesson"); }
  return { modules: out, errors, readings: R };
}

const cell = s => String(s).replace(/\|/g, "\\|"), table = (h, rows) => "| " + h.join(" | ") + " |\n|" + h.map(() => "---").join("|") + "|\n" + rows.map(r => "| " + r.map(cell).join(" | ") + " |").join("\n") + "\n";
const line = c => c.state === "unproven" ? "Not proven: " + c.what + " (" + c.why + ")." : c.byHand ? "Open: " + c.what + "." : "Open: " + c.what + ". Left: " + c.left + " of " + c.of + ".";
const some = (a, n = 12) => a.slice(0, n).join("; ") + (a.length > n ? "; and " + (a.length - n) + " more" : "");
function readme(X) {
  const g = Object.keys(GATES), word = { passed: "passed", open: "open", unproven: "not proven" }, ms = X.modules, out = [];
  out.push("# Statistics module gates", "", "Generated by `tools/gates.js`; do not edit. Each module must pass nine gates before it may be called complete.", "",
    "- **passed**: every condition of the gate is met.", "- **open**: a count or a note shows something left to do.", "- **not proven**: nothing was found wrong, but nobody has confirmed one of the conditions.", "",
    "The gates judge the course, not a learner. Passing means that the conditions listed here hold; it does not prove that the teaching is good. There is no overall percentage, because it would hide what is missing.", "",
    "Modules verified complete: **" + ms.filter(m => m.overall === "Verified complete").length + " of " + ms.length + "**.", "",
    "## Gates", "", table(["Module", ...g], ms.map(m => [m.name, ...g.map(k => word[m.state[k]])])), g.map(k => k + ": " + GATES[k]).join(" · "), "",
    "## Tracker", "", table(["Module", "Lessons", "Subtopics", "Prerequisites", "Questions", "Pictures", "Mathematics verified", "Questions mapped", "Visualised", "Tested", "Overall"],
      ms.map(m => [m.name, m.topics, m.subtopics, m.prerequisites, m.questions, m.pictures, ...["mathematicallyVerified", "questionMapped", "visualised", "tested"].map(k => m.statuses[k] ? "yes" : "no"), m.overall])),
    "## What is left, over all modules", "");
  const by = new Map(); for (const m of ms) for (const k of g) for (const c of m.conditions[k]) if (c.state !== "met") { const id = k + c.what, x = by.get(id) || { k, c, left: 0, of: 0, n: 0 }; x.left += c.left || 0; x.n++; by.set(id, x); }
  for (const x of by.values()) x.of = ms.flatMap(m => m.conditions[x.k]).filter(c => c.what === x.c.what).reduce((a, c) => a + (c.of || 0), 0);   // over every module, also where nothing is left
  out.push(table(["Gate", "Condition", "State", "Left", "Modules"], [...by.values()].sort((a, b) => a.k < b.k ? -1 : a.k > b.k ? 1 : 0).map(x => [x.k, x.c.what, word[x.c.state], x.c.state === "open" && !x.c.byHand ? x.left + " of " + x.of : "", x.n])),
    "The two readings: " + ["maths", "learner"].map(k => X.readings[k].what).join(" ") + " A section counts as unread as soon as its words change after the reading.", "", "## Module by module", "");
  for (const m of ms) {
    out.push("### " + m.name, "", "Passed: " + (g.filter(k => m.state[k] === "passed").map(k => k + " " + GATES[k]).join(", ") || "none") + ".", "");
    for (const k of g) for (const c of m.conditions[k]) if (c.state !== "met") out.push("- **" + k + "** " + line(c) + (c.byHand || !c.items.length || c.left === c.of ? "" : " " + some(c.items)));
    out.push("");
  }
  out.push("`gates.json` lists every item that is left.");
  return out.join("\n") + "\n";
}
module.exports = { gates, readme, print, notes, GATES };

if (require.main === module) {
  const [cmd, ...args] = process.argv.slice(2), opt = n => { const i = process.argv.indexOf(n); return i < 0 ? null : process.argv[i + 1]; };
  const { docs } = buildDocs(), M = require("./coverage").build(docs);
  if (cmd === "read") {
    const R = JSON.parse(fs.readFileSync(READINGS, "utf8")), r = R[args[0]]; if (!r || !args[1]) { console.error("usage: node tools/gates.js read <maths|learner> <lesson[:section,section]>..."); process.exit(1); }
    let n = 0;
    for (const a of args.slice(1)) { const [t, s] = a.split(":"), l = M.lessons[t], want = s && s.split(","); if (!l || want && want.some(id => !l.scenes.some(x => x.id === id))) { console.error("no such lesson or section: " + a); process.exit(1); }
      for (const x of l.scenes) if (x.kind !== "quiz" && (!want || want.includes(x.id))) { (r.sections[t] = r.sections[t] || {})[x.id] = print(x); n++; } }
    fs.writeFileSync(READINGS, JSON.stringify(R, null, 1) + "\n"); console.log(n + " sections recorded as read (" + args[0] + ")"); process.exit(0);
  }
  const T = opt("--tested"), X = gates(M, docs, { tested: T && fs.existsSync(T) ? JSON.parse(fs.readFileSync(T, "utf8")) : null });
  X.errors.forEach(e => console.log("FAIL " + e));
  if (cmd === "check") console.log("module gates: " + X.modules.length + " modules, " + X.modules.filter(m => m.statuses.complete).length + " verified complete, " + X.modules.reduce((a, m) => a + Object.values(m.state).filter(s => s === "passed").length, 0) + " of " + 9 * X.modules.length + " gates passed, " + X.errors.length + " errors");
  else if (cmd === "module") { const m = X.modules.find(m => m.id === args[0]); if (!m) { console.error("no module " + args[0]); process.exit(1); } console.log(JSON.stringify(m, null, 1)); }
  else if (cmd === "write") { const dir = opt("--out") || path.join(ROOT, ".cache/gates"); fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(path.join(dir, "gates.json"), JSON.stringify({ about: "Generated by tools/gates.js. A condition is met, open or unproven; a gate passes only when all are met.", gates: GATES, modules: X.modules }, null, 1)); fs.writeFileSync(path.join(dir, "README.md"), readme(X)); console.log("wrote " + dir); }
  else for (const m of X.modules) { console.log("\n" + m.name + "  " + Object.entries(m.state).map(([g, s]) => g + (s === "passed" ? "+" : s === "open" ? "-" : "?")).join(" ")); for (const g in GATES) for (const c of m.conditions[g]) if (c.state !== "met") console.log("  " + g + " " + line(c)); }
  process.exitCode = X.errors.length ? 1 : 0;
}
