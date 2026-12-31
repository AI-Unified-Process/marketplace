---
name: use-case-coverage
description: >
  Audits an already-implemented use case (UC-XXX) against its
  specification and reports a coverage matrix: which main success scenario
  steps, alternative flows, business rules, preconditions, and postconditions
  have code and tests behind them, which are still open, and which code or
  tests have drifted away from the specification. Use when the user asks to
  "check coverage", "is UC-001 fully implemented", "is
  UC-001 completely tested", "audit the use case", "show me the coverage
  matrix", "what is still missing for UC-001", or
  "can I set the status to Tested". This is specification coverage, not line
  coverage. It reports only (`html`: also a page); sets a status only on a yes.
  Units after the id (UC-003 BR-002) scope it to a changed spec.
  For projects that record layer plugins in docs/architecture/stack.md; aiup-blazor-dotnet,
  aiup-vaadin-jooq and aiup-angular-jpa use /coverage-check. To close the gaps instead,
  use /use-case-implement or /use-case-test. A TC-XXX journey is
  /test-case-coverage.
---

<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Coverage Check (layered)

## Instructions

Audit the use case $ARGUMENTS (`UC-XXX`) against the code
and tests that are supposed to realize it, and report the result.

This skill is the front door to the read-only `uc-coverage-layered` sub-agent of `aiup-core`. The audit
checklist — how coverage units are derived, which markers to search for, how each unit is judged —
lives in [references/uc-coverage-layered.md](references/uc-coverage-layered.md) in this skill's folder, the file Claude Code
loads as that sub-agent, and is **deliberately not repeated here**, so the two cannot drift apart. Your job is argument parsing, delegation, faithful
presentation of the report, and offering the next step.

The report is the deliverable. **You do not fix what it finds.**

## Arguments

Everything is parsed out of `$ARGUMENTS`; the tokens may appear in any order.

