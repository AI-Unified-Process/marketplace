<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Which Layer Tests What

The full rules behind the section of the same name in `/use-case-test`. Layer test skills that
refer to "Which Layer Tests What" of `/use-case-test` mean these rules.

A layer whose Test skill is `–` although it has a technology is tested by the same rules: where they say that its test
skill runs, `/use-case-test` writes the tests itself ("Layers Without a Test Skill" there).

## Per layer

The Integration layer table under the Layers table of `docs/architecture/stack.md` names, per entry layer, the
layer whose tests run in process against the real service and database. `/stack` derives it; look the
layer up, never derive it again. Its tests exercise every layer below it for real, so a use case is tested once,
there — not once per layer:

- **The integration layer tests the use case**: the main success scenario, every alternative flow, every business
  rule with its allowed and its rejected case at the boundary the rule names, the preconditions, the postconditions
  read back from the persisted state (not only as the view or the response shows them), and the limit of every
  linked NFR or constraint a test can observe — through its own entry point: the view, the endpoint, or the service
  method. A rule that needs a competing change (a stale version, a row inserted after the actor loaded the form)
  arranges that row through the repository after the load; this is the one exception to seeding data only through
  the test migrations. A flow whose trigger the shared test data rules out (an empty list, no row for a step to
  find) deletes those rows inside a test transaction that rolls back, when the entry point runs in the test's thread
  (Browserless, MockMvc, a direct service or repository call), and only when the flow reads. Never delete shared rows
  for good, and never check the flow's message while its trigger does not hold. Where the entry point runs in a
  server of its own (a live HTTP server, a browser), the flow is a unit that layer cannot reach.
- **The layers below it are not run**, with three exceptions. A second entry layer that runs in process tests its
  own contract (see below), also when it sits below the integration layer — the API next to a Vaadin Flow UI. A
  layer that already holds tests of this use case runs to reconcile them ("If Tests for This Use Case Already Exist" in `/use-case-test`) rather than leave them to go
  stale. And when the integration layer's test skill
  reports units it cannot reach through its entry point (a service method only a job calls, a query only another
  use case's view runs), the test skill of the layer that owns each unit runs for exactly those units. Otherwise a
  lower layer is written only when the arguments name it.
- **A UI layer above the integration layer** whose tests mock the backend (Hilla, Angular, Next.js) tests what the UI
  decides and that a rejection reaches the actor with the specified message, not the rule again.
- **The E2E layer** tests the main success scenario and the alternative flows an actor sees, not every rule, and
  leaves out a flow the shared test data rules out, which the integration layer covers — and
  only when the `**E2E scope:**` line under the Integration layer table reads `Use cases and test cases` or is
  missing. `Test cases only` leaves browser tests to `/test-case-implement`: the use case gets none.
- **A second entry layer that also runs in process** — an API next to a Vaadin Flow or Hilla UI, both of which the
  use case offers — tests its own contract, not the use case again: the main success scenario through its entry point, every
  alternative flow's response or message as the caller sees it, and the input validation mapping. A business
  rule's allowed and rejected cases at the boundary stay in the integration layer.
- **When the service layer is the integration layer**, its tests use the integration style — the real persistence
  layer and database — even in a hexagonal project; the plain unit test with a fake port is written only when
  `service` is named. `/spring-service-test` states this.

When a layer has nothing of its own to test for this use case, its test skill says so instead of writing a test that
repeats another layer.

## External systems

A use case whose `**Secondary Actors:**` line names a system of the `## External systems` table of the stack file
calls that system through the Client layer (the layer catalog of `/stack`, "External systems"). No test of any
layer reaches the real system, a provider's sandbox included:

- **The client layer runs first**, whatever the integration layer is — an exception to "the layers below it are not
  run", because the integration layer replaces the adapter and so cannot exercise it. Its test skill tests each
  adapter against a stub of the contract: the request on the wire, the mapping, and each alternative flow the
  system causes. It also writes a fake of each port and names it in its hand-off.
- **The integration layer** puts that fake in place of the adapter — `@TestBean` or the project's equivalent in an
  in-process test — and tests the use case as always: the main success scenario with the fake's normal answer,
  every alternative flow the external system causes by switching the fake to it (`declineNext()`), and the
  postconditions, including what was sent (`charges()`). Never a stub server, never a real call. A test skill that
  finds no fake for a mapped system reports it and runs the client test skill's fake first, rather than mocking the
  adapter ad hoc. In a stack whose Client row has no test skill (Test skill `–`), `/use-case-test` tests the
  adapter and writes the fake itself before the integration layer runs. An integration layer's test skill run directly
  there, or one that still finds no fake, writes the fake of the port itself, once per system, where its own rules
  place test doubles, and puts it in place the same way.
- **A UI above the integration layer that mocks the backend** sees only the service's exceptions and needs nothing
  of its own. The exception is a test of that layer that starts the application context all the same — the
  endpoint contract test `/hilla-ui-test` writes: it puts the same fake in place and drives the flows the system
  causes through it, exactly as the integration layer does.
- **E2E** depends on how its test starts the application:
  - *In the test's own process* — a Spring Boot test on a random port, as `/vaadin-e2e-test` writes it: the test
    puts the same fake in place of the adapter (`@TestBean` or the project's equivalent), exactly as the integration
    layer does, and the steps that call the system run. A flow the external system causes may be driven by switching
    the fake, where an actor sees it.
  - *As a separate process* — a deployed or separately started application, as `/playwright-e2e-test` drives it: the
    fake cannot reach it, so the application runs with a test profile whose `<system>.base-url` points at a stub
    server (WireMock, or what the project uses) that answers the main success scenario. A flow the external system
    causes is left to the integration layer unless the project's stub can be switched per test. When the project has
    no such profile, the E2E test skill says so, leaves out the steps that call the system, and lists them in its
    report as not automated.

  Either way it never points the application at the real system.

## The use case's own integration layer

The `**Layers:**` line of the use case (German `**Schichten:**`) names the
entry layers that offer it — `UI`, `API`, or `Service` alone; without the line, every entry layer of the project
does. The layers it leaves out get no tests, and E2E runs only when the use case is offered through the UI and the
E2E scope covers use cases. A
client-side UI that reaches the service through the API (Angular, Next.js) implies its API layer: `UI` there runs the API
test skill too, as the integration layer (the layer catalog of `/stack`, "Entry layers of a use case"). An
entry layer the line names that the Layers table marks `–` is a contradiction between the specification and the
architecture: stop before the first layer and ask whether `/stack` adds the layer or `/use-case-spec UC-XXX`
corrects the line. The use case's integration layer is the first row of the Integration layer table that its
`**Layers:**` line names, in the table's order UI, API, Service; without the line, the first row. Name it in the
opening line.

## No Integration layer table

When the stack file has no Integration layer table — or only the one-line `**Integration layer:** <layer>` of an
earlier version, with no table under the label — do not derive the layer here: say so, stop, and hand off to `/stack`, which writes the
table without touching the rest of the file.
