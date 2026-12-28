<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Risk

Every use case goes through the same stations, gates, and review, and the pull request of the Werkstatt gave a search
screen the same weight as a pension calculation (#111). The priority of a requirement does not help: it says how
important a feature is, not how much damage a wrong result causes. A use case can now say it on an optional
`**Risk:**` line.

- **One value.** `High` is the only one. `Low` would invite teams to skip checks, and `Medium` says nothing a reviewer
  can act on. A use case without the line is treated as before.
- **The reason is required.** "High" alone sends the reviewer searching; "a wrong amount is paid out" says what to look
  for.
- **A person decides.** `/use-case-spec` may suggest the line but never writes it without a yes. An agent that marks its
  own work as risky would soon mark everything.
- **It guides the review, nothing else.** The Werkstatt's pull request shows the use case first, with the reason and a
  checklist of its business rules, each linked to the code and the test the audit cites. Nobody but a person ticks it.
  The gates stay the same, because they already ask for code and a test for every rule.
- **No extra browser test.** The first draft asked for one also under the E2E scope `Test cases only`. An E2E test
  walks the flows an actor sees, not every rule, so it adds little where a rule is critical, and the E2E skills of four
  plugins would have needed the exception.
- **A change of the line is no change of the specification.** Nothing that is built or tested depends on it, so
  `SPEC_CHANGED_AFTER_STATUS` and the anchors of the user guide leave it out, in the Overview only.
- **A link only when the file is certain.** The audit cites a file by its name. For a high-risk use case the Werkstatt
  asks for the path; a citation that fits no file, or more than one, stays text, because a wrong link is worse than
  none. The links name the commit the use case ended with, so the line numbers stay right.
- **The matrix is unchanged without the line.** The Risk column of `--trace` and of the HTML report appears only when a
  use case has one.

Whether the line helps depends on how often a team uses it: when almost every use case is `High`, it orders nothing.
