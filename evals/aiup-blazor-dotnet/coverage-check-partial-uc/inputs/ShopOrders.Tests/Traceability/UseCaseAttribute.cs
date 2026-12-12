namespace ShopOrders.Tests;

[AttributeUsage(AttributeTargets.Method | AttributeTargets.Class, AllowMultiple = true)]
public sealed class UseCaseAttribute(string id) : Attribute
{
    public string Id { get; } = id;
    public string Scenario { get; set; } = "Main Success Scenario";
    public string[] BusinessRules { get; set; } = [];
    public string[] Requirements { get; set; } = [];
}
