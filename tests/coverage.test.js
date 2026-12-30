#!/usr/bin/env node
/* The coverage matrix (tools/coverage.js): what it must notice, on a made-up course of one lesson, and on the real one. */
const assert = require("assert"), { build, measures } = require("../tools/coverage"), { readme, sample } = require("../tools/coverage-report");
let n = 0; const t = (name, f) => { try { f(); } catch (e) { e.message = name + ": " + e.message; throw e; } n++; };
const docs = () => ({
  "meta/catalog": { modules: [{ id: "m", paper: 2 }, { id: "pe", paper: 2, subject: "physed" }] }, "meta/concepts": { concepts: [{ id: "m-t1.a", topic: "m-t1" }] },
  "lessons/x": { topicId: "m-t1", moduleId: "m", scenes: [
    { id: "s1", kind: "theory", title: "Markov inequality", blocks: [{ text: "Markov bounds a tail probability by the mean." }], visuals: [{}] },
    { id: "s2", kind: "theory", title: "Poisson counts", blocks: [{ text: "Poisson counts have equal mean and variance." }] },
    { id: "s3", kind: "worked", title: "Worked", steps: ["Use the Poisson variance"] }, { id: "q", kind: "quiz", title: "Test", text: "Chebyshev" }] },
  "qsets/a": { moduleId: "m", source: "mastery", items: [{ id: "q1", concept: "m-t1.a", stem: "Poisson counts with variance 4", options: ["2", "4"], answer: "B", explanation: "Equal mean and variance" }] },
  "qsets/pe": { moduleId: "pe", source: "mastery", items: [{ id: "p1", stem: "x", options: [], answer: "A" }] } });
const off = ["== I: One", "Tail bounds, counts."], rows = ["== I", "= Tail bounds", "tail | theorem | Markov | m-t1:s1 | Markov |", "= counts", "pois | concept | Poisson | m-t1:s2 | Poisson ; variance | tail"];
const run = (topics = rows, d = docs(), official = off) => build(d, { official, topics }), swap = (a, b) => rows.map(r => r.replace(a, b)), says = (M, x) => assert(M.errors.some(e => e.includes(x)), "expected \"" + x + "\" in " + JSON.stringify(M.errors));
t("a sound breakdown has no errors", () => { const M = run(); assert.deepStrictEqual(M.errors, []); assert.deepStrictEqual(M.rows.map(r => r.taught), ["yes", "yes"]); });
t("a question goes to the section about its subject, and Physical Education is left out", () => { const M = run(); assert.deepStrictEqual(M.questions.map(q => [q.id, q.teach, q.second, q.practise]), [["q1", "s2", "s1", "s3"]]); assert.deepStrictEqual(M.rows[1].questions, ["q1"]); });
t("words of the syllabus that no row covers are named", () => says(run(rows.slice(0, 3)), "no row covers \", counts.\""));
t("a phrase the syllabus does not contain is refused", () => says(run(swap("= counts", "= queues")), "not in the official text"));
t("a phrase without a subtopic is refused", () => says(run(rows.filter(r => !r.startsWith("tail"))), "no subtopic under \"Tail bounds\""));
t("a section that is not there is refused", () => says(run(swap("m-t1:s2", "m-t1:s9")), "no section m-t1:s9"));
t("an idea that only the test mentions does not count", () => says(run(swap("s1 | Markov |", "s1 | Chebyshev |")), "no longer teach Chebyshev"));
t("a lesson that loses an idea is noticed", () => { const d = docs(); d["lessons/x"].scenes[1].blocks = [{ text: "Counts." }]; says(run(rows, d), "no longer teach variance"); });
t("a known gap is allowed, and a filled one must be unmarked", () => { const M = run(swap("tail | theorem | Markov | m-t1:s1 | Markov", "!+tail | theorem | Markov | - | Chernoff")); assert.deepStrictEqual(M.errors, []); assert.strictEqual(M.rows[0].taught, "no"); assert.strictEqual(M.rows[0].beyond, true); says(run(swap("tail | theorem", "!tail | theorem")), "gap is filled"); });
t("prerequisites may not form a circle or name nothing", () => { says(run(swap("s1 | Markov |", "s1 | Markov | pois")), "circle"); says(run(swap("variance | tail", "variance | nothing")), "unknown subtopic"); });
t("practice in another lesson counts only when a hand-checked line names a solved problem", () => {
  const go = practice => build(docs(), { official: off, topics: rows, practice }); assert.deepStrictEqual(go([]).rows[0].worked, []);
  const M = go(["tail | m-t1:s3"]); assert.deepStrictEqual(M.errors, []); assert.deepStrictEqual(M.rows[0].worked, ["m-t1:s3"]);
  says(go(["tail | m-t1:s1"]), "not a solved problem"); says(go(["tail | m-t1:s9"]), "not a solved problem"); says(go(["nothing | m-t1:s3"]), "cannot use this line"); });
t("the stated accuracy is the one in the marked sample", () => { const s = sample(); assert.deepStrictEqual(s, { of: 60, first: 47, either: 53 }); });
t("the real matrix is sound, and its report gives each measure separately", () => {
  const M = build(); assert.deepStrictEqual(M.errors, []); assert(M.rows.length > 250 && M.questions.length > 5000);
  const s = readme(M, measures(M)); for (let i = 1; i <= 10; i++) assert(s.includes("\n## " + i + ". "), "report " + i); assert(!/undefined|\| NaN \||\[object/.test(s)); });
t("every topic's cards have exactly one default, so tools/teach.js cards can give a new question its card", () => {
  const fs = require("fs"), path = require("path"), T = require("../tools/teach"), n = {};
  for (const f of fs.readdirSync(T.DIR).filter(f => f.endsWith(".txt"))) for (const c of T.parse(path.join(T.DIR, f)).concepts) n[c.topic] = (n[c.topic] || 0) + (c.match ? 0 : 1);
  assert.deepStrictEqual(Object.keys(n).filter(k => n[k] !== 1), []); });
console.log("coverage: " + n + " checks passed");
