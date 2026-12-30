#!/usr/bin/env node
/* Local source-document intake: register a PDF, lay out its pages for reading, check the worksheet an assistant writes
 * from it, and report what it adds against the content already in seed/. Standard library only. It never copies a source
 * into the repository, and only `build` writes outside .cache/intake/ (gitignored): the bank made from a finished
 * worksheet.
 *
 *   node tools/intake.js scan <folder> [--add]
 *                                          decide what to process next: skips what is already in the app
 *                                          (tools/intake-sources*), personal, unreadable or duplicate files, works out
 *                                          each file's kind and ranks the rest; --add registers the top pick
 *   node tools/intake.js add <file.pdf> --kind questions|learning [--title "..."] [--pyq "June 2019"] [--render all]
 *                                          questions: every page is rendered as an image; learning: only pages whose
 *                                          text layer is empty or lost its maths symbols (--render all for every page)
 *   node tools/intake.js list
 *   node tools/intake.js check <id>        exit 1 if the worksheet is incomplete or wrong (every question accounted for,
 *                                          topic ids real, four options, a keyNote wherever the answer differs from the key)
 *   node tools/intake.js gaps <id>         write .cache/intake/<id>/report.md: near-duplicates already in the banks,
 *                                          topics with no lesson, and (learning material) what each concept adds
 *   node tools/intake.js next <id> [--batch 30]
 *                                          what this batch needs, never the whole worksheet: where transcription
 *                                          continues, or the next kept items still to explain, as they stand
 *   node tools/intake.js topics [word ...]  topic ids and names (and each topic's lesson) matching any word; never
 *                                          read seed/catalog.json for this
 *   node tools/intake.js outline <lesson> [scene|field ...]
 *                                          a lesson's head and one line per scene, without printing it; named scenes or
 *                                          fields in full
 *   node tools/intake.js pages <id> <from>[-<to>]
 *                                          a document's pages as compact text, naming the pages to read as images
 *   node tools/intake.js skim <id> [<from>[-<to>]] [--budget 40000]
 *                                          learning material: each page's digest (headings, definition and theorem lines,
 *                                          each paragraph's first line), from the first page not yet accounted for, as
 *                                          many as fit the budget; contents, index, references and repeated pages are
 *                                          accounted for by rule
 *   node tools/intake.js map <word|topic id> ...
 *                                          the matching lessons, one line each with their scene titles
 *   node tools/intake.js finish <id>       learning material that changes no lesson: register it as assessed in
 *                                          tools/intake-sources/<id>.json and write the run's result (INTAKE_RESULT)
 *   node tools/intake.js state <id> [--json]  who acts next: the model (skim, transcribe, explain, fix, repeats,
 *                                          edit-lessons) or code (finish, build)
 *   node tools/intake.js autobuild <id>    the end of a question document with no agent: build under a name made from the
 *                                          title, and write the run's result (INTAKE_RESULT)
 *   node tools/intake.js put <id> <batch.json> [--verify <batch.py>]
 *                                          merge a batch written as a UTF-8 file into the worksheet (and its q<n>()
 *                                          into verify_work.py); refuses one whose symbols were lost as '?'
 *   node tools/intake.js explain <id> [--batch 30]
 *                                          the second pass over a finished question worksheet, also done in batches:
 *                                          how many kept questions have an `explanation` and a q<n>() in the workspace's
 *                                          verify_work.py; runs those functions and exit 1 if one disagrees with the
 *                                          worksheet's answer; lists the next batch to do
 *   node tools/intake.js build <id> --name <snake_name> [--title "..."]
 *                                          once explain is finished: write <name>_bank.py and verify_<name>.py from the
 *                                          worksheet and verify_work.py, run both (the bank lands in seed/), register the
 *                                          source in tools/intake-sources/<id>.json and write the PR description to pr-body.md
 *
 * The two kinds of document and what happens after this tool is in docs/SOURCE_INTAKE.md. In short: a question document
 * ends as a pyq_bank_<source>.py file built and verified like the CSIR banks; learning material ends as edits to lesson
 * JSON. Reading the pages and judging them is the assistant's work; this tool keeps that work complete and checkable.
 *
 * Needs pdfinfo, pdftotext and pdftoppm (poppler; Git Bash and MiKTeX both ship them) for `add` only.
 * Environment: CONTENT_ROOT (the repository, default: this tool's parent) and INTAKE_DIR (default: CONTENT_ROOT/.cache/intake),
 * both for tests. */
const fs = require("fs"), path = require("path"), crypto = require("crypto"), { spawnSync } = require("child_process");

const ROOT = process.env.CONTENT_ROOT ? path.resolve(process.env.CONTENT_ROOT) : path.join(__dirname, "..");
const SEED = path.join(ROOT, "seed");
const DIR = process.env.INTAKE_DIR ? path.resolve(process.env.INTAKE_DIR) : path.join(ROOT, ".cache", "intake");
const KINDS = { questions: "questions.json", learning: "concepts.json" };
const TEXT_PAGE = 150;            // fewer non-space characters than this and the page is treated as an image to read
/* Measured on the CSIR multivariate compilation against the merged banks (IDF-weighted word overlap): four known repeats
   scored 0.57-0.66 even as loose ASCII paraphrases; six made-up new questions scored at most 0.41. A fifth repeat scored
   0.22 paraphrased and 0.87 transcribed as printed, in Unicode, as the banks are: so transcribe, do not paraphrase. */
const DUPLICATE = 0.5, POSSIBLE = 0.4;
const LETTERS = "ABCD";

const readJSON = f => JSON.parse(fs.readFileSync(f, "utf8"));
const writeJSON = (f, d) => fs.writeFileSync(f, JSON.stringify(d, null, 1) + "\n");
const pad3 = n => String(n).padStart(3, "0");
const isStr = s => typeof s === "string" && s.trim().length > 0;

/* ------------------------------------------------------------------ the content already in the repository */
function loadSeed() {
  const cat = readJSON(path.join(SEED, "catalog.json"));
  const topics = {};
  cat.modules.forEach(m => m.topics.forEach(t => { topics[t.id] = { id: t.id, name: t.name, module: m.id, marks: t.marks || 0 }; }));
  const lessons = {}, lessonByTopic = {}, items = [];
  for (const f of fs.readdirSync(SEED).filter(x => x.endsWith(".json")).sort()) {
    const stem = f.slice(0, -5);
    if (stem === "catalog" || stem.startsWith("meta_")) continue;
    let d; try { d = readJSON(path.join(SEED, f)); } catch (e) { continue; }
    if (d && d.id && Array.isArray(d.scenes)) {
      const l = { id: d.id, topicId: d.topicId, title: d.title || d.id, file: "seed/" + f, objectives: d.objectives || [] };
      lessons[d.id] = l; (lessonByTopic[d.topicId] = lessonByTopic[d.topicId] || []).push(l);
    } else if (d && Array.isArray(d.items)) {
      const kind = /_mastery$/.test(stem) ? "mastery" : "bank";
      d.items.forEach(i => items.push({ id: i.id, file: "seed/" + f, kind, topic: i.topic, text: itemText(i), ref: i.ref || "" }));
    }
  }
  return { topics, lessons, lessonByTopic, items };
}

/* ------------------------------------------------------------------ small, targeted views for an agent
   Every byte a command prints stays in an agent's context for the rest of its run. Measured on 28 Nov 2026 over the day's
   Codex runs: dumping seed/catalog.json to find topic ids (47 KB), listing the workspace (10-31 KB), reading whole lesson
   JSON (40-60 KB a lesson) and a learning document's raw page text (90 KB) were the largest outputs. These print only
   what was asked. */
function catalogTopics() {
  const cat = readJSON(path.join(SEED, "catalog.json")), out = {};
  cat.modules.forEach(m => m.topics.forEach(t => { out[t.id] = { id: t.id, name: t.name, module: m.id }; }));
  return out;
}
function topicLines(S, words) {
  const ws = (words || []).map(w => String(w).toLowerCase()).filter(Boolean);
  return Object.values(S.topics).filter(t => !ws.length || ws.some(w => (t.id + " " + t.name).toLowerCase().includes(w)))
    .map(t => t.id + "  " + t.name + (S.lessonByTopic && S.lessonByTopic[t.id] ? "  [lesson " + S.lessonByTopic[t.id].map(l => l.id).join(", ") + "]" : ""));
}
/* Topic ids that look like a wrong one: the same module, or a shared word of three letters or more. */
function nearTopics(T, bad) {
  const s = String(bad || "").toLowerCase(), mod = s.split("-t")[0], words = s.split(/[^a-z]+/).filter(w => w.length > 2);
  return Object.values(T).filter(t => t.module === mod || words.some(w => (t.id + " " + t.name).toLowerCase().includes(w))).slice(0, 6).map(t => t.id + " (" + t.name + ")");
}
/* A lesson without printing it: its head and one line per scene. Named scenes or fields print in full. */
function outline(ref, parts) {
  const files = fs.readdirSync(SEED).filter(f => /^lesson_.*\.json$/.test(f));
  let file = null, d = null;
  for (const f of files) {
    if (ref === f || ref === "seed/" + f || ref === f.slice(0, -5)) { file = f; d = readJSON(path.join(SEED, f)); break; }
    const j = readJSON(path.join(SEED, f));
    if (j.id === ref || j.topicId === ref) { file = f; d = j; break; }
  }
  if (!d) throw new Error("No lesson '" + ref + "' in seed/ (give a lesson id, a topic id or a lesson_*.json name; `topics <word>` lists them)");
  if (parts && parts.length) return parts.map(p => {
    const sc = (d.scenes || []).find(s => s.id === p);
    if (sc) return "scene " + p + ":\n" + JSON.stringify(sc, null, 1);
    if (d[p] !== undefined) return p + ":\n" + JSON.stringify(d[p], null, 1);
    return p + ": no such scene or field";
  }).join("\n\n");
  const size = v => JSON.stringify(v).length;
  return ["seed/" + file + ": " + d.id + " (topic " + d.topicId + ", version " + d.version + ", " + size(d) + " chars) " + d.title,
    "fields: " + Object.keys(d).filter(k => k !== "scenes").map(k => k + (Array.isArray(d[k]) ? "[" + d[k].length + "]" : typeof d[k] === "object" && d[k] ? "{" + size(d[k]) + "}" : "")).join(", "),
    "provenance: " + String(d.provenance || "").slice(0, 240) + (String(d.provenance || "").length > 240 ? " ..." : ""),
    "scenes (id kind mins title, size):",
    ...(d.scenes || []).map(s => "  " + s.id + "  " + s.kind + "  " + (s.mins || "") + "  " + (s.title || "") + "  (" + size(s) + ")"),
    "Print one: node tools/intake.js outline " + d.id + " <scene id or field> ..."].join("\n");
}
/* A learning document's pages, compacted: text pages without their layout padding, rendered pages as the image to open. */
function pagesText(id, range) {
  const { src } = openWorkspace(id), m = String(range || "").match(/^(\d+)(?:-(\d+))?$/);
  if (!m) throw new Error("Give a page or a range, e.g. 7 or 7-12 (the document has " + src.pages + " pages)");
  const from = +m[1], to = Math.min(+(m[2] || m[1]), src.pages), dir = path.join(wsDir(id), "pages"), out = [];
  for (let p = from; p <= to; p++) {
    const png = path.join(dir, "p" + pad3(p) + ".png"), txt = path.join(dir, "p" + pad3(p) + ".txt");
    if ((src.rendered || []).includes(p) && fs.existsSync(png)) { out.push("=== page " + p + ": read the image " + shownPath(png) + (src.kind === "learning" ? " (its text layer is empty or lost symbols)" : "")); continue; }
    const t = fs.existsSync(txt) ? fs.readFileSync(txt, "utf8") : "";
    out.push("=== page " + p + "\n" + t.split(/\r?\n/).map(l => l.replace(/\s+$/, "").replace(/^ {4,}/, "").replace(/ {3,}/g, "  ")).join("\n").replace(/\n{3,}/g, "\n\n").trim());
  }
  return out.join("\n");
}

/* ------------------------------------------------------------------ skimming learning material without tokens
   Measured on 29 Nov 2026 over the ten learning PDFs then waiting (1,092 pages): their compact text is 1,069 KB, about
   270k tokens to read once, and the three learning documents finished before then gave 60 concepts of which 46 were
   already covered and 13 outside the syllabus, one partial. Reading every page in full to find the one gap is where a
   learning run's tokens went. A page's digest (its headings, definition and theorem lines, and the first line of each
   paragraph, at most eight lines, then up to ten technical words those lines do not show) is 402 KB over the same pages.
   Checked against those 60 concepts: of the 59 on pages with text, the digest shows words of 57. The full page is
   opened where the digest leaves a doubt. Pages that cannot hold teaching (contents, index, references, and copies of a
   page already read) are accounted for here, by rule. */
const DIGEST_KEY = /^((\d+(\.\d+)+\.?|\d+\.|[IVX]+\.|chapter|section|unit|lecture)\s+[A-Za-z]|(definition|theorem|lemma|corollary|proposition|remark|result|properties|property|example|note)\b)/i;
function wordy(l) {
  const letters = l.replace(/[^A-Za-z]/g, "").length, solid = l.replace(/\s/g, "").length;
  return (l.match(/[A-Za-z]{3,}/g) || []).length >= 2 && solid > 0 && letters / solid > 0.6;
}
const DIGEST_LINES = 8;
function digestPage(text) {
  const key = [], firsts = [];
  for (const block of String(text || "").replace(/\r/g, "").split(/\n\s*\n/)) {
    let first = true;
    for (const raw of block.split("\n")) {
      const l = raw.trim().replace(/\s{2,}/g, "  ");
      if (!l) continue;
      if (DIGEST_KEY.test(l) && wordy(l)) { key.push(l.slice(0, 110)); first = false; }
      else if (first && wordy(l)) { firsts.push(l.slice(0, 110)); first = false; }
    }
  }
  // headings and definitions first, then paragraph openings, kept in page order, at most DIGEST_LINES a page
  const keep = new Set(key.slice(0, DIGEST_LINES));
  for (const l of firsts) { if (keep.size >= DIGEST_LINES) break; keep.add(l); }
  const all = [];
  for (const block of String(text || "").replace(/\r/g, "").split("\n")) { const l = block.trim().replace(/\s{2,}/g, "  ").slice(0, 110); if (keep.has(l) && !all.includes(l)) all.push(l); }
  return all;
}
/* Only what cannot hold teaching: a page whose first line is nothing but such a heading, or one that is mostly dot-leader
   lines. A looser first version (any line ending in a number; "Copyright" anywhere in a header) caught 10 pages of the
   queue of 29 Nov 2026, and 4 were worked tables or data examples; it also caught a chapter's opening page. A page
   skipped by rule is never read by anyone, so when in doubt it is not skipped: its digest costs a few hundred bytes. */
