#!/usr/bin/env node
/* Match the following as two columns (src/33-match.js), against the real built bank.
 *
 *   1. every bank question that carries List I / List II (as pairs or inline in the stem) splits into two columns
 *   2. the split loses nothing: every word of the stem is in the lead, a column, a column title or the tail
 *   3. every option of such a question reads as one complete matching over List I's letters onto List II's numerals,
 *      and the keyed option is one of them
 *   4. the drill's tap-to-pair finds the keyed option from the key's own matching, and only that option
 *   5. a stem that does not parse is left whole (null), never half-split
 * Run:  npm run build && node tests/match.test.js   (exit 1 on any failure). No browser needed. */
const fs = require("fs"), path = require("path");
const ROOT = path.join(__dirname, ".."), SITE = path.join(ROOT, "site");
if (!fs.existsSync(path.join(SITE, "data.json"))) { console.error("FAILED: site/ is not built. Run: npm run build"); process.exit(2); }
const results = [];
const check = (name, ok, detail) => { results.push(!!ok); console.log((ok ? "PASS " : "FAIL ") + name + (ok || !detail ? "" : "  — " + detail)); };
const data = JSON.parse(fs.readFileSync(path.join(SITE, "data.json"), "utf8"));
const docs = data.docs || data;
const read = f => fs.readFileSync(path.join(ROOT, "src", f), "utf8");
const api = Function(read("12-utils.js").split("\n")[2] + "\nconst richText=s=>esc(s);\n" + read("33-match.js") +
  "\nreturn {matchLists, mtMap, mtOptionsFor, matchHTML, matchKeyHTML, matchStatus, seqHTML };")();

const items = [];
for (const k of Object.keys(docs).filter(k => k.startsWith("qsets/"))) for (const q of docs[k].items) items.push(q);
const listed = items.filter(q => (q.pairs || []).length || /LIST[- ]?I\b/i.test(q.stem || ""));
const parsed = listed.map(q => [q, api.matchLists(q)]);
const bad1 = parsed.filter(([, L]) => !L).map(([q]) => q.id);
check("every List I / List II question splits into two columns (" + listed.length + ")", listed.length > 40 && !bad1.length, bad1.join(", "));

// every word of the stem lands in the lead, a column or the tail; only the list headings ("LIST-I (tests)"), which become
// the column titles, and a stray page number are left out
const words = s => String(s).replace(/[;.:,()]/g, " ").split(/\s+/).filter(Boolean);
const bad2 = parsed.filter(([q, L]) => L && !(q.pairs || []).length).map(([q, L]) => {
  const have = {};
  for (const w of words([L.lead, L.hA, L.hB, ...L.a.flatMap(x => [x.k, x.t]), ...L.b.flatMap(x => [x.k, x.t]), L.tail].join(" "))) have[w] = (have[w] || 0) + 1;
  const lost = words(q.stem).filter(w => { if (have[w]) { have[w]--; return false; } return !/^(LIST-?I+|List|I+|\d+)$/i.test(w); });
  return lost.length ? q.id + " [" + lost.join(" ") + "]" : null;
}).filter(Boolean);
check("the split loses no word of the stem", !bad2.length, bad2.join(", "));

const bad3 = [], bad4 = [];
for (const [q, L] of parsed) {
  if (!L) continue;
  const A = L.a.map(x => x.k).sort().join(), B = new Set(L.b.map(x => x.k));
  const ok = (q.options || []).length && q.options.every(o => { const m = api.mtMap(o); return Object.keys(m).sort().join() === A && Object.values(m).every(v => B.has(v)); });
  if (!ok) bad3.push(q.id);
  const key = api.mtMap(q.options[q.answer.charCodeAt(0) - 65]), hit = api.mtOptionsFor(q, key);
  if (hit.length !== 1 || hit[0] !== q.answer) bad4.push(q.id + " → " + hit.join("/"));
}
check("every option is a complete matching onto List II", !bad3.length, bad3.join(", "));
check("pairing the key's rows selects the keyed option and no other", !bad4.length, bad4.join(", "));

check("a stem without clean lists stays whole", api.matchLists({ stem: "Match LIST-I with LIST-II. LIST-I: A. x; B. y. LIST-II: I. p" }) === null
  && api.matchLists({ stem: "Which of LIST-I is true?" }) === null);

const q = listed.find(x => x.id === "j26v-id114593-08") || listed[0], L = api.matchLists(q);
const h = api.matchHTML(q, { map: { A: "IV" }, live: true, sel: "B" });
check("the grid draws both columns, colours a pair on both sides and marks the waiting row",
  (h.match(/class="mx-col"/g) || []).length === 2 && (h.match(/ p0"/g) || []).length === 2 && /mx-i sel/.test(h) && h.includes('data-mtb="' + L.b[0].k + '"'));
check("the key lists every row and flags the rows the picked option got wrong",
  (api.matchKeyHTML(q, q.answer).match(/mxk-r/g) || []).length === L.a.length && !/✗/.test(api.matchKeyHTML(q, q.answer)) &&
  /✗ yours/.test(api.matchKeyHTML(q, ["A", "B", "C", "D"].find(x => x !== q.answer))));

const sq = api.seqHTML({ items: ["A. first", "second", "C) A. third"] });
check("an ordering question lists each step once, with one letter", (sq.match(/<b>[ABC]<\/b><span>/g) || []).length === 3 &&
  sq.includes("<span>first<") && sq.includes("<span>second<") && sq.includes("<span>A. third<") && api.seqHTML({}) === "");

const pass = results.filter(Boolean).length;
console.log("\n" + pass + "/" + results.length + " passed");
process.exit(pass === results.length ? 0 : 1);
