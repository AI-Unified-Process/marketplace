# Write the Page Tests for "Register Guest" (UC-020)

## Problem Description

A hotel application combines layer plugins: Flyway, Spring Data JPA, Spring Boot services, and a server-rendered UI
with Spring MVC, Thymeleaf, Shadleaf 1.2, and htmx 4. The layers are recorded in `docs/architecture/stack.md`, which
names the UI as the integration layer. UC-020 is specified at `docs/use_cases/UC-020-register-guest.md` and
implemented: `com.example.hotel.guest.ui.RegisterGuestController` (`GET /guests/new`, `POST /guests`) calls
`GuestService`, and the Guests view (`GET /guests`) links to it. The other use cases already have page tests under
`src/test/java`; UC-020 has none yet.

## Output Specification

Write the UI layer tests of UC-020, as `/use-case-test` would delegate them to the UI test skill of the stack file:
the main success scenario, A1, A2, and the business rules the UI layer must test. Update the Markers table in
`docs/architecture/stack.md` for this layer. Do not change any production code. There is no Maven repository and no
database in this environment, so the tests cannot be run; instead, state which of your tests you expect to fail
against the current code and why.

This session's conversation is not kept. Append every message you write to the user, word for word and in order, to
`session-log.md` in the root of the working directory; that log is not part of the project.
