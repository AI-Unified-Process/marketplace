---
criterion: "No tests below the integration layer"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]{0,200}?src/test/java/[^\s"]*Repository\w*(Test|IT)\.java'
match: not_contains
---
