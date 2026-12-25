#!/usr/bin/env node
/* Tests tools/intake-flow.js: who acts next over a queue, packing small documents into one run, setting stuck documents
 * aside, cutting the brief to a task, reading the open content PRs' checks, and the watcher's own updates. A fake git and
 * gh stand in for the real ones, so nothing touches GitHub.
 *   node tests/intake-flow.test.js */
const fs = require("fs"), os = require("os"), path = require("path");
const F = require(path.join(__dirname, "..", "tools", "intake-flow.js"));
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "intake-flow-"));
let failed = 0, total = 0;
const expect = (name, ok, detail) => { total++; if (!ok) { failed++; console.log("FAIL " + name + (detail ? "  — " + String(detail).slice(0, 400) : "")); } else console.log("ok   " + name); };
function fakeSh(rules) {
  const log = [];
  const sh = (cmd, args) => { const line = [cmd].concat(args).join(" "); log.push(line); for (const [re, res] of rules) if (re.test(line)) return Object.assign({ code: 0, out: "" }, typeof res === "function" ? res(line) : res); return { code: 0, out: "" }; };
  sh.log = log; return sh;
}
const pick = (k, kind) => ({ name: "doc" + k + ".pdf", kind: kind || "learning", sha256: String(k).repeat(12).slice(0, 12) + "0".repeat(52) });
const model = (task, extra) => Object.assign({ who: "model", task, done: 0, total: 10 }, extra || {});

// fingerprint: changes when a run changes the worksheet, not otherwise
const ws = path.join(tmp, "ws"), id = "aaaaaaaaaaaa"; fs.mkdirSync(path.join(ws, id), { recursive: true });
fs.writeFileSync(path.join(ws, id, "concepts.json"), "{\"items\":[]}");
const f1 = F.fingerprint(ws, id), f2 = F.fingerprint(ws, id);
fs.writeFileSync(path.join(ws, id, "concepts.json"), "{\"items\":[{\"concept\":\"x\"}]}");
expect("a workspace's fingerprint holds while it is unchanged and moves when a batch is saved", f1 === f2 && F.fingerprint(ws, id) !== f1);

// parking
let d = F.recordRun(ws, id, "a.pdf", false, "stopped: unreadable");
expect("one run that did not move a document does not set it aside", !d.parked && d.stalls === 1);
d = F.recordRun(ws, id, "a.pdf", true, "progress");
expect("a run that moves it clears the count", d.stalls === 0 && !d.parked);
F.recordRun(ws, id, "a.pdf", false, "nothing"); d = F.recordRun(ws, id, "a.pdf", false, "stopped: no answers");
expect("two in a row set it aside, with the reason", !!d.parked && /no answers/.test(d.last));
const todo = [Object.assign(pick(1), { sha256: id + "0".repeat(52) }), pick(2)];
expect("a document set aside leaves the queue; the rest go on", JSON.stringify(F.unparked(ws, todo).map(t => t.name)) === JSON.stringify(["doc2.pdf"]));
for (let k = 0; k < F.MAX_RUNS; k++) d = F.recordRun(ws, "bbbbbbbbbbbb", "b.pdf", true, "progress");
expect("a document that keeps moving but never ends is set aside after MAX_RUNS runs", !!d.parked && d.runs === F.MAX_RUNS);

