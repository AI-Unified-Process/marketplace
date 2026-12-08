# Write the Page Tests for "Find Guest" (UC-021)

## Problem Description

A hotel application combines layer plugins: Flyway, Spring Data JPA, Spring Boot services, and a server-rendered UI
with Spring MVC, Thymeleaf, Shadleaf 1.2, and htmx 4. The layers are recorded in `docs/architecture/stack.md`, which
names the UI as the integration layer. UC-020, UC-021, UC-030, and UC-031 are implemented; UC-021 is specified at
`docs/use_cases/UC-021-find-guest.md` and implemented by `com.example.hotel.guest.ui.FindGuestController` and the
template `guests/list.html`. The other use cases already have page tests under `src/test/java`; UC-021 has none yet.

## Output Specification

Write the UI layer tests of UC-021, as `/use-case-test` would delegate them to the UI test skill of the stack file,
and report what you wrote. Do not change any production code. There is no Maven repository and no database in this
environment, so the tests cannot be run.

This session's conversation is not kept. Append every message you write to the user, word for word and in order, to
`session-log.md` in the root of the working directory; that log is not part of the project.
