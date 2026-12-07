<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Optional MCP servers for the Spring Boot skills

The `aiup-spring-boot` skills work without any MCP servers — they fall back to your own knowledge and the
documentation links inside each skill. For authoritative, up-to-date API lookups, configure the optional MCP server
below in your agent. It is advisory only; nothing in these skills hard-requires it.

## Servers

| Server   | Type | URL                            | Used by                                                                |
|----------|------|--------------------------------|------------------------------------------------------------------------|
| JavaDocs | http | `https://www.javadocs.dev/mcp` | `spring-service`, `spring-rest`, `spring-service-test`, `spring-rest-test` |

## Configure in Claude Code

Add this to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "JavaDocs": { "type": "http", "url": "https://www.javadocs.dev/mcp" }
  }
}
```

For other agents (Cursor, Gemini, Codex, Copilot), add the same server to that agent's MCP configuration file.

## Note for npx skills and manual installs

The Claude Code marketplace install configures this server from the plugin's bundled `.mcp.json`.
`npx skills` and a manual skill copy install the skills only: configure the server above as shown.