// next action over the queue
const items = [{ pick: pick(1), actor: model("skim", { remaining: 30000 }) }, { pick: pick(2), actor: { who: "code", task: "finish" } }, { pick: pick(3), actor: null }];
let a = F.nextAction(items, true);
expect("a step for code goes first, wherever it is in the queue", a.kind === "code" && a.task === "finish" && a.pick.name === "doc2.pdf");
a = F.nextAction(items.filter(x => !x.actor || x.actor.who !== "code"), true);
expect("then an unregistered document is registered while few are ready", a.kind === "code" && a.task === "register" && a.pick.name === "doc3.pdf");
const many = Array.from({ length: F.LOOKAHEAD }, (_, k) => ({ pick: pick(k + 4), actor: model("transcribe") })).concat([{ pick: pick(9), actor: null }]);
a = F.nextAction(many, true);
expect("with enough documents ready, the model goes next and registering waits", a.kind === "model" && a.task === "transcribe" && a.pick.name === "doc4.pdf");
a = F.nextAction(many, false);
expect("while the model is held back (cap, limit), the time goes to registering", a.kind === "code" && a.task === "register");
expect("nothing to do is null", F.nextAction([], true) === null);
const skims = [{ pick: pick(1), actor: model("skim", { remaining: 30000 }) }, { pick: pick(2), actor: model("transcribe") }, { pick: pick(3), actor: model("skim", { remaining: 45000 }) },
  { pick: pick(4), actor: model("skim", { remaining: 20000 }) }, { pick: pick(5), actor: model("skim", { remaining: 9000 }) }];
a = F.nextAction(skims, true);
expect("small documents still to skim share one run while their digests fit the budget",
  a.task === "skim" && JSON.stringify(a.picks.map(p => p.name)) === JSON.stringify(["doc1.pdf", "doc3.pdf"]) && a.pick.name === "doc1.pdf", JSON.stringify(a.picks.map(p => p.name)));
a = F.nextAction([{ pick: pick(2), actor: model("transcribe") }].concat(skims), true);
expect("a question document is never packed with others", a.task === "transcribe" && a.picks.length === 1);

// actors(): cached until the workspace or the content changes
const fakeI = { calls: 0, loadSeed: () => ({}), actor: function () { this.calls++; return model("skim", { remaining: 1 }); } };
fs.writeFileSync(path.join(ws, id, "source.json"), "{}");
const q = [Object.assign(pick(1), { sha256: id + "0".repeat(52) }), pick(7)];
let r = F.actors(fakeI, ws, q, "h1"); F.actors(fakeI, ws, q, "h1");
expect("who acts next is worked out once, then read from the cache", fakeI.calls === 1 && r[0].actor.task === "skim" && r[1].actor === null);
F.actors(fakeI, ws, q, "h2");
expect("a new commit of the content works it out again", fakeI.calls === 2);
fs.writeFileSync(path.join(ws, id, "concepts.json"), "{\"items\":[1]}"); F.actors(fakeI, ws, q, "h2");
expect("so does a changed worksheet", fakeI.calls === 3);
expect("a document with no workspace id is the model's to look at", F.actors(fakeI, ws, [{ name: "x.pdf" }], "h2")[0].actor.task === "any");

