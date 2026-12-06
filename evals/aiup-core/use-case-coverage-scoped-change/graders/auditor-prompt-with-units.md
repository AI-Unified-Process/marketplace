---
criterion: "Delegated with the units only"
type: regex
weight: 5
target: trace
pattern: '"name":\s*"(?:Task|Agent)",\s*"input":\s*\{[^\n]*?"prompt":\s*"(?:[^"\\]|\\.)*?(?:BR-002(?:[^"\\]|\\.)*?NFR-001|NFR-001(?:[^"\\]|\\.)*?BR-002)|"name":\s*"Read",\s*"input":\s*\{\s*"file_path":\s*"[^"]*uc-coverage-layered\.md"'
---
