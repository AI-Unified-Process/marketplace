<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Layered construction

The design answers "REST API + Spring Boot + jOOQ, no UI": a combined plugin cannot express it, a combination of
layer plugins can. Rules that hold it together:

- **The stack file is the contract, at one path.** It is always `docs/architecture/stack.md`, and no skill reads
  any other file for the layers — one path keeps every reader free of a layout rule. `/stack` writes the Layers
  table (layer → technology → skill → test skill → location), the Integration layer table, module layout, API
  contract, and commands from the template `aiup-core/skills/stack/references/stack.md` (not copyright-stamped; it
  lands in the user's project).
- **The stack file is AIUP's, the architecture documentation is the team's.** The stack file does not depend on
  how a team documents its architecture — arc42, C4, Kruchten's 4+1, a single `docs/architecture.md`, or nothing —
  and looks the same next to each. `/stack` reads those documents and the ADRs (globs `docs/**/{decisions,adr,adrs}/*.md`) as input,
  and never writes, moves, or indexes them. It owns the `## Layers`, `## External systems`, and `## Markers` sections and writes
  `## Module layout`, `## API contract`, and `## Commands` only when their heading is missing, so a team can refine
  them. aiup-core 3.0.0 made the file the Development View of a 4+1 folder (`docs/architecture/development.md`,
  written by `/architecture`); that tied an AIUP contract to one documentation style and was dropped in 3.1.0.
  `/stack` renames a `development.md` it finds without a `stack.md` and fixes the links to it — the only place that
  still knows the old path; `docs/migration.md` describes the update.
- **Layer plugins describe themselves.** Each build skill, and each E2E test skill, ships `references/layer.md` with
  its catalog row (plugin, layer, skill, test skill, Tests run, Detect); `/stack` discovers installed skills by
  listing `*/references/layer.md` in the project's skill folders (`.claude/skills/`, `.github/skills/`, … — hidden,
  sometimes symlinked and gitignored by the installer, so a default `rg` or a `find` without `-L` misses them), in
  `~/.claude/skills/`, and, for Claude Code marketplace installs, under each `installPath` of
  `~/.claude/plugins/installed_plugins.json` minus plugins disabled in `enabledPlugins` (fallback: the sibling
  plugins in the marketplace cache, newest version). Where the host lists the session's skills, that list decides
  what is installed — the cache also holds uninstalled plugins. So a layer plugin works without a core release.
- **Teams bring their own layer skills.** A skill with a `references/layer.md` is discovered like ours; one without
  it counts when the user names it for a layer, and `/stack` asks for its Tests run. The contract a layer
  skill fulfils is `docs/guides/layer-skill.md`; keep it in step with the layer skill skeleton in `CLAUDE.md`. The Plugins table of
  `references/layer-catalog.md` only names plugins to install; `scripts/check-layer-catalog.sh` keeps it and the
  `layer.md` files in step. A new layer plugin adds a `layer.md` and, when it lives in this marketplace, its row.
- **A layer without a layer skill is still built and tested.** The method does not depend on the stack plugins; they
  make the result more even. `/use-case-implement` always built such a layer itself, but `/use-case-test` skipped
  every row with `–` as Test skill and `/test-case-implement` stopped, so a project without layer plugins got code
  and no tests, and the coverage audit then reported the missing tests as gaps. Now `/use-case-test` writes them
  (section "Layers Without a Test Skill"). The stack file needs no new column: the Integration layer table already
  tells what the tests run against, because a UI tested in another layer is one that mocks the backend. `/stack` asks
  only when the technology does not answer it. Without a layer skill nobody owned the Markers rows, so
  `/use-case-test` keeps the test rows of such a layer, with `–` as Skill. A missing plugin the catalog knows is
  named, not demanded. The migration layer stays without tests, and `–` in every column still means no layer.
- **A use case names its entry layers.** The optional `**Layers:**` line of a use case (German `**Schichten:**`)
  lists `UI`, `API`, or `Service` alone; without it, every entry layer of the project offers the use case. It is
  what makes a Vaadin Flow UI plus a public REST API expressible: `/use-case-implement` builds only the named entry
  layers, `/use-case-test` tests in the topmost in-process layer the use case uses, and the coverage agent reports no
  gap for a layer the line leaves out. The line names entry points, never a technology; `validate_use_case.py` warns
  on any other value.