const MATTER = /^(table of contents|contents|index|references|bibliography|about the authors?)$/i;
function matterPage(text) {
  const lines = String(text || "").split("\n").map(l => l.trim()).filter(Boolean);
  const toc = lines.filter(l => /(\.\s?){4,}\s*\d{1,4}$/.test(l)).length;
  return MATTER.test(lines[0] || "") || (lines.length >= 6 && toc > lines.length * 0.5);
}
function shingleSet(text) {
  const w = String(text || "").normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").split(" ").filter(x => x.length > 2), s = new Set();
  for (let i = 0; i + 4 < w.length; i++) s.add(w.slice(i, i + 5).join(" "));
  return s;
}
const REPEAT = 0.9;
/* Pages of a learning workspace that need no reading: {page: why}. A page repeats when nine tenths of its five-word runs
   are on ONE earlier page: of this document, or of a learning document added before it whose worksheet already accounts
   for that page (a copy of a page nobody has read is not a page that was read). */
/* At scale: reading every earlier page again for each document took 63 s a call with 300 documents (30,000 pages,
   synthetic, 29 Nov 2026), several calls a run. So each workspace keeps a sketch of each page (pages/sketch.json: its
   SKETCH smallest shingle hashes). Pages sharing most of a sketch are candidates, and only those are read and compared. */
const SKETCH = 16;
function hash32(x) { let h = 0x811c9dc5; for (let i = 0; i < x.length; i++) { h ^= x.charCodeAt(i); h = Math.imul(h, 0x01000193); } return h >>> 0; }
function sketchOf(sh) { return [...new Set([...sh].map(hash32))].sort((x, y) => x - y).slice(0, SKETCH); }
function pageFile(d, p) { return path.join(wsDir(d), "pages", "p" + pad3(p) + ".txt"); }
function sketches(d, pages) {
  const f = path.join(wsDir(d), "pages", "sketch.json");
  try { const s = readJSON(f); if (s.pages === pages && s.k === SKETCH) return s.of; } catch (e) { /* made below */ }
  const of = {};
  for (let p = 1; p <= pages; p++) { let t = ""; try { t = fs.readFileSync(pageFile(d, p), "utf8"); } catch (e) { continue; } const sh = shingleSet(t); if (sh.size >= 30) of[p] = sketchOf(sh); }
  try { fs.writeFileSync(f, JSON.stringify({ pages, k: SKETCH, of })); } catch (e) { /* a cache */ }
  return of;
}
function pageFlags(id) {
  const { src } = openWorkspace(id), flags = {}, byHash = new Map();
  const added = d => { try { return fs.statSync(path.join(wsDir(d), "source.json")).mtimeMs; } catch (e) { return Infinity; } };
  const note = (sk, d, p) => sk.forEach(h => { const l = byHash.get(h); if (l) l.push(d + " " + p); else byHash.set(h, [d + " " + p]); });
  const mine = added(id), own = sketches(id, src.pages), wanted = new Set(Object.values(own).flat());
  const others = fs.existsSync(DIR) ? fs.readdirSync(DIR).filter(d => d !== id && /^[0-9a-f]{12}$/.test(d) && added(d) < mine) : [];
  for (const d of others) {
    let s, sheet; try { s = readJSON(path.join(wsDir(d), "source.json")); if (s.kind !== "learning") continue; sheet = readJSON(path.join(wsDir(d), KINDS.learning)); } catch (e) { continue; }
    const done = new Set([].concat(sheet.read || []));
    (sheet.items || []).forEach(c => [].concat(c.pages || []).forEach(p => done.add(p)));
    const sk = sketches(d, s.pages);
    for (const p of done) if (sk[p]) note(sk[p].filter(h => wanted.has(h)), d, p);
  }
  for (let p = 1; p <= src.pages; p++) {
    let t = ""; try { t = fs.readFileSync(pageFile(id, p), "utf8"); } catch (e) { /* none */ }
    if (t.replace(/\s+/g, "").length < TEXT_PAGE) continue;                       // an image page: it must be read
    if (matterPage(t)) { flags[p] = "contents, index or references"; continue; }
    const sk = own[p]; if (!sk) continue;
    const shared = {}; sk.forEach(h => (byHash.get(h) || []).forEach(w => { shared[w] = (shared[w] || 0) + 1; }));
    const cands = Object.entries(shared).filter(x => x[1] >= sk.length / 2).sort((x, y) => y[1] - x[1]).slice(0, 3);
    if (cands.length) {
      const sh = shingleSet(t);
      for (const [w] of cands) {
        const [d, q] = w.split(" "); let other; try { other = shingleSet(fs.readFileSync(pageFile(d, +q), "utf8")); } catch (e) { continue; }
        let hit = 0; sh.forEach(x => { if (other.has(x)) hit++; });
        if (hit / sh.size >= REPEAT) { flags[p] = "repeats " + (d === id ? "" : d + " ") + "p" + q; break; }
      }
    }
    note(sk, id, p);
  }
  return flags;
}
/* The technical words of a page its digest lines do not show: known to the lessons, but to at most a quarter of them,
   rarest first. Measured on the 59 concepts with text in the finished worksheets: the digest lines alone showed no word
   of 5 of them (Jensen and Chebyshev, gamma and beta functions, the empirical CDF); with these, of 2. */
let lessonWords = null;
function rareWords() {
  if (lessonWords) return lessonWords;
  const df = new Map(); let n = 0;
  const strings = (o, a) => { if (typeof o === "string") a.push(o); else if (o && typeof o === "object") Object.values(o).forEach(x => strings(x, a)); return a; };
  for (const f of fs.readdirSync(SEED).filter(x => /^lesson_.*\.json$/.test(x))) {
    let d; try { d = readJSON(path.join(SEED, f)); } catch (e) { continue; }
    n++;
    new Set((strings(d, []).join(" ").normalize("NFKC").toLowerCase().match(/[a-z]{4,}/g) || [])).forEach(w => df.set(w, (df.get(w) || 0) + 1));
  }
  return lessonWords = { df, n };
}
function alsoOnPage(text, digest) {
  const { df, n } = rareWords(), shown = digest.join(" ").toLowerCase();
  const on = new Set(String(text || "").normalize("NFKC").toLowerCase().match(/[a-z]{4,}/g) || []);
  return [...on].filter(w => df.has(w) && df.get(w) <= Math.max(1, n * 0.25) && !shown.includes(w)).sort((a, b) => df.get(a) - df.get(b) || a.localeCompare(b)).slice(0, 10);
}
const SKIM_BUDGET = 40000;
/* The digests of a learning document's pages from `from`, until the budget of characters is used (a range caps it). */
function skim(id, range, opts) {
  const { src, sheet } = openWorkspace(id), budget = +(opts && opts.budget) || SKIM_BUDGET, flags = pageFlags(id);
  const seen = new Set([].concat(sheet && sheet.read || []));
  ((sheet && sheet.items) || []).forEach(c => [].concat(c.pages || []).forEach(p => seen.add(p)));
  const m = String(range || "").match(/^(\d+)(?:-(\d+))?$/);
  let from = m ? +m[1] : 1; const to = m && m[2] ? Math.min(+m[2], src.pages) : src.pages;
  if (!m) while (from <= src.pages && (seen.has(from) || flags[from])) from++;
  const dir = path.join(wsDir(id), "pages"), out = [], auto = [];
  let used = 0, last = from - 1;
  for (let p = from; p <= to; p++) {
    let line;
    const png = path.join(dir, "p" + pad3(p) + ".png"), t = fs.existsSync(path.join(dir, "p" + pad3(p) + ".txt")) ? fs.readFileSync(path.join(dir, "p" + pad3(p) + ".txt"), "utf8") : "";
    if (flags[p]) { line = "--- p" + p + ": " + flags[p] + " (accounted for; nothing to read)"; auto.push(p); }
    else if (t.replace(/\s+/g, "").length < TEXT_PAGE) line = "--- p" + p + ": no text layer; read the image " + shownPath(png);
    else {
      const d = digestPage(t), also = alsoOnPage(t, d), thin = d.length < 3 && t.replace(/\s+/g, "").length > 600;
      line = "--- p" + p + ((src.rendered || []).includes(p) ? " (symbols lost in the text; image " + shownPath(png) + ")" : "") + "\n" + d.join("\n") + (d.length ? "\n" : "") +
        (also.length ? "also: " + also.join(", ") + "\n" : "") + (thin || !d.length ? "(thin digest: mostly formulas or a table; open this page)\n" : "");
      line = line.replace(/\n$/, "");
    }
    if (used && used + line.length > budget) break;
    out.push(line); used += line.length + 1; last = p;
  }
  const head = "Digest of pages " + from + "-" + last + " of " + src.pages + ": headings, definition and theorem lines, and each paragraph's first line. " +
    "Open a page in full (pages " + id + " <n>) only where the digest leaves a doubt, above all for a concept that may be partial or missing.";
  const tail = last < src.pages ? "Next unskimmed page: " + (last + 1) + " (skim " + id + " continues from there once these are saved with put)." : "That is the end of the document.";
  return { text: [head].concat(out, [tail]).join("\n"), from, last, auto };
}
/* Lessons whose id, topic or title matches any word, one line each with their scene titles: comparing a section of a
   source with the lessons needs this, not the lesson JSON. All 130 lessons are 74 KB this way, so a word is required. */
function lessonMap(words) {
  const ws = (words || []).map(w => String(w).toLowerCase()).filter(Boolean);
  if (!ws.length) throw new Error("Give a word or a topic id, e.g. map markov, or map stochastic-t4");
  const T = catalogTopics(), out = [];
  for (const f of fs.readdirSync(SEED).filter(x => /^lesson_.*\.json$/.test(x)).sort()) {
    let d; try { d = readJSON(path.join(SEED, f)); } catch (e) { continue; }
    if (!d || !Array.isArray(d.scenes)) continue;
    const hay = (d.id + " " + d.topicId + " " + (d.title || "") + " " + ((T[d.topicId] || {}).name || "")).toLowerCase();
    if (!ws.some(w => hay.includes(w))) continue;
    out.push(d.id + " [" + d.topicId + "] " + (d.title || "") + "\n  scenes: " + d.scenes.map(s => String(s.title || s.id || "").slice(0, 48)).join("; "));
  }
  return out;
}
/* A learning document every concept of which is covered or outside the syllabus changes no lesson: record that it was
   assessed (tools/intake-sources/<id>.json) and write the run's result, with no verification script, which such a
   change does not need. The watcher gathers these into one PR. */
function finish(id, S, bundleDir) {
  const { src, sheet } = openWorkspace(id);
  if (src.kind !== "learning") throw new Error("finish is for learning material; a question document ends with build");
  const P = check(id, S);
  if (P.length) throw new Error("The worksheet does not pass check yet: " + P.slice(0, 5).join("; "));
  const nx = learningNext(id, src, sheet, {});
  if (nx.stage !== "build") throw new Error("Not every page is accounted for yet (" + nx.text.split("\n")[0] + "): skim the rest first");
  const act =sheet.items.filter(c => c.status === "partial" || c.status === "missing");
  if (act.length) throw new Error(act.length + " concept(s) are partial or missing (" + act.slice(0, 3).map(c => c.concept).join("; ") + "): edit those lessons (step 6) instead of finish");
  const entry = { title: src.title, kind: "learning", status: "assessed", outputs: [], sha256: [src.sha256], files: [src.file] };
  const rel = "tools/intake-sources/" + id + ".json";
  if (!bundleDir) { fs.mkdirSync(path.join(ROOT, "tools", "intake-sources"), { recursive: true }); writeJSON(path.join(ROOT, rel), entry); }
  gaps(id, S);
  const n = s => sheet.items.filter(c => c.status === s).length;
  const result = { status: "ready", title: "Assess " + src.title.slice(0, 60) + ": the lessons already cover it",
    body: "Learning source `" + src.file + "` (" + src.pages + " pages) assessed against the lessons: " + n("covered") + " concepts covered, " + n("outside") +
      " outside the Paper 2 syllabus, none partial or missing, so no lesson changes. This registers it as assessed so it is not read again.\n\n" +
      sheet.items.map(c => "- " + c.concept + " (pp. " + c.pages.join(", ") + "): " + c.status + (c.lesson ? ", `" + c.lesson + "`" : "") + (c.note ? " — " + c.note : "")).join("\n"),
    files: [rel], source: src.file };
  // the watcher finishes a source itself: the entry goes straight to the bundle, with no worktree and no agent
  if (bundleDir) { fs.mkdirSync(bundleDir, { recursive: true }); writeJSON(path.join(bundleDir, id + ".json"), Object.assign({}, entry, { bundle: { title: result.title, body: result.body, source: src.file } })); }
  else if (process.env.INTAKE_RESULT) writeJSON(process.env.INTAKE_RESULT, result);
  return { rel, result };
}

/* ------------------------------------------------------------------ who acts next on a document: code, or the model
   Measured on 28 Nov 2026: the runs that only finished a document (check, gaps, build, the result file) cost 72k to 208k
   tokens each, and every one of those steps is code. So the state of a worksheet decides who acts next. The model is
   started only for a named task that needs judgement; everything else the watcher does itself. */
/* Kept questions that look like one already in the app. Over the 357 kept questions of the three banks built by then, 7
   scored this high and all were new questions, so the pair is a question for a reader; the other 350 are settled here.
   The reader answers with decision "repeat", or with distinctFrom: the id it was compared with. */
