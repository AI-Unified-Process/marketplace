---
criterion: "API tests written"
type: regex
weight: 15
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?src/test/java/[^\n]*?/api/workshops'
---
