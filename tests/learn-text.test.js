#!/usr/bin/env node
/* Teaching text in Learn (src/45-learn.js: teachHTML), over every lesson in seed/.
 *   1. no character of any paragraph, theory block, refresher or scenario is added, lost or moved by the layout
 *   2. an authored line break is never run into the line before it
 *   3. a long paragraph is shown as short ones; only a single long sentence may stay long
 *   4. every entry of Ways to remember is shown, whether it is a string or {hook, why}
 * Run: node tests/learn-text.test.js   (exit 1 on any failure). No browser and no build needed. */
const fs = require("fs"), path = require("path"), ROOT = path.join(__dirname, "..");
const read = f => fs.readFileSync(path.join(ROOT, "src", f), "utf8");
const learn = read("45-learn.js"), from = learn.indexOf("const TEACHMAX"), to = learn.indexOf("function paras(");
if (from < 0 || to < from) { console.error("FAILED: teachHTML not found in src/45-learn.js"); process.exit(1); }
const api = Function(read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\n" + learn.slice(from, to) +
  "\nreturn {formulaHTML, partLines, partsHTML, teachHTML, teachParts, wordsIn, mathBare, mathVis, chainLines, TEACHMAX};")();
let failed = 0;
const check = (name, ok, detail) => { if (!ok) failed++; console.log((ok ? "PASS " : "FAIL ") + name + (ok ? "" : "  - " + detail)); };
const texts = [], asked = [], guided = [];
for (const f of fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f))) {
  for (const sc of JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")).scenes) {
    const add = a => (a || []).forEach(t => texts.push([f + " " + sc.id, t]));
    if (sc.kind !== "summary") add(sc.body);
    if (sc.kind === "guided") guided.push([f + " " + sc.id, sc]);
    asked.push(...[sc.problem, sc.after, sc.answer, sc.check, ...(sc.steps || []).concat(sc.solution || []).map(s => s.why)].filter(Boolean).map(t => [f + " " + sc.id, t]));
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
// A typed blank: the accepted texts always pass; a part that says something else never does (25 Dec 2026)
const bFrom = learn.indexOf("const BLANKNEG="), bTo = learn.indexOf("const TEACHMAX");
const blankOK = Function(learn.slice(bFrom, bTo) + "\nreturn blankOK;")(), refused = [], taken = []; let nBlanks = 0;
for (const f of fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f)))
  for (const sc of JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")).scenes) (sc.steps || []).forEach((st, i) => {
    if (!st.blank) return; nBlanks++; const all = [st.blank.answer].concat(st.blank.accept || []);
    all.forEach(a => { if (!blankOK(a, all)) refused.push(f + " " + i + ": " + a); });
  });
check("every accepted answer to a blank is accepted (" + nBlanks + " blanks)", nBlanks > 400 && !refused.length, refused.slice(0, 3).join(" | "));
for (const [typed, a, want] of [["alpha/2", "alpha not alpha/2", false], ["alpha", "alpha not alpha/2", false], ["admissible", "it is inadmissible, by the James-Stein estimator", false],
  ["invertible", "stationary but not invertible", false], ["not invertible", "θ₁ + θ₂ = 1.0, not < 1 — NOT invertible", false], ["NOT INVERTIBLE", "1.0 — not invertible", true], ["x/λ²", "−x/λ²", false], ["5.03", "55.03", false],
  ["s/√n", "(−∞, x̄ + t(α, n − 1) s/√n)", false], ["n - 1)", "t(α, n − 1)", false], ["55.03", "(−∞, 55.03)", true], ["the test continues", "S₅ = 4, and since the boundary is 4.541 the test continues", true],
  ["= 0.75", "p = 0.75", true], ["0.75", "p(1 − p) = 0.75", true], ["constant risk", "yes, because it has constant risk", true], ["", "x", false], ["can't", "cannot attain it", false], ["is unknown", "it is unknown", true]])
  if (blankOK(typed, [a]) !== want) taken.push(JSON.stringify(typed) + " for " + JSON.stringify(a) + " should be " + want);
