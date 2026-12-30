#!/usr/bin/env node
/* Practice sets, review dates and bank search (src/51-practice.js), against the real built bank.
 * Run:  npm run build && node tests/practice.test.js   (exit 1 on any failure). No browser needed. */
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, ".."), SITE = path.join(ROOT, "site");
if (!fs.existsSync(path.join(SITE, "data.json"))) { console.error("FAILED: site/ is not built. Run: npm run build"); process.exit(2); }
const results = [];
const check = (name, ok, detail) => { results.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + name + (ok || !detail ? "" : "  — " + detail)); };
const data = JSON.parse(fs.readFileSync(path.join(SITE, "data.json"), "utf8")), docs = data.docs || data;
const S = { filt: {}, bank: {}, att: {} };
const api = Function("S", "allQ", "modById", "isFree", "isFlagged", "isQDone", "statusOf", "attOf", "now", "lessonsFor", "progressKeyOf",
  fs.readFileSync(path.join(ROOT, "src", "51-practice.js"), "utf8") + "\nreturn {isDue, reviewGap, pickSet, familyOf, bankList, DAY};")(
  S, () => Object.values(S.bank).flat(), id => ({ id, paper: 2 }), q => !(q.options || []).length, q => !!(S.att[q.id] || {}).f, q => !!(S.att[q.id] || {}).d,
  q => { const a = S.att[q.id]; return !a || !a.n ? "unseen" : a.o ? "correct" : "wrong"; }, q => S.att[q.id], () => T,
  q => String(q.topic).split(" · ").map(t => [t]), q => q.id);
const T = 1.8e12, D = api.DAY;
const qs = [];
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) { const b = docs[k]; if (b.source === "mastery") continue;
  for (const q of b.items) { const x = { ...q, moduleId: b.moduleId, source: b.source || "variant" }; qs.push(x); (S.bank[b.moduleId] = S.bank[b.moduleId] || []).push(x); } }
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const mods = need => Object.keys(S.bank).map(id => ({ id, need: need(id) }));

check("an unanswered or only flagged question is never due", !api.isDue(undefined, T) && !api.isDue({ n: 0, f: 1 }, T));
check("a miss is due the next day, not the same hour", api.isDue({ o: 0, n: 1, t: T - D }, T) && !api.isDue({ o: 0, n: 1, t: T - D / 24 }, T));
const gaps = [2, 3, 4, 8, 30].map(n => api.reviewGap({ o: 1, n }) / D);
check("right answers wait 3, 6, 9, then at most 21 days; right first time waits 21", gaps.join() === "3,6,9,21,21" && api.reviewGap({ o: 1, n: 1 }) / D === 21, gaps.join());

for (const n of [10, 20, 40]) {
  const set = api.pickSet(n, mods(() => 10), qs, () => undefined, T, rnd);
  check("a new learner gets " + n + " different questions, all with options, none from one source twice",
    set.length === n && new Set(set.map(api.familyOf)).size === n && set.every(q => q.options.length && !q.needsReview), "got " + set.length);
}
const big = Object.keys(S.bank)[0], sh = api.pickSet(40, mods(id => id === big ? 60 : 5), qs, () => undefined, T, rnd), c = {};
sh.forEach(q => c[q.moduleId] = (c[q.moduleId] || 0) + 1);
check("a module with more marks to win gets more questions", Object.keys(c).every(id => id === big || c[id] < c[big]), JSON.stringify(c));

const fam = new Set(), olds = []; for (const q of qs) { const f = api.familyOf(q); if (!fam.has(f)) { fam.add(f); olds.push(q); } }
const att = {}; olds.slice(0, 5).forEach(q => att[q.id] = { o: 0, n: 1, t: T - 2 * D }); olds.slice(5, 60).forEach(q => att[q.id] = { o: 1, n: 1, t: T - 40 * D });
const rv = api.pickSet(20, mods(() => 10), qs, q => att[q.id], T, rnd), ids = new Set(rv.map(q => q.id));
check("reviews fill at most half a set, and every due miss comes first", rv.length === 20 && rv.filter(q => att[q.id]).length === 10 && olds.slice(0, 5).every(q => ids.has(q.id)));
const fresh = {}; qs.forEach(q => fresh[q.id] = { o: 1, n: 1, t: T });
check("nothing answered today is served again", api.pickSet(20, mods(() => 10), qs, q => fresh[q.id], T, rnd).length === 0);
qs.forEach(q => fresh[q.id] = { o: 0, n: 1, t: T - D });
check("with no new questions left, reviews fill the set", api.pickSet(20, mods(() => 10), qs, q => fresh[q.id], T, rnd).length === 20);