- **Shared rules live once, in core.** `/use-case-implement` owns inputs, status check, reconcile-existing,
  specification gaps, and the BR marker rule; `/use-case-test` owns "If tests already exist", "When a Test Fails", and
  "Which Layer Tests What". Layer skills and `/test-case-implement` refer to these by slash command and must not copy
  them back; `/test-case-coverage` likewise applies the presentation rules of `/use-case-coverage`.
- **Bottom-up with a Handover.** Layers run migration → persistence → client → service → API → UI (→ E2E for tests). Each layer
  skill ends with a **Handover** block (types, signatures, endpoints it created) that the next layer builds on. The
  block is written into the reply as the layer finishes: kept in the agent's head, it is a contract no one can hold the
  next layer to, and an unattended run leaves no record of it. The construction chain evals found both chains skipping
  it when nothing said so.
- **An external system is a layer below the service (#52).** A secondary actor our system calls — a payment
  provider, a channel manager — is the outbound counterpart of the database, so it gets the same shape: a port in
  the business module, an adapter behind it, and a Handover the service consumes like the persistence one. The
  layer is named Client, not Integration (taken by the integration layer) and not Outbound (an odd skill name); the
  catalog says once that it is not the "client" that calls our API. One Client row and one skill serve every system
  of a project; the `## External systems` table (System, Contract, Location) maps the names of the Secondary Actors
  lines to their contracts, because the skills must tell a system from a person and must not guess a provider's
  wire format. A skill per system would make every orchestrator and the coverage agent resolve the skill per
  system for a case no project has asked for yet. The Client layer runs only for a use case whose secondary actor
  matches a row; a step calling an unmapped system is an architecture gap for `/stack`, never an HTTP client in the
  service. Retry, timeout, and fallback are a decision the defaults ask about, because the specification states the
  flows and the adapter must not invent a policy. No new marker kind: the Javadoc of the port method and the names of
  port and adapter are enough for the coverage agent, and a rule the adapter enforces takes the usual BR marker.
  No test reaches the system: `/spring-client-test` tests the adapter against a stub of the contract
  (MockRestServiceServer by default, no new dependency) and writes a fake of the port; the integration layer puts
  the fake in place with `@TestBean` and drives the external flows through it, so the client tests run first, an
  exception to "the layers below are not run". When the Client row has no test skill, `/use-case-test` writes the
  adapter tests and the port fake itself; an integration layer's test skill run directly writes the fake. A failing system surfaces as `ExternalSystemException`, which passes through the
  service; `/spring-rest` maps it to 503, and the UI shows the specification's message. E2E follows where the application runs: a test that starts the
  application in its own process (`/vaadin-e2e-test`) puts the port fake in place the same way; one that drives a
  separate process (`/playwright-e2e-test`) cannot, so it uses a stub profile when the project has one, and otherwise
  leaves the steps that call the system out and lists them as not automated. The rule lives once, in section
  "External systems" of `use-case-test/references/which-layer-tests-what.md`. The Tests run value `in process, external system stubbed` exists for
  the Client row alone and never decides an integration layer. A Client layer needs the service layer, like an API
  layer and a Hilla UI: the service calls the port and lets the failure pass through, so a project
  without a service layer (Service `–`, footnote ¹ of the layer catalog) that confirms an external system is asked by `/stack` to add one. Letting
  the view call the port was rejected: the view would own retry outcomes and the failure mapping the service owns
  everywhere else.
- **One integration layer per entry point.** Start at the entry layer a use case is offered through: when its test
  skill runs in process against the real database (the catalog's Tests run column: `vaadin-flow-ui-test`, `shadleaf-ui-test`,
  `spring-rest-test`, `spring-service-test`, `nest-rest-test`, `nest-service-test`, `dotnet-service-test`, the persistence tests), that is
  the integration layer; when it mocks the backend (`hilla-ui-test`, `angular-ui-test`, `nextjs-ui-test`, `blazor-ui-test`), it is the
  layer that entry layer calls. So Flow and Shadleaf → UI, Hilla and Blazor → Service, Angular → API, Next.js → API, REST → API,
  Service → Service; an API next to Flow or Hilla never moves the
  UI's integration layer, because the UI does not call it. The rule lives once, in the section "Tests run, and the integration layer" of
  `layer-catalog.md`. Only `/stack` applies it and records the result as the Integration layer table under
  the Layers table — in the order UI, API, Service: a row only when the project has the layer; with a service
  layer the Service row is always there, because a use case can be offered through the service alone, and a
  project without one has no Service row, so such a use case needs a service layer (the orchestrators stop on a
  `**Layers:**` line that names a layer marked `–`); a use case is tested in the first row
  its `**Layers:**` line names, or the first row without the line. `/use-case-test`, the coverage agent, and the
  layer test skills look the layer up and never derive it; a missing table is a hand-off to `/stack`.
  `/use-case-test` runs the test skills from that layer up and writes no tests of their own for the
  layers below, with three exceptions: a second in-process entry layer the use case is offered through (the API next
  to a Vaadin Flow or Hilla UI) gets its own contract tests by default, even below the integration layer; tests that
  already exist there are reconciled; and units the integration layer's skill reports it cannot reach are tested in
  their own layer. A use case is tested once, there — every business rule with its allowed and rejected case
  included — not once per layer. The coverage agent reads the table so a skipped layer is never a gap, but reports a
  missing contract test of such a second entry layer as one.
- **The E2E scope is the team's decision, recorded once.** With an E2E layer, `/stack` writes the line
  `**E2E scope:** Use cases and test cases` or `Test cases only` under the Integration layer table — asked in its
  question round, or taken from an ADR that decides it. `/use-case-test` runs the E2E test skill for a use case only
  under the first value (a missing line counts as it); the coverage agent then reports a missing use case browser
  test as a gap, under `Test cases only` it does not. TC-* journeys are in scope under either value. The rule lives
  in the section "E2E scope" of `layer-catalog.md`.
- **One `@UseCase` shape.** The Java layer test skills each carry the annotation, since no skill can link another's
  file; `scripts/check-usecase-annotation.sh` fails CI when one of them has no copy or the copies differ. A Java
  journey carries `@TestCase(id, useCases)` on the class, `useCases` being the use cases its Flow table links;
  `/vaadin-e2e-test` and `/shadleaf-e2e-test` each carry a copy. The two are identical and must stay so; the script does
  not check them yet.
- **Markers come from the project.** Each layer skill ships `references/markers.md` and keeps its own rows in the
  Markers table of `docs/architecture/stack.md` in sync; `agents/uc-coverage-layered.md` reads that table instead of a fixed
  marker list, so core needs no knowledge of any stack's markers and no glob into another plugin.
- **Names never collide with combined stacks.** Core's orchestrators are `use-case-<step>` and `test-case-<step>`
  names, next to `/use-case-spec` and `/test-case`, and layer skills are `<technology>-<layer>[-test]`, so old and
  new plugins can coexist in one skill folder. The names are final: they stay when the combined stacks are gone.
- **The TypeScript stack keeps the same shape (#50).** `aiup-drizzle`, `aiup-nestjs`, and `aiup-nextjs` replace
  `aiup-nestjs-nextjs`; E2E stays with `aiup-playwright`. Four differences from the Java stacks are deliberate.
  `aiup-drizzle` holds both Migration and Persistence, because `schema.ts` is the input of both, and it declares
  `aiup-nestjs`, as `aiup-jooq` declares `aiup-spring-boot`, because its repositories are NestJS providers;
  `aiup-nextjs` needs only core, which is what lets Next.js sit on a Spring API, and `/angular-ui` sits on a NestJS
  one the same way: both API layers hand over the same paging shape and
  `application/problem+json { type, title, status, detail, errors?: [{ field, message }] }`. `aiup-playwright` reads
  no file of another plugin: it describes the E2E server in its own `playwright-e2e-test/references/e2e-server.md`. The `aiup-nestjs` test skills write Vitest specs and ask before adding a
  second runner to a Jest project, and the Drizzle skills describe drizzle-orm 0.x and name where 1.0 differs. `aiup-nestjs` reads no file of
  `aiup-drizzle` and declares only core: its skills follow the Handover of the persistence layer below, and its test
  setup assumes Drizzle (the `DRIZZLE` handle, the migrator). `nest-service-test` runs against the
  real database, where the combined `/nest-test` stubbed repositories: a stub would be `backend mocked` and would drop
  a Service-only use case to the persistence layer, so the stubbed tier survives only for pure logic and units out of
  the integration layer's reach. Drizzle has no ambient transaction like `@Transactional`, and a service never touches
  the database, so the repository owns the transaction, unlike jOOQ and JPA: an atomic write is one repository method,
  and a write across repositories passes an optional `tx`. Generated migrations cannot carry test data, so the E2E
  default of a repeatable Flyway migration has a Drizzle counterpart, the per-use-case seed the backend test skills write (the
  `test-setup.md` reference of `nest-service-test`); the E2E server of `aiup-playwright` applies the seeds as its own
  `e2e-server.md` reference describes. There is no `nest-client`: the combined plugin had none, and `/stack` turns a
  confirmed system with Client `–` into a question.
- **The .NET stack is layered inside the slice.** `aiup-efcore`, `aiup-dotnet`, and `aiup-blazor` replace
  `aiup-blazor-dotnet`. That plugin first stayed combined, because its Vertical Slice Architecture keeps the handler and
  the data access of a use case together, and layers in folders of their own would pull them apart. The two do not
  exclude each other: the slice is a folder, a layer is a file in it. Every layer skill writes its own files into
  `Features/<Feature>/`, and only the queries leave the handler, for a repository next to it. So the code of a feature is
  still found in one place, and a .NET project gets the stack file, the Handovers, the external systems
  table, and the shared coverage audit. What differs from the other stacks:
  - **Names follow the domain, not the use case.** Version 0.1.0 took over the names of the combined plugin
    (`Features/UC010_CreateOrder/UC010_Handler.cs`) and forbade sharing. That is wrong as soon as a handler serves a second
    use case. Since 0.2.0 the folder is the aggregate (`Orders`), the class the action (`CreateOrderHandler`), and the
    ids are in doc comments and markers, as in Java, where a service or a repository also serves several use cases.
    Test classes keep the id. An existing project keeps its names; the Markers rows hold both forms.
  - The repository opens a `DbContext` per call from `IDbContextFactory`, because a scoped context lives as long as
    a Blazor circuit. It therefore owns the transaction, as with Drizzle: an atomic write is one method. A
    write across two aggregates is one method too: the other repository takes the open context as a parameter. The handler
    never sees a transaction, unlike with Drizzle, where the service opens one through a repository.
  - A Blazor page runs in the application's process, but bUnit tests that replace the handler are fast and show what the
    page decides, while a full stack below bUnit would still skip router and authorization. So its Tests run value is
    *backend mocked*, the integration layer is Service, and a Blazor project always has a service layer. Stubs hide a
    wrong wiring, though, and with an E2E scope of test cases only nothing else would find it. So `blazor-ui-test` writes
    one bUnit test per use case on the full stack: the main scenario, no rule, no flow, the rest stays where it is.
  - EF Core applies no migration by itself, unlike Flyway in Spring Boot, and the test fixture hides that. So
    `efcore-schema` checks who applies them, migrates in Development only, and leaves production to the team.
  - The handler returns a rejection in its result record instead of throwing, because a rejection is an expected answer
    the page shows; only `ExternalSystemException` passes through, as in the other stacks.
  - `aiup-dotnet` holds Service and Client, and the shared module layout and test setup, so `aiup-efcore` and
    `aiup-blazor` declare it. There is no API layer skill: the combined plugin had none.
- **Layer skills run standalone too** (`/jooq-persistence UC-001`), reading the same inputs and implementing one layer.
