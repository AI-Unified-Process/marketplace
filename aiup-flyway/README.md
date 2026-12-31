<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# aiup-flyway

`aiup-flyway` is the AI Unified Process layer plugin for the **migration layer**: versioned
[Flyway](https://documentation.red-gate.com/flyway) SQL migrations derived from the entity model that
[`aiup-core`](../aiup-core/) produces. It is one plugin of a layer combination; it does not build data access, services,
or UI.

## Skills

| Layer     | Skill                                             | Test skill | Result                                                                     |
|-----------|---------------------------------------------------|------------|----------------------------------------------------------------------------|
| Migration | [`/flyway-schema`](skills/flyway-schema/SKILL.md) | –          | `V*.sql` scripts with sequences, tables, constraints, and foreign keys     |

The migration layer has no test skill: the persistence and service tests exercise the schema, and the test skills of
those layers write the test data migrations.

## How it is driven

`aiup-core` (3.12.0 or later) orchestrates the layer plugins:

```text
/stack             → docs/architecture/stack.md records flyway-schema for the Migration layer
/use-case-implement UC-001      → flyway-schema → persistence → service → API → UI
/use-case-test UC-001           → the test skills of the other layers
/use-case-coverage UC-001       → the audit, using the Markers table of docs/architecture/stack.md
```

`/use-case-implement` runs `/flyway-schema` only when the use case needs an entity without a table, or one whose table
lags behind the entity model. The unit is the entity: a new table gets every attribute and constraint the entity model
gives it, not only the columns of the use case at hand. Run directly, `/flyway-schema UC-001` builds the migration
layer of one use case, and `/flyway-schema` without an argument creates the tables of every entity the schema does not
have yet.

Migrations go to the location the Migration row of `docs/architecture/stack.md` records — in a hexagonal reactor the
persistence adapter module. A business rule the database enforces gets a `-- UC-XXX BR-YYY:` comment above its
constraint, and the skill keeps its rows in the Markers table of `docs/architecture/stack.md` current.

## Combinations

| Project                     | Plugins next to `aiup-core`                                                      |
|-----------------------------|----------------------------------------------------------------------------------|
| REST API, Spring Boot, jOOQ | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`                                   |
| REST API, Spring Boot, JPA  | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`                                    |
| Vaadin Flow, jOOQ           | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`, `aiup-vaadin`                    |
| Hilla, jOOQ                 | `aiup-flyway`, `aiup-jooq`, `aiup-spring-boot`, `aiup-vaadin`                    |
| Angular, Spring Boot, JPA   | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`, `aiup-angular`, `aiup-playwright` |
| Next.js, Spring Boot, JPA   | `aiup-flyway`, `aiup-jpa`, `aiup-spring-boot`, `aiup-nextjs`, `aiup-playwright`  |

Do not combine the layer plugins with a combined stack plugin (the deprecated `aiup-blazor-dotnet`,
`aiup-vaadin-jooq`, `aiup-angular-jpa`, `aiup-nestjs-nextjs`); those ship their own migration skill — `/flyway-migration` in
`aiup-vaadin-jooq` and `aiup-angular-jpa`, `/ef-migration` in `aiup-blazor-dotnet`, `/drizzle-migration` in
`aiup-nestjs-nextjs`. A TypeScript project on layer plugins uses `aiup-drizzle` for this layer, a .NET project
`aiup-efcore`.

## Installation

### Claude Code

```text
/plugin marketplace add ai-unified-process/marketplace
/plugin install aiup-core
/plugin install aiup-flyway
```

### OpenAI Codex

```sh
codex plugin marketplace add AI-Unified-Process/marketplace
codex plugin add aiup-core@ai-unified-process-marketplace
codex plugin add aiup-flyway@ai-unified-process-marketplace
```

### GitHub Copilot CLI

```sh
copilot plugin marketplace add AI-Unified-Process/marketplace
copilot plugin install aiup-core@ai-unified-process-marketplace
copilot plugin install aiup-flyway@ai-unified-process-marketplace
```

Codex and Copilot CLI install no dependencies, so every plugin is named. Both add the MCP servers of the plugins.
See [Install with Codex and GitHub Copilot](../docs/installation/codex-and-copilot.md).

### Agents without a marketplace (npx skills)

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
npx skills add AI-Unified-Process/marketplace/aiup-flyway
```

[`npx skills`](https://skills.sh) installs the skills of one plugin folder for agents
without a plugin marketplace, such as Cursor, Gemini CLI, and OpenCode, and installs no
dependencies, so every plugin above is named. It copies skills only: add the MCP servers of `mcp.json` to the agent's
MCP configuration by hand. See [Agent Plugins and manual installation](../docs/installation/other-agents.md).

## MCP servers

| Server     | Purpose                                 |
|------------|-----------------------------------------|
| `context7` | Current Flyway documentation on demand |

## License

Apache-2.0 · © 2025-2026 [Simon Martinelli](https://unifiedprocess.ai) and the AI Unified Process contributors

See [LICENSE](LICENSE) and [NOTICE](NOTICE). "AI Unified Process" identifies the original
methodology; derived works must retain the NOTICE file and must not present themselves as the
official AI Unified Process.
