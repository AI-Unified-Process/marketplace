<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Spec review

`/spec-review` has two parts, and the split is the design:

- **Part A, `skills/spec-review/scripts/spec_lint.py`** — deterministic, Python standard library only, the only
  part that may fail a build. It checks what connects the documents (diagram ↔ spec files, unique ids, resolving
  `FR-`/`UC-xxx BR-yyy`/TC/process references, FR coverage, requirement status against the linking use cases, BPMN
  activity mapping, a use case's actors against the diagram's links, copied rule text, weak words, glossary Avoid
  synonyms) plus a baseline file (`docs/.spec-lint-baseline.json`) for brownfield projects.
  It does **not** copy the per-file checks or the BPMN parser: it imports `validate_use_case.py` and
  `bpmn_paths.py` at runtime from one fixed path each in the sibling skill folders (`use-case-spec/`, `test-case/`,
  with the host prefix of its own folder, such as `tessl__`). It never searches with a glob and executes what
  matches: Snyk rated that an unexpected code-loading surface (E004, critical). A sibling that fails to import is
  reported on stderr, not swallowed. It reports an INFO finding when one is missing. Keep one copy of each script.
  `--trace` prints the traceability matrix (requirement → use case → business rules → test cases, test case →
  process → use cases) and a requirement coverage summary (linked → in a test case → Verified, with the gaps by
  id) from the same parsed documents instead of findings; `--report` prints all of it plus the findings as one
  self-contained HTML page. The script writes no file; `/spec-review report [ID]` redirects `--report` into
  `docs/spec-report.html`. `--impact ID...` walks the same graph transitively from a change (requirement → use
  cases → citing, including, and extending use cases → processes → test cases, requirement → ADRs) and prints each
  affected element with its shortest trace. Edges back up (use case → its requirements, process → its use cases,
  ADR → its requirements) count only from a changed element; otherwise one change would reach the whole catalog.
  `/spec-review impact` adds the untraced, advisory part and the hand-offs, so change impact analysis needs no skill
  and no parser of its own. `--next` prints the project state and the next command for `/next`; see
  [Next step](next.md).
- **Part B, the read-only sub-agent `aiup-core/agents/spec-reviewer.md` with `references/review-checklist.md`** —
  the semantic review (contradictions, reworded duplicates, wrong level, completeness, testability, ambiguity,
  entity-model consistency, trigger and preconditions, actors, missing NFR and constraint references). Its findings
  are `warning`/`info` only and never block.
- **A sub-agent, for the same reasons as the coverage audit.** `/spec-review` usually runs right after
  `/use-case-spec`, in the same conversation. Inline, the agent that wrote the use case reviews it, and it reads what
  it meant, not what it wrote. The sub-agent starts with a clean context and judges only the files on disk; its tools
  are `Read, Grep, Glob`, so it cannot edit what it reviews; and on a whole-project review the documents it reads stay
  out of the main conversation. The skill stays the front door: it runs the lint (the agent has no Bash) and passes
  only the scope and the lint output, never a summary, the author's intent, or the findings of an earlier run, which
  would anchor the review. The verdict, the JSON result, the comparison of repeated runs, and the hand-offs stay in
  the skill. One agent reviews the whole scope: contradictions and duplicates live across files, so one agent per use
  case would miss them. The checklist stays in the skill folder, not in the agent, because hosts that install one
  skill folder at a time have no `agents/`: there the skill follows the checklist inline.
- **Converges.** The verdict states **Ready for Approved** (lint exit 0, no open semantic warning); `info`
  findings get no fix command, and a repeated run in the same conversation reports what changed since the last one
  instead of a fresh list. Without this, every fix is followed by a review that finds the next thing.
- **Not pushy.** A review that lists many warnings, asks after every report whether to run the fix, and turns each
  second opinion into another round wears the author down more than it helps. So a finding is `warning` only when the
  reviewer names its consequence for the implementation or the tests, and a case no document gives a reason for
  (a concurrent change, a timeout) is no finding at all; the severity of a checklist section is the most its findings
  can get. A finding new on unchanged text in a repeated run is shown as `info`, so it neither changes the verdict nor
  asks for another round. The report ends with one **Next** line, one command per document that owns findings, and
  no question; with a `yes` it names only the status step.
- **Few rounds.** Besides the non-determinism, three causes sent one use case through many rounds of
  `/use-case-spec` and `/spec-review`: the review reported the findings it ranked highest and left the rest for the next run;
  a fix added a flow or a rule that needed something of its own; and the writer never saw the reviewer's checklist.
  So Part B works through every checklist section in one pass and reports all it finds, a finding whose fix adds
  text says what that text needs, and a lint finding no longer stops the semantic check of the rest of its element.
  `/use-case-spec` reads the same checklist by glob (one copy) and checks the text it wrote, and every element a fix
  changed or added, before it hands off. That self-check does not replace the review: the writer judges its own
  text, the reviewer also reads across use cases, and the reviewer still never fixes.
