---
criterion: "Form bound with validation"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*@PostMapping\b)(?=.*@Valid\b)(?=.*BindingResult\s+\w+)(?=.*hasErrors\(\)).*guest/ui/\w+\.java'
---
