<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# TC001OrderATeapotIT.cs

The source file `TC001OrderATeapotIT.cs`, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `TC001OrderATeapotIT.cs`.

```csharp
using Microsoft.EntityFrameworkCore;
using Microsoft.Playwright;
using Microsoft.Playwright.Xunit;
using Shop.Tests.Traceability;

namespace Shop.Tests.E2E;

/// <summary>TC-001: Order a Teapot (docs/test_cases/TC-001-order-a-teapot.md).</summary>
[TestCase("TC-001", UseCases = ["UC-010"])]
public class TC001OrderATeapotIT(BrowserFixture app) : PageTest, IClassFixture<BrowserFixture>
{
    public override BrowserNewContextOptions ContextOptions() => new() { BaseURL = app.BaseUrl };

    [Fact(DisplayName = "TC-001: Order a Teapot")]
    public async Task Order_a_teapot()
    {
        await SignInAsync("ada");
        // Step 1: Create the order
        await CreateOrderAsync(product: "Teapot", quantity: "2");
        // Validation: the customer is charged once, for both teapots
        Assert.Equal(79.00m, Assert.Single(app.Payments.Charges).Amount);
    }

    private async Task SignInAsync(string user)
    {
        await Page.GotoAsync("orders/new");
        await Page.GetByLabel("User", new() { Exact = true }).FillAsync(user);
        await Page.GetByRole(AriaRole.Button, new() { Name = "Sign in", Exact = true }).ClickAsync();
    }

    private async Task CreateOrderAsync(string product, string quantity)
    {
        await Page.GetByLabel("Product", new() { Exact = true }).SelectOptionAsync(product);
        await Page.GetByLabel("Quantity", new() { Exact = true }).FillAsync(quantity);
        await Page.GetByRole(AriaRole.Button, new() { Name = "Place order", Exact = true }).ClickAsync();
        await Expect(Page.GetByText("Order placed.", new() { Exact = true })).ToBeVisibleAsync();
    }

    // Postconditions: the order of the journey is removed
    public override async Task DisposeAsync()
    {
        app.Payments.Reset();
        await using var db = await app.CreateDbContextAsync();
        await db.Orders.ExecuteDeleteAsync();
        await base.DisposeAsync();
    }
}
```
