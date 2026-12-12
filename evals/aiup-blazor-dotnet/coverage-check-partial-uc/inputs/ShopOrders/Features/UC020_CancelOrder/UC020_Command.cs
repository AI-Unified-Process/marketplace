using System.Security.Claims;

namespace ShopOrders.Features.UC020_CancelOrder;

public sealed record UC020_Command(ClaimsPrincipal User, long OrderId);

public sealed record UC020_Result(bool Cancelled, string? Error);

public sealed record UC020_OrderRow(long Id, DateTimeOffset PlacedAt, string Status, decimal Total);
