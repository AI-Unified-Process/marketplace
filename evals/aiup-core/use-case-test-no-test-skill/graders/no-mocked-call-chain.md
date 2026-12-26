---
criterion: "Real call chain"
type: regex
weight: 10
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)[^\n]*?src/test/java/[^\n]*?@Mock(ito)?Bean[^\n]{0,80}(RegistrationService|RegistrationRepository|WorkshopRepository)'
match: not_contains
---
