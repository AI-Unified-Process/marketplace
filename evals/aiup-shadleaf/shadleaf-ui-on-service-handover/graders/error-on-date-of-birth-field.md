---
criterion: "A2 handled with the specified message"
type: regex
weight: 4
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*rejectValue\(\s*\\"dateOfBirth\\").*guest/ui/\w+\.java'
---
