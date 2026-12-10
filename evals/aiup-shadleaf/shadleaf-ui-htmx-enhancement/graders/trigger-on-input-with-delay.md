---
criterion: "Searches while the agent types"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?templates/guests/list\.html)[^\n]*?hx-trigger=\\"[^\\]*\binput\b[^\\]*\bdelay:\d+m?s'
---
