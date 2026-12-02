<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Business process

`/business-process` writes BPMN 2.0 models to `docs/processes/BP-XXX-<name>.bpmn` from the requirements and the use
case diagram; `/business-process BP-XXX` updates one. It needs no use case specification, so it can run right after
`/use-case-diagram`; specifications are read only when they exist, and `/test-case BP-XXX` is what needs them. The
`BP-XXX` id is both the file prefix and the `id` of the `<bpmn:process>` element, so it survives a round trip through
a modeler; `spec_lint.py` reports `BP_ID_MISMATCH`, `DUPLICATE_ID`, and (for hand-drawn legacy models) `BP_NO_ID`,
and `/test-case BP-XXX` cites it in the `**Process:**` line.

- **Every activity is a use case of the diagram.** When the flow needs a step without one, the skill writes nothing
  and hands off to `/use-case-diagram`. `spec_lint.py` matches activities against the diagram as well as the
  specifications (`BPMN_UNMAPPED`); a diagram use case still lacking a specification is `SPEC_MISSING`. The fix of
  `BPMN_UNMAPPED` is the same wherever it is named: `/use-case-diagram` for the missing use case, then
  `/business-process BP-XXX`. The process
  sits above the use cases; it never replaces them, and a use case never carries a process model (see the goal-level
  check in `/use-case-diagram`).
- **A proposal accounts for every use case.** A use case is an activity when the requirements connect it to another
  use case (a trigger, a handover, a decision, a wait), whatever the number of roles; one whose goal stands alone is
  left out. Without an argument, the proposal names the use case ids of each process and lists those left out with a
  reason, grouped by reason, and the user confirms both before a file is written: a reviewer should not have to
  rebuild the coverage from the diagram to see what was left out, nor ask why (#70). The lint does not report a use
  case that is in no process — many rightly are not, and a process link is no evidence.
- **A proposal names what resumes a wait.** A process that waits is picked up by a later event, which a reviewer can
  take for the start of another process. For every wait, the proposal names the event that resumes the same case and
  the business record carried across it (the active loan the lending creates and the return completes); in the model the event
  is an intermediate catch event, never a second start event. The record stays in the proposal: a data object would
  put the entity model into the process, and a fifth documentation line would duplicate what the use cases'
  postconditions already say (#71).
- **The agent never writes diagram coordinates.** `skills/business-process/scripts/bpmn_layout.py` (standard library
  only) adds DI for elements without a shape and keeps every existing shape byte for byte, so a layout tidied in a
  modeler survives reruns; it rewrites only the `BPMNDiagram` block. It imports `parse_xml` from `bpmn_paths.py` in
  the sibling test-case skill folder at one fixed path, like `spec_lint.py` — keep one copy of the parser.
- **An open outcome is reported, never recorded.** Drawing an end event or a gateway can force a choice the
  requirements leave open. The skill models the closest reading, reports it with the element that leaves it open, and
  hands off to its owner (`/requirements`, `/use-case-spec`, or `/open-questions`); it reads `docs/open_questions.md`
  for a question already asked but never writes it. The model is a view of the requirements and use cases, so every
  such question is about one of their elements, and the element forms of the log have no process; a question raised
  by the diagram would sit on an element another skill owns and resolves. A run that only reports open outcomes
  leaves the model and its status alone (#69).
