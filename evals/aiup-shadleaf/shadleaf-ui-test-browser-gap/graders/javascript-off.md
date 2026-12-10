---
criterion: "No browser in the page tests"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?setJavaScriptEnabled\(\s*true'
match: not_contains
---
