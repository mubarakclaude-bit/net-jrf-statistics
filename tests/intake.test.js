#!/usr/bin/env node
/* Tests tools/intake.js on a made-up content set and made-up worksheets, so it never needs a PDF or the real seed/:
 * the checks that keep a worksheet complete, the near-duplicate finder, and the report.
 *   node tests/intake.test.js
 * `add` (which needs poppler and a PDF) is exercised by hand; see docs/SOURCE_INTAKE.md. */
const fs = require("fs"), os = require("os"), path = require("path"), { spawnSync } = require("child_process");
const TOOL = path.join(__dirname, "..", "tools", "intake.js");
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "intake-test-"));
process.env.CONTENT_ROOT = tmp; process.env.INTAKE_DIR = path.join(tmp, "ws");
const w = (rel, data) => { const f = path.join(tmp, rel); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, typeof data === "string" ? data : JSON.stringify(data)); };
const run = (...args) => { const r = spawnSync(process.execPath, [TOOL, ...args], { env: process.env, encoding: "utf8" }); return { code: r.status, out: (r.stdout || "") + (r.stderr || "") }; };
let failed = 0, total = 0;
const expect = (name, ok, detail) => { total++; if (!ok) { failed++; console.log("FAIL " + name + (detail ? "  — " + String(detail).slice(0, 300) : "")); } else console.log("ok   " + name); };

w("seed/catalog.json", { updated: "x", modules: [{ id: "alpha", name: "Alpha", topics: [{ id: "alpha-t1", name: "Widgets", marks: 6 }, { id: "alpha-t2", name: "Gadgets", marks: 4 }] }] });
w("seed/lesson_a1.json", { id: "alphat1", topicId: "alpha-t1", title: "Widgets", objectives: ["Count widgets"], scenes: [{ kind: "summary" }] });
w("seed/alpha_bank.json", { moduleId: "alpha", items: [
  { id: "b1", format: "single", topic: "alpha-t1", stem: "Let X₁ and X₂ be independent Poisson variables with means 2 and 3. Find the variance of X₁ given X₁ + X₂ = 2.", options: ["12/25", "6/25", "2/5", "1"], answer: "A" },
  { id: "b2", format: "single", topic: "alpha-t1", stem: "A fair coin is tossed three times. Find the probability of exactly two heads.", options: ["3/8", "1/8", "1/2", "1/4"], answer: "A" }] });

const T = require(TOOL);
const S = T.loadSeed();
expect("the seed loader finds topics, the lesson and the bank items", S.topics["alpha-t1"] && S.lessons.alphat1 && S.items.length === 2);
expect("Unicode subscripts and spelled Greek fold to the same words", [...T.tokens("X₁ ρ")].join() === [...T.tokens("x1 rho")].join(), [...T.tokens("X₁ ρ")]);
expect("a text layer that lost maths symbols is detected (empty brackets, U+FFFD)",
  T.symbolsLost("We need P(A|B). () = 0.2 , () = 0.4") && T.symbolsLost("parameters (�, �2)") && !T.symbolsLost("P(A) = 0.2 and f(x) = 2x; one stray �"));
const ix = T.indexItems(S.items);
const near = T.nearest("X1 and X2 are independent Poisson variables, means 2 and 3. Find Var(X1 | X1 + X2 = 2). 12/25 6/25 2/5 1", ix);
expect("a repeat written differently still finds its item", near.item.id === "b1" && near.score >= 0.5, JSON.stringify({ id: near.item.id, s: near.score }));
expect("an unrelated question scores low", T.nearest("Define a Wishart matrix and its degrees of freedom.", ix).score < 0.4);

// a questions workspace, written by hand as `add` would leave it
const id = "abcdef012345", ws = path.join(tmp, "ws", id);
w("ws/" + id + "/source.json", { schema: 1, id, sha256: id + "0".repeat(52), file: "q.pdf", pages: 4, kind: "questions", title: "Made-up compilation", imagePages: [] });
const keep = (n, extra) => Object.assign({ n, page: 1, format: "single", decision: "keep", topic: "alpha-t1", stem: "stem " + n, options: ["a", "b", "c", "d"], printedKey: "A", answer: "A" }, extra || {});
const sheet = items => w("ws/" + id + "/questions.json", { source: id, covers: { from: 1, to: 4 }, items });
sheet([keep(1), keep(2, { page: 9 }), keep(2), keep(4, { topic: "nope" })]);
let r = run("check", id);
expect("check fails, exit 1", r.code === 1, r.out);
expect("a missing question number is reported", /not accounted for: Q3/.test(r.out), r.out);
expect("a duplicate number is reported", /Q2 appears twice/.test(r.out), r.out);
expect("a page outside the document is reported", /page must be .* 1 to 4/.test(r.out), r.out);
expect("an unknown topic id is reported", /topic 'nope' is not a topic id/.test(r.out), r.out);

sheet([keep(1, { answer: "B" }), keep(2, { options: ["a", "a", "c", "d"] }), { n: 3, page: 2, decision: "left-out" },
  keep(4, { format: "multi", options: undefined, statements: ["s1", "s2", "s3"], printedKey: "AC", answer: "CA" })]);
r = run("check", id);
expect("an answer that differs from the printed key needs a keyNote", /computed answer B differs from the printed key A/.test(r.out), r.out);
expect("identical options are caught", /two options are identical/.test(r.out), r.out);
expect("a left-out question needs its reason", /left-out question needs a note/.test(r.out), r.out);
expect("a multi item needs four statements", /four printed statements/.test(r.out), r.out);
expect("multi keys compare as sets (AC equals CA)", !/computed answer CA/.test(r.out), r.out);

sheet([keep(1, { answer: "B", keyNote: "The key is wrong because …" }),
  keep(2, { stem: "Let X₁ and X₂ be independent Poisson variables with means 2 and 3. Find the variance of X₁ given X₁ + X₂ = 2.", options: ["12/25", "6/25", "2/5", "1"] }),
  { n: 3, page: 2, decision: "repeat", note: "Same as Q2" }, keep(4, { topic: "alpha-t2" })]);
r = run("check", id);
expect("a complete worksheet passes", r.code === 0 && /passes: 4 entries/.test(r.out), r.out);
expect("symbols turned into '?' by a non-UTF-8 write are detected, plain question marks are not",
  ["P(A?)=0.3", "P(A?B?)=0.5", "1+2q?p", "x�y"].every(T.symbolsMangled) && !["Which one is correct?", "is it true? Then", "P(Aᶜ) = 0.3 and P(A ∩ Bᶜ) = 0.5", "what is P(B)?"].some(T.symbolsMangled));
