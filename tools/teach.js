#!/usr/bin/env node
/* Teaching notes for bank questions: written as short text files in teach/, checked, then merged into seed/.
 *
 *   node tools/teach.js apply teach/<file>.txt     check the file, then write its notes into the seeds
 *   node tools/teach.js cards                      write every concept card, and give each question that has none its card
 *   node tools/teach.js cards <set> [<set> ...]    the same, writing to the named sets only (a new bank: tools/intake.js build)
 *   node tools/teach.js check                      re-check every file in teach/ against the seeds as they are now (CI)
 *
 * A note about a wrong option says which slip leads there. Notes like that are easy to make up, so a number is never taken
 * on trust: [expression] is evaluated here and must give that option's printed value. A file with one wrong claim writes
 * nothing. The format, one item per line:
 *
 *   == probability_t12_mastery                 the set the following questions belong to
 *   @ probability-t12.bayes | Bayes' theorem   a concept card, shared by every question that names it
 *   R ...   the fact to remember (shown before the options)       I ...   the idea in plain words
 *   S ...   how to recognise this kind of question                K ...   a reliable shortcut (optional)
 *   M ...   a common mistake (two or three)
 *   % regex                                    which questions of the topic the card is for, read from stem, statements, options
 *                                              and explanation; the card without one is the topic's default. The first match wins
 *   # pr-t12-m-04 probability-t12.total        a question and its concept (leave the concept out to keep the card it has)
 *   Q ...   what is asked, in plain words      T ...   a corrected stem (optional)
 *   E ...   the explanation (optional)         W ...   a step; giving any replaces them all (optional)
 *   = 0.95*0.01 + 0.10*0.99                    the answer, computed independently: a number, a list, or true
 *   = true words                               ... or, for a question of meaning, "= why ..." says how it was settled
 *   A [0.10*0.95] ...                          why A is wrong; the expression must give option A's number
 *   ? ...                                      the answer could not be confirmed: marks the question for manual verification
 */
const fs = require("fs"), path = require("path"), { ROOT, SEED } = require("./seed-docs");
const DIR = path.join(ROOT, "teach"), CONCEPTS = path.join(SEED, "meta_concepts.json");

/* ---- the arithmetic a note may use ---- */
const M = {};
for (const k of ["sqrt", "exp", "log", "abs", "pow", "sin", "cos", "tan", "atan", "min", "max", "floor", "ceil", "round", "PI", "E"]) M[k] = Math[k];
M.fact = n => n <= 1 ? 1 : n * M.fact(n - 1);
M.C = (n, k) => k < 0 || k > n ? 0 : Math.round(M.fact(n) / M.fact(k) / M.fact(n - k));
M.sum = (a, b, f) => { let s = 0; for (let i = a; i <= b; i++) s += f(i); return s; };
M.total = a => a.reduce((x, y) => x + y, 0);
M.mean = a => M.total(a) / a.length;
M.ss = (a, b) => { b = b || a; const p = M.mean(a), q = M.mean(b); return a.reduce((s, x, i) => s + (x - p) * (b[i] - q), 0); };
M.integ = (f, a, b, n = 4000) => { const h = (b - a) / n; let s = f(a) + f(b); for (let i = 1; i < n; i++) s += f(a + i * h) * (i % 2 ? 4 : 2); return s * h / 3; };
M.Phi = z => 0.5 + M.integ(x => Math.exp(-x * x / 2) / Math.sqrt(2 * Math.PI), 0, z, 2000);
M.det = A => A.length === 1 ? A[0][0] : A[0].reduce((s, x, j) => s + (j % 2 ? -1 : 1) * x * M.det(A.slice(1).map(r => r.filter((_, k) => k !== j))), 0);
M.mul = (A, B) => A.map(r => B[0].map((_, j) => r.reduce((s, x, k) => s + x * B[k][j], 0)));
M.near = (a, b, t = 1e-6) => Array.isArray(a) ? a.length === b.length && a.every((x, i) => M.near(x, b[i], t)) : Math.abs(a - b) <= t;
const calc = (e, more = {}) => { const all = { ...M, ...more }; return Function(...Object.keys(all), '"use strict";return (' + e + ")")(...Object.values(all)); };

