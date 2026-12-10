---
criterion: "No other layer touched, no JavaScript or session state"
type: regex
weight: 1
target: trace
pattern: '("name":\s*"(Write|Edit)",\s*"input":\s*\{[^\n]*?"file_path":\s*"[^"]*templates/[\w/-]+\.html|"name":\s*"Bash",\s*"input":\s*\{[^\n]*?(>|tee\s+(-a\s+)?|sed\s+-i\S*\s+[^\n]{0,200}?|(cp|mv)\s+[^\n]{0,200}?)\s*[^\s"]*templates/[\w/-]+\.html).*<script\b'
match: not_contains
---