expect("the forms that slipped past the first check in PR #154 are detected too",
  ["(C(52,26) ? 1)/(2^51 ? 1)", "P(A ? B)=0.8", "the probability that a? ? b? is divisible", "{1, 2, 3, ?, 3n}", "in 4!?3!?2! ways", "Let E? denote the event", "+(2/3)^3(1/3)+?=(2/3)"].every(T.symbolsMangled) &&
  !["What is the probability that none of them will be selected?", "Which of these is true? (Standard deviation uses n.)", "Then x = ?"].some(T.symbolsMangled));
expect("UTF-8 read back as cp1252 (PowerShell Get-Content) is detected as well",
  ["E[X(Xâˆ’1)]=5/3", "E[XÂ²]=34/3"].every(T.symbolsMangled) && !["café", "x − 1", "σ² and Σ"].some(T.symbolsMangled));
sheet([keep(1, { stem: "If P(A?)=0.3 and P(B)=0.4, then P(A?B?) is", answer: "A" }), keep(2), keep(3), keep(4, { topic: "alpha-t2" })]);
r = run("check", id);
expect("check rejects a worksheet whose maths symbols were lost as '?'", r.code === 1 && /maths symbols were lost/.test(r.out), r.out);
sheet([keep(1, { answer: "B", keyNote: "The key is wrong because …" }),
  keep(2, { stem: "Let X₁ and X₂ be independent Poisson variables with means 2 and 3. Find the variance of X₁ given X₁ + X₂ = 2.", options: ["12/25", "6/25", "2/5", "1"] }),
  { n: 3, page: 2, decision: "repeat", note: "Same as Q2" }, keep(4, { topic: "alpha-t2" })]);
r = run("gaps", id);
const rep = fs.existsSync(path.join(ws, "report.md")) ? fs.readFileSync(path.join(ws, "report.md"), "utf8") : "";
expect("gaps writes report.md and exits 0", r.code === 0 && rep.length > 200, r.out);
expect("the repeat of a bank item is flagged", /\| Q2 \| `b1` \| seed\/alpha_bank\.json \| [01]\.\d\d \| \*\*likely a repeat\*\* \|/.test(rep), rep);
expect("a topic with no lesson is called a Learn gap", /`alpha-t2` Gadgets \| Q4 \| \*\*none: a Learn gap\*\*/.test(rep), rep);
expect("the topic's lesson objectives are shown for comparison", /`alphat1` \(seed\/lesson_a1\.json\): Count widgets/.test(rep), rep);

// a learning-material workspace
const lid = "fedcba543210";
w("ws/" + lid + "/source.json", { schema: 1, id: lid, sha256: lid + "0".repeat(52), file: "book.pdf", pages: 30, kind: "learning", title: "Made-up textbook", imagePages: [] });
const csheet = items => w("ws/" + lid + "/concepts.json", { source: lid, items });
csheet([{ concept: "Widget counting", pages: [3], topic: "alpha-t1", status: "covered", lesson: "nope" },
  { concept: "Widget sums", pages: [40], topic: "alpha-t2", status: "partial", lesson: "alphat1" },
  { concept: "Gadget theory", pages: [5], topic: "alpha-t2", status: "missing" },
  { concept: "Measure theory", pages: [6], status: "outside" }]);
r = run("check", lid);
expect("a concept must name a real covering lesson", /lesson 'nope' does not exist/.test(r.out), r.out);
expect("a lesson from another topic is caught", /lesson alphat1 belongs to alpha-t1, not alpha-t2/.test(r.out), r.out);
expect("pages beyond the document are caught", /1 to 30/.test(r.out), r.out);
expect("missing and outside concepts need a note", /missing concept needs a note/.test(r.out) && /outside the Paper 2 syllabus/.test(r.out), r.out);
csheet([{ concept: "Widget counting", pages: [3], topic: "alpha-t1", status: "covered", lesson: "alphat1" },
  { concept: "Widget sums by hand", pages: [4, 5], topic: "alpha-t1", status: "partial", lesson: "alphat1", note: "No worked sum (p. 5)" },
  { concept: "Gadget theory", pages: [5], topic: "alpha-t2", status: "missing", note: "Nothing teaches gadgets (p. 5)" },
  { concept: "Measure theory", pages: [6], status: "outside", note: "Beyond the syllabus" }]);
r = run("check", lid);
expect("a complete concepts worksheet passes", r.code === 0, r.out);
r = run("gaps", lid);
expect("the learning report counts each status", /\| 1 \| 1 \| 1 \| 1 \|/.test(r.out), r.out);
expect("it lists the proposed changes with their pages", /Widget sums by hand \| partial \| `alpha-t1` \| `alphat1` \| 4, 5 \| No worked sum/.test(r.out) && /Gadget theory \| missing \| `alpha-t2` \| none/.test(r.out), r.out);

r = run("list");
expect("list shows both workspaces", r.out.includes(id) && r.out.includes(lid), r.out);
r = run("check", "zzz");
expect("a bad workspace id is explained, exit 2", r.code === 2 && /12 hex characters/.test(r.out), r.out);
r = run("add", path.join(tmp, "seed", "catalog.json"), "--kind", "questions");
expect("add refuses a file that is not a PDF", r.code === 2 && /Only PDF files/.test(r.out), r.out);
r = run("add", path.join(tmp, "seed", "catalog.json"));
expect("add asks what kind of document it is", r.code === 2 && /--kind questions/.test(r.out), r.out);

