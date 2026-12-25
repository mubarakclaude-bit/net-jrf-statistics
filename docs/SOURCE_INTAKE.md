# Source intake: turning a PDF into content

How a past paper, a question compilation, a textbook chapter or a set of notes becomes questions in the banks or
improvements to a lesson. It runs on the machine of whoever has the file, using `tools/intake.js`. There is no server, and
the source never enters the repository: the repository records what was made from it and which pages justified it.

Read `docs/CONTENT_GUIDE.md` first. This guide covers only the part before a normal content PR.

## Who can do what

| Step | Who |
|---|---|
| Supply the PDF | the owner (put it anywhere on the machine; it is never committed) |
| `add`, read the pages, fill in the worksheet, `check`, `gaps` | a session with a shell (Claude Code, Codex, a person) |
| Build the bank or edit the lesson, and open the PR | the same session, following `AGENTS.md` |
| Review the PR | the other assistant, using the lesson review checklist |

A session without a shell (GitHub only) cannot open a PDF that is not in the repository, so it cannot do intake. It can
review the PR afterwards.

## Let the pipeline decide

The owner keeps every source PDF in one folder on their machine, outside the repository. `scan` decides what to do with
each file, so nobody has to choose:

```sh
node tools/intake.js scan "<folder>"          # what to process next, and why; changes nothing
node tools/intake.js scan "<folder>" --add    # the same, then registers the top pick
```

For each PDF it decides, in this order, from the file name and the text of the first three pages:

1. **Already in the app.** Its sha256 or file name is in the register of finished sources: `tools/intake-sources.json` (sources before 28 Nov 2026) or one file per source in `tools/intake-sources/<id>.json`, so open content PRs never edit the same file.
   It is skipped, and the output says which seed file holds it. The file name catches a second copy of the same
   compilation whose bytes differ.
2. **A duplicate** of another file in the folder: skipped.
3. **Personal.** A receipt, application, admit card or similar in the name, or a roll number or date of birth on the
   first page. It is skipped and never registered, read or listed anywhere else.
4. **Unreadable** (pdfinfo fails): skipped with advice to download it again.
5. **Already started here** (it has a workspace): it goes first, so work is finished before new work starts.
6. **A question document** when the name says paper, PYQ, GATE, CSIR, NET, quiz, test, assignment, practice or questions,
   or the first pages hold many question markers (`Q.1`, `(1)`, `(a)`). Past papers rank above other question sets.
7. **Learning material** when the name says notes, book, course or guide, or the first pages are running text.
8. Otherwise it **needs a look**: open it and `add` it with the right `--kind`.

Question documents rank above learning material, because a question bank reaches learners directly. Within a kind, the
shorter document goes first, and a document with no Paper 2 statistics words is marked down with a note. Every
decision prints its reason. A wrong call is overridden by running `add` with the right `--kind`.

**When content from a source is merged, add the source to the register (`tools/intake-sources/<id>.json`) in the same pull request.** Give
its title, kind, the seed files it fed, its sha256 (all copies you know of) and its file name. That is what keeps `scan`
from offering it again. Never list a personal document there.

## Run it automatically when a file arrives

`tools/intake-watch.js` watches the folder and moves each PDF through the flow in
[`INTAKE_ARCHITECTURE.md`](INTAKE_ARCHITECTURE.md): after every step, code reads the worksheet and decides who acts
next (`node tools/intake.js state <id>`). **Code** registers documents, checks worksheets, builds banks, finishes
learning sources that change no lesson, publishes and reads CI, at no token cost. **The model** is started only for a
named task that needs judgement (skim, transcribe, explain, fix, repeats, edit-lessons), with `INTAKE_TASK` set and
the brief cut to that task. The work is split so that **the AI agent never touches GitHub**:

1. **The watcher prepares the run.** It fetches `origin`, takes a worktree on a new `content/intake-<time>` branch
   from `origin/main`, and gives the repository a commit identity (`tools/intake-publish.js`). The worktree is an earlier
   run's, reset to a clean checkout with its packages kept, or a new one with `npm ci` when there is none to reuse or
   the packages differ from its own `npm ci`. At most four are kept, listed in `.cache/spares/`.
