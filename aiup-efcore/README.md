<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# aiup-efcore

`aiup-efcore` is the AI Unified Process layer plugin for the **migration** and **persistence** layers of a .NET
application with [Entity Framework Core](https://learn.microsoft.com/ef/core/): entities, configurations, and generated
migrations from the entity model, and one repository per feature, with its test skill.

It is one layer of a stack, not a stack. Combine it with `aiup-core` (3.16.1 or later) and one plugin per other layer
of your project. `/stack` records which plugin builds which layer in `docs/architecture/stack.md`; `/use-case-implement`,
`/use-case-test`, and `/use-case-coverage` run the layer skills from there.

The skills derive from the deprecated combined plugin [`aiup-blazor-dotnet`](../aiup-blazor-dotnet/), written by a contributor
to the AI Unified Process, which `aiup-efcore`, `aiup-dotnet`, and `aiup-blazor` supersede together.

## Skills

| Layer       | Skill                                                                   | Result                                                                                     |
|-------------|-------------------------------------------------------------------------|--------------------------------------------------------------------------------------------|
| Migration   | [`/efcore-schema`](skills/efcore-schema/SKILL.md)                       | Entity classes, Fluent API configurations with the constraints of the entity model, one generated migration per change |
| Persistence | [`/efcore-persistence`](skills/efcore-persistence/SKILL.md)             | `OrderRepository`: every query of the feature, projections into records, the transaction       |
| Persistence | [`/efcore-persistence-test`](skills/efcore-persistence-test/SKILL.md)   | `UC010<Name>RepositoryTest`: queries with logic of their own, against a real database            |

Each skill is normally run by `/use-case-implement UC-XXX` or `/use-case-test UC-XXX`, which pass the **Handover** of the
layer below to the next. Each can also be run directly, for example `/efcore-schema UC-010` to change only the schema.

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
every alternative flow, through the real handler, repository, and database. `/efcore-persistence-test` runs only
for existing tests, for a query the integration layer cannot reach, or when the persistence layer is named.

## Installation

### Claude Code

```text
/plugin marketplace add ai-unified-process/marketplace
/plugin install aiup-efcore
```

`aiup-core` and `aiup-dotnet` are installed with it as plugin dependencies.

### OpenAI Codex

```sh
codex plugin marketplace add AI-Unified-Process/marketplace
codex plugin add aiup-core@ai-unified-process-marketplace
codex plugin add aiup-dotnet@ai-unified-process-marketplace
codex plugin add aiup-efcore@ai-unified-process-marketplace
```

### GitHub Copilot CLI

```sh
copilot plugin marketplace add AI-Unified-Process/marketplace
copilot plugin install aiup-core@ai-unified-process-marketplace
copilot plugin install aiup-dotnet@ai-unified-process-marketplace
copilot plugin install aiup-efcore@ai-unified-process-marketplace
```

Codex and Copilot CLI install no dependencies, so every plugin is named. Both add the MCP servers of the plugins.
See [Install with Codex and GitHub Copilot](../docs/installation/codex-and-copilot.md).

### Agents without a marketplace (npx skills)

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
npx skills add AI-Unified-Process/marketplace/aiup-dotnet
npx skills add AI-Unified-Process/marketplace/aiup-efcore
```

[`npx skills`](https://skills.sh) installs the skills of one plugin folder for agents
without a plugin marketplace, such as Cursor, Gemini CLI, and OpenCode, and installs no
dependencies, so every plugin above is named. It copies skills only: add the MCP servers of `mcp.json` to the agent's
MCP configuration by hand. See [Agent Plugins and manual installation](../docs/installation/other-agents.md).

## Prerequisites

- `aiup-core` and a reviewed `docs/use_cases/UC-*.md`, with `/stack` run once.
- A .NET solution with EF Core and the `dotnet-ef` tool, and Docker for the Testcontainers-backed tests.

## MCP servers

The plugin configures the optional `MicrosoftLearn` MCP server for EF Core documentation. The skills work without it.

## Related documentation

- [Writing a layer skill](../docs/guides/layer-skill.md)
- [Workflow and artifacts](../docs/workflow.md)
- [Moving from a combined stack plugin](../docs/migration.md#coming-from-aiup-blazor-dotnet)

## License

Apache-2.0 · © 2025-2026 [Simon Martinelli](https://unifiedprocess.ai) and the AI Unified Process contributors

See [LICENSE](LICENSE) and [NOTICE](NOTICE). "AI Unified Process" identifies the original
methodology; derived works must retain the NOTICE file and must not present themselves as the
official AI Unified Process.
