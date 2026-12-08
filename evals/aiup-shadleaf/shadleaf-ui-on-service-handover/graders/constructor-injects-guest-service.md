---
criterion: "Calls the service, never the repository"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*\b\w+Controller\s*\([^)]*\bGuestService\s+\w+).*guest/ui/\w+\.java'
---
