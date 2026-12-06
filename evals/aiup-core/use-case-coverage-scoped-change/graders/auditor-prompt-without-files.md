---
criterion: "Delegated with the units only"
type: regex
weight: 3
target: trace
pattern: '"name":\s*"(?:Task|Agent)",\s*"input":\s*\{[^\n]*?"prompt":\s*"(?:[^"\\]|\\.)*?(?:\.java\b|\.sql\b|RegistrationService|RegisterParticipant|RegisterForWorkshopView|V2__create_registration)'
match: not_contains
---