// scan's decisions, from gathered facts (no PDF needed)
const reg = [{ title: "Known compilation", outputs: ["seed/x.json"], sha256: ["aaa"], files: ["Known Copy.pdf"] }];
const fact = (name, o) => Object.assign({ name, sha256: name + "-hash", pages: 20, text: "", textChars: 2000, inProgress: null }, o || {});
const dec = (f, seen) => T.classify(f, reg, seen || {});
expect("a registered hash is skipped as already in the app", /already in the app: Known compilation/.test(dec(fact("other name.pdf", { sha256: "aaa" })).why));
expect("a new file that only shares a registered file's name is read, not skipped", dec(fact("known copy.pdf")).decision !== "skip");
expect("a source registered with no hash is still known by its file name", T.classify(fact("known copy.pdf"), [{ title: "Old", outputs: [], files: ["Known Copy.pdf"] }], {}).decision === "skip");
expect("a second copy of the same file is a duplicate", /duplicate of first\.pdf/.test(dec(fact("second.pdf", { sha256: "s" }), { s: "first.pdf" }).why));
expect("a receipt is personal and never processed", /personal/.test(dec(fact("Online Application Receipt.pdf")).why));
expect("a first page with a roll number is personal", /personal/.test(dec(fact("scan 01.pdf", { text: "Roll No: 1234  Date of Birth: 01-01-2000" })).why));
expect("a blank question booklet, with empty roll-number boxes, is a paper and not personal", dec(fact("S-47-13-II (Physical Education).pdf", { text: "OMR Sheet No. ....... (To be filled by the Candidate) Roll No. PHYSICAL EDUCATION" })).kind === "questions");
expect("a candidate's own response sheet stays personal, whatever its name", ["View Question Paper.pdf", "x.pdf"].every(n => /personal/.test(dec(fact(n, { text: "Roll No AB01 Candidate Name SOMEONE Module Name Physical Education 1 (Chosen Option)" })).why)));
expect("a testing-agency paper is a question document even when its name does not say so", dec(fact("physical_education_78.pdf", { text: "National Testing Agency Question Paper Name : 47 Physical Education" })).kind === "questions");
expect("Paper 1 material and the syllabus itself are skipped", /Paper 1/.test(dec(fact("RESEARCH APTITUDE .NEW.pdf")).why) && /syllabus/.test(dec(fact("Physical-Education_English.pdf", { text: "NET BUREAU NET SYLLABUS Subject : Physical Education" })).why));
expect("an unreadable PDF is skipped with advice", /download it again/.test(dec(fact("broken.pdf", { pages: 0 })).why));
expect("a document already started here comes first", dec(fact("half done.pdf", { inProgress: { kind: "questions", done: 4 } })).score === 100);
const gate = dec(fact("GATE statistics paper 2025.pdf", { text: "Q.1 Even though ... Q.2 ... (A) (B)" }));
const quiz = dec(fact("Day 9 Quiz Solution.pdf", { text: "(1) Suppose that ... (a) 0.2 (b) 0.5 (2) Let X ..." }));
const notes = dec(fact("Time Series notes.pdf", { text: "1 Models for time series. A time series is a set of statistics, usually collected at regular intervals." }));
expect("a past paper is a question document", gate.kind === "questions" && /past paper/.test(gate.why), JSON.stringify(gate));
expect("a quiz is a question document", quiz.kind === "questions", JSON.stringify(quiz));
expect("notes are learning material", notes.kind === "learning", JSON.stringify(notes));
expect("a question name with image-only questions still counts as questions", dec(fact("Unit 5 practice questions.pdf", { text: "DEEP INSTITUTE coaching watermark text" })).kind === "questions");
expect("numbered headings in notes do not make them questions", dec(fact("Markov notes.pdf", { text: "1. Definitions\n2. Basic properties\n3. Transition matrix\n4. Hitting times\n5. Strong Markov\n6. Recurrence\n7. Invariant\n8. Convergence\n9. Reversibility" })).kind === "learning");
expect("past papers rank above quizzes, and quizzes above learning material", gate.score > quiz.score && quiz.score > notes.score);
expect("within a kind, the shorter document ranks first", dec(fact("a quiz.pdf", { pages: 10 })).score > dec(fact("b quiz.pdf", { pages: 40 })).score);
expect("a file with no statistics words is marked down and says why", /check it is in the syllabus/.test(dec(fact("Population studies quiz.pdf", { text: "(1) census (a) (b)" })).why));
expect("a file it cannot place asks for a look", dec(fact("scan 7.pdf", { textChars: 40 })).decision === "look");

