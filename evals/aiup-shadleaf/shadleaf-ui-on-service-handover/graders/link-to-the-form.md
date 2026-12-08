---
criterion: "Entry from the Guests view"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*th:href=\\"@\{/guests/[\w-]+).*templates/(guests/list|layout/main)\.html'
---
