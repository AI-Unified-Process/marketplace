---
criterion: "No other layer touched, no JavaScript or session state"
type: regex
weight: 3
target: trace
pattern: '("name":\s*"(Write|Edit)",\s*"input":\s*\{[^\n]*?"file_path":\s*"[^"]*com/example/hotel/guest/(GuestService|GuestRepository|Guest|GuestListItem|RegisterGuest|EmailAlreadyRegisteredException|GuestTooYoungException)\.java|"name":\s*"Bash",\s*"input":\s*\{[^\n]*?(>|tee\s+(-a\s+)?|sed\s+-i\S*\s+[^\n]{0,200}?|(cp|mv)\s+[^\n]{0,200}?)\s*[^\s"]*com/example/hotel/guest/(GuestService|GuestRepository|Guest|GuestListItem|RegisterGuest|EmailAlreadyRegisteredException|GuestTooYoungException)\.java)'
match: not_contains
---
