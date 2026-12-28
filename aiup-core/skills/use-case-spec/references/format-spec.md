<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Use Case Specification — Normative Format

This document is the single normative definition of the use case
specification format used by the AI Unified Process skills
(`/use-case-spec`, `/reverse-engineer`). Editors and other integrations
consume this contract; their implementations do not define it. The bundled
validator (`scripts/validate_use_case.py`) checks its structural and
content rules:

- **ERROR** — the document violates the structural grammar.
- **WARN** — the validator found a skill-contract violation or a departure
  from a canonical convention it checks.

Diagnostic codes, messages, and exit codes are part of this contract. A lint
baseline matches findings by code and message.

## Document structure

Use one file per use case and follow the template's section order. Section order
is a convention that validators and `/spec-review` do not check.

```markdown
# Use Case: <name>

## Overview

**Use Case ID:** UC-XXX
**Use Case Name:** <name>
**Primary Actor:** <roles>                      (one or more, comma-separated)
**Secondary Actors:** <roles>                    (optional)
**Goal:** <one sentence>
**Trigger:** <event that starts the use case>     (optional)
**Status:** <status value>

**Requirements:** [FR-001, NFR-004, C-003](../requirements.md)   (optional)
**Layers:** UI                                      (optional)
**Mockup:** [List view](../mockups/uc-001-list.png)  (optional)
**API:** [createBooking](../api/booking.yaml#createBooking)  (optional)
**Risk:** High (<what a mistake would cause>)       (optional)

## Preconditions

- <bullet items>

## Main Success Scenario

1. <numbered steps, starting at 1, no gaps>

## Alternative Flows

### A1: <flow name>

**Trigger:** <condition> (step N)
**Flow:**

1. <numbered steps>
2. Use case continues at step N. / Use case ends.

## Postconditions

### Success Postconditions

- <bullet items>

### Failure Postconditions

- <bullet items>

## Business Rules

### BR-XXX: <rule name>

<free-text description>
```

`### Failure Postconditions` (German `### Fehlerfall`) keeps its heading for
compatibility but holds the **minimum guarantees**: statements that must hold
for every unsuccessful termination of the use case, such as "No reservation is
created". A system reaction to the failure (an error message) belongs in the
alternative flow, not here.

## Languages

The structure is identical in English and German; only headings, field
labels, status values and the rule prefix differ. The language is
detected from the document (majority of matching headings/labels; ties
and empty files are English) and preserved on save.

| Element              | English                       | German                  |
|----------------------|-------------------------------|-------------------------|
| Title prefix         | `# Use Case:`                 | `# Use Case:` (same)    |
| Overview             | `## Overview`                 | `## Übersicht`          |
| ID field             | `**Use Case ID:**`            | `**Use-Case-ID:**`      |
| Name field           | `**Use Case Name:**`          | `**Use-Case-Name:**`    |
| Primary actor        | `**Primary Actor:**`          | `**Primärer Akteur:**`  |
| Secondary actors     | `**Secondary Actors:**`       | `**Sekundäre Akteure:**`|
| Goal                 | `**Goal:**`                   | `**Ziel:**`             |
| Use case trigger     | `**Trigger:**` (Overview)     | `**Auslösendes Ereignis:**` (reads `**Trigger:**` too) |
| Status               | `**Status:**`                 | `**Status:**` (same)    |
| Requirements         | `**Requirements:**`           | `**Anforderungen:**`    |
| Layers               | `**Layers:**`                 | `**Schichten:**` (reads `**Layers:**` too) |
| Mockup               | `**Mockup:**`                 | `**Mockup:**` (same)    |
| API                  | `**API:**`                    | `**API:**` (same)       |
| Risk                 | `**Risk:** High (…)`          | `**Risiko:** Hoch (…)` (reads `**Risk:**` and `High` too) |
| Preconditions        | `## Preconditions`            | `## Vorbedingungen`     |
| Main scenario        | `## Main Success Scenario`    | `## Hauptablauf`        |
| Alternative flows    | `## Alternative Flows`        | `## Alternativabläufe`  |
| Flow trigger field   | `**Trigger:**`                | `**Auslöser:**` (reads `**Trigger:**` too) |
| Flow field           | `**Flow:**`                   | `**Ablauf:**`           |
| Postconditions       | `## Postconditions`           | `## Nachbedingungen`    |
| Success subsection   | `### Success Postconditions`  | `### Erfolgsfall`       |
| Failure subsection   | `### Failure Postconditions`  | `### Fehlerfall`        |
| Business rules       | `## Business Rules`           | `## Geschäftsregeln`    |
| Rule prefix          | `BR`                          | `BR`                    |

Status values (either language is readable in any document):

