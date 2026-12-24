# Source intake: the flow, node by node

A PDF dropped into the owner's folder becomes either questions in a bank or improvements to lessons. This page shows
every step of that flow and the link between steps. For each step it says who does it: **code**, at no token cost, or
**the model** (Claude or GPT), which is used only where a judgement cannot be avoided. How to run it is in
[`SOURCE_INTAKE.md`](SOURCE_INTAKE.md); the code is `tools/intake-watch.js` (the loop), `tools/intake-flow.js` (who
acts next), `tools/intake.js` (workspaces and worksheets) and `tools/intake-publish.js` (git and GitHub).

## The principle

The worksheet in `.cache/intake/<id>/` is the state of a document. After every step, code reads that state
(`intake.js state <id>`) and decides who acts next. The model is started only for a named task that needs judgement,
and the watcher passes it only the part of the brief for that task. Code does everything else, before and after the
model, including the steps that once cost a whole model run each: checking, building, registering, publishing.

```mermaid
flowchart TD
  A[PDF lands in the folder] --> B[settle: size and mtime steady]
  B --> C[plan: hash, register, personal, duplicate, kind, rank]
  C -->|personal / duplicate / known| X[skipped, never read]
  C --> D[register: page text, page images, page sketches]
  D --> E{state: who acts next?}
  E -->|code: finish| F[register as assessed, into the bundle]
  E -->|code: build| G[build bank + verify script]
  E -->|model: skim / transcribe / explain / fix / repeats / edit-lessons| M[one model run, brief cut to the task]
  M -->|worksheet changed| E
  M -->|no change twice| P[set aside, note to owner]
  G --> V[re-run verify + check.sh]
  F --> BU[bundle: many sources, one PR]
  BU --> V
  V --> PR[push, open PR]
  PR --> CI[GitHub CI: validate, browser, acceptance]
  CI --> R[reconcile: read checks, note red]
  R --> H{merge}
  H -->|lessons, questions| O[owner or lead reviews and merges]
  H -->|register entries only, if mergeRegisterOnly| AM[merged by code on its exact commit]
  H -->|a new bank whose answers all agree with the printed key, if mergeKeyAgreed| AM
  O --> DEP[Vercel deploys main]
  AM --> DEP
```

## Every node

| # | Node | Who | What it does | Measured cost or saving |
|---|---|---|---|---|
| 1 | Settle | code | waits until a PDF's size and mtime hold steady | none |
| 2 | Plan | code | hashes (cached), skips what is in the register, personal, unreadable or duplicate; guesses the kind from name and first pages; smallest first | 8 s a plan before the hash cache, under 1 s after |
| 3 | Register | code | `add`: every page's text in one call, images of pages that need them from up to four processes, a sketch of each page for finding copies | a 24-page paper 98 s before, 27 s after (25 Dec 2026); done by the watcher before any model run, and while the model is capped or paused |
| 4 | State | code | `intake.js state`: from the worksheet, who acts next and on what; cached per workspace and commit | 0.5 s for the queue of ten; 32 ms for twenty cached |
| 5 | Skim | **model** | learning material: read page digests, record concepts as covered, partial, missing or outside; open a page in full only where it may add to a lesson | digests 402 KB against 1,069 KB of page text over ten books; small documents share one run (80 KB budget) |
| 5a | Pages by rule | code | contents, index and references pages, and 90 % copies of a page already read, need no reading | 6 of 1,092 pages; a looser rule caught 4 teaching pages and was rejected |
| 6 | Transcribe | **model** | question documents: read each question from its page image, solve it, explain it, write a `q<n>()` that recomputes the answer | the reading and solving is the judgement; at most 25 a run |
| 7 | Explain / Fix | **model** | worksheets begun before solutions were written as they went; anything `check` or `explain` rejects | only the listed questions are shown |
| 8 | Check + explain | code | every question accounted for, topic ids real, symbols intact; every `q<n>()` run against its answer | — |
| 9 | Repeats | code, then **model** | compares each kept question with the banks (IDF-weighted word overlap); only pairs scoring 0.5 or more go to the model, as pairs | 7 of 357 kept questions needed a look; the other 350 were settled by code |
| 10 | Build | code | `autobuild`: bank script and verify script from the worksheet, run both, register the source, write the PR text | the finishing runs this replaces cost 72k to 208k tokens each |
| 11 | Finish | code | a learning source with nothing partial or missing: register it as assessed, straight into the bundle, PDF to Done | no worktree, no model |
| 12 | Lesson edits | **model** | a partial or missing concept becomes new lesson content in fresh prose, with a verify script for every number | the one place learning material changes the app |
| 13 | Bundle | code | assessed sources wait in `.cache/intake/bundle/` and go out as one PR (when nothing else is left, at 8, or after 12 h) | one PR and one CI run for many sources |
| 14 | Re-check | code | the watcher re-runs the verify script and `check.sh` on the exact commit before pushing, one run at a time | `check.sh` runs its checks several at a time (`tools/run-checks.js`) |
| 15 | Publish | code | push, open the PR; with merging off it does not wait for CI | about 6 min of waiting saved per PR |
| 16 | Reconcile | code | every 10 min between runs: reads the open intake PRs' checks (newest run per check, so a cancelled push run is not a failure) and notes a red one | — |
| 17 | Merge | owner or lead; code only for register-only PRs when `mergeRegisterOnly` is on, and for a new question bank whose every kept answer agrees with the printed key when `mergeKeyAgreed` is on | lessons and questions are reviewed; a PR that only adds assessed register entries changes no content | off by default: merging publishes |
| 18 | Deploy | Vercel | main only (`vercel.json`); 100 deploys a day | bundling keeps merges few |
| 19 | Care | code | parks a document that two runs did not move (or 40 runs did not finish); pauses after failures (1 h doubling to 12 h); usage limits pause until their reset; fast-forwards its own copy and restarts on its own changes; restarts after a crash | a stuck document no longer blocks the queue |

