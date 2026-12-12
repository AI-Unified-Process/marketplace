namespace ShopOrders.Domain;

public enum OrderStatus { Placed, Shipped, Cancelled }

public class Order
{
    public long Id { get; set; }
    public long CustomerId { get; set; }
    public DateTimeOffset PlacedAt { get; set; }
    public OrderStatus Status { get; set; } = OrderStatus.Placed;
    public DateTimeOffset? CancelledAt { get; set; }
    public decimal Total { get; set; }
}
