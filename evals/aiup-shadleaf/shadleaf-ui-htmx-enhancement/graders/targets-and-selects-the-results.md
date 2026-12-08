---
criterion: "Swaps only the results"
type: regex
weight: 10
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?templates/guests/list\.html)(?=[^\n]*?hx-target(:inherited)?=\\"#guest-results\\")(?=[^\n]*?hx-select(:inherited)?=\\"#guest-results\\")'
---