| Token                                                      | Meaning                                                                    |
|------------------------------------------------------------|----------------------------------------------------------------------------|
| `UC-001`, `UC001`, `uc 1`, or a path to a specification    | the artifact to audit — normalize to `UC-001`, zero-padded to three digits |
| `TC-001`, `TC001`                                          | a journey — hand off to `/test-case-coverage TC-XXX`                       |
| `implementation`, `impl`, `code`                           | mode `implementation`                                                      |
| `tests`, `test`                                            | mode `tests`                                                               |
| `both`, or no mode token at all                            | mode `both` (the default)                                                  |
| `wip`, `--wip`, `work in progress`, `in progress`, `draft` | pass the work-in-progress qualifier through                                |
| `html`, `--html`                                           | also write the report as HTML — see [HTML Report](#html-report)            |
| `Step 3`, `A1`, `BR-002`, `Pre-1`, `Post-S-1`, `Post-F-1`, `NFR-004`, `C-001` | a scoped audit of those units of one use case — see [Scoped Audit](#scoped-audit) |
| two or more ids                                            | a bounded sweep of exactly those ids                                       |
| nothing                                                    | see [Sweeps](#sweeps)                                                      |

Three parsing rules carry weight:

- **A mode is only narrowed by a standalone qualifier token.** In a sentence — "is UC-001 fully
  implemented?" — the word *implemented* is prose, not a mode: run `both`. Silently narrowing to
  `implementation` recreates the very gap this skill exists to close.
- **State the resolved arguments in one line before delegating** (`Auditing UC-001, mode both.`),
  so a wrong parse costs one rerun instead of producing a wrong verdict.
- If the id resolves to no file `docs/use_cases/**/UC-XXX-*.md` (module subfolders included), list the near matches
  and ask. Never audit against a specification you inferred from code.

## Workflow

1. Parse `$ARGUMENTS` into the id or ids, the mode, the work-in-progress flag, the units, and the `html` flag. With no
   id, go to [Sweeps](#sweeps).
2. Confirm the specification exists: `docs/use_cases/**/UC-XXX-*.md`.
   Stop and ask if it does not.
3. State the resolved arguments in one line.
4. Delegate the audit — see [Delegation](#delegation).
5. Present the returned report unchanged. When this conversation already holds an audit of the same id and mode,
   add the comparison — see [Repeated Runs](#repeated-runs).
6. With `html`, write the page — see [HTML Report](#html-report).
7. Offer the gap-closing commands — see [After the Report](#after-the-report). Then stop.

## Delegation

Hand the audit to the read-only `uc-coverage-layered` sub-agent of `aiup-core` (it may appear as
`aiup-core:uc-coverage-layered`). Pass exactly the id, the mode, and — when they apply —
`work in progress` and the units, and nothing else:

```text
UC-001 both
UC-001 tests
UC-001 implementation work in progress
UC-003 both units: BR-002, NFR-004
```

Do not add a summary of the specification, a list of the files you believe implement it, or what
you expect the answer to be. The agent must find its own evidence; a caller-supplied file list is
the fastest way to turn an audit into a rubber stamp.

Present the report as it came back — the heading, the score line, the full matrix, `### Gaps`,
`### Drift`, `### Open questions`, and `### Suggested status`. Do not summarize it into prose, do
not drop the covered rows to save space, and do not change a verdict. The matrix is the
deliverable; if you disagree with a verdict, say so underneath it and leave the row alone.

## Scoped Audit

A full audit re-checks every unit of the use case. When a use case at `Implemented` or later changed after its status
was set, `/spec-review` (`SPEC_CHANGED_AFTER_STATUS`) and `/next` name the units the change reaches, and the user may
pass them: `/use-case-coverage UC-003 BR-002 NFR-004`.

- Units are the unit ids of the audit: `Step n`, `A<n>`, `BR-XXX`, `Pre-n`, `Post-S-n`, `Post-F-n`, an `NFR-XXX` or
  `C-XXX` the use case links. Accept `step 3` as `Step 3`. A functional requirement is no unit: the steps realize
  it, so an `FR-XXX` token means the full audit; say so in the line of resolved arguments.
- Only with exactly one id. With two or more ids and units, ask which id the units belong to.
- State them in the line of resolved arguments (`Auditing UC-003, mode both, units BR-002, NFR-004.`) and pass them
  as `units: …`. The agent still finds its own evidence; the units narrow what it audits, not where it looks.
- The report is partial: its matrix has the named units only, and it suggests no status. When every unit is
  `Covered` or `n/a`, the status holds for this change: the user accepts the state with
  `spec_lint.py --update-baseline` (the `/spec-review` skill's script), which clears the finding until the next
  change. Offer the command; do not run it. A gap sets the status back, as after a full audit.
- When the user is unsure what the change reaches, or the agent reports that it reaches more than the named units,
  offer the full audit.

## HTML Report

With `html` (or when the user asks for the report as HTML), render the report you have just presented — the agent's
report exactly as it came back, plus your "Since the last run" section when there is one, and nothing else — with the
bundled script, passing it on standard input:

```bash
python3 scripts/coverage_report.py --out docs/coverage/UC-001.html <<'REPORT'
<the report, verbatim>
REPORT
```

The path is relative to this skill's folder; `--out` is relative to the project root. Always write
`docs/coverage/UC-XXX.html`, one page per id, replacing the previous page of that id; another file name only when the
user names one. The script, not you, writes the HTML: do not write or edit the page by hand, and do not add a remark of
yours to the report before passing it, so the page shows the same verdicts as the chat. Your disagreement with a
verdict stays in the chat, below the report.

The page is self-contained (no external assets): the score as tiles, the matrix with a badge per verdict and a filter
for the open rows, the sections as written, a link to the specification, and the date and commit it was generated on.
After writing it, say where it is in one line; do not repeat the matrix. In a sweep, write one page per audited id,
never one for a triage row. Whether to commit `docs/coverage/` or add it to `.gitignore` is the user's call. Apart from
the status line after a yes, this page is the only file the skill writes, and only with `html`.

## After the Report

- Turn each gap into the command that closes it, narrowed to the layer the gap is in when the report
  names one: `/use-case-implement UC-XXX` (or `/use-case-implement UC-XXX service`) for implementation gaps,
  `/use-case-test UC-XXX` for test gaps — narrowed to a layer below the integration layer of
  `docs/architecture/stack.md` (`/use-case-test UC-XXX service`) only when the report says the unit is unreachable from
  it — `/stack` when the report says `docs/architecture/stack.md` or its
  Integration layer table is missing, and a rerun of the layer skill named in the Layers table when the report says its Markers rows
  are missing (the layer skills own those rows; `/stack` adds only the `All` row; a test skill below
  the integration layer that never ran has none to add, and neither has the skill of a Client or entry layer no use
  case has needed yet — the report does not list those). Offer them; run one only if the user says yes.
- Drift is not a gap with a known fix. For each drift item, ask the user which side is right — the
  specification (`/use-case-spec UC-XXX` adds the behaviour) or the code (`/use-case-implement` removes it) —
  and offer only the command that matches the answer. Never pick a side yourself: changing the
  specification to match the code, or the code to match the specification, without that decision
  is what sends `/spec-review` and `/use-case-coverage` round in circles.
- Do not close gaps yourself, and do not close one "quickly because it is only one line". A
  one-line fix from the auditor is still an unreviewed change to a verdict you have just issued.
- The agent cannot run builds or tests; you can. Before repeating a `Tested` suggestion, say whether
  the suite passes: when this conversation holds a test run made after the last change to the code or
  the tests, name its result; otherwise offer to run the test commands of the Commands table in
  `docs/architecture/stack.md` and run them only if the user says yes. Ask the user only when neither
  is possible. A red or unknown run keeps the suggestion at `Implemented`.
- Pass the `### Suggested status` on, and name the line that would change. When all of this holds, ask once whether to
  set it: a full audit of the use case (not scoped, not work in progress), `Implemented` or `Tested` suggested, a
  value ahead of the current one, and the current one at `Approved` or later; for `Tested` also a green run of the test suite. In a sweep, ask once for
  all of them. After a yes, change the value of the first `**Status:**` line only, in the language of the
  specification (`Implementiert`, `Getestet`), and remind the user to commit it. Without a yes, or when no one can
  answer, leave the line alone. Every other status, and any step back, stays the user's to set. This holds for use cases only:
  a test case's status (`Automated`) is never offered to be set. After a scoped audit, see
  [Scoped Audit](#scoped-audit).
- Open questions are not yours to close: offer `/open-questions answer OQ-XXX` for an `Open` one
  and the skill that resolves an `Answered` one, and never record a gap of the report as a question.

## Repeated Runs

The agent starts from scratch every time and does not know its previous verdicts; you do. When
this conversation already holds a report for the same id, mode, and units, add one section under the
report — the matrix itself stays exactly as the agent returned it:

```markdown
### Since the last run

- Closed: BR-002, A1
- New: A3 — `PersonForm.java` changed since the last run
- Changed without a change: Step 4 Covered → Partial; neither the specification nor the files
  named in the row changed
- Still open after a fix aimed at it: Post-S-1
```

- A verdict that changed although neither the specification nor the evidence files changed is the
  auditor's judgment wobbling, not new work. Say so, and ask the user whether to act on it; do not
  offer a command for it.
- A gap still open after a fix aimed at it: do not offer the same command again. State what the
  auditor wants and what the code does, and ask the user to settle it — it may be the
  specification that needs to change, which is a decision, not a gap.
- When every unit is `Covered` or `n/a`, the audit is finished. Do not suggest a further run.

## Hosts without sub-agents

Sub-agents are Claude Code-specific and are not part of the Agent Plugins standard. Where the host
has none, or does not list `uc-coverage-layered`, read [references/uc-coverage-layered.md](references/uc-coverage-layered.md) in
this skill's folder and follow it yourself, start to finish, as an instruction document; its
checklist does not depend on Claude Code. If it is not there, the installation is incomplete: say so
rather than improvising an audit from memory. The checklist *is* the skill.

Running it inline costs you the agent's tool restriction and its clean context, so two rules apply
on top of it: re-read the specification and the code from disk instead of relying on what you
remember writing earlier in the conversation, and treat the agent's `## DO NOT` as binding on
yourself — above all "no `file:line`, no `Covered`".

## Sweeps

With no id: if the conversation has just been working on a specific `UC-*`, propose that
one and ask. Otherwise list what is there — a glob for `docs/use_cases/**/UC-*.md` plus a grep
for the `**Status:**` line — and ask which to audit. Do not audit everything by default.

When the user does ask for a sweep ("all", "every use case", "sweep"), it is **a triage pass, not
thirty audits**:

1. **Pre-pass, no sub-agents at all.** For every specification collect id, title, and `**Status:**`,
   plus one tree-wide grep for the literal id to see whether *any* implementation marker and *any*
   test marker exist. Two or three tool calls for the whole project.
2. **Publish that table first.** It already answers the common question — which use cases have
   nothing behind them — at zero audit cost.
3. **Then rank and cap.** Full audits go only to the suspicious rows: the status claims
   `Implemented` or `Tested` but a marker is missing, or the status is `Approved` while markers
   exist (a status lagging behind the code). Default cap: **five full audits per invocation**. The
   audits are read-only and independent: run them in parallel where the host allows.
4. **Ask before exceeding the cap, naming the number** — "30 use cases, 7 look suspicious. Audit
   those 7 now, or name the ones you want?" Never silently run 30.
5. The deliverable is the summary table plus the full matrices only for the ones actually audited,
   and a line naming the ids that were skipped so nobody mistakes a triage row for an audit. Never
   audit the same id twice in one invocation.

## DO NOT

- Do not write or edit code, tests, or specifications. You write two things and no others: the HTML page of
  [HTML Report](#html-report), only with `html`, and the value of the `**Status:**` line, only after the user's yes
  (see [After the Report](#after-the-report)).
- Do not restate or paraphrase the agent's audit checklist in this file; `references/uc-coverage-layered.md`
  owns it.
- Do not soften, upgrade, or drop a verdict, and do not present a summary in place of the matrix.
- Do not tell the agent what you expect it to find.
- Do not claim that a build or a test suite was run.
- Do not audit every use case without being asked, and do not exceed the sweep cap without
  confirmation.