2. **The agent does its task** in that worktree, following `tools/intake-run.md`, and saves it in the worksheet with
   `put`. A changed worksheet is the record of a batch; no result file is needed for it. Only a lesson edit ends in a
   result file that **lists the files it changed**. The agent does not commit: Codex's sandbox cannot write git's
   metadata.
3. **The watcher publishes, as the owner.** It commits the listed files (an engine that made exactly one commit itself is accepted too), removes unlisted
   scratch files, requires a clean tree, then re-runs the
   agent's verification script (only a plain `python <script>.py` is accepted) and `check.sh` itself. Only then does it
   push, open the PR, wait for the `Validate` run on that exact commit, and merge when green and merging is on. A run
   that fails any of these is not pushed. If it left changes, its worktree is kept under `.cache/run-<time>`, and
   `.cache/intake/watch-notes.md` says why.

**Run the watcher from a clone outside OneDrive**, for example `C:\Muhavin\net-jrf-intake`. Codex's Windows sandbox
runs the agent as a separate sandbox user, which is denied access to OneDrive-synced folders and has no GitHub
credentials. That is why the agent works locally and the watcher, running as you, does the GitHub part. A separate
clone also keeps unattended work away from the checkout you edit by hand.

```sh
npm run intake:watch                        # keep watching, with the settings below
npm run intake:watch -- --once              # check once and say what it would do
npm run intake:watch -- --show-settings     # print the settings in force
npm run intake:watch -- --status            # each waiting document and who acts next, what is set aside, open PRs
```

Kept running, the watcher is two processes: one only restarts the other, after a crash (30 s, doubling to 10 min) or
when the watcher's own code changed (exit code 75). Between runs, every ten minutes, it fast-forwards its clone to
`origin/main` (only on a clean `main`; `"selfUpdate": false` turns that off) and reads the checks of the open intake
PRs (`.cache/intake/open-prs.json`), noting any that fail. A document that two runs in a row did not move, or that 40
runs did not finish, is set aside in `.cache/intake/docs.json` with a note, and the rest of the queue goes on; delete
its entry to try it again. `"mergeKeyAgreed": true` lets the watcher merge a green PR that only adds one new question
bank (its seed files, its build and verification scripts and one new register entry, nothing that exists on main) when
the register entry, read at the PR's exact commit, says `keyAgreed`: every kept answer agrees with the source's printed
key, as a letter, a set of letters, a value inside a printed range or a value rounded as printed (an integer key must
match exactly). Any disagreement, lesson or code leaves the PR for review. A lesson edit waits while an open intake PR
changes a lesson it would edit, and runs from the newer main once that PR is merged (`--status` shows "waits for #N").
`"mergeRegisterOnly": true` lets the watcher merge a green PR that only adds "assessed"
register entries (no lesson, question or code), on its exact commit; it is off by default because merging publishes.

**Settings** live in `.cache/intake/watch.json`, on the owner's machine only and never committed. Edit that one file to
change anything; a startup task does not need to change:

```json
{ "folder": "C:/Muhavin/NET JRF", "agent": "codex", "model": null, "sandbox": "workspace-write",
  "reasoningEffort": "high", "merge": null, "doneFolder": "Done", "interval": 300, "settle": 30,
  "maxPublishesPerDay": 6, "maxAgentRunsPerDay": 30, "maxBatchesInARow": 8, "parallel": 3, "minFreeMemoryMB": 800 }
```

Write paths with forward slashes. A file that is not valid JSON stops the watcher with the error, rather than being
ignored.

- `agent`: `codex` (GPT, the default), `claude`, `gemini`, or `none` (report only).
- `taskEngines`: gives single tasks to an engine of their own, for example `{ "transcribe": "gemini" }` or
  `{ "transcribe": { "agent": "gemini", "model": null, "reasoningEffort": "high" } }`. The tasks are `skim`, `transcribe`,
  `explain`, `fix`, `repeats` and `edit-lessons`. While that engine is not installed, signed out, out of quota or failing
  at once (`.cache/intake/paused-<engine>.json`), the task goes to `agent`, and while `agent` is out of quota the
  other engine's tasks go on. The daily caps count the runs of all engines together.
