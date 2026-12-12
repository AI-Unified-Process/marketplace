using Microsoft.EntityFrameworkCore;
using ShopOrders.Domain;

namespace ShopOrders.Data;

public class AppDbContext(DbContextOptions<AppDbContext> options) : DbContext(options)
{
    public DbSet<Order> Orders => Set<Order>();
}
