#!/usr/bin/env node
/* The mixed-topic test: questions that need ideas from two modules (seed/<module>_mixed_practice.json, src/54-mock.js).
 *   node tests/mixed.test.js             the questions themselves (part of npm run check; no build needed)
 *   node tests/mixed.test.js --browser   sits the test on the built site (after npm run build) */
const http = require("http"), fs = require("fs"), path = require("path"), ROOT = path.join(__dirname, "..");
let fails = 0; const check = (n, ok, d) => { console.log((ok ? "ok      " : "FAIL    ") + n + (ok || !d ? "" : "  [" + d + "]")); if (!ok) fails++; };
const end = () => { if (fails) { console.error(fails + " failed"); process.exit(1); } console.log("mixed-topic test: all passed"); process.exit(0); };
const mod = t => t.split("-")[0];

function questions() {
  const { listSeeds } = require("../tools/seed-docs"), all = listSeeds(), sets = all.qsets.filter(s => /_mixed_practice$/.test(s.stem));
  const lessons = new Set(all.lessons.map(l => l.data.topicId)), items = sets.flatMap(s => s.data.items.map(q => ({ ...q, set: s })));
  const bad = f => items.filter(q => !f(q)).map(q => q.id).join(" ");
  check("every module has its own set, with at least 2 questions", sets.length === 12 && sets.every(s => s.data.items.length >= 2), String(sets.length));
  check("each question joins two or more modules, its own among them", !bad(q => new Set(q.parts.map(p => mod(p.topic))).size > 1 && q.parts.some(p => mod(p.topic) === q.set.data.moduleId)), bad(q => new Set(q.parts.map(p => mod(p.topic))).size > 1 && q.parts.some(p => mod(p.topic) === q.set.data.moduleId)));
  check("its topics are lessons, and the same ones that it explains", !bad(q => q.topic === q.parts.map(p => p.topic).join(" · ") && q.parts.every(p => lessons.has(p.topic))));
  check("a set lists exactly the modules its questions join", sets.every(s => [...new Set(s.data.items.flatMap(q => q.parts.map(p => mod(p.topic))))].sort().join() === [...s.data.joins].sort().join()));
  check("every question has steps, a note on each wrong option and a check of its answer", !bad(q => (q.work || []).length > 1 && Object.keys(q.optNotes || {}).length === 3 && (q.checked || {}).status === "verified"));
  check("none claims to come from a past paper", sets.every(s => s.data.source === "variant") && !bad(q => !q.year && !q.srcQ && !q.srcQid));
  check("no two questions join the same two lessons", new Set(items.map(q => q.topic.split(" · ").sort().join())).size === items.length);
}

async function browser() {
  const { chromium } = require("playwright"), SITE = path.join(ROOT, "site");
  const server = http.createServer((q, r) => { const f = path.join(SITE, q.url.split("?")[0] === "/" ? "index.html" : q.url.split("?")[0]);
    fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": /json$/.test(f) ? "application/json" : "text/html" }); r.end(b); }); });
  await new Promise(r => server.listen(0, r));
  const br = await chromium.launch(), page = await (await br.newContext({ viewport: { width: 390, height: 800 } })).newPage(), errs = [];
  page.setDefaultTimeout(20000); page.on("pageerror", e => errs.push(e.message));
  const shot = n => process.env.SHOTS ? page.screenshot({ path: path.join(process.env.SHOTS, n + ".png"), fullPage: true }) : null;
  const wide = () => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth);
  await page.goto("http://localhost:" + server.address().port + "/#learn");
  await page.click('[data-login="me"]'); await page.waitForSelector("#v-learn.on");
  await page.click('[data-tab="mock"]'); await page.waitForSelector("#mixStart"); await shot("card");
  check("the card says the questions are new, not from past papers", (await page.textContent("#mixCard")).includes("not from past papers"));
  const start = async () => { await page.click("#mixStart"); await page.waitForFunction(() => S.mock && !S.mock.done); };
  await start();
  const a = await page.evaluate(() => ({ n: S.mock.list.length, mods: new Set(S.mock.list.map(q => q.moduleId)).size, ids: S.mock.list.map(q => q.id), timed: S.mock.timed }));
  check("the test has 12 questions, one from each module, with no time limit", a.n === 12 && a.mods === 12 && !a.timed, JSON.stringify(a));
  check("the question does not say which modules it joins", (await page.textContent("#v-mock")).includes("Mixed topics"));
  await shot("question");
  // answer all; the first two wrong
  for (let k = 0; k < 12; k++) { const L = await page.evaluate(k => { const q = S.mock.list[k]; return k < 2 ? "ABCD".replace(q.answer, "")[0] : q.answer; }, k); await page.click('[data-mgo="' + k + '"]'); await page.click('[data-mopt="' + L + '"]'); }
  await page.click("#mkSubmit"); await page.waitForSelector("#mixLost");
  check("the score is right, and the two missed links are listed with their lessons", (await page.evaluate(() => S.mock.c)) === 10 && await page.locator("#mixLost > div").count() === 2 && await page.locator("#mixLost [data-topic]").count() === 4);
  check("each question counts for both of its modules", await page.evaluate(() => Object.values(mixedRows(S.mock)).reduce((s, b) => s + b.n, 0)) === 24);
  check("the history calls it a mixed test", await page.evaluate(() => S.mocks[S.mocks.length - 1].scope) === "mixed");
  check("it turns no module green", await page.evaluate(() => mods(2).every(m => mockPctFor(m.id) === null)));
  await shot("result");
  await page.evaluate(() => document.querySelectorAll("#v-mock details.sp").forEach(d => { d.open = true; }));
  check("every answer shows what each topic brings", await page.locator("#v-mock .xparts").count() === 12 && await page.locator("#v-mock .xparts > div").count() === 24);
  check("and says it is new practice", (await page.textContent("#v-mock")).includes("new practice that joins two topics"));
  check("no raw markup is left", await page.evaluate(() => { const c = document.querySelector("#v-mock").cloneNode(true); c.querySelectorAll(".fb,summary").forEach(x => x.remove()); return !/undefined|NaN|\[\[/.test(c.textContent); }));
  check("nothing is wider than a phone screen", await wide()); await shot("answers");
  await page.setViewportSize({ width: 1200, height: 800 }); await shot("answers-wide"); await page.setViewportSize({ width: 390, height: 800 });
  await page.click("#mkExit"); await page.waitForSelector("#mixStart");
  check("the card remembers how it went", (await page.textContent("#mixCard")).includes("You have tried 12 of 24, and 10 were right"));
  await start();
  check("the next test brings the 12 questions not tried yet", await page.evaluate(ids => S.mock.list.every(q => !ids.includes(q.id)), a.ids));
  await page.evaluate(() => { S.mock = null; }); await page.selectOption("#subjSel", "physed"); await page.waitForTimeout(400);
  check("a subject without such questions does not offer the test", await page.locator("#mixStart").count() === 0);
  check("no page errors", !errs.length, errs.join(" | "));
  await br.close(); server.close();
}
(process.argv.includes("--browser") ? browser() : Promise.resolve(questions())).then(end).catch(e => { console.error(e); process.exit(1); });
