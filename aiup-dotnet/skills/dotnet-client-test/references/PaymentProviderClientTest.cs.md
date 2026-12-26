<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# PaymentProviderClientTest.cs

The source file `PaymentProviderClientTest.cs`, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `PaymentProviderClientTest.cs`.

```csharp
using System.Net;
using System.Text;
using System.Text.Json.Nodes;
using Shop.Integrations.PaymentProvider;
using Shop.Tests.Traceability;

namespace Shop.Tests.Integrations.PaymentProvider;

public class PaymentProviderClientTest
{
    [Fact]
    [UseCase("UC-010")]
    public async Task Charges_the_order_total()
    {
        var provider = new StubProvider(HttpStatusCode.Created, """{ "id": "ch_42", "status": "captured" }""");

        var confirmation = await Client(provider).ChargeAsync(new OrderCharge(1, 79.00m), CancellationToken.None);

        Assert.Equal(new PaymentConfirmation("ch_42"), confirmation);
        Assert.Equal(HttpMethod.Post, provider.Method);
        Assert.Equal("https://payments.test/v1/charges", provider.Uri?.ToString());
        Assert.True(JsonNode.DeepEquals(
            JsonNode.Parse("""{ "customer_reference": "1", "amount": 79.00 }"""), JsonNode.Parse(provider.Body!)));
    }

    [Fact]
    [UseCase("UC-010", Scenario = "A3: Payment Declined")]
    public async Task Reports_a_declined_card()
    {
        var provider = new StubProvider(HttpStatusCode.PaymentRequired, """{ "code": "card_declined" }""");

        var error = await Assert.ThrowsAsync<PaymentDeclinedException>(() =>
            Client(provider).ChargeAsync(new OrderCharge(1, 79.00m), CancellationToken.None));

        Assert.Equal("The payment was declined. Please use another card.", error.Message);
    }

    public static TheoryData<Exception> NoAnswer => new()
    {
        new HttpRequestException("connection refused"),
        new TaskCanceledException("the timeout of the HttpClient", new TimeoutException())
    };

    [Theory]
    [MemberData(nameof(NoAnswer), DisableDiscoveryEnumeration = true)]
    [UseCase("UC-010", Scenario = "A4: Payment Provider Unavailable")]
    public async Task Reports_a_provider_that_does_not_answer(Exception failure)
    {
        var error = await Assert.ThrowsAsync<PaymentProviderUnavailableException>(() =>
            Client(new StubProvider(failure)).ChargeAsync(new OrderCharge(1, 79.00m), CancellationToken.None));

        Assert.Equal("The payment is not available at the moment. Please try again later.", error.Message);
    }

    private static PaymentProviderClient Client(StubProvider provider) =>
        new(new HttpClient(provider) { BaseAddress = new Uri("https://payments.test/v1/") });

    private sealed class StubProvider(HttpStatusCode status, string json) : HttpMessageHandler
    {
        private readonly Exception? failure;

        public StubProvider(Exception failure) : this(default, "") => this.failure = failure;

        public HttpMethod? Method { get; private set; }
        public Uri? Uri { get; private set; }
        public string? Body { get; private set; }

        protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken ct)
        {
            if (failure is not null) throw failure;
            (Method, Uri) = (request.Method, request.RequestUri);
            Body = await request.Content!.ReadAsStringAsync(ct);
            return new HttpResponseMessage(status)
                { Content = new StringContent(json, Encoding.UTF8, "application/json") };
        }
    }
}
```
