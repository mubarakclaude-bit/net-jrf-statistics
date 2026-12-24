/* The hosted page must open on a bad connection. On 25 Dec 2026 connections to the host froze after a few hundred kilobytes,
 * so the course, then one file, never arrived. It is now sent in pieces; the server here breaks those on purpose.
 * Run:  node build_site.js && node tests/load-retry.test.js   (exit 1 on any failure) */
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const SITE = path.join(__dirname, "..", "site");
if (!fs.existsSync(path.join(SITE, "data"))) { console.error("FAILED: site/ is not built. Run: npm run build"); process.exit(2); }
const files = fs.readdirSync(path.join(SITE, "data")), whole = JSON.parse(fs.readFileSync(path.join(SITE, "data.json"), "utf8"));
const results = [];
const check = (name, ok, detail) => { results.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + name + (detail ? "  — " + detail : "")); };
let how = () => "ok", asked = {}, sent = 0, budget = null;   // budget: bytes a connection may carry before it freezes for good
const server = http.createServer((q, r) => {
  const p = q.url.split("?")[0];
  if (p === "/") { r.setHeader("Content-Type", "text/html; charset=utf-8"); return r.end(fs.readFileSync(path.join(SITE, "index.html"))); }
  const f = path.join(SITE, p); if (!p.startsWith("/data") || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
  asked[p] = (asked[p] || 0) + 1; sent++;
  const body = fs.readFileSync(f), act = how(p, asked[p]);
  r.setHeader("Content-Type", "application/json; charset=utf-8"); r.setHeader("Content-Length", body.length);
  r.setHeader("Cache-Control", "public, max-age=31536000, immutable");
  if (act === "silent") return;
  if (act !== "ok") return r.write(body.subarray(0, 5000), () => { if (act === "drop") r.destroy(); });
  if (budget !== null) { const s = q.socket; s.left = (s.left === undefined ? budget : s.left) - body.length;
    if (s.left < 0) { r.write(body.subarray(0, 5000)); return; } }
  r.end(body);
});
(async () => {
  await new Promise(r => server.listen(0, r));
  const base = "http://localhost:" + server.address().port + "/";
  const browser = await chromium.launch();
  // Shorter waits than the app's own keep the run quick, but not so short that a busy machine looks like a dead connection.
  async function visit(fn, bytes, waits = { stall: 2000, giveUp: 15000 }) {
    how = fn; budget = bytes === undefined ? null : bytes; asked = {}; sent = 0;
    const ctx = await browser.newContext(), page = await ctx.newPage(); page.errs = [];
    page.on("pageerror", e => page.errs.push(e.message));
    if (waits) await page.addInitScript(w => { window.__NJ_STALL_MS = w.stall; window.__NJ_GIVE_UP_MS = w.giveUp; }, waits);
    await page.goto(base); return page;
  }
  const loaded = page => page.waitForFunction(() => S.ready && S.db && S.catalog, null, { timeout: 60000 }).then(() => true, () => false);
  const biggest = Math.max(...files.map(f => fs.statSync(path.join(SITE, "data", f)).size));
  check("no piece is large", files.length >= 20 && biggest < 700000, files.length + " pieces, largest " + Math.round(biggest / 1000) + " kB");

  let page = await visit(() => "ok", undefined, null), ok = await loaded(page);
  check("a good connection asks for each piece once, and never for the whole file", ok && sent === files.length && !asked["/data.json"], "requests=" + sent);
  const same = await page.evaluate(async keys => { for (const k of keys) if (!(await S.db.doc(k).get()).exists) return k; return ""; }, Object.keys(whole));
  check("the pieces hold every document", same === "", same);
  await page.context().close();

  // a normal profile with a disk cache: the private windows used above keep only a small cache in memory
  const dir = fs.mkdtempSync(path.join(require("os").tmpdir(), "nj-cache-"));
  for (const visitNo of [1, 2]) {
    const disk = await chromium.launchPersistentContext(dir), p2 = await disk.newPage(); sent = 0;
    await p2.goto(base); ok = await loaded(p2);
    if (visitNo === 2) check("a second visit takes the course from the browser's cache", ok && sent === 0, "requests=" + sent);
    await disk.close();
  }
  fs.rmSync(dir, { recursive: true, force: true });

  for (const act of ["drop", "stall", "silent"]) {
    page = await visit((p, n) => n === 1 && parseInt(p.slice(6, 8), 16) % 4 === 0 ? act : "ok"); ok = await loaded(page);
    const twice = Object.values(asked).filter(n => n === 2).length;
    check("pieces that " + act + " are asked for again, and only those", ok && twice > 0 && sent === files.length + twice && !page.errs.length, "again=" + twice);
    await page.context().close();
  }
  page = await visit(() => "ok", 1000000); ok = await loaded(page);
  check("the app opens although every connection freezes after 1 MB", ok && !page.errs.length, "requests=" + sent + " for " + files.length + " pieces");
  await page.context().close();

  const bad = "/data/" + files[0];
  page = await visit(p => p === bad ? "stall" : "ok", undefined, { stall: 2000, giveUp: 5000 });
  const btn = await page.waitForSelector("#loadRetry", { timeout: 40000 }).catch(() => null);
  const text = await page.innerText("#v-home");
  check("a load that cannot finish says so and offers Try again", btn && /did not download/.test(text));
  check("the failure screen does not offer a profile or blame the account", btn && !(await page.$("[data-login]")) && !/database|signed in/.test(text));
  how = () => "ok"; sent = 0; if (btn) await btn.click();
  check("Try again asks only for what is missing", btn && await loaded(page) && sent === 1 && !page.errs.length, "requests=" + sent + " " + page.errs.join(" | "));
  await page.click('[data-login="me"]').catch(() => {});
  check("the learner can then open their progress", await page.waitForFunction(() => S.authed, null, { timeout: 10000 }).then(() => true, () => false));
  await browser.close(); server.closeAllConnections(); server.close();
  const fails = results.filter(x => !x).length;
  console.log("\n" + results.length + " checks, " + fails + " failed");
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error("HARNESS FAILED", e); process.exit(1); });
