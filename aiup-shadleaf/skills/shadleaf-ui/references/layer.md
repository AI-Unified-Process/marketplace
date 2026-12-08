<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Layer of shadleaf-ui

The row of the layer catalog this skill describes. `/stack` finds this file with a glob for
`**/*/references/layer.md`, so an installed layer skill is known without a row in `aiup-core`: it reads the Detect
column to recognise the technology in an existing project and the Tests run column to decide the integration
layer. `aiup-shadleaf` is maintained outside the AI Unified Process marketplace for now, so the layer catalog of
`aiup-core` has no row for it; `scripts/check-against-upstream.sh` adds one to a copy of the catalog and checks
both together.

| Plugin | Layer | Skill | Test skill | Tests run | Detect in an existing project |
|--------|-------|-------|------------|-----------|-------------------------------|
| `aiup-shadleaf` | UI | `shadleaf-ui` | `shadleaf-ui-test` | in process, real database | Thymeleaf templates declaring `xmlns:sl="https://shadleaf.dev/sl"` and using `<sl:` tags, rendered by `@Controller` classes, with `io.github.wimdeblauwe:shadleaf-spring-boot-starter` (the dependency alone does not decide: a project may keep a Shadleaf page next to another UI) |
