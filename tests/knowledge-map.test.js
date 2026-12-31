/* tools/knowledge-map.js on a made-up syllabus, and what the site is given from the real one. */
const { parse, build, mapDoc, reach } = require("../tools/knowledge-map"), { buildDocs } = require("../tools/seed-docs");
let bad = 0, n = 0; const ok = (what, x, d) => { n++; if (!x) { bad++; console.log("FAIL " + what + (d ? ": " + d : "")); } };
const row = (id, needs) => ({ id, name: id, kind: "concept", needs, where: [{ lesson: "x-t1", section: "s1" }], questions: [] });
const M = () => ({ errors: [], rows: [row("a", []), row("b", ["a"]), row("c", ["b"])], lessons: { "x-t1": { moduleId: "x", scenes: [{ id: "s1", kind: "theory", title: "One", blocks: ["a gamma law, E(Y | X)"] }] } } });
const run = src => build({}, src, M()).errors.join("\n"), base = "b < a | because of a\nc < b | because of b\n";
ok("a complete graph passes", run(base + "a ~ c | both, E(Y | X) | x-t1:s1 | gamma") === "", run(base + "a ~ c | both, E(Y | X) | x-t1:s1 | gamma"));
ok("a need with no reason", /c < b: no reason/.test(run("b < a | why")));
ok("a reason with no need", /c < a: topics-107.txt has no such need/.test(run(base + "c < a | why")));
ok("a hidden link its section does not state", /does not say beta/.test(run(base + "a ~ c | why | x-t1:s1 | gamma ; beta")));
ok("a hidden link to no section", /no section x-t1:s9/.test(run(base + "a ~ c | why | x-t1:s9 | gamma")));
ok("a hidden link that is a direct need", /already a direct need/.test(run(base + "a ~ b | why | x-t1:s1 | gamma")));
ok("a hidden link written twice, either way round", /written twice/.test(run(base + "a ~ c | w | x-t1:s1 | gamma\nc ~ a | w | x-t1:s1 | gamma")));
ok("an unknown subtopic", /unknown subtopic/.test(run(base + "a ~ z | why | x-t1:s1 | gamma")));
ok("a line that cannot be read", parse("a -> b").errors.length === 1);
ok("a reason may hold a bar", parse("a ~ c | uses E(Y | X) | x-t1:s1 | gamma").hidden[0].why === "uses E(Y | X)");
ok("reach goes nearest first and never twice", reach("c", x => ({ c: ["b", "a"], b: ["a"], a: [] })[x]).join() === "b,a");

const { docs } = buildDocs(), D = mapDoc(docs), src = {};
for (const k in docs) if (k.startsWith("qsets/")) for (const q of docs[k].items) (src[q.id] = src[q.id] || []).push(docs[k].source);
ok("no question of a mastery pool, and none whose id two sets share", D.nodes.every(x => x.q.every(id => src[id].length === 1 && src[id][0] !== "mastery") && x.test.every(id => src[id].length === 1 && src[id][0] === "mastery")));
ok("every subtopic opens a lesson section and has its reasons", D.nodes.every(x => x.at.length && x.at.every(a => a.h) && x.needs.every(y => y[1].length > 15)));
console.log(bad ? bad + " of " + n + " failed" : "knowledge-map: " + n + " checks passed"); process.exit(bad ? 1 : 0);
