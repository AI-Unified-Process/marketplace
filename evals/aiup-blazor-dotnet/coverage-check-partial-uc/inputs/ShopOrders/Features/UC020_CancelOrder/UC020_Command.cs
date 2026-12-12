namespace ShopOrders.Features.UC020_CancelOrder;

public sealed record UC020_Command(long OrderId, long CustomerId);

public sealed record UC020_Result(bool Cancelled, string? Error);

public sealed record UC020_OrderRow(long Id, DateTimeOffset PlacedAt, string Status, decimal Total);
