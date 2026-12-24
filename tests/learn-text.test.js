#!/usr/bin/env node
/* Teaching text in Learn (src/45-learn.js: teachHTML), over every lesson in seed/.
 *   1. no character of any paragraph, theory block, refresher or scenario is added, lost or moved by the layout
 *   2. an authored line break is never run into the line before it
 *   3. a long paragraph is shown as short ones; only a single long sentence may stay long
 * Run: node tests/learn-text.test.js   (exit 1 on any failure). No browser and no build needed. */
const fs = require("fs"), path = require("path"), ROOT = path.join(__dirname, "..");
const read = f => fs.readFileSync(path.join(ROOT, "src", f), "utf8");
const learn = read("45-learn.js"), from = learn.indexOf("const TEACHMAX"), to = learn.indexOf("function paras(");
if (from < 0 || to < from) { console.error("FAILED: teachHTML not found in src/45-learn.js"); process.exit(1); }
const api = Function(read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\n" + learn.slice(from, to) +
  "\nreturn {teachHTML, teachParts, wordsIn, mathBare, mathVis, chainLines, TEACHMAX};")();
let failed = 0;
const check = (name, ok, detail) => { if (!ok) failed++; console.log((ok ? "PASS " : "FAIL ") + name + (ok ? "" : "  - " + detail)); };
const texts = [];
for (const f of fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f))) {
  for (const sc of JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")).scenes) {
    const add = a => (a || []).forEach(t => texts.push([f + " " + sc.id, t]));
    if (sc.kind !== "summary") add(sc.body);
    add((sc.blocks || []).map(b => b.body)); add(sc.scenario && sc.scenario.body);
    (sc.items || []).forEach(i => add(Array.isArray(i.refresh) ? i.refresh : i.refresh ? [i.refresh] : []));
  }
}
const lost = [], ran = [], long = [];
for (const [id, t] of texts) {
  const h = api.teachHTML(t);
  if (api.mathBare(api.mathVis(h)) !== api.mathBare(t)) lost.push(id);
  if ((h.match(/<p[ >]/g) || []).length < t.split(/\n+/).filter(x => x.trim()).length) ran.push(id);
  for (const line of t.split(/\n+/)) for (const p of api.teachParts(line.trim()))
    if (api.wordsIn(p) > 75 && /[.!?]\s+[A-Z][a-z]/.test(p.replace(/\([^)]*\)/g, ""))) long.push(id + ": " + p.slice(0, 60));
}
check("layout keeps every character (" + texts.length + " texts)", texts.length > 5000 && !lost.length, lost.length + ": " + lost.slice(0, 5).join(", "));
check("every authored line break is shown", !ran.length, ran.slice(0, 5).join(", "));
check("long paragraphs are broken between sentences", !long.length, long.length + ": " + long.slice(0, 4).join(" | "));
check("an initial does not end a sentence", api.teachParts("The design is due to J. Neyman. " + "Words fill this sentence up. ".repeat(14).trim())[0].startsWith("The design is due to J. Neyman."), "split after J.");
check("a chain breaks at relations, not inside brackets", api.chainLines("Var(aX₁ + (1 − a)X₂) = a²σ² + (1 − a)²σ² = σ²[a² + (1 − a)²]").length === 2, "wrong lines");
check("aT₁ + (1 − a)T₂ stays in one formula", /<span class="dm">aT₁ \+/.test(api.teachHTML("They differ by this. aT₁ + (1 − a)T₂ = T₂ + a(T₁ − T₂), and more follows.")), api.teachHTML("They differ by this. aT₁ + (1 − a)T₂ = T₂ + a(T₁ − T₂), and more follows."));
check("a formula block sets its result on its own line", /class="dm/.test(api.teachHTML("Var(η) ≤ Var(δ) for every θ.", true)), "inline");
process.exit(failed ? 1 : 0);
