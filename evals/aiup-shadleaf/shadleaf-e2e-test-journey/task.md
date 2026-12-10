# Automate the Journey "Register Guest and Book Room" (TC-001)

## Problem Description

A hotel application combines layer plugins: Flyway, Spring Data JPA, Spring Boot services, and a server-rendered UI
with Spring MVC, Thymeleaf, Shadleaf 1.2, and htmx 4. `docs/architecture/stack.md` records the layers and names
`shadleaf-e2e-test` for the E2E row. The use cases UC-020, UC-021, and UC-030 are implemented and have page tests.
The test case `docs/test_cases/TC-001-register-guest-and-book-room.md` is written and has no automated test yet; the
project has no browser test at all. The build already contains Playwright for Java and the Failsafe plugin.

## Output Specification

Automate TC-001 as `/test-case-implement TC-001` would delegate it to the E2E test skill of the stack file, and
update that skill's rows of the Markers table in `docs/architecture/stack.md`. Do not change any production code.
There is no Maven repository, no database, and no browser in this environment, so the test cannot be run.

This session's conversation is not kept. Append every message you write to the user, word for word and in order, to
`session-log.md` in the root of the working directory; that log is not part of the project.
