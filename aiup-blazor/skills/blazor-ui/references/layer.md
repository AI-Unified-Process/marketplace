<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Layer of blazor-ui

The row of the layer catalog this skill describes. `/stack` finds this file with a glob for
`**/*/references/layer.md`, so an installed layer skill is known without a row in `aiup-core`: it reads the Detect
column to recognise the technology in an existing project and the Tests run column to decide the integration
layer. Keep this row and the Plugins table of the layer catalog in `aiup-core` in step;
`scripts/check-layer-catalog.sh` checks both.

| Plugin | Layer | Skill | Test skill | Tests run | Detect in an existing project |
|--------|-------|-------|------------|-----------|-------------------------------|
| `aiup-blazor` | UI | `blazor-ui` | `blazor-ui-test` | backend mocked | `.razor` files with `@page`; `AddRazorComponents()` in `Program.cs` |

The page calls the handlers in the application's process, but its bUnit tests replace them, except for one test
of the main scenario per use case. That one covers no rule and no alternative flow, so the integration layer of a
use case offered through a Blazor UI is the Service layer, as with Hilla, and a Blazor project always has a service layer.
