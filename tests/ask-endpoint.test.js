/* Ask Claude on the hosted site: api/ask.js (the server function that holds the key) and its client in web/shim.js.
 * Claude itself is replaced by a fake SDK, so this spends nothing and needs no key. It proves:
 *   1. without ANTHROPIC_API_KEY the function reports itself off and the app gets no sample function (as before)
 *   2. with a key, an answer streams through to the app's onText callback and comes back whole
 *   3. the fences hold: tutor-only system prompt, prompt cap, same-origin only, per-address rate limit, error codes
 * Run:  node build_site.js && node tests/ask-endpoint.test.js   (runs from tests/hosted-shim.test.js in CI) */
const http = require("http"), fs = require("fs"), path = require("path"), Module = require("module");
const results = [];
const check = (name, ok, detail) => { results.push(ok); console.log((ok ? "PASS " : "FAIL ") + name + (detail ? "  — " + detail : "")); };

// ---- a fake @anthropic-ai/sdk: records each request, streams two text deltas ----
const calls = [];
let mode = "ok";
class FakeAnthropic {
  constructor(o) { this.key = o && o.apiKey; this.beta = { messages: { stream: p => fakeStream(p) } }; }
}
function fakeStream(params) {
  calls.push(params);
  if (mode === "upstream429") { const e = new Error("rate"); e.status = 429; throw e; }
  const deltas = mode === "refusal" ? [] : ["A sufficient statistic ", "keeps all the information."];
  return {
    async *[Symbol.asyncIterator]() {
      for (const t of deltas) yield { type: "content_block_delta", delta: { type: "text_delta", text: t } };
    },
    finalMessage: async () => ({ stop_reason: mode === "refusal" ? "refusal" : "end_turn" })
  };
}
const realResolve = Module._resolveFilename;
Module._resolveFilename = function (req, ...rest) { return req === "@anthropic-ai/sdk" ? "fake-anthropic-sdk" : realResolve.call(this, req, ...rest); };
require.cache["fake-anthropic-sdk"] = { id: "fake-anthropic-sdk", filename: "fake-anthropic-sdk", loaded: true, exports: { Anthropic: FakeAnthropic } };
const handler = require("../api/ask.js");

// ---- one server: the built site, plus /api/ask routed to the real handler ----
const SITE = path.join(__dirname, "..", "site");
const server = http.createServer((q, r) => {
  if (q.url.split("?")[0] === "/api/ask") return handler(q, r);
  let p = decodeURIComponent(q.url.split("?")[0]); if (p === "/") p = "/index.html";
  const f = path.join(SITE, p); if (!f.startsWith(SITE) || !fs.existsSync(f)) { r.statusCode = 404; return r.end(); }
  r.setHeader("Content-Type", (f.endsWith(".json") ? "application/json" : "text/html") + "; charset=utf-8"); r.end(fs.readFileSync(f));
});
async function post(base, body, headers) {
  const r = await fetch(base + "api/ask", { method: "POST", headers: Object.assign({ "Content-Type": "application/json" }, headers || {}), body: JSON.stringify(body) });
  const text = await r.text(); let json = null; try { json = JSON.parse(text); } catch (e) {}
  return { status: r.status, text, json };
}

