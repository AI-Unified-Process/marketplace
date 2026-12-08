---
criterion: "Located by what the actor sees"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?(querySelector(All)?\(\\"[^\\"]*\.[a-z]|getByXPath\(\\"[^\\"]*@class|getElementsByAttribute\([^)]*\\"class\\")'
match: not_contains
---
