/* The ONE place that turns seed/ into store documents.
 *
 * Before this module the same scan existed three times (test.js, build_site.js, addlesson.sh) with a
 * hand-edited list in test.js and a committed lesson index that every new lesson had to edit. Two
 * authors adding lessons therefore always conflicted in those shared files. Now nothing in the repo
 * lists lessons by hand: a lesson exists because seed/lesson_<stem>.json exists, its mastery pool
 * exists because the file is in seed/, and the index is computed from the lessons themselves.
 *
 *   store document            comes from
 *   lessons/<lesson.id>       seed/lesson_*.json      (any file with an id and a scenes array)
 *   qsets/<file stem>         every other seed/*.json that has an items array
 *   meta/lessons              GENERATED here from the lesson seeds (never committed)
 *   meta/concepts             seed/meta_concepts.json (teaching cards that questions share; written by tools/teach.js)
 *   meta/misconceptions       seed/meta_misconceptions.json (common mix-ups; written by tools/misconceptions.js)
 *   ... its `on` list         seed/meta_exams.json (the exams whose published syllabus names the concept)
 *   q.no on every question    seed/meta_numbers.json (permanent numbers; written by tools/question-numbers.js)
 *   q.level on a Statistics question  tools/syllabus/levels-107.txt (1 to 6; none until somebody has read it: tools/levels.js)
 *   prereq[].links on a lesson   tools/syllabus/prereqs-107.txt (where each idea it assumes is taught)
 *   meta/catalog, meta/syllabus   seed/catalog.json, seed/meta_syllabus.json
 *
 * Contract: tools/seed-docs.js is read-only. It never writes into seed/.
 */
const fs = require("fs"), path = require("path");

const ROOT = path.join(__dirname, "..");
const SEED = path.join(ROOT, "seed");
const readSeed = f => JSON.parse(fs.readFileSync(path.join(SEED, f), "utf8"));
const REQUIRED = ["id", "title", "moduleId", "estMin", "scenes", "status", "version", "topicId"];

function listSeeds() {
  const lessons = [], qsets = [];
  for (const f of fs.readdirSync(SEED).filter(x => x.endsWith(".json")).sort()) {
    const stem = f.slice(0, -5);
    if (stem === "catalog" || stem.startsWith("meta_")) continue;
    let d;
    try { d = readSeed(f); } catch (e) { lessons.push({ file: f, stem, error: "not valid JSON: " + e.message }); continue; }
    if (stem.startsWith("lesson_")) lessons.push({ file: f, stem, data: d });
    else if (d && Array.isArray(d.items)) qsets.push({ file: f, stem, data: d });
  }
  return { lessons, qsets };
}

/* Validate the seeds as a set and compute the index. Returns { index, problems, warnings }. */
function lessonIndex(seeds) {
  const problems = [], warnings = [];
  const topics = {}, byDoc = {};
  const qsetStems = new Set(seeds.qsets.map(q => q.stem));
  let catalogTopics = null;
  try { catalogTopics = new Set([].concat(...readSeed("catalog.json").modules.map(m => (m.topics || []).map(t => t.id)))); } catch (e) {}
  for (const l of seeds.lessons) {
    if (l.error) { problems.push(l.file + ": " + l.error); continue; }
    const d = l.data, miss = REQUIRED.filter(k => !(k in d));
    if (miss.length) { problems.push(l.file + ": missing " + miss.join(", ")); continue; }
    if (!Array.isArray(d.scenes)) { problems.push(l.file + ": scenes is not an array"); continue; }
    if (topics[d.topicId]) problems.push("DUPLICATE topicId " + d.topicId + " in " + topics[d.topicId].__file + " and " + l.file);
    if (byDoc[d.id]) problems.push("DUPLICATE store doc id " + d.id + " in " + byDoc[d.id] + " and " + l.file);
    byDoc[d.id] = l.file;
    topics[d.topicId] = { id: d.id, title: d.title, moduleId: d.moduleId, estMin: d.estMin, scenes: d.scenes.length,
                          status: d.status, version: d.version,
                          anchors: (Array.isArray(d.anchors) ? d.anchors : []).map(a => (a.paper || "j26") + ":" + a.q), __file: l.file };
    for (const s of d.scenes) if (s.kind === "quiz" && !qsetStems.has(s.setId))
      warnings.push(l.file + ": quiz scene points at set '" + s.setId + "' but seed/" + s.setId + ".json is not a question set");
    if (catalogTopics && !catalogTopics.has(d.topicId)) warnings.push(l.file + ": topicId " + d.topicId + " is not in seed/catalog.json");
  }
  const sorted = {};
  for (const k of Object.keys(topics).sort()) { const { __file, ...ent } = topics[k]; sorted[k] = ent; }
  return { index: { count: Object.keys(sorted).length, topics: sorted }, problems, warnings };
}

