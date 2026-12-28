#!/usr/bin/env node
/* Tests tools/intake-watch.js with a fake planner and a fake agent, so no PDF, model or network is needed:
 * when a file counts as finished copying, when a run starts or waits, the run lock, the daily limit, and that a started
 * run gets the folder and the brief and cleans up after itself.
 *   node tests/intake-watch.test.js */
const fs = require("fs"), os = require("os"), path = require("path");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "intake-watch-"));
process.env.INTAKE_DIR = path.join(tmp, "state");
const W = require(path.join(__dirname, "..", "tools", "intake-watch.js"));
let failed = 0, total = 0;
const expect = (name, ok, detail) => { total++; if (!ok) { failed++; console.log("FAIL " + name + (detail ? "  — " + String(detail).slice(0, 300) : "")); } else console.log("ok   " + name); };
const toasts = []; W.setNotifier((title, text) => toasts.push({ title, text }));   // never a real notification from a test

fs.mkdirSync(process.env.INTAKE_DIR, { recursive: true });
W.noteOnce("## Run 20261127-202813: stopped\n\nthe agent stopped: too long");
W.noteOnce("## Run 20261127-202813: stopped\n\nthe agent stopped: too long");
expect("a note raises one notification, with the heading as its title and the note as its text",
  toasts.length === 1 && toasts[0].title === "NET JRF intake: Run 20261127-202813: stopped" && toasts[0].text === "the agent stopped: too long", JSON.stringify(toasts));
fs.unlinkSync(path.join(process.env.INTAKE_DIR, "watch-notes.md"));

const now = Date.now();
expect("an old file of steady size has settled", W.settled({ mtimeMs: now - 60000, size: 10 }, now, 30, 10));
expect("a file written seconds ago has not", !W.settled({ mtimeMs: now - 5000, size: 10 }, now, 30, 10));
expect("a file whose size is still changing has not", !W.settled({ mtimeMs: now - 60000, size: 10 }, now, 30, 12));
expect("an empty file has not", !W.settled({ mtimeMs: now - 60000, size: 0 }, now, 30, 0));

const t1 = [{ name: "a.pdf", kind: "questions" }];
expect("work, no lock, under the limit: start", W.decide({ todo: t1, unsettled: [], locked: false, today: 0, max: 6 }).start);
expect("a file still copying: wait", /waiting for b\.pdf/.test(W.decide({ todo: t1, unsettled: ["b.pdf"], locked: false, today: 0, max: 6 }).why));
expect("a run already active: wait", /already active/.test(W.decide({ todo: t1, unsettled: [], locked: true, today: 0, max: 6 }).why));
expect("nothing new: no run", W.decide({ todo: [], unsettled: [], locked: false, today: 0, max: 6 }).why === "nothing to process");
expect("daily limit reached: wait for tomorrow", /daily limit of 6/.test(W.decide({ todo: t1, unsettled: [], locked: false, today: 6, max: 6 }).why));

const noShim = { APPDATA: path.join(tmp, "no-appdata") };
const c = W.engineCommand("claude", "BRIEF", undefined, undefined, noShim);
expect("claude runs headless (-p) with the brief on stdin, not in its arguments", c.cmd === "claude" && c.args[0] === "-p" && c.stdin === "BRIEF" && !c.args.includes("BRIEF"));
const x = W.engineCommand("codex", "BRIEF", undefined, "C:/src", noShim);
expect("codex runs exec reading the brief from stdin ('-')", x.cmd === "codex" && x.args[0] === "exec" && x.args[x.args.length - 1] === "-" && x.stdin === "BRIEF");
expect("codex runs sandboxed to the workspace, with network, and can read the source folder",
  x.args.join(" ").includes("-s workspace-write") && x.args.includes("sandbox_workspace_write.network_access=true") && x.args.join(" ").includes("--add-dir C:/src"));
expect("codex runs with approvals off and never with the rejected --approve-for-me / --full-auto flags",
  x.args.includes('approval_policy="never"') && !x.args.includes("--approve-for-me") && !x.args.includes("--full-auto") && !x.args.includes("--sandbox"));
const xf = W.engineCommand("codex", "BRIEF", undefined, "C:/src", noShim, null, "danger-full-access");
expect("the owner's danger-full-access choice drops the sandbox confinement flags", xf.args.join(" ").includes("-s danger-full-access") && !xf.args.includes("--add-dir") && !xf.args.includes("sandbox_workspace_write.network_access=true"));
expect("a disabled sandbox backend stops a workspace-write codex run", W.codexPreflight({ agent: "codex" }, () => "  sandbox backend          disabled\n").ok === false);
expect("an enabled sandbox backend lets it start", W.codexPreflight({ agent: "codex" }, () => "  sandbox backend          restricted-token\n").ok === true);
expect("the pre-check does not apply to danger-full-access, claude or a custom command",
  W.codexPreflight({ agent: "codex", sandbox: "danger-full-access" }, () => "sandbox backend disabled").ok && W.codexPreflight({ agent: "claude" }, () => "sandbox backend disabled").ok && W.codexPreflight({ agent: "codex", command: "x" }, () => "sandbox backend disabled").ok);
expect("the sandbox setting comes from watch.json or --sandbox", W.parse([], { sandbox: "danger-full-access" }).sandbox === "danger-full-access" && W.parse(["--sandbox", "workspace-write"], { sandbox: "danger-full-access" }).sandbox === "workspace-write");
const fakeJs = path.join(tmp, "fake-codex.js"); fs.writeFileSync(fakeJs, "");
const viaJs = W.engineCommand("codex", "BRIEF", undefined, "C:/src", { INTAKE_CODEX_JS: fakeJs });
expect("when the package launcher is found, it runs with this Node (no .cmd shim, no shell)", viaJs.cmd === process.execPath && viaJs.args[0] === fakeJs && viaJs.args[1] === "exec");
expect("a custom command runs through the shell", W.engineCommand("none", "B", "my-agent --go").shell === true);
expect("no engine means nothing is started", W.engineCommand("none", "B") === null);
expect("merging is off by default for codex and on for claude", !W.mergeOn({ agent: "codex" }) && W.mergeOn({ agent: "claude" }));
expect("--merge and --no-merge override the default", W.mergeOn(W.parse(["--agent", "codex", "--merge"])) && !W.mergeOn(W.parse(["--agent", "claude", "--no-merge"])));
const p = W.parse(["--folder", "F", "--agent", "claude", "--once", "--max-runs-per-day", "3"], {});
expect("options are parsed", p.folder === "F" && p.agent === "claude" && p.once && p.max === 3 && p.settle === 30);
expect("GPT (codex) is the default engine", W.parse([], {}).agent === "codex");
const fileSet = { folder: "C:/src", agent: "codex", model: "gpt-5.6-terra", maxRunsPerDay: 2 };
const ps = W.parse([], fileSet);
expect("the settings file supplies folder, engine, model and limit", ps.folder === "C:/src" && ps.model === "gpt-5.6-terra" && ps.max === 2);
expect("a flag overrides the settings file", W.parse(["--model", "gpt-6-luna", "--agent", "claude"], fileSet).model === "gpt-6-luna" && W.parse(["--agent", "claude"], fileSet).agent === "claude");
fs.mkdirSync(process.env.INTAKE_DIR, { recursive: true });
fs.writeFileSync(path.join(process.env.INTAKE_DIR, "watch.json"), JSON.stringify({ model: "gpt-5.6-luna", merge: false }));
expect("watch.json is read from .cache/intake", W.loadSettings().model === "gpt-5.6-luna" && W.loadSettings().merge === false);
fs.writeFileSync(path.join(process.env.INTAKE_DIR, "watch.json"), '{ "folder": "C:\Muhavin" ');
expect("a broken watch.json is reported, not silently ignored", /not valid JSON/.test(W.loadSettings().error || "") && /not valid JSON/.test(W.parse([]).error || ""));
fs.unlinkSync(path.join(process.env.INTAKE_DIR, "watch.json"));
expect("no watch.json means plain defaults", !W.loadSettings().error && W.parse([]).agent === "codex");
const xm = W.engineCommand("codex", "BRIEF", undefined, "C:/src", { APPDATA: path.join(tmp, "no-appdata") }, "gpt-5.6-terra");
expect("a chosen model reaches codex as -m", xm.args.join(" ").includes("-m gpt-5.6-terra"));
expect("codex reasons at high effort by default (exec otherwise runs with none and quits early)", xm.args.includes('model_reasoning_effort="high"'));
expect("the reasoning effort can be set, from watch.json or --effort",
  W.engineCommand("codex", "B", undefined, "C:/src", { APPDATA: tmp }, null, null, null, null, "medium").args.includes('model_reasoning_effort="medium"') &&
  W.parse([], { reasoningEffort: "low" }).effort === "low" && W.parse(["--effort", "xhigh"], {}).effort === "xhigh" && W.parse([], {}).effort === "high");
