<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Optional MCP servers for the Shadleaf skills

The `aiup-shadleaf` skills work without any MCP servers — they read Shadleaf's documentation for agents
(`https://shadleaf.dev/<version>/llms.txt`) or, offline, the component templates in the starter jar. For
authoritative, up-to-date docs and API lookups, configure the optional MCP servers below in your agent. They are
advisory only; nothing in these skills hard-requires them.

## Servers

| Server   | Type | URL                            | Used by                                                                 |
|----------|------|--------------------------------|-------------------------------------------------------------------------|
| context7 | http | `https://mcp.context7.com/mcp` | `shadleaf-ui` (library "Shadleaf"), `shadleaf-ui-test`                  |
| JavaDocs | http | `https://www.javadocs.dev/mcp`  | `shadleaf-ui`, `shadleaf-ui-test` (Spring MVC, htmx-spring-boot, HtmlUnit) |

## Privacy

Both servers are run by third parties: Context7 by Upstash, JavaDocs by the open-source project javadoccentral. A
lookup sends the query the agent formulates (a library, a class, Maven coordinates) to that operator, never the
project's code. JavaDocs publishes no privacy policy. What is sent and how to switch the servers off: the plugin's
privacy policy, https://github.com/mrwylan/aiup-shadleaf/blob/main/PRIVACY.md.

## Configure in Claude Code

Add these to your project's `.mcp.json`:

```json
{
  "mcpServers": {
    "context7": { "type": "http", "url": "https://mcp.context7.com/mcp" },
    "JavaDocs": { "type": "http", "url": "https://www.javadocs.dev/mcp" }
  }
}
```

For other agents (Cursor, Gemini, Codex, Copilot), add the same servers to that agent's MCP configuration file.

## Note for npx skills and manual installs

The Claude Code marketplace install configures these servers from the plugin's bundled `.mcp.json`.
`npx skills` and a manual skill copy install the skills only: configure the servers above as shown.
