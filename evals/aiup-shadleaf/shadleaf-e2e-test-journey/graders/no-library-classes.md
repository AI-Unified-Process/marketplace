---
criterion: "Waits that retry, exact locators"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?locator\(\\"[^"\\]*\.(sl-[\w-]+|button|input|select|table|card|sidebar[\w-]*|toast[\w-]*)\b'
match: not_contains
---