- `model`: a model name the engine accepts, or `null` for the engine's own default. `codex debug models` lists what
  your OpenAI account can use (for example `gpt-5.6-terra` or `gpt-6-luna`).
- `sandbox` (Codex only): `workspace-write` (the default) lets a run write only inside the repository and the source
  folder, with network on. `danger-full-access` runs Codex with no sandbox, with the owner's full user permissions.
  Only the owner sets that.
- `parallel`: how many model runs may work at once (1 to 8, default 3; `--parallel` for one start), each on a document of
  its own. One step that needs no model may run beside them. More runs at once finish the queue sooner; they do not
  raise the daily caps, but they use the engine's allowance faster, so its limit may come earlier in the day.
- `minFreeMemoryMB`: a second or later run starts only while this much memory is free (default 800). The first always may.
- `merge`: `null` uses the engine's default (off for Codex, on for Claude); `true` or `false` sets it.
- `doneFolder`: once a document's branch is on GitHub (PR left open or merged, or PR or CI failed), the watcher moves its PDF into this
  subfolder of `folder` (default `Done`), so the folder shows only what is left and finished files are not hashed
  again. A name clash gets a ` (2)` suffix. `null` leaves files where they are. A run that stops before pushing
  leaves its file in place.
- A command-line flag (`--agent`, `--model`, `--merge`, `--folder` …) overrides the file for that start only.

**Changing the OpenAI account or key** is Codex's job, not the watcher's, and is done in your own terminal (`codex.cmd`
if PowerShell blocks `codex.ps1`). Never paste a key into a chat or a file in the repository.

```sh
codex.cmd logout                  # forget the current sign-in
codex.cmd login                   # sign in with ChatGPT in the browser
codex.cmd login --with-api-key    # or paste an API key at the prompt (it reads stdin)
codex.cmd login status            # check which one is in use
```

A Codex default model for every use, not only intake runs, can also go in Codex's own `~/.codex/config.toml` as
`model = "<name>"`. The watcher's `model` setting, when set, wins for intake runs.

- **When it starts a run:** a PDF's last change is at least `--settle` seconds old (default 30) and its size holds
  steady, so a half-finished download is never read. `scan`'s decisions leave something to process, a lane
  is free (`parallel`), and no other run has the document (one file per job in `.cache/intake/locks/`). The watcher hands its pick to the agent (`INTAKE_PICK`, `INTAKE_PICK_KIND`,
  `INTAKE_PICK_ID`), so the agent does not rescan the folder, and registers a new document first (`add`: page text and
  images), so the agent does not wait that out inside its run.
- **What triggers a check:** folder events, plus a poll every `--interval` seconds (default 300), because events are
  unreliable on synced folders such as OneDrive.
- **Batches:** a long document is done over several runs. Each run adds at most 25 questions to the worksheet, which
  lives in `.cache/intake/<id>/` and survives between runs, and reports `progress`. The watcher starts the next batch at
  once (`--once` included), up to `maxBatchesInARow` (default 8). Each question is solved, explained and given a
  `q<n>()` in the workspace's `verify_work.py` while it is being transcribed: solving it twice cost a 315-question
  document (27 Nov 2026) ten extra runs. `node tools/intake.js explain <id>` runs those functions against the worksheet
  after every batch and lists anything still missing (for worksheets begun before this, a catch-up pass of up to 30 a
  run, reported as `progress` with `stage: "explain"`). The last run then calls `node tools/intake.js build`, which
  writes the bank's build and verification scripts from the worksheet, runs them, registers the source and drafts the
  PR description, so no agent writes a 300-question script by hand. The watcher commits and publishes the result.
