<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Architecture tests in .NET: ArchUnitNET

## Dependency

The package for the project's test framework: `TngTech.ArchUnitNET.xUnitV3`, `TngTech.ArchUnitNET.xUnit` (xUnit 2),
`TngTech.ArchUnitNET.NUnit`, `TngTech.ArchUnitNET.MSTestV2`, or `TngTech.ArchUnitNET.TUnit`. Look up the current
release. It is a new dependency, asked first. A project that already uses NetArchTest keeps it: the attribute below
works the same, and the id goes into the message of the assertion.

## The attribute

Search the test project for `class ArchitectureDecisionAttribute` first and reuse it. Create it only when it is
missing, in the namespace of the other traceability attributes, with exactly this shape:

```csharp
// Traceability/ArchitectureDecisionAttribute.cs
namespace Shop.Tests.Traceability;

[AttributeUsage(AttributeTargets.Class | AttributeTargets.Method, AllowMultiple = false)]
public sealed class ArchitectureDecisionAttribute(params string[] ids) : Attribute
{
    public string[] Ids { get; } = ids;
}
```

Several decisions: `[ArchitectureDecision("ADR-003", "ADR-007")]`, and both ids in `Because`.

## The test class

One class, `ArchitectureTests` in `Architecture/` of the test project, or the class the project already has:

```csharp
using ArchUnitNET.Domain;
using ArchUnitNET.Fluent;
using ArchUnitNET.Loader;
using ArchUnitNET.xUnitV3;
using Shop.Tests.Traceability;
using Xunit;
using static ArchUnitNET.Fluent.ArchRuleDefinition;

namespace Shop.Tests.Architecture;

public class ArchitectureTests
{
    // Loaded once: reading the assemblies is the slow part.
    private static readonly ArchUnitNET.Domain.Architecture Loaded =
        new ArchLoader().LoadAssemblies(typeof(Program).Assembly).Build();

    [Fact]
    [ArchitectureDecision("ADR-003")]
    public void Handlers_do_not_use_the_DbContext()
    {
        IArchRule rule = Classes().That().HaveNameEndingWith("Handler")
            .Should().NotDependOnAny(Classes().That().HaveNameEndingWith("DbContext"))
            .Because("ADR-003: only repositories talk to the database");

        rule.Check(Loaded);
    }
}
```

- The `using` with `Check` follows the package: `ArchUnitNET.xUnitV3`, `ArchUnitNET.xUnit`, `ArchUnitNET.NUnit`, and
  so on.
- In a project with feature folders the layers are files, not namespaces: select by name, base type, or attribute. Where
  a layer is a namespace, `ResideInNamespace` matches exactly that namespace since version 0.13; use
  `ResideInNamespaceMatching` with a regular expression to include the ones below it.
- A selection that matches nothing fails by default. Keep it so: never call `WithoutRequiringPositiveResults()` to get
  a green build.

## Running

`dotnet test --filter "FullyQualifiedName~ArchitectureTests"`. The class runs with the other tests, so the normal
build needs no extra step.

## Recording existing violations

Only after the user agrees: `FreezingArchRule.Freeze(rule).Check(Loaded);` with `using ArchUnitNET.Fluent.Freeze;`.

- The first run records the violations without asking, in `ArchUnitNET/Storage/FrozenRules.json` of the test project.
  The file belongs into version control; tell the user. Without it, the build server records all violations again and
  the test is always green.
- It records classes, not single violations: a further violation in a recorded class is not reported. Say so.
