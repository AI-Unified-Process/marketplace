---
criterion: "One test walking the Flow"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]*TC001\w*IT\.java)[^\n]*?//\s*Step 1\b[^\n]*?//\s*Step 2\b[^\n]*?//\s*Step 3\b'
---
