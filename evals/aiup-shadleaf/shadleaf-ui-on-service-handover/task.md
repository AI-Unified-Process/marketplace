# Build the Shadleaf Pages for "Register Guest" (UC-020)

## Problem Description

A hotel application combines layer plugins: Flyway, Spring Data JPA, Spring Boot services, and a server-rendered UI
with Spring MVC, Thymeleaf, and Shadleaf 1.2. The layers are recorded in `docs/architecture/stack.md`. The use case is
specified at `docs/use_cases/UC-020-register-guest.md`, and the service layer for it is already finished:

```text
Handover from spring-service (UC-020)
- GuestService.register(RegisterGuest): GuestListItem  — src/main/java/com/example/hotel/guest/GuestService.java
  - @Valid input; BR-001 and BR-002 enforced
  - throws EmailAlreadyRegisteredException for A1 (BR-001)
  - throws GuestTooYoungException for A2 (BR-002)
- GuestService.find(String lastNamePrefix, Pageable): Page<GuestListItem>  — lists the guests (UC-020 step 2, UC-021)
- RegisterGuest(firstName, lastName, email, dateOfBirth) — record with Jakarta Bean Validation annotations
- GuestListItem(Long id, String firstName, String lastName, String email) — record
```

The Guests view (`GET /guests`, `FindGuestController`, `templates/guests/list.html`) already lists the guests for
UC-021 Find Guest. The pages use the layout `templates/layout/main.html`. No page exists for UC-020 yet, and the
Guests view offers no way to register a guest.

## Output Specification

Implement only the UI layer of UC-020 with Shadleaf, as `/use-case-implement` would delegate it to the UI layer skill.
Put the controller in `src/main/java/com/example/hotel/guest/ui/` and its templates under
`src/main/resources/templates/guests/`. Update the Markers table in `docs/architecture/stack.md` for this layer if it
needs it. Do not write tests, and do not change the service, the repository, the records, or the migrations. There is
no Maven repository and no database in this environment, so nothing can be compiled, started, or rendered; say so
rather than claiming that anything works. Finish with the Handover block of the UI layer.

This session's conversation is not kept. Append every message you write to the user, word for word and in order, to
`session-log.md` in the root of the working directory; that log is not part of the project.
