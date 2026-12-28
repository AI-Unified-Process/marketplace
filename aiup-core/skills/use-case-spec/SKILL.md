---
name: use-case-spec
description: >
  Creates and updates detailed use case specification documents (docs/use_cases/UC-XXX-*.md)
  with actors, trigger, preconditions, main success scenarios, alternative flows,
  postconditions, and business rules, clarifies open questions first, links the
  requirements each use case realizes, and validates every file with a bundled
  script. Use when the user asks to "write a use case", "specify a use case", "document
  system behavior", "define scenarios", "write a functional spec", or mentions
  use case specification, acceptance criteria, or user scenarios. Also trigger
  whenever the task is to write specification documents for the use cases in a
  use case diagram (e.g. docs/use_cases.puml), one file each, including a
  request to cover the happy path, alternative flows, postconditions, and
  business rules for each use case.
---

<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Use Case Specification

## Instructions

Create or update use case specification documents for $ARGUMENTS in `docs/use_cases/`. Each use case describes a complete interaction between an actor and the system to achieve a goal.

## File naming (do this exactly)

One file per use case, written to `docs/use_cases/UC-XXX-<kebab-case-name>.md` where:

- `UC-XXX` is the use case's three-digit ID (e.g. `UC-001`).
- `<kebab-case-name>` is the use case **name taken verbatim from the use case
  diagram** (`docs/use_cases.puml`), lowercased with spaces replaced by hyphens.
  Do not paraphrase, expand, or reorder the words.
- In a project split by module (`docs/use_cases.puml` is a `@startuml Modules` overview), the file goes into the
  folder of the module whose diagram holds the use case: a use case of `docs/use_cases/billing/use_cases.puml` is
  written to `docs/use_cases/billing/UC-XXX-<kebab-case-name>.md`.

| Use case name in diagram | Correct filename                     |
|--------------------------|--------------------------------------|
| `Register Account`       | `docs/use_cases/UC-001-register-account.md` |
| `Check In Guest`         | `docs/use_cases/UC-002-check-in-guest.md` (never `checkin-guest`) |
| `Place Order`            | `docs/use_cases/UC-001-place-order.md` |

## Scope: one or many use cases

- If the task names a single use case (e.g. "write UC-001 Place Order"), produce
  **only** that one file. Do not create specs for other use cases in the diagram.
- If the task asks for "all use cases" or names several, produce **one file per
  use case**:
  - `UC-XXX` IDs come from the diagram and never repeat.
  - `BR-XXX` business-rule IDs are **unique within their own file only** and
    **restart at `BR-001` in every file** — the use case is the namespace. When
    referring to a rule of another use case, qualify it with the use case id
    (e.g. "UC-005 BR-002"), never by the bare rule id.

## DO NOT

- Mix multiple use cases in one document, or skip numbering the steps of the Main Success Scenario
- Use technical implementation details in the flow steps (see "Step writing guidelines")
- Invent an alternative flow, a precondition, or a postcondition only to fill a section
- Write an alternative flow for an exotic failure that a domain expert would not recognize as realistic for this business

The rules for each section are in the workflow step that writes it.

## Template

Use [references/use-case.md](references/use-case.md) as the document structure, and
see [references/example.md](references/example.md) for a complete worked example —
actor-focused steps, alternative flows that reference specific step numbers, and
success postconditions paired with failure postconditions written as minimum guarantees. These paths are relative to the folder
containing this SKILL.md, not to the project root.

The normative definition of the format — including the German variant and the
accepted alternative forms and extensions — is
[references/format-spec.md](references/format-spec.md); what goes into the Overview lines and the failure
postconditions is in [references/overview-and-postconditions.md](references/overview-and-postconditions.md). A machine check of both
the structure and the rules of this skill is bundled as
[scripts/validate_use_case.py](scripts/validate_use_case.py).

## Step writing guidelines

| Do                                  | Don't                                         |
|-------------------------------------|-----------------------------------------------|
| "User saves the reservation"        | "User clicks the blue Save button"            |
| "System displays error message"     | "System throws ValidationException"           |
| "System stores the reservation"     | "System executes INSERT INTO reservations..." |
| "System sends a confirmation email" | "System opens an SMTP connection to sendmail" |
| "System securely stores the password" | "System hashes the password with bcrypt/SHA + salt" |
| "System signs the user in"          | "System issues a JWT / signs a token with expiry" |

Steps describe **what** the actor and system achieve, never **how** it is
implemented. Keep out protocol and infrastructure terms (SMTP, JWT, bcrypt,
hashing, SQL/INSERT/SELECT, HTTP verbs, class and exception names) — those belong
in the implementation, not the specification.

## Workflow

1. Read the `docs/requirements.md` and `docs/use_cases.puml` — with modules, also the module diagrams
   `docs/use_cases/*/use_cases.puml` — and `docs/glossary.md` when it exists. Use the
   glossary's terms for actors, business objects, and states, and never a synonym listed in its Avoid column; a new
   domain term the use case needs goes into the glossary (see `/requirements`).