// Claude Code: lean headless runs
const cl = W.engineCommand("claude", "BRIEF", undefined, "C:/src", noShim, "sonnet", null, "C:/wt", ["C:/intake"], "medium");
const cla = cl.args.join(" ");
expect("claude gets only the six intake tools, all allowed, and no web tools", cla.includes("--tools " + W.CLAUDE_TOOLS) && cla.includes("--allowedTools " + W.CLAUDE_TOOLS) && !/Web(Fetch|Search)/.test(cla) && W.CLAUDE_TOOLS === "Bash,Read,Write,Edit,Glob,Grep");
expect("claude starts with no MCP servers, skills or saved session, and logs stream-json",
  ["--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence"].every(a => cl.args.includes(a)) && cla.includes("--output-format stream-json --verbose") && cl.env.ENABLE_CLAUDEAI_MCP_SERVERS === "false");
expect("claude may write in the source folder and the shared intake folder, with the chosen model and effort",
  cla.includes("--add-dir C:/src --add-dir C:/intake") && cla.includes("--model sonnet") && cla.includes("--effort medium") && cla.includes("--permission-mode acceptEdits"));
expect("claude never runs with permissions bypassed", !/dangerously|bypassPermissions/.test(cla));
const exeDir = path.join(tmp, "appdata", "npm", "node_modules", "@anthropic-ai", "claude-code", "bin"); fs.mkdirSync(exeDir, { recursive: true });
fs.writeFileSync(path.join(exeDir, "claude.exe"), "");
const ce = W.engineCommand("claude", "B", undefined, "C:/src", { APPDATA: path.join(tmp, "appdata") });
expect("Claude Code's native claude.exe (2.1 ships no cli.js) starts directly, not through Node or a shell", (process.platform === "win32" ? ce.cmd === path.join(exeDir, "claude.exe") : ce.cmd === "claude") && ce.args[0] === "-p" && !ce.shell);  // npm global installs are looked up on Windows only
const now0 = Date.parse("2026-11-28T10:00:00");
const res = msg => "{\"type\":\"system\"}\n" + JSON.stringify({ is_error: true, result: msg, num_turns: 1, type: "result" });
expect("Claude's 'hit your limit · resets 3pm' pauses until 3pm local", new Date(W.usageLimit(res("You've hit your limit · resets 3pm (Asia/Calcutta)"), now0).until).getHours() === 15);
expect("Claude's 'usage limit reached|<unix time>' pauses until that time", W.usageLimit(res("Claude AI usage limit reached|4102444800"), now0).until === 4102444800 * 1000);
expect("a weekday reset is the next such day", new Date(W.resetTime("Mon 9am", now0)).getDay() === 1 && W.resetTime("Mon 9am", now0) > now0);
expect("a signed-out Claude pauses for an hour and says so", (() => { const u = W.usageLimit(res("Not logged in · Please run /login"), now0); return u && u.login && u.until === now0 + 3600 * 1000; })());
expect("a Claude sign-in that has run out is a sign-in to renew, not a failed run", (() => { const u = W.usageLimit(res("Failed to authenticate: this login reached its time limit and cannot be renewed. Run `claude auth login` to sign in again"), now0); return u && u.login && u.until === now0 + 3600 * 1000; })());
expect("limit words quoted in a tool's output do not pause a run whose result is fine", W.usageLimit("cat tools/intake-watch.js: usage limit reached\n" + JSON.stringify({ type: "result", result: "Done." }), now0) === null);
expect("a run's cost is read from Claude's result line or Codex's footer",
  W.runUsage(JSON.stringify({ num_turns: 40, duration_ms: 540000, total_cost_usd: 2.5, usage: { input_tokens: 900, cache_read_input_tokens: 812000, cache_creation_input_tokens: 64000, output_tokens: 31000 }, type: "result" })) ===
    "40 turns, 9 min; tokens in 1k + cache read 812k + cache write 64k, out 31k; API-price equivalent $2.50" && W.runUsage("tokens used\n114,550\n") === "114,550 tokens");
