---
criterion: "Search through the page without JavaScript"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?\\"Search by last name\\"'
---
