---
criterion: "Journey class and @TestCase"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?@TestCase\(\s*id\s*=\s*\\"TC-001\\",\s*useCases\s*=\s*\{\s*\\"UC-020\\",\s*\\"UC-021\\",\s*\\"UC-030\\"\s*\}'
---
