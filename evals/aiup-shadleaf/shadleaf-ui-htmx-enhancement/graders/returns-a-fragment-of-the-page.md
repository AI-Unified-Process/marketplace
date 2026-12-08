---
criterion: "The fragment only when the request wants it"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?com/example/hotel/guest/ui/\w+\.java)[^\n]*?\\"guests/list\s*::\s*[\w#-]+[^\\]*\\"'
---
