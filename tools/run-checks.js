#!/usr/bin/env node
/* What check.sh runs: every check of the seed set, the contracts and the tools, several at a time.
 *
 * The checks do not depend on each other: they read the repository, and the tests write only to their own temporary
 * folders. One after another they took about 170 s on the owner's computer. All of them always run, so one report shows
 * everything that is wrong; the output keeps the order below, and what failed comes last. Exit code 1 if any failed.
 *
 *   CHECK_JOBS=1 ./check.sh     one at a time (default: up to 6, fewer on a small machine or when memory is short) */
const os = require("os"), path = require("path"), { spawn } = require("child_process");
const ROOT = path.join(__dirname, "..");

/* [what, seconds measured (longest start first), print only the last line when it passes] */
const STEPS = [
  ["tools/gen-index.js --check", 3],            // every lesson seed is valid, no duplicate topic or document id
  ["tools/validate-contracts.js", 7],           // contracts, fixtures, storage paths, every lesson and pool
  ["tests/content.test.js", 8, true],           // the content tool, against a made-up content set
  ["tools/content.js check", 5],                // the real seed files agree with each other
  ["tools/teach.js check", 1],                  // teaching notes still match their questions, and their arithmetic holds
  ["tools/misconceptions.js check", 3],         // every common mix-up is complete, and its lessons, options and questions exist
  ["tests/misconceptions.test.js", 1, true],    // the mix-up tool itself, against made-up entries
  ["tools/coverage.js check", 3],               // every word of the official syllabus has subtopics, and their sections still teach them
  ["tests/mixed.test.js", 2, true],             // the mixed-topic questions: two modules each, explained and checked
  ["tests/prereqs.test.js", 3, true],           // every idea a lesson assumes opens a section that teaches it
  ["tools/knowledge-map.js check", 3],          // every link of the knowledge graph has a reason, and its lesson still says it
  ["tests/knowledge-map.test.js", 3, true],     // the graph tool itself, and what the app is given
  ["tools/levels.js check", 2],                 // every question level is well formed, and how many questions have none
  ["tests/levels.test.js", 2, true],            // the level tool itself, and what a reader's answer must hold
  ["tools/gates.js check", 6],                  // the module gates: their hand-written evidence and reading records still fit
  ["tests/gates.test.js", 7, true],             // the gate tool itself, on a made-up course and on the real one
  ["tools/state-set.js check", 2],              // the State SET syllabus map: its lessons still teach what it says
  ["tests/coverage.test.js", 4, true],          // the coverage matrix tool itself
  ["tools/question-numbers.js", 4],             // question numbers are permanent: none repeated, none moved since main
  ["tools/personal-text.js", 7],                // no lesson or pool text says which option a candidate marked
  ["tests/personal-text.test.js", 1, true],     // the marked-answer phrasing check itself
  ["tests/changed-topics.test.js", 39, true],   // which lessons a pull request must click-test
  ["tests/check-ids.test.js", 35, true],        // the id-stability tool, in a throwaway git repo
  ["tests/papers.test.js", 1, true],            // finding past papers by file name, and scrubbing the candidate's answers
  ["tests/lesson.test.js", 24, true],           // the topic-driven lesson workflow (tools/lesson.js)
  ["tests/pool-rules.test.js", 1, true],        // which question formats a mastery pool must hold, by subject
  ["tests/visuals.test.js", 2, true],           // scene visuals: renderer, validator, and every lesson that carries them
  ["tests/intake.test.js", 20, true],           // source-document intake worksheets and reports (tools/intake.js)
  ["tests/intake-watch.test.js", 11, true],     // the folder watcher that starts unattended intake runs
  ["tests/intake-publish.test.js", 1, true],    // re-checking and publishing a run's work (fake git and gh)
  ["tests/intake-flow.test.js", 2, true],       // who acts next, packing, parking, the brief per task, CI reconcile
  ["tests/intake-parallel.test.js", 5, true],   // several runs at once: lanes, locks, reused worktrees, page rendering
  ["tests/run-checks.test.js", 1, true],        // this runner: order, failures, limits
];
const MIN_FREE = 500 * 1024 * 1024;

function jobsFor(cpus, env) { const n = parseInt((env || {}).CHECK_JOBS, 10); return n > 0 ? n : Math.max(2, Math.min(6, cpus)); }

function runOne(what, cwd) {
  return new Promise(resolve => {
    const c = spawn(process.execPath, what.split(" "), { cwd, stdio: ["ignore", "pipe", "pipe"], windowsHide: true });
    let out = ""; c.stdout.setEncoding("utf8"); c.stderr.setEncoding("utf8");
    c.stdout.on("data", d => { out += d; }); c.stderr.on("data", d => { out += d; });
    c.on("error", e => resolve({ code: 1, out: out + e.message }));
    c.on("close", code => resolve({ code: code === null ? 1 : code, out: out.trim() }));
  });
}

/* steps as above. free(): bytes of free memory; beyond two at a time a step waits until there is room for it. */
async function run(steps, { cwd = ROOT, jobs = jobsFor(os.cpus().length, process.env), free = os.freemem, print = console.log, one = runOne } = {}) {
  const results = new Array(steps.length), queue = steps.map((s, i) => i).sort((a, b) => steps[b][1] - steps[a][1]);
  const began = Date.now(), took = [];
  let running = 0, next = 0, peak = 0;
  const flush = () => {        // print in the listed order, as soon as every earlier step is done
    for (; next < steps.length && results[next]; next++) if (results[next].code === 0) print(steps[next][2] ? results[next].out.split("\n").pop() : results[next].out);
  };
  await new Promise(done => {
    let timer = null;
    const more = () => {
      while (queue.length && running < jobs && (running < 2 || free() >= MIN_FREE)) {
        const i = queue.shift(); running++;
        const t0 = Date.now(); peak = Math.max(peak, running);
        one(steps[i][0], cwd).then(r => { results[i] = r; took[i] = (Date.now() - t0) / 1000; running--; flush(); more(); });
      }
      if (!queue.length && !running) { clearInterval(timer); done(); }
    };
    timer = setInterval(more, 500);     // memory may have been freed meanwhile
    more();
  });
  const bad = steps.map((s, i) => ({ what: s[0], r: results[i] })).filter(x => x.r.code !== 0);
  for (const b of bad) print("\n=== FAILED: node " + b.what + "\n" + b.r.out);
  // last, and short: the watcher quotes the end of this output in its notes
  if (bad.length) print("\n" + bad.length + " of " + steps.length + " checks failed:\n" + bad.map(b => "  node " + b.what + ": " + (b.r.out.split("\n").find(l => /FAIL|Error/.test(l)) || b.r.out.split("\n").pop() || "").trim().slice(0, 160)).join("\n"));
  const slow = took.map((t, i) => [t, steps[i][0]]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(([t, w]) => w + " " + Math.round(t) + " s").join(", ");
  if (!bad.length) print(steps.length + " checks passed in " + Math.round((Date.now() - began) / 1000) + " s, up to " + peak + " at once (slowest: " + slow + ")");
  return bad.length ? 1 : 0;
}

if (require.main === module) run(STEPS).then(c => { process.exitCode = c; });
module.exports = { STEPS, run, jobsFor };
