package com.example.hotel.reservation.ui;

import static com.example.hotel.base.ui.PageTestSupport.control;
import static com.example.hotel.base.ui.PageTestSupport.fieldError;
import static com.example.hotel.base.ui.PageTestSupport.submit;
import static com.example.hotel.base.ui.PageTestSupport.toasts;
import static com.example.hotel.base.ui.PageTestSupport.webClient;
import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;

import org.htmlunit.WebClient;
import org.htmlunit.html.HtmlInput;
import org.htmlunit.html.HtmlPage;
import org.htmlunit.html.HtmlSelect;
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
class UC030BookRoomPageTest {

    /** Noah Frei, from R__uc030_book_room.sql */
    private static final long GUEST_ID = 301;
    private static final String GUEST = "Frei, Noah (noah.frei@example.com)";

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
    void removeReservations() {
        jdbc.sql("delete from reservation where guest_id = ?").param(GUEST_ID).update();
    }

    @Test
    @UseCase(id = "UC-030", businessRules = "BR-001")
    void books_a_room_type_for_one_night_and_confirms_it() throws IOException {
        HtmlPage reservations = webClient.getPage("http://localhost/reservations");
        HtmlPage form = reservations.getHtmlElementById("new-reservation").click();
        fill(form, GUEST, "Deluxe Suite", "2030-06-10", "2030-06-11");

        HtmlPage answer = submit(form, "Confirm");

        assertThat(toasts(answer)).contains("Reservation confirmed.");
        assertThat(answer.getElementById("reservation-table").asNormalizedText())
                .contains("Frei", "Noah", "Deluxe Suite", "2030-06-10", "2030-06-11");
        assertThat(reservations()).isEqualTo(1);
    }

    @Test
    @UseCase(id = "UC-030", scenario = "A1: Departure Not After Arrival", businessRules = "BR-001")
    void rejects_a_departure_on_the_arrival_date_and_keeps_the_values() throws IOException {
        HtmlPage form = webClient.getPage("http://localhost/reservations/new");
        fill(form, GUEST, "Single", "2030-06-10", "2030-06-10");

        HtmlPage answer = submit(form, "Confirm");

        HtmlInput departure = control(answer, "Departure");
        assertThat(fieldError(answer, departure)).isEqualTo("Departure must be after arrival.");
        assertThat(((HtmlInput) control(answer, "Arrival")).getValue()).isEqualTo("2030-06-10");
        assertThat(((HtmlSelect) control(answer, "Guest")).getSelectedOptions().getFirst().asNormalizedText())
                .isEqualTo(GUEST);
        assertThat(reservations()).isZero();
    }

    private static void fill(HtmlPage form, String guest, String roomType, String arrival, String departure) {
        HtmlSelect guests = control(form, "Guest");
        guests.getOptionByText(guest).setSelected(true);
        HtmlSelect roomTypes = control(form, "Room type");
        roomTypes.getOptionByText(roomType).setSelected(true);
        ((HtmlInput) control(form, "Arrival")).setValue(arrival);
        ((HtmlInput) control(form, "Departure")).setValue(departure);
    }

    private int reservations() {
        return jdbc.sql("select count(*) from reservation where guest_id = ?").param(GUEST_ID)
                .query(Integer.class).single();
    }
}
