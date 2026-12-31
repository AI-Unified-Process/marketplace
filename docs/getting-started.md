<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Getting started

AI Unified Process turns a product vision into reviewed specifications, implementation, and traceable tests.
Use `aiup-core` for the stack-independent analysis workflow and add the layer plugins of your stack, or one combined
stack plugin, for implementation.

## 1. Choose your plugins

Every project needs [`aiup-core`](../aiup-core/): requirements, entity model, use cases, test journeys, reverse
engineering, and the construction orchestrators for layer plugins. For construction, choose one of two forms.

**Layer plugins** — one plugin per technical layer, combined to fit the project. A REST API with Spring Boot and jOOQ
needs `aiup-flyway`, `aiup-jooq`, and `aiup-spring-boot`; add `aiup-vaadin` for a Vaadin UI, `aiup-shadleaf` for
server-rendered pages with Spring MVC and Thymeleaf, or `aiup-angular` and
`aiup-playwright` for an Angular UI; take `aiup-jpa` instead of `aiup-jooq` for JPA.

| Plugin                                     | Layer                                         |
|--------------------------------------------|-----------------------------------------------|
| [`aiup-flyway`](../aiup-flyway/)           | Migration: Flyway SQL migrations              |
| [`aiup-jooq`](../aiup-jooq/)               | Persistence: jOOQ                             |
| [`aiup-jpa`](../aiup-jpa/)                 | Persistence: JPA/Hibernate                    |
| [`aiup-spring-boot`](../aiup-spring-boot/) | Service, REST API, and client: Spring Boot    |
| [`aiup-vaadin`](../aiup-vaadin/)           | UI: Vaadin Flow or Hilla, with Playwright E2E |
| [`aiup-shadleaf`](../aiup-shadleaf/)       | UI: Shadleaf, with Playwright E2E             |
| [`aiup-angular`](../aiup-angular/)         | UI: Angular                                   |
| [`aiup-playwright`](../aiup-playwright/)   | E2E: Playwright for TypeScript                |
| [`aiup-drizzle`](../aiup-drizzle/)         | Migration and persistence: Drizzle ORM        |
| [`aiup-nestjs`](../aiup-nestjs/)           | Service and REST API: NestJS                  |
| [`aiup-nextjs`](../aiup-nextjs/)           | UI: Next.js App Router                        |
| [`aiup-efcore`](../aiup-efcore/)           | Migration and persistence: EF Core            |
| [`aiup-dotnet`](../aiup-dotnet/)           | Service and client: .NET                      |
| [`aiup-blazor`](../aiup-blazor/)           | UI: Blazor, with Playwright E2E               |

**Combined stack plugins** — one plugin for a fixed combination. Install exactly one, and no layer plugins next to it.

| Plugin                                         | Use it for                                                                    |
|------------------------------------------------|-------------------------------------------------------------------------------|
| [`aiup-vaadin-jooq`](../aiup-vaadin-jooq/)     | Vaadin Flow or Hilla with jOOQ (deprecated: use the layer plugins)            |
| [`aiup-angular-jpa`](../aiup-angular-jpa/)     | Angular with a Spring Boot/JPA backend (deprecated: use the layer plugins)    |
| [`aiup-blazor-dotnet`](../aiup-blazor-dotnet/) | Blazor and EF Core on .NET 10 (deprecated: use the layer plugins)             |
| [`aiup-nestjs-nextjs`](../aiup-nestjs-nextjs/) | NestJS/Drizzle and Next.js App Router (deprecated: use the layer plugins)     |

Install only `aiup-core` when you want to use the analysis workflow with an unsupported implementation stack. A project
that already uses a combined stack plugin follows the [migration guide](migration.md).

## 2. Prepare the product vision

Create `docs/vision.md` in the project where AI Unified Process will run. Describe the problem, target users, goals, scope, and
constraints. Start from the [vision template](templates/vision.md) if the project does not have one yet.

The quality of the requirements catalog depends on the quality of this input. Prefer concrete goals and explicit
non-goals over a long feature wish list.

## 3. Install the plugins

### Claude Code

```text
/plugin marketplace add ai-unified-process/marketplace
/plugin install aiup-core
/plugin install aiup-flyway
/plugin install aiup-jooq
/plugin install aiup-spring-boot
```

Install the layer plugins of your stack. The combined stack plugins are deprecated. See the full
[Claude Code installation guide](installation/claude-code.md).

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
[Install with Codex and GitHub Copilot](installation/codex-and-copilot.md), also for Copilot in VS Code.