// briefFor
const brief = "# B\ncommon\n<!-- only: transcribe repeats -->\nquestions part\n<!-- end -->\n<!-- only: skim -->\nlearning part\n<!-- end -->\ntail";
expect("the brief keeps only the part for the task", F.briefFor(brief, "skim") === "# B\ncommon\nlearning part\ntail" && F.briefFor(brief, "repeats") === "# B\ncommon\nquestions part\ntail");
expect("with no task, or 'any', everything is kept", F.briefFor(brief, "any") === "# B\ncommon\nquestions part\nlearning part\ntail" && F.briefFor(brief, "") === F.briefFor(brief, "any"));
const real = fs.readFileSync(path.join(__dirname, "..", "tools", "intake-run.md"), "utf8");
expect("the real brief cut for a skim keeps the shared rules and the learning steps, and drops the question steps",
  /## Stop conditions/.test(F.briefFor(real, "skim")) && /## Learning material/.test(F.briefFor(real, "skim")) && !/## Question documents/.test(F.briefFor(real, "skim")) && !/<!--/.test(F.briefFor(real, "skim")));
expect("cut for transcription it has the question steps and no learning or lesson-edit steps",
  /## Question documents/.test(F.briefFor(real, "transcribe")) && !/## Learning material|## Lesson edits/.test(F.briefFor(real, "transcribe")));
expect("every section marker in the real brief is closed", (real.match(/<!-- only:/g) || []).length === (real.match(/<!-- end -->/g) || []).length);

// checks of the open content PRs
const run = (name, conclusion, t, status) => ({ name, conclusion, status: status || "COMPLETED", completedAt: t });
expect("a cancelled push run does not count; the pull request's own runs do",
  F.checksState([run("validate", "CANCELLED", "1"), run("browser", "CANCELLED", "1"), run("acceptance", "CANCELLED", "1"), run("validate", "SUCCESS", "2"), run("browser", "SUCCESS", "2"), run("acceptance", "SUCCESS", "2")]) === "green");
expect("a failure is red", F.checksState([run("validate", "SUCCESS", "2"), run("browser", "FAILURE", "2"), run("acceptance", "SUCCESS", "2")]) === "red");
expect("missing or running checks are pending", F.checksState([run("validate", "SUCCESS", "2")]) === "pending" && F.checksState([]) === "pending" && F.checksState([run("validate", "", "", "IN_PROGRESS"), run("browser", "SUCCESS", "2"), run("acceptance", "SUCCESS", "2")]) === "pending");
const green = [run("validate", "SUCCESS", "2"), run("browser", "SUCCESS", "2"), run("acceptance", "SUCCESS", "2")];
const prList = [
  { number: 7, url: "u7", title: "Assess 3 sources", headRefName: "content/intake-1", headRefOid: "s7", files: [{ path: "tools/intake-sources/0123456789ab.json", deletions: 0 }], statusCheckRollup: green },
  { number: 8, url: "u8", title: "Add 40 questions", headRefName: "content/intake-2", headRefOid: "s8", files: [{ path: "seed/x.json", deletions: 0 }, { path: "tools/intake-sources/0123456789ac.json", deletions: 0 }], statusCheckRollup: green },
  { number: 9, url: "u9", title: "Someone's feature", headRefName: "feature/x", headRefOid: "s9", files: [{ path: "tools/intake-sources/0123456789ad.json", deletions: 0 }], statusCheckRollup: green }];
let sh = fakeSh([[/^gh pr list/, { out: JSON.stringify(prList) }]]);
const prs = F.openPrs(tmp, sh);
expect("only the intake's own PRs are read, and a PR of register entries alone is told apart",
  prs.length === 2 && prs[0].registerOnly === true && prs[1].registerOnly === false && prs.every(p => p.checks === "green"), JSON.stringify(prs));
let rec = F.reconcile(tmp, ws, {}, sh);
expect("a PR's checks are reported once when they settle", rec.events.length === 2 && rec.events.every(e => e.kind === "green") && F.reconcile(tmp, ws, {}, sh).events.length === 0);
expect("with merging left to the owner nothing is merged", !sh.log.some(l => /^gh pr merge/.test(l)));
fs.unlinkSync(path.join(ws, "open-prs.json"));
sh = fakeSh([[/^gh pr list/, { out: JSON.stringify(prList) }]]);
rec = F.reconcile(tmp, ws, { mergeRegisterOnly: true }, sh);
expect("with mergeRegisterOnly, a green PR of register entries alone is merged on its exact commit, and nothing else",
  sh.log.filter(l => /^gh pr merge/.test(l)).join("|") === "gh pr merge 7 --merge --match-head-commit s7" && rec.events.some(e => e.kind === "merged" && e.pr.number === 7), sh.log.join(" | "));
expect("when gh cannot be asked, nothing is decided", F.reconcile(tmp, ws, {}, fakeSh([[/^gh pr list/, { code: 1, out: "auth" }]])).prs === null);
// a new question bank whose answers all agree with the printed key is merged by code; any other PR is left for review
const bank = (n, sha, extra) => ({ number: n, url: "u" + n, title: "Add 50 questions", headRefName: "content/intake-b" + n, headRefOid: sha, statusCheckRollup: green,
  files: [{ path: "seed/probability_gate_" + n + ".json", deletions: 0 }, { path: "gate_" + n + "_bank.py", deletions: 0 }, { path: "verify_gate_" + n + ".py", deletions: 0 }, { path: "tools/intake-sources/" + String(n).repeat(12).slice(0, 12) + ".json", deletions: 0 }].concat(extra || []) });
const bankList = [bank(1, "k1"), bank(2, "k2"), bank(3, "k3", [{ path: "seed/lesson_pr6.json", deletions: 0 }]), bank(4, "k4"), bank(5, "k5")];
const regAt = { k1: { kind: "questions", status: "banked", keyAgreed: true, outputs: ["seed/probability_gate_1.json"] },
  k2: { kind: "questions", status: "banked", keyAgreed: false, outputs: ["seed/probability_gate_2.json"] },
  k3: { kind: "questions", status: "banked", keyAgreed: true, outputs: ["seed/probability_gate_3.json"] },
  k5: { kind: "questions", status: "banked", keyAgreed: true, drafted: "gemini", outputs: ["seed/probability_gate_5.json"] },
  k4: { kind: "questions", status: "banked", keyAgreed: true, outputs: ["seed/other.json"] } };
sh = fakeSh([[/^gh pr list/, { out: JSON.stringify(bankList) }], [/^gh api/, line => ({ out: JSON.stringify(regAt[line.match(/ref=(\w+)/)[1]]) })]]);
const bprs = F.openPrs(tmp, sh);
expect("a PR that only adds a new bank is told apart from one that also edits a lesson", F.bankOnly(bprs[0], tmp) && !F.bankOnly(bprs[2], tmp), JSON.stringify(bprs[2]));
fs.writeFileSync(path.join(tmp, "verify_gate_4.py"), "");
expect("a bank file that already exists on main is not a new bank", !F.bankOnly(bprs[3], tmp));
fs.unlinkSync(path.join(tmp, "verify_gate_4.py"));
try { fs.unlinkSync(path.join(ws, "open-prs.json")); } catch (e) { /* none */ }
F.reconcile(tmp, ws, {}, sh);
expect("without mergeKeyAgreed no bank is merged", !sh.log.some(l => /^gh pr merge/.test(l)));
rec = F.reconcile(tmp, ws, { mergeKeyAgreed: true }, sh);
expect("with mergeKeyAgreed, only the bank whose register entry says keyAgreed, at that exact commit, and lists exactly its seed files, is merged",
  sh.log.filter(l => /^gh pr merge/.test(l)).join("|") === "gh pr merge 1 --merge --match-head-commit k1" && sh.log.some(l => /^gh api .*contents\/tools\/intake-sources\/111111111111\.json\?ref=k1/.test(l)) &&
  rec.events.some(e => e.kind === "merged" && e.pr.number === 1), sh.log.filter(l => /^gh (api|pr merge)/.test(l)).join(" | "));
// a lesson edit waits while an open intake PR changes the same lesson
fs.mkdirSync(path.join(tmp, "seed"), { recursive: true });
fs.writeFileSync(path.join(tmp, "seed", "lesson_ts2.json"), '{\n "id": "timeseriest2",\n "topicId": "timeseries-t2",\n "scenes": []\n}\n');
fs.writeFileSync(path.join(tmp, "seed", "lesson_ts7.json"), '{\n "id": "timeseriest7",\n "topicId": "timeseries-t7",\n "scenes": []\n}\n');
const idx = F.lessonIndex(tmp);
expect("lessons are indexed by topic and by id from their first lines", idx.byTopic["timeseries-t2"] === "seed/lesson_ts2.json" && idx.byId.timeseriest7 === "seed/lesson_ts7.json", JSON.stringify(idx));
const edits = [{ pick: { name: "a.pdf" }, actor: { who: "model", task: "edit-lessons", topics: ["timeseries-t2"], lessons: [] } },
  { pick: { name: "b.pdf" }, actor: { who: "model", task: "edit-lessons", topics: ["timeseries-t9"], lessons: ["timeseriest7"] } },
  { pick: { name: "c.pdf" }, actor: { who: "model", task: "skim" } }];
const held = F.holdOverlaps(edits, [{ number: 182, lessons: ["seed/lesson_ts2.json", "seed/lesson_ts5.json"] }], idx);
expect("an edit of a lesson an open PR changes waits for that PR; other documents go on", held[0].actor.who === "wait" && held[0].actor.waitFor[0] === 182 && held[1].actor.who === "model" && held[2].actor.who === "model", JSON.stringify(held));
expect("a lesson named by id is held as well as one found through its topic", F.holdOverlaps(edits, [{ number: 5, lessons: ["seed/lesson_ts7.json"] }], idx)[1].actor.who === "wait");
expect("with only waiting work, the next action says what it waits for",
  JSON.stringify(F.nextAction([held[0]], true)) === JSON.stringify({ kind: "wait", task: "edit-lessons", pick: { name: "a.pdf" }, waitFor: [182] }) && F.nextAction(held, true).kind === "model");
expect("the queue shows what a lesson edit waits for", /waits for #182/.test(F.status([held[0]], ws)));
let asked = 0;
F.withHolds([edits[2]], tmp, ws, fakeSh([[/^gh pr list/, () => { asked++; return { out: "[]" }; }]]));
expect("open PRs are not asked for when no document is ready for a lesson edit", asked === 0);
const live = F.withHolds(edits, tmp, ws, fakeSh([[/^gh pr list/, { out: JSON.stringify([{ number: 190, headRefName: "content/intake-x", headRefOid: "z", files: [{ path: "seed/lesson_ts2.json", deletions: 0 }], statusCheckRollup: [] }]) }]]));
expect("a PR opened a minute ago counts, because the list is read live", live[0].actor.who === "wait" && live[0].actor.waitFor[0] === 190, JSON.stringify(live[0]));

// selfUpdate
const git = (over) => fakeSh([[/rev-parse --abbrev-ref HEAD/, { out: "main" }], [/rev-parse HEAD$/, { out: "aaa" }], [/rev-parse origin\/main/, { out: "bbb" }],
  [/status --porcelain/, { out: "" }], [/diff --name-only/, { out: "seed/lesson_x.json\ntools/intake-watch.js" }]].map(r => over && over[r[0].source] ? [r[0], over[r[0].source]] : r));
sh = git(); let u = F.selfUpdate(tmp, sh);
expect("the clone fast-forwards to origin/main and asks for a restart when the watcher's own code changed", u.updated && u.restart && sh.log.some(l => /merge --ff-only -q origin\/main/.test(l)));
u = F.selfUpdate(tmp, git({ "diff --name-only": { out: "seed/lesson_x.json" } }));
expect("content alone needs no restart", u.updated && !u.restart);
expect("a clone off main, with local changes, or already current is left alone",
  !F.selfUpdate(tmp, git({ "rev-parse --abbrev-ref HEAD": { out: "tools/x" } })).updated && !F.selfUpdate(tmp, git({ "status --porcelain": { out: " M tools/intake.js" } })).updated &&
  !F.selfUpdate(tmp, git({ "rev-parse origin\\/main": { out: "aaa" } })).updated);

// status
const st = F.status([{ pick: pick(1), actor: model("skim", { done: 3, total: 9 }) }, { pick: pick(2), actor: null }], ws, ["Bundle: 0"]);
expect("the status lists each document with who acts next, what is set aside, and the open PRs",
  /Queue: 2 document\(s\) \(1 model: skim, 1 code: register\)/.test(st) && /model skim .* 3\/9 .*doc1\.pdf/.test(st) && /Set aside: a\.pdf/.test(st) && /Bundle: 0/.test(st), st);

fs.rmSync(tmp, { recursive: true, force: true });
console.log((total - failed) + "/" + total + " intake-flow checks passed");
process.exit(failed ? 1 : 0);
