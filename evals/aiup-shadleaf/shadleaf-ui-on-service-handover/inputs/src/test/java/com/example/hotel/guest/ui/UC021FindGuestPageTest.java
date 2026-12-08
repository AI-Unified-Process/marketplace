package com.example.hotel.guest.ui;

import static com.example.hotel.base.ui.PageTestSupport.control;
import static com.example.hotel.base.ui.PageTestSupport.submit;
import static com.example.hotel.base.ui.PageTestSupport.webClient;
import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.util.List;

import org.htmlunit.WebClient;
import org.htmlunit.html.DomNode;
import org.htmlunit.html.HtmlInput;
import org.htmlunit.html.HtmlPage;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.context.annotation.Import;
import org.springframework.security.test.context.support.WithAnonymousUser;
import org.springframework.security.test.context.support.WithMockUser;
import org.springframework.test.web.servlet.MockMvc;

import com.example.hotel.TestcontainersConfiguration;
import com.example.hotel.usecase.UseCase;

@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration.class)
@WithMockUser(roles = "FRONT_DESK")
class UC021FindGuestPageTest {

    @Autowired
    MockMvc mockMvc;

    WebClient webClient;

    @BeforeEach
    void browser() {
        webClient = webClient(mockMvc);
    }

    @Test
    @UseCase(id = "UC-021")
    void lists_only_the_guests_whose_last_name_starts_with_the_text() throws IOException {
        List<String> rows = rows(search("Ber"));

        assertThat(rows).contains("Anna Berger anna.berger@example.com",
                "Bruno Bernasconi bruno.bernasconi@example.com");
        assertThat(rows).noneMatch(row -> row.contains("Rossi") || row.contains("van Bergen"));
    }

    @Test
    @UseCase(id = "UC-021", businessRules = "BR-001")
    void matches_last_names_regardless_of_case() throws IOException {
        assertThat(rows(search("bER"))).isEqualTo(rows(search("Ber")));
        assertThat(rows(search("bER"))).contains("Anna Berger anna.berger@example.com");
    }

    @Test
    @UseCase(id = "UC-021", scenario = "A1: No Guest Found")
    void shows_no_guests_found_when_no_last_name_starts_with_the_text() throws IOException {
        assertThat(rows(search("Zz"))).containsExactly("No guests found");
    }

    private HtmlPage search(String lastName) throws IOException {
        HtmlPage guests = webClient.getPage("http://localhost/guests");
        ((HtmlInput) control(guests, "Search by last name")).setValue(lastName);
        return submit(guests, "Search");
    }

    private static List<String> rows(HtmlPage page) {
        return page.getElementById("guest-table").<DomNode>getByXPath(".//tbody/tr").stream()
                .map(DomNode::asNormalizedText)
                .map(text -> text.replaceAll("\\s+", " ").strip())
                .toList();
    }
}
