---
criterion: "Sort and page links swap the results on htmx 4"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?templates/guests/list\.html)(?=[^\n]*?hx-target:inherited=)(?=[^\n]*?hx-select:inherited=)'
---
