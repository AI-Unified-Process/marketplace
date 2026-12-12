<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Measuring the Werkstatt

The skill evals (`docs/evals.md`) measure one skill at a time. The Werkstatt eval measures the whole run instead:
`run-change.sh`, with the real Claude Code and the plugins, on a use case of a small project. It answers whether
a change to the stations, the prompts, the skills, the model, the effort level, or a limit (`max_turns`,
`max_rounds`, `max_cost_usd`) makes more use cases come out right, and at what cost.

## The cases

`pipelines/werkstatt/eval/cases.json` defines each case as a project built from a pinned commit of a public
repository (the petclinic and the room booking demo), with a base state on `main` and a change on `change/eval`.
`fixture.py build <case> <dir>` builds it as a fresh repository without the source's history.

| Case | What the change branch holds | Expected |
|---|---|---|
| `rebuild-uc002`, `-uc006`, `-uc008`, `-uc009` | a Done petclinic use case with its UI layer and tests removed, set back to Approved | `ready`, the original tests pass |
| `new-uc002-room` | the room booking demo's Approved UC-002 Book Room, never built | `ready`, a test written from the specification passes |
| `removed-flow` | UC-006 implemented; the change removes alternative flow A2 from its specification | `ready`, the Cancel button is gone |
| `blocking-gap` | as `rebuild-uc009`, with a business rule that contradicts another | `blocked` with a blocking question |
| `broken-env` | as `new-uc002-room`, with no Docker daemon | not `ready`, the report names the broken environment |

## How a case is graded

From the end state, never from what the stations said. `grade.py` checks the outcome the case expects, the
build (`./mvnw verify -DskipITs`), that no specification text or agent file changed, that production code changed,
and the hidden tests: the original tests of the rebuilt use case, or the Book Room test in
`pipelines/werkstatt/eval/hidden/`. They are rewritten to reach the view by its route rather than its class, so any
class names pass. `pass` is 1 only when every check that applies holds. Cost, tokens, turns, fix rounds, and minutes
are recorded next to it. The Werkstatt's own audit verdict is recorded, not scored.

The hidden tests never reach the stations: the run and the grade are separate jobs, and the run job deletes
`pipelines/werkstatt/eval/` and the source clone before the stations start.

## Running it

**Actions → Werkstatt eval → Run workflow**, with the cases (empty: all), a variant name (`baseline`, `v1`, ...),
and the model, the effort level (empty: Claude Code's default), and the limits. The artifact `werkstatt-eval-<variant>` holds `results.jsonl`, `errors.jsonl`, and
`traces/`; put it under `.claude/hillclimb/werkstatt/<variant>/` and build the report with the `/claude-api` report
builder. A case costs up to `max_cost_usd` (default 15 USD).

Before a paid run, after a change to a case, a fixture, or the grader, run the self-check. It needs Java 25, Maven
and Docker, and no model:

```bash
python3 pipelines/werkstatt/eval/selfcheck.py /tmp/werkstatt-selfcheck
```

For every case it grades an oracle (`oracles.json`: the reference solution) and a null (nothing changed, the expected
outcome claimed). The oracle must pass and the null must fail. A case where either does not hold measures the eval,
not the Werkstatt.
