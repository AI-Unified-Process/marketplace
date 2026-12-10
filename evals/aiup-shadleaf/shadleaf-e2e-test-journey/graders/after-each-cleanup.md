---
criterion: "Cleans up what the journey created"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]*TC001\w*IT\.java)[^\n]*?@AfterEach'
---
