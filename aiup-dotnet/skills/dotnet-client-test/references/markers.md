<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of dotnet-client-test

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| Client | dotnet-client-test | Test | `[UseCase("UC-XXX", Scenario = "…")]` on every adapter test method |
| Client | dotnet-client-test | Name | `<System>ClientTest` adapter tests; `Fake<System>Client` in the test project |
