#!/usr/bin/env node
/* The question levels (tools/levels.js) and what the app does with them (src/51-practice.js). No build needed.
 * Run:  node tests/levels.test.js   (exit 1 on any failure) */
const fs = require("fs"), path = require("path"), L = require("../tools/levels.js");
let bad = 0, n = 0; const check = (what, ok, d) => { n++; if (!ok) bad++; console.log((ok ? "PASS " : "FAIL ") + what + (ok || !d ? "" : "  - " + d)); };

const p = L.parse("# head\n#= rule\n\nq1 3 c\r\nq2 6 g\nq1 4 c\nq3 7 c\nq4 2 x\n");
check("a label line is an id, a level from 1 to 6 and who read it", p.level.q1 === 3 && p.level.q2 === 6 && p.how.q2 === "g" && !p.level.q3 && !p.level.q4);
check("two labels, a level 7 and an unknown reader are errors", p.errors.length === 3, p.errors.join("; "));
const a = L.answer("Here you are:\n1 3\n2: 4\n3. 1\n", 3);
check("a reader's answer is read line by line", !a.errors.length && a.got[1] === 3 && a.got[2] === 4 && a.got[3] === 1, a.errors.join("; "));
check("an answer with a number missing, repeated or added is refused", [["1 3\n3 1", 3], ["1 3\n1 4\n2 2", 2], ["1 3\n2 2\n3 3", 2], ["1 9", 1], ["", 1]].every(([t, k]) => L.answer(t, k).errors.length));
const sets = [{ data: { moduleId: "inference", items: [{ id: "a", stem: "S1", options: ["x"], explanation: "e" }, { id: "b" }] } }, { data: { moduleId: "sampling", items: [{ id: "a" }] } }, { data: { moduleId: "pe3", items: [{ id: "z" }] } }];
const Q = L.questions(sets);
check("each Statistics question counts once, and Physical Education is left out", [...Q.keys()].join() === "a,b");
const br = L.brief([Q.get("a"), Q.get("b")]);
check("the brief holds the six rules and every question", [1, 2, 3, 4, 5, 6].every(i => br.includes("\n" + i + " " + L.NAMES[i - 1])) && /\n1\. S1/.test(br) && /\n2\. /.test(br));

const real = L.load(), { docs } = require("../tools/seed-docs").buildDocs(), items = Object.keys(docs).filter(k => k.startsWith("qsets/")).flatMap(k => docs[k].items.map(q => [docs[k].moduleId, q]));
check("the real file has no errors", !real.errors.length, real.errors.slice(0, 3).join("; "));
check("the app gets exactly the labels in the file", items.every(([, q]) => q.level === real.level[q.id]) && items.some(([, q]) => q.level));
check("no Physical Education question has one", items.every(([m, q]) => !/^pe\d/.test(m) || !q.level));

const S = { filt: {}, bank: {} }, qs = [1, 3, 3, 5, undefined].map((level, i) => ({ id: "q" + i, moduleId: "m", level }));
S.bank.m = qs;
const api = Function("S", "allQ", "modById", "pc", "bar", fs.readFileSync(path.join(__dirname, "..", "src", "51-practice.js"), "utf8") + "\nreturn {bankList, levelChoices, levelChip, levelSummary};")(S, () => qs, () => ({}), (x, y) => Math.round(100 * x / y), () => "");
const find = lv => { S.filt = { lv }; return api.bankList().length; };
check("the level filter keeps that level only, and none keeps all", find("3") === 2 && find("5") === 1 && find("6") === 0 && find("") === 5);
check("the filter counts each level, and is not offered when no question has one", /\(2\)/.test(api.levelChoices(qs)[2][1]) && !api.levelChoices([{}, {}]).length);
check("a question without a level shows none", api.levelChip({}) === "" && /Level 3 · Standard/.test(api.levelChip({ level: 3 })));
const sum = api.levelSummary({ list: qs, log: { 0: true, 1: true, 2: false, 4: true } }, [0, 1, 2, 4]);
check("the end of a set counts right answers by level, easiest first", /1 · Foundation.*1 \/ 1.*3 · Standard application.*1 \/ 2/.test(sum) && !/undefined|NaN/.test(sum), sum);
check("a set at one level has no such table", api.levelSummary({ list: qs, log: { 1: true, 2: true } }, [1, 2]) === "");
console.log(bad ? bad + " of " + n + " failed" : "question levels: " + n + " checks passed"); process.exit(bad ? 1 : 0);
