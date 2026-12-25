#!/usr/bin/env node
/* Tests several intake runs at once: which documents get a lane, the locks between processes, jobs in their own process,
 * a finished run's worktree used again (with a real git in a throwaway repository), and splitting a PDF's pages.
 *   node tests/intake-parallel.test.js */
const fs = require("fs"), os = require("os"), path = require("path"), { spawn, spawnSync } = require("child_process");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "intake-parallel-"));
const DIR = process.env.INTAKE_DIR = path.join(tmp, "state"); fs.mkdirSync(DIR);
const W = require("../tools/intake-watch.js"), F = require("../tools/intake-flow.js"), P = require("../tools/intake-publish.js"), PG = require("../tools/intake-pages.js"), I = require("../tools/intake.js");
const LOCKJS = path.join(__dirname, "..", "tools", "intake-lock.js"), { withLock } = require(LOCKJS);
W.setNotifier(null);
let failed = 0, total = 0;
const expect = (name, ok, detail) => { total++; if (!ok) { failed++; console.log("FAIL " + name + (detail ? "  — " + String(detail).slice(0, 400) : "")); } else console.log("ok   " + name); };

/* ---- which documents get a lane */
const pick = (k, kind) => ({ name: k + ".pdf", kind: kind || "questions", sha256: String(k).repeat(12).slice(0, 12) + "0".repeat(52) });
const m = (task, x) => Object.assign({ who: "model", task, done: 0, total: 9, remaining: 1000 }, x);
const lane = (rows, o) => W.lanes(Object.assign({ max: 9, maxRuns: 30, parallel: 3, freeMemory: () => 8e9, bundle: false, actors: t => t.map(p => ({ pick: p, actor: rows.find(r => r[0] === p)[1] })) }, o && o.opts),
  { now: Date.now(), unsettled: [], locked: false, act: (o && o.act) || [], todo: rows.map(r => r[0]) });
const names = r => r.jobs.map(j => (j.code ? "code " : "") + j.action.task + " " + j.action.pick.name);
const T = k => [pick(k), m("transcribe")];
expect("three documents run at once, the fourth waits", names(lane([T("a"), T("b"), T("c"), T("d")])).join() === "transcribe a.pdf,transcribe b.pdf,transcribe c.pdf");
expect("parallel 1 is one run at a time", names(lane([T("a"), T("b")], { opts: { parallel: 1 } })).join() === "transcribe a.pdf");
expect("a new document is registered beside the model runs", names(lane([[pick("n"), null], T("a"), T("b")])).join() === "code register n.pdf,transcribe a.pdf,transcribe b.pdf");
const at = (ids, x) => Object.assign({ kind: "model", ids: ids.map(k => F.idOf(pick(k))), lessons: [], log: "x", started: Date.now() }, x);
expect("a document at work is not started again, and only free lanes are filled", names(lane([T("a"), T("b"), T("c"), T("d")], { act: [at(["a"]), at(["b"])] })).join() === "transcribe c.pdf");
expect("one code step at a time", names(lane([[pick("n"), null], T("a")], { act: [at(["x"], { kind: "code" })] })).join() === "transcribe a.pdf");
const full = lane([T("a"), T("b")], { act: [at(["a"])], opts: { parallel: 1 } });
expect("with every lane taken the reason says so", !full.start && /1 job\(s\) at work/.test(full.why), full.why);
expect("small documents still to skim share one run, and take one lane", (() => { const r = lane([[pick("a", "learning"), m("skim")], [pick("b", "learning"), m("skim")], T("c")]); return names(r).join() === "skim a.pdf,transcribe c.pdf" && r.jobs[0].action.picks.length === 2; })());
expect("the daily cap of model runs holds across lanes", names(lane([T("a"), T("b"), T("c")], { opts: { maxRuns: 2 } })).length === 2);
expect("a run at work without a log yet counts toward the cap", names(lane([T("a"), T("b"), T("c")], { act: [at(["z"], { log: undefined })], opts: { maxRuns: 2 } })).length === 1);
expect("runs at work count toward the cap on published PRs", names(lane([T("a"), T("b"), T("c")], { act: [at(["z"])], opts: { max: 2 } })).length === 1);
expect("short of memory, the first run starts and no second", names(lane([T("a"), T("b")], { opts: { freeMemory: () => 1e8 } })).join() === "transcribe a.pdf");
const E = (k, x) => [pick(k, "learning"), m("edit-lessons", x)];
const seeds = fs.readdirSync(path.join(__dirname, "..", "seed")).filter(f => /^lesson_/.test(f)).slice(0, 2).map(f => JSON.parse(fs.readFileSync(path.join(__dirname, "..", "seed", f), "utf8")).topicId);
expect("edits of different lessons run together; a second edit of the same lesson waits",
  names(lane([E("a", { topics: [seeds[0]] }), E("b", { topics: [seeds[0]] }), E("c", { topics: [seeds[1]] })])).join() === "edit-lessons a.pdf,edit-lessons c.pdf");
