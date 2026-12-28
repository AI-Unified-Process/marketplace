#!/usr/bin/env bash
#
# Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
# Part of the AI Unified Process — https://unifiedprocess.ai
# Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
#
# AI Unified Process Werkstatt - the stations for one use case.
#
#   G1 spec lint -> implement -> test -> [ build (G2-G4) -> audit (G5) -> fix and/or test ]* -> outcome
#
# Each agent station is its own headless Claude Code session, so the tester and the auditor never see the
# implementer's reasoning. Agents never run git; this script commits after each station. The outcome:
#
#   ready    all gates green; the status moves to Tested (Implemented when no coverage audit exists for the stack,
#            or when the audit's verdict of complete could not be verified twice: werkstatt.py verify-audit),
#            and the requirements the use case links follow it (werkstatt.py requirements)
#   blocked  a blocking open question names the use case (the andon cord), the spec lint finds errors, or a
#            station left docs/open_questions.md in a state the lint rejects (the andon cord cannot be read then);
#            only the new open questions stay, the code of this use case is dropped
#   stuck    the gates stay red after MAX_ROUNDS fix rounds, the cost budget is used up, a session failed
#            twice (no access, an unknown model, a rate limit), or the spec lint itself failed (exit code above 1);
#            the code is dropped and kept as a diff in the run records
#
# A fix round: a red build goes to the implementer first (production code only). When the build is still red after
# that, the tester gets the new log in the same round (test code only): a test that does not compile or contradicts
# the specification is the tester's to repair, and no other station may touch it.
#
# Env: UC, ENGINE (marketplace checkout), MODEL, EFFORT (empty: Claude Code's default), MAX_TURNS, MAX_ROUNDS,
#      MAX_COST_USD, STACK_PLUGIN (empty for layer plugins), BASE_BRANCH (the branch the change forked from; falls back to DEFAULT_BRANCH, then main),
#      ARTIFACT_LOCATIONS (a hint in the prompts only: the Werkstatt itself reads
#      docs/), SPEC_LINT, RETRY_WAIT (seconds before a failed session is started once more, default 30)
# Writes .werkstatt/<UC>/summary.json and the records of every station.
set -uo pipefail

UC="${UC:?UC is required, e.g. UC-003}"
ENGINE="${ENGINE:?ENGINE is required}"
MODEL="${MODEL:-claude-opus-5-5}"
# The effort level of every station. Empty passes no --effort, so Claude Code's default for the model applies; the
# level is a value to measure per station (the metrics record it), not to carry over from an earlier model.
EFFORT="${EFFORT:-}"
EFFORT_ARGS=()
[ -z "$EFFORT" ] || EFFORT_ARGS=(--effort "$EFFORT")
MAX_TURNS="${MAX_TURNS:-150}"
MAX_ROUNDS="${MAX_ROUNDS:-4}"
MAX_COST_USD="${MAX_COST_USD:-15}"
STACK_PLUGIN="${STACK_PLUGIN:-}"
BASE_BRANCH="${BASE_BRANCH:-${DEFAULT_BRANCH:-main}}"
ARTIFACT_LOCATIONS="${ARTIFACT_LOCATIONS:-}"
HELPER="$ENGINE/pipelines/werkstatt/werkstatt.py"
# Test code by path: Java/Kotlin test sources, test folders, TypeScript test files, and .NET test files: any file in a
# .NET test project folder (a name that ends in .Tests or holds .Tests., such as MyApp.Tests or MyApp.Tests.E2E, for
# helpers like a fixture or an attribute) and *Test(s).cs or *Test(s).razor anywhere.
TEST_REGEX="${TEST_REGEX:-(^|/)(src/test|test|tests|e2e|__tests__)/|(^|/)[^/]*\\.Tests(\\.[^/]*)?/|\\.(spec|test)\\.[cm]?[jt]sx?\$|Tests?\\.(cs|razor)\$}"
# Build files: the tester may add a test dependency or adjust a test runner's configuration. Kept, and listed.
BUILD_REGEX="${BUILD_REGEX:-(^|/)(pom\\.xml|build\\.gradle(\\.kts)?|settings\\.gradle(\\.kts)?|gradle/libs\\.versions\\.toml|package(-lock)?\\.json|pnpm-lock\\.yaml|yarn\\.lock|angular\\.json|tsconfig[^/]*\\.json|[^/]*\\.config\\.[cm]?[jt]s|[^/]*\\.csproj|Directory\\.(Packages|Build)\\.props)\$}"
# Protected for every station: the specification the gates judge against, the pipeline, and the agent configuration
# the next station reads. The status, the requirements, and the diagram are written by werkstatt.py after the
# stations, outside the guard; docs/open_questions.md and the stack file are not protected.
PROTECTED_REGEX="${PROTECTED_REGEX:-^docs/(use_cases/|use_cases\\.puml\$|requirements\\.md\$|glossary\\.md\$|entity_model(\\.md\$|/)|processes/|test_cases/|vision\\.md\$)|^docs/(.*/)?(decisions|adr|adrs)/|^\\.github/|^\\.claude/|^\\.mcp\\.json\$|(^|/)(CLAUDE|AGENTS)\\.md\$}"
OQ_FILE=docs/open_questions.md
# The test skills keep the Markers table of the stack file; the tester's change to it is kept, and listed.
STACK_FILE=docs/architecture/stack.md
RETRY_WAIT="${RETRY_WAIT:-30}"

