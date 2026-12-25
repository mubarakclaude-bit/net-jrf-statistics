/* The parts of the intake flow that need no model: which document is next and who acts on it, which documents share a
 * run, which are set aside, what the brief must contain for the task in hand, what the open content PRs' checks say, and
 * the watcher's own updates. docs/INTAKE_ARCHITECTURE.md has the whole flow. tools/intake-watch.js calls this; every
 * command goes through an injectable runner, so tests drive it with a fake git and gh. Standard library only. */
const fs = require("fs"), path = require("path"), crypto = require("crypto"), { spawnSync } = require("child_process");
const { withLock } = require("./intake-lock.js");

const readJSON = (f, d) => { try { return JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) { return d; } };
const idOf = pick => pick && pick.sha256 ? pick.sha256.slice(0, 12) : null;
function realSh(cmd, args, opts) {
  const r = spawnSync(cmd, args, { cwd: opts && opts.cwd, encoding: "utf8", maxBuffer: 64 * 1024 * 1024, timeout: (opts && opts.timeout) || 5 * 60 * 1000, windowsHide: true, env: (opts && opts.env) || process.env });
  return { code: r.error ? -1 : r.status, out: ((r.stdout || "") + (r.stderr || "")).trim() };
}

/* ------------------------------------------------------------------ has a document moved on?
   A fingerprint of what a run can change in a workspace. A run that leaves it as it was did nothing for the document,
   whatever its result file says; one that changes it made progress, even if it wrote no result at all. */
function fingerprint(dir, id) {
  const h = crypto.createHash("sha256");
  for (const f of ["questions.json", "concepts.json", "verify_work.py"]) { try { h.update(f).update(fs.readFileSync(path.join(dir, id, f))); } catch (e) { /* not there */ } }
  return h.digest("hex").slice(0, 16);
}

/* ------------------------------------------------------------------ parking
   Before this, a document whose runs kept stopping stayed first in the queue: every later document waited behind it and
   each retry cost a full run. Now two runs in a row that do not move a document, or MAX_RUNS runs in all, set it aside with a note; the rest
   of the queue goes on. The owner brings it back by deleting its entry in docs.json (or the file). */
const MAX_STALLS = 2, MAX_RUNS = 40;
const DOCS = dir => path.join(dir, "docs.json");
function recordRun(dir, id, name, advanced, why, now) {
  if (!id) return null;
  return withLock(DOCS(dir) + ".lock", () => {            // several runs may end at the same moment
  const all = readJSON(DOCS(dir), {}), d = all[id] || (all[id] = { name, runs: 0, stalls: 0 });
  d.runs++; d.stalls = advanced ? 0 : d.stalls + 1; d.last = String(why || "").slice(0, 300);
  if (!d.parked && (d.stalls >= MAX_STALLS || d.runs >= MAX_RUNS)) d.parked = new Date(now || Date.now()).toISOString();
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(DOCS(dir), JSON.stringify(all, null, 1) + "\n");
  return d;
  });
}
function unparked(dir, todo) { const all = readJSON(DOCS(dir), {}); return todo.filter(t => !(all[idOf(t)] || {}).parked); }

/* ------------------------------------------------------------------ the next action, over the whole queue
   items: [{pick, actor}] in the planner's order; actor null = not registered yet. canModel: false while the run cap, a
   usage limit or the like holds the model back. Code always goes first: it is free, and it empties the queue's tail. */
const LOOKAHEAD = 6, PACK_BUDGET = 80000;
function nextAction(items, canModel) {
  const code = items.find(x => x.actor && x.actor.who === "code");
  if (code) return { kind: "code", task: code.actor.task, pick: code.pick };
  const fresh = items.find(x => !x.actor), ready = items.filter(x => x.actor && x.actor.who === "model");
  if (fresh && (ready.length < LOOKAHEAD || !canModel)) return { kind: "code", task: "register", pick: fresh.pick };
  const held = items.find(x => x.actor && x.actor.who === "wait");
  if (!ready.length) return held ? { kind: "wait", task: held.actor.task, pick: held.pick, waitFor: held.actor.waitFor } : null;
  return Object.assign({ kind: "model" }, pack(ready));
}
/* One run for several small learning documents. A run's fixed cost (the engine's own prompt, the brief, finding its
   place) is paid once, so documents still to skim share a run while their digests fit its budget. */
function pack(ready) {
  const first = ready[0], picks = [first.pick];
  if (first.actor.task !== "skim") return { task: first.actor.task, pick: first.pick, picks, actor: first.actor };
  let left = PACK_BUDGET - first.actor.remaining;
  for (const x of ready.slice(1)) if (x.actor.task === "skim" && x.actor.remaining <= left) { picks.push(x.pick); left -= x.actor.remaining; }
  return { task: "skim", pick: first.pick, picks, actor: first.actor };
}
/* Who acts on each document, from its workspace. A failure to tell is the model's to look at, never a crash. The answer
   is kept until the workspace or the content (head: the clone's commit) changes, so a poll over a long queue is cheap. */
