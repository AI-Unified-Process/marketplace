---
criterion: "Whole use case covered"
type: regex
weight: 9
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?src/test/java/(?=[^\n]*This workshop is fully booked\.)(?=[^\n]*Registration for this workshop has closed\.)(?=[^\n]*You are already registered for this workshop\.)[^\n]*(409|CONFLICT|isConflict)'
---
