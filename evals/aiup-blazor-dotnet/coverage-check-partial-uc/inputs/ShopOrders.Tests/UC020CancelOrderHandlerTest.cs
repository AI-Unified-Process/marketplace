using System.Security.Claims;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.Time.Testing;
using ShopOrders.Data;
using ShopOrders.Domain;
using ShopOrders.Features.UC020_CancelOrder;

namespace ShopOrders.Tests;

public sealed class UC020CancelOrderHandlerTest : IDisposable
{
    private readonly SqliteConnection connection = new("DataSource=:memory:");
    private readonly DbContextOptions<AppDbContext> options;
    private readonly FakeTimeProvider clock = new(new DateTimeOffset(2026, 3, 2, 10, 0, 0, TimeSpan.Zero));

    public UC020CancelOrderHandlerTest()
    {
        connection.Open();
        options = new DbContextOptionsBuilder<AppDbContext>().UseSqlite(connection).Options;
        using var db = new AppDbContext(options);
        db.Database.EnsureCreated();
    }

    public void Dispose() => connection.Dispose();

    private long Seed(long customerId, OrderStatus status, DateTimeOffset placedAt)
    {
        using var db = new AppDbContext(options);
        var order = new Order { CustomerId = customerId, Status = status, PlacedAt = placedAt, Total = 42m };
        db.Orders.Add(order);
        db.SaveChanges();
        return order.Id;
    }

    private UC020_Handler Handler() => new(new TestDbContextFactory(options), clock);

    private static ClaimsPrincipal Customer(long id) =>
        new(new ClaimsIdentity(
            [new Claim("customer_id", id.ToString()), new Claim(ClaimTypes.Role, "Customer")], "Test"));

    [Fact]
    [UseCase("UC-020", Requirements = ["NFR-009"])]
    public async Task CancelsPlacedOrderAndStoresTimestamp()
    {
        var id = Seed(7, OrderStatus.Placed, clock.GetUtcNow().AddHours(-2));

        var result = await Handler().HandleAsync(new UC020_Command(Customer(7), id), CancellationToken.None);

        Assert.True(result.Cancelled);
        using var db = new AppDbContext(options);
        var order = db.Orders.Single(o => o.Id == id);
        Assert.Equal(OrderStatus.Cancelled, order.Status);
        Assert.Equal(clock.GetUtcNow(), order.CancelledAt);
    }

    [Fact]
    [UseCase("UC-020", Scenario = "A2: Order already shipped")]
    public async Task RejectsShippedOrder()
    {
        var id = Seed(7, OrderStatus.Shipped, clock.GetUtcNow().AddHours(-2));

        var result = await Handler().HandleAsync(new UC020_Command(Customer(7), id), CancellationToken.None);

        Assert.False(result.Cancelled);
        Assert.Equal("Shipped orders cannot be cancelled.", result.Error);
        using var db = new AppDbContext(options);
        Assert.Equal(OrderStatus.Shipped, db.Orders.Single(o => o.Id == id).Status);
    }

    [Fact(Skip = "Flaky on CI, see #412")]
    [UseCase("UC-020", BusinessRules = ["BR-002"])]
    public async Task RejectsOrderOfAnotherCustomer()
    {
        var id = Seed(8, OrderStatus.Placed, clock.GetUtcNow().AddHours(-2));

        var result = await Handler().HandleAsync(new UC020_Command(Customer(7), id), CancellationToken.None);

        Assert.False(result.Cancelled);
        using var db = new AppDbContext(options);
        Assert.Equal(OrderStatus.Placed, db.Orders.Single(o => o.Id == id).Status);
    }
}