- **Limits:** at most `maxPublishesPerDay` published PRs (default 6; merges cost Vercel deployments), counted in
  `.cache/intake/published.log`. At most `maxAgentRunsPerDay` agent runs (default 30; each run costs AI usage), counted
  from the run logs, except runs that cost nothing: one that met the engine's usage limit or sign-in, and one that failed
  within two minutes. Each finished run is a line of `.cache/intake/outcomes.log` (outcome, seconds, `free`). Two runs
  that fail in a row (rejected, checks failed, push failed or stopped) pause the watcher for an hour, then 2, 4 and up to
  12 hours while failures go on, with one note; delete `.cache/intake/paused.json` to try sooner. Runs still at work count toward both caps. A lock older than 8
  hours is treated as a dead run and cleared.
- **Learning material in bulk:** a run skims (`skim`: page digests, about 90 pages a run) instead of reading 25 pages
  in full, and opens a page in full only where it may add to a lesson. A learning source that changes no lesson ends with
  `intake.js finish`, which registers it as assessed and writes the result with no verification script. The watcher
  holds such results in `.cache/intake/bundle/` (the PDF moves to `Done` at once) and publishes them together as one PR
  when nothing else is left to process, when `bundleSize` (default 8) are waiting, or when the oldest has waited 12
  hours. Publishing the bundle uses no AI, so the agent-run cap and an engine's usage-limit pause do not hold it; a pause
  after failures and the publication cap do. `"bundle": false` in `watch.json` publishes each one on its own.
- **CI:** with merging off, the watcher opens the PR and goes on without waiting for CI (about six minutes a PR, mostly
  the browser job); the owner reviews the PR with its checks. With merging on, or `"waitForCi": true`, it waits.
- **Logs:** `.cache/intake/watch.log` holds the decisions, and `.cache/intake/runs/<time>.log` holds each run's full
  output. A run that hits a stop condition, fails or leaves a PR for review writes `.cache/intake/watch-notes.md`, and
  each new note also raises a Windows notification (`"notify": false` in `watch.json` turns that off).

**Engines.** `--agent claude` uses Claude Code's command-line tool (`npm install -g @anthropic-ai/claude-code`, then
`claude` once in your own terminal and `/login`), logged in with the owner's Claude account. Claude Code 2.1 installs a
native `claude.exe`, which the watcher starts directly. A run is kept lean, because everything loaded is paid for on
every step: only the six tools intake needs (`Bash, Read, Write, Edit, Glob, Grep`; no web), no MCP servers or
claude.ai connectors, no skills, no saved session, and `--permission-mode acceptEdits` with those tools allowed
(never bypassed). `model` (for example `sonnet`) and `reasoningEffort` (`low` … `xhigh`) in `watch.json` pass through
as `--model` and `--effort`. The run log is Claude's `stream-json`, so each step is visible, and the watcher writes the
run's turns, tokens and API-price equivalent into `watch.log` ("agent finished … (40 turns, 9 min; tokens …)"); for
Codex it writes the "tokens used" total. A usage limit ("hit your limit · resets 3pm", "usage limit reached|<time>")
pauses the watcher until the reset; a signed-out Claude ("Not logged in") pauses it for an hour with a note.
`--agent codex` uses OpenAI's Codex CLI (0.171 or later), with the owner's OpenAI API key or ChatGPT login. The watcher runs it as `codex exec -s <sandbox> -c approval_policy="never"`, with no approvals because nobody is there
to give them. Codex 0.171 rejects `--approve-for-me` together with `--sandbox`, and on its own that flag left runs
read-only. **On Windows, `workspace-write` needs Codex's Windows sandbox to be set up**: a one-time step the owner runs as
administrator, which creates local accounts and firewall rules. Until then, Codex silently falls back to read-only. So
before each Codex run the watcher asks `codex doctor`, and if the sandbox backend is disabled it starts nothing and
writes the choices into `.cache/intake/watch-notes.md`:
(A) set up the sandbox, (B) set `"sandbox": "danger-full-access"`, or (C) use `"agent": "claude"`. `--command "<cmd>"` runs
anything else, with the brief's path in `INTAKE_PROMPT_FILE`. The engine is installed and logged in by the owner; the
watcher never sees a key. **Merging** is on by default for `claude` and off for `codex` and `gemini`. A Codex run leaves its PRs open
for review, listed in `.cache/intake/watch-notes.md`, until the owner passes `--merge`. `--no-merge` turns merging off
for any engine. Whatever the engine, the same gates decide what is published: the verification script,
`check.sh`, CI, and the merge rule in the brief.

