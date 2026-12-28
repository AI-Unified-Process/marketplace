<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Test setup of a .NET application

The setup the test skills of `aiup-dotnet`, `aiup-efcore`, and `aiup-blazor` share. Check each section against the
project: reuse what exists, add what is missing, and say what you added.

## Packages

One test project, `tests/<App>.Tests`, holds the tests of every layer. An existing split (a project per test type) stays.

| Package                                             | For                                                   |
|-----------------------------------------------------|-------------------------------------------------------|
| `xunit` (2.x) or `xunit.v3`, `xunit.runner.visualstudio`, `Microsoft.NET.Test.Sdk` | every test |
| `Microsoft.AspNetCore.Mvc.Testing`                  | the application in the test's process                 |
| `Testcontainers.PostgreSql` (or `.MsSql`, …)        | the real database engine                              |
| `bunit`                                             | page tests (`/blazor-ui-test`)                        |
| `Microsoft.Playwright.Xunit` (`.Xunit.v3` for xUnit 3) | browser tests (`/blazor-e2e-test`)                 |

Each one the project lacks is a new dependency: ask before adding it. Keep the major version of `Mvc.Testing` equal to
the target framework, and the EF Core packages of both projects equal.

The examples are written for xUnit 2. In xUnit 3 the methods of `IAsyncLifetime` return `ValueTask`, and
`IAsyncLifetime` extends `IAsyncDisposable`.

## The [UseCase] and [TestCase] attributes

Search the test project for `class UseCaseAttribute` first. Tools match the short name, so any namespace will do. Create
it only when it is missing, with exactly this shape; when an existing one lacks `Requirements`, add that property and
keep the rest:

```csharp
// Traceability/UseCaseAttribute.cs
namespace Shop.Tests.Traceability;

[AttributeUsage(AttributeTargets.Method, AllowMultiple = false)]
public sealed class UseCaseAttribute(string id) : Attribute
{
    public string Id { get; } = id;
    public string Scenario { get; set; } = "Main Success Scenario";
    public string[] BusinessRules { get; set; } = [];
    public string[] Requirements { get; set; } = [];
}
```

| Argument        | Value                                                                                                      |
|-----------------|------------------------------------------------------------------------------------------------------------|
| id              | `UC-XXX`                                                                                                   |
| `Scenario`      | the heading of the alternative flow, word for word (`A2: Customer Blocked`); left out for the main scenario |
| `BusinessRules` | the rules the test verifies, bare ids of this use case (`["BR-002"]`)                                      |
| `Requirements`  | an `NFR-XXX` or `C-XXX` of the use case's `**Requirements:**` line whose limit the test asserts; never an `FR-*` id, never a system-wide NFR |

It stands on every test method, next to `[Fact]` or `[Theory]`. `TestCaseAttribute` for the journeys is defined in
`/blazor-e2e-test`.

## The application fixture

The tests run the application itself: `WebApplicationFactory<Program>` builds the host from `Program.cs`, so the
registrations, the options, and the database mapping are those of production. Only what a test must control is replaced.

```csharp
// Support/AppFixture.cs
using Microsoft.AspNetCore.Hosting;
using Microsoft.AspNetCore.Mvc.Testing;
using Microsoft.AspNetCore.TestHost;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.DependencyInjection.Extensions;
using Npgsql;
using Shop.Common;
using Shop.Data;
using Shop.Integrations.PaymentProvider;
using Shop.Tests.Integrations.PaymentProvider;
using Testcontainers.PostgreSql;

namespace Shop.Tests.Support;

/// <summary>The application with a migrated database of its own; one per test class.</summary>
public class AppFixture : WebApplicationFactory<Program>, IAsyncLifetime
{
    // one container for the whole test run; Testcontainers removes it when the process ends
    private static readonly Lazy<Task<string>> DatabaseServer = new(async () =>
    {
        var container = new PostgreSqlBuilder("postgres:17-alpine").Build();
        await container.StartAsync();
        return container.GetConnectionString();
    });

    private string connectionString = "";

    public static readonly DateTimeOffset Now = new(2026, 3, 1, 10, 0, 0, TimeSpan.Zero);

    public FakePaymentProviderClient Payments { get; } = new();

    public async Task InitializeAsync()
    {
        connectionString = new NpgsqlConnectionStringBuilder(await DatabaseServer.Value)
            { Database = $"test_{Guid.NewGuid():N}" }.ConnectionString;
        await using var db = await CreateDbContextAsync();
        await db.Database.MigrateAsync();
    }

    protected override void ConfigureWebHost(IWebHostBuilder builder)
    {
        builder.UseSetting("ConnectionStrings:Default", connectionString);
        builder.ConfigureTestServices(services =>
        {
            services.Replace(ServiceDescriptor.Singleton<IPaymentProviderClient>(Payments));
            services.Replace(ServiceDescriptor.Singleton<TimeProvider>(new FixedClock(Now)));
        });
    }

    public Task<AppDbContext> CreateDbContextAsync() =>
        Services.GetRequiredService<IDbContextFactory<AppDbContext>>().CreateDbContextAsync();

    /// <summary>Runs the handler the application registered, in a scope of its own.</summary>
    public async Task<TResult> HandleAsync<TRequest, TResult>(TRequest request)
    {
        await using var scope = Services.CreateAsyncScope();
        return await scope.ServiceProvider.GetRequiredService<IUseCaseHandler<TRequest, TResult>>()
            .HandleAsync(request, CancellationToken.None);
    }

    Task IAsyncLifetime.DisposeAsync() => base.DisposeAsync().AsTask();

    private sealed class FixedClock(DateTimeOffset now) : TimeProvider
    {
        public override DateTimeOffset GetUtcNow() => now;
    }
}
```

