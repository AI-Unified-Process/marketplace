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

## Feature folders with the layers inside

A new project keeps **everything about one part of the domain in one folder**, and the layers are the files in it. The
folder is named after the aggregate its use cases work on, in the plural and in the term of the glossary (`Orders`).
Each layer skill writes its own files and no other:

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
    └── Orders/
        ├── OrderRepository.cs                 /efcore-persistence: every query of the feature, and its records
        ├── CreateOrderCommand.cs              /dotnet-service: request and result records
        ├── CreateOrderHandler.cs              /dotnet-service: the rules and the order of the steps
        ├── ListAvailableProductsHandler.cs    /dotnet-service: what the page reads, with its query record
        ├── OrdersRegistration.cs              /dotnet-service: AddOrders()
        └── CreateOrderPage.razor(.cs|.css)    /blazor-ui: the page
tests/Shop.Tests/
├── Traceability/                      UseCaseAttribute, TestCaseAttribute
├── Support/                           AppFixture, TestUsers, StubHandler
├── TestData/UC010TestData.cs          the rows the tests of the use case need
├── Integrations/PaymentProvider/      /dotnet-client-test: adapter tests and the fake
├── Features/Orders/                   handler, page, and repository tests
└── E2E/                               /blazor-e2e-test: UC<id>…IT and TC<id>…IT
```

- **No production name carries a use case id**: no folder, namespace, class, or file. A handler or a repository can
  serve several use cases. The link to the specification is in the doc comment, which lists the ids, and in the
  `// UC-XXX BR-YYY` markers.
- **Names say what the code does:** `<Action>Handler` with `<Action>Command` or `<Action>Query`, `<Action>Page`,
  `<Entity>Repository`, `<Feature>Registration`. The namespace follows the folder (`Shop.Features.Orders`).
- **Test classes keep the id** (`UC010CreateOrderHandlerTest`), because a test belongs to one use case, also when the
  handler it calls is shared.
- **Dependencies point one way:** page → handler → repository and client port → entities. The page knows no query, the
  handler no `DbContext`, the repository no rule.
- **A handler never calls another handler.** A page may use the handlers of several features. A rule that several
  handlers enforce becomes a method of the entity or a static function in `Domain/`; a small shared type goes to
  `Common/`.
- **A project that names its slices by use case** (`Features/UC010_CreateOrder/UC010_Handler.cs`) keeps that: new code
  follows the existing names, and nothing is renamed unasked.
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
