using System.Security.Claims;
using Microsoft.EntityFrameworkCore;
using ShopOrders.Data;
using ShopOrders.Domain;

namespace ShopOrders.Features.UC020_CancelOrder;

public sealed class UC020_Handler(IDbContextFactory<AppDbContext> dbFactory, TimeProvider clock)
{
    public async Task<IReadOnlyList<UC020_OrderRow>> ListAsync(long customerId, CancellationToken ct)
    {
        await using var db = await dbFactory.CreateDbContextAsync(ct);
        return await db.Orders
            .Where(o => o.CustomerId == customerId)
            .OrderByDescending(o => o.Id)
            .Select(o => new UC020_OrderRow(o.Id, o.PlacedAt, o.Status.ToString(), o.Total))
            .ToListAsync(ct);
    }

    public async Task<UC020_Result> HandleAsync(UC020_Command command, CancellationToken ct)
    {
        if (!command.User.IsInRole("Customer")
            || !long.TryParse(command.User.FindFirstValue("customer_id"), out var customerId))
            throw new UnauthorizedAccessException();

        await using var db = await dbFactory.CreateDbContextAsync(ct);

        // UC-020 BR-002: A customer can cancel only orders they placed themselves.
        var order = await db.Orders.SingleOrDefaultAsync(
            o => o.Id == command.OrderId && o.CustomerId == customerId, ct);
        if (order is null)
            return new UC020_Result(false, "Order not found.");

        if (order.Status == OrderStatus.Shipped)
            return new UC020_Result(false, "Shipped orders cannot be cancelled.");

        order.Status = OrderStatus.Cancelled;
        order.CancelledAt = clock.GetUtcNow();
        await db.SaveChangesAsync(ct);
        return new UC020_Result(true, null);
    }
}
