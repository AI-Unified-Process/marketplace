# Stack

**For the agent:** read before writing code. This file is the AI Unified Process record of the technical layers,
independent of how the team documents its architecture. The Layers table says which layer skill builds and tests
each technical layer: `/use-case-implement` runs the Skill column bottom-up, `/use-case-test` runs the Test skill
column from the integration layer up, and `/use-case-coverage` searches for the markers in the last table.

**Last updated:** 2026-12-08

## Layers

| Layer       | Technology           | Skill            | Test skill           | Location                                  |
|-------------|----------------------|------------------|----------------------|-------------------------------------------|
| Migration   | Flyway               | flyway-schema    | –                    | `src/main/resources/db/migration`         |
| Persistence | Spring Data JPA      | jpa-persistence  | jpa-persistence-test | `com.example.hotel.<feature>`             |
| Service     | Spring Boot 4        | spring-service   | spring-service-test  | `com.example.hotel.<feature>`             |
| API         | –                    | –                | –                    | –                                         |
| UI          | Shadleaf 1.2, htmx 4 | shadleaf-ui      | shadleaf-ui-test     | `com.example.hotel.<feature>.ui`, `src/main/resources/templates/<feature>` |
| E2E         | Playwright for Java  | –                | shadleaf-e2e-test    | `src/test/java`, `*IT`                    |

**Integration layer:**

| Use case offered through | Tested in | Test skill         |
|--------------------------|-----------|--------------------|
| UI                       | UI        | `shadleaf-ui-test` |
| Service                  | Service   | `spring-service-test` |

A layer the project does not have is marked `–` in every column (a UI layer in a REST service). The Integration
layer table keeps a row only when the project has that layer — a REST service drops the UI row, a project whose
UI sits on the persistence layer (footnote ¹ of the layer catalog) drops the Service row. Its Test skill column names
what the Layers table names for the layer in Tested in (`–` while the skill is not installed). A layer with a
technology and `–` as Test skill is tested all the same:
`/use-case-test` writes its tests itself. A use
case is tested in the first row its `**Layers:**` line names, or in the first row when it has no such line. That layer's tests run in process against the real database
and exercise every layer below it, so `/use-case-test` runs its test skill and the ones above it and writes no tests
of their own for the layers below unless a run names them (`/use-case-test UC-001 persistence`).

**E2E scope:** Test cases only

`Use cases and test cases`: `/use-case-test` adds a browser test to every use case offered through the UI, and
`/test-case-implement` automates the TC-* journeys. `Test cases only`: browser tests are written for the journeys
alone, and a use case is tested in its integration layer. A project without an E2E layer drops the line.

`Test cases only`: browser tests are written for the TC-* journeys alone, and a use case is tested in its integration
layer.

## Module layout

Flat single Maven module, root package `com.example.hotel`, one package per feature (`com.example.hotel.guest`,
`com.example.hotel.reservation`); the Spring MVC controllers of the UI layer in the `ui` sub-package of their feature,
their Thymeleaf templates under `src/main/resources/templates/<feature>/`, the layout under `templates/layout/`.
The layout loads htmx 4 from its WebJar, and the server side uses htmx-spring-boot (`HtmxRequest`, the `hx:` dialect);
every page still works without JavaScript, and htmx only speeds up what a requirement asks for.
Spring Security with form login; the front desk agent has the role `FRONT_DESK`. Tests mirror the packages under
`src/test/java`; test data is a repeatable Flyway migration per use case in `src/test/resources/db/migration`
(`R__uc<id>_<slug>.sql`); PostgreSQL runs in Testcontainers (`TestcontainersConfiguration`).

## Commands

| Purpose           | Command                      |
|-------------------|------------------------------|
| Build             | `mvn compile`                |
| Unit tests        | `mvn test`                   |
| Integration tests | `mvn verify`                 |
| End-to-end tests  | `mvn verify -Dit.test='*IT'` |
| Run               | `mvn spring-boot:test-run`   |

## Markers

Each layer skill keeps its own rows here: on every run it checks that the rows for its layer match its marker
reference and corrects them. Do not edit the rows by hand; rerun the layer skill instead.
`/use-case-test` keeps the test rows of a layer without a test skill, with `–` as Skill.

