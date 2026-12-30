#!/usr/bin/env node
/* "Read the question" for long question texts: what is given, what to find, and what is stated but not needed.
 *
 *   node tools/question-reads.js apply    check every entry in teach/question-reads.json, then write them into the seeds
 *   node tools/question-reads.js check    the same check, and that the seeds hold exactly these entries (CI: tests/explain.test.js)
 *
 * One entry per question: { id, given: [facts], find, skip? }. Written by hand: a script that copied the facts out of the text only
 * repeated short questions, and took statements that were to be judged for facts. A number in an entry must stand in the question,
 * in its solution or be a small whole number, so a mistyped figure is caught. "skip" names something the text states and the
 * solution does not use. */
const fs = require("fs"), path = require("path"), { ROOT, SEED } = require("./seed-docs");
const FILE = path.join(ROOT, "teach", "question-reads.json");
const nums = s => String(s).replace(/·/g, ".").replace(/(\d),(?=\d{3}\b)/g, "$1").match(/\d+(?:\.\d+)?/g) || [];
function check(entries, find) {
  const errs = [], seen = new Set();
  for (const e of entries) {
    const bad = m => errs.push(e.id + ": " + m), q = find(e.id);
    if (seen.has(e.id)) bad("listed twice"); seen.add(e.id);
    if (!q) { bad("no such question"); continue; }
    const parts = [...e.given, e.find, ...(e.skip ? [e.skip] : [])], text = parts.join(" ");
    if (e.given.length < 2 || e.given.length > 5) bad("list two to five facts");
    if (Object.keys(e).some(k => !["id", "given", "find", "skip"].includes(k)) || parts.some(p => !p || /\.$/.test(p))) bad("an empty part, an unknown field, or a full stop at the end");
    const w = /\b(clearly|obviously|simply|just|easily|trivially|note that|of course)\b/i.exec(text); if (w) bad('do not write "' + w[0] + '"');
    const have = new Set(nums([q.stem, ...(q.options || []), ...(q.work || []), q.explanation].join(" ")).map(Number));
    const odd = nums(text).map(Number).filter(n => !have.has(n) && !(Number.isInteger(n) && n <= 10) && ![...have].some(h => Math.abs(h - n * 100) < 1e-9 || Math.abs(100 - h - n) < 1e-9 || Math.abs(h - 1 + n) < 1e-9));
    if (odd.length) bad("a number that is not in the question: " + odd.join(", "));
  }
  return errs;
}
const same = (q, e) => q && JSON.stringify([q.given, q.find, q.skip]) === JSON.stringify([e.given, e.find, e.skip]);
module.exports = { check, same, FILE };
if (require.main === module) {
  const teach = require("./teach"), cmd = process.argv[2], entries = JSON.parse(fs.readFileSync(FILE, "utf8")), at = {}, sets = {};
  for (const s of fs.readdirSync(SEED).filter(f => f.endsWith(".json"))) { const d = JSON.parse(fs.readFileSync(path.join(SEED, s), "utf8")); if (Array.isArray(d.items)) { sets[s] = d; for (const q of d.items) if (q && q.id) at[q.id] = [s, q]; } }
  const errs = check(entries, id => at[id] && at[id][1]);
  if (cmd === "check") for (const e of entries) if (at[e.id] && !same(at[e.id][1], e)) errs.push(e.id + ": the seed holds another text; run apply");
  if (errs.length || !["apply", "check"].includes(cmd)) { console.log(errs.length ? "FAILED (nothing written)\n  " + errs.join("\n  ") : "usage: question-reads.js apply | check"); process.exit(1); }
  if (cmd === "apply") for (const s of new Set(entries.map(e => at[e.id][0]))) {
    for (const e of entries) if (at[e.id][0] === s) { const q = at[e.id][1]; q.given = e.given; q.find = e.find; if (e.skip) q.skip = e.skip; else delete q.skip; }
    teach.save(s.replace(/\.json$/, ""), sets[s]);
  }
  console.log((cmd === "apply" ? "applied " : "checked ") + entries.length + " entries against their questions");
}
