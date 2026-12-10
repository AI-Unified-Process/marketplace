---
criterion: "Post/redirect/get with the success message verbatim"
type: regex
weight: 7
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*Toast\.\w+\(\s*\\"Guest registered\\"\s*\))(?=.*addFlashAttribute\().*guest/ui/\w+\.java'
---
