---
criterion: "Entry from the Guests view"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*<!--/\*\s*UC-020).*templates/guests/[\w-]+\.html'
---