- **One container per test run, one database per test class.** The container starts once, on first use, and
  Testcontainers removes it when the process ends. Every fixture creates and migrates its own database, so test classes
  run in parallel without seeing each other.
- **The migrations run, not `EnsureCreated()`**: a migration that is missing or wrong fails the tests.
- **Every external system's port gets its fake here**, once, so that no test can reach a real system by accident. The
  fake is the one `/dotnet-client-test` writes.
- `ConfigureWebHost` runs when `Services` is first used; `InitializeAsync` sets the connection string before.
- Below .NET 10, add `public partial class Program;` at the end of `Program.cs`, because the class generated for
  top-level statements is internal there. This one line is the only change to production code a test skill makes; report
  it.
- **An existing convention stays.** When the project's tests run on SQLite in memory, keep that for the use case and
  say in the report that constraints, collations, and SQL differ from the production engine. Never use
  `UseInMemoryDatabase`: it enforces no constraint and runs no SQL.
- Docker is required. When it is not available, say that the tests did not run.

## Signed-in users

A handler takes the user as a value, so a test builds one with the claims and roles the application reads. Take their
names from the application's own sign-in code:

```csharp
// Support/TestUsers.cs
using System.Security.Claims;

namespace Shop.Tests.Support;

/// <summary>Signed-in users with the claims and roles the application reads.</summary>
public static class TestUsers
{
    public static ClaimsPrincipal Customer(long id) => User(new("customer_id", id.ToString()), Role("Customer"));

    public static ClaimsPrincipal Clerk() => User(Role("Clerk"));

    private static Claim Role(string name) => new(ClaimTypes.Role, name);

    private static ClaimsPrincipal User(params Claim[] claims) => new(new ClaimsIdentity(claims, "Test"));
}
```

## Test data

A test data convention of the project comes first. Without one, each use case has one class in `TestData/`, which the
handler, data access, page, and E2E tests share. It creates the rows the preconditions and the rejections need, and nothing
else:

```csharp
// TestData/UC010TestData.cs
using Shop.Data;
using Shop.Domain;

namespace Shop.Tests.TestData;

/// <summary>The rows the preconditions and the rejections of UC-010 Create Order need.</summary>
public static class UC010TestData
{
    public const long Ada = 1, BlockedBen = 2;
    public const long Teapot = 1, SoldOutVase = 2;

    public static async Task SeedAsync(AppDbContext db)
    {
        db.Customers.AddRange(
            new Customer { Id = Ada, Name = "Ada Lovelace", Email = "ada@example.com" },
            new Customer { Id = BlockedBen, Name = "Ben Kurz", Email = "ben@example.com", Blocked = true });
        db.Products.AddRange(
            new Product { Id = Teapot, Name = "Teapot", Price = 39.50m, Available = true },
            new Product { Id = SoldOutVase, Name = "Vase", Price = 25m, Available = false });
        await db.SaveChangesAsync();
    }
}
```

- Name the rows by what they stand for (`BlockedBen`, `SoldOutVase`), and assert with the constants.
- **Ids:** fixed ids are fine for tables the use case only reads. A table the use case inserts into is seeded without
  ids, because the identity column does not know the ids a seed has taken and the first insert would collide.
- A class seeds once, in its fixture. A test that creates or changes rows cleans up in `DisposeAsync`: only its own rows.
  "All rows of a table" is its own only when the seed puts none there.
- Never create a fixture through the handler under test.

## Time and randomness

The fixture replaces `TimeProvider`, so `AppFixture.Now` is the time in every test. Code that calls `DateTime.Now` cannot
be controlled: report it as a finding, do not change it.
