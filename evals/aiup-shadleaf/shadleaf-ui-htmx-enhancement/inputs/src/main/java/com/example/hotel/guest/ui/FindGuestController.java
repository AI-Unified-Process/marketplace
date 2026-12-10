package com.example.hotel.guest.ui;

import java.util.Set;

import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.data.domain.Sort;
import org.springframework.data.web.PageableDefault;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;

import com.example.hotel.guest.GuestService;

/** UC-021 Find Guest. The Guests view, which also lists the guests for UC-020 Register Guest (step 2). */
@Controller
@RequestMapping("/guests")
class FindGuestController {

    private static final Set<String> SORTABLE = Set.of("firstName", "lastName", "email");

    private final GuestService guestService;

    FindGuestController(GuestService guestService) {
        this.guestService = guestService;
    }

    @GetMapping
    String list(@RequestParam(required = false) String lastName,
                @PageableDefault(size = 20, sort = {"lastName", "firstName"}) Pageable pageable, Model model) {
        String search = lastName == null ? "" : lastName.strip();
        model.addAttribute("guests", guestService.find(search, sortable(pageable)));
        model.addAttribute("lastName", search);
        return "guests/list";
    }

    /** Only the columns the table sorts by, and the id last, so every guest is on exactly one page. */
    private static Pageable sortable(Pageable pageable) {
        Sort sort = Sort.by(pageable.getSort().filter(order -> SORTABLE.contains(order.getProperty())).toList());
        if (sort.isUnsorted()) {
            sort = Sort.by("lastName", "firstName");
        }
        return PageRequest.of(pageable.getPageNumber(), pageable.getPageSize(), sort.and(Sort.by("id")));
    }
}