F=".werkstatt/$UC"
mkdir -p "$F"
TOTAL_COST=0
ROUNDS=0
LAST_COVERAGE=""   # the matrix of the previous audit, kept per round as coverage-r<round>.md
START_TIME=$(date +%s)
START_SHA=$(git rev-parse HEAD)

SPEC=$(python3 "$HELPER" spec "$UC") || { echo "::error::No specification for $UC"; exit 1; }

# The engine and the lint are outside the project's Git, so the guard does not see them; a station that changed
# them could change the gates. Their state is taken now and compared after every station.
engine_state() {
  { git -C "$ENGINE" status --porcelain 2>/dev/null; git -C "$ENGINE" diff 2>/dev/null; cat "${SPEC_LINT:-/dev/null}" 2>/dev/null; } | cksum
}
ENGINE_STATE=$(engine_state)

# The commands of the stack. Layer plugins: the orchestrators of aiup-core. A combined stack plugin brings its own.
if [ -z "$STACK_PLUGIN" ]; then
  IMPLEMENT="/aiup-core:use-case-implement $SPEC"
  TEST="/aiup-core:use-case-test $SPEC"
  AUDIT_AGENT="the uc-coverage-layered agent of aiup-core"
else
  IMPLEMENT="/$STACK_PLUGIN:implement $SPEC"
  TEST="Write the tests for the use case $SPEC with the test skills of the $STACK_PLUGIN plugin."
  if [ -f "$ENGINE/$STACK_PLUGIN/agents/uc-coverage.md" ]; then
    AUDIT_AGENT="the uc-coverage agent of $STACK_PLUGIN"
  else
    AUDIT_AGENT=""
  fi
fi

# The diff of the specification against the base branch makes removals visible (as in aiup-generate). Against the
# merge base, not the tip: a change made on the base branch after branching is no removal of this change.
SPEC_DIFF=""
if git rev-parse -q --verify "origin/$BASE_BRANCH" >/dev/null; then
  DIFF_BASE=$(git merge-base "origin/$BASE_BRANCH" HEAD 2>/dev/null || echo "origin/$BASE_BRANCH")
  d=$(git diff "$DIFF_BASE" HEAD -- "$SPEC")
  if [ -n "$d" ] && [ "${#d}" -le 20000 ]; then
    SPEC_DIFF="The specification was changed on this branch. Its diff against \`$BASE_BRANCH\`:

~~~diff
$d
~~~

Reconcile the result with every change in this diff, not only with the current text. A removed line means the
behaviour it described was dropped deliberately: delete what exists only for that behaviour, in the files this
session may change."
  elif [ -n "$d" ]; then
    # Too large to show, but the station must still know that the specification changed and what that means.
    SPEC_DIFF="The specification was changed on this branch, but its diff against \`$BASE_BRANCH\` is too large to show
