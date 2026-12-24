/* The subject switch, on the built site: node tests/subjects.test.js  (after npm run build)
 * One header control picks the subject; the lesson tree, question bank and mock history follow it; the choice is remembered;
 * an attempt or a mock in one subject never shows in another; Home stays hidden. */
const http = require("http"), fs = require("fs"), path = require("path"), { chromium } = require("playwright");
const SITE = path.join(__dirname, "..", "site"); let fails = 0;
const check = (n, ok, d) => { console.log((ok ? "ok      " : "FAIL    ") + n + (ok || !d ? "" : "  [" + d + "]")); if (!ok) fails++; };
(async () => {
  const cat = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "seed", "catalog.json"), "utf8"));
  const ids = new Set(cat.subjects.map(s => s.id));
  check("every Paper 2 module names a listed subject, and Paper 1 names none", cat.modules.every(m => m.paper === 2 ? ids.has(m.subject) : m.subject === undefined));
  cat.subjects.forEach(s => { const t = cat.modules.filter(m => m.subject === s.id).reduce((a, m) => a + m.marks, 0); check(s.name + " Paper 2 marks add up to 200", t === 200, String(t)); });
  const server = http.createServer((q, r) => { const f = path.join(SITE, q.url.split("?")[0] === "/" ? "index.html" : q.url.split("?")[0]);
    fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { "Content-Type": /json$/.test(f) ? "application/json" : "text/html" }); r.end(b); }); });
  await new Promise(r => server.listen(0, r));
  const browser = await chromium.launch(), ctx = await browser.newContext({ viewport: { width: 390, height: 800 } });
  await ctx.addInitScript(() => { window.__NJ_STRICT_PATHS = true; });
  const page = await ctx.newPage(), errs = []; page.setDefaultTimeout(20000); page.on("pageerror", e => errs.push(e.message));
  await page.goto("http://localhost:" + server.address().port + "/#home");
  await page.waitForSelector('[data-login="me"]', { timeout: 20000 }); await page.click('[data-login="me"]');
  await page.waitForSelector("#v-learn.on");
  check("Home is not in the bar, and #home opens Learn", await page.locator('[data-tab="home"]').count() === 0 && await page.evaluate(() => S.route) === "learn");
  check("the header offers every subject", (await page.locator("#subjSel option").allTextContents()).join() === cat.subjects.map(s => s.name).join());
  const box = await page.locator("#subjSel").boundingBox();
  check("the switch fits a phone screen", !!box && box.x >= 0 && box.x + box.width <= 390 && await page.evaluate(() => document.documentElement.scrollWidth <= 390), JSON.stringify(box));
  await page.evaluate(() => { S.mocks = [{ ts: 1, n: 10, c: 9, byModule: {} }]; });
  await page.selectOption("#subjSel", "physed");
  const pe = await page.evaluate(() => ({ p2: mods(2).map(m => m.id), p1: mods(1).length, mocks: subjMocks().length, nos: mods(2).map(m => modNo(m.id)).join(), exam: examName(), title: document.title }));
  check("Physical Education shows its own ten units and the shared Paper 1", pe.p2.length === 10 && pe.p2.every(i => /^pe\d+$/.test(i)) && pe.p1 === 9, JSON.stringify(pe));
  check("its units are numbered 1 to 10", pe.nos === "1,2,3,4,5,6,7,8,9,10", pe.nos);
  check("a Statistics mock is not in its history", pe.mocks === 0);
  check("prompts name the subject", pe.exam === "UGC NET Physical Education");
  for (const t of ["bank", "mock", "progress", "learn"]) { await page.click('[data-tab="' + t + '"]'); await page.waitForTimeout(400); }
  await page.click('[data-tab="bank"]'); await page.waitForSelector("#fMod");
  check("the bank holds only this subject's questions", await page.evaluate(() => allQ().every(q => modById(q.moduleId)) && !document.querySelector('#fMod option[value="inference"]')));
  await page.waitForTimeout(900); await page.reload(); await page.waitForFunction(() => typeof S !== "undefined" && S.authed && S.ready);
  check("the choice is remembered after a reload", await page.inputValue("#subjSel") === "physed" && await page.evaluate(() => S.subject) === "physed");
  await page.selectOption("#subjSel", "statistics");
  check("switching back restores Statistics", await page.evaluate(() => mods(2).length === 12 && !!modById("inference") && !modById("pe1")));
  check("no page errors", errs.length === 0, errs.join(" | "));
  await browser.close(); server.close(); if (fails) { console.error(fails + " failed"); process.exit(1); } console.log("subjects: all passed");
})().catch(e => { console.error(e); process.exit(1); });
