package com.example.hotel.reservation.ui;

import java.time.LocalDate;

import org.springframework.data.domain.Pageable;
import org.springframework.data.web.PageableDefault;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;

import com.example.hotel.reservation.ReservationService;

/** UC-031 Search Reservations. The Reservations view, where UC-030 Book Room starts. */
@Controller
@RequestMapping("/reservations")
class SearchReservationsController {

    private final ReservationService reservationService;

    SearchReservationsController(ReservationService reservationService) {
        this.reservationService = reservationService;
    }

    @GetMapping
    String search(@RequestParam(required = false) LocalDate from, @RequestParam(required = false) LocalDate to,
                  @PageableDefault(size = 20) Pageable pageable, Model model) {
        model.addAttribute("from", from);
        model.addAttribute("to", to);
        if (from != null && to != null) {
            model.addAttribute("reservations", reservationService.searchArrivals(from, to, pageable));
        }
        return "reservations/list";
    }
}
