#!/usr/bin/env node
/* The mix-up tool (tools/misconceptions.js): what it must refuse, on made-up entries. */
const assert = require("assert"), { parse, build } = require("../tools/misconceptions.js");
let n = 0; const t = (name, f) => { try { f(); } catch (e) { e.message = name + ": " + e.message; throw e; } n++; };
const TXT = "# note\n@ a-b | Two things\nW w\nR r\nY y\nX x\nM m\nL m-t1:s1\nT t\nA a\nQ q1:B q2 p1:C\n";
const q = (id, more) => Object.assign({ id, options: ["1", "2", "3", "4"], answer: "A", optNotes: { B: "no", C: "no" } }, more);
const world = () => ({ lessons: { "m-t1": new Set(["s1"]) }, scoped: new Set(["two"]), questions: { q1: { q: q("q1"), moduleId: "m" }, q2: { q: q("q2"), moduleId: "k" }, two: { q: q("two"), moduleId: "m" }, p1: { q: q("p1"), moduleId: "m", mastery: true } } });
const run = (txt = TXT) => { const p = parse(txt, "f"), r = build(p.entries, world()); return { ...r, problems: p.problems.concat(r.problems) }; };
const says = (txt, x) => { const p = run(txt).problems; assert(p.some(e => e.includes(x)), "expected '" + x + "', got " + JSON.stringify(p)); };
t("a complete entry is accepted", () => { const r = run(), m = r.list[0]; assert.deepStrictEqual(r.problems, []);
  assert.deepStrictEqual([m.moduleId, m.options, m.practice, m.mods, m.lessons], ["m", { q1: "B", p1: "C" }, ["q1", "q2"], ["m", "k"], [{ t: "m-t1", s: "s1" }]]); });
t("Windows line ends read the same", () => assert.deepStrictEqual(run(TXT.replace(/\n/g, "\r\n")), run()));
for (const [f, k] of [["W w", "wrong"], ["R r", "right"], ["Y y", "why"], ["X x", "counter"], ["M m", "math"], ["L m-t1:s1", "lessons"], ["T t", "exercise"], ["A a", "answer"], ["Q q1:B q2 p1:C", "links"]]) t("missing " + k, () => says(TXT.replace("\n" + f + "\n", "\n"), "'" + k + "' is missing"));
t("a lesson or section that does not exist", () => { says(TXT.replace("m-t1:s1", "m-t9:s1"), "no lesson m-t9"); says(TXT.replace("m-t1:s1", "m-t1:s7"), "no section 's7'"); });
t("the correct answer is never a mix-up", () => says(TXT.replace("q1:B", "q1:A"), "is the correct answer"));
t("an option without its note", () => says(TXT.replace("q1:B", "q1:D"), "has no note"));
t("a letter that is not an option", () => says(TXT.replace("q1:B", "q1:E"), "has no option E"));
t("an unknown question, a repeated one, and an id two questions share", () => { says(TXT.replace("q2", "q9"), "no question q9"); says(TXT.replace("q2", "q1"), "linked twice"); says(TXT.replace("q2", "two"), "two questions share"); });
t("a mastery question is never practice", () => says(TXT.replace("p1:C", "p1"), "mastery pool"));
t("the same id twice, and a field twice", () => { says(TXT + TXT, "used twice"); says(TXT.replace("R r", "W r"), "has W twice"); });
t("at most two cards behind one option", () => says(TXT + TXT.replace("a-b", "c") + TXT.replace("a-b", "d"), "two at most"));
console.log(n + "/" + n + " misconception checks passed");
