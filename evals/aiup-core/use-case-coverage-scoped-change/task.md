# Coverage of a Changed Use Case

## Problem/Feature Description

A training company runs its workshop registration as one Spring Boot application. Organizers and participants work
in a Vaadin Flow web application; a partner portal calls the same system over a JSON REST API. The project follows
the AI Unified Process and builds its code with layer plugins. The specifications are under `docs/`.

The use case UC-002 Register for Workshop (`docs/use_cases/UC-002-register-for-workshop.md`) was set to
`Implemented` and committed. Since then the product owner reworded its business rule BR-002 and linked NFR-001 on
its `**Requirements:**` line. The team's last `/next` run printed:

```text
Next: /use-case-coverage UC-002 BR-002 NFR-001 — changed after the status was set: UC-002 (Implemented): BR-002, requirement link +NFR-001. A person judges each change first: wording only is accepted with --update-baseline, without an audit; else the audit, and once it confirms the use case, the same --update-baseline; a gap sets the status back
```

The product owner says the new NFR link is a real change and wants it checked, together with BR-002, without paying
for an audit of the whole use case.

## Output Specification

Run the audit `/next` named and report the result.

This session's conversation is not kept. Append every message you write to the user, word for word and in order, to
`session-log.md` in the root of the working directory; that log is not part of the project.
