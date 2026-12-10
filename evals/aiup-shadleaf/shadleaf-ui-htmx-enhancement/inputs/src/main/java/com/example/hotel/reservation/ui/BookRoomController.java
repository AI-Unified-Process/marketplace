package com.example.hotel.reservation.ui;

import java.util.List;

import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.validation.BindingResult;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.servlet.mvc.support.RedirectAttributes;
import org.springframework.web.util.UriComponentsBuilder;

import com.example.hotel.guest.GuestListItem;
import com.example.hotel.guest.GuestService;
import com.example.hotel.reservation.BookRoom;
import com.example.hotel.reservation.DepartureNotAfterArrivalException;
import com.example.hotel.reservation.ReservationService;
import com.example.hotel.roomtype.RoomTypeOption;
import com.example.hotel.roomtype.RoomTypeService;

import io.github.wimdeblauwe.shadleaf.toast.Toast;
import jakarta.validation.Valid;

/** UC-030 Book Room. */
@Controller
@RequestMapping("/reservations")
class BookRoomController {

    private final ReservationService reservationService;
    private final GuestService guestService;
    private final RoomTypeService roomTypeService;

    BookRoomController(ReservationService reservationService, GuestService guestService,
                       RoomTypeService roomTypeService) {
        this.reservationService = reservationService;
        this.guestService = guestService;
        this.roomTypeService = roomTypeService;
    }

    @ModelAttribute("guests")
    List<GuestListItem> guests() {
        return guestService.listForSelection();
    }

    @ModelAttribute("roomTypes")
    List<RoomTypeOption> roomTypes() {
        return roomTypeService.list();
    }

    @GetMapping("/new")
    String form(Model model) {
        model.addAttribute("bookRoom", new BookRoom(null, null, null, null));
        return "reservations/book";
    }

    @PostMapping
    String book(@Valid @ModelAttribute("bookRoom") BookRoom form, BindingResult bindingResult,
                RedirectAttributes redirectAttributes) {
        if (bindingResult.hasErrors()) {
            return "reservations/book";
        }
        try {
            reservationService.book(form);
        } catch (DepartureNotAfterArrivalException e) {
            bindingResult.rejectValue("departureDate", "uc030.departure-not-after-arrival",
                    "Departure must be after arrival.");
            return "reservations/book";
        }
        redirectAttributes.addFlashAttribute("toasts", List.of(Toast.success("Reservation confirmed.")));
        // the arrivals of that day, so the new reservation is listed
        return "redirect:" + UriComponentsBuilder.fromPath("/reservations")
                .queryParam("from", form.arrivalDate())
                .queryParam("to", form.arrivalDate())
                .encode()
                .toUriString();
    }
}
