<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Design notes

Why the marketplace is built the way it is. These pages are for maintainers; the rules they explain are summarized
in the repository's `CLAUDE.md`, and a change to a rule is made there and here together.

| Page                                                  | Explains                                                                       |
|-------------------------------------------------------|--------------------------------------------------------------------------------|
| [Layered construction](layered-construction.md)       | The stack file, layer discovery, the integration layer, E2E scope, and markers |
| [Spec review](spec-review.md)                         | The lint, the semantic review sub-agent, and why the review converges          |
| [Next step](next.md)                                  | Why `/next` is a mode of the spec lint and how it orders the steps             |
| [Open questions](open-questions.md)                   | The log of specification gaps, who writes what, and blocking questions         |
| [Architecture decisions](architecture-decisions.md)   | ADRs linked to NFRs and constraints, statuses, lint, and architecture tests    |
| [Decision rights](decision-rights.md)                 | What the agent decides alone, asks about first, or never does                  |
| [Mockups](mockups.md)                                 | The optional mockup line and why the specification wins over it                |
| [API contracts](api-contracts.md)                     | The optional API line and why the agreed contract binds the API layer          |
| [Risk](risk.md)                                       | The optional risk line and why it guides the review only                       |
| [Modules in the diagrams](modules.md)                 | Splitting the use case diagram and the entity model by module                  |
| [Business process](business-process.md)               | BPMN models, BP ids, and the layout script                                     |
| [Transition](transition.md)                           | User guide, acceptance protocol, release notes, and who sets `Done`            |
| [Coverage sub-agent](coverage-agent.md)               | The read-only coverage auditor and its front door                              |
| [Eval scenarios](evals.md)                            | What the scenarios cover, real layer-skill fixtures, and the end-to-end chain  |
| [Werkstatt](werkstatt.md)                             | Building the approved use cases of a change: branch model, gates, andon cord   |
| [Plugin independence](plugin-independence.md)         | Why open-source plugins define the contracts their consumers must follow       |
