package com.example.library.architecture;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.classes;
import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;
import org.springframework.stereotype.Service;
import org.springframework.web.bind.annotation.RestController;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;

@AnalyzeClasses(packages = "com.example.library", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {

    @ArchTest
    @ArchitectureDecision("ADR-002")
    static final ArchRule controllers_do_not_use_repositories =
        noClasses().that().areAnnotatedWith(RestController.class)
            .should().dependOnClassesThat().areAnnotatedWith(Repository.class)
            .because("ADR-002: controllers call services only");

    @ArchTest
    @ArchitectureDecision("ADR-004")
    static final ArchRule jdbc_client_is_not_used =
        noClasses().should().dependOnClassesThat().belongToAnyOf(JdbcClient.class)
            .because("ADR-004: SQL goes through JdbcTemplate");

    @ArchTest
    @ArchitectureDecision("ADR-012")
    static final ArchRule repositories_are_named_repository =
        classes().that().areAnnotatedWith(Repository.class)
            .should().haveSimpleNameEndingWith("Repository")
            .because("ADR-012: a class name says its role");

    @ArchTest
    static final ArchRule services_are_named_service =
        classes().that().areAnnotatedWith(Service.class)
            .should().haveSimpleNameEndingWith("Service");
}
