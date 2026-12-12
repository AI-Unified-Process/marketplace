using System.Security.Claims;
using Bunit;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Time.Testing;
using ShopOrders.Data;
using ShopOrders.Domain;
using ShopOrders.Features.UC020_CancelOrder;

namespace ShopOrders.Tests;

public sealed class UC020CancelOrderTest : BunitContext
{
    private readonly SqliteConnection connection = new("DataSource=:memory:");
    private readonly DbContextOptions<AppDbContext> options;
    private readonly FakeTimeProvider clock = new(new DateTimeOffset(2026, 3, 2, 10, 0, 0, TimeSpan.Zero));

    public UC020CancelOrderTest()
    {
        connection.Open();
        options = new DbContextOptionsBuilder<AppDbContext>().UseSqlite(connection).Options;
        using (var db = new AppDbContext(options)) db.Database.EnsureCreated();

        Services.AddSingleton<TimeProvider>(clock);
        Services.AddSingleton<IDbContextFactory<AppDbContext>>(new TestDbContextFactory(options));
        Services.AddScoped<UC020_Handler>();
        var auth = AddAuthorization();
        auth.SetAuthorized("ada");
        auth.SetRoles("Customer");
        auth.SetClaims(new Claim("customer_id", "7"));
    }

    private long Seed(DateTimeOffset placedAt)
    {
        using var db = new AppDbContext(options);
        var order = new Order { CustomerId = 7, Status = OrderStatus.Placed, PlacedAt = placedAt, Total = 42m };
        db.Orders.Add(order);
        db.SaveChanges();
        return order.Id;
    }

    [Fact]
    [UseCase("UC-020")]
    public void CancelsOrderAfterConfirmation()
    {
        var id = Seed(clock.GetUtcNow().AddHours(-1));
        var cut = Render<UC020_Page>();

        cut.Find($"#cancel-{id}").Click();
        cut.Find("#confirm").Click();

        cut.WaitForAssertion(() => Assert.Equal("Order cancelled", cut.Find(".alert").TextContent));
    }

    [Fact]
    [UseCase("UC-020", BusinessRules = ["BR-001"])]
    public void RejectsCancellationAfterWindow()
    {
        var id = Seed(clock.GetUtcNow().AddHours(-30));
        var cut = Render<UC020_Page>();

        cut.Find($"#cancel-{id}").Click();

        Assert.Equal("The cancellation window has expired.", cut.Find(".alert").TextContent);
        Assert.Empty(cut.FindAll("#confirm"));
    }
}
