#!/usr/bin/env node
/* Does the lesson behind each concept card teach what the card's questions need?
 *
 *   node tools/lesson-coverage.js            the cards whose lesson lacks something, and what it lacks
 *   node tools/lesson-coverage.js --write    also write reports/lesson_coverage.csv, the coverage matrix by concept
 *
 * tools/lesson-needs.txt names, for each card, the ideas its lesson must teach. An idea counts only when it appears in a
 * teaching scene: the mastery test, the summary and the metadata do not count. A lesson also needs at least two problems
 * solved with the learner (worked, completion or guided scenes). "yes" therefore means "every required idea is taught and
 * practised", which a title alone can never earn; it does not claim that the explanation is the best possible. */
const fs = require("fs"), path = require("path"), { ROOT, buildDocs } = require("./seed-docs");
const SKIP = new Set(["quiz", "summary"]), PRACTICE = new Set(["worked", "completion", "guided"]);
const textOf = v => typeof v === "string" ? v : Array.isArray(v) ? v.map(textOf).join("\n") : v && typeof v === "object" ? Object.values(v).map(textOf).join("\n") : "";
function needs() {
  const out = {};
  for (const l of fs.readFileSync(path.join(ROOT, "tools/lesson-needs.txt"), "utf8").split(/\r?\n/)) {
    if (!l.trim() || l[0] === "#") continue;
    const i = l.indexOf(": "); out[l.slice(0, i)] = l.slice(i + 2).split(/\s+;\s+/); }
  return out;
}
function coverage(docs) {
  docs = docs || buildDocs().docs;
  const N = needs(), L = {}, out = {};
  for (const k in docs) if (k.startsWith("lessons/")) L[docs[k].topicId] = docs[k];
  for (const c of docs["meta/concepts"].concepts) {
    const l = L[c.topic], want = N[c.id]; if (!l || !want) { out[c.id] = { topic: c.topic, adequate: l ? "not assessed" : "no lesson yet", missing: l ? [] : ["the lesson itself"], examples: 0 }; continue; }
    const t = textOf(l.scenes.filter(s => !SKIP.has(s.kind))), missing = want.filter(w => !new RegExp(w, /[A-Z]{2}/.test(w) ? "" : "i").test(t));
    const examples = l.scenes.filter(s => PRACTICE.has(s.kind)).length;
    out[c.id] = { topic: c.topic, adequate: missing.length || examples < 2 ? "partly" : "yes", missing, examples };
  }
  return out;
}
module.exports = { coverage, needs };
if (require.main === module) {
  const C = coverage(), ids = Object.keys(C);
  for (const id of ids) if (C[id].adequate !== "yes") console.log(id + ": " + C[id].adequate + " | " + C[id].missing.join(" ; ") + " | " + C[id].examples + " worked problems");
  console.log(ids.length + " concepts; " + ids.filter(i => C[i].adequate === "yes").length + " fully taught by their lesson");
  if (process.argv.includes("--write")) fs.writeFileSync(path.join(ROOT, "reports/lesson_coverage.csv"), "concept,lesson,adequate,workedProblems,missing\n" + ids.map(i => [i, C[i].topic, C[i].adequate, C[i].examples, '"' + C[i].missing.join("; ").replace(/"/g, '""') + '"'].join(",")).join("\n") + "\n");
}
