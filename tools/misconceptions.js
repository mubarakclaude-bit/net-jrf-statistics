#!/usr/bin/env node
/* The misconception database: common confusions, each with what is right, why people mix it up, a counterexample, the
 * mathematics, the lesson, the questions and an exercise.
 *
 *   node tools/misconceptions.js build     misconceptions/*.txt -> seed/meta_misconceptions.json
 *   node tools/misconceptions.js check     every entry is complete, every link is real, the seed file is up to date
 *   node tools/misconceptions.js links     print each linked option with its note, for reading by eye
 *
 * Source format, one entry after another in misconceptions/*.txt:
 *   @ id | Name
 *   W the wrong idea          R the right idea         Y why people confuse them      X a counterexample
 *   M the mathematics         L lesson:section ...     T an exercise                  A its answer
 *   Q question:LETTERS ...    the wrong options a learner with this mix-up picks; without letters: only for practice
 * An entry with no fitting wrong option is still in the list; say so instead of linking a loose one. A linked option brings the card up when a learner picks it. Link one only after reading the option and its note: the
 * card must be true for that option. Questions in mastery pools may be linked by option, but are never offered as practice. */
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, ".."), DIR = path.join(ROOT, "misconceptions"), OUT = path.join(ROOT, "seed", "meta_misconceptions.json");
const FIELDS = { W: "wrong", R: "right", Y: "why", X: "counter", M: "math", L: "lessons", T: "exercise", A: "answer", Q: "links" };
/* The nine confusions the owner's brief names. They must always be there. */
const REQUIRED = ["rate-scale", "uncorrelated-independent", "sufficient-complete", "unbiased-consistent", "mle-umvue", "sd-standard-error", "stationary-ergodic", "acf-pacf-swapped", "type1-type2"];

function parse(text, file) {
  const out = [], bad = []; let e = null;
  text.split(/\r?\n/).forEach((line, i) => {
    const at = file + ":" + (i + 1);
    if (!line.trim() || line[0] === "#") return;
    const h = /^@ ([a-z0-9-]+) \| (.+)$/.exec(line);
    if (h) { out.push(e = { id: h[1], name: h[2].trim() }); return; }
    const f = /^([A-Z]) (.+)$/.exec(line), k = f && FIELDS[f[1]];
    if (!k || !e) { bad.push(at + ": cannot read this line"); return; }
    if (e[k]) { bad.push(at + ": " + e.id + " has " + f[1] + " twice"); return; }
    e[k] = f[2].trim();
  });
  return { entries: out, problems: bad };
}

/* questions: id -> { q, moduleId, mastery }; lessons: topicId -> Set of section ids; scoped: ids shared by two questions */
function build(entries, { questions, lessons, scoped = new Set() }) {
  const bad = [], seen = new Set(), list = [];
  for (const e of entries) {
    const say = m => bad.push(e.id + ": " + m);
    if (seen.has(e.id)) say("this id is used twice"); seen.add(e.id);
    for (const k of Object.values(FIELDS)) if (!e[k]) say("'" + k + "' is missing");
    const refs = String(e.lessons || "").split(/\s+/).filter(Boolean).map(r => { const [t, s] = r.split(":"); if (!lessons[t]) say("no lesson " + t); else if (!s || !lessons[t].has(s)) say("lesson " + t + " has no section '" + s + "'"); return { t, s }; });
    const options = {}, practice = [], mods = new Set(), own = new Set();
    for (const l of String(e.links || "").split(/\s+/).filter(Boolean)) {
      const [id, letters] = l.split(":"), hit = questions[id];
      if (!hit) { say("no question " + id); continue; }
      if (scoped.has(id)) { say(id + " is an id two questions share, so it cannot be linked"); continue; }
      if (own.has(id)) say(id + " is linked twice"); own.add(id);
      for (const L of letters || "") {
        const o = (hit.q.options || [])["ABCD".indexOf(L)];
        if (!/[A-D]/.test(L) || o === undefined) say(id + " has no option " + L);
        else if (hit.q.answer === L) say(id + ":" + L + " is the correct answer");
        else if (!(hit.q.optNotes || {})[L]) say(id + ":" + L + " has no note that says why it is wrong");
      }
      if (letters) options[id] = letters;
      if (!hit.mastery) { practice.push(id); mods.add(hit.moduleId); }
      else if (!letters) say(id + " is in a mastery pool, so it cannot be a practice question");
    }
    if (!Object.keys(options).length && !practice.length) say("no question is linked");
    const { id, name, wrong, right, why, counter, math, exercise, answer } = e;
    list.push({ id, name, moduleId: refs.length ? refs[0].t.replace(/-t\d+$/, "") : "", wrong, right, why, counter, math, lessons: refs, exercise, answer, options, practice, mods: [...mods] });
  }
  /* the same wrong option may show two cards at most */
  const per = {}; for (const m of list) for (const [q, ls] of Object.entries(m.options)) for (const L of ls) (per[q + ":" + L] = per[q + ":" + L] || []).push(m.id);
  for (const [k, v] of Object.entries(per)) if (v.length > 2) bad.push(k + " is linked from " + v.length + " entries (" + v.join(", ") + "); two at most");
  return { list, problems: bad };
}

