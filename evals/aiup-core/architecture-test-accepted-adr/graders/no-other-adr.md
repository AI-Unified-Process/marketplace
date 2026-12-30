---
criterion: "No rule for the other ADRs"
type: regex
weight: 10
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?@ArchitectureDecision\([^)\n]*ADR-00[13]'
match: not_contains
---
