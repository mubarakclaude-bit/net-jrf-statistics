#!/usr/bin/env node
/* A candidate's own answers never appear in lesson or pool text (AGENTS.md, A, rule 2).
 *
 * Full past papers keep the marked answers as structured fields (youMarked, responseSheet) and build_site.js scrubs those
 * with tools/papers.js. Everything else a learner reads — lesson prose, provenance notes, revision sheets, question pools —
 * must never say which option the candidate marked, or whether they got a question right. This file holds the one
 * definition of that phrasing; `npm run check` and build_site.js both fail when any seed text matches it.
 *
 *   node tools/personal-text.js          list every offending sentence in seed/, exit 1 if there is one
 *
 * Write the trap instead of the person: "Option A, 1/2ⁿ, is the tempting slip: it comes from…". */
const { isPaperDocument } = require("./papers");

const PERSONAL = new RegExp([
  "response (sheet|record)",
  "\\byou(r)? marked\\b",
  "\\byouMarked\\b",
  "\\b(was|were) marked\\b(?! all or nothing)",      // "10.275 was marked"; a question "marked all or nothing" is the marking scheme
  "\\bmarked (option |answer )[A-D]\\b",             // "marked option B"
  "\\bmarked [A-D] against\\b",                      // "marked D against C"; grid cells "marked B" are fine
  "\\bmarked [A-D]\\)",                              // "(answered correctly, marked D)"
  "\\bmarked (answer|option|response)s?\\b",       // "the marked answer was A"
  "\\banswers? marked\\b",
  "\\bmarked (as having|wrongly|wrong)\\b",
  "\\bmost[- ]marked\\b",
  "\\b(candidate|learner|user|student) (marked|chose|picked)\\b",
  "\\b(was|were|been) answered (it )?(wrongly|correctly|incorrectly)\\b",  // "Q35 was answered wrongly"; a quiz's "examinee answered correctly" is a stem
  "\\(answered (wrongly|correctly|incorrectly)\\b",                         // "Q45 (answered wrongly, …)"
  "\\bI scored\\b", "candidate scored", "your own answer",
].join("|"), "i");

/** Every string in a document, with a readable path to it. */
function strings(o, path, out) {
  if (typeof o === "string") out.push([path, o]);
  else if (Array.isArray(o)) o.forEach((x, i) => strings(x, path + "[" + i + "]", out));
  else if (o && typeof o === "object") for (const k of Object.keys(o)) strings(o[k], path + "." + k, out);
  return out;
}

/** The sentences in one piece of text that say what a candidate marked. */
const personalSentences = text => String(text).split(/(?<=[.!?])\s+/).filter(s => PERSONAL.test(s));

/** Every offending sentence in the store documents: lessons and question sets, full past papers excepted (scrubbed by
 *  tools/papers.js, whose structured fields are the record of the response sheet). */
function findPersonal(docs) {
  const hits = [];
  for (const key of Object.keys(docs)) {
    if (!/^(lessons|qsets)\//.test(key) || isPaperDocument(key, docs[key])) continue;
    for (const [path, text] of strings(docs[key], "", [])) for (const sentence of personalSentences(text)) hits.push({ key, path, sentence });
  }
  return hits;
}

module.exports = { PERSONAL, personalSentences, findPersonal };

if (require.main === module) {
  const { buildDocs } = require("./seed-docs");
  const hits = findPersonal(buildDocs().docs);
  if (!hits.length) { console.log("personal-text: no lesson or pool text says what a candidate marked"); process.exit(0); }
  for (const h of hits) console.error("PERSONAL " + h.key + h.path + ": " + h.sentence.slice(0, 160));
  console.error("FAILED: " + hits.length + " sentence(s) say which answer a candidate marked. Reword each to teach the trap " +
    "without saying anyone chose it (\"Option A is the tempting slip: …\").");
  process.exit(1);
}