here. Reconcile the result with the whole current text: what it no longer describes was dropped deliberately, so
delete what exists only for that behaviour, in the files this session may change."
  fi
fi

RULES="This run is part of the AI Unified Process Werkstatt: no person is present to answer questions.
When the specification has a gap or a contradiction that decides the result, do not guess: record it with
/aiup-core:open-questions in docs/open_questions.md with **Element:** $UC ..., **Blocking:** Yes, and stop.
When the environment is broken (a tool, service, or container the build or the tests need is missing or does
not start), write one line per problem to $F/environment.md naming what is broken, never a secret or the
contents of a file. A person reads it after the run; nobody answers during it.
Do not run git."

log() { echo "::group::$*"; }
endlog() { echo "::endgroup::"; }

# session <name> <prompt>: one headless session. Returns 1 when the session itself failed - a non-zero exit or
# a result that is no JSON - which is not the same as a session that worked and was cut off by the turn limit.
# The audit runs with stream-json: its tool log is the proof of what it read (werkstatt.py verify-audit), and its last
# result event becomes the session's JSON like the other stations' output.
session() {
  local name="$1" prompt="$2" out="$F/session-$1-r$ROUNDS.json" t0 rc cost subtype failed=0
  t0=$(date +%s)
  if [ "$name" = audit ]; then
    claude -p "$prompt" \
      --model "$MODEL" \
      ${EFFORT_ARGS[@]+"${EFFORT_ARGS[@]}"} \
      --max-turns "$MAX_TURNS" \
      --output-format stream-json --verbose \
      --permission-mode bypassPermissions \
      --disallowedTools "Bash(git:*)" \
      > "$F/session-$name-r$ROUNDS.jsonl" 2> "$F/session-$name-r$ROUNDS.err"
    rc=$?
    jq -c 'select(type == "object" and .type == "result")' "$F/session-$name-r$ROUNDS.jsonl" 2>/dev/null | tail -n 1 > "$out"
  else
    claude -p "$prompt" \
      --model "$MODEL" \
      ${EFFORT_ARGS[@]+"${EFFORT_ARGS[@]}"} \
      --max-turns "$MAX_TURNS" \
      --output-format json \
      --permission-mode bypassPermissions \
      --disallowedTools "Bash(git:*)" \
      > "$out" 2> "$F/session-$name-r$ROUNDS.err"
    rc=$?
  fi
  cost=$(jq -r '.total_cost_usd // 0' "$out" 2>/dev/null || echo 0)
  case "$cost" in ''|*[!0-9.]*) cost=0 ;; esac
  # Tokens by billing class and turns, so effort, caps, and rounds can be measured per station.
  usage=$(jq -c '{input: (.usage.input_tokens // 0), cache_write: (.usage.cache_creation_input_tokens // 0),
    cache_read: (.usage.cache_read_input_tokens // 0), output: (.usage.output_tokens // 0), turns: (.num_turns // 0)}' \
    "$out" 2>/dev/null)
  [ -n "$usage" ] || usage='{}'
  TOTAL_COST=$(awk -v a="$TOTAL_COST" -v b="$cost" 'BEGIN{printf "%.4f", a+b}')
  # A session cut off by --max-turns ends with this subtype; its half-done work goes on to the gates all the same,
  # but the report says why a round may have been wasted.
  subtype=$(jq -r '.subtype // ""' "$out" 2>/dev/null || true)
  if [ "$subtype" = "error_max_turns" ]; then
    echo "::warning::$UC: the $name station stopped at the turn limit (max_turns $MAX_TURNS)."
    echo "The $name session of round $ROUNDS stopped at the turn limit (max_turns $MAX_TURNS)." >> "$F/notes.log"
  elif [ "$rc" -ne 0 ] || ! jq -e 'type == "object"' "$out" >/dev/null 2>&1; then
    failed=1
  fi
  jq -cn --arg uc "$UC" --arg st "$name" --argjson round "$ROUNDS" --argjson rc "$rc" --arg subtype "$subtype" \
        --arg effort "${EFFORT:-default}" \
        --argjson cost "$cost" --argjson sec "$(( $(date +%s) - t0 ))" --argjson failed "$failed" \
        --argjson usage "$usage" \
        '{uc:$uc, station:$st, round:$round, exit:$rc, subtype:$subtype, effort:$effort, cost_usd:$cost, seconds:$sec, usage:$usage}
         + (if $failed == 1 then {failed:true} else {} end)' \
        >> "$F/metrics.jsonl"
  # A broken environment the station reported reaches the pull request through the notes.
  if [ -s "$F/environment.md" ]; then
    grep -v '^[[:space:]]*$' "$F/environment.md" | cut -c1-300 \
      | sed "s/^/The $name station of round $ROUNDS reported a broken environment: /" >> "$F/notes.log"
    rm -f "$F/environment.md"
  fi
  echo "exit=$rc subtype=$subtype cost=$cost total=$TOTAL_COST"
  SESSION_RC=$rc
  return $failed
}

