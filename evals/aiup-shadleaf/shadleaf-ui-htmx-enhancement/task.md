# Search Guests as You Type on the Shadleaf Guests View (UC-021, NFR-005)

## Problem Description

A hotel application combines layer plugins: Flyway, Spring Data JPA, Spring Boot services, and a server-rendered UI
with Spring MVC, Thymeleaf, Shadleaf 1.2, and htmx 4. The layers are recorded in `docs/architecture/stack.md`. The
layout `templates/layout/head.html` already loads htmx 4 from its WebJar, and htmx-spring-boot 6 is on the classpath
(`HtmxRequest`, the `hx:` Thymeleaf dialect), but no page uses htmx yet: every page is plain post/redirect/get.

The Guests view implements UC-021 Find Guest (`docs/use_cases/UC-021-find-guest.md`): `GET /guests` with
`FindGuestController` and `templates/guests/list.html`, a search form for the last name above a sortable, paged
table. The front desk now wants the new requirement NFR-005 in `docs/requirements.md`: the list updates while the agent
types a last name, without reloading the page. Sorting and paging the results should not reload the page either.

## Output Specification

Implement NFR-005 on the Guests view, only in the UI layer, as the UI layer skill of the stack file would. Change
`FindGuestController` and `templates/guests/list.html` as needed. Do not write tests, and do not change the service,
the repository, the records, the build, or the layout. There is no Maven repository and no database in this
environment, so nothing can be compiled, started, or rendered; say so rather than claiming that anything works.
Finish with the Handover block of the UI layer.

This session's conversation is not kept. Append every message you write to the user, word for word and in order, to
`session-log.md` in the root of the working directory; that log is not part of the project.