function nearRepeats(id, S) {
  const { src, sheet } = openWorkspace(id);
  const own = new Set(loadRegister().filter(r => (r.sha256 || []).includes(src.sha256)).flatMap(r => r.outputs || []));
  const index = indexItems(S.items.filter(i => !own.has(i.file)));
  return (sheet.items || []).filter(q => q && q.decision === "keep").map(q => ({ q, b: nearest(itemText(q), index) }))
    .filter(x => x.b && x.b.score >= DUPLICATE && x.q.distinctFrom !== x.b.item.id)
    .map(x => ({ n: x.q.n, score: +x.b.score.toFixed(2), id: x.b.item.id, text: itemText(x.q), other: x.b.item.text }));
}
function actor(id, S) {
  const { src, sheet } = openWorkspace(id);
  if (src.kind !== "questions") {
    const nx = learningNext(id, src, sheet, {}), items = (sheet && sheet.items) || [];
    const seen = new Set([].concat(sheet && sheet.read || [], Object.keys(pageFlags(id)).map(Number)));
    items.forEach(c => [].concat(c.pages || []).forEach(p => seen.add(p)));
    const at = { done: Math.min(seen.size, src.pages), total: src.pages };
    if (nx.stage !== "build") return Object.assign({ who: "model", task: "skim", remaining: remainingDigest(id, seen) }, at);
    if (items.length) { const P = check(id, S); if (P.length) return Object.assign({ who: "model", task: "fix", problems: P.slice(0, 12) }, at); }
    else return Object.assign({ who: "model", task: "fix", problems: ["every page is accounted for but no concept is recorded"] }, at);
    const act = items.filter(c => c.status === "partial" || c.status === "missing");
    const uniq = k => [...new Set(act.map(c => c[k]).filter(isStr))];
    return Object.assign(act.length ? { who: "model", task: "edit-lessons", concepts: act.length, topics: uniq("topic"), lessons: uniq("lesson") } : { who: "code", task: "finish" }, at);
  }
  const nb = nextBatch(id, {}), items = (sheet && sheet.items) || [], cov = (sheet && sheet.covers) || {};
  const at = { done: items.length, total: Number.isInteger(cov.to) ? Math.max(items.length, cov.to - (cov.from || 1) + 1) : Math.max(items.length + 1, src.pages * 2) };
  if (nb.stage === "transcribe") return Object.assign({ who: "model", task: "transcribe" }, at);
  const P = check(id, S);
  if (P.length) return Object.assign({ who: "model", task: "fix", problems: P.slice(0, 12) }, at);
  const st = explain(id, {});
  if (st.left) return Object.assign({ who: "model", task: "explain", stage: "explain" }, { done: st.done.length, total: st.kept });
  if (st.problems.length) return Object.assign({ who: "model", task: "fix", problems: st.problems.slice(0, 12) }, at);
  const near = nearRepeats(id, S);
  if (near.length) return Object.assign({ who: "model", task: "repeats", near: near.slice(0, 20) }, at);
  return Object.assign({ who: "code", task: "build" }, at);
}
/* How much digest text the pages still to skim would print: lets the watcher give one run several small documents. */
function remainingDigest(id, seen) {
  const { src } = openWorkspace(id); let n = 0;
  for (let p = 1; p <= src.pages; p++) {
    if (seen.has(p)) continue;
    const f = path.join(wsDir(id), "pages", "p" + pad3(p) + ".txt"), t = fs.existsSync(f) ? fs.readFileSync(f, "utf8") : "";
    n += t.replace(/\s+/g, "").length < TEXT_PAGE ? 4000 : digestPage(t).join("\n").length + 120;   // an image costs about 1,000 tokens
  }
  return n;
}
/* What the model is asked, in words, for the tasks that next's own text does not cover. */
function taskText(id, a) {
  if (a.who === "code") return "Nothing here needs you: the watcher does the rest (" + a.task + ") itself. End your run.";
  if (a.task === "fix") return "Fix these in the worksheet with put (re-solve where an answer disagrees):\n" + a.problems.map(p => "  - " + p).join("\n");
  if (a.task === "repeats") return "These kept questions look like one already in the app. For each pair decide with put: {\"n\": <n>, \"decision\": \"repeat\", \"note\": \"repeats <id>\"} if it asks the same thing " +
    "(same numbers or only reworded), or {\"n\": <n>, \"distinctFrom\": \"<id>\"} if it is a different question.\n" +
    a.near.map(x => "Q" + x.n + " (" + x.score + ") " + x.text.slice(0, 400) + "\n   " + x.id + ": " + String(x.other).slice(0, 400)).join("\n");
  return null;
}
/* A bank name from the title: lower case, digits kept, never one already used. */
function bankName(title, id) {
  const full = String(title || "").normalize("NFKD").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^[^a-z]+|_+$/g, "");
  // a cut title can be the same for two papers that wait side by side (Paper II and Paper III): the id keeps them apart
  let n = full.length > 34 ? full.slice(0, 29).replace(/_+$/, "") + "_" + id.slice(0, 4) : full;
  if (n.length < 3) n = "source_" + id.slice(0, 6);
  const taken = x => fs.existsSync(path.join(ROOT, x + "_bank.py")) || fs.existsSync(path.join(ROOT, "verify_" + x + ".py"));
  return taken(n) ? n + "_" + id.slice(0, 4) : n;
}
/* The end of a question document, with no agent: build, then the run's result. */
function autobuild(id, S) {
  const a = actor(id, S);
  if (a.who !== "code" || a.task !== "build") throw new Error("not ready to build: next is " + a.who + " (" + a.task + ")");
  const { src } = openWorkspace(id), r = build(id, { name: bankName(src.title, id) }, S);
  const kept = openWorkspace(id).sheet.items.filter(q => q.decision === "keep").length;
  const result = { status: "ready", title: ("Add " + kept + " questions: " + src.title).slice(0, 100), bodyFile: path.join(wsDir(id), "pr-body.md"), verify: r.verify, files: r.files, source: src.file };
  if (process.env.INTAKE_RESULT) writeJSON(process.env.INTAKE_RESULT, result);
  return result;
}

/* ------------------------------------------------------------------ similarity of two question texts */
/* Words are compared after Unicode folding (X₁ → x1), with spelled-out Greek mapped to the letter (rho → ρ), so a plain
   ASCII transcription still meets the Unicode text in seed/. Each shared word counts by its rarity across seed/ (IDF):
   "random" and "let" say little, "wishart" or "hotelling" say a lot. */
const GREEK = { alpha: "α", beta: "β", gamma: "γ", delta: "δ", epsilon: "ε", theta: "θ", lambda: "λ", mu: "μ", nu: "ν", pi: "π",
  rho: "ρ", sigma: "σ", tau: "τ", phi: "φ", chi: "χ", psi: "ψ", omega: "ω" };
function itemText(i) { return [i.stem, ...(i.statements || []), ...(i.options || [])].filter(s => typeof s === "string").join(" "); }
function tokens(s) {
  const out = new Set();
  String(s || "").normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").split(" ").forEach(w => {
    w = GREEK[w] || w;
    if (w.length > 1 || /[\p{N}\p{Script=Greek}]/u.test(w)) out.add(w);
  });
  return out;
}
function jaccard(a, b, weight) {
  const wt = weight || (() => 1);
  let inter = 0, union = 0;
  for (const x of a) { const v = wt(x); union += v; if (b.has(x)) inter += v; }
  for (const x of b) if (!a.has(x)) union += wt(x);
  return union ? inter / union : 0;
}
/* Index seed items once: token sets and the IDF weight of every word. */
function indexItems(seedItems) {
  const df = new Map();
  seedItems.forEach(s => { s.tok = s.tok || tokens(s.text); s.tok.forEach(w => df.set(w, (df.get(w) || 0) + 1)); });
  const N = seedItems.length, idf = new Map();
  df.forEach((n, w) => idf.set(w, Math.log((N + 1) / (n + 1))));
  const unseen = Math.log(N + 1);
  return { items: seedItems, weight: w => idf.has(w) ? idf.get(w) : unseen };
}
function nearest(text, index) {
  const t = tokens(text); let best = null;
  for (const s of index.items) {
    const v = jaccard(t, s.tok, index.weight);
    if (!best || v > best.score) best = { score: v, item: s };
  }
  return best;
}

/* ------------------------------------------------------------------ workspaces */
const wsDir = id => path.join(DIR, id);
/* A path as the reader should type it: relative when it is inside the repository, absolute otherwise. An unattended run
   works in a worktree while INTAKE_DIR points elsewhere, and a relative path would send it to the wrong folder. */
function shownPath(p) {
  const rel = path.relative(ROOT, p);
  return (rel && !rel.startsWith("..") && !path.isAbsolute(rel) ? rel : path.resolve(p)).split(path.sep).join("/");
}
function openWorkspace(id) {
  if (!/^[0-9a-f]{12}$/.test(id || "")) throw new Error("A workspace id is the 12 hex characters `add` printed. `list` shows them.");
  const f = path.join(wsDir(id), "source.json");
  if (!fs.existsSync(f)) throw new Error("No workspace " + id + " in " + DIR + ". `list` shows the ones there are.");
  const src = readJSON(f), sheetFile = path.join(wsDir(id), KINDS[src.kind]);
  const sheet = fs.existsSync(sheetFile) ? readJSON(sheetFile) : null;
  if (sheet && Array.isArray(sheet.items)) sheet.items.forEach(q => { if (q && q.format === "multi") for (const k of ["answer", "printedKey"]) if (q[k] != null) q[k] = letterSet(q[k]); });
  return { src, sheetFile, sheet };
}
/* The true letters of a multiple-correct question as "AC", however they were saved: ["A","C"], "A, C", "A;C", "A and C".
   A list reached the build as "A,C" and stopped it (GATE 2024, 28 Dec 2026). Anything else is left for `check` to report. */
function letterSet(v) {
  const t = Array.isArray(v) ? v.join(",") : v;
  return typeof t === "string" && /^\s*[A-D](?:\s*(?:[,;&]|\band\b)?\s*[A-D])*\s*$/.test(t) ? t.replace(/and|[^A-D]/g, "") : v;
}

/* pdftotext drops glyphs it cannot map (maths fonts): they come out as U+FFFD, or as empty brackets where P(A) or f(x) was.
   Measured: a quiz PDF showed 13 empty "( )" on one page; a textbook page lost 23 Greek letters as U+FFFD. */
function symbolsLost(text) {
  return (text.match(/�/g) || []).length >= 2 || (text.match(/\(\s*\)/g) || []).length >= 2;
}

