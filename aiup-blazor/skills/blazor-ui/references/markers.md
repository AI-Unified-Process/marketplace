<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of blazor-ui

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| UI | blazor-ui | Code | `// UC-XXX BR-YYY:` directly above the form model annotation or condition that enforces the rule; `@* UC-XXX BR-YYY: … *@` in `.razor` markup |
| UI | blazor-ui | Code | `UC-XXX` in the doc comment of the page's code-behind class |
| UI | blazor-ui | Name | `UC<id>_Page.razor`, `UC<id>_Page.razor.cs` in `Features/UC<id>_<Name>/` |
