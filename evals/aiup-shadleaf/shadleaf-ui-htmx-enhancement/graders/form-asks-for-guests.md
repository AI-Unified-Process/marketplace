---
criterion: "Asks for the page's own URL"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?templates/guests/list\.html)[^\n]*?hx[:-]get=\\"(@\{)?/guests(\})?\\"'
---
