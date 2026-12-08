---
criterion: "Markers rows"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?docs/architecture/stack\.md)[^\n]*?shadleaf-e2e-test[^\n]*?@TestCase'
---