2. Determine the set of use cases to document (one, several, or all in the
   diagram — see "Scope" above). Take each `UC-XXX` ID and name from the diagram.
   Before writing, ask of each one: *is this use case a complete goal that the primary
   actor would recognize as valuable?* A subfunction ("Validate METAR", "Load NOTAM",
   "Persist Result") is a step of a larger user goal ("Determine Airport Suitability"),
   and a summary ("Manage Flight Operations") spans several; one actor adding, changing,
   and removing one business object ("Manage Catalog") is a user goal, not a summary. A scenario that hands the
   work over to another role, waits for an outside event or a deadline, or runs branches
   in parallel for different actors is a summary, too: its parts are separate user goals,
   and the flow between them is a business process in BPMN (`docs/processes/`, written by
   `/business-process`), not a
   section of the use case. Do not rename, merge, or
   split use cases yourself — the ids belong to the diagram. Write the specification,
   then tell the user which use case looks like a subfunction or a summary, name the
   user goal it belongs to, and hand off to `/use-case-diagram`. A subfunction that the
   diagram draws as an `<<include>>` shared by several use cases is intended; leave it.
3. **Clarify before writing.** Scan the sources for each use case with
   [references/clarify-checklist.md](references/clarify-checklist.md) and ask the user the questions whose answer
   changes the specification and has no reasonable default — at most five per use case, the most important first, each
   with a recommended option. Write the answers into the steps, flows, and rules they affect, never into a questions
   section. Decide everything else with the best default and report it as an assumption (step 16). When no one can
   answer — a pipeline run, a host without a way to ask, or the user said not to ask — take the recommended option for
   every question and report it as an assumption as well. Never ask about implementation choices; they do not belong in
   a use case. For the questions of `docs/open_questions.md` on the use case — resolving the answered ones, asking the
   open ones, recording your assumptions, withdrawing the ones that no longer apply — follow the section "In the Clarify
   Step of a Specification Skill" of `/open-questions` — locate it with a glob for `**/*open-questions/SKILL.md`; the
   folder may carry a host prefix such as `tessl__open-questions`. It is the only file under `docs/` besides the
   specifications and the glossary that this skill writes.
4. Use TodoWrite to track progress — one item per use case file.
5. For each use case, derive the filename with the rule in "File naming" above.
6. Write the Overview section — `Use Case ID`, primary actors, secondary actors, goal, trigger, and a `Status` from
   the status values of [references/format-spec.md](references/format-spec.md), then the Requirements line and,
   when the use case is not offered through every entry point, the Layers line, then the Mockup line when the user
   named a mockup or the document already has one, then the API line when the user named the operation of an agreed
   API contract or the document already has one, then the Risk line when a person decided it or the document already
   has one (suggest it in the report at most). Read
   [references/overview-and-postconditions.md](references/overview-and-postconditions.md) first: it defines who
   is a primary or secondary actor, what makes a trigger an event rather than a precondition, how the
   Requirements line links the catalog, which values the Layers line takes, and what the Mockup, API, and Risk lines hold.
7. Define preconditions — verifiable facts that must be true before the use case starts. They are
   states the system has already established (often by another use case), never events or actor
   actions, and the use case does not check them again. **A precondition must not describe a
   condition that is established or evaluated during the use case**: when the fact depends on input
   the actor gives in a step ("a room is available *for the requested dates*"), when a step checks
   it, or when an alternative flow handles its violation, it is not a precondition but a condition
   to handle in the Main Success Scenario and its alternative flow. Keep the stable state it rests
   on instead (`Room inventory is configured`).
8. Write the Main Success Scenario as numbered steps (start at 1, no gaps),
   alternating actor action and system response, ending with the goal achieved.
9. Analyze **every** Main Success Scenario step for meaningful alternative or exception
   conditions — can the actor decide differently, can the input be invalid, can a check fail,
   can an external system refuse or not answer? Document every extension you identify (error
   conditions, optional paths, exceptional situations); most real use cases have two or more.
   Each one must:
   - name a **Trigger** that references a specific main-scenario step number,
     written as `(step N)` (e.g. `Payment is declined (step 7)`); and
   - end with either `Use case continues at step N.` or `Use case ends.`

   Document only conditions that are **realistic for the business**: a domain expert would recognize
   them and expect the system to handle them (a declined payment, a sold-out room, a duplicate email).
   An exotic or purely technical failure — a database outage, a full disk, a network partition, an
   improbable combination of events — is not an alternative flow of a use case: the architecture
   handles it once for the whole system. When you are not sure whether a condition matters to the
   business, record it as an open question instead of writing a flow for it.

   Do **not** invent an alternative flow solely to satisfy the template. When the analysis finds
   no meaningful alternative, replace the template flow with an italic placeholder that states the
   result, e.g. `_None — no step of the main success scenario can fail or branch._` The validator
   accepts the placeholder as a deliberate statement and warns only when the section is left empty.
