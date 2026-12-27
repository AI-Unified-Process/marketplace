<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# PaymentProvider.cs

The client of one external system, wrapped in Markdown so that every skill host installs it: the two exception bases
(once per project), the port with its records and exceptions, the adapter with its options, and the registration.

## Integrations/ExternalSystemException.cs

```csharp
namespace Shop.Integrations;

/// <summary>An external system is unavailable or timed out; the message is the specification's.</summary>
public abstract class ExternalSystemException(string message, Exception? inner = null) : Exception(message, inner);
```

## Common/BusinessRuleException.cs

```csharp
namespace Shop.Common;

/// <summary>A rejection an external system decides; the message is the specification's.</summary>
public abstract class BusinessRuleException(string message) : Exception(message);
```

## Integrations/PaymentProvider/IPaymentProviderClient.cs

```csharp
using Shop.Common;

namespace Shop.Integrations.PaymentProvider;

/// <summary>The payment provider, as the use cases of the shop call it.</summary>
public interface IPaymentProviderClient
{
    /// <summary>UC-010 step 5: charges the order total; A3 when the provider declines, A4 when it is unavailable.</summary>
    /// <exception cref="PaymentDeclinedException">The provider declines the card (A3).</exception>
    /// <exception cref="PaymentProviderUnavailableException">The provider does not answer (A4).</exception>
    Task<PaymentConfirmation> ChargeAsync(OrderCharge charge, CancellationToken cancellationToken);
}

public sealed record OrderCharge(long CustomerId, decimal Amount);

public sealed record PaymentConfirmation(string ChargeId);

public sealed class PaymentDeclinedException()
    : BusinessRuleException("The payment was declined. Please use another card.");

public sealed class PaymentProviderUnavailableException(Exception? inner = null)
    : ExternalSystemException("The payment is not available at the moment. Please try again later.", inner);
```

## Integrations/PaymentProvider/PaymentProviderClient.cs

```csharp
using System.ComponentModel.DataAnnotations;
using System.Net;
using System.Net.Http.Json;
using System.Text.Json.Serialization;

namespace Shop.Integrations.PaymentProvider;

public sealed class PaymentProviderOptions
{
    public const string Section = "PaymentProvider";

    [Required] public required Uri BaseUrl { get; init; }
    [Required] public required string ApiKey { get; init; } // user secrets or environment, never appsettings.json
}

public sealed class PaymentProviderClient(HttpClient http) : IPaymentProviderClient
{
    /// <summary>UC-010 step 5: operationId createCharge.</summary>
    public async Task<PaymentConfirmation> ChargeAsync(OrderCharge charge, CancellationToken cancellationToken)
    {
        try
        {
            using var response = await http.PostAsJsonAsync("charges",
                new ChargeRequest(charge.CustomerId.ToString(), charge.Amount), cancellationToken);
            if (response.StatusCode == HttpStatusCode.PaymentRequired) // the contract's answer to a declined card
                throw new PaymentDeclinedException();
            response.EnsureSuccessStatusCode();
            var body = await response.Content.ReadFromJsonAsync<ChargeResponse>(cancellationToken);
            return new PaymentConfirmation(body!.Id);
        }
        // no answer: connection refused or reset, or the contract's 503
        catch (HttpRequestException e) when (e.StatusCode is null or HttpStatusCode.ServiceUnavailable)
        {
            throw new PaymentProviderUnavailableException(e);
        }
        // the HttpClient timeout; a cancellation by the caller passes through
        catch (TaskCanceledException e) when (!cancellationToken.IsCancellationRequested)
        {
            throw new PaymentProviderUnavailableException(e);
        }
    }

    private sealed record ChargeRequest(
        [property: JsonPropertyName("customer_reference")] string CustomerReference,
        [property: JsonPropertyName("amount")] decimal Amount);

    private sealed record ChargeResponse([property: JsonPropertyName("id")] string Id);
}
```

## Integrations/PaymentProvider/PaymentProviderRegistration.cs

```csharp
using System.Net.Http.Headers;
using Microsoft.Extensions.Options;

namespace Shop.Integrations.PaymentProvider;

public static class PaymentProviderRegistration
{
    public static IServiceCollection AddPaymentProvider(this IServiceCollection services)
    {
        services.AddOptions<PaymentProviderOptions>()
            .BindConfiguration(PaymentProviderOptions.Section)
            .ValidateDataAnnotations();
        services.AddHttpClient<IPaymentProviderClient, PaymentProviderClient>((provider, http) =>
        {
            var options = provider.GetRequiredService<IOptions<PaymentProviderOptions>>().Value;
            http.BaseAddress = options.BaseUrl; // ends with a slash, or the last path segment is dropped
            http.DefaultRequestHeaders.Authorization = new AuthenticationHeaderValue("Bearer", options.ApiKey);
        });
        return services;
    }
}
```