**Gemini** (`"agent": "gemini"`, or `taskEngines`) runs through Google's Antigravity CLI, `agy`, which replaced the Gemini CLI
for personal Google accounts on 18 June 2026. The owner installs it and signs in once by running `agy` in their own terminal;
the watcher finds it in `%LOCALAPPDATA%\agy\bin`. A run uses `--mode auto --sandbox`: it edits files in its worktree and the shared
intake folder, and runs commands inside agy's own sandbox with no network (Windows 11 24H2 or later). Anything that would
still ask is refused, because nobody is there. The rules are passed for that run only (`--settings`), read the source folder but
never write it, refuse `git push` and `gh`, and keep purchased AI credits off; `--dangerously-skip-permissions` is never
used. **What is sent:** unless "Enable Telemetry" is off in agy's `/config`, Google may review the content and use it to improve
its products, so turn it off before the first run, and never put commercial books in a folder Gemini works on. A bank
with questions Gemini wrote is registered as `"drafted": "gemini"` and always waits for a reader, even with
`mergeKeyAgreed` on and every answer agreeing with the key: the model that wrote the answers also read the key.

**Starting it with Windows.** To start the watcher at logon, the owner registers a scheduled task once (Task Scheduler,
"At log on", action `node <repo>\tools\intake-watch.js`; the folder, engine and model come from `watch.json`). Without that, it runs
only while a terminal keeps it open.

## The steps

```sh
node tools/intake.js add "<file.pdf>" --kind questions     # or --kind learning
node tools/intake.js check <id>                            # repeat until it passes
node tools/intake.js gaps <id>                             # writes .cache/intake/<id>/report.md
node tools/intake.js next <id>                             # where this batch starts, or the next items to explain (never the whole worksheet)
node tools/intake.js put <id> batch.json --verify batch_verify.py   # merge a UTF-8 batch into the worksheet and verify_work.py
node tools/intake.js explain <id>                          # runs verify_work.py against the worksheet; lists what is missing
node tools/intake.js build <id> --name <bank_name>         # writes and runs <bank_name>_bank.py and verify_<bank_name>.py
node tools/intake.js list                                  # every source registered on this machine
node tools/intake.js topics <word> [word ...]              # topic ids and names matching a word, with each topic's lesson
node tools/intake.js outline <lesson> [scene|field ...]    # a lesson's head and scene list, or just the named parts
node tools/intake.js pages <id> <from>-<to>                # a document's pages as compact text, naming image-only pages
node tools/intake.js skim <id> [<from>-<to>] [--budget N]  # learning: page digests from the first page not yet accounted for
node tools/intake.js map <word|topic id> ...                # matching lessons, one line each with their scene titles
node tools/intake.js finish <id>                            # learning with no lesson change: register as assessed, write the result
```

The last three exist to keep a run's context small: on 28 Nov 2026 the largest outputs in the day's runs were the whole
catalog (47 KB) printed to find a topic id, whole lesson files (40-60 KB each) and a learning document's raw page text
(90 KB). `outline` prints a 21 KB lesson in 1.6 KB; `pages` prints page text about 40 % shorter than the `.txt` files.
`skim` exists for learning material in bulk. Measured on 29 Nov 2026 over ten learning PDFs (1,092 pages): their compact
text is 1,069 KB (about 270k tokens to read once), their digests 402 KB: at least 11 runs of skimming, plus the pages
then opened in full and the 62 with no text layer, instead of 44 runs of reading 25 pages each. On the 59 concepts
with text in the finished worksheets, the digest shows words of 57. Only a contents, index or references page (6 of
those pages) and a copy of a page already read (nine tenths of its five-word runs) are accounted for by rule. Looking
for gaps by rule was tried too and rejected: the one gap found so far (the DKW band) is never named in its source.
Matching pages to lessons by their words alone was tried and rejected: on the 114 pages of
the three learning documents finished by then, it named the right topic for only half the covered pages, so the
judgement stays with the reader, on the digest. `map` puts every matching lesson's scene titles in one line each (all
130 lessons would be 74 KB, so it needs a word). `next` on a learning worksheet says to skim from the first page not yet
accounted for; a `put` batch for learning material may carry
`"read": [pages]` for pages with nothing to record (a title page, an index), so `next` moves past them.