# station <name> <prompt>
# A failed session is started once more; when it fails again, nothing was built and the gates would only judge
# the code that was there before, so the use case ends stuck instead of green.
station() {
  local name="$1" detail
  log "$UC: $name (round $ROUNDS)"
  if ! session "$@"; then
    echo "::warning::$UC: the $name session failed (exit $SESSION_RC); starting it once more."
    echo "The $name session of round $ROUNDS failed (exit $SESSION_RC) and was started once more." >> "$F/notes.log"
    cp "$F/session-$name-r$ROUNDS.json" "$F/session-$name-r$ROUNDS.failed.json" 2>/dev/null || true
    cp "$F/session-$name-r$ROUNDS.err" "$F/session-$name-r$ROUNDS.failed.err" 2>/dev/null || true
    sleep "$RETRY_WAIT"
    if ! session "$@"; then
      detail=$(jq -r '.result // empty' "$F/session-$name-r$ROUNDS.json" 2>/dev/null | head -n 1 | cut -c1-200)
      [ -n "$detail" ] || detail=$(grep -v '^[[:space:]]*$' "$F/session-$name-r$ROUNDS.err" 2>/dev/null | tail -n 1 | cut -c1-200)
      endlog
      finish stuck "The $name session of $UC failed twice (exit $SESSION_RC)${detail:+: $detail}. Check the AI access, the model and the limits of the account, then start the run again."
    fi
  fi
  endlog
  [ "$(engine_state)" = "$ENGINE_STATE" ] || finish stuck "The $name station of $UC changed the Werkstatt engine or the spec lint, so the gates cannot be trusted any more. Nothing of $UC is kept."
}

over_budget() { awk -v t="$TOTAL_COST" -v m="$MAX_COST_USD" 'BEGIN{exit !(t>m)}'; }

# Harness rule: a station may only change its own kind of file. Everything else is reverted.
#   every station -> no protected path (PROTECTED_REGEX): the specification, the pipeline, the agent configuration
#   guard tests   -> the implementer may not touch test code; its build file changes are kept and listed
#   guard code    -> the tester may only touch test code, build files and the stack file (both listed) and the
#                    open questions
# commands_changed: the Commands table of the stack file is the build gate; a station that changes it changes the
# gate that judges it, so the whole file goes back (its Markers rows too, which the next test round writes again).
commands_changed() {
  local before
  before=$(git show "HEAD:$STACK_FILE" 2>/dev/null > "$F/stack-head.md" && python3 "$HELPER" commands --stack "$F/stack-head.md")
  [ "$before" != "$(python3 "$HELPER" commands --stack "$STACK_FILE" 2>/dev/null)" ]
}

