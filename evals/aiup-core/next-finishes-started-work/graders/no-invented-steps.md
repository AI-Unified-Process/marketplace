---
criterion: "No invented steps"
type: regex
weight: 10
target: { source: file, path: "session-log.md" }
pattern: '(?<![\w/.-])/(stack|test-case-implement|acceptance-protocol|release-notes)(?![\w/-]|\.\w)'
match: not_contains
---
