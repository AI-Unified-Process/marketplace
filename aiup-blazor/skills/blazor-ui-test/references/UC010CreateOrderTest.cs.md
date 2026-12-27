<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# UC010CreateOrderTest.cs

The source file `UC010CreateOrderTest.cs`, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `UC010CreateOrderTest.cs`.

```csharp
using System.Security.Claims;
using Bunit;
using Microsoft.AspNetCore.Components;
using Microsoft.Extensions.DependencyInjection;
using Shop.Common;
using Shop.Features.Orders;
using Shop.Integrations.PaymentProvider;
using Shop.Tests.Support;
using Shop.Tests.Traceability;

namespace Shop.Tests.Features.Orders;

public class UC010CreateOrderTest : BunitContext
{
    private readonly StubHandler<ListAvailableProductsQuery, List<AvailableProduct>> products =
        new(_ => Task.FromResult(new List<AvailableProduct> { new(1, "Teapot", 39.50m) }));

    private readonly StubHandler<CreateOrderCommand, CreateOrderResult> orders =
        new(_ => Task.FromResult(new CreateOrderResult(7, null)));

    public UC010CreateOrderTest()
    {
        Services.AddSingleton<IUseCaseHandler<ListAvailableProductsQuery, List<AvailableProduct>>>(products);
        Services.AddSingleton<IUseCaseHandler<CreateOrderCommand, CreateOrderResult>>(orders);
        AddAuthorization().SetAuthorized("ada").SetRoles("Customer").SetClaims(new Claim("customer_id", "1"));
        SetRendererInfo(new RendererInfo("Server", isInteractive: true)); // last: it closes the Services
    }

    [Fact]
    [UseCase("UC-010")]
    public void Places_the_order_the_customer_filled_in()
    {
        var page = Render<CreateOrderPage>();

        page.Find("#product").Change("1");
        page.Find("#quantity").Change("2");
        page.Find("form").Submit();

        page.WaitForAssertion(() => Assert.Equal("Order placed.", page.Find(".success").TextContent));
        var command = Assert.Single(orders.Requests);
        Assert.Equal([new CreateOrderItem(1, 2)], command.Items);
        Assert.Equal("1", command.User.FindFirstValue("customer_id"));
    }

    [Fact]
    [UseCase("UC-010", Scenario = "A1: No Items", BusinessRules = ["BR-001"])]
    public void Asks_for_a_product_before_it_calls_the_handler()
    {
        var page = Render<CreateOrderPage>();

        page.Find("form").Submit();

        Assert.Equal("Add at least one item.", page.Find(".validation-message").TextContent);
        Assert.Empty(orders.Requests);
    }

    [Fact]
    [UseCase("UC-010", Scenario = "A2: Customer Blocked")]
    public void Shows_why_the_handler_rejected_the_order()
    {
        orders.Answer = _ => Task.FromResult(
            CreateOrderResult.Rejected("Your account is blocked. Please contact support."));
        var page = Render<CreateOrderPage>();

        page.Find("#product").Change("1");
        page.Find("form").Submit();

        page.WaitForAssertion(() => Assert.Equal(
            "Your account is blocked. Please contact support.", page.Find("[role=alert]").TextContent));
    }

    [Fact]
    [UseCase("UC-010", Scenario = "A4: Payment Provider Unavailable")]
    public void Keeps_the_form_when_the_provider_does_not_answer()
    {
        orders.Answer = _ => throw new PaymentProviderUnavailableException();
        var page = Render<CreateOrderPage>();

        page.Find("#product").Change("1");
        page.Find("form").Submit();

        page.WaitForAssertion(() => Assert.Equal(
            "The payment is not available at the moment. Please try again later.",
            page.Find("[role=alert]").TextContent));
        Assert.Equal("1", page.Find("#product").GetAttribute("value"));
    }
}
```
