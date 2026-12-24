/* Ask Claude for the hosted site.
 *
 * The Claude artifact runtime gave the app `claude.use("sample")`. A static Vercel site has no such thing, so
 * web/shim.js calls this function instead. The Anthropic API key lives only here, in the Vercel environment
 * variable ANTHROPIC_API_KEY: it is never sent to the browser and never committed (the repository is public).
 *
 *   GET  /api/ask   -> {enabled:true|false}   the shim offers Ask Claude only when this says enabled
 *   POST /api/ask   {prompt, tier}            streams the answer back as plain text
 *
 * Anyone who opens the site can reach this endpoint and the owner pays for every answer, so it is fenced in:
 * a fixed tutor-only system prompt, a cap on the prompt and the answer, same-origin requests only, and a
 * per-address rate limit. The limit is held in this instance's memory, so it is a brake, not a guarantee:
 * set a monthly spend limit on the key in the Claude Console as well.
 */
const { Anthropic } = require("@anthropic-ai/sdk");

const MODEL = "claude-opus-5-5";
const MAX_PROMPT = 6000;            // askPrompt() in src/23-ask.js stays well under this
const MAX_TOKENS = 8000;            // adaptive thinking counts toward this; answers are ~150-200 words
const PER_MINUTE = 6, PER_DAY = 60; // per client address, per running instance

const SYSTEM = [
  "You are the study assistant inside a free web app for candidates preparing for the UGC NET Statistics",
  "(subject code 107) or UGC NET Physical Education (subject code 47) examination and JRF. The app's message names",
  "the candidate's subject. Answer questions about that subject as they relate to its syllabus and exam. If a request is unrelated to studying for this exam, decline",
  "in one sentence and offer to help with the subject instead. Follow the restrictions the app's message",
  "states, in particular never give away the answer to a scored test that has not been submitted."
].join(" ");

const hits = new Map();             // address -> [timestamps in the last day]
function limited(addr) {
  const t = Date.now(), day = 864e5;
  const list = (hits.get(addr) || []).filter(x => t - x < day);
  const minute = list.filter(x => t - x < 6e4).length;
  if (minute >= PER_MINUTE || list.length >= PER_DAY) { hits.set(addr, list); return true; }
  list.push(t); hits.set(addr, list);
  if (hits.size > 5000) hits.delete(hits.keys().next().value);   // keep memory bounded
  return false;
}

function fail(res, status, code, message) {
  res.statusCode = status;
  res.setHeader("Content-Type", "application/json");
  res.setHeader("Cache-Control", "no-store");
  res.end(JSON.stringify({ code, message }));
}

function sameOrigin(req) {
  const origin = req.headers.origin;
  if (!origin) return true;          // non-browser callers send none; the rate limit still applies
  try { return new URL(origin).host === req.headers.host; } catch (e) { return false; }
}

async function readBody(req) {
  if (req.body && typeof req.body === "object") return req.body;
  if (typeof req.body === "string") return JSON.parse(req.body);
  let raw = "";
  for await (const chunk of req) { raw += chunk; if (raw.length > 64e3) throw new Error("too_large"); }
  return raw ? JSON.parse(raw) : {};
}

module.exports = async function handler(req, res) {
  const key = process.env.ANTHROPIC_API_KEY;
  if (req.method === "GET") {
    res.setHeader("Content-Type", "application/json");
    res.setHeader("Cache-Control", "no-store");
    return res.end(JSON.stringify({ enabled: !!key }));
  }
  if (req.method !== "POST") return fail(res, 405, "method_not_allowed", "Use POST.");
  if (!key) return fail(res, 503, "not_configured", "Ask Claude is not switched on for this site.");
  if (!sameOrigin(req)) return fail(res, 403, "forbidden", "Requests must come from the site itself.");

  const addr = String(req.headers["x-forwarded-for"] || req.socket?.remoteAddress || "?").split(",")[0].trim();
  if (limited(addr)) return fail(res, 429, "rate_limited", "Too many questions just now.");

  let body;
  try { body = await readBody(req); } catch (e) { return fail(res, 400, "bad_request", "The request was not valid JSON."); }
  const prompt = typeof body.prompt === "string" ? body.prompt.trim() : "";
  if (!prompt) return fail(res, 400, "bad_request", "Nothing was asked.");
  if (prompt.length > MAX_PROMPT) return fail(res, 413, "too_long", "The question is too long.");
  // The app asks for the "complex" tier when it wants a worked example or a build-up from basics.
  const effort = body.tier === "complex" ? "medium" : "low";

  const client = new Anthropic({ apiKey: key });
  let started = false;
  try {
    const stream = client.beta.messages.stream({
      model: MODEL,
      max_tokens: MAX_TOKENS,
      system: SYSTEM,
      output_config: { effort },
      // On a safety decline the API re-runs the request on a fallback model it picks by category.
      betas: ["server-side-fallback-2026-07-01"],
      fallbacks: "default",
      messages: [{ role: "user", content: prompt }]
    });
    for await (const event of stream) {
      if (event.type === "content_block_delta" && event.delta.type === "text_delta") {
        if (!started) {
          started = true;
          res.statusCode = 200;
          res.setHeader("Content-Type", "text/plain; charset=utf-8");
          res.setHeader("Cache-Control", "no-store");
        }
        res.write(event.delta.text);
      }
    }
    const final = await stream.finalMessage();
    if (!started) {
      if (final.stop_reason === "refusal") return fail(res, 422, "refused", "Claude declined to answer this one.");
      return fail(res, 502, "empty", "Claude returned no text.");
    }
    res.end();
  } catch (e) {
    const status = e && e.status;
    console.error("ask failed", status || "", (e && e.message) || e);
    if (started) return res.end();   // the learner keeps what arrived
    if (status === 429) return fail(res, 429, "rate_limited", "Claude is busy just now.");
    if (status === 401 || status === 403) return fail(res, 503, "not_configured", "The site's Claude key was refused.");
    return fail(res, 502, "upstream", "Could not reach Claude.");
  }
};

module.exports.config = { maxDuration: 60 };