check("a part of an answer passes only if it says the same thing", !taken.length, taken.join(" | "));
// Ways to remember: an entry is a plain string (the current standard) or {hook, why} (the older shape)
const tFrom = learn.indexOf("function tricksHTML("), tTo = learn.indexOf("\nfunction ", tFrom + 1);
const aids = Function(read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\nconst askBox=()=>'',reqBox=()=>'',examName=()=>'';\n" + learn.slice(tFrom, tTo) + "\nreturn {tricksHTML, richText};")();
const blank = [], shapes = { string: 0, object: 0 };
for (const f of fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f))) {
  const les = JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")), h = aids.tricksHTML(les, null);
  for (const x of les.revision.tricks) {
    shapes[typeof x]++;
    const inner = typeof x === "string" ? "<b>" + aids.richText(x) + "</b>" : "<b>" + aids.richText(x.hook) + "</b><span>" + aids.richText(x.why) + "</span>";
    if (!h.includes('<div class="trick">' + inner + "</div>")) blank.push(f + ": " + (x.hook || x));
  }
}
check("every way to remember is shown (" + shapes.string + " strings, " + shapes.object + " with a reason)", shapes.string > 400 && shapes.object > 50 && !blank.length, blank.length + ": " + blank.slice(0, 3).join(" | "));
check("an initial does not end a sentence", api.teachParts("The design is due to J. Neyman. " + "Words fill this sentence up. ".repeat(14).trim())[0].startsWith("The design is due to J. Neyman."), "split after J.");
check("a chain breaks at relations, not inside brackets", api.chainLines("Var(aX₁ + (1 − a)X₂) = a²σ² + (1 − a)²σ² = σ²[a² + (1 − a)²]").length === 2, "wrong lines");
check("aT₁ + (1 − a)T₂ stays in one formula", /<span class="dm">aT₁ \+/.test(api.teachHTML("They differ by this. aT₁ + (1 − a)T₂ = T₂ + a(T₁ − T₂), and more follows.")), api.teachHTML("They differ by this. aT₁ + (1 − a)T₂ = T₂ + a(T₁ − T₂), and more follows."));
check("a formula block sets its result on its own line", /class="dm/.test(api.teachHTML("Var(η) ≤ Var(δ) for every θ.", true)), "inline");
const bad = asked.filter(([, t]) => api.mathBare(api.mathVis(api.partsHTML(t))) !== api.mathBare(t));
check("problems, reasons, takeaways and answers keep every character (" + asked.length + ")", asked.length > 1500 && !bad.length, bad.length + ": " + bad.slice(0, 4).map(x => x[0]).join(", "));
const parts = asked.filter(([, t]) => /^\(b\) /m.test(api.partLines(t))).length;
check("questions in parts show one part to a line (" + parts + ")", parts > 100, parts);
check("(b) in running text is not a part", api.partLines("Use (a) as in (b) above, where f(a) = 1.") === "Use (a) as in (b) above, where f(a) = 1.", api.partLines("Use (a) as in (b) above, where f(a) = 1."));
check("a working with line breaks shows one relation to a line", (api.formulaHTML("G = 120\nCF = 120²/12 = 1200").match(/class="fline"/g) || []).length === 2, api.formulaHTML("G = 120\nCF = 120²/12 = 1200"));
check("a matrix named A stays inside its product", /&#39; A \(.*− ψ₀\),<\/span> with A/.test(api.teachHTML("Wald: W = n (ψ̂ − ψ₀)' A (ψ̂ − ψ₀), with A evaluated at the MLE.")), api.teachHTML("Wald: W = n (ψ̂ − ψ₀)' A (ψ̂ − ψ₀), with A evaluated at the MLE."));
check("a limit is not cut before its arrow", !/dm">→/.test(api.teachHTML("Hence nVar(ȳₙ) → γ₀ + 2Σγₖ = Σ(k=−∞..∞)γₖ. Without summability the argument fails.")), "formula starts at the arrow");
// the shown solution of a guided problem: every step's reason is on the page (it used to be dropped)
const gFrom = learn.indexOf("function scGuided("), gTo = learn.indexOf("\nfunction ", gFrom + 1);
const scGuided = Function("S", read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\n" + learn.slice(from, to) + "\n" + learn.slice(gFrom, gTo) + "\nreturn scGuided;");
const hidden = []; let reasons = 0;
for (const [id, sc] of guided) {
  const shown = scGuided({ learn: { solShown: { [sc.id]: 1 } } })(sc), closed = scGuided({ learn: {} })(sc);
  const why = sc.solution.filter(s => s.why); reasons += why.length;
  if ((shown.match(/class="wy"/g) || []).length !== why.length || why.some(s => !shown.includes(api.partsHTML(s.why))) || /class="wy"/.test(closed)) hidden.push(id);
}
check("a guided solution shows the reason of every step (" + reasons + "), only once it is opened", reasons > 400 && !hidden.length, hidden.length + ": " + hidden.slice(0, 4).join(", "));
check("a product of bracketed fractions keeps its brackets; a lone one drops them", /\(<span class="frac">/.test(api.teachHTML("It is (1/2)(1/3) here.")) && !/\(<span class="frac">/.test(api.teachHTML("It is (1/2) here.")), "brackets");
// a real-world case: every paragraph under its heading, and the answer closed until it is asked for
const lf = learn.replace(/\r/g, ""), caseSrc = lf.slice(lf.indexOf("function scenarioHTML("), lf.indexOf("/* An explore scene has one of"));
const scenarioHTML = Function("S", read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\n" + learn.slice(from, to) + "\n" + caseSrc + "\nreturn scenarioHTML;");
const wrong = []; let cases = 0;
for (const f of fs.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f)))
  for (const sc of JSON.parse(fs.readFileSync(path.join(ROOT, "seed", f), "utf8")).scenes) {
    const c = sc.scenario; if (!c) continue; cases++;
    const shut = scenarioHTML({ learn: {} })(sc), read1 = scenarioHTML({ learn: { scen: { [sc.id]: 1 } } })(sc), told = scenarioHTML({ learn: { scen: { [sc.id]: 1 }, scenA: { [sc.id]: 1 } } })(sc);
    const ans = c.answer && api.partsHTML(c.answer);
    if (shut.includes("scenbody") || c.body.some(b => !read1.includes(api.teachHTML(b))) || (read1.match(/<li>/g) || []).length !== c.body.length - 1 ||
      (c.close && !read1.includes(api.teachHTML(c.close))) || (ans && (read1.includes('class="scenans"') || !told.includes(ans)))) wrong.push(f + " " + sc.id);
  }
check("a real-world case shows every paragraph, and its answer only when asked (" + cases + ")", cases > 250 && !wrong.length, wrong.length + ": " + wrong.slice(0, 4).join(", "));
// layout that folds text: nothing is dropped when a section is divided into ideas, or a summary point or a chart task is opened
{
  const F = require("fs"), wordsIn = api.wordsIn, pick = (a, b) => learn.slice(learn.indexOf(a), learn.indexOf(b, learn.indexOf(a)));
  const L = Function("wordsIn", pick("const IDEASPLIT", "function scTheory") + pick("const SUMLONG", "function summaryPoint") + "return {ideasOf, splitSentences, IDEASPLIT};")(wordsIn);
  const bad = [], cutup = []; let divided = 0;
  for (const f of F.readdirSync(path.join(ROOT, "seed")).filter(f => /^lesson_.*\.json$/.test(f)))
    for (const sc of JSON.parse(F.readFileSync(path.join(ROOT, "seed", f), "utf8")).scenes) {
      if (sc.kind === "theory") {
        const G = L.ideasOf(sc); if (G.length > 1) divided++;
        if (G.flat().join() !== sc.blocks.map((b, i) => i).join() || G.some(g => !g.length)) bad.push(f + " " + sc.id);
      }
      if (sc.kind === "summary" || sc.kind === "explore") for (const t of sc.body || [])
        if (L.splitSentences(t).join("").replace(/\s/g, "") !== t.replace(/\s/g, "")) cutup.push(f + " " + sc.id);
    }
  check("a section shown one idea at a time keeps every block, in order (" + divided + " divided)", divided > 50 && !bad.length, bad.slice(0, 5).join(", "));
  check("a summary point or a chart task keeps every sentence", !cutup.length, cutup.slice(0, 5).join(", "));
}
// notation: what is typed on one line is set as it is written on paper, with no character changed
{
  const S = (t, re, not) => { const h = api.formulaHTML(t); return re.test(h) && !(not && not.test(h)) && api.mathBare(api.mathVis(h)) === api.mathBare(t); };
  check("a matrix in a worked step is set as a matrix, an augmented one with its rule", S("[A|b] = [[1, 1|3], [1, −1|1]]", /class="mc maug"/), api.formulaHTML("[A|b] = [[1, 1|3], [1, −1|1]]"));
  check("M/M/1, km/h and a pair of years are not fractions", S("M/M/1 at 60 km/h in 1933/1934", /M\/M\/1/, /class="frac/) && S("ρ = λ/μ", /class="frac/), api.formulaHTML("M/M/1 at 60 km/h"));
  check("the brackets of a vector over a number stay", S("z = (1, −1, 1)/√3", />\(</) || S("z = (1, −1, 1)/√3", /\(1/), api.formulaHTML("z = (1, −1, 1)/√3"));
  check("∞ stands above the sum sign", S("Σₖ₌₀∞pₖ", /<span class="bhi">∞/) && S("Σ(k = −∞ to ∞) γₖ", /<span class="bhi">∞/), api.formulaHTML("Σₖ₌₀∞pₖ"));
  check("words around a formula stay a sentence", !/fnum">[^<]*series/.test(api.formulaHTML("the series becomes Σtⁿ / ((n+1)(n+2)), a power series in t")), api.formulaHTML("the series becomes Σtⁿ / ((n+1)(n+2)), a power series in t"));
}
// vcheck.js: an explore scene is about its own subject, and a drawing sits where the app shows it
{
  const cp = require("child_process"), os = require("os"), F = require("fs"), P = require("path"), ROOT = P.join(__dirname, "..");
  const run = edit => { const L = JSON.parse(F.readFileSync(P.join(ROOT, "seed/lesson_rg1.json"), "utf8")); edit(L);
    const f = P.join(F.mkdtempSync(P.join(os.tmpdir(), "vc-")), "lesson_rg1.json"); F.writeFileSync(f, JSON.stringify(L));
    const r = cp.spawnSync("node", ["vcheck.js", f], { cwd: ROOT, encoding: "utf8" }); return r.stdout + r.stderr; };
  const ex = L => L.scenes.find(s => s.kind === "explore");
  check("an explore scene may carry its own playable drawing", !/\(explore\)/.test(run(() => {})), "refused");
  check("a slider from another subject is refused", /belongs to another subject/.test(run(L => { ex(L).viz = { type: "rank-null" }; })), "accepted");
  check("an explore scene with nothing to change is refused", /nothing to change/.test(run(L => { ex(L).visuals.forEach(v => { delete v.frames; }); })), "accepted");
  check("a drawing placed after a paragraph that is never shown is refused", /shows no paragraphs/.test(run(L => { L.scenes.find(s => s.kind === "guided").visuals = [Object.assign({}, ex(L).visuals[0], { id: "x", at: 0 })]; })), "accepted");
}
process.exit(failed ? 1 : 0);
