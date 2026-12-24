#!/usr/bin/env bash
# Validate the seed set and the contracts. Read-only; safe to run any time, and it is what CI runs first.
#
#   npm ci && ./check.sh          (or: npm run check)
#
# 1. tools/gen-index.js --check      every lesson seed is valid JSON with the required fields, no duplicate topicId or
#                                    store document id; warns about a quiz pointing at a missing pool. The lesson index
#                                    and the test harness are GENERATED from seed/, so there is nothing to drift.
# 2. tools/validate-contracts.js     the contracts in contracts/ agree with the app source they mirror, accept every valid
#                                    fixture and reject every invalid one, every literal storage path in src/ is allowed,
#                                    and every lesson and question-set seed conforms (known legacy deviations are listed in
#                                    contracts/legacy-exceptions.json and reported on every run).
# 3. tests/content.test.js           the content tool (tools/content.js) against a made-up content set with known answers
#    tools/content.js check          the real seed files agree with each other (catalog, lessons, June 2026 paper, variant banks)
# 4. tools/personal-text.js          no lesson or pool text says which option a candidate marked (AGENTS.md, A, rule 2)
set -e
cd "$(dirname "$0")"
node tools/gen-index.js --check
node tools/validate-contracts.js
out=$(node tests/content.test.js) || { echo "$out"; exit 1; }   # not a pipe: a pipe would hide a failure
echo "$out" | tail -1
node tools/content.js check
node tools/teach.js check       # teaching notes in teach/ still match their questions, and their arithmetic still gives the option it explains
node tools/question-numbers.js   # question numbers are permanent: none repeated, none moved since main
node tools/personal-text.js   # no lesson or pool text says which option a candidate marked
out=$(node tests/personal-text.test.js) || { echo "$out"; exit 1; }   # the marked-answer phrasing check itself
echo "$out" | tail -1
out=$(node tests/changed-topics.test.js) || { echo "$out"; exit 1; }   # which lessons a pull request must click-test
echo "$out" | tail -1
out=$(node tests/check-ids.test.js) || { echo "$out"; exit 1; }   # the id-stability tool, in a throwaway git repo
echo "$out" | tail -1
out=$(node tests/papers.test.js) || { echo "$out"; exit 1; }   # finding past papers by file name, and scrubbing the candidate's answers
echo "$out" | tail -1
out=$(node tests/lesson.test.js) || { echo "$out"; exit 1; }   # the topic-driven lesson workflow (tools/lesson.js)
echo "$out" | tail -1
out=$(node tests/visuals.test.js) || { echo "$out"; exit 1; }   # scene visuals: renderer, validator, and every lesson that carries them
echo "$out" | tail -1
out=$(node tests/intake.test.js) || { echo "$out"; exit 1; }   # source-document intake worksheets and reports (tools/intake.js)
echo "$out" | tail -1
out=$(node tests/intake-watch.test.js) || { echo "$out"; exit 1; }   # the folder watcher that starts unattended intake runs
echo "$out" | tail -1
out=$(node tests/intake-publish.test.js) || { echo "$out"; exit 1; }   # re-checking and publishing a run's work (fake git and gh)
echo "$out" | tail -1
out=$(node tests/intake-flow.test.js) || { echo "$out"; exit 1; }   # who acts next, packing, parking, the brief per task, CI reconcile (fake git and gh)
echo "$out" | tail -1