### Agents without a marketplace

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
npx skills add AI-Unified-Process/marketplace/aiup-flyway
npx skills add AI-Unified-Process/marketplace/aiup-jooq
npx skills add AI-Unified-Process/marketplace/aiup-spring-boot
```

`npx skills` installs the skills of each plugin folder straight from this repository for Cursor, Gemini CLI, OpenCode,
and other agents that cannot use this marketplace, without an account. It installs skills only; see
[Agent Plugins and manual installation](installation/other-agents.md) for the MCP servers, for a manual setup, and for
loading a plugin directory directly.

## 4. Run the core workflow

Start the coding agent in the target project and create the analysis artifacts in order:

```text
/requirements
/entity-model
/use-case-diagram
/use-case-spec UC-001
```

Run each command in a new session of the coding agent: every skill reads its input from the files under `docs/`, and
a long session that compacts its context loses detail. Review every generated file before continuing. The artifacts are deliberately plain Markdown, Mermaid, and PlantUML
so a team can correct them in version control without running a skill again.

The core workflow produces:

```text
docs/
├── vision.md
├── requirements.md
├── entity_model.md
├── use_cases.puml
└── use_cases/
    └── UC-001-*.md
```

If the agent starts by reading `docs/vision.md` after `/requirements`, the core plugin is available. If the command is
not exposed as a slash command by the selected agent, ask it to "generate the requirements catalog from the product
vision"; Agent Skills can also be activated by intent.

A use case carries a status from `Draft` to `Done`; [Use case status](workflow.md#use-case-status) explains each value
and who sets it, and [Test case status](workflow.md#test-case-status) does the same for test cases.
Before a use case moves to Approved, review the specifications against each other:

```text
/spec-review UC-001
```

The review has two parts. A bundled script (`spec_lint.py`, Python only) reports what is certain: a use case of the
diagram without a specification, duplicated ids, references to requirements, rules, or use cases that do not exist,
uncovered functional requirements, BPMN activities without a use case, weak words, and synonyms the glossary says to
avoid. The same script can fail a CI build. A read-only sub-agent, [`spec-reviewer`](../aiup-core/agents/spec-reviewer.md),
then adds advisory findings that need judgment. It starts with a clean context, so it judges what is written in the
files, not what the author meant: contradicting
or duplicated business rules, UI or technical detail in a use case, steps that can fail without an alternative flow,
untestable rules, wrong or missing actors, unreferenced NFRs and constraints, and data that does not match the
entity model. The skill reports only; fixes go through
`/use-case-spec`, `/requirements`, or `/use-case-diagram`.

To see the state of the whole project on one page, generate the HTML report:

```text
/spec-review report
```

It writes `docs/spec-report.html` with the requirement coverage (which requirements are linked to a use case, reached
by a test case, and verified), the traceability matrix from requirement to use case, business rules, and test cases,
and the lint findings. `/spec-review report UC-001` narrows it to one id. Open the file in a browser; the ids link to
the specification files.

A gap in a specification becomes a question in `docs/open_questions.md`, not an assumption in the code. The skills
record what they could not decide, and a product owner answers everything in one place:

```text
/open-questions list
/open-questions answer OQ-002 "255 characters"
/use-case-spec UC-003
```

The answer counts once `/use-case-spec` has written it into the specification. `/use-case-implement` asks before it
builds a use case that a blocking question holds, and the spec lint fails on one at `Tested` or `Done`. See
[Open questions](workflow.md#open-questions).

When you are not sure which command comes next, ask:

```text
/next
```

It reads `docs/` (and the last Git tag) and names the next command with its reason: a missing document, a blocking
question, a use case waiting for review, implementation, tests, acceptance, the user guide, or the release notes.
It never runs the command itself.

## 5. Implement and test

Once a use case specification exists, continue with construction. With layer plugins, record the stack once and
then work use case by use case:

```text
/stack
/use-case-implement UC-001
/use-case-test UC-001
/use-case-coverage UC-001
```

`/stack` writes the stack file, the table of which layer skill builds and tests each layer, as
`docs/architecture/stack.md`. It sits next to whatever architecture documentation the team writes (arc42, C4, 4+1,
or none), which `/stack` reads but never changes. Record why a technology was chosen with
`/architecture-decision`: each decision record in `docs/architecture/decisions/` links the non-functional
requirements and constraints it serves, and `/stack` and `/use-case-implement` follow the accepted ones.
`/architecture-test ADR-001` turns an accepted decision into architecture tests, so the build fails when the code no
longer follows it. A use
case offered through only some entry points names them in its `**Layers:**` line (`UI`, `API`, or `Service`), and the next two commands build and
test only those layers. A use case may also link its mockups on a `**Mockup:**` line, which the UI layer takes the
layout from, and, when a partner system calls it, the operations of the agreed API contract on an `**API:**` line,
which the API layer builds as written.
`/use-case-implement` runs the layer skills bottom-up — migration, persistence, client, service, API, UI — and `/use-case-test` writes the
tests from the integration layer up: starting at the entry layer the use case is offered through, the first layer
whose tests run in process against the real database (the Browserless tests of a Vaadin Flow UI, the service tests
behind a Hilla UI, the API tests of a REST service), so the layers below it need no tests of their own. A REST API
next to a UI that does not call it (Vaadin Flow, Hilla) is the integration layer only of the use cases offered
through it alone; when a use case is offered through it as well, `/use-case-test` writes its contract tests too, even though it sits below the
integration layer. Both take a layer to narrow the run, for example `/use-case-implement UC-001 api` or `/use-case-test UC-001
persistence` for a lower layer.

With a deprecated combined stack plugin, use its commands instead. For example, the construction workflow normally consists of a
migration, `/implement UC-001`, stack-specific unit or integration tests, and `/playwright-test UC-001`.

For a journey across several use cases, first create a test-case document. Automating it needs an E2E layer:
`aiup-vaadin` (`/vaadin-e2e-test`), `aiup-shadleaf` (`/shadleaf-e2e-test`), `aiup-blazor` (`/blazor-e2e-test`), or
`aiup-playwright` (`/playwright-e2e-test`). With another browser test framework in the stack file and no test skill for it,
`/test-case-implement` writes the test itself. A project without a UI, such as
the three plugins installed above, has no browser journey to automate, and `/test-case-implement` stops and says so:

```text
/test-case UC-001 UC-004
/test-case-implement TC-001      # layer plugins; /playwright-test TC-001 with a combined stack plugin
/test-case-coverage TC-001       # layer plugins; /coverage-check TC-001 with the deprecated aiup-blazor-dotnet, aiup-vaadin-jooq or aiup-angular-jpa
```

When several use cases form one business process — work handed over between roles, waiting for an event or a
deadline, parallel branches — model the process in BPMN 2.0 and derive one test case per path through it.
`/business-process` reads the requirements and the use case diagram, proposes the processes, and writes each
one to `docs/processes/BP-XXX-<name>.bpmn` with a diagram layout that bpmn.io or the process editor of AI Unified
Studio can open. Every process has a `BP-XXX` id; pass it to update that one process:

```text
/business-process
/business-process BP-001
/test-case BP-001
```

Each activity of the process must map to a use case of the diagram — by a use case id in the activity name
(`UC-001 Place Order`) or by the use case name. The use cases need no specification yet, so you can model the process
right after `/use-case-diagram`; `/test-case` needs the specifications, though. `/business-process` stops and proposes
the missing use cases instead of modeling an activity without one, and `/test-case` stops and lists activities without
a specified use case.

`/use-case-test` ends by handing off to a coverage check it does not run itself: `/use-case-coverage UC-001` in
`aiup-core` delegates to the read-only [`uc-coverage-layered`](../aiup-core/skills/use-case-coverage/references/uc-coverage-layered.md) sub-agent,
which reads the markers of `docs/architecture/stack.md` and reports which parts of the specification still have no code
or no test behind them. Run it when you want the audit — typically before accepting a use case as done, when it judges
implementation and tests together in one matrix. Add `html` (`/use-case-coverage UC-001 html`) to also save the
report as `docs/coverage/UC-001.html`. The deprecated `aiup-blazor-dotnet`, `aiup-vaadin-jooq` and
`aiup-angular-jpa` run the same audit with their own `/coverage-check UC-001`.

In a GitHub project the same construction can run unattended: the [Werkstatt](werkstatt.md) builds the `Approved`
use cases of a change branch through these skills and proposes the result, with every finished use case at `Tested`,
as one pull request. Without GitHub, `run-local.sh` runs the same stations on your own machine
([Running it on your own machine](werkstatt.md#running-it-on-your-own-machine)).

The exact commands, prerequisites, generated paths, and testing conventions are documented in each plugin README.
The complete artifact lifecycle is described in [Workflow and artifacts](workflow.md).

## 6. Hand over

When use cases reach `Tested`, let the people who asked for them accept them, and document the release for its
users:

```text
/acceptance-protocol release-1.4     # the checklist for the acceptance round
/acceptance-protocol close release-1.4
/user-guide
/release-notes 1.4.0
```

`/acceptance-protocol` writes a checklist per test case into `docs/acceptance/release-1.4.md`; the testers fill in
Result, Tester, Date, and Remark. `close` proposes `Done` for every use case whose rows all passed and sets it after
you confirm. `/user-guide` writes `docs/user_guide/` from the use cases that are `Tested` or `Done`, and
`/release-notes 1.4.0` adds the use cases that reached `Done` since the last Git tag to `docs/release-notes.md`.

## Existing projects

When a project already contains working code but lacks AI Unified Process documents, start with:

```text
/reverse-engineer
```

The skill recovers an entity model, use case diagram, and use case specifications from the codebase. Review the
reported gaps before using those artifacts as the baseline for further work.

## Complete example

The [Book Library tutorial](https://unifiedprocess.ai/tutorial.html) demonstrates the complete workflow, from the
vision to a tested app, with `aiup-core` and the layer plugins `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`, and
`aiup-vaadin`. After `/requirements` and `/entity-model`, `/stack` records the layers; `/use-case-implement UC-001`
builds them bottom-up, and `/use-case-test UC-001` writes the Browserless tests in the UI and the browser test that
`./mvnw verify` runs. A project still on the deprecated `aiup-vaadin-jooq` finds the mapping of the old commands in
the [migration guide](migration.md).
