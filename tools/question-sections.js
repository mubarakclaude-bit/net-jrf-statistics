#!/usr/bin/env node
/* Which section of its lesson teaches what a question needs?
 *
 * A library; node tools/coverage.js question <id> shows the result for one question.
 *
 * A question already names its concept card, and so its lesson. This goes one step further: the words and symbols of the
 * question, its explanation and its steps are compared with every teaching section of that lesson (BM25, a standard text
 * ranking; words found in few sections count most). The result is a suggestion made by a program, not a person's judgement:
 * tools/syllabus/link-sample.txt holds 60 marked by hand: the first section was right for 47, the first or second for 53. */
const TEACH = new Set(["theory", "intuition", "explore"]), PRACTICE = new Set(["worked", "guided", "completion"]);
const SKIP_KEYS = new Set(["id", "kind", "style", "type", "setId", "tone", "color"]);
const textOf = v => typeof v === "string" ? v : Array.isArray(v) ? v.map(textOf).join("\n") : v && typeof v === "object" ? Object.keys(v).filter(k => !SKIP_KEYS.has(k)).map(k => textOf(v[k])).join("\n") : "";
const STOP = new Set(("a an the of to in on for and or is are was were be been it its this that these those with by from as at if then so not no only one two three has have had do does can may will would which what when " +
  "each every all any both than more less same other into out up you your we our they their there here use used using gives give given get take let find found value values answer option options question statement true false correct because but how why where who also hence thus " +
  "idea trap step first second equal equals number").split(" "));
/* s-endings are cut, so "variances" meets "variance"; Greek letters and symbols such as χ² and π̂ count as words */
const stem = w => w.length > 4 ? w.replace(/(sses)$/, "ss").replace(/ies$/, "y").replace(/([^su])s$/, "$1") : w;
const words = s => (String(s).normalize("NFC").toLowerCase().replace(/[’']s\b/g, "").match(/[a-zà-ž]{2,}|[α-ωΑ-Ω][²₀-₉]?|[∫∑∏√]/g) || []).map(stem).filter(w => !STOP.has(w));
const count = ws => { const m = new Map(); for (const w of ws) m.set(w, (m.get(w) || 0) + 1); return m; };
const questionText = q => [q.stem, q.stem, q.asked, textOf(q.options || []), textOf(q.statements || []), textOf(q.pairs || []), textOf(q.items || []), q.explanation, textOf(q.work || [])].join("\n");

function indexer(lessons) {
  const secs = [], byLesson = {}, df = new Map();
  for (const l of lessons) for (const s of l.scenes) {
    if (!TEACH.has(s.kind) && !PRACTICE.has(s.kind)) continue;
    const tf = count([...words(textOf(s)), ...words((s.title + " ").repeat(3) + (s.objective || ""))]);
    let n = 0; for (const c of tf.values()) n += c;
    const x = { lesson: l.topicId, id: s.id, title: s.title, teach: TEACH.has(s.kind), tf, n }; secs.push(x); (byLesson[l.topicId] = byLesson[l.topicId] || []).push(x);
    for (const w of tf.keys()) df.set(w, (df.get(w) || 0) + 1);
  }
  const avg = secs.reduce((a, s) => a + s.n, 0) / secs.length, idf = w => Math.log(1 + (secs.length - (df.get(w) || 0) + 0.5) / ((df.get(w) || 0) + 0.5));
  function score(qw, s) {
    let t = 0;
    for (const [w, c] of qw) { const f = s.tf.get(w); if (f) t += idf(w) * Math.min(3, c) * f * 2.2 / (f + 1.2 * (0.7 + 0.3 * s.n / avg)); }
    return t;
  }
  function rank(q, lessonIds) {
    const qw = count(words(questionText(q)));
    return lessonIds.flatMap(id => byLesson[id] || []).map(s => ({ s, v: score(qw, s) })).sort((a, b) => b.v - a.v);
  }
  /* the best teaching section, the best practice section, and how clearly the first one won */
  function link(q, lessonIds) {
    const r = rank(q, lessonIds), t = r.filter(x => x.s.teach), p = r.filter(x => !x.s.teach);
    if (!t.length || t[0].v <= 0) return null;
    const lead = t.length > 1 ? 1 - t[1].v / t[0].v : 1;
    return { lesson: t[0].s.lesson, teach: t[0].s.id, second: t[1] ? t[1].s.id : null, practise: p.length && p[0].v > 0 ? p[0].s.id : null, lead: Math.round(lead * 100) / 100, score: t[0].v };
  }
  return { link, rank, byLesson };
}
module.exports = { indexer, questionText, textOf, TEACH, PRACTICE };
