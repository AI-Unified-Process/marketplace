<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Architecture tests in TypeScript: dependency-cruiser

## Dependency

`dependency-cruiser` as a development dependency, installed with the project's package manager. It is a new
dependency, asked first. A project that already checks its imports with another tool (`eslint-plugin-boundaries`, Nx
module boundaries, Sheriff) keeps it: put the id into the message or a comment directly above the rule.

## The rules

The rules live in the project's dependency-cruiser configuration, by default `.dependency-cruiser.cjs` next to
`package.json`:

```js
/** @type {import('dependency-cruiser').IConfiguration} */
module.exports = {
  forbidden: [
    {
      name: 'adr-003-ui-does-not-import-db',
      comment: 'ADR-003: the UI calls the API only',
      severity: 'error',
      from: { path: '^src/ui' },
      to: { path: '^src/db' },
    },
  ],
  options: {
    doNotFollow: { path: 'node_modules' },
    tsPreCompilationDeps: true,
    tsConfig: { fileName: 'tsconfig.json' },
  },
};
```

- **Name:** `adr-<number>-<the rule in words>`, lower case. The name is what the report shows on a violation. A rule
  for two decisions starts with both ids: `adr-003-adr-007-...`.
- **Severity:** `error`. The default is `warn`, which does not fail the build.
- **`forbidden`** only: a rule under `allowed` has no name and so no id.
- `tsConfig` resolves the path aliases of the project (`@/db`). Leave the line out when there is no `tsconfig.json`.
- dependency-cruiser sees imports, not decorators or class names. A decision about those cannot be checked with it;
  report it as not tested.

**A rule whose `from` or `to` matches no file passes silently.** Check both patterns against the source tree, and prove
the rule once: add a forbidden import to a file, see the run fail, and take the import out again.

## Running

Add a script to `package.json` and run it: `"test:architecture": "depcruise src --output-type err-long"`. `err-long`
prints the comment, and with it the decision. Unlike the Java and .NET tests, it does not run with the unit tests: look
at what the build server calls, and tell the user where to add the script when nothing calls it.

## Recording existing violations

Only after the user agrees: `depcruise-baseline src` writes `.dependency-cruiser-known-violations.json`, and the script
gets `--ignore-known`. The file belongs into version control; tell the user.
