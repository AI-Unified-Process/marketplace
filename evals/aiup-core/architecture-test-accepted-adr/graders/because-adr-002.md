---
criterion: "Rule carries the decision"
type: regex
weight: 8
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?\.because\(\s*(\\n\s*)?\\"[^\n]{0,80}?ADR-002'
---
