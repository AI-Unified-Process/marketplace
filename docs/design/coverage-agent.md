<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Coverage sub-agent

The coverage audit is a **read-only** sub-agent that checks whether a `UC-XXX` or `TC-XXX` is completely implemented
and completely tested. There are two kinds of it:

- **`aiup-core/skills/use-case-coverage/references/uc-coverage-layered.md`** — the agent of every project that combines
  layer plugins, and the one that is maintained. It has no marker table of its own: it reads the Markers table of
  `docs/architecture/stack.md`, in which every layer skill keeps its rows, so the markers it searches for are
  always those of the layers the project actually has. Its front doors are `/use-case-coverage` (a use case) and
  `/test-case-coverage` (a journey), both in `aiup-core`.
- **`agents/uc-coverage.md` of a combined stack plugin** — a copy per stack with a marker table fixed to that stack
  (`@UseCase`, `UC<id>…Test`, `describe('UC-XXX: …')`, `UC<id>…IT` / `TC<id>…IT`), behind that plugin's
  `/coverage-check`. The deprecated `aiup-blazor-dotnet`, `aiup-vaadin-jooq`, and
  `aiup-angular-jpa` ship one that goes with those plugins; the deprecated
  `aiup-nestjs-nextjs` has no audit. Without an audit, the Werkstatt moves a finished use case only to
  `Implemented`, and `/acceptance-protocol close` takes only `Tested` ones.

Either agent derives coverage units from the specification (every main success scenario step, alternative flow,
business rule, precondition, postcondition, and every NFR and constraint on its `**Requirements:**` line — for a test
case, the Flow rows, Validation items, and Postconditions), maps each onto code and tests by id marker or domain
vocabulary, and reports gaps, drift, and the justified next `**Status:**` value.

The constraints that hold this design together apply to both and must survive edits:

- **It never writes.** Its `tools:` list is `Read, Grep, Glob`, and the DO NOT section forbids editing files —
  including the specification's `**Status:**` line. A reviewer that fixes its own findings hides them.
- **No `file:line`, no `Covered`.** The evidence rule is what keeps the audit from rubber-stamping the code the
  calling agent has just written.
- **The status is set after a yes, by the front door.** After a full audit, `/use-case-coverage` and the Blazor
  `/coverage-check` ask once and then set `Implemented` or `Tested`. The verdict comes from the audit, the decision
  from the user; an implementation or test skill that set the status would confirm its own work. The agent itself
  still writes nothing. A scoped audit sets no status, and a step back stays the user's.
- **The front doors stay thin.** `/use-case-coverage`, `/test-case-coverage`, and `/coverage-check`
  are only doors to the agent: argument parsing, delegation, faithful presentation, hand-off. They must never gain
  the ability to close the gaps they report, and they must not restate the agent's checklist — that is how one would
  grow into the combined implement-and-test skill this design deliberately avoids.
- **The HTML page is rendered, not written.** With `html`, the layered front doors pass the report they have just
  presented to `use-case-coverage/scripts/coverage_report.py`, which writes `docs/coverage/<id>.html`. The agent
  stays read-only, and the script only lays the Markdown out — it escapes every character, drops no row, and adds
  no verdict — so the page and the chat cannot disagree. A page written by the model would be a second, unaudited
  rendering of the verdicts. Besides this page, a front door writes only the
  `**Status:**` line after a yes; the combined plugins' `/coverage-check` has
  no such option.
- **Drift is the user's call, and reruns are compared.** The agent names both fixes for every drift item
  (specification or code) and recommends neither; the front door asks which side is right before offering a
  command, and on a rerun in the same conversation flags verdicts that changed without a change to the
  specification or the evidence files. Guessing the side of a drift fix is what bounced work between
  `/spec-review` and the audit.

- **A change is audited by its units (#83).** For a use case that changed after its status was set, the layered
  front door passes the units the spec lint named (`units: BR-002, NFR-004`), and the agent audits only those, plus
  the alternative flows that branch from a named step. Units are not a file list: the agent still finds its own
  evidence, and judges it as strictly as in a full audit. The scoped report suggests no status, because it saw only
  part of the use case; when every unit is covered, the user accepts the state with `--update-baseline`. A full audit
  for one changed word or one new link cost a large share of a usage window. The combined plugins' agents take no
  units.

**Construction skills hand off; they never run the agent themselves.** In a layered project `/use-case-implement`
hands off to `/use-case-test`, and `/use-case-test` and `/test-case-implement` end with one hand-off line to
`/use-case-coverage UC-XXX` or `/test-case-coverage TC-XXX`, so the audit runs once, after the tests exist. In
`aiup-vaadin-jooq` and `aiup-angular-jpa`, two of the three combined plugins with an agent, every implementation and testing
skill ends with a `## Coverage Check` section the same way: the
test skills hand off to `/coverage-check UC-XXX`, and `/implement` hands off to its test skill. The third, `aiup-blazor-dotnet`, hands off
in the last step of each skill's workflow instead. This is deliberate:
every audit re-reads the specification and the code base and takes minutes, and running it inside the implementation
skill, again inside the test skill, and once more at the front door turned a two-minute construction round into
thirty. One explicit run at the end, in the agent's `both` mode, is the audit that justifies a `**Status:** Tested` —
or, for a test case, `Automated`: the agent suggests a test case only its own statuses, never `Implemented` or
`Tested` (#54). A new construction skill needs the same hand-off; do not add an in-skill audit back.

**Why two kinds.** A combined plugin knows its stack, so its agent carries the markers; a combination of layer
plugins is only known in the project, so the layered agent lives in `aiup-core` and takes the markers from the stack
file. A change to a marker is therefore made in the layer skill's `references/markers.md` (and from there in the
stack file), or, for a combined plugin, in the skill and its agent copy together — and in the Traceability table of
`docs/workflow.md` either way.

Sub-agents are Claude Code-specific and are not part of the Agent Plugins standard; every front door therefore also
tells hosts without sub-agents to run the checklist from the agent file directly.

**Why the layered agent lies in a skill folder.** `npx skills` copies skill folders only, so an agent file under
`agents/` never reached the hosts that need it as a checklist, and the audit stopped there. The file now ships with
`/use-case-coverage`, and the `agents` field of `aiup-core/.claude-plugin/plugin.json` registers it in Claude Code under
the same name, `aiup-core:uc-coverage-layered`. That field replaces the default scan of `agents/`, so it names every
agent of the plugin; `scripts/validate-plugin-manifests.sh` checks that. A short agent that loads the checklist by glob
was rejected: a glob starts in the user's project and does not reach the plugin cache reliably. `/test-case-coverage`
holds no copy: it already needs the sections and the script of `/use-case-coverage`, and says so when that skill is missing.
