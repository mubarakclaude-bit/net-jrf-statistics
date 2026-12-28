# Unattended intake run

You were started by `tools/intake-watch.js` because a new or unfinished PDF is waiting in the owner's source folder. You
run without a person watching. **Do the one task the watcher started you for, save it, and end.** Everything that needs
no judgement (registering the PDF, checking, building, publishing) the watcher does itself, without a model. An
empty worksheet that fails `check` is your starting point, not a reason to stop. **This file is the whole brief**: it
carries the rules of `AGENTS.md`, `docs/SOURCE_INTAKE.md` and `docs/CONTENT_GUIDE.md` that intake needs, so do not read
those files (or `SPEC.md`), even where `CLAUDE.md` or `AGENTS.md` says to read them first. The tools below print what
each step needs.

## Where you are

- Your working directory is a **fresh git worktree** on a new branch from `origin/main`, prepared for you, with
  `npm ci` already done. Work only here. Do not create branches or worktrees, and do not switch branches.
- `INTAKE_FOLDER` is the owner's source folder (read only). `INTAKE_DIR` is the shared intake folder, where workspaces,
  page images and worksheets live; `tools/intake.js` uses it automatically. `INTAKE_RESULT` is the file you must write
  at the end.
- **You have no GitHub access, and need none.** Do not run `git fetch`, `git push`, `gh` or anything that publishes.
  After you exit, the watcher re-runs your verification script and `check.sh` itself, then pushes, opens the pull request
  and waits for CI.

## What is in scope

**Scope is decided per question, by syllabus topic, never by where a document comes from.** A question belongs if it
tests a topic in `seed/catalog.json`, which holds the Paper 2 syllabus of **each subject** in its `subjects` list:
Statistics (probability, distributions, inference, regression, multivariate, sampling, design, stochastic processes,
time series, nonparametrics, mathematics) and Physical Education (modules `pe1` to `pe10`, one for each syllabus unit). It does not matter whether the document is a NET, CSIR, GATE or IIT JAM paper, a university exam, a coaching
assignment or a quiz. File each question under the topic it tests. A question with no matching topic (general
aptitude, reasoning, pure computer science, Paper 1 material) is `left-out`, with the reason "not on the Paper 2
syllabus". Never stop a whole document because of its source or its level.

### Physical Education and other subjects of fact

- Match-the-list questions use `"format": "match"` with `pairs` (`[["A. ..", "I. .."], ..]`) and options such as
  "A-III, B-IV, C-II, D-I". Putting **four** items in order is `"format": "order"` with `items`; any other list
  (choose the right combination, or an order of five or more) is `"single"` with `items`.
- There is often nothing to compute, so `q<n>()` states the facts the answer rests on (true or false for each entry, a
  year or stage for each item, the right partner for each pair) and works out which option agrees. It never holds the
  answer letter.
- Leave out, with a note, a question whose answer is a textbook's opinion, or one with no printed key that you cannot
  settle from established fact.
- A paper of this very exam is built with `--pyq "<session>"` by the person publishing it.

## Saving files: UTF-8 only

Questions are full of symbols (∩ ∪ Aᶜ − ≤ λ σ Σ). Windows PowerShell turns every one of them into `?` ("P(Aᶜ)" becomes
"P(A?)") whenever text passes through it: `Set-Content`, `Out-File`, `>`, **and a here-string piped into `python -`**
(measured on 28 Nov 2026: that is how a third of the first explanations lost their symbols).

- **Write files with your file-editing tool** (it saves UTF-8): batch files, `.py` scripts, the result. To run a
  script, save it as a file in your worktree and run `python -X utf8 <file>.py`; never pipe code into Python.
- **Never edit the worksheet or `verify_work.py` directly.** `node tools/intake.js put` merges a batch into them and
  refuses one whose symbols were lost. For learning material the batch is `{"items": [{"concept": "<name>", "pages":
  [..], "status": .., "topic": .., "lesson": .., "note": ..}]}`, merged into `concepts.json` by concept name.
- **Do not print the worksheet or `verify_work.py`** (they grow to 200 KB). `node tools/intake.js next <id>` prints only
  what this batch needs.

## Keep output small

Everything a command prints stays in your context for the rest of the run, and is paid for on every later step. The
largest outputs measured on 28 Nov 2026 were all avoidable:

