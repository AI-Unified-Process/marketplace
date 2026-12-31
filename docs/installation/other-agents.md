<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Agent Plugins and manual installation

AI Unified Process is a methodology implemented as portable Agent Skills. Every plugin directory is also an
[Agent Plugins](https://agent-plugins.org) package with a root `plugin.json`, `mcp.json`, and `skills/` directory.
Clients that implement the standard can load a plugin directly from a checkout of this repository.

Claude Code, OpenAI Codex, and GitHub Copilot CLI install the plugins from the marketplace in this repository: see
[Install with Claude Code](claude-code.md) and [Install with Codex and GitHub Copilot](codex-and-copilot.md). Use this
page for agents that cannot use the marketplace, such as Cursor, Gemini CLI, and OpenCode, or when adopting the packages
directly or configuring skills and MCP servers by hand.

## What is portable

| Component                    | Portability   | Notes                                                                     |
|------------------------------|---------------|---------------------------------------------------------------------------|
| `skills/*/SKILL.md`          | Portable      | Conforms to the Agent Skills layout and can be invoked by intent          |
| `agents/*.md`                | Host-specific | Claude Code loads them as sub-agents; elsewhere use the file as a checklist |
| `rules/*.md`                 | Host-specific | Optional reading; the MCP server notes apply to every host                |
| `plugin.json`                | Portable      | Agent Plugins v1.0.0 package manifest                                     |
| `mcp.json`                   | Portable      | Agent Plugins MCP definitions; host configuration shapes may differ       |
| AI Unified Process artifacts | Portable      | Markdown, Mermaid, and PlantUML files are the contract between steps      |
| Slash commands               | Host-specific | If `/command` routing is unavailable, state the same intent in the prompt |

## Load an Agent Plugins package

Clone the repository and point an Agent Plugins-conformant client at `aiup-core` plus one combined stack plugin or
the layer plugins of your project (the combined stack plugins are deprecated;
see the [migration guide](../migration.md)):

```sh
git clone https://github.com/AI-Unified-Process/marketplace.git
```

The manifests are validated against the Claude Code variants in CI. Consult the client's documentation for
the command or UI used to add a local package.

## Install the skills with npx skills

[`npx skills`](https://skills.sh) reads the skills of one plugin folder straight from GitHub and installs them for the
agents it detects (Cursor, Gemini CLI, OpenCode, and more). It needs no account:

```sh
npx skills add AI-Unified-Process/marketplace/aiup-core
npx skills add AI-Unified-Process/marketplace/aiup-flyway
npx skills add AI-Unified-Process/marketplace/aiup-jooq
npx skills add AI-Unified-Process/marketplace/aiup-spring-boot
```

Install `aiup-core` and the layer plugins of your project, or one combined stack plugin, one folder each; adding the
repository root instead lists every skill of every plugin, where the combined stack plugins share names such as
`implement`. `npx skills update` updates them. It copies skills only, so step 3 of the manual installation below
still applies: translate the MCP servers.

## Manual installation

Without an Agent Plugins loader:

1. Clone this repository next to the target project or add it as a submodule.
2. Copy or symlink the skill folders from `aiup-core/skills/` and from the `skills/` of one combined stack plugin or
   of the layer plugins of your project into the location scanned by the coding agent.
3. Translate the MCP servers from the plugins' `mcp.json` into the host's MCP configuration.
4. Start the agent in the target project and ask it to generate requirements from `docs/vision.md`.

Install whole skill directories, not only their `SKILL.md` files. Some skills also use bundled references and scripts.
Every skill folder is self-contained: a skill never links outside its own folder. Where it needs a file of another
skill or of the plugin root (`rules/`, `agents/`), it names the file together with a glob such as
`**/*use-case-spec/references/use-case.md`, so the agent finds it in whatever layout the host uses — including
folder names with a host prefix such as `tessl__<skill>`. Install every skill of a plugin (or at least the ones a
skill names) so those globs have something to find.

## OpenAI Codex

Prefer the [marketplace](codex-and-copilot.md#openai-codex). For a manual setup, Codex discovers repository skills from `.agents/skills/` between the current working directory and repository root,
and user-level skills from `$HOME/.agents/skills/`. It supports symlinked skill directories. For example:

```sh
mkdir -p .agents/skills
ln -s /path/to/marketplace/aiup-core/skills/requirements .agents/skills/requirements
```

Configure MCP servers in `~/.codex/config.toml`, or use a trusted project's `.codex/config.toml` for project-scoped
configuration:

```toml
[mcp_servers.Vaadin]
url = "https://mcp.vaadin.com/docs"

[mcp_servers.playwright]
command = "npx"
args = ["@playwright/mcp@latest"]
```

See the official OpenAI documentation for
[building Codex skills](https://developers.openai.com/codex/build-skills) and the
[Codex configuration reference](https://developers.openai.com/codex/config-reference).

## Cursor

Place project skills under `.cursor/skills/` or `.agents/skills/`. For skills that should be available to the user in
every project, use `~/.cursor/skills/` or `~/.agents/skills/`. Cursor also recognizes the compatible `.claude/skills/`
and `.codex/skills/` layouts. Configure MCP servers in the project's `.cursor/mcp.json` or the user's Cursor MCP
configuration. HTTP definitions use a URL; local servers use a command and arguments.

## GitHub Copilot

Prefer the [marketplace](codex-and-copilot.md#github-copilot-cli). For a manual setup, Copilot can discover skills from repository locations including `.github/skills/`, `.claude/skills/`, and
`.agents/skills/`. For a manual MCP setup in VS Code, place shared server definitions in `.vscode/mcp.json`:

```jsonc
{
  "servers": {
    "Vaadin": { "type": "http", "url": "https://mcp.vaadin.com/docs" },
    "playwright": { "command": "npx", "args": ["@playwright/mcp@latest"] }
  }
}
```

### Skill folders and Codespaces

Copilot discovers each skill folder as one skill and, when a skill is invoked, tells the model that folder's path and
the files inside it — which is why the skills never link outside their own folder (see above).

`npx skills add` copies the skill folders into the project. Commit them, so a fresh clone or a Codespace has the
skills; otherwise run `npx skills add` in the Codespace — for example as the `postCreateCommand` of
`.devcontainer/devcontainer.json` — before opening Copilot Chat.

The plugin-level `rules/` and `agents/` directories are not skills and are not copied: the skills that need
`agents/uc-coverage.md` of a deprecated combined plugin locate it with a glob and say so if it is missing.
The skills of `aiup-core` need no file of `agents/`: without the sub-agents, `/use-case-coverage` and `/spec-review` follow
the checklist in their own `references/` folder. `/test-case-coverage` uses the one of `/use-case-coverage`, so install
both.

## Gemini CLI

Place skills under `.gemini/skills/` in the project or the corresponding user-level directory. Gemini's
`mcpServers` settings use the familiar URL or command-and-arguments shape, so the plugin MCP definitions require only
minor translation.

## OpenCode

Place skills under `.opencode/skills/` in the project or the configured user skill directory. OpenCode also scans
common `.claude/skills/` and `.agents/skills/` layouts. Its `opencode.json` uses `type: "remote"` with a URL for HTTP
servers and `type: "local"` with a command array for local servers:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "Vaadin": {
      "type": "remote",
      "url": "https://mcp.vaadin.com/docs"
    },
    "playwright": {
      "type": "local",
      "command": [
        "npx",
        "@playwright/mcp@latest"
      ]
    }
  }
}
```

## Invocation differences

- Codex calls a skill of a marketplace plugin as `$<plugin>:<skill>`, for example `$aiup-core:requirements`.
- When slash commands are unavailable, say "specify UC-001", "implement UC-001", or "test TC-001". The agent can
  match the request to a skill's description.
- Pass identifiers in the chat message when the host does not support positional slash-command arguments.
- HTTP MCP is not supported by every client. A stdio-only client needs an HTTP-to-stdio bridge for remote servers.
- Sub-agents are not part of the Agent Plugins standard. `/use-case-coverage` in `aiup-core` works either way: it
  delegates to the sub-agent where there is one, and otherwise falls back to following
  [`uc-coverage-layered`](../../aiup-core/skills/use-case-coverage/references/uc-coverage-layered.md) as an instruction document. Where a host has
  neither, point the assistant at that file directly — the checklist is host-independent. `/coverage-check` in
  the deprecated `aiup-blazor-dotnet`, `aiup-vaadin-jooq` and `aiup-angular-jpa` does the same with the plugin's `uc-coverage` agent.
  `/spec-review` delegates its semantic review to the `spec-reviewer` sub-agent where there is one, and otherwise
  follows `references/review-checklist.md` of its own skill folder, so it works on every host.
- `/use-case-implement` and `/use-case-test` run the layer skills by name. A host that cannot invoke one skill from another
  loads the layer skill's `SKILL.md` by glob instead, so install every layer skill `docs/architecture/stack.md` names.
- The files under `docs/` remain compatible even when different steps are run by different agents.

Host capabilities and configuration paths evolve independently. Check the host's current documentation if its layout
differs from the examples above.