`add` hashes the file. The first 12 characters of the hash are the workspace id, so adding the same file twice changes
nothing. It writes each page's text layer to `.cache/intake/<id>/pages/p###.txt` and renders pages as `p###.png` for
reading:

- **A question document: every page.** A page can have plenty of text and still carry its question as a pasted picture,
  and maths fonts often do not survive the text layer. A quiz in this repository's first trial printed `P(A|B)` as
  `P(AB)` in its text layer, a different question. Read the images; use the `.txt` files only to search.
- **Learning material: only the pages that need it.** That means pages with almost no text (scans), and pages whose text
  visibly lost symbols (several `�`, or empty brackets where `P(A)` was). Pass `--render all` to render every page.

It then creates an empty worksheet: `questions.json` or `concepts.json`.

## A question document (`--kind questions`)

Past papers, CSIR or GATE compilations, exercise collections and answer keys.

**Fill in `questions.json`.** One entry per question number printed in the source. Set `covers` to the first and last
numbers, so that `check` can prove none is missing.

```json
{ "source": "<id>", "covers": { "from": 1, "to": 88 }, "items": [
  { "n": 2, "page": 1, "year": "June-2023", "format": "single", "decision": "keep", "topic": "multivariate-t1",
    "stem": "…", "options": ["…", "…", "…", "…"], "printedKey": "D", "answer": "D" },
  { "n": 3, "page": 2, "format": "multi", "decision": "keep", "topic": "probability-t8",
    "stem": "…", "statements": ["…", "…", "…", "…"], "printedKey": "ABC", "answer": "ABC" },
  { "n": 43, "page": 21, "decision": "repeat", "note": "Same as Standard Univariate PDF Q16" },
  { "n": 72, "page": 35, "decision": "left-out", "note": "No printed rule is the Bayes rule: …" }
]}
```

- `format` is `single`, `multi` (the learner picks which statements are true) or `numeric` (a write-in answer).
- `topic` is a topic id from `seed/catalog.json`, never free text. File each question under the topic it *tests*, which is
  often not the compilation's chapter.
- `printedKey` is the source's key. `answer` is what you computed. When they differ, `keyNote` says why. The printed key
  is compared, never copied (`docs/CSIR_PYQ_BANK.md` lists the keys that were wrong).
- A question that is unreadable, misprinted beyond repair, or has no correct option is `left-out`, with the reason.

**`check`** fails when a question number is missing or appears twice, a page is out of range, a topic id does not exist,
an item has the wrong number of options or statements, or the answer differs from the key without a `keyNote`.

**`gaps`** reports:
- the nearest existing item for every kept question and how similar it is: an IDF-weighted overlap of the words in the
  stem, options and statements, so rare words count more than common ones. 0.5 or above is likely a repeat; 0.4 to
  0.5 needs a look. A real repeat goes into that item's `ref`, not into a new item. **Transcribe stems as printed, in
  Unicode, the way the banks are written.** A paraphrase hides repeats: one known repeat scored 0.22 as a loose ASCII
  paraphrase and 0.87 transcribed as printed.
- which topics the questions fall in, and whether each one has a lesson.
- each lesson's objectives, so a reader can see whether the lesson teaches the method the question needs. A topic with a
  lesson can still be a Learn gap: the lesson may never show that method.

