---
criterion: "Asks for the page's own URL"
type: regex
weight: 6
target: trace
pattern: '("name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{[^\n]*?(Mapping\(\s*((value|path)\s*=\s*)?\{?\s*\\"/?(guests/)?(search|table|results|rows|fragment|list|filter|partial)\b|hx[:-]get=\\"(@\{)?/guests/(search|table|results|rows|fragment|list|filter|partial)))'
match: not_contains
---
