using System.Security.Claims;
using Microsoft.AspNetCore.Components;
using Microsoft.AspNetCore.Components.Authorization;

namespace ShopOrders.Features.UC020_CancelOrder;

public partial class UC020_Page
{
    [Inject] private UC020_Handler Handler { get; set; } = default!;
    [Inject] private TimeProvider Clock { get; set; } = default!;
    [Inject] private NavigationManager Navigation { get; set; } = default!;
    [CascadingParameter] private Task<AuthenticationState> AuthState { get; set; } = default!;

    private IReadOnlyList<UC020_OrderRow> orders = [];
    private UC020_OrderRow? pending;
    private string? message;
    private ClaimsPrincipal user = new();
    private long customerId;

    protected override async Task OnInitializedAsync()
    {
        user = (await AuthState).User;
        customerId = long.Parse(user.FindFirstValue("customer_id")!);
        orders = await Handler.ListAsync(customerId, CancellationToken.None);
    }

    private void AskToCancel(UC020_OrderRow row)
    {
        // UC-020 BR-001: An order can be cancelled only within 24 hours of being placed.
        if (Clock.GetUtcNow() - row.PlacedAt > TimeSpan.FromHours(24))
        {
            message = "The cancellation window has expired.";
            return;
        }
        message = null;
        pending = row;
    }

    private void Keep() => pending = null;

    private async Task ConfirmAsync()
    {
        var result = await Handler.HandleAsync(new UC020_Command(user, pending!.Id), CancellationToken.None);
        pending = null;
        message = result.Cancelled ? "Order cancelled" : result.Error;
        orders = await Handler.ListAsync(customerId, CancellationToken.None);
    }

    private void Reorder(UC020_OrderRow row) => Navigation.NavigateTo($"/cart?copyFrom={row.Id}");
}
