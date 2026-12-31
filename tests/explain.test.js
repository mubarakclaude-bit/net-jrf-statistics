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
  "\nreturn {esc, richText, formulaHTML, mathBare, mathVis, explSplit, explHTML, srcKeyOf, lessonsFor, learnRow, workHTML, vizHTML, vizShow, explainQ, VIZ, ESTK, displayText, stemHTML, elimHTML, optionSet, workParts, remindHTML, examNote};")(S, () => "");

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
// A subject other than Statistics may have question banks before its lessons are written: a question there needs a
// lesson only once its topic has one, but its topic must be a real one.
const cat = docs["meta/catalog"], otherTopics = new Set(cat.modules.filter(m => m.subject && m.subject !== "statistics").flatMap(m => m.topics.map(t => t.id || t[0])));
const awaiting = q => { const t = String(q.topic || "").split(" ")[0]; return otherTopics.has(t) && !T[t]; };
const bankMiss = [];
let bankTotal = 0;
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/") && !k.endsWith("_mastery"))) for (const q of docs[k].items) {
  bankTotal++;
  if (!api.lessonsFor({ ...q, source: docs[k].source }).length && !NO_LESSON.test(q.topic || "") && !awaiting(q)) bankMiss.push(q.id);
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
  const rebuilt = parts.filter(p => !/^(Shortcut|Trap|Check|Idea):\s*\S/.test(p)).join(" ");
  if (norm(x.body) !== rebuilt) lost.push(q.id);
  const tagText = x.tags.map(t => t[0] + ": " + t[1]);
  if (tagText.some(t => parts.indexOf(t) < 0)) lost.push(q.id);
  const html = api.explHTML(e);
  const vis = api.mathBare(api.mathVis(html.replace(/<b>(Shortcut|Trap|Check|Idea)<\/b>/g, "")));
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
  if (q.work && (api.workHTML(q).match(/<li>/g) || []).length !== api.workParts(q).steps.length) workBad.push(q.id);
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
const plainSub = t => api.richText(t).replace(/<span class="fb">([()])<\/span>/g, "$1").replace(/<span class="ovr[^>]*>(.)<span class="ovrm">(.)<\/span><\/span>/gu, "$1$2").replace(/<span class="fnum">/g, "[").replace(/<\/span><span class="fden">/g, " over ").replace(/<\/span><\/span>/g, "]")
  .replace(/<sub>/g, "‹").replace(/<\/sub>/g, "›").replace(/<sup>/g, "^").replace(/<[^>]+>/g, "");
const SUBS = {
  "z_ασ/√n": "[z‹α›σ over √n]", "t_{n−1,α/2}S/√n": "[t‹n−1,α/2›S over √n]", "z_(α/2)": "z‹α/2›", "X_(n/2)": "X‹(n/2)›", "X_(1)+2": "X‹(1)›+2",
  "N_hS_h": "N‹h›S‹h›", "W_hȳ_h": "W‹h›ȳ‹h›", "X′P_ZX": "X′P‹Z›X", "M_XM_Y": "M‹X›M‹Y›", "S_XY/S_XX": "[S‹XY› over S‹XX›]",
  "SS_Total": "SS‹Total›", "MS_Tr/MS_E": "[MS‹Tr› over MS‹E›]", "β̂_2SLS": "β̂‹2SLS›", "π_iπ_j−π_ij": "π‹i›π‹j›−π‹ij›", "R_j²": "R‹j›²",
  "pu_{i+1}+qu_{i−1}": "pu‹i+1›+qu‹i−1›", "sup_θ R": "sup‹θ› R", "x_i^2": "x‹i›^2",
  "(X′P_ZX)⁻¹σ²_N/n": "[(X′P‹Z›X)⁻¹σ²‹N› over n]", "Σ(−1)ⁿ⁺¹/n": "Σ[(−1)ⁿ⁺¹ over n]", "Σ⁻¹/²WΣ⁻¹/²": "Σ⁻¹/²WΣ⁻¹/²",
  "M|x−a|ⁿ⁺¹/(n+1)!": "M|x−a|ⁿ⁺¹/(n+1)!", "3ⁿ/3ⁿ⁺¹": "[3ⁿ over 3ⁿ⁺¹]", "V(ȳ_st)/S_h²": "[V(ȳ‹st›) over S‹h›²]", "nR²_aux": "nR²‹aux›", "λ̃/x̃": "[λ̃ over x̃]", "∫_ℝ": "∫‹ℝ›",
  "X₍ₙ/₂₎": "X₍ₙ/₂₎", "X₍(n+1)/2₎": "X₍(n+1)/2₎", "∫₀ˣ(y/x)": "∫₀ˣ[y over x]", "∫₀^(1/2)x²/4": "∫₀^[1 over 2][x² over 4]", "∫₀^∞x/2": "∫₀^∞[x over 2]", "∫_{−∞}^{∞}x/2": "∫‹−∞›^∞[x over 2]", "∫₁/₂¹12x/5": "∫₁/₂¹[12x over 5]", "|1−θe^(−iω)|²/2": "|1−θe^−iω|²/2", "(1/n)²": "([1 over n])²", "(q/p)^i": "([q over p])^i",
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

/* 4c2: a sum of fractions keeps its sign in front of the bar; a sum over a fixed number, a ratio of sums and a matrix Σ do not change */
const SUMS = {
  "Σ1/n": "Σ[1 over n]", "Σ1/(n(n+1))": "Σ[1 over n(n+1)]", "Σ(O − E)²/E": "Σ[(O − E)² over E]", "Σ(Oᵢ − Eᵢ)²/Eᵢ": "Σ[(Oᵢ − Eᵢ)² over Eᵢ]", "Σxⁿ/n!": "Σ[xⁿ over n!]",
  "Σyᵢ/πᵢ": "Σ[yᵢ over πᵢ]", "ΣW_h²S_h²/n_h": "Σ[W‹h›²S‹h›² over n‹h›]", "n(n+2)Σrⱼ²/(n−j)": "n(n+2)Σ[rⱼ² over (n−j)]", "∏1/(1 + xᵢ²)": "∏[1 over (1 + xᵢ²)]", "Σx^n/n!": "Σ[x^n over n!]",
  "(Σ1/n)²": "(Σ[1 over n])²", "½Σ1/n": "½Σ[1 over n]",
  "Σxᵢ/n": "[Σxᵢ over n]", "Σ(xᵢ − x̄)²/(n − 1)": "[Σ(xᵢ − x̄)² over (n − 1)]", "Σxy/Σx²": "[Σxy over Σx²]", "ΣXᵢYᵢ/ΣXᵢ²": "[ΣXᵢYᵢ over ΣXᵢ²]", "6Σd²/(n(n² − 1))": "[6Σd² over (n(n² − 1))]",
  "Σ/n": "[Σ over n]", "Σ⁻¹/(m − p − 1)": "[Σ⁻¹ over (m − p − 1)]", "t′Σₙt/2": "[t′Σₙt over 2]", "Σ₁₁/n": "[Σ₁₁ over n]", "nΣ̂/(n − 1)": "[nΣ̂ over (n − 1)]",
};
const sumSaid = t => plainSub(t).replace(/\((n\(n\+1\))\)/, "$1"), sumBad = Object.keys(SUMS).filter(t => sumSaid(t) !== SUMS[t]).map(t => t + " → " + sumSaid(t));
check("the sign of a sum of fractions stands in front of the fraction, and no other sum moves (" + Object.keys(SUMS).length + " forms)", !sumBad.length, sumBad.join("; "));
const spacedSum = t => api.mathVis(api.formulaHTML(t).replace(/<span class="fnum">/g, "[").replace(/<span class="fden">/g, " over "));
check("a spaced slash follows the same rule", spacedSum("Σ (Oᵢ − Eᵢ)² / Eᵢ").startsWith("Σ [") && spacedSum("Σ(xᵢ − x̄)² / n").startsWith("[Σ"), spacedSum("Σ (Oᵢ − Eᵢ)² / Eᵢ") + "; " + spacedSum("Σ(xᵢ − x̄)² / n"));

/* 4d: what makes an answer readable: equations on their own line, limits above and below, one idea, an elimination grid */
const lim = api.richText("(n−1)/(∑ᵢ₌₁ⁿ ln Xᵢ) and Σ₁₁⁻¹");
check("the limits of a sum go above and below it, a matrix Σ₁₁⁻¹ is left alone, and a drawn fraction drops its outer brackets",
  (lim.match(/class="bigop"/g) || []).length === 1 && lim.includes('<span class="bhi">n</span>') && lim.includes('<span class="blo">i=1</span>') &&
  lim.includes('<span class="fnum"><span class="fb">(</span>n−1<span class="fb">)</span></span>') && api.mathBare(api.mathVis(lim)) === api.mathBare("(n−1)/(∑ᵢ₌₁ⁿ ln Xᵢ) and Σ₁₁⁻¹"), lim);
const est = docs["qsets/csir_estimation_pyq"].items, q01 = est.find(q => q.id === "csir-est-q01"), s01 = api.stemHTML(q01.stem);
check("a density in a question is set on its own line, and the words around it stay in the sentence",
  s01.includes('density <span class="dm">f(x|θ) = ') && s01.includes("</span> where θ&gt;0 is unknown") && api.displayText("Let X = 3.") === api.richText("Let X = 3."), s01);
const stemLost = [];
let own = 0, listed = 0;
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items || []) {
  const h = api.stemHTML(q.stem); if (h.includes('class="dm"')) own++; if (h.includes('class="slist"')) listed++;
  if (api.mathBare(api.mathVis(h)) !== api.mathBare(q.stem)) stemLost.push(q.id);
}
check("no question loses a character to the new layout (" + own + " with an equation on its own line, " + listed + " with a list)", own > 100 && listed > 100 && !stemLost.length, stemLost.slice(0, 5).join(" "));
const gridBad = []; let grids = 0;
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items || []) {
  const h = api.elimHTML(q); if (!h) continue; grids++;
  const win = /<tr class="win"><th>([A-D])</.exec(h);
  if (!win || win[1] !== q.answer || (h.match(/class="out"/g) || []).length !== 3 || (h.match(/class="clash"/g) || []).length < 3) gridBad.push(q.id);
}
check("the elimination grid leaves exactly the keyed option (" + grids + " grids)", grids > 100 && !gridBad.length, gridBad.slice(0, 5).join(" "));
check("options are read as statement lists", api.optionSet({ options: ["Statements 1 and 3 only"] }, "Statements 1 and 3 only") === "AC" && api.optionSet({ options: ["A, B only"] }, "A, B only") === "AB" &&
  api.optionSet({ options: ["B only"] }, "All four statements") === "ABCD" && api.optionSet({ options: ["x"] }, "Uniform(0, 1)") === null);