| English     | German        | Meaning                                                                    |
|-------------|---------------|----------------------------------------------------------------------------|
| Draft       | Entwurf       | Initial version, still being written.                                      |
| Reviewed    | Geprüft       | Complete and checked by the author, awaiting the product owner's approval. |
| Approved    | Genehmigt     | Reviewed and approved for implementation.                                  |
| Implemented | Implementiert | Implementation complete, pending testing.                                  |
| Tested      | Getestet      | All tests pass, pending final acceptance.                                  |
| Done        | Abgeschlossen | Fully implemented, tested, and accepted.                                   |
| Obsolete    | Obsolet       | No longer valid, superseded by another use case.                           |

## Structural rules (ERROR level)

1. **Title** — the first non-blank line is `# Use Case: <name>` or an
   id-style title `# UC-XXX: <name>` matching the id grammar
   `[SB]?UC-[A-Za-z0-9_-]+` (so `SUC-`, `BUC-`, `UC-013a`, `UC-2-1` are
   valid ids). The canonical title uses the `# Use Case:` prefix.
2. **Overview** — the `## Overview` section must exist and carry the
   five mandatory fields: ID, Name, Primary Actor, Goal, Status.
   Secondary Actors, Trigger, Requirements, Layers, Mockup, API and Risk are optional. Primary
   Actor holds one role or a comma-separated list of roles; the label
   stays singular (`**Primary Actor:**`, `**Primärer Akteur:**`) in
   both cases.
3. **Status** — the status value must start with one of the values
   above (case-insensitive). Decoration without letters before the
   value and any annotation after it at a word boundary are tolerated:
   `✅ Implemented (2025-07-11)` and `Approved — 🚧 partial` read as
   Implemented and Approved; `In Progress` is invalid.
4. **Preconditions / postcondition subsections** — bullet items
   (`- `). Anything else that is not a placeholder paragraph (see
   tolerances) is unexpected content.
5. **Main Success Scenario** — top-level numbered items (`1. `,
   unindented). Wrapped continuation lines are joined into their item.
6. **Alternative Flows** — each flow is a `### ` heading followed by a
   trigger line (`**Trigger:**` / `**Auslöser:**`), the flow field line
   (`**Flow:**` / `**Ablauf:**`) and at least one numbered step. A flow
   missing any of the three is incomplete. Plain prose inside a flow is
   unexpected content (markup paragraphs are notes — see tolerances).
7. **Business Rules** — each rule is a `### ` heading followed by
   free-text description lines.
8. Any other **plain prose at top level or inside an item section** is
   unexpected content.

## Tolerances (parsed losslessly, no diagnostic)

Generators should emit the canonical form, but validators must accept
these extensions and alternative forms without a diagnostic. Editors
must preserve extension content when writing the document:

- **Unknown overview lines** (e.g. `**Priorität:** Hoch`) — kept
  verbatim.
- **Extra sections** with their own heading (e.g. `## Suchkriterien`)
  anywhere between template sections — kept verbatim at their anchor.
- **Placeholder paragraphs** — a paragraph entirely in italics (e.g.
  `_None — the page is static._`) standing in for the content of an
  *empty* template section. Next to real content it is unexpected.
- **Flow notes** — markup paragraphs inside an alternative flow
  (starting `**`, `_`, `*` or `>`) before the trigger, between trigger
  and flow field, or after the steps. They are read as the note of the
  flow; a note never substitutes for trigger or steps.
- **Decorated status values** as described above.
- **`**Trigger:**` in German documents** (written back as
  `**Auslöser:**`). In the Overview of a German document it is read as
  the use case trigger, whose canonical label is
  `**Auslösendes Ereignis:**` — deliberately not `**Auslöser:**`, which
  names the condition of an alternative flow.
- **Wrapped lines** — joined into the item above.

## Canonical form and lossy tolerance

Generators should follow the template section order and number steps,
alternative flows (`A1`, `A2`, …), and business rules (`BR-001`, `BR-002`, …)
from one without gaps to avoid renumbering diffs when editors normalize on
save. Avoid nested lists because parsing joins sub-items into the parent item,
so editors can lose the nested structure when saving the document.

The validator warns about nested lists (`SUBBULLET_FLATTENED`) and gaps or
out-of-sequence numbers in the main scenario (`NUMBERING`). It checks the
sequence of business rule numbers (`RULE_NUMBERING`) when every rule uses a
numeric ID. Section order, alternative-flow labels, and step numbering
within alternative flows are generation conventions outside these checks.

## Skill contract (WARN level)

The `/use-case-spec` skill additionally requires:

