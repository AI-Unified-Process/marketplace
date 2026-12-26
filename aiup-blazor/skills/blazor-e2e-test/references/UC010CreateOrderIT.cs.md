<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# UC010CreateOrderIT.cs

The source file `UC010CreateOrderIT.cs`, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `UC010CreateOrderIT.cs`.

```csharp
using Microsoft.EntityFrameworkCore;
using Microsoft.Playwright;
using Microsoft.Playwright.Xunit;
using Shop.Tests.Traceability;

namespace Shop.Tests.E2E;

public class UC010CreateOrderIT(BrowserFixture app) : PageTest, IClassFixture<BrowserFixture>
{
    public override BrowserNewContextOptions ContextOptions() => new() { BaseURL = app.BaseUrl };

    public override async Task DisposeAsync()
    {
        app.Payments.Reset();
        await using var db = await app.CreateDbContextAsync();
        await db.Orders.ExecuteDeleteAsync(); // the test data holds no order: these are the test's own
        await base.DisposeAsync();
    }

    [Fact]
    [UseCase("UC-010")]
    public async Task Places_an_order()
    {
        await SignInAsync("ada");
        await ChooseTeapotAsync();
        await Page.GetByRole(AriaRole.Button, new() { Name = "Place order", Exact = true }).ClickAsync();

        await Expect(Page.GetByText("Order placed.", new() { Exact = true })).ToBeVisibleAsync();
    }

    [Fact]
    [UseCase("UC-010", Scenario = "A3: Payment Declined")]
    public async Task Shows_that_the_payment_was_declined()
    {
        app.Payments.DeclineNext();
        await SignInAsync("ada");
        await ChooseTeapotAsync();
        await Page.GetByRole(AriaRole.Button, new() { Name = "Place order", Exact = true }).ClickAsync();

        await Expect(Page.GetByRole(AriaRole.Alert))
            .ToHaveTextAsync("The payment was declined. Please use another card.");
    }

    [Fact]
    [UseCase("UC-010")]
    public async Task Refuses_the_page_to_a_user_who_is_not_a_customer()
    {
        await SignInAsync("clerk");

        await Expect(Page.GetByRole(AriaRole.Heading, new() { Name = "Access denied" })).ToBeVisibleAsync();
    }

    private async Task SignInAsync(string user)
    {
        await Page.GotoAsync("orders/new");
        await Page.GetByLabel("User", new() { Exact = true }).FillAsync(user);
        await Page.GetByRole(AriaRole.Button, new() { Name = "Sign in", Exact = true }).ClickAsync();
    }

    private Task ChooseTeapotAsync() =>
        Page.GetByLabel("Product", new() { Exact = true }).SelectOptionAsync("Teapot");
}
```