expect("an edit whose lesson is unknown runs beside no other edit", names(lane([E("a", { topics: ["no-such-topic"] }), E("b", { topics: [seeds[0]] }), T("c")])).join() === "edit-lessons a.pdf,transcribe c.pdf");
expect("an edit waits for a run at work on that lesson", (() => { const l = F.lessonFiles({ task: "edit-lessons", topics: [seeds[0]] }, F.lessonIndex(path.join(__dirname, ".."))); return l.length === 1 && lane([E("a", { topics: [seeds[0]] })], { act: [at(["z"], { lessons: l })] }).jobs.length === 0; })());
fs.mkdirSync(path.join(DIR, "bundle")); fs.writeFileSync(path.join(DIR, "bundle", "0123456789ab.json"), "{}");
expect("the bundle goes out once nothing is left and nothing is at work", lane([], { opts: { bundle: undefined } }).jobs[0].bundle === true && lane([T("a")], { act: [at(["a"])], opts: { bundle: undefined } }).jobs.length === 0);
fs.writeFileSync(path.join(DIR, "paused.json"), JSON.stringify({ until: Date.now() + 1e6, engine: "claude" }));
expect("a usage-limit pause holds every model run, not the registering", names(lane([[pick("n"), null], T("a"), T("b")])).join() === "code register n.pdf");
fs.unlinkSync(path.join(DIR, "paused.json"));
expect("parallel and the memory floor come from watch.json or the flag", W.parse([], {}).parallel === 3 && W.parse([], { parallel: 2, minFreeMemoryMB: 500 }).minFree === 500 && W.parse(["--parallel", "4"], { parallel: 2 }).parallel === 4);

/* ---- jobs at work, read from locks/ */
const LK = path.join(DIR, "locks"); fs.mkdirSync(LK);
const put = (n, j) => fs.writeFileSync(path.join(LK, n + ".json"), JSON.stringify(j));
put("aa", { kind: "model", ids: ["aa"], pid: 2147483646, agentPid: process.pid, started: Date.now() });
put("bb", { kind: "model", ids: ["bb"], pid: 2147483646, started: Date.now() });
const act = W.activeJobs(Date.now());
expect("a job whose agent still runs keeps its document; a dead job's lock is removed", act.length === 1 && act[0].ids[0] === "aa" && !fs.existsSync(path.join(LK, "bb.json")), JSON.stringify(act));
fs.unlinkSync(path.join(LK, "aa.json"));

/* ---- pages */
expect("neighbouring pages share a process, in ranges of a given size", JSON.stringify(PG.ranges([1, 2, 3, 4, 5, 9, 11, 12], 3)) === "[[1,3],[4,5],[9,9],[11,12]]", JSON.stringify(PG.ranges([1, 2, 3, 4, 5, 9, 11, 12], 3)));
expect("one to four renderers, by processors and memory", PG.workers(12, 8e9) === 4 && PG.workers(4, 8e9) === 2 && PG.workers(12, 6e8) === 2 && PG.workers(12, 1e8) === 1);
expect("the text of all pages is split at the form feeds, or refused if the count is off", JSON.stringify(I.splitPages("a\fb\f\f", 3)) === JSON.stringify(["a\f", "b\f", "\f"]) && I.splitPages("a\fb\f", 3) === null);

