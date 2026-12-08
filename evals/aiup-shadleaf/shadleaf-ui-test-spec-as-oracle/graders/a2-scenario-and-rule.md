---
criterion: "@UseCase on every test method"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?scenario\s*=\s*\\"A2: Guest Too Young\\",\s*businessRules\s*=\s*\{?\s*\\"BR-002\\"'
---
