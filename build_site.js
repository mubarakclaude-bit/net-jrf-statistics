#!/usr/bin/env node
/* Build the static hosted copy into site/ (gitignored; deploy that folder).
 *   ./build.sh && node build_site.js
 * site/index.html = app.html with web/shim.js inlined ahead of the app script.
 * site/data/*.json = every store document the app reads, built from seed/, in small pieces (web/shim.js says why).
 * site/data.json  = the same documents in one file, for the tests and tools; the page does not download it.
 * site/manifest.json = which lessons and pools this deployment holds (version, hash, pool size, commit).
 * Personal data never enters the bundle: the answers/marks in the June paper are scrubbed, lesson or pool text that says
 * what the candidate marked fails the build, and the test-profile list (meta/users) is left out. */
const fs = require("fs"), path = require("path");
const W = __dirname, OUT = path.join(W, "site");
// Every store document comes from tools/seed-docs.js, the one place that scans seed/. The lesson
// index is generated there from the lesson files, so adding a lesson never edits a shared file.
const { buildDocs } = require("./tools/seed-docs");
const built = buildDocs();
if (built.problems.length) { built.problems.forEach(p => console.error("PROBLEM " + p)); console.error("FAILED: the seeds have problems"); process.exit(1); }
const docs = built.docs;
docs["meta/map"] = require("./tools/knowledge-map").mapDoc(docs);   // the knowledge graph; the app reads it when the topic map is opened

// scrub the candidate's own answers out of EVERY full past paper (seed/pyq_<paperId>_full.json with source "pyq"), not one
// named file: a paper added later is covered the moment its file exists (tools/papers.js). Practice banks that merely carry
// source "pyq" (CSIR compilations, topic subsets) are left as they are; the leak check below still fails the build if any of
// them ever carried a candidate's marked answer.
const { scrubPaper, isPaperDocument } = require("./tools/papers");
for (const k of Object.keys(docs)) if (isPaperDocument(k, docs[k])) scrubPaper(docs[k]);
// The candidate's per-module June scores ("3/11") and the "projected" figure built from them are
// personal. The hosted copy starts everyone at zero: keep the denominator, drop the numerator.
docs["meta/catalog"].modules.forEach(m => {
  const den = String(m.baseline || "0/1").split("/")[1] || "1";
  m.baseline = "0/" + den;
});
// No lesson or pool text may say which option the candidate marked (tools/personal-text.js, also run by npm run check).
// The seeds are fixed rather than scrubbed here, so what the repository holds is what the site serves.
const { findPersonal } = require("./tools/personal-text");
const personal = findPersonal(docs);
if (personal.length) {
  personal.forEach(h => console.error("PERSONAL " + h.key + h.path + ": " + h.sentence.slice(0, 160)));
  console.error("FAILED: " + personal.length + " sentence(s) in lesson or pool text say which answer a candidate marked");
  process.exit(1);
}
const leak = JSON.stringify(docs).match(/youMarked|you marked/i);
if (leak) { console.error("FAILED: personal answer data still in the bundle:", leak[0]); process.exit(1); }

fs.mkdirSync(OUT, { recursive: true });
fs.writeFileSync(path.join(OUT, "data.json"), JSON.stringify(docs));
// Pieces of about 250 kB (about 65 kB on the wire). A document's piece depends only on its key, so editing one lesson
// renames one piece and returning visitors download only that one.
const pieceDir = path.join(OUT, "data"), PIECES = 60;
fs.rmSync(pieceDir, { recursive: true, force: true });
fs.mkdirSync(pieceDir);
const md5 = s => require("crypto").createHash("md5").update(s).digest("hex");
const buckets = Array.from({ length: PIECES }, () => ({}));
Object.keys(docs).sort().forEach(k => { buckets[parseInt(md5(k).slice(0, 8), 16) % PIECES][k] = docs[k]; });
const pieces = buckets.filter(b => Object.keys(b).length).map(b => {
  const s = JSON.stringify(b), name = "data/" + md5(s).slice(0, 16) + ".json";
  fs.writeFileSync(path.join(OUT, name), s);
  return name;
});