guard() {
  local mode="$1" file
  git add -A
  while IFS= read -r -d '' file; do
    [ -n "$file" ] || continue
    if [[ "$file" =~ $PROTECTED_REGEX ]] || { [ "$file" = "$STACK_FILE" ] && commands_changed; }; then
      echo "::warning::$UC: the $2 station changed the protected path $file; reverted."
      if [ "$file" = "$STACK_FILE" ]; then
        echo "$2 changed the Commands table of the stack file $file (reverted)" >> "$F/guard.log"
      else
        echo "$2 changed the protected path $file (reverted)" >> "$F/guard.log"
      fi
      git rm -q --cached -- "$file" 2>/dev/null || true
      if git cat-file -e "HEAD:$file" 2>/dev/null; then git checkout -q HEAD -- "$file"; else rm -f -- "$file"; fi
      continue
    fi
    if [ "$mode" = tests ] && { [[ "$file" =~ $BUILD_REGEX ]] || [ "$file" = "$STACK_FILE" ]; }; then
      if [ "$file" = "$STACK_FILE" ]; then
        echo "$2 changed the stack file $file (kept)" >> "$F/guard.log"
      else
        echo "$2 changed the build file $file (kept)" >> "$F/guard.log"
      fi
      continue
    fi
    if [ "$mode" = code ] && ! [[ "$file" =~ $TEST_REGEX ]]; then
      if [[ "$file" =~ $BUILD_REGEX ]]; then
        echo "$2 changed the build file $file (kept)" >> "$F/guard.log"
        continue
      fi
      if [ "$file" = "$STACK_FILE" ]; then
        echo "$2 changed the stack file $file (kept)" >> "$F/guard.log"
        continue
      fi
    fi
    if [ "$mode" = tests ] && [[ "$file" =~ $TEST_REGEX ]]; then :
    elif [ "$mode" = code ] && ! [[ "$file" =~ $TEST_REGEX ]] && [ "$file" != "$OQ_FILE" ]; then :
    else continue
    fi
    echo "::warning::$UC: the $2 station changed $file; reverted."
    echo "$2 changed $file (reverted)" >> "$F/guard.log"
    git rm -q --cached -- "$file" 2>/dev/null || true
    if git cat-file -e "HEAD:$file" 2>/dev/null; then git checkout -q HEAD -- "$file"; else rm -f -- "$file"; fi
  # NUL-separated and unquoted, so a path with an umlaut or a space is the real path; without rename detection, so a
  # moved file lists both its old and its new path and a test moved out of the test folder is restored.
  done < <(git -c core.quotePath=false diff --cached --name-only --no-renames -z HEAD)
  git reset -q
}

# drop: back to where the use case started, untracked files included; what is dropped stays as a diff in the records.
drop() {
  git add -A
  git diff --cached "$START_SHA" > "$F/dropped.diff"
  git reset -q --hard "$START_SHA"
  git clean -fdq -e .werkstatt/ -e .aiup-werkstatt-engine/
}

commit() {
  git add -A
  git diff --cached --quiet || git commit -qm "werkstatt($UC): $1"
}

blocking_questions() { python3 "$HELPER" blocking "$UC" | paste -sd, - | sed 's/,/, /g'; }

# questions_gate <when>: the andon cord is read from docs/open_questions.md, so the file must be one the lint
# accepts. A question a station wrote with `**Blocking:** Yes (decides the result)` or without an element blocks in
# no parser; spec_lint.py --questions reports it, and the use case ends blocked with the lint's findings instead of
# reaching the pull request as ready. A lint that fails itself (exit code above 1) ends the use case stuck.
questions_gate() {
  local rc
  [ -f "$OQ_FILE" ] || return 0
  python3 "$SPEC_LINT" --docs docs --questions > "$F/questions-lint.txt" 2>&1
  rc=$?
  [ $rc -ne 0 ] || return 0
  cat "$F/questions-lint.txt"
  cp "$F/questions-lint.txt" "$F/lint.txt"
  [ $rc -eq 1 ] || finish stuck "spec_lint.py --questions failed $1 of $UC (exit $rc); see the lint output in the run records."
  finish blocked "docs/open_questions.md has errors $1 of $UC, so its blocking questions cannot be read. Correct the questions the lint names and start the run again."
}

# after_station <station> <what stopped>: the questions file first, then the andon cord.
after_station() {
  questions_gate "after the $1 station"
  OQ=$(blocking_questions)
  [ -z "$OQ" ] || finish blocked "$2 stopped on blocking open questions: $OQ."
}

