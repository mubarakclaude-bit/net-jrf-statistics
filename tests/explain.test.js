#!/usr/bin/env node
/* Explanations in the Question bank, drill and mock review (src/52-bank.js: explSplit, explHTML, srcKeyOf,
 * lessonsFor, learnRow), against the real seed and the built lesson index.
 *
 *   1. meta/lessons carries each lesson's anchors as "paper:q" keys (tools/seed-docs.js)
 *   2. every June 2026 question, and every variant built on one, resolves to at least one lesson
 *   3. explSplit never loses, adds or reorders text: body + tagged sentences rebuild the original
 *   4. explHTML keeps every visible character of every bank explanation (formula layout is display only)
 *   5. every other bank question links through its topic (lesson ids) or, for a variant, its source question
 *   6. learnRow renders one button per lesson, at most two, each opening the lesson by topic id
 * Run:  npm run build && node tests/explain.test.js   (exit 1 on any failure). No browser needed. */
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, ".."), SITE = path.join(ROOT, "site");
if (!fs.existsSync(path.join(SITE, "data.json"))) { console.error("FAILED: site/ is not built. Run: npm run build"); process.exit(2); }
const results = [];
const check = (name, ok, detail) => { results.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + name + (ok || !detail ? "" : "  — " + detail)); };

const data = JSON.parse(fs.readFileSync(path.join(SITE, "data.json"), "utf8"));
const docs = data.docs || data;
const read = f => fs.readFileSync(path.join(ROOT, "src", f), "utf8");
// The helpers under test, with the real esc and the real formula renderer. topNo needs the catalog numbering, which is
// not what is tested here, so it is stubbed.
const S = { lessonIdx: docs["meta/lessons"], bank: {} };
// the bank as the app holds it once every module is loaded: S.bank[moduleId] = items, each carrying its set's source
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/")))
  (S.bank[docs[k].moduleId] = S.bank[docs[k].moduleId] || []).push(...docs[k].items.map(q => ({ ...q, source: docs[k].source })));
const api = Function("S", "topNo",
  read("12-utils.js").split("\n")[2] + "\n" + read("32-math.js") + "\n" + read("30-viz.js") + "\n" + read("52-bank.js").slice(read("52-bank.js").indexOf("const XTAGS")) +
  "\nreturn {esc, richText, mathBare, mathVis, explSplit, explHTML, srcKeyOf, lessonsFor, learnRow, workHTML, vizHTML, vizShow, explainQ, VIZ};")(S, () => "");

/* 1 */
const T = S.lessonIdx.topics;
const anchored = Object.keys(T).filter(t => (T[t].anchors || []).length);
check("meta/lessons lists anchors as paper:q keys", anchored.length > 0 && anchored.every(t => T[t].anchors.every(k => /^[a-z0-9]+:\d+$/.test(k))),
  anchored.length + " lessons with anchors");

/* 2 */
const paper = docs["qsets/pyq_j26_full"];
const noLesson = paper.items.filter(q => !api.lessonsFor({ ...q, source: paper.source }).length).map(q => q.id);
check("all 50 June 2026 questions have a lesson", paper.items.length === 50 && !noLesson.length, noLesson.join(" "));
const variants = Object.keys(docs).filter(k => /^qsets\/[a-z]+_pyq_variants$/.test(k));
let vTotal = 0; const vMiss = [];
for (const k of variants) for (const q of docs[k].items) { vTotal++; if (!api.lessonsFor(q).length) vMiss.push(q.id); }
check("every June 2026 variant (" + vTotal + ") has a lesson", vTotal >= 500 && !vMiss.length, vMiss.slice(0, 5).join(" "));
// Every bank question links to a lesson, except those on topics the syllabus has no lesson for.
const NO_LESSON = /^(Descriptive statistics|Real analysis: countable)/;
const bankMiss = [];
let bankTotal = 0;
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/") && !k.endsWith("_mastery"))) for (const q of docs[k].items) {
  bankTotal++;
  if (!api.lessonsFor({ ...q, source: docs[k].source }).length && !NO_LESSON.test(q.topic || "")) bankMiss.push(q.id);
}
check("every Question bank question (" + bankTotal + ") links to a lesson, unless no lesson covers its topic", !bankMiss.length, bankMiss.slice(0, 8).join(" "));
const viaSrc = docs["qsets/stochastic_j26rs_pyq_variants"].items[0];
check("a variant known only by its source's official ID takes the source's lessons",
  !viaSrc.topic.includes("-t") && api.lessonsFor(viaSrc).length > 0);
