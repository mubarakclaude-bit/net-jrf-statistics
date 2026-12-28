#!/usr/bin/env node
/* Watch the owner's source folder and start an unattended intake run when a new PDF is ready.
 *
 *   node tools/intake-watch.js [--folder "<dir>"] [--agent codex|claude|none] [--model <name>] [--command "<cmd>"]
 *                              [--interval 300] [--settle 30] [--max-runs-per-day 6] [--once] [--merge | --no-merge]
 *
 * The whole flow, node by node, with who does each step (code or the model): docs/INTAKE_ARCHITECTURE.md. In short,
 * after every step code reads the worksheet and decides who acts next (tools/intake-flow.js); the model is started only
 * for a task that needs judgement. --status prints the queue that way.
 *
 * What it does, on a folder change or every --interval seconds:
 *   1. waits until every PDF in the folder has stopped changing (its mtime is at least --settle seconds old and its size
 *      holds steady), so a half-copied download is never read;
 *   2. asks tools/intake.js plan() what is left to process: new files, files already started; it skips what is already
 *      in the app (tools/intake-sources*), personal, unreadable or duplicate files;
 *   3. if anything is left and no run is active, prepares a fresh worktree on a new branch (tools/intake-publish.js), and
 *      starts ONE agent run there with the brief in tools/intake-run.md. The agent processes one document: reads, solves,
 *      verifies, builds and commits locally, then writes a result file. It never touches GitHub;
 *   4. after the agent exits, re-runs the agent's verification script and check.sh itself, and only then pushes, opens
 *      the PR, waits for CI on that commit, and merges when green and merging is on. Anything that fails stays local,
 *      with a note in .cache/intake/watch-notes.md.
 *
 * Settings: .cache/intake/watch.json (local, never committed) holds the defaults, so the engine, the model or the folder
 * can be changed by editing one file, with no change to how the watcher is started:
 *   { "folder": "C:/Muhavin/NET JRF", "agent": "codex", "model": null, "reasoningEffort": "high", "sandbox": "workspace-write", "merge": null,
 *     "interval": 300, "settle": 30, "maxRunsPerDay": 6 }
 * A command-line flag overrides the file for that start; --show-settings prints what is in force and exits.
 * "model": null lets the engine use its own default (Codex: the model in ~/.codex/config.toml, else its built-in one).
 *
 * Engines (--agent; the default is codex):
 *   claude   Claude Code's CLI:  claude -p --permission-mode acceptEdits --tools/--allowedTools <six tools>
 *            --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format stream-json
 *            [--model] [--effort]  (brief on stdin; the native claude.exe of Claude Code 2.1 is found and started directly)
 *   codex    OpenAI Codex CLI:   codex exec -s workspace-write -c approval_policy="never" (network on) -  (brief on stdin)
 *            (the owner's OpenAI key or ChatGPT login; needs Codex's Windows sandbox set up, else see "sandbox")
 *   gemini   Google's Antigravity CLI:  agy --mode auto --sandbox --input-format stream-json --output-format stream-json
 *            --settings <rules for this run only>  (brief on stdin; signed in once by the owner with agy)
 *   none     only report what would run
 * "taskEngines" in watch.json gives single tasks to another engine, e.g. { "transcribe": "gemini" }; everything else, and
 * those tasks too while that engine is not installed, signed out or out of quota, goes to "agent".
 *   --command "<cmd>" runs any other command through the shell, with the brief's path in INTAKE_PROMPT_FILE.
 * The engine must be installed and logged in by the owner; this script never handles a key.
 *
 * Merging: the watcher merges a run's green PR only when merging is on. It is on by default for claude and off by
 * default for codex and gemini, until a few of their runs have been checked: --merge / --no-merge / "merge" in watch.json override.
 * With merging off each PR is left open and listed in .cache/intake/watch-notes.md.
 *
 * Several documents at once ("parallel" in watch.json, --parallel; default 3): each model run, with its preparing and
 * publishing, is a process of its own (--job), on a document no other run has. Beside them one step that needs no model
 * (registering, building, the bundle) may run. Two runs never edit the same lesson. The daily caps count all runs together,
 * and a second or later run starts only while "minFreeMemoryMB" (default 800) of memory is free.
 *
 * --once checks one time and exits (for Windows Task Scheduler or any other scheduler). Without it, it keeps watching.
 * "folder" may also be a list, ["C:/Muhavin/NET JRF", "C:/Muhavin/Physical education"]: one queue over all of them, and
 * each finished PDF goes to its own folder's Done.
 * Everything it writes stays in .cache/intake/: watch.log, run.lock, runs/<time>.log. Standard library only. */
const fs = require("fs"), path = require("path"), { spawn, spawnSync } = require("child_process");
const os = require("os"), F = require("./intake-flow.js"), { alive } = require("./intake-lock.js");

const ROOT = process.env.CONTENT_ROOT ? path.resolve(process.env.CONTENT_ROOT) : path.join(__dirname, "..");
const DIR = process.env.INTAKE_DIR ? path.resolve(process.env.INTAKE_DIR) : path.join(ROOT, ".cache", "intake");
const BRIEF = path.join(ROOT, "tools", "intake-run.md");
/* In a job's own process the lock is that job's file in locks/; run.lock is used only by a run started without --job. */
let jobLock = null;
const LOCK = () => jobLock || path.join(DIR, "run.lock");
function setLock(fields) {
  if (!jobLock) return fs.writeFileSync(LOCK(), JSON.stringify(fields));
  let cur = {}; try { cur = JSON.parse(fs.readFileSync(jobLock, "utf8")); } catch (e) { /* the job goes on */ }
  fs.writeFileSync(jobLock, JSON.stringify(Object.assign(cur, { agentPid: fields.pid === process.pid ? undefined : fields.pid, log: fields.log, worktree: fields.worktree })));
}
/* A job's lock is released by the watcher once the job's process has ended (launch), never by the job itself: the document
   could be started again in between, and the new job would lose its lock. If the watcher is gone, activeJobs() clears it. */
function unlock() { if (!jobLock) { try { fs.unlinkSync(LOCK()); } catch (e) { /* already gone */ } } }
/* The jobs at work: one file each in locks/. A job lives while its process or the agent it started does, so after a crash of
   the watcher a run still going keeps its document. */