- **Read-only.** Like the coverage audit, the skill never edits a specification, the glossary, or the baseline. It
  writes two generated files and nothing else: the page `docs/spec-report.html`, on `/spec-review report` alone, and,
  when the caller passes `--output <file>`, the semantic findings and the verdict as JSON in the file the caller
  names, which must lie outside `docs/`. The lint findings are not in it; the caller runs
  `spec_lint.py --format json` itself. It
  hands off to `/use-case-spec`, `/requirements`, `/use-case-diagram`. It stays in `aiup-core` because it reads only
  `docs/`; comparing specifications with code is `/use-case-coverage` (layer plugins) or a combined stack's
  `/coverage-check`.

A link is not evidence, so the coverage does not treat it as such. An `Obsolete` test case verifies nothing and does
not count. An NFR or constraint no use case links is listed as system-wide, outside the count: the lint calls that
fine, so a coverage figure that counts it as a gap could never reach 100 %.

The same holds the other way round. A system-wide quality (availability, any performance requirement — a response
time, a throughput, a number of concurrent users, even one that names a single screen —, transport encryption) linked on every `**Requirements:**` line does not become use-case coverage: no test of one use
case can observe it, so every linking use case stays partial in `/use-case-coverage`, and the requirement turns
`Verified` through use case statuses that never tested it. So `/use-case-spec` links only an NFR or constraint that sets a
limit a test of the use case can check, and the semantic review reports a system-wide one that is linked anyway. What
realizes a system-wide one is an architecture decision, so the coverage names the ADRs that link it, or `no ADR`: that
is where such a requirement can be seen to be missing, without a lint rule, because whether it needs a decision is
the team's call. `UC_NO_REQUIREMENT` is the way back up,
a use case nothing justifies, and only INFO because `/reverse-engineer` writes such use cases.

`SPEC_CHANGED_AFTER_STATUS` covers the other way evidence decays: `Verified` is derived from a status, and a status
says nothing about text written after it. The commit that gave the use case its current status stands for the moment it
was set, because no other date exists; a stamp in the specification would be one more thing to maintain. The history
is followed across a move: a commit that only moves the file into a module folder adds the `**Status:**` line at the
new path without setting anything, so the last commit touching that line would forget every change made before the
move. So the check
needs Git and finds nothing without history, never a false alarm. It stays WARN, and it never sets a status back:
a change may be wording only, and that is for a person to judge. Value columns of the catalog do not count, because a
new priority changes nothing a test verifies. The message carries a digest of the text, so a baseline entry accepts
this state and not every later one. Test results stay out: reading them would tie a stack-agnostic script to each
stack's report format (see #43). The check also covers `Reviewed`: that status stands for a review that said ready,
and a review says nothing about text written after it either, so `/next` asks for the review again (#66).

It covers `Approved` for the same reason: the product owner approved one text, and without the check the next run
built another. `/use-case-spec` sets a `Reviewed` or `Approved` use case back to `Draft` when it changes the content,
as `/test-case` does with a changed Flow; the check finds the edits made by hand. The price is that an answered open
question written into an `Approved` use case needs a new approval, because it changed the approved text. The `Draft`
has to be committed: the check reads the Git history, and `Approved` to `Approved` shows no new approval. From
`Implemented` on no skill sets the status back, because the change may be wording only, and a new status would move
the commit the narrowed audit compares with.

The check names what changed, element by element, keyed like the units of the coverage audit (`Step 3`, `A2 new`,
`BR-001`, `Pre-1`, `requirement link +NFR-004`, `NFR-004 in the catalog`), and at `Implemented` or later the units
an audit of the change has to cover (#83). Saying only that something changed sent every edit, one word or one new
link, through a full audit of the whole use case, a large share of a usage window for a change a person can judge in
seconds. So a person judges first, and accepts a change of wording only with `--update-baseline`, without an audit;
the script cannot tell "must" from "must not", and it does not try. Otherwise the audit runs on the units the change
reaches. A changed step brings the alternative flows whose trigger names it. The whole use case is reached when a
step is added or removed (the steps after it are renumbered), when a pre- or postcondition is removed (the ones after
it move up), when a field outside the units changes (Goal, Trigger, an actor, Layers, a mockup), and when a
functional requirement is linked or rewritten, because the steps realize it and no unit stands for it. A new NFR or
constraint link is a real change, not wording: since #84 a use case links only one whose limit its tests can check,
so it reaches the audit of that requirement. A removed link reaches nothing. Naming the change changes the message,
and with it the baseline fingerprint of this code: an accepted state from before is reported once more and accepted
again.

The review's verdict is not stored. The semantic part is advisory and not deterministic, and a receipt of it would be
a second record of the state next to the status, outside the specification and outside Git's history of it. The
author records a ready verdict by setting `Draft` to `Reviewed`; that keeps `/spec-review` read-only, and the status
remains the one memory that `/next`, the Werkstatt, and the coverage audits share.

The glossary (`docs/glossary.md`, columns `Term | Definition | Avoid`) is written by `/requirements` from the
template `skills/requirements/references/glossary.md`; `/use-case-spec` and `/reverse-engineer` use its terms.
Business rules stay numbered per use case, so "defined once" means no rule text copied between use cases, not
globally unique rule ids. There is deliberately no syntax for entity references in use cases; entity consistency
is judged from context in Part B.