function tool(name, args) {
  const r = spawnSync(name, args, { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
  if (r.error) throw new Error(name + " is not available (" + r.error.code + "). Install poppler, or run from Git Bash, which ships it.");
  if (r.status !== 0) throw new Error(name + " failed: " + (r.stderr || "").trim().slice(0, 300));
  return r.stdout;
}

/* Every page's text, from one pdftotext: it ends each page with a form feed. One process per page took 2.7 s a page on a
   damaged PDF against 1.5 s for all 24 (25 Dec 2026). If the count does not come out, read page by page. */
function splitPages(all, pages) { const t = all.split("\f"); return t.length === pages + 1 && t[pages] === "" ? t.slice(0, pages).map(x => x + "\f") : null; }
function pageTexts(file, pages) {
  let t = null; try { t = splitPages(tool("pdftotext", ["-layout", file, "-"]), pages); } catch (e) { /* page by page says why */ }
  return t || Array.from({ length: pages }, (_, k) => tool("pdftotext", ["-f", String(k + 1), "-l", String(k + 1), "-layout", file, "-"]));
}

function add(file, opts) {
  if (!file || !fs.existsSync(file)) throw new Error("No such file: " + file);
  if (!KINDS[opts.kind]) throw new Error("Say what the document is: --kind questions (a past paper, compilation or answer key) or --kind learning (a textbook, notes, lecture).");
  const bytes = fs.readFileSync(file);
  if (bytes.slice(0, 5).toString("latin1") !== "%PDF-") throw new Error("Only PDF files are supported; " + path.basename(file) + " does not start with %PDF-.");
  const sha256 = crypto.createHash("sha256").update(bytes).digest("hex"), id = sha256.slice(0, 12), dir = wsDir(id);
  if (fs.existsSync(path.join(dir, "source.json"))) {
    const s = readJSON(path.join(dir, "source.json"));
    console.log("Already registered as " + id + " (" + s.kind + ", " + s.pages + " pages, first added as " + s.file + "). Nothing changed.");
    return s;
  }
  const info = tool("pdfinfo", [file]), pages = +((info.match(/^Pages:\s+(\d+)/m) || [])[1] || 0);
  if (!pages) throw new Error("pdfinfo could not read a page count from " + file);
  fs.mkdirSync(path.join(dir, "pages"), { recursive: true });
  // Which pages to render as images. A question document: every page, because a page with plenty of text can still carry
  // its question as a pasted picture, and its maths may be in fonts the text layer cannot decode. Learning material: pages
  // with no usable text, and pages where the text layer visibly lost symbols. Pass --render all to render everything.
  const renderAll = opts.render === "all" || opts.kind === "questions";
  const imagePages = [], symbolPages = [], rendered = [];
  const texts = pageTexts(file, pages);
  for (let p = 1; p <= pages; p++) {
    const text = texts[p - 1];
    fs.writeFileSync(path.join(dir, "pages", "p" + pad3(p) + ".txt"), text);
    const chars = text.replace(/\s+/g, "").length;
    if (chars < TEXT_PAGE) imagePages.push(p);
    else if (symbolsLost(text)) symbolPages.push(p);
    if (renderAll || chars < TEXT_PAGE || symbolsLost(text)) rendered.push(p);
  }
  if (rendered.length) {
    const job = path.join(dir, "render.json");
    writeJSON(job, { file: path.resolve(file), dir: path.join(dir, "pages"), pages: rendered });
    const r = spawnSync(process.execPath, [path.join(__dirname, "intake-pages.js"), job], { encoding: "utf8", windowsHide: true, maxBuffer: 16 * 1024 * 1024 });
    fs.unlinkSync(job);
    if (r.status !== 0) throw new Error((r.stderr || String(r.error || "rendering the pages failed")).trim().slice(0, 400));
  }
  const src = { schema: 1, id, sha256, file: path.basename(file), path: path.resolve(file), size: bytes.length, pages, kind: opts.kind,
    title: opts.title || path.basename(file, path.extname(file)), imagePages, symbolPages, rendered };
  if (isStr(opts.pyq)) src.pyq = opts.pyq;                          // a real past paper of this exam: its bank says so
  writeJSON(path.join(dir, "source.json"), src);
  const sheet = opts.kind === "questions" ? { source: id, covers: { from: 1, to: null }, items: [] } : { source: id, items: [] };
  writeJSON(path.join(dir, KINDS[opts.kind]), sheet);
  if (opts.kind === "learning") sketches(id, pages);              // the page sketches that finding copied pages needs
  const rel = shownPath(dir);
  console.log("Registered " + id + ": " + src.title + " (" + pages + " pages, " + opts.kind + ").");
  const notes = [];
  if (imagePages.length) notes.push(imagePages.length + " with no usable text layer");
  if (symbolPages.length) notes.push(symbolPages.length + " whose text layer lost maths symbols");
  console.log(rendered.length === pages ? "All " + pages + " pages rendered as images to read" + (notes.length ? " (" + notes.join(", ") + ")" : "") + ": " + rel + "/pages/p###.png. Read the images; the .txt files are for searching only."
    : rendered.length ? rendered.length + " page(s) rendered as images to read (" + notes.join(", ") + "): " + rel + "/pages/p###.png. The rest have a clean text layer: p###.txt"
    : "Every page has a clean text layer: " + rel + "/pages/p###.txt");
  console.log("Next: read the pages and fill " + rel + "/" + KINDS[opts.kind] + " (docs/SOURCE_INTAKE.md), then run: node tools/intake.js check " + id);
  return src;
}

function list() {
  if (!fs.existsSync(DIR)) { console.log("No sources registered yet. Start with: node tools/intake.js add <file.pdf> --kind questions|learning"); return []; }
  const rows = fs.readdirSync(DIR).filter(d => fs.existsSync(path.join(DIR, d, "source.json"))).sort().map(d => {
    const { src, sheet } = openWorkspace(d), n = sheet && Array.isArray(sheet.items) ? sheet.items.length : 0;
    return { id: d, kind: src.kind, pages: src.pages, entries: n, title: src.title };
  });
  rows.forEach(r => console.log(r.id + "  " + r.kind.padEnd(9) + "  " + String(r.pages).padStart(4) + " pp  " + String(r.entries).padStart(4) + " entries  " + r.title));
  if (!rows.length) console.log("No sources registered yet.");
  return rows;
}

/* ------------------------------------------------------------------ scan: decide what to process next */
/* The owner drops PDFs in one folder; `scan` decides. For every PDF it works out, from the file name and the text of its
   first pages, whether it is already turned into content (tools/intake-sources.json), personal, unreadable, a duplicate,
   in progress here, a question document or learning material, and ranks what is left. The rules are plain and printed
   with every decision, so a wrong call is easy to see and to override with `add --kind`. */
const REGISTER = path.join(ROOT, "tools", "intake-sources.json");
const RX = {
  personalName: /receipt|application|admit.?card|aadha+r|pan.?card|mark.?sheet|certificate|invoice|bank.?statement|resume|\bcv\b|passport|id.?card|salary|payslip/i,
  personalText: /application\s*(no|number)|roll\s*(no|number)|date\s*of\s*birth|father'?s\s*name|registration\s*(no|number)|candidate'?s\s*name|aadha+r/i,
  paperName: /\bpyq|previous.?year|question.?paper|\bpaper\b|\bgate\b|\bcsir\b|\bugc\b|\bnet\b|\bjam\b|\b20\d\d\b/i,
  practiceName: /quiz|\btest\b|mock|assignment|practi[cs]e|question|exercise|problem|solution/i,
  // the printed cover of an unused booklet: its roll-number boxes are blank, so it is a paper, not somebody's document
  blankCover: /to be filled by the candidate/i,
  filledIn: /candidate'?s?\s*name\s*[:\-]?\s*[A-Z]|chosen option|exam day photo/i,
  paperText: /question paper name|\bnet syllabus\b|to be filled by the candidate/i,
  syllabusDoc: /\bNET SYLLABUS\b/i,
  // the general paper (Paper 1), which is outside every subject's intake (tools/intake-run.md, Never)
  paper1Name: /^(paper.?(i|1)[ _.\-]|communication|data.?int|information.?and.?communication|mathematical.?reasoning|people.?development|reading.?comprehension|research.?aptitude|teaching.?aptitude|logical.?reasoning|higher.?education)/i,
  learningName: /notes?|book|guide|course|chapter|cheat|formula|lecture|introduction|methods|theory|handbook/i,
  question: /\bq\.?\s?\d{1,3}\b|question\s*[:\-–]*\s*\d+|^\s*\(\d{1,3}\)|\(\s?[a-d]\s?\)\s/gim,
  numbered: /^\s*\d{1,3}[.)]\s+[A-Z][a-z]/gm,      // "1. Two coins are tossed": counted only when the name says questions
  syllabus: /probab|statist|distribut|estimat|regress|varian|random|sampl|hypothes|markov|stochastic|inference|time.?series|bayes|anova|design|multivariate|nonparametric|physical.?education|sports?\b|physiolog|kinesiolog|biomechanic|athlet|olympic|\bPE unit\b/i,
};

/* The register is tools/intake-sources.json (the sources registered before 28 Nov 2026) plus one file per source in
   tools/intake-sources/<workspace id>.json. Every content PR appending to the one file conflicted with the next open
   one (#156 after #154 merged), so `build` writes its own file instead. */
const REGISTER_DIR = path.join(ROOT, "tools", "intake-sources");
function loadRegister() {
  let all = [];
  try { all = readJSON(REGISTER).sources || []; } catch (e) { /* none yet */ }
  try { for (const f of fs.readdirSync(REGISTER_DIR).filter(x => /\.json$/.test(x)).sort()) { try { all.push(readJSON(path.join(REGISTER_DIR, f))); } catch (e) { /* a broken entry is reported by check.sh */ } } } catch (e) { /* no directory yet */ }
  return all;
}

/* Decide one file from facts already gathered, so it can be tested without a PDF. f: { name, sha256, pages (0 if unreadable),
   text (first pages), textChars, inProgress: {kind, done, total} | null }. */
function classify(f, register, seen) {
  const name = f.name, text = f.text || "";
  // an entry marked "partial" is a paper that was closed too early: it goes back in the queue, and build makes it "banked"
  const banked = register.find(s => s.status !== "partial" && ((s.sha256 || []).includes(f.sha256) || (!(s.sha256 || []).length && (s.files || []).some(n => n.toLowerCase() === name.toLowerCase()))));
  if (banked) return { decision: "skip", why: "already in the app: " + banked.title + " → " + (banked.outputs || []).join(", ") };
  if (seen[f.sha256]) return { decision: "skip", why: "duplicate of " + seen[f.sha256] };
  if (f.bundled) return { decision: "skip", why: "assessed; waits in the next bundled PR (.cache/intake/bundle/)" };
  if (RX.personalName.test(name) || RX.filledIn.test(text) || (RX.personalText.test(text.slice(0, 4000)) && !RX.blankCover.test(text.slice(0, 4000)))) return { decision: "skip", why: "looks personal (name or first page); never processed" };
  if (!f.pages) return { decision: "skip", why: "unreadable PDF (pdfinfo failed); download it again" };
  if (f.inProgress) {
    const p = f.inProgress;
    return { decision: "process", kind: p.kind, score: 100, why: "already started here (" + p.done + " entries" + (p.passes ? ", worksheet passes check" : "") + "); finish it first" };
  }
  if (RX.paper1Name.test(name)) return { decision: "skip", why: "Paper 1 material; intake covers the subject papers only" };
  if (RX.syllabusDoc.test(text)) return { decision: "skip", why: "the official syllabus; it is already the catalog" };
  const imageOnly = f.textChars < 300;
  const paper = RX.paperName.test(name) || RX.paperText.test(text), practice = RX.practiceName.test(name), learning = RX.learningName.test(name);
  const qs = (text.match(RX.question) || []).length + (paper || practice ? (text.match(RX.numbered) || []).length : 0);
  const inSyllabus = RX.syllabus.test(name) || RX.syllabus.test(text);
  let kind = null, score = 0, why;
  if (paper || practice || qs >= 8 && !learning) {
    kind = "questions";
    score = paper ? 40 : 30;
    const evidence = qs >= 2 ? qs + " question markers in the first pages" : imageOnly ? "pages are images" : "the name says so; the first pages' text shows no questions, so they are probably images";
    why = (paper ? "a past paper or PYQ set" : practice || qs < 8 ? "a quiz, test or question set" : "a question set") + " (" + evidence + ")";
  } else if (f.textChars >= 600 || learning) {
    kind = "learning";
    score = 10;
    why = "learning material (" + (learning ? "name says notes, book or course" : "running text, few question markers") + ")";
  } else return { decision: "look", why: "cannot tell what it is from its name or first pages; open it and use add --kind" };
  if (!inSyllabus) { score -= 8; why += "; no words of a Paper 2 subject found, so check it is in the syllabus"; }
  // smaller first within a tier: a finished small document is worth more today than a half-read large one
  score -= Math.min(f.pages, 300) / 100;
  return { decision: "process", kind, score: Math.round(score * 100) / 100, why };
}

/* Hashes are cached by path, size and modification time in .cache/intake/hashes.json: the watcher plans the folder
   before every batch, and re-hashing every PDF (one of them 508 MB) cost most of the 8 s a plan took. */
let hashCache = null;
function sha256File(file) {
  const st = fs.statSync(file), key = path.resolve(file), cf = path.join(DIR, "hashes.json");
  if (!hashCache) { try { hashCache = readJSON(cf); } catch (e) { hashCache = {}; } }
  const c = hashCache[key];
  if (c && c.size === st.size && c.mtimeMs === st.mtimeMs && /^[0-9a-f]{64}$/.test(c.sha256 || "")) return c.sha256;
  const h = crypto.createHash("sha256"), fd = fs.openSync(file, "r"), buf = Buffer.alloc(1 << 20);
  let n; while ((n = fs.readSync(fd, buf, 0, buf.length, null)) > 0) h.update(buf.subarray(0, n));
  fs.closeSync(fd);
  const sha256 = h.digest("hex");
  hashCache[key] = { size: st.size, mtimeMs: st.mtimeMs, sha256 };
  try { fs.mkdirSync(DIR, { recursive: true }); fs.writeFileSync(cf, JSON.stringify(hashCache)); } catch (e) { /* a cache only */ }
  return sha256;
}

function facts(file) {
  const name = path.basename(file), sha256 = sha256File(file);
  let pages = 0, text = "";
  const c = hashCache && hashCache[path.resolve(file)];
  if (c && c.sha256 === sha256 && Number.isInteger(c.pages) && typeof c.text === "string") { pages = c.pages; text = c.text; }   // pdfinfo + pdftotext cost ~0.4 s a file
  else {
    const info = spawnSync("pdfinfo", [file], { encoding: "utf8" });
    if (info.error) throw new Error("pdfinfo is not available (" + info.error.code + "). Install poppler, or run from Git Bash, which ships it.");
    if (info.status === 0) pages = +((info.stdout.match(/^Pages:\s+(\d+)/m) || [])[1] || 0);
    if (pages) { const t = spawnSync("pdftotext", ["-l", "3", "-layout", file, "-"], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 }); text = (t.stdout || "").slice(0, 20000); }
    if (c && c.sha256 === sha256) { c.pages = pages; c.text = text; try { fs.writeFileSync(path.join(DIR, "hashes.json"), JSON.stringify(hashCache)); } catch (e) { /* a cache only */ } }
  }
  let inProgress = null;
  const ws = path.join(DIR, sha256.slice(0, 12), "source.json");
  if (fs.existsSync(ws)) {
    const { src, sheet } = openWorkspace(sha256.slice(0, 12));
    inProgress = { kind: src.kind, done: sheet && Array.isArray(sheet.items) ? sheet.items.length : 0 };
  }
  const bundled = fs.existsSync(path.join(DIR, "bundle", sha256.slice(0, 12) + ".json"));
  return { name, file, sha256, pages, text, textChars: text.replace(/\s+/g, "").length, inProgress, bundled };
}

/* The decisions for a folder, without printing: { rows, todo (best first), rest }. tools/intake-watch.js calls this. */
function plan(folder) {
  if (!folder || !fs.existsSync(folder) || !fs.statSync(folder).isDirectory()) throw new Error("Give the folder that holds the PDFs: node tools/intake.js scan \"<folder>\"");
  const register = loadRegister(), seen = {}, rows = [];
  let S = null;                                      // read the seed once, and only when a started document needs it
  for (const n of fs.readdirSync(folder).filter(x => /\.pdf$/i.test(x)).sort()) {
    const f = facts(path.join(folder, n));
    if (f.inProgress) { try { f.inProgress.passes = check(f.sha256.slice(0, 12), S = S || loadSeed()).length === 0; } catch (e) { /* report as started */ } }
    const c = classify(f, register, seen);
    if (!seen[f.sha256]) seen[f.sha256] = n;
    rows.push(Object.assign({ name: n, file: f.file, pages: f.pages, sha256: f.sha256 }, c));
  }
  const todo = rows.filter(r => r.decision === "process").sort((a, b) => b.score - a.score || a.name.localeCompare(b.name));
  return { rows, todo, rest: rows.filter(r => r.decision !== "process") };
}

function scan(folder, opts) {
  const { rows, todo, rest } = plan(folder);
  console.log("To process, best first:");
  todo.forEach((r, k) => console.log(String(k + 1).padStart(3) + ". " + r.name + "  [" + r.kind + ", " + r.pages + " pp]  " + r.why));
  if (!todo.length) console.log("  nothing new.");
  console.log("\nSkipped or needing a look:");
  rest.forEach(r => console.log("   - " + r.name + ": " + r.why));
  if (!rest.length) console.log("   none.");
  const next = todo[0];
  if (!next) return { rows, next: null };
  console.log("\nNext: " + next.name + " as " + next.kind + ".");
  if (next.why.startsWith("already started")) console.log("Finish its worksheet in " + shownPath(wsDir(sha256File(next.file).slice(0, 12))) + "/, then check and gaps.");
  else if (opts.add) { console.log(""); add(next.file, { kind: next.kind }); }
  else console.log("Run: node tools/intake.js add \"" + next.file + "\" --kind " + next.kind + "    (or: scan \"" + folder + "\" --add)");
  return { rows, next };
}

/* ------------------------------------------------------------------ the worksheet checks */
/* A file written by Windows PowerShell in the console code page turns every symbol it cannot encode (∩ ∪ ᶜ − ≤)
   into "?", so "P(Aᶜ)" arrives as "P(A?)". A question mark between symbols, or U+FFFD, means the text was mangled. */
/* A '?' that stands for a lost symbol. A real question mark ends a sentence: it is followed by a space, a closing quote
   or bracket, or the end. Found in review of PR #154 (28 Nov 2026): 23 of 290 items slipped past the first version of
   this check as "2^51 ? 1" (\u2212), "P(A ? B)" (\u222A, \u2229), "a? ? b?" (a\u00B2 \u2212 b\u00B2), "{1, 2, ?, 3n}" (\u2026), "4!?3!" (\u00D7) and
   "E? denote" (E\u2081). Calibrated on every bank in seed/: no real question mark matches. */