check("a topic naming several lessons links to each", api.lessonsFor({ id: "x", topic: "inference-t2 · inference-t3 · UMVU" }).map(e => e[0]).join() === "inference-t2,inference-t3");
check("a question with no source has no lesson link", api.lessonsFor({ id: "x1", source: "variant" }).length === 0 && api.learnRow({ id: "x1" }) === "");

/* 3 and 4, over every explanation in every question set */
let n = 0, lost = [], drift = [], tagged = 0;
const norm = s => String(s).replace(/\s+/g, " ").trim();
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items || []) {
  const e = q.explanation; if (!e) continue; n++;
  const x = api.explSplit(e);
  tagged += x.tags.length;
  // rebuild: body sentences in place, tagged sentences carry their label back
  const parts = norm(e).split(/(?<=[.!?])\s+(?=[A-Z(“"'])/);
  const rebuilt = parts.filter(p => !/^(Shortcut|Trap|Check):\s*\S/.test(p)).join(" ");
  if (norm(x.body) !== rebuilt) lost.push(q.id);
  const tagText = x.tags.map(t => t[0] + ": " + t[1]);
  if (tagText.some(t => parts.indexOf(t) < 0)) lost.push(q.id);
  const html = api.explHTML(e);
  const vis = api.mathBare(api.mathVis(html.replace(/<b>(Shortcut|Trap|Check)<\/b>/g, "")));
  // richText's own guarantee: what is shown equals the source text (it compares against the raw string)
  if (vis !== api.mathBare(x.body + x.tags.map(t => t[1]).join(""))) drift.push(q.id);
}
check("explSplit keeps every sentence, in order (" + n + " explanations, " + tagged + " tagged sentences)", !lost.length, lost.slice(0, 5).join(" "));
check("explHTML keeps every visible character", !drift.length, drift.slice(0, 5).join(" "));
const sample = api.explSplit("ρ₂ = 0.25. Trap: the sign. Shortcut: factor (1 − B). Official answer C.");
check("tags are lifted and the rest stays in order",
  sample.body === "ρ₂ = 0.25. Official answer C." && sample.tags.length === 2 && sample.tags[0][0] === "Trap" && sample.tags[1][0] === "Shortcut");
check("a sentence that only mentions a trap is not a tag", api.explSplit("This is the usual trap: careful.").tags.length === 0);

/* worked steps and charts (q.work, q.viz) */
const worked = [];
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items || []) if (q.work || q.viz) worked.push(q);
const vizBad = [], showBad = [], workBad = [];
for (const q of worked) {
  if (q.viz) {
    const C = api.VIZ[q.viz.type];
    if (!C) { vizBad.push(q.id + " (no chart " + q.viz.type + ")"); continue; }
    const o = C.draw(C.init(q.viz));
    if (!o.svg || /NaN|undefined|Infinity/.test(o.svg)) vizBad.push(q.id);
    const labels = (o.read || []).map(r => String(r[0]));
    api.vizShow(q.viz).forEach(l => { if (labels.indexOf(l) < 0) showBad.push(q.id + ": " + l); });
    if (!api.vizHTML(q).includes("<svg")) vizBad.push(q.id + " (not rendered)");
  }
  if (q.work && (api.workHTML(q).match(/<li>/g) || []).length !== q.work.length) workBad.push(q.id);
}
check("every chart in the bank exists and draws without NaN (" + worked.filter(q => q.viz).length + " charts)", worked.length > 0 && !vizBad.length, vizBad.slice(0, 5).join(" "));
check("every readout a chart asks to show exists", !showBad.length, showBad.slice(0, 5).join("; "));
check("every worked solution renders one numbered step per entry (" + worked.filter(q => q.work).length + ")", !workBad.length, workBad.slice(0, 5).join(" "));
const wq = worked.find(q => q.work && q.viz && /Trap:/.test(q.explanation));
const wh = api.explainQ(wq), at = s => wh.indexOf(s);
check("a worked explanation reads summary, steps, chart, then the notes",
  at('<ol class="xwork">') > 0 && at('<ol class="xwork">') < at('class="vizbox xviz"') && at('class="vizbox xviz"') < at('class="xtag'));
check("a step's label is shown in bold", /<li><b>[A-Z][^<]*<\/b> /.test(api.workHTML(wq)) && /^<ol class="xwork"><li><b>Identify<\/b> /.test(api.workHTML({ work: ["Identify: x.", "y"] })));
const steps = api.workHTML({ work: ["Equal: B.", "Settle statement A (true: r).", "Only one is left: an MA(1).", "Rule: r = 0."] });
check("a sentence with a colon in it keeps its colon and is not taken for a label",
  ["Equal: B.", "A (true: r).", "is left: an MA(1)."].every(t => steps.includes(t)) && (steps.match(/<b>/g) || []).length === 1 && steps.includes("<b>Rule</b>"), steps);
check("a question without work or viz renders exactly as before", api.explainQ({ explanation: "A. Trap: b." }) === api.explHTML("A. Trap: b."));

/* 4b: one string the formula renderer cannot handle would blank the whole question, so render every one of them */
const drawBad = []; let drawn = 0;
const drawAll = (v, id) => {
  if (typeof v === "string") { drawn++; try { api.richText(v); } catch (e) { drawBad.push(id + ": " + v.slice(0, 60)); } }
  else if (v && typeof v === "object") for (const k in v) drawAll(v[k], v.id || id);
};
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) drawAll(docs[k].items, k);
check("the formula renderer handles every string in the bank (" + drawn + ")", drawn > 10000 && !drawBad.length, drawBad.slice(0, 5).join("; "));
let nested; try { nested = api.richText("(z_{\u03b1/ 2}\u03c3/\u221an)"); } catch (e) { nested = "threw " + e.message; }
check("a bracket inside a bracket that does not parse falls back to plain text", api.mathBare(api.mathVis(nested)) === api.mathBare("(z_{\u03b1/ 2}\u03c3/\u221an)"), nested);

/* 4c: subscripts typed with an underscore end where the mathematics says they do */
const plainSub = t => api.richText(t).replace(/<span class="ovr[^>]*>(.)<span class="ovrm">(.)<\/span><\/span>/gu, "$1$2").replace(/<span class="fnum">/g, "[").replace(/<\/span><span class="fden">/g, " over ").replace(/<\/span><\/span>/g, "]")
  .replace(/<sub>/g, "‹").replace(/<\/sub>/g, "›").replace(/<sup>/g, "^").replace(/<[^>]+>/g, "");
const SUBS = {
  "z_ασ/√n": "[z‹α›σ over √n]", "t_{n−1,α/2}S/√n": "[t‹n−1,α/2›S over √n]", "z_(α/2)": "z‹α/2›", "X_(n/2)": "X‹(n/2)›", "X_(1)+2": "X‹(1)›+2",
  "N_hS_h": "N‹h›S‹h›", "W_hȳ_h": "W‹h›ȳ‹h›", "X′P_ZX": "X′P‹Z›X", "M_XM_Y": "M‹X›M‹Y›", "S_XY/S_XX": "[S‹XY› over S‹XX›]",
  "SS_Total": "SS‹Total›", "MS_Tr/MS_E": "[MS‹Tr› over MS‹E›]", "β̂_2SLS": "β̂‹2SLS›", "π_iπ_j−π_ij": "π‹i›π‹j›−π‹ij›", "R_j²": "R‹j›²",
  "pu_{i+1}+qu_{i−1}": "pu‹i+1›+qu‹i−1›", "sup_θ R": "sup‹θ› R", "x_i^2": "x‹i›^2",
  "(X′P_ZX)⁻¹σ²_N/n": "[(X′P‹Z›X)⁻¹σ²‹N› over n]", "Σ(−1)ⁿ⁺¹/n": "[Σ(−1)ⁿ⁺¹ over n]", "Σ⁻¹/²WΣ⁻¹/²": "Σ⁻¹/²WΣ⁻¹/²",
  "M|x−a|ⁿ⁺¹/(n+1)!": "M|x−a|ⁿ⁺¹/(n+1)!", "3ⁿ/3ⁿ⁺¹": "[3ⁿ over 3ⁿ⁺¹]", "V(ȳ_st)/S_h²": "[V(ȳ‹st›) over S‹h›²]", "nR²_aux": "nR²‹aux›", "λ̃/x̃": "[λ̃ over x̃]", "∫_ℝ": "∫‹ℝ›",
  "X₍ₙ/₂₎": "X₍ₙ/₂₎", "X₍(n+1)/2₎": "X₍(n+1)/2₎", "∫₀ˣ(y/x)": "∫₀ˣ[y over x]", "∫₀^(1/2)x²/4": "∫₀^[1 over 2][x² over 4]", "∫_{−∞}^{∞}x/2": "∫‹−∞›^∞[x over 2]", "∫₁/₂¹12x/5": "∫₁/₂¹[12x over 5]", "|1−θe^(−iω)|²/2": "|1−θe^−iω|²/2", "(1/n)²": "([1 over n])²", "(q/p)^i": "([q over p])^i",
  "nN_hS_h/(Σ_g N_gS_g)": "[nN‹h›S‹h› over (Σ‹g› N‹g›S‹g›)]",
  // not subscripts
  "seq_len(n)": "seq_len(n)", "tax_rate": "tax_rate", "_____": "_____", "RSS_ _____": "RSS_ _____", "verify_x.py": "verify_x.py",
  "https://a.in/x_1.pdf": "https://a.in/x_1.pdf", "\\sum_{i=1}^{n} x_i": "\\sum_{i=1}^{n} x_i",
};
const subBad = Object.keys(SUBS).filter(t => plainSub(t) !== SUBS[t]).map(t => t + " → " + plainSub(t));
check("subscripts are lowered, end in the right place, and code is left alone (" + Object.keys(SUBS).length + " forms)", !subBad.length, subBad.join("; "));
const accent = api.richText("X\u0304 and \u03b2\u0302_1/n");
check("a bar or hat is drawn over its letter, inside fractions too, and stays in the text",
  /class="ovr ovr-b ovr-t">X<span class="ovrm">\u0304</.test(accent) && /class="ovr ovr-h ovr-t">\u03b2<span class="ovrm">\u0302<\/span><\/span><sub>1</.test(accent) &&
  api.mathVis(accent) === "X\u0304 and \u03b2\u03021n", accent);
const subLost = [];
const eachText = (v, f) => { if (typeof v === "string") f(v); else if (v && typeof v === "object") for (const k in v) eachText(v[k], f); };
for (const k of Object.keys(docs).filter(k => /^(qsets|lessons)\//.test(k)))
  eachText(docs[k], t => { if (t.includes("_") && api.mathBare(api.mathVis(api.richText(t))) !== api.mathBare(t)) subLost.push(k + ": " + t.slice(0, 60)); });
check("no lesson or question text loses a character to a subscript", !subLost.length, subLost.slice(0, 3).join("; "));

/* 5 */
const two = paper.items.find(q => api.lessonsFor({ ...q, source: "pyq" }).length >= 2);
const row = api.learnRow({ ...two, source: "pyq" });
const btns = row.match(/data-topic="[a-z0-9]+-[a-z0-9]+"/g) || [];
check("learnRow shows one button per lesson, at most two, opening by topic id", btns.length === 2 && btns.every(b => T[b.slice(12, -1)]), row.slice(0, 120));

const failed = results.filter(r => !r).length;
console.log((failed ? "FAILED: " + failed : "all " + results.length) + " explanation checks" + (failed ? "" : " passed"));
process.exit(failed ? 1 : 0);