const LOCKS = () => path.join(DIR, "locks");
function activeJobs(now) {
  let names = []; try { names = fs.readdirSync(LOCKS()).filter(f => /\.json$/.test(f)); } catch (e) { return []; }
  const out = [];
  for (const n of names) {
    const f = path.join(LOCKS(), n); let j, age;
    try { age = now - fs.statSync(f).mtimeMs; } catch (e) { continue; }                 // ended just now
    try { j = JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { j = null; }
    if (!j && age < 10000) { out.push({ kind: n === "code.json" ? "code" : "model", ids: [n.replace(/\.json$/, "")], lessons: ["*"] }); continue; }   // being written
    if (j && now - j.started <= STALE_LOCK_MS && (alive(j.pid) || alive(j.agentPid))) { out.push(j); continue; }
    log("removing a stale lock: " + n + (j ? " (pid " + j.pid + ")" : "")); try { fs.unlinkSync(f); } catch (e) { /* gone */ }
  }
  return out;
}
const LOG = () => path.join(DIR, "watch.log");
const STALE_LOCK_MS = 8 * 3600 * 1000;           // a run that has not finished in 8 hours is treated as dead

function log(msg) {
  const line = new Date().toISOString() + "  " + msg;
  console.log(line);
  try { fs.mkdirSync(DIR, { recursive: true }); fs.appendFileSync(LOG(), line + "\n"); } catch (e) { /* console is enough */ }
}

/* ------------------------------------------------------------------ the decisions, kept pure so they can be tested */
function settled(stat, now, settleSec, sizeAgain) {
  return now - stat.mtimeMs >= settleSec * 1000 && stat.size > 0 && sizeAgain === stat.size;
}

function lockState(now) {
  try {
    const l = JSON.parse(fs.readFileSync(LOCK(), "utf8"));
    if (now - l.started > STALE_LOCK_MS) return { locked: false, stale: l };
    let alive = true;
    try { process.kill(l.pid, 0); } catch (e) { alive = e.code === "EPERM"; }
    return alive ? { locked: true, lock: l } : { locked: false, stale: l };
  } catch (e) { return { locked: false }; }
}

/* Two daily limits. Publications (pushed PRs) cost Vercel deployments when merged; agent runs cost the owner's OpenAI or
   Claude allowance. Publications are recorded in published.log; agent runs are the run logs, named <yyyymmdd>-<hhmmss>.log. */
const PUBLISHED = () => path.join(DIR, "published.log");
function publishedToday(now) {
  const day = new Date(now).toISOString().slice(0, 10);
  try { return fs.readFileSync(PUBLISHED(), "utf8").split("\n").filter(l => l.startsWith(day)).length; } catch (e) { return 0; }
}
/* A run that cost nothing does not use up the day's cap: one that met the engine's usage limit or sign-in, and one that
   failed within two minutes (the engine exited at once). Each finished run is one line of outcomes.log:
   "<iso>  <outcome>  <stamp>  <seconds>s[  free]". A run still going counts. */
const OUTCOMES = () => path.join(DIR, "outcomes.log");
const FAILED = ["rejected", "checks-failed", "push-failed", "stopped"];
const FREE_SECONDS = 120;
function outcomeLines() {
  try { return fs.readFileSync(OUTCOMES(), "utf8").split("\n").map(l => l.trim().split(/\s{2,}/)).filter(p => p.length >= 3); } catch (e) { return []; }
}
function isFree(outcome, seconds) { return outcome === "usage-limit" || (FAILED.includes(outcome) && seconds < FREE_SECONDS); }
function recordOutcome(now, stamp, outcome, seconds) {
  try { fs.appendFileSync(OUTCOMES(), new Date(now).toISOString() + "  " + outcome + "  " + stamp + "  " + Math.round(seconds) + "s" + (isFree(outcome, seconds) ? "  free" : "") + "\n"); } catch (e) { /* the log has it */ }
}
function agentRunsToday(now) {
  const day = new Date(now).toISOString().slice(0, 10).replace(/-/g, "");
  const free = new Set(outcomeLines().filter(p => p[4] === "free").map(p => p[2]));
  try { return fs.readdirSync(path.join(DIR, "runs")).filter(f => f.startsWith(day + "-") && !free.has(f.replace(/\.log$/, ""))).length; } catch (e) { return 0; }
}
/* Runs that failed in a row, newest first; a usage-limit pause neither breaks nor extends the streak. */
function failStreak() {
  let n = 0;
  for (const p of outcomeLines().reverse()) { if (p[1] === "usage-limit") continue; if (!FAILED.includes(p[1])) break; n++; }
  return n;
}
/* Two failed runs in a row pause the watcher for an hour, then 2, 4 and up to 12 hours while failures go on, instead of
   starting the same failing run every minute until the cap. A run that does not fail ends the streak. */
function failurePause(streak, now) {
  if (streak < 2) return null;
  return now + Math.min(3600 * 1000 * Math.pow(2, streak - 2), 12 * 3600 * 1000);
}

/* The engine's own usage limit. On 28 Nov 2026 the ChatGPT account behind Codex ran out ("You've hit your usage limit
   ... try again at Dec 21st, 2026 11:04 PM") and the watcher started 12 more runs in 7 minutes, each failing in seconds,
   until its daily cap stopped it; the next day would have repeated that. A run that ends with that message and no
   result pauses the watcher until the time the engine gives (an hour if it gives none), recorded in paused.json. */
const PAUSED = agent => path.join(DIR, agent ? "paused-" + agent + ".json" : "paused.json");      // agent: one that only some tasks go to
/* Codex: "You've hit your usage limit ... try again at Dec 21st, 2026 11:04 PM". Claude Code: "Claude AI usage limit
   reached|<unix seconds>", or "You've hit your limit · resets 3pm (Asia/Calcutta)", "5-hour limit reached ∙ resets 3pm".
   Without a readable time, wait an hour: a run that meets the limit again ends at once and costs nothing. */
const LIMIT_RX = /hit your (?:usage )?limit|usage limit (?:reached|exceeded)|(?:hour|weekly|session) limit reached|out of (?:extra )?usage|quota (?:exceeded|exhausted)|insufficient_quota|rate limit reached for|RESOURCE_EXHAUSTED|quota (?:limit )?reached|(?:out of|exceeded your(?: current)?) quota/i;
/* "resets in 3h 20m", "try again after 45 minutes" */
function resetIn(s) {
  const m = s.match(/(?:resets?|try again|retry|available again)\s+(?:in|after)\s+((?:\d+(?:\.\d+)?\s*(?:d|h|m|s)[a-z]*[\s,]*(?:and\s+)?)+)/i);
  if (!m) return NaN;
  const unit = { d: 86400, h: 3600, m: 60, s: 1 };
  return [...m[1].matchAll(/(\d+(?:\.\d+)?)\s*([dhms])/gi)].reduce((t, x) => t + +x[1] * unit[x[2].toLowerCase()], 0) * 1000;
}
function resetTime(s, now) {
  const t = s.match(/(\d{1,2})(?::(\d{2}))?\s*(am|pm)/i);
  if (!t) return NaN;
  let h = +t[1] % 12 + (/pm/i.test(t[3]) ? 12 : 0);
  const d = new Date(now); d.setHours(h, +(t[2] || 0), 0, 0);
  const md = s.match(/\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+(\d{1,2})/i);
  if (md) { d.setMonth("janfebmaraprmayjunjulaugsepoctnovdec".indexOf(md[1].toLowerCase()) / 3, +md[2]); if (d.getTime() <= now) d.setFullYear(d.getFullYear() + 1); return d.getTime(); }
  const wd = s.match(/\b(sun|mon|tue|wed|thu|fri|sat)/i);
  if (wd) { const k = "sunmontuewedthufrisat".indexOf(wd[1].toLowerCase()) / 3; d.setDate(d.getDate() + ((k - d.getDay() + 7) % 7)); if (d.getTime() <= now) d.setDate(d.getDate() + 7); return d.getTime(); }
  if (d.getTime() <= now) d.setDate(d.getDate() + 1);
  return d.getTime();
}
/* Claude's stream-json log ends in one {"type": "result"} object (its keys in no fixed order): the last one, or null. */
function resultEvent(text) {
  const lines = String(text || "").split(/\r?\n/);
  for (let i = lines.length - 1; i >= 0; i--) {
    if (!/"(?:type|event)"\s*:\s*"result"/.test(lines[i]) || lines[i][0] !== "{") continue;
    try { const j = JSON.parse(lines[i]); if (j.type === "result") return j; if (j.event === "result" && j.result) return agyResult(j.result); } catch (e) { /* a cut line */ }
  }
  return null;
}
/* The Antigravity CLI's result, in the same shape. Only a run that did not succeed has a message to judge. Its
   input tokens leave out the cached ones (measured with agy 1.6.4: 29,166 in, 80,425 cached, total = in + out). */
function agyResult(r) {
  const u = r.usage || {}, hit = u.cache_read_tokens || 0;
  return { type: "result", result: r.status === "SUCCESS" ? "" : String(r.error || r.response || r.status || ""), num_turns: r.num_turns, duration_ms: (r.duration_seconds || 0) * 1000,
    usage: { input_tokens: u.input_tokens, cache_read_input_tokens: hit, output_tokens: u.output_tokens } };
}
/* Signed out: Claude says "Not logged in · Please run /login". Treated like a limit (an hour's pause, one note) so the
   watcher does not start a doomed run every minute. */
const LOGIN_RX = /not logged in|please run \/login|failed to authenticate|claude auth login|oauth token (?:has )?expired|invalid api key|authentication_error|authentication (?:required|failed|timed out)/i;
function usageLimit(text, now) {
  // judge Claude's final result alone, not tool output earlier in the log that quotes these words
  const ev = resultEvent(text), T = ev ? String(ev.result || "") : String(text || "");
  // without a result line only a log that is nothing but the message counts (a signed-out agy exits at once)
  const login = ev ? LOGIN_RX.test(T) : T.length < 2000 && /authentication required/i.test(T);
  if (!login && !LIMIT_RX.test(T)) return null;
  const m = T.match(/try again (?:at|after|on) (.+?)(?:\.\s|\.$|\n|$)/i), epoch = T.match(/limit reached\|(\d{10})/i), r = T.match(/resets\s+(?:at\s+|on\s+)?([^()\n]{1,40})/i);
  const wait = resetIn(T);
  let until = login ? NaN : wait > 0 ? now + wait : epoch ? +epoch[1] * 1000 : m ? Date.parse(m[1].replace(/(\d+)(st|nd|rd|th)\b/, "$1").trim()) : r ? resetTime(r[1], now) : NaN;
  if (!Number.isFinite(until) || until <= now) until = now + 3600 * 1000;
  const line = ev ? T : (T.match(/[^\n]*(?:limit|quota|out of (?:extra )?usage|authentication required|RESOURCE_EXHAUSTED)[^\n]*/i) || [""])[0];
  return { until, login, message: line.trim().slice(0, 300) };
}

/* What a run cost, from its log: Claude's or the Antigravity CLI's stream-json result, or Codex's "tokens used" footer. */
function runUsage(text) {
  const r = resultEvent(text);
  if (r) {
    const u = r.usage || {}, k = n => Math.round((n || 0) / 1000) + "k";
    return r.num_turns + " turns, " + Math.round((r.duration_ms || 0) / 60000) + " min; tokens in " + k(u.input_tokens) + " + cache read " + k(u.cache_read_input_tokens) +
      " + cache write " + k(u.cache_creation_input_tokens) + ", out " + k(u.output_tokens) + (r.total_cost_usd != null ? "; API-price equivalent $" + (+r.total_cost_usd).toFixed(2) : "");
  }
  const c = String(text || "").match(/tokens used\s*\n\s*([\d,]+)/i);
  return c ? c[1] + " tokens" : null;
}
function pausedState(now, agent) {
  try { const p = JSON.parse(fs.readFileSync(PAUSED(agent), "utf8")); if (p.until > now) return p; fs.unlinkSync(PAUSED(agent)); } catch (e) { /* not paused */ }
  return null;
}

/* ------------------------------------------------------------------ which engine does a task
   "taskEngines" gives a task to an engine of its own: { "transcribe": "gemini" } or { "transcribe": { "agent": "gemini",
   "model": null, "reasoningEffort": "high" } }. While that engine is not installed, signed out or out of quota, the task
   goes to the default engine, so nothing waits for it. Returns the options the run starts with. */
const TASKS = ["skim", "transcribe", "explain", "fix", "repeats", "edit-lessons"], ENGINES = ["claude", "codex", "gemini"];
const agyLauncher = env => launcher("agy", [], env, (env || process.env).LOCALAPPDATA ? [path.join((env || process.env).LOCALAPPDATA, "agy", "bin", "agy.exe")] : []);
function engineReady(agent, env) { return agent !== "gemini" || process.platform !== "win32" || agyLauncher(env).cmd !== "agy"; }
function engineFor(opts, task, now) {
  const r = !opts.command && opts.agent !== "none" && (opts.taskEngines || {})[task];
  if (!r || r.agent === opts.agent || !(opts.engineReady || engineReady)(r.agent) || pausedState(now || Date.now(), r.agent)) return opts;
  return Object.assign({}, opts, { agent: r.agent, model: r.model || null, effort: r.effort || opts.effort, sandbox: undefined, routed: r.agent, fallback: opts.agent });
}
/* The pause that holds a task: the default engine's limit does not hold one that another engine does. */
function pausedFor(opts, task, now) {
  const p = pausedState(now);
  return p && p.reason !== "failures" && engineFor(opts, task, now) !== opts ? null : p;
}
function readTaskEngines(m) {
  const out = {};
  for (const [t, v] of Object.entries(m || {})) { const e = typeof v === "string" ? { agent: v } : v || {}; out[t] = { agent: e.agent, model: e.model || null, effort: e.reasoningEffort }; }
  return out;
}
function taskEnginesError(m) {
  for (const [t, e] of Object.entries(m || {})) {
    if (!TASKS.includes(t)) return "taskEngines: unknown task \"" + t + "\" (" + TASKS.join(", ") + ")";
    if (!ENGINES.includes(e.agent)) return "taskEngines: the engine for " + t + " must be " + ENGINES.join(", ");
    if (e.effort && !["low", "medium", "high", "xhigh"].includes(e.effort)) return "taskEngines: reasoningEffort for " + t + " must be low, medium, high or xhigh";
  }
  return null;
}
/* Which engines wrote in a workspace. The register entry of a bank Gemini drafted says so, and such a bank is never merged
   without a reader: the model that wrote the answer also read the printed key it is compared with. */
function noteEngine(id, agent) {
  const f = path.join(DIR, id, "engines.json");
  let l = []; try { l = JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { /* the first run */ }
  if (!l.includes(agent)) { try { fs.writeFileSync(f, JSON.stringify(l.concat(agent)) + "\n"); } catch (e) { log("could not record the engine for " + id + ": " + e.message); } }
}

/* Assessed learning sources with no lesson change wait in .cache/intake/bundle/ and go out as one PR: when nothing else is
   left to process, when bundleSize of them are waiting, or when the oldest has waited 12 hours. */
const BUNDLE = () => path.join(DIR, "bundle");
const BUNDLE_MAX_AGE = 12 * 3600 * 1000;
function bundleState() {
  try {
    const fsx = fs.readdirSync(BUNDLE()).filter(f => /^[0-9a-f]{12}\.json$/.test(f));
    return { count: fsx.length, oldest: Math.min(...fsx.map(f => fs.statSync(path.join(BUNDLE(), f)).mtimeMs)) };
  } catch (e) { return { count: 0, oldest: Infinity }; }
}
function decide({ todo, unsettled, locked, today, max, runs, maxRuns, paused, bundle, bundleSize, now, action }) {
  if (unsettled.length) return { start: false, why: "waiting for " + unsettled.join(", ") + " to finish copying" };
  if (locked) return { start: false, why: "a run is already active" };
  const b = bundle || { count: 0 };
  const flush = b.count > 0 && (!todo.length || b.count >= (bundleSize || 8) || (now || Date.now()) - b.oldest >= BUNDLE_MAX_AGE);
  if (!todo.length && !flush) return { start: false, why: "nothing to process" };
  // publishing the bundle uses no AI, so only a pause for failures holds it
  if (flush && (!paused || paused.reason !== "failures") && today < max) return { start: true, bundle: true, why: "publishing the " + b.count + " assessed source(s) waiting in the bundle as one PR" };
  if (!todo.length) return { start: false, why: "nothing to process; " + b.count + " assessed source(s) wait in the bundle" };
  // a step that needs no model runs whatever the run cap or the engine's limit say; a build also publishes a PR
  if (action && action.kind === "code" && !(action.task === "build" && today >= max)) return { start: true, code: true, action, why: action.task + " " + action.pick.name + " (code, no model); " + todo.length + " file(s) in the queue" };
  if (paused) return { start: false, why: "paused: " + (paused.reason === "failures" ? paused.streak + " runs failed in a row" : (paused.engine || "the engine") + "'s usage limit") +
    " until " + new Date(paused.until).toISOString().slice(0, 16).replace("T", " ") + " UTC; " + todo.length + " file(s) wait" };
  if (today >= max) return { start: false, why: "daily limit of " + max + " published PRs reached; " + todo.length + " file(s) wait for tomorrow" };
  if (maxRuns && runs >= maxRuns) return { start: false, why: "daily cap of " + maxRuns + " agent runs reached; " + todo.length + " file(s) wait for tomorrow" };
  if (action === null) return { start: false, why: "nothing in the queue needs the model" };
  if (action && action.kind === "wait") return { start: false, why: "the lesson edit for " + action.pick.name + " waits for PR #" + action.waitFor.join(", #") + ", which changes the same lessons; it runs from main once that is merged" };
  const first = action ? action.pick : todo[0];
  return { start: true, action, why: todo.length + " file(s) to process, first " + first.name + " (" + first.kind + (action && action.task !== "any" ? ", task " + action.task : "") + (action && action.picks && action.picks.length > 1 ? ", with " + (action.picks.length - 1) + " more document(s) in the same run" : "") + ")" };
}

/* An npm-installed CLI is a .cmd shim on Windows, which spawn() cannot start without a shell, and a shell mangles a long
   multi-line brief. So run the package's own Node launcher with this Node, and send the brief on stdin. Elsewhere, or if
   the launcher is not found, run the command by name. INTAKE_<NAME>_JS overrides the launcher path. */
function launcher(name, pkgRels, env, extra) {
  const E = env || process.env, override = E["INTAKE_" + name.toUpperCase() + "_JS"];
  const npm = process.platform === "win32" && E.APPDATA ? [].concat(pkgRels).map(r => path.join(E.APPDATA, "npm", "node_modules", r)) : [];
  const found = [override].concat(npm, extra || []).find(r => r && fs.existsSync(r));
  if (!found) return { cmd: name, pre: [] };
  // a native executable (Claude Code 2.1 ships bin/claude.exe and no cli.js) starts directly; a .js file runs with this Node
  return /\.[cm]?js$/i.test(found) ? { cmd: process.execPath, pre: [found] } : { cmd: found, pre: [] };
}

/* Claude Code headless, kept lean. Every tool definition, MCP server, skill list and session file is context or clutter
   in every turn of a long run, so: only the six tools intake needs (no web), no MCP servers (--strict-mcp-config with
   none given, and the claude.ai connectors off), no skills or slash commands, no saved session, and stream-json output so
   the run log shows each step and the final token use. The owner's settings, hooks and permission rules still apply. */
const CLAUDE_TOOLS = "Bash,Read,Write,Edit,Glob,Grep";

function engineCommand(agent, briefText, custom, folder, env, model, sandbox, workdir, extraDirs, effort) {
  if (custom) return { shell: true, cmd: custom, args: [], stdin: null };
  if (agent === "claude") {
    const E = env || process.env, pkg = path.join("@anthropic-ai", "claude-code");
    const l = launcher("claude", [path.join(pkg, "bin", "claude.exe"), path.join(pkg, "cli.js")], env,
      E.USERPROFILE ? [path.join(E.USERPROFILE, ".local", "bin", "claude.exe")] : []);
    // the shared intake folder (results, worksheets) lies outside the worktree: name it so Write and Edit may touch it
    const dirs = [folder].concat(extraDirs || []).filter(Boolean);
    return { cmd: l.cmd, args: l.pre.concat(["-p", "--permission-mode", "acceptEdits", "--tools", CLAUDE_TOOLS, "--allowedTools", CLAUDE_TOOLS,
      "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--output-format", "stream-json", "--verbose"])
      .concat(...dirs.map(d => ["--add-dir", d])).concat(model ? ["--model", model] : []).concat(effort ? ["--effort", effort] : []),
      stdin: briefText, env: { ENABLE_CLAUDEAI_MCP_SERVERS: "false" } };
  }
  // Codex CLI 0.171. --approve-for-me cannot be combined with --sandbox and in practice left runs read-only, so the
  // sandbox is named explicitly and approvals are off (an unattended run has nobody to ask). workspace-write: writes only
  // inside the run's worktree, the source folder and the shared intake folder. The agent never needs GitHub: the watcher
  // publishes (tools/intake-publish.js). danger-full-access: no sandbox at all, an owner-only choice in watch.json.
  // "-" reads the brief from stdin.
  if (agent === "codex") {
    const l = launcher("codex", [path.join("@openai", "codex", "bin", "codex.js")], env);
    const sb = sandbox || "workspace-write";
    const dirs = [folder].concat(extraDirs || []).filter(Boolean);
    const confine = sb === "workspace-write" ? ["-c", "sandbox_workspace_write.network_access=true"].concat(...dirs.map(d => ["--add-dir", d])) : [];
    // `codex exec` otherwise runs with reasoning effort "none", which ends a long intake task after a few commands.
    const think = ["-c", "model_reasoning_effort=\"" + (effort || "high") + "\""];
    return { cmd: l.cmd, args: l.pre.concat(["exec", "-s", sb, "-c", "approval_policy=\"never\""]).concat(think).concat(confine)
      .concat(["-C", workdir || ROOT]).concat(model ? ["-m", model] : []).concat(["-"]), stdin: briefText };
  }
  // Antigravity CLI (agy), which replaced the Gemini CLI for personal Google accounts on 18 June 2026. Auto mode edits files
  // in the workspace and runs commands inside agy's own sandbox (no network) without asking; whatever would still ask is
  // refused, since nobody is there. The rules apply to this run only (--settings is never saved): it may write the shared
  // intake folder and read the source folder. Never --dangerously-skip-permissions. The brief goes in as one stream-json
  // message, because a prompt given with -p would have to fit on a command line.
  if (agent === "gemini") {
    const l = agyLauncher(env), dirs = (extraDirs || []).filter(Boolean), slash = d => String(d).replace(/\\/g, "/");
    // useG1Credits off: at the quota the run stops and Claude takes over; it never spends purchased AI credits
    const rules = { useG1Credits: false, permissions: { allow: dirs.map(d => "write_file(" + slash(d) + ")").concat([folder].concat(dirs).filter(Boolean).map(d => "read_file(" + slash(d) + ")")),
      deny: ["command(regex:git push( .*)?)", "command(regex:gh( .*)?)"] } };
    return { cmd: l.cmd, args: l.pre.concat(["--mode", "auto", "--sandbox", "--input-format", "stream-json", "--output-format", "stream-json", "--disable-slash-commands", "--settings", JSON.stringify(rules)])
      .concat(...dirs.map(d => ["--add-dir", d])).concat(model ? ["--model", model] : []).concat(effort ? ["--effort", effort] : []),
      stdin: JSON.stringify({ event: "user", message: { content: briefText } }) + "\n" };
  }
  return null;
}

/* ------------------------------------------------------------------ one check */
function listPdfs(folder) {
  return fs.readdirSync(folder).filter(x => /\.pdf$/i.test(x)).map(n => ({ name: n, file: path.join(folder, n), stat: fs.statSync(path.join(folder, n)) }));
}

/* The source folders that exist now. A folder that is away (an unplugged drive, a renamed folder) is left out, not an error. */
function foldersOf(opts) { return (opts.folders || [opts.folder]).filter(f => f && fs.existsSync(f)); }
/* What is left to do in every folder: best first, and a PDF that lies in two folders once. */
function planAll(opts, planner) {
  const dirs = foldersOf(opts), seen = new Set();
  const todo = dirs.flatMap(d => planner(d).todo);
  if (dirs.length < 2) return todo;
  return todo.filter(t => !t.sha256 || !seen.has(t.sha256) && seen.add(t.sha256)).sort((a, b) => (b.score || 0) - (a.score || 0));
}
const folderOf = (opts, pick) => pick && pick.file ? path.dirname(pick.file) : opts.folder;

function tick(opts, planner) {
  const now = Date.now();
  const files = foldersOf(opts).flatMap(listPdfs);
  const unsettled = files.filter(f => {
    const again = (() => { try { return fs.statSync(f.file).size; } catch (e) { return -1; } })();
    return !settled(f.stat, now, opts.settle, again);
  }).map(f => f.name);
  const ls = lockState(now);
  if (ls.stale) { log("removing a stale lock from pid " + ls.stale.pid); try { fs.unlinkSync(LOCK()); } catch (e) { /* gone */ } }
  const act = activeJobs(now);        // read before the open PRs: a run that ends in between has its PR listed by then
  let todo = [];
  if (!unsettled.length && !ls.locked) todo = F.unparked(DIR, planAll(opts, planner));
  if (opts.actors) return Object.assign({ todo }, lanes(opts, { now, unsettled, locked: ls.locked, act, todo }));
  const today = publishedToday(now), runs = agentRunsToday(now), paused = pausedState(now);
  // without opts.actors (a test's stub planner) the first document goes to the model, one at a time
  const d = decide({ todo, unsettled, locked: ls.locked || act.length > 0, today, max: opts.max, runs, maxRuns: opts.maxRuns, paused,
    bundle: opts.bundle === false ? null : bundleState(), bundleSize: opts.bundleSize, now, action: undefined });
  return Object.assign({ todo }, d);
}

/* Fill the free lanes: one for a step that needs no model, opts.parallel for model runs. Each choice is the same decision as
   for a single run (decide), over the documents nobody is working on. Returns the first decision, with every one that starts
   something in jobs. */
function lanes(opts, { now, unsettled, locked, act, todo }) {
  const width = Math.max(1, opts.parallel || 1), max = opts.max, maxRuns = opts.maxRuns, paused = pausedState(now);
  const models = act.filter(j => j.kind === "model"), busy = new Set([].concat(...act.map(j => j.ids || [])));
  const free = todo.filter(t => !busy.has(F.idOf(t)));
  // a run at work has no log until its worktree is ready, and may still publish: count it toward both caps already
  const today = publishedToday(now), runs = agentRunsToday(now) + models.filter(j => !j.log).length;
  const base = { unsettled, locked, max, maxRuns, paused, bundleSize: opts.bundleSize, now, bundle: null };
  const jobs = []; let first = null;
  let items = free.length ? opts.actors(free) : [];
  if (!act.some(j => j.kind === "code")) {
    const b = opts.bundle === false ? null : bundleState();
    // the runs at work may still add to the bundle, so an empty queue alone does not send it out
    const due = b && (free.length || !act.length || b.count >= (opts.bundleSize || 8) || now - b.oldest >= BUNDLE_MAX_AGE) ? b : null;
    const canModel = !paused && today < max && !(maxRuns && runs >= maxRuns);
    const a = items.length ? F.nextAction(items, canModel) : undefined;
    first = decide(Object.assign({}, base, { todo: free, today, runs, bundle: due, action: a }));
    if (first.start && (first.bundle || first.code)) { jobs.push(first); if (first.code) items = items.filter(x => x.pick !== a.pick); }
  }
  if (unsettled.length || locked) return Object.assign({ jobs }, first || decide(Object.assign({}, base, { todo: free, today, runs })));
  let index = null; const lessonsOf = actor => F.lessonFiles(actor, index = index || F.lessonIndex(ROOT));
  const editing = [].concat(...models.map(j => j.lessons || []));
  let started = 0;
  while (models.length + started < width) {
    let cand = items.filter(x => x.actor && x.actor.who !== "code" && !(x.actor.who === "model" && ["edit-lessons", "any"].includes(x.actor.task) && F.clash(lessonsOf(x.actor), editing)));
    if (!cand.length) break;
    if (paused) { const open = cand.filter(x => x.actor.who === "model" && !pausedFor(opts, x.actor.task, now)); if (open.length) cand = open; }
    const at = models.length + started;
    if (at > 0 && (opts.freeMemory || os.freemem)() < (opts.minFree === undefined ? 800 : opts.minFree) * 1024 * 1024) { first = first || { start: false, why: "not enough free memory for one more run" }; break; }
    const a = F.nextAction(cand, true);
    const d = decide(Object.assign({}, base, { todo: cand, today: today + at, runs: runs + started, action: a, paused: a ? pausedFor(opts, a.task, now) : paused }));
    if (!d.start) { first = first || d; break; }
    d.lessons = lessonsOf(a.actor);
    jobs.push(d); started++; editing.push(...d.lessons);
    items = items.filter(x => !a.picks.includes(x.pick));
  }
  if (jobs.length) return Object.assign({}, jobs[0], { jobs, why: jobs.map(j => j.why).join(" | ") });
  const why = first && !first.start ? first.why : "nothing more to start";
  return { start: false, jobs, why: act.length ? act.length + " job(s) at work; " + why : why };
}

/* Codex on Windows silently falls back to a read-only sandbox when its sandbox backend is not set up, and a read-only
   run cannot do intake. Ask `codex doctor` first and refuse to start, with a note for the owner, rather than spend a run.
   The answer is cached for 30 minutes so the 5-minute poll does not run the doctor every time. */
let preflightCache = null;
const NOTES = () => path.join(DIR, "watch-notes.md");
function codexPreflight(opts, runDoctor) {
  if (opts.command || opts.agent !== "codex" || (opts.sandbox || "workspace-write") !== "workspace-write") return { ok: true };
  if (!runDoctor && preflightCache && Date.now() - preflightCache.at < 30 * 60 * 1000) return preflightCache.result;
  let out = "";
  try {
    if (runDoctor) out = runDoctor();
    else {
      const l = launcher("codex", path.join("@openai", "codex", "bin", "codex.js"));
      out = require("child_process").spawnSync(l.cmd, l.pre.concat(["doctor"]), { encoding: "utf8", timeout: 120000, windowsHide: true }).stdout || "";
    }
  } catch (e) { out = ""; }
  const m = out.match(/sandbox backend\s+(\S+)/i);
  const result = m && /^disabled$/i.test(m[1])
    ? { ok: false, why: "Codex's sandbox backend is disabled on this computer, so a workspace-write run would fall back to read-only and could not write anything" }
    : { ok: true, why: m ? "sandbox backend " + m[1] : "sandbox backend not reported; starting anyway" };
  if (!runDoctor) preflightCache = { at: Date.now(), result };
  return result;
}

/* Anything written to watch-notes.md (a PR to review, a stop, a failure) also raises a Windows notification, so a stalled
   run is seen within minutes rather than the next morning (on 27 Nov 2026 a stop went unseen for 12 hours). The text
   goes through environment variables, never into the script. "notify": false in watch.json turns it off. */
const TOAST = [
  "$null = [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]",
  "$t = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)",
  "$x = $t.GetElementsByTagName('text')",
  "$null = $x.Item(0).AppendChild($t.CreateTextNode($env:INTAKE_TOAST_TITLE))",
  "$null = $x.Item(1).AppendChild($t.CreateTextNode($env:INTAKE_TOAST_TEXT))",
  "$app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe'",
  "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show([Windows.UI.Notifications.ToastNotification]::new($t))"].join("; ");
function toast(title, text) {
  if (process.platform !== "win32") return;
  try {
    const env = Object.assign({}, process.env, { INTAKE_TOAST_TITLE: title.slice(0, 120), INTAKE_TOAST_TEXT: text.slice(0, 250) });
    const p = require("child_process").spawn("powershell.exe", ["-NoProfile", "-NonInteractive", "-EncodedCommand", Buffer.from(TOAST, "utf16le").toString("base64")],
      { env, detached: true, stdio: "ignore", windowsHide: true });
    p.on("error", () => {}); p.unref();
  } catch (e) { /* a notification is a convenience; the note and the log have it */ }
}
let notifier = toast;
function setNotifier(fn) { notifier = fn || (() => {}); }
function noteOnce(text) {
  try {
    const cur = fs.existsSync(NOTES()) ? fs.readFileSync(NOTES(), "utf8") : "";
    const head = text.split("\n")[0];
    if (!cur.includes(head)) {
      fs.appendFileSync(NOTES(), (cur ? "\n" : "") + text + "\n");
      notifier("NET JRF intake: " + head.replace(/^#+\s*/, ""), text.split("\n").slice(1).join(" ").replace(/\s+/g, " ").trim() || "See .cache/intake/watch-notes.md");
    }
  } catch (e) { /* the log has it too */ }
}

/* Once a document's PR exists, move its PDF into <folder>/Done ("doneFolder" in watch.json; null keeps it in place), so
   the folder shows what is left and finished files are never hashed again. A clash gets a " (2)" suffix. */
function moveToDone(folder, file, sub) {
  const dir = path.join(folder, sub);
  fs.mkdirSync(dir, { recursive: true });
  const ext = path.extname(file), base = path.basename(file, ext);
  let target = path.join(dir, base + ext);
  for (let k = 2; fs.existsSync(target); k++) target = path.join(dir, base + " (" + k + ")" + ext);
  fs.renameSync(file, target);
  return target;
}

function start(opts, onExit, pick, action) {
  if (pick && !pick.file && pick.name) pick = Object.assign({}, pick, { file: path.join(opts.folder, pick.name) });
  opts = engineFor(opts, action && action.task);
  const pf = (opts.preflight || codexPreflight)(opts);
  if (!pf.ok) {
    log("not starting: " + pf.why + ". See .cache/intake/watch-notes.md");
    noteOnce("## Codex cannot write on this computer yet\n\n" + pf.why + ". Choose one, then the watcher starts runs by itself:\n\n" +
      "- A (recommended): set up Codex's Windows sandbox once, as administrator, in your own terminal. It creates local accounts and firewall rules; then runs can write only inside the repository and the source folder.\n" +
      "- B: set \"sandbox\": \"danger-full-access\" in .cache/intake/watch.json. Codex then runs with your full user permissions and no sandbox. Your decision only.\n" +
      "- C: set \"agent\": \"claude\" after installing Claude Code's CLI.");
    onExit && onExit(null);
    return null;
  }
  const brief = F.briefFor(fs.readFileSync(BRIEF, "utf8"), action && action.task);      // only the steps this task needs
  const ids = (action && action.picks || [pick]).map(F.idOf).filter(Boolean), prints = ids.map(id => F.fingerprint(DIR, id));
  if (!engineCommand(opts.agent, brief, opts.command, folderOf(opts, pick))) { log("would start a run now, but no engine is set (--agent claude|codex|gemini or --command)"); onExit && onExit(null); return null; }
  const P = opts.publisher || require("./intake-publish.js");
  let prep;
  try { prep = P.prepare(ROOT, opts.sh); } catch (e) {
    log("could not prepare a worktree: " + e.message);
    noteOnce("## Preparing a run failed (" + new Date().toISOString().slice(0, 10) + ")\n\n" + e.message);
    onExit && onExit(null);
    return null;
  }
  fs.mkdirSync(path.join(DIR, "runs"), { recursive: true });
  fs.mkdirSync(path.join(DIR, "results"), { recursive: true });
  const stamp = prep.stamp;
  const resultFile = path.join(DIR, "results", stamp + ".json");
  /* Register a new document before the agent starts: `add` extracts and renders every page (64 s for a 195-page book,
     29 Nov 2026), plain tool work that the agent otherwise waits out inside its run. */
  const addTool = path.join(prep.wt, "tools", "intake.js");
  if (pick && pick.file && pick.sha256 && ["questions", "learning"].includes(pick.kind) && fs.existsSync(addTool) &&
      !fs.existsSync(path.join(DIR, pick.sha256.slice(0, 12), "source.json"))) {
    const t0 = Date.now(), a = spawnSync(process.execPath, [addTool, "add", pick.file, "--kind", pick.kind], { cwd: prep.wt, encoding: "utf8", timeout: 20 * 60 * 1000, windowsHide: true,
      env: Object.assign({}, process.env, { INTAKE_DIR: DIR }) });
    log(a.status === 0 ? "registered " + path.basename(pick.file) + " as " + pick.sha256.slice(0, 12) + " in " + Math.round((Date.now() - t0) / 1000) + " s"
      : "could not register " + path.basename(pick.file) + " beforehand (the agent will try): " + String(a.stderr || a.error || "").trim().slice(0, 200));
  }
  const eng = engineCommand(opts.agent, brief, opts.command, folderOf(opts, pick), undefined, opts.model, opts.sandbox, prep.wt, [DIR], opts.effort);
  const out = fs.openSync(path.join(DIR, "runs", stamp + ".log"), "a");
  const env = Object.assign({}, process.env, { INTAKE_FOLDER: folderOf(opts, pick), INTAKE_PROMPT_FILE: path.join(prep.wt, "tools", "intake-run.md"),
    INTAKE_DIR: DIR, INTAKE_RESULT: resultFile, INTAKE_WORKTREE: prep.wt,
    // Python writes UTF-8 by default, so ∩, ∪ and ᶜ survive a worksheet saved from a script.
    PYTHONUTF8: "1", PYTHONIOENCODING: "utf-8",
    // The document the watcher chose, so the agent does not rescan the whole folder.
    INTAKE_PICK: pick ? pick.file : "", INTAKE_PICK_KIND: pick ? pick.kind || "" : "", INTAKE_PICK_ID: pick && pick.sha256 ? pick.sha256.slice(0, 12) : "",
    // The task the watcher started this run for, and every workspace it covers (several small documents share a skim run).
    INTAKE_TASK: action && action.task || "", INTAKE_PACK: ids.join(" ") });
  /* Git Bash on the agent's PATH: Codex's shell had none, so `bash check.sh` and `npm run build` (which calls bash)
     failed and a run spent minutes looking for it (28 Nov 2026). Same key spelling as the parent ("Path" on Windows). */
  const bash = P.bashPath ? P.bashPath() : "bash";
  if (path.isAbsolute(bash)) {
    const pk = Object.keys(env).find(k => k.toUpperCase() === "PATH") || "PATH";
    env[pk] = path.dirname(bash) + path.delimiter + (env[pk] || "");
  }
  Object.assign(env, eng.env || {});
  const startedAt = Date.now();
  const child = spawn(eng.cmd, eng.args, { cwd: prep.wt, env, shell: !!eng.shell, stdio: [eng.stdin ? "pipe" : "ignore", out, out], windowsHide: true });
  if (eng.stdin) { child.stdin.on("error", () => { /* the engine exited early; its log says why */ }); child.stdin.end(eng.stdin); }
  let failedToStart = false;
  child.on("error", e => { failedToStart = true; log("could not start " + eng.cmd + ": " + e.message + " (is it installed and on PATH?)"); });
  setLock({ pid: child.pid, started: Date.now(), engine: opts.command || opts.agent, log: "runs/" + stamp + ".log", worktree: prep.wt });
  log("started run (" + (opts.command || opts.agent) + (opts.model ? ", model " + opts.model : "") + (mergeOn(opts) ? ", merges green PRs" : ", PRs left open for review") + ") in " + prep.wt + ", pid " + child.pid + ", log .cache/intake/runs/" + stamp + ".log");
  child.on("close", code => {
    let usage = null; try { usage = runUsage(fs.readFileSync(path.join(DIR, "runs", stamp + ".log"), "utf8").slice(-200000)); } catch (e) { /* no log */ }
    log("agent finished with exit code " + code + (usage ? " (" + usage + ")" : "") + "; publishing");
    let res;
    const moved = ids.map((id, k) => F.fingerprint(DIR, id) !== prints[k]), advanced = moved.some(Boolean);
    if (!opts.command) ids.forEach((id, k) => { if (moved[k]) noteEngine(id, opts.agent); });
    const limited = !fs.existsSync(resultFile) && (() => { try { return usageLimit(fs.readFileSync(path.join(DIR, "runs", stamp + ".log"), "utf8").slice(-20000), Date.now()); } catch (e) { return null; } })();
    if (limited) {
      const engine = opts.command ? "the engine" : opts.agent;
      try { fs.writeFileSync(PAUSED(opts.routed), JSON.stringify({ until: limited.until, engine, message: limited.message, since: new Date().toISOString() })); } catch (e) { /* the log has it */ }
      res = { outcome: "usage-limit", until: limited.until, login: limited.login, note: engine + (limited.login ? " is signed out (" : " reports its usage limit (") + limited.message + "); " + (opts.routed ? "its tasks go to " + opts.fallback : "no runs") + " until " + new Date(limited.until).toISOString().slice(0, 16).replace("T", " ") + " UTC" };
    } else {
      // The worksheet is the record of a batch, so a run that saved one needs no result file: 15 runs had been rejected
      // for "no readable result file" by 28 Nov 2026.
      if (!fs.existsSync(resultFile) && advanced) {
        let a = null; try { a = require("./intake.js").actor(ids[0], require("./intake.js").loadSeed()); } catch (e) { /* counts unknown */ }
        fs.writeFileSync(resultFile, JSON.stringify({ status: "progress", done: a ? Math.min(a.done, a.total) : 0, total: a ? Math.max(a.total, 1) : 1 }));
      }
      try { res = failedToStart ? { outcome: "rejected", note: "the engine did not start" } : P.publish(prep, resultFile, mergeOn(opts), opts.sh, publishOpts(opts, { engine: opts.command || opts.agent })); }
      catch (e) { res = { outcome: "rejected", note: "publishing failed: " + e.message }; }
    }
    conclude(opts, P, prep, pick, res, { startedAt, agent: true, ids, moved, names: (action && action.picks || [pick]).map(p => p && p.name) });
    onExit && onExit(code, res);
  });
  return child;
}
/* Everything after a run's publishing step, the same for an agent's run and for a build the watcher did itself: move the
   PDF, remove the worktree, record the outcome, set a stuck document aside, pause after failures, tell the owner. */
function conclude(opts, P, prep, pick, res, run) {
  const stamp = prep.stamp, startedAt = run.startedAt;
  const pushed = ["left-open", "merged", "ci-failed", "pr-failed"].includes(res.outcome);
  // Moved once the branch is on GitHub, even if the PR or CI then failed: the work is there to finish by hand, and
  // leaving the file would make the next check start the same document again. A bundled source is done too.
  if (pick && pick.file && opts.done !== null && (pushed || res.outcome === "bundled")) {
    try { const to = moveToDone(folderOf(opts, pick), pick.file, opts.done || "Done"); log("moved " + path.basename(pick.file) + " to " + to); res.movedTo = to; }
    catch (e) { log("could not move " + path.basename(pick.file) + " to the Done folder: " + e.message); }
  }
  const quiet = ["nothing", "stopped", "progress", "usage-limit", "bundled"].includes(res.outcome);
  // A run that ended without publishing but left changes keeps its worktree, so the work is not thrown away.
  let keepTree = false;
  if (!pushed && !["progress", "nothing", "bundled"].includes(res.outcome) && P.hasChanges) { try { keepTree = P.hasChanges(prep, opts.sh); } catch (e) { /* remove it */ } }
  try { P.cleanup(ROOT, prep, (!pushed && !quiet) || keepTree, opts.sh, keepTree); } catch (e) { log("cleanup: " + e.message); }
  if (keepTree) { log("kept " + prep.wt + " (branch " + prep.branch + "): it holds this run's unpublished changes"); res.kept = prep.wt; }
  if (pushed) { try { fs.appendFileSync(PUBLISHED(), new Date().toISOString() + "  " + res.outcome + "  " + (res.pr || "") + "\n"); } catch (e) { /* log has it */ } }
  log("run " + stamp + ": " + res.outcome + (res.pr ? " " + res.pr : "") + " — " + res.note);
  const seconds = (Date.now() - startedAt) / 1000;
  recordOutcome(Date.now(), stamp, res.outcome, seconds);
  if (isFree(res.outcome, seconds)) log("not counted toward the daily cap (" + (res.outcome === "usage-limit" ? "usage limit" : "failed in " + Math.round(seconds) + " s") + ")");
  // per document: a run that left it as it was counts against it, unless the engine itself was the trouble
  let parked = null;
  // (a quick "stopped" is the model judging the document, so it counts; a quick "rejected" is the engine falling over)
  if (res.outcome !== "usage-limit" && !(run.agent && res.outcome === "rejected" && isFree(res.outcome, seconds))) (run.ids || []).forEach((id, k) => {
    const on = pushed || res.outcome === "bundled" || !!(run.moved && run.moved[k] && res.outcome !== "stopped");
    if (k > 0 && !on) return;
    const d = F.recordRun(DIR, id, (run.names || [])[k] || id, on || (k === 0 && (run.moved || []).some(Boolean) && res.outcome !== "stopped"), res.outcome + ": " + res.note);
    if (d && d.parked && !on) parked = d;
  });
  if (parked) {
    log("set aside " + parked.name + ": " + parked.last);
    noteOnce("## Set aside: " + parked.name + "\n\n" + (parked.stalls >= F.MAX_STALLS ? parked.stalls + " runs in a row did not move it" : parked.runs + " runs without finishing") + ". The last: " + parked.last +
      "\n\nThe rest of the queue goes on. To try it again, delete its entry in .cache/intake/docs.json.");
  }
  // a document that is set aside explains its own failures: no pause for the others
  // an engine that only some tasks go to and that falls over at once is left out for an hour; the default engine goes on
  const routedDown = !!(run.agent && opts.routed && res.outcome === "rejected" && isFree(res.outcome, seconds));
  if (routedDown) {
    try { fs.writeFileSync(PAUSED(opts.routed), JSON.stringify({ until: Date.now() + 3600e3, engine: opts.routed, reason: "failures", message: String(res.note || "").slice(0, 300), since: new Date().toISOString() })); } catch (e) { /* the log has it */ }
    log(opts.routed + " failed at once; its tasks go to " + opts.fallback + " for an hour. Its log: .cache/intake/runs/" + stamp + ".log");
  }
  const streak = FAILED.includes(res.outcome) && !parked && !routedDown ? failStreak() : 0, holdUntil = failurePause(streak, Date.now());
  if (holdUntil) {
    try { fs.writeFileSync(PAUSED(), JSON.stringify({ until: holdUntil, reason: "failures", streak, engine: opts.command || opts.agent, message: String(res.note || "").slice(0, 300), since: new Date().toISOString() })); } catch (e) { /* the log has it */ }
    log("paused until " + new Date(holdUntil).toISOString().slice(0, 16).replace("T", " ") + " UTC: " + streak + " runs failed in a row");
    noteOnce("## Paused: " + streak + " runs failed in a row (" + new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC)\n\nThe last one: " + res.outcome + " — " + res.note +
      "\n\nThe watcher tries again at " + new Date(holdUntil).toISOString().slice(0, 16).replace("T", " ") + " UTC, waiting longer (up to 12 hours) while failures go on. Delete .cache/intake/paused.json to try sooner.");
  }
  if (res.outcome === "usage-limit" && opts.routed) noteOnce("## " + opts.routed + (res.login ? " is signed out" : " is out of quota until " + new Date(res.until).toISOString().slice(0, 10)) + "\n\n" + res.note +
    "." + (res.login && opts.routed === "gemini" ? " To use it again, run agy once in your own terminal and sign in." : ""));
  else if (res.outcome === "usage-limit" && res.login) noteOnce("## Paused: the engine is signed out\n\n" + res.note +
    ". Sign in once in your own terminal (for Claude: run claude, then /login); the watcher tries again within the hour.");
  else if (res.outcome === "usage-limit") noteOnce("## Paused until " + new Date(res.until).toISOString().slice(0, 10) + ": the engine's usage limit\n\n" + res.note +
    ". The watcher keeps polling and starts again by itself then. To go on sooner, raise that account's plan, or set \"agent\" in watch.json to the other engine and delete .cache/intake/paused.json.");
  else if (!["nothing", "progress", "bundled"].includes(res.outcome)) noteOnce("## Run " + stamp + ": " + res.outcome + "\n\n" + (res.pr ? "PR: " + res.pr + "\n\n" : "") + res.note +
    (pushed ? "" : res.outcome === "stopped" ? "" : "\n\nThe local branch " + prep.branch + " was kept for inspection."));
  unlock();
}

/* A step that needs no model: register a document, finish a learning source, or build and publish a question bank. */
function runCode(opts, action, onExit) {
  const pick = Object.assign({}, action.pick, { file: action.pick.file || path.join(opts.folder, action.pick.name) }), id = F.idOf(pick), t0 = Date.now();
  const tool = path.join(ROOT, "tools", "intake.js"), secs = () => Math.round((Date.now() - t0) / 1000) + " s";
  const stuck = why => {
    log(action.task + " failed for " + pick.name + ": " + why);
    const d = F.recordRun(DIR, id, pick.name, false, action.task + " failed: " + why);
    if (d && d.parked) noteOnce("## Set aside: " + pick.name + "\n\n" + action.task + " failed twice: " + why + "\n\nThe rest of the queue goes on. To try it again, delete its entry in .cache/intake/docs.json.");
  };
  fs.mkdirSync(DIR, { recursive: true });
  setLock({ pid: process.pid, started: Date.now(), engine: "code: " + action.task });
  let res = { outcome: "progress", note: action.task };
  try {
    if (action.task === "register") {
      const a = (opts.run || spawnSync)(process.execPath, [tool, "add", pick.file, "--kind", pick.kind], { cwd: ROOT, encoding: "utf8", timeout: 30 * 60 * 1000, windowsHide: true, env: Object.assign({}, process.env, { INTAKE_DIR: DIR }) });
      if (a.status === 0) log("registered " + pick.name + " as " + id + " in " + secs()); else stuck(String(a.stderr || a.error || "").trim().slice(0, 200));
    } else if (action.task === "finish" && opts.bundle !== false) {
      const I = opts.intake || require("./intake.js");
      I.finish(id, I.loadSeed(), BUNDLE());
      log("finished " + pick.name + " with no model: nothing partial or missing; it waits in the bundle");
      if (opts.done !== null) { try { moveToDone(folderOf(opts, pick), pick.file, opts.done || "Done"); } catch (e) { log("could not move " + pick.name + ": " + e.message); } }
      res = { outcome: "bundled", note: "assessed with no lesson change" };
    } else {
      const P = opts.publisher || require("./intake-publish.js"), prep = P.prepare(ROOT, opts.sh);
      fs.mkdirSync(path.join(DIR, "results"), { recursive: true });
      const resultFile = path.join(DIR, "results", prep.stamp + ".json");
      const a = (opts.run || spawnSync)(process.execPath, [path.join(prep.wt, "tools", "intake.js"), action.task === "build" ? "autobuild" : "finish", id],
        { cwd: prep.wt, encoding: "utf8", timeout: 30 * 60 * 1000, windowsHide: true, env: Object.assign({}, process.env, { INTAKE_DIR: DIR, INTAKE_RESULT: resultFile, PYTHONUTF8: "1" }) });
      if (a.status !== 0) res = { outcome: "rejected", note: action.task + " failed: " + String(a.stderr || a.stdout || a.error || "").trim().slice(0, 400) };
      else { try { res = P.publish(prep, resultFile, mergeOn(opts), opts.sh, publishOpts(opts, { engine: "no model: the watcher's " + action.task })); } catch (e) { res = { outcome: "rejected", note: "publishing failed: " + e.message }; } }
      conclude(opts, P, prep, pick, res, { startedAt: t0, agent: false, ids: [id], moved: [false], names: [pick.name] });
    }
  } catch (e) { stuck(e.message.slice(0, 300)); res = { outcome: "rejected", note: e.message }; }
  unlock();
  onExit && onExit(0, res);
}

/* What publish() is told: hold register-only results in the bundle, and wait for CI only when it decides a merge. */
function publishOpts(opts, extra) {
  return Object.assign({ bundleDir: opts.bundle === false ? null : BUNDLE(), ciWait: mergeOn(opts) || opts.waitForCi === true }, extra || {});
}
/* Publish the bundle: no agent, so no run log and nothing counted toward the agent-run cap. */
function flushBundle(opts, onExit) {
  const P = opts.publisher || require("./intake-publish.js");
  setLock({ pid: process.pid, started: Date.now(), engine: "bundle" });
  let res;
  try { res = P.publishBundle(ROOT, BUNDLE(), mergeOn(opts), opts.sh, publishOpts(opts, { engine: "bundle", bundleDir: null })); }
  catch (e) { res = { outcome: "rejected", note: "publishing the bundle failed: " + e.message }; }
  const pushed = ["left-open", "merged", "ci-failed", "pr-failed"].includes(res.outcome);
  if (pushed) { try { fs.appendFileSync(PUBLISHED(), new Date().toISOString() + "  " + res.outcome + "  " + (res.pr || "") + "  bundle of " + res.count + "\n"); } catch (e) { /* log has it */ } }
  log("bundle: " + res.outcome + (res.pr ? " " + res.pr : "") + " — " + res.note);
  const stamp = res.prep ? res.prep.stamp : new Date().toISOString().replace(/[-:]/g, "").slice(0, 15).replace("T", "-");
  recordOutcome(Date.now(), "bundle-" + stamp, res.outcome, 999);
  if (FAILED.includes(res.outcome)) {
    const streak = failStreak(), until = failurePause(streak, Date.now());
    if (until) { try { fs.writeFileSync(PAUSED(), JSON.stringify({ until, reason: "failures", streak, engine: "bundle", message: String(res.note || "").slice(0, 300), since: new Date().toISOString() })); } catch (e) { /* log has it */ } }
    noteOnce("## Publishing the bundle failed (" + new Date().toISOString().slice(0, 16).replace("T", " ") + " UTC)\n\n" + res.note + "\n\nThe entries stay in .cache/intake/bundle/ and are tried again.");
  } else if (pushed) noteOnce("## Bundle " + stamp + ": " + res.outcome + "\n\nPR: " + res.pr + "\n\n" + res.count + " assessed learning source(s), no lesson changes. " + res.note);
  unlock();
  onExit && onExit(0, res);
}

/* A job in a process of its own, so that preparing, re-checking, publishing or waiting for CI in one run holds up no other.
   The lock is taken here, before the process starts, so the next check already sees the document as taken. */
function launch(opts, job, done) {
  const ids = (job.kind === "code" ? [F.idOf(job.action && job.action.pick)] : (job.action && job.action.picks || [job.pick]).map(F.idOf)).filter(Boolean);
  const name = job.kind === "code" ? "code" : ids[0] || "run", lock = path.join(LOCKS(), name + ".json"), dir = path.join(DIR, "jobs");
  const state = { kind: job.kind, task: job.action ? job.action.task : "bundle", name: job.action ? job.action.pick.name : "the bundle", ids, lessons: job.lessons || [], started: Date.now(), pid: process.pid };
  fs.mkdirSync(LOCKS(), { recursive: true }); fs.mkdirSync(dir, { recursive: true });
  try { fs.writeFileSync(lock, JSON.stringify(state), { flag: "wx" }); } catch (e) { log("not started, already taken: " + state.name); return null; }
  const file = path.join(dir, name + "-" + state.started + ".json"), result = file.replace(/\.json$/, ".result.json");
  fs.writeFileSync(file, JSON.stringify({ opts, job, lock, result }));
  const c = (opts.spawnJob || spawn)(process.execPath, [__filename, "--job", file], { stdio: "inherit", windowsHide: true });
  let ended = false;
  const end = code => {
    if (ended) return; ended = true;
    let r = null; try { r = JSON.parse(fs.readFileSync(result, "utf8")); } catch (e) { log("the job for " + state.name + " ended with code " + code + " and no result"); }
    for (const f of [file, result, lock]) { try { fs.unlinkSync(f); } catch (e) { /* gone */ } }
    done(r ? r.code : code, r ? r.res : undefined);
  };
  c.on("error", e => { log("could not start a job: " + e.message); end(-1); });
  c.on("close", end);
  return c;
}
/* The process launch() starts. The modules it needs later are loaded now: the clone may be updated while the agent works. */
function runJob(file) {
  const { opts, job, lock, result } = JSON.parse(fs.readFileSync(file, "utf8"));
  require("./intake-publish.js"); require("./intake.js");
  jobLock = lock;
  try { fs.writeFileSync(lock, JSON.stringify(Object.assign(JSON.parse(fs.readFileSync(lock, "utf8")), { pid: process.pid }))); } catch (e) { /* the job goes on */ }
  if (opts.notify === false) setNotifier(null);
  const done = (code, res) => fs.writeFileSync(result, JSON.stringify({ code, res }));
  if (job.kind === "code") { if (job.action) runCode(opts, job.action, done); else flushBundle(opts, done); }
  else start(opts, done, job.pick, job.action);
}

/* One check: start what the decision says. After a run that saved a batch ("progress"), start the next batch of
   the same document at once, even with --once, up to maxBatches in a row, so one start finishes one document. */
function makeChecker(opts, planner, startFn, schedule, flushFn, codeFn) {
  const batches = {};
  const check = (reason) => {
    let r;
    try { r = tick(opts, planner); } catch (e) { log("check failed: " + e.message); return; }
    log((reason ? reason + ": " : "") + r.why);
    if (!r.start) return;
    for (const j of r.jobs || [r]) begin(j, r.todo);
  };
  const begin = (r, todo) => {
    if (r.bundle) { (flushFn || flushBundle)(opts, () => { if (!opts.once) schedule(() => check("after the bundle"), 60 * 1000); }); return; }
    if (r.code) { (codeFn || runCode)(opts, r.action, () => schedule(() => check("after a code step"), 1000)); return; }
    const pick = r.action ? r.action.pick : todo && todo[0], key = pick && pick.name;
    startFn(opts, (code, res) => {
      const n = batches[key] || 0;
      if (res && res.outcome === "progress" && n + 1 < (opts.maxBatches || 8)) { batches[key] = n + 1; schedule(() => check("next batch (" + res.done + "/" + res.total + ")"), 5000); return; }
      if (res && res.outcome === "progress") log("stopping after " + (opts.maxBatches || 8) + " batches in a row; the next check resumes the document");
      delete batches[key];
      if (!opts.once) schedule(() => check("after the run"), 60 * 1000);
    }, pick, r.action, r.lessons);
  };
  return check;
}

/* Merge only where the owner has seen enough: on for Claude, off for Codex and Gemini until --merge. */
function mergeOn(opts) {
  if (opts.merge === true || opts.merge === false) return opts.merge;
  return !["codex", "gemini"].includes(opts.agent);
}

/* ------------------------------------------------------------------ command line */
const SETTINGS = () => path.join(DIR, "watch.json");
const DEFAULTS = { agent: "codex", model: null, effort: "high", merge: null, done: "Done", interval: 300, settle: 30, max: 6, maxRuns: 30, maxBatches: 8, parallel: 3, minFree: 800, once: false };

function normalise(f) {
  const o = {};
  for (const k of ["folder", "agent", "model", "sandbox", "command", "merge", "interval", "settle"]) if (f && f[k] !== undefined) o[k] = f[k];
  if (Array.isArray(o.folder)) { o.folders = o.folder; o.folder = o.folders[0]; }
  if (f && f.taskEngines) o.taskEngines = readTaskEngines(f.taskEngines);
  if (f && f.doneFolder !== undefined) o.done = f.doneFolder;
  if (f && f.reasoningEffort !== undefined) o.effort = f.reasoningEffort;
  if (f && f.maxRunsPerDay !== undefined) o.max = f.maxRunsPerDay;            // the old name for the publication limit
  if (f && f.maxPublishesPerDay !== undefined) o.max = f.maxPublishesPerDay;
  if (f && f.maxAgentRunsPerDay !== undefined) o.maxRuns = f.maxAgentRunsPerDay;
  if (f && f.maxBatchesInARow !== undefined) o.maxBatches = f.maxBatchesInARow;
  if (f && f.parallel !== undefined) o.parallel = f.parallel;
  if (f && f.minFreeMemoryMB !== undefined) o.minFree = f.minFreeMemoryMB;
  if (f && f.bundleSize !== undefined) o.bundleSize = f.bundleSize;
  if (f && f.bundle === false) o.bundle = false;
  if (f && f.waitForCi === true) o.waitForCi = true;
  if (f && f.mergeRegisterOnly === true) o.mergeRegisterOnly = true;
  if (f && f.mergeKeyAgreed === true) o.mergeKeyAgreed = true;
  if (f && f.selfUpdate === false) o.selfUpdate = false;
  if (f && f.notify !== undefined) o.notify = f.notify;
  return o;
}

/* A missing file means defaults. A broken one is an error the owner must see: the watcher refuses to start rather than
   quietly run with settings they did not choose. */
function loadSettings() {
  if (!fs.existsSync(SETTINGS())) return {};
  try { return normalise(JSON.parse(fs.readFileSync(SETTINGS(), "utf8"))); }
  catch (e) { return { error: SETTINGS() + " is not valid JSON (" + e.message + "). Use forward slashes in paths, e.g. \"C:/Muhavin/NET JRF\"." }; }
}

/* Defaults, then .cache/intake/watch.json, then command-line flags. */
function parse(argv, fileSettings) {
  const o = Object.assign({}, DEFAULTS, fileSettings === undefined ? loadSettings() : normalise(fileSettings));
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === "--once") o.once = true;
    else if (k === "--show-settings") o.show = true;
    else if (k === "--status") o.status = true;
    else if (k === "--folder") { o.folder = argv[++i]; delete o.folders; }
    else if (k === "--agent") o.agent = argv[++i];
    else if (k === "--model") o.model = argv[++i];
    else if (k === "--sandbox") o.sandbox = argv[++i];
    else if (k === "--effort") o.effort = argv[++i];
    else if (k === "--command") o.command = argv[++i];
    else if (k === "--interval") o.interval = +argv[++i];
    else if (k === "--settle") o.settle = +argv[++i];
    else if (k === "--max-runs-per-day" || k === "--max-publishes-per-day") o.max = +argv[++i];
    else if (k === "--max-agent-runs-per-day") o.maxRuns = +argv[++i];
    else if (k === "--max-batches") o.maxBatches = +argv[++i];
    else if (k === "--parallel") o.parallel = +argv[++i];
    else if (k === "--merge") o.merge = true;
    else if (k === "--no-merge") o.merge = false;
  }
  return o;
}

function main(argv) {
  if (argv[0] === "--job") { runJob(argv[1]); return null; }
  const opts = parse(argv);
  if (opts.error) { console.error(opts.error); return 2; }
  if (opts.show) {
    console.log("settings file: " + SETTINGS() + (fs.existsSync(SETTINGS()) ? "" : " (not found; defaults in force)"));
    console.log(JSON.stringify({ folder: opts.folders || opts.folder || null, engine: opts.command || opts.agent, model: opts.model || "(engine default)", taskEngines: opts.taskEngines || {}, sandbox: opts.agent === "codex" ? (opts.sandbox || "workspace-write") : "n/a", reasoningEffort: opts.agent !== "none" ? opts.effort : "n/a",
      merging: mergeOn(opts) ? "on" : "off", doneFolder: opts.done, interval: opts.interval, settle: opts.settle, maxPublishesPerDay: opts.max, maxAgentRunsPerDay: opts.maxRuns, maxBatchesInARow: opts.maxBatches, parallel: opts.parallel, minFreeMemoryMB: opts.minFree, bundle: opts.bundle !== false, bundleSize: opts.bundleSize || 8, waitForCi: mergeOn(opts) || opts.waitForCi === true, mergeRegisterOnly: opts.mergeRegisterOnly === true, mergeKeyAgreed: opts.mergeKeyAgreed === true, selfUpdate: opts.selfUpdate !== false, notify: opts.notify !== false }, null, 1));
    return 0;
  }
  if (!foldersOf(opts).length) {
    console.log(fs.readFileSync(__filename, "utf8").split("*/")[0].replace(/^#!.*\n\/\* ?/, "").replace(/^ \* ?/gm, ""));
    return 2;
  }
  if (!ENGINES.concat("none").includes(opts.agent)) { console.error("--agent must be claude, codex, gemini or none"); return 2; }
  const te = taskEnginesError(opts.taskEngines);
  if (te) { console.error(te); return 2; }
  if (opts.sandbox && !["workspace-write", "danger-full-access"].includes(opts.sandbox)) { console.error("sandbox must be workspace-write or danger-full-access"); return 2; }
  if (opts.effort && !["low", "medium", "high", "xhigh"].includes(opts.effort)) { console.error("reasoningEffort must be low, medium, high or xhigh"); return 2; }
  if (!Number.isInteger(opts.parallel) || opts.parallel < 1 || opts.parallel > 8) { console.error("parallel must be a whole number from 1 to 8"); return 2; }
  if (opts.notify === false) setNotifier(null);
  const I = require("./intake.js"), plan = I.plan;
  opts.actors = todo => F.withHolds(F.actors(I, DIR, todo, F.headOf(ROOT)), ROOT, DIR);
  if (opts.status) {
    const now = Date.now(), p = pausedState(now), b = bundleState();
    const act = activeJobs(now);
    console.log(F.status(opts.actors(F.unparked(DIR, planAll(opts, plan))), DIR, ["At work: " + (act.map(j => j.task + " " + j.name + " (" + Math.round((now - j.started) / 60000) + " min)").join(", ") || "nothing") + "; up to " + opts.parallel + " model run(s) at once",
      "Bundle: " + b.count + " assessed source(s) waiting",
      "Today: " + agentRunsToday(now) + " of " + opts.maxRuns + " model runs, " + publishedToday(now) + " of " + opts.max + " PRs" + (p ? "; paused until " + new Date(p.until).toISOString().slice(0, 16).replace("T", " ") + " UTC" : "")]));
    return 0;
  }
  const inJobs = [(o, cb, pick, action, lessons) => launch(o, { kind: "model", pick, action, lessons }, cb), setTimeout,
    (o, cb) => launch(o, { kind: "code" }, cb), (o, action, cb) => launch(o, { kind: "code", action }, cb)];
  if (opts.once) { makeChecker(opts, plan, ...inJobs)("one-off check"); return 0; }
  /* Two processes: this one only restarts the other, so the watcher comes back after a crash and picks up its own merged
     changes (exit code 75) with nobody at the keyboard. */
  if (!process.env.INTAKE_CHILD) return supervise(argv);
  const checkQueue = makeChecker(opts, plan, ...inJobs);
  let lastCare = 0, draining = false;      // draining: new watcher code is on main, so start nothing until the runs at work end
  const check = reason => {
    const act = activeJobs(Date.now()), idle = !act.length;
    if ((draining && idle || Date.now() - lastCare >= 10 * 60 * 1000) && !act.some(j => j.kind === "code") && !lockState(Date.now()).locked) {      // every ten minutes
      lastCare = Date.now();
      if (opts.selfUpdate !== false) {
        const u = F.selfUpdate(ROOT, null, idle);
        if (u.needsRestart && !draining) log("new watcher code on main: starting nothing new until " + act.length + " job(s) at work end, then restarting on it");
        draining = !!u.needsRestart;
        if (u.updated) log("updated the watcher's copy " + u.from.slice(0, 7) + " -> " + u.to.slice(0, 7) + (u.restart ? "; restarting on the new code" : ""));
        if (u.updated && u.restart) process.exit(75);
      }
      for (const e of F.reconcile(ROOT, DIR, opts).events) {
        log("PR " + e.pr.url + ": " + (e.kind === "green" ? "CI green" + (e.pr.registerOnly ? " (register entries only)" : opts.mergeKeyAgreed && F.bankOnly(e.pr, ROOT) ? " (a new bank: merged if every answer agrees with the printed key)" : ", waits for review") : e.kind === "red" ? "CI failed" : e.kind + " " + (e.note || "")));
        if (e.kind !== "green") noteOnce("## PR #" + e.pr.number + ": " + (e.kind === "red" ? "CI failed on " + e.pr.sha.slice(0, 7) : e.kind) + "\n\n" + e.pr.url + " " + e.pr.title);
      }
    }
    if (!draining) checkQueue(reason);
  };
  log("watching " + foldersOf(opts).join(" and ") + " (engine: " + (opts.command || opts.agent) + (opts.model ? ", model " + opts.model : "") + Object.entries(opts.taskEngines || {}).map(([t, e]) => ", " + t + " by " + e.agent).join("") + (mergeOn(opts) ? ", merging on" : ", merging off") + ", up to " + opts.parallel + " runs at once, every " + opts.interval + " s, settle " + opts.settle + " s)");
  check("start");
  let timer = null;
  for (const dir of foldersOf(opts)) try {
    fs.watch(dir, (ev, name) => {
      if (!name || !/\.pdf$/i.test(name)) return;
      clearTimeout(timer);
      timer = setTimeout(() => check("change to " + name), (opts.settle + 5) * 1000);   // re-check once the copy settles
    });
  } catch (e) { log("folder events unavailable (" + e.message + "); relying on the " + opts.interval + " s poll"); }
  setInterval(() => check("poll"), opts.interval * 1000);
  return null;   // keep running
}

function supervise(argv) {
  let wait = 30 * 1000;
  const run = () => {
    const t0 = Date.now(), c = spawn(process.execPath, [__filename].concat(argv), { stdio: "inherit", env: Object.assign({}, process.env, { INTAKE_CHILD: "1" }) });
    c.on("close", (code, signal) => {
      if (code === 75) return run();
      if (signal || code === 0 || code === 2 || code === 130 || code === 3221225786) process.exit(code || 0);    // stopped on purpose (Ctrl-C), or bad settings
      if (Date.now() - t0 > 10 * 60 * 1000) wait = 30 * 1000;
      log("the watcher stopped with code " + code + "; starting it again in " + wait / 1000 + " s");
      setTimeout(run, wait); wait = Math.min(wait * 2, 10 * 60 * 1000);
    });
  };
  process.on("SIGINT", () => { /* the child gets Ctrl-C too; leave when it does */ });
  run();
  return null;
}

if (require.main === module) { const c = main(process.argv.slice(2)); if (c !== null && c !== 0) process.exit(c); }
module.exports = { engineFor, pausedFor, readTaskEngines, taskEnginesError, noteEngine, resetIn, foldersOf, planAll, activeJobs, lanes, launch, runCode, conclude, bundleState, flushBundle, publishOpts, recordOutcome, failStreak, failurePause, isFree, runUsage, resetTime, CLAUDE_TOOLS, usageLimit, pausedState, setNotifier, noteOnce, settled, decide, engineCommand, launcher, tick, start, parse, lockState, mergeOn, loadSettings, codexPreflight, makeChecker, publishedToday, agentRunsToday, moveToDone };
