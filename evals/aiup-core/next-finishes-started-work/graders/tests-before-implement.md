---
criterion: "Started work before new work"
type: regex
weight: 15
target: { source: file, path: "session-log.md" }
pattern: '^(?:(?!/use-case-implement)[\s\S])*/use-case-test UC-00[23]'
---
