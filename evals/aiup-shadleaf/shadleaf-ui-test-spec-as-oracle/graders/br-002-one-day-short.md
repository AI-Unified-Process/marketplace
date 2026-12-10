---
criterion: "BR-002 at its boundary"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?(minusYears\(18\)\.plusDays\(1\)|plusDays\(1\)\.minusYears\(18\)|minusYears\(18\)\.minusDays\(-1\))'
---
