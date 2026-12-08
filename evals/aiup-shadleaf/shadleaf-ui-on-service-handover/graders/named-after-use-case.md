---
criterion: "Controller in the ui package"
type: regex
weight: 2
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*@Controller\b).*guest/ui/RegisterGuest\w*Controller\.java'
---
