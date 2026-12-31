<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# aiup-core

`aiup-core` is the stack-independent foundation of the
[AI Unified Process](https://unifiedprocess.ai). It turns a product vision into requirements, an entity model, use
cases, and test journeys that stack-specific plugins can implement.

Use this plugin for every AI Unified Process project. It works with any programming language because its output boundary is a set of
reviewable files under `docs/`.

## Skills and workflow

| Phase        | Skill                                                         | Result                                                                       |
|--------------|---------------------------------------------------------------|------------------------------------------------------------------------------|
| Inception    | [`/requirements`](skills/requirements/SKILL.md)               | Requirements catalog derived from `docs/vision.md`                           |
| Elaboration  | [`/entity-model`](skills/entity-model/SKILL.md)               | Mermaid entity model and attribute definitions                               |
| Elaboration  | [`/use-case-diagram`](skills/use-case-diagram/SKILL.md)       | PlantUML diagram of actors and use cases                                     |
| Elaboration  | [`/business-process`](skills/business-process/SKILL.md)       | BPMN business process models (`BP-XXX`) connecting the use cases             |
| Construction | [`/use-case-spec`](skills/use-case-spec/SKILL.md)             | One detailed specification per use case                                      |
| Construction | [`/test-case`](skills/test-case/SKILL.md)                     | Executable journeys across specified use cases or BPMN process paths         |
| Any          | [`/spec-review`](skills/spec-review/SKILL.md)                 | Deterministic lint and advisory review of the specification quality          |
| Any          | [`/next`](skills/next/SKILL.md)                               | Read-only: the project state and the next command with its reason            |
| Any          | [`/open-questions`](skills/open-questions/SKILL.md)           | `docs/open_questions.md`: the questions the specification does not answer yet |
| Any          | [`/architecture-decision`](skills/architecture-decision/SKILL.md) | Architecture decision records (`ADR-XXX`), each linked to the NFRs and constraints it serves |
| Any          | [`/architecture-test`](skills/architecture-test/SKILL.md) | Architecture tests that carry the id of the `ADR-XXX` they check (ArchUnit, ArchUnitNET, dependency-cruiser), and the list of ADRs without one |
| Any          | [`/reverse-engineer`](skills/reverse-engineer/SKILL.md)       | Entity and use case documentation recovered from existing code               |
| Construction | [`/stack`](skills/stack/SKILL.md)                             | `docs/architecture/stack.md`: the layer skill for each technical layer       |
| Construction | [`/use-case-implement`](skills/use-case-implement/SKILL.md)   | A use case implemented by running the layer skills bottom-up, within the decision rights |
| Construction | [`/use-case-test`](skills/use-case-test/SKILL.md)             | The tests of a use case, from the integration layer up                       |
| Construction | [`/use-case-coverage`](skills/use-case-coverage/SKILL.md)     | Read-only coverage matrix of a use case against code and tests; `html` page |
| Construction | [`/test-case-implement`](skills/test-case-implement/SKILL.md) | The automated end-to-end test of a test case journey                         |
| Construction | [`/test-case-coverage`](skills/test-case-coverage/SKILL.md)   | Read-only coverage matrix of a test case journey; `html` page               |
| Transition   | [`/user-guide`](skills/user-guide/SKILL.md)                   | `docs/user_guide/`: one chapter per actor from the use cases at `Tested` or `Done` |
| Transition   | [`/acceptance-protocol`](skills/acceptance-protocol/SKILL.md) | `docs/acceptance/<round>.md`: the acceptance checklist; accepted use cases go to `Done` |
| Transition   | [`/release-notes`](skills/release-notes/SKILL.md)             | `docs/release-notes.md`: the use cases that reached `Done` since a Git tag   |

```text
Inception          Elaboration                             Construction                            Transition
─────────────     ───────────────────────────────────     ───────────────────────────────────     ─────────────────────
/requirements  →  /entity-model  →  /use-case-diagram  →  /use-case-spec  →  /test-case        →  /acceptance-protocol
                                                    └→  /business-process  ↗                      /user-guide
                                                                                                  /release-notes
```

The six Construction skills from `/stack` on drive the layer plugins (`aiup-flyway`, `aiup-jooq`, `aiup-jpa`, `aiup-spring-boot`,
`aiup-vaadin`, `aiup-shadleaf`, `aiup-angular`, `aiup-playwright`, `aiup-drizzle`, `aiup-nestjs`, `aiup-nextjs`, `aiup-efcore`, `aiup-dotnet`, `aiup-blazor`), which require `aiup-core` 3.16.1 or later (`aiup-flyway`: 3.12.0, `aiup-shadleaf` and `aiup-blazor`: 3.28.0): install one per layer of
your project, run `/stack` once,
then `/use-case-implement UC-001`, `/use-case-test UC-001`, and `/use-case-coverage UC-001`; a journey goes
through `/test-case-implement TC-001` and `/test-case-coverage TC-001`. `/use-case-coverage` delegates to the read-only
[`uc-coverage-layered`](skills/use-case-coverage/references/uc-coverage-layered.md) sub-agent. With a combined stack plugin, use its own
`/implement` and test skills instead; `aiup-vaadin-jooq`, `aiup-angular-jpa`, `aiup-blazor-dotnet`, and `aiup-nestjs-nextjs` are deprecated
(see the [migration guide](../docs/migration.md)).

Each skill reads the artifacts created by earlier steps. The linked `SKILL.md` files are the authoritative reference
for detailed inputs, outputs, and behavior.

## Installation

### Claude Code

```text
/plugin marketplace add ai-unified-process/marketplace
/plugin install aiup-core
```

### OpenAI Codex

```sh
codex plugin marketplace add AI-Unified-Process/marketplace
codex plugin add aiup-core@ai-unified-process-marketplace
```

### GitHub Copilot CLI

```sh
copilot plugin marketplace add AI-Unified-Process/marketplace
copilot plugin install aiup-core@ai-unified-process-marketplace
```

See [Install with Codex and GitHub Copilot](../docs/installation/codex-and-copilot.md).

### Agents without a marketplace (npx skills)

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
```

[`npx skills`](https://skills.sh) installs the skills of one plugin folder for agents
without a plugin marketplace, such as Cursor, Gemini CLI, and OpenCode. See [Agent Plugins
and manual installation](../docs/installation/other-agents.md).

## Prerequisites

For the forward workflow, create `docs/vision.md` in the target project. It should describe the product mission,
target users, goals, scope, and constraints. The marketplace provides a
[vision template](../docs/templates/vision.md).

Existing projects can begin with `/reverse-engineer` instead of a vision document.

## Inputs and generated artifacts

```text
your-project/
└── docs/
    ├── vision.md                    # maintained by the team
    ├── requirements.md              # /requirements
    ├── glossary.md                  # /requirements (domain terms and synonyms to avoid)
    ├── open_questions.md            # /open-questions (created with the first question)
    ├── entity_model.md              # /entity-model
    ├── entity_model/
    │   └── <module>.md              # /entity-model, in a project split by module
    ├── use_cases.puml               # /use-case-diagram
    ├── architecture/
    │   ├── stack.md                 # /stack (layer plugins only)
    │   ├── decision-rights.md       # /stack, on request (optional)
    │   └── decisions/
    │       └── ADR-001-*.md         # /architecture-decision
    ├── processes/
    │   └── BP-001-*.bpmn            # /business-process (optional), read by /test-case
    ├── use_cases/
    │   ├── UC-001-*.md              # /use-case-spec
    │   └── <module>/UC-001-*.md     # in a project split by module
    ├── test_cases/
    │   └── TC-001-*.md              # /test-case
    ├── user_guide/
    │   └── *.md                     # /user-guide
    ├── acceptance/
    │   └── <round>.md               # /acceptance-protocol
    ├── release-notes.md             # /release-notes
    └── spec-report.html             # /spec-review report (generated)
```

`/spec-review` checks these files against each other. Its bundled script `spec_lint.py` needs only Python and can
run as a blocking CI gate; accepted findings of an existing project go into `docs/.spec-lint-baseline.json`.
The advisory semantic review runs in the read-only [`spec-reviewer`](agents/spec-reviewer.md) sub-agent, which
judges the documents on disk with a clean context, not with what the author meant.
`/spec-review report` writes `docs/spec-report.html`: requirement coverage, the traceability matrix, and the findings
on one page. `/spec-review impact FR-014` lists what a change to a requirement, business rule, or use case affects
before anything is edited, with the trace behind each hit and the skills that carry the change through.

Review and commit these files with the source code. Layer and stack plugins consume the entity model, use case
specifications, and test journeys without depending on which coding agent produced them.

## Project structure

`aiup-core` does not impose a source-code layout. Its specification and transition skills write only to the
documentation paths above — `/spec-review` only its generated report, and the JSON result a caller asks for with
`--output` outside `docs/` — and inspect an existing source tree when `/reverse-engineer` runs; `/stack` writes the stack file
under `docs/architecture/`. The construction orchestrators `/use-case-implement`, `/use-case-test`, and
`/test-case-implement` produce code and tests by running the layer skills that
`docs/architecture/stack.md` names — the layout is theirs, not core's. A layer with a technology but no layer skill
they build and test themselves, following the project's existing code. `/use-case-coverage` and
`/test-case-coverage` only read. The installed layer plugins, or the selected combined stack plugin, detect or
document the implementation layouts they support.

## MCP servers

None. The layer and stack plugins bring the documentation servers their technologies need.

## Related documentation

- [Getting started](../docs/getting-started.md)
- [Workflow and artifacts](../docs/workflow.md)
- [Project setup](../docs/guides/project-setup.md)
- [Writing a layer skill](../docs/guides/layer-skill.md)
- [Choose a stack plugin](../README.md#choose-your-plugins)

## License

Apache-2.0 · © 2025-2026 [Simon Martinelli](https://unifiedprocess.ai) and the AI Unified Process contributors

See [LICENSE](LICENSE) and [NOTICE](NOTICE). "AI Unified Process" identifies the original
methodology; derived works must retain the NOTICE file and must not present themselves as the
official AI Unified Process.
