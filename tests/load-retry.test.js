/* The hosted page must survive a bad connection while it downloads data.json. On 25 Dec 2026 one dropped connection left
 * the page saying "This view has no database" until it was reloaded by hand. The server here breaks the download on purpose.
 * Run:  node build_site.js && node tests/load-retry.test.js   (exit 1 on any failure) */
const http = require("http"), fs = require("fs"), path = require("path");
const { chromium } = require("playwright");
const SITE = path.join(__dirname, "..", "site");
if (!fs.existsSync(path.join(SITE, "index.html"))) { console.error("FAILED: site/ is not built. Run: npm run build"); process.exit(2); }
const page_ = fs.readFileSync(path.join(SITE, "index.html")), data = fs.readFileSync(path.join(SITE, "data.json"));
const results = [];
const check = (name, ok, detail) => { results.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + name + (detail ? "  — " + detail : "")); };
let plan = [], asked = 0;       // plan: what each data.json request does, in order; after the plan ends, "ok"
const server = http.createServer((q, r) => {
  const p = q.url.split("?")[0];
  if (p === "/") { r.setHeader("Content-Type", "text/html; charset=utf-8"); return r.end(page_); }
  if (p !== "/data.json") { r.statusCode = 404; return r.end(); }
  const how = plan[asked++] || "ok";
  r.setHeader("Content-Type", "application/json; charset=utf-8"); r.setHeader("Content-Length", data.length);
  if (how === "ok") return r.end(data);
  if (how === "silent") return;                                   // never answers
  r.write(data.subarray(0, 200000), () => { if (how === "drop") r.destroy(); });   // "stall" keeps the connection open
});
(async () => {
  await new Promise(r => server.listen(0, r));
  const base = "http://localhost:" + server.address().port + "/";
  const browser = await chromium.launch();
  async function visit(steps) {
    plan = steps; asked = 0;
    const ctx = await browser.newContext(); const page = await ctx.newPage(); page.errs = [];
    page.on("pageerror", e => page.errs.push(e.message));
    await page.addInitScript(() => { window.__NJ_STALL_MS = 1200; });
    await page.goto(base);
    return page;
  }
  const loaded = page => page.waitForFunction(() => S.ready && S.db && S.catalog, null, { timeout: 20000 }).then(() => true, () => false);

  for (const [name, steps] of [["a dropped", ["drop"]], ["a stalled", ["stall"]], ["an unanswered", ["silent"]], ["a dropped then stalled", ["drop", "stall"]]]) {
    const page = await visit(steps), ok = await loaded(page);
    check(name + " download is tried again and the app opens", ok && asked === steps.length + 1 && !page.errs.length, "requests=" + asked + " " + page.errs.join(" | "));
    await page.context().close();
  }
  const page = await visit(["drop", "drop", "drop", "drop"]);
  const btn = await page.waitForSelector("#loadRetry", { timeout: 20000 }).catch(() => null);
  check("when every try fails the page says so and offers Try again", btn && /did not download/.test(await page.innerText("#v-home")), "requests=" + asked);
  check("the failure screen does not offer a profile or blame the account", btn && !(await page.$("[data-login]")) && !/database|signed in/.test(await page.innerText("#v-home")));
  if (btn) await btn.click();
  check("Try again loads the course without a page reload", btn && await loaded(page) && asked === 5 && !page.errs.length, "requests=" + asked + " " + page.errs.join(" | "));
  if (btn) await page.click('[data-login="me"]').catch(() => {});
  check("the learner can then open their progress", await page.waitForFunction(() => S.authed, null, { timeout: 10000 }).then(() => true, () => false));
  await browser.close(); server.closeAllConnections(); server.close();
  const fails = results.filter(x => !x).length;
  console.log("\n" + results.length + " checks, " + fails + " failed");
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error("HARNESS FAILED", e); process.exit(1); });