// site/manifest.json: what this deployment contains, so "is the lesson live?" is answered by one file instead of by opening the
// app. The hash covers the content only (never a date), so the same repository state always yields the same manifest.
const crypto = require("crypto");
const sha = s => crypto.createHash("sha256").update(s).digest("hex");
const lessonsOut = Object.keys(docs).filter(k => k.startsWith("lessons/")).sort().map(k => {
  const l = docs[k], quiz = (l.scenes || []).find(s => s.kind === "quiz");
  const pool = quiz && docs["qsets/" + quiz.setId];
  return { id: l.id, topicId: l.topicId, moduleId: l.moduleId, version: l.version, status: l.status, scenes: l.scenes.length,
           pool: quiz ? quiz.setId : null, poolItems: pool ? pool.items.length : 0, hash: sha(JSON.stringify(l)).slice(0, 12) };
});
const manifest = {
  commit: process.env.VERCEL_GIT_COMMIT_SHA || process.env.GITHUB_SHA || null,
  contentHash: sha(JSON.stringify(docs)).slice(0, 16),
  counts: { lessons: lessonsOut.length, qsets: Object.keys(docs).filter(k => k.startsWith("qsets/")).length },
  lessons: lessonsOut
};
const unwired = lessonsOut.filter(l => !l.pool || l.poolItems === 0);
if (unwired.length) console.warn("WARNING: lesson(s) with no mastery pool in the bundle: " + unwired.map(l => l.id).join(", "));
fs.writeFileSync(path.join(OUT, "manifest.json"), JSON.stringify(manifest, null, 1));

const app = path.join(W, "app.html");
if (!fs.existsSync(app)) { console.error("FAILED: app.html missing, run ./build.sh first"); process.exit(1); }
let html = fs.readFileSync(app, "utf8");
const shim = fs.readFileSync(path.join(W, "web", "shim.js"), "utf8");
const i = html.indexOf("<script>");
if (i < 0) { console.error("FAILED: no <script> in app.html"); process.exit(1); }
// The storage-path checker is injected ahead of the shim so the hosted adapter enforces the same contract as the tests.
const pathChecker = require("./tools/storage-paths").browserSource();
// Ask Claude needs the api/ask.js server function, which exists only on Vercel (VERCEL=1 during its builds).
// NJ_ASK=1 forces it on for a local server that routes /api/ask itself.
const askOn = process.env.VERCEL === "1" || process.env.NJ_ASK === "1";
html = html.slice(0, i) + "<script>\n" + (askOn ? "window.__NJ_ASK=1;\n" : "") + "window.__NJ_DATA=" + JSON.stringify(pieces) + ";\n" + pathChecker + "\n" + shim + "\n</script>\n" + html.slice(i);
// app.html is a fragment (the artifact host supplies the document shell); a standalone page needs its own.
html = '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n' +
  (/name=["']viewport["']/.test(html) ? "" : '<meta name="viewport" content="width=device-width, initial-scale=1">\n') +
  html + "\n</html>\n";
fs.writeFileSync(path.join(OUT, "index.html"), html);
fs.writeFileSync(path.join(OUT, "vercel.json"), JSON.stringify({
  cleanUrls: true,
  headers: [{ source: "/data.json", headers: [{ key: "Cache-Control", value: "public, max-age=0, must-revalidate" }] },
            { source: "/data/(.*)", headers: [{ key: "Cache-Control", value: "public, max-age=31536000, immutable" }] }]
}, null, 1));

const n = k => Object.keys(docs).filter(x => x.startsWith(k)).length;
console.log("site/: lessons " + n("lessons/") + ", qsets " + n("qsets/") + ", meta " + n("meta/") +
  ", data.json " + (fs.statSync(path.join(OUT, "data.json")).size / 1e6).toFixed(2) + " MB, index.html " +
  (fs.statSync(path.join(OUT, "index.html")).size / 1e3).toFixed(0) + " kB");
