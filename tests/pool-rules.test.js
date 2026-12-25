#!/usr/bin/env node
/* The question-format floors of a mastery pool follow the subject (tools/pool-rules.js), and vcheck.js applies them. */
const assert = require("assert"), fs = require("fs"), path = require("path"), os = require("os"), cp = require("child_process");
const ROOT = path.join(__dirname, ".."), { formatFloors, formatProblems } = require("../tools/pool-rules");
const cat = JSON.parse(fs.readFileSync(path.join(ROOT, "seed", "catalog.json"), "utf8"));
const pool = o => Object.entries(o).flatMap(([format, n]) => Array.from({ length: n }, () => ({ format })));
let n = 0; const t = (name, f) => { f(); n++; };
t("Statistics keeps 4 numerical and 2 multi-statement", () => assert.deepStrictEqual(formatFloors(cat, "inference"), { numeric: 4, multi: 2 }));
t("Paper 1 and an unknown module keep the original floors", () => { assert.deepStrictEqual(formatFloors(cat, "p1-research"), { numeric: 4, multi: 2 }); assert.deepStrictEqual(formatFloors(cat, "nope"), { numeric: 4, multi: 2 }); });
t("Physical Education needs match and order, and no numerical", () => assert.deepStrictEqual(formatFloors(cat, "pe2"), { match: 3, order: 3 }));
t("a factual pool passes for Physical Education and fails for Statistics", () => {
  const p = pool({ single: 14, match: 3, order: 3 });
  assert.deepStrictEqual(formatProblems(cat, "pe2", p), []);
  assert.deepStrictEqual(formatProblems(cat, "inference", p), ["fewer than 4 numeric items", "fewer than 2 multi items"]);
});
t("a Physical Education pool of single questions only is refused", () => assert.deepStrictEqual(formatProblems(cat, "pe2", pool({ single: 20 })), ["fewer than 3 match items", "fewer than 3 order items"]));
t("vcheck.js uses these floors: a Statistics lesson whose pool lost its numericals fails", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "poolrules-"));
  try {
    const L = JSON.parse(fs.readFileSync(path.join(ROOT, "seed", "lesson_np4.json"), "utf8")), set = L.scenes.find(s => s.kind === "quiz").setId;
    for (const d of ["src", "tools", "seed"]) fs.mkdirSync(path.join(dir, d));
    for (const f of ["vcheck.js", "src/62-gen.js", "tools/pool-rules.js", "seed/catalog.json", "seed/lesson_np4.json"]) fs.copyFileSync(path.join(ROOT, f), path.join(dir, f));
    const P = JSON.parse(fs.readFileSync(path.join(ROOT, "seed", set + ".json"), "utf8"));
    const run = () => { fs.writeFileSync(path.join(dir, "seed", set + ".json"), JSON.stringify(P)); return cp.spawnSync("node", ["vcheck.js", "seed/lesson_np4.json"], { cwd: dir, encoding: "utf8" }); };
    assert.strictEqual(run().status, 0);
    P.items.forEach(q => { if (q.format === "numeric") q.format = "single"; });
    const r = run(); assert.strictEqual(r.status, 1); assert(r.stdout.includes("fewer than 4 numeric items"), r.stdout);
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
});
console.log("pool rules: " + n + " checks passed");