/* the numbers an option prints, each with the rounding it was printed to */
const SUP = { "⁰": 0, "¹": 1, "²": 2, "³": 3, "⁴": 4, "⁵": 5, "⁶": 6, "⁷": 7, "⁸": 8, "⁹": 9 };
function numbers(o) {
  const s = String(o).replace(/[−–](?=[\d.√])/g, "-").replace(/(\d),(?=\d{3}\b)/g, "$1").replace(/½/g, "1/2").replace(/¼/g, "1/4").replace(/¾/g, "3/4");
  const out = [];
  for (const m of s.matchAll(/(-?)(√)?\(?(\d*\.?\d+)\)?([⁰¹²³⁴-⁹]+)?(%)?(?:\s*\/\s*(√)?(\d*\.?\d+)([⁰¹²³⁴-⁹]+)?)?/g)) {
    const pw = (x, u) => u ? Math.pow(x, +[...u].map(c => SUP[c]).join("")) : x;
    let v = pw(m[2] ? Math.sqrt(+m[3]) : +m[3], m[4]); const dec = (m[3].split(".")[1] || "").length;
    if (m[7]) v /= pw(m[6] ? Math.sqrt(+m[7]) : +m[7], m[8]);
    const exact = m[7] || m[2] || m[4];
    out.push({ v: (m[1] && (m.index === 0 || !/[\w)]\s*$/.test(s.slice(0, m.index))) ? -1 : 1) * v, tol: exact || !dec ? 1e-6 : 0.5001 * Math.pow(10, -dec) });
  }
  return out;
}
function matches(val, option) {
  if (val === true) return true;
  const n = numbers(option), vals = Array.isArray(val) ? val.flat(Infinity) : [val];
  return vals.length > 0 && vals.length === (Array.isArray(val) ? n.length : 1) && n.length > 0 && vals.every((v, i) => typeof v === "number" && isFinite(v) && Math.abs(v - n[i].v) <= n[i].tol + 1e-9 * Math.abs(v));
}

