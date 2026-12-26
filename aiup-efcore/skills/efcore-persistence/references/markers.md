<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of efcore-persistence

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| Persistence | efcore-persistence | Code | `// UC-XXX BR-YYY:` directly above the LINQ condition (`.Where(…)`) that enforces the rule |
| Persistence | efcore-persistence | Code | `UC-XXX` in the doc comment of the data access class |
| Persistence | efcore-persistence | Name | `UC<id>_Data` in `Features/UC<id>_<Name>/`; in a project with repositories `<Entity>Repository` |