// the second pass: explanations and an independent recomputation, batch by batch, kept in the workspace
const vw = lines => w("ws/" + id + "/verify_work.py", lines.join("\n") + "\n");
vw(["def q1():", "    return 'B'", "", "def q2():", "    return chr(65)"]);
r = run("explain", id, "--batch", "1");
expect("explain counts a question done only with both an explanation and a q<n>()", r.code === 0 && /Explained and recomputed: 0 of 3/.test(r.out) && /Next batch: Q1 \(2 more/.test(r.out), r.out);
sheet([keep(1, { answer: "B", keyNote: "The key is wrong because …", explanation: "Because …" }), keep(2, { explanation: "Count …" }),
  { n: 3, page: 2, decision: "repeat", note: "Same as Q2" }, keep(4, { topic: "alpha-t2" })]);
r = run("explain", id);
expect("explain runs the functions, agrees, and lists what is left", r.code === 0 && /2 of 3 kept/.test(r.out) && /Next batch: Q4\s*$/m.test(r.out), r.out);
vw(["def q1():", "    return 'C'", "", "def q2():", "    return 'A'", "", "def q3():", "    return 'A'", "", "def q9():", "    return 'A'"]);
r = run("explain", id);
expect("a recomputed answer that disagrees with the worksheet fails", r.code === 1 && /Q1: q1\(\) gives C but the worksheet's answer is B/.test(r.out), r.out);
expect("a function for a number that is not in the worksheet is reported", /q9\(\) in verify_work\.py match no question in the worksheet/.test(r.out), r.out);
expect("a function left over for a question marked repeat is not an error", !/q3\(\)/.test(r.out), r.out);
const DB = require("../tools/intake.js").draftedBy, engDir = path.join(process.env.INTAKE_DIR, "cdcdcdcdcdcd");
fs.mkdirSync(engDir, { recursive: true });
const engs = l => { fs.writeFileSync(path.join(engDir, "engines.json"), JSON.stringify(l)); return JSON.stringify(DB("cdcdcdcdcdcd")); };
expect("a bank Gemini helped to write is registered as drafted by it, any other is not", engs(["claude", "gemini"]) === '{"drafted":"gemini"}' && engs(["claude"]) === "{}" && JSON.stringify(DB("000000000000")) === "{}");
fs.rmSync(engDir, { recursive: true, force: true });
const KA = require("../tools/intake.js").keyAgrees;
expect("the field guide asks for the key as printed, a range included, and that form is understood", /exactly as printed/.test(require("../tools/intake.js").FIELD_GUIDE) && KA({ format: "numeric", answer: "1.73", printedKey: (require("../tools/intake.js").FIELD_GUIDE.match(/a range as "([^"]+)"/) || [])[1] }));
expect("a letter, a set of letters, a value in a printed range and a value rounded as printed agree with the key",
  KA({ format: "single", answer: "B", printedKey: "B" }) && KA({ format: "multi", answer: "CA", printedKey: "AC" }) && KA({ format: "numeric", answer: "1.62", printedKey: "1.61 to 1.63" }) &&
  KA({ format: "numeric", answer: "0.0186", printedKey: "0.019" }) && KA({ format: "numeric", answer: "7/6", printedKey: "1.17" }));
expect("a different letter, a value outside the range, an integer key that is only close, and a missing key do not",
  !KA({ format: "single", answer: "B", printedKey: "A" }) && !KA({ format: "numeric", answer: "1.64", printedKey: "1.61 to 1.63" }) &&
  !KA({ format: "numeric", answer: "35/6", printedKey: "6" }) && !KA({ format: "single", answer: "B" }) && !KA({ format: "multi", answer: "AB", printedKey: "ABC" }));
const kd = require("../tools/intake.js").keptDefs("import math\n\n\ndef q1():\n    return 'B'\n\n\ndef q3():\n    return 'A'\n\n\ndef q4():\n    return 'A'\n", new Set([1, 4]));
expect("the shipped verification script keeps only the kept questions' functions", /import math/.test(kd) && /def q1/.test(kd) && /def q4/.test(kd) && !/def q3/.test(kd), kd);
vw(["import json", "A = json.load(open('questions.json'))", "def q1():", "    return 'B'"]);
r = run("explain", id);
expect("verify_work.py may not read the worksheet", r.code === 1 && /may not read the worksheet/.test(r.out), r.out);
vw(["def q1():", "    return 'B'", "", "def q2():", "    return 'A'", "", "def q4():", "    return 'A'"]);
sheet([keep(1, { answer: "B", keyNote: "k", explanation: "e" }), keep(2, { explanation: "e" }), { n: 3, page: 2, decision: "repeat", note: "Same as Q2" }, keep(4, { topic: "alpha-t2", explanation: "e" })]);
r = run("explain", id);
expect("when every kept question is done, explain says to build", r.code === 0 && /All kept questions are explained/.test(r.out), r.out);
sheet([keep(1, { answer: "B", keyNote: "k", explanation: "P(A??B)=1?P(A)" }), keep(2, { explanation: "e" }), { n: 3, page: 2, decision: "repeat", note: "Same as Q2" }, keep(4, { topic: "alpha-t2", explanation: "e" })]);
r = run("explain", id);
expect("an explanation whose symbols were lost as '?' is not done, and says how to save", r.code === 1 && /2 of 3 kept/.test(r.out) && /explanation of Q1: write them again/.test(r.out) && /Next batch: Q1\s*$/m.test(r.out), r.out);
r = run("check", id);
expect("check also rejects lost symbols in an explanation", r.code === 1 && /explanation or notes were lost/.test(r.out), r.out);
sheet([keep(1, { answer: "B", keyNote: "k", explanation: "e" }), keep(2, { explanation: "e" }), { n: 3, page: 2, decision: "repeat", note: "Same as Q2" }, keep(4, { topic: "alpha-t2", explanation: "e" })]);
// build: the bank's two scripts are generated from the worksheet and verify_work.py, then run
w("pyq_bank_common.py", fs.readFileSync(path.join(__dirname, "..", "pyq_bank_common.py"), "utf8"));
w("tools/intake-sources.json", { schema: 1, sources: [] });
r = run("build", id);
expect("build needs a bank name", r.code === 2 && /--name must be/.test(r.out), r.out);
r = run("build", id, "--name", "made_up_quiz");
const built = (() => { try { return JSON.parse(fs.readFileSync(path.join(tmp, "seed", "alpha_made_up_quiz.json"), "utf8")); } catch (e) { return null; } })();
expect("build writes and runs both scripts, and the bank holds every kept question", r.code === 0 && built && built.count === 3 &&
  built.items.map(i => i.id).join() === "made-up-quiz-q001,made-up-quiz-q002,made-up-quiz-q004" && built.items[0].answer === "B" && /^e \(The printed key gives [A-D]; the working here does not agree with it\.\)$/.test(built.items[0].explanation), r.out);
expect("the generated verifier passes and says what it checked", /Verified 3 answers independently/.test(r.out), r.out);
const reg2 = JSON.parse(fs.readFileSync(path.join(tmp, "tools", "intake-sources", id + ".json"), "utf8"));
expect("build registers the source in a file of its own (no shared file for open PRs to conflict on)",
  reg2.outputs[0] === "seed/alpha_made_up_quiz.json" && reg2.sha256[0] === id + "0".repeat(52) &&
  JSON.parse(fs.readFileSync(path.join(tmp, "tools", "intake-sources.json"), "utf8")).sources.length === 0, JSON.stringify(reg2));
expect("scan sees sources registered in either place", (() => { const R = require(TOOL); return R.classify({ name: "x.pdf", sha256: id + "0".repeat(52), pages: 3, text: "", textChars: 0 }, R.loadRegister(), {}).decision === "skip"; })());
expect("build lists the files for the run's result and writes a PR description with the key differences",
  /files: \["made_up_quiz_bank.py","verify_made_up_quiz.py","seed\/alpha_made_up_quiz.json","tools\/intake-sources\/abcdef012345.json"\]/.test(r.out) &&
  /Q1 \(kept, answer B, key A\)/.test(fs.readFileSync(path.join(ws, "pr-body.md"), "utf8")) && /Q3 \(repeat\)/.test(fs.readFileSync(path.join(ws, "pr-body.md"), "utf8")), r.out);
r = spawnSync("python", ["-X", "utf8", "made_up_quiz_bank.py", "--check"], { cwd: tmp, encoding: "utf8" });
expect("the generated build script's --check agrees with what it wrote", r.status === 0, (r.stdout || "") + (r.stderr || ""));
fs.writeFileSync(path.join(tmp, "seed", "alpha_made_up_quiz.json"), JSON.stringify(Object.assign({}, built, { items: built.items.map((i, k) => k ? i : Object.assign({}, i, { answer: "D" })) })));
r = spawnSync("python", ["-X", "utf8", "verify_made_up_quiz.py"], { cwd: tmp, encoding: "utf8" });
expect("the generated verifier fails on a bank answer its function disagrees with", r.status !== 0 && /AssertionError/.test(r.stderr), (r.stdout || "") + (r.stderr || ""));
sheet([keep(1, { answer: "B", keyNote: "k", explanation: "e" }), keep(2, { explanation: "e", format: "multi", options: undefined, statements: ["s1", "s2", "s3", "s4"], printedKey: "A", answer: "A" }),
  { n: 3, page: 2, decision: "repeat", note: "Same as Q2" }, keep(4, { topic: "alpha-t2", explanation: "e" })]);
r = run("build", id, "--name", "made_up_quiz");
expect("a multiple-correct question needs a reason per statement before build", r.code === 2 && /explain is not finished: 1 kept/.test(r.out), r.out);
expect("the letters of a multiple-correct answer are read however they were saved",
  [["A", "C"], "A, C", "A;C", "A and C", "AC"].every(v => T.letterSet(v) === "AC") && T.letterSet("A or C") === "A or C" && T.letterSet(["x"])[0] === "x");
{
  const ow = JSON.parse(fs.readFileSync(path.join(ws, "questions.json"), "utf8")), q2 = ow.items.find(q => q.n === 2), was = JSON.stringify(ow); const reg = path.join(tmp, "tools", "intake-sources", id + ".json"), regWas = fs.readFileSync(reg, "utf8");
  Object.assign(q2, { answer: ["A"], printedKey: "A", whys: ["w1", "w2", "w3", "w4"] }); w("ws/" + id + "/questions.json", ow);
  const rb = run("build", id, "--name", "listed_quiz");
  expect("an answer saved as a list builds", rb.code === 0 && fs.existsSync(path.join(tmp, "listed_quiz_bank.py")), rb.out);
  for (const f of ["listed_quiz_bank.py", "verify_listed_quiz.py", "seed/alpha_listed_quiz.json"]) fs.rmSync(path.join(tmp, f), { force: true });
  fs.writeFileSync(path.join(ws, "questions.json"), was); fs.writeFileSync(reg, regWas);
}
// put on a learning worksheet: concepts keyed by name
const id3 = "fedcba987654";
w("ws/" + id3 + "/source.json", { schema: 1, id: id3, sha256: id3 + "2".repeat(52), file: "notes.pdf", pages: 9, kind: "learning", title: "Notes", imagePages: [] });
{
  const bl = path.join(tmp, "bl.json");
  fs.writeFileSync(bl, JSON.stringify({ items: [{ concept: "Widget counting", pages: [2], status: "covered", topic: "alpha-t1", lesson: "alphat1" }, { concept: "Gadget bounds", pages: [3], status: "missing", topic: "alpha-t2", note: "P(A ∩ B) ≤ P(A) is not shown (p. 3)" }] }));
  let rl = run("put", id3, bl);
  fs.writeFileSync(bl, JSON.stringify({ items: [{ concept: "Gadget bounds", status: "outside", note: "not on the syllabus" }] }));
  const rl2 = run("put", id3, bl);
  const cs = JSON.parse(fs.readFileSync(path.join(tmp, "ws", id3, "concepts.json"), "utf8"));
  expect("put merges a learning batch by concept name, and an update changes only that concept",
    rl.code === 0 && rl2.code === 0 && /Concepts: 2 /.test(rl2.out) && cs.items.length === 2 && cs.items[1].status === "outside" && cs.items[0].lesson === "alphat1", rl.out + rl2.out);
  fs.writeFileSync(bl, JSON.stringify({ items: [{ n: 3 }] }));
  rl = run("put", id3, bl);
  expect("a learning batch needs concept names", rl.code === 2 && /"concept"/.test(rl.out), rl.out);
}
// next and put: one batch at a time, saved from UTF-8 files rather than by editing the worksheet
const bf = (name, data) => { const f = path.join(tmp, name); fs.writeFileSync(f, typeof data === "string" ? data : JSON.stringify(data)); return f; };
r = run("put", id, bf("b1.json", { items: [{ n: 2, whys: ["w1", "w2 uses P(Aᶜ ∩ B) = 0.2", "w3", "w4"] }] }), "--verify", bf("b1.py", "from fractions import Fraction\n\ndef q2():\n    return 'A' if Fraction(1, 2) else '?'\n"));
const vw2 = fs.readFileSync(path.join(ws, "verify_work.py"), "utf8");
expect("put merges fields into an item and replaces its q<n>() in verify_work.py, adding the import once",
  r.code === 0 && /Saved 1 item\(s\) and 1 q<n>\(\)/.test(r.out) && /^from fractions import Fraction$/m.test(vw2) && (vw2.match(/^def q2\(/gm) || []).length === 1 && /Fraction\(1, 2\)/.test(vw2) && /^def q4\(/m.test(vw2), r.out + vw2);
expect("the merged worksheet keeps the symbols, and explain now passes", /P\(Aᶜ ∩ B\)/.test(fs.readFileSync(path.join(ws, "questions.json"), "utf8")) && run("explain", id).code === 0, run("explain", id).out);
r = run("put", id, bf("b1h.json", { items: [] }), "--verify", bf("b1h.py", "import math\n\ndef _twice(x):\n    y = x\n    y = y\n    return 2 * y\n\ndef q4():\n    return 'A' if _twice(1) == 2 else '?'\n"));
const vw3 = fs.readFileSync(path.join(ws, "verify_work.py"), "utf8");
expect("put adds a helper whole (a repeated line inside it survives) and puts imports together at the top",
  r.code === 0 && /    y = y\n/.test(vw3) && /^from fractions import Fraction\nimport math$/m.test(vw3) && vw3.indexOf("def _twice") < vw3.indexOf("def q2") && run("explain", id).code === 0, vw3);
r = run("put", id, bf("b2.json", { items: [{ n: 4, explanation: "1?P(A??B)" }] }));
expect("put refuses a batch whose symbols were lost, and writes nothing", r.code === 2 && /lost as '\?' in Q4/.test(r.out) && !/1\?P/.test(fs.readFileSync(path.join(ws, "questions.json"), "utf8")), r.out);
r = run("put", id, bf("b3.json", { items: [{ n: 4, keyNote: null }, { n: 3, note: "Same as Q2 (both ask for the variance)" }] }));
expect("put removes a field given as null and edits a non-kept entry", r.code === 0 && !("keyNote" in JSON.parse(fs.readFileSync(path.join(ws, "questions.json"), "utf8")).items[3]), r.out);
r = run("next", id);
expect("a finished worksheet whose questions match nothing in the app goes to code: the model is told there is nothing for it",
  r.code === 0 && /the watcher does the rest \(build\)/.test(r.out) && T.nearRepeats(id, T.loadSeed()).length === 0 && T.actor(id, T.loadSeed()).who === "code", r.out);
// a question that looks like one in a bank: the pair goes to the model, and its answer settles it
w("seed/zeta_bank.json", { items: [{ id: "zb-1", topic: "alpha-t1", stem: "A fair die is thrown twice; find the probability that the sum of the faces is seven", options: ["1/6", "1/12", "1/36", "5/36"] }] });
const dieQ = { n: 1, decision: "keep", topic: "alpha-t1", stem: "A fair die is thrown twice; find the probability that the sum of the faces is seven", options: ["1/6", "1/12", "1/36", "5/36"] };
const sheetNow = JSON.parse(fs.readFileSync(path.join(ws, "questions.json"), "utf8"));
fs.writeFileSync(path.join(ws, "questions.json"), JSON.stringify(Object.assign({}, sheetNow, { items: sheetNow.items.map(q => q.n === 1 ? Object.assign({}, q, dieQ) : q) })));
const nearQ = T.nearRepeats(id, T.loadSeed());
r = run("next", id);
expect("a kept question that looks like one already in the app goes to the model as a pair to judge, and only that one",
  nearQ.length === 1 && nearQ[0].n === 1 && nearQ[0].id === "zb-1" && /Q1 \(1\) A fair die/.test(r.out) && /zb-1: A fair die/.test(r.out) && T.actor(id, T.loadSeed()).task === "repeats", r.out);
run("put", id, bf("b4.json", { items: [{ n: 1, distinctFrom: "zb-1" }] }));
expect("judged distinct, it goes back to code", T.actor(id, T.loadSeed()).who === "code" && T.nearRepeats(id, T.loadSeed()).length === 0);
fs.writeFileSync(path.join(ws, "questions.json"), JSON.stringify(sheetNow));
fs.unlinkSync(path.join(tmp, "seed", "zeta_bank.json"));
const id2 = "0123456789ab";
w("ws/" + id2 + "/source.json", { schema: 1, id: id2, sha256: id2 + "1".repeat(52), file: "q2.pdf", pages: 4, kind: "questions", title: "Another", imagePages: [] });
w("ws/" + id2 + "/questions.json", { source: id2, covers: { from: 1, to: 40 }, items: [keep(1, { page: 2 }), keep(2, { page: [2, 3] })] });
r = run("next", id2);
expect("next mid-transcription says where to continue and shows only the last entry", r.code === 0 && /2 entries of Q1-Q40/.test(r.out) && /from Q3 \(38 still missing\), starting on page 3 of 4/.test(r.out) && (r.out.match(/"stem"/g) || []).length === 1, r.out);
expect("next names the page images the batch likely needs and says not to list the folder",
  /Page images: .*p003\.png to p004\.png .*Do not list the folder/.test(r.out) && /Topics used so far: alpha-t1 \(2\)/.test(r.out), r.out);
// a paper closed before its last page (GDC 2026, BHU 2019 and UP 2026 were): it stays open until its end has been looked at
const idE = "0e0e0e0e0e0e", sheetE = cov => w("ws/" + idE + "/questions.json", { source: idE, covers: cov, items: [keep(1), keep(2, { page: 14 })] });
w("ws/" + idE + "/source.json", { schema: 1, id: idE, sha256: idE + "e".repeat(52), file: "long.pdf", pages: 46, kind: "questions", title: "Long paper", imagePages: [] });
sheetE({ from: 1, to: 2 });
expect("a worksheet that ends 32 pages before the source does not pass check", /ends at Q2 on page 14 but the source has 46 pages/.test(run("check", idE).out));
r = run("next", idE);
expect("next sends the model to look at the pages after it, and it is not ready to build", /end on page 14 of 46/.test(r.out) && /p015\.png/.test(r.out) && T.actor(idE, T.loadSeed()).task === "transcribe", r.out);
run("put", idE, bf("e1.json", { covers: { from: 1, to: 2, endsOn: 14 }, items: [] }));
expect("once endsOn says no question follows, it passes", run("check", idE).code === 0);
expect("a stale endsOn (the last page moved on) does not count", T.endsEarly({ pages: 46 }, { covers: { from: 1, to: 3, endsOn: 14 }, items: [keep(3, { page: 20 })] }) !== null);
expect("rough-work pages at the end are normal (Q130 on page 37 of 40)", T.endsEarly({ pages: 40 }, { covers: { from: 1, to: 1 }, items: [keep(1, { page: 37 })] }) === null);
expect("a paper registered as partial goes back in the queue; banked stays out", ["partial", "banked"].map(status =>
  T.classify({ name: "Long.pdf", sha256: "e1", pages: 46, text: "", textChars: 9e4 }, [{ title: "Long", status, files: ["Long.pdf"], sha256: ["e1"], outputs: [] }], {}).why).map(y => /already in the app/.test(y)).join() === "false,true");
// the small views: topics, outline, pages, and next for a first batch and for learning material
r = run("topics", "gadget");
expect("topics prints only the matching ids, names and lessons", r.code === 0 && /^alpha-t2  Gadgets$/m.test(r.out) && !/alpha-t1/.test(r.out), r.out);
r = run("topics");
expect("topics alone lists every topic with its lesson", /alpha-t1  Widgets  \[lesson alphat1\]/.test(r.out) && /alpha-t2/.test(r.out), r.out);
w("seed/lesson_a1.json", { id: "alphat1", topicId: "alpha-t1", title: "Widgets", version: "1.0", objectives: ["Count widgets"], provenance: "First draft.",
  scenes: [{ id: "s0", kind: "summary", mins: 3, title: "Start", body: "x".repeat(500) }, { id: "s1", kind: "worked", mins: 5, title: "Counting widgets", body: "y" }] });
r = run("outline", "alpha-t1");
expect("outline shows a lesson's head and one line per scene, not the scenes' text", r.code === 0 && /lesson_a1\.json: alphat1 \(topic alpha-t1, version 1\.0/.test(r.out) && /s1  worked  5  Counting widgets/.test(r.out) && !/xxxx/.test(r.out), r.out);
r = run("outline", "alphat1", "s0", "objectives");
expect("outline with a scene id or field prints just those in full", /scene s0:/.test(r.out) && /xxxx/.test(r.out) && /Count widgets/.test(r.out) && !/Counting widgets/.test(r.out), r.out);
expect("outline names a missing lesson", run("outline", "nope").code === 2);
const id4 = "abcabcabcabc";
w("ws/" + id4 + "/source.json", { schema: 1, id: id4, sha256: id4 + "4".repeat(52), file: "book.pdf", pages: 5, kind: "learning", title: "Book", imagePages: [4], rendered: [4] });
w("ws/" + id4 + "/concepts.json", { source: id4, items: [] });
w("ws/" + id4 + "/pages/p001.txt", "                         Chapter 1        \n\n\n\n\n        The   widget    count   is    n.   \n");
w("ws/" + id4 + "/pages/p004.png", "png");
r = run("pages", id4, "1-5");
expect("pages prints compact text and names the pages to read as images", r.code === 0 && /=== page 1\nChapter 1\n\nThe  widget  count  is  n\./.test(r.out) && /=== page 4: read the image .*p004\.png/.test(r.out), r.out);
r = run("next", id4);
expect("next on new learning material sends the run to skim, not to read every page", r.code === 0 && /pages accounted for: 0 of 5/.test(r.out) && /skim abcabcabcabc \(digests of the pages from 1 on/.test(r.out) && /map <word/.test(r.out), r.out);
r = run("put", id4, bf("l1.json", { read: [1, 2, 99], items: [{ concept: "Widget counting", pages: [3], status: "covered", topic: "alpha-t9", lesson: "alphat1" }] }));
expect("put records pages read with nothing to record, and warns at once about a wrong topic id with the near ones",
  r.code === 0 && /topic 'alpha-t9' is not a topic id; near: alpha-t1 \(Widgets\), alpha-t2/.test(r.out) && /pages accounted for: 3 of 5/.test(r.out) && /pages from 4 on/.test(r.out), r.out);
// skim: digests, image pages named, contents and repeated pages accounted for by rule
const para = "The widget count of a batch is the number of widgets made in one shift at the plant floor today";
expect("a digest keeps headings, definition lines and each paragraph's first line, and drops formula debris",
  JSON.stringify(T.digestPage("3.2 Widget variance\n\nDefinition 3.1 The variance of widgets is the spread\nmore words that follow the definition here\n\n  2   0\n  x = y\n\n" + para + "\nsecond line of it\n")) ===
  JSON.stringify(["3.2 Widget variance", "Definition 3.1 The variance of widgets is the spread", para.slice(0, 110)]));
expect("a contents page and a dotted table of contents are front matter; a text page is not",
  T.matterPage("Contents\n1 Widgets 3\n2 Gadgets 9") && T.matterPage(Array.from({ length: 8 }, (_, k) => "Chapter " + k + " Something ........ " + (k * 7 + 1)).join("\n")) && !T.matterPage(para));
const id6 = "aaaabbbbcccc", id7 = "ccccddddeeee", body = Array.from({ length: 40 }, (_, k) => "widget term" + k + "x sprocket").join(" ");
w("ws/" + id6 + "/source.json", { schema: 1, id: id6, sha256: id6 + "6".repeat(52), file: "old.pdf", pages: 1, kind: "learning", title: "Old", rendered: [] });
w("ws/" + id6 + "/concepts.json", { source: id6, items: [] });
w("ws/" + id6 + "/pages/p001.txt", body);
const later = Date.now() / 1000 + 60;
w("ws/" + id7 + "/source.json", { schema: 1, id: id7, sha256: id7 + "7".repeat(52), file: "new.pdf", pages: 4, kind: "learning", title: "New", rendered: [3] });
fs.utimesSync(path.join(tmp, "ws", id7, "source.json"), later, later);
w("ws/" + id7 + "/concepts.json", { source: id7, items: [] });
w("ws/" + id7 + "/pages/p001.txt", "Contents\n1  Widgets  ....  3\n2  Gadgets  ....  9\n" + "x".repeat(200));
w("ws/" + id7 + "/pages/p002.txt", "Chapter 2 Gadgets\n\n" + para + "\nand so on for the rest of this paragraph " + "z".repeat(150));
w("ws/" + id7 + "/pages/p004.txt", body);
expect("a copy of a page nobody has read yet is not accounted for", JSON.stringify(T.pageFlags(id7)) === JSON.stringify({ 1: "contents, index or references" }), JSON.stringify(T.pageFlags(id7)));
w("ws/" + id6 + "/concepts.json", { source: id6, read: [1], items: [] });
expect("pageFlags accounts for contents and for a page repeated from a page already read, never for an image page",
  JSON.stringify(T.pageFlags(id7)) === JSON.stringify({ 1: "contents, index or references", 4: "repeats " + id6 + " p1" }), JSON.stringify(T.pageFlags(id7)));
expect("teaching pages are never front matter: a data table, a chapter opening under a copyright header, prose starting with 'Index'",
  !T.matterPage(Array.from({ length: 10 }, (_, k) => "Grilled chicken sandwich number " + k + "   306 g   " + (400 + k)).join("\n")) &&
  !T.matterPage("Copyright 2010 The Authors      Do Not Distribute\n\nChapter 27\nNonparametric Bayesian Methods\n" + para) && !T.matterPage("Index numbers measure change\n" + para));
expect("the digest is followed by the page's technical words it does not show, from the lessons' own vocabulary",
  JSON.stringify(T.alsoOnPage("Chapter 9 Other\n\n" + para + "\nwe go on counting here", ["Chapter 9 Other"])) === JSON.stringify(["count", "counting", "widgets"]), JSON.stringify(T.alsoOnPage("Chapter 9 Other\n\n" + para + "\nwe go on counting here", ["Chapter 9 Other"])));
r = run("skim", id7);
expect("skim starts at the first page needing a look, prints digests, names image pages, and marks rule pages",
  r.code === 0 && /^Digest of pages 2-4 of 4/.test(r.out) && /--- p2\nChapter 2 Gadgets\nThe widget count/.test(r.out) && /--- p3: no text layer; read the image .*p003\.png/.test(r.out) && /--- p4: repeats aaaabbbbcccc p1 \(accounted for/.test(r.out) && /end of the document/.test(r.out), r.out);
r = run("skim", id7, "2-4", "--budget", "50");
expect("skim stops at its budget and says where to continue", /^Digest of pages 2-2 of 4/.test(r.out) && /Next unskimmed page: 3/.test(r.out), r.out);
r = run("next", id7);
expect("next counts the rule pages as accounted for", /pages accounted for: 2 of 4 \(2 by rule/.test(r.out) && /pages from 2 on/.test(r.out), r.out);
r = run("map", "widget");
expect("map prints the matching lessons with their scene titles, one line each", r.code === 0 && /^alphat1 \[alpha-t1\] Widgets\n  scenes: Start; Counting widgets$/m.test(r.out), r.out);
expect("map needs a word", run("map").code === 2);
// finish: a learning document that changes no lesson is registered as assessed, with a result and no verify script
r = run("finish", id7);
expect("finish refuses a worksheet that does not pass check", r.code === 2 && /does not pass check/.test(r.out), r.out);
w("ws/" + id7 + "/concepts.json", { source: id7, read: [1, 2, 3, 4], items: [{ concept: "Widget counting", pages: [2], status: "partial", topic: "alpha-t1", lesson: "alphat1", note: "no worked example (p2)" }] });
r = run("finish", id7);
expect("finish refuses when a concept is partial or missing: that needs a lesson edit", r.code === 2 && /partial or missing/.test(r.out), r.out);
w("ws/" + id7 + "/concepts.json", { source: id7, read: [1, 2, 3, 4], items: [{ concept: "Widget counting", pages: [2], status: "covered", topic: "alpha-t1", lesson: "alphat1" }, { concept: "Flanges", pages: [3], status: "outside", note: "engineering, not statistics" }] });
w("ws/" + id7 + "/concepts.json", { source: id7, read: [2], items: [{ concept: "Widget counting", pages: [2], status: "covered", topic: "alpha-t1", lesson: "alphat1" }] });
r = run("finish", id7);
expect("finish refuses while a page is still unread (page 3 is an image nobody opened)", r.code === 2 && /Not every page is accounted for/.test(r.out), r.out);
w("ws/" + id7 + "/concepts.json", { source: id7, read: [1, 2, 3, 4], items: [{ concept: "Widget counting", pages: [2], status: "covered", topic: "alpha-t1", lesson: "alphat1" }, { concept: "Flanges", pages: [3], status: "outside", note: "engineering, not statistics" }] });
const resFile = path.join(tmp, "result.json");
r = spawnSync(process.execPath, [TOOL, "finish", id7], { env: Object.assign({}, process.env, { INTAKE_RESULT: resFile }), encoding: "utf8" });
const reg7 = (() => { try { return JSON.parse(fs.readFileSync(path.join(tmp, "tools", "intake-sources", id7 + ".json"), "utf8")); } catch (e) { return null; } })();
const fres = (() => { try { return JSON.parse(fs.readFileSync(resFile, "utf8")); } catch (e) { return null; } })();
expect("finish registers the source as assessed in the standard shape", r.status === 0 && reg7 && reg7.status === "assessed" && reg7.kind === "learning" && reg7.sha256[0] === id7 + "7".repeat(52) && reg7.files[0] === "new.pdf" && reg7.outputs.length === 0, (r.stdout || "") + (r.stderr || ""));
expect("finish writes a ready result listing only the register file, with no verify script",
  fres && fres.status === "ready" && fres.verify === undefined && JSON.stringify(fres.files) === JSON.stringify(["tools/intake-sources/" + id7 + ".json"]) && /1 concepts covered, 1 outside/.test(fres.body), JSON.stringify(fres));
r = run("next", id7);
expect("next on a finished learning worksheet with nothing partial tells the model the watcher finishes it", /the watcher does the rest \(finish\)/.test(r.out), r.out);
r = run("state", id7, "--json");
const st7 = JSON.parse(r.out);
expect("state says code finishes a learning source with nothing partial or missing", st7.who === "code" && st7.task === "finish" && st7.done === 4 && st7.total === 4, r.out);
// finish straight into the bundle, as the watcher runs it
const bdir = path.join(tmp, "bundle");
T.finish(id7, T.loadSeed(), bdir);
const held7 = JSON.parse(fs.readFileSync(path.join(bdir, id7 + ".json"), "utf8"));
expect("the watcher's finish puts the entry in the bundle with its PR text, and writes nothing in the repository",
  held7.status === "assessed" && /1 concepts covered/.test(held7.bundle.body) && !fs.existsSync(path.join(tmp, "tools", "intake-sources", id7 + ".json.tmp")), JSON.stringify(held7));
w("ws/" + id7 + "/concepts.json", { source: id7, read: [1, 2], items: [{ concept: "Widget counting", pages: [2], status: "covered", topic: "alpha-t1", lesson: "alphat1" }] });
const st7b = T.actor(id7, T.loadSeed());
expect("state says the model skims while pages remain, with what is left to print", st7b.who === "model" && st7b.task === "skim" && st7b.remaining >= 4000 && st7b.done === 3, JSON.stringify(st7b));
w("ws/" + id7 + "/concepts.json", { source: id7, read: [1, 2, 3, 4], items: [{ concept: "Widget counting", pages: [2], status: "missing", topic: "alpha-t1", note: "no worked example (p2)" }] });
expect("state gives a gap to the model as a lesson edit", T.actor(id7, T.loadSeed()).task === "edit-lessons");
expect("a bank name comes from the title, and never one already taken",
  T.bankName("JAM 2024 — Probability (set 2)", "abcdef123456") === "jam_2024_probability_set_2" && T.bankName("12", "abcdef123456") === "source_abcdef");
expect("two papers whose long titles start alike get different names",
  T.bankName("UGC NET Physical Education Paper II, September 2013", "96c47e08f105") !== T.bankName("UGC NET Physical Education Paper III, September 2013", "9eaf93679199"));
expect("a document waiting in the bundle is skipped by the planner",
  T.classify({ name: "x.pdf", sha256: "9".repeat(64), pages: 3, text: "", textChars: 900, bundled: true }, [], {}).decision === "skip");
const id5 = "def0def0def0";
w("ws/" + id5 + "/source.json", { schema: 1, id: id5, sha256: id5 + "5".repeat(52), file: "q5.pdf", pages: 30, kind: "questions", title: "Fresh", imagePages: [] });
w("ws/" + id5 + "/questions.json", { source: id5, covers: { from: 1, to: null }, items: [] });
r = run("next", id5);
expect("next on an empty worksheet prints the field reference and the topics command, so the docs need not be read",
  /Batch file shape/.test(r.out) && /printedKey/.test(r.out) && /topics <word>/.test(r.out) && /Do not read seed\/catalog\.json/.test(r.out), r.out);
expect("numeric answers compare as numbers, multi answers as sets",
  T.sameAnswer({ format: "numeric", answer: "1/4" }, "0.25") && T.sameAnswer({ format: "multi", answer: "AC" }, "CA") && T.sameAnswer({ format: "multi", answer: "AC" }, "A,C") && T.sameAnswer({ format: "multi", answer: "AC" }, "['C', 'A']") && !T.sameAnswer({ format: "multi", answer: "AC" }, "A,B") && !T.sameAnswer({ format: "single", answer: "A" }, "a"));

// found in Gemini's review, 25 Dec 2026
expect("a function that only states its answer is found; one that computes is not", JSON.stringify(T.statedOnly("import math\n\ndef q1():\n    return \"B\"\n\ndef q2():\n    # by definition\n    return 'AC'  # known\n\ndef q3():\n    x = 2\n    return 'A' if x == 2 else 'B'\n\ndef q4():\n    \"\"\"doc\"\"\"\n    return 3/4\n\ndef q5():\n    return math.comb(5, 2)\n\ndef q6(): return 'D'\n")) === "[1,2,4,6]");
{ const sh = { items: [{ n: 1, decision: "keep", format: "numeric", answer: "3", explanation: "x", check: "y" }, { n: 2, decision: "keep", format: "single", answer: "A", explanation: "x" }] };
  expect("a numeric answer may not simply be stated; a definition may", T.explainStatus(sh, "def q1():\n    return 3\n\ndef q2():\n    return 'A'\n", 30).problems.length === 1 && !T.explainStatus(sh, "def q1():\n    return 1 + 2\n\ndef q2():\n    return 'A'\n", 30).problems.length); }
expect("an answer that differs from the printed key is said so in the explanation, once", /printed key gives C/.test(T.withKeyNote({ format: "single", answer: "B", printedKey: "C", keyNote: "n", explanation: "So B." })) &&
  T.withKeyNote({ format: "single", answer: "B", printedKey: "B", explanation: "So B." }) === "So B." && T.withKeyNote({ format: "single", answer: "B", printedKey: "C", keyNote: "n", explanation: "The printed key says C, but B." }) === "The printed key says C, but B.");
{ const q = { format: "single", stem: "Which is correct?", statements: ["1. One.", "Two."], options: ["1 only", "2 only", "Both 1 and 2", "Neither 1 nor 2"] }, w = o => T.stemWithList({ ...q, ...o });
  expect("numbered statements of a single-choice question reach the bank in its stem, once, and lettered when the options say so", w() === "Which is correct?\n1. One.\n2. Two." && w({ stem: "Which? 1. One. 2. Two." }) === "Which? 1. One. 2. Two." &&
    w({ statements: undefined, items: ["x", "y"], options: ["A only", "B only", "A and B only", "none"] }) === "Which is correct?\nA. x\nB. y" && w({ format: "multi" }) === q.stem && w({ statements: undefined }) === q.stem); }
fs.rmSync(tmp, { recursive: true, force: true });
console.log((total - failed) + "/" + total + " intake checks passed");
process.exit(failed ? 1 : 0);