// Gemini, through Google's Antigravity CLI
const la = { LOCALAPPDATA: path.join(tmp, "no-local") }, gm = W.engineCommand("gemini", "BRIEF \"x\"\nline 2", undefined, "C:\\src", la, "some-model", null, "C:/wt", ["C:\\intake"], "high");
const gs = JSON.parse(gm.args[gm.args.indexOf("--settings") + 1]), gmsg = JSON.parse(gm.stdin);
expect("gemini gets the brief as one stream-json message on stdin, never on the command line", gm.cmd === "agy" && gmsg.event === "user" && gmsg.message.content === "BRIEF \"x\"\nline 2" && gm.stdin.trim().split("\n").length === 1 && !gm.args.some(a => /BRIEF/.test(a)) && !gm.args.includes("-p"));
expect("gemini runs in auto mode inside its sandbox, never with permissions skipped", gm.args.join(" ").startsWith("--mode auto --sandbox ") && !/dangerously/.test(gm.args.join(" ")));
expect("gemini may write the shared intake folder but only read the source folder, may not push, and spends no AI credits",
  gs.permissions.allow.includes("write_file(C:/intake)") && gs.permissions.allow.includes("read_file(C:/src)") && !gs.permissions.allow.some(r => /write_file\(C:\/src/.test(r)) && !gs.permissions.allow.some(r => /^command|\*/.test(r)) &&
  gs.permissions.deny.some(r => /git push/.test(r)) && gs.useG1Credits === false && gm.args[gm.args.indexOf("--add-dir") + 1] === "C:\\intake" && !gm.args.includes("C:\\src"), JSON.stringify(gs));
expect("the chosen model and effort reach agy", gm.args.join(" ").includes("--model some-model --effort high"));
const agyRes = (status, o) => "{\"event\":\"init\"}\n" + JSON.stringify({ event: "result", result: Object.assign({ status, num_turns: 3, duration_seconds: 180, usage: { input_tokens: 10000, output_tokens: 9000, thinking_tokens: 4000, cache_read_tokens: 40000, total_tokens: 19000 } }, o) });
expect("a run's cost is read from agy's result line", W.runUsage(agyRes("SUCCESS")) === "3 turns, 3 min; tokens in 10k + cache read 40k + cache write 0k, out 9k", W.runUsage(agyRes("SUCCESS")));
expect("agy's quota error pauses until the time it gives", W.usageLimit(agyRes("ERROR", { error: "RESOURCE_EXHAUSTED: quota reached. Resets in 3h 20m." }), now0).until === now0 + 12000 * 1000);
expect("a successful agy run that talks about quotas is not a limit", W.usageLimit(agyRes("SUCCESS", { response: "usage limit reached is handled" }), now0) === null);
expect("a signed-out agy is told apart, but not from words in a long log", W.usageLimit("Error: authentication required. Run agy to sign in.", now0).login === true && W.usageLimit("x".repeat(3000) + " authentication required", now0) === null);
expect("so is one that waited a minute for a sign-in and gave up (agy 1.6.4)", (W.usageLimit(agyRes("ERROR", { error: "authentication failed or timed out" }), now0) || {}).login === true);
expect("a wait may be given in days, hours or minutes", W.resetIn("try again after 45 minutes") === 2700e3 && W.resetIn("resets in 2 days") === 172800e3 && Number.isNaN(W.resetIn("resets 3pm")));
expect("merging is off by default for gemini", !W.mergeOn({ agent: "gemini" }));
// one engine for one task
const te0 = W.parse([], { agent: "claude", model: "sonnet", reasoningEffort: "medium", taskEngines: { transcribe: "gemini", explain: { agent: "gemini", model: "m1", reasoningEffort: "high" } } });
te0.engineReady = () => true;
const eT = W.engineFor(te0, "transcribe"), eE = W.engineFor(te0, "explain"), eL = W.engineFor(te0, "edit-lessons");
expect("a task goes to its own engine, without the default engine's model; other tasks stay", eT.agent === "gemini" && eT.model === null && eT.effort === "medium" && eE.model === "m1" && eE.effort === "high" && eL === te0 && eL.model === "sonnet");
expect("an engine that is not installed leaves its tasks to the default engine", W.engineFor(Object.assign({}, te0, { engineReady: () => false }), "transcribe").agent === "claude");
fs.writeFileSync(path.join(process.env.INTAKE_DIR, "paused-gemini.json"), JSON.stringify({ until: Date.now() + 3600e3, engine: "gemini" }));
expect("so does one that is out of quota, and the default engine is not paused by it", W.engineFor(te0, "transcribe").agent === "claude" && W.pausedState(Date.now()) === null);
fs.unlinkSync(path.join(process.env.INTAKE_DIR, "paused-gemini.json"));
fs.writeFileSync(path.join(process.env.INTAKE_DIR, "paused.json"), JSON.stringify({ until: Date.now() + 3600e3, engine: "claude" }));
expect("the default engine's limit holds its own tasks, not those of another engine", W.pausedFor(te0, "transcribe", Date.now()) === null && !!W.pausedFor(te0, "edit-lessons", Date.now()));
const laneItems = [{ pick: { name: "l.pdf", sha256: "1".repeat(64) }, actor: { who: "model", task: "skim", remaining: 1 } }, { pick: { name: "q.pdf", sha256: "2".repeat(64) }, actor: { who: "model", task: "transcribe" } }];
const laneRun = o => W.lanes(Object.assign({}, te0, { parallel: 1, max: 6, maxRuns: 30, freeMemory: () => 8e9, actors: t => laneItems.filter(x => t.includes(x.pick)) }, o), { now: Date.now(), unsettled: [], locked: false, act: [], todo: laneItems.map(x => x.pick) });
expect("while the default engine is out of quota, a task of another engine further down the queue still starts", (laneRun().jobs[0] || {}).pick === undefined && laneRun().jobs.length === 1 && laneRun().jobs[0].action.pick.name === "q.pdf", JSON.stringify(laneRun()));
expect("without a second engine, nothing starts during that pause", laneRun({ taskEngines: {} }).jobs.length === 0 && /usage limit/.test(laneRun({ taskEngines: {} }).why), JSON.stringify(laneRun({ taskEngines: {} })));
fs.writeFileSync(path.join(process.env.INTAKE_DIR, "paused.json"), JSON.stringify({ until: Date.now() + 3600e3, reason: "failures", streak: 2 }));
expect("a pause after failures holds every engine", !!W.pausedFor(te0, "transcribe", Date.now()));
fs.unlinkSync(path.join(process.env.INTAKE_DIR, "paused.json"));
expect("a mistyped task or engine is refused at the start", W.taskEnginesError(te0.taskEngines) === null && /unknown task "transcrbe"/.test(W.taskEnginesError(W.readTaskEngines({ transcrbe: "gemini" }))) && /must be claude, codex, gemini/.test(W.taskEnginesError(W.readTaskEngines({ skim: "gemni" }))));
fs.mkdirSync(path.join(process.env.INTAKE_DIR, "abcabcabcabc"), { recursive: true });
W.noteEngine("abcabcabcabc", "claude"); W.noteEngine("abcabcabcabc", "gemini"); W.noteEngine("abcabcabcabc", "gemini");
expect("each engine that wrote in a workspace is recorded once", fs.readFileSync(path.join(process.env.INTAKE_DIR, "abcabcabcabc", "engines.json"), "utf8") === '["claude","gemini"]\n');
expect("no model means the engine's own default (no -m)", !W.engineCommand("codex", "B", undefined, "C:/src", { APPDATA: tmp }).args.includes("-m"));

// tick() over a real folder, with a fake planner
const folder = path.join(tmp, "src"); fs.mkdirSync(folder);
const old = new Date(now - 120000);
fs.writeFileSync(path.join(folder, "old.pdf"), "x"); fs.utimesSync(path.join(folder, "old.pdf"), old, old);
const planner = () => ({ todo: [{ name: "old.pdf", kind: "questions" }] });
let r = W.tick({ folder, settle: 30, max: 6 }, planner);
expect("a settled new file triggers a run", r.start, JSON.stringify(r));
fs.writeFileSync(path.join(folder, "fresh.pdf"), "y");
let planned = false;
r = W.tick({ folder, settle: 30, max: 6 }, () => { planned = true; return planner(); });
expect("a file still being copied holds everything back, and the planner is not even asked", !r.start && /fresh\.pdf/.test(r.why) && !planned, JSON.stringify(r));
fs.unlinkSync(path.join(folder, "fresh.pdf"));

// several source folders: one queue, best first, a copy in both counted once, a missing folder left out
{ const two = path.join(tmp, "src2"); fs.mkdirSync(two);
  const o = W.parse([], { folder: [folder, two, path.join(tmp, "gone")] });
  const rows = { [folder]: [{ name: "a.pdf", file: path.join(folder, "a.pdf"), sha256: "1", score: 1 }, { name: "b.pdf", sha256: "2", score: 5 }],
    [two]: [{ name: "c.pdf", sha256: "3", score: 3 }, { name: "b2.pdf", sha256: "2", score: 5 }] };
  expect("a list of folders makes one queue", W.foldersOf(o).length === 2 && o.folder === folder && W.planAll(o, d => ({ todo: rows[d] })).map(t => t.name).join() === "b.pdf,c.pdf,a.pdf");
  expect("--folder replaces the list for that start", W.foldersOf(W.parse(["--folder", two], { folder: [folder, two] })).join() === two);
  fs.writeFileSync(path.join(two, "wet.pdf"), "z");
  expect("a file still being copied in any folder holds the queue", !W.tick(Object.assign({}, o, { settle: 30, max: 6 }), () => ({ todo: [] })).start && /wet\.pdf/.test(W.tick(Object.assign({}, o, { settle: 30, max: 6 }), () => ({ todo: [] })).why)); }

// lock: a live pid blocks, a dead one is cleared
fs.mkdirSync(process.env.INTAKE_DIR, { recursive: true });
const lockFile = path.join(process.env.INTAKE_DIR, "run.lock");
fs.writeFileSync(lockFile, JSON.stringify({ pid: process.pid, started: now }));
r = W.tick({ folder, settle: 30, max: 6 }, planner);
expect("a live run's lock blocks a second run", !r.start && /already active/.test(r.why));
fs.writeFileSync(lockFile, JSON.stringify({ pid: 2147483646, started: now }));
r = W.tick({ folder, settle: 30, max: 6 }, planner);
expect("a dead run's lock is cleared and work starts", r.start && !fs.existsSync(lockFile), JSON.stringify(r));

// start() refuses, without spending a run, when the pre-check fails, and leaves the owner a note with the three choices
let refusedCode = "unset";
const refused = W.start({ folder, agent: "codex", preflight: () => ({ ok: false, why: "Codex's sandbox backend is disabled" }) }, c2 => { refusedCode = c2; });
const notesFile = path.join(process.env.INTAKE_DIR, "watch-notes.md");
const notes = fs.existsSync(notesFile) ? fs.readFileSync(notesFile, "utf8") : "";
expect("a failed pre-check starts nothing and creates no run log", refused === null && refusedCode === null && !fs.existsSync(path.join(process.env.INTAKE_DIR, "runs")));
expect("the owner's note explains the choices (sandbox, danger-full-access, claude)", /Codex cannot write/.test(notes) && /danger-full-access/.test(notes) && /"agent": "claude"/.test(notes), notes.slice(0, 200));
W.start({ folder, agent: "codex", preflight: () => ({ ok: false, why: "Codex's sandbox backend is disabled" }) }, () => {});
expect("the note is written once, not on every poll", (fs.readFileSync(notesFile, "utf8").match(/Codex cannot write/g) || []).length === 1);

// a fake publisher: a prepared worktree that is just a temporary folder, and a record of what was published
const fakeWt = path.join(tmp, "wt"); fs.mkdirSync(path.join(fakeWt, "tools"), { recursive: true });
fs.writeFileSync(path.join(fakeWt, "tools", "intake-run.md"), "# brief copy in the worktree");
const addMarker = path.join(tmp, "add-ran.json");
fs.writeFileSync(path.join(fakeWt, "tools", "intake.js"), "require('fs').writeFileSync(" + JSON.stringify(addMarker) + ", JSON.stringify({ args: process.argv.slice(2), dir: process.env.INTAKE_DIR }))");
const calls = [];
/* A fake agy, for a task routed to gemini: it saves a batch, then meets its quota, then falls over at once. */
function geminiRuns(done) {
  const gid = "abababababab", gdir = path.join(process.env.INTAKE_DIR, gid), agy = path.join(tmp, "fake-agy.js"), D = process.env.INTAKE_DIR;
  fs.mkdirSync(gdir, { recursive: true }); fs.writeFileSync(path.join(gdir, "questions.json"), "{}");
  fs.writeFileSync(agy, "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const m=JSON.parse(s),how=require('fs').readFileSync(process.env.INTAKE_DIR+'/agy-how','utf8');" +
    "if(how==='crash')process.exit(3);if(how==='quota'){console.log(JSON.stringify({event:'result',result:{status:'ERROR',error:'quota reached. Resets in 2h',usage:{}}}));process.exit(1);}" +
    "if(/^# Unattended intake run/.test(m.message.content))require('fs').writeFileSync(process.env.INTAKE_DIR+'/" + gid + "/questions.json','{\"n\":1}');console.log(JSON.stringify({event:'result',result:{status:'SUCCESS',response:'ok',usage:{}}}));});");
  process.env.INTAKE_AGY_JS = agy;
  for (const f of ["paused.json", "paused-gemini.json"]) { try { fs.unlinkSync(path.join(D, f)); } catch (e) { /* none */ } }
  const p = { name: "g.pdf", kind: "questions", sha256: gid + "0".repeat(52) }, act = { kind: "model", task: "transcribe", picks: [p] };
  const go = (how, publish, cb) => { fs.rmSync(path.join(D, "results", "20261122-000000.json"), { force: true }); fs.rmSync(path.join(D, "runs", "20261122-000000.log"), { force: true }); fs.writeFileSync(path.join(D, "agy-how"), how); W.start({ folder, agent: "claude", model: "sonnet", taskEngines: { transcribe: { agent: "gemini" } }, publisher: Object.assign({}, fakePublisher, { publish }) }, cb, p, act); };
  go("work", (prep, rf, merge) => ({ outcome: "progress", done: 1, total: 2, note: "batch saved, merge " + merge }), (c1, r1) => {
    expect("a task routed to gemini runs agy with the brief, never merges, and records who wrote", r1.outcome === "progress" && /merge false/.test(r1.note) && fs.readFileSync(path.join(gdir, "engines.json"), "utf8") === '["gemini"]\n', JSON.stringify(r1));
    go("quota", () => { throw new Error("must not publish"); }, (c2, r2) => {
      const g = W.pausedState(Date.now(), "gemini");
      expect("gemini out of quota pauses gemini alone, until the time it gives, and says who takes over", r2.outcome === "usage-limit" && g && Math.abs(g.until - Date.now() - 7200e3) < 60e3 && W.pausedState(Date.now()) === null && /its tasks go to claude/.test(r2.note), JSON.stringify([r2, g]));
      fs.unlinkSync(path.join(D, "paused-gemini.json"));
      go("crash", () => ({ outcome: "rejected", note: "no readable result file" }), () => {
        expect("a gemini that falls over at once is left out for an hour, and the watcher goes on with the default engine", !!W.pausedState(Date.now(), "gemini") && W.pausedState(Date.now()) === null);
        delete process.env.INTAKE_AGY_JS; done();
      });
    });
  });
}
const fakePublisher = {
  prepare: () => { calls.push("prepare"); return { stamp: "20261122-000000", branch: "content/intake-test", wt: fakeWt }; },
  publish: (prep, resultFile, merge) => { calls.push("publish:" + merge + ":" + path.basename(resultFile)); return { outcome: "left-open", pr: "https://github.com/o/r/pull/1", note: "CI green; merging is off" }; },
  cleanup: (root, prep, keep, sh, keepTree) => { calls.push("cleanup:" + keep + (keepTree ? ":tree" : "")); },
  hasChanges: () => false,
};
expect("a failing worktree preparation starts nothing and leaves a note",
  W.start({ folder, agent: "codex", preflight: () => ({ ok: true }), publisher: { prepare: () => { throw new Error("git fetch failed: offline"); } } }) === null &&
  /Preparing a run failed/.test(fs.readFileSync(notesFile, "utf8")));

// start(): a fake agent proves it runs in the prepared worktree with the folder, the brief, INTAKE_DIR and INTAKE_RESULT,
// and that the watcher then publishes and cleans up
const marker = path.join(tmp, "agent-ran.json");
const fake = "\"" + process.execPath.replace(/\\/g, "/") + "\" -e \"require('fs').writeFileSync(process.argv[1], JSON.stringify({folder: process.env.INTAKE_FOLDER, brief: require('fs').existsSync(process.env.INTAKE_PROMPT_FILE), dir: process.env.INTAKE_DIR, result: process.env.INTAKE_RESULT, pick: process.env.INTAKE_PICK, pickId: process.env.INTAKE_PICK_ID, pickKind: process.env.INTAKE_PICK_KIND, cwd: process.cwd()}))\" \"" + marker.replace(/\\/g, "/") + "\"";
// moveToDone: into <folder>/Done, and a name clash gets a " (2)" suffix instead of overwriting
const mvDir = path.join(tmp, "mv"); fs.mkdirSync(mvDir);
fs.writeFileSync(path.join(mvDir, "a.pdf"), "1");
const mv1 = W.moveToDone(mvDir, path.join(mvDir, "a.pdf"), "Done");
fs.writeFileSync(path.join(mvDir, "a.pdf"), "2");
const mv2 = W.moveToDone(mvDir, path.join(mvDir, "a.pdf"), "Done");
expect("a finished file moves into the Done subfolder", mv1 === path.join(mvDir, "Done", "a.pdf") && !fs.existsSync(path.join(mvDir, "a.pdf")), mv1);
expect("a second file of the same name is kept as \"a (2).pdf\", not overwritten", mv2 === path.join(mvDir, "Done", "a (2).pdf") && fs.readFileSync(mv1, "utf8") === "1", mv2);

const pickFile = path.join(folder, "picked.pdf"); fs.writeFileSync(pickFile, "%PDF");
const pick = { file: pickFile, kind: "questions", sha256: "abcdef0123456789" + "0".repeat(48) };
W.start({ folder, agent: "none", command: fake, publisher: fakePublisher }, (code, res) => {
  let m = {}; try { m = JSON.parse(fs.readFileSync(marker, "utf8")); } catch (e) { /* missing */ }
  expect("the run exited cleanly", code === 0, code);
  const added = (() => { try { return JSON.parse(fs.readFileSync(addMarker, "utf8")); } catch (e) { return null; } })();
  expect("a new document is registered by the watcher before the agent starts, with the worktree's intake.js",
    added && added.args[0] === "add" && added.args[1] === pickFile && added.args[3] === "questions" && path.resolve(added.dir) === path.resolve(process.env.INTAKE_DIR), JSON.stringify(added));
  try { fs.unlinkSync(addMarker); } catch (e) { /* none */ }
  expect("the agent received the source folder and a readable brief", m.folder === folder && m.brief === true, JSON.stringify(m));
  expect("the agent runs inside the prepared worktree", path.resolve(m.cwd || "") === path.resolve(fakeWt), m.cwd);
  expect("the agent is told the shared intake folder and where to write its result", path.resolve(m.dir || "") === path.resolve(process.env.INTAKE_DIR) && /results[\\/]20261122-000000\.json$/.test(m.result || ""), JSON.stringify(m));
  expect("after the agent, the watcher prepares, publishes (merging on for a custom engine) and cleans up, keeping nothing once pushed",
    JSON.stringify(calls) === JSON.stringify(["prepare", "publish:true:20261122-000000.json", "cleanup:false"]), JSON.stringify(calls));
  expect("the outcome is reported to the caller and noted for the owner", res && res.outcome === "left-open" && /Run 20261122-000000: left-open/.test(fs.readFileSync(notesFile, "utf8")));
  expect("the lock is removed when the run ends", !fs.existsSync(lockFile));
  expect("the agent is handed the watcher's pick (file, kind, workspace id), so it need not rescan the folder",
    m.pick === pickFile && m.pickKind === "questions" && m.pickId === "abcdef012345", JSON.stringify(m));
  expect("once its PR exists, the picked PDF is moved into <folder>/Done",
    !fs.existsSync(pickFile) && fs.existsSync(path.join(folder, "Done", "picked.pdf")) && res.movedTo === path.join(folder, "Done", "picked.pdf"), JSON.stringify(res));
  fs.rmSync(path.join(folder, "Done"), { recursive: true, force: true });
  const runs = fs.readdirSync(path.join(process.env.INTAKE_DIR, "runs"));
  expect("the run has its own log file", runs.length === 1 && /\.log$/.test(runs[0]), runs.join(","));
  // the publication limit counts today's lines in published.log (the run above published once)
  const pubLog = path.join(process.env.INTAKE_DIR, "published.log");
  expect("a pushed run is recorded in published.log", W.publishedToday(Date.now()) === 1, fs.existsSync(pubLog) ? fs.readFileSync(pubLog, "utf8") : "missing");
  for (let k = 0; k < 5; k++) fs.appendFileSync(pubLog, new Date().toISOString() + "  merged  https://github.com/o/r/pull/" + k + "\n");
  fs.appendFileSync(pubLog, "2001-01-01T00:00:00.000Z  merged  old\n");
  r = W.tick({ folder, settle: 30, max: 6 }, planner);
  expect("after the day's publication limit no further run starts (older days do not count)", !r.start && /daily limit of 6 published PRs/.test(r.why), JSON.stringify(r));
  fs.unlinkSync(pubLog);
  // the agent-run cap counts today's run logs, named <yyyymmdd>-<hhmmss>.log
  const ymd = new Date().toISOString().slice(0, 10).replace(/-/g, "");
  for (let k = 0; k < 3; k++) fs.writeFileSync(path.join(process.env.INTAKE_DIR, "runs", ymd + "-00000" + k + ".log"), "");
  expect("agent runs today are counted from the run log names", W.agentRunsToday(Date.now()) >= 3);
  r = W.tick({ folder, settle: 30, max: 6, maxRuns: 3 }, planner);
  expect("after the daily cap of agent runs no further run starts", !r.start && /daily cap of 3 agent runs/.test(r.why), JSON.stringify(r));
  // the bundle of assessed sources: published as one PR when nothing else is left, when full, or when old
  const base = { unsettled: [], locked: false, today: 0, max: 6, runs: 0, maxRuns: 30, paused: null, now: 1e12 };
  const fresh = { count: 2, oldest: 1e12 - 1000 };
  expect("a bundle waits while documents remain", W.decide(Object.assign({}, base, { todo: t1, bundle: fresh })).bundle !== true);
  expect("with nothing left to process the bundle is published", W.decide(Object.assign({}, base, { todo: [], bundle: fresh })).bundle === true);
  expect("a full bundle is published even while documents remain", W.decide(Object.assign({}, base, { todo: t1, bundle: { count: 8, oldest: 1e12 } })).bundle === true);
  expect("a bundle older than 12 hours is published", W.decide(Object.assign({}, base, { todo: t1, bundle: { count: 1, oldest: 1e12 - 13 * 3600e3 } })).bundle === true);
  expect("the agent-run cap and an engine's usage-limit pause do not hold the bundle, which uses no AI",
    W.decide(Object.assign({}, base, { todo: [], bundle: fresh, runs: 99, maxRuns: 3, paused: { until: 2e12, engine: "claude" } })).bundle === true);
  expect("a pause after failures and the publication cap do hold it",
    W.decide(Object.assign({}, base, { todo: [], bundle: fresh, paused: { until: 2e12, reason: "failures", streak: 2 } })).start === false &&
    W.decide(Object.assign({}, base, { todo: [], bundle: fresh, today: 6 })).start === false);
  expect("an empty bundle changes nothing", /nothing to process/.test(W.decide(Object.assign({}, base, { todo: [], bundle: { count: 0 } })).why));
  let flushed = 0, started = 0;
  const bdir = path.join(process.env.INTAKE_DIR, "bundle"); fs.mkdirSync(bdir, { recursive: true }); fs.writeFileSync(path.join(bdir, "0123456789ab.json"), "{}");
  expect("bundleState counts the held entries", W.bundleState().count === 1);
  W.makeChecker({ folder, settle: 30, max: 99, maxRuns: 99, once: true }, () => ({ todo: [] }), () => { started++; }, fn => fn(), (o, cb) => { flushed++; cb(0, { outcome: "left-open" }); })("test");
  expect("the checker publishes a due bundle instead of starting an agent", flushed === 1 && started === 0, JSON.stringify({ flushed, started }));
  fs.rmSync(bdir, { recursive: true, force: true });
  expect("publish is told to bundle, and to wait for CI only when it merges",
    W.publishOpts({ agent: "claude", merge: false }).ciWait === false && /bundle$/.test(W.publishOpts({ agent: "claude", merge: false }).bundleDir) &&
    W.publishOpts({ agent: "claude", merge: true }).ciWait === true && W.publishOpts({ agent: "claude", merge: false, bundle: false }).bundleDir === null);
  // code before the model: a step that needs no model runs whatever the run cap or the engine's limit say
  const codeAct = { kind: "code", task: "finish", pick: { name: "c.pdf", kind: "learning" } };
  const capped = Object.assign({}, base, { todo: t1, runs: 30, maxRuns: 30, paused: { until: 2e12, engine: "claude" }, action: codeAct });
  expect("a code step starts while the model is capped and paused", W.decide(capped).start === true && W.decide(capped).code === true && /finish c\.pdf \(code, no model\)/.test(W.decide(capped).why));
  expect("a build waits for the publication cap, since it opens a PR",
    W.decide(Object.assign({}, capped, { today: 6, action: { kind: "code", task: "build", pick: { name: "q.pdf" } } })).start === false);
  expect("the model's task and its pack are in the reason given",
    /task skim, with 2 more document\(s\) in the same run/.test(W.decide(Object.assign({}, base, { todo: t1, action: { kind: "model", task: "skim", pick: t1[0], picks: [t1[0], t1[0], t1[0]] } })).why));
  let coded = null;
  W.makeChecker({ folder, settle: 30, max: 99, maxRuns: 99, once: true, actors: todo => todo.map(p => ({ pick: p, actor: { who: "code", task: "finish" } })) }, () => ({ todo: [{ name: "old.pdf", kind: "learning", sha256: "c".repeat(64) }] }),
    () => { coded = "agent"; }, fn => fn(), null, (o, act, cb) => { if (!coded) { coded = act.task + ":" + act.pick.name; cb(); } })("test");
  expect("the checker hands a code step to code, not to an agent", coded === "finish:old.pdf", coded);
  // runCode: finish straight into the bundle and move the PDF; register a new document; build and publish with no agent
  const finPdf = path.join(folder, "fin.pdf"); fs.writeFileSync(finPdf, "%PDF");
  let finished = null;
  W.runCode({ folder, intake: { loadSeed: () => ({}), finish: (id, S, dir) => { finished = [id, dir]; } } }, { kind: "code", task: "finish", pick: { name: "fin.pdf", kind: "learning", sha256: "f1".repeat(32) } });
  expect("finish runs in the watcher, into the bundle, and the PDF moves to Done", finished && finished[0] === "f1f1f1f1f1f1" && /bundle$/.test(finished[1]) && !fs.existsSync(finPdf) && fs.existsSync(path.join(folder, "Done", "fin.pdf")), JSON.stringify(finished));
  let ran = null;
  W.runCode({ folder, run: (cmd, args) => { ran = args; return { status: 0 }; } }, { kind: "code", task: "register", pick: { name: "new.pdf", kind: "questions", sha256: "a1".repeat(32) } });
  expect("register runs intake.js add on the PDF with its kind", ran && /intake\.js$/.test(ran[0]) && ran[1] === "add" && /new\.pdf$/.test(ran[2]) && ran[4] === "questions", JSON.stringify(ran));
  W.runCode({ folder, run: () => ({ status: 2, stderr: "pdfinfo failed" }) }, { kind: "code", task: "register", pick: { name: "bad.pdf", kind: "questions", sha256: "b2".repeat(32) } });
  W.runCode({ folder, run: () => ({ status: 2, stderr: "pdfinfo failed" }) }, { kind: "code", task: "register", pick: { name: "bad.pdf", kind: "questions", sha256: "b2".repeat(32) } });
  const docsNow = JSON.parse(fs.readFileSync(path.join(process.env.INTAKE_DIR, "docs.json"), "utf8"));
  expect("a document that fails to register twice is set aside, with a note", !!docsNow.b2b2b2b2b2b2.parked && /Set aside: bad\.pdf/.test(fs.readFileSync(notesFile, "utf8")), JSON.stringify(docsNow));
  const qPdf = path.join(folder, "q.pdf"); fs.writeFileSync(qPdf, "%PDF");
  const bcalls = [];
  const buildPub = { prepare: () => ({ stamp: "20261129-000001", branch: "content/intake-b", wt: fakeWt }), publish: (prep, rf) => { bcalls.push("publish:" + path.basename(rf)); return { outcome: "left-open", pr: "https://github.com/o/r/pull/9", note: "PR opened" }; },
    cleanup: () => bcalls.push("cleanup"), hasChanges: () => false };
  W.runCode({ folder, publisher: buildPub, run: (cmd, args) => { bcalls.push(args[1] + " " + args[2]); return { status: 0 }; } }, { kind: "code", task: "build", pick: { name: "q.pdf", kind: "questions", sha256: "c3".repeat(32) } });
  expect("build runs autobuild in a fresh worktree, then publishes and cleans up like any run, and the PDF moves",
    JSON.stringify(bcalls) === JSON.stringify(["autobuild c3c3c3c3c3c3", "publish:20261129-000001.json", "cleanup"]) && !fs.existsSync(qPdf), JSON.stringify(bcalls));
  fs.rmSync(path.join(folder, "Done"), { recursive: true, force: true });
  // batches: a "progress" result starts the next batch at once, even with --once, up to maxBatches in a row
  const starts = []; const scheduled = [];
  const outcomes = [{ outcome: "progress", done: 15, total: 50 }, { outcome: "progress", done: 30, total: 50 }, { outcome: "left-open", pr: "u" }];
  const chk = W.makeChecker({ folder, settle: 30, max: 99, maxRuns: 99, once: true, maxBatches: 8 }, planner,
    (o, cb) => { starts.push(1); cb(0, outcomes[starts.length - 1]); }, (fn, ms) => { scheduled.push(ms); fn(); });
  for (const f2 of fs.readdirSync(path.join(process.env.INTAKE_DIR, "runs"))) fs.unlinkSync(path.join(process.env.INTAKE_DIR, "runs", f2));
  chk("test");
  expect("with --once, two progress batches are followed by the final run, and then it stops", starts.length === 3 && scheduled.length === 2, JSON.stringify({ starts: starts.length, scheduled }));
  const starts2 = [];
  const chk2 = W.makeChecker({ folder, settle: 30, max: 99, maxRuns: 99, once: true, maxBatches: 2 }, planner,
    (o, cb) => { starts2.push(1); cb(0, { outcome: "progress", done: starts2.length, total: 50 }); }, (fn) => fn());
  chk2("test");
  expect("batches in a row stop at maxBatches", starts2.length === 2, starts2.length);
  let handed = null;
  W.makeChecker({ folder, settle: 30, max: 99, maxRuns: 99, once: true, maxBatches: 1 }, planner,
    (o, cb, p) => { handed = p; cb(0, { outcome: "nothing" }); }, (fn) => fn())("test");
  expect("the checker hands the planner's first pick to the run", handed && handed.name === "old.pdf", JSON.stringify(handed));
  // a stand-in Codex launcher: proves the brief arrives on stdin and the sandbox arguments arrive intact
  const got = path.join(tmp, "codex-got.json");
  const stub = path.join(tmp, "codex-stub.js");
  fs.writeFileSync(stub, "let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{require('fs').writeFileSync(" + JSON.stringify(got) +
    ",JSON.stringify({args:process.argv.slice(2),brief:s.slice(0,40)}))})");
  process.env.INTAKE_CODEX_JS = stub;
  for (const f of fs.readdirSync(path.join(process.env.INTAKE_DIR, "runs"))) fs.unlinkSync(path.join(process.env.INTAKE_DIR, "runs", f));
  calls.length = 0;
  W.start({ folder, agent: "codex", preflight: () => ({ ok: true }), publisher: fakePublisher }, code2 => {
    let g = {}; try { g = JSON.parse(fs.readFileSync(got, "utf8")); } catch (e) { /* missing */ }
    const a = g.args || [];
    expect("the codex run exited cleanly", code2 === 0, code2);
    expect("the brief reached codex on stdin", /^# Unattended intake run/.test(g.brief || ""), JSON.stringify(g));
    expect("codex got exec, the sandbox flags, the source folder and '-'", a[0] === "exec" && a.includes("--add-dir") && a.includes(folder) && a.slice(-1)[0] === "-", JSON.stringify(a));
    expect("codex works in the prepared worktree and may also write the shared intake folder", a[a.indexOf("-C") + 1] === fakeWt && a.includes(process.env.INTAKE_DIR), JSON.stringify(a));
    expect("a codex run is published with merging off by default", calls[1] === "publish:false:20261122-000000.json", JSON.stringify(calls));
    // a branch that reached GitHub but whose PR could not be opened still moves its file, so it is not started again
    const pick2 = path.join(folder, "pushed.pdf"); fs.writeFileSync(pick2, "%PDF");
    for (const f of fs.readdirSync(path.join(process.env.INTAKE_DIR, "runs"))) fs.unlinkSync(path.join(process.env.INTAKE_DIR, "runs", f));
    const prFails = Object.assign({}, fakePublisher, { publish: () => ({ outcome: "pr-failed", note: "gh auth login" }) });
    W.start({ folder, agent: "codex", preflight: () => ({ ok: true }), publisher: prFails }, (code3, res3) => {
      expect("a pushed run whose PR failed still moves its PDF into Done", res3.outcome === "pr-failed" && !fs.existsSync(pick2) && fs.existsSync(path.join(folder, "Done", "pushed.pdf")), JSON.stringify(res3));
      // the engine's usage limit: no publish, no retry storm, a pause until the time it gives, one note
      const limitedPdf = path.join(folder, "limited.pdf"); fs.writeFileSync(limitedPdf, "%PDF");
      const limitCmd = "\"" + process.execPath.replace(/\\/g, "/") + "\" -e \"console.log('ERROR: You have hit your usage limit. Upgrade to continue, or try again at Dec 21st, 2099 11:04 PM.')\"";
      calls.length = 0;
      W.start({ folder, agent: "none", command: limitCmd, publisher: fakePublisher }, (code4, res4) => {
        const pz = (() => { try { return JSON.parse(fs.readFileSync(path.join(process.env.INTAKE_DIR, "paused.json"), "utf8")); } catch (e) { return null; } })();
        expect("a run that hits the engine's usage limit is not published and pauses the watcher until the time given",
          res4.outcome === "usage-limit" && !calls.some(c => c.startsWith("publish")) && pz && new Date(pz.until).getFullYear() === 2099 && fs.existsSync(limitedPdf), JSON.stringify(res4) + JSON.stringify(calls));
        const paused = W.pausedState(Date.now());
        expect("while paused, no run starts, and the reason says until when",
          paused && /paused: the engine's usage limit until 2099-12-2/.test(W.decide({ todo: t1, unsettled: [], locked: false, today: 0, max: 6, paused }).why));
        expect("the pause is noted once for the owner", /## Paused until 2099-12-2\d: the engine's usage limit/.test(fs.readFileSync(notesFile, "utf8")));
        fs.writeFileSync(path.join(process.env.INTAKE_DIR, "paused.json"), JSON.stringify({ until: Date.now() - 1 }));
        expect("an expired pause clears itself", W.pausedState(Date.now()) === null && !fs.existsSync(path.join(process.env.INTAKE_DIR, "paused.json")));
        expect("a limit message without a time pauses for an hour", Math.abs(W.usageLimit("insufficient_quota", 0).until - 3600 * 1000) < 1);
        // the daily cap counts only runs that cost something; failures in a row back off instead of retrying every minute
        const outLog = path.join(process.env.INTAKE_DIR, "outcomes.log"), runsDir = path.join(process.env.INTAKE_DIR, "runs");
        expect("a usage-limit run and a run that failed within two minutes are free; a long failure and a published run are not",
          W.isFree("usage-limit", 900) && W.isFree("rejected", 30) && !W.isFree("rejected", 600) && !W.isFree("left-open", 10) && !W.isFree("progress", 5));
        for (const f of fs.readdirSync(runsDir)) fs.unlinkSync(path.join(runsDir, f));
        try { fs.unlinkSync(outLog); } catch (e) { /* none */ }
        const day = new Date().toISOString().slice(0, 10).replace(/-/g, "");
        ["-100000", "-100100", "-100200", "-100300"].forEach(s => fs.writeFileSync(path.join(runsDir, day + s + ".log"), ""));
        W.recordOutcome(Date.now(), day + "-100000", "left-open", 400);
        W.recordOutcome(Date.now(), day + "-100100", "usage-limit", 5);
        W.recordOutcome(Date.now(), day + "-100200", "rejected", 20);
        expect("today's cap counts the published run and the run still going, not the free ones", W.agentRunsToday(Date.now()) === 2, W.agentRunsToday(Date.now()));
        expect("one failure is not a streak; a usage limit neither breaks nor extends one", W.failStreak() === 1);
        W.recordOutcome(Date.now(), day + "-100300", "stopped", 300);
        expect("two failures in a row are a streak of two", W.failStreak() === 2);
        W.recordOutcome(Date.now(), day + "-100400", "progress", 300);
        expect("a run that does not fail ends the streak", W.failStreak() === 0);
        expect("the pause is an hour after two failures, then doubles, up to 12 hours",
          W.failurePause(1, 0) === null && W.failurePause(2, 0) === 3600e3 && W.failurePause(3, 0) === 7200e3 && W.failurePause(9, 0) === 12 * 3600e3);
        try { fs.unlinkSync(outLog); } catch (e) { /* none */ }
        try { fs.unlinkSync(path.join(process.env.INTAKE_DIR, "paused.json")); } catch (e) { /* none */ }
        const rejects = Object.assign({}, fakePublisher, { publish: () => ({ outcome: "rejected", note: "no readable result file" }) });
        const failCmd = "\"" + process.execPath.replace(/\\/g, "/") + "\" -e \"process.exit(1)\"";
        W.start({ folder, agent: "none", command: failCmd, publisher: rejects }, () => {
          expect("one failed run does not pause the watcher", W.pausedState(Date.now()) === null);
          W.start({ folder, agent: "none", command: failCmd, publisher: rejects }, () => {
            const p2 = W.pausedState(Date.now());
            expect("a second failed run in a row pauses the watcher for an hour", p2 && p2.reason === "failures" && p2.streak === 2 && Math.abs(p2.until - Date.now() - 3600e3) < 60e3, JSON.stringify(p2));
            expect("while paused after failures, the reason says so", /paused: 2 runs failed in a row until /.test(W.decide({ todo: t1, unsettled: [], locked: false, today: 0, max: 6, paused: p2 }).why));
            expect("the owner gets one note about the failures", /## Paused: 2 runs failed in a row/.test(fs.readFileSync(notesFile, "utf8")));
            expect("both quick failures are left out of the day's cap", /free\n[^\n]*free\n$/.test(fs.readFileSync(outLog, "utf8")), fs.readFileSync(outLog, "utf8"));
            // a run that saved a batch but wrote no result file is progress, not "rejected"
            try { fs.unlinkSync(path.join(process.env.INTAKE_DIR, "paused.json")); } catch (e) { /* none */ }
            const sid = "d4d4d4d4d4d4", sdir = path.join(process.env.INTAKE_DIR, sid); fs.mkdirSync(sdir, { recursive: true });
            fs.writeFileSync(path.join(sdir, "concepts.json"), "{\"items\":[]}");
            const saveCmd = "\"" + process.execPath.replace(/\\/g, "/") + "\" -e \"require('fs').writeFileSync(process.argv[1], '{\\\"items\\\":[1]}')\" \"" + path.join(sdir, "concepts.json").replace(/\\/g, "/") + "\"";
            let seen = null;
            const peek = Object.assign({}, fakePublisher, { publish: (prep, rf) => { seen = JSON.parse(fs.readFileSync(rf, "utf8")); return { outcome: "progress", done: 1, total: 2, note: "batch saved" }; } });
            W.start({ folder, agent: "none", command: saveCmd, publisher: peek }, (c6, res6) => {
              expect("a run that saved a batch and wrote no result is published as progress", seen && seen.status === "progress" && res6.outcome === "progress", JSON.stringify(seen));
              const dd = JSON.parse(fs.readFileSync(path.join(process.env.INTAKE_DIR, "docs.json"), "utf8"))[sid];
              expect("and counts as moving the document on", dd && dd.stalls === 0 && dd.runs === 1, JSON.stringify(dd));
              const idle = "\"" + process.execPath.replace(/\\/g, "/") + "\" -e \"0\"";
              const stopP = Object.assign({}, fakePublisher, { publish: () => ({ outcome: "stopped", note: "the agent stopped: no answers" }) });
              W.start({ folder, agent: "none", command: idle, publisher: stopP }, () => {
                W.start({ folder, agent: "none", command: idle, publisher: stopP }, () => {
                  const d2 = JSON.parse(fs.readFileSync(path.join(process.env.INTAKE_DIR, "docs.json"), "utf8"))[sid];
                  expect("two runs that leave the document as it was set it aside, with a note, and do not pause the others",
                    d2 && !!d2.parked && /Set aside: /.test(fs.readFileSync(notesFile, "utf8")) && !(W.pausedState(Date.now()) || {}).reason, JSON.stringify(d2));
                  geminiRuns(() => {
                    fs.rmSync(tmp, { recursive: true, force: true });
                    console.log((total - failed) + "/" + total + " intake-watch checks passed");
                    process.exit(failed ? 1 : 0);
                  });
                }, { name: "s.pdf", kind: "learning", sha256: sid + "0".repeat(52) }, { kind: "model", task: "skim", picks: [{ name: "s.pdf", sha256: sid + "0".repeat(52) }] });
              }, { name: "s.pdf", kind: "learning", sha256: sid + "0".repeat(52) }, { kind: "model", task: "skim", picks: [{ name: "s.pdf", sha256: sid + "0".repeat(52) }] });
            }, { name: "s.pdf", kind: "learning", sha256: sid + "0".repeat(52) }, { kind: "model", task: "skim", picks: [{ name: "s.pdf", sha256: sid + "0".repeat(52) }] });
            return;
            fs.rmSync(tmp, { recursive: true, force: true });
            console.log((total - failed) + "/" + total + " intake-watch checks passed");
            process.exit(failed ? 1 : 0);
          });
        });
      }, { file: limitedPdf, kind: "questions", sha256: "e".repeat(64) });
    }, { file: pick2, kind: "questions", sha256: "f".repeat(64) });
  });
}, pick);
