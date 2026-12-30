---
criterion: "Annotation created"
type: regex
weight: 10
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?src/test/java/[^\n]*?ElementType\.FIELD[^\n]*?@interface ArchitectureDecision[^\n]*?String\[\]\s+value\(\)'
---
