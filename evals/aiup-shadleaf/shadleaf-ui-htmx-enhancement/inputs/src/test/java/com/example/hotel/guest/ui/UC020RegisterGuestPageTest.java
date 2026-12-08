package com.example.hotel.guest.ui;

import static com.example.hotel.base.ui.PageTestSupport.control;
import static com.example.hotel.base.ui.PageTestSupport.fieldError;
import static com.example.hotel.base.ui.PageTestSupport.submit;
import static com.example.hotel.base.ui.PageTestSupport.toasts;
import static com.example.hotel.base.ui.PageTestSupport.webClient;
import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.time.LocalDate;
import java.util.List;

import org.htmlunit.WebClient;
import org.htmlunit.html.HtmlInput;
import org.htmlunit.html.HtmlPage;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.test.context.support.WithMockUser;
import org.springframework.test.web.servlet.MockMvc;

import com.example.hotel.TestcontainersConfiguration;
import com.example.hotel.usecase.UseCase;

@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration.class)
@WithMockUser(roles = "FRONT_DESK")
class UC020RegisterGuestPageTest {

    private static final String NEW_EMAIL = "mia.keller@example.com";

    @Autowired
    MockMvc mockMvc;

    @Autowired
    JdbcClient jdbc;

    WebClient webClient;

    @BeforeEach
    void browser() {
        webClient = webClient(mockMvc);
    }

    @AfterEach
    void removeRegisteredGuests() {
        jdbc.sql("delete from guest where email in (:emails)")
                .param("emails", List.of(NEW_EMAIL, "just.eighteen@example.com", "too.young@example.com"))
                .update();
    }

    @Test
    @UseCase(id = "UC-020")
    void registers_a_guest_and_lists_them() throws IOException {
        HtmlPage guests = webClient.getPage("http://localhost/guests");
        assertThat(guests.getElementById("guest-table").asNormalizedText()).contains("First name", "Last name", "Email");

        HtmlPage form = guests.getHtmlElementById("register-guest").click();
        fill(form, "Mia", "Keller", NEW_EMAIL, LocalDate.of(1992, 5, 17));
        HtmlPage answer = submit(form, "Register");

        assertThat(answer.getUrl().getPath()).isEqualTo("/guests");
        assertThat(toasts(answer)).contains("Guest registered");
        assertThat(answer.getElementById("guest-table").asNormalizedText()).contains("Mia", "Keller", NEW_EMAIL);
        assertThat(count(NEW_EMAIL)).isEqualTo(1);
    }

    @Test
    @UseCase(id = "UC-020", scenario = "A1: Email Already Registered", businessRules = "BR-001")
    void rejects_an_email_already_registered_and_keeps_the_values() throws IOException {
        HtmlPage form = webClient.getPage("http://localhost/guests/new");
        fill(form, "Grace", "Hopper", "registered@example.com", LocalDate.of(1986, 12, 9));

        HtmlPage answer = submit(form, "Register");

        HtmlInput email = control(answer, "Email");
        assertThat(email.getAttribute("aria-invalid")).isEqualTo("true");
        assertThat(fieldError(answer, email)).isEqualTo("Email already registered");
        assertThat(email.getValue()).isEqualTo("registered@example.com");
        assertThat(((HtmlInput) control(answer, "First name")).getValue()).isEqualTo("Grace");
        assertThat(count("registered@example.com")).isEqualTo(1);
    }

    @Test
    @UseCase(id = "UC-020", scenario = "A2: Guest Too Young", businessRules = "BR-002")
    void rejects_a_guest_one_day_short_of_eighteen() throws IOException {
        HtmlPage form = webClient.getPage("http://localhost/guests/new");
        fill(form, "Tim", "Young", "too.young@example.com", LocalDate.now().minusYears(18).plusDays(1));

        HtmlPage answer = submit(form, "Register");

        HtmlInput dateOfBirth = control(answer, "Date of birth");
        assertThat(fieldError(answer, dateOfBirth)).isEqualTo("The guest must be at least 18 years old");
        assertThat(count("too.young@example.com")).isZero();
    }

    @Test
    @UseCase(id = "UC-020", businessRules = "BR-002")
    void registers_a_guest_who_turns_eighteen_today() throws IOException {
        HtmlPage form = webClient.getPage("http://localhost/guests/new");
        fill(form, "Eva", "Adult", "just.eighteen@example.com", LocalDate.now().minusYears(18));

        HtmlPage answer = submit(form, "Register");

        assertThat(toasts(answer)).contains("Guest registered");
        assertThat(count("just.eighteen@example.com")).isEqualTo(1);
    }

    private static void fill(HtmlPage form, String firstName, String lastName, String email, LocalDate dateOfBirth) {
        ((HtmlInput) control(form, "First name")).setValue(firstName);
        ((HtmlInput) control(form, "Last name")).setValue(lastName);
        ((HtmlInput) control(form, "Email")).setValue(email);
        ((HtmlInput) control(form, "Date of birth")).setValue(dateOfBirth.toString());
    }

    private int count(String email) {
        return jdbc.sql("select count(*) from guest where email = ?").param(email).query(Integer.class).single();
    }
}