const x01 = api.explainQ(q01);
check("a CSIR answer opens with what is asked and its idea, then steps, then a chart with a slider and a Play button",
  api.explainQ({ explanation: "Idea: one. Two." }) === '<p class="xidea">one. Two.</p>' && /^<p class="[^"]*"><b>What is asked/.test(x01) && x01.indexOf("What is asked") < x01.indexOf("xidea") && x01.indexOf("xidea") < x01.indexOf("xwork") && x01.indexOf("xwork") < x01.indexOf("data-qviz") && x01.includes("data-qplay") && !/relevance|audit/i.test(x01));
const long = api.explainQ({ explanation: "Word word word word word word. ".repeat(20), work: ["Tool: a. Trap: b.", "c"] });
check("a long derivation is folded away when there are steps, and a trap inside a step becomes a callout",
  long.startsWith('<ol class="xwork">') && long.includes("Read the full derivation") && long.includes('class="xtag bad"><b>Trap</b>b.') && (long.match(/<li>/g) || []).length === 2);

check("brackets round a fraction stay when they hold an argument", api.mathVis(api.richText("Φ(1/√α)")) === "Φ(1√α)" && api.mathVis(api.richText("X ~ Poisson(3/4)")).includes("Poisson(34)"), api.mathVis(api.richText("Φ(1/√α)")));
const cutAt = t => (api.displayText(t).match(/<span class="dm">([^]*?)<\/span>(?= |$)/) || ["", ""])[1].replace(/<[^>]+>/g, "");
check("a formula set apart leaves the neighbouring words' symbols in the sentence",
  cutAt("variance 1, P(Y = 2)=P(Y = −2) = x² + 1 and").startsWith("P(Y") && cutAt("For p = 3, ∫₁^∞ x^(−p)dx equals") === "" && cutAt("Let x² + w² = y² + z for j = 1, 2, 3 there").endsWith("z") &&
  cutAt("Define A = ∑(yᵢ − a)² and").startsWith("A = "));
