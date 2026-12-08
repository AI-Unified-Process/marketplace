---
criterion: "BR-002 at its boundary"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?minusYears\(18\)(?!\s*\.\s*(plusDays|minusDays))'
---
