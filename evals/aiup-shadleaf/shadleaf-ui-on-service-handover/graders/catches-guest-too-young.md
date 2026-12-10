---
criterion: "A2 handled with the specified message"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*catch\s*\(\s*(final\s+)?([\w.]+\s*\|\s*)*GuestTooYoungException\b)(?=.*(\\"The guest must be at least 18 years old\\"|getMessage\(\))).*guest/ui/\w+\.java'
---
