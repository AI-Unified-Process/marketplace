---
criterion: "Rule for ADR-002"
type: regex
weight: 12
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?@ArchTest[^\n]*?Controller[^\n]*?(should|Should)[^\n]*?Repository'
---
