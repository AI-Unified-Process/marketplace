<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# aiup-blazor

`aiup-blazor` is the AI Unified Process layer plugin for the **UI** and **E2E** layers of a
[Blazor](https://learn.microsoft.com/aspnet/core/blazor/) application: Razor pages that call the use case handler, bUnit
tests of the pages, and browser tests with Playwright for .NET.

It is one layer of a stack, not a stack. Combine it with `aiup-core` (3.28.0 or later) and one plugin per other layer
of your project. `/stack` records which plugin builds which layer in `docs/architecture/stack.md`; `/use-case-implement`,
`/use-case-test`, and `/use-case-coverage` run the layer skills from there.

The skills derive from the deprecated combined plugin [`aiup-blazor-dotnet`](../aiup-blazor-dotnet/), written by a contributor
to the AI Unified Process, which `aiup-efcore`, `aiup-dotnet`, and `aiup-blazor` supersede together.

## Skills

| Layer | Skill                                                 | Result                                                                                       |
|-------|-------------------------------------------------------|----------------------------------------------------------------------------------------------|
| UI    | [`/blazor-ui`](skills/blazor-ui/SKILL.md)             | A page with code-behind, `EditForm` validation, `[Authorize]`, and the specified messages     |
| UI    | [`/blazor-ui-test`](skills/blazor-ui-test/SKILL.md)   | `UC010<Name>Test`: what the actor sees and enters, with bUnit and a replaced handler; `UC010<Name>FullStackTest`: the main scenario down to the database |
| E2E   | [`/blazor-e2e-test`](skills/blazor-e2e-test/SKILL.md) | `UC010<Name>IT` for a use case, `TC001<Name>IT` for a journey, against the running application |

Each skill is normally run by `/use-case-implement UC-XXX`, `/use-case-test UC-XXX`, or `/test-case-implement TC-XXX`. Each
can also be run directly, for example `/blazor-ui UC-010` to change only the page.

**Interactive Server and static rendering only.** The page calls the handler in the same process. A page in
`InteractiveWebAssembly` or `InteractiveAuto` runs in the browser and needs an API layer; `/blazor-ui` reports it and
hands off to `/stack`.

## Feature folders

All files about one part of the domain live in one folder, named after its aggregate, `Features/Orders/`. A layer is a file
in that folder, not a folder of its own, and each layer skill writes only its own files:

| File                                                | Written by            |
|-----------------------------------------------------|-----------------------|
| `OrderRepository.cs`                                | `/efcore-persistence` |
| `CreateOrderCommand.cs`, `CreateOrderHandler.cs`, … | `/dotnet-service`     |
| `CreateOrderPage.razor`, `.razor.cs`                | `/blazor-ui`          |

No name carries a use case id, because a handler or a repository can serve several use cases. The doc comments and the
`// UC-010 BR-003:` markers link the code to the specification; the test classes keep the id. A project that already names
its slices by use case keeps its names.

Entities, the `DbContext`, and the ports of external systems are shared and live outside the feature folders. The whole tree is in
the [module layout](../aiup-dotnet/skills/dotnet-service/references/module-layout.md) of `/dotnet-service`.

## Combinations

| Project         | Plugins next to `aiup-core`                 | Integration layer |
|-----------------|---------------------------------------------|-------------------|
| Blazor, EF Core | `aiup-efcore`, `aiup-dotnet`, `aiup-blazor` | Service           |

A use case is tested once, in the integration layer: `/dotnet-service-test` writes a test for every business rule and
every alternative flow, through the real handler, repository, and database. The bUnit tests
replace the handler and cover what the page itself decides; one more per use case runs the main scenario from the page
to the database.

## Installation

### Claude Code

```text
/plugin marketplace add ai-unified-process/marketplace
/plugin install aiup-blazor
```

`aiup-core` and `aiup-dotnet` are installed with it as plugin dependencies.

### OpenAI Codex

```sh
codex plugin marketplace add AI-Unified-Process/marketplace
codex plugin add aiup-core@ai-unified-process-marketplace
codex plugin add aiup-dotnet@ai-unified-process-marketplace
codex plugin add aiup-blazor@ai-unified-process-marketplace
```

### GitHub Copilot CLI

```sh
copilot plugin marketplace add AI-Unified-Process/marketplace
copilot plugin install aiup-core@ai-unified-process-marketplace
copilot plugin install aiup-dotnet@ai-unified-process-marketplace
copilot plugin install aiup-blazor@ai-unified-process-marketplace
```

Codex and Copilot CLI install no dependencies, so every plugin is named. Both add the MCP servers of the plugins.
See [Install with Codex and GitHub Copilot](../docs/installation/codex-and-copilot.md).

### Agents without a marketplace (npx skills)

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
npx skills add AI-Unified-Process/marketplace/aiup-dotnet
npx skills add AI-Unified-Process/marketplace/aiup-blazor
```

[`npx skills`](https://skills.sh) installs the skills of one plugin folder for agents
without a plugin marketplace, such as Cursor, Gemini CLI, and OpenCode, and installs no
dependencies, so every plugin above is named. It copies skills only: add the MCP servers of `mcp.json` to the agent's
MCP configuration by hand. See [Agent Plugins and manual installation](../docs/installation/other-agents.md).

## Prerequisites

- `aiup-core` and a reviewed `docs/use_cases/UC-*.md`, with `/stack` run once.
- A Blazor Web App, the Playwright browsers for the E2E tests, and Docker for the test database.

## MCP servers

The plugin configures the optional MCP servers `MicrosoftLearn` and `context7` for Blazor, bUnit, and Playwright
documentation, and `playwright` for looking at the running application. The skills work without them.

## Related documentation

- [Writing a layer skill](../docs/guides/layer-skill.md)
- [Workflow and artifacts](../docs/workflow.md)
- [Moving from a combined stack plugin](../docs/migration.md#coming-from-aiup-blazor-dotnet)

## License

Apache-2.0 · © 2025-2026 [Simon Martinelli](https://unifiedprocess.ai) and the AI Unified Process contributors

See [LICENSE](LICENSE) and [NOTICE](NOTICE). "AI Unified Process" identifies the original
methodology; derived works must retain the NOTICE file and must not present themselves as the
official AI Unified Process.