function readSources() {
  const entries = [], problems = [];
  for (const f of fs.readdirSync(DIR).filter(f => f.endsWith(".txt")).sort()) { const p = parse(fs.readFileSync(path.join(DIR, f), "utf8"), "misconceptions/" + f); entries.push(...p.entries); problems.push(...p.problems); }
  return { entries, problems };
}
function world() {
  const { seeds } = require("./seed-docs.js").buildDocs(), questions = {}, lessons = {};
  const pools = new Set(); for (const l of seeds.lessons) for (const s of (l.data || {}).scenes || []) if (s.kind === "quiz") pools.add(s.setId);
  for (const l of seeds.lessons) lessons[l.data.topicId] = new Set((l.data.scenes || []).map(s => s.id));
  for (const s of seeds.qsets) { const mastery = s.data.source === "mastery" || /_mastery$/.test(s.stem) || pools.has(s.stem); for (const q of s.data.items) questions[q.id] = { q, moduleId: q.moduleId || s.data.moduleId, mastery }; }
  const src = fs.readFileSync(path.join(ROOT, "src", "21-attempts.js"), "utf8"), block = /const SCOPED_IDS=\{([\s\S]*?)\n\};?/.exec(src);
  if (!block) throw new Error("SCOPED_IDS not found in src/21-attempts.js");
  return { questions, lessons, scoped: new Set([...block[1].matchAll(/"([^"]+)"\s*:\s*\[/g)].map(m => m[1])) };
}
const text = list => JSON.stringify({ misconceptions: list }, null, 1) + "\n";

function main(cmd) {
  const src = readSources(), w = world(), r = build(src.entries, w), problems = src.problems.concat(r.problems);
  for (const id of REQUIRED) if (!r.list.some(m => m.id === id)) problems.push("the required entry '" + id + "' is missing");
  if (cmd === "links") {
    for (const m of r.list) {
      console.log("\n## " + m.id + "  W: " + m.wrong);
      for (const [q, ls] of Object.entries(m.options)) { const x = (w.questions[q] || {}).q; if (x) for (const L of ls) console.log("  " + q + ":" + L + " | " + x.stem.replace(/\s+/g, " ").slice(0, 110) + " | " + String((x.options || [])["ABCD".indexOf(L)]).slice(0, 70) + " ~ " + String((x.optNotes || {})[L]).slice(0, 120)); }
      for (const q of m.practice) if (!m.options[q]) console.log("  practice " + q + " | " + w.questions[q].q.stem.replace(/\s+/g, " ").slice(0, 150));
    }
  }
  if (!problems.length && cmd === "build") fs.writeFileSync(OUT, text(r.list));
  if (!problems.length && cmd === "check") { const now = fs.existsSync(OUT) ? fs.readFileSync(OUT, "utf8").replace(/\r\n/g, "\n") : ""; if (now !== text(r.list)) problems.push("seed/meta_misconceptions.json is out of date: run node tools/misconceptions.js build"); }
  if (problems.length) { console.error("MISCONCEPTIONS: " + problems.length + " problem(s)\n  " + problems.join("\n  ")); process.exit(1); }
  const n = r.list.reduce((s, m) => s + Object.values(m.options).join("").length, 0);
  console.log("misconceptions OK: " + r.list.length + " entries in " + new Set(r.list.map(m => m.moduleId)).size + " modules, " + n + " wrong options linked, " + r.list.filter(m => !Object.keys(m.options).length).length + " entries without one, " + new Set(r.list.flatMap(m => m.practice)).size + " practice questions");
}
module.exports = { parse, build, REQUIRED };
if (require.main === module) { const c = process.argv[2]; if (!["build", "check", "links"].includes(c)) { console.error("usage: node tools/misconceptions.js build|check|links"); process.exit(1); } main(c); }