function symbolsMangled(text) {
  return typeof text === "string" && (/\uFFFD/.test(text) || /\?\?/.test(text) ||
    /[^\s"'\u201C\u2018(]\?[^\s"'\u201D\u2019)]/.test(text) ||            // glued to text on both sides: "A?B", "4!?3!", "+?="
    /[\w)\]]\?\)/.test(text) ||                        // "P(A?)" for P(A\u1D9C)
    /\s\?\s+\S/.test(text) ||                          // " ? " between terms: "2^51 ? 1", "P(A ? B)"
    /[,({]\s*\?\s*[,)}]/.test(text) ||                 // a list's ellipsis: "{1, 2, ?, 3n}"
    /[\w)\]]\?\s+[a-z0-9]/.test(text) ||               // a sentence that goes on: "E? denote", "1? through"
    /â[\u0080-¿Œ-˜–-›€™]|Ã[\u0080-¿]|Â[ -¿]/.test(text));   // UTF-8 read as cp1252: "âˆ’" for −, "Â²" for ²
}

/* A paper closed too early. `covers.to` is the run's own guess, and on 24 Dec 2026 three papers were called complete at the
   number where a batch happened to stop: GDC 2026 at Q100 of 120, BHU 2019 at Q25 of 100 (page 14 of 46) and UP Higher
   Education 2026 at Q38 of 100 (page 13 of 32). So when every number is accounted for but more than END_PAGES pages follow
   the last question, the worksheet stays open until someone has looked at them: either a later question is found and
   `covers.to` goes up, or `covers.endsOn` names the last page that prints a question (rough work, key or solutions after). */
const END_PAGES = 3;
function endsEarly(src, sheet) {
  const cov = (sheet && sheet.covers) || {}, ps = ((sheet && sheet.items) || []).flatMap(q => [].concat(q.page)).filter(Number.isInteger);
  if (!ps.length || !Number.isInteger(cov.to)) return null;
  const last = Math.max(...ps);
  return src.pages - last > END_PAGES && cov.endsOn !== last ? { last, to: cov.to, pages: src.pages } : null;
}

function checkQuestions(src, sheet, S) {
  const P = [], items = Array.isArray(sheet.items) ? sheet.items : null;
  if (!items) return ["questions.json needs an items array"];
  const cov = sheet.covers || {};
  if (!Number.isInteger(cov.from) || !Number.isInteger(cov.to) || cov.to < cov.from)
    P.push("covers must give the question numbers this worksheet accounts for, e.g. {\"from\": 1, \"to\": 88}: set `to` to the last question number printed in the source");
  const seen = {};
  items.forEach((q, k) => {
    const at = "item " + (k + 1) + (Number.isInteger(q.n) ? " (Q" + q.n + ")" : "");
    if (!Number.isInteger(q.n)) { P.push(at + ": n must be the question number printed in the source"); return; }
    if (seen[q.n]) P.push(at + ": Q" + q.n + " appears twice"); seen[q.n] = true;
    const pages = [].concat(q.page);
    if (!pages.length || pages.some(p => !Number.isInteger(p) || p < 1 || p > src.pages)) P.push(at + ": page must be the page (or pages) it is printed on, 1 to " + src.pages);
    if (!["keep", "repeat", "left-out"].includes(q.decision)) P.push(at + ": decision must be keep, repeat or left-out");
    const prose = [q.explanation, q.keyNote, q.note, q.check].concat(Array.isArray(q.whys) ? q.whys : []);
    if (prose.some(symbolsMangled)) P.push(at + ": maths symbols in its explanation or notes were lost as '?' (not written as UTF-8); write them again and save with Python, encoding='utf-8'");
    if (q.decision !== "keep") { if (!isStr(q.note)) P.push(at + ": a " + (q.decision || "non-kept") + " question needs a note (which item it repeats, or why it is left out)"); return; }
    if (!isStr(q.stem)) P.push(at + ": stem is empty");
    if ([q.stem].concat(q.options || [], q.statements || [], q.items || [], ...(q.pairs || [])).some(symbolsMangled))
      P.push(at + ": maths symbols were lost as '?' (the file was not written as UTF-8); transcribe again and save with Python, encoding='utf-8'");
    if (!S.topics[q.topic]) P.push(at + ": topic '" + q.topic + "' is not a topic id in seed/catalog.json");
    if (q.format === "match" && !(Array.isArray(q.pairs) && q.pairs.length === 4 && q.pairs.every(p => Array.isArray(p) && p.length === 2 && p.every(isStr))))
      P.push(at + ": a match question needs pairs: four [List I entry, List II entry] rows as printed, and options like \"A-III, B-IV, C-II, D-I\"");
    if ((q.format === "order" || q.items !== undefined) && !(Array.isArray(q.items) && q.items.every(isStr) && (q.format === "order" ? q.items.length === 4 : q.items.length > 1)))
      P.push(at + ": items must list the entries to arrange or choose from (exactly four for format order; use single for any other number)");
    if (["single", "match", "order"].includes(q.format)) {
      if (!Array.isArray(q.options) || q.options.length !== 4 || q.options.some(o => !isStr(o))) P.push(at + ": a single-answer question needs its four printed options");
      else if (new Set(q.options.map(o => o.trim())).size !== 4) P.push(at + ": two options are identical; check the reading");
      if (q.printedKey != null && !(typeof q.printedKey === "string" && q.printedKey.length === 1 && LETTERS.includes(q.printedKey))) P.push(at + ": printedKey must be one letter A-D");
    } else if (q.format === "multi") {
      if (!Array.isArray(q.statements) || q.statements.length !== 4 || q.statements.some(o => !isStr(o))) P.push(at + ": a multiple-correct question needs its four printed statements");
      if (q.printedKey != null && !(typeof q.printedKey === "string" && /^[ABCD]{1,4}$/.test(q.printedKey))) P.push(at + ": printedKey must be the true letters, e.g. AC");
    } else if (q.format === "numeric") {
      if (q.printedKey != null && !isStr(String(q.printedKey))) P.push(at + ": printedKey is empty");
    } else P.push(at + ": format must be single, multi, numeric, match or order");
    if (q.answer != null && q.printedKey != null) {
      const norm = x => q.format === "multi" ? [...String(x)].sort().join("") : String(x).trim();
      if (norm(q.answer) !== norm(q.printedKey) && !isStr(q.keyNote)) P.push(at + ": the computed answer " + q.answer + " differs from the printed key " + q.printedKey + ", so it needs a keyNote saying why");
    }
  });
  if (Number.isInteger(cov.from) && Number.isInteger(cov.to)) {
    const missing = []; for (let n = cov.from; n <= cov.to; n++) if (!seen[n]) missing.push(n);
    if (missing.length) P.push("not accounted for: Q" + missing.slice(0, 20).join(", Q") + (missing.length > 20 ? " and " + (missing.length - 20) + " more" : "") + ". Every question is kept, a repeat or left out with a note");
    const outside = Object.keys(seen).map(Number).filter(n => n < cov.from || n > cov.to);
    if (outside.length) P.push("Q" + outside.join(", Q") + " lie outside covers " + cov.from + "-" + cov.to);
    const early = !missing.length && endsEarly(src, sheet);
    if (early) P.push("the worksheet ends at Q" + early.to + " on page " + early.last + " but the source has " + early.pages + " pages: look at the pages after it, then raise covers.to to the last question printed, or set covers.endsOn to " + early.last + " if no question follows");
  }
  return P;
}

function checkConcepts(src, sheet, S) {
  const P = [], items = Array.isArray(sheet.items) ? sheet.items : null;
  if (!items) return ["concepts.json needs an items array"];
  if (!items.length) P.push("concepts.json has no concepts yet");
  items.forEach((c, k) => {
    const at = "concept " + (k + 1) + (isStr(c.concept) ? " (" + c.concept.slice(0, 40) + ")" : "");
    if (!isStr(c.concept)) P.push(at + ": name the concept");
    if (!Array.isArray(c.pages) || !c.pages.length || c.pages.some(p => !Number.isInteger(p) || p < 1 || p > src.pages)) P.push(at + ": pages must list where the source treats it, 1 to " + src.pages);
    if (!["covered", "partial", "missing", "outside"].includes(c.status)) { P.push(at + ": status must be covered, partial, missing or outside"); return; }
    if (c.status === "outside") { if (!isStr(c.note)) P.push(at + ": say why it is outside the Paper 2 syllabus"); return; }
    if (!S.topics[c.topic]) P.push(at + ": topic '" + c.topic + "' is not a topic id in seed/catalog.json");
    if (c.status === "covered" || c.status === "partial") {
      const l = S.lessons[c.lesson];
      if (!l) P.push(at + ": name the lesson id that covers it (lesson '" + c.lesson + "' does not exist)");
      else if (S.topics[c.topic] && l.topicId !== c.topic) P.push(at + ": lesson " + c.lesson + " belongs to " + l.topicId + ", not " + c.topic);
    }
    if (c.status !== "covered" && !isStr(c.note)) P.push(at + ": a " + c.status + " concept needs a note: what the lesson lacks, with the source's page");
  });
  return P;
}

function check(id, S) {
  const { src, sheet, sheetFile } = openWorkspace(id);
  if (!sheet) return ["missing " + path.basename(sheetFile)];
  if (sheet.source !== id) return [path.basename(sheetFile) + " says it belongs to " + sheet.source + ", not " + id];
  return src.kind === "questions" ? checkQuestions(src, sheet, S) : checkConcepts(src, sheet, S);
}

/* ------------------------------------------------------------------ explanations and recomputation, in batches
   A long worksheet cannot be explained and independently re-solved in one run, so the second pass is also batched and
   kept in the workspace: each kept item gets an `explanation`, and verify_work.py gets a q<n>() that recomputes its answer
   by a route of its own. The final run turns the two into the bank's build and verification scripts. */
