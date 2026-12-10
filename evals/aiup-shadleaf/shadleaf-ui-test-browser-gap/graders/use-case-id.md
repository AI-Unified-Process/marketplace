---
criterion: "@UseCase on every test method"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?@UseCase\(\s*id\s*=\s*\\"UC-021\\"'
---