function actors(I, dir, todo, head) {
  const cf = path.join(dir, "actors.json"), cache = head ? readJSON(cf, {}) : {}, next = {};
  let S = null, fresh = false;
  const out = todo.map(pick => {
    const id = idOf(pick);
    if (!id) return { pick, actor: { who: "model", task: "any" } };
    if (!fs.existsSync(path.join(dir, id, "source.json"))) return { pick, actor: null };
    const key = head + ":" + fingerprint(dir, id);
    if (head && cache[id] && cache[id].key === key) { next[id] = cache[id]; return { pick, actor: cache[id].actor }; }
    let actor;
    try { actor = I.actor(id, S = S || I.loadSeed()); } catch (e) { return { pick, actor: { who: "model", task: "any", error: e.message.slice(0, 200) } }; }
    next[id] = { key, actor }; fresh = true;
    return { pick, actor };
  });
  if (head && fresh) { try { fs.writeFileSync(cf, JSON.stringify(next)); } catch (e) { /* a cache */ } }
  return out;
}
/* ------------------------------------------------------------------ lesson edits wait for an open PR on the same lessons
   On 30 Nov 2026 two sources' lesson edits ran one after the other from the same main, and both added the sample-ACF
   divisor and the portmanteau tests to the same time-series lesson (#182, #183): the second run could not see the first,
   unmerged, PR. A lesson edit now waits while an open intake PR changes a lesson it would edit, and runs from the newer
   main once that PR is merged. */
const LESSON_FILE = /^seed\/lesson_[^/]+\.json$/;
function lessonIndex(root) {
  const byTopic = {}, byId = {};
  let files = []; try { files = fs.readdirSync(path.join(root, "seed")).filter(f => /^lesson_.*\.json$/.test(f)); } catch (e) { return { byTopic, byId }; }
  for (const f of files) {
    let head = "";
    try { const fd = fs.openSync(path.join(root, "seed", f), "r"), b = Buffer.alloc(800), n = fs.readSync(fd, b, 0, 800, 0); fs.closeSync(fd); head = b.slice(0, n).toString("utf8"); } catch (e) { continue; }
    const id = (head.match(/"id"\s*:\s*"([^"]+)"/) || [])[1], topic = (head.match(/"topicId"\s*:\s*"([^"]+)"/) || [])[1];
    if (id) byId[id] = "seed/" + f;
    if (topic) byTopic[topic] = "seed/" + f;
  }
  return { byTopic, byId };
}
/* The lesson files a lesson edit would change; ["*"] when that cannot be told, which overlaps with every other edit. Two
   runs at the same time must not edit one lesson, for the same reason as above. Other tasks change only their workspace. */
function lessonFiles(actor, index) {
  if (!actor || actor.task !== "edit-lessons") return actor && actor.task === "any" ? ["*"] : [];
  const t = actor.topics || [], l = actor.lessons || [], got = t.map(x => index.byTopic[x]).concat(l.map(x => index.byId[x]));
  return got.length && got.every(Boolean) ? [...new Set(got)] : ["*"];
}
function clash(files, others) { return files.length > 0 && others.length > 0 && (files.includes("*") || others.includes("*") || files.some(f => others.includes(f))); }
function holdOverlaps(items, prs, index) {
  if (!prs || !prs.length) return items;
  return items.map(x => {
    const a = x.actor;
    if (!a || a.who !== "model" || a.task !== "edit-lessons") return x;
    const want = new Set([].concat((a.topics || []).map(t => index.byTopic[t]), (a.lessons || []).map(l => index.byId[l])).filter(Boolean));
    const by = prs.filter(p => (p.lessons || []).some(f => want.has(f)));
    return by.length ? { pick: x.pick, actor: Object.assign({}, a, { who: "wait", waitFor: by.map(p => p.number) }) } : x;
  });
}
/* The open PRs are asked for only when some document is ready for a lesson edit, and then live: a PR the watcher opened a
   minute ago must count. If gh cannot be asked, the last list read stands. */
function withHolds(items, root, dir, sh) {
  if (!items.some(x => x.actor && x.actor.who === "model" && x.actor.task === "edit-lessons")) return items;
  const prs = openPrs(root, sh) || readJSON(path.join(dir, "open-prs.json"), []);
  return holdOverlaps(items, prs, lessonIndex(root));
}
function headOf(root, sh) { const r = (sh || realSh)("git", ["rev-parse", "HEAD"], { cwd: root }); return r.code === 0 ? r.out.slice(0, 12) : null; }

