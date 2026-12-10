---
criterion: "Form bound with validation"
type: regex
weight: 6
target: trace
pattern: '"name":\s*"(Write|Edit|Bash)",\s*"input":\s*\{(?![^\n]{0,80}session-log\.md)(?=.*th:object=)(?=.*<sl:field\b)(?=.*th:field=\\"\*\{firstName\}\\")(?=.*th:field=\\"\*\{lastName\}\\")(?=.*th:field=\\"\*\{email\}\\")(?=.*th:field=\\"\*\{dateOfBirth\}\\").*templates/guests/[\w-]+\.html'
---