/* ---- worktrees, with a real git and a stand-in npm */
const root = path.join(tmp, "repo"), git = (cwd, ...a) => { const r = spawnSync("git", a, { cwd, encoding: "utf8" }); if (r.status !== 0) throw new Error("git " + a.join(" ") + ": " + r.stderr); return r.stdout.trim(); };
fs.mkdirSync(root); git(root, "init", "-q", "-b", "main"); git(root, "config", "user.email", "t@t"); git(root, "config", "user.name", "t");
fs.writeFileSync(path.join(root, "package-lock.json"), "{}"); fs.writeFileSync(path.join(root, ".gitignore"), "node_modules/\n.cache/\n"); fs.writeFileSync(path.join(root, "a.txt"), "1");
git(root, "add", "-A"); git(root, "commit", "-q", "-m", "one"); git(root, "remote", "add", "origin", root.replace(/\\/g, "/")); 
let npm = 0;
const sh = (cmd, args, o) => {
  if (cmd === "npm") { npm++; const nm = path.join(o.cwd, "node_modules"); fs.mkdirSync(nm, { recursive: true }); fs.writeFileSync(path.join(nm, ".package-lock.json"), "{\"x\":1}"); return { code: 0, out: "" }; }
  return P.realSh(cmd, args, o);
};
const when = new Date("2026-12-25T01:02:03Z"), p1 = P.prepare(root, sh, when), p2 = P.prepare(root, sh, when);
expect("two runs prepared in the same second get their own stamp, branch and worktree", p1.stamp === "20261225-010203" && p2.stamp === "20261225-010204" && p1.wt !== p2.wt && npm === 2, JSON.stringify([p1, p2]));
fs.writeFileSync(path.join(p1.wt, "a.txt"), "changed"); fs.writeFileSync(path.join(p1.wt, "scratch.py"), "x"); fs.mkdirSync(path.join(p1.wt, ".cache")); fs.writeFileSync(path.join(p1.wt, ".cache", "old.json"), "x");
P.cleanup(root, p1, false, sh);
fs.writeFileSync(path.join(root, "b.txt"), "2"); git(root, "add", "-A"); git(root, "commit", "-q", "-m", "two");
const p3 = P.prepare(root, sh, new Date("2026-12-25T02:00:00Z"));
expect("a finished run's worktree is used again without npm ci", p3.wt === p1.wt && npm === 2, JSON.stringify(p3));
expect("it is a clean checkout of the newest main on the new branch, with nothing of the earlier run", fs.existsSync(path.join(p3.wt, "b.txt")) && fs.readFileSync(path.join(p3.wt, "a.txt"), "utf8") === "1" &&
  !fs.existsSync(path.join(p3.wt, "scratch.py")) && !fs.existsSync(path.join(p3.wt, ".cache")) && git(p3.wt, "rev-parse", "--abbrev-ref", "HEAD") === p3.branch && git(p3.wt, "rev-parse", "HEAD") === git(root, "rev-parse", "HEAD"));
expect("the earlier branch is gone", !git(root, "branch", "--list", p1.branch));
fs.writeFileSync(path.join(p3.wt, "node_modules", ".package-lock.json"), "{\"x\":2}");
P.cleanup(root, p3, true, sh);
expect("a worktree whose packages were changed is removed, not reused; an unpublished branch is kept", !fs.existsSync(p3.wt) && !!git(root, "branch", "--list", p3.branch));
P.cleanup(root, p2, false, sh);
fs.writeFileSync(path.join(root, "package-lock.json"), "{\"v\":2}"); git(root, "commit", "-q", "-am", "three");
const p4 = P.prepare(root, sh, new Date("2026-12-25T03:00:00Z"));
expect("new packages on main are installed", p4.wt === p2.wt && npm === 3);

