---
criterion: "Application in the test's own process"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?WebEnvironment\.RANDOM_PORT'
---