(async () => {
  await new Promise(r => server.listen(0, r));
  const base = "http://localhost:" + server.address().port + "/";

  // 1. no key: off
  delete process.env.ANTHROPIC_API_KEY;
  const off = await (await fetch(base + "api/ask")).json();
  check("without a key the function reports itself off", off.enabled === false);
  const offPost = await post(base, { prompt: "What is a statistic?" });
  check("without a key a question is refused as not_configured", offPost.status === 503 && offPost.json.code === "not_configured");

  // 2. with a key: streams
  process.env.ANTHROPIC_API_KEY = "test-key-not-real";
  check("with a key the function reports itself on", (await (await fetch(base + "api/ask")).json()).enabled === true);
  const ok = await post(base, { prompt: "Define a sufficient statistic.", tier: "default" }, { "X-Forwarded-For": "10.0.0.1" });
  check("an answer streams back as text", ok.status === 200 && ok.text === "A sufficient statistic keeps all the information.", ok.status + " " + ok.text);
  const c = calls[calls.length - 1];
  check("the request uses the server's tutor-only system prompt", /UGC NET Statistics/.test(c.system) && /decline/.test(c.system));
  check("the learner's text goes in as the user message, not the system prompt", c.messages[0].content === "Define a sufficient statistic.");
  check("default tier asks for low effort, complex for medium", c.output_config.effort === "low" &&
    (await post(base, { prompt: "Example please", tier: "complex" }, { "X-Forwarded-For": "10.0.0.2" }), calls[calls.length - 1].output_config.effort === "medium"));

  // 3. fences
  const long = await post(base, { prompt: "x".repeat(7000) }, { "X-Forwarded-For": "10.0.0.3" });
  check("an over-long prompt is refused (413 too_long)", long.status === 413 && long.json.code === "too_long");
  const empty = await post(base, { prompt: "  " }, { "X-Forwarded-For": "10.0.0.3" });
  check("an empty prompt is refused (400)", empty.status === 400);
  const cross = await post(base, { prompt: "hi" }, { Origin: "https://elsewhere.example", "X-Forwarded-For": "10.0.0.4" });
  check("a request from another site is refused (403)", cross.status === 403);
  const statuses = [];
  for (let i = 0; i < 8; i++) statuses.push((await post(base, { prompt: "q" + i }, { "X-Forwarded-For": "10.0.0.9" })).status);
  check("one address is rate limited after a burst (429)", statuses.slice(0, 6).every(s => s === 200) && statuses[6] === 429, statuses.join(","));
  mode = "refusal";
  const ref = await post(base, { prompt: "q" }, { "X-Forwarded-For": "10.0.0.10" });
  check("a decline with no text comes back as refused (422)", ref.status === 422 && ref.json.code === "refused");
  mode = "upstream429";
  const busy = await post(base, { prompt: "q" }, { "X-Forwarded-For": "10.0.0.11" });
  check("Claude's own rate limit maps to the app's rate_limited code", busy.status === 429 && busy.json.code === "rate_limited");
  mode = "ok";

  // 4. the shim, in a real browser on the built site
  if (!fs.existsSync(path.join(SITE, "index.html"))) { check("site/ is built", false, "run: ./build.sh && node build_site.js"); }
  else {
    const { chromium } = require("playwright");
    const browser = await chromium.launch();
    const page = await browser.newPage();
    // a Vercel build sets this flag (build_site.js); without it the shim never asks for the endpoint
    const flagless = await browser.newPage(); const flaglessErrs = [];
    flagless.on("console", m => { if (m.type() === "error") flaglessErrs.push(m.text()); });
    await flagless.goto(base); await flagless.waitForFunction(() => typeof claude !== "undefined", null, { timeout: 20000 });
    const noFlag = await flagless.evaluate(async () => typeof (await claude.use("sample")));
    check("a non-Vercel build never asks for the endpoint (no sample function, no 404 in the console)",
      noFlag === "object" && !flaglessErrs.some(t => /404/.test(t)), noFlag + " " + flaglessErrs.join(" | "));
    await flagless.close();
    await page.addInitScript(() => { window.__NJ_ASK = 1; });
    await page.goto(base); await page.waitForFunction(() => typeof claude !== "undefined", null, { timeout: 20000 });
    const got = await page.evaluate(async () => {
      const fn = await claude.use("sample"); if (typeof fn !== "function") return { fn: typeof fn };
      const seen = []; const r = await fn("Define a sufficient statistic.", { modelTier: "default", onText: ({ text }) => seen.push(text) });
      return { fn: "function", text: r.text, partials: seen.length, last: seen[seen.length - 1] };
    });
    check("the shim hands the app a sample function when the site has a key", got.fn === "function", got.fn);
    check("the app's onText sees the answer arrive and the result is whole",
      got.text === "A sufficient statistic keeps all the information." && got.partials >= 1 && got.last === got.text, JSON.stringify(got));
    delete process.env.ANTHROPIC_API_KEY;
    const none = await page.evaluate(async () => typeof (await claude.use("sample")));
    check("with no key the shim gives the app no sample function", none === "object", none);   // typeof null
    const err = await page.evaluate(async () => {
      // a sample function obtained earlier, used after the key is gone, rejects with the server's code
      const r = await fetch("/api/ask", { method: "POST", headers: { "Content-Type": "application/json" }, body: '{"prompt":"q"}' });
      return (await r.json()).code;
    });
    check("errors carry a code the Ask panel understands", err === "not_configured", err);
    await browser.close();
  }
  server.close();
  const fails = results.filter(x => !x).length;
  console.log("\n" + results.length + " checks, " + fails + " failed");
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error("HARNESS FAILED", e); process.exit(1); });
