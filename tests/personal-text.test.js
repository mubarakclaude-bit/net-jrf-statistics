#!/usr/bin/env node
/* Tests tools/personal-text.js: lesson and pool text must never say which option a candidate marked.
 *   node tests/personal-text.test.js                                                                                    */
const { PERSONAL, personalSentences, findPersonal } = require("../tools/personal-text");
let failed = 0, total = 0;
const expect = (name, got, want) => { total++; const ok = JSON.stringify(got) === JSON.stringify(want); if (!ok) { failed++; console.log("FAIL " + name + "  — got " + JSON.stringify(got) + ", wanted " + JSON.stringify(want)); } else console.log("ok   " + name); };

// Every phrasing that has actually reached a lesson or pool, and must now fail the check.
const personal = [
  "The marked answer was A, 1/2ⁿ, which is not of the right shape.",
  "The stored response sheet shows 10.275 was marked.",
  "This is June 2026 Q29, where 10.275 was marked.",
  "The June 2026 response record says the candidate marked D.",
  "The candidate marked A; the official key is D.",
  "June 2026 Q28 (answered wrongly, marked D against C): the interval of convergence.",
  "It was marked as having infinite radius.",
  "Option D claims an infinite radius, which the marked answer took.",
  "This is the June 2026 question, where the answer marked was 0.456.",
  "The marked option was 1, the population's upper limit.",
  "The marked response was 'B, D only'.",
  "Option A was the most-marked wrong answer.",
  "The June 2026 paper set exactly this computation and it was answered wrongly.",
  "JUNE 2026 Q31 (answered correctly): statements A, B and D are true.",
  "PYQ anchor: June 2026 Q35, answered WRONGLY — the key is B and the user marked C.",
  "All four pairs were marked wrongly.",
  "PYQ anchor: June 2026 Q23 (marked D) — the mean of a random walk.",
  "June 2026 Q34 (marked A against D): n independent events.",
  "The marked option B was A-II, B-I, C-IV, D-III.",
  "I scored nothing on this one.",
  "The candidate scored 0 here.",
  "Compare it with your own answer on the day.",
];
for (const s of personal) expect("caught: " + s.slice(0, 60), PERSONAL.test(s), true);

// Ordinary teaching prose that uses the same words and must pass.
const fine = [
  "Option A, 1/2ⁿ, is the tempting slip: it comes from taking every complement to be 1/2.",
  "Four of these are the statements that made up Q30, which was marked all or nothing.",
  "The optional section at the end is marked optional and can wait for a second pass.",
  "What is the probability that urn A was chosen?",
  "Given that the examinee answered correctly, what is the probability that they knew the answer?",
  "Candidate response details are excluded.",
  "The size α was chosen and the power followed from n.",
  "A marked difference between the two estimates appears at n = 10.",
  "The other two cells in its row are marked B, the other two in its column are marked T.",
];
for (const s of fine) expect("allowed: " + s.slice(0, 60), PERSONAL.test(s), false);

expect("only the offending sentence is reported",
  personalSentences("The key is D. The marked answer was A. Option B has the wrong exponent."), ["The marked answer was A."]);

const docs = {
  "lessons/demo": { id: "demo", scenes: [{ steps: [{ why: "Fine. The candidate marked B." }] }], provenance: "Clean." },
  "qsets/demo_mastery": { items: [{ explanation: "This is June 2026 Q3, where (0.6)ᵏ was marked." }] },
  "qsets/pyq_j26_full": { source: "pyq", items: [{ explanation: "Response sheet Q1; the candidate marked B." }] },
  "meta/catalog": { note: "the candidate marked B" },
};
const hits = findPersonal(docs);
expect("lesson and pool hits are found with their path", hits.map(h => h.key + h.path), ["lessons/demo.scenes[0].steps[0].why", "qsets/demo_mastery.items[0].explanation"]);
expect("a full past paper is left to the paper scrubber", hits.some(h => h.key === "qsets/pyq_j26_full"), false);

console.log("\n" + total + " checks, " + failed + " failed");
process.exit(failed ? 1 : 0);