| Layer       | Skill                | Kind | Marker to grep for                                                                                                                                                                                                                             |
|-------------|----------------------|------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| All         | –                    | Code | `// UC-XXX BR-YYY:` directly above the method, query condition, or validator that enforces the rule                                                                                                                                            |
| Migration | flyway-schema | Code | `-- UC-XXX BR-YYY:` directly above the `CHECK`, `UNIQUE`, index, or trigger that enforces the rule                    |
| Migration | flyway-schema | Name | `src/main/resources/db/migration/V*__*.sql`, named after the tables they change, never after a use case — search them by table and column |
| Persistence | jpa-persistence      | Code | `// UC-XXX BR-YYY:` directly above the repository query method, `exists…`/`count…` check, or `@Version` field that enforces the rule                                                                                                           |
| Persistence | jpa-persistence      | Name | `@Entity` class named after the entity model (`<Entity>`, or `<Entity>Entity` in a hexagonal adapter); Spring Data repository `<Entity>Repository` or `<Entity>JpaRepository`; adapter `<Entity>RepositoryImpl` implementing the outbound port |
| Persistence | jpa-persistence-test | Test | `@UseCase(id = "UC-XXX", scenario = "…", businessRules = {"BR-YYY"}, requirements = {"NFR-XXX"})` on every repository test method                                                                                                              |
| Persistence | jpa-persistence-test | Name | `UC<id><Name>RepositoryTest`, e.g. `UC001RegisterGuestRepositoryTest`; test data in `src/test/resources/db/migration/R__uc<id>_<slug>.sql`                                                                                                     |
| Service     | spring-service       | Code | `// UC-XXX BR-YYY:` directly above the service method or guard clause that enforces the rule                                                                                                                                                   |
| Service     | spring-service       | Code | `UC-XXX` in the Javadoc of the public service method that realizes a step or an alternative flow                                                                                                                                               |
| Service     | spring-service       | Name | `<Entity>Service` classes annotated `@Service`; domain exceptions `<Reason>Exception`                                                                                                                                                          |
| Service     | spring-service-test  | Test | `@UseCase(id = "UC-XXX", scenario = "…", businessRules = {"BR-YYY"}, requirements = {"NFR-XXX"})` on every service test method                                                                                                                 |
| Service     | spring-service-test  | Name | `UC<id><Name>ServiceTest`, e.g. `UC001RegisterGuestServiceTest`                                                                                                                                                                                |
| UI          | shadleaf-ui          | Code | `UC-XXX` in the controller's class Javadoc (`/** UC-XXX <Use Case Name>. */`)                                                                                                                                                                  |
| UI          | shadleaf-ui          | Code | `<!--/* UC-XXX <Use Case Name> */-->` at the top of each template of the use case                                                                                                                                                              |
| UI          | shadleaf-ui          | Code | `// UC-XXX BR-YYY:` directly above the Bean Validation constraint or `rejectValue` call, or `<!--/* UC-XXX BR-YYY: */-->` directly above the template guard that enforces the rule                                                             |
| UI          | shadleaf-ui          | Name | `@Controller` class `<Name>Controller` named after the use case (`ManagePersonsController` for "Manage Persons")                                                                                                                               |
| UI          | shadleaf-ui-test     | Test | `@UseCase(id = "UC-XXX", scenario = "…", businessRules = {"BR-YYY"}, requirements = {"NFR-XXX"})` on every page test method                                                                                                                    |
| UI          | shadleaf-ui-test     | Name | `UC<id><Name>PageTest`, e.g. `UC001ManagePersonsPageTest`, in the package of the controller                                                                                                                                                    |
| E2E         | shadleaf-e2e-test    | Test | `@DisplayName("UC-XXX: …")` on the class and one `@Nested` `@DisplayName("A<n>: …")` per alternative flow                                                                                                                                      |
| E2E         | shadleaf-e2e-test    | Test | `@TestCase(id = "TC-XXX", useCases = {…})` on the class, `@DisplayName("TC-XXX: …")`, and one `// Step <n>: <name>` comment per Flow row                                                                                                       |
| E2E         | shadleaf-e2e-test    | Name | `UC<id><Name>IT` for a use case, `TC<id><Name>IT` for a test case journey                                                                                                                                                                      |