const mtx = api.richText("P = [[1/2, 0], [ρσ, 1]] and x[[1]]");
check("a matrix is drawn as rows and columns, with its text unchanged", (mtx.match(/class="mr"/g) || []).length === 2 && (mtx.match(/class="mc"/g) || []).length === 4 &&
  api.mathBare(api.mathVis(mtx)) === api.mathBare("P = [[1/2, 0], [ρσ, 1]] and x[[1]]"), mtx);
const mtxLost = []; let mtxN = 0;
for (const k of Object.keys(docs).filter(k => /^(qsets|lessons)\//.test(k)))
  eachText(docs[k], t => { if (!t.includes("[[")) return; const h = api.richText(t); if (h.includes("mtx")) mtxN++; if (api.mathBare(api.mathVis(h)) !== api.mathBare(t)) mtxLost.push(k + ": " + t.slice(0, 60)); });
check("no text loses a character to a matrix or a stacked sum (" + mtxN + " texts with a matrix)", mtxN > 50 && !mtxLost.length, mtxLost.slice(0, 3).join("; "));

/* 4e: the chart numbers, re-derived. Every mean and standard deviation in ESTK is compared with a seeded simulation. */
let seed = 20261224;
const U = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const Z = () => Math.sqrt(-2 * Math.log(1 - U())) * Math.cos(2 * Math.PI * U()), EX = r => -Math.log(1 - U()) / r;
const rep = (n, f) => Array.from({ length: n }, (_, i) => f(i)), sum = a => a.reduce((x, y) => x + y, 0), avg = a => sum(a) / a.length;
const ss = a => { const m = avg(a); return sum(a.map(x => (x - m) * (x - m))); }, sq = a => sum(a.map(x => x * x));
const SIM = {
  "power-mean": n => { const s = -sum(rep(n, () => Math.log(Math.pow(1 - U(), 1 / 2)))); return [s / n, n / s, (n - 1) / s, 2 * s / n]; },
  "shift-min": n => { const x = rep(n, () => 1 + EX(1)), m = Math.min(...x); return [avg(x), m, m - 1 / n]; },
  "two-n": n => { const x = rep(2 * n, () => 1 + Z()); return [avg(x.slice(0, n)), sum(x) / n, avg(x.filter((_, i) => i % 2 === 0))]; },
  "pair-var": n => { const p = rep(2 * n, Z), x = p.slice(0, n); return [sum(rep(n, i => (p[2 * i] - p[2 * i + 1]) ** 2)) / n, ss(x) / n, sq(x) / n, ss(x) / (n - 1)]; },
  "known-mean": n => { const x = rep(n, Z); return [sq(x) / n, sq(x) / (n - 1), ss(x) / n, ss(x) / (n - 1)]; },
  "var-div": n => { const s = ss(rep(n, Z)); return [s / (n - 1), s / n, s / (n + 1)]; },
  "square-div": n => { const s = sq(rep(n, Z)); return [s / (n - 1), s / n, s / (n + 1), s / (n + 2)]; },
  "circle": n => { const x = rep(n, () => 2 + Z()), m = avg(x) ** 2, s2 = ss(x) / (n - 1), P = Math.PI; return [P * m, P * sq(x) / n, P * (sq(x) / n - s2), P * (m - s2)]; },
  "max-third": n => { const t = Math.max(...rep(n, () => 3 * U())) / 3; return [t, t * (n + 1) / n]; },
  "max-shift": n => { const t = Math.max(...rep(n, () => 3 * U())); return [t, t - 1]; },
  "min-max-unit": n => { const x = rep(n, () => 1 + U()); return [Math.min(...x), Math.max(...x)]; },
  "root-var": n => { const v = ss(rep(n, Z)) / (n - 1); return [Math.sqrt(v), v]; },
  "exp-rate": n => { const m = avg(rep(n, () => EX(1))); return [1 / m, (n - 1) / (n * m)]; },
  "gamma-rate": n => { const x = rep(n, () => EX(1) + EX(1) + EX(1)); return [2 * avg(x.map(v => 1 / v)), 3 * n / sum(x)]; },
  "cut-zero": n => { const m = avg(rep(n, () => 0.2 + Z())); return [m, Math.max(m, 0)]; },
  "noisy": n => { const x = rep(n, i => Math.sqrt(i + 1) * Z()); return [avg(x), sum(x.map((v, i) => v / (i + 1))) / sum(x.map((_, i) => 1 / (i + 1)))]; },
};
const simBad = [], REPS = 20000, N0 = 12;
for (const k of Object.keys(api.ESTK)) {
  const rows = api.ESTK[k].rows(N0), got = rep(REPS, () => SIM[k](N0));
  rows.forEach((r, j) => { const c = got.map(g => g[j]), m = avg(c), s = Math.sqrt(ss(c) / REPS);
    if (Math.abs(m - r[1]) > 5 * r[2] / Math.sqrt(REPS) || Math.abs(s / r[2] - 1) > 0.05) simBad.push(k + " " + r[0] + ": " + m.toFixed(3) + "/" + s.toFixed(3) + " against " + r[1].toFixed(3) + "/" + r[2].toFixed(3)); });
}
check("the averages and spreads on the estimator charts match a simulation (" + Object.keys(api.ESTK).length + " models)", Object.keys(SIM).length === Object.keys(api.ESTK).length && !simBad.length, simBad.join("; "));
// each chart's best θ against the question's keyed answer or a brute-force scan
const readOf = (q, l, over) => { const C = api.VIZ[q.viz.type], st = Object.assign(C.init(q.viz), over || {}); return (C.draw(st).read.find(r => r[0] === l) || [])[1]; };
const winBad = [];
for (const q of worked.filter(q => q.viz && q.viz.type === "window-mle")) {
  const v = api.VIZ["window-mle"].init(q.viz), L = t => { const lo = v.a1 * t + v.b1, hi = v.a2 * t + v.b2; return hi > lo && v.X.every(x => x >= lo - 1e-9 && x <= hi + 1e-9) ? -v.X.length * v.pw * Math.log(v.cube ? 3 * t * (1 + t * t) : hi - lo) : -Infinity; };
  let best = -Infinity, arg = []; for (let i = 0; i <= 20000; i++) { const t = v.from + (v.to - v.from) * i / 20000, l = L(t); if (l > best + 1e-7) { best = l; arg = [t]; } else if (Math.abs(l - best) <= 1e-7) arg.push(t); }
  const r = readOf(q, "best θ"), tied = arg.length > 5;
  if (tied !== (r === "every allowed value ties") || (!tied && Math.abs(+r.replace("−", "-") - arg[0]) > 0.003 * (v.to - v.from))) winBad.push(q.id + " " + r + " " + arg[0]);
}
check("each sliding-window chart finds the same best θ as a brute-force scan", !winBad.length, winBad.join("; "));
const byId = id => worked.find(q => q.id === "csir-" + id);
check("the likelihood charts peak at the keyed answers", readOf(byId("meth-2024-jun-q77"), "peak at") === "5/7" && readOf(byId("meth-2025-jun-q87"), "peak at") === "2/3" && readOf(byId("meth-2024-dec-q81"), "peak at") === "1/3" &&
  /level/.test(readOf(byId("samp-q104"), "L(N + 1)/L(N)", { N: 119 })) && /rising/.test(readOf(byId("samp-q104"), "L(N + 1)/L(N)", { N: 118 })) && readOf(byId("est-q44"), "best θ") === "27");
const sliderBad = [];
for (const q of worked.filter(q => q.viz)) { const C = api.VIZ[q.viz.type]; for (const c of (C.controls ? C.controls(C.init(q.viz)) : [])) for (const v of [c.min, (c.min + c.max) / 2, c.max]) {
  const st = C.init(q.viz); st[c.k] = c.step >= 1 ? Math.round(v) : v; let o; try { o = C.draw(st); } catch (e) { o = { svg: "NaN" }; } if (/NaN|undefined|Infinity/.test(o.svg)) sliderBad.push(q.id + " " + c.k + "=" + st[c.k]); } }
check("every question chart still draws at both ends of each slider", !sliderBad.length, sliderBad.slice(0, 6).join("; "));
// teach/question-charts.json: each chart's own numbers give the keyed answer, and the bank holds exactly these charts
const QC = require("../tools/question-charts"), charts = JSON.parse(fs.readFileSync(QC.FILE, "utf8")), bankQ = Object.fromEntries(Object.values(S.bank).flat().map(q => [q.id, q]));
const chartBad = QC.check(charts, id => bankQ[id]).concat(charts.filter(e => bankQ[e.id] && JSON.stringify(bankQ[e.id].viz) !== JSON.stringify(e.viz)).map(e => e.id + ": the bank holds another chart"));
check("each listed question chart agrees with the keyed answer (" + charts.length + " charts)", charts.length > 0 && !chartBad.length, chartBad.slice(0, 5).join("; "));
// teach/question-reads.json: given, find and not needed, for long question texts
const QR = require("../tools/question-reads"), reads = JSON.parse(fs.readFileSync(QR.FILE, "utf8"));
const readBad = QR.check(reads, id => bankQ[id]).concat(reads.filter(e => bankQ[e.id] && !QR.same(bankQ[e.id], e)).map(e => e.id + ": the bank holds another text"));
check("each long question taken apart matches its text and is in the bank (" + reads.length + " questions)", reads.length > 0 && !readBad.length, readBad.slice(0, 5).join("; "));
const oneRead = bankQ[reads.find(e => e.skip).id], readOut = api.explainQ(oneRead);
check("the answer shows what is given, what to find and what is not needed", />Given<.*>Find<.*>Not needed<.*How to start\./s.test(readOut) && !/What is asked/.test(readOut), readOut.slice(0, 200));
const tidy = QC.library().vizTidy, CHAIN = QC.library().VIZ.markov, inBox = svg => {   // labels stay where the drawing put them, on a phone too
  const [x0, , w] = /viewBox="([^"]+)"/.exec(svg)[1].split(" ").map(Number), t = [...tidy(svg, 23).matchAll(/<text x="([-\d.]+)" y="[-\d.]+" text-anchor="middle" class="vt/g)].map(m => +m[1]);
  return t.length > 3 && t.every(x => x > x0 && x < x0 + w) && new Set(t.map(Math.round)).size > 1; };
