<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# Architecture tests in Java: ArchUnit

## Dependency

Use the ArchUnit module of the JUnit version the project runs on. Look up the current release and use one version for
the whole project.

| Test platform | Artifact (`com.tngtech.archunit`, scope `test`)                     |
|---------------|---------------------------------------------------------------------|
| JUnit 6       | `archunit-junit6` (since ArchUnit 1.5.0)                             |
| JUnit 5       | `archunit-junit5`                                                    |
| other         | `archunit`, with `rule.check(importedClasses)` in a normal test      |

ArchUnit reads bytecode, so its version must know the Java version the project compiles to. The Spring Boot BOM does
not manage it: adding it is a new dependency, asked first.

## The annotation

Search the test sources for `@interface ArchitectureDecision` first and reuse it. Create it only when it is missing,
next to the architecture test, never in `src/main/java`, with exactly this shape:

```java
package com.example.shop.architecture;

import java.lang.annotation.Documented;
import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target({ElementType.TYPE, ElementType.FIELD, ElementType.METHOD})
@Retention(RetentionPolicy.RUNTIME)
@Documented
public @interface ArchitectureDecision {
    String[] value();
}
```

It goes on the rule, which is usually a field. Use it on the class only when every rule of the class serves the same
ADR.

## The test class

One class, `ArchitectureTest` in `src/test/java/<root package>/architecture/`, or the class the project already has.
Split it by topic only when it gets long. In a multi-module build it lives in the module whose test classpath holds
every module the rules are about.

```java
package com.example.shop.architecture;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;

@AnalyzeClasses(packages = "com.example.shop", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {

    @ArchTest
    @ArchitectureDecision("ADR-003")
    static final ArchRule views_do_not_call_repositories =
        noClasses().that().resideInAPackage("..ui..")
            .should().dependOnClassesThat().resideInAPackage("..repository..")
            .because("ADR-003: views call the service layer only");
}
```

- The field name says the rule in words; it is the name in the test report.
- Several decisions: `@ArchitectureDecision({"ADR-003", "ADR-007"})`, and both ids in `because`.
- In a project with one package per feature, the layers are not packages. Select the classes by annotation
  (`areAnnotatedWith(RestController.class)`) or by name (`haveSimpleNameEndingWith("Repository")`), as the
  stack file or the ADR describes them.
- Generated code (jOOQ classes, for example) is often in the root package. Leave it out of the selection when the
  decision is not about it.
- A project with Spring Modulith already has a test that calls `ApplicationModules.of(...).verify()`. When an ADR
  decides the modules, that test method gets the annotation; do not write the same rule again.

A rule whose `that()` selects no class fails by default. Keep it so: never set `allowEmptyShould(true)` or
`archRule.failOnEmptyShould=false` to get a green build.

## Running

`mvn test -Dtest=ArchitectureTest` or `gradle test --tests '*ArchitectureTest'`, with the wrapper when the project has
one. The class runs with the unit tests, so the normal build needs no extra step.

## Recording existing violations

Only after the user agrees. Wrap the rule:

```java
static final ArchRule views_do_not_call_repositories = freeze(
    noClasses().that().resideInAPackage("..ui..")
        .should().dependOnClassesThat().resideInAPackage("..repository..")
        .because("ADR-003: views call the service layer only"));
```

with `import static com.tngtech.archunit.library.freeze.FreezingArchRule.freeze;`. Then:

1. Create the store once: `mvn test -Dtest=ArchitectureTest -Darchunit.freeze.store.default.allowStoreCreation=true`.
   Creating it is off by default, so without the property the rule fails. Gradle does not pass system properties on
   to the tests by itself: set the property in `src/test/resources/archunit.properties`
   (`freeze.store.default.allowStoreCreation=true`) for this one run and take it out again.
2. The violations are in `archunit_store/`. The folder belongs into version control; tell the user.
3. **The store finds a rule by its text, and `because` is part of it.** Changing the text of a frozen rule records all
   violations of that moment again, new ones included, and the test stays green. Change a frozen rule only when no new
   violation is there, and say in the report that the baseline was written again. A build server that sets
   `freeze.store.default.allowStoreUpdate=false` cannot record anything unnoticed.
