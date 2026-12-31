#!/usr/bin/env node
/* The module gates (tools/gates.js): what must keep a gate shut, on a made-up course of one module, and the real one. */
const assert = require("assert"), { gates, readme, print, notes, GATES } = require("../tools/gates");
let n = 0; const t = (name, f) => { try { f(); } catch (e) { e.message = name + ": " + e.message; throw e; } n++; };
const lesson = () => ({ topicId: "m-t1", moduleId: "m", title: "L", status: "approved", overview: {}, prereq: [{ name: "Sums", links: [{ t: "m-t1", s: "a" }] }], scenes: [
  { id: "a", kind: "foundation", items: [{ ask: "Add" }] }, { id: "b", kind: "intuition", body: ["Idea"] }, { id: "c", kind: "theory", blocks: [{ t: "def", body: "Mean" }], visuals: [{}] },
  { id: "d", kind: "worked", steps: ["One"] }, { id: "e", kind: "guided", solution: "Two" }, { id: "f", kind: "trapcheck", items: [] }, { id: "g", kind: "summary", body: ["End"] }, { id: "q", kind: "quiz", setId: "pool" }] });
/* a world in which every countable condition holds */
function world() {
  const l = lesson(), q = i => ({ id: "q" + i, set: "s", card: "k", lesson: "m-t1", teach: "c" }), qs = [q(1), q(2), q(3)];
  const M = { lessons: { "m-t1": l }, questions: qs, rows: [{ id: "mean", name: "Mean", kind: "formula", where: [{ lesson: "m-t1", section: "c" }], needs: [], taught: "yes", worked: ["m-t1:d"], pictures: ["m-t1:c"], questions: ["q1", "q2", "q3"] }] };
  const docs = { "meta/catalog": { modules: [{ id: "m", name: "Mod", sylOrder: 1 }] }, "qsets/pool": { items: Array(20).fill({}) }, "qsets/joint": { joins: ["m"], items: [] } };
  const seen = () => ({ what: "Read.", sections: { "m-t1": Object.fromEntries(l.scenes.filter(s => s.kind !== "quiz").map(s => [s.id, print(s)])) } });
  return { M, docs, l, src: { notes: [], exists: () => true, readings: { maths: seen(), learner: seen() }, scripts: { "verify_m1.py": "" }, stems: { "m-t1": "m1" }, cards: { k: { adequate: "yes" } },
    audit: qs.map(x => ({ id: x.id, set: "s", need: "", q: { level: 1, checked: { status: "verified" } } })), tested: { conclusion: "success", what: "here" } } };
}
const run = f => { const w = world(); f && f(w); const X = gates(w.M, w.docs, w.src); return { X, m: X.modules[0] }; };
const shut = (g, words, f) => t(g + ": " + words, () => { const { m } = run(f); assert.strictEqual(m.state[g], "open", "gate " + g + " is " + m.state[g]); assert(m.conditions[g].some(c => c.state === "open" && c.what.includes(words)), JSON.stringify(m.conditions[g])); });

t("with nothing left to count, only what nobody has confirmed holds a gate back", () => { const { X, m } = run(); assert.deepStrictEqual(X.errors, []);
  assert.deepStrictEqual(m.state, { A: "passed", B: "passed", C: "unproven", D: "passed", E: "unproven", F: "passed", G: "passed", H: "unproven", I: "passed" }); assert.strictEqual(m.overall, "In progress"); assert.strictEqual(m.statuses.complete, false); });
shut("A", "official syllabus", w => { w.M.rows[0].taught = "partly"; });
shut("B", "refreshes as many ideas", w => { w.l.prereq.push({ name: "Logs", links: [{ t: "m-t1", s: "a" }] }); });
shut("B", "is linked to the section", w => { w.l.prereq[0].links = []; });
shut("C", "a note on each wrong option", w => { w.src.audit[0].need = "other options"; });
shut("C", "every idea listed for each concept", w => { w.src.cards.k.adequate = "partly"; });
shut("D", "recorded solution", w => { w.src.audit[1].q.checked = undefined; });
shut("D", "recorded solution", w => { w.src.audit[1].q.checked.status = "manual"; });
shut("D", "script or a dated audit", w => { w.src.scripts = { "verify_m11.py": "lesson_m12 m-t12" }; });
shut("D", "second reading", w => { w.l.scenes[2].blocks[0].body = "Mean, changed after the reading"; });
shut("E", "new to the topic", w => { w.l.scenes.splice(3, 0, { id: "new", kind: "theory", visuals: [{}], blocks: [] }); });
shut("E", "has an overview", w => { w.l.scenes = w.l.scenes.filter(s => s.kind !== "summary"); });
shut("F", "theory section", w => { delete w.l.scenes[2].visuals; });
shut("G", "lead first", w => { w.M.rows[0].questions.pop(); });
shut("G", "mastery test of 20", w => { w.docs["qsets/pool"].items.pop(); });
shut("G", "six levels", w => { delete w.src.audit[2].q.level; });
shut("H", "combines this module", w => { delete w.docs["qsets/joint"]; });
shut("I", "approved", w => { w.l.status = "review"; });
shut("I", "browser tests", w => { w.src.tested.conclusion = "failure"; });
t("tests nobody reported are not proven, never passed", () => { assert.strictEqual(run(w => { w.src.tested = null; }).m.state.I, "unproven"); assert.strictEqual(run(w => { w.src.tested.conclusion = ""; }).m.state.I, "unproven"); });
t("a new picture does not make a section unread", () => assert.strictEqual(run(w => { w.l.scenes[2].visuals.push({ title: "New" }); }).m.state.D, "passed"));
t("a question missing from the audit is not taken as good", () => assert.strictEqual(run(w => { w.src.audit.pop(); }).m.state.C, "open"));
t("a gap noted by hand keeps its gate open", () => { const { m } = run(w => { w.src.notes = ["open | D | m-t1 | A table to compare"]; }); assert.strictEqual(m.state.D, "open"); });
t("evidence by hand must name real files, lessons and gates", () => { const L = { "m-t1": lesson() }, e = (l, ok = true) => notes([l], L, ["m"], () => ok).errors.length;
  assert.deepStrictEqual(["checked | m-t1 | f.py | x", "open | A | m | x"].map(l => e(l)), [0, 0]); assert.deepStrictEqual([e("checked | m-t1 | f.py | x", false), e("checked | m-t9 | f.py | x"), e("open | Z | m | x"), e("open | A | zz | x"), e("something")], [1, 1, 1, 1, 1]); });
t("a reading of a lesson that does not exist is refused", () => assert(run(w => { w.src.readings.maths.sections["m-t7"] = {}; }).X.errors.length === 1));
t("the real course: twelve modules, nine gates, no error, and a report without an overall percentage", () => {
  const { docs } = require("../tools/seed-docs").buildDocs(), X = gates(require("../tools/coverage").build(docs), docs), s = readme(X);
  assert.deepStrictEqual(X.errors, []); assert.strictEqual(X.modules.length, 12); assert(X.modules.every(m => Object.keys(m.state).join("") === Object.keys(GATES).join("")));
  assert(X.modules.every(m => m.overall === "In progress" || Object.values(m.state).every(v => v === "passed"))); assert(!/undefined|NaN|\[object|\d%/.test(s)); });
console.log("module gates: " + n + " checks passed");
