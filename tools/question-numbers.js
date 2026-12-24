#!/usr/bin/env node
/* Permanent question numbers, so a learner can say "question 127".
 *
 * seed/meta_numbers.json holds one list, "keys". A question's number is its place in that list: the first key is 1.
 * The list only ever grows at the end. Nothing is reordered, removed or reused, so a number once shown never changes.
 * The first 2,304 are the question bank in module order; the lesson (mastery) questions follow; later ones come after.
 * A key is the question id, or "set::id" for the few ids that two modules gave to different questions. One id stored twice in
 * one module is one question (the app shows it once), so both copies carry the same number.
 *
 *   node tools/question-numbers.js --write    give every new question the next free number (run it after adding questions)
 *   node tools/question-numbers.js            check: fails on a repeated key or a list that changed anywhere but its end;
 *                                             questions still without a number are reported, and the app shows their id
 */
const fs = require("fs"), path = require("path"), { execFileSync } = require("child_process");
const FILE = path.join(__dirname, "..", "seed", "meta_numbers.json"), REL = "seed/meta_numbers.json";
const RULE = "A question's number is its place in keys, from 1. Append only: never reorder, remove or reuse. Written by tools/question-numbers.js.";
const read = () => { try { return JSON.parse(fs.readFileSync(FILE, "utf8")).keys; } catch (e) { if (e.code === "ENOENT") return []; throw e; } };

/* Puts q.no on copies of the items; the seed objects themselves are left alone. qsets: [{stem, data}] as listSeeds gives them. */
function numbered(qsets, keys = read()) {
  const at = new Map(keys.map((k, i) => [k, i + 1]));
  return Object.fromEntries(qsets.map(s => [s.stem, { ...s.data, items: s.data.items.map(q => {
    const no = at.get(s.stem + "::" + q.id) || at.get(q.id); return no ? { ...q, no } : q; }) }]));
}
/* The keys of every question, bank first, in catalog module order, then by set name and place in the set. */
function wanted(qsets, catalog) {
  const mod = new Map(catalog.modules.map((m, i) => [m.id, i])), seen = new Map();
  const isMastery = s => s.data.source === "mastery";
  for (const s of qsets) for (const q of s.data.items) seen.set(q.id, (seen.get(q.id) || new Set()).add(s.data.moduleId));
  const rank = s => [isMastery(s) ? 1 : 0, mod.has(s.data.moduleId) ? mod.get(s.data.moduleId) : 999];
  return qsets.slice().sort((a, b) => { const x = rank(a), y = rank(b); return x[0] - y[0] || x[1] - y[1] || a.stem.localeCompare(b.stem, "en", { numeric: true }); })
    .flatMap(s => s.data.items.map(q => ({ id: q.id, scoped: s.stem + "::" + q.id, shared: seen.get(q.id).size > 1 })));
}
function missing(want, keys) { const has = new Set(keys); return want.filter(w => !has.has(w.scoped) && !(has.has(w.id) && !w.shared)).map(w => w.shared ? w.scoped : w.id).filter((k, i, all) => all.indexOf(k) === i); }

module.exports = { numbered, wanted, missing, read };
if (require.main === module) {
  const { listSeeds, readSeed } = require("./seed-docs.js");
  const want = wanted(listSeeds().qsets, readSeed("catalog.json")), keys = read(), add = missing(want, keys), bad = [];
  if (new Set(keys).size !== keys.length) bad.push("a key is listed twice, so one question has two numbers");
  /* Compared with the main this branch started from: a branch that is only behind has moved nothing (PR #218 failed that way
     on 25 Dec 2026). If both sides then add numbers, git reports the conflict at the merge. */
  const git = (...a) => execFileSync("git", a, { cwd: path.dirname(FILE), encoding: "utf8", stdio: ["ignore", "pipe", "ignore"], maxBuffer: 1 << 26 });
  let from = "origin/main"; try { from = git("merge-base", "HEAD", "origin/main").trim() || from; } catch (e) { /* a shallow clone */ }
  let base = null; try { base = JSON.parse(git("show", from + ":" + REL)).keys; } catch (e) { /* no main here, or no list on it yet */ }
  if (base) { const i = base.findIndex((k, j) => keys[j] !== k); if (i >= 0) bad.push("number " + (i + 1) + " belongs to " + base[i] + " on main but to " + (keys[i] || "nothing") + " here. Take main's list, then run --write"); }
  const both = want.filter(w => w.shared && keys.includes(w.id)); if (both.length) bad.push("a new question reuses the id of a numbered one: " + both[0].scoped);
  if (bad.length) { console.log("FAILED question numbers: " + bad.join("; ")); process.exit(1); }
  if (process.argv.includes("--write")) {
    fs.writeFileSync(FILE, JSON.stringify({ rule: RULE, keys: keys.concat(add) }, null, 0).replace('"keys":[', '\n"keys":[\n').replace(/","/g, '",\n"').replace(/\]\}$/, "\n]}\n"));
    console.log("numbered " + add.length + " new questions; the list now ends at " + (keys.length + add.length));
  } else console.log("question numbers: " + keys.length + " assigned" + (add.length ? ". WITHOUT A NUMBER: " + add.length + " (" + add.slice(0, 5).join(", ") + "). Run: node tools/question-numbers.js --write" : ", none missing"));
}