/* ------------------------------------------------------------------ the brief, cut to the task
   The brief is sent with every run and stays in context on every turn. Lines between "<!-- only: a b -->" and
   "<!-- end -->" are kept when the task is a or b; "any" keeps everything. */
function briefFor(text, task) {
  const out = []; let keep = true;
  for (const l of String(text).replace(/\r\n/g, "\n").split("\n")) {
    const m = l.match(/^\s*<!-- only: ([a-z\- ]+) -->\s*$/);
    if (m) { keep = !task || task === "any" || m[1].trim().split(/\s+/).includes(task); continue; }
    if (/^\s*<!-- end -->\s*$/.test(l)) { keep = true; continue; }
    if (keep) out.push(l);
  }
  return out.join("\n");
}

/* ------------------------------------------------------------------ the open content PRs
   With merging off the watcher does not wait for CI, so it looks afterwards. For each check the newest run counts: the
   push run of a commit is cancelled by the pull request's own run and must not read as a failure. */
function checksState(rollup) {
  const latest = {};
  for (const c of rollup || []) { const k = c.name || c.context, t = c.completedAt || c.startedAt || ""; if (String(c.conclusion || "").toUpperCase() === "CANCELLED") continue; if (!latest[k] || t >= latest[k].t) latest[k] = { t, c }; }
  const cs = Object.values(latest).map(x => String(x.c.conclusion || x.c.state || x.c.status || "").toUpperCase());
  if (cs.some(s => /FAIL|ERROR|TIMED_OUT|ACTION_REQUIRED/.test(s))) return "red";
  const need = ["validate", "browser", "acceptance"];
  return need.every(n => latest[n] && String(latest[n].c.conclusion).toUpperCase() === "SUCCESS") && cs.every(s => /SUCCESS|SKIPPED|NEUTRAL/.test(s)) ? "green" : "pending";
}
const REGISTER_ENTRY = /^tools\/intake-sources\/[0-9a-f]{12}\.json$/;
function openPrs(root, sh) {
  const r = (sh || realSh)("gh", ["pr", "list", "--state", "open", "--limit", "50", "--json", "number,url,title,headRefName,headRefOid,isDraft,isCrossRepository,files,statusCheckRollup"], { cwd: root });
  if (r.code !== 0) return null;
  let list; try { list = JSON.parse(r.out); } catch (e) { return null; }
  return list.filter(p => /^content\/intake-/.test(p.headRefName) && !p.isCrossRepository).map(p => {
    const files = (p.files || []).map(f => f.path), addOnly = (p.files || []).every(f => !f.deletions);
    return { number: p.number, url: p.url, title: p.title, sha: p.headRefOid, draft: !!p.isDraft, checks: checksState(p.statusCheckRollup),
      registerOnly: files.length > 0 && addOnly && files.every(f => REGISTER_ENTRY.test(f)), files, addOnly, lessons: files.filter(f => LESSON_FILE.test(f)) };
  });
}
/* A PR that only adds one new question bank: its seed files, its build and verification scripts and one register entry,
   every file new on main, no lesson, no code. */
