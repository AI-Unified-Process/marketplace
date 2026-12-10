---
criterion: "Form bound with validation"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*<sl:button[^>]*type=\\"submit\\"[^>]*>(?:\s|\\n)*Register(?:\s|\\n)*</sl:button>).*templates/guests/[\w-]+\.html'
---