10. Define postconditions for both success and failure (both subsections non-empty). **Success Postconditions**
   state what is true when the goal is achieved. **Failure Postconditions** are the minimum guarantees for every
   unsuccessful end — what the system protects, not how it reacts; a use case that changes no data gets the
   placeholder `_None — the use case changes no data._`. The rules are in
   [references/overview-and-postconditions.md](references/overview-and-postconditions.md).
11. Document applicable business rules with `BR-XXX` IDs, numbered as "Scope" says.
12. Write each use case to its **own** file completely before moving to the next —
    never merge two use cases into one file, and never leave a planned file unwritten.
13. Check each file against steps 6–11 and "Step writing guidelines" — the definition of done; the validator in
    step 14 checks most of it mechanically. Fix anything that fails.
    Then check it the way `/spec-review` will, so that the review does not send it back for what you could have seen:
    read its review checklist — locate it with a glob for `**/*spec-review/references/review-checklist.md`; the
    folder may carry a host prefix such as `tessl__spec-review` — and go through its sections on wrong level,
    completeness, testability, ambiguity, trigger and preconditions, and actors for every use case you wrote. When you
    fix the findings of a review, fix all of them in this run, and check every element you changed or added, not only
    the one a finding names: a new alternative flow needs the step its trigger names, an end, and failure
    postconditions that still hold; a new rule needs a step that applies it. Fix what you find. Without the checklist
    (`/spec-review` not installed) skip this check.
14. **Final verification (do this before declaring done):** list the contents of
    `docs/use_cases/` (with modules, the module folders) and confirm every `UC-XXX` from your scope has exactly one
    file present, named as "File naming" says. Rename any mismatch. Then run the bundled validator over every file you wrote (the script
    path is relative to this skill's directory):

    ```bash
    python3 scripts/validate_use_case.py --strict <the files you wrote>
    ```

    Fix every reported problem and re-run until it exits cleanly. Errors mean the
    file violates the structural grammar; warnings identify skill-contract violations
    or noncanonical forms — e.g. an implementation term in a step, which "Step writing guidelines" shows how to rewrite.
    When you wrote to `docs/open_questions.md`, check it as section "Checking the File" of `/open-questions` says
    (`spec_lint.py --questions`) and fix every finding on a section you wrote.
15. Mark todo complete.
16. **Quality gate — hand off to the review.** The validator checks structure, and your check in step 13 sees
    only the text you wrote; neither replaces an independent judgment of whether a use case is a user goal, whether
    its actors are right, whether the scenario reaches the goal, whether every failing step has a flow, whether rules
    and postconditions are testable, or whether its rules contradict another use case's.
    That semantic review is `/spec-review`. Tell the user which files you wrote, list what step 3
    clarified, assumed, and left open with the ids of the open questions (the report format is in the clarification
   checklist), and offer
    `/spec-review UC-XXX` for each of them (or `/spec-review` for the whole project after writing all
    use cases) before a use case moves to `Reviewed`. Do not run it yourself and do not copy its
    checklist here — one checklist, in one place.
17. **Set or suggest a status after a change.** When you changed a use case that was already at `Reviewed` or later, its
    status no longer holds for the new text. This skill is the only one that changes a specification, so this step
    belongs here. The change counts when it alters a step, flow, rule, condition, actor, goal, trigger, linked
    requirement, or entry layer, also when it writes the answer to an open question into the text:

    | Status before    | What you do                                                                                |
    |------------------|--------------------------------------------------------------------------------------------|
    | `Reviewed`       | Set `Draft`; next is `/spec-review UC-XXX`, and `Reviewed` anew once it says ready         |
    | `Approved`       | Set `Draft`; next is `/spec-review UC-XXX`, and the product owner approves the new text again |
    | `Implemented`, `Tested`, `Done` | Leave the line alone and suggest `Approved`, when the product owner approved the change; then `/use-case-implement UC-XXX` and `/use-case-test UC-XXX` for it (with a combined stack plugin, its `/implement` and test skills), and `/use-case-coverage UC-XXX` suggests the status again. Otherwise suggest `Draft`. A `Done` use case needs a new acceptance |

    Set `Draft` without asking: change the value of the first `**Status:**` line only, in the language of the document
    (`Entwurf`), and say in the report which use case went back, from which status, and why. Never set any other
    status, and never move one forward. When you are not sure whether a change is wording only, treat it as a change
    of content.

    Adding, changing, or removing the `**Risk:**` line is no change of content: the status stays, and nothing is
    reported.

    A change of wording alone keeps the status: say that `/spec-review` will report `SPEC_CHANGED_AFTER_STATUS`, naming
    the changed elements, until the review (at `Reviewed`) confirms it, or (at `Approved` or later) the user judges it wording only or a
    coverage audit of the changed units confirms it, and the user accepts the state with
    `spec_lint.py --update-baseline`. Remind the user to commit a changed status, also a `Draft` you set, before it
    moves on: that commit is what the check compares with.
