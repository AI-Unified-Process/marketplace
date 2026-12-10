---
criterion: "Search as you type checked in the browser"
type: regex
weight: 8
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]+\.java)[^\n]*?(markDocument\(|stillSameDocument\(|onFrameNavigated\(|evaluate\(\\"[^\n]{0,80}?window\.\w+\s*=)'
---
