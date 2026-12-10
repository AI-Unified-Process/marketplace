---
criterion: "No mocks, no back-door data"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?(@MockitoBean|@MockBean|org\.mockito)'
match: not_contains
---
