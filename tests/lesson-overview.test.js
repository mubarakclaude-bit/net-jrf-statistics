#!/usr/bin/env node
/* A lesson's own page (src/45-learn.js) and what it is built from, over every lesson in seed/.
 *   1. every Statistics lesson has a complete overview, short enough to read at a glance, and its route leads to real sections
 *   2. the sittings hold every core section once, in order, and none is far too long
 *   3. a "section N" inside a lesson names a section that exists
 *   4. a wrong typed answer is told only what the two numbers show, and never the answer
 * Run: node tests/lesson-overview.test.js   (exit 1 on any failure). No browser and no build needed. */
const fs = require("fs"), path = require("path"), ROOT = path.join(__dirname, "..");
const learn = fs.readFileSync(path.join(ROOT, "src", "45-learn.js"), "utf8");
const cut = (a, b) => { const i = learn.indexOf(a), j = learn.indexOf(b, i); if (i < 0 || j < 0) { console.error("FAILED: not found: " + a); process.exit(1); } return learn.slice(i, j); };
const { sittings } = Function(cut("const SITMIN", "function nextUnread") + "\nreturn {sittings};")();
const { whyMissed, plainNum } = Function(cut("function plainNum", "function scCompletion") + "\nreturn {whyMissed, plainNum};")();
let failed = 0;
const check = (name, ok, detail) => { if (!ok) failed++; console.log((ok ? "PASS " : "FAIL ") + name + (ok ? "" : "  - " + detail)); };
const words = t => (String(t).match(/\S+/g) || []).length;
const missing = [], sit = [], refs = [], leak = []; let n = 0, blanks = 0;
for (const f of fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f))) {
  const L = JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")), O = L.overview, at = m => missing.push(f + ": " + m);
  if (!/^pe\d/.test(L.moduleId)) {
    n++;
    if (!O) at("no overview");
    else {
      if (words(O.idea) > 26) at("idea over 26 words");
      if (words(O.why) > 22) at("why over 22 words");
      if (words(O.levelWhy) > 18) at("levelWhy over 18 words");
      if (words(O.look.note) > 34) at("note over 34 words");
      if (O.look.rows.length < 1 || O.look.rows.length > 4) at("1 to 4 rows");
    }
  }
  if (O) {
    const pos = O.route.map(r => L.scenes.findIndex(s => s.id === r[0]));
    if (pos.includes(-1) || new Set(pos).size !== pos.length) at("route");
    if (pos.some(p => p >= 0 && L.scenes[p].kind === "quiz")) at("route names the test, which is added by the page");
    if (O.route.length < 4 || O.route.length > 7) at("route of 4 to 7 steps");
  }
  const G = sittings(L), flat = G.flatMap(g => g.list.map(o => o.k)), core = L.scenes.map((s, k) => k).filter(k => L.scenes[k].kind !== "quiz" && !L.scenes[k].ext);
  if (String(flat) !== String(core)) sit.push(f + " sections"); 
  if (G.some(g => g.mins > 35)) sit.push(f + " " + G.map(g => g.mins));
  for (const m of JSON.stringify(Object.assign({}, L, { provenance: "", refs: [] })).matchAll(/\b[Ss]ections? (\d+)(?![\d(A-Z]|\.\d)/g))
    if (L.moduleId !== "official" && +m[1] > L.scenes.length) refs.push(f + " " + m[0]);
  for (const s of L.scenes) for (const st of s.steps || []) if (st.blank) {
    blanks++;
    for (const g of ["0.123", "zzz", "-" + st.blank.answer]) { const w = whyMissed(g, st.blank); if (String(st.blank.answer).length > 3 && w.includes(st.blank.answer)) leak.push(f + " " + s.id); }
  }
}
check("every Statistics lesson opens with a complete overview (" + n + ")", n === 130 && !missing.length, missing.length + ": " + missing.slice(0, 6).join(" | "));
check("sittings hold every core section once, 35 minutes at most", !sit.length, sit.length + ": " + sit.slice(0, 6).join(" | "));
check("a section number points inside the lesson", !refs.length, refs.slice(0, 6).join(" | "));
check("a wrong answer never shows the answer (" + blanks + " blanks)", blanks > 100 && !leak.length, leak.slice(0, 5).join(", "));
const say = (g, a) => whyMissed(g, { answer: a });
check("numbers are read as typed", plainNum("3/4") === 0.75 && plainNum("−2.5") === -2.5 && plainNum("40%") === 0.4 && plainNum("λ̂ = 0.5") === 0.5 && plainNum("n/2") === null, "plainNum");
check("a sign slip is named", /sign is not/.test(say("-2.5", "2.5")), say("-2.5", "2.5"));
check("an upside-down ratio is named", /upside down/.test(say("4", "0.25")), say("4", "0.25"));
check("a missing square root is named", /square root is missing/.test(say("16", "4")), say("16", "4"));
check("percent for proportion is named", /percent/.test(say("40", "0.4")), say("40", "0.4"));
check("rounding is named", /Very close/.test(say("1.98", "1.96")), say("1.98", "1.96"));
check("anything else is not guessed at", /which numbers go into/.test(say("7", "2.5")) && /signs, the brackets/.test(say("x + 1", "x − 1")), "wrong message");
process.exit(failed ? 1 : 0);