/* ---- locks and jobs between real processes */
(async () => {
  const counter = path.join(tmp, "n.txt"), lk = path.join(tmp, "n.lock"); fs.writeFileSync(counter, "0"); fs.writeFileSync(lk, "2147483646");   // left by a dead process
  const code = "const{withLock}=require(process.argv[1]),fs=require('fs');for(let k=0;k<15;k++)withLock(process.argv[2],()=>{const n=+fs.readFileSync(process.argv[3],'utf8');fs.writeFileSync(process.argv[3],String(n+1))})";
  const exits = await Promise.all([1, 2, 3, 4].map(() => new Promise(r => spawn(process.execPath, ["-e", code, LOCKJS, lk, counter], { stdio: "inherit" }).on("close", r))));
  expect("four processes under one lock lose no update, and a dead owner's lock is taken over", exits.every(c => c === 0) && fs.readFileSync(counter, "utf8") === "60" && !fs.existsSync(lk), exits + " " + fs.readFileSync(counter, "utf8"));
  // Many processes meet the same dead owner's lock at the same moment, round after round. Only one may be inside at a time.
  const ROUNDS = 25, PROCS = 8, race = path.join(tmp, "race"); fs.mkdirSync(race);
  for (let r = 0; r < ROUNDS; r++) { fs.writeFileSync(path.join(race, r + ".lock"), "999999999"); fs.writeFileSync(path.join(race, r + ".n"), "0"); }
  const racer = "const{withLock,sleep}=require(process.argv[1]),fs=require('fs'),d=process.argv[2]+'/',t=+process.argv[3];for(let r=0;r<" + ROUNDS + ";r++){while(Date.now()<t+r*250);" +
    "withLock(d+r+'.lock',()=>{const n=+fs.readFileSync(d+r+'.n','utf8');sleep(3);fs.writeFileSync(d+r+'.n',String(n+1))})}";
  const start = String(Date.now() + 1500);
  const raced = await Promise.all(Array.from({ length: PROCS }, () => new Promise(r => spawn(process.execPath, ["-e", racer, LOCKJS, race, start], { stdio: "inherit" }).on("close", r))));
  const short = []; for (let r = 0; r < ROUNDS; r++) { const n = fs.readFileSync(path.join(race, r + ".n"), "utf8"); if (n !== String(PROCS)) short.push(r + ":" + n); }
  expect("processes that find the same dead lock together never hold it together", raced.every(c => c === 0) && !short.length, "rounds that lost updates " + short.join(" "));
  expect("no lock or takeover file is left behind", !fs.readdirSync(race).some(f => /lock/.test(f)), fs.readdirSync(race).filter(f => /lock/.test(f)).join(" "));
  fs.writeFileSync(lk, "999999999"); fs.writeFileSync(lk + ".takeover", "999999998");
  expect("a process that died in the middle of a takeover blocks nobody", withLock(lk, () => "in", { wait: 5000 }) === "in" && !fs.existsSync(lk) && !fs.existsSync(lk + ".takeover"));
  withLock(lk, () => fs.writeFileSync(lk, String(process.ppid)));
  expect("a lock that now belongs to another process is not released", fs.existsSync(lk)); fs.unlinkSync(lk);
  let threw = null; try { withLock(lk, () => { throw new Error("x"); }); } catch (e) { threw = e.message; }
  expect("the lock is released when the step fails", threw === "x" && !fs.existsSync(lk));

  const stub = path.join(tmp, "job.js"); fs.writeFileSync(stub, "const f=require('fs'),j=JSON.parse(f.readFileSync(process.argv[2],'utf8'));setTimeout(()=>f.writeFileSync(j.result,JSON.stringify({code:0,res:{outcome:'progress',lock:JSON.parse(f.readFileSync(j.lock,'utf8'))}})),300)");
  const opts = { spawnJob: (cmd, args, o) => spawn(cmd, [stub, args[2]], o) }, act2 = k => ({ kind: "model", task: "transcribe", pick: pick(k), picks: [pick(k)] });
  const waits = ["a", "b"].map(k => new Promise(r => W.launch(opts, { kind: "model", action: act2(k), lessons: [] }, (c, res) => r(res))));
  expect("jobs hold their documents from the moment they start", W.activeJobs(Date.now()).map(j => j.ids[0]).sort().join() === "aaaaaaaaaaaa,bbbbbbbbbbbb");
  expect("a document already taken is not started twice", W.launch(opts, { kind: "model", action: act2("a") }, () => {}) === null);
  const res = await Promise.all(waits);
  expect("each job's outcome comes back, and its lock and files are gone", res.every(r => r && r.outcome === "progress") && !W.activeJobs(Date.now()).length && !fs.readdirSync(path.join(DIR, "jobs")).length, JSON.stringify(res));
  // a real job process: a finish step that fails is recorded, and the watcher hears of it
  let heldToTheEnd = null;
  const watchLock = (cmd, args, o) => { const c = spawn(cmd, args, o); c.on("exit", () => { heldToTheEnd = fs.existsSync(path.join(LK, "code.json")); }); return c; };
  const real = await new Promise(r => W.launch({ spawnJob: watchLock, folder: tmp, bundle: true, done: null }, { kind: "code", action: { kind: "code", task: "finish", pick: pick("d", "learning") } }, (c, x) => r(x)));
  expect("a job runs in its own process and reports back", real && real.outcome === "rejected" && /No workspace dddddddddddd/.test(real.note), JSON.stringify(real));
  expect("a job keeps its lock until its process has ended, and then it is released", heldToTheEnd === true && !fs.existsSync(path.join(LK, "code.json")));
  for (let k = 0; k < 5; k++) { try { fs.rmSync(tmp, { recursive: true, force: true }); break; } catch (e) { require(LOCKJS).sleep(200); } }
  console.log((total - failed) + "/" + total + " intake-parallel checks passed");
  process.exit(failed ? 1 : 0);
})();
