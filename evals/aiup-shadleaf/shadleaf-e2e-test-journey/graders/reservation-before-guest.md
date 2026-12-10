---
criterion: "Cleans up what the journey created"
type: regex
weight: 8
target: trace
pattern: '"name":\s*"(Write|Edit|MultiEdit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=[^\n]*?src/test/java/[\w/]*TC001\w*IT\.java)[^\n]*?[dD][eE][lL][eE][tT][eE]\s+[fF][rR][oO][mM]\s+reservation\b[^\n]*?\s+[wW][hH][eE][rR][eE]\b[^\n]*?[dD][eE][lL][eE][tT][eE]\s+[fF][rR][oO][mM]\s+guest\s+[wW][hH][eE][rR][eE]\b'
---
