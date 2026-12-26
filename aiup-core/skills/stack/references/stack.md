# Stack

**For the agent:** read before writing code. This file is the AI Unified Process record of the technical layers,
independent of how the team documents its architecture. The Layers table says which layer skill builds and tests
each technical layer: `/use-case-implement` runs the Skill column bottom-up, `/use-case-test` runs the Test skill
column from the integration layer up, and `/use-case-coverage` searches for the markers in the last table.

**Last updated:** YYYY-MM-DD

## Layers

| Layer       | Technology | Skill | Test skill | Location |
|-------------|------------|-------|------------|----------|
| Migration   |            |       | –          |          |
| Persistence |            |       |            |          |
| Client      |            |       |            |          |
| Service     |            |       |            |          |
| API         |            |       |            |          |
| UI          |            |       |            |          |
| E2E         |            | –     |            |          |

**Integration layer:**

| Use case offered through | Tested in | Test skill |
|--------------------------|-----------|------------|
| UI                       |           |            |
| API                      |           |            |
| Service                  |           |            |

A layer the project does not have is marked `–` in every column (a UI layer in a REST service). The Integration
layer table keeps a row only when the project has that layer — a REST service drops the UI row, a project whose
UI sits on the persistence layer (footnote ¹ of the layer catalog) drops the Service row. Its Test skill column names
what the Layers table names for the layer in Tested in (`–` while the skill is not installed). A layer with a
technology and `–` as Test skill is tested all the same:
`/use-case-test` writes its tests itself. A use
case is tested in the first row its `**Layers:**` line names, or in the first row when it has no such line. That layer's tests run in process against the real database
and exercise every layer below it, so `/use-case-test` runs its test skill and the ones above it and writes no tests
of their own for the layers below unless a run names them (`/use-case-test UC-001 persistence`).

**E2E scope:** Use cases and test cases

`Use cases and test cases`: `/use-case-test` adds a browser test to every use case offered through the UI, and
`/test-case-implement` automates the TC-* journeys. `Test cases only`: browser tests are written for the journeys
alone, and a use case is tested in its integration layer. A project without an E2E layer drops the line.

## External systems

| System | Contract | Location |
|--------|----------|----------|
|        |          |          |

The systems our system calls, by the name the use cases write on their `**Secondary Actors:**` line: the Client
layer builds an adapter for each one from its contract (OpenAPI or AsyncAPI; `–` while there is none). A secondary
actor without a row is a person or a role. Without a Client layer the section is dropped.

## Module layout

<!-- Flat single module, hexagonal multi-module, or a workspace with one application per side; the root package or
the application roots; where each layer's code and tests live. -->

## API contract

<!-- Only when the project has an API layer: style (REST/JSON), base path, error format (e.g. RFC 9457 Problem
Details), how DTOs are named, whether an OpenAPI document is generated, and whether the project is contract-first
(the OpenAPI or AsyncAPI files agreed with the clients live under docs/, e.g. docs/api/, and a use case's **API:**
line links its operation there) or code-first (the document is generated from the code and is output, never input).
Delete the section otherwise. -->

## Commands

| Purpose            | Command |
|--------------------|---------|
| Build              |         |
| Unit tests         |         |
| Integration tests  |         |
| End-to-end tests   |         |

## Markers

Each layer skill keeps its own rows here: on every run it checks that the rows for its layer match its marker
reference and corrects them. Do not edit the rows by hand; rerun the layer skill instead.
`/use-case-test` keeps the test rows of a layer without a test skill, with `–` as Skill.

| Layer | Skill | Kind | Marker to grep for |
|-------|-------|------|--------------------|
| All   | –     | Code | `// UC-XXX BR-YYY:` directly above the method, query condition, or validator that enforces the rule |
