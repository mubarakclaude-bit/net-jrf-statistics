#!/usr/bin/env bash
# Validate the seed set and the contracts. Read-only; safe to run any time, and it is what CI runs first.
#
#   npm ci && ./check.sh          (or: npm run check)
#
# The list of checks, with what each one proves, is STEPS in tools/run-checks.js. They run several at a time and all of
# them always run, so one report shows everything that is wrong. CHECK_JOBS=1 runs them one by one.
set -e
cd "$(dirname "$0")"
exec node tools/run-checks.js
