<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Install with Codex and GitHub Copilot

OpenAI Codex and GitHub Copilot CLI install AI Unified Process from the marketplace in this repository, like Claude
Code. Use this way instead of `npx skills`: it also adds the MCP servers of the plugins and updates them with one
command.

Install `aiup-core` in every project, then add either the layer plugins of the stack, one per technical layer, or
exactly one combined stack plugin, never both. [Getting started](../getting-started.md#1-choose-your-plugins) lists
them. The examples below are a REST API with Spring Boot and jOOQ.

**Name every plugin.** Unlike Claude Code, Codex and Copilot CLI do not install the plugins a plugin depends on:

| Plugin                                                  | Also install                    |
|---------------------------------------------------------|---------------------------------|
| every layer plugin                                      | `aiup-core`                     |
| `aiup-jooq`, `aiup-jpa`, `aiup-vaadin`, `aiup-shadleaf` | `aiup-core`, `aiup-spring-boot` |
| `aiup-drizzle`                                          | `aiup-core`, `aiup-nestjs`      |
| `aiup-efcore`, `aiup-blazor`                            | `aiup-core`, `aiup-dotnet`      |

## OpenAI Codex

Run in a terminal:

```sh
codex plugin marketplace add AI-Unified-Process/marketplace
codex plugin add aiup-core@ai-unified-process-marketplace
codex plugin add aiup-flyway@ai-unified-process-marketplace
codex plugin add aiup-jooq@ai-unified-process-marketplace
codex plugin add aiup-spring-boot@ai-unified-process-marketplace
```

`codex plugin list` shows what is installed. Start Codex in the target project and call a skill with `$` and the
plugin name:

```text
$aiup-core:requirements
```

Where this documentation says `/use-case-spec UC-001`, write `$aiup-core:use-case-spec UC-001`; a layer skill carries
the name of its own plugin, for example `$aiup-jooq:jooq-persistence UC-001`. Or say it in words: "specify UC-001".

Update the installed plugins:

```sh
codex plugin marketplace upgrade
```

## GitHub Copilot CLI

Run in a terminal:

```sh
copilot plugin marketplace add AI-Unified-Process/marketplace
copilot plugin install aiup-core@ai-unified-process-marketplace
copilot plugin install aiup-flyway@ai-unified-process-marketplace
copilot plugin install aiup-jooq@ai-unified-process-marketplace
copilot plugin install aiup-spring-boot@ai-unified-process-marketplace
```

The marketplace name after `@` is required. `copilot plugin list` shows what is installed. Start Copilot in the target
project and call a skill as a slash command:

```text
/requirements
```

Update the installed plugins:

```sh
copilot plugin update --all
```

## GitHub Copilot in VS Code

According to the
[VS Code documentation](https://code.visualstudio.com/docs/agent-customization/agent-plugins), VS Code discovers the
plugins that Copilot CLI installed, so the commands above are enough when the CLI is on the same computer. Without the
CLI, add the marketplace to the experimental setting `chat.plugins.marketplaces`; `chat.plugins.enabled` must be on:

```jsonc
{
  "chat.plugins.enabled": true,
  "chat.plugins.marketplaces": ["AI-Unified-Process/marketplace"]
}
```

We have not tested the plugins in VS Code yet.

## Skills in the repository

The marketplace installs the plugins for one user on one computer. When every clone or Codespace should have the
skills without an installation, commit them to the project instead: see
[Agent Plugins and manual installation](other-agents.md#install-the-skills-with-npx-skills). Do not do both, or the
agent sees every skill twice.
