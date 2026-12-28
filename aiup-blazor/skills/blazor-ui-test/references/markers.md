<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of blazor-ui-test

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| UI | blazor-ui-test | Test | `[UseCase("UC-XXX", Scenario = "…", BusinessRules = ["BR-YYY"])]` on every test method |
| UI | blazor-ui-test | Name | `UC<id><Name>Test` and `UC<id><Name>FullStackTest`, classes that extend `BunitContext` |
