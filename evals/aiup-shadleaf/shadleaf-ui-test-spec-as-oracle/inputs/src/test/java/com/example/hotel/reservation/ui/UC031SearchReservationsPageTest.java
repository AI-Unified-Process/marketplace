package com.example.hotel.reservation.ui;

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
import org.springframework.security.test.context.support.WithMockUser;
import org.springframework.test.web.servlet.MockMvc;

import com.example.hotel.TestcontainersConfiguration;
import com.example.hotel.usecase.UseCase;

@SpringBootTest
@AutoConfigureMockMvc
@Import(TestcontainersConfiguration.class)
@WithMockUser(roles = "FRONT_DESK")
class UC031SearchReservationsPageTest {

    @Autowired
    MockMvc mockMvc;

    WebClient webClient;

    @BeforeEach
    void browser() {
        webClient = webClient(mockMvc);
    }

    @Test
    @UseCase(id = "UC-031")
    void lists_the_arrivals_of_the_period_sorted_by_arrival_and_last_name() throws IOException {
        assertThat(rows(search("2030-03-01", "2030-03-07"))).containsExactly(
                "Amsler Elena Deluxe Suite 2030-03-01 2030-03-05",
                "Zimmermann Jonas Standard Double 2030-03-01 2030-03-03",
                "Keller Lara Single 2030-03-07 2030-03-09");
    }

    @Test
    @UseCase(id = "UC-031", scenario = "A1: No Reservations in the Period", businessRules = "BR-001")
    void leaves_out_cancelled_reservations() throws IOException {
        // the only arrival on 2030-03-05 is cancelled
        assertThat(rows(search("2030-03-05", "2030-03-05"))).containsExactly("No reservations arrive in this period.");
    }

    @Test
    @UseCase(id = "UC-031", scenario = "A1: No Reservations in the Period")
    void shows_the_message_when_nothing_arrives_in_the_period() throws IOException {
        assertThat(rows(search("2031-01-01", "2031-01-31"))).containsExactly("No reservations arrive in this period.");
    }

    private HtmlPage search(String from, String to) throws IOException {
        HtmlPage reservations = webClient.getPage("http://localhost/reservations");
        ((HtmlInput) control(reservations, "From")).setValue(from);
        ((HtmlInput) control(reservations, "To")).setValue(to);
        return submit(reservations, "Search");
    }

    private static List<String> rows(HtmlPage page) {
        return page.getElementById("reservation-table").<DomNode>getByXPath(".//tbody/tr").stream()
                .map(DomNode::asNormalizedText)
                .map(text -> text.replaceAll("\\s+", " ").strip())
                .toList();
    }
}
