<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# UC010CreateOrderHandlerTest.cs

The source file `UC010CreateOrderHandlerTest.cs`, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `UC010CreateOrderHandlerTest.cs`.

```csharp
using Microsoft.EntityFrameworkCore;
using Shop.Domain;
using Shop.Features.Orders;
using Shop.Integrations.PaymentProvider;
using Shop.Tests.Support;
using Shop.Tests.TestData;
using Shop.Tests.Traceability;

namespace Shop.Tests.Features.Orders;

public class UC010CreateOrderHandlerTest(UC010CreateOrderHandlerTest.Fixture app)
    : IClassFixture<UC010CreateOrderHandlerTest.Fixture>, IAsyncLifetime
{
    public sealed class Fixture : AppFixture, IAsyncLifetime
    {
        async Task IAsyncLifetime.InitializeAsync()
        {
            await InitializeAsync();
            await using var db = await CreateDbContextAsync();
            await UC010TestData.SeedAsync(db);
        }
    }

    [Fact]
    [UseCase("UC-010")]
    public async Task Lists_the_available_products()
    {
        var products = await app.HandleAsync<ListAvailableProductsQuery, List<AvailableProduct>>(new ListAvailableProductsQuery());

        Assert.Equal([new AvailableProduct(UC010TestData.Teapot, "Teapot", 39.50m)], products);
    }

    [Fact]
    [UseCase("UC-010", BusinessRules = ["BR-003"])]
    public async Task Places_an_order()
    {
        var result = await PlaceAsync(UC010TestData.Ada, new CreateOrderItem(UC010TestData.Teapot, 1));

        Assert.Null(result.Error);
        await using var db = await app.CreateDbContextAsync();
        var order = await db.Orders.Include(o => o.Items).SingleAsync(o => o.Id == result.OrderId);
        Assert.Equal((UC010TestData.Ada, OrderStatus.Placed, "ch_1", AppFixture.Now),
            (order.CustomerId, order.Status, order.ChargeId, order.PlacedAt));
        var item = Assert.Single(order.Items);
        Assert.Equal((UC010TestData.Teapot, 1, 39.50m), (item.ProductId, item.Quantity, item.UnitPrice));
        Assert.Equal([new OrderCharge(UC010TestData.Ada, 39.50m)], app.Payments.Charges);
    }

    [Fact]
    [UseCase("UC-010", Scenario = "A1: No Items", BusinessRules = ["BR-001"])]
    public async Task Rejects_an_order_without_items() =>
        await AssertRejectedAsync("Add at least one item.", await PlaceAsync(UC010TestData.Ada));

    [Fact]
    [UseCase("UC-010", BusinessRules = ["BR-003"])]
    public async Task Rejects_a_quantity_below_one() =>
        await AssertRejectedAsync("The quantity must be at least 1.",
            await PlaceAsync(UC010TestData.Ada, new CreateOrderItem(UC010TestData.Teapot, 0)));

    [Fact]
    [UseCase("UC-010", Scenario = "A2: Customer Blocked", BusinessRules = ["BR-002"])]
    public async Task Rejects_a_blocked_customer() =>
        await AssertRejectedAsync("Your account is blocked. Please contact support.",
            await PlaceAsync(UC010TestData.BlockedBen, new CreateOrderItem(UC010TestData.Teapot, 1)));

    [Fact]
    [UseCase("UC-010", Scenario = "A3: Payment Declined")]
    public async Task Stores_nothing_when_the_payment_is_declined()
    {
        app.Payments.DeclineNext();

        await AssertRejectedAsync("The payment was declined. Please use another card.",
            await PlaceAsync(UC010TestData.Ada, new CreateOrderItem(UC010TestData.Teapot, 1)));
    }

    [Fact]
    [UseCase("UC-010", Scenario = "A4: Payment Provider Unavailable")]
    public async Task Stores_nothing_when_the_provider_does_not_answer()
    {
        app.Payments.FailNext();

        var error = await Assert.ThrowsAsync<PaymentProviderUnavailableException>(() =>
            PlaceAsync(UC010TestData.Ada, new CreateOrderItem(UC010TestData.Teapot, 1)));

        Assert.Equal("The payment is not available at the moment. Please try again later.", error.Message);
        await AssertNoOrderAsync();
    }

    [Fact]
    [UseCase("UC-010")]
    public async Task Refuses_a_user_who_is_not_a_customer()
    {
        await Assert.ThrowsAsync<UnauthorizedAccessException>(() => app.HandleAsync<CreateOrderCommand, CreateOrderResult>(
            new CreateOrderCommand(TestUsers.Clerk(), [new CreateOrderItem(UC010TestData.Teapot, 1)])));

        await AssertNoOrderAsync();
    }

    private Task<CreateOrderResult> PlaceAsync(long customerId, params CreateOrderItem[] items) =>
        app.HandleAsync<CreateOrderCommand, CreateOrderResult>(new CreateOrderCommand(TestUsers.Customer(customerId), items));

    private async Task AssertRejectedAsync(string message, CreateOrderResult result)
    {
        Assert.Equal(new CreateOrderResult(null, message), result);
        Assert.Empty(app.Payments.Charges);
        await AssertNoOrderAsync();
    }

    private async Task AssertNoOrderAsync()
    {
        await using var db = await app.CreateDbContextAsync();
        Assert.Empty(await db.Orders.ToListAsync());
    }

    public Task InitializeAsync() => Task.CompletedTask;

    // the orders are this class's own: the test data holds none, and the database belongs to the class
    public async Task DisposeAsync()
    {
        app.Payments.Reset();
        await using var db = await app.CreateDbContextAsync();
        await db.Orders.ExecuteDeleteAsync();
    }
}
```
