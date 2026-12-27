<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of dotnet-service

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| Service | dotnet-service | Code | `// UC-XXX BR-YYY:` directly above the guard clause or validator rule that enforces the rule |
| Service | dotnet-service | Code | `UC-XXX` in the doc comment of the handler that realizes a step or an alternative flow |
| Service | dotnet-service | Name | `Features/UC<id>_<Name>/` with `UC<id>_Handler`, `UC<id>_QueryHandler`, `UC<id>_Command` |