const BANK_FILES = [/^seed\/(?!lesson_)[a-z0-9_]+\.json$/, /^[a-z0-9_]+_bank\.py$/, /^verify_[a-z0-9_]+\.py$/];
function bankOnly(p, root) {
  const f = p.files || [];
  return !!p.addOnly && f.filter(x => REGISTER_ENTRY.test(x)).length === 1 && f.some(x => /^seed\//.test(x)) &&
    f.every(x => REGISTER_ENTRY.test(x) || BANK_FILES.some(re => re.test(x))) && !f.some(x => fs.existsSync(path.join(root, x)));
}
/* Merging a PR that only adds "assessed" register entries needs no reader: it changes no lesson, question or code. It
   still publishes, so it happens only when the owner sets "mergeRegisterOnly": true. Returns what happened, for the log. */
function reconcile(root, dir, opts, sh) {
  const prs = openPrs(root, sh);
  if (!prs) return { prs: null, events: [] };
  const before = readJSON(path.join(dir, "open-prs.json"), []), events = [];
  for (const p of prs) {
    const was = before.find(b => b.number === p.number && b.sha === p.sha);
    if (p.checks !== "pending" && (!was || was.checks !== p.checks)) events.push({ kind: p.checks, pr: p });
    if (opts.mergeRegisterOnly === true && p.checks === "green" && p.registerOnly && !p.draft) {
      const m = (sh || realSh)("gh", ["pr", "merge", String(p.number), "--merge", "--match-head-commit", p.sha], { cwd: root });
      events.push({ kind: m.code === 0 ? "merged" : "merge-failed", pr: p, note: m.out.slice(-200) });
    }
    /* A new bank whose every kept answer agrees with the source's printed key, and was recomputed by its own q<n>(), needs
       a reader only where the two disagree, and here they never do. One that Gemini drafted ("drafted") always waits. The register entry is read at the PR's exact commit. */
    if (opts.mergeKeyAgreed === true && p.checks === "green" && !p.draft && bankOnly(p, root)) {
      const reg = p.files.find(x => REGISTER_ENTRY.test(x)), seeds = p.files.filter(x => /^seed\//.test(x)).sort();
      const r = (sh || realSh)("gh", ["api", "-H", "Accept: application/vnd.github.raw+json", "repos/{owner}/{repo}/contents/" + reg + "?ref=" + p.sha], { cwd: root });
      let e = null; try { e = JSON.parse(r.out); } catch (x) { /* not merged */ }
      if (r.code === 0 && e && e.kind === "questions" && e.status === "banked" && e.keyAgreed === true && !e.drafted && JSON.stringify((e.outputs || []).slice().sort()) === JSON.stringify(seeds)) {
        const m = (sh || realSh)("gh", ["pr", "merge", String(p.number), "--merge", "--match-head-commit", p.sha], { cwd: root });
        events.push({ kind: m.code === 0 ? "merged" : "merge-failed", pr: p, note: m.code === 0 ? "every answer agrees with the printed key" : m.out.slice(-200) });
      }
    }
  }
  try { fs.writeFileSync(path.join(dir, "open-prs.json"), JSON.stringify(prs, null, 1) + "\n"); } catch (e) { /* a cache */ }
  return { prs, events };
}

/* ------------------------------------------------------------------ the watcher's own copy
   Runs work in fresh worktrees of origin/main, but the planner read the register, the seed and its own code from the
   watcher's clone, which only moved when someone pulled it. Fast-forward only, on a clean main; anything else is left alone. */
/* idle false: runs are at work. New content is taken, but not new watcher code (needsRestart), which waits until they end. */
function selfUpdate(root, sh, idle) { return withLock(path.join(root, ".cache", "intake-repo.lock"), () => updateNow(root, sh || realSh, idle !== false)); }
function updateNow(root, sh, idle) {
  const g = (...a) => sh("git", a, { cwd: root });
  if (g("rev-parse", "--abbrev-ref", "HEAD").out !== "main") return { updated: false, why: "not on main" };
  if (g("fetch", "-q", "origin", "main").code !== 0) return { updated: false, why: "fetch failed" };
  const from = g("rev-parse", "HEAD").out, to = g("rev-parse", "origin/main").out;
  if (from === to) return { updated: false, why: "up to date" };
  if (g("status", "--porcelain", "--untracked-files=no").out) return { updated: false, why: "the clone has local changes" };
  const changed = g("diff", "--name-only", from, to).out.split("\n");
  const restart = changed.some(f => /^tools\/intake[a-z-]*\.js$/.test(f));
  if (restart && !idle) return { updated: false, needsRestart: true, why: "new watcher code waits for the runs at work" };
  if (g("merge", "--ff-only", "-q", "origin/main").code !== 0) return { updated: false, why: "not a fast-forward" };
  return { updated: true, from, to, restart };
}

/* ------------------------------------------------------------------ the queue at a glance */
function status(items, dir, extra) {
  const docs = readJSON(DOCS(dir), {}), n = {};
  items.forEach(x => { const k = x.actor ? x.actor.who + ": " + x.actor.task : "code: register"; n[k] = (n[k] || 0) + 1; });
  const why = x => x.actor && x.actor.waitFor ? " (waits for #" + x.actor.waitFor.join(", #") + ")" : "";
  const parked = Object.values(docs).filter(d => d.parked);
  return ["Queue: " + items.length + " document(s)" + (items.length ? " (" + Object.entries(n).map(([k, v]) => v + " " + k).join(", ") + ")" : ""),
    ...items.map(x => "  " + (x.actor ? (x.actor.who + " " + x.actor.task).padEnd(20) + String(x.actor.done).padStart(4) + "/" + String(x.actor.total).padEnd(4) : "code register".padEnd(29)) + " " + x.pick.name + why(x)),
    "Set aside: " + (parked.length ? parked.map(d => d.name + " (" + d.last + ")").join("; ") : "none"),
    "Open content PRs: " + (readJSON(path.join(dir, "open-prs.json"), []).map(p => "#" + p.number + " " + p.checks + (p.registerOnly ? " (register only)" : "")).join(", ") || "none"),
    ...(extra || [])].join("\n");
}

module.exports = { lessonFiles, clash, lessonIndex, holdOverlaps, withHolds, bankOnly, headOf, idOf, fingerprint, recordRun, unparked, nextAction, pack, actors, briefFor, checksState, openPrs, reconcile, selfUpdate, status, MAX_STALLS, MAX_RUNS, LOOKAHEAD, PACK_BUDGET };