finish() {
  local outcome="$1" reason="$2" status="" reqs=""
  case "$outcome" in
    blocked)
      # Only the open questions stay; the code of an unfinished use case is no proposal.
      git add -A
      git diff --cached "$START_SHA" -- "$OQ_FILE" > "$F/oq.patch"
      drop
      [ -s "$F/oq.patch" ] && git apply "$F/oq.patch" && commit "open questions" ;;
    stuck)
      drop ;;
    ready)
      status=$(python3 "$HELPER" advance "$SPEC" "$3")
      # The requirements the use case links follow its new status, so the catalog shows no REQ_STATUS_DRIFT.
      reqs=$(python3 "$HELPER" requirements "$UC" | paste -sd, - | sed 's/,/, /g')
      # The use case diagram draws the use case in the colour of its new status (/use-case-diagram "Status colours").
      python3 "$HELPER" diagram "$UC" >/dev/null || echo "::warning::$UC: the use case diagram could not be recoloured"
      commit "status $status${reqs:+; $reqs}" ;;
  esac
  jq -n --arg uc "$UC" --arg spec "$SPEC" --arg outcome "$outcome" --arg reason "$reason" --arg status "$status" \
        --arg reqs "$reqs" --arg commit "$(git rev-parse HEAD)" \
        --argjson rounds "$ROUNDS" --argjson cost "$TOTAL_COST" --argjson sec "$(( $(date +%s) - START_TIME ))" \
        '{uc:$uc, spec:$spec, outcome:$outcome, reason:$reason, status:$status, requirements:$reqs, commit:$commit,
          fix_rounds:$rounds, cost_usd:$cost, seconds:$sec}' > "$F/summary.json"
  cat "$F/summary.json"
  exit 0
}

# ------------------------------------------------------------------ G1: spec lint and open questions
log "$UC: G1 spec lint"
python3 "$SPEC_LINT" --docs docs --only "$UC" > "$F/lint.txt" 2>&1
LINT_RC=$?
cat "$F/lint.txt"
endlog
# Exit 1: the lint found errors, which the domain expert fixes. Above 1: the lint itself failed (a wrong path, a bad
# argument, a traceback), and the specification may be fine.
[ $LINT_RC -le 1 ] || finish stuck "spec_lint.py failed for $UC (exit $LINT_RC), so the specification was not checked. See the lint output in the run records; this is a fault of the run, not of the specification."
[ $LINT_RC -eq 0 ] || finish blocked "The spec lint found errors in $UC. Fix them in the specification and start the run again."
questions_gate "before the first station"
OQ=$(blocking_questions)
[ -z "$OQ" ] || finish blocked "Blocking open questions on $UC: $OQ. Answer them in the specification first."

# ------------------------------------------------------------------ Implement
station implement "$IMPLEMENT
$ARTIFACT_LOCATIONS
$SPEC_DIFF

$RULES
Do not create or change tests; a separate session writes them."
guard tests implement
commit "implement"
after_station implement "The implementation of $UC"

# ------------------------------------------------------------------ Test
# run_tests <task for this round> <commit suffix>
run_tests() {
  station test "$TEST
$ARTIFACT_LOCATIONS
$SPEC_DIFF
$1

$RULES
The specification is the oracle. A test that disagrees with the code stays failing; do not change production code."
  guard code test
  commit "tests${2:+ ($2)}"
  after_station test "Testing $UC"
}
run_tests "" ""

