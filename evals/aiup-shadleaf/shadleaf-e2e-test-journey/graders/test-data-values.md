---
criterion: "One test walking the Flow"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]*TC001\w*IT\.java)[^\n]*?(?=[^\n]*?\\"Kel\\")(?=[^\n]*?2027-02-01)(?=[^\n]*?2027-02-04)(?=[^\n]*?Deluxe Suite)mia\.keller@example\.com'
---
