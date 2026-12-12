<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Example Slice: UC-010 Create Order

The command, validator, handler, and page code-behind of one write use case. The primary actor is the Customer, which
the project maps to the role `Customer`. The use case states two rules: BR-001 "An order has at least one item" and
BR-002 "A blocked customer cannot place an order". The page calls the handler and shows `Result.Error` next to the
form.

## Features/UC010_CreateOrder/UC010_Command.cs

```csharp
using System.Security.Claims;

namespace MyApp.Features.UC010_CreateOrder;

public sealed record UC010_Command(ClaimsPrincipal User, List<UC010_Item> Items);

public sealed record UC010_Item(long ProductId, int Quantity);
```

## Features/UC010_CreateOrder/UC010_Validator.cs

```csharp
using FluentValidation;

namespace MyApp.Features.UC010_CreateOrder;

public sealed class UC010_Validator : AbstractValidator<UC010_Command>
{
    public UC010_Validator()
    {
        // UC-010 BR-001: An order has at least one item.
        RuleFor(c => c.Items).NotEmpty().WithMessage("Add at least one item.");
        RuleForEach(c => c.Items).ChildRules(item =>
            item.RuleFor(i => i.Quantity).GreaterThan(0));
    }
}
```

## Features/UC010_CreateOrder/UC010_Handler.cs

```csharp
using System.Security.Claims;
using FluentValidation;
using Microsoft.EntityFrameworkCore;

namespace MyApp.Features.UC010_CreateOrder;

public sealed record UC010_Result(long? OrderId, string? Error);

public sealed class UC010_Handler(
    IDbContextFactory<AppDbContext> dbFactory,
    IValidator<UC010_Command> validator)
{
    public async Task<UC010_Result> HandleAsync(UC010_Command command, CancellationToken ct)
    {
        // The page checks the role too; the handler never relies on it.
        if (!command.User.IsInRole("Customer")
            || !long.TryParse(command.User.FindFirstValue("customer_id"), out var customerId))
            throw new UnauthorizedAccessException();

        var validation = await validator.ValidateAsync(command, ct);
        if (!validation.IsValid)
            return new UC010_Result(null, validation.Errors[0].ErrorMessage);

        await using var db = await dbFactory.CreateDbContextAsync(ct);
        var customer = await db.Customers.SingleOrDefaultAsync(c => c.Id == customerId, ct)
            ?? throw new UnauthorizedAccessException();

        // UC-010 BR-002: A blocked customer cannot place an order.
        if (customer.Blocked)
            return new UC010_Result(null, "Your account is blocked. Please contact support.");

        var order = new Order
        {
            Customer = customer,
            Items = command.Items
                .Select(i => new OrderItem { ProductId = i.ProductId, Quantity = i.Quantity })
                .ToList()
        };
        db.Orders.Add(order);
        await db.SaveChangesAsync(ct);
        return new UC010_Result(order.Id, null);
    }
}
```

## Features/UC010_CreateOrder/UC010_Page.razor.cs

```csharp
using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Components;
using Microsoft.AspNetCore.Components.Authorization;

namespace MyApp.Features.UC010_CreateOrder;

[Authorize(Roles = "Customer")]
public partial class UC010_Page
{
    [Inject] private UC010_Handler Handler { get; set; } = default!;
    [CascadingParameter] private Task<AuthenticationState> AuthState { get; set; } = default!;

    private readonly List<UC010_Item> items = [];
    private string? error;

    private async Task PlaceOrderAsync()
    {
        var user = (await AuthState).User;
        var result = await Handler.HandleAsync(new UC010_Command(user, items), CancellationToken.None);
        error = result.Error;
    }
}
```

## What it shows

- One `DbContext` per call from `IDbContextFactory`, so a circuit-scoped page never shares one.
- A rule enforced in the validator and a rule enforced in the handler each carry their marker.
- The messages are the ones the specification's alternative flows state; the page displays them as they are.
- The role is checked twice: `[Authorize(Roles = "Customer")]` on the page (the same as `@attribute [Authorize(…)]`
  in the `.razor` file), and `IsInRole` in the handler.
- The customer comes from the signed-in user's claims, never from a form field or route value. A missing role,
  claim, or customer row is an `UnauthorizedAccessException`, not a result message: the specification has no flow
  for it, and the page's `[Authorize]` keeps legitimate users from reaching it.
- `SingleOrDefaultAsync` with an explicit outcome, not `SingleAsync`: an unknown id ends in an exception that names
  the reason, not in an `InvalidOperationException` from the query. A record that can
  legitimately be missing (deleted by someone else, a stale list) gets the flow the specification states, or is a
  gap when it states none.
- Register the handler and validator in `Program.cs` (`AddScoped<UC010_Handler>()`,
  `AddValidatorsFromAssemblyContaining<UC010_Validator>()`) if the project does not scan for them.
