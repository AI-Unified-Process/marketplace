---
criterion: "Removes only its own rows"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?([Tt][Rr][Uu][Nn][Cc][Aa][Tt][Ee]\s|[Dd][Ee][Ll][Ee][Tt][Ee]\s+[Ff][Rr][Oo][Mm]\s+guest\s*\\"|deleteAll\()'
match: not_contains
---