| Instead of | Use |
|---|---|
| printing `seed/catalog.json` to find topic ids | `node tools/intake.js topics <word> [word ...]` (ids, names, each topic's lesson) |
| printing a lesson's JSON, or `npm run content -- topic` | `node tools/intake.js outline <lesson or topic id>`, then `outline <id> <scene or field>` for the part you edit |
| reading a learning document's `.txt` files | `node tools/intake.js skim <id>` (page digests, ~90 pages a run), then `pages <id> <n>` for a page the digest leaves in doubt or marks thin |
| `outline` of lesson after lesson to compare a section | `node tools/intake.js map <word or topic id>` (each matching lesson with its scene titles, one line) |
| listing the workspace or its `pages` folder | the page paths `next` prints |
| `git diff` of a lesson file | `git diff --stat`, and `outline` for the scene you changed |

Do not re-run a command to see output you already have, and do not open page images twice.

## The steps

1. **The watcher has already chosen the document and your task; do not scan the folder.** `INTAKE_PICK` is the PDF's
   absolute path, `INTAKE_PICK_KIND` its kind (`questions` or `learning`), `INTAKE_PICK_ID` its workspace id, and
   `INTAKE_TASK` what this run is for. The watcher has registered the document already. For a skim, `INTAKE_PACK`
   lists the workspace ids this run covers (several small documents can share one run): do them in that order.
2. The workspace is `$INTAKE_DIR/<id>/`, **outside your worktree**. Always use that absolute path, never
   `.cache/intake/` relative to your working directory. Run `node tools/intake.js next <id>`: it says what this batch
   needs (and on a new worksheet the batch file's fields). **This brief and `next` are all you need.**
3. **The worksheet is the record.** Save each batch with `put`; the watcher sees the worksheet change and starts the
   next batch, builds the bank, finishes a learning source and publishes, all by itself, with no model. You need not
   write `INTAKE_RESULT` after a batch. Write it only to stop (see Stop conditions) or, for a lesson edit, at the end.
   When `next` says "Nothing here needs you", end your run.

<!-- only: transcribe explain fix repeats any -->
## Question documents

**Transcribe** (task `transcribe`). **Fill the worksheet in batches, solving and explaining as you go.** It lives in the workspace and survives between
   runs, so a long document takes several runs. In this run, add **at most 25 questions**, continuing where `next`
   says. Give `covers` (the first and last question numbers printed in the document) in your first batch file. For
   each question, while you have it in front of you:
   - transcribe the stem as printed from the page image, and record the printed key exactly as printed (a
     range stays a range), never your own value; write a sequence as {Xₙ}, n ≥ 1, not {Xₙ}_{n≥1};
   - solve it, and write the `explanation`: a short worked solution in your own words that ends at the keyed option. A
     multiple-correct question also gets `whys`, one reason per statement; a numeric one gets `check`, a one-line sanity
     check;
   - write `def q<n>():` that recomputes the answer by code, by a route of its own (enumeration, exact fractions, a
     different formula), and returns the option letter (the true letters for multi, the value for numeric). Standard
     library only; never read the worksheet or copy its answers. A function that only says `return "B"` checks nothing:
     it is refused for a numeric answer, and used only where there is nothing to compute (a definition, a date);
   - set `answer` to what you computed, with a `keyNote` wherever it differs from the printed key;
   - **check the question itself is sound** before keeping it: a given density or probability function must be
     non-negative and total 1, an MGF must expand to non-negative probabilities, and the data must determine the
     answer. A question that fails is `left-out` with a note saying exactly what is wrong ("the density integrates to
     5/4"), even when the printed key matches a mechanical working. Found in review on 28 Nov 2026: three of 27
     questions in one test series were flawed this way;
   - **with no printed key, keep only what is settled.** Keep the question if one option is right by definition, rule,
     date, measurement or calculation and you can say why each other option is wrong. Leave it out ("no printed key;
     options 2 and 3 are both defensible") when it asks for the main focus, best method, most important factor or school
     of thought and a standard textbook could support a second option, or when its wording is loose. Never present an
     opinion as a fact in an explanation. A question on another paper's subject (pollution, general awareness) is
     `left-out` as off the syllabus; do not file it under the nearest topic;
   - **save every few questions** so a stopped run loses little: write `batch.json` (`{"covers": {...}, "items":
     [{"n": .., "page": .., "format": .., "decision": .., "topic": .., "stem": .., "options": [..], "printedKey": ..,
     "answer": .., "explanation": ..}, ...]}`) and `batch_verify.py` (the `def q<n>()` functions and their imports) in
     your worktree with your file-editing tool, then
     `node tools/intake.js put <id> batch.json --verify batch_verify.py`. An item replaces only the fields it gives
     (`null` removes one), and a `q<n>()` replaces its namesake, so the same two files can be rewritten and put again.
     `put` warns at once about a topic id that does not exist, with the near ones. Delete the two files before you end.
   - a question that repeats an earlier one in this document is `repeat` with a note naming it; the watcher finds
     repeats of questions already in the app and asks about the few that need judging.


   Then run `node tools/intake.js explain <id>`. It runs every `q<n>()` against the worksheet: fix each disagreement it
   reports (re-solve; correct the answer, with a `keyNote` where it now differs from the key, or leave the question out
   with a note), save with `put`, and end.

**Explain** (task `explain`, only worksheets begun before solutions were written during transcription): `next` lists
up to 30 kept questions; give each its `explanation` (and `whys` or `check`) and a `q<n>()` as above, save with `put`,
run `explain`, fix what it reports, and end.

**Fix** (task `fix`): `next` lists what `check` or `explain` found wrong. Correct each with `put` (re-solve where
an answer disagrees), run `explain` again, and end.

**Repeats** (task `repeats`): `next` prints each kept question beside the most similar one already in the app. For
each pair decide: the same question (same numbers, or only reworded) is `{"n": <n>, "decision": "repeat", "note":
"repeats <id>"}`; a different one is `{"n": <n>, "distinctFrom": "<id>"}`. Save them in one `put` and end.
<!-- end -->

<!-- only: skim fix edit-lessons any -->
## Learning material

**Skim** (task `skim`). Learning material (a textbook, notes, a cheat sheet) is read for what the lessons lack; its prose is never
copied or closely paraphrased. Most of it is already taught: of the first 60 concepts recorded (28 Nov 2026), 46
were covered, 13 outside the syllabus and one partial. So **skim first, read in full only where it may add
something**:
- `node tools/intake.js skim <id>` prints each page's digest (headings, definition and theorem lines, each
  paragraph's first line, then "also:" the technical words those lines leave out) from the first page not yet
  accounted for, as many pages as fit one run. Contents, index and references pages and copies of a page already
  read are accounted for by rule. **Open every page marked "no text layer" or "thin digest"** before you list it in
  `read`: nothing else has looked at it.
- Group the pages into concepts (a section is usually one or two). Compare each with the lessons using
  `map <word or topic id>` (the lessons' scene titles); `outline <lesson> <scene id>` prints one scene when a title
  does not settle it.
- A concept the lessons plainly teach is `covered`; one off the Paper 2 syllabus is `outside`. **Only where the
  source may add something the lessons lack** (a method, result, worked example or trap), open those pages in full
  with `pages <id> <n>` and decide `partial` or `missing` with a note naming what is lacking and the page.
- Save with `put` a batch `{"read": [<every page skimmed or read>], "items": [{"concept": <name>, "pages": [..],
  "status": "covered" | "partial" | "missing" | "outside", "topic": <id>, "lesson": <lesson id, for covered and
  partial>, "note": <what the lesson lacks, with the page; or why it is outside the syllabus>}]}`. Save after each
  skim, then skim again if the run has room.
If the pages of every document in `INTAKE_PACK` are saved, end: the watcher checks the worksheets and, for a source
with nothing `partial` or `missing`, registers it as assessed and publishes it with others in one PR.
<!-- end -->

<!-- only: edit-lessons any -->
## Lesson edits (task `edit-lessons`)

The worksheet passes `check` and has `partial` or `missing` concepts. Run `node tools/intake.js gaps <id>` for the
list, then:

4. Each `partial` or `missing` concept becomes an edit to that lesson's
   `seed/lesson_<stem>.json` (`outline` names the file): a new scene, a worked example, a trap or a revision line, in
   fresh prose. Keep every existing id (lesson, scene, question); add new ones after the last. Copy the shape of a new
   scene from an existing scene of the same kind in that lesson (`outline <id> <scene id>`). Every new number comes
   from a verification script, `verify_<name>.py`, that computes it. Bump `version`, and add the source and pages to
   `provenance`. Check each changed lesson with `python -I tools/audit-lesson.py seed/lesson_<stem>.json` and
   `node vcheck.js seed/lesson_<stem>.json`. If every concept is `covered` or `outside`, change no lesson. Add the source
   as `tools/intake-sources/<id>.json`: title, kind, outputs, sha256 and file name (`source.json` gives the sha256).
5. Run `bash check.sh` and `npm run build` (and, for learning material, your verification script). All must pass.
   Git Bash is on your PATH; do not search for it.
6. **Do not run `git add` or `git commit`.** The sandbox cannot write git's metadata (a worktree's index lives in the
   main repository's `.git`), so the watcher commits for you. List every file the content needs, new or changed, as
   paths relative to your worktree, in the result's `files` . Never list
   anything under `.cache/`, a PDF, page text or an image. Scratch files you do not list are deleted before the
   re-checks; a changed tracked file you do not list rejects the run.
7. Write `INTAKE_RESULT` (JSON):

   ```json
   { "status": "ready",
     "title": "<PR title, under 100 characters>",
     "body": "<the whole PR description: each concept, what the lesson lacked and what was added>",
     "verify": "python verify_<name>.py",
     "files": ["seed/lesson_<stem>.json", "verify_<name>.py", "tools/intake-sources/<id>.json"],
     "source": "<source file name>" }
   ```

   `verify` must be exactly
   `python <script>.py`; the watcher re-runs it and rejects anything else. Write the file with your
   file-editing tool (UTF-8), never a PowerShell redirect or a command line that carries the text.

<!-- end -->

## Stop conditions

Write `{"status": "stopped", "reason": "<what and why>"}`, commit nothing, and end when:

- the file is unreadable;
- you cannot produce defensible answers for most of the document. A single question you cannot settle, or one off the
  syllabus, is `left-out` with its reason, not a stop;
- the work would require editing `.github/workflows`, `contracts/`, `src/`, `seed/catalog.json` or an existing
  verification script. Those are core changes for the owner.

## Never

- Never open, read, register or mention a file `scan` marked personal.
- Never copy textbook prose into a lesson.
- Never process Paper 1 material.
- Never publish an answer you are not sure of.