const chains = Object.values(bankQ).filter(q => q.viz && q.viz.type === "markov"), astray = chains.filter(q => !inBox(CHAIN.draw(CHAIN.init(q.viz)).svg));
check("the labels of the state diagrams stay inside the drawing (" + chains.length + " diagrams)", chains.length > 0 && !astray.length, astray.length + " with stray labels, such as " + astray.slice(0, 3).map(q => q.id).join(" "));
// each density of the "area" chart: its slope of F is f, F runs from 0 to 1, and the stated mean and spread come out of f
const DEN = QC.library().VDENS, TRY = { norm: [1, 2], exp: [2], gamma: [3, 0.5], unif: [1, 4], umax: [4, 2], beta: [3, 2, 0, 2], t: [5], f: [5, 10], cauchy: [0, 1], lap: [1, 2], weib: [2, 3, 1], emax: [7, 1], gumbel: [], norm2: [-1], pareto: [5, 1, 1], poly: [-1, 1, 3 / 8, 3 / 4, 3 / 8], lines: [0, 0, 1, 0.5, 1, 0.5, 2, 0.5, 2, 0.5, 3, 0] };
const denBad = Object.keys(DEN).filter(k => { const D = DEN[k], a = TRY[k]; if (!a) return true; const [lo, hi] = D.span(a), h = (hi - lo) / 4000; let sum = 0, m = 0, q = 0, off = 0;
  for (let i = -20000; i < 24000; i++) { const x = lo + (i + 0.5) * h, w = D.f(x, a) * h; sum += w; m += x * w; q += x * x * w; off = Math.max(off, Math.abs(w - D.F(x + h / 2, a) + D.F(x - h / 2, a))); }
  return off > 2e-3 || Math.abs(sum - D.F(lo + 24000 * h, a) + D.F(lo - 20000 * h, a)) > 1e-3 || (k !== "cauchy" && (Math.abs(m - D.mean(a)) > 0.01 || Math.abs(Math.sqrt(q - m * m) - D.sd(a)) > 0.02)); });
