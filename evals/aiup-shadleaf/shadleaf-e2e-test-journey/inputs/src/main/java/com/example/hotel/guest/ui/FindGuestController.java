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

import io.github.wimdeblauwe.htmx.spring.boot.mvc.HtmxRequest;

/**
 * UC-021 Find Guest. The Guests view, which also lists the guests for UC-020 Register Guest (step 2). With htmx
 * (NFR-005) the search, sort, and page links ask for this same page and get its results alone.
 */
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
                @PageableDefault(size = 20, sort = {"lastName", "firstName"}) Pageable pageable,
                HtmxRequest htmxRequest, Model model) {
        String search = lastName == null ? "" : lastName.strip();
        model.addAttribute("guests", guestService.find(search, sortable(pageable)));
        model.addAttribute("lastName", search);
        return wantsFragment(htmxRequest) ? "guests/list :: results" : "guests/list";
    }

    /**
     * An htmx request for part of the page. A history restore (back and forward) and a link the body boosts
     * ({@code HX-Target: body}) want the whole page.
     */
    static boolean wantsFragment(HtmxRequest request) {
        String target = request.getTarget();
        return request.isHtmxRequest()
                && !request.isHistoryRestoreRequest()
                && !(request.isBoosted() && (target == null || target.equals("body") || target.startsWith("body#")));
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
