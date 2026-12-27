<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# UC010_Page.razor

The page of one use case, wrapped in Markdown so that every skill host installs it: the markup and the code-behind.
`_Imports.razor` of the application holds `@using Microsoft.AspNetCore.Authorization`.

## Features/UC010_CreateOrder/UC010_Page.razor

```razor
@page "/orders/new"
@rendermode InteractiveServer
@attribute [Authorize(Roles = "Customer")]

<PageTitle>Create Order</PageTitle>

<h1>Create Order</h1>

@if (products is null)
{
    <p role="status">Loading…</p>
}
else if (products.Count == 0)
{
    <p>No products available.</p>
}
else
{
    <EditForm Model="form" OnValidSubmit="PlaceOrderAsync" FormName="create-order">
        <DataAnnotationsValidator />
        @* disabled until the circuit is up: what the customer types before would be lost *@
        <fieldset disabled="@(saving || !RendererInfo.IsInteractive)">
            <div class="field">
                <label for="product">Product</label>
                <InputSelect id="product" @bind-Value="form.ProductId">
                    <option value="">Select a product</option>
                    @foreach (var product in products)
                    {
                        <option value="@product.Id">@product.Name</option>
                    }
                </InputSelect>
                <ValidationMessage For="() => form.ProductId" />
            </div>
            <div class="field">
                <label for="quantity">Quantity</label>
                <InputNumber id="quantity" @bind-Value="form.Quantity" />
                <ValidationMessage For="() => form.Quantity" />
            </div>
            @if (error is not null)
            {
                <p role="alert" class="error">@error</p>
            }
            <button type="submit">Place order</button>
        </fieldset>
    </EditForm>
}

@if (confirmation is not null)
{
    <p role="status" class="success">@confirmation</p>
}
```

## Features/UC010_CreateOrder/UC010_Page.razor.cs

```csharp
using System.ComponentModel.DataAnnotations;
using Microsoft.AspNetCore.Components;
using Microsoft.AspNetCore.Components.Authorization;
using Shop.Common;
using Shop.Integrations;

namespace Shop.Features.UC010_CreateOrder;

/// <summary>UC-010 Create Order.</summary>
public sealed partial class UC010_Page : IDisposable
{
    [Inject] private IUseCaseHandler<UC010_Query, List<UC010_Product>> Products { get; set; } = default!;
    [Inject] private IUseCaseHandler<UC010_Command, UC010_Result> Orders { get; set; } = default!;
    [CascadingParameter] private Task<AuthenticationState> AuthState { get; set; } = default!;

    private readonly CancellationTokenSource leaving = new();
    private OrderForm form = new();
    private List<UC010_Product>? products;
    private string? error;
    private string? confirmation;
    private bool saving;

    protected override async Task OnInitializedAsync() =>
        products = await Products.HandleAsync(new UC010_Query(), leaving.Token);

    private async Task PlaceOrderAsync()
    {
        if (saving) return; // a second click before the first render disabled the button
        saving = true;
        (error, confirmation) = (null, null);
        try
        {
            var user = (await AuthState).User;
            var result = await Orders.HandleAsync(
                new UC010_Command(user, [new UC010_Item(form.ProductId!.Value, form.Quantity)]), leaving.Token);
            error = result.Error;
            if (result.OrderId is not null)
            {
                confirmation = "Order placed.";
                form = new OrderForm();
            }
        }
        catch (ExternalSystemException e) // A4: the form stays filled in, so the customer can try again
        {
            error = e.Message;
        }
        finally
        {
            saving = false;
        }
    }

    public void Dispose()
    {
        leaving.Cancel();
        leaving.Dispose();
    }

    private sealed class OrderForm
    {
        // UC-010 BR-001: An order has at least one item.
        [Required(ErrorMessage = "Add at least one item.")]
        public long? ProductId { get; set; }

        // UC-010 BR-003: The quantity of an order item is at least 1.
        [Range(1, int.MaxValue, ErrorMessage = "The quantity must be at least 1.")]
        public int Quantity { get; set; } = 1;
    }
}
```
