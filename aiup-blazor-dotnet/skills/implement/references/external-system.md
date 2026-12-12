<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Example External System: the Payment Provider of UC-007

UC-007 Book Room names `Payment Provider` on its `**Secondary Actors:**` line. In step 4 the system charges the
deposit. In A2 the provider declines the card ("The payment was declined. Please use another card."), and in A3 it
does not answer ("Payment is unavailable at the moment. Please try again later."). The contract is the project's
`docs/api/external/payment-provider.yaml`, operation `createCharge` (`POST /charges`; 201, 402 on a decline).

## Integrations/ExternalSystemException.cs

```csharp
namespace MyApp.Integrations;

/// <summary>An external system did not answer or failed; the message is the specification's.</summary>
public abstract class ExternalSystemException(string message, Exception? inner = null)
    : Exception(message, inner);
```

## Integrations/PaymentProvider/IPaymentProviderClient.cs

```csharp
namespace MyApp.Integrations.PaymentProvider;

public sealed record DepositCharge(long BookingId, decimal Amount, string Currency, string CardToken);

public sealed record PaymentConfirmation(string ChargeId);

public interface IPaymentProviderClient
{
    /// <summary>UC-007 step 4: charges the deposit; A2 when the provider declines, A3 when it does not answer.</summary>
    /// <exception cref="PaymentDeclinedException">The provider declines the card.</exception>
    /// <exception cref="PaymentProviderUnavailableException">The provider does not answer.</exception>
    Task<PaymentConfirmation> ChargeAsync(DepositCharge charge, CancellationToken ct);
}

public sealed class PaymentDeclinedException()
    : BusinessRuleException("The payment was declined. Please use another card.");

public sealed class PaymentProviderUnavailableException(Exception? inner = null)
    : ExternalSystemException("Payment is unavailable at the moment. Please try again later.", inner);
```

`BusinessRuleException` stands for the project's own base exception of rejected business outcomes; follow the
project's hierarchy.

## Integrations/PaymentProvider/PaymentProviderClient.cs

```csharp
using System.Net;
using System.Net.Http.Json;

namespace MyApp.Integrations.PaymentProvider;

public sealed class PaymentProviderClient(HttpClient http) : IPaymentProviderClient
{
    private sealed record CreateChargeRequest(long Reference, decimal Amount, string Currency, string Source);
    private sealed record CreateChargeResponse(string Id);

    public async Task<PaymentConfirmation> ChargeAsync(DepositCharge charge, CancellationToken ct)
    {
        HttpResponseMessage response;
        try
        {
            response = await http.PostAsJsonAsync("charges",
                new CreateChargeRequest(charge.BookingId, charge.Amount, charge.Currency, charge.CardToken), ct);
        }
        catch (Exception e) when (e is HttpRequestException
                                   || (e is TaskCanceledException && !ct.IsCancellationRequested))
        {
            // UC-007 A3: no answer — connection refused or timeout
            throw new PaymentProviderUnavailableException(e);
        }

        using (response)
        {
            // UC-007 A2: the provider declines the card
            if (response.StatusCode == HttpStatusCode.PaymentRequired)
                throw new PaymentDeclinedException();
            if (!response.IsSuccessStatusCode)
                throw new PaymentProviderUnavailableException();

            var body = await response.Content.ReadFromJsonAsync<CreateChargeResponse>(ct)
                ?? throw new PaymentProviderUnavailableException();
            return new PaymentConfirmation(body.Id);
        }
    }
}
```

## Program.cs

```csharp
builder.Services.AddHttpClient<IPaymentProviderClient, PaymentProviderClient>(client =>
{
    var section = builder.Configuration.GetSection("PaymentProvider");
    client.BaseAddress = new Uri(section["BaseUrl"]!);
    client.DefaultRequestHeaders.Authorization =
        new("Bearer", section["ApiKey"]); // from user secrets or the environment, never appsettings.json
});
```

## In the handler

```csharp
try
{
    var confirmation = await payments.ChargeAsync(
        new DepositCharge(booking.Id, booking.Deposit, "CHF", command.CardToken), ct);
    booking.PaymentReference = confirmation.ChargeId;
}
catch (PaymentDeclinedException e) { return new UC007_Result(null, e.Message); }        // A2
catch (PaymentProviderUnavailableException e) { return new UC007_Result(null, e.Message); } // A3
```

## What it shows

- The port, its records, and its exceptions speak the use case's language; the provider's DTOs stay private to the
  adapter.
- The contract decides the wire (`POST charges`, 402 for a decline); the specification decides the messages.
- No retry, no fallback, the default timeout: no NFR or ADR asked for one. The `BaseUrl` is configuration; the
  `ApiKey` comes from user secrets or the environment.
- A cancelled request (`ct.IsCancellationRequested`) is the caller's cancellation, not the provider's timeout.
