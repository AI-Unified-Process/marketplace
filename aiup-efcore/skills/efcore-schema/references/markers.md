<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of efcore-schema

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`), exactly as they appear there.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| Migration | efcore-schema | Code | `// UC-XXX BR-YYY:` in an `IEntityTypeConfiguration` class, directly above the `HasIndex(…).IsUnique()` or `HasCheckConstraint(…)` that enforces the rule |
| Migration | efcore-schema | Name | `Domain/<Entity>.cs` with `<Entity>Configuration`; `Migrations/*_UC<id>_<Name>.cs` are generated and carry no marker |
