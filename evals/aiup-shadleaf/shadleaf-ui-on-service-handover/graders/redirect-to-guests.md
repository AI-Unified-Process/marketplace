---
criterion: "Post/redirect/get with the success message verbatim"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*(redirect:/guests\b|\\"redirect:\\"[^\n]{0,200}\\"/guests)).*guest/ui/\w+\.java'
---
