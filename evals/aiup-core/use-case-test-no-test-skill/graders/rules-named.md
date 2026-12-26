---
criterion: "Whole use case covered"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?src/test/java/(?=[^\n]*BR-001)(?=[^\n]*BR-002)[^\n]*BR-003'
---
