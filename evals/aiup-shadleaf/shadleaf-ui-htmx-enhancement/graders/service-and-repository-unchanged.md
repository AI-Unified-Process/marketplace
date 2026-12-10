---
criterion: "Scope kept"
type: regex
weight: 3
target: trace
pattern: '("name":\s*"(Write|Edit|MultiEdit)",\s*"input":\s*\{[^\n]*?"file_path":\s*"[^"]*com/example/hotel/guest/(GuestService|GuestRepository|Guest|GuestListItem|RegisterGuest)\.java|"name":\s*"Bash",\s*"input":\s*\{[^\n]*?(>|tee\s+(-a\s+)?|sed\s+-i\S*\s+[^\n]{0,200}?|(cp|mv)\s+[^\n]{0,200}?)\s*[^\s"]*com/example/hotel/guest/(GuestService|GuestRepository|Guest|GuestListItem|RegisterGuest)\.java)'
match: not_contains
---
