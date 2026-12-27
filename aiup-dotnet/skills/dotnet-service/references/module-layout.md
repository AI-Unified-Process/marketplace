<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Module layout of a .NET application

A lookup used by `/dotnet-service`, `/dotnet-client`, their test skills, and the EF Core and Blazor skills before
writing any code. It answers one question: **where does the code of a use case live, and which conventions must new
code match?** The `## Module layout` section of `docs/architecture/stack.md` wins where it records an answer; detect
the rest.

## The detection table

| # | Question               | Signal                                                                                                   | Consequence if wrong                         |
|---|------------------------|----------------------------------------------------------------------------------------------------------|----------------------------------------------|
| 1 | Application project    | The `.csproj` with `Sdk="Microsoft.NET.Sdk.Web"`; its root namespace                                     | Code lands in the wrong project              |
| 2 | Slices or layers       | `Features/UC<id>_*/` or `Features/<Name>/` folders, or folders and projects named `Application`, `Infrastructure`, `Services`, `Repositories` | Two structures in one code base |
| 3 | How a page calls the handler | MediatR (`IRequestHandler`), an interface of the project, or the handler class itself               | A second dispatch mechanism                  |
| 4 | Data access            | `IDbContextFactory`, a scoped `DbContext`, or repositories                                               | Concurrency errors in a Blazor circuit       |
| 5 | Test project           | The `.csproj` that references xUnit, bUnit, or Playwright; xUnit 2 (`xunit`) or 3 (`xunit.v3`)           | Tests that do not compile or are not found   |

An existing feature says how this team writes code. Find one implemented use case and copy its shape; the rest of this
file is for a project without one, and for what the existing code leaves open. A project organised in layers stays in
layers: the layer skills then write the same classes into the project's own folders.

## Vertical slices with layers inside

A new project keeps **all files of one use case in one folder**, and the layers are the files in it. Each layer skill
writes its own files and no other:

```text
src/Shop/
├── Program.cs                         each layer adds its one registration line
├── Domain/                            /efcore-schema: entity classes, shared by all use cases
├── Data/                              /efcore-schema: AppDbContext and Configurations/
├── Migrations/                        /efcore-schema: generated
├── Common/                            /dotnet-service: IUseCaseHandler, BusinessRuleException
├── Integrations/
│   ├── ExternalSystemException.cs     /dotnet-client
│   └── PaymentProvider/               /dotnet-client: port, records, exceptions, adapter; one folder per system
└── Features/
    └── UC010_CreateOrder/
        ├── UC010_Data.cs              /efcore-persistence: every query of the use case, and its records
        ├── UC010_Command.cs           /dotnet-service: request and result records
        ├── UC010_Handler.cs           /dotnet-service: the rules and the order of the steps
        ├── UC010_QueryHandler.cs      /dotnet-service: what the page reads
        ├── UC010_Registration.cs      /dotnet-service: AddUC010CreateOrder()
        └── UC010_Page.razor(.cs|.css) /blazor-ui: the page
tests/Shop.Tests/
├── Traceability/                      UseCaseAttribute, TestCaseAttribute
├── Support/                           AppFixture, TestUsers, StubHandler
├── TestData/UC010TestData.cs          the rows the tests of the use case need
├── Integrations/PaymentProvider/      /dotnet-client-test: adapter tests and the fake
├── Features/UC010_CreateOrder/        handler, page, and data access tests
└── E2E/                               /blazor-e2e-test: UC<id>…IT and TC<id>…IT
```

- The folder is `UC<id>_<Name>` with the digits of the id and the PascalCase name of the use case; the types in it start
  with `UC<id>_`. The namespace follows the folder (`Shop.Features.UC010_CreateOrder`).
- **Dependencies point one way:** page → handler → data access class and client port → entities. The page knows no
  query, the handler no `DbContext`, the data access class no rule.
- **A slice never calls another slice.** What two use cases share is an entity in `Domain/`, a client in
  `Integrations/`, or a small type in `Common/`. A rule that several use cases enforce becomes a method of the entity or
  a static function in `Domain/`; a query is written twice rather than shared, because the two will change for
  different reasons.
- A specification split by module (`docs/use_cases/<module>/`) can have the same split under `Features/<Module>/`; keep
  what the project does.

## How the page calls the handler

The page depends on an interface, so that its tests can replace the handler. The project's own mechanism comes first
(MediatR's `ISender`, an existing handler interface). Without one, `Common/IUseCaseHandler.cs`:

```csharp
namespace Shop.Common;

/// <summary>Runs one command or query of a use case. The page depends on this interface, never on the handler.</summary>
public interface IUseCaseHandler<in TRequest, TResult>
{
    Task<TResult> HandleAsync(TRequest request, CancellationToken cancellationToken);
}
```

Do not add MediatR for this; it is a new dependency, and commercially licensed since version 13.

## Render mode

`AddInteractiveServerComponents()` in `Program.cs`: pages and handlers run in the same process, and this layout holds.
A page in `InteractiveWebAssembly` or `InteractiveAuto` runs in the browser and cannot reach a handler: it needs an API
layer. `/blazor-ui` says what to do then.
