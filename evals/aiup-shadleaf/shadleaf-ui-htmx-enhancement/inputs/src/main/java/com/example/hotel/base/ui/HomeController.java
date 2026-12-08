package com.example.hotel.base.ui;

import org.springframework.stereotype.Controller;
import org.springframework.web.bind.annotation.GetMapping;

/** The start page is the Guests view; the sign-in page is the application's own. */
@Controller
class HomeController {

    @GetMapping("/")
    String home() {
        return "redirect:/guests";
    }

    @GetMapping("/login")
    String login() {
        return "login";
    }
}
