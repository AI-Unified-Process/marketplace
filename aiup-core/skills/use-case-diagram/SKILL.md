---
name: use-case-diagram
description: >
  Creates or updates PlantUML use case diagrams (docs/use_cases.puml) from the
  requirements catalog: identifies primary and secondary actors, derives one
  use case per user goal with a UC-XXX id traced to its functional
  requirements, draws include and extend relationships, and keeps a split by
  module. Use when the user asks to "create a use case diagram", "draw a UML
  use case diagram", "map actors to use cases", "add a use case to the
  diagram", "generate a .puml file", or mentions PlantUML, use case overview,
  actor diagram, or system use cases. Class, sequence, and ER diagrams are not
  use case diagrams; the entity model is /entity-model.
---

<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Use Case Diagram

## Instructions

Create or update the PlantUML use case diagram at `docs/use_cases.puml` based on `docs/requirements.md`.

## DO NOT

- Create diagrams without reading the requirements first
- Use non-standard PlantUML syntax
- Include implementation details in use case names
- Model technical steps such as validating, loading, or persisting data as separate use cases (see "Goal level")

## Template

```plantuml
@startuml Use Cases Overview
left to right direction

actor "User" as user
actor "Administrator" as admin

rectangle "System Name" {
    usecase "UC-001\nDescription" as UC001
    usecase "UC-002\nDescription" as UC002
    usecase "UC-003\nDescription" as UC003
}

admin --> UC001
user --> UC002
user --> UC003

@enduml
```

## Goal level

Every use case in the diagram is a **user goal** — what Cockburn calls the sea level: one actor, one sitting, a
result the primary actor walks away with. Test each use case with one question:

> Is this use case a complete goal that the primary actor would recognize as valuable?

- **Too low (subfunction):** a step of a larger goal, often a technical one — "Validate METAR", "Load NOTAM",
  "Persist Result". No dispatcher sits down to validate a METAR; they want to know whether an airport is suitable.
  Fold such steps into the user goal they serve ("Determine Airport Suitability"), where they become steps of its
  main success scenario. Keep a subfunction as its own use case only when several user goals share it, and then draw
  it with `<<include>>` from each of them.
- **Too high (summary):** a whole area of work that spans many sittings — "Manage Flight Operations". Split it into
  the user goals it is made of. A use case is a summary, too, when its flow hands the work over to another role,
  waits for an outside event or a deadline, or runs branches in parallel for different actors — "Process Insurance
  Claim" with a clerk, an assessor, and a payout after approval. Each role's part is a user goal of its own; the
  flow that connects them is a business process, modeled in BPMN in `docs/processes/` by `/business-process` once
  the use cases are specified; its activities are those use cases, and `/test-case BP-XXX` derives the test cases
  from it. Do not describe the process inside a use case or
  attach a process model to it. "Manage <business object>" is the exception when it means
  one actor maintaining one business object in one sitting — adding, changing, and removing books in the catalog:
  that is a user goal (Cockburn's CRUD use case), with each operation a branch of its scenario. Split it only when
  the operations differ in actor or carry rules of their own.

A functional requirement that describes a step rather than a goal traces to the user goal use case that contains
the step.

## Modules

When `docs/use_cases.puml` is a `@startuml Modules` overview, the diagram is split by module, one
`docs/use_cases/<slug>/use_cases.puml` per module. Keep that split: read
[references/modules.md](references/modules.md) before you add, move, or number a use case. Never introduce a split
in a diagram that has none.

## Status colours

The background colour of a use case shows the status of its specification (`**Status:**` in
`docs/use_cases/UC-XXX-*.md`). Every status has one colour:

| Status      | German        | Colour           |
|-------------|---------------|------------------|
| Draft       | Entwurf       | none             |
| Reviewed    | Geprüft       | `#LightBlue`     |
| Approved    | Genehmigt     | `#PaleTurquoise` |
| Implemented | Implementiert | `#Thistle`       |
| Tested      | Getestet      | `#Khaki`         |
| Done        | Abgeschlossen | `#LightGreen`    |
| Obsolete    | Obsolet       | `#LightGray`     |

```plantuml
rectangle "System Name" {
    usecase "UC-001\nDescription" as UC001 #LightGreen
    usecase "UC-002\nDescription" as UC002 #Thistle
    usecase "UC-003\nDescription" as UC003
}

legend right
  |<#Thistle>| Status: Implemented |
  |<#LightGreen>| Status: Done |
endlegend
```

- The colour follows the specification, never the other way round: read the status from the specification of the
  use case and write its colour after the alias. A use case without a specification, or with status Draft, has no
  colour — so a diagram drawn before any specification exists has none at all.
- When you update a diagram, keep the colour of every use case you do not touch, and correct a colour that no
  longer matches the status of its specification.
- The legend before `@enduml` has one row per colour the diagram uses, `|<#Colour>| Status: <status>|`, with the
  status value in the language of the specifications. Add the row a new colour needs; keep rows and wording that
  are already there. A diagram without colours has no legend.
- Do not use the background colour of a use case for anything else. Other style parts of an entry, such as
  `;line:red`, stay as they are.
- With modules, the same applies to every module diagram; the `@startuml Modules` overview has no use cases and
  no colours.

## Conventions

- Each use case has a unique id and a description
- Use Case ID: UC-{3-digit} (UC-001, UC-002, ...)
- In a new diagram, number the use cases in the order of the requirements: by the lowest `FR-*` id each realizes, so
  the use case of FR-001 is UC-001, whatever actor performs it. In an existing diagram, an id once given is never
  changed or reused; a new use case takes the next free number
- Each use case should trace to at least one functional requirement
- Secondary actors (supporting roles and external systems such as a payment or weather service) are drawn as
  actors too and connected to the use cases they support; they appear as `**Secondary Actors:**` in the use case
  specification
- Add notes sparingly, only where relationships need clarification

## Workflow

1. Read the requirements at `docs/requirements.md`
2. Read existing diagram at `docs/use_cases.puml` (if exists); when it is a `@startuml Modules` overview, read the
   module diagrams `docs/use_cases/*/use_cases.puml` too and follow "Modules"
3. Identify actors and use cases from requirements
4. Check every use case against the question in "Goal level": fold subfunctions into the user goal they serve,
   split summary goals, and tell the user which use cases you merged or split and why
5. Create/update the PlantUML use case diagram; for every use case that has a specification, read its status and
   set the colour and the legend as "Status colours" describes
6. Validate the diagram:
    - Each use case is a user goal (see "Goal level"); a subfunction appears only as an `<<include>>` shared by
      several use cases
    - Each use case traces to at least one functional requirement in `docs/requirements.md`
    - All actors are connected to at least one use case
    - Use case IDs follow the UC-{3-digit} convention
    - PlantUML syntax is valid (no missing `@enduml`, proper arrow syntax)
    - Every colour matches the status of the use case's specification, and the legend has a row for every colour
      in use (see "Status colours"); `/spec-review` reports a colour that no longer matches as `DIAGRAM_STATUS`
    - With modules: every use case is in exactly one module diagram, and the overview's packages match the module
      folders

   When a check fails, fix the diagram and run every check again; report the diagram only when all of them pass.