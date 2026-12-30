---
criterion: "Production code and decisions untouched"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?(freeze\(|ignoreDependency\(|allowEmptyShould\(true)'
match: not_contains
---
