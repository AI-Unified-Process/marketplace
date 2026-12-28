<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# UC010CreateOrderFullStackTest.cs

The source file `UC010CreateOrderFullStackTest.cs`, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `UC010CreateOrderFullStackTest.cs`.

```csharp
using System.Security.Claims;
using Bunit;
using Microsoft.AspNetCore.Components;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Shop.Domain;
using Shop.Features.Orders;
using Shop.Integrations.PaymentProvider;
using Shop.Tests.Support;
using Shop.Tests.TestData;
using Shop.Tests.Traceability;

namespace Shop.Tests.Features.Orders;

/// <summary>The main scenario from the page to the database, with the application's own services.</summary>
public class UC010CreateOrderFullStackTest(AppFixture app) : BunitContext, IClassFixture<AppFixture>
{
    // bUnit waits one second by default; the first query of a run can take longer
    private static readonly TimeSpan Patience = TimeSpan.FromSeconds(10);

    [Fact]
    [UseCase("UC-010")]
    public async Task Stores_the_order_the_customer_placed_on_the_page()
    {
        await using (var seed = await app.CreateDbContextAsync())
            await UC010TestData.SeedAsync(seed);

        // one scope, as a circuit has; whatever bUnit does not provide itself comes from the application
        await using var circuit = app.Services.CreateAsyncScope();
        Services.AddFallbackServiceProvider(circuit.ServiceProvider);
        AddAuthorization().SetAuthorized("ada").SetRoles("Customer")
            .SetClaims(new Claim("customer_id", UC010TestData.Ada.ToString()));
        SetRendererInfo(new RendererInfo("Server", isInteractive: true)); // last: it closes the Services

        var page = Render<CreateOrderPage>();
        page.WaitForElement("#product", Patience).Change(UC010TestData.Teapot.ToString());
        page.Find("#quantity").Change("2");
        page.Find("form").Submit();

        page.WaitForAssertion(() => Assert.Equal("Order placed.", page.Find(".success").TextContent), Patience);

        await using var db = await app.CreateDbContextAsync();
        var order = await db.Orders.Include(o => o.Items).SingleAsync();
        Assert.Equal((UC010TestData.Ada, OrderStatus.Placed), (order.CustomerId, order.Status));
        var item = Assert.Single(order.Items);
        Assert.Equal((UC010TestData.Teapot, 2, 39.50m), (item.ProductId, item.Quantity, item.UnitPrice));
        Assert.Equal([new OrderCharge(UC010TestData.Ada, 79.00m)], app.Payments.Charges);
    }
}
```
