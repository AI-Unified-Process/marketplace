<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# AI Unified Process Marketplace

AI Unified Process is a requirements-first workflow for taking software from a product vision to reviewed
specifications, implementation, and traceable tests. This repository distributes the workflow as portable Agent
Plugins and Agent Skills for Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI, OpenCode, and other
compatible coding agents.

[Get started](docs/getting-started.md) · [Understand the workflow](docs/workflow.md) ·
[Choose a plugin](#choose-your-plugins) · [Installation guides](#installation)

## Why AI Unified Process?

AI-assisted development often jumps from a vague prompt directly to code. AI Unified Process inserts durable,
human-reviewable artifacts between intent and implementation:

- requirements with stable identifiers;
- an explicit domain entity model;
- use cases that define user goals and behavior;
- test journeys that trace back to those use cases;
- stack-specific implementation and tests built from the reviewed specifications;
- a user guide, an acceptance protocol, and release notes derived from those same specifications.

The workflow is inspired by the phases of the
[Rational Unified Process](https://en.wikipedia.org/wiki/Rational_unified_process), adapted for coding agents and
plain-text artifacts that live with the source code.

## Workflow

```text
Inception        Elaboration                                   Construction                                    Transition
─────────────    ──────────────────────────────────────────    ────────────────────────────────────────────    ──────────────────────
/requirements →  /entity-model → /stack → /use-case-diagram →  /use-case-spec → implement → test → coverage →  /acceptance-protocol
                                          ↘ /business-process  /test-case     → automate the journey           /user-guide
                                            (optional)                                                         /release-notes
                 /spec-review at any point, /next names the next step
```

`aiup-core` owns the stack-independent path from vision to specifications. Construction continues either with
layer plugins — one per technology, combined per project — or with one of the deprecated combined stack plugins. With layer plugins, run
`/stack` once; then *implement*, *test*, and *coverage* are `/use-case-implement`, `/use-case-test`, and
`/use-case-coverage`, and *automate the journey* is `/test-case-implement`. A combined stack plugin uses its own
`/implement`, test skills, and `/coverage-check` where it ships one.

Transition hands the system over: `/acceptance-protocol` runs the user acceptance round from the test cases and sets
the accepted use cases to `Done`, `/user-guide` writes the user guide from the use cases at `Tested` or `Done`, and
`/release-notes` lists what reached `Done` since the last release.

Each step reads the files produced by earlier steps. You can review or edit an artifact before continuing, and every
later result remains traceable to the corresponding requirement or use case.

[Read about phases, artifacts, traceability, and change handling →](docs/workflow.md)

### Automated construction

The Werkstatt is a GitHub Actions workflow that builds the `Approved` use cases of a change branch through the same
skills: specification lint, implementation, tests, build, coverage audit, and fix rounds. Its result is one pull
request against the change branch, in which every finished use case has moved to `Tested`; a use case with a blocking
open question stays `Approved` and keeps only its questions. The same stations also run on your own machine with
`pipelines/werkstatt/run-local.sh`, in a worktree of their own and without a pull request.

[Read how to set up and run the Werkstatt →](docs/werkstatt.md)

## Choose your plugins

Install `aiup-core` in every project. For construction, combine **layer plugins** — one per technical layer — or add
exactly one **combined stack plugin**. Do not mix both in one project. The combined stack plugins are
deprecated: use them only in a project that already does.

### Layer plugins

Pick one plugin per layer the project has. `/stack` records the combination in the stack file,
`docs/architecture/stack.md`; `/use-case-implement UC-001` runs the layer skills bottom-up, `/use-case-test UC-001` writes
the tests from the integration layer up — from the entry layer the use case is offered through, the first layer whose
tests run in process against the real database, so the layers below need no tests of their own
(that API still gets its own contract tests when the use case is offered through it) — and `/use-case-coverage UC-001`
audits the result. A layer no plugin covers is built and tested all the same, by the conventions of the existing code.
A use case offered through only some entry
points (an administration screen without an API) says so in its `**Layers:**` line, and only those layers are built
and tested. Optional `**Mockup:**` and `**API:**` lines link the screen designs the UI layer takes its layout from
and the operations of an API contract agreed with a partner system, which the API layer builds as written.

| Plugin                                  | Layer                 | Skills                                                                                       |
|-----------------------------------------|-----------------------|----------------------------------------------------------------------------------------------|
| [`aiup-flyway`](aiup-flyway/)           | Migration             | `/flyway-schema`                                                                             |
| [`aiup-jooq`](aiup-jooq/)               | Persistence           | `/jooq-persistence`, `/jooq-persistence-test`                                                |
| [`aiup-jpa`](aiup-jpa/)                 | Persistence           | `/jpa-persistence`, `/jpa-persistence-test`                                                  |
| [`aiup-spring-boot`](aiup-spring-boot/) | Service, REST API, Client | `/spring-service`, `/spring-rest`, `/spring-client`, `/spring-service-test`, `/spring-rest-test`, `/spring-client-test` |
| [`aiup-vaadin`](aiup-vaadin/)           | UI (Flow, Hilla), E2E | `/vaadin-flow-ui`, `/hilla-ui`, `/vaadin-flow-ui-test`, `/hilla-ui-test`, `/vaadin-e2e-test` |
| [`aiup-shadleaf`](aiup-shadleaf/)       | UI (Shadleaf), E2E    | `/shadleaf-ui`, `/shadleaf-ui-test`, `/shadleaf-e2e-test`                                    |
| [`aiup-angular`](aiup-angular/)         | UI                    | `/angular-ui`, `/angular-ui-test`                                                            |
| [`aiup-playwright`](aiup-playwright/)   | E2E (TypeScript)      | `/playwright-e2e-test`                                                                       |
| [`aiup-drizzle`](aiup-drizzle/)         | Migration, Persistence | `/drizzle-schema`, `/drizzle-persistence`, `/drizzle-persistence-test`                     |
| [`aiup-nestjs`](aiup-nestjs/)           | Service, REST API     | `/nest-service`, `/nest-rest`, `/nest-service-test`, `/nest-rest-test`                       |
| [`aiup-nextjs`](aiup-nextjs/)           | UI                    | `/nextjs-ui`, `/nextjs-ui-test`                                                              |
| [`aiup-efcore`](aiup-efcore/)           | Migration, Persistence | `/efcore-schema`, `/efcore-persistence`, `/efcore-persistence-test`                         |
| [`aiup-dotnet`](aiup-dotnet/)           | Service, Client (.NET) | `/dotnet-service`, `/dotnet-client`, `/dotnet-service-test`, `/dotnet-client-test`          |
| [`aiup-blazor`](aiup-blazor/)           | UI (Blazor), E2E      | `/blazor-ui`, `/blazor-ui-test`, `/blazor-e2e-test`                                          |

| Project                     | Plugins next to `aiup-core`                                                      |
|-----------------------------|----------------------------------------------------------------------------------|
| REST API, Spring Boot, jOOQ | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`                                   |
| REST API, Spring Boot, JPA  | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`                                    |
| Vaadin Flow or Hilla, jOOQ  | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`, `aiup-vaadin`                    |
| Vaadin Flow and a REST API  | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`, `aiup-vaadin`                    |
| Shadleaf, jOOQ or JPA       | `aiup-flyway`, `aiup-jooq` or `aiup-jpa`, `aiup-spring-boot`, `aiup-shadleaf`    |
| Angular, Spring Boot, JPA   | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`, `aiup-angular`, `aiup-playwright` |
| REST API, NestJS, Drizzle   | `aiup-drizzle`, `aiup-nestjs`                                                    |
| Angular, NestJS, Drizzle    | `aiup-drizzle`, `aiup-nestjs`, `aiup-angular`, `aiup-playwright`                 |
| Next.js, NestJS, Drizzle    | `aiup-drizzle`, `aiup-nestjs`, `aiup-nextjs`, `aiup-playwright`                  |
| Next.js, Spring Boot, JPA   | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`, `aiup-nextjs`, `aiup-playwright`  |
| Blazor, EF Core             | `aiup-efcore`, `aiup-dotnet`, `aiup-blazor`                                      |

### Combined stack plugins

| Plugin                                      | Stack and responsibility                      | Construction skills                                                                                                                             |
|---------------------------------------------|-----------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------|
| [`aiup-vaadin-jooq`](aiup-vaadin-jooq/)     | Vaadin Flow or Hilla with jOOQ (deprecated)   | Flyway, implementation, Browserless or Karibu, Playwright, coverage check                                                                       |
| [`aiup-angular-jpa`](aiup-angular-jpa/)     | Angular with Spring Boot and JPA (deprecated) | Flyway, implementation, Spring Boot tests, Vitest, Playwright, coverage check                                                                   |
| [`aiup-blazor-dotnet`](aiup-blazor-dotnet/) | C# and Blazor with EF Core (deprecated)       | EF migrations, Vertical Slices, bUnit, xUnit, Playwright, coverage check                                                                        |
| [`aiup-nestjs-nextjs`](aiup-nestjs-nextjs/) | NestJS and Drizzle with Next.js (deprecated)  | Drizzle migrations, implementation, Vitest, Supertest, React Testing Library, Playwright                                                        |

The coverage audit belongs to `aiup-core`: `/use-case-coverage` and `/test-case-coverage` run the read-only
[`uc-coverage-layered`](aiup-core/skills/use-case-coverage/references/uc-coverage-layered.md) sub-agent on demand. It reports which parts of the
specification have no code or no test behind them, and which code has no specification behind it, and judges
implementation and tests together, and with `html` saves the report as a page under `docs/coverage/`; `/use-case-test` and `/test-case-implement` end by handing off to it rather than
running it themselves, so a construction round stays fast. Of the combined stack plugins, the
deprecated `aiup-blazor-dotnet`, `aiup-vaadin-jooq` and `aiup-angular-jpa` have their own `/coverage-check`; the deprecated
`aiup-nestjs-nextjs` has no audit.

`aiup-vaadin-jooq`, `aiup-angular-jpa`, `aiup-blazor-dotnet`, and `aiup-nestjs-nextjs` are deprecated in favour of the
layer plugins and will be removed with `aiup-core` 4.0.0. The [migration guide](docs/migration.md) walks an existing
project through the switch.

`aiup-core` itself ships `/requirements`, `/entity-model`, `/use-case-diagram`, `/use-case-spec`, `/business-process`,
`/test-case`, `/spec-review`, `/next`, `/open-questions`, `/architecture-decision`, `/architecture-test`, `/reverse-engineer`, for the
Transition phase `/user-guide`, `/acceptance-protocol`, and `/release-notes`, and, for layer plugins, `/stack`,
`/use-case-implement`, `/use-case-test`, `/use-case-coverage`, `/test-case-implement`, and `/test-case-coverage`.

Use only `aiup-core` when working with another implementation stack. The methodology ends at a documented boundary,
so the specifications can feed a custom implementation workflow.

## Quick start

Before installing AI Unified Process, create `docs/vision.md` in the target project. It should describe the mission, target users,
goals, scope, and constraints. A copy-ready [vision template](docs/templates/vision.md) is available.

### Claude Code

```text
/plugin marketplace add ai-unified-process/marketplace
/plugin install aiup-core
/plugin install aiup-flyway
/plugin install aiup-jooq
/plugin install aiup-spring-boot
```

This example is a REST API with Spring Boot and jOOQ; install the layer plugins of your project, or one combined
stack plugin instead.

### OpenAI Codex

```sh
codex plugin marketplace add AI-Unified-Process/marketplace
codex plugin add aiup-core@ai-unified-process-marketplace
codex plugin add aiup-flyway@ai-unified-process-marketplace
codex plugin add aiup-jooq@ai-unified-process-marketplace
codex plugin add aiup-spring-boot@ai-unified-process-marketplace
```

### GitHub Copilot CLI

```sh
copilot plugin marketplace add AI-Unified-Process/marketplace
copilot plugin install aiup-core@ai-unified-process-marketplace
copilot plugin install aiup-flyway@ai-unified-process-marketplace
copilot plugin install aiup-jooq@ai-unified-process-marketplace
copilot plugin install aiup-spring-boot@ai-unified-process-marketplace
```

Codex and Copilot CLI install no dependencies, so name every plugin. In Codex, call a skill as
`$aiup-core:requirements`; in Copilot CLI, as `/requirements`. See
[Install with Codex and GitHub Copilot](docs/installation/codex-and-copilot.md), also for Copilot in VS Code.

### Agents without a marketplace

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
npx skills add AI-Unified-Process/marketplace/aiup-flyway
npx skills add AI-Unified-Process/marketplace/aiup-jooq
npx skills add AI-Unified-Process/marketplace/aiup-spring-boot
```

[`npx skills`](https://skills.sh) installs the skills of each plugin folder straight from this repository for Cursor,
Gemini CLI, OpenCode, and other agents that cannot use this marketplace; it needs no account. It installs skills only:
add the MCP servers from the plugin's `mcp.json` yourself
([Agent Plugins and manual setup](docs/installation/other-agents.md)).

### Create the first artifacts

Run the core skills in the target project:

```text
/requirements
/entity-model
/use-case-diagram
/use-case-spec UC-001
```

Agents that do not expose skills as slash commands can invoke them by intent, for example: "Create the requirements
catalog from `docs/vision.md`" or "Specify UC-001".

[Follow the complete getting-started guide →](docs/getting-started.md)

## Generated artifacts

The stack-independent workflow creates a shared documentation contract:

```text
docs/
├── vision.md                         # maintained by the team
├── requirements.md                   # /requirements
├── glossary.md                       # /requirements (domain terms and synonyms to avoid)
├── entity_model.md                   # /entity-model
├── use_cases.puml                    # /use-case-diagram
├── processes/
│   └── BP-001-*.bpmn                 # /business-process (optional), read by /test-case
├── use_cases/
│   └── UC-001-*.md                   # /use-case-spec
├── test_cases/
│   └── TC-001-*.md                   # /test-case
├── open_questions.md                 # /open-questions and the skills that find a gap (created with the first question)
├── user_guide/                       # /user-guide: one chapter per actor, from the use cases at Tested or Done
├── acceptance/
│   └── release-1.4.md                # /acceptance-protocol: one protocol per acceptance round
├── release-notes.md                  # /release-notes: what reached Done, newest version first
└── architecture/
    ├── stack.md                      # /stack (layer plugins only): layer → technology → skill → test skill
    └── decisions/
        └── ADR-001-*.md              # /architecture-decision, each linked to the NFRs and constraints it serves
```

Stack plugins consume these files and place generated code and tests according to the conventions of the target
project. Their READMEs document the supported layouts and exact prerequisites.

## Existing applications

Start an undocumented application with:

```text
/reverse-engineer
```

The skill inspects entry points, domain models, schema, authentication, and integrations, then proposes an entity
model, use case diagram, and individual use case specifications. It reports behavior it cannot classify so the team
can review gaps before adopting the result as a baseline.

## Installation

- [Claude Code](docs/installation/claude-code.md) — add the marketplace and install plugins directly.
- [Codex and GitHub Copilot](docs/installation/codex-and-copilot.md) — add the marketplace and install plugins directly.
- [Agent Plugins and manual setup](docs/installation/other-agents.md) — `npx skills`, direct packages, skill
  locations, MCP examples, and host-specific caveats.

Every plugin directory contains:

- a Claude Code manifest and MCP configuration;
- an Agent Plugins v1.0.0 `plugin.json` and `mcp.json`;
- portable Agent Skills under `skills/`;
- sub-agent definitions under `agents/`, where the plugin ships one (the coverage auditor of `aiup-core` lies in the
  `use-case-coverage` skill folder).

CI keeps the two plugin manifest formats and their MCP definitions in sync, and verifies that every
skill and document carries its copyright header and that each plugin ships `LICENSE` and `NOTICE`.

## Documentation

| Guide                                                        | Contents                                                                                     |
|--------------------------------------------------------------|----------------------------------------------------------------------------------------------|
| [Getting started](docs/getting-started.md)                   | Select plugins, prepare a vision, install AI Unified Process, and create the first artifacts |
| [Workflow and artifacts](docs/workflow.md)                   | Phases, traceability, artifact ownership, changes, and legacy projects                       |
| [Migration guide](docs/migration.md)                         | Moving a project from a deprecated combined stack plugin to the layer plugins                |
| [Werkstatt](docs/werkstatt.md)                               | Building the approved use cases of a change branch in GitHub Actions or on your machine      |
| [Werkstatt architecture](docs/werkstatt-architecture.md)     | The concept behind the Werkstatt: stations, gates, and the andon cord                        |
| [Running the evals](docs/evals.md)                           | For maintainers: running a plugin's eval scenarios with `claude plugin eval`, locally or in GitHub Actions |
| [Generation workflow versioning](docs/generate-workflow-versioning.md) | For maintainers: how the shared workflows are released behind the `v1` tag          |
| [Project setup](docs/guides/project-setup.md)                | Recommended project documentation tree and agent guidance                                    |
| [Writing a layer skill](docs/guides/layer-skill.md)          | The contract a team's own layer skill fulfils to run under `/use-case-implement`             |
| [Vision template](docs/templates/vision.md)                  | Starting point for `docs/vision.md`                                                          |
| [CLAUDE.md template](docs/templates/CLAUDE.md)               | Stack-neutral repository instructions for Claude Code                                        |
| [Complete tutorial](https://unifiedprocess.ai/tutorial.html) | Book Library example from the vision to a tested app, with `aiup-core` and the layer plugins for Flyway, jOOQ, Spring Boot, and Vaadin |

Detailed skill behavior is documented in each plugin's `skills/*/SKILL.md`. Those files are the authoritative source
for inputs, outputs, safety constraints, and execution steps; READMEs provide navigation and concise summaries.

## Repository layout

```text
marketplace/
├── aiup-core/
├── aiup-vaadin-jooq/
├── aiup-angular-jpa/
├── aiup-blazor-dotnet/
├── aiup-nestjs-nextjs/
├── aiup-drizzle/
├── aiup-nestjs/
├── aiup-nextjs/
├── aiup-efcore/
├── aiup-dotnet/
├── aiup-blazor/
├── aiup-flyway/
├── aiup-jooq/
├── aiup-jpa/
├── aiup-spring-boot/
├── aiup-vaadin/
├── aiup-shadleaf/
├── aiup-angular/
├── aiup-playwright/
├── docs/
├── pipelines/
└── scripts/
```

## Learn more

Visit [unifiedprocess.ai](https://unifiedprocess.ai) for the broader methodology.

## License

Licensed under the [Apache License 2.0](LICENSE).

## Copyright and trademark

Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors. The skills and documentation
are licensed under Apache 2.0. "AI Unified Process" identifies the original methodology by Simon Martinelli
([unifiedprocess.ai](https://unifiedprocess.ai)). You may fork and modify this work under the license terms,
but derived works must keep the [NOTICE](NOTICE) file and may not present themselves as the official
AI Unified Process. If you build on it, please say so and link to this repository.
