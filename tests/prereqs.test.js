#!/usr/bin/env node
/* The links from each assumed idea to the section that teaches it (tools/syllabus/prereqs-107.txt), against the real lessons. */
const assert = require("assert"), fs = require("fs"), path = require("path"), { buildDocs, prereqLinks } = require("../tools/seed-docs");
const { docs } = buildDocs(), L = {}, stat = l => !/^pe\d/.test(l.moduleId);
for (const k in docs) if (k.startsWith("lessons/")) L[docs[k].topicId] = docs[k];
const lines = fs.readFileSync(path.join(__dirname, "..", "tools", "syllabus", "prereqs-107.txt"), "utf8").split(/\r?\n/).filter(x => x && x[0] !== "#");
const bad = [], links = prereqLinks(), want = new Set(); let n = 0;
for (const l of Object.values(L).filter(stat)) for (const p of l.prereq) {
  const key = l.topicId + " | " + p.name; if (want.has(key)) bad.push("the same idea twice: " + key); want.add(key);
  if (!(p.links || []).length) bad.push("no link: " + key);
  if ((p.links || []).length > 2) bad.push("more than two links: " + key);
  for (const a of p.links || []) {
    n++; const s = L[a.t] && L[a.t].scenes.find(x => x.id === a.s);
    if (!s) bad.push("no such section: " + key + " -> " + a.t + ":" + a.s);
    else { if (!["foundation", "intuition", "theory", "explore"].includes(s.kind)) bad.push("a " + s.kind + " section does not teach: " + key + " -> " + a.t + ":" + a.s);
      if (a.h !== s.title) bad.push("wrong title on the button: " + key); }
  }
}
for (const k in links) if (!want.has(k)) bad.push("no lesson assumes this: " + k);
if (lines.length !== Object.keys(links).length) bad.push("a line appears twice");
assert.deepStrictEqual(bad, []);
console.log("assumed ideas: " + want.size + " linked, " + n + " links, 0 broken");
