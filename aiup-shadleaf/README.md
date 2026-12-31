<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# aiup-shadleaf

`aiup-shadleaf` is the AI Unified Process layer plugin for a server-rendered UI with Spring MVC, Thymeleaf, and
[Shadleaf](https://shadleaf.dev) — UI components as Thymeleaf tags in the look of shadcn/ui: the **UI layer** of a
project that combines one plugin per layer with [`aiup-core`](https://github.com/AI-Unified-Process/marketplace/tree/main/aiup-core). It builds the controllers, form objects,
and templates of a use case on top of the service layer of `aiup-spring-boot`, and tests them inside the JVM against
the real database.

Like Vaadin Flow, Shadleaf is a server-side UI: it calls the service layer directly and needs no API layer. Unlike
Vaadin Flow, it holds no UI state on the server: every page is one request, works without JavaScript, and scales
without sticky sessions. htmx 4 makes the pages faster where a project uses it.

## Skills

| Layer | Skill                                                   | Result                                                                                         |
|-------|---------------------------------------------------------|------------------------------------------------------------------------------------------------|
| UI    | [`/shadleaf-ui`](skills/shadleaf-ui/SKILL.md)           | `@Controller` classes with post/redirect/get, form objects with Bean Validation, Thymeleaf templates with `sl:*` components |
| UI    | [`/shadleaf-ui-test`](skills/shadleaf-ui-test/SKILL.md) | HtmlUnit page tests on MockMvc with JavaScript off, `UC<id><Name>PageTest`                     |
| E2E   | [`/shadleaf-e2e-test`](skills/shadleaf-e2e-test/SKILL.md) | Playwright for Java journeys in a real browser, app in the test process, `TC<id><Name>IT`      |

The skills are normally run by `aiup-core`, not one by one:

```text
/stack                     # records Shadleaf as the UI layer in docs/architecture/stack.md
/use-case-implement UC-001 # flyway-schema → jooq-persistence (or jpa-persistence) → spring-service → shadleaf-ui
/use-case-test UC-001      # shadleaf-ui-test (the integration layer) → shadleaf-e2e-test
/test-case-implement TC-001 # shadleaf-e2e-test: the journey, with the browser behaviour the page tests reported
/use-case-coverage UC-001  # the one audit, using the markers these skills keep in docs/architecture/stack.md
```

## Combinations

| Project                     | Plugins next to `aiup-core`                                                           |
|-----------------------------|---------------------------------------------------------------------------------------|
| Shadleaf, jOOQ              | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`, `aiup-shadleaf`                       |
| Shadleaf, JPA               | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`, `aiup-shadleaf`                        |
| Shadleaf and a REST API     | as above; `spring-rest` serves other clients, the pages call the service              |

`aiup-shadleaf` declares `aiup-spring-boot` as a plugin dependency: its pages call the service layer of
`spring-service`, or the repositories when the project decided against a service layer (aiup-core 3.28.0 or later).

**Testing in three tiers.** The page tests of `shadleaf-ui-test` run without JavaScript, inside the JVM against the
real database: forms, links, redirects, messages, business rules, and the htmx answers from the server's side. What
runs only in a browser — htmx swaps and history, dialogs and popovers, the Alpine parts of components, the project's
own scripts — they report, per page, as a demand for an E2E journey. `shadleaf-e2e-test` writes those journeys with
Playwright for Java, the application started in the test's own process, so external systems are replaced by the same
port fakes the page tests use.

## Installation

### Claude Code

```text
/plugin marketplace add ai-unified-process/marketplace
/plugin install aiup-core
/plugin install aiup-shadleaf
```

Claude Code installs `aiup-core` and `aiup-spring-boot` with this plugin; Codex, Copilot CLI, and `npx skills` do not, so name
them as above.
Install the plugins of the other layers (`aiup-flyway`, `aiup-jooq` or `aiup-jpa`) the same way. See the marketplace
[installation guides](../docs/installation/) for other agents and manual adoption.

### OpenAI Codex

```sh
codex plugin marketplace add AI-Unified-Process/marketplace
codex plugin add aiup-core@ai-unified-process-marketplace
codex plugin add aiup-spring-boot@ai-unified-process-marketplace
codex plugin add aiup-shadleaf@ai-unified-process-marketplace
```

### GitHub Copilot CLI

```sh
copilot plugin marketplace add AI-Unified-Process/marketplace
copilot plugin install aiup-core@ai-unified-process-marketplace
copilot plugin install aiup-spring-boot@ai-unified-process-marketplace
copilot plugin install aiup-shadleaf@ai-unified-process-marketplace
```

Codex and Copilot CLI install no dependencies, so every plugin is named. Both add the MCP servers of the plugins.
See [Install with Codex and GitHub Copilot](../docs/installation/codex-and-copilot.md).

### Agents without a marketplace (npx skills)

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
npx skills add AI-Unified-Process/marketplace/aiup-spring-boot
npx skills add AI-Unified-Process/marketplace/aiup-shadleaf
```

[`npx skills`](https://skills.sh) installs the skills of one plugin folder for agents
without a plugin marketplace, such as Cursor, Gemini CLI, and OpenCode, and installs no
dependencies, so every plugin above is named. It copies skills only: add the MCP servers of `mcp.json` to the agent's
MCP configuration by hand (see `rules/mcp-servers.md`).

The demo app the skills are measured against, the generation of the eval inputs, and the render check that builds
every eval run live in [mrwylan/aiup-shadleaf](https://github.com/mrwylan/aiup-shadleaf).

## MCP servers

Optional; see [rules/mcp-servers.md](rules/mcp-servers.md).

## Privacy

The plugin collects no data; the optional MCP servers are operated by third parties. See the
[Privacy Policy](https://github.com/mrwylan/aiup-shadleaf/blob/main/PRIVACY.md).