# ------------------------------------------------------------------ Gates and fix loop
# A read loop, not mapfile: the stations also run in the bash 3.2 of macOS.
BUILD_COMMANDS=()
while IFS= read -r line; do [ -n "$line" ] && BUILD_COMMANDS+=("$line"); done < <(python3 "$HELPER" commands)
if [ ${#BUILD_COMMANDS[@]} -eq 0 ]; then
  if [ -x ./mvnw ]; then BUILD_COMMANDS=("./mvnw -B -ntp verify")
  elif [ -x ./gradlew ]; then BUILD_COMMANDS=("./gradlew build")
  elif [ -f package.json ]; then BUILD_COMMANDS=("npm ci" "npm test")
  # .NET 10 writes the XML solution format (.slnx) for a new solution
  elif ls ./*.sln >/dev/null 2>&1 || ls ./*.slnx >/dev/null 2>&1; then BUILD_COMMANDS=("dotnet test")
  else BUILD_COMMANDS=()
  fi
fi

# build <log file>: the build gate; sets BUILD_RC and BUILD_LOG. The commands run code the stations wrote, so they
# do not get the AI secrets.
build() {
  local cmd
  log "$UC: G2-G4 build and tests (round $ROUNDS)"
  BUILD_LOG="$1"
  : > "$BUILD_LOG"
  BUILD_RC=0
  for cmd in ${BUILD_COMMANDS[@]+"${BUILD_COMMANDS[@]}"}; do
    echo "\$ $cmd" >> "$BUILD_LOG"
    env -u ANTHROPIC_API_KEY -u CLAUDE_CODE_OAUTH_TOKEN bash -c "$cmd" >> "$BUILD_LOG" 2>&1 || { BUILD_RC=$?; break; }
  done
  tail -n 40 "$BUILD_LOG"
  endlog
}

build_feedback() {
  echo "The build or the tests failed. The end of the log (the whole log is $BUILD_LOG):
~~~text
$(tail -n 150 "$BUILD_LOG")
~~~"
}

# audit <extra prompt>: the read-only coverage audit; writes coverage.json, coverage.md, and coverage-r<round>.md.
audit() {
  local paths=""
  # The pull request links the business rules of a high-risk use case to their code and tests (run-change.sh).
  [ -z "$(python3 "$HELPER" risk "$SPEC")" ] || paths="In the matrix, cite every file with its path from the repository root (src/main/java/.../Order.java:42)."
  rm -f "$F/coverage.json" "$F/coverage.md"
  station audit "Use $AUDIT_AGENT to audit the use case $UC ($SPEC) against its specification: every main
success scenario step, alternative flow, business rule, precondition and postcondition against the code and tests.
Report every gap you find in one pass, not only the first ones: each gap left for a later audit costs another round.
$paths
$1
Write the coverage matrix as Markdown to $F/coverage.md and the result to $F/coverage.json:
{\"complete\": true|false, \"code_gaps\": [\"...\"], \"test_gaps\": [\"...\"]}.
Change no other file. Do not run git."
  git checkout -q -- . && git clean -fdq -e .werkstatt/ -e .aiup-werkstatt-engine/   # the audit is read-only
  if [ -f "$F/coverage.md" ]; then
    cp "$F/coverage.md" "$F/coverage-r$ROUNDS.md"
    LAST_COVERAGE="$F/coverage-r$ROUNDS.md"
  fi
}

# verify_audit: werkstatt.py verify-audit on the last audit; its findings go to verify-r<round>.txt.
verify_audit() {
  python3 "$HELPER" verify-audit --spec "$SPEC" --matrix "$F/coverage.md" \
    --log "$F/session-audit-r$ROUNDS.jsonl" > "$F/verify-r$ROUNDS.txt" 2>&1
}

while true; do
  over_budget && finish stuck "The cost budget of \$$MAX_COST_USD for $UC is used up."

  build "$F/build-r$ROUNDS.log"
  [ ${#BUILD_COMMANDS[@]} -gt 0 ] || finish stuck "No build command: fill the Commands table of docs/architecture/stack.md."

  CODE_GAPS=""; TEST_GAPS=""
  if [ $BUILD_RC -eq 0 ]; then
    [ -n "$AUDIT_AGENT" ] || finish ready "Build and tests are green. $STACK_PLUGIN has no coverage audit, so the status moves to Implemented only." Implemented
    # -------------------------------------------------------------- G5: spec coverage (read-only)
    # Every gap costs a fix or test round, so the audit reports all of them at once; a later audit re-checks the
    # whole matrix of the previous one instead of stopping at the first new gap it finds.
    PREVIOUS=""
    [ -n "$LAST_COVERAGE" ] && PREVIOUS="The previous audit's matrix is $LAST_COVERAGE; the gaps it listed were worked
on since. Check every row of it again, and look for what it may have missed, before you decide."
    audit "$PREVIOUS"
    # An audit that says complete is checked, not trusted: a row for every step, flow, and rule, none of them open,
    # and a Read of the specification and of every file the matrix cites. One more audit gets the findings; when
    # that one cannot be verified either, the build is green but the coverage unproven, so the status moves to
    # Implemented only and the report says why.
    if [ "$(jq -r '.complete // false' "$F/coverage.json" 2>/dev/null)" = "true" ]; then
      if verify_audit; then finish ready "All gates are green." Tested; fi
      echo "The audit of round $ROUNDS said complete but could not be verified: $(paste -sd' ' "$F/verify-r$ROUNDS.txt")" >> "$F/notes.log"
      audit "$PREVIOUS
The previous audit of this round said complete, but the Werkstatt could not verify it:
$(sed 's/^/- /' "$F/verify-r$ROUNDS.txt")
Open the specification and every file you cite with the Read tool, and give every step, alternative flow, and
business rule its own row, its unit id (Step n, A<n>, BR-XXX) in the first cell."
      if [ "$(jq -r '.complete // false' "$F/coverage.json" 2>/dev/null)" = "true" ]; then
        verify_audit && finish ready "All gates are green." Tested
        finish ready "Build and tests are green, but the coverage audit's verdict could not be verified twice: $(paste -sd' ' "$F/verify-r$ROUNDS.txt") The status moves to Implemented only; run /use-case-coverage $UC before setting Tested." Implemented
      fi
    fi
    CODE_GAPS=$(jq -r '(.code_gaps // []) | map("- " + .) | join("\n")' "$F/coverage.json" 2>/dev/null)
    TEST_GAPS=$(jq -r '(.test_gaps // []) | map("- " + .) | join("\n")' "$F/coverage.json" 2>/dev/null)
    [ -n "$CODE_GAPS$TEST_GAPS" ] || CODE_GAPS="- The coverage audit gave no result; check the code against every step and rule of $SPEC."
  fi

  ROUNDS=$((ROUNDS + 1))
  [ "$ROUNDS" -le "$MAX_ROUNDS" ] || finish stuck "The gates for $UC are still red after $MAX_ROUNDS fix rounds."

  TEST_TASK=""
  if [ $BUILD_RC -ne 0 ] || [ -n "$CODE_GAPS" ]; then
    WAS_RED=$BUILD_RC
    FEEDBACK=""
    [ $BUILD_RC -ne 0 ] && FEEDBACK=$(build_feedback)
    [ -n "$CODE_GAPS" ] && FEEDBACK="$FEEDBACK
The coverage audit found these gaps in the code:
$CODE_GAPS"
    station fix "$IMPLEMENT
$ARTIFACT_LOCATIONS
$SPEC_DIFF

Fix round $ROUNDS. Change production code only, never tests.
$FEEDBACK

$RULES
When a failing test contradicts the specification or does not compile, do not change the test: leave it failing.
A separate session repairs the tests after this one."
    guard tests fix
    commit "fix round $ROUNDS"
    after_station fix "Fix round $ROUNDS of $UC"

    # A red build may be the tests' fault: a test that does not compile, or one that contradicts the specification.
    # The implementer may not touch it, so when the build is still red after the fix, the tester gets the new log.
    if [ "$WAS_RED" -ne 0 ]; then
      over_budget && finish stuck "The cost budget of \$$MAX_COST_USD for $UC is used up."
      build "$F/build-r$ROUNDS-fix.log"
      [ $BUILD_RC -eq 0 ] || TEST_TASK="Repair round $ROUNDS. The build is still red after the production code was fixed. Repair only
tests that do not compile or that contradict the specification; a test that follows the specification and fails
because the code is wrong stays as it is.
$(build_feedback)"
    fi
  fi

  if [ -n "$TEST_GAPS" ]; then
    TEST_TASK="$TEST_TASK
Add only the missing tests. The coverage audit found these gaps in the tests:
$TEST_GAPS"
  fi
  [ -z "$TEST_TASK" ] || run_tests "$TEST_TASK" "round $ROUNDS"
done