/* Which exams have really asked about a topic: real past questions in this repository, counted by the lesson their topic
   names. Variants and practice questions are not counted, so the app never claims an exam it cannot show. */
const EXAM_SETS = [["UGC NET", /pyq_j26/], ["CSIR NET", /csir/], ["GATE", /gate/]];
function examCounts(seeds) {
  const out = {};
  for (const s of seeds.qsets) {
    const e = /pyq_variants/.test(s.stem) ? null : EXAM_SETS.find(x => x[1].test(s.stem)); if (!e) continue;
    for (const q of s.data.items) for (const t of new Set(String(q.topic || "").split(/\s+·\s+/).filter(x => /^[a-z0-9]+-t\d+$/.test(x)))) {
      const c = out[t] = out[t] || {}; c[e[0]] = (c[e[0]] || 0) + 1; }
  }
  return out;
}

/* tools/syllabus/prereqs-107.txt, written by hand: "lesson | idea as the lesson names it | lesson:section ..." */
function prereqLinks() {
  const out = {}; let s = ""; try { s = fs.readFileSync(path.join(ROOT, "tools", "syllabus", "prereqs-107.txt"), "utf8"); } catch (e) {}
  for (const line of s.split(/\r?\n/)) { if (!line.trim() || line[0] === "#") continue; const f = line.split(" | "); out[f[0] + " | " + f[1]] = String(f[2] || "").trim().split(/\s+/); }
  return out;
}

/* All store documents the app reads, built from seed/. */
function buildDocs() {
  const seeds = listSeeds();
  const { index, problems, warnings } = lessonIndex(seeds);
  const docs = {};
  docs["meta/catalog"] = readSeed("catalog.json");
  docs["meta/syllabus"] = readSeed("meta_syllabus.json");
  docs["meta/lessons"] = index;
  try { docs["meta/concepts"] = readSeed("meta_concepts.json"); } catch (e) { docs["meta/concepts"] = { concepts: [] }; }
  try { docs["meta/misconceptions"] = readSeed("meta_misconceptions.json"); } catch (e) { docs["meta/misconceptions"] = { misconceptions: [] }; }
  let exams = []; try { exams = readSeed("meta_exams.json").exams; } catch (e) {}
  for (const c of docs["meta/concepts"].concepts) c.on = exams.filter(x => (x.same ? exams.find(y => y.name === x.same) : x).concepts.includes(c.id)).map(x => x.name);
  docs["meta/concepts"].exams = exams.map(({ concepts, ...e }) => e);   // the app needs the sources and the topics not taught; the concepts are in `on`
  for (const [t, ex] of Object.entries(examCounts(seeds))) if (index.topics[t]) index.topics[t].exams = ex;
  docs["meta/app"] = { url: "", title: "NET JRF Statistics", v: 4 };
  for (const l of seeds.lessons) if (l.data && l.data.id && Array.isArray(l.data.scenes)) docs["lessons/" + l.data.id] = l.data;
  const heads = {}; for (const l of seeds.lessons) if (l.data && Array.isArray(l.data.scenes)) for (const s of l.data.scenes) heads[l.data.topicId + ":" + s.id] = s.title;
  for (const m of docs["meta/misconceptions"].misconceptions) for (const l of m.lessons) l.h = heads[l.t + ":" + l.s] || "";   // the section's own title, on its button
  const pre = prereqLinks();   // each idea a lesson assumes gets the sections that teach it: p.links = [{t, s, h}]
  for (const l of seeds.lessons) if (l.data) for (const p of l.data.prereq || []) {
    const to = pre[l.data.topicId + " | " + p.name]; if (to) p.links = to.map(a => { const [t, s] = a.split(":"); return { t, s, h: heads[a] || "" }; }); }
  const byStem = require("./question-numbers.js").numbered(seeds.qsets);   // q.no, the permanent number a learner can quote
  const level = require("./levels.js").load().level;
  for (const q of seeds.qsets) { docs["qsets/" + q.stem] = byStem[q.stem]; for (const it of byStem[q.stem].items) if (level[it.id]) it.level = level[it.id]; }
  return { docs, seeds, index, problems, warnings };
}

module.exports = { ROOT, SEED, prereqLinks, readSeed, listSeeds, lessonIndex, buildDocs };
