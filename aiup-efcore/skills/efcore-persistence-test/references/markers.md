<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of efcore-persistence-test

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| Persistence | efcore-persistence-test | Test | `[UseCase("UC-XXX", Scenario = "…", BusinessRules = ["BR-YYY"])]` on every test method |
| Persistence | efcore-persistence-test | Name | `UC<id><Name>RepositoryTest` |