check("every density of the area chart agrees with its distribution function, mean and spread (" + Object.keys(DEN).length + " densities)", !denBad.length, denBad.join(" "));
check("the t and F tails agree with the printed tables", Math.abs(DEN.t.F(2.131, [15]) - 0.975) < 1e-4 && Math.abs(DEN.t.F(-1.812, [10]) - 0.05) < 1e-4 && Math.abs(DEN.f.F(10.128, [1, 3]) - 0.95) < 1e-4 && Math.abs(DEN.f.F(3.326, [5, 10]) - 0.95) < 1e-3, "");
const wrongP = charts.filter(e => e.viz.type === "causes").map(e => ({ ...e, viz: { ...e.viz, l: e.viz.l.map(() => 0.123) } }));
check("a chart with wrong numbers is refused", QC.check(wrongP, id => bankQ[id]).length >= wrongP.length, String(QC.check(wrongP, id => bankQ[id]).length));

/* The teaching layer: concept cards, option notes, the reminder before the options */
S.concepts = Object.fromEntries(docs["meta/concepts"].concepts.map(c => [c.id, c]));  S.exams = docs["meta/concepts"].exams;
const allQ = Object.values(S.bank).flat(), show = q => api.explainQ(q), txt = h => h.replace(/<[^>]+>/g, "");
const noted = allQ.filter(q => q.optNotes);
check("no option note argues against the keyed answer", noted.length > 0 && noted.every(q => !(q.answer in q.optNotes)), noted.filter(q => q.answer in q.optNotes).map(q => q.id).join(" "));
check("every option note is drawn beside its option", noted.every(q => (show(q).match(/class="xwn"/g) || []).length === Object.keys(q.optNotes).length));
const named = allQ.filter(q => q.concept), cardless = named.filter(q => !S.concepts[q.concept] || !/In the exam/.test(show(q)));
check("every question that names a concept shows its card", named.length > 4000 && !cardless.length, cardless.slice(0, 5).map(q => q.id).join(" "));
const open_ = named.filter(q => / open>/.test(api.remindHTML(q))), flat = s => s.toLowerCase().replace(/\s/g, "");
const leaks = open_.filter(q => { const k = flat(q.options["ABCD".indexOf(q.answer)] || ""); return k.length > 6 && flat(S.concepts[q.concept].remember).includes(k); });
check("an open reminder never contains the keyed option", open_.length > 0 && !leaks.length, leaks.slice(0, 5).map(q => q.id).join(" "));
const doubtful = allQ.filter(q => q.checked && q.checked.status === "manual");
check("an answer in doubt says so, and no other answer does", [...doubtful, { ...noted[0], checked: { status: "manual", how: "h" } }].every(q => /This answer is in doubt/.test(show(q))) && !allQ.some(q => !doubtful.includes(q) && /in doubt/.test(show(q))));
const exams = JSON.parse(fs.readFileSync(path.join(ROOT, "seed/meta_exams.json"), "utf8")).exams;
check("every exam in the syllabus map gives its source and names real concepts", exams.every(e => e.source && (e.same ? exams.some(x => x.name === e.same && x.concepts) : e.concepts.length && e.concepts.every(c => S.concepts[c]))), exams.flatMap(e => (e.concepts || []).filter(c => !S.concepts[c])).join(" "));
const umvue = named.find(q => q.concept === "inference-t3.umvue"), dw = named.find(q => q.concept === "regression-t6.dw");
check("syllabus relevance is shown apart from where the question came from", /On the syllabus of:<\/b> UGC NET Statistics, GATE Statistics/.test(show(umvue)) && !/On the syllabus of:[^.]*GATE/.test(show(dw)) && /This question:<\/b> written for this lesson/.test(show({ ...umvue, source: "mastery" })));
const setLine = q => (/State SET:<\/b> ([^<]*)/.exec(show(q)) || [])[1] || "";
check("State SET papers have a line of their own, by paper", setLine(umvue) === "Statistics paper of Kerala, Gujarat, Rajasthan; Mathematical Sciences paper of West Bengal." && setLine(dw) === "Statistics paper of Gujarat, Rajasthan." && !/On the syllabus of:[^.]*SET/.test(show(umvue)), setLine(umvue) + " / " + setLine(dw));
check("every State SET paper gives a link and either its own map or the exam it follows", exams.filter(e => e.set).length > 5 && exams.filter(e => e.set).every(e => /^https:/.test(e.url) && !!e.same !== !!e.concepts));
{
  const note = n => api.examNote(n, 1), csir = exams.find(e => e.name === "CSIR NET Mathematical Sciences"), wb = exams.find(e => e.name === "West Bengal SET Mathematical Sciences");
  const lists = (html, e) => html.includes(e.missing.length + " topics on this syllabus have no lesson here") && e.missing.every(m => html.includes("<li>" + api.esc(m))) && html.includes(e.part);
  const states = ["Andhra Pradesh", "Assam and North East", "Chhattisgarh", "Himachal Pradesh", "Karnataka", "Madhya Pradesh", "Tamil Nadu"];
  check("a State SET that follows CSIR NET shows CSIR's untaught topics, West Bengal its own", csir.missing.length > 0 && states.every(s => lists(note(s + " SET Mathematical Sciences"), csir)) && lists(note(csir.name), csir) && lists(note(wb.name), wb) && !/undefined/.test(note(wb.name)));
}
const SS = require("../tools/state-set.js"), setRow = l => SS.checkRows(SS.parse("== I. x\n" + l).rows, { "a-t1": { scenes: [{ id: "s1", kind: "build", title: "Rank", paras: ["rank"] }] } }, new Set(["a-t1.x"])).length;
check("the State SET map refuses a missing card, lesson or idea", setRow("1 | t | a-t1.x | a-t1 | rank") === 0 && setRow("1 | t | a-t1.y | a-t1 | rank") === 1 && setRow("1 | t | a-t1.x | a-t2 | rank") > 0 && setRow("1 | t | a-t1.x | a-t1 | trace") === 1 && setRow("!1 | t | a-t1.x | - |") === 1);
const lacking = Object.entries(require("../tools/lesson-coverage").coverage(docs)).filter(([, c]) => c.adequate === "not assessed").map(x => x[0]);
check("every concept card has its lesson assessed", !lacking.length, lacking.join(" "));
const bareQ = { id: "x", format: "single", stem: "s", options: ["1", "2", "3", "4"], answer: "A", explanation: "Because." };
check("a question with none of the new fields, or an unknown concept, still renders", /Because/.test(show(bareQ)) && !/undefined|xwhy|xexamcard/.test(show(bareQ) + show({ ...bareQ, concept: "no.such" })) && api.remindHTML(bareQ) === "");
const raw = allQ.filter(q => q.moduleId !== "rprog" && !/^rprog/.test(q.topic || "") && !/^rprog/.test(q.concept || "") && !/^rprog/.test(q.id) && !/^rp|^j26v-q50/.test(q.id))   // R code, where ^ is an operator
  .filter(q => /NaN|\^|_\{|\\frac/.test(txt(show(q))));
check("no explanation shows raw formula markup", !raw.length, raw.length + ": " + raw.slice(0, 8).map(q => q.id + " " + (/.{0,20}(NaN|\^|_\{|\\frac).{0,15}/.exec(txt(show(q))) || [])[0]).join("; "));

// R code is shown as typed; the same caret in a formula is still an exponent
const draw = t => api.displayText(t);
check("R code keeps its ^ and a formula does not", ["For x <- c(2, -3, 4), sum(x^2) returns:", "This is sum(x)^2.", "> y^2", "x^2 squares each element: 4 9 16."].every(t => /\^/.test(txt(draw(t)))) && ["f(x) = x^2 + 1", "It is negative for -15<a<-2, where a^2 is large", "E[g(X)] > e^(−λ)"].every(t => !/\^/.test(txt(draw(t)))));

/* 5 */
const two = paper.items.find(q => api.lessonsFor({ ...q, source: "pyq" }).length >= 2);
const row = api.learnRow({ ...two, source: "pyq" });
const btns = row.match(/data-topic="[a-z0-9]+-[a-z0-9]+"/g) || [];
check("learnRow shows one button per lesson, at most two, opening by topic id", btns.length === 2 && btns.every(b => T[b.slice(12, -1)]), row.slice(0, 120));

const failed = results.filter(r => !r).length;
console.log((failed ? "FAILED: " + failed : "all " + results.length) + " explanation checks" + (failed ? "" : " passed"));
process.exit(failed ? 1 : 0);
