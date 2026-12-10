<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of shadleaf-ui-test

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`). Copy them exactly.

| Layer | Skill            | Kind | Marker to grep for                                                                                                     |
|-------|------------------|------|------------------------------------------------------------------------------------------------------------------------|
| UI    | shadleaf-ui-test | Test | `@UseCase(id = "UC-XXX", scenario = "…", businessRules = {"BR-YYY"}, requirements = {"NFR-XXX"})` on every page test method |
| UI    | shadleaf-ui-test | Name | `UC<id><Name>PageTest`, e.g. `UC001ManagePersonsPageTest`, in the package of the controller                            |