/* ---- reading a file ---- */
function parse(file) {
  const concepts = [], items = []; let set = null, cur = null, kind = "", errs = [];
  fs.readFileSync(file, "utf8").split(/\r?\n/).forEach((raw, i) => {
    const line = raw.trim(), at = path.basename(file) + ":" + (i + 1); if (!line || line.startsWith("//")) return;
    const tag = line.split(/\s/)[0], rest = line.slice(tag.length).trim(), bad = m => errs.push(at + " " + m);
    if (tag === "==") { set = rest; cur = null; return; }
    if (tag === "@") { const [id, name] = rest.split("|").map(s => s.trim()); cur = { id, topic: id.split(".")[0], name, remember: "", idea: "", spot: "", mistakes: [], at }; kind = "c"; concepts.push(cur); return; }
    if (tag === "#") { const [id, concept] = rest.split(/\s+/); cur = { set, id, concept, notes: {}, exprs: {}, work: [], ans: [], at }; kind = "q"; items.push(cur); return; }
    if (!cur) return bad("nothing to attach this line to");
    if (kind === "c") { const f = { R: "remember", I: "idea", S: "spot", K: "shortcut" }[tag]; if (f) cur[f] = rest; else if (tag === "M") cur.mistakes.push(rest); else if (tag === "%") { try { cur.match = new RegExp(rest, "i"); } catch (e) { bad("bad pattern: " + e.message); } } else bad("unknown tag " + tag); return; }
    if (tag === "Q") cur.asked = rest; else if (tag === "T") cur.stem = rest; else if (tag === "E") cur.explanation = rest; else if (tag === "W") cur.work.push(rest);
    else if (tag === "=") cur.ans.push(rest); else if (tag === "?") cur.manual = rest;
    else if (/^[A-D]$/.test(tag)) { let text = rest;
      if (rest[0] === "[") { let d = 0, j = 0; for (; j < rest.length; j++) { if (rest[j] === "[") d++; else if (rest[j] === "]" && !--d) break; } cur.exprs[tag] = rest.slice(1, j); text = rest.slice(j + 1).trim(); }
      cur.notes[tag] = text; } else bad("unknown tag " + tag);
  });
  return { concepts, items, errs };
}
function check(file, sets, known) {
  const F = parse(file), errs = F.errs, all = new Map(known);
  for (const c of F.concepts) { all.set(c.id, c);
    for (const f of ["name", "remember", "idea", "spot"]) if (!c[f]) errs.push(c.at + " " + c.id + ": no " + f);
    if (c.mistakes.length < 2 || c.mistakes.length > 3) errs.push(c.at + " " + c.id + ": give two or three mistakes"); }
  for (const it of F.items) {
    const at = it.at + " " + it.id + ": ", d = sets(it.set), q = d && d.items.find(x => x.id === it.id);
    if (!q) { errs.push(at + "no such question in " + it.set); continue; }
    if (!it.concept) it.concept = q.concept;   // "# id" alone keeps the card the question already has
    if (!all.has(it.concept)) errs.push(at + "unknown concept " + it.concept);
    if (!it.asked) errs.push(at + "say what is asked (Q)");
    const L = "ABCD".slice(0, q.options.length).split(""), key = L.includes(q.answer) ? q.options["ABCD".indexOf(q.answer)] : q.answer;
    if (!it.ans.length && !it.manual) errs.push(at + "no independent check of the answer (=)");
    for (const a of it.ans) { if (/^why\s/.test(a)) continue;
      try { const v = calc(a); if (!matches(v, key)) errs.push(at + "the check gives " + JSON.stringify(v) + " but the keyed option is " + key); } catch (e) { errs.push(at + "= " + a + ": " + e.message); } }
    if (it.notes[q.answer] !== undefined) errs.push(at + "a note rules out the keyed answer " + q.answer);
    if (!q.verdicts && !["match", "order"].includes(q.format)) for (const l of L) if (l !== q.answer) {
      if (!it.notes[l]) errs.push(at + "no note for option " + l);
      if (it.exprs[l]) try { const v = calc(it.exprs[l]); if (!matches(v, q.options["ABCD".indexOf(l)])) errs.push(at + "note " + l + " computes " + JSON.stringify(v) + " but the option is " + q.options["ABCD".indexOf(l)]); } catch (e) { errs.push(at + l + ": " + e.message); }
      // a note that claims arithmetic must show it
      else if (it.notes[l] && /^[−\-]?[\d.]+(\/[\d.]+)?%?$/.test(q.options["ABCD".indexOf(l)].trim()) && !/^Not a (standard|usual) slip/.test(it.notes[l]) && !it.notes[l].startsWith("~")) errs.push(at + "option " + l + " is a number: show the slip that gives it in [..], or start the note with ~ if it makes no numerical claim");
    }
    if (it.work.length === 1) errs.push(at + "one step is not a derivation");
    for (const t of [it.asked, it.explanation, ...it.work, ...Object.values(it.notes)]) if (/\b(clearly|obviously|recall that|as we know)\b/i.test(t || "")) errs.push(at + 'SPEC.md bans "' + RegExp.lastMatch + '"');
    for (const t of [it.explanation, ...it.work, ...Object.values(it.notes)]) if (/\b[Oo]ption [A-D]\b|\bSo [A-D]\.$|\b(first|second|third|fourth|last) option\b/.test(t || "")) errs.push(at + "names an option by letter or position, which breaks when options move: quote it instead");
  }
  return F;
}
const cache = {}, load = s => { const p = path.join(SEED, s + ".json"); return cache[s] || (fs.existsSync(p) ? cache[s] = JSON.parse(fs.readFileSync(p, "utf8")) : null); };
const readConcepts = () => fs.existsSync(CONCEPTS) ? JSON.parse(fs.readFileSync(CONCEPTS, "utf8")).concepts : [];
const clean = t => t.replace(/^~\s*/, "");
function put(q, it, on) {
  q.concept = it.concept; q.asked = it.asked;
  if (it.stem) q.stem = it.stem;
  if (it.explanation) q.explanation = it.explanation;
  if (it.work.length) q.work = it.work;
  if (Object.keys(it.notes).length) q.optNotes = Object.fromEntries(Object.keys(it.notes).sort().map(l => [l, clean(it.notes[l])]));
  q.checked = it.manual ? { status: "manual", how: it.manual, on } : { status: "verified", how: it.ans.every(a => /^why\s/.test(a)) ? "reasoned" : "computed", on };
}
/* keep the file's own layout, so the diff shows only what changed */
function write(s) {
  const p = path.join(SEED, s + ".json"), old = fs.readFileSync(p, "utf8"), m = /^\{\r?\n( +)"/.exec(old);
  let out = JSON.stringify(cache[s], null, m ? m[1].length : 0);
  if (!m && /": /.test(old.slice(0, 80))) out = pyJson(cache[s]);
  fs.writeFileSync(p, out + (/\n$/.test(old) ? "\n" : ""));
}
const pyJson = v => Array.isArray(v) ? "[" + v.map(pyJson).join(", ") + "]" : v && typeof v === "object" ? "{" + Object.entries(v).map(([k, x]) => JSON.stringify(k) + ": " + pyJson(x)).join(", ") + "}" : JSON.stringify(v);

/* One card for every question. A question that a teach/ file names keeps the concept given there. The topics a question
   resolves to are tried in order: first any card whose pattern matches, then the first topic's default card. */
const R_CODE = /<-|\bfunction\(|\b(c|prod|sum|seq|rep|cumsum|factorial|matrix|table|any|all|is\.na|mean|length)\([^)]*\).* (returns|gives):$|\bIn R,|%\*%/;
const allFiles = () => fs.readdirSync(DIR).filter(f => f.endsWith(".txt")).map(f => path.join(DIR, f));
function cards(known, only = []) {
  const byTopic = {}, named = new Set(); let errs = [];
  for (const f of allFiles()) { const F = check(f, load, new Map([...known, ...allFiles().flatMap(g => parse(g).concepts).map(c => [c.id, c])])); errs = errs.concat(F.errs);
    F.items.forEach(i => named.add(i.id)); for (const c of F.concepts) { (byTopic[c.topic] = byTopic[c.topic] || []).push(c); const { at, match, ...k } = c; known.set(c.id, k); } }
  for (const t in byTopic) if (byTopic[t].filter(c => !c.match).length !== 1) errs.push(t + ": exactly one card must have no % pattern, the default; it has " + byTopic[t].filter(c => !c.match).length);
  const defined = new Set(Object.values(byTopic).flat().map(c => c.id)); for (const id of known.keys()) if (!defined.has(id)) known.delete(id);
  const absent = only.filter(s => !load(s)); if (absent.length) errs.push("no such set: " + absent.join(", "));
  if (errs.length) { console.log("FAILED (nothing written)\n  " + errs.join("\n  ")); return 1; }
  const touched = new Set(), n = {}; let none = [];
  for (const r of require("./question-audit").run()) {
    if (only.length && !only.includes(r.set)) continue;
    const q = load(r.set).items.find(x => x.id === r.id); if (named.has(q.id)) { n[q.concept] = (n[q.concept] || 0) + 1; continue; }
    const text = [q.stem, ...(q.statements || []), ...(q.options || []), q.explanation].join(" ").replace(/none of (these|the above)/gi, ""), T = r.topics.filter(t => byTopic[t]);
    // a variant inherits its source question's lessons, but an R question needs an R card whatever its source was about
    if (R_CODE.test(q.stem) && !/^rprog/.test(T[0] || "")) T.unshift(...Object.keys(byTopic).filter(t => /^rprog/.test(t)));
    let c = null; for (const t of T) if (!c) c = byTopic[t].find(k => k.match && k.match.test(q.stem)); for (const t of T) if (!c) c = byTopic[t].find(k => k.match && k.match.test(text));
    if (!c && T.length) c = byTopic[T[0]].find(k => !k.match);
    if (!c) { none.push(q.id); if (q.concept) { delete q.concept; touched.add(r.set); } continue; }
    n[c.id] = (n[c.id] || 0) + 1; if (q.concept !== c.id) { q.concept = c.id; touched.add(r.set); }
  }
  touched.forEach(write);
  if (!only.length) fs.writeFileSync(CONCEPTS, JSON.stringify({ concepts: [...known.values()].sort((a, b) => a.id < b.id ? -1 : 1) }, null, 1) + "\n");
  console.log(known.size + " cards; " + Object.values(n).reduce((a, b) => a + b, 0) + " questions have one, " + none.length + " have none");
  if (process.env.VERBOSE) console.log(Object.entries(n).sort().map(x => x.join(" ")).join("\n") + "\nnone: " + none.slice(0, 400).join(" "));
  const unused = [...known.keys()].filter(k => !n[k]); if (unused.length && !only.length) console.log("no question uses: " + unused.join(", "));
  return 0;
}

const save = (s, d) => { cache[s] = d; write(s); };   // for tools/question-charts.js
module.exports = { parse, check, calc, numbers, matches, save, DIR };
if (require.main === module) {
  const [cmd, ...files] = process.argv.slice(2), known = new Map(readConcepts().map(c => [c.id, c]));
  const list = cmd === "check" ? fs.readdirSync(DIR).filter(f => f.endsWith(".txt")).map(f => path.join(DIR, f)) : files;
  if (cmd === "cards") process.exit(cards(known, files));
  if (!["apply", "check"].includes(cmd) || !list.length) { console.log("usage: teach.js apply <file>... | teach.js check"); process.exit(cmd === "check" ? 0 : 2); }
  for (const f of allFiles()) for (const c of parse(f).concepts) if (!known.has(c.id)) { const { at, match, ...k } = c; known.set(c.id, k); }
  let nq = 0, exprs = 0, failed = false;
  for (const f of list) {
    const F = check(f, load, known);
    if (cmd === "check") for (const it of F.items) { const q = ((load(it.set) || {}).items || []).find(x => x.id === it.id);
      if (q && (q.concept !== it.concept || Object.keys(it.notes).length && JSON.stringify(q.optNotes || {}) !== JSON.stringify(Object.fromEntries(Object.keys(it.notes).sort().map(l => [l, clean(it.notes[l])]))))) F.errs.push(it.at + " " + it.id + ": the seed no longer matches this file; run apply, or edit both"); }
    if (F.errs.length) { failed = true; console.log("FAILED " + path.basename(f) + " (nothing written)\n  " + F.errs.join("\n  ")); continue; }
    nq += F.items.length; for (const it of F.items) exprs += Object.keys(it.exprs).length + it.ans.filter(a => !/^why\s/.test(a)).length;
    if (cmd === "apply") {
      const on = new Date().toISOString().slice(0, 10), touched = new Set();
      for (const c of F.concepts) { const { at, match, ...k } = c; known.set(c.id, k); }
      for (const it of F.items) { put(load(it.set).items.find(x => x.id === it.id), it, on); touched.add(it.set); }
      touched.forEach(write);
      fs.writeFileSync(CONCEPTS, JSON.stringify({ concepts: [...known.values()].sort((a, b) => a.id < b.id ? -1 : 1) }, null, 1) + "\n");
    }
  }
  console.log((cmd === "apply" ? "applied " : "checked ") + nq + " questions, " + exprs + " computed claims");
  process.exit(failed ? 1 : 0);
}