const find = f => { S.filt = f; return api.bankList(); };
const a = find({ q: "rao blackwell" }), b = find({ q: "Rao–Blackwell" });
check("search ignores case, dashes and accents (" + a.length + " for rao blackwell)", a.length > 3 && a.length === b.length && find({ q: "cramer rao" }).length === find({ q: "Cramér–Rao" }).length && find({ q: "cramer rao" }).length > 3);
check("search that matches nothing gives nothing; an empty one gives everything", !find({ q: "zzqqxx" }).length && find({ q: "" }).length === qs.length);
const t = find({ mod: "nonparam", topic: "nonparam-t5" });
check("the topic filter keeps only that topic (" + t.length + ")", t.length && t.every(q => /nonparam-t5(?!\d)/.test(q.topic)));
check("the topic filter is ignored when no module is chosen", find({ topic: "nonparam-t5" }).length === qs.length);
S.att = att; check("the due filter lists what a set would review", find({ st: "due" }).length === 60, String(find({ st: "due" }).length));

/* numbers and the done mark */
const byNo = {}; for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items) if (q.no) (byNo[q.no] = byNo[q.no] || new Set()).add(docs[k].moduleId + " " + q.id);
check("a number names one question", Object.keys(byNo).length > 4000 && Object.values(byNo).every(v => v.size === 1), Object.keys(byNo).length + " numbers");
S.att = {}; const q127 = qs.find(q => q.no === 127);
check("searching #127 or 127 finds that question alone", ["#127", " 127 "].every(x => { const r = find({ q: x }); return r.length === 1 && r[0] === q127; }));
check("several numbers list several questions", find({ q: "#127, 130" }).length === 2);
check("a number that is no question is searched as text", find({ q: "999999" }).length === 0);
S.att = { [q127.id]: { n: 0, d: T }, [qs[0].id]: { n: 1, o: 1, t: T } };
check("the done mark filters, and is not an attempt", find({ st: "done" }).length === 1 && find({ st: "todo" }).length === qs.length - 1 && find({ st: "tried" }).length === 1 && !api.isDue(S.att[q127.id], T));
const N = require("../tools/question-numbers.js"), set = (stem, source, ids) => ({ stem, data: { source, moduleId: "m", items: ids.map(id => ({ id })) } }), cat = { modules: [{ id: "m" }] };
const k1 = N.missing(N.wanted([set("b", "variant", ["b1"]), set("a", "mastery", ["a1"])], cat), []), k2 = k1.concat(N.missing(N.wanted([set("0new", "pyq", ["n1"]), set("b", "variant", ["b0", "b1"]), set("a", "mastery", ["a1"])], cat), k1));
check("new questions take the next numbers and old ones keep theirs", k1.join() === "b1,a1" && k2.slice(0, 2).join() === "b1,a1" && k2.length === 4);

/* the set counter: a question answered in an earlier sitting is not answered in this set */
{
  const known = { S, esc: String, richText: String, attOf: () => ({ n: 7, o: 1 }), modById: id => ({ id, name: id }), matchLists: () => null, isFree: () => false, FMT: { single: { n: "", hint: "" } },
    refOf: q => q.id, progressKeyOf: q => q.id, pc: (a, b) => a / b, bar: () => "" };
  const drill = Function("known", "with(new Proxy(known,{has:(o,k)=>typeof k==='string'&&(k in o||!(k in globalThis)),get:(o,k)=>typeof k==='symbol'?undefined:k in o?o[k]:()=>''})){" + fs.readFileSync(path.join(ROOT, "src", "53-drill.js"), "utf8") + ";return drillHTML}")(known);
  const q = { id: "q1", moduleId: "m", format: "single", stem: "s", options: ["1", "2", "3", "4"], answer: "A", explanation: "e" };
  const counter = log => { S.drill = { list: [q, { ...q, id: "q2" }], i: 0, pick: null, verd: {}, mp: {}, log, seen: {}, shown: false, sum: false }; return (/(\d+ \/ \d+) answered/.exec(drill()) || [])[1]; };
  const a = counter({}), b = counter({ 0: false });
  check("a new set starts at 0 answered, whatever was answered before, and counts this sitting", a === "0 / 2" && b === "1 / 2", a + ", " + b);
}

const failed = results.filter(x => !x).length;
console.log(failed ? "\nFAILED: " + failed + " of " + results.length : "\nAll " + results.length + " practice checks passed.");
process.exit(failed ? 1 : 0);
