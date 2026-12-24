#!/usr/bin/env node
/* Tests tools/run-checks.js with made-up checks: the order of the output, failures, and how many run at once.
 *   node tests/run-checks.test.js */
const fs = require("fs"), path = require("path"), R = require("../tools/run-checks.js");
let failed = 0, total = 0;
const expect = (name, ok, detail) => { total++; if (!ok) { failed++; console.log("FAIL " + name + (detail ? "  — " + String(detail).slice(0, 300) : "")); } else console.log("ok   " + name); };
const go = async (steps, answers, opts) => {
  const out = [], started = []; let now = 0, peak = 0;
  const one = what => { started.push(what); peak = Math.max(peak, ++now); return new Promise(r => setTimeout(() => { now--; r(answers[what]); }, answers[what].ms || 5)); };
  const code = await R.run(steps, Object.assign({ jobs: 3, free: () => 8e9, print: x => out.push(x), one }, opts || {}));
  return { code, out, started, peak };
};
(async () => {
  const steps = [["a", 1], ["b", 9, true], ["c", 5], ["d", 1]], ok = { a: { code: 0, out: "A", ms: 40 }, b: { code: 0, out: "x\nlast of b" }, c: { code: 0, out: "C" }, d: { code: 0, out: "D" } };
  let r = await go(steps, ok);
  expect("output keeps the listed order whatever finishes first, and a test shows only its last line", r.code === 0 && r.out.slice(0, 4).join("|") === "A|last of b|C|D" && /^4 checks passed in \d+ s, up to 3 at once/.test(r.out[4]), r.out.join("|"));
  expect("the longest check starts first, three at a time", r.started[0] === "b" && r.started[1] === "c" && r.peak === 3, JSON.stringify(r.started) + r.peak);
  r = await go(steps, Object.assign({}, ok, { a: { code: 1, out: "ok   fine\nFAIL the sum is wrong\ntail" }, c: { code: 2, out: "Error: broken" } }));
  expect("any failure fails the whole", r.code === 1);
  expect("every other check still runs and prints", r.started.length === 4 && r.out.includes("last of b") && r.out.includes("D"));
  expect("the report ends with each failure and its reason", /2 of 4 checks failed:\n.*node a: FAIL the sum is wrong\n.*node c: Error: broken$/.test(r.out[r.out.length - 1]), r.out[r.out.length - 1]);
  r = await go(steps, ok, { free: () => 0 });
  expect("short of memory, two run at a time", r.code === 0 && r.peak === 2, r.peak);
  r = await go(steps, ok, { jobs: 1 });
  expect("one at a time when asked", r.peak === 1 && r.started.length === 4);
  expect("CHECK_JOBS sets the number; otherwise the processors do, from 2 to 6", R.jobsFor(12, { CHECK_JOBS: "1" }) === 1 && R.jobsFor(12, {}) === 6 && R.jobsFor(4, {}) === 4 && R.jobsFor(1, {}) === 2);
  expect("every listed check exists", R.STEPS.every(s => fs.existsSync(path.join(__dirname, "..", s[0].split(" ")[0]))));
  const real = await R.run([["-e process.exit(3)", 1]], { print: () => {} });
  expect("a real process's exit code counts", real === 1);
  console.log((total - failed) + "/" + total + " run-checks checks passed");
  process.exit(failed ? 1 : 0);
})();
