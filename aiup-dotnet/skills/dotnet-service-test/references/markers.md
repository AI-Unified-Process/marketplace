<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of dotnet-service-test

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| Service | dotnet-service-test | Test | `[UseCase("UC-XXX", Scenario = "…", BusinessRules = ["BR-YYY"], Requirements = ["NFR-XXX"])]` on every test method |
| Service | dotnet-service-test | Name | `UC<id><Name>HandlerTest`; test data in `TestData/UC<id>TestData.cs` |
