<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of dotnet-client

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| Client | dotnet-client | Code | `UC-XXX` in the doc comment of the port method that realizes a step or an alternative flow |
| Client | dotnet-client | Code | `// UC-XXX BR-YYY:` directly above an adapter check that enforces a rule of the external system |
| Client | dotnet-client | Name | `Integrations/<System>/` with the port `I<System>Client` and the adapter `<System>Client` |
