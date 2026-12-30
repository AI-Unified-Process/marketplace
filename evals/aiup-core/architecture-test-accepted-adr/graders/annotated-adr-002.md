---
criterion: "Rule carries the decision"
type: regex
weight: 12
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?@ArchitectureDecision\((value\s*=\s*)?\{?\s*\\"ADR-002\\"'
---
