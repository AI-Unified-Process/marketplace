<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# BrowserTestSupport.java

The source file `BrowserTestSupport.java` of the plugin's demo app, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `BrowserTestSupport.java`.

```java
package com.example.hotel.base.e2e;

import java.util.ArrayList;
import java.util.List;

import com.example.hotel.TestcontainersConfiguration;
import com.microsoft.playwright.Browser;
import com.microsoft.playwright.BrowserContext;
import com.microsoft.playwright.BrowserType;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.Playwright;
import com.microsoft.playwright.options.AriaRole;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.BeforeEach;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.context.SpringBootTest.WebEnvironment;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.context.annotation.Import;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * The application on a random port in the test's own process, with the database of the other Spring tests, driven by
 * Chromium through Playwright for Java. One browser per class, a fresh context (cookies, storage) and page per test.
 * A JavaScript error in the page fails the test: htmx, Alpine, and Shadleaf's scripts report their problems there.
 * {@code -Dheaded=true} shows the browser while debugging.
 */
@SpringBootTest(webEnvironment = WebEnvironment.RANDOM_PORT)
@Import(TestcontainersConfiguration.class)
public abstract class BrowserTestSupport {

    /** Labels match exactly: "To" must not find the sidebar's "Toggle sidebar". */
    protected static final Page.GetByLabelOptions EXACT = new Page.GetByLabelOptions().setExact(true);

    private static Playwright playwright;
    private static Browser browser;

    @LocalServerPort
    private int port;

    private BrowserContext context;
    protected Page page;
    private final List<String> pageErrors = new ArrayList<>();

    @BeforeAll
    static void startBrowser() {
        playwright = Playwright.create();
        browser = playwright.chromium().launch(new BrowserType.LaunchOptions().setHeadless(!Boolean.getBoolean("headed")));
    }

    @AfterAll
    static void stopBrowser() {
        playwright.close();
    }

    @BeforeEach
    void openPage() {
        context = browser.newContext();
        page = context.newPage();
        page.onPageError(pageErrors::add);
    }

    @AfterEach
    void closePage() {
        context.close();
        assertThat(pageErrors).as("JavaScript errors in the page").isEmpty();
    }

    protected String url(String path) {
        return "http://localhost:" + port + path;
    }

    /** Signs in through the login page as the user the test data or the demo accounts name. */
    protected void signIn(String username, String password) {
        page.navigate(url("/login"));
        page.getByLabel("Username", EXACT).fill(username);
        page.getByLabel("Password", EXACT).fill(password);
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Sign in")).click();
        page.waitForURL(address -> !address.contains("/login"));
    }

    /**
     * Marks the current document. {@link #stillSameDocument()} is true only while no full page load replaced it: what
     * htmx swapped in place keeps the mark, a reload or a plain link loses it.
     */
    protected void markDocument() {
        page.evaluate("() => { window.__sameDocument = true; }");
    }

    protected boolean stillSameDocument() {
        return Boolean.TRUE.equals(page.evaluate("() => window.__sameDocument === true"));
    }
}
```
