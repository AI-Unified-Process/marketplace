using Microsoft.EntityFrameworkCore;
using ShopOrders.Data;

namespace ShopOrders.Tests;

internal sealed class TestDbContextFactory(DbContextOptions<AppDbContext> options) : IDbContextFactory<AppDbContext>
{
    public AppDbContext CreateDbContext() => new(options);
}