## Where the model is unavoidable, and why

- **Reading a question from a page image and solving it.** Maths in PDFs is often a picture or in fonts the text layer
  cannot decode (96 of 195 pages of one book lost their symbols), so the stem has to be read, and the answer worked.
- **Judging whether a lesson already teaches what a page says.** Matching pages to lessons by their words named the
  right topic for only half of the covered pages, and the one gap found so far (the DKW band) is never named in its
  source. The digest gives the model what it needs to judge, at about a third of the text.
- **Judging a near-repeat.** Code finds the pairs; whether two questions ask the same thing is a reading.
- **Writing a lesson edit.** New teaching prose and its worked numbers.

Everything else in the table is code, and adding documents adds model work only for these four tasks.

## Scale

- **The queue:** code steps go first, registering runs while the model is held back, a stuck document is set aside,
  and who acts next is cached, so the loop's own cost stays flat as the queue grows.
- **Finding copied pages:** each page's sketch (16 hashes) is stored when the document is registered, and only candidate
  pages are compared in full. With 300 synthetic documents (30,000 pages) a check took 62–76 s before and 1.2 s after.
- **Model runs:** small documents share a run; the brief is cut to the task (8.5 KB for a skim, 10.2 KB for questions,
  against 15.9 KB for every run before).
- **Publishing:** register-only results are bundled; with merging off the watcher does not wait for CI.
- **Several documents at once:** up to `parallel` model runs (default 3), and beside them one step that needs no model.
  Each is a process of its own from preparing to publishing, so nothing one run waits for holds up another. What keeps
  them apart:
  - a document belongs to one job (`.cache/intake/locks/`), and the lock outlives a crash of the watcher while the run
    still works;
  - two runs never edit the same lesson: an edit waits for a run at work on that lesson, as it does for an open PR. An
    edit whose lesson cannot be told runs beside no other edit;
  - the clone's worktrees and refs change one run at a time, and so does the re-check, which uses most of the machine;
  - the daily caps count all runs together, a usage limit met by one holds back the rest, and a further run starts only
    with `minFreeMemoryMB` of memory free;
  - new watcher code on main waits until the runs at work end; new content does not.
- **Preparing a run:** 135 s, 99 s of it `npm ci`, for a new worktree (25 Dec 2026). A finished run's worktree is reset and
  used again, packages and all, so only the first run of each lane pays that.
- **What still bounds the rate:** the engine's own usage limit, then the computer's memory.
