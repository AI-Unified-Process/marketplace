<!--
Copyright 2025-2026 Simon Martinelli and the AI Unified Process contributors.
Part of the AI Unified Process — https://unifiedprocess.ai
Licensed under the Apache License, Version 2.0. See LICENSE and NOTICE.
-->

# TC001RegisterGuestAndBookRoomIT.java

The source file `TC001RegisterGuestAndBookRoomIT.java` of the plugin's demo app, wrapped in Markdown so that every skill host installs it.
Use the content of the code block below; a copy written to disk takes the name `TC001RegisterGuestAndBookRoomIT.java`.

```java
package com.example.hotel.e2e;

import java.util.regex.Pattern;

import com.example.hotel.base.e2e.BrowserTestSupport;
import com.example.hotel.usecase.TestCase;
import com.microsoft.playwright.Locator;
import com.microsoft.playwright.Page;
import com.microsoft.playwright.assertions.PlaywrightAssertions;
import com.microsoft.playwright.options.AriaRole;
import com.microsoft.playwright.options.SelectOption;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.jdbc.core.simple.JdbcClient;

import static org.assertj.core.api.Assertions.assertThat;

/**
 * Executes test case TC-001 (docs/test_cases/TC-001-register-guest-and-book-room.md): the front desk agent registers
 * a guest (UC-020), finds them with the search as you type (UC-021), and books a Deluxe Suite for them (UC-030).
 * Step 2 is the browser behaviour the page tests cannot see: the htmx search swaps the results in place.
 * AssertJ's assertThat checks values; PlaywrightAssertions.assertThat checks locators and retries.
 */
@TestCase(id = "TC-001", useCases = {"UC-020", "UC-021", "UC-030"})
class TC001RegisterGuestAndBookRoomIT extends BrowserTestSupport {

    private static final String EMAIL = "mia.keller@example.com";

    @Autowired
    JdbcClient jdbc;

    @AfterEach
    void removeWhatTheJourneyCreated() {
        // Postconditions: the reservation before the guest it belongs to; nothing else
        jdbc.sql("delete from reservation where guest_id in (select id from guest where email = ?)").param(EMAIL).update();
        jdbc.sql("delete from guest where email = ?").param(EMAIL).update();
    }

    @Test
    @DisplayName("TC-001: A guest registered at the desk can be found and booked right away")
    void register_find_and_book() {
        signIn("frontdesk", "frontdesk");

        // Step 1: Register guest (UC-020)
        registerGuest();

        // Step 2: Find guest (UC-021)
        findGuest("Kel");

        // Step 3: Book room (UC-030)
        bookRoom();

        // Step 4: Verify confirmation — Validation 1
        PlaywrightAssertions.assertThat(page.getByText("Reservation confirmed.")).isVisible();

        // Validation 2: the Reservations page lists the reservation
        assertReservationListed();
    }

    private void registerGuest() {
        page.navigate(url("/guests"));
        page.getByRole(AriaRole.LINK, new Page.GetByRoleOptions().setName("Register guest").setExact(true)).click();
        page.getByLabel("First name", EXACT).fill("Mia");
        page.getByLabel("Last name", EXACT).fill("Keller");
        page.getByLabel("Email", EXACT).fill(EMAIL);
        page.getByLabel("Date of birth", EXACT).fill("1992-05-17");
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Register").setExact(true)).click();
        PlaywrightAssertions.assertThat(page.getByText("Guest registered")).isVisible();
    }

    private void findGuest(String lastNameStart) {
        page.getByRole(AriaRole.LINK, new Page.GetByRoleOptions().setName("Guests").setExact(true)).click();
        page.waitForURL(address -> address.endsWith("/guests"));
        markDocument();

        // pressSequentially types like the agent: every key fires input, which the search sends after its delay
        page.getByLabel("Search by last name", EXACT).pressSequentially(lastNameStart);

        // the address follows the search (hx-push-url) once htmx has swapped the results
        PlaywrightAssertions.assertThat(page).hasURL(Pattern.compile("[?&]lastName=" + lastNameStart));
        Locator table = page.locator("#guest-table");
        PlaywrightAssertions.assertThat(table.getByRole(AriaRole.CELL, new Locator.GetByRoleOptions().setName(EMAIL)))
                .isVisible();
        PlaywrightAssertions.assertThat(table.getByRole(AriaRole.CELL,
                new Locator.GetByRoleOptions().setName("anna.berger@example.com"))).hasCount(0);
        assertThat(stillSameDocument()).as("the list was updated without reloading the page").isTrue();
    }

    private void bookRoom() {
        page.getByRole(AriaRole.LINK, new Page.GetByRoleOptions().setName("Reservations").setExact(true)).click();
        page.getByRole(AriaRole.LINK, new Page.GetByRoleOptions().setName("New Reservation").setExact(true)).click();
        page.getByLabel("Guest", EXACT).selectOption(new SelectOption()
                .setLabel("Keller, Mia (" + EMAIL + ")"));
        page.getByLabel("Room type", EXACT).selectOption(new SelectOption()
                .setLabel("Deluxe Suite"));
        page.getByLabel("Arrival", EXACT).fill("2027-02-01");
        page.getByLabel("Departure", EXACT).fill("2027-02-04");
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Confirm").setExact(true)).click();
    }

    private void assertReservationListed() {
        page.getByRole(AriaRole.LINK, new Page.GetByRoleOptions().setName("Reservations").setExact(true)).click();
        page.getByLabel("From", EXACT).fill("2027-02-01");
        page.getByLabel("To", EXACT).fill("2027-02-04");
        page.getByRole(AriaRole.BUTTON, new Page.GetByRoleOptions().setName("Search").setExact(true)).click();

        Locator rows = page.locator("#reservation-table tbody tr").filter(new Locator.FilterOptions().setHasText("Keller"));
        PlaywrightAssertions.assertThat(rows).hasCount(1);
        PlaywrightAssertions.assertThat(rows.first().getByRole(AriaRole.CELL)).hasText(new String[] {
                "Keller", "Mia", "Deluxe Suite", "2027-02-01", "2027-02-04"});
    }
}
```
