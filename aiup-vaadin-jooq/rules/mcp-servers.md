<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Optional MCP servers for the Vaadin/jOOQ skills

The `aiup-vaadin-jooq` skills work without any MCP servers — they fall back to your
own knowledge and the documentation links inside each skill. For authoritative,
up-to-date docs and API lookups, configure the optional MCP servers below in your
agent. They are advisory only; nothing in these skills hard-requires them.

## Servers

| Server          | Type  | URL / command                                        | Used by                                                |
|-----------------|-------|------------------------------------------------------|--------------------------------------------------------|
| Vaadin          | http  | `https://mcp.vaadin.com/docs`                        | `implement`, `implement-hilla`, `browserless-test`     |
| jOOQ            | http  | `https://jooq-mcp.martinelli.ch/mcp`                 | `implement`, `implement-hilla`                         |
| JavaDocs        | http  | `https://www.javadocs.dev/mcp`                       | `implement`, `implement-hilla`, `playwright-test`      |
| KaribuTesting   | http  | `https://karibu-testing-mcp.martinelli.ch/mcp`       | `karibu-test`                             |
| Playwright      | stdio | `npx @playwright/mcp@latest`                         | `playwright-test` (running browser tests) |

## Configure in Claude Code

Add these to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "Vaadin":        { "type": "http", "url": "https://mcp.vaadin.com/docs" },
    "jOOQ":          { "type": "http", "url": "https://jooq-mcp.martinelli.ch/mcp" },
    "JavaDocs":      { "type": "http", "url": "https://www.javadocs.dev/mcp" },
    "KaribuTesting": { "type": "http", "url": "https://karibu-testing-mcp.martinelli.ch/mcp" },
    "playwright":    { "type": "stdio", "command": "npx", "args": ["@playwright/mcp@latest"] }
  }
}
```

For other agents (Cursor, Gemini, Codex, Copilot), add the same servers to that
agent's MCP configuration file.

## Note for npx skills and manual installs

The Claude Code marketplace install configures these servers from the plugin's bundled `.mcp.json`.
`npx skills` and a manual skill copy install the skills only: configure the servers above as shown.