**Then build the bank the way the CSIR banks were built** (`docs/CSIR_PYQ_BANK.md`):
1. Write `pyq_bank_<source>.py` using the `S`, `M` and `N` helpers in `pyq_bank_common.py`. Every kept question gets a
   worked explanation, and every statement of a `multi` item gets its own verdict and reason. The `ref` is the
   compilation and question number.
2. Recompute every number in a verification script (`verify_pyq_distributions.py` shows the pattern). A conceptual
   statement that cannot be computed gets a written reason or counterexample, which the reviewer reads.
3. Add the source to `SOURCES` in `pyq_bank_build.py` (or write a build script for a new family of sources). Run it, then
   its `--check`, then `npm run check`.
   A source that is not a CSIR compilation gets its own small build and verification script.
   `quiz_bank_sl.py` and `verify_quiz_sl.py` are the pattern.
4. Add the source as `tools/intake-sources/<id>.json` (`build` does this for question documents).
5. Open one PR per module (`AGENTS.md`, Pull requests). Paste the `gaps` report's summary and its Learn gaps into the PR
   description.

## Learning material (`--kind learning`)

Textbooks, lecture notes, study material. The source is used to find what the lessons lack. **The source's prose is
never copied or closely paraphrased.** A lesson change is written fresh in the house style (`SPEC.md`), with its own
worked numbers computed in a verification script.

**Fill in `concepts.json`.** One entry per concept the pages treat, compared with the lesson's actual content, not just
its title. Read the lesson JSON (`npm run content -- topic <id>` shows where it is).

```json
{ "source": "<id>", "items": [
  { "concept": "Consistency of an estimator", "pages": [12, 13], "topic": "inference-t4", "status": "covered", "lesson": "mle" },
  { "concept": "Unbiased estimator of a non-linear function", "pages": [20, 21], "topic": "inference-t3", "status": "partial",
    "lesson": "inferencet3", "note": "No worked example for estimating p² from a binomial count (source p. 21)" },
  { "concept": "…", "pages": [40], "topic": "…", "status": "missing", "note": "…" },
  { "concept": "Measure-theoretic proof of …", "pages": [88], "status": "outside", "note": "Beyond the Paper 2 syllabus" }
]}
```

- `status`: `covered` (no change), `partial` (the lesson needs more), `missing` (nothing teaches it) or `outside` (not on
  the Paper 2 syllabus, so not used).
- `covered` and `partial` name the `lesson` id that holds the concept, and that lesson must belong to the `topic`.
- Every `partial`, `missing` and `outside` entry needs a `note`: what is lacking and on which page the source shows it.

**`gaps`** lists the proposed changes by lesson, next to each lesson's current objectives.

**Then:** each `partial` or `missing` concept becomes an edit to that lesson's seed JSON (`docs/CONTENT_GUIDE.md`, 3a):
a new scene, a worked example, a trap or a recall item. A missing concept that no lesson can hold becomes a line in
`BACKLOG.md`. Visual changes use what the lesson format already offers (`SPEC.md`, sections 3 and 5): a `flow` diagram,
an `explore` scene with a registered visualisation, a `theory` block. A new visualisation is a core change. In the PR,
name the source and pages behind each change in the lesson's `provenance`.

## Rules

- Never commit a source PDF, or any page text or images from it. `.cache/` is gitignored, and that is where intake lives.
- Every number is computed, never recalled (`AGENTS.md`, non-negotiable 1).
- File questions by topic id. Check module numbers against `seed/meta_syllabus.json`.
- Paper 1 is out of scope.
- **Subjects.** The syllabus of every subject is in `seed/catalog.json`; a topic id decides the subject, so nothing else
  in a worksheet names it. Physical Education topics start with `pe`.
- **Past papers of the exam itself.** `node tools/intake.js build <id> --name <name> --pyq "July 2018"` marks the bank as
  previous-year questions of that session. Without the flag the questions are practice.
- One PR per module and one push (`AGENTS.md`, Pull requests). Intake for a 20-document batch still ends in a handful of
  PRs, not twenty.