const VERIFY_WORK = "verify_work.py";
function verifyFunctions(src) {
  const have = new Set(); let m; const re = /^def q(\d+)\s*\(/gm;
  while ((m = re.exec(src || ""))) have.add(+m[1]);
  return have;
}
function explainStatus(sheet, verifySrc, batch) {
  const kept = (sheet.items || []).filter(q => q.decision === "keep").sort((a, b) => a.n - b.n);
  const fns = verifyFunctions(verifySrc), problems = [];
  if (/questions\.json|printedKey|"answer"\s*:/.test(verifySrc || "")) problems.push(VERIFY_WORK + " must recompute each answer by its own route: it may not read the worksheet or copy its answers");
  /* the build also needs, for a multiple-correct item, a reason for each statement (`whys`), and for a numeric item a
     one-line `check` usable under exam pressure */
  const mangled = q => [q.explanation, q.check].concat(Array.isArray(q.whys) ? q.whys : []).some(symbolsMangled);
  const ready = q => isStr(q.explanation) && fns.has(q.n) && !mangled(q) &&
    (q.format !== "multi" || (Array.isArray(q.whys) && q.whys.length === 4 && q.whys.every(isStr))) && (q.format !== "numeric" || isStr(q.check));
  const done = kept.filter(ready), todo = kept.filter(q => !ready(q));
  const lost = kept.filter(mangled).map(q => q.n);
  if (lost.length) problems.push("maths symbols were lost as '?' (the worksheet was not written as UTF-8) in the explanation of Q" + lost.join(", Q") +
    ": write them again and save the worksheet with Python, encoding='utf-8', never a PowerShell redirect or Set-Content");
  /* A function left over for a question later marked repeat or left out is harmless: the build keeps only the kept
     questions' functions (keptDefs). On 29 Nov 2026 two quiz worksheets were set aside for exactly that, because `put`
     can add a function but not remove one. A function for a number that is not in the worksheet at all is still an error. */
  const stated = new Set(statedOnly(verifySrc)), flat = kept.filter(q => q.format === "numeric" && stated.has(q.n)).map(q => q.n);
  if (flat.length) problems.push("q" + flat.join("(), q") + "() in " + VERIFY_WORK + " only state a number: a numeric answer must be computed");
  const extra = [...fns].filter(n => !(sheet.items || []).some(q => q.n === n));
  if (extra.length) problems.push("q" + extra.join("(), q") + "() in " + VERIFY_WORK + " match no question in the worksheet");
  return { kept: kept.length, done: done.map(q => q.n), next: todo.slice(0, batch || 30).map(q => q.n), left: todo.length, problems };
}
/* Agreement between a recomputed value and the worksheet's answer: letters exactly (multi as a set), numbers to 1e-9. */
function sameAnswer(q, got) {
  const a = String(q.answer == null ? "" : q.answer).trim(), b = String(got == null ? "" : got).trim();
  if (q.format === "multi") { const set = x => [...x.toUpperCase().replace(/[\s,;&'"\[\]{}()]/g, "")].sort().join(""); return set(a) === set(b); }   // a q<n>() may return "AC", "A,C" or a list
  if (q.format === "numeric") {
    const num = x => { const f = x.match(/^(-?\d+(?:\.\d+)?)\s*\/\s*(\d+(?:\.\d+)?)$/); return f ? +f[1] / +f[2] : (x === "" ? NaN : Number(x)); };
    const x = num(a), y = num(b);
    if (!isNaN(x) && !isNaN(y)) return Math.abs(x - y) <= 1e-9 * Math.max(1, Math.abs(x));
  }
  return a === b;
}
const RUN_VERIFY = ["import json,re,runpy,sys", "g=runpy.run_path(sys.argv[1])", "out={}",
  "for k,f in sorted(g.items()):",
  "    if re.fullmatch(r'q\\d+',k) and callable(f):",
  "        try: out[k[1:]]=str(f())",
  "        except Exception as e: out[k[1:]]='error: '+type(e).__name__+': '+str(e)[:200]",
  "print(json.dumps(out))"].join("\n");
function explain(id, opts) {
  const { src, sheet } = openWorkspace(id);
  if (src.kind !== "questions") throw new Error("explain is for question worksheets");
  if (!sheet) throw new Error("No worksheet yet in " + id);
  const vf = path.join(wsDir(id), VERIFY_WORK), vsrc = fs.existsSync(vf) ? fs.readFileSync(vf, "utf8") : "";
  const st = explainStatus(sheet, vsrc, +opts.batch || 30);
  if (vsrc && verifyFunctions(vsrc).size) {
    let r;
    for (const py of process.env.PYTHON ? [process.env.PYTHON] : ["python", "python3"]) {      // CI has only python3
      r = spawnSync(py, ["-X", "utf8", "-I", "-c", RUN_VERIFY, vf], { cwd: wsDir(id), encoding: "utf8", timeout: 10 * 60 * 1000, maxBuffer: 16 * 1024 * 1024 });
      if (!(r.error && r.error.code === "ENOENT")) break;
    }
    let got = null; try { got = JSON.parse((r.stdout || "").trim().split("\n").pop()); } catch (e) { /* reported below */ }
    if (!got) st.problems.push(VERIFY_WORK + " did not run: " + ((r.error && r.error.message) || (r.stderr || "").trim().split("\n").slice(-3).join(" ")).slice(0, 400));
    else for (const q of sheet.items) if (q.decision === "keep" && got[q.n] !== undefined && !sameAnswer(q, got[q.n]))
      st.problems.push("Q" + q.n + ": q" + q.n + "() gives " + got[q.n] + " but the worksheet's answer is " + q.answer);
  }
  return st;
}

/* ------------------------------------------------------------------ one batch at a time: next and put
   Measured on 28 Nov 2026: each unattended run printed the whole 200 KB worksheet into its context (5,000+ lines) to
   find its place, and wrote its additions through PowerShell here-strings piped to Python, which turn every non-ASCII
   character (−, ∩, ᶜ) into "?". `next` prints only what this batch needs; `put` merges a batch written as a UTF-8 file
   and refuses one whose symbols were lost, so the worksheet itself is never edited by hand. */
const BATCH_FIELDS = ["n", "page", "format", "decision", "topic", "stem", "options", "statements", "items", "pairs", "printedKey", "answer", "keyNote", "note", "explanation", "whys", "check"];
/* The field reference a first batch needs, so a run does not read the 20 KB docs/SOURCE_INTAKE.md for it. */
const FIELD_GUIDE = [
  "Batch file shape (batch.json): {\"covers\": {\"from\": <first Q printed>, \"to\": <last Q printed; look at the source's last pages, do not guess>}, \"items\": [ ... ]}; covers only in the first batch.",
  "Each item: n (printed number), page (int or [ints]), format (single | multi | numeric), decision (keep | repeat | left-out),",
  "  topic (an id from `node tools/intake.js topics <word>`), stem (as printed, Unicode maths), options (single: the four printed),",
  "  statements (multi: the four printed), printedKey (single: A-D; multi: true letters e.g. \"AC\"; numeric: exactly as printed,",
  "  a range as \"1.70 to 1.75\", never your own value; null if the source prints no key), answer (what you computed), keyNote (required when answer differs from printedKey), note (required for repeat / left-out), explanation, whys",
  "  (multi: four reasons), check (numeric: one-line sanity check). An item replaces only the fields it gives; null removes one."].join("\n");
function learningNext(id, src, sheet, opts) {
  const items = sheet && Array.isArray(sheet.items) ? sheet.items : [], seen = new Set([].concat(sheet && sheet.read || []));
  items.forEach(c => [].concat(c.pages || []).forEach(p => seen.add(p)));
  const flags = pageFlags(id), auto = Object.keys(flags).map(Number).filter(p => !seen.has(p));
  auto.forEach(p => seen.add(p));
  const left = []; for (let p = 1; p <= src.pages; p++) if (!seen.has(p)) left.push(p);
  const by = {};
  items.forEach(c => { by[c.status] = (by[c.status] || 0) + 1; });
  const head = "Concepts: " + items.length + (items.length ? " (" + Object.entries(by).map(([k, v]) => v + " " + k).join(", ") + ")" : "") + "; pages accounted for: " + seen.size + " of " + src.pages +
    (auto.length ? " (" + auto.length + " by rule: contents, index, references or repeated pages)" : "") + ".";
  if (!left.length) {
    const act = items.filter(c => c.status === "partial" || c.status === "missing").length;
    return { stage: "build", text: [head, "Every page is accounted for. Next: node tools/intake.js check " + id + ", then " +
      (act ? "gaps " + id + ", then edit the lessons it names (" + act + " partial or missing concept(s))." : "finish " + id + " (nothing is partial or missing, so no lesson changes; finish registers the source and writes the result).")].join("\n") };
  }
  return { stage: "read", text: [head,
    "Next: node tools/intake.js skim " + id + " (digests of the pages from " + left[0] + " on, as many as fit a run). Open a page in full with pages " + id + " <n> only where a digest leaves a doubt.",
    "Record each concept with put ({\"read\": [every page skimmed or read], \"items\": [{\"concept\", \"pages\", \"status\", \"topic\", \"lesson\", \"note\"}]}); `read` also covers pages with nothing to record.",
    "Compare with the lessons: node tools/intake.js map <word or topic id> (each lesson's scene titles); outline <lesson id> <scene id> prints one scene."].join("\n") };
}
function nextBatch(id, opts) {
  const { src, sheet } = openWorkspace(id);
  if (src.kind !== "questions") return learningNext(id, src, sheet, opts);
  const items = sheet && Array.isArray(sheet.items) ? sheet.items.slice().sort((a, b) => a.n - b.n) : [];
  const cov = (sheet && sheet.covers) || {}, last = items[items.length - 1];
  const vf = path.join(wsDir(id), VERIFY_WORK), vsrc = fs.existsSync(vf) ? fs.readFileSync(vf, "utf8") : "";
  const pagesDir = shownPath(path.join(wsDir(id), "pages"));
  const missing = []; if (Number.isInteger(cov.from) && Number.isInteger(cov.to)) for (let n = cov.from; n <= cov.to; n++) if (!items.some(q => q.n === n)) missing.push(n);
  if (!sheet || !Number.isInteger(cov.to) || missing.length) {
    const from = missing.length ? missing[0] : last ? last.n + 1 : 1, page = last ? Math.max(...[].concat(last.page)) : 1;
    // the pages 25 more questions will likely need, from the questions per page so far (or 2 a page)
    const firstPage = Math.min(...items.map(q => Math.min(...[].concat(q.page))).concat([page]));
    const perPage = items.length && page > firstPage ? items.length / (page - firstPage + 1) : 2;
    const endPage = Math.min(src.pages, page + Math.ceil((+opts.batch || 25) / Math.max(perPage, 0.5)));
    const used = {}; items.forEach(q => { if (q.topic) used[q.topic] = (used[q.topic] || 0) + 1; });
    return { stage: "transcribe", text: [
      "Worksheet: " + items.length + " entries" + (Number.isInteger(cov.to) ? " of Q" + cov.from + "-Q" + cov.to : " (covers not set yet)") + "; " + verifyFunctions(vsrc).size + " q<n>() in " + VERIFY_WORK + ".",
      "Next: transcribe and solve from Q" + from + (missing.length > 1 ? " (" + missing.length + " still missing)" : "") + ", starting on page " + page + " of " + src.pages + ".",
      "Page images: " + pagesDir + "/p" + pad3(page) + ".png" + (endPage > page ? " to p" + pad3(endPage) + ".png (likely enough for this batch; open more only if needed)" : "") + ". Do not list the folder.",
      Object.keys(used).length ? "Topics used so far: " + Object.entries(used).sort((a, b) => b[1] - a[1]).map(([t, n]) => t + " (" + n + ")").join(", ") + ". Other ids: node tools/intake.js topics <word>."
        : "Topic ids: node tools/intake.js topics <word> (e.g. topics poisson). Do not read seed/catalog.json.",
      last ? "Last entry: " + JSON.stringify(pick(last)) : "No entries yet.\n" + FIELD_GUIDE].join("\n") };
  }
  const early = endsEarly(src, sheet);
  if (early) return { stage: "transcribe", text: [
    "Worksheet: Q" + cov.from + "-Q" + cov.to + " are all accounted for, but they end on page " + early.last + " of " + early.pages + ". `to` must be the last question printed in the source, not where a batch stopped.",
    "Look at the last page that prints a question: open " + pagesDir + "/p" + pad3(early.last + 1) + ".png, then page images from the end (p" + pad3(early.pages) + ".png) backwards.",
    "If questions follow, put {\"covers\": {\"from\": " + cov.from + ", \"to\": <last question number>}, \"items\": [...]} with the next batch, from Q" + (cov.to + 1) + ".",
    "If none do (rough work, a key, solutions), put {\"covers\": {\"from\": " + cov.from + ", \"to\": " + cov.to + ", \"endsOn\": " + early.last + "}, \"items\": []}."].join("\n") };
  const st = explainStatus(sheet, vsrc, +opts.batch || 30);
  return { stage: st.left ? "explain" : "build", text: ["Worksheet complete: " + items.length + " entries; explained and recomputed " + st.done.length + " of " + st.kept + " kept questions.",
    ...st.problems.map(p => "  - " + p),
    st.left ? "Next batch (" + st.next.length + " of " + st.left + " left), each as it stands in the worksheet; its pages are in " + pagesDir + ":" : "Nothing left to explain. Next: node tools/intake.js build " + id + " --name <bank_name>",
    ...st.next.map(n => JSON.stringify(pick(items.find(q => q.n === n))))].join("\n") };
  function pick(q) { const o = {}; BATCH_FIELDS.forEach(k => { if (q[k] !== undefined) o[k] = q[k]; }); return o; }
}
/* Merge a batch file into the worksheet: {"covers"?: {...}, "items": [{n, ...fields}]}; an item replaces the fields it
   gives (null removes one) and new numbers are added. With --verify, each def q<n>() in that .py file replaces or joins
   its namesake in verify_work.py, and any import lines it starts with are added once. Nothing is written if a string
   in either file lost its symbols. */
function splitVerify(src) {
  const lines = String(src || "").replace(/\r\n/g, "\n").split("\n"), head = [], defs = new Map(); let cur = null;
  for (const l of lines) {
    const m = l.match(/^def q(\d+)\s*\(/);
    if (m) { cur = +m[1]; defs.set(cur, [l]); }
    else if (cur !== null && (/^\s/.test(l) || l === "")) defs.get(cur).push(l);
    else if (cur !== null) { cur = null; head.push(l); }
    else head.push(l);
  }
  return { head: head.join("\n").trim(), defs };
}
/* A bank with questions Gemini wrote says so, and waits for a reader even when every answer agrees with the key (reconcile
   in intake-flow.js): the model that wrote the answers also read the printed key they are compared with. */
function draftedBy(id) {
  let l = []; try { l = JSON.parse(fs.readFileSync(path.join(DIR, id, "engines.json"), "utf8")); } catch (e) { /* not recorded */ }
  return l.includes("gemini") ? { drafted: "gemini" } : {};
}
/* Does a computed answer agree with the source's own printed key? A numeric key may be printed as a range ("0.91 to
   0.93") or rounded to fewer decimal places than the answer; an integer key must match exactly (GATE 2022 Q65 printed 6
   for 35/6). The register entry records keyAgreed when every kept answer agrees: with "mergeKeyAgreed" the watcher may
   then merge that bank without a reader, since each answer was also recomputed by an independent q<n>(). */
function keyAgrees(q) {
  if (q.printedKey == null || q.answer == null) return false;
  const a = String(q.answer).trim(), k = String(q.printedKey).trim();
  if (q.format === "multi") return a.length > 0 && [...a.toUpperCase()].sort().join("") === [...k.toUpperCase()].sort().join("");
  if (q.format !== "numeric") return a.length > 0 && a.toUpperCase() === k.toUpperCase();
  const num = x => { const f = x.match(/^(-?\d*\.?\d+)\s*\/\s*(\d*\.?\d+)$/); return f ? +f[1] / +f[2] : (x === "" ? NaN : Number(x)); };
  const x = num(a);
  if (isNaN(x)) return false;
  const r = k.match(/^(-?\d*\.?\d+)(?:\s+to\s+|\s*[–—]\s*|\s+-\s+)(-?\d*\.?\d+)$/i);
  if (r) { const lo = Math.min(+r[1], +r[2]), hi = Math.max(+r[1], +r[2]); return x >= lo - 1e-9 && x <= hi + 1e-9; }
  const y = num(k);
  if (isNaN(y)) return false;
  if (Math.abs(x - y) <= 1e-9 * Math.max(1, Math.abs(y))) return true;
  const places = /^-?\d*\.(\d+)$/.test(k) ? k.split(".")[1].length : 0;
  return places > 0 && Math.abs(Math.round(x * Math.pow(10, places)) - Math.round(y * Math.pow(10, places))) === 0;
}
/* verify_work.py with only the functions of the given question numbers, for the shipped verification script */
/* A q<n>() that only states its answer (`return "B"`) recomputes nothing. A question of definition or history has nothing
   to compute, so it is allowed there, but it is named in the pull request, it stops the merge without a reader, and for a
   numeric answer it is an error. (Found in Gemini's review, 25 Dec 2026: 59 published answers rested on one.) */
function statedOnly(src) {
  const out = [];
  for (const [n, lines] of splitVerify(src).defs) {
    const body = lines.join("\n").replace(/^def [^\n]*?:[ \t]*(#[^\n]*)?/, "").replace(/^\s*("{3}[^]*?"{3}|'{3}[^]*?'{3}|"[^"\n]*"|'[^'\n]*')\s*$/m, "")
      .split("\n").map(l => l.replace(/^\s*#.*$/, "").trim()).filter(Boolean);
    if (body.length === 1 && /^return\s+\(?\s*("[^"]*"|'[^']*'|-?[\d.]+(\s*\/\s*[\d.]+)?)\s*\)?\s*(#.*)?$/.test(body[0])) out.push(n);
  }
  return out.sort((x, y) => x - y);
}
/* An answer that differs from the printed key is said so where the learner reads the working, not only in the pull request. */
function withKeyNote(q) {
  if (q.printedKey == null || keyAgrees(q) || !isStr(q.keyNote) || /\b(printed|official|answer|given|provisional)\s+key\b/i.test(q.explanation)) return q.explanation;
  return q.explanation.trim() + " (The printed key gives " + (q.format === "multi" ? [...String(q.printedKey)].join(", ") : q.printedKey) + "; the working here does not agree with it.)";
}
function keptDefs(src, keep) {
  const v = splitVerify(src);
  return [v.head, ...[...v.defs.keys()].filter(n => keep.has(n)).sort((x, y) => x - y).map(n => v.defs.get(n).join("\n").trimEnd())].filter(Boolean).join("\n\n\n") + "\n";
}
function put(id, file, opts) {
  const { src, sheet, sheetFile } = openWorkspace(id);
  // question worksheets are keyed by the printed number n; learning worksheets (concepts.json) by the concept's name.
  // A learning run stopped on 28 Nov 2026 because put refused its worksheet while the brief forbids editing it by hand.
  const learning = src.kind !== "questions", key = learning ? "concept" : "n";
  const keyOk = learning ? (q => isStr(q.concept)) : (q => Number.isInteger(q.n));
  if (!file || !fs.existsSync(file)) throw new Error("No such batch file: " + file);
  const raw = fs.readFileSync(file, "utf8").replace(/^﻿/, "");
  let b; try { b = JSON.parse(raw); } catch (e) { throw new Error(file + " is not valid JSON: " + e.message); }
  if (!b || !Array.isArray(b.items) || b.items.some(q => !q || !keyOk(q)))
    throw new Error(learning ? "a batch is {\"items\": [{\"concept\": <its name>, ...}]}" : "a batch is {\"items\": [{\"n\": <question number>, ...}]}");
  const lost = x => typeof x === "string" ? symbolsMangled(x) : !!x && typeof x === "object" && Object.values(x).some(lost);
  const bad = b.items.filter(lost).map(q => q[key]);
  if (bad.length) throw new Error("maths symbols were lost as '?' in " + (learning ? bad.join("; ") : "Q" + bad.join(", Q")) + " of " + file + ". Write the batch file with your file-editing tool (it saves UTF-8), never through PowerShell");
  if (learning && opts.verify) throw new Error("--verify is for question worksheets");
  let vnew = null;
  if (opts.verify) {
    if (!fs.existsSync(opts.verify)) throw new Error("No such file: " + opts.verify);
    vnew = fs.readFileSync(opts.verify, "utf8").replace(/^﻿/, "");
    if (symbolsMangled(vnew.replace(/'\?'|"\?"/g, ""))) throw new Error(opts.verify + " lost symbols as '?'; write it with your file-editing tool");
    if (/questions\.json|printedKey/.test(vnew)) throw new Error(opts.verify + " may not read the worksheet");
  }
  const s = sheet || (learning ? { source: id, items: [] } : { source: id, covers: {}, items: [] });
  if (b.covers && !learning) s.covers = b.covers;
  // learning: pages read that hold nothing to record (a title page, an index), so `next` moves past them
  if (learning && Array.isArray(b.read)) s.read = [...new Set([].concat(s.read || [], b.read.filter(p => Number.isInteger(p) && p >= 1 && p <= src.pages)))].sort((x, y) => x - y);
  for (const q of b.items) {
    let t = s.items.find(x => x[key] === q[key]);
    if (!t) { t = { [key]: q[key] }; s.items.push(t); }
    for (const [k, v] of Object.entries(q)) { if (v === null) delete t[k]; else t[k] = v; }
  }
  if (!learning) s.items.sort((a, c) => a.n - c.n);
  writeJSON(sheetFile, s);
  if (vnew !== null) {
    const vf = path.join(wsDir(id), VERIFY_WORK), cur = splitVerify(fs.existsSync(vf) ? fs.readFileSync(vf, "utf8") : ""), add = splitVerify(vnew);
    // import lines are added once each; any other preamble (a helper function) is added whole unless already there, never
    // line by line, which would drop a repeated line from inside a helper
    const head = cur.head ? cur.head.split("\n") : [], isImport = l => /^(import |from \S+ import )/.test(l);
    add.head.split("\n").filter(isImport).forEach(l => { if (!head.includes(l)) head.splice(head.filter(isImport).length ? head.lastIndexOf(head.filter(isImport).pop()) + 1 : 0, 0, l); });
    const rest = add.head.split("\n").filter(l => !isImport(l)).join("\n").trim();
    if (rest && !head.join("\n").includes(rest)) head.push("", "", rest);
    add.defs.forEach((v, n) => cur.defs.set(n, v));
    const out = [head.join("\n").trim(), ...[...cur.defs.keys()].sort((x, y) => x - y).map(n => cur.defs.get(n).join("\n").trimEnd())].filter(Boolean).join("\n\n\n") + "\n";
    fs.writeFileSync(vf, out);
  }
  // a wrong topic id is cheaper to fix now than at `check`, after the whole document
  let T = null; try { T = catalogTopics(); } catch (e) { /* check reports it */ }
  const badTopics = T ? b.items.filter(q => q.topic != null && !T[q.topic]).map(q => (learning ? q.concept : "Q" + q.n) + ": topic '" + q.topic + "' is not a topic id; near: " + (nearTopics(T, q.topic).join(", ") || "see `topics <word>`")) : [];
  return { items: b.items.length, defs: vnew !== null ? splitVerify(vnew).defs.size : 0, warnings: badTopics };
}

/* ------------------------------------------------------------------ the bank, built mechanically from the worksheet
   Writing a 300-question build script by hand costs a whole agent run and invites copying slips, so a finished worksheet
   becomes the bank's two scripts here: <name>_bank.py (the questions and explanations as data, built with
   pyq_bank_common like the other banks) and verify_<name>.py (verify_work.py verbatim, then a check that every q<n>()
   agrees with the written bank). Both are then run, and the source is registered in tools/intake-sources/<id>.json. */
const pyLiteral = obj => "json.loads('" + JSON.stringify(obj).replace(/[\u007f-\uffff]/g, c => "\\u" + c.charCodeAt(0).toString(16).padStart(4, "0"))
  .replace(/\\/g, "\\\\").replace(/'/g, "\\'") + "')";
function runPython(script, cwd) {
  let r;
  for (const py of process.env.PYTHON ? [process.env.PYTHON] : ["python", "python3"]) {
    r = spawnSync(py, ["-X", "utf8", script], { cwd, encoding: "utf8", timeout: 20 * 60 * 1000, maxBuffer: 16 * 1024 * 1024 });
    if (!(r.error && r.error.code === "ENOENT")) break;
  }
  return { ok: r.status === 0, out: ((r.stdout || "") + (r.stderr || "") + (r.error ? r.error.message : "")).trim() };
}
/* A single-choice or numeric question may list numbered statements beside its stem. The bank has no field that shows them as
   printed (`items` are lettered A, B, C, and `statements` belong to the multi format), so they go into the stem, one per
   line, numbered unless the options call them by letter. Before 30 Dec 2026 `statements` were dropped without a word. */
function stemWithList(q) {
  const list = ["match", "order", "multi"].includes(q.format) ? null : (q.statements && q.statements.length ? q.statements : q.items);
  if (!list || !list.length) return q.stem;
  const letters = (q.options || []).some(o => /\b[A-F]\b(\)|,| and| only)/.test(o)), stem = q.stem.trim(), plain = list.map(t => String(t).trim().replace(/^\(?(\d{1,2}|[A-Fa-f]|[ivx]{1,4})[.)]\s+/, ""));
  if (stem.includes(plain[0])) return stem;   // some worksheets give the list in both places
  return stem + "\n" + plain.map((t, k) => (letters ? String.fromCharCode(65 + k) : k + 1) + ". " + t).join("\n");
}
function build(id, opts, S) {
  const name = opts.name;
  if (!/^[a-z][a-z0-9_]{2,40}$/.test(name || "")) throw new Error("--name must be a short snake_case name for the bank, e.g. jam_probability_assignment");
  const { src, sheet } = openWorkspace(id);
  if (src.kind !== "questions") throw new Error("build is for question worksheets");
  const P = check(id, S);
  if (P.length) throw new Error("the worksheet does not pass check yet:\n  - " + P.slice(0, 10).join("\n  - "));
  const st = explain(id, {});
  if (st.problems.length || st.left) throw new Error("explain is not finished: " + (st.problems[0] || st.left + " kept questions still need an explanation and a q<n>()"));
  const vwork = fs.readFileSync(path.join(wsDir(id), VERIFY_WORK), "utf8");
  const title = isStr(opts.title) ? opts.title : src.title, prefix = name.replace(/_/g, "-");
  const kept = sheet.items.filter(q => q.decision === "keep").sort((a, b) => a.n - b.n);
  const vkept = keptDefs(vwork, new Set(kept.map(q => q.n)));
  const outs = {};
  kept.forEach(q => { const m = S.topics[q.topic].module; outs[m] = "seed/" + m + "_" + name + ".json"; });
  const data = kept.map(q => {
    const d = { n: q.n, format: q.format, module: S.topics[q.topic].module, topic: q.topic, stem: stemWithList(q), answer: String(q.answer), explanation: withKeyNote(q) };
    if (["single", "match", "order"].includes(q.format)) d.options = q.options;
    if (q.items && ["match", "order"].includes(q.format)) d.items = q.items;
    if (q.format === "match") d.pairs = q.pairs;
    if (q.format === "multi") { d.statements = q.statements; d.whys = q.whys; }
    if (q.format === "numeric") d.check = q.check;
    return d;
  });
  const bankPy = name + "_bank.py", verifyPy = "verify_" + name + ".py";
  fs.writeFileSync(path.join(ROOT, bankPy), [
    "# -*- coding: utf-8 -*-",
    "\"\"\"Build the " + kept.length + " questions kept from: " + title.replace(/"/g, "'") + ".",
    "",
    "Generated by `node tools/intake.js build " + id + " --name " + name + "` from the intake worksheet; regenerate",
    "rather than edit by hand. `python " + bankPy + " --check` fails if the seed files differ.\"\"\"",
    "import json, os, sys",
    "ROOT = os.path.dirname(os.path.abspath(__file__))",
    "sys.path.insert(0, ROOT)",
    "from pyq_bank_common import S, M, N",
    "LABEL = " + JSON.stringify(title),
    "YEAR = " + (isStr(opts.pyq || src.pyq) ? JSON.stringify(opts.pyq || src.pyq) : "None") + "   # set for a real past paper of this exam: its questions count as previous-year",
    "OUTS = " + JSON.stringify(outs),
    "QUESTIONS = " + pyLiteral(data),
    "",
    "",
    "def build():",
    "    out = {m: [] for m in OUTS}",
    "    for q in QUESTIONS:",
    "        iid, ref = \"" + prefix + "-q%03d\" % q[\"n\"], LABEL + \", Q%d\" % q[\"n\"]",
    "        if q[\"format\"] in (\"single\", \"match\", \"order\"):",
    "            it = S(iid, q[\"module\"], q[\"topic\"], ref, q[\"stem\"], q[\"options\"], q[\"answer\"], q[\"explanation\"], year=YEAR,",
    "                   **{k: q[k] for k in (\"items\", \"pairs\") if k in q})",
    "            it[\"item\"][\"format\"] = q[\"format\"]",
    "        elif q[\"format\"] == \"multi\":",
    "            it = M(iid, q[\"module\"], q[\"topic\"], ref, q[\"stem\"], q[\"statements\"], q[\"answer\"], q[\"whys\"], \"ABCD\"[(q[\"n\"] - 1) % 4], q[\"explanation\"], year=YEAR)",
    "        else:",
    "            it = N(iid, q[\"module\"], q[\"topic\"], ref, q[\"stem\"], q[\"answer\"], q[\"explanation\"], q[\"check\"], year=YEAR)",
    "        out[q[\"module\"]].append(it[\"item\"])",
    "    return {m: {\"moduleId\": m, \"source\": \"pyq\" if YEAR else \"variant\", \"label\": LABEL, \"count\": len(items), \"items\": items} for m, items in out.items()}",
    "",
    "",
    "def main():",
    "    built = build()",
    "    for module, rel in OUTS.items():",
    "        target = os.path.join(ROOT, rel)",
    "        text = json.dumps(built[module], ensure_ascii=False, indent=2) + \"\\n\"",
    "        if \"--check\" in sys.argv:",
    "            with open(target, encoding=\"utf-8\") as f:",
    "                if f.read() != text:",
    "                    raise SystemExit(rel + \" differs; run python " + bankPy + "\")",
    "        else:",
    "            with open(target, \"w\", encoding=\"utf-8\", newline=\"\\n\") as f:",
    "                f.write(text)",
    "        print(rel + \": \" + str(built[module][\"count\"]) + \" items\")",
    "",
    "",
    "if __name__ == \"__main__\":",
    "    main()", ""].join("\n"));
  fs.writeFileSync(path.join(ROOT, verifyPy), [
    "# -*- coding: utf-8 -*-",
    "\"\"\"Independent recomputation of every answer in " + bankPy + ".",
    "",
    "Each q<n>() below was written while solving question n, by a route of its own (it never reads the bank). The generated",
    "check at the end runs them all against the written seed files.\"\"\"",
    vkept.replace(/^# -\*- coding: utf-8 -\*-\s*\n/, "").trimEnd(), "",
    "",
    "# ---- generated by `node tools/intake.js build`: compare every q<n>() with the bank as written",
    "def _same(fmt, want, got):",
    "    import fractions",
    "    want, got = str(want).strip(), str(got).strip()",
    "    if fmt == \"multi\":",
    "        return sorted(want.upper()) == sorted(c for c in got.upper() if c not in \" ,;&'\\\"[]{}()\")",
    "    if fmt == \"numeric\":",
    "        try:",
    "            return abs(float(fractions.Fraction(want)) - float(fractions.Fraction(got))) <= 1e-9 * max(1.0, abs(float(fractions.Fraction(want))))",
    "        except (ValueError, ZeroDivisionError):",
    "            pass",
    "    return want == got",
    "",
    "",
    "def _check():",
    "    import json as _json, os as _os",
    "    root = _os.path.dirname(_os.path.abspath(__file__))",
    "    items = {}",
    "    for rel in " + JSON.stringify(Object.values(outs)) + ":",
    "        with open(_os.path.join(root, rel), encoding=\"utf-8\") as f:",
    "            for it in _json.load(f)[\"items\"]:",
    "                items[int(it[\"id\"].rsplit(\"-q\", 1)[1])] = it",
    "    assert len(items) == " + kept.length + ", len(items)",
    "    for n, it in sorted(items.items()):",
    "        want = \"\".join(L for L in \"ABCD\" if it[\"verdicts\"][L][\"tf\"]) if it[\"format\"] == \"multi\" else it[\"answer\"]",
    "        got = globals()[\"q%d\" % n]()",
    "        assert _same(it[\"format\"], want, got), (n, want, got)",
    "    print(\"Verified %d answers independently against " + Object.values(outs).join(", ") + "\" % len(items))",
    "",
    "",
    "if __name__ == \"__main__\":",
    "    _check()", ""].join("\n"));
  const b = runPython(bankPy, ROOT);
  if (!b.ok) throw new Error(bankPy + " failed:\n" + b.out.slice(-1500));
  // CI refuses a question with no concept card (tools/coverage.js check); each gets the one that fits its topic and wording
  const cards = !fs.existsSync(path.join(ROOT, "teach")) ? { status: 0 } : spawnSync(process.execPath, [path.join(ROOT, "tools", "teach.js"), "cards", ...Object.values(outs).map(f => path.basename(f, ".json"))], { cwd: ROOT, encoding: "utf8", timeout: 5 * 60 * 1000, windowsHide: true });
  if (cards.status !== 0) throw new Error("giving the questions their concept cards failed:\n" + (cards.stdout + cards.stderr).slice(-1500));
  const v = runPython(verifyPy, ROOT);
  if (!v.ok) throw new Error(verifyPy + " failed:\n" + v.out.slice(-1500));
  // register the source in a file of its own (see loadRegister), so open content PRs never touch the same file
  const regRel = "tools/intake-sources/" + id + ".json", stated = statedOnly(vkept);
  fs.mkdirSync(REGISTER_DIR, { recursive: true });
  writeJSON(path.join(ROOT, regRel), { title, kind: "questions", status: "banked", outputs: Object.values(outs), sha256: [src.sha256], files: [src.file],
    keyAgreed: kept.length > 0 && kept.every(keyAgrees) && !stated.length, ...draftedBy(id) });
  // a PR description the run can use as it is
  const byTopic = {}; kept.forEach(q => { const t = S.topics[q.topic]; byTopic[t.name] = (byTopic[t.name] || 0) + 1; });
  const notes = sheet.items.filter(q => q.keyNote || q.decision !== "keep");
  const body = ["Adds " + kept.length + " questions from **" + title + "** (" + src.pages + " pages, Q" + sheet.covers.from + "-Q" + sheet.covers.to + ").", "",
    "**By topic:** " + Object.entries(byTopic).sort((a, b) => b[1] - a[1]).map(([t, k]) => t + " " + k).join(", ") + ".", "",
    "**Verification:** " + v.out.split("\n").pop() + ". " + (stated.length ? (kept.length - stated.length) + " of " + kept.length + " answers were recomputed by code (`" + verifyPy + "`); Q" + stated.join(", Q") + " only state the answer, so read those." :
      "Every answer was recomputed by its own route while solving (`" + verifyPy + "`)."), "",
    "**Answers that differ from the printed key, repeats and left-out questions (" + notes.length + "):**", "",
    ...notes.map(q => "- Q" + q.n + " (" + (q.decision === "keep" ? "kept, answer " + q.answer + ", key " + q.printedKey : q.decision) + "): " + String(q.keyNote || q.note).replace(/\s+/g, " ")), ""].join("\n");
  fs.writeFileSync(path.join(wsDir(id), "pr-body.md"), body);
  return { files: [bankPy, verifyPy, ...Object.values(outs), regRel], verify: "python " + verifyPy, body: shownPath(path.join(wsDir(id), "pr-body.md")), built: b.out, verified: v.out };
}

/* ------------------------------------------------------------------ the report */
function gaps(id, S) {
  const { src, sheet } = openWorkspace(id);
  const problems = check(id, S);
  const L = ["# Intake report: " + src.title, "", "Source `" + src.file + "`, " + src.pages + " pages, sha256 `" + src.sha256 + "`. Kind: " + src.kind + ".", ""];
  if (problems.length) L.push("**The worksheet does not pass `check` yet (" + problems.length + " problem(s)); this report is partial.**", "");
  const objectives = topic => (S.lessonByTopic[topic] || []).map(l => "  - `" + l.id + "` (" + l.file + "): " + (l.objectives.length ? l.objectives.join("; ") : "no objectives listed"));
  if (src.kind === "questions") {
    const items = (sheet.items || []).filter(q => q && q.decision === "keep");
    const index = indexItems(S.items);
    const near = items.map(q => ({ q, b: nearest(itemText(q), index) })).filter(x => x.b).sort((x, y) => y.b.score - x.b.score);
    const verdict = s => s >= DUPLICATE ? "**likely a repeat**" : s >= POSSIBLE ? "check" : "new";
    const dup = near.filter(x => x.b.score >= DUPLICATE), possible = near.filter(x => x.b.score >= POSSIBLE && x.b.score < DUPLICATE);
    const byTopic = {};
    items.forEach(q => (byTopic[q.topic] = byTopic[q.topic] || []).push(q.n));
    L.push("## Summary", "", "| | |", "|---|---|",
      "| Questions accounted for | " + (sheet.items || []).length + " |", "| Kept | " + items.length + " |",
      "| Repeats | " + (sheet.items || []).filter(q => q.decision === "repeat").length + " |", "| Left out | " + (sheet.items || []).filter(q => q.decision === "left-out").length + " |",
      "| Already in a bank (similarity ≥ " + DUPLICATE + ") | " + dup.length + " |", "| Possibly in a bank (" + POSSIBLE + "–" + DUPLICATE + ") | " + possible.length + " |",
      "| Key differs from the printed key | " + (sheet.items || []).filter(q => isStr(q.keyNote)).length + " |", "");
    L.push("## Already in the banks?", "", "The nearest existing item for every kept question, most similar first. Read both for anything not marked new:",
      "a repeat goes in the `ref` of the item that has it, not in a new item. The score is a guide, not a verdict.", "");
    if (near.length) L.push("| Question | Nearest item | File | Similarity | |", "|---|---|---|---|---|",
      ...near.map(x => "| Q" + x.q.n + " | `" + x.b.item.id + "` | " + x.b.item.file + " | " + x.b.score.toFixed(2) + " | " + verdict(x.b.score) + " |"));
    else L.push("No kept questions yet.");
    L.push("", "## By topic", "", "| Topic | Questions | Lesson | Items already on the topic |", "|---|---|---|---|");
    Object.keys(byTopic).sort().forEach(t => {
      const ls = S.lessonByTopic[t] || [], have = S.items.filter(i => i.topic === t).length;
      L.push("| `" + t + "` " + (S.topics[t] ? S.topics[t].name : "(unknown)") + " | Q" + byTopic[t].join(", Q") + " | " + (ls.length ? ls.map(l => "`" + l.id + "`").join(", ") : "**none: a Learn gap**") + " | " + have + " |");
    });
    L.push("", "## Does the lesson teach what these questions test?", "",
      "This needs a reader: compare each question with the objectives of its topic's lesson. A question whose method the lesson never",
      "shows is a Learn gap even when the topic has a lesson; record it as a `missing` or `partial` concept of the topic.", "");
    Object.keys(byTopic).sort().forEach(t => { L.push("- `" + t + "` (Q" + byTopic[t].join(", Q") + ")"); L.push(...(objectives(t).length ? objectives(t) : ["  - no lesson"])); });
  } else {
    const items = sheet.items || [], count = s => items.filter(c => c.status === s).length;
    L.push("## Summary", "", "| Covered | Partial | Missing | Outside the syllabus |", "|---|---|---|---|",
      "| " + count("covered") + " | " + count("partial") + " | " + count("missing") + " | " + count("outside") + " |", "");
    const act = items.filter(c => c.status === "partial" || c.status === "missing");
    L.push("## Proposed changes", "", "Each one becomes an edit to the named lesson's seed JSON (docs/CONTENT_GUIDE.md, 3a) or, for a concept with no",
      "lesson to hold it, a note for `BACKLOG.md`. The prose is written fresh: the source shows what is missing, it is not copied.", "");
    if (act.length) {
      L.push("| Concept | Status | Topic | Lesson | Pages | What is missing |", "|---|---|---|---|---|---|");
      act.forEach(c => L.push("| " + c.concept + " | " + c.status + " | `" + c.topic + "` | " + (c.lesson ? "`" + c.lesson + "`" : "none") + " | " + c.pages.join(", ") + " | " + String(c.note || "").replace(/\|/g, "\\|") + " |"));
    } else L.push("None: the lessons already cover everything this source treats.");
    const out = items.filter(c => c.status === "outside");
    if (out.length) L.push("", "## Outside the syllabus (not used)", "", ...out.map(c => "- " + c.concept + " (pp. " + c.pages.join(", ") + "): " + c.note));
    const touched = [...new Set(act.map(c => c.topic))].sort();
    if (touched.length) { L.push("", "## The lessons as they stand", ""); touched.forEach(t => { L.push("- `" + t + "`"); L.push(...(objectives(t).length ? objectives(t) : ["  - no lesson"])); }); }
  }
  const text = L.join("\n") + "\n";
  fs.writeFileSync(path.join(wsDir(id), "report.md"), text);
  return { text, problems };
}

/* ------------------------------------------------------------------ command line */
function main(argv) {
  const [cmd, ...rest] = argv, opts = {}, pos = [];
  for (let i = 0; i < rest.length; i++) {
    if (!rest[i].startsWith("--")) { pos.push(rest[i]); continue; }
    const k = rest[i].slice(2), v = rest[i + 1];
    if (v === undefined || v.startsWith("--")) opts[k] = true; else { opts[k] = v; i++; }   // a bare flag such as --add is true
  }
  try {
    if (cmd === "add") { add(pos[0], opts); return 0; }
    if (cmd === "list") { list(); return 0; }
    if (cmd === "scan") { scan(pos[0], opts); return 0; }
    if (cmd === "check") {
      const P = check(pos[0], loadSeed());
      if (P.length) { console.log(P.length + " problem(s):"); P.forEach(p => console.log("  - " + p)); return 1; }
      const { sheet } = openWorkspace(pos[0]);
      console.log("Worksheet " + pos[0] + " passes: " + sheet.items.length + " entries. Next: node tools/intake.js gaps " + pos[0]);
      return 0;
    }
    if (cmd === "next") {
      const n = nextBatch(pos[0], opts);
      if (n.stage !== "build") { console.log(n.text); return 0; }
      const a = actor(pos[0], loadSeed());           // the worksheet is full: what, if anything, still needs the model
      console.log(taskText(pos[0], a) || n.text);
      return 0;
    }
    if (cmd === "state") {
      const a = actor(pos[0], loadSeed());
      console.log(opts.json ? JSON.stringify(a) : pos[0] + ": next is " + a.who + " (" + a.task + "), " + a.done + " of " + a.total);
      return 0;
    }
    if (cmd === "autobuild") { const r = autobuild(pos[0], loadSeed()); console.log(r.title + "\nfiles: " + JSON.stringify(r.files) + "\nverify: " + r.verify); return 0; }
    if (cmd === "topics") {
      const S = loadSeed(), lines = topicLines(S, pos);
      console.log(lines.length ? lines.join("\n") : "No topic matches " + pos.join(" ") + "; try a shorter word, or `topics` alone for all " + Object.keys(S.topics).length);
      return 0;
    }
    if (cmd === "outline") { console.log(outline(pos[0], pos.slice(1))); return 0; }
    if (cmd === "pages") { console.log(pagesText(pos[0], pos[1])); return 0; }
    if (cmd === "skim") { console.log(skim(pos[0], pos[1], opts).text); return 0; }
    if (cmd === "map") {
      const lines = lessonMap(pos);
      console.log(lines.length ? lines.join("\n") : "No lesson matches " + pos.join(" ") + "; try topics <word> for topic ids, then map <topic id>");
      return 0;
    }
    if (cmd === "finish") {
      const r = finish(pos[0], loadSeed());
      console.log("Registered as assessed: " + r.rel + (process.env.INTAKE_RESULT ? "; result written to INTAKE_RESULT. Nothing more to do in this run." : "") +
        "\nfiles: " + JSON.stringify(r.result.files));
      return 0;
    }
    if (cmd === "put") {
      const r = put(pos[0], pos[1], opts);
      console.log("Saved " + r.items + " item(s)" + (opts.verify ? " and " + r.defs + " q<n>()" : "") + ".");
      r.warnings.forEach(w => console.log("  - " + w));
      const ws = openWorkspace(pos[0]);
      if (ws.src.kind !== "questions") { console.log(nextBatch(pos[0], {}).text.split("\n").slice(0, 2).join("\n")); return 0; }
      const n = nextBatch(pos[0], {}); console.log(n.text.split("\n").slice(0, n.stage === "transcribe" ? 2 : 1).join("\n"));
      return 0;
    }
    if (cmd === "explain") {
      const st = explain(pos[0], opts);
      console.log("Explained and recomputed: " + st.done.length + " of " + st.kept + " kept questions.");
      st.problems.forEach(p => console.log("  - " + p));
      if (st.left) console.log("Next batch: Q" + st.next.join(", Q") + (st.left > st.next.length ? " (" + (st.left - st.next.length) + " more after these)" : ""));
      else if (!st.problems.length) console.log("All kept questions are explained and recomputed. Next: build the bank from the worksheet and " + VERIFY_WORK + ".");
      return st.problems.length ? 1 : 0;
    }
    if (cmd === "build") {
      const r = build(pos[0], opts, loadSeed());
      console.log(r.built + "\n" + r.verified);
      console.log("files: " + JSON.stringify(r.files) + "\nverify: " + r.verify + "\nPR description: " + r.body);
      return 0;
    }
    if (cmd === "gaps") {
      const { text, problems } = gaps(pos[0], loadSeed());
      console.log(text);
      console.log("Written to " + path.relative(ROOT, path.join(wsDir(pos[0]), "report.md")).split(path.sep).join("/"));
      return problems.length ? 1 : 0;
    }
  } catch (e) { console.error(e.message); return 2; }
  console.log(fs.readFileSync(__filename, "utf8").split("*/")[0].replace(/^#!.*\n\/\* ?/, "").replace(/^ \* ?/gm, ""));
  return cmd ? 2 : 0;
}

if (require.main === module) process.exit(main(process.argv.slice(2)));
module.exports = { stemWithList, letterSet, statedOnly, withKeyNote, draftedBy, endsEarly, splitPages, keyAgrees, keptDefs, actor, taskText, nearRepeats, bankName, autobuild, add, wsDir, KINDS, VERIFY_WORK, alsoOnPage, digestPage, matterPage, pageFlags, skim, lessonMap, finish, topicLines,nearTopics, catalogTopics, outline, pagesText, nextBatch, FIELD_GUIDE, loadRegister, explainStatus, sameAnswer, verifyFunctions, tokens, jaccard, indexItems, nearest, checkQuestions, checkConcepts, loadSeed, symbolsLost, symbolsMangled, classify, plan };
