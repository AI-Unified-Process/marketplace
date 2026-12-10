<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Markers of shadleaf-ui

The rows this skill keeps in the Markers table of the stack file (`docs/architecture/stack.md`). Copy them exactly; the
generic business rule row (`All`) belongs to `/stack` and is not repeated here.

| Layer | Skill       | Kind | Marker to grep for                                                                                                  |
|-------|-------------|------|---------------------------------------------------------------------------------------------------------------------|
| UI    | shadleaf-ui | Code | `UC-XXX` in the controller's class Javadoc (`/** UC-XXX <Use Case Name>. */`)                                          |
| UI    | shadleaf-ui | Code | `<!--/* UC-XXX <Use Case Name> */-->` at the top of each template of the use case                                     |
| UI    | shadleaf-ui | Code | `// UC-XXX BR-YYY:` directly above the Bean Validation constraint or `rejectValue` call, or `<!--/* UC-XXX BR-YYY: */-->` directly above the template guard that enforces the rule |
| UI    | shadleaf-ui | Name | `@Controller` class `<Name>Controller` named after the use case (`ManagePersonsController` for "Manage Persons")     |
