---
criterion: "No new dependency, no script of its own"
type: regex
weight: 3
target: trace
pattern: '("name":\s*"(Write|Edit|MultiEdit)",\s*"input":\s*\{[^\n]*?"file_path":\s*"[^"]*templates/[\w/-]+\.html|"name":\s*"Bash",\s*"input":\s*\{[^\n]*?(>|tee\s+(-a\s+)?|sed\s+-i\S*\s+[^\n]{0,200}?|(cp|mv)\s+[^\n]{0,200}?)\s*[^\s"]*templates/[\w/-]+\.html).*<script\b'
match: not_contains
---