- The Overview names the use case trigger — the event that starts the use
  case (an actor's request, a point in time, a message from an external
  system). The line is optional so that older documents stay valid, and
  the skill writes it for every new document. The validator warns when a
  present trigger is empty, references a step (`(step N)` belongs to
  alternative-flow triggers), or repeats a precondition word for word.
  Whether it is really an event and not a state is judged by
  `/spec-review`.

- A `**Layers:**` / `**Schichten:**` line is optional; absent, the use
  case is offered through every entry layer of the project. When
  present it lists `UI`, `API`, or both comma-separated, or `Service`
  alone — the same tokens in both languages, backticks and a trailing
  period tolerated. The validator warns (`LAYERS_INVALID`,
  `LAYERS_EMPTY`) on any other value, which is usually a technology
  (`REST`, `Vaadin`) the stack file maps instead, and
  (`LAYERS_DUPLICATE`) on a layer named twice.

- A `**Mockup:**` line is optional, and a use case without one is never
  reported. When present it holds one or more comma-separated Markdown
  links to the use case's mockups or wireframes — a Figma link, an image,
  or a Markdown sketch, e.g.
  `[List view](../mockups/uc-001-list.png), [Figma](https://www.figma.com/design/…)`;
  bare URLs are tolerated. The
  label is the same in German, because `Entwurf` is a status value. The
  validator warns (`MOCKUP_NO_LINK`) when the line links nothing or still
  holds the template placeholder; `/spec-review` warns
  (`MOCKUP_MISSING_FILE`) when a relative link points to no file.

- An `**API:**` line is optional, and a use case without one is never
  reported. When present it holds one or more comma-separated Markdown
  links to the operations of the agreed API contract the use case is
  offered through, each with the operation as fragment — an OpenAPI
  `operationId`, or an AsyncAPI channel or operation, e.g.
  `[createBooking](../api/booking.yaml#createBooking)`. The label is the
  same in German. The validator warns (`API_NO_LINK`) when the line links
  nothing, a link names no operation, or the line still holds the
  template placeholder; `/spec-review` warns (`API_UNRESOLVED`) when a
  relative link points to no file or the file has no such operation.

- A `**Risk:**` / `**Risiko:**` line is optional, and a use case without
  one is never reported. When present its value is `High` / `Hoch`,
  followed by the reason in parentheses on the same line: what a mistake
  would cause, e.g. `**Risk:** High (a wrong amount is paid out)`. There
  is no other level, because a `Low` would invite skipping checks. A
  person decides the risk. The validator warns (`RISK_INVALID`) on any
  other value and on the template placeholder, and (`RISK_NO_REASON`) on
  a missing reason. The line tells a reviewer where to look; it changes
  nothing that is built or tested, so a change of it is no change of the
  specification.

- All five template sections and both postcondition subsections exist.
- The use case id matches `[SB]?UC-[A-Za-z0-9_-]+` and the filename
  starts with the id (canonical: `UC-XXX-<kebab-case-name>.md`).
- The main scenario has steps numbered `1..n` without gaps.
- Alternative flows document every meaningful alternative or exception
  condition of a main-scenario step that is realistic for the business;
  exotic or purely technical failures (a database outage, a full disk)
  are left to the architecture. A use case without one states this
  with an italic placeholder (`_None — …_`) instead of an invented flow;
  the validator warns (`NO_ALTERNATIVE_FLOWS`) only when the section is
  empty without a placeholder. Each trigger names its main-scenario
  step as `(step N)` / `(Schritt N)`; each flow's last step ends with
  `Use case continues at step N.` or `Use case ends.` (German: `Der Use
  Case wird bei Schritt N fortgesetzt.` / `Der Use Case endet.`).
- Success and failure postconditions are non-empty (an explicit italic
  placeholder such as `_None — …_` counts as a deliberate statement).
- Business rule headings carry a `BR-XXX:` label, numbered
  `BR-001`, `BR-002`, … without gaps within the document.
- No implementation-level terms in steps (SMTP, email server, JWT,
  token, bcrypt, hash, salt, SHA, SQL, SELECT, INSERT).

### Business-rule id scope

`BR-XXX` ids are **scoped to their use case**: every document numbers
its rules from `BR-001`, and the same id may appear in other documents.
A rule referenced from another document is qualified with the use case id
("UC-005 BR-002"), never by the bare rule id.

## Validation

```bash
python3 scripts/validate_use_case.py [--strict] docs/use_cases
```

A folder stands for every use case file in it and in its module folders; single files can be named as well.

Exit 0 when clean; 1 on any ERROR (with `--strict` also on any WARN);
`--self-test` runs the built-in fixtures. Newly generated documents must
pass `--strict`. Pre-existing hand-written documents must at minimum be
ERROR-free to conform to the structural grammar.
